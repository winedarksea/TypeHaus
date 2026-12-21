"""matplotlib writer for the 2D drawing IR — PDF sheet + headless raster (→ 20 §WP2.7).

The same IR that feeds the DXF writer renders here, so PDF and DXF agree by construction
(→ 20: "PDF and DXF of the same slice visibly agree"). This writer also backs ``haus render``
(→ 20 §Agent eyes) — it draws to PNG/SVG so Claude can *look* at the plan it just edited.
Neither writer computes geometry; placement math already happened IR-side.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from typehaus.emit.draw.annotate import DODGE_GAP_PT
from typehaus.emit.draw.artist_tags import ArtistTagger, NullTagger
from typehaus.emit.draw.door_symbols import (
    DOOR_SYMBOL_NAMES,
    door_symbol_geometry,
    window_tick_offsets,
)
from typehaus.emit.draw.palette import detail_fill
from typehaus.emit.draw.review_layers import SHELL, UNDERLAY
from typehaus.emit.draw.scene import (
    ArchDimension,
    Hatch,
    IRNode,
    Leader,
    Polyline,
    Pt,
    Scene,
    Symbol,
    Text,
)
from typehaus.emit.draw.svg_layers import regroup_svg
from typehaus.emit.draw.typography import (
    CHAR_ASPECT,
    LINE_SPACING,
    MIN_PT,
    NOTES_PT,
    feet_inches_8th,
    paper_in_per_model_in,
    wrap_columns_for,
)
from typehaus.quantities import M_PER_IN

# Drawing-IR linetype → matplotlib linestyle. Anything unlisted draws solid, which is what
# an unrecognised CAD linetype should do rather than vanish.
_LINETYPE_MPL = {"CONTINUOUS": "-", "DASHED": "--", "HIDDEN": (0, (4, 2)),
                 "CENTER": (0, (8, 2, 2, 2)), "PHANTOM": (0, (10, 2, 2, 2, 2, 2))}

# AIA layer → matplotlib stroke color + width (points at final scale, roughly).
_LAYER_STYLE = {
    "A-WALL": ("#1a1a1a", 1.4),
    "A-WALL-FINI": ("#666666", 0.6),
    "A-WALL-INSU": ("#8a6d9a", 0.5),
    "A-WALL-PATT": ("#b0a060", 0.4),
    "S-FRAM": ("#8a5a20", 1.0),
    "A-DOOR": ("#a05a20", 0.9),
    "A-GLAZ": ("#3a6a8a", 0.7),
    "A-ROOF": ("#2d3b46", 1.2),
    "A-AREA-IDEN": ("#333333", 0.0),
    "A-ANNO-DIMS": ("#204070", 0.6),
    "A-ANNO-TEXT": ("#333333", 0.6),
    "A-ANNO-SYMB": ("#555555", 0.6),
    # Keynote bubbles. Drawn heavier than the note text they key, because a bubble is a
    # navigation aid a reader scans the drawing for — the same reason a door mark is.
    "A-ANNO-KEYN": ("#204070", 0.7),
    # Braced wall lines. Heaviest thing on S-103 by design: the line IS the drawing, and
    # the ghosted plan under it is only there to locate it.
    "S-WALL-BRCE": ("#8a1c1c", 1.6),
    "A-ANNO-REFR": ("#204070", 0.6),
    "A-FLR-HEAT": ("#c05030", 0.35),
    "A-FIXT": ("#4d7080", 0.55),
    "A-SITE-ROOF": ("#2d3b46", 0.8),
    "A-SITE-WALL": ("#333333", 0.6),
    "A-SITE-FOUND": ("#777777", 0.4),
    "A-SITE-ANNO": ("#204070", 0.6),
    "S-FNDN": ("#555555", 1.2),
    "S-FNDN-FTNG": ("#888888", 0.5),
    "A-SLAB": ("#777777", 0.5),
    "S-COLS": ("#8a5a20", 0.9),
    "S-BEAM": ("#8a5a20", 0.9),
    "S-WALL": ("#1a1a1a", 1.4),
    "S-WALL-BELW": ("#aaaaaa", 0.3),
    "S-FRAM-OPEN": ("#a05a20", 0.5),
    # The architectural ring around the same hole — see the DXF table. Heavier than the
    # framing one because on A-1xx it is an edge a person could fall through, not a callout.
    "A-FLOR-OPEN": ("#a05a20", 0.7),
    "A-CLNG-OPEN": ("#a05a20", 0.5),  # a ceiling hatch overhead
    "A-WALL-BELW": ("#aaaaaa", 0.3),
    "P-SANR-PIPE": ("#6a4a2a", 0.6),
    "P-DOMW-PIPE": ("#3a6a8a", 0.6),
    # Stormwater (P-2xx drainage plans + the C-101 overlay): channel/leader in the domestic
    # blue family, buried tile and pits earth-toned like the sewer utility they join.
    "P-STRM-GUTR": ("#2a5a7a", 0.6),
    "P-STRM-LEDR": ("#2a5a7a", 0.7),
    "P-STRM-TILE": ("#6a5a3a", 0.5),
    "P-STRM-PIT": ("#5a4a2a", 0.7),
    "C-STRM-DRAN": ("#4a6a8a", 0.4),
    "C-STRM-BIOR": ("#3a6a5a", 0.5),
    "L-PLNT": ("#4a7a3a", 0.35),
    "L-PLNT-SYMB": ("#5a8a3a", 0.25),
    "M-HVAC-SDFF": ("#2a6a4a", 0.6),
    "M-HVAC-RDFF": ("#4a8a6a", 0.6),
    "M-HVAC-EXHS": ("#6a8a2a", 0.6),
    "M-HVAC-RFRG": ("#6a2a6a", 0.6),
    "M-EXHS-FLUE": ("#b04a1a", 0.6),
    "M-HVAC-CMBA": ("#1a8a8a", 0.6),
    "M-HVAC-EQPM": ("#2a6a4a", 0.8),
    "E-POWR-DEVC": ("#8a2a2a", 0.5),
    "E-POWR-CNDT": ("#b05050", 0.4),
    "E-GRND": ("#4a7a2a", 0.4),
    "E-COMM-DEVC": ("#1f6f7a", 0.5),
    "E-COMM-CNDT": ("#2f9aa8", 0.4),
    "E-LITE": ("#c08a00", 0.5),
    "E-LITE-COVE": ("#d06000", 0.8),
    "E-LITE-CIRC": ("#c8a040", 0.3),
    "C-PROP": ("#333333", 0.6),
    "C-PROP-SETB": ("#204070", 0.4),
    "C-UTIL-WATER": ("#3a6a8a", 0.4),
    "C-UTIL-SEWER": ("#6a4a2a", 0.4),
    "C-UTIL-GAS": ("#c08a00", 0.4),
    "C-UTIL-POWER": ("#8a2a2a", 0.4),
    "C-TOPO-ARRW": ("#5a8a5a", 0.4),
    "C-TOPO-GRAD": ("#5a8a5a", 0.5),
    "C-TOPO-MINR": ("#8aab8a", 0.25),
    "C-TOPO-IMPV": ("#9a8a70", 0.5),
    # C3 zoning annotation: an easement is a burden (red, like the power line it often
    # carries), erosion control is temporary work, the data table and the benchmark are
    # annotation.
    "C-PROP-EASE": ("#8a2a5a", 0.5),
    "C-EROS": ("#a06020", 0.5),
    "C-ANNO-TABL": ("#333333", 0.25),
    "C-ANNO-BMRK": ("#204070", 0.5),
    "L-SITE-GRAD": ("#5a8a5a", 0.7),
    "A-STAIR": ("#3a4a55", 0.7),
    "A-RAIL": ("#4a6a70", 0.6),
    "A-FURN": ("#8a7550", 0.45),
    "E-POWR": ("#8a2a2a", 0.5),
    "M-EQPT": ("#2a6a4a", 0.7),
    "A-ANNO-TABL": ("#333333", 0.5),
    "A-DETL-CMPT": ("#444444", 0.5),
    "A-DETL-TRMT": ("#7a5a3a", 0.5),
    # Elevation projection (→ elevation.py). A hidden-line elevation needs to say
    # how far away a thing is, and the only vocabulary a writer has for that is the
    # layer: the facade plane keeps A-WALL's weight, anything on a receding plane
    # goes lighter and greyer, and below-grade keeps the existing A-WALL-BELW.
    "A-WALL-BEYD": ("#8a8a8a", 0.5),
    # Roof edge trim in ELEVATION — drip edge, box gutter, downspout, corner trim.
    # Not A-DETL-TRMT: that is the detail-card treatment layer, drawn at 3/4"=1'-0"
    # where a 1/2" leg is visible. Here the whole chain is one line on the eave.
    "A-ROOF-TRIM": ("#2d3b46", 0.7),
    # Sash frame, muntins and the dashed operation triangle, lighter than the
    # A-GLAZ opening outline they sit inside.
    "A-GLAZ-SASH": ("#5a8098", 0.4),
}
_HATCH_MPL = {
    "batt": "....", "osb": "//", "lumber": "\\\\", "concrete": "..", "SOLID": None,
    "rigid": "xx", "gypsum": None, "membrane": None, "metal": None, "none": None,
    "gravel": "oo", "soil": "..", "foam": "**", "glass": None,
    # ``Material.hatch`` families a house material can arrive with: siding is its fill
    # alone, masonry the concrete stipple.
    "siding": None, "masonry": "..",
    # The ventilated mat under the standing seam — an open mesh, hatched as a crosshatch
    # so it reads as the mostly-air layer it is rather than as another membrane.
    "airgap": "xxxx",
}

# name -> (marker, color) for the simple device/register/equipment symbol vocabulary.
# Each colour matches the symbol's own AIA layer, so a marker never reads as a device from
# another discipline. A smoke/CO alarm is an annotation symbol (A-ANNO-SYMB) drawn as a
# hexagonal head — distinct from the round receptacle, and captioned SD/CO by the builder.
_MARKER_STYLE = {
    "register-supply": ("^", "#2a6a4a"), "register-return": ("v", "#4a8a6a"),
    "receptacle": ("o", "#8a2a2a"), "gfci": ("D", "#8a2a2a"),
    "receptacle_240": ("s", "#8a2a2a"), "switch": ("$S$", "#c08a00"),
    "light": ("*", "#c08a00"), "panel": ("P", "#8a2a2a"),
    "spot-elev": ("+", "#5a8a5a"), "utility-entry": ("x", "#333333"),
    "level-marker": ("<", "#204070"), "alarm": ("h", "#555555"),
    "junction_box": ("$J$", "#8a2a2a"), "meter": ("$M$", "#8a2a2a"),
    "disconnect": ("$D$", "#8a2a2a"), "spd": ("$Z$", "#8a2a2a"),
    "led_driver": ("$Dr$", "#c08a00"), "led_controller": ("$C$", "#c08a00"),
    # Teal, not the power reds or the lighting amber — low-voltage is a third trade and the
    # E-COMM layer it draws on says so. "N" rather than the conventional data triangle
    # because ^/v are already the supply/return registers, and a third triangle in a fourth
    # colour is exactly the ambiguity a plan reader cannot resolve at 1/4" scale.
    "data_outlet": ("$N$", "#1f6f7a"),
}
# Symbols drawn by a branch of their own. Anything else falls through to the window-glass
# bar, so an unlisted name is not a missing glyph but a *wrong* one — how every smoke alarm
# came to be drawn as glazing. Tests assert the plan builders emit nothing outside this set.
SYMBOL_NAMES_WITH_DEDICATED_GLYPH = (
    DOOR_SYMBOL_NAMES | frozenset(_MARKER_STYLE)
    | frozenset({"post", "span-arrow", "sleeve", "cleanout"})
)


# Fallback model-space size (inches) for leader notes whose ``Leader.height`` is unset/zero.
_LEADER_TEXT_H = 1.6


def geometry_bounds(scene: Scene) -> tuple[float, float, float, float] | None:
    """Model-space bbox of the **drawing** — points and boundaries, nothing else.

    The rule the whole paper-space arrangement rests on: *text never enters the drawing's
    bbox*. A bbox that grows on lettering makes the drawing's scale a function of how much
    prose is attached to it, which is how a 40" junction cut ended up at 1/8" = 1'-0" on a
    card whose right half was notes. Annotation is placed **into** a frame the geometry
    chose; it does not get a vote on what that frame is.

    Paper-space nodes are skipped for the same reason — they are not in this coordinate
    system at all.
    """
    us: list[float] = []
    zs: list[float] = []
    for node in scene.nodes:
        if getattr(node, "space", "model") != "model":
            continue
        points = getattr(node, "points", None) or getattr(node, "boundary", None)
        if points:
            us.extend(p[0] for p in points)
            zs.extend(p[1] for p in points)
    if not us or not zs:
        return None
    return min(us), min(zs), max(us), max(zs)


def _scene_bounds(scene: Scene) -> tuple[float, float, float, float] | None:
    """Model-space bbox including the room lettering occupies — the **frameless** fit.

    With no paper decided, the figure is fitted to the content, and text placed by its
    anchor would be cropped off the edge unless the fit allows for its width. Wrong for a
    framed scene, which is why this survives beside :func:`geometry_bounds` rather than
    being repaired.
    """
    us: list[float] = []
    zs: list[float] = []
    for node in scene.nodes:
        points = getattr(node, "points", None) or getattr(node, "boundary", None)
        if points:
            us.extend(p[0] for p in points)
            zs.extend(p[1] for p in points)
        elif isinstance(node, (Text, Leader)):
            content = node.content if isinstance(node, Text) else node.text
            height = node.height or _LEADER_TEXT_H
            anchor = node.anchor if isinstance(node, Text) else node.at
            if not isinstance(anchor, tuple):
                continue
            width = max(len(line) for line in content.split("\n")) * height * CHAR_ASPECT
            lines = content.count("\n") + 1
            align = (_leader_align(node) if isinstance(node, Leader)
                     else getattr(node, "align", "left"))
            u0 = {"left": anchor[0], "center": anchor[0] - width / 2,
                  "right": anchor[0] - width}[align]
            us.extend((u0, u0 + width))
            zs.extend((anchor[1] - height * lines, anchor[1] + height * lines))
    if not us or not zs:
        return None
    return min(us), min(zs), max(us), max(zs)




def _leader_align(node: Leader) -> str:
    """Which way a leader's note text runs: away from the thing it points at.

    A note left of its target must grow leftward (right-aligned) or the lettering runs
    back across the leader line into the drawing — the layer-label ladder's strikethrough
    smear. ``at``/``to`` are plain points, so the side decides.
    """
    to = node.to if isinstance(node.to, tuple) else None
    if to is not None and node.at[0] < to[0]:
        return "right"
    return "left"
_MAX_FIG = (14.0, 11.0)
_MIN_FIG = (5.0, 4.0)



@dataclass(frozen=True)
class Underlay:
    """A reference raster drawn *under* a scene, placed in metres in the model frame.

    The pipeline's own ``ReferenceUnderlay`` (``checks/registry.py``) is preferences data —
    a house-relative path plus a storey tag. This is the resolved, drawable form: an
    absolute image and a rectangle. Keeping them separate is what lets the drawing layer
    stay independent of the checks package.

    ``origin_*`` is the image's SW corner; the image's top row is north, so it is drawn
    with matplotlib's default ``origin="upper"`` over the extent.
    """

    image_path: Path
    origin_x_m: float
    origin_y_m: float
    width_m: float
    height_m: float
    opacity: float = 0.30
    storey: str | None = None


def _draw_underlays(ax: object, underlays) -> None:
    """Place each reference raster behind the drawing. Scene space is inches."""
    import matplotlib.image as mpimg

    for item in underlays:
        path = Path(item.image_path)
        if not path.is_file():  # a missing reference must not break the snapshot
            continue
        x0 = item.origin_x_m / M_PER_IN
        y0 = item.origin_y_m / M_PER_IN
        ax.imshow(mpimg.imread(str(path)),
                  extent=(x0, x0 + item.width_m / M_PER_IN,
                          y0, y0 + item.height_m / M_PER_IN),
                  alpha=item.opacity, zorder=-10, interpolation="bilinear")


# Notes panel proportions, from the reference detail scripts (roof_wall_eave_detail_ifc.py:
# gridspec width_ratios=[2.9, 1.1]). The panel never drops below the width _NOTES_WRAP
# monospace characters need at _NOTES_PT points, so a small detail still prints legible notes.
_NOTES_RATIO = 1.1 / 2.9
_NOTES_PT = NOTES_PT
_NOTES_WRAP = 58
_NOTES_MIN_W = _NOTES_WRAP * _NOTES_PT * CHAR_ASPECT / 72.0 + 0.6  # inches


def _rewrap_notes(lines) -> list[str]:
    """``_wrap_notes`` at the frameless path's own fixed column width."""
    return _wrap_notes(lines, _NOTES_WRAP)


