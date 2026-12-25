"""The few heights and sizes a crew checks at a joint, on each printed cell.

Strings: a foundation wall's thickness and its concrete above grade; a floor line's depth,
wall to wall; an eave's overhang and a truss's heel. Labels: finished grade, top of concrete,
sill plate and floor, at their elevations. Every one is measured off the cut the cell draws.
"""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.geometry import (
    condition_walls,
    floor_band_at,
    layer_intervals,
    outboard_is_high,
    outermost_with_function,
)
from typehaus.emit.draw.detail_components.stack_dimensions import dim, dim_text
from typehaus.emit.draw.detail_strap import KEY as STRAP_KEY
from typehaus.emit.draw.detail_strap import strap_strings
from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.roof_dimensions import footprint_box
from typehaus.emit.draw.roof_tables import roof_length
from typehaus.emit.draw.scene import IRNode
from typehaus.emit.draw.section_levels import rungs_met
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.sheet_style import DIMENSION, text_width
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_members import member_solid
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals, slice_solid
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_overhangs import roof_overhangs

_LEAST_IN = 0.75          #: a shorter length is no use to a tape
_AT_IN = 0.45             #: a string's stand off the face it measures, paper
_SEEN_IN = 6.0            #: a shorter run of open grade is not named
_NEAR_M = 1.6             #: roof edge parts further than this belong to another eave


def key_dimensions(model: ResolvedModel, derived, cut: Cut | None, crop,
                   per: float) -> list[IRNode]:
    """The strings for one derived detail, model inches; ``per`` is those a paper inch."""
    walls = condition_walls(model, derived.condition) or []
    kind = derived.condition.kind.value
    if cut is None or not walls or crop is None:
        return []
    if derived.key == STRAP_KEY:
        return strap_strings(model, derived, crop, per)
    if kind in ("wall_foundation", "stack_width_change", "wall_slab"):
        return [*_concrete(derived, walls, cut, crop, per),
                *strap_strings(model, derived, crop, per)]
    if kind == "storey_stack":
        return _floor_depth(model, derived, walls, cut, crop, per)
    if kind == "wall_roof":
        return _eave(model, derived, walls, crop, per)
    return []


def _side(derived, wall) -> float:
    return -1.0 if outboard_is_high(wall, derived.direction, derived.station) is False else 1.0


def _concrete(derived, walls, cut: Cut, crop, per: float) -> list[IRNode]:
    wall = next((w for w in walls if w.is_foundation), None)
    shape = cut.by_uid.get(wall.uid) if wall is not None else None
    core = outermost_with_function(layer_intervals(wall, derived.direction, derived.station),
                                   "structure") if wall is not None else None
    if shape is None or core is None:
        return []
    low, high = sorted(core[:2])
    z0, top = shape.bounds[1], shape.bounds[3]
    out = []
    if top - z0 > 1.2 * per:
        z = z0 + 0.4 * per
        out.append(dim((low, z), (high, z), 0.0, dim_text(high - low)))
    out += _above_grade(cut, _side(derived, wall), shape, top, per)
    return out


def _above_grade(cut: Cut, side: float, shape, top: float, per: float) -> list[IRNode]:
    face = shape.bounds[2] if side > 0 else shape.bounds[0]
    run = [(abs(u - face), z) for ground in cut.ground for u, z in ground
           if _shown(ground, side, face) and side * (u - face) > -1.0]
    if not run:
        return []
    grade = min(run)[1]
    if not _LEAST_IN < top - grade < 60.0:
        return []
    u = face + side * _AT_IN * per * 1.6
    return [dim((u, grade), (u, top), 0.0, dim_text(top - grade))]   # both ends are labelled


def _fitted(length: float, what: str, per: float) -> str:
    """The length and what it is, or the length alone where the string is too short for
    both."""
    words = f"{dim_text(length)} {what}"
    return words if text_width(words, DIMENSION) * per < 0.9 * length else dim_text(length)


def _shown(run, side: float, face: float) -> bool:
    """Grade seen from the wall out, not a sliver between it and a stoop."""
    us = [side * (u - face) for u, _z in run]
    return max(us) >= _SEEN_IN and min(us) < 2.0


def _floor_depth(model, derived, walls, cut: Cut, crop, per: float) -> list[IRNode]:
    """Top of the wall below to the floor deck: what the stair and the siding count."""
    lower = min(walls, key=lambda w: w.z0_m)
    band = floor_band_at(model, lower.z1_m, derived.direction, derived.station,
                         crop)
    if band is None:
        return []
    z0, z1, floor = band
    if floor.deck_outline and abs(floor.deck_z0_m - z1) < 0.01:
        z1 = floor.deck_z1_m
    shapes = [cut.by_uid[w.uid].bounds for w in walls if w.uid in cut.by_uid]
    if not shapes:
        return []
    side = _side(derived, max(walls, key=lambda w: w.z0_m))
    # Indoors, in the open joist bay: the wall's own labels leave on the other side.
    face = min(b[0] for b in shapes) if side > 0 else max(b[2] for b in shapes)
    u = face - side * _AT_IN * per
    return [dim((u, z0 / M_PER_IN), (u, z1 / M_PER_IN), 0.0,
                _fitted((z1 - z0) / M_PER_IN, "floor", per))]


