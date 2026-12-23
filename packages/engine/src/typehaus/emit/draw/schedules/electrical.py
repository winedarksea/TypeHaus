"""The E-6xx schedule pages: panel and service load, luminaires and controls, low-voltage.

These are the sheets the E-1xx/E-2xx plans are unreadable without — the plans carry marks,
and a mark only becomes a product here.
"""

from __future__ import annotations

from typehaus.emit.draw.open_items import OpenItem, item_ref, open_cell, open_items_table
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.panels import panel_tables
from typehaus.emit.draw.schedules.tables import _number
from typehaus.emit.draw.trade_sheet.marks import (
    DASH,
    circuit_marks,
    conduit_marks,
    data_marks,
    led_gear_marks,
    luminaire_marks,
    mark_key,
    names_by_tag,
    plain,
    room_words,
    switch_marks,
)
from typehaus.model.nec import NEC, cite
from typehaus.resolve.model import ResolvedModel

#: The open items of LED drivers, luminaires and network devices with a fact missing.
DRIVER, LUMINAIRE, POE = "led.driver_rating", "luminaire.product", "data.poe_draw"


def _write_panel_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                          page: int = 0) -> None:
    write_tables(pdf, model, number, name, panel_tables(model), page)


def lighting_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """E-602: what each E-2xx mark is, its runs and drivers, the load, then the controls.
    Nothing here is hand-summed (→ takeoff/lighting.py)."""
    from typehaus.takeoff import connected_lighting_va, light_run_takeoff, luminaire_schedule

    runs, load = light_run_takeoff(model), connected_lighting_va(model)
    gear, circuits = led_gear_marks(model), circuit_marks(model)
    names, lights = names_by_tag(model), luminaire_marks(model)
    run_rows = [(lights.get(row["type"], DASH),
                 room_words(model, row["room"]) if row["room"] else "Exterior",
                 f"{row['length_ft']:.1f}", f"{row['watts']:.0f}",
                 gear.get(row["psu"] or "", DASH)) for row in runs["runs"]]
    if run_rows:
        run_rows.append(("TOTAL", "", f"{runs['total_length_ft']:.1f}", "", ""))
    load_rows = [(circuits.get(row["circuit"], str(row["circuit"])), str(row["fixtures"]),
                  f"{row['connected_va']:,.0f}") for row in load["per_circuit"]]
    load_rows.append(("TOTAL CONNECTED", "", f"{load['total_connected_va']:,.0f}"))
    load_rows.append((f"Allowance, NEC {NEC.OPTIONAL_GENERAL_LOADS}: "
                      f"{load['allowance_va_per_ft2']:.0f} VA/sf over "
                      f"{load['conditioned_area_ft2']:,.0f} sf", "",
                      f"{load['allowance_va']:,.0f}"))
    types = {t.tag: t for t in model.plan.library.electrical_device_types}
    gaps = open_items_table(model, _lighting_open_items(model, runs["supplies"]))
    return [
        ScheduleTable(
            "LUMINAIRE SCHEDULE",
            ("Mark", "Description", "Brand / Model", "Lamp", "Base", "W", "Lumens", "K", "V",
             "Mount", "Dims", "Listing", "Qty", "Rooms"),
            [(lights.get(row["type"], DASH), plain(str(row["description"]), names),
              " ".join(str(part) for part in (row["brand"], row["model"]) if part)
              or open_cell(LUMINAIRE, DASH),
              row["lamp"] or DASH, _lamp_base(row),
              _number(row["watts"], "{:.0f}") or _number(row["watts_per_ft"], "{:.1f}/ft")
              or DASH,
              _number(row["lumens"], "{:,.0f}") or DASH, _kelvin(row) or DASH,
              str(row["volts"]), str(row["mount"]),
              "yes" if row["dimming"] == "dimmable" else "no", row["rating"],
              str(row["count"]) if row["count"] else f"{row['length_ft'] or 0:.0f} LF",
              ", ".join(dict.fromkeys(_room(model, tag) for tag in row["rooms"])))
             for row in luminaire_schedule(model)],
            notes=(f"{DASH}: not published by the maker, or does not apply. K: color "
                   "temperature; TW is tunable white.",)),
        *control_tables(model),
        *other_controls(model),
        ScheduleTable("LED TAPE RUNS", ("Mark", "Room", "LF", "Watts", "Driver"), run_rows),
        ScheduleTable(
            "LED DRIVERS",
            ("Driver", "Product", "Load W", "Load x 1.25", "Rated W", "Result"),
            [(gear.get(row["psu"], DASH),
              plain(getattr(types.get(row["type"] or ""), "name", None) or DASH, names),
              f"{row['connected_watts']:.0f}", f"{row['required_watts']:.0f}",
              DASH if row["rated_watts"] is None else f"{row['rated_watts']:.0f}",
              "OK" if row["adequate"] else (open_cell(DRIVER) if row["adequate"] is None
                                            else "UNDERSIZED"))
             for row in runs["supplies"]]),
        ScheduleTable("CONNECTED LIGHTING LOAD", ("Circuit", "Fixtures", "Connected VA"),
                      load_rows),
        *([gaps] if gaps is not None else []),
    ]


