"""``engineering/veneer_beam`` against ``notes/sunken_garden_veneer_beam.md`` §6j.

Since 2026-11-04 catlin keys no ``veneer_beam`` item: W-SG-BRKBM is bedded on stone
(``FB-SG-BRKBM``, §6k) and a bedded wall is a footing, not a span. The kind stays for a true
spanning beam, so §6j stays its oracle on a SYNTHETIC catlin: the beam unbedded, its ±1/4"
``bearing_tolerance`` authored again, and the wythe 0.06" further off the beam's north face,
where §6j measured it (the backup's membrane; e 4.1275"). Every other input is catlin's own.
§6j: 11'-0" between the toe faces, design span 12.172', wythe 268.86 plf, Tu under φT_th.
The pure-arithmetic test at the end still runs the old 19.5' inputs (a function check).
"""

from __future__ import annotations

import pytest

from typehaus.engineering import Status
from typehaus.engineering.item import Scope
from typehaus.engineering.registry import EngineeringContext
from typehaus.engineering.retaining_basis import bar_count_for_roles, bar_for_roles
from typehaus.engineering.retaining_court.veneer_beam import (
    deflection_after_attachment,
    torsion_design,
)
from typehaus.engineering.veneer_beam import (
    _one,
    enumerate_veneer_beams,
    veneer_beams,
)
from typehaus.engineering.veneer_beam_anchorage import confining_tie_area, hooked_anchorage
from typehaus.model import EndRestraint, HookConfinement
from typehaus.quantities import inch


#: How far §6j's wythe stood off the beam's concrete north face: the 0.06" membrane.
_SECTION_6J_OFFSET_IN = 0.06


def _section_6j_model(model):
    """catlin's resolved model with W-B-BRICK moved 0.06" south, where §6j measured it."""
    import dataclasses

    dy = -_SECTION_6J_OFFSET_IN * 0.0254

    def moved(wall):
        return dataclasses.replace(wall, layers=[
            dataclasses.replace(ly, polygon=[(x, y + dy) for x, y in ly.polygon])
            for ly in wall.layers])

    return dataclasses.replace(model, walls=[moved(w) if w.tag == "W-B-BRICK" else w
                                             for w in model.walls])


def _section_6j(ctx):
    beam, carried = veneer_beams(ctx, bedded=True)[0]
    return beam.model_copy(update={"bearing_tolerance": inch(0.25)}), carried


@pytest.fixture(scope="module")
def record(catlin_brick_plan, catlin_brick_model_ro):
    ctx = EngineeringContext(plan=catlin_brick_plan, model=_section_6j_model(catlin_brick_model_ro))
    beam, carried = _section_6j(ctx)
    return ctx, _one(ctx, beam, carried)


def _state(record, name):
    return next(s for s in record.limit_states if s.name.startswith(name))


def test_a_bedded_beam_is_a_footing_not_an_item(record) -> None:
    """catlin's W-SG-BRKBM carries W-B-BRICK, and FB-SG-BRKBM beds it: no item (§6k)."""
    ctx, _ = record
    assert enumerate_veneer_beams(ctx) == []
    ((beam, carried),) = veneer_beams(ctx, bedded=True)
    assert beam.tag == "W-SG-BRKBM" and [w.tag for w in carried] == ["W-B-BRICK"]


