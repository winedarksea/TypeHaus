"""``mep.vent_grade`` / ``mep.vent_grade_margin`` against ``notes/vent_grade_basis.md``.

UPC 905.1 asks a vent to be free of drops and sags and to drip back to the drainage pipe by
gravity, and nothing in ``checks/mep/`` read a vent's profile at all: a run that zig-zagged
over one duct and back under the next passed every rule in the house. Every number asserted
below is hand-worked in the note, section by section.
"""

from __future__ import annotations

import copy

import pytest
from _helpers import check_context

from typehaus.checks.mep.vent_geometry import (
    _MIN_VENT_GRADE_IN_PER_FT,
    vent_grade,
    vent_grade_margin,
)
from typehaus.findings import Result, Severity
from typehaus.quantities import M_PER_IN


def _grade(model):
    return vent_grade(check_context(model=model))


def _margin(model):
    return vent_grade_margin(check_context(model=model))


def _for(findings, tag):
    return next(f for f in findings if tag in f.element_tags)


def _vent_index(model, tag) -> int:
    return next(i for i, r in enumerate(model.pipe_runs) if r.tag == tag)


def _with_run(model, index, run):
    clone = copy.copy(model)
    runs = list(clone.pipe_runs)
    runs[index] = run
    object.__setattr__(clone, "pipe_runs", tuple(runs))
    return clone


@pytest.mark.catlin
def test_catlin_vents_all_pass_the_code_check(catlin_model_ro) -> None:
    """Note §3: nothing in this house drops or sags on its way to a terminal."""
    findings = _grade(catlin_model_ro)
    # includes powder basin and local kitchen protecting vents, and since 2026-11-01 the
    # five trap-arm risers in plan/mep_vent_tees.py, and since 2026-11-02 the C6-E7 vent tees,
    # and since 2026-11-05 the BATH2 tub's and the suite lav's and tub's, and since 2026-12-01
    # the washer standpipe's (PR-M-WASH-VENT)
    assert len(findings) == 32
    assert all(f.result is Result.PASS for f in findings)
    assert all(f.code_ref == "UPC 2018 905.1" for f in findings)


def test_the_citation_is_the_upc_and_not_the_irc(catlin_model_ro) -> None:
    """Minn. R. 1309.0010 subp. 3.D deletes IRC chapters 25-33, and P3104 is in chapter 31 —
    the same correction ``mep.drain_slope`` carries for 708.0 vs P3005.3."""
    from typehaus.checks.mep import vent_geometry

    assert "905.1" in vent_geometry._VENT_CODE
    assert "P3104" not in vent_geometry._VENT_CODE


def test_kitchen_vent_profile_is_the_note_section_1(catlin_model_ro) -> None:
    """Note §1, segment by segment: five authored rises off six authored elevations."""
    run = catlin_model_ro.pipe_runs[_vent_index(catlin_model_ro, "PR-M-KITCH-VENT")]
    elevations = [z / M_PER_IN for z in run.z_m]
    assert elevations == pytest.approx(
        [111.0, 112.0, 112.5, 114.45, 115.9, 116.0], abs=1e-6)
    rises = [b - a for a, b in zip(elevations, elevations[1:], strict=False)]
    assert rises == pytest.approx([1.0, 0.5, 1.95, 1.45, 0.1], abs=1e-6)
    assert _for(_grade(catlin_model_ro), "PR-M-KITCH-VENT").result is Result.PASS


def test_the_kitchen_vents_flattest_leg_is_the_advisory(catlin_model_ro) -> None:
    """0.500" over 16.79 ft = 0.030"/ft (17.06 ft until its J12 pocket move, 2026-11-06) —
    under a quarter of the house's 1/8"/ft, and
    still a PASS, because 905.1 states a direction and no figure."""
    finding = _for(_margin(catlin_model_ro), "PR-M-KITCH-VENT")
    assert finding.result is Result.PASS
    assert finding.message.startswith("ADVISORY — ")
    assert '0.030"/ft at its flattest (segment 1, 16.79 ft of plan)' in finding.message


