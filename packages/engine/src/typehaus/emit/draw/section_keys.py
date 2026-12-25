"""The marked assemblies on a building section, and the tables that spell them out.

A mark says which build-up a wall, roof, floor or slab is, the same one on every sheet: a wall's
type off the floor plans, a slab's off the foundation plan, RF and FL for roofs and floors. The
table beside the drawing gives it in plain words, inside face first, with the R-value the
energy check graded.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.layer_words import (
    _build_up,
    _framing_words,
    _layer_words,
    _layers,
    _sheet,
    _studs,
    _words,
)
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.scene import Pt
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.section_linings import board_extent, board_words
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.stud_stack_note import stud_stacks
from typehaus.emit.draw.view_titles import (
    _assembly_words,
    roof_name,
    sentence,
    storey_name,
)
from typehaus.model.enums import LayerFunction
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.wall_abutment import CUT_NAME

ASSEMBLIES = "Assemblies"
_MIN_LAYERS = 2
ROOF, FLOOR = "RF", "FL"
#: How a section's table runs: from the roof down.
_ORDER = (ROOF, "EW", "IW", "CW", FLOOR, "S")
_MIN_SHOWN_IN2 = 60.0    #: a sliver of an assembly at a crop's edge takes no key


#: ``(point on it, which way clear paper lies, its mark on the foundation plan)``.
Target = tuple[Pt, Pt, str]


@dataclass(frozen=True)
class Key:
    """One assembly: its mark, its words, its R-values and where the cut shows it."""

    mark: str
    name: str
    build_up: str
    provided: str
    required: str
    targets: tuple[Target, ...]


@dataclass(frozen=True)
class _Found:
    mark: str
    ref: str
    name: str
    build_up: str
    targets: tuple[Target, ...]


def section_keys(model: ResolvedModel, cut: Cut, cropped: bool) -> list[Key]:
    """Roof, walls above grade, foundation walls, floors, slab: each mark once."""
    graded = _graded(model)
    marked: dict[str, list[_Found]] = {}
    for item in (*_roofs(model, cut), *_walls(model, cut, graded, cropped), *_floors(model, cut),
                 *_slabs(model, cut)):
        marked.setdefault(item.mark, []).append(item)
    out = []
    for mark in sorted(marked, key=key_order):
        found = marked[mark]
        values = dict.fromkeys(graded[f.ref] for f in found if f.ref in graded) or [("—", "—")]
        builds = " or ".join(dict.fromkeys(f.build_up for f in found))
        names = " or ".join(dict.fromkeys(f.name for f in found))
        provided, required = ("\nor ".join(dict.fromkeys(v[i] for v in values)) for i in (0, 1))
        out.append(Key(mark, names, builds, provided, required,
                       tuple(t for f in found for t in f.targets)))
    return out


def key_order(mark: str) -> tuple[int, int]:
    prefix = mark.rstrip("0123456789")
    return _ORDER.index(prefix) if prefix in _ORDER else len(_ORDER), int(mark[len(prefix):])


def roof_type_marks(model: ResolvedModel) -> dict[str, str]:
    """Roof assembly -> ``RF1``, lowest roof first."""
    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    refs = dict.fromkeys(r.assembly for r in sorted(
        model.roofs, key=lambda r: (levels.get(r.storey, 0.0), r.tag)))
    return {ref: f"{ROOF}{i}" for i, ref in enumerate(refs, 1)}


def floor_type_marks(model: ResolvedModel) -> dict[str, str]:
    """A floor's build-up in words -> ``FL1``, lowest floor first."""
    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    words = dict.fromkeys(_floor_words(model, f.tag) for f in sorted(
        model.floors, key=lambda f: (levels.get(f.storey, 0.0), f.tag)))
    return {text: f"{FLOOR}{i}" for i, text in enumerate(filter(None, words), 1)}


def _graded(model: ResolvedModel) -> dict[str, tuple[str, str]]:
    """``assembly or slab tag -> (provided, required)``, off the energy check's own rows."""
    from typehaus.checks.code.mn_energy import evaluate_envelope

    out = {}
    for row in evaluate_envelope(model, model.plan, drawn_place(model).climate):
        if row.role in ("window", "door"):
            continue
        if row.verdict == "n/a":
            out[row.component] = ("—", "None")
        else:
            out[row.component] = (row.provided.replace(", ", "\n"),
                                  row.required.replace(" (", "\n("))
    return out


