"""P-601 — the fixture rough-in (stub height) schedule and the pipe insulation schedule.

The rough-in crew had no height anywhere on P-101..P-104 (M2-105). Every number here is
read off the model: a port's station is the fixture type's declared ``ServicePort``, placed
by ``mep_sleeves.placed_port_point``, and measured from the owning room's FINISHED floor
(``room_floor.room_finished_floor_elevation``), which is what "AFF" means. A fixture outside
any room is measured from its storey datum and says so. An appliance discharging into an
open receptor schedules the receptor rim.
"""

from __future__ import annotations

from typehaus.emit.draw.open_items import open_items_table
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.rough_in import NONE, gaps, rough_in_items, stub_height
from typehaus.emit.draw.trade_sheet.marks import (
    PIPE_WORDS,
    fixture_word,
    names_by_tag,
    pipe_size,
    room_words,
)
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_DASH = "—"
_SERVICE_TEXT = {"drain": "DRAIN", "water_cold": "CW", "water_hot": "HW"}


def has_plumbing_schedule(model: ResolvedModel) -> bool:
    return bool(rough_in_rows(model)) or any(gaps(model))


def rough_in_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """(fixture, room, type, port, service, height, measured from, stub run) per port."""
    from typehaus.resolve.mep_sleeves import placed_port_point
    from typehaus.resolve.room_floor import room_finished_floor_elevation
    from typehaus.resolve.room_lookup import room_owning

    plan = model.plan
    library = plan.library
    types = {entry.tag: entry for entry in (*library.fixture_types, *library.appliance_types)}
    placed = {obj.tag: obj for obj in model.canvas_objects}
    receptors = {run.tag: run for run in model.pipe_runs if run.system == "drain" and run.z_m}
    datum = {storey.tag: storey.elevation.meters for storey in plan.storeys}
    order = {storey.tag: index for index, storey in enumerate(
        sorted(plan.storeys, key=lambda storey: storey.elevation.meters))}
    rows: list[tuple[int, tuple[str, ...]]] = []
    for element in (*plan.elements_of_kind("Fixture"), *plan.elements_of_kind("Appliance")):
        fixture_type = types.get(element.type_ref)
        obj = placed.get(element.tag)
        if fixture_type is None or obj is None:
            continue
        room = room_owning(model, obj.storey, obj.position)
        floor = (room_finished_floor_elevation(model, room) if room is not None
                 else datum.get(obj.storey, 0.0))
        drain_receptor_ref = getattr(element, "drain_receptor_ref", None)
        receptor_port = next((port for port in fixture_type.ports
                              if port.service.value == "drain"), None)
        for port in fixture_type.ports:
            service = _SERVICE_TEXT.get(port.service.value)
            point = placed_port_point(model, element.tag, port) if service else None
            if point is None:
                continue
            z = datum.get(obj.storey, 0.0) + point[2]
            port_name = port.tag
            receptor_tag = drain_receptor_ref if port is receptor_port else None
            if receptor_tag is None:
                run = _stub_run(model, element.tag, port.service.value, (*point[:2], z))
            else:
                receptor = receptors.get(receptor_tag)
                z = receptor.z_m[0] if receptor is not None else None
                run = receptor_tag
                port_name = "receptor rim"
            height = feet_inches_8th((z - floor) / M_PER_IN) if z is not None else _DASH
            rows.append((order.get(obj.storey, 0), (
                element.tag, room.tag if room is not None else _DASH, fixture_type.tag,
                port_name, service, height,
                "fin. floor" if room is not None else f"{obj.storey} datum", run)))
    return tuple(row for _order, row in sorted(rows, key=lambda item: (item[0], item[1])))


def _stub_run(model: ResolvedModel, fixture: str, system: str,
              port: tuple[float, float, float]) -> str:
    """The serving run whose end is nearest the port: the stub, not the trunk behind it."""
    from math import dist

    ends = [(dist((*run.path[i], run.z_m[i]), port), run.tag) for run in model.pipe_runs
            if fixture in run.serves and run.system == system
            and run.z_m and len(run.z_m) == len(run.path) for i in (0, -1)]
    return min(ends)[1] if ends else _DASH


