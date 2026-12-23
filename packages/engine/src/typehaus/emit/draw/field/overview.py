"""The page ahead of a floor plan too big for one: that plan whole, cut into the parts the pages
after it draw. Each part names its page and opens it; each of those pages names this one.

The plan is solved again at the largest scale that fits (``floor_sheet.overview``).
"""

from __future__ import annotations

import logging
import math
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from shapely import box
from shapely.ops import linemerge

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet
from typehaus.emit.draw.field.tiles import FOOT, LEFT, RIGHT, TOP, Tile, beside
from typehaus.emit.draw.floor_sheet.canvas import HARD, Canvas
from typehaus.emit.draw.floor_sheet.overview import overview_canvas
from typehaus.emit.draw.floor_sheet.part import StoreyView, part_window, storey_views
from typehaus.emit.draw.floor_sheet.refs import MATCH
from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.pdf_navigation import add_link
from typehaus.emit.draw.print_report import hold_issues, report, with_issues
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_geometry import Rect, content_box
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.sheet_style import (
    BODY,
    CUT_PEN,
    INK,
    SHEET_TITLE,
    text_kw,
    text_width,
)
from typehaus.emit.draw.view_caption import Caption
from typehaus.resolve.overlay import union_all

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

WORDS = "Whole plan, for finding your way. Build from the page named in each part."
NOT_HERE = "Not in this packet"
_WIDEST = "Packet page 888"
_TAG_IN = 0.56        #: a tag's height, its packet page under its page
_ONE_LINE_IN = 0.34   #: and without
_PAD_IN = 0.12
_STEP_IN = 0.15       #: between the places tried for one
_SAME_IN = 0.2        #: two edges this near are one
_FAR = 1e5


@dataclass(frozen=True)
class Zone:
    """One part of the plan: where on the overview's page, paper inches."""

    ahead: int     #: the page that draws it, this many after the overview
    rect: Rect
    tag: Rect


def with_overviews(sheet: FieldSheet, spec: SheetSpec, model: ResolvedModel) -> FieldSheet:
    """``sheet`` with an overview ahead of the pages of each floor plan that takes several."""
    for view in spec.views:
        if not view.id.startswith("plan.") or not hasattr(view.scene, "keywords"):
            continue
        drawn = [i for i, page in enumerate(sheet.pages)
                 if page.part is not None and page.part[0].id == view.id]
        if len(drawn) < 2:
            continue
        first, last = drawn[0], drawn[-1] + 1
        whole = _overview(sheet, sheet.pages[first:last], view, model)
        if whole is None:
            report(_LOG, "note", f"the whole plan, {view.title}", "too big for one page")
        else:
            sheet = replace(sheet, pages=(*sheet.pages[:first], whole, *(
                replace(page, back=back) for back, page in
                enumerate(sheet.pages[first:last], start=1)), *sheet.pages[last:]))
    return sheet


def whole_plan(sheet: FieldSheet, index: int) -> tuple[str, str]:
    """What the strip of page ``index`` says of the whole plan, and the page that opens."""
    page = sheet.pages[index]
    if page.zones:
        return WORDS, ""
    if not page.back:
        return "", ""
    at = index - page.back
    return f"Whole plan: page {at + 1} of {len(sheet.pages)}", sheet.label(at)


# --------------------------------------------------------------------------------- its parts
def _reach(drawing: Drawing, tiles: Sequence[Tile], here: int, whole: Rect) -> Rect:
    """What a page draws of the plan, model inches: to its match lines, and past the drawing's
    own edges on to ``whole``'s."""
    one = tiles[here]
    out = [one.core[side] / drawing.per if _goes_on(drawing, one, tiles, side) else whole[side]
           for side in (LEFT, FOOT, RIGHT, TOP)]
    return (max(out[0], whole[0]), max(out[1], whole[1]),
            min(out[2], whole[2]), min(out[3], whole[3]))


def _goes_on(drawing: Drawing, one: Tile, tiles: Sequence[Tile], side: int) -> bool:
    """Whether the drawing runs past that side of ``one``, onto another page or none."""
    if beside(one, tiles, side):
        return True
    rest = list(one.core)
    rest[side], rest[(side + 2) % 4] = drawing.ink[side], one.core[side]
    deep = (rest[side] - rest[(side + 2) % 4]) * (1.0 if side >= 2 else -1.0)
    return deep > _SAME_IN and not drawing.empty((rest[0], rest[1], rest[2], rest[3]))


def _edges(rects: Sequence[Rect], within: Rect) -> Iterator[tuple]:
    """The lines between ``rects`` inside ``within``, each once."""
    rim = box(*within).exterior.buffer(1e-3)
    lines = union_all([box(*rect).exterior for rect in rects]).intersection(
        box(*within)).difference(rim)
    merged = linemerge(lines) if hasattr(lines, "geoms") else lines
    for line in getattr(merged, "geoms", (merged,)):
        points = list(line.simplify(1e-6).coords)
        yield from zip(points, points[1:], strict=False)


