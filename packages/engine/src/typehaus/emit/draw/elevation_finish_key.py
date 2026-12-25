"""The finish key and keyed notes of the exterior elevations.

A finish is lettered once for the whole set, so A is the same panel on every sheet; its letter
stands on the surface itself wherever that has room for it.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from shapely import affinity
from shapely.geometry import Point, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_project import VisiblePiece, split_at_grade
from typehaus.emit.draw.key_marks import KEY_HALF_IN, draw_key, lead_key
from typehaus.emit.draw.open_items import BEFORE_ORDER, OpenItem
from typehaus.emit.draw.scene import Pt, SceneBuilder
from typehaus.emit.draw.section_place import ClearPaper
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_titles import building_words, roof_name, sentence
from typehaus.model.enums import EquipmentKind, PipeSystem
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.site_earth import site_grade_elevation_m

if TYPE_CHECKING:
    from typehaus.emit.draw.elevation import ProjectedElevation

#: Smallest showing of a surface worth a letter, and of a fitting worth a number.
_MIN_SURFACE_M2 = 0.75
_MIN_TRIM_M2 = 0.25
_MIN_FITTING_M2 = 0.05
_APART = 0.3             #: of the facade's width between two showings of one note
_CLEAR_IN = 0.03          #: paper between a leader's dot and the nearest line
_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"  #: then AA, AB
_KINDS = ("wall", "roof", "roof_edge", "downspout", "gutter")
_BURIED = ("drainage", "membrane")
BARE_WOOD, BARE_FOAM = "finish.fascia", "finish.foundation foam"
_ENDS = (EquipmentKind.VENT_TERMINAL, EquipmentKind.DUCT_MANIFOLD)
_SYSTEM = {PipeSystem.RADON: "radon", PipeSystem.VENT: "plumbing"}


@dataclass(frozen=True)
class Finish:
    """One row of the finish key: what it covers, and the product in its own words."""

    where: str
    name: str
    bare: str = ""   #: the open item, where nothing says what covers it


@dataclass(frozen=True)
class Keys:
    """What the set letters and numbers, in the order it first meets them."""

    finishes: Mapping[Finish, str]
    notes: Mapping[str, str]


@dataclass(frozen=True)
class Showing:
    """One finish or fitting as one facade shows it, model inches."""

    row: Finish | str
    region: BaseGeometry


def set_keys(model: ResolvedModel, drawn: Iterable[ProjectedElevation]) -> Keys:
    area: dict[Finish, float] = {}
    notes: dict[str, None] = {}
    for item in drawn:
        for showing in finishes_seen(model, item):
            assert isinstance(showing.row, Finish)
            area[showing.row] = area.get(showing.row, 0.0) + showing.region.area
        notes.update(dict.fromkeys(str(s.row) for s in fittings_seen(model, item)))
    rows = sorted(area, key=lambda row: (row.where.startswith("Trim"), -area[row], row.name))
    return Keys(dict(zip(rows, (*_LETTERS, *(a + b for a in _LETTERS for b in _LETTERS)),
                         strict=False)),
                {text: str(i) for i, text in enumerate(notes, start=1)})


# --- what a facade shows ------------------------------------------------------------------
def finishes_seen(model: ResolvedModel, drawn: ProjectedElevation) -> list[Showing]:
    """Each finish above grade, once a building: its largest showing."""
    best: dict[tuple[Finish, str], BaseGeometry] = {}
    for piece in drawn.pieces:
        candidate = piece.candidate
        if candidate.material_ref is None or candidate.kind not in _KINDS:
            continue
        seen = split_at_grade(piece.geometry, drawn.grade_z)[0]
        trim = candidate.kind not in ("wall", "roof")
        if seen.is_empty or seen.area < (_MIN_TRIM_M2 if trim else _MIN_SURFACE_M2):
            continue
        row, place = _finish(model, piece)
        held = best.get((row, place))
        if held is None or seen.area > held.area:
            best[(row, place)] = seen
    return [Showing(row, _inches(region)) for (row, _place), region in best.items()]


def _finish(model: ResolvedModel, piece: VisiblePiece) -> tuple[Finish, str]:
    candidate = piece.candidate
    ref = candidate.material_ref or ""
    if candidate.kind == "roof":
        name = roof_name(model, candidate.tag)
        return Finish(name, _material(model, ref)), candidate.tag
    if candidate.kind != "wall":
        where = ("gutters and downspouts" if candidate.kind != "roof_edge"
                 or "gutter" in candidate.tag else
                 "ridge" if candidate.tag.startswith("ridge") else "fascia and drip edge")
        return _bared(model, f"Trim: {where}", _material(model, ref), ref), ""
    wall = next((w for w in model.walls if w.uid == candidate.uid), None)
    if wall is None:
        return Finish("Walls", _material(model, ref)), ""
    tag = model.plan.building_of(wall.storey)
    name = building_words(model, tag)
    # A garden wall is foundation work with nothing built on it.
    framed = any(not w.is_foundation and model.plan.building_of(w.storey) == tag
                 for w in model.walls)
    part = "foundation" if wall.is_foundation and framed else "walls"
    return _bared(model, f"{name} {part}", _coated(model, wall, ref), ref), name


def _bared(model: ResolvedModel, where: str, name: str, ref: str) -> Finish:
    """Framing lumber and foam are not finishes: what covers them is still to be said."""
    key = _uncovered(model, ref) if name == _material(model, ref) else ""
    return Finish(where, f"{sentence(_plain(model, ref))}; its covering is not stated", key) \
        if key else Finish(where, name)


def _uncovered(model: ResolvedModel, ref: str) -> str:
    found = model.plan.library.material(ref)
    if found is None:
        return ""
    return BARE_FOAM if found.foam_plastic else BARE_WOOD \
        if found.hatch == "lumber" and "framing" in found.name.lower() else ""


def _plain(model: ResolvedModel, ref: str) -> str:
    from typehaus.emit.draw.layer_words import _words

    return "framing lumber" if _uncovered(model, ref) == BARE_WOOD else _words(model, ref)


def bare_finish_items(model: ResolvedModel) -> list[OpenItem]:
    """The outside faces nothing covers: raw fascia boards, foundation foam above grade."""
    wood = any(m.category == "fascia" and _uncovered(model, m.material or "") == BARE_WOOD
               and not _wrapped(model, roof) for roof in model.roofs for m in roof.members)
    grade = site_grade_elevation_m(model)
    foam = [w for w in model.walls if w.is_foundation and w.z1_m > grade + M_PER_IN
            and any(_uncovered(model, side) == BARE_FOAM for side in _faces(w))]
    said = ((wood, "Fascia and rake boards: the paint or metal covering is not stated.", BARE_WOOD),
            (foam, "Foundation insulation above grade: the protective covering is not stated.",
             BARE_FOAM))
    return [OpenItem(text, "Designer", BEFORE_ORDER, key=key) for found, text, key in said if found]


def _wrapped(model: ResolvedModel, roof) -> bool:
    return any(m.category == "fascia" and not _uncovered(model, m.material or "")
               for m in roof.members)


def _faces(wall) -> list[str]:
    """The outside face of a foundation wall: past its core, whichever way that lies."""
    layers = [la for la in wall.layers if not la.is_cavity]
    core = next((i for i, la in enumerate(layers) if la.function == "structure"), 0)
    drains = [i for i, la in enumerate(layers) if la.function in _BURIED]
    if not layers or layers[-1].thickness_m <= 1e-9:
        return []
    outward = layers[-1] if not drains or max(drains) > core else layers[0]
    return [outward.material_ref]


def _coated(model: ResolvedModel, wall, ref: str) -> str:
    """The finish the eye meets: a coating takes no depth, so what it covers was projected."""
    layers = list(wall.layers)
    buried = {layer.material_ref for layer in layers if layer.function in _BURIED}
    if ref in buried:   # drainage board and damp-proofing stop at grade: the wall shows
        ref = next((la.material_ref for la in layers if la.function == "structure"), ref)
        return _material(model, ref)
    for ordered in (layers[::-1], layers):
        coats = []
        for layer in ordered:
            if layer.thickness_m > 1e-9:
                break
            coats.append(layer)
        if coats and len(coats) < len(ordered) and ordered[len(coats)].material_ref == ref:
            coat = _material(model, coats[0].material_ref)
            return coat if coats[0].function == "cladding" else f"{_material(model, ref)}, {coat}"
    return _material(model, ref)


def _material(model: ResolvedModel, ref: str) -> str:
    found = model.plan.library.material(ref)
    return found.name if found is not None else sentence(ref.replace("-", " "))


def fittings_seen(model: ResolvedModel, drawn: ProjectedElevation) -> list[Showing]:
    """What stands on or against the building and has a name of its own."""
    found: dict[str, list[BaseGeometry]] = {}
    for piece in drawn.pieces:
        seen = split_at_grade(piece.geometry, drawn.grade_z)[0]
        ends = _ends_pipe(model, piece)
        if seen.is_empty or (seen.area < _MIN_FITTING_M2 and not ends):
            continue
        if (text := _fitting(model, piece)) is not None:
            found.setdefault(text, []).append(_inches(seen))
    return [Showing(text, region) for text, regions in found.items()
            for region in _apart(sorted(regions, key=lambda r: -r.area), drawn)]


def _ends_pipe(model: ResolvedModel, piece: VisiblePiece) -> bool:
    """A burner's vent end or a duct's hood on an outside wall: small, and its height is code."""
    return piece.candidate.kind == "equipment" and getattr(
        model.plan.by_tag(piece.candidate.tag), "kind", None) in _ENDS


def _terminal(model: ResolvedModel, piece: VisiblePiece, name: str) -> str:
    """``Furnace vent, exhaust: bottom 2'-2" above grade``."""
    unit = model.plan.by_tag(piece.candidate.tag)
    served = model.plan.by_tag(getattr(unit, "vent_of_ref", None) or "")
    if served is not None:
        role = {"exhaust": "exhaust", "intake": "air inlet"}.get(unit.vent_role or "", "vent")
        name = f"{served.kind.value.replace('_', ' ').capitalize()} {role}"
    placed = next((o for o in model.canvas_objects if o.uid == piece.candidate.uid), None)
    if placed is None:
        return name
    low = placed.body_z0_m if placed.body_z0_m is not None else placed.z_m
    high = (low - site_grade_elevation_m(model)) / M_PER_IN
    return f"{name}: bottom {feet_inches_8th(round(high))} above grade"


