"""The E-1xx plan: receptacles, panels, boxes, raceways and grounding, each by its circuit."""

from __future__ import annotations

import math

from shapely.geometry import LineString

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.electricalplan import build_electrical_plan
from typehaus.emit.draw.floor_sheet.canvas import NOTE, Canvas
from typehaus.emit.draw.lightingplan import has_lighting_content
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import glyphs, marks
from typehaus.emit.draw.trade_sheet.hvac import equipment_on, machine_outline, machine_spots
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn, Plan, Trade, swatch
from typehaus.emit.draw.view_index import view_index
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.placeables import placed_xy

POWER, DATA, LIGHTS, GROUND = "E-POWR-DEVC", "E-COMM-DEVC", "E-LITE", "E-GRND"
_OUTLETS = ("receptacle", "gfci", "receptacle_240")
_LIGHTING = frozenset({"light", "switch", "led_driver", "led_controller"})
_BOX = {"junction_box": "J", "disconnect": "D", "meter": "M", "spd": "S", "panel": "C"}
_ALARM = {"smoke": "S", "co": "C", "combo": "SC", "heat": "H", "leak": "W",
          "freeze": "F", "temperature": "T"}
_R = 0.055      #: an outlet's radius on paper
_CARRIES = {"power_dc": "Solar DC", "power_120": "Power", "power_240": "Power",
            "power_24": "24 V control", "data": "Data"}


def outlet(c: Canvas, at, kind: str) -> None:
    """A circle on two bars; solid is GFCI, square is 240 V."""
    r = _R * c.per
    if not c.holds(at):
        return
    for dx in (-0.4, 0.4):
        c.line([(at[0] + dx * r, at[1] - 1.7 * r), (at[0] + dx * r, at[1] + 1.7 * r)], POWER,
               LIGHT, fixed=True)
    shape = glyphs.square(at, r * 1.1) if kind == "receptacle_240" else glyphs.ring(at, r)
    glyphs.closed(c, shape, POWER, fill=glyphs.INK if kind == "gfci" else glyphs.WHITE)


def _data(c: Canvas, at) -> None:
    r = 0.075 * c.per
    glyphs.closed(c, [(at[0] - r, at[1] - 0.7 * r), (at[0] + r, at[1] - 0.7 * r),
                      (at[0], at[1] + r)], DATA, fill=glyphs.INK)


def _electrode(c: Canvas, at) -> None:
    r = 0.07 * c.per
    glyphs.closed(c, glyphs.ring(at, r), GROUND)
    for a, b in (((-1.5 * r, 0), (1.5 * r, 0)), ((0, -1.5 * r), (0, 1.5 * r))):
        c.line([(at[0] + a[0], at[1] + a[1]), (at[0] + b[0], at[1] + b[1])], GROUND, LIGHT,
               fixed=True)


def devices_on(model: ResolvedModel, storey: str) -> list:
    return [e for e in model.plan.storey_elements(storey)
            if e.element_kind == "ElectricalDevice"]


def _shown(model: ResolvedModel, storey: str) -> list:
    """The devices this plan owns: a storey's lights and their gear are its lighting plan's."""
    lit = has_lighting_content(model, storey)
    return [d for d in devices_on(model, storey) if not (lit and d.kind.value in _LIGHTING)]


