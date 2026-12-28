"""S-100's notes, in sentences: bearing and frost, drainage, waterproofing, anchors, radon.

A note states what the model carries, keyed by the plan's marks. What it does not carry is in
``foundation_open_items``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from typehaus.checks.soil import governing_frost_depth_in
from typehaus.emit.draw.elevation_annotate import grade_datum
from typehaus.emit.draw.foundation_court_notes import court_notes
from typehaus.emit.draw.foundation_frost_notes import frost_notes
from typehaus.emit.draw.foundation_geometry import narrow_joints
from typehaus.emit.draw.foundation_holds import cast_holds, holds_on
from typehaus.emit.draw.foundation_locations import corner_words
from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    drain_kind,
    footing_steps,
    foundation_marks,
    mark_list,
    walls_text,
)
from typehaus.emit.draw.foundation_open_items import (
    _water_control_layers,
    _within_the_building,
    waterproofing_verdict,
)
from typehaus.emit.draw.foundation_reinforcement import (
    SLAB_BASE,
    electrode_footings,
    fiber_only_curbs,
    fiber_only_slabs,
)
from typehaus.emit.draw.foundation_schedule import (
    _layer_thickness,
    _material_words,
    slab_use,
    under_slab_text,
)
from typehaus.emit.draw.open_items import open_cell
from typehaus.emit.draw.place import by_rule, drawn_place, house_preferences
from typehaus.emit.draw.structural_common import elevation_text
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.resolve.foundation_walls import foundation_walls
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.jurisdictions import JurisdictionProfile


_NO_FEET = "0'-"
#: Greatest control-joint spacing, in slab thicknesses.
_JOINT_SPACING = 30.0
#: A radon outlet this near its 10 ft limit is told to the installer (12").
_TIGHT_EXHAUST_M = 12 * 0.0254


def foundation_general_notes(model: ResolvedModel,
                             profile: JurisdictionProfile | None = None) -> list[str]:
    """The numbered notes: the frost depth is the one the cover sheet names."""
    marks = foundation_marks(model)
    notes = [_datum_note(model)]
    frost_in = governing_frost_depth_in(model.plan, profile)
    if profile is not None and frost_in is not None:
        notes.append(f"Bear every footing at least {frost_in:.0f}\" below the lowest "
                     f"adjacent finished grade (IRC R403.1.4.1, {profile.edition}).")
        notes.extend(frost_notes(model, frost_in, marks)[0])
    if steps := footing_steps(model):
        corner = corner_words(model, [at for *_solids, at in steps])
        notes.append("Step footings where the plan shows a step, at the distance given there from "
                     f"{corner}. Both elevations are footing bottoms.")
    notes.extend(_narrow_joint_notes(model, marks))
    notes.extend(_fiber_notes(model, marks))
    notes.extend(_joint_notes(model, marks))
    notes.extend(_bed_placement_notes(model, marks))
    notes.extend(_drainage_notes(model))
    notes.extend(_waterproofing_notes(model, marks))
    notes.extend(court_notes(model))
    if holds := cast_holds(model):
        what = " and ".join(word for word, found in (
            ("straps", any(not h.carries for h in holds)),
            ("anchor bolts", any(h.carries for h in holds))) if found)
        notes.append(f"Set the hold-down {what} marked HD before the wall is poured, where "
                     f"HOLD-DOWNS CAST IN THE CONCRETE gives them{holds_on(model)}.")
    electrodes = electrode_footings(model)
    if electrodes:
        on = mark_list({marks.footing[tag] for tag, _bar in electrodes if tag in marks.footing})
        sizes = ", ".join(sorted({f"#{bar.bar}" for _tag, bar in electrodes}))
        notes.append(f"Concrete-encased grounding electrode: {sizes} bar in footing {on} where "
                     "shown (NEC 250.52(A)(3)).")
    return notes


def _datum_note(model: ResolvedModel) -> str:
    zero = next((s.tag for s in model.plan.storeys if abs(s.elevation.meters) < 1e-6), None)
    base = (f"the {zero.replace('-', ' ')} floor level" if zero is not None
            else "the project datum")
    return (f"Elevations (EL.) are in feet and inches from {base}, 0'-0\". Design finished "
            f"grade is {elevation_text(grade_datum(model))}.")


def _narrow_joint_notes(model: ResolvedModel, marks: FoundationMarks) -> list[str]:
    """A gap between two foundations too narrow for the dimension strings."""
    return [f"Stop {walls_text({marks.wall[tag] for tag in joint.walls})} "
            f"{made_ft_in_m(joint.gap).removeprefix(_NO_FEET)} clear of the concrete face of "
            f"{walls_text({marks.wall[tag] for tag in joint.against})}."
            for joint in narrow_joints(model)]


def _fiber_notes(model: ResolvedModel, marks: FoundationMarks) -> list[str]:
    """The pours whose fiber is the whole answer: no mesh, no bar."""
    slabs = mark_list({marks.slab[tag] for tag in fiber_only_slabs(model)})
    curbs = {marks.wall[tag] for tag in fiber_only_curbs(model)}
    notes = []
    if slabs:
        notes.append(f"Slabs {slabs}: fiber in the mix at the dose scheduled controls cracking. "
                     "No mesh or bars.")
    if curbs:
        notes.append(f"W{walls_text(curbs)[1:]}: low curb, no earth held back. Plain concrete "
                     "with fiber, no bars.")
    return notes


def _joint_notes(model: ResolvedModel, marks: FoundationMarks) -> list[str]:
    """Control joints are the crew's layout, inside limits; steps and equipment pads are small."""
    from typehaus.engineering.context import EngineeringContext
    from typehaus.engineering.thermal_break import strut_slab

    slabs = [slab for slab in slabs_on_grade(model)
             if slab_use(model, slab) not in ("Step", "Equipment pad")]
    if not slabs:
        return []
    most = min(slab.z1_m - slab.z0_m for slab in slabs) * _JOINT_SPACING
    notes = [f"Control joints in slabs {mark_list(marks.slab[s.tag] for s in slabs)}: contractor's "
             f"layout. Space them no more than {made_ft_in_m(most)} apart in near-square panels, "
             "and start one at each inside corner. Cut one quarter of the slab's depth."]
    strut = strut_slab(EngineeringContext(plan=model.plan, model=model,
                                          preferences=house_preferences(model)))
    if strut in marks.slab:
        notes.append(f"Slab {marks.slab[strut]} carries the retaining walls' thrust from edge to "
                     "edge. Cut no joint in it deeper than one quarter, and put no full-depth or "
                     "filled joint across it.")
    return notes


