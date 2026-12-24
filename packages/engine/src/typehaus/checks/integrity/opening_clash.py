"""Two rough openings in one place, and a head above its wall: ``integrity.opening_fits``.

Framing builds both without comment, and what is then reported is stud against stud by uid.
These name the openings.
"""

from __future__ import annotations

from itertools import combinations

from typehaus.checks._authoring import advisory
from typehaus.findings import Finding, Result, Severity
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_walls import is_raked, wall_top_at

_CHECK_ID = "integrity.opening_fits"
_TOL_M = 1e-3


def _failed(message: str, tags: tuple[str, ...]) -> Finding:
    return advisory(_CHECK_ID, message, tags, Result.FAIL, severity=Severity.ERROR)


def _may_share_a_place(a, b) -> bool:
    """A finish-only recess cuts no framing, and two blind ones may back onto each other."""
    if any(op.depth_m is not None and not op.framing_required for op in (a, b)):
        return True
    return a.depth_m is not None and b.depth_m is not None and a.depth_from != b.depth_from


def _overlap(a, b) -> tuple[float, float]:
    along = ((a.width_m + b.width_m) / 2 - abs(a.center_along_m - b.center_along_m))
    high = min(a.sill_m + a.height_m, b.sill_m + b.height_m) - max(a.sill_m, b.sill_m)
    return min(along, a.width_m, b.width_m), high


def _over_wall_top(wall, op) -> float:
    """How far the head stands over the wall, at the jamb where a raked top is lower."""
    (x0, y0), (x1, y1) = wall.axis
    run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    ends = [(op.center_along_m + side * op.width_m / 2) / run for side in (-1, 1)]
    if is_raked(wall):
        top = min(wall_top_at(wall, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in ends)
        top -= wall.rake_plate_drop_m
    else:
        top = wall.z1_m if wall.plate_top_z_m is None else wall.plate_top_z_m
    return wall.base_ref_z_m + op.sill_m + op.height_m - top


def opening_clashes(model) -> list[Finding]:
    by_wall: dict[str, list] = {}
    for op in model.openings:
        by_wall.setdefault(op.host_wall, []).append(op)
    out: list[Finding] = []
    for tag, ops in by_wall.items():
        wall = model.wall(tag)
        if wall is None:
            continue
        for op in ops:
            over = _over_wall_top(wall, op)
            if over > _TOL_M:
                out.append(_failed(f"opening {op.tag}'s head stands {over / M_PER_IN:.1f}\" above "
                                   f"the top of {tag}: lower its sill or its height",
                                   (op.tag, tag)))
        for a, b in combinations(ops, 2):
            along, high = _overlap(a, b)
            if min(along, high) > _TOL_M and not _may_share_a_place(a, b):
                out.append(_failed(f"openings {a.tag} and {b.tag} overlap in {tag} by "
                                   f"{along / M_PER_IN:.1f}\" along the wall and "
                                   f"{high / M_PER_IN:.1f}\" in height", (a.tag, b.tag, tag)))
    return out
