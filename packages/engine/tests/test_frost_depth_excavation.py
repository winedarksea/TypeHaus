"""Frost cover is measured from the *lowest adjacent* grade, not from one global plane.

``structural.frost_depth`` compared every footing in the model to ``Site.grade`` — a single
scalar — for as long as it existed. That reading cannot see an excavation, and the Catlin
house contains one: the sunken garden's court is 7'-2" below the site grade plane, and the
strips along it carry 1" of cover while reporting a comfortable 7'-2" and passing.

These pin the three outcomes the check now distinguishes, the shelter that keeps it from
over-reaching inward, and ``Footing.assembly`` reaching the resolved solid.
"""

from __future__ import annotations

import pytest
from _helpers import CATLIN

from typehaus.checks.registry import Tier
from typehaus.findings import Result
from typehaus.resolve.site_earth import (
    heated_floor_footprint,
    local_grade_elevation_m,
    open_excavation_floors,
    site_grade_elevation_m,
)

CHECK_ID = "structural.frost_depth"


@pytest.fixture(scope="module")
def frost_by_tag(catlin_model, catlin_resolve_findings):
    """Every ``structural.frost_depth`` finding, indexed by the tag it names."""
    from typehaus.checks.run import run_from_model

    report = run_from_model(catlin_model, list(catlin_resolve_findings), CATLIN,
                            only=CHECK_ID)
    out: dict[str, object] = {}
    for finding in report.findings:
        if finding.check_id != CHECK_ID:
            continue
        for tag in finding.element_tags:
            out.setdefault(tag, finding)
    return out


def test_the_sunken_garden_floor_is_an_open_excavation(catlin_model):
    """A below-grade slab with no conditioned room over it is open ground, not a floor."""
    floors = {tag: top for tag, _polygon, top in open_excavation_floors(catlin_model)}
    assert "SL-SG-FLOOR" in floors
    # ...and the basement slab, at the same elevation, is not: it is the floor of heated rooms.
    assert "SL-B-FLOOR" not in floors
    assert floors["SL-SG-FLOOR"] < site_grade_elevation_m(catlin_model)


def test_local_grade_drops_to_the_garden_floor_beside_it(catlin_model):
    """The south strip's grade is the garden floor, and it says which surface set it."""
    south = next(s for s in catlin_model.solids if s.tag == "FT-B-S2")
    garden = next(s for s in catlin_model.solids if s.tag == "SL-SG-FLOOR")
    grade_m, source = local_grade_elevation_m(
        catlin_model, south.outline, 42 * 0.0254,
        open_excavation_floors(catlin_model), heated_floor_footprint(catlin_model))
    assert source == "SL-SG-FLOOR"
    assert grade_m == pytest.approx(garden.z1_m)
    # 8", then 3/4" from 2026-09-03 when the court dropped 7 1/4" for the flood step at
    # D-B-SUNKEN, and 8" again from 2026-09-05 when `court_step_down_in` went back to 0. The
    # footing has never moved through any of it; the ground beside it did, twice, and the
    # cover went with it both times. This is the number that made the R403.3 wings load-
    # bearing on the argument, and it is the reason raising the court is a frost IMPROVEMENT.
    # 10" since 2026-11-01: FT-B-S2 went 8" -> 10" deep (R403.1.1 P <= T), same top; 15"
    # since 2026-11-05, on the 25" strip's 15" toe.
    assert (grade_m - south.z0_m) / 0.0254 == pytest.approx(15.0, abs=0.5)


def test_an_interior_footing_under_a_heated_slab_keeps_the_site_grade(catlin_model):
    """FT-B-CS sits 10" north of the garden in plan and 9'-2" under a heated basement.

    A bare distance test reads that 10" and lowers its grade by 6'-6". It is an interior
    footing inside the heated envelope — "otherwise protected from frost", R403.1.4.1 —
    and the excavation is on the far side of an insulated foundation wall from it.
    """
    spine = next(s for s in catlin_model.solids if s.tag == "FT-B-CS")
    grade_m, source = local_grade_elevation_m(
        catlin_model, spine.outline, 42 * 0.0254,
        open_excavation_floors(catlin_model), heated_floor_footprint(catlin_model))
    assert source is None
    assert grade_m == pytest.approx(site_grade_elevation_m(catlin_model))


