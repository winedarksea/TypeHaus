"""An escape well's ladder: two flat-bar rails, round rungs and four wall brackets (#172).

It stands on the front well wall, opposite the window, clear of the open sash. Dry-stacked
courses step back, so the ladder leans with them: its reference plane passes through each
course's top inner edge, the points that reach furthest into the well. A liner is plumb.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from shapely.geometry import MultiPoint
from shapely.geometry.polygon import orient

from typehaus.resolve.box_support_mesh import bar, block
from typehaus.resolve.connector_geometry.mesh import combine_meshes
from typehaus.resolve.geometry_ir import GMesh

_IN = 0.0254
_RIM_MARGIN_M = 2 * _IN  # no rung lands at the rim
_RAIL_OVER_RUNG_M = 1 * _IN
#: Bracket foot plate, along the wall and up it (representative).
_FOOT_W_M, _FOOT_H_M = 2 * _IN, 3 * _IN
_UP = (0.0, 0.0, 1.0)


@dataclass(frozen=True)
class WellLadder:
    mesh: GMesh
    ring: list[tuple[float, float]]  # plan hull
    z0_m: float
    z1_m: float
    rungs: int
    #: House wall's finish face to the ladder's nearest point.
    clear_m: float


def well_ladder(frame: Any, ladder: Any, row: Any, *, centre: float, projection: float,
                courses: int, bottom_z: float, floor_z: float, depth: float) -> WellLadder:
    unit = row.unit_height.meters if courses else 0.0
    step = row.setback_per_course.meters if courses else 0.0
    spacing = ladder.rung_spacing.meters
    width, thick = ladder.rail_width.meters, ladder.rail_thickness.meters
    along, outward = (*frame.along, 0.0), (*frame.outward, 0.0)

    def rung_depth(z: float) -> float:
        wall = projection + (step * ((z - bottom_z) / unit - 1) if courses else 0.0)
        return wall - ladder.projection.meters

    def at(station: float, d: float, z: float) -> tuple[float, float, float]:
        return (*frame.xy(centre + station, frame.face + d), z)

    def anchor(z: float, lean: float) -> tuple[float, float]:
        """``(z, wall depth)`` at the middle of the course nearest a rung; ``lean`` breaks a
        rung on a bed joint up (+) or down (-)."""
        if not courses:
            return z, projection
        k = math.floor((z - bottom_z) / unit + lean * 1e-3)
        k = min(max(k, 0), courses - 1)
        return bottom_z + (k + 0.5) * unit, projection + k * step

    rungs = max(1, math.floor((depth - _RIM_MARGIN_M) / spacing + 1e-6))
    levels = [floor_z + spacing * (i + 1) for i in range(rungs)]
    top = levels[-1] + _RAIL_OVER_RUNG_M
    half = ladder.rung_width.meters / 2
    parts = [bar(at(-half, rung_depth(z), z), at(half, rung_depth(z), z), outward, _UP,
                 ladder.rung_diameter.meters, 0.0, "tube") for z in levels]
    for side in (-1.0, 1.0):
        rail = side * (half + thick / 2)
        parts.append(bar(at(rail, rung_depth(floor_z), floor_z), at(rail, rung_depth(top), top),
                         outward, along, width, thick))
        strap = side * (half + 1.5 * thick)  # lapped on the rail's outer side
        for z, wall in sorted({anchor(levels[0], 1.0), anchor(levels[-1], -1.0)}):
            near = rung_depth(z)
            parts.append(block(at(strap, (near + wall) / 2, z), (along, outward, _UP),
                               (thick / 2, (wall - near) / 2, width / 2)))
            parts.append(block(at(strap, wall - thick / 2, z), (along, outward, _UP),
                               (_FOOT_W_M / 2, thick / 2, _FOOT_H_M / 2)))
    mesh = combine_meshes(*parts)
    ring = orient(MultiPoint([p[:2] for p in mesh.positions]).convex_hull)
    face = frame.xy(0.0, frame.face)
    clear = min((p[0] - face[0]) * outward[0] + (p[1] - face[1]) * outward[1]
                for p in mesh.positions)
    zs = [p[2] for p in mesh.positions]
    return WellLadder(mesh=mesh, ring=[tuple(p) for p in list(ring.exterior.coords)[:-1]],
                      z0_m=min(zs), z1_m=max(zs), rungs=rungs, clear_m=clear)
