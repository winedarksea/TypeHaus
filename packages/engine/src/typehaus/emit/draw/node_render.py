"""Drawing-IR nodes to matplotlib artists, and their lettering to printed points."""

from __future__ import annotations

import math

from typehaus.emit.draw.annotate import DODGE_GAP_PT
from typehaus.emit.draw.artist_tags import ArtistTagger, NullTagger
from typehaus.emit.draw.door_symbols import (
    DOOR_SYMBOL_NAMES,
    door_symbol_geometry,
    window_tick_offsets,
)
from typehaus.emit.draw.lineweights import LIGHT, printed_pt
from typehaus.emit.draw.palette import detail_fill
from typehaus.emit.draw.pen_styles import (
    _HATCH_MPL,
    _LINETYPE_MPL,
    _MARKER_STYLE,
    _band_linewidth,
    _stroke_pt,
)
from typehaus.emit.draw.review_layers import SHELL
from typehaus.emit.draw.scene import (
    ArchDimension,
    Hatch,
    Leader,
    Polyline,
    Scene,
    Symbol,
    Text,
)
from typehaus.emit.draw.scene_bounds import _LEADER_TEXT_H, _leader_align
from typehaus.emit.draw.sheet_style import (
    DIMENSION,
    print_size_pt,
    scene_text_kw,
    text_kw,
    us_spelling,
)
from typehaus.emit.draw.typography import MIN_PT, feet_inches_8th
from typehaus.emit.draw.wall_poche import _poche_for


def _apply_text_scale(fig, ax, scaled_text) -> None:
    """Give every label its point size, once the data limits are known.

    Two kinds of label, per ``scene.py``'s rule. An **annotative** one carries ``height_pt``
    and simply gets it: that is the whole point — a 7 pt note is 7 pt whatever the drawing's
    scale. A plain one carries a model-space ``height``, which has to be converted through
    the axes' own transform, because only matplotlib knows how the figure ended up fitted.

    ``MIN_PT`` is a real floor — a note nobody can read is not a smaller note, it is a
    missing one. There is deliberately **no ceiling**: sizing annotation in points against a
    chosen sheet (``height_pt``) is the fix for oversized lettering; a clamp would only hide
    a scale mistake by silently drawing labels at the wrong relative size.
    """
    if not scaled_text:
        return
    origin = ax.transData.transform((0.0, 0.0))
    unit = ax.transData.transform((0.0, 1.0))
    pixels_per_unit = abs(unit[1] - origin[1])
    if pixels_per_unit <= 0.0:
        return
    points_per_unit = pixels_per_unit * 72.0 / fig.dpi
    for artist, height, height_pt in scaled_text:
        size = print_size_pt(height_pt) if height_pt is not None else height * points_per_unit
        artist.set_fontsize(max(MIN_PT, size))


