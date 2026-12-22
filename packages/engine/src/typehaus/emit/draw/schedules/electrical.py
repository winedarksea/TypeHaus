"""The E-6xx schedule pages: panel and service load, luminaires and controls, low-voltage.

These are the sheets the E-1xx/E-2xx plans are unreadable without — the plans carry marks,
and a mark only becomes a product here.
"""

from __future__ import annotations

from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.tables import _number
from typehaus.model.nec import NEC, cite
from typehaus.resolve.model import ResolvedModel

#: The tier, not just the fact: which circuits ride through an outage and which a relay drops.
_TIER_LABEL = {"always_on": "BKUP-ON", "surplus": "BKUP-SURP"}


def _hours_label(hours: float | None) -> str:
    """An unknown autonomy prints as unknown — never as "0.0 h", which reads as a fact."""
    return "not computable (no storage or no authored draw)" if hours is None \
        else f"{hours:.1f} h"


def _protection(row) -> str:
    gfci = ("SPGFCI-C" if row.get("gfci_class") == "C" else "GFCI") if row["gfci"] else ""
    parts = (gfci, "AFCI" if row["afci"] else "", _TIER_LABEL.get(str(row["backup_tier"]), ""),
             "SOURCE" if row["source"] else "")
    return " ".join(part for part in parts if part) or "—"


def panel_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """E-601: the panel schedule, the NEC 120.82 load summary and the backup system, all
    derived from Library.circuits (→ takeoff.electrical — nothing here is hand-summed)."""
    from typehaus.takeoff import backup_component_rows, panel_schedule

    tables = [
        ScheduleTable("PANEL SCHEDULE",
                      ("Circuit", "Description", "Breaker", "Volts", "NEMA", "Panel",
                       "Protection", "VA"),
                      [(row["circuit"], row["description"],
                        f"{row['breaker_amps']}A/{row['poles']}p", f"{row['volts']}V",
                        row["nema"] or "—", row["panel"], _protection(row),
                        f"{row['connected_va']:,.0f}") for row in panel_schedule(model)]),
        _service_load_table(model),
    ]
    backup = backup_component_rows(model)
    if backup:
        tables.append(ScheduleTable("BACKUP MICROGRID COMPONENTS", ("Component", "Qty", "Basis"),
                                    [(row["component"], f"{row['count']}", row["basis"])
                                     for row in backup]))
    return tables + _runtime_tables(model)


def _service_load_table(model: ResolvedModel) -> ScheduleTable:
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
         "appliance/laundry", f"{load['general_lighting_va']:,.0f} VA"),
        ("Fixed appliances", f"{load['fixed_appliance_va']:,.0f} VA"),
        (f"{NEC.OPTIONAL_GENERAL_LOADS} demand on the two above",
         f"first {FIRST_8KVA:,.0f} VA at 100%, rest at {REMAINDER_DEMAND_FACTOR:.0%}"),
        (f"Heating/cooling, largest selection: {load['hvac_selection']}",
         f"{load['hvac_va']:,.0f} VA"),
        ("EV charging (continuous)", f"{load['ev_va']:,.0f} VA"),
        ("DEMAND", f"{load['demand_va']:,.0f} VA = {load['demand_amps']:.0f} A"),
        ("Service rating", f"{load['service_amps']:.0f} A — demand "
                           + ("fits" if load["within_service"] else "EXCEEDS IT")),
    ]
    # One row per panel stating a main: the service total cannot say whether a feeder fits.
    rows.extend((f"{row.panel} feeder demand (estimate)", _feeder_words(row))
                for row in panel_feeders(model))
    return ScheduleTable("SERVICE LOAD — " + str(load["method"]).upper(), ("Line", "Value"), rows)


def _runtime_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """The runtime ESTIMATE (→ takeoff/backup_calc.py), or nothing where none is modelled."""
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
         f"({autonomy['depth_of_discharge']:.0%} DoD)"),
        ("Simultaneous backup load",
         f"{peak['simultaneous_va']:,.0f} VA vs "
         + (f"{peak['inverter_kw_continuous']:g} kW cont."
            if peak["inverter_kw_continuous"] is not None else "no rating")),
        ("Inverter idle / efficiency",
         (f"{idle:g} W" if idle is not None else "not declared") + " / "
         + (f"{efficiency:.0%}" if efficiency is not None else "not declared")),
        ("Autonomy, always-on (no sun)", _hours_label(autonomy["hours_always_on_only"])),
        ("Surplus tier, strong day (summer / Dec)",
         f"{summer['surplus_kwh']:g} / {winter['surplus_kwh']:g} kWh = "
         f"{_hours_label(summer['surplus_hours'])} / {_hours_label(winter['surplus_hours'])}"),
        (f"48h always-on, {summer['array_kw']:g} kW (summer / Dec)",
         f"{summer['net_kwh_always_on']:+g} / {winter['net_kwh_always_on']:+g} kWh"),
        (f"Dark day + {bridge['longest_night_h']:.1f} h night",
         f"needs {bridge['required_kwh']:g} kWh, has {bridge['usable_kwh']:g}"),
    ]
    return [ScheduleTable("BACKUP RUNTIME — ESTIMATE, NOT A GUARANTEE", ("Line", "Value"), rows,
                          notes=(f"Verdict: {runtime['verdict']}",))]


