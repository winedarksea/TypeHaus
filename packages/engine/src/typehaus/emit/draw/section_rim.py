"""What fills the bay behind a rim board: only what the house puts there.

A wall's own batt stops at its plates. The depth of the floor is filled by a
``wall:rim_cavity_foam`` or ``_batt`` rule or by nothing, and the energy certificate's rim row
(``schedules/certificate_rim``) counts it the same way.
"""

from __future__ import annotations

from collections.abc import Iterator

from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.model_memo import memo
from typehaus.quantities import M_PER_IN
from typehaus.resolve.construction_rim import RIM_BATT, RIM_FOAM
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel

Band = tuple[float, float]

_LAP_M = 0.02            #: a joist or rim this far into a wall's studs closes the bay there
_DEEP_M = 0.10           #: shallower than this it is a ledger, not a floor
_RIM_MOST_IN = 3.6       #: a rim cut across is no thicker; one seen along is its whole length


def _cuts(model: ResolvedModel, plane: CutPlane) -> list[tuple[Band, Band]]:
    """``((u0, u1), (z0, z1))`` of every joist and rim the plane crosses, metres."""
    def make() -> list[tuple[Band, Band]]:
        out = []
        for floor in model.floors:
            for member in floor.members:
                z0, z1 = sorted((member.z0_m, member.z1_m))
                if member.category in ("joist", "rim") and z1 - z0 > _DEEP_M:
                    out += [((min(iv), max(iv)), (z0, z1))
                            for iv in ring_intervals(member_footprint(member)[0], plane)]
        return out

    return memo(model, ("rim cuts", plane.axis, round(plane.station_m, 5)), make)


def outside_floors(model: ResolvedModel, plane: CutPlane, across: Band,
                   band: Band) -> Iterator[tuple[float, float, bool]]:
    """``band`` of a wall's stud bay ``across`` the cut, as ``(z0, z1, within a floor)``."""
    spans = sorted(z for (a, b), z in _cuts(model, plane)
                   if min(b, across[1]) - max(a, across[0]) > _LAP_M
                   and z[0] < band[1] and z[1] > band[0])
    at = band[0]
    for low, high in spans:
        low, high = max(low, at), min(high, band[1])
        if high <= low:
            continue
        if low > at:
            yield at, low, False
        yield low, high, True
        at = high
    if band[1] > at:
        yield at, band[1], False


def rim_is_filled(model: ResolvedModel, derived) -> bool:
    """Whether a rule puts foam in a rim the detail shows."""
    plane = CutPlane(derived.direction, derived.station)
    low, high = sorted(corner.xy_m[1] for corner in derived.view.crop)
    return any(foam.applies_to == RIM_FOAM and ring_intervals(foam.outline, plane)
               and min(foam.z1_m, high) - max(foam.z0_m, low) > _DEEP_M / 2.0
               for foam in model.construction_returns)


def emit_rim_foam(b, model: ResolvedModel, plane: CutPlane, crop) -> None:
    """The spray foam a rule puts in a floor's rim, at its own depth on the rim board, then
    the batt inboard of it."""
    from typehaus.emit.draw.detail_components.geometry import (
        face_of,
        layer_intervals,
        outboard_is_high,
        outermost_with_function,
        rect_region,
    )

    filled: dict[tuple, float] = {}  # (wall, band) -> depth already drawn on the rim board
    fills = [r for kind in (RIM_FOAM, RIM_BATT) for r in model.construction_returns
             if r.applies_to == kind]
    drawn: set[tuple] = set()
    for foam in fills:
        if not ring_intervals(foam.outline, plane):
            continue
        wall = model.wall(foam.element_tags[0])
        high = outboard_is_high(wall, plane.axis, plane.station_m) if wall is not None else None
        stud = outermost_with_function(
            layer_intervals(wall, plane.axis, plane.station_m), "structure") \
            if high is not None else None
        band = (foam.element_tags[0], round(foam.z0_m, 3))
        place = (*band, foam.applies_to)
        if stud is None or place in drawn:
            continue
        inner, outer = (face_of(stud, high, outer=o) for o in (False, True))
        inward = -1.0 if high else 1.0
        face = _rim_face(model, plane, foam, outer, inner, inward) \
            + inward * filled.get(band, 0.0)
        z0, z1, us = foam.z0_m, foam.z1_m, sorted((face, face + inward * foam.thickness_m
                                                  / M_PER_IN))
        if crop is not None:
            z0, z1 = max(z0, crop[0][1]), min(z1, crop[1][1])
            if us[1] * M_PER_IN < crop[0][0] or us[0] * M_PER_IN > crop[1][0]:
                continue
        if z1 - z0 < _DEEP_M / 2.0:
            continue
        drawn.add(place)
        filled[band] = filled.get(band, 0.0) + foam.thickness_m / M_PER_IN
        part = (("rim-cavity-batt", foam.material_ref, "batt") if foam.applies_to == RIM_BATT
                else ("rim-cavity-foam", "spray-foam", "foam"))
        for node in rect_region(us[0], z0 / M_PER_IN, us[1], z1 / M_PER_IN, *part,
                                lineweight=PROFILE):
            b.add(node.model_copy(update={"uid": foam.uid}))


def _rim_face(model, plane: CutPlane, foam, outer: float, inner: float, inward: float) -> float:
    """The room face of the rim board the cut crosses, else the framing's outer face."""
    face = outer
    for (a, b), (z0, z1) in _cuts(model, plane):
        if z0 >= foam.z1_m or z1 <= foam.z0_m:
            continue
        low, high = a / M_PER_IN, b / M_PER_IN
        near = high if inward > 0 else low
        if min(outer, inner) - 0.1 < low and high < max(outer, inner) + 0.1 \
                and high - low < _RIM_MOST_IN and inward * (near - face) > 0.0:
            face = near
    return face