def test_a_perimeter_footing_does_not_buy_shelter_by_shifting_inward(catlin_model):
    """The other half of the rule above, and it was a real silent failure on 2026-09-05.

    ``local_grade_elevation_m`` sheltered anything whose CENTROID fell inside the heated
    slab. That is fine for FT-B-CS, which is wholly inside — but a perimeter footing sits
    half in and half out, so nudging one a couple of inches toward the house walks its
    centroid over the line and buys it the site grade plane.

    That is exactly what trimming FT-B-S2/S3's south toe 2" (to clear W-SG-BRKBM's isolation
    board) did: their cover jumped from 3/4" below the court floor to a reported 83" below
    the site plane, and the two footings the R403.3 wings exist for started PASSING for the
    wrong reason, at 0 FAIL. The guard is whole-polygon containment now, which shelters a
    strict subset of what the centroid did and so can only ever move a footing back INTO
    grading.
    """
    sheltered = heated_floor_footprint(catlin_model)
    floors = open_excavation_floors(catlin_model)
    for tag in ("FT-B-S2", "FT-B-S3"):
        strip = next(s for s in catlin_model.solids if s.tag == tag)
        grade_m, source = local_grade_elevation_m(
            catlin_model, strip.outline, 42 * 0.0254, floors, sheltered)
        assert source == "SL-SG-FLOOR", tag
        assert grade_m < site_grade_elevation_m(catlin_model), tag


#: The house footings the sunken garden reaches, all carrying ~1" of cover under the court
#: floor. All of them reported a comfortable 7'-2" and passed until the grade was derived
#: per footing.
#:
#: ** FT-B-S1 LEFT THIS LIST AND CAME BACK ON 2026-09-05. ** The basement's west-side replan
#: split the old W-B-S1 at x=4'-8" that morning so the rotated sauna's south face could carry
#: the hot-side liner, which put FT-B-S1 46" from SL-SG-FLOOR's rim — outside the 42" reach —
#: and made FT-B-S1B the one the wings protect. The afternoon's shrink pulled the sauna east
#: to the excavation edge, deleted W-B-S1B and the split with it, and FT-B-S1 is one strip
#: beside the court again. Nothing about the wings changed in either direction.
#:
#: ** FT-B-BRICK LEFT IT THE SAME DAY AND DOES NOT COME BACK. ** The veneer plinth — the one
#: member of this set whose bottom sat 9" ABOVE the court surface, i.e. negative cover — was
#: retired when W-B-BRICK was re-founded on the grade beam W-SG-BRKBM. A beam that spans to
#: W-SG-W1/E1 bears on no soil, so it has no frost condition to grade at all; the plinth's
#: real problem was never its own cover but that it conducted the court's cold into
#: FT-B-S2/S3 through a break that existed only as an annotation.
_BESIDE_THE_GARDEN = ("FT-B-S1", "FT-B-S2", "FT-B-S3", "FT-B-S4")


def test_the_south_strips_bear_on_deep_drained_stone(frost_by_tag):
    """They pass by ASCE 32 soil replacement (C3-E10), not by depth and not by wings.

    The R403.3 wings could not abut the strips along the FT-SG-W1/E1 toes, so the beds
    went 34" deep instead; the finding must name the bed it relies on.
    """
    for tag in _BESIDE_THE_GARDEN:
        finding = frost_by_tag[tag]
        assert finding.result is Result.PASS, tag
        assert "soil replacement" in finding.message, tag
        assert f"FB-B-S{tag[-1]}" in finding.element_tags, tag


def test_without_the_deep_beds_the_same_four_footings_fail(catlin_model):
    """Take the beds away and nothing else changes: 8" of cover, no wing, FAIL."""
    import copy

    from typehaus.checks import run_from_model

    stripped = copy.copy(catlin_model)
    stripped.footing_beddings = [b for b in catlin_model.footing_beddings
                                 if b.host not in _BESIDE_THE_GARDEN]
    report = run_from_model(stripped, [], tier=Tier.STRUCTURAL, only=CHECK_ID)
    by_tag = {}
    for finding in report.findings:
        if finding.check_id == CHECK_ID:
            for tag in finding.element_tags:
                by_tag.setdefault(tag, finding)
    for tag in _BESIDE_THE_GARDEN:
        assert by_tag[tag].result is Result.FAIL, tag
        assert "SL-SG-FLOOR" in by_tag[tag].message, tag