def rough_in_table(model: ResolvedModel) -> ScheduleTable:
    """One line per fixture: the height of each stub."""
    names, library = names_by_tag(model), model.plan.library
    kinds = {t.tag: fixture_word(t) for t in (*library.fixture_types, *library.appliance_types)}
    kind_of: dict[str, str] = {}
    lines: dict[tuple[str, str, str], dict[str, str]] = {}
    order: list[tuple[str, str, str]] = []
    for tag, room, type_ref, port, service, height, datum, _run in rough_in_rows(model):
        name = names.get(tag, "Fixture")
        kind_of[tag] = kinds.get(type_ref, name)
        if port == "receptor rim":
            name = f"{name}, standpipe rim"
        line = (tag, room_words(model, room) if room != _DASH else "Exterior", name)
        if service in lines.get(line, {}):      # a second drain: a dishwasher inlet
            line = (tag, line[1], f"{name}, {port.replace('dw', 'dishwasher').replace('-', ' ')}")
        if line not in lines:
            lines[line] = {}
            order.append(line)
        lines[line][service] = height
        if datum != "fin. floor":
            lines[line]["from"] = "floor framing"
    _fill_gaps(model, names, kind_of, lines, order)
    rows = [(line[1], kind_of[line[0]], line[2],
             *(lines[line].get(s, NONE) for s in ("DRAIN", "CW", "HW")),
             lines[line].get("from", "finished floor")) for line in order]
    return ScheduleTable("FIXTURE ROUGH-IN HEIGHTS",
                         ("Room", "Fixture", "Product", "Drain", "Cold", "Hot",
                          "Measured from"), rows,
                         notes=("Heights are to the center of the connection; a minus sign is "
                                "below the floor. Confirm each against the maker's rough-in "
                                "sheet.",
                                "A shower or tub is given at its valve. None: the fixture has "
                                "no such connection."))


def _fill_gaps(model: ResolvedModel, names, kind_of, lines, order) -> None:
    """The services a product's type gives no connection for, on the fixture's first line."""
    from typehaus.resolve.room_floor import room_finished_floor_elevation
    from typehaus.resolve.room_lookup import room_owning

    placed = {obj.tag: obj for obj in model.canvas_objects}
    datum = {storey.tag: storey.elevation.meters for storey in model.plan.storeys}
    for element, kind, service, z in gaps(model):
        obj = placed.get(element.tag)
        if obj is None:
            continue
        room = room_owning(model, obj.storey, obj.position)
        line = next((entry for entry in order if entry[0] == element.tag), None)
        if line is None:
            line = (element.tag, room_words(model, room.tag) if room else "Exterior",
                    names.get(element.tag, "Fixture"))
            kind_of[element.tag] = fixture_word(kind)
            lines[line] = {} if room else {"from": "floor framing"}
            order.append(line)
        floor = (room_finished_floor_elevation(model, room) if room is not None
                 else datum.get(obj.storey, 0.0))
        lines[line][_SERVICE_TEXT[service.value]] = stub_height(z, floor)


_MATERIAL = {"copper_acr": "ACR copper", "copper": "Copper", "pex": "PEX", "pvc": "PVC",
             "cpvc": "CPVC", "abs": "ABS", "hdpe": "HDPE", "cast_iron": "Cast iron"}


def material_words(material: str | None) -> str:
    text = (material or "").lower()
    return _MATERIAL.get(text, text.replace("_", " ").capitalize()) or _DASH


def insulation_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """(system, size, material, insulation, heat trace, LF), alike runs together."""
    totals: dict[tuple[str, ...], float] = {}
    for run in model.pipe_runs:
        if not (run.insulation or run.freeze_protection):
            continue
        key = (PIPE_WORDS.get(run.system, run.system.replace("_", " ")).capitalize(),
               pipe_size(run.diameter_m), material_words(run.material),
               run.insulation or _DASH, run.freeze_protection or _DASH)
        totals[key] = totals.get(key, 0.0) + run.length_m
    return tuple((*key, f"{length / M_PER_IN / 12:.1f}") for key, length in sorted(totals.items()))


def plumbing_tables(model: ResolvedModel) -> list[ScheduleTable]:
    tables = [rough_in_table(model)]
    lagged = insulation_rows(model)
    if lagged:
        tables.append(ScheduleTable("PIPE INSULATION", ("Pipe", "Size", "Material",
                                                        "Insulation", "Heat trace", "LF"),
                                    lagged))
    gap = open_items_table(model, rough_in_items(model))
    return [*tables, *([gap] if gap is not None else [])]


def write_plumbing_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                            page: int = 0) -> None:
    write_tables(pdf, model, number, name, plumbing_tables(model), page)
