"""S-001's truss criteria: what every truss order is written against (decision 20).

No supplier's sealed drawing exists yet, so this is the order: loads, the drift on each truss,
bearings, chord force, deflection limits, uplift and reactions, and a floor order's own loads.
Two statuses print for each and never merge. **Structure under the trusses** is graded now, on
the specified reactions. **Truss design** is the supplier's, and open until it is quoted.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping
from typing import Any

from typehaus.emit.draw.hardware_marks import hardware_items
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import open_cell
from typehaus.emit.draw.opening_level import COMPASS_WORDS
from typehaus.emit.draw.roof_framing_level import RoofFrame, member_title, roof_frame, roof_marks
from typehaus.emit.draw.roof_framing_notes import mark_range, uplift_key
from typehaus.emit.draw.roof_framing_schedule import bears_on, rise_in_12
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.hardware_schedule import inch_marks
from typehaus.emit.draw.schedules.structural_criteria import CRITERIA
from typehaus.emit.draw.structural_common import truss_heel_note, truss_snow
from typehaus.emit.draw.structural_words import member_words, support_words
from typehaus.emit.draw.truss_lines import line_key, truss_line_marks
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.emit.draw.view_titles import roof_name, sentence
from typehaus.jurisdictions.plain_words import TRUSS_DESIGN
from typehaus.quantities import M_PER_FT
from typehaus.resolve.compass import facade_name
from typehaus.resolve.framing.truss_sticks import GABLE_STUD_SPACING_M
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_snow import flat_roof_snow_psf, roof_snow_thermal_factor

_TRUSS = "roof_truss"


def trussed_roofs(model: ResolvedModel) -> list:
    return [roof for roof in sorted(model.roofs, key=lambda r: r.tag)
            if any(m.category == _TRUSS for m in roof.members)
            and not any(m.category == "rafter" for m in roof.members)]


def truss_criteria_tables(model: ResolvedModel, preferences: object) -> list[ScheduleTable]:
    """Empty when the model has no trussed roof and no floor truss order."""
    out = []
    if roofs := trussed_roofs(model):
        ctx = _context(model, preferences)
        out.append(_load_table(ctx, model, roofs, preferences))
        out.append(_requirement_table(ctx, model, roofs, preferences))
    out += [_floor_table(model, floor) for floor in ordered_floor_trusses(model)]
    return out


def ordered_floor_trusses(model: ResolvedModel) -> list:
    """The floors framed with trusses the maker designs, by tag."""
    return [floor for floor in sorted(model.plan.elements_of_kind("FloorSystem"),
                                      key=lambda f: f.tag)
            if getattr(floor, "truss_order", None) is not None]


def _context(model: ResolvedModel, preferences: object) -> Any:
    from typehaus.engineering.context import EngineeringContext

    return EngineeringContext(plan=model.plan, model=model, preferences=preferences)


def _dead(model: ResolvedModel, roof: Any, preferences: object) -> tuple[float, float]:
    """``(top chord, bottom chord)`` dead load, psf."""
    rows = getattr(model.plan.by_tag(roof.tag), "specified_reactions", ()) or ()
    structural = getattr(preferences, "structural", None)
    return (float(getattr(structural, "roof_beam_dead_psf", None) or 0.0),
            max((r.bottom_chord_dead_psf or 0.0 for r in rows), default=0.0))


def _gravity(ctx: Any, model: ResolvedModel, roof: Any, preferences: object) -> dict[str, float]:
    """The largest gravity reaction at each end, lb, by truss."""
    from typehaus.engineering.truss_on_beam import half_span_ft, truss_widths

    snow = {t.key: t.total_psf for t in truss_snow(model, roof, preferences)}
    dead, half = sum(_dead(model, roof, preferences)), half_span_ft(ctx, roof)
    return {m.child_key: (snow.get(m.child_key, 0.0) + dead) * w * half
            for m, w in truss_widths(ctx, roof)}


def _load_table(ctx: Any, model: ResolvedModel, roofs: list, preferences: object,
                ) -> ScheduleTable:
    marks, snow = roof_marks(model, preferences)
    rows = []
    for roof in roofs:
        top, bottom = _dead(model, roof, preferences)
        gravity = _gravity(ctx, model, roof, preferences)
        grouped: dict[str, list] = {}
        for m in roof.members:
            if m.category == _TRUSS:
                grouped.setdefault(marks[roof.tag, m.child_key], []).append(m)
        for mark, members in sorted(grouped.items(), key=lambda i: int(i[0].lstrip("T"))):
            load = snow.get((roof.tag, members[0].child_key))
            rows.append((
                mark, roof_name(model, roof.tag), member_title(members[0]), str(len(members)),
                f"{top:g}", f"{bottom:g}", *((
                    f"{load.flat_psf:.0f}", f"{load.drift_psf:.1f}", f"{load.total_psf:.1f}",
                    f"{max(gravity.get(m.child_key, 0.0) for m in members):,.0f}")
                    if load else (open_cell(CRITERIA),) * 4)))
    return ScheduleTable(
        "ROOF TRUSS LOADS",
        ("MARK", "ROOF", "TRUSS", "QTY", "TOP CHORD DEAD PSF", "BOTTOM CHORD DEAD PSF",
         "FLAT-ROOF SNOW PSF", "DRIFT PSF", "DESIGN SNOW PSF", "MAX GRAVITY REACTION, EACH END LB"),
        tuple(rows),
        notes=("Marks are those of the roof framing plans. The reaction is top chord dead, bottom "
               "chord dead and design snow on the width each truss carries.",
               "The truss supplier also applies unbalanced snow, ASCE 7-16 Section 7.6.1, with "
               "the same factors."))


def _requirement_table(ctx: Any, model: ResolvedModel, roofs: list,
                       preferences: object) -> ScheduleTable:
    rows: list[Any] = []
    for roof in roofs:
        frame = roof_frame(model, [roof.tag], preferences)
        if len(roofs) > 1:
            rows.append(roof_name(model, roof.tag))
        rows += _requirements(ctx, model, roof, frame, preferences)
    return ScheduleTable("ROOF TRUSS REQUIREMENTS", ("ITEM", "REQUIREMENT"), tuple(rows))


def _requirements(ctx: Any, model: ResolvedModel, roof: Any, frame: RoofFrame,
                  preferences: object) -> list[tuple[str, str]]:
    from typehaus.resolve.roof_geometry import roof_structure_framing

    element = model.plan.by_tag(roof.tag)
    specified = tuple(getattr(element, "specified_reactions", ()) or ())
    trusses = [m for m in roof.members if m.category == _TRUSS]
    along = 0 if roof.ridge_direction == "x" else 1
    stations = sorted({round(m.p0[along], 4) for m in trusses})
    gaps = [b - a for a, b in zip(stations, stations[1:], strict=False)]
    spec = roof_structure_framing(model, roof)
    heel = (truss_heel_note(spec) if spec is not None else None) or "heel by the supplier"
    if heel == "STANDARD HEEL":
        heel += " at the outside face of bearing"
    rise, on = rise_in_12(roof), bears_on(model, frame, roof)
    on = on if on[1:2].isupper() else on[:1].lower() + on[1:]  # a mark keeps its capitals
    rows = [("Trusses", f"{len(trusses)}"
             + (f' at {statistics.median(gaps) / 0.0254:.0f}" o.c.' if gaps else "")
             + (f", slope {rise:.3g}:12" if rise is not None else "")
             + f", span {made_ft_in_m(trusses[0].length_m)} out to out, {heel.lower()}"
             + (f". Bear on {on}." if on else "."))]
    if any(m.truss is not None and m.truss.gable for m in trusses):
        rows.append(("Gable end trusses", f'Verticals at {GABLE_STUD_SPACING_M / 0.0254:.0f}" '
                     "o.c. from one bearing; the wall sheathing's edges nail to them"))
    rows += _dormers(model, roof, _dead(model, roof, preferences)[0],
                     lambda key: frame.marks[roof.tag, key])
    rows.append(("Wind exposure of the roof", "Open below: no walls under it" if all(
        getattr(model.plan.by_tag(t), "element_kind", "") == "Beam"
        for t in element.bearing_refs) else "Enclosed, on walls"))
    rows += _uplift(model, roof.tag, specified)
    rows += _chord_bearing(ctx, model, roof, element, frame, preferences)
    chord = _chord_force(ctx, roof.tag) if getattr(
        getattr(element, "diaphragm", None), "delivers_to", None) is not None else None
    if chord:
        rows.append(("Wind force in the top chord",
                     f"{chord:,.0f} lb along the first and last truss, added to gravity. Design "
                     "every truss for it, with the peak splice in tension."))
    deflection = next((r.deflection for r in specified if r.deflection), ())
    rows.append(("Deflection", ", ".join(deflection) or open_cell(TRUSS_DESIGN)))
    rows.append(("Structure under the trusses", _support_status(specified, frame)))
    rows.append(("Truss design", "Supplier's reactions are in this set and are checked against "
                 "these loads" if getattr(element, "published_reactions", ()) else
                 f"{open_cell(TRUSS_DESIGN)}: the supplier's sealed design is to be checked "
                 "against these loads"))
    return rows


def _support_status(specified: tuple, frame: RoofFrame) -> str:
    under = "Beams and posts" if frame.beams else "Walls"
    if specified and all(r.design_uplift_lb is not None and r.reduced_capacity_lb is not None
                         and r.design_uplift_lb <= r.reduced_capacity_lb for r in specified):
        return f"{under} and heel ties pass on these reactions"
    if specified and all(r.design_uplift_lb is not None and r.capacity_lb is not None
                         and r.design_uplift_lb <= r.capacity_lb for r in specified):
        return "Heel ties pass only if the heel condition above is confirmed"
    return (f"{open_cell(uplift_key(frame.roofs[0].tag), 'Open')}: the heel ties are not shown to "
            "carry the uplift")


def _uplift(model: ResolvedModel, roof_tag: str, specified: tuple) -> list[tuple[str, str]]:
    from typehaus.hardware.catalog import allowable_for_model

    marks = {item.part: item.mark for item in hardware_items(model)}
    out: dict[tuple[str, str], None] = {}
    for row in specified:
        who = "every truss" if row.member == "*" else row.member
        out["Net uplift", f"{row.uplift_lb:,.0f} lb at each heel, {who}"] = None
        if not row.capacity_lb:
            out["Heel tie", f"{row.connector or 'None named'}; its load: "
                f"{open_cell(uplift_key(roof_tag), 'none published')}"] = None
            continue
        allowable = allowable_for_model(row.connector or "", model.plan)
        nails = inch_marks(allowable.fasteners.split(" — ")[0].split(" (")[0]) if allowable else ""
        for part, mark in marks.items():
            nails = nails.replace(part, f"{mark} {part}") if len(part) > 4 else nails
        out["Heel tie", f"{marks.get(row.connector or '', '')} {row.connector}: "
            f"{row.capacity_lb:,.0f} lb in {row.truss_species or 'lumber the supplier names'}, "
            f"all truss nails landing "
            f"({row.uplift_lb / row.capacity_lb:.2f}); {nails}".strip()] = None
        if row.reduced_capacity_lb and row.design_uplift_lb:
            ratio = row.design_uplift_lb / row.reduced_capacity_lb
            out["Heel tie, three truss nails",
                f"{row.reduced_capacity_lb:,.0f} lb where only three nails land in a 2x4 chord "
                "(Simpson C-C-2021, p. 277, note 14), against "
                f"{row.design_uplift_lb:,.0f} lb design uplift ({ratio:.2f}): "
                + ("passes either way" if ratio <= 1.0 else
                   "passes only with all truss nails landing")] = None
        if row.heel_condition:
            text = row.heel_condition.split(" (not the")[0] + "".join(
                row.heel_condition.partition(")")[2:]) if " (not the" in row.heel_condition \
                else row.heel_condition
            out["Heel condition", sentence(text)] = None
    return list(out)


def _chord_force(ctx: Any, tag: str) -> float | None:
    """The chord force, whichever way it runs, off the roof's lateral record; once per model."""
    from typehaus.engineering import lateral_system

    records = memo(ctx.model, ("lateral", id(ctx.preferences)),
                   lambda: {r.key: r for r in lateral_system.compute(ctx)})
    return next((q.value for q in getattr(records.get(tag), "inputs", ())
                 if q.name in ("chord_force_x", "chord_force_y")), None)