def test_a_wing_must_abut_the_whole_reached_length():
    """The wing credit is per station, not a 42" distance (C3-E10): a wing that stops
    short of the reached run leaves it bare, and one a bedding course away still abuts."""
    from shapely.geometry import box

    from typehaus.checks.structural.frost_shield import unshielded_length_m

    m = 0.0254
    footing = box(0, 0, 100 * m, 20 * m)
    floors = [("FLOOR", box(-50 * m, -200 * m, 150 * m, -10 * m), -3.0)]
    full = [("W", box(0, -30 * m, 100 * m, -6 * m))]  # 6" off the footing, full length
    short = [("W", box(40 * m, -30 * m, 100 * m, -6 * m))]  # stops 40" short
    reach = 42 * m
    assert unshielded_length_m(footing, floors, full, reach)[0] <= 2 * m
    bare, used = unshielded_length_m(footing, floors, short, reach)
    assert 30 * m <= bare <= 42 * m and used == ["W"]
    assert unshielded_length_m(footing, floors, [("W", box(0, -60 * m, 100 * m, -30 * m))],
                               reach)[0] >= 99 * m  # 30" gap abuts nothing


#: The five garden footings that carry the retaining walls. Their concrete stops 21" below
#: the court floor and the 42" aggregate section under it is what reaches frost depth.
_THE_RETAINING_WALL_FOOTINGS = ("FT-SG-W1", "FT-SG-W2", "FT-SG-E1", "FT-SG-E2", "FT-SG-S")

#: The two that stand under a ``Post``, not a ``FoundationWall``. Taken to frost depth
#: (→ houses/catlin/params/sunken_garden.py), so unlike the five above they
#: pass on plain cover and lean on no section at all.
#: ** THE COURT HAS NO FREESTANDING COLUMN SINCE 2026-09-22. ** `PD-SG-COL`/`-FCOL` retired
#: with the whole centre support line when the court narrowed to 17'-0". The two tests that
#: were pinned on them keep a subject through a fixture at their last geometry: a 30"
#: square, 12" `PIER_BASE_12` pad at (18', -2'-3"), bottom at -12.6198' — the court floor
#: less 42", the derived `_pier_bell_bottom_ft` those pads carried.
_PAD_BOTTOM_FT = -12.6198
_FROST_IN = 42.0


def _court_pad(tag: str, uid: str, y_ft: float, bottom_ft: float):
    from typehaus.model.structure import Pad
    from typehaus.quantities import ft, inch, pt

    half = 15.0 / 12.0
    return Pad(uid=uid, tag=tag, thickness=inch(12), assembly="PIER_BASE_12",
               bottom_elevation=ft(bottom_ft),
               outline=(pt(ft(18 - half), ft(y_ft - half)), pt(ft(18 + half), ft(y_ft - half)),
                        pt(ft(18 + half), ft(y_ft + half)), pt(ft(18 - half), ft(y_ft + half))))


@pytest.fixture(scope="module")
def court_pads(catlin_plan):
    """Two freestanding pads dropped into the open court, graded by the frost rule alone.

    ``PD-TEST-DEEP`` is the old augered bell (42" of its own cover); ``PD-TEST-SHALLOW``
    stands 12" under the court floor at the old front column's station — far enough from
    every R403.3 wing to have no shelter — so the retaining branch is exercised on a pad
    that does NOT reach frost depth, where it would matter.
    """
    from typehaus.checks import build_context
    from typehaus.checks.structural.checks import footing_frost_depth

    deep = _court_pad("PD-TEST-DEEP", "TESTFROST1", -2.25, _PAD_BOTTOM_FT)
    shallow = _court_pad("PD-TEST-SHALLOW", "TESTFROST2", -9.5,
                         _PAD_BOTTOM_FT + (_FROST_IN - 12.0) / 12.0)
    plan = catlin_plan.model_copy(update={"elements": {
        **catlin_plan.elements,
        "court-low": (*catlin_plan.elements["court-low"], deep, shallow),
    }})
    ctx, _ = build_context(plan, CATLIN)
    out: dict[str, object] = {}
    for finding in footing_frost_depth(ctx):
        for tag in finding.element_tags:
            out.setdefault(tag, finding)
    return out


def test_the_retaining_wall_footings_pass_on_the_aggregate_section(frost_by_tag):
    """They pass, and — as with the R403.3 wings — the reason is the thing to pin.

    Not by depth: none of the five has more than 21" of concrete cover below the court
    floor. They pass because the 42" compacted washed-stone section they bear on is
    declared non-frost-susceptible and is drained, so its thickness counts toward the
    design frost depth (ASCE 32, listed as a frost-protection method by IRC R403.1.4.1).
    Asserting only ``PASS`` here would go green again the moment the check started
    measuring the wrong thing, so the section and the citation are asserted too.

    All seven of the garden's footings once read UNKNOWN, on the reading that a
    footing standing inside the excavation is retaining it. That was true of these five and
    irrelevant: the frost protection was already modelled and simply was not being counted.
    """
    found = frost_by_tag
    for tag in _THE_RETAINING_WALL_FOOTINGS:
        finding = found[tag]
        assert finding.result is Result.PASS, (tag, finding.message)
        assert "ASCE 32" in finding.message, tag
        assert "IRC R403.1.4.1" in finding.message, tag
        assert any(name.startswith("FB-SG-") for name in finding.element_tags), tag
        # The DRAINED section is what counts: W2/E2/S carry a 12" soakaway course below it
        # (2026-09-22), and the cited depth must not grow by it — 54", never 66".
        assert 'excavated to 54"' in finding.message, (tag, finding.message)


