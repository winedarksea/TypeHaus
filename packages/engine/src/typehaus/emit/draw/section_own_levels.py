"""The levels of a section through a building beside the house: its own, not the house's floors."""

from __future__ import annotations

from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.foundation_marks import foundation_walls
from typehaus.emit.draw.opening_level import garage_floor
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.section_levels import Rung, rungs
from typehaus.emit.draw.section_poche import Cut
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_finished import finished_roof_elevations
from typehaus.resolve.room_floor import room_floor_elevation


def own_rungs(model: ResolvedModel, plane: CutPlane, cut: Cut, crop) -> list[Rung]:
    """Floor, foundation top, plate and ridge of the building drawn; none where a wall
    of the house itself is in the window: its levels are the set's."""
    walls = [w for w in model.walls if w.uid in cut.by_uid]
    house = {primary.tag for primary, _here in model.plan.levels()}
    roofs = [r for r in model.roofs if r.uid in cut.by_uid]
    if not walls or not roofs or any(w.storey in house for w in walls):
        return []
    mine = {w.storey for w in walls}
    out = [rung for rung in rungs(model, plane, cut, crop) if rung.grade]
    floors: dict[tuple[str, ...], float] = {}
    for room in model.rooms:
        if room.storey in mine and ring_intervals(tuple(room.clear_face), plane):
            words, z = (garage_floor(model, room) if str(room.occupancy) == "garage" else
                        (f"{room_name(model, room.tag)} floor", room_floor_elevation(model, room)))
            name, _at_its, where = words.partition(" at its ")
            floors[(name.upper(),
                    f"{where.capitalize() or 'Top of slab'} {feet_inches_signed(z)}")] = z
    out += [_rung(z, *lines, chained=True) for lines, z in floors.items()]
    poured = {w.tag for w in foundation_walls(model)}
    tops = [w for w in walls if w.top_z0_m is None and w.top_z1_m is None]
    for what, found in (
            ("foundation wall", [w.z1_m for w in tops if w.tag in poured]),
            ("wall plate", [w.z1_m for w in tops if w.tag not in poured])):
        if found:
            out.append(_rung(max(found), f"Top of {what} {feet_inches_signed(max(found))}"))
    surface, rafter = max((finished_roof_elevations(model, r)[1], r.ridge_z_m) for r in roofs)
    out.append(_rung(surface, f"ROOF RIDGE {feet_inches_signed(surface)}",
                     f"Top of rafter {feet_inches_signed(rafter)}", chained=True))
    return sorted(out, key=lambda rung: rung.z_in)


def _rung(z_m: float, *lines: str, chained: bool = False) -> Rung:
    return Rung(z_m / M_PER_IN, lines, chained=chained)