def _write_panel_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                          page: int = 0) -> None:
    write_tables(pdf, model, number, name, panel_tables(model), page)


def lighting_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """E-602: what each E-2xx mark is, its runs and supplies, the load, then the controls.

    The control schedule is the authoritative statement of the switch legs the plans can only
    draw as dashed lines (→ takeoff/lighting.py — nothing here is hand-summed).
    """
    from typehaus.takeoff import connected_lighting_va, light_run_takeoff, luminaire_schedule

    runs = light_run_takeoff(model)
    load = connected_lighting_va(model)
    run_rows = [(row["tag"], row["mark"], row["room"] or "—", f"{row['length_ft']:.1f}",
                 f"{row['watts']:.0f}", f"{row['volts']}V", row["psu"] or "—")
                for row in runs["runs"]]
    if run_rows:
        run_rows.append(("TOTAL", "", "", f"{runs['total_length_ft']:.1f}", "", "", ""))
    load_rows = [(row["circuit"], str(row["fixtures"]), f"{row['connected_va']:,.0f}")
                 for row in load["per_circuit"]]
    load_rows.append(("TOTAL CONNECTED", "", f"{load['total_connected_va']:,.0f}"))
    load_rows.append((f"NEC {NEC.OPTIONAL_GENERAL_LOADS} allowance at "
                      f"{load['allowance_va_per_ft2']:.0f} VA/sf over "
                      f"{load['conditioned_area_ft2']:,.0f} sf", "",
                      f"{load['allowance_va']:,.0f}"))
    return [
        ScheduleTable(
            "LUMINAIRE SCHEDULE",
            ("Mark", "Description", "Brand / Model", "Lamp", "Base", "W", "lm", "K", "V",
             "Mount", "Dim-capable", "Listing", "Qty", "Locations"),
            [(row["mark"], str(row["description"]),
              " ".join(str(part) for part in (row["brand"], row["model"]) if part) or "—",
              row["lamp"] or "—", _lamp_base(row),
              _number(row["watts"], "{:.0f}") or _number(row["watts_per_ft"], "{:.1f}/ft"),
              _number(row["lumens"], "{:,.0f}"), _kelvin(row), str(row["volts"]),
              str(row["mount"]), "yes" if row["dimming"] == "dimmable" else "no", row["rating"],
              str(row["count"]) if row["count"] else f"{row['length_ft'] or 0:.0f} LF",
              ", ".join(row["rooms"])) for row in luminaire_schedule(model)]),
        ScheduleTable("LED RUNS", ("Run", "Mark", "Room", "LF", "Watts", "Volts", "Supply"),
                      run_rows),
        ScheduleTable(
            "24V SUPPLIES",
            ("Supply", "Type", "Connected W", "Req. W (125%)", "Rated W", "Verdict"),
            [(row["psu"], row["type"] or "—", f"{row['connected_watts']:.0f}",
              f"{row['required_watts']:.0f}",
              "—" if row["rated_watts"] is None else f"{row['rated_watts']:.0f}",
              "OK" if row["adequate"] else ("?" if row["adequate"] is None else "UNDERSIZED"))
             for row in runs["supplies"]]),
        ScheduleTable("CONNECTED LIGHTING LOAD", ("Circuit", "Fixtures", "Connected VA"),
                      load_rows, notes=(str(load["basis"]),)),
        *control_tables(model),
    ]


def _write_luminaire_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                              page: int = 0) -> None:
    write_tables(pdf, model, number, name, lighting_tables(model), page)


def control_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """The lighting control schedule: the switch legs the plans draw as dashed lines."""
    from typehaus.takeoff import lighting_controls

    rows = tuple(
        (row["tag"], row["mark"] or "—", row["room"] or "—",
         row["circuit"] or (f"via {row['psu']}" if row["psu"] else "—"),
         ", ".join(row["switches"]) or ("switch on fixture" if row["integral_switch"]
                                        else "—"),
         ", ".join(sorted(set(row["controls"]))) or "—",
         "3-way+" if row["ways"] > 1 else "",
         "CROSS-CIRCUIT" if row["cross_circuit"] else "")
        for row in lighting_controls(model))
    return [ScheduleTable("LIGHTING CONTROL SCHEDULE",
                          ("Load", "Mark", "Room", "Circuit", "Switched by", "Control", "Ways",
                           "Note"), rows)]


