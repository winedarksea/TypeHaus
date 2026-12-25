"""Openings by task: the doors and windows of one wall, or of one part of a floor's inside,
with their setouts, schedule rows and head and sill details on one page."""

from __future__ import annotations

import logging
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cached_property
from typing import TYPE_CHECKING

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet
from typehaus.emit.draw.field.tasks import crop as cropping
from typehaus.emit.draw.field.tasks.details import DetailBook
from typehaus.emit.draw.field.tasks.openings import Openings
from typehaus.emit.draw.field.tasks.page import Captioned, compose
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.print_report import on_sheet, report
from typehaus.emit.draw.scene import Text
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.schedules.opening_facts import facade, join_marks
from typehaus.emit.draw.sheet_geometry import content_box
from typehaus.emit.draw.typography import and_list
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import storey_name

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

_INNER_IN = 0.45         #: least floor shown inside an outside wall
_ROUND_IN = 0.9          #: least floor shown round an inside door
_MARK_IN = 2.0           #: a mark stands this near its opening
_CAPTION_IN = 0.75
_APART_IN = (4.0, 1.5)   #: gaps in a wall worth leaving out
_FEW_NOTES = 2
INSIDE = "inside"
_PHASE = {True: "Phase: windows and outside doors, before siding",
          False: "Phase: inside doors, after drywall and paint"}
_TRADES = {True: "openings", False: "carpentry"}


@dataclass(frozen=True)
class Floor:
    """A floor plan as its sheet draws it, and the openings it marks."""

    name: str
    sheet: str
    plan: Drawing
    storeys: frozenset[str]
    openings: tuple


@dataclass(frozen=True)
class Zone:
    """What one page is about; ``place`` is a face of the house or :data:`INSIDE`."""

    floor: Floor
    places: tuple[str, ...]
    openings: tuple
    page: FieldPage | None = None
    whole: bool = True      #: all of its place's openings with the same details


def opening_tasks(model: ResolvedModel, contents: Mapping[str, Content],
                  book: DetailBook) -> list[FieldSheet]:
    openings = Openings(model)
    floors = list(_floors(model, contents, openings))
    planner = _Planner(model, openings, book, frozenset(
        o.tag for floor in floors for o in floor.openings
        if _away(model, floor.plan, o, openings.marks[o.tag]) > _MARK_IN))
    return [planner.sheet(zone, zone.page, of) for floor in floors
            for zones in [planner.zones(floor)] for zone, of in _parts(zones)
            if zone.page is not None]


def _floors(model, contents: Mapping[str, Content], openings: Openings) -> Iterator[Floor]:
    index = view_index(model)
    for primary, storeys in model.plan.levels():
        tags = frozenset(s.tag for s in storeys)
        here = [o for o in openings.all if model.wall(o.host_wall).storey in tags]
        plans = [(ref.sheet, drawing) for view, ref in index.refs.items()
                 if view == f"plan.{primary.tag}" or view.startswith(f"plan.{primary.tag}.")
                 if ref.sheet in contents
                 for drawing in contents[ref.sheet].drawings if drawing.id == view]
        if not plans:
            continue
        on: dict[str, list] = {}
        for opening in here:
            away = {drawing.id: _away(model, drawing, opening, openings.marks[opening.tag])
                    for _sheet, drawing in plans}
            on.setdefault(min(away, key=away.__getitem__), []).append(opening)
        for sheet, drawing in plans:
            if found := on.get(drawing.id):
                title = index.titles.get(sheet, "")
                yield Floor(title.removesuffix(" plan") if title.endswith(" plan")
                            else storey_name(primary.tag), sheet, drawing, tags, tuple(found))


def _away(model, plan: Drawing, opening, mark: str) -> float:
    """How far from the opening ``plan`` letters its mark, paper inches."""
    x, y = cropping.center_of(model, plan, opening)
    return min((max(abs(n.anchor[0] * plan.per - x), abs(n.anchor[1] * plan.per - y))
                for n in plan.scene.nodes if isinstance(n, Text) and n.content == mark),
               default=99.0)


