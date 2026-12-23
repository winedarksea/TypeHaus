"""``structural.concrete_interference`` — the pour nothing else was grading.

Three things this pins, in the order they matter:

1. **The breezeway's four pads stand clear.** They did not until 2026-09-03: with the posts
   on the frame line, ``PD-BW-1/2`` sat 6 1/16" inside the house basement wall's band and
   ``PD-BW-3/4`` 8 3/8" inside the garage ICF stem's, invisible to every rule in the repo.
   ``test_a_pad_moved_back_onto_the_frame_line_is_caught`` re-creates that geometry and
   asserts the check finds it, so the guard is proved rather than assumed.
2. **The scope is isolated pours only.** Continuous foundation work laps at every corner by
   design; the check must stay silent about strip footings, foundation walls and the
   basement slab, and it is silent about them here.
3. **It reports.** A check that returns nothing has graded nothing.
"""

from __future__ import annotations

import pytest
from _helpers import CATLIN as CATLIN_DIR

from typehaus.checks import build_context
from typehaus.checks.structural.concrete_interference import concrete_interference
from typehaus.findings import Result
from typehaus.model.structure import Pad
from typehaus.quantities import ft, m, pt
from typehaus.source import load_plan


def _findings(ctx):
    return concrete_interference(ctx)


def test_the_breezeway_pads_stand_clear_of_both_buildings(catlin_ctx):
    ctx = catlin_ctx
    fails = [f for f in _findings(ctx) if f.result is Result.FAIL]
    assert not fails, [f.message for f in fails]


def test_it_reports_the_pours_it_cleared_by_name(catlin_ctx):
    """A silent PASS is indistinguishable from a check that never ran.

    ** THE HOUSE HAS ISOLATED POURS AGAIN SINCE 2026-09-14. ** This asserted ``not passes``
    for a while and the assertion was honest: every isolated pour catlin had went with the
    foundation bridge, so the rule's subject set was empty and the mutation below was the
    only thing exercising it. The north entry's three HOUSE-side piers became ``Pad``s that
    day — ``PD-BW-W``/``-E``/``-RE``, a Pad being the one thing this rule scopes
    unconditionally — and they stand clear of `FT-B-N1`..`-N4`, the basement's north strip
    footing on their own plane, by 1 1/16". The 18" north-south dimension is what buys that
    clearance and is the reason those pads are rectangles rather than the 24" squares their
    Footings drew.

    ** AND THE GARAGE-SIDE THREE ARE HERE TOO NOW, BY THE OTHER ROUTE. ** The docstring above
    used to close by saying they were absent: they lap the garage strip footing by ~7 1/2" on
    one plane, cannot be pulled clear, and so stayed ``Footing`` with an ``under``. They are
    ``Pad``s as of 2026-09-14, declaring ``cast_with`` — the lap is a real lap and the answer
    is that it is one POUR, not that it is no overlap. Each such declaration is its own PASS
    naming both sides, because a reader has to be able to see which footing each pad is
    monolithic with; the pours that simply stand clear stay aggregated into one line.

    So the count is two shapes of PASS, and the test asserts both rather than a total: a
    single aggregate for the clear-standing pours, and one per declared pour. ``PD-SG-COL``
    and ``PD-SG-FCOL`` joined the aggregate the same day, when the two centre-garden bells
    became pads.

    ** AND THE THREE GARAGE PIERS JOINED IT ON 2026-09-20, LEAVING NO DECLARED POUR AT ALL. **
    Their `cast_with` named nine strip footings that had gone to R403.5 consolidated crushed
    stone five days earlier, and stone is cast with nothing. The check now drops a footing
    whose ``Footing.material`` is not concrete before it picks bodies, so those laps are not
    findings to declare away: a pad set in a stone bed has no formwork to share. The declared
    branch is still live code and still tested below, on a fixture rather than on catlin.

    ``PD-SG-COL``/``-FCOL`` left the aggregate on 2026-09-22, retired with the court's whole
    centre support line when it narrowed to 17'-0".
    """
    ctx = catlin_ctx
    passes = [f for f in _findings(ctx) if f.result is Result.PASS]
    declared = [f for f in passes if "CAST WITH" in f.message]
    clear = [f for f in passes if f not in declared]

    assert len(clear) == 1, [f.message for f in clear]
    assert set(clear[0].element_tags) == {
        "PD-BW-W", "PD-BW-E", "PD-BW-RE",
        "PD-BW-GW", "PD-BW-GE", "PD-BW-RNE"}

    # The garage strips are stone, so the three pier pads that used to declare against them
    # stand clear. The one declared pour is PD-B-WELL, cast with SL-B-FLOOR (2026-11-16).
    assert [set(f.element_tags) for f in declared] == [{"PD-B-WELL", "SL-B-FLOOR"}], [
        f.message for f in declared]


