"""Which solids S-100 draws as foundation, and the one mark each carries.

The plan, its schedules and its notes all key off :func:`foundation_marks`, so a mark on the
drawing and a row in a table cannot disagree.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field

from shapely.geometry import Polygon

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.structural_common import (
    bboxes_overlap,
    outline_bbox,
    outline_center,
    point_in_bbox,
)
from typehaus.model.mep import Sump
from typehaus.model.rebar import is_reinforced
from typehaus.resolve.assembly_material import is_cast_beam, is_flatwork
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.model import (
    ResolvedFootingBedding,
    ResolvedModel,
    ResolvedSolid,
    ResolvedWall,
)
from typehaus.resolve.room_lookup import axis_ring
from typehaus.resolve.solid_categories import is_pour_slab

# A deck's top and the slab riding on it are the same plane to within a subfloor sheet;
# anything further apart is a different level, not decking.
DECK_COINCIDENCE_TOLERANCE_M = 0.3
# Two footing runs whose plan outlines come this close are one continuous foundation, so a
# difference in bearing elevation between them is a step rather than two separate structures.
STEP_ADJACENCY_GAP_M = 0.1
# Bearing elevations within a stone-bed tolerance are the same plane, not a step.
STEP_ELEVATION_TOLERANCE_M = 0.02
_SAME_STEP_M = 1.5


@dataclass(frozen=True)
class FoundationMarks:
    """Schedule keys, by element tag — the plan and the schedule share one mark source."""

    footing: dict[str, str] = field(default_factory=dict)
    pad: dict[str, str] = field(default_factory=dict)
    wall: dict[str, str] = field(default_factory=dict)
    slab: dict[str, str] = field(default_factory=dict)
    bed: dict[str, str] = field(default_factory=dict)
    beam: dict[str, str] = field(default_factory=dict)
    column: dict[str, str] = field(default_factory=dict)
    sleeve: dict[str, str] = field(default_factory=dict)

    @property
    def concrete(self) -> dict[str, str]:
        """Every pour's mark: walls, footings, pads, slabs, grade beams."""
        return {**self.wall, **self.footing, **self.pad, **self.slab, **self.beam}


def foundation_walls(model: ResolvedModel) -> list[ResolvedWall]:
    """Every wall the resolver marked as foundation, in tag order."""
    return sorted((wall for wall in model.walls if wall.is_foundation), key=lambda w: w.tag)


def bearing_solids(model: ResolvedModel) -> list[ResolvedSolid]:
    """Footings and pads — foundation scope by definition, whatever storey they were
    authored on (a breezeway's pads live on ``main``, its house footings on
    ``basement``; both belong on S-100)."""
    return sorted((solid for solid in model.solids if solid.category in ("footing", "pad")),
                  key=lambda s: s.tag)


def slabs_on_grade(model: ResolvedModel) -> list[ResolvedSolid]:
    """Pours that bear on grade, so they belong on the foundation sheet.

    Only a ``pour`` kind qualifies (``resolve/slab_kind.py``): a deck, framed platform
    (RM-M-BATH2's tub-deck cap) or band is drawn elsewhere. A pour is still excluded when a
    joisted deck carries it at the same plane or a lower-storey room sits inside its
    footprint (the main deck over the basement). Elevation alone will not separate them.
    """
    storey_elevation = {storey.tag: storey.elevation.meters for storey in model.plan.storeys}
    out: list[ResolvedSolid] = []
    for solid in model.solids:
        if (not is_pour_slab(solid.category) or is_flatwork(model.plan, solid)
                or solid.dish is not None):  # a drain dish is inside its slab's row (#148)
            continue
        if (_carried_by_deck(model, solid)
                or _room_below(model, solid, storey_elevation)):
            continue
        out.append(solid)
    return sorted(out, key=lambda s: s.tag)


def _carried_by_deck(model: ResolvedModel, slab: ResolvedSolid) -> bool:
    slab_box = outline_bbox(slab.outline)
    for floor in model.floors:
        if not floor.members:
            continue
        points = [point for member in floor.members for point in (member.p0, member.p1)]
        deck_top = max(member.z1_m for member in floor.members)
        if abs(deck_top - slab.z0_m) > DECK_COINCIDENCE_TOLERANCE_M:
            continue
        if bboxes_overlap(slab_box, outline_bbox(points)):
            return True
    return False


def _room_below(model: ResolvedModel, slab: ResolvedSolid,
                storey_elevation: dict[str, float]) -> bool:
    slab_box = outline_bbox(slab.outline)
    for room in model.rooms:
        if storey_elevation.get(room.storey, 0.0) >= slab.z0_m:
            continue
        if len(axis_ring(room)) >= 3 and point_in_bbox(outline_center(axis_ring(room)), slab_box):
            return True
    return False


