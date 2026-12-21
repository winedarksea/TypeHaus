"""``PipeRun.slope_in_per_ft``: the grade is the authored fact, the inverts follow from it.

A drain that runs at one grade for forty feet is *one* fact. Authoring twelve hand-computed
inverts off it is twelve chances to get the arithmetic wrong and no way for the file to say
what it meant — which is how the reference house ended up with runs whose comments declared
"a uniform 0.3"/ft" against numbers that were 0.2941 and 0.3013 on adjacent legs.

Two runs in catlin were converted (PR-B-SAUNA-DRAIN, PR-B-COND); their
inverts are pinned below so the conversion is provably not a silent geometry change.
"""

from __future__ import annotations

import math

import pytest

from typehaus.findings import Result
from typehaus.model.enums import PipeSystem
from typehaus.model.mep import PipeRun
from typehaus.quantities import ft, inch, pt
from typehaus.resolve.mep import _pipe_vertex_z

_FT = 0.3048


class _Storey:
    tag = "basement"
    elevation = ft(0)


def _solve(run: PipeRun):
    path = [point.xy_m for point in run.path]
    return _pipe_vertex_z(run, path, 0.0)


def _run(**kw) -> PipeRun:
    defaults = dict(uid="AAAAAAAAAA", tag="PR-T", system=PipeSystem.DRAIN, diameter=inch(3))
    defaults.update(kw)
    return PipeRun(**defaults)


# --- solving ---------------------------------------------------------------------------

def test_a_none_invert_falls_at_the_authored_grade() -> None:
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0)), pt(ft(20), ft(0))),
               elevations=(ft(0), None, ft(-0.5)), slope_in_per_ft=0.3)
    z, findings = _solve(run)
    assert not findings
    assert z[1] == pytest.approx(-0.3 * 10 * inch(1).meters, abs=1e-12)


def test_the_fall_is_over_developed_plan_length_not_vertex_count() -> None:
    """Two legs of different length must not fall by the same amount."""
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(4), ft(0)), pt(ft(20), ft(0))),
               elevations=(ft(0), None, None), slope_in_per_ft=0.25,
               start_elevation=ft(0))
    z, findings = _solve(run)
    assert not findings
    assert z[1] == pytest.approx(-0.25 * 4 * inch(1).meters, abs=1e-12)
    assert z[2] == pytest.approx(-0.25 * 20 * inch(1).meters, abs=1e-12)


def test_a_leading_none_rises_backward_off_the_anchor_downstream() -> None:
    """A grade is a grade in either direction; a run anchored only at its outfall solves."""
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(None, ft(-1)), slope_in_per_ft=0.3)
    z, findings = _solve(run)
    assert not findings
    assert z[0] == pytest.approx(-1 * _FT + 0.3 * 10 * inch(1).meters, abs=1e-12)


def test_a_fully_authored_run_is_untouched() -> None:
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))), elevations=(ft(1), ft(0.5)))
    z, findings = _solve(run)
    assert not findings
    assert z == pytest.approx([1 * _FT, 0.5 * _FT], abs=1e-12)


def test_the_start_elevation_can_be_the_anchor_a_none_solves_from() -> None:
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(None, None), start_elevation=ft(2), slope_in_per_ft=0.3)
    z, findings = _solve(run)
    assert not findings
    assert z[0] == pytest.approx(2 * _FT, abs=1e-12)
    assert z[1] < z[0]


# --- refusals ---------------------------------------------------------------------------

def test_a_none_with_no_grade_to_solve_it_is_an_error() -> None:
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))), elevations=(ft(0), None))
    z, findings = _solve(run)
    assert z is None
    assert [f.check_id for f in findings] == ["integrity.pipe_run_slope"]
    assert findings[0].result is Result.FAIL


def test_a_grade_with_no_anchor_invert_is_an_error() -> None:
    """A grade needs somewhere to start from; picking a datum would be inventing one."""
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(None, None), slope_in_per_ft=0.3)
    z, findings = _solve(run)
    assert z is None
    assert findings[0].check_id == "integrity.pipe_run_slope"
    assert "no invert at all" in findings[0].message


