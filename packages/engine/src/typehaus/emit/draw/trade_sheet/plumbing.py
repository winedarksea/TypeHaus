"""The P-1xx plan: drains, vents and water lines by size, with every cleanout and sleeve."""

from __future__ import annotations

import math

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import NOTE, TAG, Canvas
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE
from typehaus.emit.draw.plan_enlarged import enlarged_groups, room_group
from typehaus.emit.draw.plumbingplan import (
    _governing_grade,
    _sleeves_for,
    build_plumbing_plan,
    run_storeys,
)
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import glyphs, marks
from typehaus.emit.draw.trade_sheet.hvac import equipment_word, machine_outline, machine_spots
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn, Plan, Trade, swatch
from typehaus.emit.draw.typography import inches_16th
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.placeables import placed_xy
from typehaus.resolve.room_lookup import room_owning

WASTE, WATER = "P-SANR-PIPE", "P-DOMW-PIPE"
#: system -> (layer, pen, linetype, plan letters, key words)
_LINES = {
    "drain": (WASTE, CUT, "CONTINUOUS", "DRAIN", "Drain"),
    "vent": (WASTE, PROFILE, "DASHED", "VENT", "Vent"),
    "water_cold": (WATER, PROFILE, "CENTER", "CW", "Cold water"),
    "water_hot": (WATER, PROFILE, "PHANTOM", "HW", "Hot water"),
    "sump_discharge": ("P-STRM-LEDR", PROFILE, "HIDDEN", "SUMP DISCHARGE", "Sump discharge"),
    "refrigerant": ("M-HVAC-RFRG", PROFILE, "HIDDEN", "REFRIGERANT", "Refrigerant lines"),
    "flue": ("M-EXHS-FLUE", PROFILE, "CONTINUOUS", "FLUE", "Flue"),
    "combustion_air": ("M-HVAC-CMBA", PROFILE, "DASHED", "COMBUSTION AIR", "Combustion air"),
}
_OTHER = (WATER, PROFILE, "HIDDEN", "PIPE", "Other pipe")
_LETTER_M = 1.0         #: a shorter plan run is left to the fixture table
_STACK_M = 0.045        #: a riser this wide is lettered: a stack or its vent
_RISE_M = 0.6
#: Fittings a plan must find, by letters.
_FITTINGS = {"main_shutoff": ("SO", "Main shutoff"), "backflow_preventer": ("BF",
             "Backflow preventer"), "expansion_tank": ("XT", "Expansion tank"),
             "vacuum_breaker": ("VB", "Vacuum breaker"),
             "backwater_valve": ("BW", "Backwater valve")}


def runs_on(model: ResolvedModel, storey: str) -> list:
    at = run_storeys(model)
    return [r for r in model.pipe_runs if at.get(r.uid, r.storey) == storey]


def _wet(model: ResolvedModel, storey: str, wanted=frozenset(
        {"water_hot", "water_cold", "drain"})) -> list:
    """Machines with a port for one of the ``wanted`` services."""
    types = {t.tag: t for t in model.plan.library.equipment_types}
    return [e for e in model.plan.storey_elements(storey) if e.element_kind == "Equipment"
            and e.type_ref in types
            and wanted & {p.service.value for p in types[e.type_ref].ports}]


def wet_groups(model: ResolvedModel, paper: tuple[float, float]) -> list:
    """The rooms round each level's water machines, enlarged together where they fit."""
    groups = []
    for primary, storeys in model.plan.levels():
        rooms = [room for s in storeys for e in _wet(model, s.tag, {"water_hot", "water_cold"})
                 if (room := room_owning(model, s.tag, placed_xy(model, e))) is not None]
        group = room_group(primary.tag, rooms, paper)
        if group is not None:
            groups.append(group)
    return groups or enlarged_groups(model, frozenset({"mechanical"}), paper)


