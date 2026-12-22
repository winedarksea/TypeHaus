"""The M-1xx plan: ducts, air terminals, equipment and floor heat, marked as M-601 lists them."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import NOTE, Canvas, polygons
from typehaus.emit.draw.hvacplan import _ducts_on, _system_layer, _wrap_m, build_hvac_plan
from typehaus.emit.draw.lineweights import FAINT, LIGHT, PROFILE
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import glyphs, marks
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn, Plan, Trade, swatch
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.placeables import placed_xy

EQUIPMENT = "M-HVAC-EQPM"
_FILL = {"supply": "#e4f0e8", "return": "#bccdc3", "exhaust": "#d8d2ae", "outdoor_air": "#c6d6e2"}
_RISE_M = 0.45          #: a vertical leg this tall prints as a riser
#: Machines another trade's plan marks.
_NOT_AIR = frozenset({"battery", "inverter", "water_manifold", "water_heater"})
_WORDS = {"erv": "ERV", "heat_pump": "OUTDOOR UNIT", "indoor_head": "WALL HEAD",
          "ducted_air_handler": "AIR HANDLER", "space_heater": "HEATER",
          "water_heater": "WATER HEATER", "water_manifold": "HOT WATER HEADER"}


def equipment_on(model: ResolvedModel, storey: str, skip: frozenset[str] = _NOT_AIR) -> list:
    return [e for e in model.plan.storey_elements(storey)
            if e.element_kind == "Equipment" and e.kind.value not in skip]


def equipment_word(model: ResolvedModel, element) -> str:
    """What the plan letters beside a machine's mark."""
    kind = element.kind.value
    if "fireplace" in marks.equipment_name(model, element).lower():
        return "FIREPLACE"
    if kind in _WORDS:
        return _WORDS[kind]
    if kind in ("duct_manifold", "mixing_box", "plenum"):  # a shop-made box: its own words
        return " ".join(marks.equipment_name(model, element).split()[-2:]).upper()
    return kind.replace("_", " ").upper()


def host_words(model: ResolvedModel, duct) -> str:
    """Where a duct runs, off its floor, its soffit, or the routing the plan states."""
    floors = {f.tag: f for f in model.floors}
    if duct.floor_ref in floors:
        return f"{storey_name(floors[duct.floor_ref].storey)} joists"
    if duct.floor_ref:
        return "Floor joists"
    if duct.soffit_ref:
        return "Soffit"
    return str(duct.routing or marks.DASH).replace("_", " ").capitalize()


