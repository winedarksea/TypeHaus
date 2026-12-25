"""The level ladder beside a building section: one line a datum, words then elevation.

Each floor says its two planes apart: the finished floor people stand on, and the top of
joists or slab the crew builds to. The dimension string runs structure to structure.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace

from shapely.geometry import LineString, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.annotate import dim_text_box
from typehaus.emit.draw.detail_components.below_grade import footing_under
from typehaus.emit.draw.elevation_annotate import Level, feet_inches_signed, merged_levels
from typehaus.emit.draw.foundation_marks import foundation_marks, mark_list
from typehaus.emit.draw.lineweights import FAINT, REFERENCE
from typehaus.emit.draw.scene import (
    ArchDimension,
    NamedPoint,
    Polyline,
    SceneBuilder,
    Symbol,
    Text,
)
from typehaus.emit.draw.section_place import LEVEL_LINE, ClearPaper, broken_round, spread
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.typography import DIM_STRING_PT, level_difference, round_to_fraction
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.room_floor import room_finished_floor_elevation
from typehaus.resolve.solid_categories import is_pour_slab

LEVEL_LAYER = "A-ANNO-TEXT"
_LINE = 1.35              #: line pitch over the lettering size
_BLOCK_AIR_PT = 5.0
_CHAIN_AT_IN, _OVERALL_AT_IN, _TEXT_AT_IN = 0.30, 0.62, 0.95   #: from the ladder's edge, paper
_MARK_AT_IN = 0.45
#: How near a datum the drawn thing stands, model inches.
_MET_IN, _GRADE_NEAR_IN, _GRADE_MET_IN = 1.0, 12.0, 3.0


@dataclass(frozen=True)
class Rung:
    """One datum: its plane, its lines of text, and whether the floor string stops there."""

    z_in: float
    lines: tuple[str, ...]
    chained: bool = False
    grade: bool = False
    met_u: float | None = None   #: the right end of what a part view draws at this height


def rungs(model: ResolvedModel, plane: CutPlane, cut: Cut, crop=None) -> list[Rung]:
    """The datums this cut reaches, lowest first."""
    _u0, z0, _u1, z1 = cut.bounds
    finishes = _finished_floors(model, plane, crop)
    stories = {f"{primary.tag.upper()} FLOOR": primary for primary, _here in model.plan.levels()}
    top = max((s.elevation.meters for s in stories.values()), default=0.0)
    out = []
    for level in merged_levels(model):
        z = level.z_m / M_PER_IN
        if crop is not None and "GRADE" in level.labels and not any(
                abs(at - z) < _GRADE_MET_IN for run in cut.ground for _u, at in run):
            continue   # indoors, or where the ground stands at another height
        # A cut beside the ridge still says how high the ridge is.
        if z0 - 1.0 <= z <= z1 + 1.0 or (crop is None and "RIDGE" in level.labels):
            out.append(_rung(level, model, stories, finishes, top))
    return out


def rungs_met(model: ResolvedModel, plane: CutPlane, cut: Cut, crop) -> list[Rung]:
    """The datums a part view shows: a floor, plate or grade line it draws at that height."""
    walls = _ends(cut, {w.uid for w in model.walls})
    sills = _ends(cut, {s.uid for s in model.solids if s.category == "sill_plate"})
    floors = _ends(cut, {f.uid for f in model.floors}
                   | {s.uid for s in model.solids if is_pour_slab(s.category)})
    ground = [point for run in cut.ground for point in run]
    out = []
    for rung in rungs(model, plane, cut, crop):
        near = _GRADE_NEAR_IN if rung.grade else _MET_IN
        # A floor is met at its own deck before the walls that stand on it.
        kinds = (ground,) if rung.grade else (floors, walls) if rung.chained else (sills, walls)
        for ends in kinds:
            if met := [u for u, z in ends if abs(rung.z_in - z) < near]:
                out.append(replace(rung, met_u=max(met)))
                break
    return out


def foundation_rungs(model: ResolvedModel, cut: Cut) -> list[Rung]:
    """Where each footing drawn bears, and each foundation wall that stands on none, by its
    mark on the foundation plan."""
    marks = foundation_marks(model)
    found: dict[tuple[str, float], set[str]] = {}
    tops = []
    for solid in model.solids:
        shape = cut.by_uid.get(solid.uid) if solid.tag in marks.footing else None
        if shape is None or abs(shape.bounds[1] - solid.z0_m / M_PER_IN) > _MET_IN:
            continue   # the crop stops above its foot
        found.setdefault(("footing", solid.z0_m), set()).add(marks.footing[solid.tag])
        tops.append(shape.bounds[3])
    for wall in model.walls:
        shape = cut.by_uid.get(wall.uid) if wall.tag in marks.wall else None
        if shape is not None and abs(shape.bounds[1] - wall.z0_m / M_PER_IN) < _MET_IN \
                and footing_under(model, wall) is None \
                and not any(abs(top - shape.bounds[1]) < _MET_IN for top in tops):
            found.setdefault(("wall", wall.z0_m), set()).add(marks.wall[wall.tag])
    lines: dict[int, list[tuple[float, str]]] = {}
    for (what, z), names in found.items():   # one figure, one line
        lines.setdefault(round_to_fraction(z / M_PER_IN), []).append((
            z, f"Bottom of {what} {mark_list(names)} {feet_inches_signed(z)}"))
    return [Rung(at[0][0] / M_PER_IN, tuple(dict.fromkeys(text for _z, text in at)))
            for at in lines.values()]


def _ends(cut: Cut, uids: set[str]) -> list[tuple[float, float]]:
    """``(right end, height)`` of the bottom and top of each piece cut through ``uids``."""
    return [(part.bounds[2], z) for uid, shape in cut.by_uid.items() if uid in uids
            for part in getattr(shape, "geoms", (shape,)) for z in part.bounds[1::2]]


def level_lines(datums: Iterable[tuple[float, float, float]],
                lettering: BaseGeometry) -> list[Polyline]:
    """A light line at each ``(from, to, height)``, tying a level mark to what it measures."""
    return broken_round([Polyline(points=((u0, z), (u1, z)), layer="A-ANNO-DIMS",
                                  lineweight=FAINT, tag=LEVEL_LINE)
                         for u0, u1, z in datums if u1 > u0], LEVEL_LINE, lettering)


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
    dims = [_clear_of(d, ladder, paper.scale)
            for d in _strings(ladder, chain_u, overall_u)] if chain else []
    figures = union_all([box(*dim_text_box(d, 0.0, d.text_along, paper.scale)) for d in dims])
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
        b.extend(broken_round([Polyline(
            points=tuple(line), layer="A-ANNO-DIMS",
            lineweight=REFERENCE if rung.chained or rung.grade else FAINT)],
            "A-ANNO-DIMS", figures))
        paper.take_line(LineString(line).buffer(paper.inches(0.03)))
        b.add(Symbol(name="level-marker", insert=(chain_u, rung.z_in), layer="A-ANNO-SYMB"))
        for index, text in enumerate(rung.lines):
            at = (text_u, first - index * pitch)
            b.add(Text(anchor=at, content=text, height=pt * paper.per_pt, height_pt=pt,
                       layer=LEVEL_LAYER))
            paper.take(paper.text_box(at, text, pt, "left"))
    for node in dims:
        b.add(node.model_copy(update={"text": None}))
        (u, low), (_u, high) = node.p0, node.p1
        paper.take(box(u - paper.inches(0.2), low, u + paper.inches(0.05), high))


def _strings(ladder: list[Rung], chain_u: float, overall_u: float) -> list[ArchDimension]:
    """The floor to floor string and the overall one past it, each with its figure."""
    chained = [r for r in ladder if r.chained]
    if len(chained) < 2:   # one floor in the window: the whole of what is drawn
        chained = [ladder[0], ladder[-1]] if len(ladder) > 1 else []
    out = [_dimension(chain_u, lower, upper)
           for lower, upper in zip(chained, chained[1:], strict=False)]
    grade = next((r for r in ladder if r.grade), None)
    if grade is not None and len(chained) > 1 and chained[-1].lines[0].startswith(
            "ROOF RIDGE") and not (len(out) == 1 and abs(chained[0].z_in - grade.z_in) < _MET_IN):
        out.append(_dimension(overall_u, grade, chained[-1]))
    return out


def _clear_of(dim: ArchDimension, ladder: list[Rung], scale: float) -> ArchDimension:
    """``dim`` with its figure slid along the line to where no datum line crosses it."""
    _x0, z0, _x1, z1 = dim_text_box(dim, 0.0, 0.0, scale)
    room = (dim.p1[1] - dim.p0[1] - (z1 - z0)) / 2.0
    for share in (0.0, 0.2, -0.2, 0.4, -0.4, 0.6, -0.6, 0.8, -0.8):
        if not any(z0 + share * room < rung.z_in < z1 + share * room for rung in ladder):
            return dim.model_copy(update={"text_along": share * room})
    return dim


def _dimension(u: float, lower: Rung, upper: Rung) -> ArchDimension:
    p0, p1 = (u, lower.z_in), (u, upper.z_in)
    return ArchDimension(ends=(NamedPoint(xy=p0, name=lower.lines[0]),
                               NamedPoint(xy=p1, name=upper.lines[0])), p0=p0, p1=p1,
                         offset=0.0, text=level_difference(p0[1], p1[1]))