def _wrap_notes(lines, columns: int) -> list[str]:
    """Wrap ``Scene.notes`` to a print column of ``columns`` characters.

    ``Scene.notes`` is *logical* lines — one string per bullet or paragraph (→
    ``details._load_markdown_notes``). Wrapping happens here, once, at the width actually
    being printed into. Bullets keep a hanging indent so a wrapped continuation lines up
    under its own text rather than under the bullet.
    """
    import textwrap

    wrapped: list[str] = []
    for line in lines:
        if line.startswith("• "):
            wrapped.extend(textwrap.wrap(line, width=columns,
                                         subsequent_indent="  ") or [line])
        else:
            wrapped.extend(textwrap.wrap(line, width=columns) or [line])
    return wrapped


def _framed_fig(scene: Scene, title: str | None, underlays=(),
                tag: bool = True) -> tuple[object, object]:
    """Lay the scene onto the paper it chose — the card path.

    The inversion. ``_fig`` below sizes the figure from the *content*, so the drawn scale is
    whatever fell out of how much there was to draw (lettering included). Here the sheet is
    fixed, the viewport is fixed, and the axis limits come from the frame's centre and its
    chosen scale — so the drawing prints at 1-1/2" = 1'-0" because that is what it says, and
    a note column of any length cannot touch it.

    ``fig.tight_layout()`` is deliberately absent: it re-fits axes to their contents, which
    is the other half of the bug, and it is meaningless once the layout is authored in paper
    inches.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    frame = scene.frame
    assert frame is not None
    paper_w, paper_h = frame.paper
    fig = plt.figure(figsize=frame.paper)
    vx, vy, vw, vh = frame.viewport
    ax = fig.add_axes([vx / paper_w, vy / paper_h, vw / paper_w, vh / paper_h])
    ax.set_aspect("equal")
    ax.axis("off")
    tagger = ArtistTagger(ax) if tag else NullTagger()
    if underlays:
        _draw_underlays(ax, underlays)
        tagger.claim(UNDERLAY)
    model_nodes = tuple(n for n in scene.nodes if getattr(n, "space", "model") == "model")
    paper_nodes = tuple(n for n in scene.nodes if getattr(n, "space", "model") == "paper")
    scaled_text = _render_nodes(ax, scene.model_copy(update={"nodes": model_nodes}), tagger)

    # Model inches across the viewport at the chosen scale (paper inches per model foot).
    half_u = vw * 12.0 / frame.scale / 2.0
    half_z = vh * 12.0 / frame.scale / 2.0
    ax.set_xlim(frame.center[0] - half_u, frame.center[0] + half_u)
    ax.set_ylim(frame.center[1] - half_z, frame.center[1] + half_z)

    if paper_nodes:
        # A second axes over the whole sheet, in paper inches. Nothing about it moves when
        # the drawing's scale changes — that is what "paper space" means, and it is why the
        # title block and legend can no longer be pushed around by the cut.
        ax_paper = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=5)
        ax_paper.set_aspect("equal")
        ax_paper.axis("off")
        ax_paper.set_xlim(0.0, paper_w)
        ax_paper.set_ylim(0.0, paper_h)
        ax_paper.patch.set_alpha(0.0)
        tagger.attach(ax_paper)
        _apply_text_scale(
            fig, ax_paper,
            _render_nodes(ax_paper, scene.model_copy(update={"nodes": paper_nodes}), tagger))

    notes_band = frame.bands.get("notes")
    if scene.notes and notes_band is not None:
        pages = note_pages(scene.notes, notes_band)
        _draw_notes_band(fig, frame, pages[0], notes_band)
        if len(pages) > 1:
            # A reader holding one sheet cannot tell a note column that ended from one that
            # ran out of paper. Pagination without a pointer to the next sheet reads exactly
            # like the truncation it replaced, so the card says so, in the band's own margin
            # rather than inside the column (which would cost a line of the notes to say it).
            nx, ny, _nw, _nh = notes_band
            fig.text(nx / paper_w, (ny - 0.20) / paper_h,
                     "notes continue on sheet 2 →", fontsize=NOTES_PT - 1.5,
                     family="monospace", va="top", ha="left", color="#555")
    title_band = frame.bands.get("title")
    if title and title_band is not None and not any(
            getattr(n, "space", "model") == "paper"
            and _in_band(getattr(n, "anchor", None), title_band) for n in paper_nodes):
        # Only when the scene has not brought a title block of its own. A card that has
        # one says more than "detail · <key>", and printing both overprints the two.
        tx, ty, _tw, th = title_band
        fig.text(tx / paper_w, (ty + th * 0.5) / paper_h, title,
                 fontsize=9, family="monospace", va="center", ha="left")
    if vw > 0.5 and vh > 0.5:
        # Off the viewport's own right edge, so it needs no knowledge of the card's margins
        # — importing detail_card here would close a cycle (it reads sheet_writer's scale
        # ladder, and sheet_writer reads this module). A notes-continuation page has a
        # degenerate viewport and no drawing, so it gets no scale label: labelling a sheet
        # with no geometry on it is a claim about nothing.
        fig.text((vx + vw) / paper_w, (vy - 0.16) / paper_h, frame.scale_label,
                 fontsize=7, family="monospace", ha="right", va="top", color="#555")
    _apply_text_scale(fig, ax, scaled_text)
    return fig, tagger


def _in_band(anchor, band) -> bool:
    if not isinstance(anchor, tuple):
        return False
    x, y, w, h = band
    return x - 0.01 <= anchor[0] <= x + w + 0.01 and y - 0.01 <= anchor[1] <= y + h + 0.01


#: Air between two note columns on the same band, paper inches.
NOTES_COLUMN_GAP_IN = 0.25
#: The column width a notes band is divided into — the same 3.4" ``sheet_writer`` reserves,
#: because a note column that varies per drawing is worse than one that does not.
NOTES_COLUMN_W_IN = 3.4


def _band_grid(band) -> tuple[int, float, int]:
    """``(columns, column_width_in, rows_per_column)`` for a notes band."""
    _x, _y, w, h = band
    columns = max(1, int((w + NOTES_COLUMN_GAP_IN)
                         / (NOTES_COLUMN_W_IN + NOTES_COLUMN_GAP_IN)))
    col_w = (w - (columns - 1) * NOTES_COLUMN_GAP_IN) / columns
    rows = max(1, int(h * 72.0 / (NOTES_PT * LINE_SPACING)))
    return columns, col_w, rows


def note_pages(notes, band, later_band=None) -> list[list[list[str]]]:
    """Split ``Scene.notes`` into pages of columns of wrapped lines. Never truncate.

    With the lettering fixed by definition, overflow has exactly two honest outcomes:
    shrink the type until nobody can read it, or print another page. The old behaviour was a
    third — silently drop the tail — and dropping the tail of a permit set's construction
    notes is a defect, not a layout. Catlin's eave is a live two-page case.

    ``notes`` is *logical* lines (one string per bullet), and pages break **between** them:
    a bullet is never split across a page, and every page re-wraps to its own band, so a
    continuation sheet with a wider band gets wider lines rather than the first page's.
    That is only possible because wrapping happens here, once, and not in the note loader.
    """
    import textwrap

    remaining = [line for line in notes]
    pages: list[list[list[str]]] = []
    while remaining:
        target = band if not pages or later_band is None else later_band
        columns, col_w, rows = _band_grid(target)
        capacity = columns * rows
        wrap_at = wrap_columns_for(col_w, NOTES_PT)
        taken: list[str] = []
        lines: list[str] = []
        for logical in remaining:
            piece = _wrap_one(logical, wrap_at, textwrap)
            if lines and len(lines) + len(piece) > capacity:
                break
            lines.extend(piece)
            taken.append(logical)
        remaining = remaining[len(taken):]
        pages.append([lines[i:i + rows] for i in range(0, len(lines), rows)] or [[]])
    return pages


def _wrap_one(line: str, columns: int, textwrap) -> list[str]:
    indent = "  " if line.startswith("• ") else ""
    return textwrap.wrap(line, width=columns, subsequent_indent=indent) or [line]


def _draw_notes_band(fig, frame, columns_of_lines, band) -> None:
    paper_w, paper_h = frame.paper
    x, y, _w, h = band
    _columns, col_w, _rows = _band_grid(band)
    for index, lines in enumerate(columns_of_lines):
        cx = x + index * (col_w + NOTES_COLUMN_GAP_IN)
        fig.text(cx / paper_w, (y + h) / paper_h, "\n".join(lines),
                 fontsize=NOTES_PT, family="monospace", va="top", ha="left",
                 color="#222", linespacing=LINE_SPACING)


def _fig(scene: Scene, title: str | None, underlays=(),
         tag: bool = True) -> tuple[object, object]:
    """Fit the figure to its content — the frameless path, for a scene with no paper.

    Every plan, elevation and schedule still comes through here. A detail that has chosen a
    card goes to :func:`_framed_fig` instead.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if scene.frame is not None:
        return _framed_fig(scene, title, underlays, tag)

    bounds = _scene_bounds(scene)
    figsize = (11.0, 8.5)
    if bounds is not None:
        u0, z0, u1, z1 = bounds
        span_u, span_z = max(u1 - u0, 1e-6), max(z1 - z0, 1e-6)
        # Fit the drawing's own aspect inside the sheet envelope, so a tall detail is
        # rendered tall rather than stranded in the middle of a landscape page.
        scale = min(_MAX_FIG[0] / span_u, _MAX_FIG[1] / span_z)
        figsize = (max(_MIN_FIG[0], span_u * scale), max(_MIN_FIG[1], span_z * scale))

    if scene.notes:
        # Notes live outside the scene's coordinate space (→ scene.py Scene.notes): they
        # get their own axes at a FIXED point size, and the figure widens by the panel so
        # the drawing region keeps its computed size — note length cannot change the
        # drawing's scale, and drawing size cannot shrink the lettering.
        notes_w = max(figsize[0] * _NOTES_RATIO, _NOTES_MIN_W)
        fig = plt.figure(figsize=(figsize[0] + notes_w, figsize[1]))
        gs = fig.add_gridspec(1, 2, width_ratios=[figsize[0], notes_w], wspace=0.06)
        ax = fig.add_subplot(gs[0, 0])
        ax_notes = fig.add_subplot(gs[0, 1])
        ax_notes.axis("off")
        ax_notes.text(0.0, 1.0, "\n".join(_rewrap_notes(scene.notes)),
                      transform=ax_notes.transAxes, fontsize=_NOTES_PT,
                      family="monospace", va="top", ha="left", color="#222")
    else:
        fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect("equal")
    ax.axis("off")
    # Created after the notes panel above, so the notes axes' lettering is never claimed for
    # a drawing layer: it is chrome around the drawing, not part of it.
    tagger = ArtistTagger(ax) if tag else NullTagger()
    if underlays:
        _draw_underlays(ax, underlays)
        tagger.claim(UNDERLAY)
    scaled_text = _render_nodes(ax, scene, tagger)
    if title:
        ax.set_title(title, fontsize=9, family="monospace", loc="left")
        tagger.discard()
    if bounds is not None:
        u0, z0, u1, z1 = bounds
        pad = max(u1 - u0, z1 - z0) * 0.02
        ax.set_xlim(u0 - pad, u1 + pad)
        ax.set_ylim(z0 - pad, z1 + pad)
    else:
        ax.autoscale_view()
    fig.tight_layout()
    _apply_text_scale(fig, ax, scaled_text)
    return fig, tagger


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
        size = height_pt if height_pt is not None else height * points_per_unit
        artist.set_fontsize(max(MIN_PT, size))