def _render_nodes(ax: object, scene: Scene, tagger: ArtistTagger | None = None,
                  ) -> list[tuple[object, float, float | None]]:
    from matplotlib.patches import Arc, PathPatch, Polygon
    from matplotlib.path import Path as MplPath

    # Everything this function draws is claimed for the review layer of the node that drew
    # it (→ artist_tags). A caller that passes none wants neither the provenance nor the
    # re-ordering that comes with it, and gets a no-op rather than a branch at every claim
    # site — see NullTagger for why the permit set is that caller.
    tagger = tagger if tagger is not None else NullTagger()

    # (artist, model-space height in inches, height_pt or None) — sized once the data
    # limits are known. ``Text.height`` is model space (→ scene.py), so it cannot be handed
    # to matplotlib as a point size: a detail cropped to 3 ft and a plan spanning 40 ft
    # would otherwise get identical, and in the detail's case invisible, lettering.
    # ``height_pt`` is the annotative case and needs no conversion at all.
    scaled_text: list[tuple[object, float, float | None]] = []
    poche = _poche_for(scene, ax)

    for node in scene.nodes:
        if isinstance(node, Polyline):
            if poche is not None and poche.absorbs(node):
                continue
            color, lw = _stroke_pt(node)
            xs = [p[0] for p in node.points]
            ys = [p[1] for p in node.points]
            # The DXF writer has always honoured ``linetype``; this one did not, so a dashed
            # conduit trunk and a dashed switch leg both printed as solid lines
            # indistinguishable from a raceway. Same IR, same drawing — read it here too.
            style = _LINETYPE_MPL.get(node.linetype, "-")
            if node.closed and len(node.points) >= 3:
                lw = _band_linewidth(node.points, lw,
                                     scene.frame.scale if scene.frame else None)
                ax.add_patch(Polygon(list(node.points), closed=True, fill=False,
                                     edgecolor=color, linewidth=lw, linestyle=style))
            else:
                ax.plot(xs, ys, color=color, linewidth=lw, solid_capstyle="round",
                        linestyle=style)
        elif isinstance(node, Hatch):
            if poche is not None and poche.absorbs(node):
                continue
            # Fill by material, then overlay the hatch — an unfilled hatch alone makes
            # concrete, XPS, EPS and polyiso read as the same grey stipple.
            hatch = _HATCH_MPL.get(node.pattern, "..")
            fill = node.fill or detail_fill(node.material, None)
            ax.add_patch(Polygon(list(node.boundary), closed=True, facecolor=fill,
                                 edgecolor="none", linewidth=0.0, zorder=0.5))
            if hatch:
                ax.add_patch(Polygon(list(node.boundary), closed=True, fill=False,
                                     hatch=hatch, edgecolor="#6f6a5e", linewidth=0.0,
                                     zorder=0.6))
        elif isinstance(node, Text):
            ha = {"left": "left", "center": "center", "right": "right"}[node.align]
            scaled_text.append((
                ax.text(node.anchor[0], node.anchor[1], us_spelling(node.content),
                        ha=ha, va="center", rotation=node.rotation, rotation_mode="anchor",
                        **scene_text_kw(node.content, node.height_pt)),
                node.height, node.height_pt,
            ))
        elif isinstance(node, ArchDimension):
            _draw_dimension(ax, node)
        elif isinstance(node, Symbol):
            _draw_symbol(ax, node, Arc)
        elif isinstance(node, Leader):
            # Leader geometry is anchor→shoulder; the note sits at the free end (``at``).
            # annotate draws the line with a small arrowhead at ``to``, so the leader
            # visibly points at something instead of ending in a dot lost in the linework.
            ax.annotate("", xy=(node.to[0], node.to[1]),
                        xytext=(node.at[0], node.at[1]),
                        arrowprops=dict(arrowstyle="-|>", color="#333",
                                        lw=printed_pt(LIGHT),
                                        mutation_scale=7, shrinkA=0.0, shrinkB=0.0))
            scaled_text.append((
                ax.text(node.at[0], node.at[1], us_spelling(node.text),
                        ha=_leader_align(node), va="center",
                        **scene_text_kw(node.text, node.height_pt),
                        bbox=dict(facecolor="white", edgecolor="none",
                                  pad=0.5)),
                node.height or _LEADER_TEXT_H, node.height_pt,
            ))
        tagger.claim_node(node)
    if poche is not None:
        poche.draw()
        # The poché is the whole storey's wall sandwich merged into two paths (→
        # _WallPoche): it has no single node, and the shell is the only layer it can be on.
        tagger.claim(SHELL)
    _ = (PathPatch, MplPath)  # imported for parity with richer node kinds
    return scaled_text


_DIM_COLOR = "#204070"
_TICK_PT = 3.6      #: half a tick's width and height


def _dimension_line(ax: object, node: ArchDimension, a: tuple[float, float],
                    b: tuple[float, float]) -> None:
    if node.terminator == "arrow":
        ax.annotate("", xy=b, xytext=a,
                    arrowprops=dict(arrowstyle="<->", color=_DIM_COLOR, lw=0.6))
        return
    from matplotlib.path import Path

    ax.plot((a[0], b[0]), (a[1], b[1]), color=_DIM_COLOR, lw=0.6,
            marker=Path([(-1.0, -1.0), (1.0, 1.0)]), markersize=2.0 * _TICK_PT,
            markeredgecolor=_DIM_COLOR, markeredgewidth=1.0)


