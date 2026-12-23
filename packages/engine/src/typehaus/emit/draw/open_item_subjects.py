"""The permit checklist's lines by subject: what one person closes in one sitting."""

from __future__ import annotations

from collections.abc import Sequence

#: ``(subject, marks)``: the first subject a line's first check id holds a mark of.
_SUBJECTS = (
    ("Stairs, guards and headroom", (".R305", ".R311_7", ".R311_6", ".R312", ".R303_7")),
    ("Doors and ways out", (".R310", ".R311")),
    ("Alarms", (".R314", ".R315")),
    ("Light and fresh air", (".R303", ".N1103", "makeup_air")),
    ("Garage", (".R302_5", ".R309")),
    ("Fire protection", (".R302", ".R316", "fireblock")),
    ("Glass", (".R308",)),
    ("Roof and attic", (".R905", ".R806", ".R807", "rafter", "roof_diaphragm")),
    ("Site and drainage", (".R401", ".R405", "site_")),
    ("Insulation and air sealing", ("energy_", "vapor_retarder", ".N1102", "_insulation")),
    ("Solar and battery", (".R324", ".R327", "NEC_690", "NEC_705")),
    ("Surge protection", ("NEC_215", "NEC_230")),
    ("Grounding and bonding", ("NEC_250",)),
    ("Electrical panel", ("electrical.panel",)),
    ("Outlets and circuits", ("electrical.", ".E3", ".NEC_")),
    ("Vents and exhaust", ("vent_termination", "appliance_vent", ".M1502", "erv_")),
    ("Pipes through and under concrete", ("mep.sleeve", "under_slab", "sewer_exit")),
    ("Drains and vents", ("drain_slope", "wet_wall", "pipe_sizing", "trap_arm",
                          "vent_aggregate")),
    ("Shower", ("shower",)),
    ("Water supply and water heater", ("shutoff", "control_valve", "water_heater")),
    ("Heating and cooling", ("mep.",)),
    ("Structure", ("structural.",)),
)
OTHER = "Building"


def subject_of(check_ids: Sequence[str]) -> str:
    first = check_ids[0] if check_ids else ""
    return next((subject for subject, marks in _SUBJECTS if any(m in first for m in marks)),
                OTHER)