_COLOR_MODE = {"tunable": "TW", "rgb": "RGB", "rgbw": "RGBW", "rgbcct": "RGBCCT"}


def _kelvin(row) -> str:
    """The CCT, or its span, and the colour mode (TW = tunable white) where not fixed."""
    span = row.get("cct_range_k")
    kelvin = f"{span[0]}-{span[1]}" if span else _number(row["cct_k"], "{:.0f}")
    return " ".join(p for p in (kelvin, _COLOR_MODE.get(row.get("color_mode"), "")) if p)


def _lamp_base(row) -> str:
    """The replaceable lamp's base, "integral" for a fixture whose source is not, else —."""
    if row.get("lamp_base"):
        return str(row["lamp_base"])
    return "integral" if row.get("replaceable_lamp") is False else "—"


def _ft_in(feet: object) -> str:
    """Decimal feet as ft-in to the nearest 1/2", or an em dash."""
    if not isinstance(feet, (int, float)):
        return "—"
    halves = round(feet * 24)
    sign, halves = ("-" if halves < 0 else ""), abs(halves)
    ft, rem = divmod(halves, 24)
    whole, half = divmod(rem, 2)
    return f"{sign}{ft}'-{whole}{' 1/2' if half else ''}\""


def _has_data_content(model: ResolvedModel) -> bool:
    return any(element.element_kind == "ElectricalDevice"
               and element.kind.value == "data_outlet"
               for storey in model.plan.storeys
               for element in model.plan.storey_elements(storey.tag))


def data_tables(model: ResolvedModel) -> list[ScheduleBlock]:
    """E-603: the low-voltage devices, the pipe that reaches them, and the PoE switch's load.

    Raceways are here and not in the power conduit schedule: comms and power are pulled by
    different trades and may not share a raceway (NEC 722.15(A)).
    """
    from typehaus.takeoff import data_device_schedule, data_raceway_takeoff, poe_budget

    budget = poe_budget(model)
    budget_rows = [
        ("Data devices", str(budget.get("devices", 0))),
        ("Powered over ethernet", str(budget.get("powered_devices", 0))),
        ("Connected PoE load", f"{budget.get('connected_watts', 0):,.0f} W"),
    ]
    unknown = int(budget.get("unknown_devices", 0) or 0)
    if unknown:
        budget_rows.append(("Unrated devices", f"{unknown} — PoE draw not stated"))
    return [
        ScheduleTable(
            "LOW-VOLTAGE DEVICE SCHEDULE",
            ("Tag", "Product", "Room", "Mount", "Elev AFF", "PoE", "Circuit"),
            [(row["tag"], row["type_name"] or row["type_ref"] or "—", row["room"] or "—",
              row["mount"], _ft_in(row["mount_elevation_ft"]),
              _number(row["poe_watts"], "{:.0f} W") or "—", row["circuit"] or "PoE")
             for row in data_device_schedule(model)]),
        ScheduleTable(
            "DATA AND SPARE RACEWAYS", ("Trade size", "Carries", "Runs", "LF", "Tags"),
            [(f"{row['trade_size_in']:g}\"", str(row["service"]).upper(), str(row["runs"]),
              f"{row['length_ft']:.1f}", ", ".join(row["tags"]))
             for row in data_raceway_takeoff(model)]),
        ScheduleTable(
            "PoE BUDGET", ("Item", "Value"), budget_rows,
            notes=tuple(note for note in (
                str(budget.get("basis", "")),
                "PoE devices carry no branch circuit — their load lands on the switch, not the "
                "panel schedule.",
                "Comms conductors share no raceway with power "
                f"({cite(NEC.LIMITED_ENERGY_SEPARATION)}); shared penetrations are permitted.")
                if note)),
    ]


def _write_data_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                         page: int = 0) -> None:
    write_tables(pdf, model, number, name, data_tables(model), page)


def _feeder_words(row) -> str:
    """``71 A of 90 A feeder breaker (100 A main in panel)``."""
    if row.feeder_amps is not None and row.feeder_amps < row.main_amps:
        return (f"{row.demand_amps:.0f} A of {row.feeder_amps:.0f} A feeder breaker "
                f"({row.main_amps:.0f} A main in panel)")
    return f"{row.demand_amps:.0f} A of {row.main_amps:.0f} A main"