def _chord_bearing(ctx: Any, model: ResolvedModel, roof: Any, element: Any, frame: RoofFrame,
                   preferences: object) -> list[tuple[str, str]]:
    """The truss's own bottom-chord bearing on its support: the supplier's check, said aloud."""
    from typehaus.engineering.truss_on_beam import beam_bearing

    peak = max(_gravity(ctx, model, roof, preferences).values(), default=0.0)
    out: dict[tuple[str, str], None] = {}
    for tag in element.bearing_refs:
        support = model.plan.by_tag(tag)
        found = beam_bearing(ctx, roof, support) if getattr(
            support, "element_kind", "") == "Beam" else None
        on = (f'on {found[0]:g}" x {found[1]:.1f}" of beam = '
              f"{peak / (found[0] * found[1]):.0f} psi" if found else "on the "
              + ("beam" if tag in frame.marks else support_words(model, tag, {}).lower()
                 .replace("bearing wall", "wall plate")))
        out["Chord bearing", f"Supplier checks the chord's crushing strength at {peak:,.0f} lb "
            f"{on}"] = None
    return list(out)


def _dormers(model: ResolvedModel, roof: Any, dead: float, mark_of: Any,
             ) -> list[tuple[str, str]]:
    """An overframed dormer is a top-chord load the supplier designs for: where, and how much."""
    ground = getattr(getattr(model.plan.project, "site", None), "ground_snow_load_psf", None)
    flat = flat_roof_snow_psf(float(ground), roof_snow_thermal_factor(model, roof)) \
        if ground else 0.0
    order = [m.child_key for m in roof.members if m.category == _TRUSS]
    out = []
    for item in getattr(model, "overframed_dormers", ()):
        if item.host_roof != roof.tag or not item.members:
            continue
        area_sf = item.plan_area_m2 / M_PER_FT ** 2
        at = sorted(order.index(k) + 1 for k in item.members if k in order)
        side = _side(model, (-1.0, 0.0) if roof.ridge_direction == "x" else (0.0, -1.0))
        which = (f"truss {at[0]}" if len(at) == 1 else f"trusses {at[0]} to {at[-1]}"
                 ) + f" from the {side} ({mark_range([mark_of(k) for k in item.members])})"
        out.append(("Dormer framed on the roof",
                    f"Stands on {which}. Its roof is {area_sf:.0f} sq ft at {dead:g} psf dead and "
                    f"{flat:.0f} psf snow, {area_sf * (dead + flat):,.0f} lb, on its side walls "
                    f"and valley plates. {item.wall_length_m / M_PER_FT:.1f} ft of side and front "
                    "wall add their own weight, which is not worked out here. Nail sole and valley "
                    "plates through the deck into the top chords. Cut one deck vent between two "
                    "top chords."))
    return out


