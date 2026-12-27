"""What an estimate lists as unpriced: each quantity once, and only what no other row bills.

``estimate_costs`` collects every row no price matched. Many are a second view of something
another section bills (a duct's solid beside its ``[ducts]`` foot), so a reader could not tell
a real gap from an echo. The tables here say where each echo bills, and a row is dropped only
when that section has rows in this house.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

#: BOM tables no ``ESTIMATE_PLANS`` entry reads, and where each one's scope is billed. A table
#: neither read, nor named here, is listed as unpriced: loud by default.
UNPRICED_VIEWS: dict[str, str] = {
    # Same sticks, aggregated differently — `framing_by_size` is the priced view.
    "framing": "priced as framing_by_size",
    "framing_bom": "priced as framing_by_size",
    "fabricated_members": "how a member is built; its stock is in framing_by_size",
    # Solid categories, so they reach [solids] by qualified key (`glazing:<assembly>`)
    # rather than through a table of their own.
    "glazing_panels": "priced in [solids] as glazing:<assembly> (structural_solids)",
    "glazing_trim": "priced in [solids] as glazing_trim (structural_solids)",
    # The nosings drive an allowance, so the quantity is read, only not by its own section.
    "stair_finish": ("treads bill in [stair_treads] or [framing]; nosings drive the "
                     "finish-transitions allowance"),
    # What is only here (stools, shelf boards) is owner-milled stock whose labour is already
    # in two allowances. Pricing it would bill that work twice (→ takeoff/hardwood.py).
    "hardwood": ("a rough-stock VIEW; shared rows bill in their own sections, "
                 "stools and shelves in [allowances]"),
    # Schedule views of ElectricalDevice placeables, which price per type in [placeables].
    "electrical_devices": "priced in [placeables] as the ED-T-* types",
    "data_devices": "priced in [placeables] as the ED-T-* types",
    "luminaire_schedule": "priced in [placeables] as the ED-T-LT-* types",
    "lighting_controls": "priced in [placeables] as the ED-T-* types",
    "track_lighting_materials": "component order view of track placeables; vendor quote required",
    # Schedule and engineering summaries: a panel schedule is not a thing you buy.
    "panel_schedule": "schedule data; its row COUNT drives the electrical-afci-gfci allowance",
    "service_load": "engineering summary, not a purchase",
    "lighting_load": "engineering summary, not a purchase",
    "poe_budget": "engineering summary, not a purchase",
    "light_runs": "run geometry; its materials price in [light_run_materials]",
    # One row per refrigerant set, priced by an allowance driven off ``kit_length_ft`` (#139).
    "linesets": "kit schedule; priced by an allowance driven off kit_length_ft",
    # Pipe bills in [pipe_runs], elbows in [pipe_fittings]; the hangers by an allowance (#179).
    "appliance_vents": "burner vent schedule; hangers priced by an allowance driven off supports",
    # A dict of summaries; the priced view of it is the ``solar_modules`` list beside it.
    "solar": "priced as solar_modules (the by_product view of this dict)",
    "backup_power": "priced in [placeables] as the EQ-T-* types",
}

_SHEETS = ("sheet_goods", "envelope_layers")
_PIPE = ("pipe_runs",)
_TRIM = ("edge_trim", "cladding_trim")
_VALVES = ("plumbing_specialties",)

#: Solid category -> the BOM tables that bill it by the foot, sheet or piece.
_SOLID_BILLED_IN: dict[str, tuple[str, ...]] = {
    **{f"pipe_{name}": _PIPE for name in (
        "drain", "vent", "water_hot", "water_cold", "gas", "radon", "sump_discharge",
        "refrigerant", "flue", "combustion_air")},
    "vent": _PIPE,
    "pipe_sleeve": ("sleeves",),
    **{name: _VALVES for name in (
        "cleanout_fitting", "cleanout_extension", "cleanout_cap", "main_shutoff", "shutoff",
        "backflow_preventer", "vacuum_breaker", "water_hammer_arrestor", "expansion_tank",
        "prv", "ro_stub", "trap_primer", "backwater_valve")},
    **{f"duct_{name}": ("ducts",) for name in (
        "supply", "return", "exhaust", "dryer", "transfer", "outdoor_air")},
    "insulation_wrap": ("duct_insulation",),
    "terminal_neck": ("duct_parts",),
    "conduit_power": ("conduit",), "conduit_data": ("data_raceways",),
    "gutter": ("drainage",), "downspout": ("drainage",), "leader_extension": ("drainage",),
    "fascia": _TRIM, "flashing": _TRIM, "cladding_trim": ("cladding_trim",),
    "sealant_joint": _TRIM, "joint_cover": _TRIM,
    "column_bead": ("column_trim",),
    "ceiling": _SHEETS, "wall_end_board": _SHEETS, "opening_lining": _SHEETS,
    "insulation": ("envelope_layers",),
    "railing": ("railings",), "railing_infill": ("railings",),
    "connector": ("hardware",),
    "attic_access": ("openings",), "attic_access_block": ("framing_by_size",),
    "beam": ("framing_by_size",),
    # The stone lifts bill in [excavation] with the native fill and the clay cap.
    "backfill_stone": ("excavation",), "backfill_native": ("excavation",),
    "backfill_cap": ("excavation",),
}

#: Roof-edge member categories in the framing cut list that another table bills.
_MEMBER_BILLED_IN: dict[str, tuple[str, ...]] = {
    **{name: ("edge_trim", "cladding_trim", "roofing") for name in (
        "fascia", "soffit", "cladding", "corner_trim", "ridge_cap", "drip_edge",
        "ridge_closure")},
    "gutter": ("drainage",),
    "roof_panel_hem": ("envelope_layers",),
}

#: Fields to read an unread table's row key from, most identifying first. A generic reader
#: cannot know a new table's shape, and a coarse "channel / 31.4 LF" line is worth far more
#: than the silence it replaces.
_UNREAD_KEY_FIELDS = ("item", "part", "kind", "category", "material", "spec", "system",
                      "type", "profile", "mark", "tag")


def unread_table_rows(bom_key: str, table: list[Any]) -> list[dict[str, Any]]:
    """One entry per distinct (key, unit) in a table no price plan reads, summed."""
    groups: dict[tuple[str, str], float] = {}
    for row in table:
        if not isinstance(row, Mapping):
            continue
        key = next((str(row[field]) for field in _UNREAD_KEY_FIELDS
                    if isinstance(row.get(field), str) and row[field]), bom_key)
        unit_value = row.get("unit")
        unit = unit_value if isinstance(unit_value, str) and unit_value else "ea"
        quantity = row.get("quantity")
        amount = float(quantity) if isinstance(quantity, (int, float)) else 1.0
        groups[(key, unit)] = groups.get((key, unit), 0.0) + amount
    return [{"section": bom_key, "key": key, "quantity": round(amount, 2), "unit": unit}
            for (key, unit), amount in sorted(groups.items())]


def billed_elsewhere(bom: Mapping[str, Any], bom_key: str, row: Mapping[str, Any]) -> bool:
    """Whether another table with rows in this house bills this one's material."""
    if bom_key == "structural_solids":
        # A category carrying a material is its own purchase: a steel stand is not a stud.
        names = [] if row.get("structure_material") else [str(row.get("category"))]
        where = _SOLID_BILLED_IN
    elif bom_key == "framing_by_size":
        names, where = list(row.get("types") or ()), _MEMBER_BILLED_IN
    elif bom_key == "wood_surfaces":
        # The row itself names the section that also lists it.
        return any(row.get(f"also_in_{table}") and bom.get(table)
                   for table in ("floor_finishes", "envelope_layers", "structural_solids"))
    else:
        # A cased opening buys nothing by itself: its studs, board and trim bill as such.
        return bom_key == "openings" and row.get("kind") == "rough_opening"
    return bool(names) and all(
        any(bom.get(table) for table in where.get(name, ())) for name in names)


