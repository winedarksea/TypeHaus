"""The E-2xx plan: every light by its luminaire mark, its switch and its 24 V supply."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, Canvas
from typehaus.emit.draw.lightingplan import _FORM_LABEL, build_lighting_plan
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import glyphs, marks
from typehaus.emit.draw.trade_sheet.electric import devices_on
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn, Plan, Trade, swatch
from typehaus.emit.draw.view_index import view_index
from typehaus.model.electrical import luminaire_types
from typehaus.model.placeable_symbols import place_local, plan_symbol_strokes
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.placeables import placed_xy

FIXTURE, TAPE, LEG = "E-LITE", "E-LITE-COVE", "E-LITE-CIRC"
_TAPE_WEIGHT = 0.70
_LEAST_IN = 0.09        #: a fixture never prints smaller than this across
_KEY_WORDS = {"ceiling_fan_light": "Ceiling fan", "lampholder": "Lampholder"}
_GEAR = ("led_driver", "led_controller")


def points(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    types = luminaire_types(model.plan.library)
    return [*(placed_xy(model, d) for d in devices_on(model, storey)
              if d.kind.value in ("light", "switch", *_GEAR) or d.type_ref in types),
            *(p for r in model.light_runs if r.storey == storey for p in r.path)]


def _strokes(product, w: float, d: float) -> list:
    """The product's symbol; a plain lampholder, which has none, is a crossed circle."""
    found = list(plan_symbol_strokes(product.plan_symbol, w, d))
    if found:
        return found
    r = min(w, d) / 2.0
    return [{"points": glyphs.ring((0.0, 0.0), r), "closed": True},
            *({"points": [(-r * 0.7, -r * 0.7 * k), (r * 0.7, r * 0.7 * k)], "closed": False}
              for k in (1, -1))]


def _fixture(c: Canvas, product, at_m, degrees: float) -> Polygon:
    """The luminaire's own symbol at its true size, no smaller than a pen can show."""
    at = to_in(at_m)
    if product is None:
        ring = glyphs.ring(at, 0.06 * c.per)
        glyphs.closed(c, ring, FIXTURE)
        return Polygon(ring)
    w, d = product.footprint[0].meters, product.footprint[1].meters
    grow = max(1.0, _LEAST_IN * c.per * M_PER_IN / max(w, d, 1e-9))
    strokes = _strokes(product, w * grow, d * grow)
    if product.track_lighting is not None:
        from typehaus.model.placeable_symbols._track_lighting import track_geometry

        strokes, _ = track_geometry(product.track_lighting)
    half_w, half_d = w * grow / 2.0, d * grow / 2.0
    body = Polygon([to_in(p) for p in place_local(
        ((-half_w, -half_d), (half_w, -half_d), (half_w, half_d), (-half_w, half_d)),
        at_m, degrees)])
    if c.holds(at):
        c.fill(body, glyphs.WHITE)
        for stroke in strokes:
            c.line([to_in(p) for p in place_local(stroke["points"], at_m, degrees)], FIXTURE,
                   PROFILE, closed=stroke["closed"], fixed=True)
        c.keep_clear(body.buffer(0.01 * c.per), HARD)
    return body


def _switch(c: Canvas, at) -> None:
    glyphs.dot(c, at, 0.045, FIXTURE)