def foundation_marks(model: ResolvedModel) -> FoundationMarks:
    """Assign F#/P#/FW#/S# marks — one mark per distinct scheduled type, tag-ordered. Read-only:
    every sheet shares it."""
    return memo(model, "foundation marks", lambda: _foundation_marks(model))


def _foundation_marks(model: ResolvedModel) -> FoundationMarks:
    marks = FoundationMarks()
    footing_keys: dict[tuple, str] = {}
    pad_keys: dict[tuple, str] = {}
    for solid in bearing_solids(model):
        if solid.category == "footing":
            key = _footing_key(model, solid)
            marks.footing[solid.tag] = footing_keys.setdefault(key, f"F{len(footing_keys) + 1}")
        else:
            key = _pad_key(model, solid)
            marks.pad[solid.tag] = pad_keys.setdefault(key, f"P{len(pad_keys) + 1}")
    wall_keys: dict[tuple, str] = {}
    for wall in foundation_walls(model):
        key = _wall_key(model, wall)
        marks.wall[wall.tag] = wall_keys.setdefault(key, f"FW{len(wall_keys) + 1}")
    for index, slab in enumerate(slabs_on_grade(model), start=1):
        marks.slab[slab.tag] = f"S{index}"
    bed_keys: dict[tuple, str] = {}
    for bed in sorted(model.footing_beddings, key=lambda item: item.tag):
        marks.bed[bed.tag] = bed_keys.setdefault(_bed_key(model, bed), f"B{len(bed_keys) + 1}")
    for index, beam in enumerate(grade_beams(model), start=1):
        marks.beam[beam.tag] = f"GB{index}"
    column_keys: dict[tuple, str] = {}
    for post in cast_columns(model):
        marks.column[post.tag] = column_keys.setdefault(
            _column_key(model, post), f"C{len(column_keys) + 1}")
    for index, sleeve in enumerate(cast_sleeves(model), start=1):
        marks.sleeve[sleeve.tag] = str(index)
    return marks


def _bed_key(model: ResolvedModel, bed: ResolvedFootingBedding) -> tuple:
    return (bed.aggregate, bed.geotextile, bed.drain_tile, drain_kind(model, bed),
            bed.perimeter_insulation_m, bed.cast_foam_in_aggregate,
            round(bed.z1_m - bed.z0_m, 3), round(bed.z0_m - bed.stone_z0_m, 3))


def drain_kind(model: ResolvedModel, bed: ResolvedFootingBedding) -> str:
    """Where a bed's water goes: ``sump``, ``bed``, ``soakaway``, ``daylight``, ``other``, or
    ``""`` when nothing says."""
    to = (bed.discharge_ref or (bed.drain_tile_spec.discharge if bed.drain_tile_spec else "")
          or "").strip()
    if not to:
        return "soakaway" if bed.soakaway_z0_m is not None else ""
    if to.lower() in ("sump", "soakaway", "daylight"):
        return to.lower()
    if any(other.tag == to for other in model.footing_beddings):
        return "bed"
    return "sump" if isinstance(model.plan.by_tag(to), Sump) else "other"


def _column_key(model: ResolvedModel, post) -> tuple:
    span = column_span(model, post)
    return (str(post.size), post.assembly, post.reinforcement.model_dump_json(),
            tuple(round(z, 3) for z in span) if span else str(post.height))


def column_span(model: ResolvedModel, post) -> tuple[float, float] | None:
    """The bottom and top of a post or column as built, meters: its authored height runs to
    the deck it carries, past the beam, the base and the cap."""
    found = [s for s in model.solids if s.tag == post.tag and s.category == "column"]
    return (min(s.z0_m for s in found), max(s.z1_m for s in found)) if found else None


def cast_columns(model: ResolvedModel) -> list:
    """Every ``Post`` that carries a cage, in tag order."""
    return sorted((e for e in model.plan.all_elements() if e.element_kind == "Post"
                   and getattr(e, "reinforcement", None) is not None), key=lambda e: e.tag)


def grade_beams(model: ResolvedModel) -> list[ResolvedSolid]:
    """Cast beams on any storey: a buried grade beam is foundation work."""
    return sorted((s for s in model.solids if s.category == "beam"
                   and is_cast_beam(model.plan, model.plan.by_tag(s.tag))), key=lambda s: s.tag)


