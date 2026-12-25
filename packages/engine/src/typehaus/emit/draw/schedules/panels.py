"""E-601: one breaker schedule per panel, the service load and the backup system. E-606:
how long the backup runs.
Views of ``Library.circuits`` and ``takeoff.electrical``. A load the house does not state is an
open item and stands beside every total it is missing from, never as 0 VA."""

from __future__ import annotations

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import (
    OpenItem,
    cited,
    item_ref,
    open_cell,
    open_items_table,
)
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.component_words import join_words
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.trade_sheet.marks import (
    DASH,
    circuit_example,
    circuit_marks,
    names_by_tag,
    panel_letters,
    plain,
    room_words,
)
from typehaus.emit.draw.view_index import view_index
from typehaus.model.nec import NEC
from typehaus.preferences import Preferences
from typehaus.resolve.model import ResolvedModel

BACKUP, WIRE = "electrical.backup_inverter", "electrical.wire_sizes"
LOADS, MACHINES = "electrical.loads", "electrical.heat_pump_circuit"
MAIN = "electrical.main_breaker"
_RECEPTACLES = frozenset({"receptacle", "gfci", "receptacle_240"})
_OUTLETS = _RECEPTACLES - {"receptacle_240"}
GENERAL, NOT_STATED = "General", "Not stated"
_GENERAL_BUCKETS = frozenset({"general", "small_appliance", "laundry"})
_HEATING = frozenset({"heat_pump", "resistance_heat"})
_TIER = {"always_on": "ON BACKUP", "surplus": "ON BACKUP, SHEDS FIRST"}


def panel_tables(model: ResolvedModel) -> list[ScheduleTable]:
    from typehaus.takeoff import backup_component_rows

    names = names_by_tag(model)
    tables = [_panel(model, tag, letter, names)
              for tag, letter in panel_letters(model).items()]
    tables = [table for table in tables if table.rows]
    if tables:
        last = tables[-1]
        cells = {row[-1] for table in tables for row in table.rows}
        sized = any(c.conductor_awg for c in model.plan.library.circuits)
        example = circuit_example(circuit_marks(model).values())
        if view_index(model).series("electrical", "lighting"):
            example += " The plans carry the same marks."
        notes = [note.format(example) for note in _NOTES
                 if sized or not note.startswith("Wire sizes")]
        tables[-1] = ScheduleTable(last.title, last.columns, last.rows, (
            *last.notes, *notes[:-1], *([_GENERAL_NOTE] if GENERAL in cells else []), notes[-1]))
    tables.append(_service_load(model, names))
    backup = backup_component_rows(model)
    if backup:
        tables.append(ScheduleTable(
            "BACKUP POWER COMPONENTS", ("Component", "Qty", "Basis"),
            [(plain(str(row["component"]), names), f"{row['count']}",
              plain(str(row["basis"]), names)) for row in backup]))
    gaps = open_items_table(model, _open_items(model, names))
    return [*tables, gaps] if gaps is not None else tables