def _roofs(model: ResolvedModel, cut: Cut) -> Iterable[_Found]:
    marks = roof_type_marks(model)
    by: dict[str, list[BaseGeometry]] = {}
    for roof in model.roofs:
        shape = cut.by_uid.get(roof.uid)
        if shape is not None and shape.area > _MIN_SHOWN_IN2:
            by.setdefault(roof.assembly, []).append(shape)
    for ref, shapes in by.items():
        yield _Found(marks[ref], ref, _roof_name(model, ref, alone=len(marks) == 1),
                     _build_up(model, ref, "rafters"),
                     ((_on(max(shapes, key=lambda s: s.area), 0.72, 0.5), (0.5, 0.86), ""),))


def _roof_name(model: ResolvedModel, ref: str, alone: bool) -> str:
    """``House roof, 6:12``: every roof built this way, and its pitch where they share one."""
    roofs = [r for r in model.roofs if r.assembly == ref]
    names = dict.fromkeys(roof_name(model, r.tag) for r in roofs)
    pitches = {f"{p.rise:g}:{p.run:g}" for r in roofs
               if (p := getattr(model.plan.by_tag(r.tag), "pitch", None)) is not None}
    return ("Roof" if alone else ", ".join(names)) + (
        f", {next(iter(pitches))}" if len(pitches) == 1 else "")


def _walls(model: ResolvedModel, cut: Cut, graded: dict, cropped: bool) -> Iterable[_Found]:
    from typehaus.emit.draw.floor_sheet.wall_types import typed_walls
    from typehaus.emit.draw.section_walls import free_walls

    types, free = typed_walls(model), {w.tag for w in free_walls(model)}
    pours = foundation_marks(model).wall
    u_lo, _z, u_hi, _z1 = cut.bounds
    by: dict[tuple[str, str], list[tuple[BaseGeometry, object]]] = {}
    for wall in model.walls:
        shape = cut.by_uid.get(wall.uid)
        if shape is None or shape.area < _MIN_SHOWN_IN2 or wall.tag not in types:
            continue
        u0, _z0, u1, _z1 = shape.bounds
        if u1 - u0 > 2.0 * wall.thickness_m / M_PER_IN + 6.0:
            continue   # seen along
        mark = types[wall.tag][0]
        if not mark.startswith("IW") or wall.assembly in graded or cropped:
            by.setdefault((mark, wall.assembly), []).append((shape, wall))
    for (mark, ref), members in sorted(by.items(), key=lambda kv: kv[1][0][0].bounds[0]):
        layers = _layers(model, ref)
        wall = members[0][1]
        if len(layers) < _MIN_LAYERS and not wall.is_foundation:
            continue
        below = wall.is_foundation
        by_pour: dict[str, list] = {}   # each foundation plan's mark for it is said once a side
        for member in members:
            by_pour.setdefault(pours.get(member[1].tag, "") if below else "", []).append(member)
        targets = []
        for pour, shape in ((pour, shape) for pour, alike in by_pour.items()
                            for shape in _ends(alike)):
            middle = shape.centroid.x
            outward = -1.0 if middle - u_lo < u_hi - middle else 1.0
            targets.append((_on(shape, 0.5, 0.42 if below else 0.6),
                            (-outward if below else outward, 0.0), pour))
        name = _wall_name(model, ref)
        what = ("retaining wall" if wall.tag in free else "foundation wall" if below else
                "exterior wall" if ref in graded or mark.startswith("EW") else "wall")
        name = name.replace("wall", what) if "wall" in name else f"{name} {what}"
        kind = types[wall.tag][1]
        remarks = kind.remarks.lower().replace("; ", ", ")
        words = _build_up(model, ref, "studs",
                          covered=_against(model, wall) if kind.remarks else "")
        if kind.stud:
            words = words.replace(" studs", f" {kind.stud} studs", 1)
        yield _Found(mark, ref, name + f" ({remarks})" * bool(remarks), words, tuple(targets))