# ---------------------------------------------------------------------------------- the page
def _overview(sheet: FieldSheet, pages: Sequence[FieldPage], view: SheetView,
              model: ResolvedModel) -> FieldPage | None:
    storey = view.scene.keywords["storey"]   # type: ignore[union-attr]
    level = model_at_level(model, storey)
    side = next((v for v in storey_views(level, storey, current_paper()) if v.id == view.id),
                StoreyView(view.id))
    parts = [page.part for page in pages if page.part is not None]
    everywhere = (-_FAR, -_FAR, _FAR, _FAR)
    reaches = [_reach(*part, everywhere) for part in parts]
    area = content_box(LEDGER)
    room = (area[2] - area[0], area[3] - area[1])
    with hold_issues() as held:
        found = overview_canvas(model, storey, side, list(_edges(reaches, everywhere)), room)
        if found is None:
            return None
        (scale, scale_label), c, all_told = found
        x0, y0, x1, y1 = c.bounds() or everywhere
        cx, cy, w, h = (x0 + x1) / 2.0, (y0 + y1) / 2.0, room[0] * c.per, room[1] * c.per
        shown = (cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0)
        held_to = part_window(level, storey, scale, side)[1] or shown
        held_to = (max(held_to[0], shown[0]), max(held_to[1], shown[1]),
                   min(held_to[2], shown[2]), min(held_to[3], shown[3]))
        reaches = [_reach(*part, held_to) for part in parts]
        zones = []
        for ahead, reach in enumerate(reaches, start=1):
            tag = _tag(c, reach, shown, f"PAGE {len(sheet.pages) + 1}")
            zones.append(Zone(ahead, _on_page(reach, shown, c.per, area),
                              _on_page(tag, shown, c.per, area)))
        for edge in _edges(reaches, held_to):
            c.line(edge, MATCH, PROFILE, linetype="PHANTOM", anywhere=True)  # under a wall's pen
        nodes = tuple(c.finished())
        report(_LOG, "note", "the whole plan", "strings, notes and tags are on its other pages"
               if all_told else "no room for marks: walls and room names only")
    drawing = Drawing(view.id, with_issues(Scene(name=f"overview-{view.id}", nodes=nodes), held),
                      Frame(paper=LEDGER, viewport=(*area[:2], *room), center=(cx, cy),
                            scale=scale, scale_label=scale_label), north=True, box=shown)
    x, y = area[0] - shown[0] / c.per, area[1] - shown[1] / c.per
    ink = drawing.ink
    return FieldPage(
        drawings=((drawing, (ink[0] + x, ink[1] + y, ink[2] + x, ink[3] + y)),),
        named=Caption(view.bubble, view.title, scale_label, scale), zones=tuple(zones),
        scaled=pages[0].scaled or parts[0][0].frame.scale_label)


def _tag(c: Canvas, zone: Rect, shown: Rect, says: str) -> Rect:
    """The clearest place in ``zone`` for its page number, near the paper's corner."""
    wide = max(text_width(says, SHEET_TITLE), text_width(_WIDEST, BODY)) + 2 * _PAD_IN
    size = (wide * c.per, _TAG_IN * c.per)
    middle = ((shown[0] + shown[2]) / 2.0, (shown[1] + shown[3]) / 2.0)
    corner = max(((x, y) for x in zone[::2] for y in zone[1::2]),
                 key=lambda p: math.dist(p, middle))
    air, step = 0.06 * c.per, _STEP_IN * c.per
    x0, y0 = zone[0] + size[0] / 2.0 + air, zone[1] + size[1] / 2.0 + air
    x1, y1 = zone[2] - size[0] / 2.0 - air, zone[3] - size[1] / 2.0 - air
    spots = [(min(x0 + i * step, max(x0, x1)), min(y0 + j * step, max(y0, y1)))
             for i in range(int(max(x1 - x0, 0.0) / step) + 2)
             for j in range(int(max(y1 - y0, 0.0) / step) + 2)]
    found = c.best(size, sorted(((at, 0.3 * math.dist(at, corner) / c.per) for at in spots),
                                key=lambda spot: spot[1]))
    assert found is not None
    (x, y), cost = found
    out = (x - size[0] / 2.0, y - size[1] / 2.0, x + size[0] / 2.0, y + size[1] / 2.0)
    if cost >= HARD:
        c.lose(says, out, kind="overlap", detail="printed across the plan")
    c.mask(out)
    return out


def _on_page(rect: Rect, shown: Rect, per: float, area: Rect) -> Rect:
    return (area[0] + (rect[0] - shown[0]) / per, area[1] + (rect[1] - shown[1]) / per,
            area[0] + (rect[2] - shown[0]) / per, area[1] + (rect[3] - shown[1]) / per)


def link_zones(sheet: FieldSheet, index: int) -> None:
    for zone in sheet.pages[index].zones:
        add_link(sheet.label(index), zone.rect, sheet.label(index + zone.ahead))


def draw_tags(ax, sheet: FieldSheet, index: int, packet: Mapping[str, int] | None = None) -> None:
    """Each part's page; in a crew's ``packet`` (page label -> its page there) that one too."""
    from matplotlib.patches import Rectangle

    for zone in sheet.pages[index].zones:
        a, b, c, d = zone.tag
        x, y, high = (a + c) / 2.0, (b + d) / 2.0, _ONE_LINE_IN if packet is None else d - b
        ax.add_patch(Rectangle((a, y - high / 2.0), c - a, high, facecolor="white",
                               edgecolor=INK, linewidth=CUT_PEN, zorder=6))
        middle = dict(ha="center", va="center", zorder=7)
        ax.text(x, y + (0.0 if packet is None else 0.10), f"PAGE {index + zone.ahead + 1}",
                **middle, **text_kw(SHEET_TITLE))
        if packet is not None:
            at = packet.get(sheet.label(index + zone.ahead))
            ax.text(x, y - 0.14, f"Packet page {at}" if at else NOT_HERE, **middle,
                    **text_kw(BODY))
