"""The house as drawn and its ``solar-battery`` variant, composed (params/energy.py).

The editable files state the house as drawn: rough-in only. The variant adds
plan/energy_ess.py, plan/energy_electrical.py, params/solar.py and plan/backup_gear.py, and
patches what differs (below). plan/circuits*.py read the same parameter.
NOT ``# haus: editable``. notes/backup_power.md.
"""

from __future__ import annotations

from params import solar
from params.energy import SOLAR_BATTERY

from plan import backup_gear, energy_electrical, energy_ess, energy_roughin
from typehaus import LayerMaterial, RacewayCable, Service, inch

_PV_WIRE = (
    RacewayCable(count=4, outside_diameter=inch(0.263), cable_type="PV", wet_location=True,
                 role="PV wire, two strings + and -",
                 source="Southwire 10 AWG CU PV XLP 2000V, stock 57996211 (UL 4703, UL 44; 90 C "
                        "wet and dry): approx. OD 0.263 in; size is the engine proposal inside "
                        "EG4 12kPV 10-6 AWG, pending electrician review"),
    RacewayCable(size_awg="10", insulation="THHN/THWN-2",
                 role="PV EGC (proposal pending electrician review)"),
)
_RSD_PAIR = (RacewayCable(
    outside_diameter=inch(0.328), cable_type="CL3", wet_location=True,
    role="RSD initiator loop, 16/2",
    source="Belden 5200F2 techdata: 16-2c shielded, CL3/FPL/PLTC, Wet Location, Direct "
           "Burial, 300 V, 90 C, nom. dia. 0.328 in"),)
# PV source circuits run on dc (decision #123).
_PV = {"service": Service.POWER_DC, "cables": _PV_WIRE}

# storey -> tag -> the fields the variant changes. A tag missing from its storey is an error.
_PATCHES: dict[str, dict[str, dict]] = {
    "basement": {
        # The closet's west side: a Type X leaf on its face (advisory.ess_enclosure).
        "W-B-STR": {"assembly": "STAIRWALL_INT_2X6_BRG_TYPEX", "interior_room": "RM-B-ESS",
                    "layer_materials": (LayerMaterial(layer="ply-stair", material="gwb-ar"),)},
        # Fed by the inverter's load output, not a breaker.
        "ED-B-BACKUP-PANEL": {"circuit": None},
        "EQ-B-HP2-GYM": {"zone_rooms": ("RM-B-GYM", "RM-B-PLAY-N", "RM-B-STAIR",
                                        "RM-B-WORKSHOP", "RM-B-SAUNA", "RM-B-BATH",
                                        "RM-B-ESS")},
        "CD-B-ATTIC-RISER": _PV,
        "CD-A-PV-EAST": _PV,
        "CD-B-PV-INV": {**_PV, "to_ref": "EQ-B-ESS-INV"},
        # The grid port's run to its breaker, and the load port's to the subpanel.
        "CD-B-INV-PANEL": {"circuits": ("CKT-ESS-GRID",), "from_ref": "EQ-B-ESS-INV"},
        "CD-B-INV-BACKUP": {"circuits": (), "from_ref": "EQ-B-ESS-INV"},
        "CD-B-V2H-SPARE": {"from_ref": "EQ-B-ESS-INV"},
        "CD-B-V2H-GAP": {"from_ref": "EQ-B-ESS-INV"},
    },
    "main": {
        "CD-M-RSD-INIT": {"service": Service.POWER_24, "cables": _RSD_PAIR,
                          "from_ref": "ED-M-RSD-INIT", "to_ref": "EQ-B-ESS-INV"},
        "TRIM-STANDARD": {
            "excluded_rooms": ("RM-B-ESS", "RM-B-WORKSHOP", "RM-B-GYM"),
            "uncased_doors": ("D-B-CLOSET", "D-B-ESS")},
    },
    "attic": {"ED-A-PV-JB": {"circuit": "CKT-ESS-GRID"}},
}

_ADDED = {
    "basement": (*energy_ess.ESS_NODES, *energy_ess.ESS_WALLS, *energy_ess.ESS_OPENINGS,
                 *energy_ess.ESS_ROOMS, *energy_ess.ESS_ALARMS, *energy_ess.ESS_POSTS,
                 *energy_electrical.ESS_EQUIPMENT, *energy_electrical.BASEMENT_DEVICES,
                 *energy_electrical.BASEMENT_LIGHTING, *energy_electrical.BASEMENT_SEALS,
                 *energy_electrical.WORKING_SPACE, *backup_gear.BACKUP_GEAR),
    "main": (*energy_electrical.MAIN_DEVICES,),
    "attic": (*solar.ATTIC_ELEMENTS, *energy_electrical.ATTIC_GROUNDING),
}
_AS_DRAWN_ONLY = {
    "basement": (*energy_roughin.BASEMENT_DEVICES, *energy_roughin.HELD_SPACE),
}


def storey(tag: str, elements: list) -> list:
    """Storey ``tag``'s elements for the picked house."""
    if not SOLAR_BATTERY:
        return [*elements, *_AS_DRAWN_ONLY.get(tag, ())]
    patches = _PATCHES.get(tag, {})
    if missing := set(patches) - {e.tag for e in elements}:
        raise ValueError(f"solar-battery patches name nothing on {tag}: {sorted(missing)}")
    return [*(e.model_copy(update=patches[e.tag]) if e.tag in patches else e for e in elements),
            *_ADDED.get(tag, ())]


def device_types(types: tuple) -> tuple:
    """The backup panel is named for the inverter only where there is one."""
    if SOLAR_BATTERY:
        return types
    return tuple(t.model_copy(update={"name": t.name.replace("(EG4 load output)",
                                                            "(backup panel)")})
                 if t.tag == "ED-T-BACKUP-PANEL" else t for t in types)