def points(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    return [*(p for d in _ducts_on(model, storey) for p in d.path),
            *(p for z in model.floor_heat if z.storey == storey for p in z.zone),
            *(placed_xy(model, e) for e in equipment_on(model, storey)),
            *(placed_xy(model, e) for e in model.plan.storey_elements(storey)
              if e.element_kind == "Register")]


def draw(plan: Plan) -> Drawn:
    c, model, storey = plan.c, plan.model, plan.storey
    out = Drawn()
    # The house's own model settles each duct's plan and mark: a level's relabels storeys.
    level = set(plan.house.plan.level_of(storey))
    own = {d.uid for tag in level for d in _ducts_on(plan.house, tag)}
    ducts = [d for d in model.ducts if d.uid in own and any(plan.holds(p) for p in d.path)]
    duct_mark = marks.duct_marks(plan.house)
    heat = _floor_heat(plan)
    spots = [(d, _duct(c, d)) for d in ducts]
    machines = [e for e in equipment_on(model, storey) if plan.holds(placed_xy(model, e))]
    rings = {e.uid: machine_outline(c, model, e) for e in machines}
    ends = [e for e in model.plan.storey_elements(storey) if e.element_kind == "Register"
            and plan.holds(placed_xy(model, e))]
    for end in ends:
        glyphs.terminal(c, to_in(placed_xy(model, end)), end.kind.value,
                        _system_layer(end.kind.value))
    blocked = [to_in(p) for d in ducts for p in d.crossings if plan.holds(p)]
    for at in blocked:
        glyphs.cross(c, at)
    plan.names()
    labels = Labels(c)
    end_mark, machine_mark = marks.terminal_marks(plan.house), marks.equipment_marks(plan.house)
    for end in ends:
        flow = getattr(end, "design_cfm", None)
        labels.near([to_in(placed_xy(model, end))],
                    [end_mark[end.tag], *([f"{flow:g} CFM"] if flow else [])], clear_in=0.09)
    for machine in machines:
        shape = rings[machine.uid]
        labels.near(machine_spots(shape),
                    [machine_mark[machine.tag], equipment_word(model, machine)],
                    clear_in=0.03, inside=shape)
    for duct, at in sorted(spots, key=lambda pair: LineString(
            [to_in(p) for p in pair[0].path]).length if len(set(pair[0].path)) > 1 else 0.0):
        half = min(duct.width_m / M_PER_IN / 2.0 / c.per, 0.2)
        labels.near(at, f"{duct_mark[duct.tag]} {marks.duct_size(duct)}", clear_in=half + 0.02)
    _ports(plan, labels, machines)
    out.key = _key({d.system for d in ducts}, {e.kind.value for e in ends}, bool(machines),
                   any(_wrap_m(d) for d in ducts), bool(blocked), heat)
    out.tables = _tables(plan, ducts, ends, machines)
    out.notes = _notes(plan, bool(blocked), ducts, heat)
    return out


def _duct(c: Canvas, duct) -> list[tuple[float, float]]:
    """Both sides of the run in one outline, its risers on end; returns where to letter it."""
    layer, tint = _system_layer(duct.system), _FILL.get(duct.system, "#d8d8d8")
    path = [to_in(p) for p in duct.path]
    plan = [p for i, p in enumerate(path) if i == 0 or math.dist(p, path[i - 1]) > 0.1]
    half = duct.width_m / M_PER_IN / 2.0
    if len(plan) > 1:
        wrap = _wrap_m(duct)
        body = LineString(plan).buffer(half, cap_style=2, join_style=2, mitre_limit=2.0)
        for part in polygons(body):
            c.fill(part, tint)
            c.line(list(part.exterior.coords), layer, PROFILE, soft=16.0)
        c.keep_clear(LineString(plan), 16.0)
        if wrap:
            outer = LineString(plan).buffer(half + wrap / M_PER_IN, cap_style=2, join_style=2)
            for part in polygons(outer):
                c.line(list(part.exterior.coords), layer, FAINT, linetype="DASHED", soft=2.0)
    z = duct.z_m if len(duct.z_m) == len(path) else ()
    stood = []
    for (a, za), (b, zb) in zip(zip(path, z, strict=True), list(zip(path, z, strict=True))[1:],
                                strict=False) if z else ():
        if math.dist(a, b) < 0.5 and abs(za - zb) > _RISE_M and c.holds(a) \
                and a not in stood:
            glyphs.riser(c, a, half, layer, tint)
            stood.append(a)
    if len(plan) == 1 and not stood and c.holds(plan[0]):
        glyphs.riser(c, plan[0], half, layer, tint)
    return along(plan, c.per) if len(plan) > 1 else [plan[0]]


def machine_outline(c: Canvas, model: ResolvedModel, element, layer: str = EQUIPMENT,
                    ) -> Polygon:
    placed = {obj.uid: obj for obj in model.canvas_objects}.get(element.uid)
    if placed is not None and len(placed.footprint) >= 3:
        points = [to_in(p) for p in placed.footprint]
    else:
        x, y = to_in(placed_xy(model, element))
        w, d = (dim.meters / M_PER_IN / 2.0 for dim in element.footprint)
        points = [(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)]
    glyphs.closed(c, points, layer)
    return Polygon(points)


def machine_spots(shape: Polygon) -> list[tuple[float, float]]:
    x0, y0, x1, y1 = shape.bounds
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [(mx, my), (x0, my), (x1, my), (mx, y1), (mx, y0)]


def _ports(plan: Plan, labels: Labels, machines) -> None:
    """Which air each opening of a ventilator carries."""
    from typehaus.resolve.mep_ports import placed_ports

    tags = {e.tag for e in machines if e.kind.value == "erv"}
    for port in placed_ports(plan.model) if tags else ():
        if port.equipment_tag not in tags or port.duct_system is None:
            continue
        size = "" if port.section_m is None else f' {port.section_m[0] / M_PER_IN:g}"'
        labels.near([to_in((port.x_m, port.y_m))], f"{port.port_tag.upper()}{size}",
                    clear_in=0.03, style=NOTE)


def _floor_heat(plan: Plan) -> bool:
    c, found = plan.c, False
    for zone in plan.model.floor_heat:
        if zone.storey != plan.storey or not plan.holds(zone.zone[0]):
            continue
        found = True
        shape = Polygon([to_in(p) for p in zone.zone])
        x0, y0, x1, y1 = shape.bounds
        step = max(zone.spacing_m / M_PER_IN, 0.07 * c.per)
        y, right = y0 + step / 2.0, True
        path = []
        while y < y1:
            path += [(x0, y), (x1, y)] if right else [(x1, y), (x0, y)]
            y, right = y + step, not right
        c.line(path, "A-FLR-HEAT", LIGHT, soft=0.6)
    return found


def _key(systems, kinds, machines: bool, wrapped: bool, blocked: bool, heat: bool) -> list:
    rows: list = []
    for system in ("supply", "return", "exhaust", "outdoor_air"):
        if system in systems:
            rows.append((_duct_sample(system), f"{marks.SYSTEM_WORDS[system]} duct"))
    if systems:
        rows.append((lambda c, at: glyphs.riser(c, at, 0.08 * c.per, _system_layer("supply"),
                                                _FILL["supply"]), "Duct rising or dropping"))
    if wrapped:
        rows.append((swatch(_system_layer("outdoor_air"), FAINT, "DASHED"),
                     "Outside of duct insulation"))
    for kind, text in (("supply", "Supply register"), ("return", "Return grille"),
                       ("exhaust", "Exhaust grille"), ("transfer", "Transfer grille")):
        if kind in kinds:
            rows.append((lambda c, at, k=kind: glyphs.terminal(c, at, k, _system_layer(k)), text))
    if machines:
        rows.append((lambda c, at: glyphs.closed(
            c, [(at[0] - 0.2 * c.per, at[1] - 0.06 * c.per), (at[0] + 0.2 * c.per, at[1] - 0.06
                * c.per), (at[0] + 0.2 * c.per, at[1] + 0.06 * c.per),
                (at[0] - 0.2 * c.per, at[1] + 0.06 * c.per)], EQUIPMENT), "Equipment"))
    if heat:
        rows.append((swatch("A-FLR-HEAT", LIGHT), "Electric floor heating cable"))
    if blocked:
        rows.append((lambda c, at: glyphs.cross(c, at), "Fire blocking at a bearing wall"))
    return rows


def _duct_sample(system: str):
    def sample(c: Canvas, at) -> None:
        w, h = 0.22 * c.per, 0.055 * c.per
        glyphs.closed(c, [(at[0] - w, at[1] - h), (at[0] + w, at[1] - h),
                          (at[0] + w, at[1] + h), (at[0] - w, at[1] + h)],
                      _system_layer(system), fill=_FILL[system])

    return sample


def _tables(plan: Plan, ducts, ends, machines) -> list:
    house = plan.house
    duct_mark, end_mark = marks.duct_marks(house), marks.terminal_marks(house)
    machine_mark = marks.equipment_marks(house)
    ref = view_index(house).cite("schedule.ducts")
    full = (f"Full schedule: {ref}.",) if ref else ()
    out = []
    if ducts:
        out.append(ScheduleTable(
            "DUCTS ON THIS SHEET", ("Mark", "Air", "Size", "CFM", "Location"),
            tuple((duct_mark[d.tag], marks.SYSTEM_WORDS.get(d.system, d.system),
                   marks.duct_size(d), f"{d.design_cfm:g}" if d.design_cfm else marks.DASH,
                   host_words(house, d))
                  for d in sorted(ducts, key=lambda d: marks.mark_key(duct_mark[d.tag]))),
            notes=(*full, "Size is inside: diameter, or width x depth.")))
    if ends:
        out.append(ScheduleTable(
            "AIR TERMINALS ON THIS SHEET", ("Mark", "Room", "CFM", "Duct"),
            tuple((end_mark[e.tag], marks.room_words(house, e.room),
                   f"{e.design_cfm:g}" if e.design_cfm else marks.DASH,
                   duct_mark.get(e.duct_ref or "", marks.DASH))
                  for e in sorted(ends, key=lambda e: marks.mark_key(end_mark[e.tag]))),
            notes=full))
    if machines:
        out.append(ScheduleTable(
            "EQUIPMENT ON THIS SHEET", ("Mark", "Equipment"),
            tuple((machine_mark[e.tag], marks.equipment_name(house, e))
                  for e in sorted(machines, key=lambda e: marks.mark_key(machine_mark[e.tag]))),
            notes=full))
    return out


def _notes(plan: Plan, blocked: bool, ducts, heat: bool) -> list[str]:
    index = view_index(plan.house)
    zones = [z for z in plan.model.floor_heat if z.storey == plan.storey]
    heated = "; ".join(f"{_room_at(plan, z.zone)}{z.wire_length_m / 0.3048:.0f} feet of cable"
                       for z in zones)
    construction = index.cite("schedule.ducts")
    enlarged = index.series("enlarged.mechanical")
    ventilation, plans = index.cite("general.ventilation"), index.series("electrical")
    return [
        "The building is shown in gray for location only.",
        "Provide fire blocking at every X: there a duct crosses a bearing wall." if blocked
        else "",
        f"Electric floor heat: {heated}." if heat and heated else "",
        f"Duct gauge, sealing, supports and parts: {construction}." if construction else "",
        f"Mechanical rooms at larger scale: {enlarged}." if enlarged else "",
        f"Ventilation rates: {ventilation}." if ventilation else "",
        f"Power to equipment: {plans}." if plans else "",
    ]


def _room_at(plan: Plan, ring) -> str:
    from typehaus.resolve.room_lookup import room_owning

    at = Polygon(ring).representative_point()
    room = room_owning(plan.model, plan.storey, (at.x, at.y))
    return f"{marks.room_words(plan.house, room.tag)}, " if room is not None else ""


HVAC = Trade("hvac", draw, points, build_hvac_plan)