def cast_sleeves(model: ResolvedModel) -> list:
    """Sleeves set before a foundation pour, north to south then west to east."""
    hosts = {w.tag for w in foundation_walls(model)}
    hosts.update(s.tag for s in (*bearing_solids(model), *slabs_on_grade(model)))
    return sorted((s for s in model.sleeves if s.host_slab in hosts),
                  key=lambda s: (-round(s.center[1], 1), s.center[0], s.tag))


def mark_order(mark: str) -> tuple[str, int]:
    prefix = mark.rstrip("0123456789")
    return prefix, int(mark[len(prefix):] or 0)


def mark_list(marks: Iterable[str]) -> str:
    """``FW1, FW2``; three or more in a row close up: ``S1 to S11``."""
    ordered = sorted(set(marks), key=mark_order)
    runs: list[list[str]] = []
    for mark in ordered:
        prefix, number = mark_order(mark)
        if runs and mark_order(runs[-1][-1]) == (prefix, number - 1):
            runs[-1].append(mark)
        else:
            runs.append([mark])
    return ", ".join(f"{run[0]} to {run[-1]}" if len(run) > 2 else ", ".join(run)
                     for run in runs)


def walls_text(marks: Iterable[str]) -> str:
    return f"wall{'s' if len(set(marks)) > 1 else ''} {mark_list(marks)}"


def _footing_key(model: ResolvedModel, solid: ResolvedSolid) -> tuple:
    authored = model.plan.by_tag(solid.tag)
    width = round(authored.width.inches, 1) if authored is not None else None
    depth = round(authored.depth.inches, 1) if authored is not None else None
    return ("footing", width, depth, round(solid.z0_m, 3), _mix_key(model, solid, authored),
            _steel_key(model, authored))


def _mix_key(model: ResolvedModel, solid: ResolvedSolid, authored) -> tuple:
    spec = concrete_spec_of(model.plan, getattr(authored, "assembly", None) or solid.assembly)
    return () if spec is None else (spec.fc_psi, getattr(spec.fiber, "dose_pcy", None))


def _steel_key(model: ResolvedModel, element) -> tuple:
    """The bars, cover and lap one mark stands for, so a mark never needs a second row of
    steel. A grounding electrode is not steel."""
    spec = getattr(element, "reinforcement", None)
    if not is_reinforced(spec):
        return (getattr(element, "vertical_reinforcement", None),)
    concrete = concrete_spec_of(model.plan, getattr(element, "assembly", None))
    return (tuple(bar.model_dump_json(exclude={"note", "continues_into"})
                  for bar in spec.bars if bar.role != "electrode"),
            str(spec.cover or getattr(concrete, "cover", None)), spec.lap_class)


def _pad_key(model: ResolvedModel, solid: ResolvedSolid) -> tuple:
    x0, y0, x1, y1 = outline_bbox(solid.outline)
    authored = model.plan.by_tag(solid.tag)
    return ("pad", round(x1 - x0, 3), round(y1 - y0, 3),
            round(solid.z1_m - solid.z0_m, 3), round(solid.z0_m, 3),
            _mix_key(model, solid, authored), _steel_key(model, authored))


def _wall_key(model: ResolvedModel, wall: ResolvedWall) -> tuple:
    return (wall.assembly, round(wall.thickness_m, 3), round(wall.z0_m, 3), round(wall.z1_m, 3),
            _steel_key(model, model.plan.by_tag(wall.tag)))


def footing_steps(model: ResolvedModel
                  ) -> list[tuple[ResolvedSolid, ResolvedSolid, tuple[float, float]]]:
    """``(lower, upper, where)`` for every place two touching footing runs bear apart.

    Two footings at different elevations on opposite sides of a site are two structures, not a
    step, so contact in plan is the test. Runs of one pair meeting at one spot count once.
    """
    footings = [(solid, Polygon(solid.outline)) for solid in bearing_solids(model)
                if solid.category == "footing"]
    steps: list[tuple[ResolvedSolid, ResolvedSolid, tuple[float, float]]] = []
    for index, (first, a) in enumerate(footings):
        for second, b in footings[index + 1:]:
            if (abs(first.z0_m - second.z0_m) <= STEP_ELEVATION_TOLERANCE_M
                    or a.distance(b) > STEP_ADJACENCY_GAP_M):
                continue
            reach = a.distance(b) / 2.0 + 0.01
            centre = a.buffer(reach).intersection(b.buffer(reach)).centroid
            lower, upper = sorted((first, second), key=lambda solid: solid.z0_m)
            if any(abs(lower.z0_m - low.z0_m) < 1e-3 and abs(upper.z0_m - up.z0_m) < 1e-3
                   and math.dist(at, (centre.x, centre.y)) < _SAME_STEP_M
                   for low, up, at in steps):
                continue
            steps.append((lower, upper, (centre.x, centre.y)))
    return steps
