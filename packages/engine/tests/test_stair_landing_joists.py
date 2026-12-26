"""A U-stair landing's joists stop at the rim faces and hang there (``_stair_house``)."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _stair_house import stair_house, stair_of

from typehaus.checks.structural.landing_rim_support import landing_rim_support
from typehaus.findings import Result
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.landing_hung import landing_hung_connections
from typehaus.quantities import M_PER_IN
from typehaus.resolve.stairs import landing_joists as landing_joist_module
from typehaus.resolve.stairs.landing_joists import joist_offsets, trim_landing_joists
from typehaus.takeoff.hangers import joist_hanger_rows


def _joist_findings(model):
    context = SimpleNamespace(plan=model.plan, model=model, preferences=None)
    return [f for f in landing_rim_support(context) if ":landing-joist-" in f.message]


def _with_joist(model, key, **changes):
    stairs = [replace(stair, members=tuple(
        replace(m, **changes) if stair.tag == "ST-LEVEL" and m.child_key == key else m
        for m in stair.members)) for stair in model.stairs]
    return replace(model, stairs=stairs)


def test_a_joist_hangs_at_both_rim_faces_and_carries_half_its_strip():
    """Lower joist 001: stations 113.625, 128.75 and 144.75 in give (15.125 + 16) / 2 = 15.5625 in
    of deck; 42 in between rim faces. 52 psf x 1.2969 ft x 3.5 ft / 2 = 118 lb against 610."""
    model = stair_house()
    ends = [c for c in landing_hung_connections(model)
            if c.member_key == "STLEVEL001:landing-joist-lower-001"]
    assert sorted(c.point_m[0] / M_PER_IN for c in ends) == pytest.approx([69.0, 111.0])
    [worst] = [f for f in _joist_findings(model) if "ST-LEVEL" in f.message]
    assert worst.result is Result.PASS
    assert "118 lb" in worst.message and "vs 610 lb" in worst.message
    # Two interior joists a half; the edge joists stand on the corner posts.
    hung = Counter(c.member_key.split(":")[0] for c in landing_hung_connections(model))
    assert hung["STLEVEL001"] == 8
    billed = sum(row["count"] for row in joist_hanger_rows(
        model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection) if row["part_number"] == "LUC26Z")
    assert billed == sum(hung.values())


def test_the_shared_rim_takes_no_two_hangers_back_to_back():
    members = {m.child_key: m for m in stair_of(stair_house(), "ST-LEVEL").members}
    for index in ("001", "002"):
        lower, upper = (members[f"landing-joist-{half}-{index}"].p0[1] / M_PER_IN
                        for half in ("lower", "upper"))
        assert lower - upper == pytest.approx(2.0)


def test_joist_stations_keep_the_spacing_and_leave_room_for_the_last_hanger():
    inches = [o / M_PER_IN for o in joist_offsets(49.875 * M_PER_IN, 16 * M_PER_IN)]
    assert inches == pytest.approx([0, 16, 32, (32 + 49.875) / 2, 49.875])
    inches = [o / M_PER_IN for o in joist_offsets(
        48 * M_PER_IN, 16 * M_PER_IN, [16 * M_PER_IN, 32 * M_PER_IN])]
    assert inches == pytest.approx([0, 14, 30, 39, 48])


def test_a_joist_end_on_an_authored_column_keeps_its_bearing(monkeypatch):
    """A column topping out under the joist carries it with 1 1/2" or more; with less, or
    topping out lower, the end is cut to the rim and hung."""
    members = stair_of(stair_house(), "ST-LEVEL").members
    joist = next(m for m in members if m.child_key == "landing-joist-lower-001")
    x, y = max(joist.p0[0], joist.p1[0]), joist.p0[1]
    long = replace(joist, p0=(min(joist.p0[0], joist.p1[0]), y), p1=(x + M_PER_IN, y))
    grown = tuple(long if m is joist else m for m in members)
    for bearing, drop, kept in ((2.0, 0.0, True), (1.25, 0.0, False), (2.0, 1.0, False)):
        box = (x + (1.0 - bearing) * M_PER_IN, y - 0.1, x + 0.1, y + 0.1)
        monkeypatch.setattr(landing_joist_module, "_authored_post_spans",
                            lambda _, box=box, drop=drop: [(box, 0.0, joist.z0_m - drop * 0.0254)])
        got = next(m for m in trim_landing_joists(stair_house(), grown)
                   if m.child_key == joist.child_key)
        assert got.p1[0] == pytest.approx(x + M_PER_IN if kept else x), (bearing, drop)


@pytest.mark.parametrize("spacing", [16.0, 24.0])
def test_no_landing_depth_stretches_a_bay_or_sets_two_hangers_together(spacing):
    """36" to 60" by the 1/8": every bay within the spacing, 4" beside the last joist, and 2"
    between hangers back to back on the shared rim."""
    for eighth in range(36 * 8, 60 * 8 + 1):
        depth = eighth / 8 * M_PER_IN
        lower = joist_offsets(depth, spacing * M_PER_IN)
        upper = joist_offsets(depth, spacing * M_PER_IN, lower[1:-1])
        for row in (lower, upper):
            bays = [(b - a) / M_PER_IN for a, b in zip(row, row[1:], strict=False)]
            assert max(bays) <= spacing + 1e-6 and min(bays) >= 4.0 - 1e-6, eighth / 8
        gaps = [abs(a - b) / M_PER_IN for a in lower[1:-1] for b in upper[1:-1]]
        assert min(gaps) >= 2.0 - 1e-6, eighth / 8


def test_a_joist_with_no_listed_hanger_is_unknown_and_a_loose_end_fails():
    model = stair_house()
    key = "landing-joist-lower-001"
    unlisted = _joist_findings(_with_joist(model, key, profile="1.75x9.25 LVL"))
    assert [f.result for f in unlisted if key in f.message] == [Result.UNKNOWN] * 2
    joist = next(m for m in stair_of(model, "ST-LEVEL").members if m.child_key == key)
    short = (joist.p0[0] + M_PER_IN, joist.p0[1])
    loose = _joist_findings(_with_joist(model, key, p0=short))
    assert [f.result for f in loose if "meets no rim" in f.message] == [Result.FAIL]


@pytest.mark.parametrize("width, result", [("1.75", Result.PASS), ("1.25", Result.UNKNOWN)])
def test_the_corner_angle_needs_wood_as_thick_as_its_screws(width, result):
    """A 11 7/8" edge hangs below its 2x8 rim on an L70Z, whose SD9112 are 1 1/2" long."""
    model, key = stair_house(), "landing-joist-lower-001"
    joist = next(m for m in stair_of(model, "ST-LEVEL").members if m.child_key == key)
    deep = _with_joist(model, key, profile=f"{width}x11.875 LVL",
                       z0_m=joist.z1_m - 11.875 * M_PER_IN)
    got = [f for f in _joist_findings(deep) if "L70Z" in f.message and key in f.message]
    assert got and {f.result for f in got} == {result}, [f.message for f in got]


@pytest.mark.catlin
def test_catlins_landing_edges_match_the_hand_note(catlin_ctx):
    """Note section 8: the LVL's wall end on an L70Z, 307 and 351 lb; 2x8 ends on LUC26Z."""
    got = {(m[1], m[2]): (int(m[3]), int(m[4])) for f in _joist_findings(catlin_ctx.model)
           if (m := re.search(r"(ST-\w+):\S+ on landing-rim\S+ \((\w+)\): (\d+) lb .* vs (\d+)",
                              f.message))}
    assert got == {("ST-B2M", "L70Z"): (307, 415), ("ST-B2M", "LUC26Z"): (307, 610),
                   ("ST-M2S", "L70Z"): (351, 415), ("ST-M2S", "LUC26Z"): (340, 610)}