def _lighting_open_items(model: ResolvedModel, supplies) -> list[OpenItem]:
    from typehaus.takeoff import luminaire_schedule

    gear, lights = led_gear_marks(model), luminaire_marks(model)
    bare = sorted({lights.get(row["type"], DASH) for row in luminaire_schedule(model)
                   if not (row["brand"] or row["model"])}, key=mark_key)
    unrated = sorted({gear.get(row["psu"], DASH) for row in supplies if row["adequate"] is None},
                     key=mark_key)
    return [OpenItem(f"{', '.join(marks)}: {gap}", who, key=key) for marks, gap, who, key in (
        (bare, "no light fixture product is chosen.", "Owner, before ordering", LUMINAIRE),
        (unrated, "the LED driver's rated output is not stated.", "Lighting supplier, before "
         "ordering", DRIVER)) if marks]


def _room(model: ResolvedModel, tag: str) -> str:
    return room_words(model, tag) if tag in {r.tag for r in model.rooms} else "Exterior"


def _write_luminaire_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                              page: int = 0) -> None:
    write_tables(pdf, model, number, name, lighting_tables(model), page, level=False)


def control_tables(model: ResolvedModel, shown: frozenset[str] | None = None,
                   title: str = "LIGHTING CONTROL SCHEDULE") -> list[ScheduleTable]:
    """One row per switch, or set of switches, and all it controls. ``shown`` keeps the loads
    named: one plan's."""
    from typehaus.takeoff import lighting_controls

    switches, circuits = switch_marks(model), circuit_marks(model)
    lights = luminaire_marks(model)
    groups: dict[tuple, dict[str, int]] = {}
    for row in lighting_controls(model):
        if shown is not None and row["tag"] not in shown:
            continue
        on = tuple(sorted((switches.get(tag, DASH) for tag in row["switches"]), key=mark_key))
        by = ", ".join(on) or ("switch on fixture" if row["integral_switch"] else DASH)
        place = _room(model, row["room"] or "")
        psu = getattr(model.plan.by_tag(row["psu"] or ""), "circuit", None)
        key = (by, len(on), ", ".join(sorted(set(row["controls"]))) or DASH,
               circuits.get(row["circuit"] or psu or "", DASH), place,
               "two circuits" if row["cross_circuit"] else "")
        loads = groups.setdefault(key, {})
        load = model.plan.by_tag(row["tag"])
        mark = lights.get(getattr(load, "type_ref", None) or "", DASH)
        loads[mark] = loads.get(mark, 0) + 1
    rows = [(by, place, ", ".join(f"{n} {mark}" for mark, n in sorted(loads.items())), circuit,
             control + (f", {ways + 1}-way" if ways > 1 else ""), note)
            for (by, ways, control, circuit, place, note), loads in sorted(
                groups.items(), key=lambda g: (not g[0][1], *mark_key(g[0][0]), g[0][4]))]
    noted = any(row[-1] for row in rows)
    columns = ("Switch", "Lights in", "Lights", "Circuit", "Control", "Note")
    return [ScheduleTable(title, columns if noted else columns[:-1],
                          rows if noted else [row[:-1] for row in rows],
                          notes=("Lights: count and luminaire mark.",))]