def _against(model: ResolvedModel, wall) -> str:
    """What stands on a garage-to-house wall's outer sheathing: the garage's board, and the siding
    only where the wall runs on above the garage roof. ``""`` where the siding covers the wall."""
    from typehaus.emit.draw.floor_sheet.wall_types import lining_wall

    clad = [la for la in wall.layers if la.function == "cladding"]
    if any(f"-{CUT_NAME}-" not in la.name for la in clad) \
            or (lining := lining_wall(model, wall)) is None:
        return ""
    board = f"{board_words(model, lining)} on the garage side, {board_extent(model, lining)}"
    return board + "; siding only where the garage does not cover it" * bool(clad)


def _wall_name(model: ResolvedModel, ref: str) -> str:
    core = next((la for la in _layers(model, ref)
                 if la.function is LayerFunction.STRUCTURE), None)
    name = (_assembly_words(model, ref) or "wall").partition(" with ")[0]
    if core is not None and core.framing is None and not any(
            word in name for word in ("concrete", "ICF", "block", "masonry")):
        studs = _studs(model, core)
        name = (studs.removesuffix(" studs") if studs
                else _words(model, core.material_ref)) + " wall"
    return sentence(name)


def _ends(members: list) -> list[BaseGeometry]:
    """The wall nearest each side of the drawing; one for a single wall line."""
    left, right = _side(members, min)[0], _side(members, max)[0]
    return [left] if right.centroid.x - left.centroid.x < 12.0 else [left, right]


def _side(members: list, pick) -> tuple:
    """The biggest piece of the wall line nearest one side of the drawing."""
    edge = pick(m[0].centroid.x for m in members)
    return max((m for m in members if abs(m[0].centroid.x - edge) < 12.0),
               key=lambda m: m[0].area)


def _floor_words(model: ResolvedModel, tag: str) -> str:
    """A framed floor's build-up from the top down, ``""`` for anything else."""
    authored = model.plan.by_tag(tag)
    joists = getattr(authored, "joists", None)
    if joists is None:
        return ""
    parts = [_framing_words(joists.member, joists.spacing, "joists", None)]
    deck = getattr(authored, "subfloor", None)
    if deck is not None:
        parts.insert(0, _sheet(model, deck.material_ref, deck.thickness.inches))
    for layer in getattr(authored, "ceiling_below", None) or ():
        if (words := _layer_words(model, layer, "joists")) is not None:
            parts.append(f"{words} ceiling")
    return ", ".join(parts)


def _floors(model: ResolvedModel, cut: Cut) -> Iterable[_Found]:
    by: dict[str, list[BaseGeometry]] = {}
    for floor in model.floors:
        shape = cut.by_uid.get(floor.uid)
        if shape is not None and (text := _floor_words(model, floor.tag)):
            by.setdefault(text, []).append(shape)
    marks = floor_type_marks(model)
    for text, shapes in by.items():
        shape = max(shapes, key=lambda s: s.bounds[2] - s.bounds[0])
        yield _Found(marks[text], f"floor/{text}", "Floor", text,
                     ((_on(shape, 0.3, 0.5), (0.0, -1.0), ""),))


def _slabs(model: ResolvedModel, cut: Cut) -> Iterable[_Found]:
    """The widest slab of each build-up, by its own mark on the foundation plan."""
    marks = foundation_marks(model).slab
    by: dict[str, tuple[BaseGeometry, str]] = {}
    for solid in sorted(model.solids, key=lambda s: s.tag):
        shape = cut.by_uid.get(solid.uid)
        if (shape is None or solid.tag not in marks or not solid.assembly
                or solid.derived or not _in_dwelling(model, solid)):
            continue
        held = by.get(solid.assembly)
        if held is None or shape.area > held[0].area:
            by[solid.assembly] = (shape, solid.tag)
    for ref, (shape, tag) in by.items():
        yield _Found(marks[tag], tag, "Concrete slab", _build_up(model, ref, ""),
                     ((_on(shape, 0.35, 0.5), (0.0, 1.0), ""),))


