"""The MN residential rule set, one module per code article.

Importing this package is what *registers* the rules — the registry is populated by import
side effect, and ``tests/test_permit_coverage.py`` compares ``report.ran`` against every
registered id. A new rule module that is not imported here is a silent coverage hole rather
than a failure, which is why the list below is exhaustive rather than lazy.
"""

from __future__ import annotations

from typehaus.checks.code.mn_residential import (  # noqa: F401 - registers checks
    alarm_offsets,
    alarms,
    attic,
    attic_ventilation,
    circulation,
    crushed_stone_footings,
    egress,
    egress_door,
    egress_openings,
    egress_storey,
    energy_storage,
    fall_protection,
    fire_separation,
    fire_separation_distance,
    fireblocking,
    foam_plastic,
    foundation_protection,
    foundation_wall_top,
    garage_floor,
    glazing,
    handrail_clearance,
    handrail_hardware,
    illumination,
    makeup_air,
    open_risers,
    radon,
    roof_flashing,
    roofing,
    rooftop_pv_access,
    room_area,
    room_dimension,
    rules,
    slab_fill,
    spiral_stair,
    stair_arrival,
    stair_end_risers,
    stair_guards,
    stair_nosings,
    stair_width,
    stair_winders,
    stairs,
    vapor_retarder,
    ventilation,
    whole_house_ventilation,
    window_well,
)
from typehaus.checks.code.mn_residential.profile import MN_2020, PROFILES, get_profile

__all__ = ["MN_2020", "PROFILES", "get_profile"]