def draw(plan: Plan) -> Drawn:
    c, model, storey, house = plan.c, plan.model, plan.storey, plan.house
    out = Drawn()
    types = luminaire_types(model.plan.library)
    devices = [d for d in devices_on(model, storey) if plan.holds(placed_xy(model, d))]
    at = {d.tag: to_in(placed_xy(model, d)) for d in devices}
    lights = [d for d in devices if d.kind.value == "light" or d.type_ref in types]
    switches = [d for d in devices if d.kind.value == "switch"]
    gear = [d for d in devices if d.kind.value in _GEAR]
    runs = [r for r in model.light_runs if r.storey == storey and any(map(plan.holds, r.path))]
    for run in runs:
        at[run.tag] = to_in(run.path[len(run.path) // 2])
    legs = _legs(c, [*lights, *runs], at)
    leads = _leads(c, model, storey)
    for run in runs:
        path = [to_in(p) for p in run.path]
        c.line(path, TAPE, _TAPE_WEIGHT, soft=30.0)
    turns = {o.uid: o.rotation_degrees or 0.0 for o in model.canvas_objects}
    shapes = {d.uid: _fixture(c, types.get(d.type_ref or ""), placed_xy(model, d),
                              turns.get(d.uid, 0.0)) for d in lights}
    for switch in switches:
        _switch(c, at[switch.tag])
    for item in gear:
        _gear(c, at[item.tag], item.kind.value)
    plan.names()
    labels = Labels(c)
    switch_mark, gear_mark = marks.switch_marks(house), marks.led_gear_marks(house)
    light_mark = marks.luminaire_marks(house)
    for light in lights:
        x0, y0, x1, y1 = shapes[light.uid].bounds
        mid = at[light.tag]
        edges = [mid, (x1, mid[1]), (x0, mid[1]), (mid[0], y1), (mid[0], y0)]
        half = min(x1 - x0, y1 - y0) / 2.0 / c.per
        labels.near(edges if half > 0.12 else [mid], light_mark.get(light.type_ref or "", "LT"),
                    clear_in=0.02 if half > 0.12 else half + 0.02)
    for switch in switches:
        labels.near([at[switch.tag]], switch_mark[switch.tag], clear_in=0.06, style=NOTE)
    for item in gear:
        labels.near([at[item.tag]], gear_mark[item.tag], clear_in=0.055, style=NOTE)
    for run in runs:
        mark = light_mark.get(run.type_ref, "TAPE")
        labels.near(along([to_in(p) for p in run.path], c.per),
                    f"{mark}, {run.length_m / 0.3048:.1f} LF", clear_in=0.04)
    out.key = _key(lights, types, runs, switches, gear, legs, leads)
    out.tables = _tables(plan, lights, runs, gear, types, switches)
    out.notes = _notes(plan)
    return out


def _gear(c: Canvas, at, kind: str) -> None:
    """A driver is an open square, a controller a solid one: a bank sets them side by side."""
    glyphs.closed(c, glyphs.square(at, 0.04 * c.per), TAPE, weight=LIGHT,
                  fill=glyphs.WHITE if kind == "led_driver" else glyphs.INK)


def _legs(c: Canvas, loads, at) -> bool:
    """Each switched set in one chain, nearest first, so its line does not fan."""
    groups: dict[tuple[str, ...], list[str]] = {}
    for load in loads:
        by = tuple(sorted(tag for tag in getattr(load, "controlled_by", ()) or () if tag in at))
        if by and load.tag in at:
            groups.setdefault(by, []).append(load.tag)
    for by, tags in groups.items():
        here, left = at[by[0]], [at[tag] for tag in tags]
        chain = [here]
        while left:
            here = min(left, key=lambda p: math.dist(p, here))
            left.remove(here)
            chain.append(here)
        c.line(chain, LEG, LIGHT, linetype="DASHED", soft=2.5)
        for other in by[1:]:
            near = min(chain[1:], key=lambda p, o=at[other]: math.dist(p, o))
            c.line([at[other], near], LEG, LIGHT, linetype="DASHED", soft=2.5)
    return bool(groups)


def _leads(c: Canvas, model: ResolvedModel, storey: str) -> bool:
    found = False
    for lead in model.led_leads:
        path = [to_in(p[:2]) for p in lead.path]
        if lead.storey == storey and len(path) > 1 and LineString(path).length > 1.0 \
                and any(c.holds(p) for p in path):
            c.line(path, TAPE, LIGHT, linetype="HIDDEN", soft=2.0)
            found = True
    return found


def _key(lights, types, runs, switches, gear, legs: bool, leads: bool) -> list:
    rows: list = []
    first: dict[str, object] = {}
    for light in lights:
        product = types.get(light.type_ref or "")
        if product is not None:
            bare = not list(plan_symbol_strokes(product.plan_symbol, 1.0, 1.0))
            first.setdefault("lampholder" if bare else product.form.value, product)
    for form, product in sorted(first.items()):
        rows.append((lambda c, at, p=product: _sample(c, at, p),
                     _KEY_WORDS.get(form)
                     or _FORM_LABEL.get(form, form.replace("_", " ")).capitalize()))
    if runs:
        rows.append((swatch(TAPE, _TAPE_WEIGHT), "LED tape, with its length"))
    if switches:
        rows.append((_switch, "Switch"))
    if legs:
        rows.append((swatch(LEG, LIGHT, "DASHED"), "Switched together"))
    kinds = {d.kind.value for d in gear}
    for kind, text in (("led_driver", "24 V driver"), ("led_controller", "24 V controller")):
        if kind in kinds:
            rows.append((lambda c, at, k=kind: _gear(c, at, k), text))
    if leads:
        rows.append((swatch(TAPE, LIGHT, "HIDDEN"), "24 V cable"))
    return rows


def _sample(c: Canvas, at, product) -> None:
    w, d = product.footprint[0].meters, product.footprint[1].meters
    fit = 0.2 * c.per * M_PER_IN / max(w, d, 1e-9)
    at_m = (at[0] * M_PER_IN, at[1] * M_PER_IN)
    for stroke in _strokes(product, w * fit, d * fit):
        c.line([to_in(p) for p in place_local(stroke["points"], at_m, 0.0)], FIXTURE, PROFILE,
               closed=stroke["closed"], fixed=True)


def _tables(plan: Plan, lights, runs, gear, types, switches) -> list:
    from typehaus.emit.draw.schedules.electrical import control_tables, other_controls

    house = plan.house
    names, gear_mark = marks.names_by_tag(house), marks.led_gear_marks(house)
    circuits = marks.circuit_marks(house)
    ref = view_index(house).cite("schedule.luminaires")
    full = (f"Full schedule: {ref}.",) if ref else ()
    count: dict[str, float] = {}
    for item in (*lights, *runs):
        amount = 1.0 if item in lights else item.length_m / 0.3048
        count[item.type_ref or ""] = count.get(item.type_ref or "", 0.0) + amount
    tape = {r.type_ref for r in runs}
    light_mark = marks.luminaire_marks(house)
    rows = [(light_mark[tag], marks.plain(types[tag].name or "", names),
             f"{amount:.0f} LF" if tag in tape else f"{amount:.0f}")
            for tag, amount in count.items() if tag in types]
    out = []
    if rows:
        out.append(ScheduleTable("LIGHTS ON THIS SHEET", ("Mark", "Light", "Qty"),
                                 sorted(rows, key=lambda r: marks.mark_key(r[0])), notes=full))
    out += [t for t in control_tables(
        house, frozenset(e.tag for e in (*lights, *runs)), "SWITCHING ON THIS SHEET") if t.rows]
    out += other_controls(house, frozenset(e.tag for e in switches))
    awg: dict[str, set[int]] = {}
    for lead in plan.model.led_leads:
        for tag in (lead.from_ref, lead.to_ref):
            if lead.awg is not None:
                awg.setdefault(tag, set()).add(lead.awg)
    if gear:
        out.append(ScheduleTable(
            "24 V GEAR ON THIS SHEET", ("Mark", "Item", "Circuit", "24 V cable"),
            [(gear_mark[d.tag], "Driver" if d.kind.value == "led_driver" else "Controller",
              circuits.get(d.circuit or "", marks.DASH),
              ", ".join(f"{a} AWG" for a in sorted(awg.get(d.tag, ()))) or marks.DASH)
             for d in sorted(gear, key=lambda d: marks.mark_key(gear_mark[d.tag]))]))
    return out


def _notes(plan: Plan) -> list[str]:
    index = view_index(plan.house)
    power, panel = index.series("electrical"), index.cite("schedule.panel")
    return [
        "The building is shown in gray for location only.",
        "A dashed line joins the lights one switch controls; it is not a wire route.",
        f"Receptacles, panels and boxes: {power}." if power else "",
        f"Circuits: {panel}." if panel else "",
        "A switch named in the table and not drawn here is on another floor.",
    ]


LIGHTING = Trade("lighting", draw, points, build_lighting_plan)