def test_bath2_vent_grades_through_both_branches(
        catlin_model_ro) -> None:
    """Note §2. 87" of plan rising 3.6" to clear D-pocket framing; its flattest leg holds
    0.013"/ft (0.014 before the 2026-11-08 trunk re-lane). Read through the start/end
    branch it is one 0.491"/ft line, and still a PASS."""
    index = _vent_index(catlin_model_ro, "PR-M-BATH2-VENT")
    run = catlin_model_ro.pipe_runs[index]
    assert run.length_m * 3.280839895 == pytest.approx(7.332, abs=2e-3)
    resolved = _for(_margin(catlin_model_ro), "PR-M-BATH2-VENT")
    assert '0.013"/ft' in resolved.message

    blind = copy.copy(run)
    object.__setattr__(blind, "z_m", None)
    legacy = _for(_margin(_with_run(catlin_model_ro, index, blind)), "PR-M-BATH2-VENT")
    assert '0.491"/ft' in legacy.message
    assert _for(_grade(_with_run(catlin_model_ro, index, blind)),
                "PR-M-BATH2-VENT").result is Result.PASS


def test_four_runs_clear_the_house_grade(catlin_model_ro) -> None:
    """Every vent clears 1/8 inch/ft but the attic bar's header, which MN 905.3's rim line and
    the stack tee pin to ~0.1 (2026-11-05), and PR-B-SAUNA-VENT north of y=19'-0", which has 2.6"
    under the joists for the 2.9" that 1/8"/ft wants (note §3, 2026-12-21).
    Its header over the bath, four fixtures' vent, does clear it.
    The bath's WC vent is a plumb stub."""
    findings = _margin(catlin_model_ro)
    assert _MIN_VENT_GRADE_IN_PER_FT == 0.125
    plain = [f for f in findings if not f.message.startswith("ADVISORY — ")]
    assert {t for f in plain for t in f.element_tags} == {
        "PR-B-BATH-VENT", "PR-B-SAUNA-FD-VENT", "PR-M-KITCH-LOCAL-VENT",
        "PR-M-BATH2-TUB-VENT",  # its 45 offset (2026-12-26); plumb before
        "PR-A-STUBATH-LAV-REVENT", "PR-M-BATH2-LAV-VENT", "PR-A-STUBATH-SH-VENT",
        "PR-A-STUBATH-WC-VENT", "PR-S-VANITY-VENT", "PR-S-BATH1-LAV-VENT",
        "PR-S-SUITEBATH-WC-VENT", "PR-S-SUITEBATH-LAV-VENT",
        "PR-S-BATH1-WC-VENT", "PR-S-BATH1-SH-VENT",
        "PR-A-STUBATH-SH-TEE", "PR-M-WASH-VENT",
        "PR-S-SUITEBATH-TUB-VENT", "PR-M-BATH1-WC-VENT"}  # their offsets (2026-12-27)
    assert '1.518"/ft' in _for(findings, "PR-B-BATH-VENT").message
    assert '0.097"/ft' in _for(findings, "PR-A-STUBATH-VENT").message
    assert _for(findings, "PR-A-BAR-VENT").message.startswith("ADVISORY — ")
    assert _for(findings, "PR-B-SAUNA-VENT").message.startswith("ADVISORY — ")
    sauna = catlin_model_ro.pipe_runs[_vent_index(catlin_model_ro, "PR-B-SAUNA-VENT")]
    legs = list(zip(sauna.path, sauna.path[1:], sauna.z_m, sauna.z_m[1:], strict=False))[1:5]
    for (x0, y0), (x1, y1), z0, z1 in legs:
        assert (z1 - z0) / (abs(x1 - x0) + abs(y1 - y0)) * 12.0 >= 0.125
    assert all(f.result is Result.PASS for f in findings), "advisory never FAILs"