@dataclass
class _Planner:
    model: ResolvedModel
    openings: Openings
    book: DetailBook
    unmarked: frozenset[str]     #: openings no floor plan marks

    @cached_property
    def _area(self) -> tuple[float, float]:
        x0, y0, x1, y1 = content_box(LEDGER)
        return x1 - x0, y1 - y0

    # --- which openings share a page ------------------------------------------------------
    def zones(self, floor: Floor) -> list[Zone]:
        """The fewest pages: a face of the house on one, then neighbours joined that fit."""
        places: dict[str, list] = {}
        for o in floor.openings:
            place = facade(self.model, o) if self.openings.outdoors(o) else INSIDE
            places.setdefault(place, []).append(o)
        order = [p for p in ("North", "East", "South", "West") if p in places]
        order += [p for p in places if p not in order and p != INSIDE]
        found: list[Zone] = []
        for place in (*order, *([INSIDE] if INSIDE in places else [])):
            found += self._split(Zone(floor, (place,), tuple(places[place])))
        return self._joined(found)

    def _split(self, zone: Zone) -> list[Zone]:
        """``zone`` on one page, else its doors apart from its windows, else a page with the
        details a step smaller, else in halves, each set out from a corner while one can be."""
        page = self._page(zone)
        groups: dict[tuple, list] = {}
        if page is None and INSIDE not in zone.places:
            for o in zone.openings:
                groups.setdefault(self.openings.ends(o), []).append(o)
        if len(groups) < 2:
            page = page or self._page(zone, smaller=True)
            if page is None and len(zone.openings) > 1 and INSIDE not in zone.places:
                halves = [replace(zone, openings=tuple(half), whole=False)
                          for half in self._halves(zone)]
                pages = [self._page(half) or self._page(half, smaller=True) for half in halves]
                if None not in pages:
                    return [replace(half, page=one)
                            for half, one in zip(halves, pages, strict=True)]
            page = (page or self._page(zone, from_corner=False)
                    or self._page(zone, smaller=True, from_corner=False))
            if page is None and len(zone.openings) == 1:
                page = self._bare(zone)
                if page is None:   # reported lost
                    return []
        if page is not None:
            return [replace(zone, page=page)]
        parts = list(groups.values()) if len(groups) > 1 else self._halves(zone)
        return self._joined([found for part in parts for found in self._split(replace(
            zone, openings=tuple(part), whole=zone.whole and len(groups) > 1))])

    def _halves(self, zone: Zone) -> list[list]:
        """Two parts of the floor, parted at the widest gap near the middle."""
        at = {o.tag: cropping.center_of(self.model, zone.floor.plan, o) for o in zone.openings}
        spread = [max(p[i] for p in at.values()) - min(p[i] for p in at.values())
                  for i in (0, 1)]
        axis = 0 if spread[0] >= spread[1] else 1
        order = sorted(zone.openings, key=lambda o: at[o.tag][axis])
        middle = len(order) / 2.0
        cut = max(range(1, len(order)), key=lambda i: (
            at[order[i].tag][axis] - at[order[i - 1].tag][axis] - 1.5 * abs(i - middle)))
        return [order[:cut], order[cut:]]

    def _joined(self, zones: list[Zone]) -> list[Zone]:
        """``zones`` with any two that fit one page on one."""
        out: list[Zone] = []
        for zone in zones:
            for i, other in enumerate(out):
                if (INSIDE in other.places) is not (INSIDE in zone.places) or (
                        other.places != zone.places and not (other.whole and zone.whole)):
                    continue
                both = replace(zone, places=tuple(dict.fromkeys((*other.places, *zone.places))),
                               openings=(*other.openings, *zone.openings))
                if (page := self._page(both, smaller=INSIDE in both.places)) is not None:
                    out[i] = replace(both, page=page)
                    break
            else:
                out.append(zone)
        return out

    # --- one page -----------------------------------------------------------------------
    def _page(self, zone: Zone, smaller: bool = False, from_corner: bool = True,
              ) -> FieldPage | None:
        crops = self._crops(zone, from_corner)
        details = self._details(zone)
        drawn = [found for end in details if (found := self.book.sizes(*end))]
        return compose(crops, drawn, self._choices(zone, details), smaller=smaller)

    def _details(self, zone: Zone) -> list[tuple[str, str]]:
        """The ends its rows cite. The floor under an inside door is left to the row where the
        section is cut on another floor: that one's slab is not this one's joists."""
        storeys, out = zone.floor.storeys, {}
        for o in zone.openings:
            for ref, end in self.openings.ends(o):
                cut = self.book.of(ref) if end == "sill" and INSIDE in zone.places else None
                if cut is None or self.model.wall(cut.host_wall).storey in storeys:
                    out[ref, end] = None
        return list(out)

    def _bare(self, zone: Zone) -> FieldPage | None:
        """A page that cites the details it has no room for."""
        page = compose([*self._crops(zone), *self._crops(zone, False)], [],
                       self._choices(zone, []))
        marks = join_marks(self.openings.marks[o.tag] for o in zone.openings)
        kind, detail = ("lost", "fits no task page") if page is None else (
            "moved", "details do not fit its task page")
        with on_sheet(zone.floor.sheet):
            report(_LOG, kind, marks, detail, "%s: %s: %s", zone.floor.sheet, marks, detail)
        return page

    def _crops(self, zone: Zone, from_corner: bool = True) -> list[list[Captioned]]:
        """The ways to cut the plan: each wall in one piece, then apart at its long gaps; each
        piece ``from_corner``, or else from the opening next to it."""
        plan, model, storeys = zone.floor.plan, self.model, zone.floor.storeys
        name = zone.floor.name

        def titled(found) -> list[Captioned]:
            return [(one, plan, cropping.TaskCaption(
                "ABCDEFGH"[i], f"{name}, {what}", plan.frame.scale_label, plan.frame.scale,
                source=zone.floor.sheet)) for i, (what, one) in enumerate(found)]

        if INSIDE in zone.places:
            ways = [[zone.openings], *([self._halves(zone)] if len(zone.openings) > 1 else [])]
            return [titled([("inside", cropping.room_crop(model, storeys, plan, part, _ROUND_IN))
                            for part in way]) for way in ways]
        marked = [o for o in zone.openings if o.tag not in self.unmarked]
        ways: list[list[tuple[str, cropping.WallCrop]]] = []
        for apart in (99.0, *_APART_IN):
            lines = [(line, cropping.wall_crops(
                model, storeys, plan, side, line, self._area[0] if side in (
                    cropping.SOUTH, cropping.NORTH) else self._area[1] - _CAPTION_IN,
                _INNER_IN, apart, from_corner))
                for side, line in cropping.wall_lines(model, plan, marked)]
            found = [(f"{facade(model, line[0]).lower()} wall", one)
                     for line, crops in lines for one in crops or ()]
            if found not in ways and all(crops is not None for _line, crops in lines):
                ways.append(found)
        return [titled(found) for found in ways]

    def _choices(self, zone: Zone, details: Sequence[tuple[str, str]],
                 ) -> list[list[ScheduleBlock]]:
        """Its tables with all the notes, then with those that must be here. The frame depths
        lead, or lead the notes where that saves a page or the details' scale."""
        said, tables = self.openings, self.openings.tables(zone.openings, len(zone.places) > 1)
        held = said.open_items(zone.openings)
        notes = said.notes(zone.openings)
        keyed = [*self.book.lines(details), *self.book.keyed(details)]
        schedules = view_index(self.model).cite(*dict.fromkeys(
            "schedule.doors" if o.is_door else "schedule.windows" for o in zone.openings))
        frames = self.book.frames({ref: [o for o in zone.openings if any(
            ref == each for each, _end in said.ends(o))] for ref, _end in details})
        general = self.book.cited(details)
        if hidden := [o for o in zone.openings if o.tag in self.unmarked]:
            on = view_index(self.model).cite(*dict.fromkeys(
                f"elevation.{facade(self.model, o).lower()}" for o in hidden))
            general = [f"{join_marks(said.marks[o.tag] for o in hidden)}: above the floor plan's "
                       f"cut, so not on it.{f' See {on}.' if on else ''}", *general]
        few = [*notes[:_FEW_NOTES], f"More about the columns: {schedules}."]
        return [[*first, *tables, *held, *then, NoteBlock("NOTES", (*kept, *general)), *keyed]
                for first, then in ((frames, ()), ((), frames))[:2 if frames else 1]
                for kept in ((notes, few) if len(notes) > _FEW_NOTES + 1 else (notes,))]

    # --- its sheet ----------------------------------------------------------------------
    def sheet(self, zone: Zone, page: FieldPage, part: str) -> FieldSheet:
        marks = join_marks(self.openings.marks[o.tag] for o in zone.openings)
        inside = INSIDE in zone.places
        where = "inside" if inside else _faces(zone.places)
        parents = dict.fromkeys(filter(None, (
            zone.floor.sheet, *(view_index(self.model).cite(
                "schedule.doors" if o.is_door else "schedule.windows") for o in zone.openings),
            *(ref.rpartition("/")[2] for o in zone.openings
              for ref, _end in self.openings.ends(o) if self.book.named(ref)))))
        exterior = any(getattr(self.openings.spec[o.tag], "exterior", False)
                       for o in zone.openings if o.is_door)
        return FieldSheet(
            "", f"{zone.floor.name} {_kinds(zone)}, {where}{part}",
            (page,), parents=tuple(parents), covers=marks, phase=_PHASE[not inside],
            trades=frozenset({_TRADES[not inside], *(["openings"] if exterior else [])}))


def _kinds(zone: Zone) -> str:
    kinds = {o.is_door for o in zone.openings}
    return "doors and windows" if len(kinds) == 2 else "doors" if True in kinds else "windows"


def _faces(places: Sequence[str]) -> str:
    names = [p.lower() for p in places]
    return f"{and_list(names)} wall{'s' if len(names) > 1 else ''}"


def _parts(zones: Sequence[Zone]) -> Iterator[tuple[Zone, str]]:
    """Each zone, and which part of its place it is where that takes several pages."""
    for zone in zones:
        same = [z for z in zones if z.places == zone.places and _kinds(z) == _kinds(zone)]
        yield zone, (f", {same.index(zone) + 1} of {len(same)}" if len(same) > 1 else "")
