"""The level ladder beside a building section: one line a datum, words then elevation.

Each floor says its two planes apart: the finished floor people stand on, and the top of
joists or slab the crew builds to. The dimension string runs structure to structure.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from shapely.geometry import LineString, box

from typehaus.emit.draw.elevation_annotate import Level, feet_inches_signed, merged_levels
from typehaus.emit.draw.lineweights import FAINT, REFERENCE
from typehaus.emit.draw.scene import (
    ArchDimension,
    NamedPoint,
    Polyline,
    SceneBuilder,
    Symbol,
    Text,
)
from typehaus.emit.draw.section_place import ClearPaper, spread
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.typography import DIM_STRING_PT
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.room_floor import room_finished_floor_elevation
from typehaus.resolve.solid_categories import is_pour_slab

LEVEL_LAYER = "A-ANNO-TEXT"
_LINE = 1.35              #: line pitch over the lettering size
_BLOCK_AIR_PT = 5.0
_CHAIN_AT_IN, _OVERALL_AT_IN, _TEXT_AT_IN = 0.30, 0.62, 0.95   #: from the ladder's edge, paper
_MARK_AT_IN = 0.45
_MET_IN, _GRADE_NEAR_IN = 1.0, 12.0   #: how near a datum the drawn thing stands, model inches


@dataclass(frozen=True)
class Rung:
    """One datum: its plane, its lines of text, and whether the floor string stops there."""

    z_in: float
    lines: tuple[str, ...]
    chained: bool = False
    grade: bool = False


def rungs(model: ResolvedModel, plane: CutPlane, cut: Cut, crop=None) -> list[Rung]:
    """The datums this cut reaches, lowest first."""
    _u0, z0, _u1, z1 = cut.bounds
    finishes = _finished_floors(model, plane, crop)
    stories = {f"{primary.tag.upper()} FLOOR": primary for primary, _here in model.plan.levels()}
    top = max((s.elevation.meters for s in stories.values()), default=0.0)
    out = []
    for level in merged_levels(model):
        z = level.z_m / M_PER_IN
        # A cut beside the ridge still says how high the ridge is.
        if z0 - 1.0 <= z <= z1 + 1.0 or (crop is None and "RIDGE" in level.labels):
            out.append(_rung(level, model, stories, finishes, top))
    return out


def rungs_met(model: ResolvedModel, plane: CutPlane, cut: Cut, crop) -> list[Rung]:
    """The datums a part view shows: a floor, plate or grade line it draws at that height."""
    building = {e.uid for group in (model.walls, model.floors) for e in group}
    building |= {s.uid for s in model.solids if is_pour_slab(s.category)
                 or s.category == "sill_plate"}
    ends = [z for uid, shape in cut.by_uid.items() if uid in building
            for part in getattr(shape, "geoms", (shape,)) for z in part.bounds[1::2]]
    grades = [z for run in cut.ground for _u, z in run]
    return [r for r in rungs(model, plane, cut, crop)
            if (any(abs(r.z_in - z) < _GRADE_NEAR_IN for z in grades) if r.grade
                else any(abs(r.z_in - z) < _MET_IN for z in ends))]


def elevation_rungs(model: ResolvedModel, roofs: Iterable[tuple[str, float]]) -> list[Rung]:
    """The datums beside an exterior elevation; ``roofs`` are the lower roofs it shows, by
    name and ridge (metres)."""
    stories = {f"{primary.tag.upper()} FLOOR": primary for primary, _here in model.plan.levels()}
    top = max((s.elevation.meters for s in stories.values()), default=0.0)
    out = [_rung(level, model, stories, {}, top) for level in merged_levels(model)]
    alike: dict[str, list[tuple[str, float]]] = {}
    for name, z in roofs:
        alike.setdefault(feet_inches_signed(z), []).append((name, z))
    for at, members in alike.items():
        first, *rest = sorted(name for name, _z in members)
        names = " and ".join((first, *(name[:1].lower() + name[1:] for name in rest)))
        out.append(Rung(members[0][1] / M_PER_IN, (f"{names} ridge {at}",)))
    return sorted(out, key=lambda rung: rung.z_in)


def _rung(level: Level, model: ResolvedModel, stories: dict, finishes: dict, top: float) -> Rung:
    at = feet_inches_signed(level.z_m)
    lines: list[str] = []
    floor = grade = ridge = False
    for label in level.labels:
        if label in stories:
            storey = stories[label]
            floor = True
            lines.append(storey_name(storey.tag).upper())
            found = [z for z in finishes.get(storey.tag, ()) if feet_inches_signed(z) != at]
            if found:
                low, high = feet_inches_signed(min(found)), feet_inches_signed(max(found))
                lines.append(f"Fin. floor {low}" + (f" to {high}" if high != low else ""))
            lines.append(f"{_structure(model, storey)} {at}")
        elif label == "GRADE":
            grade = True
            lines.append(f"FINISHED GRADE {at}")
        elif label == "RIDGE":
            ridge = True
            lines.append(f"ROOF RIDGE {at}")
        elif label.endswith("SILL PLATE"):
            lines.append(f"Top of sill plate {at}")
        else:
            eave = level.z_m > top + 1e-6 and len(model.roofs) > 0
            lines.append(f"Top of {'eave' if eave else 'wall'} plate {at}")
    lines += [note.replace("T.O. RAFTER", "Top of rafter") for note in level.notes]
    return Rung(level.z_m / M_PER_IN, tuple(lines), chained=floor or ridge, grade=grade)


FLOOR_WORDS = ("Top of joists", "Top of slab")


def _structure(model: ResolvedModel, storey) -> str:
    framed = any(f.storey == storey.tag for f in model.floors)
    poured = any(s.storey == storey.tag and is_pour_slab(s.category) for s in model.solids)
    return FLOOR_WORDS[0 if framed or not poured else 1]


def _finished_floors(model: ResolvedModel, plane: CutPlane, crop) -> dict[str, list[float]]:
    """``storey -> finished floors`` of the rooms the cut draws."""
    out: dict[str, list[float]] = {}
    for room in model.rooms:
        spans = ring_intervals(tuple(room.clear_face), plane)
        if not spans:
            continue
        z = room_finished_floor_elevation(model, room)
        if crop is not None:
            (u0, z0), (u1, z1) = crop
            if not z0 <= z <= z1 or not any(a < u1 and b > u0 for a, b in spans):
                continue
        out.setdefault(room.storey, []).append(z)
    return out


def emit_ladder(b: SceneBuilder, paper: ClearPaper, ladder: list[Rung], edge_u: float,
                reach: Callable[[float], float], chain: bool = True) -> None:
    """The ladder right of ``edge_u``; ``reach(z)`` is where a datum line leaves the drawing.
    Without its ``chain`` it is the marks and their elevations alone."""
    if not ladder:
        return
    pt = DIM_STRING_PT
    pitch = pt * _LINE * paper.per_pt
    chain_u = edge_u + paper.inches(_CHAIN_AT_IN)
    overall_u = edge_u + paper.inches(_OVERALL_AT_IN)
    text_u = edge_u + paper.inches(_TEXT_AT_IN if chain else _MARK_AT_IN)
    if not chain:
        chain_u = edge_u + paper.inches(0.08)
    heights = [len(r.lines) * pitch + _BLOCK_AIR_PT * paper.per_pt for r in ladder]
    # A block hangs from its first line, so it is that line the datum should meet.
    drop = [(len(r.lines) - 1) * pitch / 2.0 for r in ladder]
    centres = spread([r.z_in - d for r, d in zip(ladder, drop, strict=True)], heights)
    for rung, centre, down in zip(ladder, centres, drop, strict=True):
        first = centre + down
        elbow = text_u - paper.inches(0.22)
        line = [(reach(rung.z_in), rung.z_in), (elbow, rung.z_in)]
        if abs(first - rung.z_in) > 0.2 * pitch:
            line += [(text_u - paper.inches(0.10), first)]
        else:
            first = rung.z_in
        line.append((text_u - paper.inches(0.04), first))
        b.add(Polyline(points=tuple(line), layer="A-ANNO-DIMS",
                       lineweight=REFERENCE if rung.chained or rung.grade else FAINT))
        paper.take_line(LineString(line).buffer(paper.inches(0.03)))
        b.add(Symbol(name="level-marker", insert=(chain_u, rung.z_in), layer="A-ANNO-SYMB"))
        for index, text in enumerate(rung.lines):
            at = (text_u, first - index * pitch)
            b.add(Text(anchor=at, content=text, height=pt * paper.per_pt, height_pt=pt,
                       layer=LEVEL_LAYER))
            paper.take(paper.text_box(at, text, pt, "left"))
    if not chain:
        return
    chained = [r for r in ladder if r.chained]
    if len(chained) < 2:   # one floor in the window: the whole of what is drawn
        chained = [ladder[0], ladder[-1]] if len(ladder) > 1 else []
    for lower, upper in zip(chained, chained[1:], strict=False):
        _dimension(b, paper, chain_u, lower, upper)
    grade = next((r for r in ladder if r.grade), None)
    if grade is not None and len(chained) > 1 and chained[-1].lines[0].startswith("ROOF RIDGE"):
        _dimension(b, paper, overall_u, grade, chained[-1])


def _dimension(b: SceneBuilder, paper: ClearPaper, u: float, lower: Rung, upper: Rung) -> None:
    p0, p1 = (u, lower.z_in), (u, upper.z_in)
    b.add(ArchDimension(ends=(NamedPoint(xy=p0, name=lower.lines[0]),
                              NamedPoint(xy=p1, name=upper.lines[0])), p0=p0, p1=p1, offset=0.0))
    paper.take(box(u - paper.inches(0.2), lower.z_in, u + paper.inches(0.05), upper.z_in))