def test_a_vertical_leg_with_an_unauthored_end_is_an_error() -> None:
    """A drop has no plan run to fall over, so a grade cannot say where it lands."""
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(ft(0), None, None), slope_in_per_ft=0.3)
    z, findings = _solve(run)
    assert z is None
    assert findings[0].check_id == "integrity.pipe_run_slope"
    assert "vertical" in findings[0].message


def test_a_vertical_leg_authored_at_both_ends_is_fine() -> None:
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(ft(2), ft(0), None), slope_in_per_ft=0.3)
    z, findings = _solve(run)
    assert not findings
    assert z[2] == pytest.approx(-0.3 * 10 * inch(1).meters, abs=1e-12)


def test_the_endpoint_cross_check_still_bites() -> None:
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(ft(1), ft(0)), start_elevation=ft(3))
    z, findings = _solve(run)
    assert z is None
    assert findings[0].check_id == "integrity.pipe_run_elevations"


def test_a_solved_endpoint_does_not_argue_with_the_field_it_came_from() -> None:
    """``elevations[0] is None`` means the endpoint *is* ``start_elevation``."""
    run = _run(path=(pt(ft(0), ft(0)), pt(ft(10), ft(0))),
               elevations=(None, ft(0)), start_elevation=ft(1))
    z, findings = _solve(run)
    assert not findings
    assert z[0] == pytest.approx(1 * _FT, abs=1e-12)


# --- the catlin conversion is not a geometry change --------------------------------------

#: Inverts as they resolve, in PROJECT-FRAME feet (the resolved IR carries absolute
#: elevations; the source authors them storey-relative). Both are solved from an
#: authored grade plus authored endpoints, which is what the conversion these numbers were
#: first pinned for bought.
#:
#: ** RE-PINNED 2026-09-05 with the basement's west-side replan. ** The sauna rotated onto
#: the garden wall and the bathroom onto the stair wall, so all three runs are re-routed:
#: PR-B-BATH-DRAIN leaves a water closet at the bath's NORTH end and drops to three
#: vertices from four (it goes straight south to y=15'-6" and west, with no jog); the sauna
#: branch turns south at its floor drain instead of running on; PR-B-COND's chase follows
#: the receptor.
#:
#: ** RE-PINNED AGAIN the same day, when W-B-SA-N went north 9'-5" -> 10'-0". ** The sauna's
#: pan and floor drain moved 7" with it, so PR-B-SAUNA-DRAIN's second leg and PR-B-COND's
#: chase leg both changed LENGTH — and a solved run whose length changes lands its last
#: authored elevation on a different grade. Both authored ends were re-cut to hold the
#: 0.3"/ft their comments declare (-13.55" -> -13.728" on the sauna branch, 84.867" ->
#: 85.042" on the condensate chase); only the free vertex at index 3 moves in either.
#:
#: ** PR-B-COND RE-PINNED 2026-09-09, six vertices from five. ** Its gym leg moved north
#: onto y=10'-11", beside DU-B-ERV-R-GYM in one service band, and it now leaves that band
#: southward inside W-B-CS3/W-B-CS instead of running straight west — one more corner. The
#: head came up 2 5/8" to 7'-8" for the deck soffit's own 1 5/8" usable band, so every invert
#: on it moves; the grade is still the one authored fact. SF-B-GYM boxed the pair out at the
#: time and was retired on 2026-09-13 for RM-B-GYM's own declaration; NONE of these numbers
#: moved with it, which is why they are still here unchanged.
#:
#: ** BATH AND SAUNA RE-PINNED 2026-10-01: the sewer leaves NORTH. ** Both now flow to the
#: stack's base at (3', 16'-6") and the main carries them north. The bath's west leg moved to
#: y=17'-4 3/4"; the sauna leaves its pan on a 1/8 bend, runs west on y=5'-10" clear of the
#: bench, and turns north. Both hold 1/4"/ft, the sauna dropping from 0.3 to buy the length.
#:
#: PR-B-COND re-pinned 2026-10-11: north-wall drop and low leg replace a riser through
#: the new foot deck. The first four inverts and 9" air gap remain; seven vertices now.
#:
#: PR-B-BATH-DRAIN re-pinned 2026-10-30: its head moved 2 3/16" north onto the Drake's 12"
#: rough-in flange, and the drop's foot rose 1/20" so the longer run still holds 1/4"/ft.
#:
#: PR-B-COND regraded 0.3 -> 0.26"/ft 2026-11-01 so its sauna leg clears the raised ceiling's
#: foil: same 7'-8" head, so legs of 9', 23", 4'-6" and 13.4" fall 2.34", 0.50", 1.17" and
#: 0.29"; the authored low-leg inverts (index 5, 6) are unchanged.
#:
#: BATH and SAUNA re-pinned 2026-11-05 (the 905 vent reroute): the bath branch runs south, a
#: 45 SW and down W-B-STR2; the sauna north and west under W-B-SA-N. Both keep their authored
#: tie inverts, so the last leg takes the difference: 0.293 and 0.382"/ft, steeper than 1/4.
#:
#: 2026-11-10 (no slab turn cleanouts): the WC's solved part is its own arm, PR-B-BATH-WC-DRAIN
#: (south and a 1/8 bend to the W-B-STR2 line); PR-B-BATH-DRAIN beyond it is two authored
#: inverts. The sauna reaches W-B-SA-N on a 1/8 bend and ties at the stack's base: 0.414.
#:
#: 2026-11-25 (basement replan, bath north of the sauna): PR-B-BATH-WC-DRAIN is now a 3-point
#: authored-inverts arm with no grade (dropped here). PR-B-SAUNA-DRAIN is the one 3" branch
#: for the bath group: head -9", corner solved at 0.25 and the last leg takes the rest to
#: its authored -14 3/4" tie (0.274). PR-B-COND leaves W-B-CS3 on authored 88.9" / 85.5" /
#: 85.33" inverts and runs west under W-B-SA-N: legs 1 and 5 take 0.272 and 0.386.
#:
#: 2026-12-21 (bath mirrored): the 3" head is at x=172, between the WC and the shower, so
#: SAUNA-DRAIN's first leg is 28" shorter and starts lower (-9 3/4"); same corner and tie, last leg 0.256.
_PINNED_FT = {
    "PR-B-COND": [-1.45313, -1.64813, -1.71146, -1.99479, -2.00896, -8.32135, -8.36979],
    "PR-B-SAUNA-DRAIN": [-9.93229, -10.15799, -10.34896],
}