def _bed_placement_notes(model: ResolvedModel, marks: FoundationMarks) -> list[str]:
    """How the stone goes in, as the house states it, once per method."""
    said: dict[str, set[str]] = {}
    for bed in model.footing_beddings:
        text = getattr(model.plan.by_tag(bed.tag), "placement", None)
        if text:
            said.setdefault(text, set()).add(marks.bed[bed.tag])
    return [f"Footing bed {mark_list(on)}: {text}" for text, on in said.items()]


def _drainage_notes(model: ResolvedModel) -> list[str]:
    beds = [bed for bed in model.footing_beddings if bed.drain_tile]
    notes = []
    if beds:
        kinds = {drain_kind(model, bed) for bed in beds}
        to = " and ".join(words for kind, words in (
            ("sump", "the sump"), ("bed", "the adjoining stone bed"),
            ("soakaway", "its own soakaway course"), ("daylight", "daylight")) if kind in kinds)
        notes.append("Run perforated drain tile in the footing beds as shown"
                     + (f", draining to {to}." if to else "; no outlet is stated."))
    if any(bed.stone_z0_m < bed.z0_m for bed in model.footing_beddings):
        notes.append("A soakaway course floods. It is not part of the frost-protected section.")
    return notes


def _waterproofing_notes(model: ResolvedModel, marks: FoundationMarks) -> list[str]:
    """Each product, and its walls; which wall needs none is the place's own rule to say."""
    rule = drawn_place(model).rules.waterproofing
    needs, failing = waterproofing_verdict(model)
    if needs is None:
        return []
    by_product: dict[str, set[str]] = {}
    spared: set[str] = set()
    for wall in foundation_walls(model):
        assembly = model.plan.library.resolve_assembly(wall.assembly)
        layers = _water_control_layers(assembly) if assembly is not None else []
        if not layers and wall.tag not in needs:
            spared.add(marks.wall[wall.tag])
        for layer in layers[:1] if wall.tag not in failing else ():
            by_product.setdefault(
                f"{_layer_thickness(layer)} {_material_words(model, layer.material_ref).lower()}",
                set()).add(marks.wall[wall.tag])
    return [f"Waterproof the earth face of {walls_text(walls)} from the top of footing to "
            f"finished grade: {product}{by_rule(rule)}."
            for product, walls in sorted(by_product.items())] + (
        [f"No waterproofing is needed on {walls_text(spared)}: no earth is held back there from an "
         f"interior space below grade{by_rule(rule)}."] if rule and spared and needs else [])


