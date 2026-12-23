"""Lettered assemblies on a building section, and the tables that spell them out.

A key says which build-up a wall, roof or floor is; the table beside the drawing gives it in
plain words, inside face first, with the R-value the energy check graded.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass

from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.plan_labels import inches_fraction
from typehaus.emit.draw.scene import Pt
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.stud_stack_note import stud_stacks
from typehaus.emit.draw.view_titles import (
    _NOMINAL,
    _assembly_words,
    roof_name,
    sentence,
    storey_name,
)
from typehaus.model.assembly import PartitionLayout
from typehaus.model.enums import LayerFunction
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.solid_categories import is_pour_slab

ASSEMBLIES = "Assemblies"
_COATING_IN = 0.02
_MIN_LAYERS = 2
_SPACING_IN = 16.0       #: what the framing solver lays an unspaced wall at
_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
#: Assembly row -> letter, shared by the views of one sheet.
_SHEET: ContextVar[dict[tuple, str] | None] = ContextVar("_SHEET", default=None)
_MIN_SHOWN_IN2 = 60.0    #: a sliver of an assembly at a crop's edge takes no key


@dataclass(frozen=True)
class Key:
    """One assembly: its letter, its words, its R-values and where the cut shows it."""

    letter: str
    name: str
    build_up: str
    provided: str
    required: str
    targets: tuple[tuple[Pt, Pt], ...]   #: ``(point on it, which way clear paper lies)``


@dataclass(frozen=True)
class _Found:
    rank: int
    ref: str
    name: str
    build_up: str
    targets: tuple[tuple[Pt, Pt], ...]


def section_keys(model: ResolvedModel, cut: Cut, cropped: bool) -> list[Key]:
    """Roof, walls above grade, foundation walls, floors, slab: each build-up once."""
    graded = _graded(model)
    found = [*_roofs(model, cut), *_walls(model, cut, graded, cropped), *_floors(model, cut),
             *_slabs(model, cut)]
    rows: dict[tuple, tuple] = {}   # two assemblies that read alike take one letter
    for item in sorted(found, key=lambda f: f.rank):
        row = (item.name, item.build_up, *graded.get(item.ref, ("—", "—")))
        rows[row] = rows.get(row, ()) + item.targets
    given = _SHEET.get()
    given = {} if given is None else given
    for row in rows:
        turn, at = divmod(len(given), len(_LETTERS))
        given.setdefault(row, (_LETTERS[turn - 1] if turn else "") + _LETTERS[at])
    return [Key(given[row], *row, targets) for row, targets in rows.items()]


@contextmanager
def one_lettering() -> Iterator[None]:
    """Sections built in here letter equal assemblies alike and no two others the same."""
    token = _SHEET.set({})
    try:
        yield
    finally:
        _SHEET.reset(token)


def _graded(model: ResolvedModel) -> dict[str, tuple[str, str]]:
    """``assembly or slab tag -> (provided, required)``, off the energy check's own rows."""
    from typehaus.checks.code.mn_energy import evaluate_envelope

    out = {}
    for row in evaluate_envelope(model, model.plan):
        if row.role in ("window", "door"):
            continue
        if row.verdict == "n/a":
            out[row.component] = ("—", "None")
        else:
            out[row.component] = (row.provided.replace(", ", "\n"),
                                  row.required.replace(" (", "\n("))
    return out


def _roofs(model: ResolvedModel, cut: Cut) -> Iterable[_Found]:
    by: dict[str, list[BaseGeometry]] = {}
    pitches: dict[int, str] = {}
    for roof in model.roofs:
        shape = cut.by_uid.get(roof.uid)
        if shape is not None and shape.area > _MIN_SHOWN_IN2:
            by.setdefault(roof.assembly, []).append(shape)
            pitch = getattr(model.plan.by_tag(roof.tag), "pitch", None)
            pitches[id(shape)] = f", {pitch.rise:g}:{pitch.run:g}" if pitch is not None else ""
    for ref, shapes in by.items():
        shape = max(shapes, key=lambda s: s.area)
        name = "Roof" if len(by) == 1 else next(
            roof_name(model, r.tag) for r in model.roofs if cut.by_uid.get(r.uid) is shape)
        yield _Found(0, ref, name + pitches[id(shape)], _build_up(model, ref, "rafters"),
                     ((_on(shape, 0.72, 0.5), (0.5, 0.86)),))