def test_inputs_are_the_concrete_layer_and_the_drawn_wythe(record) -> None:
    """§6j: 12" of concrete (not the 14" assembly), 11'-0" clear between the toe faces with
    3'-6" of bearing on each, and the wythe at 268.86 plf. Two #5 bottom, two #4 top."""
    _, rec = record
    inputs = {q.name: q.value for q in rec.inputs}
    assert inputs["section_width"] == pytest.approx(12.0)
    assert inputs["section_depth"] == pytest.approx(17.75)
    assert inputs["clear_span"] == pytest.approx(11.0)
    assert inputs["bearing"] == pytest.approx(42.0)
    assert inputs["wythe_load"] == pytest.approx(268.86, abs=0.01)
    assert inputs["self_weight"] == pytest.approx(221.875)
    # 4.1275" modelled + the authored 1/4" bearing tolerance (2026-10-11, note §6j)
    assert inputs["eccentricity"] == pytest.approx(4.3775, abs=1e-3)
    assert inputs["bearing_tolerance"] == pytest.approx(0.25)
    assert (inputs["bottom_bars"], inputs["top_bars"]) == (2.0, 2.0)
    assert inputs["end_fixity"] == 0.0
    assert rec.scope is Scope.SCREENING
    assert any(n.startswith("SPAN: 11.00' clear between FT-SG-W1 and FT-SG-E1") for n in rec.notes)


def test_the_court_study_reads_the_span_this_record_grades(record, monkeypatch) -> None:
    from typehaus.engineering import veneer_beam
    from typehaus.engineering.retaining_court.model_inputs import _veneer_span_ft

    ctx, rec = record
    assert _veneer_span_ft(ctx, "W-SG-BRKBM") is None  # bedded: it spans nothing (§6k)
    monkeypatch.setattr(veneer_beam, "compute", lambda _ctx: [rec])
    assert _veneer_span_ft(ctx, "W-SG-BRKBM") == pytest.approx(11.0)


def test_strength_rows_reproduce_the_hand_pass(record) -> None:
    """§6j at U = 1.4D on L = min(11 + d, 11 + 3.5) = 12.172' (d 14.0625 at 3" cover):
    Mu 12,723; Vu 4,181; As,req 0.2234 so §9.6.1.3's 4/3 is 0.2979, under §9.6.1.2's 0.597;
    φMn 38,217 on 2 #5."""
    _, rec = record
    flex = _state(rec, "flexure")
    assert flex.demand == pytest.approx(12723, abs=1)
    assert flex.capacity == pytest.approx(38217, abs=1)
    minimum = _state(rec, "minimum flexural steel")
    assert minimum.demand == pytest.approx(0.2979, abs=1e-4)
    assert "§9.6.1.3" in minimum.citation and minimum.ok
    shear = _state(rec, "one-way shear")
    assert shear.demand == pytest.approx(4181.2, abs=1)
    assert shear.capacity == pytest.approx(17899, abs=1)


def test_torsion_is_below_the_threshold_and_its_detailing_is_not_owed(record) -> None:
    """§6j: Tu 1.4 × 268.86 × ((4.1275 + 0.25)/12) × 12.172/2 = 835.7 ft-lb against φT_th
    842.5, d/c 0.992 at the drawn ±1/4" bearing tolerance — §22.7.4.1 lets it be neglected,
    so no hoop, side-bar or Al rows exist and Vu 4,181 is under §9.6.3.1's 8,949 Av,min trigger."""
    _, rec = record
    tors = _state(rec, "torsion below the §22.7.4.1 threshold")
    assert tors.demand == pytest.approx(835.7, abs=0.1)
    assert tors.capacity == pytest.approx(842.5, abs=0.1)
    assert tors.ratio == pytest.approx(0.992, abs=1e-3)
    trigger = _state(rec, "shear below the Av,min trigger")
    assert trigger.capacity == pytest.approx(8949.3, abs=0.5) and trigger.ok
    names = {s.name for s in rec.limit_states}
    for gone in ("closed hoop spacing", "torsion transverse steel, equilibrium (one leg)",
                 "longitudinal steel, flexure + torsion", "closed hoop hook angle"):
        assert gone not in names, gone
    assert rec.status is Status.OK and not rec.missing


