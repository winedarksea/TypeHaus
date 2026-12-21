"""R311.7.6 at a spiral: a door leaf sweeping its treads, or the platform it lands on.

The section lets a flight go without a landing only where no door swings over the stairs. A
leaf over the treads FAILs. A leaf over the platform alone sweeps a landing, which the section
does not forbid, so it is ADVISORY. A tread counts where the leaf passes through it or through
the headroom over it. A hinged leaf within its own width of the spiral that resolves no swing
is UNKNOWN; a slider, pocket or overhead door has none to resolve.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.checks._authoring import advisory
from typehaus.checks.code.mn_residential._common import _fail, _pass, _unknown
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding, Result
from typehaus.resolve.mep_door_swing import door_sweep
from typehaus.resolve.overlay import intersection, union_all
from typehaus.resolve.stairs.spiral_geometry import SPIRAL_HEADROOM_M

_SWEEP_TOL_M2 = 0.0254 ** 2
#: ``DoorOperation`` values whose leaf stays in the wall plane or runs overhead.
_NO_SWEEP = {"slide", "pocket", "overhead"}


def _may_sweep(ctx: CheckContext, door: Any, wall: Any, footprint: Any) -> bool:
    """Could a door with no resolved swing reach ``footprint``? Yes, unless shown otherwise."""
    kind = next((t for t in ctx.plan.library.door_types if t.tag == door.type_ref), None)
    if kind is not None and str(getattr(kind.operation, "value", kind.operation)) in _NO_SWEEP:
        return False
    if wall is None:
        return True
    axis = LineString(wall.axis)
    half = door.width_m / 2.0
    leaf = LineString([axis.interpolate(max(0.0, door.center_along_m + s * half))
                       for s in (-1, 1)])
    return bool(leaf.distance(footprint) <= door.width_m)


def door_over_spiral(ctx: CheckContext, stair: Any, cid: str, code: str) -> list[Finding]:
    spiral, out = stair.spiral, []
    treads = [(Polygon(m.plan_outline), m.z0_m, m.z1_m) for m in stair.members
              if m.plan_outline]
    plate = Polygon(spiral.platform)

    def swept(sector: Polygon, shapes: list[Any]) -> float:
        return intersection(sector, union_all(shapes)).area if shapes else 0.0

    for door in ctx.model.openings:
        if not door.is_door:
            continue
        wall = ctx.model.wall(door.host_wall)
        tags = (stair.tag, door.tag)
        unswept = _unknown(cid, f"{door.tag} could reach {stair.tag} and resolves no swing or "
                           "no host wall, so whether its leaf sweeps the stair is unknown",
                           tags, code)
        if wall is None:
            if _may_sweep(ctx, door, wall, plate):
                out.append(unswept)
            continue
        foot = getattr(wall, "base_ref_z_m", wall.z0_m) + door.sill_m
        head = foot + door.height_m

        def met(z0: float, z1: float, low: float = foot, high: float = head) -> bool:
            return z0 < high and z1 + SPIRAL_HEADROOM_M > low

        if len(door.swing_clearance) < 3:
            near = [p for p, z0, z1 in treads if met(z0, z1)]
            near += [plate] if met(spiral.platform_z0_m, spiral.platform_z1_m) else []
            if near and _may_sweep(ctx, door, wall, union_all(near)):
                out.append(unswept)
            continue
        sector = door_sweep(door, wall, ctx.plan.library.door_types)
        over = swept(sector, [p for p, z0, z1 in treads if met(z0, z1)])
        on_plate = (swept(sector, [plate])
                    if met(spiral.platform_z0_m, spiral.platform_z1_m) else 0.0)
        if over > _SWEEP_TOL_M2:
            out.append(_fail(cid, f"{door.tag}'s leaf swings over {stair.tag}'s treads "
                             f"({over / 0.0254 ** 2:.0f} sq in of its sweep)", tags, code))
        elif on_plate > _SWEEP_TOL_M2:
            out.append(advisory(
                cid, f"{door.tag}'s leaf sweeps {on_plate / 0.0254 ** 2:.0f} sq in of "
                f"{stair.tag}'s platform, where the climber steps off; {code} bars a door over "
                "the stairs, not over a landing", tags, Result.ADVISORY, code=code))
    return out or [_pass(cid, f"no door leaf sweeps {stair.tag}'s treads or platform", code)]