def points(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    return [*(p for r in runs_on(model, storey) for p in r.path),
            *(s.center for s in _sleeves_for(model, storey))]


def slope_words(run) -> str:
    """``1/4"/FT``, off the flattest leg; nothing for a vertical or a level run."""
    grade = _governing_grade(run) if run.system == "drain" else None
    if not grade:
        return ""
    sixteenths = grade * 16
    if abs(sixteenths - round(sixteenths)) < 0.12 and round(sixteenths):
        n, d = round(sixteenths), 16
        while n % 2 == 0 and d > 1:
            n, d = n // 2, d // 2
        whole, rest = divmod(n, d)
        size = f"{whole or ''}{'-' if whole and rest else ''}{f'{rest}/{d}' if rest else ''}"
        return f'{size}"/FT'
    return f'{grade:.2f}"/FT'


def _cleanout(c: Canvas, at) -> None:
    glyphs.dot(c, at, 0.055, WASTE)


def _sleeve(c: Canvas, at) -> None:
    glyphs.closed(c, glyphs.square(at, 0.055 * c.per), "A-ANNO-SYMB", weight=LIGHT)


def draw(plan: Plan) -> Drawn:
    c, model, storey, house = plan.c, plan.model, plan.storey, plan.house
    out = Drawn()
    runs = [r for r in runs_on(model, storey) if any(map(plan.holds, r.path))]
    machines = [e for e in _wet(model, storey) if plan.holds(placed_xy(model, e))]
    shapes = {e.uid: machine_outline(c, model, e, WATER) for e in machines}
    risers = []
    for run in sorted(runs, key=lambda r: r.system in ("drain", "vent")):
        layer, weight, linetype, *_ = _LINES.get(run.system, _OTHER)
        path = [to_in(p) for p in run.path]
        c.line(path, layer, weight, linetype=linetype, soft=5.0)
        risers += [(at, run) for at in _risers(c, run)]
    stood: list = []
    for at, run in sorted(risers, key=lambda r: -r[1].diameter_m):
        if all(math.dist(at, other) > 0.08 * c.per for other, _run in stood):
            stood.append((at, run))
            glyphs.closed(c, glyphs.ring(at, _riser_r(c, run)),
                          _LINES.get(run.system, _OTHER)[0], weight=PROFILE)
    cleanouts = [k for k in model.drain_cleanouts
                 if k.storey == storey and plan.holds(k.cap_position)]
    sleeves = [s for s in _sleeves_for(model, storey) if plan.holds(s.center)]
    fittings = [a for a in model.pipe_accessories if a.storey == storey
                and a.kind in _FITTINGS and plan.holds(a.position)]
    for sleeve in sleeves:
        _sleeve(c, to_in(sleeve.center))
    for cleanout in cleanouts:
        _cleanout(c, to_in(cleanout.cap_position))
    for fitting in fittings:
        glyphs.lettered(c, to_in(fitting.position), _FITTINGS[fitting.kind][0], WATER,
                        r_in=0.08, boxed=True)
    plan.names()
    labels = Labels(c)
    clean, sleeve_mark = marks.cleanout_marks(house), marks.sleeve_marks(house)
    machine_mark = marks.equipment_marks(house)
    for machine in machines:
        labels.near(machine_spots(shapes[machine.uid]),
                    [machine_mark[machine.tag], equipment_word(model, machine)], clear_in=0.03,
                    inside=shapes[machine.uid])
    for cleanout in cleanouts:
        labels.near([to_in(cleanout.cap_position)], clean[cleanout.tag], clear_in=0.075)
    _letter_runs(plan, labels, runs, stood)
    for sleeve in sleeves:
        labels.near([to_in(sleeve.center)], sleeve_mark[sleeve.tag], clear_in=0.075, style=NOTE)
    out.key = _key(runs, bool(stood), cleanouts, sleeves, fittings)
    out.tables = _tables(plan, runs, cleanouts, sleeves)
    out.notes = _notes(plan)
    return out


def _riser_r(c: Canvas, run) -> float:
    return max(run.diameter_m / M_PER_IN / 2.0, 0.035 * c.per)


def _risers(c: Canvas, run) -> list:
    path = [to_in(p) for p in run.path]
    z = run.z_m if run.z_m and len(run.z_m) == len(path) else None
    if z is None:
        return [path[0]] if len(path) > 1 and math.dist(path[0], path[-1]) < 0.5 else []
    return [a for a, b, za, zb in zip(path, path[1:], z, z[1:], strict=False)
            if math.dist(a, b) < 0.5 and abs(za - zb) > _RISE_M and c.holds(a)]


def run_letters(run) -> str:
    text = f"{marks.pipe_size(run.diameter_m)} {_LINES.get(run.system, _OTHER)[3]}"
    slope = slope_words(run)
    return f"{text}, {slope}" if slope else text


def _letter_runs(plan: Plan, labels: Labels, runs, stood) -> None:
    """Longest first; two alike side by side read off one label."""
    c = plan.c
    done: list[tuple[str, tuple[float, float]]] = []

    def length(run) -> float:
        return sum(math.dist(a, b) for a, b in zip(run.path, run.path[1:], strict=False))

    for run in sorted(runs, key=length, reverse=True):
        text = run_letters(run)
        if length(run) >= _LETTER_M:
            spots = [p for p in along([to_in(p) for p in run.path], c.per) if c.holds(p)]
            if spots and not any(text == t and math.dist(spots[0], p) < 0.45 * c.per
                                 for t, p in done):
                labels.near(spots, text, clear_in=0.03,
                            style=TAG if run.system == "drain" else NOTE)
                done.append((text, spots[0]))
    for at, run in stood:
        if run.diameter_m >= _STACK_M * 0.99 and run.system in ("drain", "vent") \
                and length(run) < _LETTER_M:
            words = "STACK" if run.system == "drain" else "VENT UP"
            labels.near([at], f"{marks.pipe_size(run.diameter_m)} {words}",
                        clear_in=_riser_r(c, run) / c.per + 0.02, style=NOTE)


def _key(runs, risers: bool, cleanouts, sleeves, fittings) -> list:
    systems = {r.system for r in runs}
    rows: list = [(swatch(layer, weight, linetype, half_in=0.26), words)
                  for system, (layer, weight, linetype, _l, words) in _LINES.items()
                  if system in systems]
    if risers:
        rows.append((lambda c, at: glyphs.closed(c, glyphs.ring(at, 0.05 * c.per), WASTE),
                     "Pipe rising or dropping"))
    if cleanouts:
        rows.append((_cleanout, "Cleanout"))
    if sleeves:
        rows.append((_sleeve, "Sleeve through concrete or a wall"))
    for kind in dict.fromkeys(a.kind for a in fittings):
        letters, words = _FITTINGS[kind]
        rows.append((lambda c, at, t=letters: glyphs.lettered(c, at, t, WATER, r_in=0.08,
                                                              boxed=True), words))
    return rows


def _tables(plan: Plan, runs, cleanouts, sleeves) -> list:
    house = plan.house
    words = marks.fixture_words(house)
    clean, sleeve_mark = marks.cleanout_marks(house), marks.sleeve_marks(house)
    out = []
    served = _connections(plan)
    if served:
        out.append(ScheduleTable(
            "PIPE SIZES AT EACH FIXTURE", ("Fixture", "Room", "Drain", "Vent", "Cold", "Hot"),
            served))
    if cleanouts:
        out.append(ScheduleTable(
            "CLEANOUTS", ("Mark", "Size", "Direction", "Access"),
            [(clean[k.tag], marks.pipe_size(k.diameter_m), k.direction.replace("_", "-"),
              "in the open" if k.access == "exposed" else f"at {k.access}") for k in sorted(
                cleanouts, key=lambda k: marks.mark_key(clean[k.tag]))]))
    if sleeves:
        out.append(ScheduleTable(
            "SLEEVES", ("Mark", "Sleeve", "Pipe", "Carries", "Through", "For"),
            [(sleeve_mark[s.tag], marks.pipe_size(s.sleeve_d_m), marks.pipe_size(s.pipe_d_m),
              _CARRIES.get(s.purpose, s.purpose.replace("_", " ").capitalize()),
              s.host_category.replace("_", " "),
              words.get(s.serves_fixture or "", marks.DASH)) for s in sorted(
                sleeves, key=lambda s: marks.mark_key(sleeve_mark[s.tag]))]))
    lines = {(_LINES.get(r.system, _OTHER)[4], _material(r)) for r in runs}
    out.append(ScheduleTable("PIPE MATERIALS", ("Pipe", "Material"), sorted(
        (system, ", ".join(sorted({m for s, m in lines if s == system})))
        for system in {s for s, _m in lines})))
    return out


_CARRIES = {"water_cold": "Cold water", "water_hot": "Hot water", "power_240": "Power",
            "power_120": "Power", "data": "Data", "drain": "Drain", "vent": "Vent"}


def _material(run) -> str:
    from typehaus.emit.draw.schedules.plumbing import material_words

    return material_words(run.material) if run.material else "Not yet selected"


def _connections(plan: Plan) -> list[tuple[str, ...]]:
    """This floor's fixtures, each at its own branch: the smallest pipe that serves it."""
    house, library = plan.house, plan.house.plan.library
    types = {t.tag: t for t in (*library.fixture_types, *library.appliance_types)}
    rows = []
    for fixture in plan.model.plan.storey_elements(plan.storey):
        if fixture.element_kind not in ("Fixture", "Appliance") \
                or not plan.holds(placed_xy(house, fixture)):
            continue
        size = {}
        for system in ("drain", "vent", "water_cold", "water_hot"):
            own = [r.diameter_m for r in house.pipe_runs
                   if r.system == system and fixture.tag in r.serves]
            if own:
                size[system] = inches_16th(min(own) / M_PER_IN)
        if size:
            product = types.get(fixture.type_ref or "")
            rows.append((marks.fixture_word(product) if product else "Fixture",
                         marks.room_words(house, fixture.room),
                         *(size.get(s, marks.DASH) for s in ("drain", "vent", "water_cold",
                                                             "water_hot"))))
    return sorted(rows, key=lambda r: (r[1], r[0]))


def _notes(plan: Plan) -> list[str]:
    index = view_index(plan.house)
    heights, enlarged = index.cite("schedule.plumbing"), index.series("enlarged.plumbing")
    storm = index.series("drainage")
    return [
        "The building is shown in gray for location only.",
        "Pipe size is nominal. The slope lettered on a drain is its flattest part.",
        "A short branch is not lettered: its size is in the fixture table.",
        f"Rough-in heights and pipe insulation: {heights}." if heights else "",
        f"Water heater and manifold area at larger scale: {enlarged}."
        if enlarged and not plan.enlarged else "",
        f"Foundation and roof drainage: {storm}." if storm else "",
    ]


PLUMBING = Trade("plumbing", draw, points, build_plumbing_plan)