def test_deflection_is_two_rows_and_tms_l_over_600_is_the_strict_one(record) -> None:
    """§6j: uncracked (Ma 9,088 < ⅔Mcr), Δ after attachment 0.02512" on 146.06" — ℓ/600
    0.103, ℓ/480 0.083, with no fixity claimed."""
    _, rec = record
    tms = _state(rec, "deflection after the wythe is attached, TMS")
    assert tms.demand == pytest.approx(0.02512, abs=1e-5)
    assert tms.capacity == pytest.approx(0.2434, abs=1e-4)
    assert tms.ratio == pytest.approx(0.103, abs=1e-3)
    assert "TMS 402-22 §13.1.2.3" in tms.citation
    aci = _state(rec, "deflection after the wythe is attached, ACI")
    assert aci.ratio == pytest.approx(0.083, abs=1e-3)
    assert not any("SERVICEABILITY ONLY" in note for note in rec.notes)
    assert not [s for s in rec.limit_states if "end moment into" in s.name]


def test_the_bottom_row_reaches_its_support_through_the_toe_dowels(record) -> None:
    """§6j: §9.7.3.8.1 — ⅓ of 2 #5 (0.207 in²) into the support, on 2 #5 dowels 12" into
    each toe; class B lap 27.58" in the 30" projection. The top row is hangers, ungraded."""
    _, rec = record
    for footing in ("FT-SG-W1", "FT-SG-E1"):
        into = _state(rec, f"positive steel into the support at {footing}")
        assert (into.demand, into.capacity) == (pytest.approx(0.2067, abs=1e-4),
                                                pytest.approx(0.62))
        ext = _state(rec, f"dowel extension into {footing}")
        assert (ext.demand, ext.capacity) == (6.0, pytest.approx(12.0))
        lap = _state(rec, f"dowel lap of bottom-y past the {footing} joint")
        assert (lap.demand, lap.capacity) == (pytest.approx(27.58, abs=0.01),
                                              pytest.approx(30.0))
    assert not [s for s in rec.limit_states if s.name.startswith("hooked development")]
    assert any("straight hangers" in n for n in rec.notes)


def test_without_the_toe_bearing_the_light_cage_would_not_do(record) -> None:
    """Take FT-SG-W1/E1 out of the model and the beam spans 17'-0" wall to wall again: Tu
    goes back above φT_th, the torsion rows return, and the #3 @ 12" cage fails §9.7.6.3.3.
    The bearing is what the light steel rests on, so it is checked, never assumed."""
    import dataclasses

    ctx, _ = record
    model = dataclasses.replace(ctx.model, solids=[
        s for s in ctx.model.solids if s.tag not in ("FT-SG-W1", "FT-SG-E1")])
    bare = EngineeringContext(plan=ctx.plan, model=model)
    beam, carried = _section_6j(bare)
    rec = _one(bare, beam, carried)
    assert {q.name: q.value for q in rec.inputs}["clear_span"] == pytest.approx(17.0)
    hoops = _state(rec, "closed hoop spacing")
    assert not hoops.ok
    assert rec.status is not Status.OK


def test_an_authored_fixity_still_buys_no_strength(record) -> None:
    """§6f's machinery survives the re-base: author an `end_restraint` and the joint rows
    appear, while every strength row is identical with and without it."""
    ctx, rec = record
    beam, carried = _section_6j(ctx)
    credited = _one(ctx, beam.model_copy(update={"end_restraint": EndRestraint(
        fixity=0.25, elastic_fixity=0.487, effective_width=inch(36.0), source="§6f")}),
        carried)
    assert [s for s in credited.limit_states if "end moment into" in s.name]
    for name in ("flexure, simple span", "minimum flexural steel", "one-way shear",
                 "torsion below the §22.7.4.1 threshold"):
        a, b = _state(rec, name), _state(credited, name)
        assert (a.demand, a.capacity) == (b.demand, b.capacity), name


def test_end_restraint_round_trips() -> None:
    restraint = EndRestraint(fixity=0.25, elastic_fixity=0.514,
                             effective_width=inch(36.0), source="§6f")
    again = EndRestraint.model_validate(restraint.model_dump())
    assert again == restraint
    assert EndRestraint(fixity=0.0).elastic_fixity is None