# --- radon ------------------------------------------------------------------------------


def radon_control_notes(model: ResolvedModel) -> list[str]:
    """Passive soil-gas control: what the model carries, then the rules it does not record, each
    with its part (docs/code-notes/mn-irc-2018-cape-paraphrase.md). The parts are the state's
    (``LocalRules.radon``): elsewhere only what is drawn prints, and nothing where none is."""
    from typehaus.model.enums import PipeSystem
    from typehaus.model.mep import Sump, VentRun

    sumps = [e for e in model.plan.all_elements() if isinstance(e, Sump) and e.radon_vent]
    risers = [e for e in model.plan.all_elements()
              if isinstance(e, VentRun) and PipeSystem.RADON in e.systems]
    rule = drawn_place(model).rules.radon
    if not rule and not sumps and not risers:
        return []
    marks = foundation_marks(model)
    notes = _soil_gas_course_notes(model, marks)
    tiled = {bed.tag for bed in model.footing_beddings if bed.drain_tile}
    for sump in sorted(sumps, key=lambda s: s.tag):
        fed = any(tag in tiled for tag in sump.inlet_refs)
        notes.append(f"Collect soil gas at the {sump.diameter.inches:.0f}\" sump with "
                     f"{'a sealed' if sump.sealed_cover else 'an unsealed'} cover"
                     + (", connected to the interior footing drain tile" if fed else "")
                     + ". The vent starts at the cover.")
    tied = any(tag in tiled for sump in sumps for tag in sump.inlet_refs)
    teed = sorted({marks.slab[r.tee_under_slab] for r in risers
                   if r.tee_under_slab in marks.slab})
    if teed:
        notes.append("Start the radon vent at a tee in the gas-permeable layer under slab "
                     + ', '.join(teed)
                     + (", with at least 10 ft of perforated pipe (subpart 3)." if rule else "."))
    elif rule and not sumps:
        notes.append("No sealed soil-gas collection point is specified.")
    notes.extend(_radon_riser_notes(model, risers, rule))
    if not rule:
        return notes
    notes.append("Gas-permeable layer: at least 4\" of clean aggregate that passes a 2\" sieve and "
                 "stays on a 1/4\" sieve (part 1303.2401).")
    notes.append("Lay the membrane over the whole floor, with laps and patches of at least 12\" "
                 "(part 1303.2402, subpart 2).")
    if not tied and not teed:
        notes.append("Start the vent at a tee with at least 10 ft of perforated pipe, or tie it to "
                     "interior drain tile (subpart 3).")
    notes.append("Seal the floor's joints and penetrations (subpart 4). Label the vent at each "
                 "story (subpart 5).")
    return notes


def _soil_gas_course_notes(model: ResolvedModel, marks: FoundationMarks) -> list[str]:
    lines = []
    for slab in slabs_on_grade(model):
        if not _within_the_building(model, slab):
            continue
        stack = under_slab_text(model, slab)
        mark = marks.slab[slab.tag]
        lines.append(f"Under slab {mark}, top first: {stack}." if stack else
                     f"Under slab {mark}, gas-permeable course and membrane: "
                     f"{open_cell(SLAB_BASE, 'none specified')}.")
    return lines


