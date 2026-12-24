"""Detail callout and title bubbles — the two halves of a cross-reference (→ 30 §Graphics).

A set with details in it and no way to reach them is a set of unrelated drawings. NCS
closes that with a matched pair, and both halves have to exist or neither works:

**The callout**, on the plan or section where the condition IS — a split circle, detail
number over the sheet the detail is drawn on, with a leader to the place::

      ___
     /502\\      "detail 2, drawn on sheet A-502"
     \\A-5/

**The caption** under the view itself (``view_caption``), with the same number and the sheet
the callout came FROM, so a reader who picked the detail sheet off the pile can walk back.

Both are ``Polyline`` + ``Text``, for the reason ``keyed_notes`` documents at length: the
writers dispatch ``Symbol`` off a closed vocabulary and an unlisted name renders as a
window glass bar.

The default detail numbering lives here; ``view_index`` answers where a view is drawn once a
house's own layout is applied, and every reference asks that.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.scene import Polyline, Text
from typehaus.emit.draw.typography import TAG_PT, model_in_per_pt
from typehaus.model.enums import ConditionKind

CALLOUT_LAYER = "A-ANNO-REFR"

#: Authored detail ``Slice``s take whole numbers from here, in authoring order.
FIRST_DETAIL_SHEET = 501

#: Each derived condition kind is a series of shared sheets on its own base, ten apart so
#: one family's pages never run into the next. Bottom up.
DERIVED_SERIES = {
    ConditionKind.WALL_FOUNDATION: 520,
    ConditionKind.WALL_SLAB: 530,
    ConditionKind.STOREY_STACK: 540,
    ConditionKind.STACK_WIDTH_CHANGE: 550,
    ConditionKind.ASSEMBLY_CHANGE: 560,
    ConditionKind.OPENING_PERIMETER: 570,
    ConditionKind.WALL_ROOF: 580,
    ConditionKind.ROOF_RIDGE: 590,
}

#: Derived details per shared sheet: a 3 x 2 grid (``detail_sheet``).
CELLS_PER_SHEET = 6

#: The first number past the derived block, the last series' ceiling.
_SERIES_CEILING = 600

_SEGMENTS = 48

#: A bubble's lettering as printed: ``TAG_PT`` marks set in the sheet face, points.
_BUBBLE_PT = 10.0
_BUBBLE_CHAR = 0.60       #: widest average advance of a sheet number, per point of size
_BUBBLE_AIR_PT = 2.0
_SHEET_AT, _NUMBER_AT = -0.38, 0.42   #: the two lines' centres, radii off the split line


def bubble_radius_in(scale: float | None = None, sheet: str = "A-502") -> float:
    """Radius in model inches of the circle that holds ``sheet`` below its split line."""
    half = max(5, len(sheet)) * _BUBBLE_CHAR * _BUBBLE_PT / 2.0
    radius = half
    while math.hypot(half, -_SHEET_AT * radius + 0.36 * _BUBBLE_PT) + _BUBBLE_AIR_PT > radius:
        radius += 0.25
    return radius * model_in_per_pt(scale or PLAN_RESERVATION_SCALE)


def callout_label(sheet: str) -> tuple[str, str]:
    """``(number, sheet)`` for a callout's two halves: NCS's detail-over-sheet.

    A cell ``A-541.4`` reads ``4`` over ``A-541`` — detail 4 on that shared sheet, and a
    bubble five characters wide; a whole-number sheet carries one drawing, ``1``.
    """
    head, _, member = sheet.partition(".")
    return (member, head) if member else ("1", sheet)


@dataclass(frozen=True)
class DetailPage:
    """One shared sheet of a derived series: its number, its kind and its numbered cells."""

    sheet: str
    kind: ConditionKind
    cells: tuple[tuple[str, object], ...]  # ("A-581.3", DerivedDetail), in cell order


def is_starred(derived) -> bool:
    tr = derived.transition
    return bool(tr.stars(derived.key)) if tr is not None else False


def detail_view_id(item) -> str:
    """A detail's stable view id: an authored Slice's tag, a derived detail's key (the one
    it repeats, where it has no drawing of its own), with ``.head`` / ``.sill`` for an
    enlarged child."""
    if not hasattr(item, "condition"):
        return f"detail.{item.tag}"
    return f"detail.{item.twin_of or item.key}" + (f".{item.part}" if item.part else "")


def detail_pages(model, listed: frozenset[str] = frozenset()) -> list[DetailPage]:
    """Every derived detail, paged ``CELLS_PER_SHEET`` to a sheet, each family on its base.

    ``listed`` view ids sit on a sheet the house laid out, so they take no cell here.

    A family packs starred first, then by key, so the permit set prints its leading pages
    whole; an enlarged head/sill follows its parent as an ordinary cell. Numbered before any
    set filter, so a detail keeps its number in every set.
    """
    from typehaus.emit.draw.detail_enlarged import enlarged_details
    from typehaus.emit.draw.detail_jamb import jamb_details
    from typehaus.emit.draw.details import derive_detail_slices

    families: dict[ConditionKind, list] = {}
    typical = [d for d in derive_detail_slices(model) if d.key in TYPICAL_KEYS]
    for derived in derive_detail_slices(model):
        if derived.twin_of is None and derived.key not in TYPICAL_KEYS:
            families.setdefault(derived.condition.kind, []).append(derived)
    pages: list[DetailPage] = []
    ordered = sorted(DERIVED_SERIES.items(), key=lambda row: row[1])
    for index, (kind, base) in enumerate(ordered):
        ceiling = ordered[index + 1][1] if index + 1 < len(ordered) else _SERIES_CEILING
        members = sorted(families.pop(kind, ()), key=lambda d: (not is_starred(d), d.key))
        cells = [item for derived in members
                 for item in (derived, *enlarged_details(model, derived))
                 if detail_view_id(item) not in listed]
        for page, at in enumerate(range(0, len(cells), CELLS_PER_SHEET)):
            if base + page >= ceiling:
                raise ValueError(f"{kind.value} details overrun A-{ceiling - 1}; "
                                 "space DERIVED_SERIES further apart")
            sheet = f"A-{base + page}"
            chunk = cells[at:at + CELLS_PER_SHEET]
            pages.append(DetailPage(sheet, kind, tuple(
                (f"{sheet}.{cell}", item) for cell, item in enumerate(chunk, start=1))))
    if families:
        raise ValueError(f"no DERIVED_SERIES row for {sorted(k.value for k in families)}")
    pages = _with_jambs(pages, [d for d in jamb_details(
        model, [item for page in pages for _cell, item in page.cells])
        if detail_view_id(d) not in listed])
    return _with_typical(pages, [d for d in typical if detail_view_id(d) not in listed])


#: The cells of a sheet with a row of short drawings under its others.
_MOST_CELLS = 9


def _with_jambs(pages: list[DetailPage], jambs: list) -> list[DetailPage]:
    """Each window's level cut on its head and sill's sheet, or the next with a cell left."""
    for item in jambs:
        own = [p for p in pages if p.kind is ConditionKind.OPENING_PERIMETER]
        first = next(i for i, p in enumerate(own) if any(d.key == item.key for _c, d in p.cells))
        host = next((p for p in own[first:] if len(p.cells) < _MOST_CELLS), None)
        if host is None:
            sheet = f"A-{int(own[-1].sheet.partition('-')[2]) + 1}"
            new = DetailPage(sheet, ConditionKind.OPENING_PERIMETER, ((f"{sheet}.1", item),))
            at = pages.index(own[-1]) + 1
            pages = [*pages[:at], new, *pages[at:]]
            continue
        cell = (f"{host.sheet}.{len(host.cells) + 1}", item)
        pages = [replace(p, cells=(*p.cells, cell)) if p is host else p for p in pages]
    return pages


#: Details of a part, not of a joint: they take a free cell of a joint's sheet.
TYPICAL_KEYS = frozenset({"strap_at_floor"})


def _with_typical(pages: list[DetailPage], typical: list) -> list[DetailPage]:
    """``typical`` last on the first sheet of the foundation or floor line series with a cell
    free, else on the last floor line sheet, whose short drawings leave a row under them. A
    sheet the permit set prints comes first: the plans there send a reader to it."""
    for item in typical:
        near = [p for p in pages if p.kind in (ConditionKind.WALL_FOUNDATION,
                                               ConditionKind.STOREY_STACK)]
        near = [p for p in near if any(is_starred(d) for _c, d in p.cells)] or near
        host = next((p for p in near if len(p.cells) < CELLS_PER_SHEET),
                    near[-1] if near else None)
        cell = (f"{host.sheet}.{len(host.cells) + 1}", item) if host else (
            f"A-{DERIVED_SERIES[ConditionKind.WALL_FOUNDATION]}.1", item)
        if host is None:
            pages = [DetailPage(sheet_of(cell[0]), ConditionKind.WALL_FOUNDATION, (cell,)), *pages]
        else:
            pages = [replace(p, cells=(*p.cells, cell)) if p is host else p for p in pages]
    return pages


def authored_detail_sheets(model) -> list[tuple[str, object]]:
    """``(sheet number, authored Slice)``: authored details on whole numbers from A-501."""
    authored = [item for item in model.plan.elements_of_kind("Slice")
                if item.kind.value == "detail"]
    last = FIRST_DETAIL_SHEET + len(authored) - 1
    if authored and last >= min(DERIVED_SERIES.values()):
        raise ValueError(f"{len(authored)} authored details overrun A-{last}, the first "
                         "derived series; move DERIVED_SERIES up")
    return [(f"A-{FIRST_DETAIL_SHEET + i}", item) for i, item in enumerate(authored)]


def detail_sheets(model) -> list[tuple[str, object]]:
    """``(number, authored Slice | DerivedDetail)``: authored sheets, then every derived
    cell (``A-581.3``) in sheet order, enlarged children included."""
    return [*authored_detail_sheets(model),
            *(cell for page in detail_pages(model) for cell in page.cells)]


def detail_sheet_numbers(model) -> dict[str, str]:
    """``detail key -> number``: an authored Slice's tag, a derived detail's key (its
    whole-opening cell, never an enlarged child's)."""
    from typehaus.emit.draw.detail_derive import DerivedDetail, derive_detail_slices

    out: dict[str, str] = {}
    for number, item in detail_sheets(model):
        if not isinstance(item, DerivedDetail):
            out[item.tag] = number
        elif item.part is None:
            out[item.key] = number
    twins = {d.key: d.twin_of for d in derive_detail_slices(model) if d.twin_of}
    return out | {key: out[drawn] for key, drawn in twins.items()}


def sheet_of(number: str) -> str:
    """The sheet a detail number is drawn on: ``A-581.3`` -> ``A-581``; ``A-501`` is itself."""
    return number.partition(".")[0]


def sheet_sort_key(number: str) -> tuple:
    """``A-540.10`` after ``A-540.9``: series, then each decimal part as an integer."""
    letter, _, rest = number.partition("-")
    return (letter, *(int(part) for part in rest.split(".") if part.isdigit()))


def callout_links(nodes) -> list[tuple[tuple[float, float, float, float], str, str]]:
    """``(bubble bounds in model inches, detail number, sheet)`` of every split circle in
    ``nodes``."""
    out = []
    texts = [n for n in nodes if isinstance(n, Text) and n.layer == CALLOUT_LAYER]
    for ring in nodes:
        if not (isinstance(ring, Polyline) and ring.closed and ring.layer == CALLOUT_LAYER):
            continue
        us, zs = zip(*ring.points, strict=True)
        box = (min(us), min(zs), max(us), max(zs))
        inside = [t for t in texts if box[0] <= t.anchor[0] <= box[2]
                  and box[1] <= t.anchor[1] <= box[3]]
        if len(inside) == 2:
            sheet, number = sorted(inside, key=lambda t: t.anchor[1])
            out.append((box, number.content, sheet.content))
    return out


def link_callouts(sheet: str, nodes, frame, rect) -> None:
    """Make the callouts drawn at ``frame`` in ``rect`` (paper inches) open their drawings."""
    from typehaus.emit.draw.pdf_navigation import add_link

    per = frame.scale / 12.0  # paper inches to a model inch
    x, y, w, h = rect
    ox, oy = x + w / 2.0 - frame.center[0] * per, y + h / 2.0 - frame.center[1] * per
    for (u0, z0, u1, z1), number, target in callout_links(nodes):
        box = (max(x, ox + u0 * per), max(y, oy + z0 * per),
               min(x + w, ox + u1 * per), min(y + h, oy + z1 * per))
        if box[0] < box[2] and box[1] < box[3]:
            add_link(sheet, box, target, number)


def callout_nodes(at: tuple[float, float], number: str, sheet: str,
                  scale: float | None = None) -> list:
    """A split-circle callout centred at ``at`` (model inches).

    ``number`` sits above the split line and ``sheet`` below it, which is the convention
    every reader of a construction set already has: *what* over *where*.
    """
    ux, uz = at
    radius = bubble_radius_in(scale, sheet)
    ring = tuple(
        (ux + radius * math.cos(2 * math.pi * i / _SEGMENTS),
         uz + radius * math.sin(2 * math.pi * i / _SEGMENTS))
        for i in range(_SEGMENTS)
    )
    return [
        Polyline(points=ring, layer=CALLOUT_LAYER, closed=True, lineweight=REFERENCE),
        # The split line is a chord across the full width, not a stub: a reader has to see
        # it at a glance to know which half is the sheet.
        Polyline(points=((ux - radius, uz), (ux + radius, uz)),
                 layer=CALLOUT_LAYER, lineweight=REFERENCE),
        Text(anchor=(ux, uz + radius * _NUMBER_AT), content=number, height_pt=TAG_PT,
             layer=CALLOUT_LAYER, align="center"),
        Text(anchor=(ux, uz + radius * _SHEET_AT), content=sheet, height_pt=TAG_PT,
             layer=CALLOUT_LAYER, align="center"),
    ]
