"""The four exterior elevations as one set: one scale, one finish key, and their tables.

An elevation on a sheet of its own takes the largest scale at which all four fit with their
tables beside them. Elevations that share a sheet share its tables (``view_tables``).
"""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from functools import partial
from itertools import groupby

from typehaus.emit.draw.dimension_rows import dimension_reserve
from typehaus.emit.draw.elevation import (
    FACINGS,
    ProjectedElevation,
    annotate_elevation,
    project_elevation,
)
from typehaus.emit.draw.elevation_finish_key import Keys, set_keys, shown
from typehaus.emit.draw.elevation_inset import (
    Inset,
    hidden_openings,
    inset_elevations,
    place_insets,
)
from typehaus.emit.draw.elevation_tags import height_rows
from typehaus.emit.draw.elevation_tone import GLASS_IN_SHADOW, SHADOW
from typehaus.emit.draw.open_items import cited
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.print_report import built_scene, report
from typehaus.emit.draw.scene import Hatch, Scene
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedule_plan_sheet import lay_out
from typehaus.emit.draw.section_keys import block_lines
from typehaus.emit.draw.sheet_frame import current_paper, frame_for_scene, set_paper, view_scale
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)


class ElevationSet:
    """One model's projections and keys, shared by every sheet that draws one."""

    def __init__(self) -> None:
        self._model: ResolvedModel | None = None
        self._drawn: dict[str, ProjectedElevation] = {}
        self._insets: dict[str, list[Inset]] = {}
        self._keys: Keys | None = None
        self._alone: dict[tuple[float, float], dict[str, Scene]] = {}
        self._unseen: list[str] | None = None
        self._scenes: dict[tuple[str, float], Scene] = {}

    def drawn(self, model: ResolvedModel) -> dict[str, ProjectedElevation]:
        if self._model is not model:
            self._model, self._alone, self._unseen, self._scenes = model, {}, None, {}
            self._drawn = {facing: project_elevation(model, facing) for facing in FACINGS}
            self._insets = inset_elevations(model, list(self._drawn.values()))
            self._keys = set_keys(model, self._all(FACINGS))
        return self._drawn

    def scene(self, model: ResolvedModel, facing: str, scale: float) -> Scene:
        drawn = self.drawn(model)[facing]
        if (facing, scale) not in self._scenes:
            self._scenes[facing, scale] = self._annotated(model, drawn, facing, scale)
        return self._scenes[facing, scale]

    def _annotated(self, model: ResolvedModel, drawn: ProjectedElevation, facing: str,
                   scale: float) -> Scene:
        assert self._keys is not None
        scene = built_scene(annotate_elevation, model, drawn, scale, self._keys)
        if not (insets := self._insets.get(facing)):
            return scene
        return scene.model_copy(update={"nodes": (*scene.nodes, *place_insets(
            model, insets, scale, self._keys, scene.nodes, drawn.bounds[0] / M_PER_IN))})

    def _all(self, facings: Sequence[str]) -> list[ProjectedElevation]:
        """These elevations and the partial ones drawn under them."""
        return [*(self._drawn[facing] for facing in facings),
                *(inset.drawn for facing in facings for inset in self._insets.get(facing, ()))]

    def blocks(self, model: ResolvedModel, facings: Sequence[str]) -> list[ScheduleBlock]:
        self.drawn(model)
        assert self._keys is not None
        if self._unseen is None:
            self._unseen = unseen_openings(model, self._all(FACINGS))
        return elevation_blocks(model, self._all(facings), self._keys, self._unseen)

    def alone(self, model: ResolvedModel, paper: tuple[float, float]) -> dict[str, Scene]:
        """Each elevation on a sheet of its own, all at the largest scale that suits them all."""
        drawn = self.drawn(model)
        if paper not in self._alone:
            view = viewport_box(paper)
            widest = max(d.bounds[2] - d.bounds[0] for d in drawn.values()) / M_PER_IN / 12.0
            tallest = max(d.bounds[3] - d.bounds[1] for d in drawn.values()) / M_PER_IN / 12.0
            rungs = [entry for entry in ARCH_SCALES
                     if widest * entry[0] < view[2] and tallest * entry[0] < view[3]]
            self._alone[paper] = next(
                (scenes for rung in rungs if (scenes := self._at(model, paper, rung))),
                None) or self._noted(model, paper, rungs)
        return self._alone[paper]

    def _widest_first(self) -> list[str]:
        """The likeliest not to fit is tried first."""
        return sorted(FACINGS, key=lambda f: self._drawn[f].bounds[0] - self._drawn[f].bounds[2])

    def _at(self, model: ResolvedModel, paper: tuple[float, float],
            rung: tuple[float, str]) -> dict[str, Scene] | None:
        scenes = {}
        for facing in self._widest_first():
            scene, pages = lay_out(partial(self._built, model, facing), paper, scales=(rung,))
            if scene.frame is None or scene.frame.scale_label != rung[1] or len(pages) > 1:
                return None
            scenes[facing] = scene
        return scenes

    def _built(self, model: ResolvedModel, facing: str,
               scale: float) -> tuple[Scene, list[ScheduleBlock]]:
        return self.scene(model, facing, scale), self.blocks(model, [facing])

    def _noted(self, model: ResolvedModel, paper: tuple[float, float],
               rungs: Sequence[tuple[float, str]]) -> dict[str, Scene]:
        """Paper too small for the tables: they are the sheet's notes, or are left off it."""
        notes = {facing: block_lines(self.blocks(model, [facing])) for facing in FACINGS}
        for said, rung in ((said, rung) for said in (notes, {}) for rung in rungs):
            if scenes := self._framed(model, paper, rung, said):
                if not said:
                    report(_LOG, "lost", "the elevations' tables", "no room on this paper")
                return scenes
        return {facing: self.scene(model, facing, ARCH_SCALES[-1][0]) for facing in FACINGS}

    def _framed(self, model: ResolvedModel, paper: tuple[float, float], rung: tuple[float, str],
                notes: Mapping[str, tuple[str, ...]]) -> dict[str, Scene] | None:
        scale, label = rung
        scenes = {}
        for facing in self._widest_first():
            scene = self.scene(model, facing, scale).model_copy(
                update={"notes": notes.get(facing, ())})
            reserve = dimension_reserve(scene, scale)
            frame = frame_for_scene(scene, paper, reserve=reserve)
            if frame is None or frame.scale < scale - 1e-9:
                return None
            scenes[facing] = scene.model_copy(update={"frame": frame_for_scene(
                scene, paper, scale_label=label, reserve=reserve)})
        return scenes


