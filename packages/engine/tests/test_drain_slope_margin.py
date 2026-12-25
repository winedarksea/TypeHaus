"""``mep.drain_slope_margin`` — how much grade a drain holds OVER the minimum.

``mep.drain_slope`` answers yes/no. A run at exactly 0.250"/ft passes it as cleanly as one
at 0.779"/ft, and the two are not the same building: the field method is rigid standoffs
stepped about an inch every four feet, and the trade's tolerance runs one way, toward more
pitch. BLD-05's finding #2 is exactly that, and the model could not state it.
"""

from __future__ import annotations

import pytest
from _helpers import CATLIN, check_context

from typehaus.checks.mep.drain_geometry import drain_slope_margin
from typehaus.checks.registry import Preferences
from typehaus.findings import Result, Severity
from typehaus.preferences import MepPreferences

_CID = "mep.drain_slope_margin"


def _run(plan, model, margin: float | None = None):
    """``margin=None`` means catlin's OWN preferences.toml — the house authors 0.0 there,
    and reading the file is the only way this test can assert that it does."""
    from typehaus.preferences import load_preferences

    preferences = (load_preferences(CATLIN) if margin is None
                   else Preferences(mep=MepPreferences(
                       min_drain_slope_margin_in_per_ft=margin)))
    return drain_slope_margin(check_context(plan=plan, model=model,
                                            preferences=preferences))


def _margin_of(findings, tag) -> float:
    message = next(f for f in findings if tag in f.element_tags).message
    return float(message.split('/ft at its flattest')[1].split(', ')[1].split('"')[0])


def test_the_engine_default_is_a_sixteenth(catlin_plan, catlin_model_ro) -> None:
    """A quarter inch spread over the four feet a standoff is stepped at — and **not a code
    number**, which is the whole reason it is a preference."""
    assert MepPreferences().min_drain_slope_margin_in_per_ft == 0.0625
    fails = [f for f in _run(catlin_plan, catlin_model_ro, 0.0625)
             if f.result is Result.FAIL]
    # The current WC2 and second-storey WC routes add two more close-to-minimum slopes; the
    # 2026-10-01 north sewer exit put the main and both slab branches at exactly 1/4"/ft.
    # PR-B-ERV-COND left the list on 2026-10-17 and stays off it: >= 0.33"/ft to the utility sink.
    # Kitchen trap arm is intentionally at the 1/4-inch/ft code minimum.
    # New drawn wall arms use the house's explicit zero reserve preference too.
    # The 2026-10-26 web-clearance reroute added the suite WC's 9.19" first leg and its lav arm.
    # PR-A-STUBATH-DRAIN joined 2026-11-01: its drop moved mid-bay to y=19'-7" (W-S-DC2's
    # stud-005) and its flattest leg is 0.311"/ft, +0.061 over the minimum. The 905 vent pass
    # (2026-11-05) added BATH2's tub and shower arms and the suite WC's loop at ~1/4"/ft.
    # 2026-11-07: condensate (sanitary=False) left this check for mep.drain_slope's IMC
    # 307.2.1 floor + 1/4 ADVISORY, taking PR-B-COND and PR-M-COND-HEADS off the list.
    # 2026-11-09: PR-M-S-SUITE-DRAIN's new legs past EQ-B-WH run at ~0.27"/ft.
    # 2026-11-10: PR-S-VANITY-LAV2-ARM's cabinet leg to its 2" junction, 0.306"/ft.
    # 2026-11-25 (basement replan): PR-B-BATH-DRAIN retired and the WC's own arm now falls
    # 0.315"/ft, so two left the list; PR-B-SAUNA-DRAIN (the one 3" branch) stays at 1/4.
    # 2026-12-21 (bath mirrored): the shower (0.276) and the floor drain's 2" lead (0.300) joined.
    assert len(fails) == 23
    assert all(f.severity is Severity.WARN for f in fails), "ADVISORY, not a permit blocker"


@pytest.mark.catlin
def test_catlin_authors_zero_and_is_clean(catlin_plan, catlin_model_ro) -> None:
    """The house's own number, with the argument in ``preferences.toml`` beside it: the
    basement head budget is spent and there is nothing to buy the margin with."""
    from typehaus.preferences import load_preferences

    assert load_preferences(CATLIN).mep.min_drain_slope_margin_in_per_ft == 0.0
    findings = _run(catlin_plan, catlin_model_ro)
    assert not [f for f in findings if f.result is Result.FAIL]
    assert findings


