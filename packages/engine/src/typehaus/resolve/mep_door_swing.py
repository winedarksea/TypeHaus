"""A swinging door's leaf sweep as a volume a run must stay out of.

Beside :mod:`typehaus.resolve.mep_envelopes` (which owns the rough-opening prism) so the check
and the router read one derivation. The sector is ``ResolvedOpening.swing_clearance`` -- hinge,
side and radius already resolved for the plan sheets and ``integrity.door_swing_conflict``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel


def _mirrored(ring, wall, center_along_m: float) -> list[tuple[float, float]]:
    """``ring`` reflected across the line normal to ``wall`` at ``center_along_m``."""
    (sx, sy), (ex, ey) = wall.axis
    run = ((ex - sx) ** 2 + (ey - sy) ** 2) ** 0.5 or 1.0
    tx, ty = (ex - sx) / run, (ey - sy) / run
    cx, cy = sx + tx * center_along_m, sy + ty * center_along_m
    out = []
    for x, y in ring:
        along = (x - cx) * tx + (y - cy) * ty
        out.append((x - 2.0 * along * tx, y - 2.0 * along * ty))
    return out


def door_sweep(opening: Any, wall: Any, door_types: Any) -> Any:
    """The plan sweep of every leaf of ``opening``, which has a ``swing_clearance``.

    A French pair's ``swing_clearance`` is its hinge leaf only; the other leaf sweeps the
    mirror quadrant.
    """
    from shapely.geometry import Polygon

    sector = Polygon(opening.swing_clearance)
    kind = next((t for t in door_types if t.tag == opening.type_ref), None)
    if str(getattr(kind.operation, "value", kind.operation) if kind else "") != "double_swing":
        return sector
    return sector.union(Polygon(_mirrored(opening.swing_clearance, wall,
                                          opening.center_along_m)))


def door_swing_prisms(
        model: ResolvedModel) -> list[tuple[str, str, Any, float, float, tuple[str, ...]]]:
    """Each swinging door as ``(tag, host, plan sector, floor z, head z, penetration_for)``.

    A slider, pocket or overhead door has no sector. As in ``door_swing_conflict`` the leaf
    stops at the head: a run above it is clear, a run below it stops the door.
    """
    walls = {wall.tag: wall for wall in model.walls}
    out = []
    for opening in model.openings:
        wall = walls.get(opening.host_wall)
        if wall is None or len(opening.swing_clearance) < 3:
            continue
        sector = door_sweep(opening, wall, model.plan.library.door_types)
        if sector.is_empty or not sector.is_valid:
            continue
        low = wall.base_ref_z_m + opening.sill_m
        out.append((opening.tag, wall.tag, sector, low, low + opening.height_m,
                    tuple(opening.penetration_for or ())))
    return out