def _open_items(model: ResolvedModel, names) -> list[OpenItem]:
    """What the tables above leave open: a row to a question, not to a circuit."""
    from typehaus.takeoff import panel_schedule

    shown = {row["panel"] for row in panel_schedule(model)}
    circuits, machines = _unstated(model)
    boards = {letter: _panel_product(model, tag) for tag, letter in panel_letters(model).items()
              if tag in shown}
    absent = [letter for letter, (element, _product) in boards.items() if element is None]
    mains = [letter for letter, found in boards.items()
             if letter not in absent and _main_words(model, *found) is None]
    bare = [c for c in model.plan.library.circuits if not c.conductor_awg]
    items = []
    if absent:
        items.append(OpenItem(
            f"Panel{'s' if len(absent) > 1 else ''} {join_words(absent)}: circuits are "
            "scheduled, but no panel is shown on the plans. Give its place, main breaker and "
            "feeder size.", "Electrician", key=MAIN))
    if circuits:
        said = plain("; ".join([*(c for c, heats in circuits if not heats),
                                *(c for c, heats in circuits if heats)]), names)
        items.append(OpenItem(f"Load not stated: {said}. The service demand leaves "
                              f"{'them' if len(circuits) > 1 else 'it'} out.", "Electrician",
                              key=LOADS))
    if machines:
        one = len(machines) == 1
        items.append(OpenItem(
            f"{join_words(machines)} {'is' if one else 'are'} on no circuit in the panel "
            f"schedule, so the service demand leaves {'it' if one else 'them'} out. Give the "
            f"circuit and load{'' if one else ' of each'}.", "Electrician", key=MACHINES))
    if mains:
        items.append(OpenItem(
            f"Panel{'s' if len(mains) > 1 else ''} {join_words(mains)}: the main breaker and the "
            "feeder size are not stated.", "Electrician", key=MAIN))
    if bare:
        items.append(OpenItem(
            f"Wire size not stated on {len(bare)} branch circuit{'s' if len(bare) > 1 else ''}.",
            "Electrician, before rough-in", key=WIRE))
    return items


_NOTES = (
    "{}",
    "Wire sizes are proposed; the licensed electrician confirms them before rough-in.",
    "GFCI, AFCI: at the breaker unless noted. GFCI-C is a listed Class C device for equipment.",
    f"{DASH}: under VA, not a load; under Protection, none beyond overcurrent is specified.",
)
_GENERAL_NOTE = (f"{GENERAL}: general outlets, counted by floor area or by circuit in the "
                 "service load.")


def _panel(model: ResolvedModel, tag: str, letter: str, names) -> ScheduleTable:
    from typehaus.takeoff import panel_schedule

    marks = circuit_marks(model)
    circuits = {c.tag: c for c in model.plan.library.circuits}
    rows = [row for row in panel_schedule(model) if row["panel"] == tag]
    rows.sort(key=lambda row: (circuits[row["circuit"]].slot is None,
                               circuits[row["circuit"]].slot or 0, str(row["circuit"])))
    loads = {row["circuit"]: load_words(model, circuits[row["circuit"]], row["connected_va"])
             for row in rows}
    fed = sorted({words for words in loads.values() if words.startswith("Panel ")})
    without = f"; {' and '.join(fed)} not included" if fed else ""
    total = [("TOTAL", f"Loads stated above{without}", "", "", "", "", "",
              f"{sum(float(row['connected_va']) for row in rows):,.0f}")] if rows else []
    missing = [f"{marks[tag]} {circuits[tag].description}"
               for tag, words in loads.items() if words == NOT_STATED]
    return ScheduleTable(
        f"PANEL {letter}{_panel_words(model, tag)}",
        ("Circuit", "Serves", "Breaker", "Volts", "Wire", "Outlet", "Protection", "VA"),
        [(marks[row["circuit"]], plain(str(row["description"]), names),
          f"{row['breaker_amps']} A, {row['poles']}-pole", f"{row['volts']}",
          open_cell(WIRE, DASH) if not circuits[row["circuit"]].conductor_awg
          else wire_words(circuits[row["circuit"]]), str(row["nema"] or DASH),
          protection(model, row),
          open_cell(LOADS, NOT_STATED) if loads[row["circuit"]] == NOT_STATED
          else loads[row["circuit"]]) for row in rows] + total,
        notes=(plain(f"Load not stated, not in the total: {'; '.join(missing)}{cited(LOADS)}.",
                     names),)
        if missing else ())


def load_words(model: ResolvedModel, circuit, connected_va) -> str:
    """The VA cell: the load; else why there is none, or that the house does not state it."""
    from typehaus.takeoff.service_load import _bucket, _circuit_consumers

    if connected_va:
        return f"{connected_va:,.0f}"
    served = memo(model, "circuit consumers", lambda: _circuit_consumers(model)).get(
        circuit.tag, [])
    fed = [panel_letters(model)[e.tag] for e in served if e.tag in panel_letters(model)]
    if fed:
        return f"Panel {fed[0]}"
    if circuit.source or circuit.spd or circuit.load_va is not None:
        return DASH
    if _bucket(model, circuit, served) in _GENERAL_BUCKETS:
        return GENERAL
    kinds = [getattr(getattr(e, "kind", None), "value", "") for e in served]
    outlets = kinds and all(kind in _OUTLETS for kind in kinds) and (
        len(kinds) > 1 or "receptacle" in circuit.description.lower())
    alarms = served and all(e.element_kind == "Alarm" for e in served)
    return GENERAL if outlets or alarms else NOT_STATED


