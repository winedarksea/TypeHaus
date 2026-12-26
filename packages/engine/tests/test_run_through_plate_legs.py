"""``mep.run_through_plate`` over a whole crossing: legs that turn inside a top plate.

A made-up 16' bearing wall, 9' tall: its upper top plate is 106 1/2" to 108" off the floor.
The run is a 1 1/2" vent, 1.90" outside.
"""

from __future__ import annotations

import pytest
from _helpers import check_context
from test_wall_posts import _plan

from typehaus.checks.mep.routing_bores import run_through_plate
from typehaus.findings import Result
from typehaus.model import inch, pt
from typehaus.model.enums import PipeSystem, StructuralRole
from typehaus.model.mep import PipeRun
from typehaus.model.structure import PlateTie
from typehaus.resolve.mep_plate_loss import plate_loss_m
from typehaus.resolve.model import FramedMember

_STRAIGHT = ((40, -12), (40, 12))
_JOGGED = ((40, -12), (40, -1), (42, 1), (42, 12))
_IN, _FULL, _M = 107.25, 1.9, 0.0254


def _with_run(project, wall_assembly, path, z, *extra):
    run = PipeRun(uid="PP0000PL1", tag="PR-VENT", system=PipeSystem.VENT, material="pvc",
                  diameter=inch(1.5), path=tuple(pt(inch(x), inch(y)) for x, y in path),
                  elevations=tuple(inch(v) for v in z))
    plan = _plan(project, wall_assembly, {}).with_elements("second", ())
    main = [e.model_copy(update={"structural_role": StructuralRole.BEARING}) if e.tag == "W-M"
            else e for e in plan.storey_elements("main")]
    return plan.with_elements("main", (*main, run, *extra))


def _finding(project, wall_assembly, path, z, *extra):
    plan = _with_run(project, wall_assembly, path, z, *extra)
    (found,) = run_through_plate(check_context(plan))
    return found


@pytest.mark.parametrize("path", [_STRAIGHT, _JOGGED])
@pytest.mark.parametrize("centre, result", [
    (_IN, Result.UNKNOWN),                      # all of the ply, face to face: severed
    (108.0, Result.FAIL),                       # 0.95" off its top: 63% of it
    (108.4, Result.PASS),                       # 0.55": 37%
])
def test_a_run_laid_across_the_plate_is_read_whole_however_it_turns(
        project, wall_assembly, path, centre, result) -> None:
    found = _finding(project, wall_assembly, path, [centre] * len(path))
    assert found.result is result, found.message
    assert ("severed" in found.message) is (result is Result.UNKNOWN)


def test_a_riser_that_turns_out_through_one_face_is_more_than_its_own_hole(
        project, wall_assembly) -> None:
    """Straight up it is a 1.90" hole; turned out inside the ply it runs on to the face."""
    up = _finding(project, wall_assembly, ((40, 0), (40, 0)), (90, 120))
    assert up.result is Result.PASS and '1.90" out of' in up.message
    path, z = ((40, 0), (40, 0), (40, 12)), (90, _IN, _IN)
    out = _finding(project, wall_assembly, path, z)
    assert out.result is Result.FAIL and "laid across" in out.message
    tie = PlateTie(uid="PT0000PL1", tag="PTIE", wall="W-M", product="strap")
    assert _finding(project, wall_assembly, path, z, tie).result is Result.PASS


def test_no_move_off_a_crossing_ends_by_severing_the_plate(project, wall_assembly) -> None:
    """An inch north, the riser would draw its level leg right across the ply."""
    from test_run_moves import _typed

    plan = _with_run(project, wall_assembly, ((40, -12), (40, 1), (40, 1)), (_IN, _IN, 120))
    (found,) = run_through_plate(check_context(plan))
    assert found.result is Result.FAIL and "To clear" in found.fix_hint
    for offer in found.fix_hint.split(": ")[-1].split("; or "):
        moved = _typed(plan, f"move: {offer}")
        assert moved is not plan, offer
        assert not {f.result for f in run_through_plate(check_context(moved))} & {
            Result.FAIL, Result.UNKNOWN}, offer


@pytest.mark.parametrize("path, z, takes", [
    (((40, 0), (40, 0)), (90, 120), 1.9),                       # straight up
    (((40, 0), (40, 0), (40, 12)), (90, _IN, _IN), 3.7),        # out: half the ply, half the pipe
    (_JOGGED, (108,) * 4, 5.5 * 0.95 / 1.5),                    # 0.95" deep, all the way over
    (((40, -0.5), (40, 0.5)), (100, 115), 1.904),               # leaning: its width on the level
])
def test_the_wood_a_crossing_takes(path, z, takes) -> None:
    ply = FramedMember("W", "plate-top-0", "plate", "2x6", (0, 0), (5, 0), 106.5 * _M, 108 * _M, 5)
    legs = [((a[0] * _M, a[1] * _M), (b[0] * _M, b[1] * _M), low * _M, high * _M)
            for a, b, low, high in zip(path, path[1:], z, z[1:], strict=False)]
    lost = plate_loss_m(ply, 5.5 * _M, legs, _FULL / 2 * _M, _FULL / 2 * _M)
    assert lost / _M == pytest.approx(takes, abs=0.02)
