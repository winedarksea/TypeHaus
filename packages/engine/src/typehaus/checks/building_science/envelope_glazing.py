"""Glass over above-grade thermal-envelope wall, per facade: G-004's glazing ratio.

The wall is gross (openings included) and is the wall ``estimate_block_load`` prices: envelope
walls only, a raked top at its mean height, and only the band above the ground outside it.
The glass is windows and glazed doors at product size. A duct or pipe hole is neither.
"""

from __future__ import annotations

from typehaus.checks.building_science.energy_load import _wall_top_z_m
from typehaus.checks.building_science.wwr import FacadeWWR, _facade_for_wall, _wall_length
from typehaus.resolve.envelope_geometry import envelope_geometry
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.opening_product_dimensions import opening_product_area_m2
from typehaus.resolve.site_earth import (
    heated_floor_footprint,
    local_grade_elevation_m,
    open_excavation_floors,
    strip_grade_elevation_m,
)


def envelope_glazing(model: ResolvedModel) -> tuple[FacadeWWR, ...]:
    geometry = envelope_geometry(model)
    floors = open_excavation_floors(model)
    sheltered = heated_floor_footprint(model)
    glazed_doors = {item.tag for item in model.plan.library.door_types if item.glazed}
    buckets = {name: [0.0, 0.0] for name in ("N", "E", "S", "W")}
    facade_of: dict[str, str] = {}
    for wall in model.walls:
        if not geometry.is_envelope_wall(wall):
            continue
        strip = geometry.exterior_grade_strip(wall)
        grade_z = (strip_grade_elevation_m(model, strip, floors)[0] if strip is not None
                   else local_grade_elevation_m(model, [], floors=floors,
                                                sheltered_by=sheltered)[0])
        facade = facade_of[wall.tag] = _facade_for_wall(wall, model)
        exposed_m = max(0.0, _wall_top_z_m(wall) - max(wall.z0_m, grade_z))
        buckets[facade][0] += _wall_length(wall) * exposed_m
    for opening in model.openings:
        facade = facade_of.get(opening.host_wall)
        glazed = (opening.type_ref in glazed_doors if opening.is_door
                  else opening.kind == "window")
        if facade is not None and glazed:
            buckets[facade][1] += opening_product_area_m2(model, opening)
    return tuple(FacadeWWR(name, *buckets[name]) for name in ("N", "E", "S", "W"))
