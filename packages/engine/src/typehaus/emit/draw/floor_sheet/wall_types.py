"""Wall types: a mark for each way a wall is built, where it stands, and its table.

A type is what a framer and an insulator read: the studs, the insulation, the board on each
face, the siding where walls alike but for it need telling apart, whether it carries a drain.
Marks run over the whole house, so IW3 is IW3 on every plan and section.
The commonest type of a class on a sheet is given once, in the table's note; the rest are marked.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, replace
from types import SimpleNamespace

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.checks.code.mn_energy_walls import nominal_r
from typehaus.emit.draw._shared import is_masonry_host, to_in
from typehaus.emit.draw.datum import drawn_from, model_at_level
from typehaus.emit.draw.floor_sheet.canvas import HARD, TAG, Canvas
from typehaus.emit.draw.floor_sheet.outdoor import risers
from typehaus.emit.draw.floor_sheet.walls import cut_walls, floor_z
from typehaus.emit.draw.foundation_marks import mark_order
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.takeoff.stone_pieces import inches_text

SYMBOL = "A-ANNO-SYMB"
#: Beside FW, a foundation wall, and SW, a shear wall: a mark ending in W is a wall.
WALL_CLASSES = {"CW": "Concrete or masonry", "EW": "Exterior", "IW": "Interior"}
_BOX_H_IN = 0.17
_SHORT_IN = 20.0          #: a shorter piece of wall takes no mark of its own
_PLAIN = "regular"        #: board of no fire grade
_CARRIES = ("drain", "vent")


@dataclass(frozen=True)
class WallType:
    letter: str
    build: str
    insulation: str
    faces: str
    remarks: str
    siding: str = ""


@dataclass(frozen=True)
class SheetWalls:
    """The types one sheet cuts, by mark, and the marks its note stands for."""

    types: dict[str, WallType]
    typical: tuple[str, ...]
    foundation: str = ""   #: the foundation plan's sheet, which marks the same walls FW


def _kind(model: ResolvedModel, wall: ResolvedWall, parting: frozenset[str],
          pipes: list) -> WallType | None:
    library = model.plan.library
    assembly = library.resolve_assembly(wall.assembly) if wall.assembly else None
    if assembly is None or getattr(assembly, "role", None) == "lining":
        return None
    layers = [layer for layer in assembly.layers if layer.thickness.inches > 0.05]
    core = next((i for i, layer in enumerate(layers) if layer.function.value == "structure"), None)
    if core is None:
        return None
    nominal = nominal_r(assembly, library)
    masonry = is_masonry_host(wall)
    if masonry:
        word = "concrete" if "concrete" in layers[core].material_ref else (
            "block" if "block" in layers[core].material_ref else "brick")
        build = f"{inches_text(_eighth(layers[core].thickness.inches))} {word}"
    else:
        framing = layers[core].framing
        depth = layers[core].thickness.inches
        if framing is None and depth not in (3.5, 5.5, 7.25):
            return None  # a skin on posts, not a framed wall
        member = framing.member if framing is not None else f"2x{math.ceil(depth)}"
        gap = framing.spacing.inches if framing is not None and framing.spacing else 16.0
        staggered = framing is not None and getattr(framing.layout, "value", "") == "staggered"
        build = f"{member} {'staggered studs' if staggered else 'studs'}, {gap:g}\" o.c."
        if staggered and framing.plate_member:
            build = f"{member} staggered on {framing.plate_member}, {gap:g}\" o.c."
    outside = masonry and wall.is_foundation or any(
        layer.function == "cladding" for layer in wall.layers)
    remarks = []
    if wall.tag in parting:
        remarks.append("Garage to house")
    if not masonry and not outside and _carries(wall, pipes):
        remarks.append("Pipe inside")
    faces = "" if masonry else _faces(library, wall, outside)
    if wall.tag in parting and (board := _lining(model, wall)):
        faces = "Both faces" if (faces, board) == ("Room face", _PLAIN) else \
            f"{faces}; " * bool(faces) + f"{board} on garage face"
    return WallType("CW" if masonry else "EW" if outside else "IW", build, _insulation(nominal),
                    faces, "; ".join(remarks), "" if masonry else _siding(library, wall))


def _siding(library, wall: ResolvedWall) -> str:
    ref = next((la.material_ref for la in wall.layers if la.function == "cladding"), None)
    material = library.material(ref) if ref else None
    return re.split(r"[,;:(—]", material.name)[0].strip() if material is not None else ""


def _eighth(value: float) -> float:
    return round(value * 8.0) / 8.0


def _insulation(nominal: tuple[float, float] | None) -> str:
    if nominal is None:
        return "See specifications"
    cavity, continuous = nominal
    parts = [f"R-{cavity:.0f}"] if cavity >= 1 else []
    parts += [f"R-{continuous:.0f} cont."] if continuous >= 1 else []
    return " + ".join(parts) or "None"


def _faces(library, wall: ResolvedWall, outside: bool) -> str:
    """The board on each face as built, a room's own lining with it."""
    layers = [layer for layer in wall.layers if layer.thickness_m > 0.001]
    core = next((i for i, layer in enumerate(layers) if layer.function == "structure"), 0)
    sides = [layers[:core], layers[core + 1:]]
    if outside:
        clad = next((i for i, side in enumerate(sides)
                     if any(layer.function == "cladding" for layer in side)), 1)
        del sides[clad]
    boards = [_board(library, side) for side in sides]
    boards = [b for b in boards if b]
    if not boards:
        return ""
    if len(set(boards)) == 1:
        where = "room face" if outside else "both faces" if len(boards) == 2 else "one face"
        return where.capitalize() if boards[0] == _PLAIN else f"{boards[0]}, {where}"
    return "; ".join(sorted(boards))