def _panel_words(model: ResolvedModel, tag: str) -> str:
    """``: 200 A MAIN BREAKER, 225 A BUS, 60 SPACES, WORKSHOP``."""
    from typehaus.resolve.placeables import placed_xy
    from typehaus.resolve.room_lookup import room_owning

    element, product = _panel_product(model, tag)
    if element is None:
        return ""
    room = element.room
    if room is None:
        storey = next((s.tag for s in model.plan.storeys
                       if any(e.tag == tag for e in model.plan.storey_elements(s.tag))), "")
        found = room_owning(model, storey, placed_xy(model, element)) if storey else None
        room = found.tag if found is not None else None
    main = _main_words(model, element, product)
    parts = [main or "",
             f"{product.bus_amps} A bus" if product is not None and product.bus_amps else "",
             f"{product.spaces} spaces" if product is not None and product.spaces else "",
             room_words(model, room) if room else "",
             f"main breaker not stated{cited(MAIN)}" if main is None else ""]
    text = ", ".join(p for p in parts if p).upper()
    return f": {text}" if text else ""


def _panel_product(model: ResolvedModel, tag: str) -> tuple:
    element = model.plan.by_tag(tag)
    return element, next((t for t in model.plan.library.electrical_device_types
                          if element is not None and t.tag == element.type_ref), None)


def _main_words(model: ResolvedModel, element, product) -> str | None:
    """The breaker over the whole panel: its own main, else the one its feeder leaves from;
    ``None`` where neither is stated."""
    main = getattr(product, "service_amps", None)
    if main:
        return f"{main:g} A main breaker"
    feeder = next((c for c in model.plan.library.circuits if c.tag == element.circuit), None)
    if feeder is None:
        return None
    return f"no main, fed by {feeder.breaker_amps:g} A breaker {circuit_marks(model)[feeder.tag]}"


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
    from typehaus.takeoff import panel_feeders, panel_schedule, service_load_summary
    from typehaus.takeoff.service_load import (
        FIRST_8KVA,
        GENERAL_LIGHTING_VA_PER_FT2,
        REMAINDER_DEMAND_FACTOR,
        general_demand_va,
    )

    load = service_load_summary(model)
    circuits_open, machines = _unstated(model)
    unstated = [words for words, heats in circuits_open if not heats]
    heating = [words for words, heats in circuits_open if heats]
    hvac_keys = (*([LOADS] if heating else []), *([MACHINES] if machines else []))
    heating += [f"{words}, on no circuit here" for words in machines]
    general = float(load["general_lighting_va"])
    fixed = float(load["fixed_appliance_va"])
    credit = float(load["load_management_credit_va"])
    short = bool(heating or unstated)
    circuits = {c.tag: c for c in model.plan.library.circuits}
    lacking = {row["panel"] for row in panel_schedule(model) if load_words(
        model, circuits[row["circuit"]], row["connected_va"]) == NOT_STATED}
    rows = [
        ("Conditioned floor area", f"{load['floor_area_ft2']:,.0f} sf"),
        (f"General lighting ({GENERAL_LIGHTING_VA_PER_FT2:g} VA/sf) + small "
         "appliance and laundry", f"{general:,.0f} VA"),
        ("Fixed appliances", _known(fixed, unstated, LOADS)),
        (f"Demand on the two above: first {FIRST_8KVA:,.0f} VA at 100%, rest at "
         f"{REMAINDER_DEMAND_FACTOR:.0%}, NEC {NEC.OPTIONAL_GENERAL_LOADS}",
         f"{general_demand_va(general + fixed):,.0f} VA"),
        ("Heating and cooling, largest selection"
         + (f", NEC {load['hvac_selection']}" if load["hvac_va"] else ""),
         _known(float(load["hvac_va"]), heating, *hvac_keys)),
        ("EV charging (continuous)", _known(float(load["ev_va"]), [])),
        *([("Less loads held off by controls", f"-{credit:,.0f} VA")] if credit else []),
        ("SERVICE DEMAND", f"{load['demand_va']:,.0f} VA = {load['demand_amps']:.0f} A"
                           + (", stated loads only" if short else "")),
        ("Service rating", f"{load['service_amps']:.0f} A: "
                           + ("the loads stated " if short else "demand ")
                           + (("fit" if short else "fits") if load["within_service"]
                              else ("EXCEED IT" if short else "EXCEEDS IT"))),
    ]
    # One row per panel stating a main: the service total cannot say whether a feeder fits.
    rows.extend((f"{names.get(row.panel, row.panel)} demand, its own circuits (estimate)",
                 _feeder_words(row) + (", stated loads only" if row.panel in lacking else ""))
                for row in panel_feeders(model))
    missing = [*unstated, *heating]
    return ScheduleTable(
        "SERVICE LOAD: " + str(load["method"]).upper(), ("Line", "Value"), rows,
        notes=(plain(f"Not stated, so not in the demand: {'; '.join(missing)}"
                     f"{cited(*([LOADS] if unstated else []), *hvac_keys)}.", names),)
        if missing else ())