def _in_dwelling(model: ResolvedModel, solid) -> bool:
    return any(solid.storey == storey.tag for building in model.plan.buildings()
               if building.kind == "dwelling" for storey in model.plan.storeys_of(building.tag))


def _pieces(shape: BaseGeometry) -> list:
    return list(getattr(shape, "geoms", [shape]))


def _on(shape: BaseGeometry, across: float, up: float) -> Pt:
    """A point inside ``shape`` near ``across``/``up`` of its largest piece."""
    from shapely.geometry import LineString

    piece = max(_pieces(shape), key=lambda g: g.area)
    u0, z0, u1, z1 = piece.bounds
    u = u0 + across * (u1 - u0)
    chord = piece.intersection(LineString([(u, z0 - 1.0), (u, z1 + 1.0)]))
    if chord.is_empty:
        point = piece.representative_point()
        return (point.x, point.y)
    # The longest solid run on the chord, so the dot never lands in an opening.
    lows = max(_pieces(chord), key=lambda g: g.length).bounds
    return (u, lows[1] + up * (lows[3] - lows[1]))


# --- the tables --------------------------------------------------------------------------
def section_blocks(model: ResolvedModel, keys: list[Key], *, stacks: bool,
                   footings: bool, steel: ScheduleTable | None = None,
                   cut: Cut | None = None) -> list[ScheduleBlock]:
    """What stands beside the drawing: assemblies, the ``steel`` it draws, stud lengths, how to
    read the levels."""
    from typehaus.emit.draw.section_paving import paving_note
    from typehaus.emit.draw.view_index import view_index

    blocks: list[ScheduleBlock] = []
    if keys:
        blocks.append(ScheduleTable(
            ASSEMBLIES, ("Mark", "Assembly", "R-value", "Required"),
            tuple((k.mark, f"{k.name}: {k.build_up}", k.provided, k.required) for k in keys),
            notes=("Walls and roof are listed from the inside out, floors from the top down.",)))
    if steel is not None and steel.rows:
        blocks.append(steel)
    rows = stud_stacks(model) if stacks else []
    if rows:
        blocks.append(ScheduleTable(
            "Wall framing heights", ("Floor", "Bearing studs", "Partition studs",
                                     "Subfloor to joists above"),
            tuple((storey_name(r.storey), r.bearing, r.partition, r.overall) for r in rows),
            notes=("Walls stand on the subfloor. Bearing walls: one sole plate, two top plates. "
                   "Partitions stop short of the structure above.",)))
    index = view_index(model)
    zero = next((s for s, _here in model.plan.levels() if abs(s.elevation.meters) < 1e-6), None)
    notes = []
    if zero is not None:
        on = "top of joists" if any(f.storey == zero.tag for f in model.floors) else "top of slab"
        notes.append(f"Elevation 0'-0\" is the {storey_name(zero.tag).lower()} {on}. "
                     "Heights between floors are structure to structure.")
    notes.append("CLG is the clear height, finished floor to finished ceiling.")
    blocks.append(NoteBlock("Levels", tuple(notes), numbered=False))
    if footings and (sheet := index.series("foundation.plan")):
        blocks.append(NoteBlock("Foundation", (
            f"FW, F and B are the marks of the foundation plan. Reinforcement, bearing and "
            f"drainage: see {sheet}.",), numbered=False))
    return blocks + (paving_note(model, cut, keys) if cut is not None else [])


def block_lines(blocks: Iterable[ScheduleBlock]) -> tuple[str, ...]:
    """The same content as plain notes, for a section drawn away from its sheet."""
    out: list[str] = []
    for block in blocks:
        out.append(f"{block.title.upper()}:")
        if isinstance(block, ScheduleTable):
            for row in block.rows:
                if isinstance(row, str):   # a section row
                    out.append(f"{row}:")
                    continue
                named = zip(block.columns[1:], row[1:], strict=True)
                cells = [c.replace("\n", ", ") if head == "Assembly"
                         else f"{head.lower().replace('r-value', 'R-value')} "
                              + c.replace("\n", " ")
                         for head, c in named if c not in ("", "—")]
                out.append(f"{row[0]}: {', '.join(cells)}")
        out += list(block.notes)
    return tuple(out)
