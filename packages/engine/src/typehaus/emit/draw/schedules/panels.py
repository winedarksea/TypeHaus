"""E-601: one breaker schedule per panel, the service load and the backup system. E-606:
how long the backup runs.
Views of ``Library.circuits`` and ``takeoff.electrical``; nothing is summed here."""

from __future__ import annotations

from typehaus.emit.draw.open_items import OpenItem, item_ref, open_cell, open_items_table
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.component_words import join_words
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.trade_sheet.marks import (
    DASH,
    circuit_marks,
    names_by_tag,
    panel_letters,
    plain,
    room_words,
)
from typehaus.model.nec import NEC
from typehaus.resolve.model import ResolvedModel

BACKUP, WIRE = "electrical.backup_inverter", "electrical.wire_sizes"
_RECEPTACLES = frozenset({"receptacle", "gfci", "receptacle_240"})
_TIER = {"always_on": "ON BACKUP", "surplus": "ON BACKUP, SHEDS FIRST"}


def panel_tables(model: ResolvedModel) -> list[ScheduleTable]:
    from typehaus.takeoff import backup_component_rows

    names = names_by_tag(model)
    tables = [_panel(model, tag, letter, names)
              for tag, letter in panel_letters(model).items()]
    tables = [table for table in tables if table.rows]
    if tables:
        last = tables[-1]
        sized = any(c.conductor_awg for c in model.plan.library.circuits)
        tables[-1] = ScheduleTable(last.title, last.columns, last.rows, (*last.notes, *(
            note for note in _NOTES if sized or not note.startswith("Wire sizes"))))
    tables.append(_service_load(model, names))
    backup = backup_component_rows(model)
    if backup:
        tables.append(ScheduleTable(
            "BACKUP POWER COMPONENTS", ("Component", "Qty", "Basis"),
            [(plain(str(row["component"]), names), f"{row['count']}",
              plain(str(row["basis"]), names)) for row in backup]))
    if bare := [c for c in model.plan.library.circuits if not c.conductor_awg]:
        gaps = open_items_table(model, [OpenItem(
            f"Wire size not stated on {len(bare)} branch circuit{'s' if len(bare) > 1 else ''}.",
            "Electrician, before rough-in", key=WIRE)])
        tables += [gaps] if gaps is not None else []
    return tables


_NOTES = (
    "Circuit A-14 is panel A, space 14. The plans carry the same marks.",
    "Wire sizes are proposed; the licensed electrician confirms them before rough-in.",
    "GFCI, AFCI: at the breaker unless noted. GFCI-C is a listed Class C device for equipment.",
    f"{DASH}: no breaker protection beyond overcurrent is specified, or the fact does not apply.",
)


def _panel(model: ResolvedModel, tag: str, letter: str, names) -> ScheduleTable:
    from typehaus.takeoff import panel_schedule

    marks = circuit_marks(model)
    circuits = {c.tag: c for c in model.plan.library.circuits}
    rows = [row for row in panel_schedule(model) if row["panel"] == tag]
    rows.sort(key=lambda row: (circuits[row["circuit"]].slot is None,
                               circuits[row["circuit"]].slot or 0, str(row["circuit"])))
    return ScheduleTable(
        f"PANEL {letter}{_panel_words(model, tag)}",
        ("Circuit", "Serves", "Breaker", "Volts", "Wire", "Outlet", "Protection", "VA"),
        [(marks[row["circuit"]], plain(str(row["description"]), names),
          f"{row['breaker_amps']} A, {row['poles']}-pole", f"{row['volts']}",
          open_cell(WIRE, DASH) if not circuits[row["circuit"]].conductor_awg
          else wire_words(circuits[row["circuit"]]), str(row["nema"] or DASH),
          protection(model, row),
          f"{row['connected_va']:,.0f}" if row["connected_va"] else DASH) for row in rows])