@pytest.mark.slow
def test_a_pier_augered_to_frost_depth_passes_on_cover_and_not_on_the_section(court_pads):
    """The case that stopped needing the argument.

    The court's two column pads were 12"-deep spread bells passing on 54" of stone under
    them. The owner chose to auger them to frost depth instead — the bell moved down, the
    sonotube above it grew, and each had a full 42" of cover in its own right. Such a pad
    must land in the plain "at least 42 inches below their lowest adjacent grade" bucket and
    must NOT cite the soil-replacement branch: a pier that reaches frost depth does not need
    ASCE 32, and printing the citation anyway would overstate what the drawing relies on.
    """
    finding = court_pads["PD-TEST-DEEP"]
    assert finding.result is Result.PASS, finding.message
    assert "ASCE 32" not in finding.message
    assert "at least" in finding.message, finding.message


@pytest.mark.slow
def test_a_freestanding_column_pad_is_not_called_a_retaining_structure(court_pads):
    """R404.4 is about a structure holding up the hole it sits in. A pad under a
    freestanding column sits in the open court at 100% overlap and holds nothing back — the
    geometric "stands inside the excavation" test could not tell the two apart, and called
    both retaining. What the footing is authored to be *under* can: only a ``Footing`` under
    a ``FoundationWall`` retains.

    The shallow pad is the one with teeth: short of frost depth and unsheltered, it FAILs
    on cover, and the FAIL must be the depth branch's, not the engineered-retaining one.
    """
    for tag in ("PD-TEST-DEEP", "PD-TEST-SHALLOW"):
        message = court_pads[tag].message
        assert "R404.4" not in message, tag
        assert "retaining" not in message, tag
    shallow = court_pads["PD-TEST-SHALLOW"]
    assert shallow.result is Result.FAIL, shallow.message
    assert "SL-SG-FLOOR" in shallow.message, shallow.message


def test_footings_away_from_the_excavation_are_unmoved(frost_by_tag):
    """A strict refinement: nothing that used to pass on the global plane stops passing."""
    found = frost_by_tag
    for tag in ("FT-B-N1", "FT-B-W1", "FT-B-E1", "FT-GF-N"):
        assert found[tag].result is Result.PASS, tag


def test_footing_assembly_reaches_the_resolved_solid(catlin_plan, catlin_model):
    """The invariant: whatever a ``Footing`` names, its resolved solid carries, so
    ``structural_solids_takeoff`` groups it and ``[concrete]``'s qualified key can price
    it apart from the plain strips.
    """
    from typehaus.model.structure import Footing

    authored = {e.tag: e.assembly for e in catlin_plan.all_elements()
                if isinstance(e, Footing)}
    assert authored, "the catlin house has footings"
    resolved = {s.tag: s.assembly for s in catlin_model.solids if s.category == "footing"}
    assert {tag: resolved[tag] for tag in authored} == authored


def test_the_sheet_note_no_longer_claims_every_footing_bears_42_below_grade(catlin_model):
    """The blanket claim was false on the garden side; the number was not."""
    from typehaus.emit.draw.foundation_marks import foundation_marks
    from typehaus.emit.draw.foundation_notes import foundation_general_notes
    from typehaus.jurisdictions.minnesota import MN_2020

    notes = " | ".join(foundation_general_notes(catlin_model, MN_2020))
    marks = foundation_marks(catlin_model)
    assert "lowest adjacent finished grade" in notes
    assert f"Below the floor of slab {marks.slab['SL-SG-FLOOR']}" in notes
    assert f'{marks.footing["FT-B-S2"]} on bed B2 (15")' in notes


def _frost_by_tag(model):
    """``structural.frost_depth`` findings from a hand-altered model, indexed by tag."""
    from typehaus.checks import run_from_model

    report = run_from_model(model, [], tier=Tier.STRUCTURAL, only=CHECK_ID)
    out: dict[str, object] = {}
    for finding in report.findings:
        if finding.check_id == CHECK_ID:
            for tag in finding.element_tags:
                out.setdefault(tag, finding)
    return out