class ElevationSheet:
    """The ``SceneFn`` of one elevation of the set."""

    def __init__(self, whole: ElevationSet, facing: str) -> None:
        self.whole, self.facing = whole, facing
        self.func, self.keywords = project_elevation, {"facing": facing}

    def __call__(self, model: ResolvedModel) -> Scene:
        held = view_scale()
        if held is None:
            return self.whole.alone(model, current_paper())[self.facing]
        scene = self.whole.scene(model, self.facing, held[0])
        return scene.model_copy(update={"frame": frame_for_scene(
            scene, current_paper(), reserve=dimension_reserve(scene, held[0]))})

    @staticmethod
    def sheet_blocks(model: ResolvedModel,
                     members: Sequence[tuple[str, ElevationSheet, float]]) -> list[ScheduleBlock]:
        return members[0][1].whole.blocks(model, [member.facing for _b, member, _s in members])


def framed_elevations(model: ResolvedModel, paper: tuple[float, float]) -> dict[str, Scene]:
    """The four as sheets of their own on ``paper``, by facing."""
    with set_paper(paper):
        return ElevationSet().alone(model, paper)


def unseen_openings(model: ResolvedModel, drawn: Sequence[ProjectedElevation]) -> list[str]:
    """``"basement D2, W2"``: exterior openings that another building or the ground hides from
    every one of these views."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.openings import mark_key

    marks = opening_type_marks(model)
    storeys = {wall.tag: wall.storey for wall in model.walls}
    hidden: dict[str, set[str]] = {}
    for opening in hidden_openings(model, drawn):
        hidden.setdefault(storeys[opening.host_wall], set()).add(marks[opening.tag])
    order = {storey.tag: storey.elevation.meters for storey in model.plan.storeys}
    return [f"{storey_name(tag).lower()} {', '.join(sorted(hidden[tag], key=mark_key))}"
            for tag in sorted(hidden, key=lambda tag: -order.get(tag, 0.0))]


def elevation_blocks(model: ResolvedModel, drawn: Sequence[ProjectedElevation],
                     keys: Keys, unseen: Sequence[str] = ()) -> list[ScheduleBlock]:
    """What a sheet of these elevations tabulates: finishes, keyed notes, opening heights."""
    from typehaus.emit.draw.view_index import view_index

    finishes, noted_here = shown(model, drawn)
    index = view_index(model)
    blocks: list[ScheduleBlock] = []
    rows = tuple((letter, row.where, row.name + (cited(row.bare) if row.bare else ""))
                 for row, letter in keys.finishes.items() if row in finishes)
    if rows:
        blocks.append(ScheduleTable("Exterior finishes", ("Key", "Where", "Finish"), rows))
    noted = tuple((number, text) for text, number in keys.notes.items()
                  if text in noted_here)
    if noted:
        guards = index.cite("detail.guards")
        blocks.append(ScheduleTable(
            "Keyed notes", ("Key", "Note"), noted,
            notes=(f"Guard construction and attachment: see {guards}.",)
            if guards and any(text.startswith("Guard") for _n, text in noted) else ()))
    targets = tuple(target for item in drawn for target in item.marks.targets)
    heights: list[tuple[str, ...] | str] = []
    for floor, group in groupby(height_rows(targets), key=lambda row: row[0]):
        heights += [floor, *(row[1:] for row in group)]
    if heights:
        blocks.append(ScheduleTable("Rough opening heights", ("Marks", "Sill", "Head"),
                                    tuple(heights)))
    notes = _notes(model, drawn, index)
    if unseen:
        where = index.series("plan")
        notes.append(f"Exterior openings no elevation shows, being behind another building or "
                     f"below grade: {'; '.join(unseen)}." + (f" See {where}." if where else ""))
    blocks.append(NoteBlock("Notes", tuple(notes), numbered=False))
    return blocks


def _notes(model: ResolvedModel, drawn: Sequence[ProjectedElevation], index) -> list[str]:
    out = []
    zero = next((s for s, _here in model.plan.levels() if abs(s.elevation.meters) < 1e-6), None)
    if zero is not None:
        on = "top of joists" if any(f.storey == zero.tag for f in model.floors) else "top of slab"
        out.append(f"Elevation 0'-0\" is the {storey_name(zero.tag).lower()} {on}.")
    if any(item.marks.targets for item in drawn):
        doors, windows = index.cite("schedule.doors"), index.cite("schedule.windows")
        sizes = [doors] if doors and doors == windows else [
            f"{what} {sheet}" for what, sheet in (("doors", doors), ("windows", windows)) if sheet]
        out.append("Rough opening heights are above the subfloor or slab named, at the elevation "
                   "given."
                   + (f" Sizes and types: {', '.join(sizes)}." if sizes else ""))
    if any(item.hidden for item in drawn):
        sheet = index.series("foundation.plan")
        out.append("Dashed lines below grade are foundation walls and footings"
                   + (f": see {sheet}." if sheet else "."))
    if any(isinstance(node, Hatch) and node.fill in (SHADOW, GLASS_IN_SHADOW)
           for item in drawn for node in item.nodes):
        out.append("A gray band on a wall under a roof's edge is the shade of its overhang.")
    if sheet := index.cite("general.energy"):
        out.append(f"Glazing area and U-factors: see {sheet}.")
    return out