def _panel_words(model: ResolvedModel, tag: str) -> str:
    """``: 200 A MAIN, 60 SPACES, WORKSHOP``."""
    from typehaus.resolve.placeables import placed_xy
    from typehaus.resolve.room_lookup import room_owning

    element = model.plan.by_tag(tag)
    if element is None:
        return ""
    product = next((t for t in model.plan.library.electrical_device_types
                    if t.tag == element.type_ref), None)
    room = element.room
    if room is None:
        storey = next((s.tag for s in model.plan.storeys
                       if any(e.tag == tag for e in model.plan.storey_elements(s.tag))), "")
        found = room_owning(model, storey, placed_xy(model, element)) if storey else None
        room = found.tag if found is not None else None
    parts = [f"{product.bus_amps} A bus" if product is not None and product.bus_amps else "",
             f"{product.spaces} spaces" if product is not None and product.spaces else "",
             room_words(model, room) if room else ""]
    text = ", ".join(p for p in parts if p).upper()
    return f": {text}" if text else ""


def wire_words(circuit) -> str:
    """``8 / 10 Cu``: conductor and equipment ground, AWG."""
    if not circuit.conductor_awg:
        return DASH
    metal = "Al" if circuit.conductor_material == "aluminum" else "Cu"
    ground = f" + {circuit.egc_awg} gnd" if circuit.egc_awg else ""
    return f"#{circuit.conductor_awg}{ground} {metal}"


def protection(model: ResolvedModel, row) -> str:
    gfci = ("GFCI-C" if row.get("gfci_class") == "C" else "GFCI") if row["gfci"] else ""
    if not gfci:
        kinds = [getattr(getattr(model.plan.by_tag(tag), "kind", None), "value", "")
                 for tag in row["devices"]]
        outlets = [kind for kind in kinds if kind in _RECEPTACLES]
        if outlets and "light" not in kinds and all(kind == "gfci" for kind in outlets):
            gfci = "GFCI AT OUTLET"
        elif "gfci" in outlets:
            gfci = "GFCI OUTLETS PER PLAN"
    parts = (gfci, "AFCI" if row["afci"] else "", "SURGE DEVICE" if row["spd"] else "",
             "POWER SOURCE" if row["source"] else "", _TIER.get(str(row["backup_tier"]), ""))
    return ", ".join(part for part in parts if part) or DASH


def _service_load(model: ResolvedModel, names) -> ScheduleTable:
    from typehaus.takeoff import panel_feeders, service_load_summary
    from typehaus.takeoff.electrical import (
        FIRST_8KVA,
        GENERAL_LIGHTING_VA_PER_FT2,
        REMAINDER_DEMAND_FACTOR,
    )

    load = service_load_summary(model)
    rows = [
        ("Conditioned floor area", f"{load['floor_area_ft2']:,.0f} sf"),
        (f"General lighting ({GENERAL_LIGHTING_VA_PER_FT2:g} VA/sf) + small "
         "appliance and laundry", f"{load['general_lighting_va']:,.0f} VA"),
        ("Fixed appliances", f"{load['fixed_appliance_va']:,.0f} VA"),
        (f"Demand on the two above, NEC {NEC.OPTIONAL_GENERAL_LOADS}",
         f"first {FIRST_8KVA:,.0f} VA at 100%, rest at {REMAINDER_DEMAND_FACTOR:.0%}"),
        (f"Heating and cooling, largest selection, NEC {load['hvac_selection']}",
         f"{load['hvac_va']:,.0f} VA"),
        ("EV charging (continuous)", f"{load['ev_va']:,.0f} VA"),
        ("SERVICE DEMAND", f"{load['demand_va']:,.0f} VA = {load['demand_amps']:.0f} A"),
        ("Service rating", f"{load['service_amps']:.0f} A: demand "
                           + ("fits" if load["within_service"] else "EXCEEDS IT")),
    ]
    # One row per panel stating a main: the service total cannot say whether a feeder fits.
    rows.extend((f"{names.get(row.panel, row.panel)} feeder demand (estimate)",
                 _feeder_words(row)) for row in panel_feeders(model))
    return ScheduleTable("SERVICE LOAD: " + str(load["method"]).upper(), ("Line", "Value"), rows)