#: The thinnest a band outline is ever allowed to get. Below this a stroke stops being a
#: line and starts being a smudge, and a band drawn as a smudge is no clearer than a band
#: drawn as a bar.
_HAIRLINE_PT = 0.15

#: Points per millimetre — the **one** conversion between the IR's lineweights and this
#: writer's pens, and the reason a builder's 0.18 / 0.25 / 0.35 / 0.5 / 0.7 finally means
#: something on screen and on paper.
#:
#: ``Polyline.lineweight`` is millimetres: that is the DXF convention, and ``dxf_writer``
#: writes it straight out as 1/100 mm. ``_LAYER_STYLE`` above is printed **points** at final
#: scale. A point is 1/72", a millimetre is 1/25.4", so the conversion is arithmetic and
#: there is nothing here to tune — an 0.35 mm line in the IR is the 0.35 mm line a plotter
#: draws from the DXF of the same scene. That is the point: the two writers now agree about
#: weight the way they already agree about geometry and linetype.
#:
#: It belongs beside ``typography.model_in_per_pt`` — it is the third of that family of
#: model-space/paper-space conversions, and that module's own doctrine ("a constant that
#: three modules have to agree on is not three constants") says where it goes. It is here
#: only because ``typography.py`` is owned by nobody this round; move it when that changes.
_PT_PER_MM = 72.0 / 25.4


