"""The M-1xx plan: ducts, air terminals, equipment and floor heat, marked as M-601 lists them."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.hvacplan import (
    NOT_AIR,
    _ducts_on,
    _system_layer,
    _wrap_m,
    build_hvac_plan,
)
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import duct_draw, glyphs, marks
from typehaus.emit.draw.trade_sheet.closeup import clusters
from typehaus.emit.draw.trade_sheet.duct_flow import air_of, duct_cfm, duct_flows, from_to
from typehaus.emit.draw.trade_sheet.duct_place import duct_place
from typehaus.emit.draw.trade_sheet.duct_reducers import reducers
from typehaus.emit.draw.trade_sheet.duct_runs import Shown, arrives, level_of, shown_ducts
from typehaus.emit.draw.trade_sheet.outdoors import wall_openings_table
from typehaus.emit.draw.trade_sheet.place import Labels
from typehaus.emit.draw.trade_sheet.sheet import Drawn, Plan, Trade, swatch
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.placeables import placed_xy

EQUIPMENT = "M-HVAC-EQPM"
_SHORT_IN = 1.0         #: a run this short on paper takes UP or DOWN in its own label
_OWN_M = 0.45           #: a riser this close to its own register is the register's
_PASSING = "UP AND DOWN"
_AIRS = ("supply", "return", "stale_air", "exhaust", "outdoor_air")
_WORDS = {"erv": "ERV", "heat_pump": "OUTDOOR UNIT", "indoor_head": "WALL HEAD",
          "ducted_air_handler": "AIR HANDLER", "space_heater": "HEATER",
          "water_heater": "WATER HEATER", "water_manifold": "HOT WATER HEADER"}


def equipment_on(model: ResolvedModel, storey: str, skip: frozenset[str] = NOT_AIR) -> list:
    return [e for e in model.plan.storey_elements(storey)
            if e.element_kind == "Equipment" and e.kind.value not in skip]


def equipment_word(model: ResolvedModel, element) -> str:
    """What the plan letters beside a machine's mark."""
    kind, name = element.kind.value, marks.equipment_name(model, element).lower().split()
    for word in ("fireplace", "coil"):
        if word in name:
            return word.upper()
    if kind in _WORDS:
        return _WORDS[kind]
    if kind in ("duct_manifold", "mixing_box", "plenum"):  # a shop-made box: its own words
        return " ".join(marks.equipment_name(model, element).split()[-2:]).upper()
    return kind.replace("_", " ").upper()