def _side(model: ResolvedModel, way: tuple[float, float]) -> str:
    return COMPASS_WORDS[facade_name(way, model.plan.project.site)]


def _floor_table(model: ResolvedModel, floor: Any) -> ScheduleTable:
    from typehaus.emit.draw.element_places import element_places

    order, joists = floor.truss_order, floor.joists
    resolved = next((f for f in model.floors if f.tag == floor.tag), None)
    low, high = (b.inches for b in order.bearings)
    span_in = high - low
    spacing = joists.spacing.inches if joists.spacing is not None else None
    across = 1 if joists.direction == "x" else 0
    lines = sorted({round(m.p0[across] / 0.0254, 2) for m in (resolved.members if resolved else ())
                    if m.category == "joist"})
    side, near, far = (_side(model, way) for way in (
        ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)) if across
        else ((-1.0, 0.0), (0.0, -1.0), (0.0, 1.0))))
    sheet, mark = element_places(model).get(floor.tag, ("", ""))
    rows: list[Any] = [
        ("Trusses", f"{len(lines)} lines of {member_words(joists.member)}"
         + (f' at {spacing:g}" o.c.' if spacing else "")
         + f", {made_ft_in_m(span_in * 0.0254)} between bearing centers"),
        ("Loads", f"{order.live_psf:g} psf live and {order.dead_psf:g} psf dead"),
        *((("Deflection", ", ".join(order.deflection)),) if order.deflection else ())]
    uniform = 0.0
    if spacing:
        uniform = (order.live_psf + order.dead_psf) * spacing / 12.0 * span_in / 12.0 / 2.0
        rows.append(("Uniform reaction", f"{uniform:,.0f} lb a truss at each end"))
    peak = uniform
    by_line: dict[float, list[Any]] = {}
    for load in order.loads:
        by_line.setdefault(line_key(load), []).append(load)
    marks = truss_line_marks(model).get(floor.tag, {})
    alike: dict[str, int] = {}
    for line in by_line:
        alike[marks.get(line, "")] = alike.get(marks.get(line, ""), 0) + 1
    said: set[str] = set()
    for line, loads in sorted(by_line.items()):
        if (name := marks.get(line, "")) and name in said:
            continue
        said.add(name)
        at_low, at_high, parts = _line_reactions(loads, low, high)
        peak = max(peak, uniform + max(at_low, at_high))
        plies = max(load.plies for load in loads)
        rows.append(((name or f"{_nth(line, lines)} from the {side}")
                     + (f", {alike[name]} lines" if name and alike[name] > 1 else "")
                     + (", doubled" if plies > 1 else ""),
                     "; ".join(parts) + f" from the {near} bearing. Adds {at_low:,.0f} lb {near} "
                     f"and {at_high:,.0f} lb {far}" + (" to each ply" if plies > 1 else "")
                     + (f"; most {uniform + at_low:,.0f} lb {near}, {uniform + at_high:,.0f} lb "
                        f"{far}" if uniform else "")))
    rows += [("Supplier to note", text) for text in order.requests]
    rows.append(("Structure under the trusses",
                 (f"{'Passes' if peak <= order.max_reaction_lb else 'Does not pass'}: at most "
                  f"{peak:,.0f} lb against the maker's published {order.max_reaction_lb:,.0f} lb")
                 if order.max_reaction_lb else
                 "The maker publishes no maximum reaction. The bearing and its seat are checked in "
                 "the calculation package."))
    rows.append(("Truss design", f"{open_cell(TRUSS_DESIGN)}: the supplier's drawing is to carry "
                 "these loads"
                 + (" and confirm every doubled pair" if any(
                     load.plies > 1 for load in order.loads) else "")))
    where = f", {mark.upper()} ON {sheet}" if mark else ""
    return ScheduleTable(f"FLOOR TRUSS ORDER{where}", ("ITEM", "REQUIREMENT"), tuple(rows))


def _line_reactions(loads: list, low: float, high: float) -> tuple[float, float, list[str]]:
    """What the applied loads add to one ply at each end, and each load in words."""
    at_low = at_high = 0.0
    parts = []
    for load in loads:
        x0, x1 = load.x0.inches, load.x1.inches
        centre, each = (x0 + x1) / 2.0, load.load_lb / load.plies
        at_low += each * (high - centre) / (high - low)
        at_high += each * (centre - low) / (high - low)
        a, b = (made_ft_in_m((x - low) * 0.0254) for x in (x0, x1))
        parts.append(f"{load.load_lb:,.0f} lb " + (f"at {a}" if x0 == x1 else f"over {a} to {b}"))
    return at_low, at_high, parts


def _nth(line: float, lines: list[float]) -> str:
    """``7th line``: a line's place in the row of trusses, the nearest one."""
    if not lines:
        return "Line"
    n = min(range(len(lines)), key=lambda i: abs(lines[i] - line)) + 1
    ends: Mapping[int, str] = {1: "st", 2: "nd", 3: "rd"}
    return f"{n}{'th' if 10 < n % 100 < 14 else ends.get(n % 10, 'th')} line"
