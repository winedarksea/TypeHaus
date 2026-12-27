"""A U turn on one level walking surface, stacked over a split one (``_stair_house``)."""

from __future__ import annotations

from dataclasses import replace
from math import hypot
from types import SimpleNamespace

import pytest
from _stair_house import stair_house, stair_of
from shapely.geometry import Polygon

from typehaus.checks.code.residential.stairs import stair_geometry
from typehaus.checks.structural.stairs import stair_riser_uniformity
from typehaus.emit.draw.stair_symbol import member_footprint
from typehaus.findings import Result
from typehaus.quantities import inch
from typehaus.resolve.stairs.landing_joists import post_bearing_in, post_boxes
from typehaus.resolve.stairs.walkline import intermediate_step_elevations, stair_walk_stations


def _geometry(house, stair):
    return [f.result for f in stair_geometry(
        SimpleNamespace(model=SimpleNamespace(stairs=[stair]), plan=house.plan))]


def test_a_level_turn_has_two_equal_flights_and_one_landing_elevation():
    house = stair_house()
    stair = stair_of(house, "ST-LEVEL")
    assert stair.layout == "u_level_landing"
    assert stair.riser_count == 16
    assert stair.riser_height_m == pytest.approx(inch(120 / 16).meters)
    assert stair.going_depth_m == pytest.approx(inch(10).meters)
    members = {member.child_key: member for member in stair.members}
    for flight in ("lower", "upper"):
        assert len([key for key in members if key.startswith(f"tread-{flight}-")]) == 7
    lower, upper = members["landing-lower"], members["landing-upper"]
    # 42" less the head riser board the landing edge stands past.
    assert lower.length_m == pytest.approx(inch(41.25).meters)
    assert upper.length_m == pytest.approx(lower.length_m)
    assert lower.z1_m == pytest.approx(inch((121.5 + 241.5) / 2).meters)
    assert upper.z1_m == pytest.approx(lower.z1_m)
    assert lower.p0[1] == pytest.approx(upper.p0[1])
    assert lower.p1[1] == pytest.approx(upper.p1[1])
    assert Polygon(member_footprint(lower)).distance(Polygon(member_footprint(upper))) < 1e-9
    levels = intermediate_step_elevations(stair)
    assert len(levels) == 15
    assert levels == pytest.approx([stair.base_elevation_m + step * stair.riser_height_m
                                    for step in range(1, 16)])
    # Four deck edges: the lip-closed arrival coincides with one and is kept once.
    assert len([station for station in stair_walk_stations(stair)
                if abs(station[2] - lower.z1_m) < 1e-9]) == 4
    assert _geometry(house, stair) == [Result.PASS]
    assert [finding.result for finding in stair_riser_uniformity(
        SimpleNamespace(model=SimpleNamespace(stairs=[stair])))] == [Result.PASS]


def test_level_landing_rejects_an_uneven_or_missing_half():
    house = stair_house()
    stair = stair_of(house, "ST-LEVEL")
    for members in (
        tuple(replace(member, z1_m=member.z1_m + inch(1).meters)
              if member.child_key == "landing-upper" else member for member in stair.members),
        tuple(member for member in stair.members if member.child_key != "landing-upper"),
    ):
        assert _geometry(house, replace(stair, members=members)) == [Result.FAIL]


@pytest.mark.catlin
def test_catlins_well_wall_ends_a_riser_board_behind_the_landing_edge(catlin_model_ro):
    """An authored well wall, which the fixture does not have."""
    lower = next(m for m in stair_of(catlin_model_ro, "ST-M2S").members
                 if m.child_key == "landing-lower")
    wall = catlin_model_ro.wall("W-M-WELL")
    assert max(y for _x, y in wall.axis) == pytest.approx(lower.p0[1] - inch(0.75).meters)


def test_the_lower_stair_clears_the_level_landing_framing():
    house = stair_house()
    below_stair, above_stair = stair_of(house, "ST-SPLIT"), stair_of(house, "ST-LEVEL")
    overhead = [member for member in above_stair.members
                if member.child_key in {"landing-lower", "landing-upper"}
                or member.child_key.startswith(("landing-joist-", "landing-rim-"))]
    walking = [m for m in below_stair.members if m.category in {"tread", "landing"}]
    gaps = [above.z0_m - below.z1_m for below in walking for above in overhead
            if Polygon(member_footprint(below)).intersects(
                Polygon(member_footprint(above))) and above.z0_m > below.z1_m]
    assert gaps, "the stacked stairs must overlap in plan for this check to count"
    assert min(gaps) >= inch(80).meters
    # Landing supports stay out of the lower stair's walking surfaces.
    for post in (m for m in above_stair.members if m.child_key.startswith("landing-post-")):
        for surface in walking:
            if post.z0_m < surface.z1_m and post.z1_m > surface.z0_m:
                assert not Polygon(member_footprint(post)).intersects(
                    Polygon(member_footprint(surface))), (post.child_key, surface.child_key)


def test_a_rim_shares_no_corner_with_the_edge_joists_on_its_post():
    """``notes/stair_landing_post_hangers.md`` §9: the rim starts past the joist, on a cleat."""
    members = stair_of(stair_house(), "ST-LEVEL").members
    boards = [m for m in members if m.category == "landing_framing"
              and (m.p0 != m.p1 or m.child_key.startswith("cleat-"))]
    for i, a in enumerate(boards):
        for b in boards[i + 1:]:
            assert Polygon(member_footprint(a)).intersection(
                Polygon(member_footprint(b))).area < 1e-6 or a.z0_m >= b.z1_m - 1e-6 \
                or b.z0_m >= a.z1_m - 1e-6, (a.child_key, b.child_key)
    rim = next(m for m in members if m.child_key.startswith("landing-rim-lower")
               and m.connection is None)
    # The trimmed end is the one by the cleat: it must have a post, and the full bearing on it.
    cleat = next(m for m in members if m.child_key.startswith("cleat-"))
    trimmed = min((rim.p0, rim.p1), key=lambda p: hypot(p[0] - cleat.p0[0], p[1] - cleat.p0[1]))
    seat = post_bearing_in(rim, trimmed, post_boxes(members))
    assert seat is not None and seat[1] >= 1.5 - 1e-6


def test_a_split_turn_steps_one_riser_between_its_decks():
    stair = stair_of(stair_house(), "ST-SPLIT")
    decks = [member for member in stair.members if member.category == "landing"]
    assert stair.layout == "u_split_landing" and stair.riser_count == 16
    assert [sum(member.child_key.startswith(f"tread-{flight}-") for member in stair.members)
            for flight in ("lower", "upper")] == [7, 6]
    assert len(decks) == 2
    assert decks[1].z1_m - decks[0].z1_m == pytest.approx(stair.riser_height_m)