def points(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    return [*(p for d in _ducts_on(model, storey) for p in d.path),
            *(p for z in model.floor_heat if z.storey == storey for p in z.zone),
            *(placed_xy(model, e) for e in equipment_on(model, storey)),
            *(placed_xy(model, e) for e in model.plan.storey_elements(storey)
              if e.element_kind == "Register")]


def draw(plan: Plan) -> Drawn:
    c, model, house, storey = plan.c, plan.model, plan.house, plan.storey
    out = Drawn()
    shown = [part for part in shown_ducts(house, storey)
             if any(plan.holds(p) for run in part.runs for p in run)
             or any(plan.holds(r.at) for r in part.risers)]
    flows = duct_flows(house)
    heat = _floor_heat(plan)
    airs = {part.duct.tag: air_of(house, part.duct) for part in shown}
    laid = duct_draw.draw_ducts(c, shown, {t: f.forward for t, f in flows.items()}, airs,
                                reducers(house, shown))
    machines = [e for e in equipment_on(model, storey) if plan.holds(placed_xy(model, e))]
    rings = {e.uid: machine_outline(c, model, e) for e in machines}
    duct_draw.draw_risers(c, shown, airs)
    ends = [e for e in model.plan.storey_elements(storey) if e.element_kind == "Register"
            and plan.holds(placed_xy(model, e))]
    for end in ends:
        glyphs.terminal(c, to_in(placed_xy(model, end)), end.kind.value,
                        _system_layer(end.kind.value))
    blocked = [to_in(p) for part in shown for p in part.duct.crossings
               if plan.holds(p) and part.passes(p)]
    for at in blocked:
        glyphs.cross(c, at)
    plan.names()
    labels = Labels(c)
    afar = _letter_ends(plan, labels, ends)
    afar |= _letter_machines(plan, labels, machines, rings, shown)
    _letter_ducts(plan, labels, shown, laid, {e.duct_ref: placed_xy(model, e) for e in ends})
    out.key = _key({airs[p.duct.tag] for p in shown if p.runs}, {e.kind.value for e in ends},
                   bool(machines), any(_wrap_m(p.duct) for p in shown if p.runs), bool(blocked),
                   heat, laid.crossed, {airs[p.duct.tag] for p in shown if p.risers})
    out.tables = _tables(plan, shown, ends, machines)
    afar |= {_PASSING for p in shown for r in p.risers if len(r.ways) == 2 and plan.holds(r.at)}
    out.notes = _notes(plan, bool(blocked), heat, afar, any(p.runs for p in shown))
    return out


def _letter_ends(plan: Plan, labels: Labels, ends) -> set[str]:
    """Each register's mark and airflow, and its duct where that is on another floor's plan."""
    mark, said = marks.terminal_marks(plan.house), set()
    for end in ends:
        flow, away = getattr(end, "design_cfm", None), _away(plan, end)
        labels.near([to_in(placed_xy(plan.model, end))],
                    [mark[end.tag], *([f"{flow:g} CFM"] if flow else []),
                     *([away.upper()] if away else [])], clear_in=0.09)
        said |= {away.rpartition(" ")[2].upper()} if away else set()
    return said


def _duct(plan: Plan, tag: str | None):
    return next((d for d in plan.house.ducts if d.tag == tag), None) if tag else None


def _away(plan: Plan, end) -> str:
    """``DT15 from below``, for a register whose duct does not run to it on this plan."""
    duct = _duct(plan, end.duct_ref)
    where = arrives(plan.house, duct, end.tag, plan.storey) if duct is not None else ""
    if not where:
        return ""
    way = "from" if duct.system in ("supply", "outdoor_air") else "to"
    return f"{marks.duct_marks(plan.house)[duct.tag]} {way} {where}"


def _letter_machines(plan: Plan, labels: Labels, machines, rings, shown: list[Shown],
                     ) -> set[str]:
    mark, said = marks.equipment_marks(plan.house), set()
    for machine in machines:
        shape = rings[machine.uid]
        lines = [mark[machine.tag], equipment_word(plan.model, machine)]
        away = _machine_ducts(plan, machine, shown)
        labels.near(machine_spots(shape), [*lines, *(words.upper() for words in away)],
                    clear_in=0.03, inside=None if away else shape)
        said |= {words.rpartition(" ")[2].upper() for words in away}
    return said


def _machine_ducts(plan: Plan, machine, shown: list[Shown]) -> list[str]:
    """``DT27, DT40 from below``: a machine's ducts that this plan does not show at it."""
    mark, found = marks.duct_marks(plan.house), {}
    marked = {part.duct.tag for part in shown for r in part.risers if r.ways}
    for tag, flow in duct_flows(plan.house).items():
        if machine.tag not in {m.other for m in flow.ends} or tag in marked:
            continue
        where = arrives(plan.house, _duct(plan, tag), machine.tag, plan.storey)
        if where and flow.forward is not None:
            way = "from" if flow.downstream.other == machine.tag else "to"
            found.setdefault(f"{way} {where}", []).append(mark[tag])
    return [f"{', '.join(sorted(tags, key=marks.mark_key))} {words}"
            for words, tags in sorted(found.items())]


def _letter_ducts(plan: Plan, labels: Labels, shown: list[Shown], laid: duct_draw.Laid,
                  registers: dict) -> None:
    """Each separate piece's mark and size, the shortest first; and where a duct leaves for
    another plan its mark, the way, and that plan's sheet."""
    c, mark = plan.c, marks.duct_marks(plan.house)
    leaves = {part.duct.tag: [r for r in part.risers if r.ways and plan.holds(r.at)
                              and not _at_register(r, registers.get(part.duct.tag))]
              for part in shown}

    def length(part: Shown, runs) -> float:
        return max((leg.length for leg in laid.seen(part.duct.tag, runs)), default=0.0)

    lettered = set()
    pieces = [(part, runs) for part in shown for runs in part.pieces()]
    for part, runs in sorted(pieces, key=lambda piece: length(*piece)):
        tag = part.duct.tag
        text = f"{mark[tag]} {marks.duct_size(part.duct)}"
        half = min(part.duct.width_m / M_PER_IN / 2.0 / c.per, 0.2)
        spots = [at for at in laid.spots(tag, runs, c.per) if c.holds(at)]
        if not spots:       # wholly under another
            middle = LineString([to_in(p) for p in part.runs[runs[0]]]).interpolate(
                0.5, normalized=True)
            spots, half = [at for at in ((middle.x, middle.y),) if c.holds(at)], 0.01
        if not spots:
            continue
        lettered.add(tag)
        here = leaves[tag]
        if len(here) == 1 and len(part.pieces()) == 1 and length(part, runs) < _SHORT_IN * c.per:
            leaves[tag], text = [], [text, *_ways(plan, here[0])]
        labels.near(spots, text, clear_in=half + 0.02)
    for part in shown:
        tag = part.duct.tag
        for riser in leaves[tag]:
            x0, y0, x1, y1 = riser.shape.bounds
            ways = _ways(plan, riser)
            name = mark[tag] if tag in lettered else f"{mark[tag]} {marks.duct_size(part.duct)}"
            labels.near([((x0 + x1) / 2.0, (y0 + y1) / 2.0)], [name, *ways],
                        clear_in=max(x1 - x0, y1 - y0) / 2.0 / c.per + 0.02)


def _ways(plan: Plan, riser) -> list[str]:
    """``UP, M-103``: which way a duct leaves this plan, and the sheet it goes on to. One that
    only passes through says so on one line, and a note gives both sheets."""
    if len(riser.ways) == 2:
        return [_PASSING]
    return [f"{way}, {sheet}" if (sheet := _next_sheet(plan, step)) else way
            for way, step in (("UP", 1), ("DOWN", -1)) if way in riser.ways]


def _next_sheet(plan: Plan, step: int) -> str:
    """The next HVAC plan up or down from this one."""
    tags = [primary.tag for primary, _here in plan.house.plan.levels()]
    index, at = view_index(plan.house), level_of(plan.house, plan.storey) + step
    while 0 <= at < len(tags):
        if f"hvac.{tags[at]}" in index.known:
            return index.where(f"hvac.{tags[at]}")
        at += step
    return ""


def _at_register(riser, register) -> bool:
    return register is not None and math.dist(register, riser.at) < _OWN_M


def machine_ring(model: ResolvedModel, element) -> Polygon:
    """A machine's outline on the plan, model inches."""
    placed = {obj.uid: obj for obj in model.canvas_objects}.get(element.uid)
    if placed is not None and len(placed.footprint) >= 3:
        points = [to_in(p) for p in placed.footprint]
    else:
        x, y = to_in(placed_xy(model, element))
        w, d = (dim.meters / M_PER_IN / 2.0 for dim in element.footprint)
        points = [(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)]
    return Polygon(points)


def machine_outline(c: Canvas, model: ResolvedModel, element, layer: str = EQUIPMENT,
                    ) -> Polygon:
    ring = machine_ring(model, element)
    glyphs.closed(c, list(ring.exterior.coords[:-1]), layer)
    return ring


def machine_spots(shape: Polygon) -> list[tuple[float, float]]:
    x0, y0, x1, y1 = shape.bounds
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [(mx, my), (x0, my), (x1, my), (mx, y1), (mx, y0)]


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


def _duct_words(air: str) -> str:
    words = marks.SYSTEM_WORDS[air]
    return words if air == "stale_air" else f"{words} duct"


def _key(systems, kinds, machines: bool, wrapped: bool, blocked: bool, heat: bool,
         crossed: bool, risers: set[str]) -> list:
    rows: list = []
    for system in _AIRS:
        if system in systems:
            rows.append((duct_draw.duct_sample(system), _duct_words(system)))
    if crossed:
        rows.append((duct_draw.lower_sample, "Duct passing under another"))
    for system in _AIRS:
        if system in risers:
            rows.append((duct_draw.riser_sample(system),
                         f"{_duct_words(system)}, rising or dropping"))
    if wrapped:
        rows.append((swatch(_system_layer("outdoor_air"), REFERENCE, "PHANTOM"),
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
        rows.append((lambda c, at: glyphs.cross(c, at), "Fire block: duct through bearing wall"))
    return rows


def _tables(plan: Plan, shown: list[Shown], ends, machines) -> list:
    house = plan.house
    duct_mark, end_mark = marks.duct_marks(house), marks.terminal_marks(house)
    machine_mark, routes = marks.equipment_marks(house), from_to(house)
    index = view_index(house)
    ref = index.cite("schedule.ducts")
    full = (f"Full schedule: {ref}.",) if ref else ()
    out = []
    if shown:
        out.append(ScheduleTable(
            "DUCTS ON THIS SHEET", ("Mark", "Air", "Size", "CFM", "From", "To", "Location"),
            tuple((duct_mark[d.tag], marks.SYSTEM_WORDS.get(air_of(house, d), d.system),
                   marks.duct_size(d), _flow(duct_cfm(house, d)), *routes[d.tag],
                   duct_place(house, d) if part.home else _home(plan, d))
                  for part in sorted(shown, key=lambda p: marks.mark_key(duct_mark[p.duct.tag]))
                  for d in (part.duct,)),
            notes=(*full, "Size is inside: diameter, or width x depth.")))
    if ends:
        out.append(ScheduleTable(
            "AIR TERMINALS ON THIS SHEET", ("Mark", "Room", "CFM", "Duct"),
            tuple((end_mark[e.tag], marks.room_words(house, e.room), _flow(e.design_cfm),
                   _away(plan, e) or duct_mark.get(e.duct_ref or "", "")
                   or ("No duct" if e.kind.value == "transfer" else marks.DASH))
                  for e in sorted(ends, key=lambda e: marks.mark_key(end_mark[e.tag]))),
            notes=full))
    if machines:
        out.append(ScheduleTable(
            "EQUIPMENT ON THIS SHEET", ("Mark", "Equipment"),
            tuple((machine_mark[e.tag], marks.equipment_name(house, e))
                  for e in sorted(machines, key=lambda e: marks.mark_key(machine_mark[e.tag]))),
            notes=full))
        hung = wall_openings_table(plan.model, plan.storey, machines)
        out += [hung] if hung is not None else []
    return out


def _flow(cfm: float | None) -> str:
    return f"{cfm:g}" if cfm else marks.DASH


def _home(plan: Plan, duct) -> str:
    """Where a duct that only passes this plan is drawn and scheduled."""
    for primary, here in plan.house.plan.levels():
        if any(d.uid == duct.uid for s in here for d in _ducts_on(plan.house, s.tag)):
            ref = view_index(plan.house).where(f"hvac.{primary.tag}")
            return f"See {ref}" if ref else marks.DASH
    return marks.DASH


def _notes(plan: Plan, blocked: bool, heat: bool, words: set[str], ducts: bool) -> list[str]:
    index = view_index(plan.house)
    zones = [z for z in plan.model.floor_heat if z.storey == plan.storey]
    heated = "; ".join(f"{_room_at(plan, z.zone)}{z.wire_length_m / 0.3048:.0f} feet of cable"
                       for z in zones)
    construction = index.cite("schedule.ducts")
    enlarged = index.series("enlarged.mechanical")
    ventilation, plans = index.cite("general.ventilation"), index.series("electrical")
    return [
        "The building is shown in gray for location only.",
        "Arrows show the way the air goes." if ducts else "",
        _elsewhere(plan, words),
        "At each X a duct passes through a bearing wall. Fire block around the duct there."
        if blocked else "",
        f"Electric floor heat: {heated}." if heat and heated else "",
        "The dryer is a condensing (ductless) type. It has no duct and no outside vent "
        f"({', '.join(filter(None, (drawn_place(plan.house).rules.mechanical, 'IMC 504.1')))})."
        if _ductless_dryer(plan) else "",
        f"Duct gauge, sealing and supports: {construction}." if construction else "",
        f"Mechanical rooms at larger scale: {enlarged}." if enlarged else "",
        f"Ventilation rates: {ventilation}." if ventilation else "",
        f"Power to equipment: {plans}." if plans else "",
    ]


def _ductless_dryer(plan: Plan) -> bool:
    ductless = {t.tag for t in plan.house.plan.library.appliance_types if t.ductless}
    return any(e.element_kind == "Appliance" and e.type_ref in ductless
               for _primary, here in plan.house.plan.levels() if plan.storey in {
                   s.tag for s in here}
               for s in here for e in plan.house.plan.storey_elements(s.tag))


def _elsewhere(plan: Plan, words: set[str]) -> str:
    """Which plans the labels' ABOVE and BELOW send the reader to."""
    found = [f"{way.lower()}, see {sheet}" for way, step in (("ABOVE", 1), ("BELOW", -1))
             if way in words and (sheet := _next_sheet(plan, step))]
    up, down = _next_sheet(plan, 1), _next_sheet(plan, -1)
    passing = (f"Ducts marked up and down pass through: up to {up}, down to {down}."
               if _PASSING in words and up and down else "")
    ends = f"Ducts from or to {'; '.join(found)}." if found else ""
    return " ".join(part for part in (ends, passing) if part)


def _room_at(plan: Plan, ring) -> str:
    from typehaus.resolve.room_lookup import room_owning

    at = Polygon(ring).representative_point()
    room = room_owning(plan.model, plan.storey, (at.x, at.y))
    return f"{marks.room_words(plan.house, room.tag)}, " if room is not None else ""


def crowded(house: ResolvedModel, model: ResolvedModel, storey: str) -> list:
    """The equipment to draw larger beside the plan, where no enlarged view of its room is."""
    shown = shown_ducts(house, storey)
    shapes = [machine_ring(model, e) for e in equipment_on(model, storey)]
    lettered = [*shapes, *(LineString([to_in(p) for p in run]) for part in shown
                           for run in part.runs), *(r.shape for part in shown
                                                    for r in part.risers if r.ways)]
    known = view_index(house).known
    rooms = [Polygon([to_in(p) for p in r.clear_face]) for r in model.rooms
             if f"enlarged.mechanical.{r.tag}" in known and len(r.clear_face) >= 3]
    return [b for b in clusters(shapes, lettered) if not any(room.contains(Point(
        (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0)) for room in rooms)]


HVAC = Trade("hvac", draw, points, build_hvac_plan, crowded)