def _is_convex(points: Sequence[Pt]) -> bool:
    """Whether the ring turns the same way at every vertex."""
    sign = 0
    n = len(points)
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = points[i], points[(i + 1) % n], points[(i + 2) % n]
        cross = (x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)
        if abs(cross) < 1e-12:
            continue
        turn = 1 if cross > 0 else -1
        if sign and turn != sign:
            return False
        sign = turn
    return True


def _caliper_width_in(points: Sequence[Pt]) -> float:
    """Rotating calipers, one turn — **exact, and only for a convex ring.**

    The narrowest direction across a convex band is always perpendicular to one of its own
    edges, so projecting every vertex onto each edge normal and keeping the smallest spread
    is the answer. On a *non*-convex ring it is not merely approximate, it is wrong in the
    dangerous direction: for an L-shaped flashing profile every edge normal projects the
    whole shape, so a 1/2" leg reports as the 3-1/2" reach of the leg it turns off — which
    is why :func:`_min_printed_width_pt` does not call this on one.
    """
    best = float("inf")
    n = len(points)
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        length = (dx * dx + dy * dy) ** 0.5
        if length < 1e-9:
            continue
        nx, ny = -dy / length, dx / length
        spread = [px * nx + py * ny for (px, py) in points]
        best = min(best, max(spread) - min(spread))
    return 0.0 if best == float("inf") else best