def test_the_margin_prints_on_pass_too(catlin_plan, catlin_model_ro) -> None:
    """**Most of this check's value.** "0.779"/ft, +0.529"/ft over the minimum" is the fact
    BLD-05 needed and could not get; a check that only spoke when unhappy would leave
    catlin's twelve thin runs as invisible as they were."""
    findings = _run(catlin_plan, catlin_model_ro)
    suite = next(f for f in findings if "PR-M-S-SUITE-WC-DRAIN" in f.element_tags)
    assert suite.result is Result.PASS
    # 0.30" over the 14.344" north leg since the flange moved 1/2" south (2026-12-24), 0.260"/ft
    # over 13.844" from 2026-11-06;
    # 0.256"/ft on a 4.69" east leg from 2026-11-05, 0.326"/ft over 9.19" from 2026-10-30, 0.261"/ft after the south leg moved to x=144
    # (2026-10-26), 1.185"/ft before that, 1.083"/ft before the tie dropped, 0.779"/ft before
    # the stack moved.
    assert '0.251"/ft' in suite.message
    assert '+0.001"/ft over' in suite.message


def test_pr_b_sauna_drain_is_the_run_bld05_was_reaching_for(
        catlin_plan, catlin_model_ro) -> None:
    """Exactly the code minimum, zero in hand, buried under a slab — the run BLD-05 actually
    named. The suite WC it was contrasted with is thin too since 2026-10-26, but not zero.
    Since 2026-11-25 the 1/4"/ft part is the bath group's one 3" branch, PR-B-SAUNA-DRAIN."""
    findings = _run(catlin_plan, catlin_model_ro)
    assert _margin_of(findings, "PR-B-SAUNA-DRAIN") == pytest.approx(0.0, abs=1e-9)
    assert _margin_of(findings, "PR-M-S-SUITE-WC-DRAIN") == pytest.approx(0.001, abs=1e-9)


def test_it_never_restates_the_code_minimum(catlin_plan, catlin_model_ro) -> None:
    """The minimum comes from ``resolve/mep_slope.py``, the same owner ``mep.drain_slope``
    and ``routing/gravity`` read — so the three cannot disagree about what a run is being
    measured against."""
    import inspect

    from typehaus.checks.mep import drain_geometry
    from typehaus.resolve.mep_slope import minimum_drain_slope_in_per_ft

    function = drain_geometry.drain_slope_margin
    source = inspect.getsource(function)
    assert "minimum_drain_slope_in_per_ft" in source
    # The docstring quotes 0.250"/ft as prose; it is the CODE that must not restate it.
    body = source.replace(function.__doc__ or "", "")
    assert "0.25" not in body, "the minimum must not be hardcoded here"

    findings = _run(catlin_plan, catlin_model_ro)
    minimum = minimum_drain_slope_in_per_ft(0.0762)[0]
    assert f'over the {minimum}"/ft minimum' in findings[0].message


def test_a_run_below_the_minimum_is_left_to_drain_slope(
        catlin_plan, catlin_model_ro) -> None:
    """One defect, one finding. A run that does not hold the grade at all is
    ``mep.drain_slope``'s FAIL, and reporting "its margin is negative" beside it says the
    same thing twice."""
    import copy

    from typehaus.quantities import M_PER_IN

    model = copy.copy(catlin_model_ro)
    runs = list(model.pipe_runs)
    index, child = next((i, r) for i, r in enumerate(runs) if r.tag == "PR-B-SAUNA-DRAIN")
    flat = copy.copy(child)
    object.__setattr__(flat, "z_m", [*child.z_m[:-1], child.z_m[-2] - 0.001 * M_PER_IN])
    runs[index] = flat
    object.__setattr__(model, "pipe_runs", tuple(runs))

    findings = _run(catlin_plan, model)
    assert not [f for f in findings if "PR-B-SAUNA-DRAIN" in f.element_tags]


def test_no_drains_is_not_applicable_and_no_gradeable_segment_is_unknown(
        catlin_plan, catlin_model_ro) -> None:
    """N/A is earned from positive evidence of absence; a model that HAS drains and cannot
    measure one is a different, honest, UNKNOWN."""
    import copy

    model = copy.copy(catlin_model_ro)
    object.__setattr__(model, "pipe_runs",
                       tuple(r for r in model.pipe_runs if r.system != "drain"))
    verdict = _run(catlin_plan, model)
    assert len(verdict) == 1 and verdict[0].result is Result.NOT_APPLICABLE

    model = copy.copy(catlin_model_ro)
    stripped = []
    for run in model.pipe_runs:
        if run.system != "drain":
            continue
        blind = copy.copy(run)
        object.__setattr__(blind, "z_m", None)
        stripped.append(blind)
    object.__setattr__(model, "pipe_runs", tuple(stripped))
    verdict = _run(catlin_plan, model)
    assert len(verdict) == 1 and verdict[0].result is Result.UNKNOWN


def test_it_shares_the_vertical_tolerance_with_drain_offset_geometry() -> None:
    """The two must not drift into disagreeing about which segments exist."""
    import inspect

    from typehaus.checks.mep import drain_geometry

    for fn in (drain_geometry.drain_slope_margin,
               drain_geometry.drain_offset_geometry):
        assert "VERTICAL_PLAN_FT" in inspect.getsource(fn)