def _feeder_words(row) -> str:
    """``71 A of 90 A feeder breaker (100 A main in panel)``."""
    if row.feeder_amps is not None and row.feeder_amps < row.main_amps:
        return (f"{row.demand_amps:.0f} A of {row.feeder_amps:.0f} A feeder breaker "
                f"({row.main_amps:.0f} A main in panel)")
    return f"{row.demand_amps:.0f} A of {row.main_amps:.0f} A main"


def _hours(hours: float | None) -> str:
    """An unknown autonomy prints as unknown, never as 0.0 h."""
    return "not computable (no storage or no draw stated)" if hours is None \
        else f"{hours:.1f} h"


def runtime_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """E-606: the runtime ESTIMATE (→ takeoff/backup_calc.py), or nothing where none is modelled."""
    from typehaus.takeoff import backup_runtime_summary

    runtime = backup_runtime_summary(model)
    if not runtime.get("modeled"):
        return []
    autonomy, bridge, peak = runtime["autonomy"], runtime["darkness_bridge"], runtime["peak"]
    summer, winter = runtime["cycle_48h"], runtime["cycle_48h_winter"]
    idle, efficiency = autonomy["inverter_idle_w"], autonomy["inverter_efficiency"]
    rows = [
        ("Usable storage",
         f"{autonomy['usable_kwh']:g} kWh of {autonomy['nameplate_kwh']:g} "
         f"({autonomy['depth_of_discharge']:.0%} depth of discharge)"),
        ("Simultaneous backup load",
         f"{peak['simultaneous_va']:,.0f} VA of "
         + (f"{peak['inverter_kw_continuous']:g} kW continuous"
            if peak["inverter_kw_continuous"] is not None else f"a rating, {item_ref(BACKUP)}")),
        ("Inverter idle draw / efficiency",
         (f"{idle:g} W" if idle is not None else open_cell(BACKUP)) + " / "
         + (f"{efficiency:.0%}" if efficiency is not None else open_cell(BACKUP))),
        ("Always-on circuits, no sun", _hours(autonomy["hours_always_on_only"])),
        ("Shed-first circuits, strong day (summer / December)",
         f"{summer['surplus_kwh']:g} / {winter['surplus_kwh']:g} kWh = "
         f"{_hours(summer['surplus_hours'])} / {_hours(winter['surplus_hours'])}"),
        (f"48 h always-on, {summer['array_kw']:g} kW array (summer / December)",
         f"{summer['net_kwh_always_on']:+g} / {winter['net_kwh_always_on']:+g} kWh"),
        (f"Dark day + {bridge['longest_night_h']:.1f} h night",
         f"Needs {bridge['required_kwh']:g} kWh, has {bridge['usable_kwh']:g}"),
    ]
    lacking = [words for value, words in (
        (peak["inverter_kw_continuous"], "continuous rating"), (idle, "idle draw"),
        (efficiency, "efficiency")) if value is None]
    gaps = open_items_table(model, [OpenItem(
        f"Backup inverter: its {join_words(lacking)} {'are' if len(lacking) > 1 else 'is'} not "
        "stated.", "Electrician, before ordering", key=BACKUP)] if lacking else [])
    return [ScheduleTable("BACKUP RUNTIME: ESTIMATE, NOT A GUARANTEE", ("Line", "Value"), rows,
                          notes=(_sentence(str(runtime["verdict"])),)),
            *([gaps] if gaps is not None else [])]


def has_runtime(model: ResolvedModel) -> bool:
    from typehaus.takeoff import backup_runtime_summary

    return bool(backup_runtime_summary(model).get("modeled"))


def write_runtime_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                           page: int = 0) -> None:
    write_tables(pdf, model, number, name, runtime_tables(model), page)


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:].rstrip(".") + "."