def _strip_width_in(points: Sequence[Pt]) -> float:
    """Twice the area over the perimeter — the mean width of a strip of constant thickness.

    The measure for the shapes calipers cannot read: a flashing profile is a *thickened
    polyline*, an L or a Z or a five-leg step, and what "how wide is this band" means for one
    is the thickness of its legs. For a strip of thickness ``t`` whose legs total ``L``, the
    area is ``t·L`` and the perimeter is ``2L``, so ``2A/P`` returns ``t`` — near exactly for
    the long thin profiles this is reached for, and low rather than high for a stubby one,
    which is the safe way to be wrong: it thins the stroke instead of letting it swallow the
    band.
    """
    n = len(points)
    twice_area = 0.0
    perimeter = 0.0
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        twice_area += x0 * y1 - x1 * y0
        perimeter += ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if perimeter < 1e-9:
        return 0.0
    return abs(twice_area) / perimeter


def _min_printed_width_pt(points: Sequence[Pt], scale: float) -> float:
    """The narrowest dimension of a closed band, in printed points on a sheet at ``scale``.

    Two measures, because one ring vocabulary covers two shapes. A **layer band** is convex —
    a rectangle, or a rectangle with a sloped top — and rotating calipers answers it exactly.
    A **detail component** is a thickened polyline and is not convex; calipers reads a 1/2"
    flashing leg as the 3-1/2" span of the leg it turns off, so the cap never fired on the one
    family of shapes drawn with the heaviest line in the drawing. Every apron, drip edge, sill
    pan, L- and Z-flashing on the sheet had its own fill painted out by its own outline.
    """
    width_in = (_caliper_width_in(points) if _is_convex(points)
                else _strip_width_in(points))
    return width_in * paper_in_per_model_in(scale) * 72.0