def unpriced_rows(bom: Mapping[str, Any],
                  misses: Iterable[tuple[str, Mapping[str, Any], dict[str, Any]]],
                  priced: Mapping[str, set[str]], read: Iterable[str]) -> list[dict[str, Any]]:
    """The estimate's ``unpriced`` list, one summed entry per (section, key, unit).

    ``misses`` is ``(bom table, bom row, entry)`` for each row no price matched. One a second
    section reading the same table priced is dropped, as is a second section's echo of a miss:
    ``[furnishings]`` reads the ``placeables`` rows, and one sofa is one gap.
    """
    merged: dict[tuple[str, str, str], dict[str, Any]] = {}
    first_section: dict[tuple[str, str], str] = {}
    for bom_key, row, entry in misses:
        key = str(entry["key"])
        if (key in priced.get(bom_key, ()) or billed_elsewhere(bom, bom_key, row)
                or first_section.setdefault((bom_key, key), entry["section"])
                != entry["section"]):
            continue
        slot = (entry["section"], key, entry["unit"])
        if slot in merged:
            merged[slot]["quantity"] = round(merged[slot]["quantity"] + entry["quantity"], 2)
        else:
            # The facts that file an install part by trade travel with its gap.
            facts = ({k: row[k] for k in ("carrier", "equipment_kind") if k in row}
                     if entry["section"] == "install_parts" else {})
            merged[slot] = {**entry, **facts}
    out = list(merged.values())
    known = set(read) | set(UNPRICED_VIEWS)
    for bom_key, table in bom.items():
        if bom_key not in known and isinstance(table, list) and table:
            out.extend(unread_table_rows(bom_key, table))
    return out


__all__ = ["UNPRICED_VIEWS", "billed_elsewhere", "unpriced_rows", "unread_table_rows"]