def test_continuous_foundation_work_is_never_the_SUBJECT_of_a_finding(catlin_plan,
                                                                        catlin_ctx):
    """Strip footings lap at every corner and the basement slab crosses all of them.

    None of that may be GRADED here — the check produced ~80 findings about correct
    construction before its scope was narrowed to isolated pours, which is worse than
    producing none.

    ** THE ASSERTION MOVED FROM "never named" TO "never the subject" ON 2026-09-14 ** and the
    distinction is the whole point of ``cast_with``. A pad that declares it is cast with
    ``FT-GF-S1`` produces a finding that has to say *which* footing, or the reader cannot
    check the declaration against the drawing. So continuous work is named — as the
    counterparty of somebody else's declaration, never as a thing this rule grades. Going
    back to a blanket "no FT- may appear" would either delete that name from the message or
    stop the check scoping declared pours at all, and both are worse than the lap.
    """
    from typehaus.model.structure import Pad

    plan = catlin_plan
    ctx = catlin_ctx
    declared = {pad.tag: set(pad.cast_with or ()) for pad in plan.all_elements()
                if isinstance(pad, Pad)}

    for finding in _findings(ctx):
        tags = set(finding.element_tags)
        pads = {t for t in tags if t in declared}
        assert pads, f"a finding about no Pad at all: {sorted(tags)}"
        # Everything else it names must be something one of those pads declared.
        continuous = {t for t in tags - pads if t.startswith(("FT-", "W-", "SL-"))}
        allowed = set().union(*(declared[tag] for tag in pads))
        assert continuous <= allowed, (
            f"{sorted(continuous)} is graded here without being declared by "
            f"{sorted(pads)}: {finding.message}")


@pytest.mark.slow
def test_a_pad_moved_back_onto_the_frame_line_is_caught():
    """The 2026-09-02 geometry, re-created: PD-BW-1 back on the south frame line.

    ``_FRAME_Y0`` is 36.8333' and the house basement wall's outboard XPS face is at
    36.3375', so a 2'-0" pad centred there reaches 6 1/16" into it — and the pad's full 12"
    of thickness is inside the wall's own band, which spans -9.12' to -1.12'.
    """
    result = load_plan(CATLIN_DIR)
    plan = result.plan
    old = Pad(uid="TESTPAD001", tag="PD-TEST", outline=(), thickness=ft(1),
              bottom_elevation=ft(-6), assembly="PIER_BASE_12")
    x = 7.0
    y = 36.833333
    moved = old.model_copy(update={"outline": (
        pt(ft(x - 1.0), ft(y - 1.0)), pt(ft(x + 1.0), ft(y - 1.0)),
        pt(ft(x + 1.0), ft(y + 1.0)), pt(ft(x - 1.0), ft(y + 1.0)))})
    plan = plan.model_copy(update={"elements": {
        **plan.elements, "main": (*plan.elements["main"], moved),
    }})

    ctx, _ = build_context(plan, CATLIN_DIR)
    fails = [f for f in _findings(ctx) if f.result is Result.FAIL]
    assert fails, "a pad buried in the house foundation wall must not pass"
    assert all("PD-TEST" in f.element_tags for f in fails)