def test_tie_credit_follows_section_25_4_3_3() -> None:
    """Two #4 perpendicular ties @ 5" count (Ath 0.80); one tie, or 5.25" apart, count nothing."""
    ties = HookConfinement(bar=4, count=2, spacing=inch(5.0), legs=2, orientation="perpendicular")
    assert confining_tie_area(ties, hooked_bar=5, ldh_in=7.11) == (pytest.approx(0.80), [])
    one = ties.model_copy(update={"count": 1})
    wide = ties.model_copy(update={"spacing": inch(5.25)})
    assert confining_tie_area(one, hooked_bar=5, ldh_in=7.11)[0] == 0.0
    assert confining_tie_area(wide, hooked_bar=5, ldh_in=7.11)[0] == 0.0
    assert confining_tie_area(None, hooked_bar=5, ldh_in=7.11)[0] == 0.0
    ldh, _s, psi_r_one, _c = hooked_anchorage(
        bar=5, count=3, width_in=12.0, cover_in=2.0, hoop_diameter_in=0.375,
        side_cover_in=6.19, fc_psi=5000.0, tie_area_in2=0.371)
    assert not psi_r_one and ldh == pytest.approx(11.38, abs=0.01)


def test_hooked_anchorage_reproduces_section_6e() -> None:
    """ψr 1.6 at 3.31" spacing → 11.38"; spread past 6db (ψr 1.0) → 7.11" (§6e, §6b)."""
    ldh, spacing, spaced, covered = hooked_anchorage(
        bar=5, count=3, width_in=12.0, cover_in=2.0, hoop_diameter_in=0.375,
        side_cover_in=6.19, fc_psi=5000.0)
    assert spacing == pytest.approx(3.3125)
    assert (spaced, covered) == (False, True)
    assert ldh == pytest.approx(11.38, abs=0.01)
    ldh, _s, spaced, _c = hooked_anchorage(
        bar=5, count=2, width_in=12.0, cover_in=2.0, hoop_diameter_in=0.375,
        side_cover_in=6.19, fc_psi=5000.0)
    assert spaced and ldh == pytest.approx(7.11, abs=0.01)


def test_the_soft_joint_gap_is_named_with_its_geometry(record) -> None:
    _, rec = record
    note = next(n for n in rec.notes if n.startswith("SOFT JOINTS"))
    # Both ends 1/2" since 2026-11-04 (§6k): BIA TN 18A's sealant joint at each.
    assert "0.50\" clear of W-SG-W1" in note and "0.50\" clear of W-SG-E1" in note


