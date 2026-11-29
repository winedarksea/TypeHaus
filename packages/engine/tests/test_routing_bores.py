"""``mep.run_through_stud`` and ``mep.run_through_plate`` on the reference house.

`test_mep_bores.py` pins the rules; this pins the two decisions the CHECKS make on top of
them — which walls are bearing, and what a plate cut past 50% is reported as.
"""

from __future__ import annotations

import pytest

from typehaus.checks.mep.routing_bores import (
    bearing_wall_tags,
    run_through_plate,
    run_through_stud,
)
from typehaus.model import inch

pytestmark = pytest.mark.slow


def test_bearing_walls_are_READ_from_the_model_not_guessed_from_exterior(catlin_ctx) -> None:
    """The difference is 25% against 40% of a stud's depth — nearly an inch of pipe on a
    2x6 — so it cannot be inferred. `JoistSpec.bearing_refs` is the model's own statement of
    what carries what."""
    tags = bearing_wall_tags(catlin_ctx)
    assert tags, "this house declares bearing walls"
    assert all(isinstance(tag, str) and tag for tag in tags)
    # Every foundation wall is bearing whatever else the joists name.
    assert {w.tag for w in catlin_ctx.model.walls if w.is_foundation} <= tags


def test_a_plate_cut_past_half_names_the_tie_that_would_permit_it() -> None:
    """R602.6.1 PERMITS the cut with a tie, and the verdict has to say so.

    Catlin carried the one live case — ``PR-B-SAUNA-VENT`` through ``W-B-ESS-S`` — until
    2026-09-23, when the check learned the section's own scope (below), so the mechanism is
    pinned on the verdict itself.
    """
    from typehaus.resolve.mep_bores import top_plate_cut

    untied = top_plate_cut("2x4", 2.375, tie=False)
    assert untied.ok is False and "R602.6.1" in untied.basis
    assert "16 ga" in untied.remedy
    assert top_plate_cut("2x4", 2.375, tie=True).ok is True


def test_R602_6_1_reaches_exterior_and_bearing_walls_only(catlin_ctx) -> None:
    """"An exterior wall or interior load-bearing wall" — a non-bearing partition's plate
    is not the section's business. ``W-M-CLN`` is one, which the suite stack bores since it
    left the master closet."""
    from typehaus.resolve.mep_bores import top_plate_cut

    assert top_plate_cut("2x4", 2.375, tie=False, governed=False).ok is True
    findings = run_through_plate(catlin_ctx)
    assert not [f for f in findings if f.result.value == "fail"]
    for pair in (("PR-M-S-SUITE-DRAIN", "W-M-CLN"),):
        passed = [f for f in findings if f.element_tags == pair]
        assert passed and passed[0].result.value == "pass", pair
        assert "non-bearing partition" in passed[0].message
    # The last interrupted plate (the hall-bath stack in 2x4 W-M-STOS) closed 2026-11-01.
    openings = [f for f in findings if f.result.value == "unknown"]
    assert all("framed opening" in f.message for f in openings)


def test_catlin_bores_no_stud_past_its_limit_any_more(catlin_ctx) -> None:
    """The wet-wall retype closed every one of them on 2026-09-20.

    Three 2" vent walls and the staggered attic wall were retyped; `PR-B-WC2-DRAIN` now
    crosses W-B-CW through a clear bay instead. This is the assertion that keeps over-bores
    closed — one reappearing here is a regression, not a new finding.
    """
    # Per-member over-bores only: a run standing BESIDE a wall (``wall_cavity``) is a
    # different finding, and catlin carries several since 2026-09-23.
    assert not [f for f in run_through_stud(catlin_ctx)
                if f.result.value == "fail" and "would bore" in f.message]