def _band_linewidth(points: Sequence[Pt], lw: float, scale: float | None) -> float:
    """Cap a cut band's outline at half its own printed width.

    **A band's outline may never be thicker than the band.** The roof taught this one: at
    3/4" = 1'-0" the A-ROOF stroke is 1.2 pt and the ventilated mat is 1.1 pt of printed
    thickness, so the two edge strokes met in the middle and the mat, the underlayment and
    the drip below them came out as one navy smear where the drawing's whole job was to say
    which sheet lies on which. This is a paper-space rule and needs a sheet to be true
    against, so a frameless scene is left alone: without a chosen scale there is no printed
    width to compare a stroke to.
    """
    if scale is None or len(points) < 3:
        return lw
    width_pt = _min_printed_width_pt(points, scale)
    if width_pt <= 0.0:
        return lw
    return max(_HAIRLINE_PT, min(lw, width_pt * 0.5))


def _stroke_pt(node: Polyline) -> tuple[str, float]:
    """A polyline's ink and printed weight: **its own lineweight when it set one, the
    layer's default otherwise.**

    A drawing with one weight per layer cannot say which of two things on the same layer is
    nearer, and that is the whole vocabulary a hidden-line elevation, a plan poché and a
    detail depend on — so a node's own weight, when set, must win over the layer default
    instead of being thrown away in favour of ``_LAYER_STYLE[layer]``.

    A layer whose default weight is ``0.0`` is a layer that is **not stroked** — ``A-AREA-IDEN``
    carries room identification, not linework — and stays unstroked whatever a node asks for.
    That entry is a suppression, not a thin pen.
    """
    color, layer_pt = _LAYER_STYLE.get(node.layer, ("#333", 0.6))
    if layer_pt <= 0.0:
        return color, 0.0
    if "lineweight" not in node.model_fields_set:
        return color, layer_pt
    return color, node.lineweight * _PT_PER_MM


#: The AIA layers a wall's own cut sandwich is filed on — ``_shared.FUNCTION_LAYER`` and
#: ``palette.aia_layer``, which are the same table read from two sides: structure, sheathing,
#: cladding and furring on ``A-WALL``, finish on ``A-WALL-FINI``, insulation on
#: ``A-WALL-INSU``, membrane and air gap on ``A-WALL-PATT``.
_POCHE_LAYERS = frozenset({"A-WALL", "A-WALL-FINI", "A-WALL-INSU", "A-WALL-PATT"})

#: The scale at or below which a wall prints as one poché instead of as its layer stack
#: (→ 20 §143's never-built per-sheet ``simplified_poche``). **1/4" = 1'-0" and smaller.**
#:
#: The arithmetic first: at 1/4" a 1/2" gypsum finish layer is 0.75 printed points wide and
#: ``A-WALL-FINI``'s own 0.6 pt stroke is drawn twice across it, so the band is narrower than
#: its own outline — the "layer" is two touching lines and whatever it was meant to say is
#: gone before the ink is dry. Catlin's truss wall stacks EIGHT of those inside 12-1/4", with
#: batt/osb/lumber hatch between them.
#:
#: The line is drawn at 1/4" and not at 3/8", where the same arithmetic still holds (1.13 pt
#: of band against 1.2 pt of stroke), because **3/8" is where catlin's eight
#: foundation-to-wall detail cards land**, and a detail card is precisely the drawing whose
#: subject IS the stack. A rule that collapses the drawing made to show the layers has
#: mistaken its own scope. Detail scales keep everything; plans get the poché.
_POCHE_MAX_SCALE = 0.25