def _walls(model: ResolvedModel, cut: Cut, graded: dict, cropped: bool) -> Iterable[_Found]:
    u_lo, _z, u_hi, _z1 = cut.bounds
    by: dict[str, list[tuple[BaseGeometry, object]]] = {}
    for wall in model.walls:
        shape = cut.by_uid.get(wall.uid)
        if shape is None or shape.area < _MIN_SHOWN_IN2:
            continue
        u0, _z0, u1, _z1 = shape.bounds
        if u1 - u0 > 2.0 * wall.thickness_m / M_PER_IN + 6.0:
            continue   # seen along
        if wall.is_foundation or wall.assembly in graded or cropped:
            by.setdefault(wall.assembly, []).append((shape, wall))
    for ref, members in sorted(by.items(), key=lambda kv: kv[1][0][0].bounds[0]):
        layers = _layers(model, ref)
        wall = members[0][1]
        if len(layers) < _MIN_LAYERS and not wall.is_foundation:
            continue
        ends = {id(m[0]): m[0] for m in (_side(members, min), _side(members, max))}
        below = wall.is_foundation
        targets = []
        for shape in ends.values():
            middle = shape.centroid.x
            outward = -1.0 if middle - u_lo < u_hi - middle else 1.0
            targets.append((_on(shape, 0.5, 0.42 if below else 0.6),
                            (-outward if below else outward, 0.0)))
        name = _wall_name(model, ref)
        what = "foundation wall" if below else ("exterior wall" if ref in graded else "wall")
        yield _Found(2 if below else 1, ref, name.replace("wall", what) if "wall" in name
                     else f"{name} {what}", _build_up(model, ref, "studs"), tuple(targets))


def _wall_name(model: ResolvedModel, ref: str) -> str:
    core = next((la for la in _layers(model, ref) if la.function is LayerFunction.STRUCTURE), None)
    name = (_assembly_words(model, ref) or "wall").partition(" with ")[0]
    if core is not None and core.framing is None and "concrete" not in name and "ICF" not in name:
        studs = _studs(model, core)
        name = f"{studs.removesuffix(' studs') if studs else _words(model, core.material_ref)} wall"
    return sentence(name)


def _side(members: list, pick) -> tuple:
    """The biggest piece of the wall line nearest one side of the drawing."""
    edge = pick(m[0].centroid.x for m in members)
    return max((m for m in members if abs(m[0].centroid.x - edge) < 12.0),
               key=lambda m: m[0].area)


def _floors(model: ResolvedModel, cut: Cut) -> Iterable[_Found]:
    by: dict[str, list[BaseGeometry]] = {}
    for floor in model.floors:
        shape = cut.by_uid.get(floor.uid)
        authored = model.plan.by_tag(floor.tag)
        joists = getattr(authored, "joists", None)
        if shape is None or joists is None:
            continue
        parts = [_framing_words(joists.member, joists.spacing, "joists", None)]
        deck = getattr(authored, "subfloor", None)
        if deck is not None:
            parts.insert(0, _sheet(model, deck.material_ref, deck.thickness.inches))
        for layer in getattr(authored, "ceiling_below", None) or ():
            if (words := _layer_words(model, layer, "joists")) is not None:
                parts.append(f"{words} ceiling")
        text = ", ".join(parts)
        by.setdefault(text, []).append(shape)
    for text, shapes in by.items():
        shape = max(shapes, key=lambda s: s.bounds[2] - s.bounds[0])
        yield _Found(3, f"floor/{text}", "Floor", text,
                     ((_on(shape, 0.3, 0.5), (0.0, -1.0)),))


def _slabs(model: ResolvedModel, cut: Cut) -> Iterable[_Found]:
    seen: set[str] = set()
    for solid in sorted(model.solids, key=lambda s: s.tag):
        shape = cut.by_uid.get(solid.uid)
        if (shape is None or not is_pour_slab(solid.category) or not solid.assembly
                or solid.derived or solid.assembly in seen or not _in_dwelling(model, solid)):
            continue
        seen.add(solid.assembly)
        yield _Found(4, solid.tag, "Concrete slab", _build_up(model, solid.assembly, ""),
                     ((_on(shape, 0.35, 0.5), (0.0, 1.0)),))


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


# --- the words --------------------------------------------------------------------------
def _layers(model: ResolvedModel, ref: str) -> list:
    found = model.plan.library.resolve_assembly(ref)
    return [*(found.default_lining or ()), *found.layers] if found is not None else []


def _build_up(model: ResolvedModel, ref: str, framing: str) -> str:
    merged: list[list] = []   # one material in two sheets reads as one thickness
    for layer in _layers(model, ref):
        if merged and layer.framing is None and merged[-1][0].framing is None \
                and merged[-1][0].material_ref == layer.material_ref:
            merged[-1][1] += layer.thickness.inches
            continue
        merged.append([layer, layer.thickness.inches])
    words = [_layer_words(model, layer, framing, inches) for layer, inches in merged]
    # "1 1/4" must not wrap to a bare "1" and "1/4".
    return re.sub(r"(\d) (\d+/\d)", "\\1\u00a0\\2", ", ".join(w for w in words if w))