def other_controls(model: ResolvedModel, shown: frozenset[str] | None = None,
                   ) -> list[ScheduleTable]:
    """Switches and thermostats that work no light."""
    from typehaus.takeoff import lighting_controls

    lit = {tag for row in lighting_controls(model) for tag in row["switches"]}
    marks, circuits = switch_marks(model), circuit_marks(model)
    names = names_by_tag(model)
    types = {t.tag: t for t in model.plan.library.electrical_device_types}
    rows = []
    for tag, mark in marks.items():
        if tag in lit or (shown is not None and tag not in shown):
            continue
        device = model.plan.by_tag(tag)
        rows.append((mark, plain(getattr(types.get(device.type_ref or ""), "name", "")
                                 or "Switch", names),
                     circuits.get(device.circuit or "", DASH)))
    return [ScheduleTable("OTHER WALL CONTROLS", ("Mark", "Item", "Circuit"),
                          sorted(rows, key=lambda r: mark_key(r[0])))] if rows else []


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

    circuits, conduits = circuit_marks(model), conduit_marks(model)
    data = data_marks(model)
    names = names_by_tag(model)
    budget = poe_budget(model)
    budget_rows = [
        ("Data devices", str(budget.get("devices", 0))),
        ("Powered over ethernet", str(budget.get("powered_devices", 0))),
        ("Connected PoE load", f"{budget.get('connected_watts', 0):,.0f} W"),
    ]
    unknown = int(budget.get("unknown_devices", 0) or 0)
    if unknown:
        budget_rows.append((f"Of these, draw not counted, {item_ref(POE)}", str(unknown)))
    gaps = open_items_table(model, [OpenItem(
        f"Network power: {unknown} device{'s' if unknown > 1 else ''} with no stated draw. The "
        "connected load leaves them out.", "Low-voltage installer, before ordering",
        key=POE)] if unknown else [])
    return [
        ScheduleTable(
            "LOW-VOLTAGE DEVICE SCHEDULE",
            ("Mark", "Device", "Room", "Mount", "Height above floor", "PoE", "Power"),
            [(data[row["tag"]], plain(row["type_name"], names) or "Data outlet",
              _room(model, row["room"]), row["mount"], _ft_in(row["mount_elevation_ft"]),
              _number(row["poe_watts"], "{:.0f} W") or DASH,
              circuits.get(row["circuit"], DASH) if row["circuit"]
              else ("PoE" if row["poe_watts"] else DASH))
             for row in sorted(data_device_schedule(model),
                               key=lambda row: mark_key(data[row["tag"]]))]),
        ScheduleTable(
            "DATA AND SPARE RACEWAYS", ("Trade size", "Carries", "Runs", "LF", "Conduits"),
            [(f"{row['trade_size_in']:g}\"", str(row["service"]).capitalize(),
              str(row["runs"]), f"{row['length_ft']:.1f}",
              ", ".join(sorted((conduits[tag] for tag in row["tags"]), key=mark_key)))
             for row in data_raceway_takeoff(model)]),
        ScheduleTable(
            "POWER OVER ETHERNET", ("Item", "Value"), budget_rows,
            notes=("PoE devices carry no branch circuit: their load is on the network switch.",
                   "Low-voltage cable shares no raceway with power "
                   f"({cite(NEC.LIMITED_ENERGY_SEPARATION)}); shared penetrations are "
                   "permitted.")),
        *([gaps] if gaps is not None else []),
    ]


def _write_data_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                         page: int = 0) -> None:
    write_tables(pdf, model, number, name, data_tables(model), page)