def _apart(regions: list[BaseGeometry], drawn: ProjectedElevation) -> list[BaseGeometry]:
    """The largest, and the next one far enough off to need its own number."""
    far = _APART * (drawn.bounds[2] - drawn.bounds[0]) / M_PER_IN
    second = next((r for r in regions[1:] if r.distance(regions[0]) > far), None)
    return regions[:1] if second is None else [regions[0], second]


def _fitting(model: ResolvedModel, piece: VisiblePiece) -> str | None:
    kind, uid = piece.candidate.kind, piece.candidate.uid
    if kind == "solar_panel":
        return "Solar panels"
    if kind == "equipment":
        unit = model.plan.by_tag(piece.candidate.tag)
        if getattr(unit, "kind", None) is EquipmentKind.HEAT_PUMP:
            return "Heat pump, outdoor unit"
        found = next((t for t in model.plan.library.equipment_types
                      if t.tag == getattr(unit, "type_ref", None)), None)
        name = found.name.split(",")[0] if found is not None else None
        return _terminal(model, piece, name or "Vent") if _ends_pipe(model, piece) else name
    if kind == "vent":
        run = next((r for r in model.plan.elements_of_kind("VentRun") if r.uid == uid), None)
        systems = [_SYSTEM[s] for s in getattr(run, "systems", ()) if s in _SYSTEM]
        name = f"Vent{'s' if len(systems) > 1 else ''} to above the roof"
        return f"{name}: {' and '.join(systems)}" if systems else name
    if kind == "railing":
        rail = next((r for r in model.plan.elements_of_kind("Railing") if r.uid == uid), None)
        if rail is None or rail.role == "handrail":
            return "Handrail" if rail is not None else None
        if rail.gate:
            return f"Gate, {feet_inches_8th(rail.height.inches)} high"
        above = "stair nosings" if rail.serves_stair else "the deck"
        return f"Guard, {feet_inches_8th(rail.height.inches)} above {above}"
    return None