def _board(library, layers) -> str:
    """Gypsum by the grade a rating asks for; the finish schedule has the rest."""
    for layer in layers:
        grade = getattr(library.material(layer.material_ref), "gypsum_type", None)
        if grade is not None:
            word = {"type-x": "Type X", "type-c": "Type C"}.get(str(getattr(grade, "value", grade)))
            return f"{inches_text(_eighth(layer.thickness_m / M_PER_IN))} {word}" if word \
                else _PLAIN
    return ""


def _lining(model: ResolvedModel, wall: ResolvedWall) -> str:
    """The board of a lining wall that stands against ``wall``."""
    line, reach = LineString(wall.axis), wall.thickness_m + 0.05
    for other in model.walls:
        assembly = model.plan.library.resolve_assembly(other.assembly) if other.assembly else None
        if getattr(assembly, "role", None) == "lining" and LineString(other.axis).intersection(
                line.buffer(reach, cap_style=2)).length > 0.5:
            return _board(model.plan.library, other.layers)
    return ""


def _carries(wall: ResolvedWall, pipes: list[Point]) -> bool:
    core = [Polygon(layer.polygon).buffer(0) for layer in wall.layers
            if layer.function == "structure" and len(layer.polygon) >= 3]
    return any(shape.contains(at) for shape in core for at in pipes)


def parting_walls(model: ResolvedModel) -> frozenset[str]:
    """Walls with a garage on one side and the dwelling on the other (IRC R302.6)."""
    from typehaus.checks.code.mn_residential.fire_separation import (
        _dwelling_rooms,
        _separating_walls,
    )

    ctx, found = SimpleNamespace(model=model, plan=model.plan), set()
    for room in model.rooms:
        if str(room.occupancy) == "garage" and len(room.clear_face) >= 3:
            found |= {w.tag for w, _room in _separating_walls(ctx, room,
                                                              _dwelling_rooms(ctx, room))}
    return frozenset(found)


def plan_types(house: ResolvedModel, storey: str) -> dict[str, WallType]:
    """The type of each wall the plan of ``storey`` cuts."""
    kinds = _house_kinds(house)[0]
    return {w.tag: kinds[w.tag] for w in cut_walls(model_at_level(house, storey), storey)
            if w.tag in kinds}


def _marks(house: ResolvedModel) -> dict[WallType, str]:
    return _house_kinds(house)[1]


def typed_walls(model: ResolvedModel) -> dict[str, tuple[str, WallType]]:
    """Wall tag -> the mark the plans give it, and its type."""
    kinds, marks = _house_kinds(drawn_from(model))
    return {tag: (marks[kind], kind) for tag, kind in kinds.items()}


def _house_kinds(house: ResolvedModel) -> tuple[dict[str, WallType], dict[WallType, str]]:
    return memo(house, "wall_types", lambda: _typed(house))


def _typed(house: ResolvedModel) -> tuple[dict[str, WallType], dict[WallType, str]]:
    parting, kinds = parting_walls(house), {}
    for primary, _here in house.plan.levels():
        model = model_at_level(house, primary.tag)
        at_z = floor_z(model, primary.tag) + PLAN_CUT_HEIGHT_M
        pipes = [Point(at) for system in _CARRIES for at in risers(house, system, at_z)]
        for wall in cut_walls(model, primary.tag):
            kinds[wall.tag] = _kind(model, wall, parting, pipes)
    on_plan = set(kinds)
    # Curbs, frost walls and knee walls only a section shows are numbered after the plans'.
    for wall in house.walls:
        if wall.tag not in kinds:
            kinds[wall.tag] = _kind(house, wall, parting, [])
    sidings: dict[WallType, set[str]] = {}
    for kind in filter(None, kinds.values()):
        sidings.setdefault(replace(kind, siding=""), set()).add(kind.siding)
    found = {tag: kind if len(sidings[replace(kind, siding="")]) > 1 else replace(kind, siding="")
             for tag, kind in kinds.items() if kind is not None}
    planned = {found[tag] for tag in on_plan if tag in found}
    marks, count = {}, Counter()
    for kind in sorted(set(found.values()), key=lambda k: (
            k.letter, k not in planned, bool(k.remarks), k.build, k.insulation, k.faces,
            k.siding)):
        count[kind.letter] += 1
        marks[kind] = f"{kind.letter}{count[kind.letter]}"
    return found, marks