def _layer_words(model: ResolvedModel, layer, framing: str,
                 inches: float | None = None) -> str | None:
    inches = layer.thickness.inches if inches is None else inches
    material = _words(model, layer.material_ref)
    if layer.function is LayerFunction.AIRGAP:
        return f"{dim_text(inches)} air space"
    if layer.function is LayerFunction.MEMBRANE:
        return material
    if layer.function is LayerFunction.FINISH and inches <= _COATING_IN:
        return None
    if layer.function is LayerFunction.CLADDING and framing == "rafters":
        seam = " standing seam" if "standing-seam" in layer.material_ref else ""
        return f"{material}{seam} roofing"
    if layer.framing is not None:
        spec = layer.framing
        if layer.function is LayerFunction.FURRING:
            lie = "horizontal " if getattr(spec, "direction", None) == "horizontal" else ""
            return f"{spec.member} {lie}furring" + (
                f" at {inches_fraction(spec.spacing.inches)}" if spec.spacing else "")
        words = _framing_words(spec.member or _NOMINAL.get(round(inches, 2), ""), spec.spacing,
                               framing, spec)
        fills = [f"{inches_fraction(f.thickness.inches) + ' ' if f.thickness else ''}"
                 f"{_words(model, f.material_ref)}" for f in layer.cavity_fills]
        return f"{words} with {' and '.join(fills)}" if fills else words
    if framing == "studs" and (studs := _studs(model, layer)):
        return studs
    return _sheet(model, layer.material_ref, inches)


def _studs(model: ResolvedModel, layer) -> str | None:
    """A stud core drawn without its framing spec: ``2x4 studs``, no spacing claimed."""
    found = model.plan.library.material(layer.material_ref)
    size = _NOMINAL.get(round(layer.thickness.inches, 2))
    if layer.function is not LayerFunction.STRUCTURE or size is None or found is None:
        return None
    return f"{size} studs" if found.hatch == "lumber" else None


def _sheet(model: ResolvedModel, ref: str, inches: float) -> str:
    words = _words(model, ref)
    if inches < 1.0 / 16.0 or words[:1].isdigit():
        return words   # a film, or a product whose name opens with its thickness
    sixteenths = round(inches * 16)
    exact = abs(sixteenths / 16 - inches) < 0.004
    return f"{dim_text(inches) if exact else inches_fraction(inches)} {words}"


def _words(model: ResolvedModel, ref: str) -> str:
    """A material's own name up to its first qualifier; a product keeps its capitals."""
    found = model.plan.library.material(ref)
    full = found.name if found is not None else ref.replace("-", " ")
    name = " ".join(re.split(r"[,;:—]", re.sub(r"\([^)]*\)", "", full))[0].split())
    first, _, rest = name.strip().partition(" ")
    if any(c.isupper() for c in first[1:]) or any(w[:1].isupper() for w in rest.split()):
        return name.strip()
    return f"{first[:1].lower()}{first[1:]} {rest}".strip()


def _framing_words(member: str, spacing, noun: str, spec) -> str:
    at = f" at {inches_fraction(spacing.inches if spacing is not None else _SPACING_IN)}"
    if spec is not None and getattr(spec, "roof_frame", None) == "truss":
        return f"roof trusses{at}"
    member = member.partition(":")[0]
    depth, _, rest = member.partition(" ")
    if rest and depth.replace(".", "").isdigit():
        member = f"{inches_fraction(float(depth))} {rest}"
        if "truss" in rest:
            return f"{member}es{at}"
        if rest.endswith("joist"):
            return f"{member}s{at}"
    if spec is not None and spec.layout is PartitionLayout.STAGGERED:
        return f"staggered {member} {noun}{at}"
    return f"{member} {noun}{at}"


# --- the tables --------------------------------------------------------------------------
def section_blocks(model: ResolvedModel, keys: list[Key], *, stacks: bool,
                   footings: bool) -> list[ScheduleBlock]:
    """What stands beside the drawing: assemblies, stud lengths, how to read the levels."""
    from typehaus.emit.draw.view_index import view_index

    blocks: list[ScheduleBlock] = []
    if keys:
        blocks.append(ScheduleTable(
            ASSEMBLIES, ("Key", "Assembly", "R-value", "Required"),
            tuple((k.letter, f"{k.name}: {k.build_up}", k.provided, k.required) for k in keys),
            notes=("Walls and roof are listed from the inside out, floors from the top down.",)))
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
            f"Footing reinforcement, bearing and drainage: see {sheet}.",), numbered=False))
    return blocks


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