# --- drawing them -------------------------------------------------------------------------
def emit_keys(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel,
              drawn: ProjectedElevation, keys: Keys, busy: BaseGeometry) -> list[str]:
    """Every letter and number of this facade; returns what found no room. ``busy`` is the
    linework a letter may not cover."""
    missed = []
    middle = (drawn.bounds[0] + drawn.bounds[2]) / 2.0 / M_PER_IN
    lines = busy.buffer(paper.inches(KEY_HALF_IN) * 1.45)
    near = busy.buffer(paper.inches(_CLEAR_IN))
    for showing in finishes_seen(model, drawn):
        text = keys.finishes.get(showing.row)  # type: ignore[arg-type]
        if text is None:
            continue
        at = _on_surface(paper, showing.region, lines)
        if at is not None:
            draw_key(b, paper, text, at)
            continue
        clear = overlay.difference(showing.region, near)
        target = _middle_of(showing.region if clear.is_empty else clear)
        side = -1.0 if target[0] < middle else 1.0
        if not lead_key(b, paper, text, target, (side, 0.0)):
            missed.append(text)
    for showing in fittings_seen(model, drawn):
        target = _middle_of(showing.region)
        side = -1.0 if target[0] < middle else 1.0
        if not lead_key(b, paper, keys.notes[str(showing.row)], target, (side, 0.3),
                        round_=True):
            missed.append(keys.notes[str(showing.row)])
    return missed