#: The poché's own fill. Light, because a plan poché is read *through* — the dimension
#: strings, door swings and fixtures that land on a wall have to stay legible over it.
_POCHE_FILL = "#dcd7cd"


def _ring_ccw(points: Sequence[Pt]) -> list[Pt]:
    """``points`` wound counter-clockwise — the shoelace sign, nothing more.

    The compound path below is filled with matplotlib's nonzero winding rule, so two rings
    of *opposite* orientation cancel where they overlap: a junction polygon lying over a
    wall band would punch a hole in the poché instead of merging into it. Normalising every
    ring to one direction is what makes "fill them all" mean union.
    """
    twice_area = 0.0
    count = len(points)
    for index in range(count):
        (x0, y0), (x1, y1) = points[index], points[(index + 1) % count]
        twice_area += x0 * y1 - x1 * y0
    return list(points) if twice_area >= 0.0 else list(reversed(points))


class _WallPoche:
    """A scene's wall sandwiches, collected and printed as one figure rather than as layers.

    Collapsing is a *writer* decision and belongs here: the IR still carries every layer, the
    DXF still exports every layer on its own AIA layer for a reader who wants to switch them
    on, and the same scene drawn at 3/4" still prints the full stack. What changes is what a
    1/4" sheet spends ink on.

    **The union without a geometry library.** The rings are drawn twice into one compound
    path: once stroked at double weight, then once filled on top of that stroke. The fill
    covers every edge interior to the union — an interface between two abutting layers is
    inside the poché, so it disappears — and covers exactly the inner half of the outline on
    the boundary, which is why the stroke is doubled to arrive at the weight asked for. One
    path, one fill operation, so there are no seams between the bands either.
    """

    def __init__(self, ax: object) -> None:
        self._ax = ax
        self._rings: list[list[Pt]] = []
        self._ink, self._weight = _LAYER_STYLE["A-WALL"]

    def absorbs(self, node: IRNode) -> bool:
        """True when ``node`` is part of a wall sandwich and has been taken for the poché.

        A ``Hatch`` on one of these layers *is* the wall pattern — the batt/osb/lumber
        stipple inside the sandwich — so it is swallowed and never drawn. An **open**
        polyline on a wall layer is not a band and is left alone: it is a line somebody drew
        across a wall, and the poché has nothing to say about it.
        """
        if node.layer not in _POCHE_LAYERS or getattr(node, "space", "model") != "model":
            return False
        if isinstance(node, Hatch):
            return len(node.boundary) >= 3
        if not isinstance(node, Polyline) or not node.closed or len(node.points) < 3:
            return False
        self._rings.append(_ring_ccw(node.points))
        return True

    def draw(self) -> None:
        from matplotlib.patches import PathPatch
        from matplotlib.path import Path as MplPath

        if not self._rings:
            return
        verts: list[Pt] = []
        codes: list[int] = []
        for ring in self._rings:
            verts.extend(ring)
            verts.append(ring[0])
            codes.append(int(MplPath.MOVETO))
            codes.extend([int(MplPath.LINETO)] * (len(ring) - 1))
            codes.append(int(MplPath.CLOSEPOLY))
        path = MplPath(verts, codes)
        self._ax.add_patch(PathPatch(path, facecolor="none", edgecolor=self._ink,
                                     linewidth=self._weight * 2.0, zorder=0.80))
        self._ax.add_patch(PathPatch(path, facecolor=_POCHE_FILL, edgecolor="none",
                                     linewidth=0.0, zorder=0.85))


#: ``floorplan.build_floorplan``'s scene name (``plan-<storey>``) — the architectural floor
#: plan, and the only drawing the poché applies to.
#:
#: A per-sheet toggle was the → 20 §143 sketch, and a writer has no sheet: what it is handed
#: is a :class:`Scene`, so the scene's own name is the only place the sheet's identity
#: survives. Sniffing a name is a weak signal and this one is picked to be *narrow* rather
#: than clever — every other scene that carries a wall sandwich is a drawing whose subject IS
#: the sandwich. Measured on catlin's permit set: the four exterior elevations (``A-201``…,
#: 1/8"), the building section (``A-301``, 3/16"), the typical exterior wall section
#: (``A-403``, 3/16") and six detail cards (``A-408``/``409``/``411``/``424``/``439``/``440``,
#: 1/4") all sit at or under ``_POCHE_MAX_SCALE`` and all must keep every layer they draw. A
#: scale test alone would have flattened all twelve.
#:
#: The trade plans need no entry: ``_shared.emit_ghost_walls`` already draws their walls as a
#: single 0.15 mm outline on ``A-WALL-BELW``, which is this same collapse arrived at from the
#: other direction.
_PLAN_SCENE_PREFIX = "plan-"


def _poche_for(scene: Scene, ax: object) -> _WallPoche | None:
    """A :class:`_WallPoche` when this scene is a floor plan at plan scale, else ``None``.

    Two conditions and neither is optional. **A floor plan** (``_PLAN_SCENE_PREFIX``) — see
    there for why the other twelve small-scale sandwich drawings on the set must not be
    touched. **And a chosen scale at or below** ``_POCHE_MAX_SCALE``: a frameless scene has no
    paper, therefore no printed width to judge a band against, so it falls through to
    unpoché'd rendering.
    """
    if scene.frame is None or scene.frame.scale > _POCHE_MAX_SCALE:
        return None
    if not scene.name.startswith(_PLAN_SCENE_PREFIX):
        return None
    return _WallPoche(ax)


