"""matplotlib writer for the 2D drawing IR — PDF sheet + headless raster (→ 20 §WP2.7).

The same IR that feeds the DXF writer renders here, so PDF and DXF agree by construction
(→ 20: "PDF and DXF of the same slice visibly agree"). This writer also backs ``haus render``
(→ 20 §Agent eyes) — it draws to PNG/SVG so Claude can *look* at the plan it just edited.
Neither writer computes geometry; placement math already happened IR-side.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from typehaus.emit.draw.artist_tags import ArtistTagger, NullTagger
from typehaus.emit.draw.node_render import (  # noqa: F401 — re-exported
    _apply_text_scale,
    _feet_inches,
    _render_nodes,
)
from typehaus.emit.draw.note_columns import (  # noqa: F401 — re-exported
    _NOTES_MIN_W,
    _NOTES_PT,
    _NOTES_RATIO,
    _draw_notes_band,
    _rewrap_notes,
    note_pages,
)
from typehaus.emit.draw.pen_styles import (  # noqa: F401 — re-exported
    _LAYER_STYLE,
    _LINETYPE_MPL,
    _MARKER_STYLE,
    _PT_PER_MM,
    SYMBOL_NAMES_WITH_DEDICATED_GLYPH,
    _band_linewidth,
    _is_convex,
    _min_printed_width_pt,
    _stroke_pt,
)
from typehaus.emit.draw.review_layers import UNDERLAY
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.scene_bounds import (  # noqa: F401 — re-exported
    _leader_align,
    _scene_bounds,
    geometry_bounds,
)
from typehaus.emit.draw.sheet_style import BODY, CAPTION, INK, text_kw
from typehaus.emit.draw.svg_layers import regroup_svg
from typehaus.emit.draw.typography import NOTES_PT
from typehaus.emit.draw.wall_poche import (  # noqa: F401 — re-exported
    _POCHE_MAX_SCALE,
    _poche_for,
    _ring_ccw,
)
from typehaus.quantities import M_PER_IN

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
                     "notes continue on sheet 2 →", va="top", ha="left",
                     **text_kw(CAPTION, fontsize=NOTES_PT - 1.5))
    title_band = frame.bands.get("title")
    if title and title_band is not None and not any(
            getattr(n, "space", "model") == "paper"
            and _in_band(getattr(n, "anchor", None), title_band) for n in paper_nodes):
        # Only when the scene has not brought a title block of its own. A card that has
        # one says more than "detail · <key>", and printing both overprints the two.
        tx, ty, _tw, th = title_band
        fig.text(tx / paper_w, (ty + th * 0.5) / paper_h, title,
                 va="center", ha="left", **text_kw(CAPTION, color=INK))
    if vw > 0.5 and vh > 0.5:
        # Off the viewport's own right edge, so it needs no knowledge of the card's margins
        # — importing detail_card here would close a cycle (it reads sheet_writer's scale
        # ladder, and sheet_writer reads this module). A notes-continuation page has a
        # degenerate viewport and no drawing, so it gets no scale label: labelling a sheet
        # with no geometry on it is a claim about nothing.
        fig.text((vx + vw) / paper_w, (vy - 0.16) / paper_h, frame.scale_label,
                 ha="right", va="top", **text_kw(CAPTION, fontsize=7))
    _apply_text_scale(fig, ax, scaled_text)
    return fig, tagger


def _in_band(anchor, band) -> bool:
    if not isinstance(anchor, tuple):
        return False
    x, y, w, h = band
    return x - 0.01 <= anchor[0] <= x + w + 0.01 and y - 0.01 <= anchor[1] <= y + h + 0.01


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
                      transform=ax_notes.transAxes, va="top", ha="left",
                      **text_kw(BODY, fontsize=_NOTES_PT))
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
        ax.set_title(title, loc="left", **text_kw(CAPTION, color=INK))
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