@pytest.mark.slow
def test_a_declared_pour_against_a_CONCRETE_footing_still_reports_by_name(
        catlin_plan, catlin_ctx):
    """The ``cast_with`` branch, exercised on a fixture now that catlin declares nothing.

    Catlin's three garage piers carried the only declarations in the house until
    2026-09-20, when the strips they named turned out to be R403.5 crushed stone and the
    check began dropping non-concrete footings before it picked bodies. That is the right
    answer for stone — there is no formwork to share — but it left this branch with no
    subject, and an untested branch is a branch that rots. So: a pad laid over a CONCRETE
    strip footing, declaring it, and the PASS that names both sides.
    """
    plan = catlin_plan
    concrete = {el.tag for el in plan.all_elements()
                if type(el).__name__ == "Footing"
                and getattr(el, "material", "concrete") == "concrete"}
    solid = next(s for s in catlin_ctx.model.solids
                 if s.category == "footing" and s.tag in concrete)
    cx = sum(p[0] for p in solid.outline) / len(solid.outline)
    cy = sum(p[1] for p in solid.outline) / len(solid.outline)
    half = ft(0.5).meters
    lapping = Pad(uid="TESTPAD002", tag="PD-TEST-LAP", assembly="PIER_BASE_12",
                  thickness=ft(1), bottom_elevation=m(solid.z0_m),
                  outline=(pt(m(cx - half), m(cy - half)), pt(m(cx + half), m(cy - half)),
                           pt(m(cx + half), m(cy + half)), pt(m(cx - half), m(cy + half))),
                  cast_with=(solid.tag,))
    plan = plan.model_copy(update={"elements": {
        **plan.elements, "main": (*plan.elements["main"], lapping),
    }})

    ctx, _ = build_context(plan, CATLIN_DIR)
    findings = _findings(ctx)
    # Only the declared lap is at issue. The stand-in pad sits in the middle of a basement
    # strip, so it also clashes with that wall's own band and the slab — real for a pad
    # dropped there, and nothing to do with the declaration under test.
    assert not [f for f in findings if f.result is Result.FAIL
                and "PD-TEST-LAP" in f.element_tags
                and solid.tag in f.element_tags], "a declared pour is not a defect"
    declared = [f for f in findings
                if f.result is Result.PASS and "CAST WITH" in f.message
                and "PD-TEST-LAP" in f.element_tags]
    assert declared, [f.message for f in findings if "PD-TEST-LAP" in f.element_tags]
    # The grant is narrow and the message must keep saying so — a declared pour buys a
    # joint, never bearing area (ACI 318-19 §13.3.4's combined-footing line).
    assert all("takes no credit" in f.message for f in declared)
    assert all(solid.tag in f.element_tags for f in declared)


@pytest.mark.slow
def test_cast_with_a_stone_footing_is_a_FAIL(catlin_plan) -> None:
    """A ``cast_with`` naming a non-concrete footing is stale: nothing is cast with stone."""
    stone = next(el.tag for el in catlin_plan.all_elements()
                 if type(el).__name__ == "Footing" and el.material != "concrete")
    pad = next(el for el in catlin_plan.all_elements() if isinstance(el, Pad))
    swapped = pad.model_copy(update={"cast_with": (stone,)})
    plan = catlin_plan.model_copy(update={"elements": {
        k: tuple(swapped if el is pad else el for el in v)
        for k, v in catlin_plan.elements.items()}})
    ctx, _ = build_context(plan, CATLIN_DIR)
    bad = [f for f in _findings(ctx) if f.result is Result.FAIL and "CAST WITH" in f.message]
    assert [f.element_tags for f in bad] == [(pad.tag,)]