#: The grade each declares in its own comment (1/4"/ft is ch. 4714 (UPC) 708.0's minimum).
_GRADE_IN_PER_FT = {
    "PR-B-COND": 0.26,
    "PR-B-SAUNA-DRAIN": 0.25,
}
#: Legs that land on an authored invert fall at the difference: COND's W-B-CS3 leg and its
#: short diagonal drop to the air gap; the sauna branch's last leg to its tie.
_LEG_GRADE = {("PR-B-COND", 1): 0.272, ("PR-B-COND", 5): 0.386,
              ("PR-B-SAUNA-DRAIN", 1): 0.256}


@pytest.mark.parametrize("tag", sorted(_PINNED_FT))
def test_the_converted_runs_resolve_to_the_inverts_they_always_had(catlin_model, tag) -> None:
    run = next(r for r in catlin_model.pipe_runs if r.tag == tag)
    got = [round(z / _FT, 5) for z in run.z_m]
    assert got == pytest.approx(_PINNED_FT[tag], abs=1e-4), tag


def test_the_converted_runs_still_fall_at_the_grade_their_comments_declare(
        catlin_model) -> None:
    for tag in sorted(_PINNED_FT):
        run = next(r for r in catlin_model.pipe_runs if r.tag == tag)
        for i in range(len(run.path) - 1):
            plan = math.dist(run.path[i], run.path[i + 1])
            if plan < 1e-6:
                continue  # a vertical drop has no grade
            grade = (run.z_m[i] - run.z_m[i + 1]) / plan * 0.3048 / inch(1).meters
            want = _LEG_GRADE.get((tag, i), _GRADE_IN_PER_FT[tag])
            assert grade == pytest.approx(want, abs=0.01), f"{tag} leg {i}"


def test_the_main_drain_stays_hand_authored(catlin_model) -> None:
    """PR-B-MAIN-DRAIN deliberately varies — ~2"/ft on the first leg so the 46' kitchen
    branch can hold 1/4"/ft off it — so a uniform grade is exactly what it must NOT have."""
    element = catlin_model.plan.by_tag("PR-B-MAIN-DRAIN")
    assert element.slope_in_per_ft is None
    assert all(e is not None for e in element.elevations)