def _known(va: float, missing: list[str], *keys: str) -> str:
    """A line's total, saying what it lacks and the open item; "None" only where nothing is
    missing."""
    if not missing:
        return f"{va:,.0f} VA" if va else "None on a circuit"
    return (f"{va:,.0f} VA + {len(missing)} not stated" if va else NOT_STATED) + cited(*keys)


def _unstated(model: ResolvedModel) -> tuple[list[tuple[str, bool]], list[str]]:
    """The circuits whose load no one states, each with whether it heats or cools, and the heat
    pumps on no circuit."""
    from typehaus.emit.draw.trade_sheet.marks import equipment_marks, equipment_name
    from typehaus.takeoff import panel_schedule
    from typehaus.takeoff.service_load import (
        _bucket,
        _circuit_consumers,
        _is_heat_pump,
    )

    served, marks = _circuit_consumers(model), circuit_marks(model)
    circuits = {c.tag: c for c in model.plan.library.circuits}
    found: list[tuple[str, bool]] = []
    order = list(panel_letters(model))
    for row in sorted(panel_schedule(model), key=lambda row: (
            order.index(row["panel"]) if row["panel"] in order else len(order),
            circuits[row["circuit"]].slot or 999)):
        circuit = circuits[row["circuit"]]
        if load_words(model, circuit, row["connected_va"]) == NOT_STATED:
            heats = _bucket(model, circuit, served.get(circuit.tag, [])) in _HEATING
            found.append((f"{marks[circuit.tag]} {circuit.description}", heats))
    if any(_is_heat_pump(c, served.get(c.tag, [])) for c in circuits.values()):
        return found, []
    machine = equipment_marks(model)
    return found, [f"{machine[e.tag]} {equipment_name(model, e)}"
                   for e in model.plan.elements_of_kind("Equipment")
                   if e.kind.value == "heat_pump" and e.tag in machine]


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


def runtime_tables(model: ResolvedModel, preferences: Preferences | None = None,
                   ) -> list[ScheduleTable]:
    """E-606: the runtime ESTIMATE (→ takeoff/backup_calc.py), or nothing where none is modelled."""
    from typehaus.takeoff import backup_runtime_summary

    runtime = backup_runtime_summary(model, preferences)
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
                           page: int = 0, preferences: Preferences | None = None) -> None:
    write_tables(pdf, model, number, name, runtime_tables(model, preferences), page)


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:].rstrip(".") + "."