def test_an_over_size_bore_names_the_member_the_limit_and_the_actual(catlin_ctx) -> None:
    """A builder with a finding needs to know WHICH stud. "The run is tight somewhere" is
    not an instruction.

    Catlin bores nothing past its limit since the route moved to a clear bay, so the
    over-bore is made here by putting a 2.5" branch back through a stud in its old lane.
    """
    from dataclasses import replace

    model = catlin_ctx.model
    runs = []
    for run in model.pipe_runs:
        if run.tag != "PR-B-WC2-DRAIN":
            runs.append(run)
            continue
        old_lane = tuple((inch(30.5).meters, point[1]) if index in (2, 3) else point
                         for index, point in enumerate(run.path))
        runs.append(replace(run, diameter_m=inch(2.5).meters, path=old_lane))
    ctx = replace(catlin_ctx, model=replace(model, pipe_runs=tuple(runs)))
    findings = [f for f in run_through_stud(ctx) if f.result.value == "fail"
                and f.element_tags[0] == "PR-B-WC2-DRAIN"]
    assert findings, "a 2.5\" bore through a 2x4 is over R602.6"
    for finding in findings:
        assert "the worst is" in finding.message
        assert "may not exceed" in finding.message
        assert finding.fix_hint


def test_catlin_has_no_current_penetrations_wider_than_a_stud(catlin_ctx) -> None:
    """The wide ERV routes that once met Catlin studs have moved; no live route crosses a
    stud with an opening-sized penetration. The threshold behavior is pinned independently
    by ``test_mep_bores.test_a_penetration_as_wide_as_the_member_is_not_a_bore_at_all``."""
    findings = run_through_stud(catlin_ctx)
    oversized_opening_unknowns = [f for f in findings if f.result.value == "unknown"
                                  and "wider than the" in f.message]
    assert not oversized_opening_unknowns, [f.message for f in oversized_opening_unknowns]


def test_the_conduit_now_bores_full_height_studs_on_w_b_cs3(catlin_ctx) -> None:
    """The gym door moved to W-B-CS2; W-B-CS3 has no opening or short cripple now.
    PR-B-COND crosses two full-height bearing studs, so its 1.05-in bore is a normal PASS."""
    [finding] = [f for f in run_through_stud(catlin_ctx)
                 if f.element_tags == ("PR-B-COND", "W-B-CS3")]
    assert finding.result.value == "pass"
    assert "would bore 2 member(s)" in finding.message
    assert "tightest is stud-001" in finding.message
    assert '1.05" through a bearing-wall stud (2x6)' in finding.message
    assert '40% = 2.20" limit' in finding.message


def test_the_sauna_vent_cuts_no_plate_since_its_re_line(catlin_ctx) -> None:
    """It severed W-B-ESS-W's 2x6 plate and cut W-B-ESS-S's 2x4 one 68% until 2026-09-24,
    when it turned north at x=4'-3 1/2" and stopped crossing either wall. Its suppression
    in preferences.toml went with it; this keeps the cut from coming back unseen."""
    mine = [f for f in run_through_plate(catlin_ctx) if "PR-B-SAUNA-VENT" in f.element_tags]
    assert not [f for f in mine if {"W-B-ESS-S", "W-B-ESS-W"} & set(f.element_tags)]
    assert all(f.result.value == "pass" for f in mine), [f.message for f in mine]


def test_R602_6_exterior_is_a_weather_skin_and_lagging_stops_at_the_framing(catlin_ctx) -> None:
    """C6-E4: an attic partition beside the unroomed stair void (`W-A-HALL-S`) is not
    exterior; a clad wall is. C6-E3: a lagged run bores bare and says so."""
    from typehaus.checks.mep.routing_bore_scope import lagging_at_framing, r602_6_role

    roles = r602_6_role(catlin_ctx)
    assert "W-A-HALL-S" not in roles
    assert roles.get("W-M-S1") == "exterior"
    assert roles.get("W-M-W3") == "bearing"  # authored BEARING outranks exterior (C2 E8)
    extra, phrase = lagging_at_framing(catlin_ctx)["PR-B-HW-SUITE"]
    assert extra == 0.0 and "stops at the framing" in phrase
    # It bored W-S-SN3's staggered 2x4 stud bare until SN3 went bearing 2x6 (7cb5425d8): it
    # now stands in the cavity, and no lagged run in catlin bores a stud.
    [cavity] = [f for f in run_through_stud(catlin_ctx)
                if f.element_tags == ("PR-B-HW-SUITE", "W-S-SN3")]
    assert cavity.result.value == "pass" and "stud cavity" in cavity.message