def _garden_beddings(catlin_model, edit):
    """The catlin model with ``edit`` applied to every sunken-garden bedding record."""
    import copy

    model = copy.copy(catlin_model)
    model.footing_beddings = [edit(bed) if bed.host.startswith("FT-SG-") else bed
                              for bed in catlin_model.footing_beddings]
    return model


def test_the_aggregate_section_only_counts_when_drained_deep_and_declared(catlin_model):
    """The falsifiable half of the soil-replacement branch.

    ASCE 32 counts a *well-drained*, *non-frost-susceptible* layer, and counts the depth it
    actually reaches. Take away any one of the three and the section stops counting: an
    undrained bed is not what the standard describes, a 12" bed does not reach a 42" frost
    depth, and an unstated gradation is not a claim at all (``None`` is not ``True`` —
    every bedding in every other house leaves it unset, and none of them may quietly start
    passing on stone nobody has graded).
    """
    import dataclasses

    undrained = _garden_beddings(
        catlin_model, lambda bed: dataclasses.replace(
            bed, non_frost_susceptible=True, drain_tile=False, soakaway_z0_m=None,
            discharge_ref=None))
    shallow = _garden_beddings(
        catlin_model, lambda bed: dataclasses.replace(
            bed, non_frost_susceptible=True, z0_m=bed.z1_m - 12 * 0.0254))
    unstated = _garden_beddings(
        catlin_model, lambda bed: dataclasses.replace(bed, non_frost_susceptible=None))

    for label, model in (("undrained", undrained), ("too shallow", shallow),
                         ("unstated", unstated)):
        found = _frost_by_tag(model)
        for tag in _THE_RETAINING_WALL_FOOTINGS:
            assert "ASCE 32" not in found[tag].message, (label, tag)
            # And the five, which have no other protection to fall back on, go back to
            # UNKNOWN — the honest answer for a retaining structure inside its own hole
            # whose one counted frost measure has just been taken away. Not FAIL: the check
            # does not get to call an engineered wall non-compliant, only unevaluated.
            assert found[tag].result is Result.UNKNOWN, (label, tag)
            assert "R404.4" in found[tag].message, (label, tag)


def test_a_pipeless_bed_drains_only_through_stone_it_really_touches(catlin_model):
    """The court beds run no pipe: their drainage is read off the model, never assumed.

    W2/E2/S drain into their own soakaway course; W1/E1 through continuous stone into the
    course of the bed they name. Take W1's name away, or point it at a bed with no course
    (the house strip it abuts across the closure foam), and FT-SG-W1 alone loses the ASCE 32
    credit. Any court soakaway bed would do: the six are one body of stone.
    """
    import copy
    import dataclasses

    found = _frost_by_tag(catlin_model)
    assert "its own soakaway course" in found["FT-SG-W2"].message
    assert "continuous stone into FB-SG-W2" in found["FT-SG-W1"].message

    for ref in (None, "FB-B-S1"):
        model = copy.copy(catlin_model)
        model.footing_beddings = [
            dataclasses.replace(bed, discharge_ref=ref) if bed.tag == "FB-SG-W1" else bed
            for bed in catlin_model.footing_beddings]
        found = _frost_by_tag(model)
        assert "ASCE 32" not in found["FT-SG-W1"].message, ref
        assert found["FT-SG-W1"].result is Result.UNKNOWN, ref
        assert "ASCE 32" in found["FT-SG-E1"].message, ref


def test_the_declared_section_is_what_moves_the_verdict(catlin_model):
    """The before-and-after, on one model: strip only the declaration and FT-SG-S flips.

    This is the pair that stops the branch from being unfalsifiable — if the check passed
    these footings for some other reason, clearing the flag would not change the answer.

    The subject is a wall footing, and it has to be. The column pads were the probe before
    they were taken to frost depth, which gave them cover of their own, so clearing the
    flag now leaves them PASS — which is correct, and useless as a control. ``FT-SG-S`` is
    the far side of the court, out of reach of every R403.3 wing, and has nothing but its
    section.
    """
    import dataclasses

    assert _frost_by_tag(catlin_model)["FT-SG-S"].result is Result.PASS
    cleared = _garden_beddings(
        catlin_model, lambda bed: dataclasses.replace(bed, non_frost_susceptible=None))
    assert _frost_by_tag(cleared)["FT-SG-S"].result is Result.UNKNOWN