def _middle_of(region: BaseGeometry) -> Pt:
    part = max(getattr(region, "geoms", (region,)), key=lambda g: g.area)
    centre = part.centroid if part.contains(part.centroid) else part.representative_point()
    return (centre.x, centre.y)


def _on_surface(paper: ClearPaper, region: BaseGeometry, lines: BaseGeometry) -> Pt | None:
    """The spot for a letter nearest the middle of the largest part of ``region``, its middle
    off ``lines``."""
    half = paper.inches(KEY_HALF_IN)
    part = max(getattr(region, "geoms", (region,)), key=lambda g: g.area)
    inner = part.buffer(-half * 1.15, join_style="mitre")
    if inner.is_empty:
        return None
    room = overlay.difference(inner, lines)
    if room.is_empty:
        return None
    u0, z0, u1, z1 = room.bounds
    want = Point((part.bounds[0] + part.bounds[2]) / 2.0, (part.bounds[1] + part.bounds[3]) / 2.0)
    n = 24
    spots = [Point(u0 + (u1 - u0) * i / n, z0 + (z1 - z0) * j / n)
             for i in range(n + 1) for j in range(n + 1)]
    spots = [s for s in (*spots, room.representative_point()) if room.covers(s)]
    for spot in sorted(spots, key=lambda s: s.distance(want)):
        square = box(spot.x - half * 1.15, spot.y - half * 1.15, spot.x + half * 1.15,
                     spot.y + half * 1.15)
        if paper.free(square, over_drawing=True):
            return (spot.x, spot.y)
    return None


def shown(model: ResolvedModel, drawn: Sequence[ProjectedElevation]) -> tuple[set, set]:
    """``(finish rows, notes)`` these facades show: what their sheet has to explain."""
    finishes = {s.row for item in drawn for s in finishes_seen(model, item)}
    return finishes, {str(s.row) for item in drawn for s in fittings_seen(model, item)}


def _inches(geometry: BaseGeometry) -> BaseGeometry:
    return affinity.scale(geometry, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0.0, 0.0))