def test_pure_arithmetic_matches_the_note_without_the_model() -> None:
    tors = torsion_design(tu_ftlb=1337.854, vu_lb=6918.18, width_in=12.0, depth_in=17.75,
                          d_in=15.0625, cover_in=2.0, hoop_diameter_in=0.375,
                          hoop_leg_area_in2=0.11, hoop_spacing_in=5.0, fc_psi=5000.0)
    assert tors.ph_in == pytest.approx(42.0)
    assert tors.al_required_in2 == pytest.approx(1.0451, abs=1e-4)
    kwargs = dict(span_ft=19.5, service_plf=506.826, self_plf=221.875, width_in=12.0,
                  depth_in=17.75, d_in=15.0625, tension_in2=0.93, compression_in2=0.93,
                  fc_psi=5000.0)
    defl = deflection_after_attachment(**kwargs)
    assert defl.cracked_inertia_in4 == pytest.approx(1065.8, abs=0.1)
    assert defl.effective_inertia_in4 == pytest.approx(2052.5, abs=0.1)
    assert defl.long_term_factor == pytest.approx(1.5908, abs=1e-4)
    assert defl.after_attachment_in == pytest.approx(0.4844, abs=1e-4)

    # ** α = 0 IS BIT-IDENTICAL TO THE SIMPLE SPAN, and this is an EXACT comparison. **
    # The hex float is the value the engine produced before `end_fixity` existed; the
    # `5 − 4α` shape factor is exactly 5.0 there, and §24.2.3.6's 0.70/0.30 average is NOT
    # taken at α = 0 (it is written for a member continuous at both ends). A credit that
    # restates the uncredited row is a credit nobody can check.
    assert defl.after_attachment_in == float.fromhex("0x1.effbefd575c56p-2")
    assert deflection_after_attachment(**kwargs, end_fixity=0.0).after_attachment_in == (
        defl.after_attachment_in)

    # §6f's claimed row, worked by hand: Ie,mid 3,463.1, Ie,end 5,592.4 (uncracked),
    # Ie,avg 4,101.9, Δ after attachment 0.18109".
    fixed = deflection_after_attachment(**kwargs, end_fixity=0.25)
    assert fixed.effective_inertia_end_in4 == pytest.approx(5592.4, abs=0.1)
    assert fixed.effective_inertia_in4 == pytest.approx(4101.9, abs=0.1)
    mid = (fixed.effective_inertia_in4 - 0.30 * fixed.effective_inertia_end_in4) / 0.70
    assert mid == pytest.approx(3463.1, abs=0.1)
    assert fixed.after_attachment_in == pytest.approx(0.18109, abs=1e-5)
    assert fixed.negative_moment_ftlb == pytest.approx(4015.0, abs=0.1)
    assert (fixed.limit_600_in, fixed.limit_480_in) == (pytest.approx(0.390),
                                                        pytest.approx(0.4875))
    # 0.514 elastic, and the α where the beam would read uncracked at service — the claim
    # sits below it, so no part of the credit rests on staying uncracked.
    elastic = deflection_after_attachment(**kwargs, end_fixity=0.514)
    assert elastic.after_attachment_in == pytest.approx(0.0927, abs=1e-4)
    assert elastic.effective_inertia_in4 == pytest.approx(5592.4, abs=0.1)


def test_the_count_accessor_leaves_the_spacing_accessor_refusing_counts(catlin_brick_plan) -> None:
    beam = catlin_brick_plan.by_tag("W-SG-BRKBM")
    assert bar_for_roles(beam.reinforcement, ("bottom-y",)) is None
    assert bar_count_for_roles(beam.reinforcement, ("bottom-y",)) == (5, 2, 1)
    assert bar_count_for_roles(beam.reinforcement, ("horizontal",)) is None


def test_the_cage_is_laid_to_its_two_placements(catlin_brick_model_ro) -> None:
    """§6j, as laid (2026-10-11): no tie enters the FT-SG-W1/E1 toes poured a placement
    earlier; each dowel laps BESIDE its bottom bar (contact, one db inboard), never on its
    centreline; and the authored 12" + 30" dowel is what is laid, not the 27.58" minimum."""
    m = catlin_brick_model_ro
    bars = next(s for s in m.rebar if s.host_tag == "W-SG-BRKBM").bars
    toes = [s for s in m.solids if s.tag in ("FT-SG-W1", "FT-SG-E1")]
    xs = sorted(x for s in toes for x in (min(p[0] for p in s.outline),
                                         max(p[0] for p in s.outline)))
    w_face, e_face = xs[1], xs[2]  # the two inner toe faces, 11'-0" apart
    assert (e_face - w_face) / 0.3048 == pytest.approx(11.0, abs=0.01)
    ties = [b for b in bars if b.role == "ties"]
    assert len(ties) == 12
    for b in ties:
        assert all(w_face < p[0] < e_face for p in b.path)
    dowels = [b for b in bars if b.role == "dowels"]
    bottom = [b for b in bars if b.role == "bottom-y"]
    assert len(dowels) == 4 and len(bottom) == 2
    for d in dowels:
        assert d.placed_length_m / 0.0254 == pytest.approx(12.0, abs=0.01)
        assert d.lap_length_m / 0.0254 == pytest.approx(30.0, abs=0.01)
        gaps = [abs(d.path[0][1] - b.path[0][1]) / 0.0254 for b in bottom]
        assert min(gaps) == pytest.approx(0.625, abs=0.001)  # one #5 diameter: contact