def _over_roof(model: ResolvedModel, riser: Any) -> str:
    from typehaus.resolve.vent_termination import derived_termination_elevation, roof_beside

    beside = (roof_beside(model, riser) if riser.roof_termination_elevation is not None
              and derived_termination_elevation(model, riser) is None else None)
    if beside is None:
        return '12"'
    return made_ft_in_m(int((riser.roof_termination_elevation.meters - beside[1]) / 0.0254)
                       * 0.0254)


def _exhaust_distance_note(model: ResolvedModel, riser: Any) -> list[str]:
    """The tight one to hold on site: the open end's tape to the nearest window or door."""
    from typehaus.checks.code.residential.radon import (
        MIN_OPENING_SEPARATION,
        nearest_opening_to_exhaust,
    )
    from typehaus.emit.draw.plan_marks import opening_type_marks

    near = nearest_opening_to_exhaust(model, riser)
    spare = near[1] - MIN_OPENING_SEPARATION.meters if near is not None else None
    if spare is None or not 0.0 <= spare < _TIGHT_EXHAUST_M:
        return []
    opening = next(o for o in model.openings if o.tag == near[0])
    name = f"{'door' if opening.is_door else 'window'} {opening_type_marks(model)[near[0]]}"
    drawn = made_ft_in_m(int(near[1] / 0.0254) * 0.0254)
    return [f"Radon vent: keep the open end at least "
            f"{made_ft_in_m(MIN_OPENING_SEPARATION.meters)} from the opening of {name}, "
            f"the nearest (not from its trim), taped straight. It is drawn at {drawn}, so adjust "
            f"only away from {name}."]


def _radon_riser_notes(model: ResolvedModel, risers: list[Any], rule: str) -> list[str]:
    """The vent, its future fan's space (subpart 5.D) and its power (subpart 6), read off the
    rules ``code.MN_1303_2402_radon`` grades."""
    from typehaus.checks.code.residential.radon_fan import (
        FAN_SPACE_DIAMETER,
        FAN_SPACE_LENGTH,
        fan_space,
    )
    from typehaus.emit.draw.roof_sheet import vent_ends

    if not risers and not rule:
        return []
    if not risers:
        from typehaus.emit.draw.schedules.energy_items import RADON

        return [f"{open_cell(RADON, 'Open')}: no radon vent is specified."]
    circuits = {c.tag: c for c in model.plan.library.circuits}
    lines = []
    # The pipe's own top, as the roof plan prints it: a bundle's center clears the roof lower.
    tops = {run: top for _at, system, top, run in vent_ends(model) if system == "radon"}
    for riser in sorted(risers, key=lambda r: r.tag):
        top = tops.get(riser.tag)
        lines.append(f"Run a {riser.diameter_of('radon').inches:.0f}\" radon vent to "
                     + (f"EL. {elevation_text(top)}, "
                        if top is not None else "") + f"{_over_roof(model, riser)} above the "
                     "roof.")
        if rule:
            lines.extend(_exhaust_distance_note(model, riser))
        window = fan_space(model, riser) if rule else None
        if window is not None:
            lines.append(f"Keep a {FAN_SPACE_DIAMETER.inches:.0f}\" diameter × "
                         f"{FAN_SPACE_LENGTH.inches / 12:.0f} ft space clear on the vent for a "
                         f"future fan, EL. {elevation_text(window[0])} to "
                         f"{elevation_text(window[1])} (subpart 5).")
        box = model.plan.by_tag(riser.fan_power_ref) if riser.fan_power_ref else None
        circuit = circuits.get(getattr(box, "circuit", None) or "")
        if box is None or circuit is None:
            if rule:
                lines.append("No powered box is specified for a future fan.")
        else:
            storey = next((s.tag for s in model.plan.storeys
                           if any(e.tag == box.tag for e in model.plan.storey_elements(s.tag))),
                          "")
            slot = f", panel circuit {circuit.slot}" if getattr(circuit, "slot", None) else ""
            where = f" on the {storey.replace('-', ' ')} level" if storey else ""
            lines.append(f"Provide a powered box{where} for the future fan{slot}"
                         + (" (subpart 6)." if rule else "."))
    return lines