def test_a_sag_fails_and_the_margin_stays_quiet(catlin_model_ro) -> None:
    """Drop the kitchen vent's fourth vertex a foot: it rises, falls, rises — a low point,
    which is the defect the check exists for. One defect, one finding: the margin check
    leaves a run with a drop in it to ``mep.vent_grade``."""
    index = _vent_index(catlin_model_ro, "PR-M-KITCH-VENT")
    run = catlin_model_ro.pipe_runs[index]
    sagged = copy.copy(run)
    z = list(run.z_m)
    z[3] = z[3] - 12.0 * M_PER_IN
    object.__setattr__(sagged, "z_m", z)
    model = _with_run(catlin_model_ro, index, sagged)

    finding = _for(_grade(model), "PR-M-KITCH-VENT")
    assert finding.result is Result.FAIL
    assert finding.severity is Severity.ERROR
    assert "low point" in finding.message
    assert not [f for f in _margin(model) if "PR-M-KITCH-VENT" in f.element_tags]


def test_a_run_drawn_backwards_says_so(catlin_model_ro) -> None:
    """A vent authored terminal-first falls throughout; reporting that as five sags would
    describe one authoring mistake five times."""
    index = _vent_index(catlin_model_ro, "PR-M-KITCH-VENT")
    run = catlin_model_ro.pipe_runs[index]
    flipped = copy.copy(run)
    object.__setattr__(flipped, "path", tuple(reversed(run.path)))
    object.__setattr__(flipped, "z_m", list(reversed(run.z_m)))
    finding = _for(_grade(_with_run(catlin_model_ro, index, flipped)), "PR-M-KITCH-VENT")
    assert finding.result is Result.FAIL
    assert "FALLS over its whole length" in finding.message


def test_a_riser_holds_no_grade_and_no_margin(catlin_model_ro) -> None:
    """``VERTICAL_PLAN_FT`` is shared with ``mep.drain_slope``, so the three checks cannot
    disagree about which segments exist. A run that is all riser is graded by neither."""
    import inspect

    from typehaus.checks.mep import vent_geometry

    assert "VERTICAL_PLAN_FT" in inspect.getsource(vent_geometry)
    index = _vent_index(catlin_model_ro, "PR-A-BAR-VENT")
    run = catlin_model_ro.pipe_runs[index]
    stack = copy.copy(run)
    object.__setattr__(stack, "path", (run.path[0], run.path[0], run.path[0]))
    object.__setattr__(stack, "z_m", list(run.z_m[:3]))
    model = _with_run(catlin_model_ro, index, stack)
    assert _for(_grade(model), "PR-A-BAR-VENT").result is Result.PASS
    assert not [f for f in _margin(model) if "PR-A-BAR-VENT" in f.element_tags]


def test_no_vents_is_not_applicable_and_no_elevations_is_unknown(catlin_model_ro) -> None:
    """N/A is earned from positive evidence of absence; a model that HAS vents and cannot
    read one is a different, honest, UNKNOWN."""
    model = copy.copy(catlin_model_ro)
    object.__setattr__(model, "pipe_runs",
                       tuple(r for r in model.pipe_runs if r.system != "vent"))
    verdict = _grade(model)
    assert len(verdict) == 1 and verdict[0].result is Result.NOT_APPLICABLE
    assert _margin(model)[0].result is Result.NOT_APPLICABLE

    model = copy.copy(catlin_model_ro)
    blinded = []
    for run in model.pipe_runs:
        if run.system != "vent":
            continue
        blind = copy.copy(run)
        object.__setattr__(blind, "z_m", None)
        object.__setattr__(blind, "z_start_m", None)
        object.__setattr__(blind, "z_end_m", None)
        blinded.append(blind)
    object.__setattr__(model, "pipe_runs", tuple(blinded))
    assert all(f.result is Result.UNKNOWN for f in _grade(model))
    verdict = _margin(model)
    assert len(verdict) == 1 and verdict[0].result is Result.UNKNOWN