def emit_wall_marks(c: Canvas, house: ResolvedModel, storey: str) -> SheetWalls:
    """Every wall of a type its class's typical is not, marked beside it."""
    kinds, marks = plan_types(house, storey), _marks(house)
    model = model_at_level(house, storey)
    walls = [w for w in cut_walls(model, storey) if w.tag in kinds and c.holds(_middle(w))]
    lengths: dict[str, Counter] = {}
    for wall in walls:
        kind = kinds[wall.tag]
        lengths.setdefault(kind.letter, Counter())[kind] += LineString(wall.axis).length
    typical = {counts.most_common(1)[0][0] for letter, counts in lengths.items()
               if letter != "CW"}
    for kind, lines in _runs(walls, kinds).items():
        if kind in typical:
            continue
        for line, thick in lines:
            if line.length >= _SHORT_IN:
                _mark(c, line, thick, marks[kind])
    shown = {marks[kind]: kind for counts in lengths.values() for kind in counts}
    return SheetWalls(dict(sorted(shown.items(), key=lambda kv: mark_order(kv[0]))),
                      tuple(sorted(marks[k] for k in typical)),
                      view_index(house).cite("foundation.plan"))


def _runs(walls: Iterable[ResolvedWall], kinds) -> dict[WallType, list]:
    """Walls of one type in one line, joined end to end, model inches."""
    out: dict[WallType, list] = {}
    for wall in walls:
        a, b = (to_in(p) for p in wall.axis)
        line, thick = LineString([a, b]), wall.thickness_m / M_PER_IN
        group = out.setdefault(kinds[wall.tag], [])
        for i, (other, other_thick) in enumerate(group):
            joined = LineString([*other.coords, *line.coords]).minimum_rotated_rectangle
            if other.distance(line) < 40.0 and joined.area < 4.0 * max(other.length, 1.0):
                ends = max(((p, q) for p in (*other.coords, a, b) for q in (*other.coords, a, b)),
                           key=lambda pair: Point(pair[0]).distance(Point(pair[1])))
                group[i] = (LineString(ends), max(thick, other_thick))
                break
        else:
            group.append((line, thick))
    return out


def _middle(wall: ResolvedWall) -> tuple[float, float]:
    (ax, ay), (bx, by) = wall.axis
    return ((ax + bx) / 2 / M_PER_IN, (ay + by) / 2 / M_PER_IN)


def _mark(c: Canvas, line: LineString, thick: float, text: str) -> None:
    (ax, ay), (bx, by) = line.coords[0], line.coords[-1]
    tx, ty = (bx - ax) / line.length, (by - ay) / line.length
    w, h = c.size(text, TAG)[0] + 0.10 * c.per, _BOX_H_IN * c.per
    half = (abs(ty) * w + abs(tx) * h) / 2.0
    spots = []
    for t in [i / 20.0 for i in range(1, 20)]:
        for side in (1, -1):
            for step in range(20):
                off = side * (thick / 2.0 + half + (0.10 + 0.07 * step) * c.per)
                at = line.interpolate(t, normalized=True)
                spots.append(((at.x - ty * off, at.y + tx * off),
                              0.5 * step + abs(t - 0.5) * 0.8))
    found = c.best((w, h), [s for s in spots if c.holds(s[0])])
    if found is None or found[1] >= HARD:
        c.lose(text, line.bounds, detail="no clear paper for this wall type mark")
        return
    x, y = found[0]
    ring = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    near = line.interpolate(line.project(Point(x, y)))
    lead = LineString([(x, y), (near.x, near.y)]).difference(ring)
    if not lead.is_empty:
        c.line(list(lead.coords), SYMBOL, REFERENCE, fixed=True)
    c.mask(ring.bounds)
    c.line(list(ring.exterior.coords), SYMBOL, LIGHT, fixed=True)
    c.text((x, y), text, TAG, layer=SYMBOL, hard=False)


def wall_table(sheet: SheetWalls) -> ScheduleTable | None:
    if not sheet.types:
        return None
    rows = [(mark, kind.build, kind.insulation, kind.faces or "-",
             "; ".join(filter(None, (kind.siding, kind.remarks))) or "-")
            for mark, kind in sheet.types.items()]
    heads = ["Mark", "Core", "Insulation", "Gypsum", "Remarks"]
    for i in (4, 3):
        if all(row[i] == "-" for row in rows):
            del heads[i]
            rows = [(*row[:i], *row[i + 1:]) for row in rows]
    names = [f"{WALL_CLASSES[mark_order(m)[0]].lower()} walls are {m}" for m in sheet.typical]
    note = (f"Unless marked, {' and '.join(names)}. " if names else "") + \
        "Insulation is the labeled R-value in the studs, then continuous (cont.). " \
        "A pipe is a drain or vent. Marks run through the whole house, sections too."
    if sheet.foundation and any(mark.startswith("CW") for mark in sheet.types):
        note += f" {sheet.foundation} marks concrete walls FW, by height and reinforcement."
    return ScheduleTable("WALL TYPES ON THIS SHEET", tuple(heads), tuple(rows), notes=(note,))