def _eave(model, derived, walls, crop, per: float) -> list[IRNode]:
    from typehaus.emit.draw.detail_components.eave import eave_frame

    wall = max(walls, key=lambda w: w.z1_m)
    frame = eave_frame(model, wall, derived.direction, derived.station)
    if frame is None or frame[0] is None:
        return []
    roof, clad, _junction, out, _slope = frame
    plane = CutPlane(axis=derived.direction, station_m=derived.station)
    ends = [(u / M_PER_IN, z / M_PER_IN) for member in roof.members
            if member.category == "fascia" and (solid := member_solid(member)) is not None
            for profile in slice_solid(solid, plane) for u, z in profile.outline
            if abs(u - clad * M_PER_IN) < _NEAR_M]
    nodes: list[IRNode] = []
    if ends:   # to the roof edge the roof plan and its table measure to, not the trim's
        x0, x1, y0, y1 = footprint_box(roof)
        low_edge, high_edge = (y0, y1) if derived.direction == "y" else (x0, x1)
        edge = (high_edge if out > 0 else low_edge) / M_PER_IN
        low = min(z for _u, z in ends)
        if out * (edge - clad) > 2.0:
            z = low - _AT_IN * per
            side = {("x", True): "east", ("x", False): "west", ("y", True): "north",
                    ("y", False): "south"}[derived.direction, out > 0]
            wide, own = roof_overhangs(model, roof).get(side), abs(edge - clad) * M_PER_IN
            over = wide if wide is not None and abs(wide - own) < 0.1 * M_PER_IN else own
            nodes.append(dim((min(clad, edge), z), (max(clad, edge), z), 0.0,
                             f"{roof_length(over)} overhang"))
    heel = max((m.truss.heel_m for m in roof.members if getattr(m, "truss", None) is not None),
               default=0.0)
    stud = outermost_with_function(layer_intervals(wall, derived.direction, derived.station),
                                   "structure")
    if heel > 0.0 and stud is not None:
        top = (wall.top_z1_m if wall.top_z1_m is not None else wall.z1_m) / M_PER_IN
        inner = min(stud[:2]) if out > 0 else max(stud[:2])
        u = inner - out * _AT_IN * per * 0.8
        nodes.append(dim((u, top), (u, top + heel / M_PER_IN), 0.0,
                         f"{roof_length(heel)} heel"))
    return nodes


def level_callouts(model: ResolvedModel, derived, plane, cut: Cut | None, crop,
                   ) -> list[Callout]:
    """Finished grade, top of concrete, sill plate and floor, named at their elevations."""
    walls = condition_walls(model, derived.condition) or []
    if cut is None or not walls or crop is None or derived.condition.kind.value in (
            "opening_perimeter", "roof_ridge"):
        return []
    upper = max(walls, key=lambda w: w.z0_m)
    side = int(_side(derived, upper))
    out: list[Callout] = []
    for rung in rungs_met(model, plane, cut, crop):
        words = _said(rung.lines)
        if rung.grade:
            at = _ground_at(cut, side)
            out += [Callout(text=words, at=at, side=side, label=True)] if at else []
        elif words:
            out.append(Callout(text=words, at=_inside_at(cut, walls, side, rung.z_in),
                               side=-side, label=True))
    base = next((w for w in walls if w.is_foundation and w.uid in cut.by_uid), None)
    if base is not None:
        shape = cut.by_uid[base.uid].bounds
        low, high = _pour_us(base, plane) or (shape[0], shape[2])
        out.append(Callout(
            text=f"Top of concrete {feet_inches_signed(shape[3] * M_PER_IN)}", label=True,
            at=((high if side > 0 else low) - side * 1.0, shape[3]), side=side))
    return out


def _pour_us(wall, plane) -> tuple[float, float] | None:
    """Where the plane cuts the wall's structure, not the foam and board on its faces."""
    spans = [span for layer in wall.layers if layer.function == "structure" and layer.polygon
             for span in ring_intervals(tuple(layer.polygon), plane)]
    return (min(a for a, _b in spans) / M_PER_IN, max(b for _a, b in spans) / M_PER_IN) \
        if spans else None


def _said(lines: Sequence[str]) -> str:
    """One datum in one label: ``Main floor, top of joists 0'-0"``."""
    first, last = lines[0], lines[-1]
    head = first.capitalize() if first == first.upper() else first
    return head if len(lines) == 1 else f"{head}, {last[:1].lower()}{last[1:]}"


def _ground_at(cut: Cut, side: int) -> tuple[float, float] | None:
    long = [run for run in cut.ground if run[-1][0] - run[0][0] >= _SEEN_IN]
    runs = [run for run in long if side * (sum(u for u, _z in run) / len(run)) >=
            side * (cut.solid.bounds[0] + cut.solid.bounds[2]) / 2.0] or long
    if not runs:
        return None
    run = runs[-1 if side > 0 else 0]
    (a, za), (b, zb) = run[0], run[-1]
    return ((a + b) / 2.0, (za + zb) / 2.0)


def _inside_at(cut: Cut, walls, side: int, z: float) -> tuple[float, float]:
    """Just inside the wall's indoor face at ``z``."""
    shapes = [cut.by_uid[w.uid].bounds for w in walls if w.uid in cut.by_uid]
    near = [b for b in shapes if b[1] - 2.0 <= z <= b[3] + 2.0] or shapes or [cut.bounds]
    b = max(near, key=lambda b: b[1])   # the wall standing there, not the one it stands on
    return (b[0] + 1.0 if side > 0 else b[2] - 1.0, z)
