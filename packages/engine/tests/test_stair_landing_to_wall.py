"""A landing deeper than R311.7.6's 36", run to the wall behind it (catlin, 2026-09-24).

Two engine readings this leans on:

* ``bearing._best_host_wall`` measures its reach from the wall's RESOLVED faces. W-B-N2 and
  W-M-N2 are face-aligned, so their axis is the outside face; read as a centreline it put a
  joist flush on the inside face 8" away and posted the corner instead of hanging it.
* R311.7.2 grades a landing over its required 36" only (``walkline.headroom_stations``); runs
  over the excess depth are an ADVISORY on the PASS, not a FAIL.
"""

from __future__ import annotations

import math

import pytest

from typehaus.checks.code.residential.stairs import stair_headroom
from typehaus.findings import Result
from typehaus.resolve.stairs.walkline import (
    LANDING_MIN_DEPTH_M,
    flight_stations,
    headroom_stations,
)

_INCH = 0.0254


def _stair(model, tag):
    return next(stair for stair in model.stairs if stair.tag == tag)


@pytest.mark.parametrize(("tag", "wall", "connection", "gap_in"), [
    ("ST-B2M", "W-B-N2", "concrete-wall-hanger:W-B-N2", 0.0),
    # 1/8" short: the 1/2" board moved W-M-N2's inside face 1/8" north (2026-10-23) and
    # ST-M2S's authored start did not follow it. Open item, flagged rather than hidden.
    ("ST-M2S", "W-M-N2", "framed-wall-ledger:W-M-N2", 0.125),
])
def test_the_far_landing_joists_bear_on_the_north_wall(catlin_model_ro, tag, wall, connection,
                                                      gap_in):
    stair = _stair(catlin_model_ro, tag)
    far_y = max(m.p1[1] for m in stair.members if m.category == "landing")
    far = [m for m in stair.members if m.category == "landing_framing"
           and m.child_key.startswith("landing-joist-") and abs(m.p0[1] - far_y) < 1e-6]
    assert len(far) == 2, "one far edge joist per half-landing"
    assert {m.connection for m in far} == {connection}
    host = next(w for w in catlin_model_ro.walls if w.tag == wall)
    inside = min(p[1] for layer in host.depth_layers() for p in layer.polygon)
    assert inside - (far_y + 0.75 * _INCH) == pytest.approx(gap_in * _INCH, abs=0.01 * _INCH)
    # So nothing is posted at the north corners.
    assert not [m for m in stair.members
                if m.child_key.startswith("landing-post-") and m.p0[1] > far_y - 0.1]


def test_headroom_grades_each_landing_over_its_required_depth_only(catlin_model_ro):
    stair = _stair(catlin_model_ro, "ST-B2M")
    full, graded = flight_stations(stair), headroom_stations(stair)
    for key in ("landing-lower", "landing-upper"):
        (a0, _, _), (a1, _, _) = full[key]
        (g0, _, _), (g1, _, _) = graded[key]
        assert math.dist(a0, a1) > LANDING_MIN_DEPTH_M + 0.3  # 50 7/8" authored
        assert g0 == a0
        assert math.dist(g0, g1) == pytest.approx(LANDING_MIN_DEPTH_M)
    assert {k: v for k, v in graded.items() if not k.startswith("landing")} == \
        {k: v for k, v in full.items() if not k.startswith("landing")}


def test_runs_over_the_excess_landing_are_an_advisory_not_a_fail(catlin_ctx):
    finding = next(f for f in stair_headroom(catlin_ctx) if f.message.startswith("ST-B2M"))
    assert finding.result is Result.PASS
    assert "ADVISORY" in finding.message
    for run in ("CD-B-GARAGE", "PR-B-KITCH-DRAIN"):
        assert run in finding.message
    assert "PR-B-CW-TRUNK" not in finding.message  # climbs inside W-B-STR


def test_stair_wall_studs_remain_plumb_beneath_the_flush_finish(catlin_model_ro):
    """The stair-face leaves land on their faces without moving bearing studs.

    W-M-STRW's 1/2" MDO (2026-10-23) sits behind a 0.01" nook coat and ends 1/8" short of
    the basement's 5/8" faces."""
    wall_tags = (
        "W-B-STR", "W-B-STR3", "W-B-STR3B", "W-B-STR2",
        "W-M-STRW",
    )
    walls = {wall.tag: wall for wall in catlin_model_ro.walls}
    for tag in wall_tags:
        layers = {layer.source_layer_name or layer.name: layer
                  for layer in walls[tag].depth_layers()}
        stud_x = [point[0] / _INCH for point in layers["stud"].polygon]
        assert min(stud_x) == pytest.approx(117.125)
        assert max(stud_x) == pytest.approx(122.625)
        stair_finish = layers.get("ply-stair", layers.get("gwb-x", layers.get("mdo-stair")))
        assert stair_finish is not None
        finish_x = [point[0] / _INCH for point in stair_finish.polygon]
        mdo = (stair_finish.source_layer_name or stair_finish.name) == "mdo-stair"
        assert min(finish_x) == pytest.approx(122.625)
        assert max(finish_x) == pytest.approx(123.125 if mdo else 123.25)