def points(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    return [*(placed_xy(model, d) for d in _shown(model, storey)),
            *(p for r in model.conduits if r.storey == storey for p in r.path)]


def _alarm_xy(model: ResolvedModel, alarm):
    placed = next((o for o in model.canvas_objects if o.uid == alarm.uid), None)
    if placed is not None:
        return placed.position
    if alarm.position is not None:
        return (alarm.position.x.meters, alarm.position.y.meters)
    return None


def draw(plan: Plan) -> Drawn:
    c, model, storey, house = plan.c, plan.model, plan.storey, plan.house
    out = Drawn()
    circuits, gear = marks.circuit_marks(house), marks.gear_marks(house)
    letters, low = marks.panel_letters(house), marks.data_marks(house)
    machines_marks = marks.equipment_marks(house)
    controls = {**marks.switch_marks(house), **marks.led_gear_marks(house)}
    devices = [d for d in _shown(model, storey) if plan.holds(placed_xy(model, d))]
    machines = [e for e in equipment_on(model, storey, frozenset())
                if getattr(e, "circuit", None) and plan.holds(placed_xy(model, e))]
    alarms = [(a, at) for a in model.plan.storey_elements(storey) if a.element_kind == "Alarm"
              and (at := _alarm_xy(model, a)) is not None and plan.holds(at)]
    runs = [r for r in model.conduits if r.storey == storey and any(map(plan.holds, r.path))]
    for run in runs:
        c.line([to_in(p) for p in run.path], _raceway(run), PROFILE if run.derived is None
               else LIGHT, linetype="DASHED", soft=4.0)
    electrodes, bonds = _grounding(plan)
    rings = {e.uid: machine_outline(c, model, e, POWER) for e in machines}
    turns = {o.uid: o.rotation_degrees for o in model.canvas_objects}
    for device in devices:
        _glyph(c, to_in(placed_xy(model, device)), device, letters,
               turns.get(device.uid) or 0.0)
    for alarm, at in alarms:
        glyphs.lettered(c, to_in(at), _ALARM.get(alarm.kind.value, "A"), POWER, r_in=0.085)
    for electrode in electrodes:
        _electrode(c, to_in(electrode.xy))
    plan.names()
    labels = Labels(c)
    for device in sorted(devices, key=lambda d: d.kind.value in _OUTLETS):
        kind, at = device.kind.value, [to_in(placed_xy(model, device))]
        circuit = circuits.get(device.circuit or "", "")
        if device.tag in letters:
            labels.near(at, f"PANEL {letters[device.tag]}", clear_in=0.08)
        elif kind in _OUTLETS:
            floor = device.mount is not None and device.mount.kind.value == "floor"
            labels.near(at, [circuit or marks.DASH, *(["FLOOR BOX"] if floor else [])],
                        clear_in=0.075, style=NOTE)
        else:
            own = next((m[device.tag] for m in (gear, low, controls) if device.tag in m), "")
            labels.near(at, [t for t in (own, circuit) if t] or marks.DASH, clear_in=0.10)
    for alarm, at in alarms:
        if circuits.get(alarm.circuit or ""):
            labels.near([to_in(at)], circuits[alarm.circuit], clear_in=0.10, style=NOTE)
    for machine in machines:
        labels.near(machine_spots(rings[machine.uid]),
                    [machines_marks[machine.tag], circuits.get(machine.circuit, marks.DASH)],
                    clear_in=0.03)
    for electrode in electrodes:
        labels.near([to_in(electrode.xy)], marks.ground_marks(house)[electrode.tag],
                    clear_in=0.12)
    conduit = marks.conduit_marks(house)
    trunks = [r for r in runs if r.derived is None]
    for run in trunks:
        labels.near(_on(c, run.path), conduit[run.tag], clear_in=0.03)
    for bond in bonds:
        labels.near(_on(c, [p[:2] for p in bond.path]), f"#{bond.size}", clear_in=0.03,
                    style=NOTE)
    out.key = _key(devices, letters, alarms, runs, electrodes, bonds, machines)
    out.tables = _tables(plan, devices, machines, alarms, trunks)
    out.notes = _notes(plan, devices)
    return out


def _on(c: Canvas, path):
    plan = [to_in(p) for p in path]
    legs = [p for i, p in enumerate(plan) if i == 0 or math.dist(p, plan[i - 1]) > 0.1]
    return along(legs, c.per) if len(legs) > 1 else [plan[0]]


def _raceway(run) -> str:
    return "E-COMM-CNDT" if run.service == "data" else "E-POWR-CNDT"


def _glyph(c: Canvas, at, device, letters, degrees: float) -> None:
    kind = device.kind.value
    if kind in _OUTLETS:
        outlet(c, at, kind)
    elif device.tag in letters:
        w, h = 0.16 * c.per, 0.06 * c.per
        w, h = (h, w) if round(degrees) % 180 == 90 else (w, h)
        glyphs.closed(c, [(at[0] - w, at[1] - h), (at[0] + w, at[1] - h),
                          (at[0] + w, at[1] + h), (at[0] - w, at[1] + h)], POWER,
                      fill=glyphs.INK)
    elif kind == "data_outlet":
        _data(c, at)
    elif kind in _BOX:
        glyphs.lettered(c, at, _BOX[kind], POWER, r_in=0.08, boxed=True)
    elif kind == "switch":
        glyphs.dot(c, at, 0.04, LIGHTS)
    else:
        glyphs.dot(c, at, 0.07, LIGHTS, solid=False)


def _grounding(plan: Plan) -> tuple[list, list]:
    """Electrodes marked as the grounding schedule lists them, and their conductors."""
    c, g = plan.c, plan.model.grounding
    if g is None:
        return [], []
    electrodes = [e for e in g.electrodes if e.storey == plan.storey and plan.holds(e.xy)]
    bonds = []
    for bond in g.bonds:
        path = [to_in(p[:2]) for p in bond.path]
        if bond.storey != plan.storey or len(path) < 2 or LineString(path).length < 6.0 \
                or not any(c.holds(p) for p in path):
            continue
        c.line(path, GROUND, LIGHT, linetype="CENTER", soft=3.0)
        bonds.append(bond)
    return electrodes, bonds


def _key(devices, letters, alarms, runs, electrodes, bonds, machines) -> list:
    kinds = {d.kind.value for d in devices if d.tag not in letters}
    rows: list = []
    for kind, text in (("receptacle", "Duplex receptacle, 120 V"), ("gfci", "GFCI receptacle"),
                       ("receptacle_240", "240 V receptacle")):
        if kind in kinds:
            rows.append((lambda c, at, k=kind: outlet(c, at, k), text))
    if any(d.tag in letters for d in devices):
        rows.append((lambda c, at: glyphs.closed(
            c, [(at[0] - 0.16 * c.per, at[1] - 0.05 * c.per), (at[0] + 0.16 * c.per,
                at[1] - 0.05 * c.per), (at[0] + 0.16 * c.per, at[1] + 0.05 * c.per),
                (at[0] - 0.16 * c.per, at[1] + 0.05 * c.per)], POWER, fill=glyphs.INK),
            "Electrical panel"))
    for kind, text in (("junction_box", "Junction or device box"), ("disconnect", "Disconnect"),
                       ("meter", "Meter and service disconnects"), ("spd", "Surge protector"),
                       ("panel", "Control cabinet")):
        if kind in kinds:
            rows.append((lambda c, at, k=kind: glyphs.lettered(c, at, _BOX[k], POWER, r_in=0.08,
                                                               boxed=True), text))
    if "data_outlet" in kinds:
        rows.append((_data, "Low-voltage device"))
    if "light" in kinds:
        rows.append((lambda c, at: glyphs.dot(c, at, 0.07, LIGHTS, solid=False), "Light"))
    if "switch" in kinds:
        rows.append((lambda c, at: glyphs.dot(c, at, 0.04, LIGHTS), "Switch"))
    if kinds & {"led_driver", "led_controller"}:
        rows.append((lambda c, at: glyphs.dot(c, at, 0.07, LIGHTS, solid=False),
                     "24 V driver (DR) or controller (CT)"))
    for kind, text in (("smoke", "Smoke alarm"), ("co", "Carbon monoxide alarm"),
                       ("combo", "Smoke and carbon monoxide alarm"), ("heat", "Heat alarm"),
                       ("leak", "Water sensor"), ("freeze", "Freeze sensor"),
                       ("temperature", "Temperature sensor")):
        if any(a.kind.value == kind for a, _at in alarms):
            rows.append((lambda c, at, k=kind: glyphs.lettered(c, at, _ALARM[k], POWER,
                                                               r_in=0.085), text))
    if machines:
        rows.append((swatch(POWER, PROFILE), "Equipment, by its mechanical mark"))
    if any(_raceway(r) == "E-POWR-CNDT" for r in runs):
        rows.append((swatch("E-POWR-CNDT", PROFILE, "DASHED"), "Power or spare conduit"))
    if any(_raceway(r) == "E-COMM-CNDT" for r in runs):
        rows.append((swatch("E-COMM-CNDT", PROFILE, "DASHED"), "Data conduit"))
    if electrodes:
        rows.append((_electrode, "Grounding electrode"))
    if bonds:
        rows.append((swatch(GROUND, LIGHT, "CENTER"), "Grounding or bonding conductor"))
    return rows


def _tables(plan: Plan, devices, machines, alarms, trunks) -> list:
    house = plan.house
    circuits, names = marks.circuit_marks(house), marks.names_by_tag(house)
    gear, conduit = marks.gear_marks(house), marks.conduit_marks(house)
    ref = view_index(house).cite("schedule.panel")
    full = (f"Breakers, wire and protection: {ref}.",) if ref else ()
    used = {e.circuit for e in (*devices, *machines, *(a for a, _at in alarms))
            if getattr(e, "circuit", None) in circuits}
    listed = sorted((c for c in house.plan.library.circuits if c.tag in used),
                    key=lambda c: marks.mark_key(circuits[c.tag]))
    out = []
    if listed:
        out.append(ScheduleTable(
            "CIRCUITS ON THIS SHEET", ("Circuit", "Serves", "Breaker"),
            [(circuits[c.tag], marks.brief(marks.plain(c.description or marks.DASH, names)),
              f"{c.breaker_amps} A{', 240 V' if c.poles == 2 else ''}") for c in listed],
            notes=full))
    types = {t.tag: t for t in house.plan.library.electrical_device_types}
    boxes = sorted((d for d in devices if d.tag in gear),
                   key=lambda d: marks.mark_key(gear[d.tag]))
    if boxes:
        out.append(ScheduleTable(
            "BOXES AND SERVICE EQUIPMENT", ("Mark", "Item", "Circuit"),
            [(gear[d.tag], marks.plain(getattr(types.get(d.type_ref or ""), "name", "")
                                       or d.kind.value.replace("_", " ").capitalize(), names),
              circuits.get(d.circuit or "", marks.DASH)) for d in boxes]))
    if trunks:
        out.append(ScheduleTable(
            "CONDUIT ON THIS SHEET", ("Mark", "Size", "From", "To", "Carries"),
            [(conduit[r.tag], f"{marks.pipe_size(r.trade_size_m)} {r.material.upper()}",
              names.get(r.from_ref or "", marks.DASH), names.get(r.to_ref or "", "Capped"),
              _CARRIES.get(r.service or "", "Spare"))
             for r in sorted(trunks, key=lambda r: marks.mark_key(conduit[r.tag]))]))
    return out


def _notes(plan: Plan, devices) -> list[str]:
    index = view_index(plan.house)
    lighting = index.series("lighting")
    grounding, low = index.cite("schedule.grounding"), index.cite("schedule.data")
    circuits = marks.circuit_marks(plan.house)
    example = marks.circuit_example((circuits[d.circuit] for d in devices
                                     if d.circuit in circuits), "")
    return [
        "The building is shown in gray for location only.",
        f"Each device is lettered with its circuit{f': {example}' if example else '.'}",
        f"Lights and switches: {lighting}." if lighting else "",
        f"Low-voltage devices: {low}." if low else "",
        f"Grounding electrodes and conductors: {grounding}." if grounding else "",
        f"{marks.DASH}: circuit not yet assigned." if any(
            d.kind.value in _OUTLETS and not d.circuit for d in devices) else "",
    ]


ELECTRICAL = Trade("electrical", draw, points, build_electrical_plan)
