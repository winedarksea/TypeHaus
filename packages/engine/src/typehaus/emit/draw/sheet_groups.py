"""Views that are read together and share a sheet unless the house lays them out itself.

A row of :data:`GROUPS` names them. They share one when they fit it at a scale they can be read
at, and otherwise stay as they were, without a word: this is a default, not the house's order.
The sheet keeps the first number and the others are retired, so no other sheet is renumbered.

It is settled once, while the set is laid out and before a drawing is made, so the permit set,
the full set and a drawing outside any print agree on the numbers. Tables are laid out for real;
a drawing is measured off the model (:func:`_box`), or built where nothing measures it or it is
a near thing. The sheet may still take a smaller scale when it is drawn, down to the group's
last (``SheetSpec.steps_down``).
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.callouts import sheet_sort_key
from typehaus.emit.draw.elevation_project import solid_vertices
from typehaus.emit.draw.house_layout import index_of, lay_out
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.component_words import join_words
from typehaus.emit.draw.sheet_bind import holds
from typehaus.emit.draw.sheet_frame import set_paper
from typehaus.emit.draw.sheet_geometry import content_box, keep_out
from typehaus.emit.draw.sheet_sets import PERMIT_SET, in_set
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.view_index import SERIES_SHEETS, set_view_index
from typehaus.emit.draw.view_pack import pack
from typehaus.emit.draw.view_tables import leaves_room
from typehaus.preferences.print_layout import PrintLayoutError, SheetLayout
from typehaus.quantities import M_PER_IN

if TYPE_CHECKING:
    from typehaus.preferences import Preferences
    from typehaus.resolve.model import ResolvedModel

Size = tuple[float, float]
Views = tuple[tuple[str, str | None], ...]


@dataclass(frozen=True)
class Shared:
    """One sheet's views in bubble order, by id. Ids ending ``.*`` are a series: each sheet
    takes as many views of the first kind as fit, then the rest go where they leave room; two
    to a sheet at the least."""

    title: str
    views: tuple[str, ...]
    #: What a sheet is called that shows only the first kind of ``views``.
    first_only: str = ""


@dataclass(frozen=True)
class SheetGroup:
    """Sheets settled together, all or none, their drawings at one scale."""

    sheets: tuple[Shared, ...]
    #: The scales its drawings may take, paper inches to the foot. The last is the smallest that
    #: keeps their lettering clear; ``()`` for tables alone.
    scales: tuple[float, ...] = ()


GROUPS: tuple[SheetGroup, ...] = (
    SheetGroup((Shared("General notes and open items",
                       ("general.notes", "general.open_items")),)),
    SheetGroup((Shared("Energy compliance and ventilation certificate",
                       ("general.energy", "general.ventilation")),)),
    SheetGroup((Shared("North and south elevations", ("elevation.north", "elevation.south")),
                Shared("East and west elevations", ("elevation.east", "elevation.west"))),
               scales=(0.5, 0.375, 0.25)),
    SheetGroup((Shared("Building sections", ("section.cross", "section.center")),),
               scales=(0.5, 0.375, 0.25)),
    SheetGroup((Shared("Enlarged plans", ("enlarged.bath.*", "enlarged.mechanical.*"),
                       first_only="Enlarged bath plans"),), scales=(1.0, 0.75, 0.5)),
    SheetGroup((Shared("Door and window schedules", ("schedule.doors", "schedule.windows")),)),
    SheetGroup((Shared("Stairs, guards and handrails", ("detail.guards", "schedule.stairs")),),
               scales=(1.5, 1.0, 0.75)),
    SheetGroup((Shared("Connection hardware and engineering register",
                       ("schedule.hardware", "schedule.engineering")),)),
)

#: The scales a stair's own section may take beside the stair schedule, where its paper is free.
_STAIR_SCALES = (0.5, 0.375)

#: What a measured drawing's labels, dimensions and caption take round it, paper inches.
_ELEVATION_AIR: Size = (4.2, 1.3)
_BATH_AIR: Size = (2.2, 4.6)      #: dimensions beside it, its fixture table under it
_BATH_LEAST_IN = 12.3             #: that table's width
_BATH_WALLS_FT = 1.4
_SPARE_IN = 1.5   #: more a drawing may take than it measures, before it is built to be sure
_TABLES_IN: Size = (8.0, 5.0)     #: the least paper four elevation tables sit in


def share_sheets(sheets: list[SheetSpec], model: ResolvedModel,
                 preferences: Preferences | None, paper: Size,
                 listed: frozenset[str] = frozenset()) -> list[SheetSpec]:
    """``sheets`` with the default groups that fit on sheets of their own. ``listed`` views are
    where the house put them."""
    found = [(group, rows) for group in GROUPS
             if (rows := _candidates(group, sheets, preferences, listed))]
    if not found and not _stair_cuts(sheets, listed):
        return sheets
    trial = lay_out(sheets, [row for _group, rows in found for row in rows])
    settled: list[SheetLayout] = []
    least: dict[str, str] = {}
    measure = _Measure(sheets, model, paper)
    with set_view_index(index_of(trial, trial)), set_paper(paper):
        for group, rows in found:
            here = _settled(measure, group, rows)
            settled += here
            if group.scales:
                least |= dict.fromkeys((row.number for row in here), _label(group.scales[-1]))
        if (row := _stairs_together(measure, lay_out(sheets, settled), listed)) is not None:
            settled = [*(other for other in settled if other.number != row.number), row]
            least.pop(row.number, None)
    return [replace(spec, steps_down=least.get(spec.number, ""))
            for spec in lay_out(sheets, settled)]


def _label(scale: float) -> str:
    return next(name for size, name in ARCH_SCALES if size == scale)


def _candidates(group: SheetGroup, sheets: Sequence[SheetSpec],
                preferences: Preferences | None, listed: frozenset[str]) -> list[SheetLayout]:
    """The rows of ``group`` this house has two or more views for, each still on a sheet of its
    own and in the same sets as the others."""
    alone = {spec.views[0].id: spec for spec in sheets
             if len(spec.views) == 1 and spec.views[0].id not in listed}
    rows = []
    for shared in group.sheets:
        ids = [view_id for wanted in shared.views for view_id in alone if view_id == wanted
               or (wanted.endswith(".*") and view_id.startswith(wanted[:-1]))]
        permit = {in_set(alone[i], PERMIT_SET, preferences, i, alone[i].views[0].sets)
                  for i in ids}
        if len(ids) < 2 or len(permit) > 1:
            continue
        number = min((alone[i].number for i in ids), key=sheet_sort_key)
        base = SERIES_SHEETS.get(shared.views[0].removesuffix(".*"))
        if base and all(spec.number != base for spec in sheets):
            number = base   # the whole series on one sheet
        rows.append(SheetLayout(number, _title(shared, ids), tuple((i, None) for i in ids)))
    return rows


def _title(shared: Shared, ids: Iterable[str]) -> str:
    first = shared.views[0].removesuffix("*")
    return (shared.first_only if shared.first_only and all(i.startswith(first) for i in ids)
            else shared.title)


def _settled(measure: _Measure, group: SheetGroup, rows: list[SheetLayout]) -> list[SheetLayout]:
    """``rows`` at the largest scale that fits them all, or none of them."""
    if not group.scales:
        return rows if all(measure.fits(row, None) for row in rows) else []
    partial: list[SheetLayout] = []
    for scale in group.scales:
        if not group.sheets[0].views[0].endswith(".*"):
            if all(measure.fits(row, scale, group.scales[-1]) for row in rows):
                return [measure.at(row, scale) for row in rows]
            continue
        runs, left = _runs(measure, group.sheets[0], rows[0], scale, group.scales[-1])
        if left < 2:
            return runs
        partial = partial or runs
    return partial


def _runs(measure: _Measure, shared: Shared, row: SheetLayout, scale: float, least: float,
          ) -> tuple[list[SheetLayout], int]:
    """A series cut into sheets of as many views as fit, and how many views share with none
    of their kind."""
    def fit(views: Views) -> bool:
        return measure.fits(replace(row, views=views), scale, least)

    first = shared.views[0].removesuffix("*")
    views = [view for view in row.views if view[0].startswith(first)]
    others = [view for view in row.views if view not in views]
    runs: list[Views] = []
    for view in views:
        if runs and fit((*runs[-1], view)):
            runs[-1] = (*runs[-1], view)
        else:
            runs.append((view,))
    lone = sum(len(run) == 1 for run in runs)
    for view in others:
        at = next((i for i, run in enumerate(runs) if fit((*run, view))), None)
        if at is None:
            runs.append((view,))
        else:
            runs[at] = (*runs[at], view)
    if len(runs) == 1:
        return [measure.at(row, scale)], 0
    return [measure.at(measure.part(replace(row, title=_title(shared, [i for i, _s in run])),
                                    run), scale) for run in runs if len(run) > 1], (
        lone if len(views) > 1 else len(runs))


def _stair_cuts(sheets: Sequence[SheetSpec], listed: frozenset[str]) -> list[SheetSpec]:
    return [spec for spec in sheets if len(spec.views) == 1 and spec.views[0].id not in listed
            and spec.views[0].id.startswith("section.stair.")]


def _stairs_together(measure: _Measure, sheets: Sequence[SheetSpec],
                     listed: frozenset[str]) -> SheetLayout | None:
    """The stair schedule's sheet with the sections down the stairs on it as well, if its paper
    holds them; that sheet keeps its number and its other drawings theirs."""
    cuts = _stair_cuts(sheets, listed)
    home = next((spec for spec in sheets if any(v.id == "schedule.stairs" for v in spec.views)),
                None)
    if not cuts or home is None or any(view.id in listed for view in home.views):
        return None
    drawn = [(view.id, view.scale) for view in home.views if view.scene is not None]
    tables = [(view.id, None) for view in home.views if view.scene is None]
    for scale in _STAIR_SCALES:
        row = SheetLayout(home.number, "Stairs, guards and handrails", (
            *drawn, *((spec.views[0].id, _label(scale)) for spec in cuts), *tables))
        if measure.built(row):
            return row
    return None


class _Measure:
    """What the views take on ``paper``."""

    def __init__(self, sheets: Sequence[SheetSpec], model: ResolvedModel, paper: Size) -> None:
        self._home = {view.id: (spec, view) for spec in sheets for view in spec.views}
        self._sheets, self._model, self._paper = list(sheets), model, paper
        self._tables: dict[str, list[ScheduleBlock]] = {}

    def tables(self, views: Sequence[SheetView]) -> list[ScheduleBlock]:
        for view in views:
            if view.id not in self._tables:
                make = view.sized or view.blocks
                self._tables[view.id] = list(make(self._model)) if make else []
        return [block for view in views for block in self._tables[view.id]]

    def fits(self, row: SheetLayout, scale: float | None, least: float | None = None) -> bool:
        """Whether ``row`` fits at ``scale``, and would at ``least`` if its drawings turn out
        larger than they measure."""
        views = [self._home[view_id][1] for view_id, _scale in row.views]
        if scale is None or least is None or None in (
                _box(view, self._model, scale) for view in views):
            return self._built(row, scale)
        return self._packs(views, scale, 0.0) and (
            self._packs(views, least, _SPARE_IN)
            or memo(self._model, ("shared sheet fits", row.views, least, self._paper),
                    lambda: self._built(row, least)))

    def _built(self, row: SheetLayout, scale: float | None) -> bool:
        return self.built(self.at(row, scale) if scale else row)

    def built(self, row: SheetLayout) -> bool:
        """Whether ``row`` fits as it stands, drawn to be sure."""
        views = [self._home[view_id][1] for view_id, _scale in row.views]
        spec = next(s for s in lay_out(self._sheets, [row]) if s.number == row.number)
        try:
            return holds(spec, self.tables(views), self._model, self._paper)
        except PrintLayoutError:   # a view drawn at one scale only
            return False

    def _packs(self, views: Sequence[SheetView], scale: float, spare: float) -> bool:
        boxes = [(size[0] + spare, size[1] + spare) for view in views
                 if (size := _box(view, self._model, scale)) is not None]
        area = content_box(self._paper)
        if any(hasattr(view.scene, "sheet_blocks") for view in views):
            return leaves_room(boxes, area, self._paper, _TABLES_IN)
        return pack(boxes, area, keep_out(self._paper)) is not None

    def at(self, row: SheetLayout, scale: float) -> SheetLayout:
        return replace(row, views=tuple(
            (view_id, _label(scale) if self._home[view_id][1].scene is not None else None)
            for view_id, _scale in row.views))

    def part(self, row: SheetLayout, views: tuple[tuple[str, str | None], ...]) -> SheetLayout:
        """A sheet of some of a series, numbered as its first and titled by what it shows."""
        specs = [self._home[view_id][0] for view_id, _scale in views]
        shows = dict.fromkeys(spec.title.partition(": ")[2].partition(",")[0] for spec in specs)
        return SheetLayout(specs[0].number, f"{row.title}: {join_words(shows)}", views)


def _box(view: SheetView, model: ResolvedModel, scale: float) -> Size | None:
    """The paper a drawing and its caption take, off the model; ``None`` where only building it
    tells."""
    said = getattr(view.scene, "keywords", {})
    if view.id.startswith("elevation.") and "facing" in said and model.geometry is not None:
        x0, y0, z0, x1, y1, z1 = memo(model, "elevation extent", lambda: _extent(model))
        wide = x1 - x0 if said["facing"] in ("north", "south") else y1 - y0
        return (wide * scale + _ELEVATION_AIR[0], (z1 - z0) * scale + _ELEVATION_AIR[1])
    if view.id.startswith("enlarged.") and "group" in said:
        x0, y0, x1, y1 = (v / 12.0 for v in said["group"].box)
        return (max((x1 - x0 + _BATH_WALLS_FT) * scale + _BATH_AIR[0], _BATH_LEAST_IN),
                (y1 - y0 + _BATH_WALLS_FT) * scale + _BATH_AIR[1])
    return None


def _extent(model: ResolvedModel) -> tuple[float, ...]:
    """``(x0, y0, z0, x1, y1, z1)`` of the walls, roofs and footings, feet."""
    assert model.geometry is not None
    points = [point for element in model.geometry.elements
              if element.kind in ("wall", "wall_skin", "roof", "footing")
              for part in element.parts for solid in part.solids
              for point in solid_vertices(solid)]
    axes = list(zip(*points, strict=True)) or [(0.0,)] * 3
    return tuple(end(axis) / M_PER_IN / 12.0 for end in (min, max) for axis in axes)