def _draw_dimension(ax: object, node: ArchDimension) -> None:
    """Dimension line, its ends and string: text ABOVE a horizontal line, LEFT of a vertical one.

    That is the aligned-text convention — every string reads from the bottom or the right
    of the sheet. The gap is in points, so it is the same on paper at every scale. A string
    with ``text_along`` sits outside its extension lines, and the line runs out to it.
    """
    dx, dy = node.p1[0] - node.p0[0], node.p1[1] - node.p0[1]
    dist_in = math.hypot(dx, dy)
    label = node.text or _feet_inches(dist_in)
    size = max(MIN_PT, print_size_pt(node.height_pt))
    # Dimensions land on the geometry they measure, which in a detail is solid hatch —
    # a white backing keeps the figure clear of it.
    backing = dict(facecolor="white", edgecolor="none", pad=0.6)
    style = text_kw(DIMENSION, fontsize=size, color=_DIM_COLOR, bbox=backing,
                    textcoords="offset points")
    vertical = abs(dx) < abs(dy)
    if vertical:
        x = node.p0[0] + node.offset
        lo, hi = sorted((node.p0[1], node.p1[1]))
        _dimension_line(ax, node, (x, node.p0[1]), (x, node.p1[1]))
        at = (x, (lo + hi) / 2 + node.text_along)
        ax.annotate(label, xy=at, xytext=(-DODGE_GAP_PT, 0), rotation=90,
                    ha="right", va="center", **style)
        if node.text_along:
            ax.plot((x, x), (hi if node.text_along > 0 else lo, at[1]),
                    color=_DIM_COLOR, lw=0.4)
    else:
        y = node.p0[1] + node.offset
        lo, hi = sorted((node.p0[0], node.p1[0]))
        _dimension_line(ax, node, (node.p0[0], y), (node.p1[0], y))
        at = ((lo + hi) / 2 + node.text_along, y)
        ax.annotate(label, xy=at, xytext=(0, DODGE_GAP_PT), ha="center", va="bottom",
                    **style)
        if node.text_along:
            ax.plot((hi if node.text_along > 0 else lo, at[0]), (y, y),
                    color=_DIM_COLOR, lw=0.4)


# Door glyph stroke weights: the closed panel/leaf reads heavier than its swept path.
_DOOR_COLOR = "#a05a20"
_DOOR_LEAF_LW, _DOOR_SWEEP_LW = 0.9, 0.6


def _draw_symbol(ax: object, node: Symbol, Arc: object) -> None:
    w = node.params.get("width_in", node.scale) or node.scale
    if node.name in DOOR_SYMBOL_NAMES:
        geometry = door_symbol_geometry(node)
        for stroke in geometry.strokes:
            ax.plot([p[0] for p in stroke.points], [p[1] for p in stroke.points],
                    color=_DOOR_COLOR,
                    lw=_DOOR_SWEEP_LW if stroke.dashed else _DOOR_LEAF_LW,
                    linestyle="--" if stroke.dashed else "-")
        for arc in geometry.arcs:
            # matplotlib takes the full width/height of the ellipse, not the radius.
            ax.add_patch(Arc(arc.center, 2 * arc.radius, 2 * arc.radius, angle=0,
                             theta1=arc.start_angle_deg, theta2=arc.end_angle_deg,
                             edgecolor=_DOOR_COLOR, linewidth=_DOOR_SWEEP_LW))
    elif node.name == "post":
        ax.plot(node.insert[0], node.insert[1], marker="s", markersize=5,
                color="#8a5a20", markerfacecolor="none")
    elif node.name == "span-arrow":
        a = math.radians(node.rotation)
        dx, dy = w * math.cos(a), w * math.sin(a)
        ax.annotate("", xy=(node.insert[0] + dx, node.insert[1] + dy),
                    xytext=(node.insert[0] - dx, node.insert[1] - dy),
                    arrowprops=dict(arrowstyle="->", color="#8a5a20", lw=1.0))
    elif node.name == "cleanout":
        size = max(w, 4.0)
        ax.plot(node.insert[0], node.insert[1], marker="o", markersize=size,
                markerfacecolor="none", markeredgecolor="#333338", markeredgewidth=1.0)
        ax.plot(node.insert[0], node.insert[1], marker="+", markersize=size,
                color="#333338", markeredgewidth=1.0)
    elif node.name == "sleeve":
        size = max(w, 2.0)
        ax.plot(node.insert[0], node.insert[1], marker="o", markersize=size,
                markerfacecolor="none", markeredgecolor="#6a4a2a", markeredgewidth=0.8)
    elif node.name in _MARKER_STYLE:
        marker, color = _MARKER_STYLE[node.name]
        ax.plot(node.insert[0], node.insert[1], marker=marker, markersize=5, color=color)
    else:  # window mark: glass bar across the full opening plus a tick per mullion
        a = math.radians(node.rotation)
        dx, dy = w * math.cos(a) / 2, w * math.sin(a) / 2
        nx, ny = -math.sin(a) * 2.5, math.cos(a) * 2.5
        ax.plot([node.insert[0] - dx, node.insert[0] + dx],
                [node.insert[1] - dy, node.insert[1] + dy], color="#3a6a8a", lw=2.2)
        for t in window_tick_offsets(node, w):
            cx, cy = node.insert[0] + t * math.cos(a), node.insert[1] + t * math.sin(a)
            ax.plot([cx - nx, cx + nx], [cy - ny, cy + ny], color="#3a6a8a", lw=0.8)


#: The one dimension formatter (``typography.feet_inches_8th``), at its old name.
_feet_inches = feet_inches_8th