def _render_nodes(ax: object, scene: Scene, tagger: ArtistTagger | None = None) -> None:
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
                ax.text(node.anchor[0], node.anchor[1], node.content,
                        ha=ha, va="center", rotation=node.rotation, rotation_mode="anchor",
                        family="monospace",
                        color="#222"),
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
                        arrowprops=dict(arrowstyle="-|>", color="#333", lw=0.8,
                                        mutation_scale=7, shrinkA=0.0, shrinkB=0.0))
            scaled_text.append((
                ax.text(node.at[0], node.at[1], node.text, family="monospace",
                        ha=_leader_align(node), va="center", color="#222",
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.75,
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


def _draw_dimension(ax: object, node: ArchDimension) -> None:
    """Dimension line, arrows and string: text ABOVE a horizontal line, LEFT of a vertical one.

    That is the aligned-text convention — every string reads from the bottom or the right
    of the sheet. The gap is in points, so it is the same on paper at every scale. A string
    with ``text_along`` sits outside its extension lines, and the line runs out to it.
    """
    dx, dy = node.p1[0] - node.p0[0], node.p1[1] - node.p0[1]
    dist_in = math.hypot(dx, dy)
    label = node.text or _feet_inches(dist_in)
    size = max(MIN_PT, node.height_pt)
    # Dimensions land on the geometry they measure, which in a detail is solid hatch —
    # a translucent backing keeps the figure legible without masking the linework.
    backing = dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.6)
    style = dict(fontsize=size, family="monospace", color=_DIM_COLOR, bbox=backing,
                 textcoords="offset points")
    vertical = abs(dx) < abs(dy)
    if vertical:
        x = node.p0[0] + node.offset
        lo, hi = sorted((node.p0[1], node.p1[1]))
        ax.annotate("", xy=(x, node.p1[1]), xytext=(x, node.p0[1]),
                    arrowprops=dict(arrowstyle="<->", color=_DIM_COLOR, lw=0.6))
        at = (x, (lo + hi) / 2 + node.text_along)
        ax.annotate(label, xy=at, xytext=(-DODGE_GAP_PT, 0), rotation=90,
                    ha="right", va="center", **style)
        if node.text_along:
            ax.plot((x, x), (hi if node.text_along > 0 else lo, at[1]),
                    color=_DIM_COLOR, lw=0.4)
    else:
        y = node.p0[1] + node.offset
        lo, hi = sorted((node.p0[0], node.p1[0]))
        ax.annotate("", xy=(node.p1[0], y), xytext=(node.p0[0], y),
                    arrowprops=dict(arrowstyle="<->", color=_DIM_COLOR, lw=0.6))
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


def write_pdf(scene: Scene, path: Path, title: str | None = None) -> Path:
    # tag=False: the PDF is the deliverable, and it stacks exactly as it always has.
    fig, _ = _fig(scene, title or scene.name, tag=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="pdf")
    _close(fig)
    return path


#: Padding around a frameless figure's content, in inches. Was an inline ``pad_inches``;
#: named because the pinned-bbox path has to apply it itself (see :func:`save_box`).
FRAMELESS_PAD_IN = 0.1


def figure_for(scene: Scene, title: str | None = None, underlays=()):
    """The drawn figure plus the review-layer provenance of everything on it.

    The seam the PSD writer needs: it renders the same figure once per review layer by
    toggling artist visibility, which only works if it is handed the *one* figure the PNG
    would have come from rather than building its own.
    """
    return _fig(scene, title or scene.name, underlays)


def save_box(fig, scene: Scene) -> tuple[object | None, float]:
    """``(bbox_inches for savefig, longest edge in inches)`` for this figure.

    A framed scene has chosen its paper and saves it whole. A frameless one is fitted to its
    content, and the fit is **pinned here, once**: ``bbox_inches="tight"`` recomputes the
    crop from whatever is *visible* at save time, so a PSD's per-layer passes — each with
    most of the drawing hidden — would every one of them come out a different size and
    none of them aligned. Pinning the box costs nothing on the single-pass PNG path and is
    the whole reason the layered one lines up.
    """
    if scene.frame is not None:
        w, h = fig.get_size_inches()
        return None, max(w, h)
    bbox = fig.get_tightbbox(fig.canvas.get_renderer()).padded(FRAMELESS_PAD_IN)
    return bbox, max(bbox.width, bbox.height)


def dpi_for_long_edge(long_edge_px: int, long_in: float) -> float:
    """The dpi that lands a figure ``long_in`` inches across on ``long_edge_px`` pixels."""
    if long_in <= 0.0:
        raise ValueError("cannot size a figure with no extent")
    return long_edge_px / long_in


def write_raster(scene: Scene, path: Path, title: str | None = None, dpi: int = 110,
                 underlays=(), long_edge: int | None = None) -> Path:
    """Render the scene to PNG or SVG (by suffix) — the ``haus render`` backend.

    ``underlays`` are ``Underlay`` rectangles drawn behind the linework. Only the agent-eyes
    snapshot takes them; ``write_pdf`` (the permit set) deliberately does not, because a
    survey drawing is reference material and must never print on a permit sheet.

    ``long_edge`` sizes the output by its longest side in pixels and wins over ``dpi``, which
    it has to: a frameless figure's inch size is a consequence of how much there was to
    draw, so asking for 110 dpi asks for an image whose size nobody chose. SVG has no
    resolution and ignores both — what it gets instead is :func:`regroup_svg`, which gathers
    its linework into named review layers a vector editor can switch off.
    """
    fig, _ = figure_for(scene, title, underlays)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".svg":
        import io

        buffer = io.StringIO()
        box, _ = save_box(fig, scene)
        fig.savefig(buffer, format="svg", bbox_inches=box, pad_inches=0.0)
        _close(fig)
        path.write_text(regroup_svg(buffer.getvalue()), encoding="utf-8")
        return path
    box, long_in = save_box(fig, scene)
    out_dpi = dpi_for_long_edge(long_edge, long_in) if long_edge else dpi
    fig.savefig(path, dpi=out_dpi, bbox_inches=box, pad_inches=0.0)
    _close(fig)
    return path


def _close(fig: object) -> None:
    import matplotlib.pyplot as plt

    plt.close(fig)  # type: ignore[arg-type]
