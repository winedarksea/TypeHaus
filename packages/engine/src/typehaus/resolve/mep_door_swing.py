"""A swinging door's leaf sweep as a volume a run must stay out of.

Beside :mod:`typehaus.resolve.mep_envelopes` (which owns the rough-opening prism) so the check
and the router read one derivation. The sector is ``ResolvedOpening.swing_clearance`` -- hinge,
side and radius already resolved for the plan sheets and ``integrity.door_swing_conflict``.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

from typehaus.resolve.geometry import wall_frame

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel


def _mirrored(ring, wall, center_along_m: float) -> list[tuple[float, float]]:
    """``ring`` reflected across the line normal to ``wall`` at ``center_along_m``."""
    (sx, sy), (tx, ty), _normal, _length = wall_frame(wall)
    cx, cy = sx + tx * center_along_m, sy + ty * center_along_m
    out = []
    for x, y in ring:
        along = (x - cx) * tx + (y - cy) * ty
        out.append((x - 2.0 * along * tx, y - 2.0 * along * ty))
    return out


def door_leaves(opening: Any, wall: Any, door_types: Any) -> list[Any]:
    """The swept ring of each leaf of ``opening`` (hinge, closed tip, then the arc).

    A French pair's or four-panel bifold's ``swing_clearance`` is its hinge-jamb side only;
    the other side sweeps the mirror image.
    """
    kind = next((t for t in door_types if t.tag == opening.type_ref), None)
    operation = str(getattr(kind.operation, "value", kind.operation) if kind else "")
    two_sided = operation == "double_swing" or (
        operation == "bifold" and getattr(opening, "bifold_panels", 4) == 4)
    if not two_sided:
        return [opening.swing_clearance]
    return [opening.swing_clearance,
            _mirrored(opening.swing_clearance, wall, opening.center_along_m)]


def door_sweep(opening: Any, wall: Any, door_types: Any) -> Any:
    """The plan sweep of every leaf of ``opening``, which has a ``swing_clearance``."""
    from shapely.geometry import Polygon

    first, *rest = (Polygon(ring) for ring in door_leaves(opening, wall, door_types))
    return first.union(rest[0]) if rest else first


def leaf_stop_degrees(leaf: Any, body: Any) -> float | None:
    """How far a leaf (one ``door_leaves`` ring) opens before ``body`` stops it; None where
    the body is clear of the sweep. The leaf is its hinge line, without thickness."""
    from shapely.geometry import Polygon

    hit = Polygon(leaf).intersection(body)
    if hit.area <= 1e-8:
        return None
    (hx, hy), (tx, ty) = leaf[0], leaf[1]
    ax, ay = tx - hx, ty - hy
    return min(math.degrees(math.atan2(abs(ax * (y - hy) - ay * (x - hx)),
                                       ax * (x - hx) + ay * (y - hy)))
               for x, y in hit.convex_hull.exterior.coords)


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
