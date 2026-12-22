"""Fixed-size sheet composer — paper presets, border + title block, TRUE printed scale.

``compose_sheet`` turns a drawing-IR :class:`Scene` into a real permit sheet: a fixed
paper size (11x17 ledger by default), a border, a title block, the drawing placed at an
exact architectural scale (the largest standard scale that fits the viewport), a graphic
scale bar, and an optional north arrow. ``sheet_chrome`` applies the same border + title
block to table pages that compose their own matplotlib figures.

The truth rule: the printed scale is the scale drawn at; when no standard scale
fits, the drawing is fit-to-page and labeled N.T.S.

``frame_for_scene`` is the same decision taken *ahead* of composing, so ``haus render
--paper`` can put a drawing on the same paper at the same true scale.

Rendering the IR stays in ``pdf_writer`` (imported read-only); this module only owns the
paper: where the viewport sits, what the data limits are, and what the chrome says. The
sizes themselves and the scale ladder live in ``paper.py`` and are re-exported here.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING

from typehaus.emit.draw.callouts import link_callouts
from typehaus.emit.draw.paper import (  # noqa: F401 — re-exported, see __all__
    ARCH_D,
    ARCH_SCALES,
    ENG_SCALES,
    FIT_LABEL,
    LEDGER,
    NTS_LABEL,
    PAPER_SUFFIX,
    PAPERS,
    PORTRAIT_LEDGER,
    fit_scale,
    paper_for,
    resolve_paper,
    scale_for_label,
    select_scale,
)
from typehaus.emit.draw.pdf_writer import (
    _apply_text_scale,
    _draw_underlays,
    _render_nodes,
)
from typehaus.emit.draw.review_layers import UNDERLAY
from typehaus.emit.draw.scene import Scene, Text
from typehaus.emit.draw.sheet_frame import (  # noqa: F401 — re-exported, see __all__
    current_paper,
    frame_for_scene,
    set_paper,
)
from typehaus.emit.draw.sheet_furniture import (
    _draw_north_arrow,
    _draw_notes_panel,
    _draw_scale_bar,
    _scene_note_lines,
)
from typehaus.emit.draw.sheet_geometry import (  # noqa: F401 — re-exported, see __all__
    PAD_IN,
    ReviewStamp,
    content_box,
    keep_out,
    set_review_stamp,
    stamp_box,
    table_box,
    viewport_box,
)
from typehaus.emit.draw.stamp_clear import clear_of, clear_with_one_of
from typehaus.emit.draw.table_page import (  # noqa: F401 — re-exported, see __all__
    schedule_sheet,
    section,
    sheet_chrome,
)
from typehaus.emit.draw.title_block import (  # noqa: F401 — re-exported, see __all__
    _ISSUE,
    _ISSUE_INK,
    _ISSUE_WARNING_INK,
    FOR_PLAN_CHECK,
    NOT_FOR_CONSTRUCTION,
    SealBlock,
    _draw_chrome,
    _issue_color,
    set_issue_status,
    set_seal_block,
)
from typehaus.emit.draw.view_caption import (
    Caption,
    caption_places,
    draw_caption,
    draw_caption_line,
)

if TYPE_CHECKING:  # pragma: no cover — SheetSpec lives in sheets.py (which imports us)
    from typehaus.resolve.model import ResolvedModel

# The paper presets and the scale ladder moved to ``paper.py``; they are re-exported here
# because "the sheet writer owns the paper" is how every caller (and every test) already
# spells it, and a module split is not a reason to churn their imports.
__all__ = [
    "ARCH_D", "ARCH_SCALES", "ENG_SCALES", "FIT_LABEL", "LEDGER", "NTS_LABEL", "PAPERS",
    "PAPER_SUFFIX", "PORTRAIT_LEDGER", "SealBlock", "compose_sheet", "content_box",
    "current_paper",
    "fit_scale", "frame_for_scene", "paper_for", "resolve_paper", "scale_for_label",
    "schedule_sheet", "section", "select_scale", "set_issue_status", "set_paper",
    "set_seal_block", "sheet_chrome", "viewport_box",
    "ReviewStamp", "keep_out", "set_review_stamp", "stamp_box", "table_box",
]

# The chrome — title block, issue stamp, seal cell — moved to ``title_block.py``; the names
# are re-exported because every caller and every test already spells them ``sheet_writer.x``
# (and ``_ISSUE``/``_issue_color`` are read straight off this module by the CLI's gate).

_LOG = logging.getLogger(__name__)


def compose_sheet(scene: Scene, spec: object, model: ResolvedModel,
                  size: tuple[float, float] | None = None, underlays=(), tagger=None):
    """Compose one Scene onto a fixed-size sheet at true printed scale.

    ``spec`` is duck-typed (``sheets.SheetSpec``): ``number``/``title`` are required,
    ``size``, ``north_arrow`` and a lone captioned ``views`` entry are honoured when present.
    Returns the Figure; the caller saves and closes it.

    ``underlays`` are reference rasters drawn behind the linework, and they exist for the
    ``haus render`` snapshot loop only — ``write_permit_set`` never passes any, because a
    survey drawing is reference material and must not print on a permit sheet
    (→ 30 §Scaled underlays).
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    size = size or getattr(spec, "size", None) or LEDGER
    fig = plt.figure(figsize=size)
    notes = _scene_note_lines(scene)
    view = viewport_box(size, notes_panel=bool(notes))
    ax = fig.add_axes([view[0] / size[0], view[1] / size[1],
                       view[2] / size[0], view[3] / size[1]])
    ax.axis("off")
    if tagger is not None:
        # The PSD path hands one in to learn which review layer every artist belongs to
        # (→ artist_tags). Nothing else about composing the sheet changes; the border, title
        # block and scale bar below are drawn after the nodes and stay unclaimed, which is
        # what puts them on the PSD's single opaque Background rather than on all fifteen.
        tagger.attach(ax)
    if underlays:
        _draw_underlays(ax, underlays)
        if tagger is not None:
            tagger.claim(UNDERLAY)

    # A scene that arrived with its own Frame keeps it — a detail card chose its paper
    # before it was cut, and re-choosing here would print one scale over a drawing laid
    # out at another. Everything else gets the same decision made now, from the same
    # viewport and the same ladder.
    #
    # THE FRAME IS DECIDED BEFORE THE NODES ARE DRAWN, and the order is load-bearing. Every
    # scale-dependent decision the writer makes — the plan poché, and ``_band_linewidth``'s
    # cap on a band's outline — reads ``scene.frame``, so with the frame computed *after*
    # ``_render_nodes`` the only scenes that ever saw a scale were the detail cards that
    # brought their own. Neither fired on a single plan, elevation or section sheet in the
    # permit set. The scene the nodes are drawn from therefore carries the frame.
    frame = scene.frame if scene.frame is not None else frame_for_scene(scene, size)
    if frame is not None and scene.frame is None:
        scene = scene.model_copy(update={"frame": frame})
    if frame is not None and scene.annotation_requests:
        from typehaus.emit.draw.annotation_scene import resolve_scene_annotations

        scene = resolve_scene_annotations(scene, frame)
        if scene.annotation_diagnostics:
            for diagnostic in scene.annotation_diagnostics:
                _LOG.warning(
                    "%s annotation %s: %s (%s)", spec.number, diagnostic.key,
                    diagnostic.reason, ", ".join(diagnostic.conflicts),
                )
    # A detail card's title/legend are PAPER nodes (card inches); this sheet has its own.
    scene = scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes if getattr(n, "space", "model") == "model")})
    view_of = _lone_view(spec)
    if view_of is not None:
        scene = without_titles(scene, view_of.scene_titles)
    caption, place = None, None
    if frame is not None:
        frame = frame.model_copy(update={"viewport": view})
        stamp = keep_out(size)
        if view_of is not None:
            caption = Caption(view_of.bubble, view_of.title, frame.scale_label, frame.scale)
            found = clear_with_one_of(scene, frame, stamp,
                                      caption_places(caption, size, view[0] + view[2]))
            # Tables stand beside the plan: it may not slide in under them for its caption.
            if found is not None and not (scene.paper_schedules and (
                    frame.center[0] - found[0].center[0]) * frame.scale / 12.0 > 0.35):
                frame, place = found
        if place is None and stamp is not None:
            frame, clear = clear_of(scene, frame, stamp)
            if not clear:
                _LOG.warning("%s: no position at %s keeps the drawing out of the review-stamp "
                             "space", getattr(spec, "number", ""), frame.scale_label)
        scene = scene.model_copy(update={"frame": frame})
    scaled_text = _render_nodes(ax, scene, tagger)
    scale_label = NTS_LABEL
    if frame is None:  # nothing measurable on the sheet — nothing to scale
        ax.set_aspect("equal")
        ax.autoscale_view()
    else:
        scale_label = frame.scale_label
        per_paper_in = 12.0 / frame.scale  # model inches per sheet inch — exact
        cu, cz = frame.center
        ax.set_xlim(cu - view[2] * per_paper_in / 2.0, cu + view[2] * per_paper_in / 2.0)
        ax.set_ylim(cz - view[3] * per_paper_in / 2.0, cz + view[3] * per_paper_in / 2.0)
        ax.set_aspect("equal", adjustable="box")
        link_callouts(getattr(spec, "number", ""), scene.nodes, frame, view)
        # The bar is drawn even under N.T.S., which is the one case it is indispensable:
        # a reader who cannot name the scale can still measure against a bar that was
        # plotted at the scale the drawing actually got.
        if caption is None:
            _draw_scale_bar(fig, frame.scale, scale_label, view, size)
        elif place is None:
            draw_caption_line(fig, caption, size, _lane_right(scene, spec, view))
        else:
            draw_caption(fig, caption, place[0], place[3] - PAD_IN, place[2] - place[0], size,
                         getattr(spec, "number", ""))
        record_scale(spec, view_of, scale_label)

    # Text artists default to clip_on=False; a label whose extent the bounds estimator
    # undershot would otherwise print across the border and title block.
    for artist in ax.texts:
        artist.set_clip_on(True)

    if getattr(spec, "north_arrow", False):
        _draw_north_arrow(fig, model, view, size)
    if notes:
        _draw_notes_panel(fig, notes, view, size)
    if scene.paper_schedules:
        from typehaus.emit.draw.schedules.paged_tables import draw_pieces

        draw_pieces(fig, scene.paper_schedules)
    if scene.schedules_continue:
        from typehaus.emit.draw.schedules.paged_tables import (
            continuation_number,
            draw_plan_continues,
        )

        draw_plan_continues(fig, size, continuation_number(getattr(spec, "number", ""), 1))
    _draw_chrome(fig, model, getattr(spec, "number", ""), getattr(spec, "title", ""),
                 scale_label, size)
    _apply_text_scale(fig, ax, scaled_text)
    return fig


def _lane_right(scene: Scene, spec: object, view) -> float:
    """Where the lane under a drawing ends: at the pointer to its companion sheet, if any."""
    right = view[0] + view[2]
    if scene.schedules_continue:
        from typehaus.emit.draw.schedules.paged_tables import continuation_number, continues_text
        from typehaus.emit.draw.sheet_style import BODY, text_width

        text = continues_text(continuation_number(getattr(spec, "number", ""), 1))
        right -= text_width(text, BODY) + 2 * PAD_IN
    return right


def _lone_view(spec: object):
    """The one drawing ``spec`` carries, or ``None`` for a bare snapshot."""
    views = getattr(spec, "views", ())
    return views[0] if len(views) == 1 and views[0].scene is not None else None


def without_titles(scene: Scene, titles: tuple[str, ...]) -> Scene:
    """``scene`` less the text its caption says."""
    if not titles:
        return scene
    return scene.model_copy(update={"nodes": tuple(
        n for n in scene.nodes if not (isinstance(n, Text) and n.content in titles))})


#: ``(sheet number, view id) -> scale label`` drawn, while a caller asks (the manifest).
_SCALES: ContextVar[dict[tuple[str, str], str] | None] = ContextVar("_SCALES", default=None)


@contextmanager
def recorded_scales() -> Iterator[dict[tuple[str, str], str]]:
    """The scale each view is drawn at in this block, read off the frames as they are drawn."""
    found: dict[tuple[str, str], str] = {}
    token = _SCALES.set(found)
    try:
        yield found
    finally:
        _SCALES.reset(token)


def record_scale(spec: object, view: object, label: str) -> None:
    found = _SCALES.get()
    if found is not None and view is not None:
        found[(getattr(spec, "number", ""), view.id)] = label  # type: ignore[attr-defined]
