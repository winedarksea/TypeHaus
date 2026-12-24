"""What a winder flight draws on the plan and orders: symbol, wall rail, underside, stock.

Hand figures: ``docs/winder-stair-geometry.md``.
"""

from __future__ import annotations

import math
from functools import cache
from itertools import pairwise

import pytest
from _winder_house import EAST_FACE, HEAD, NORTH_FACE, RAILINGS, SOUTH_EDGE, winder_plan
from shapely.geometry import LineString, Point, box

from typehaus.emit.draw import build_floorplan
from typehaus.emit.draw.scene import Polyline
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.model import WallMountSpec
from typehaus.quantities import inch
from typehaus.resolve import resolve
from typehaus.resolve.railings.frame import _reach_findings
from typehaus.resolve.stairs.walkline import stair_walk_stations
from typehaus.takeoff.bom import bill_of_materials
from typehaus.takeoff.stairs import winder_blank_in

_IN = 0.0254


@pytest.fixture(scope="module")
def model():
    return resolve(winder_plan())[0]


@pytest.fixture(scope="module")
def stair(model):
    return model.stairs[0]


@pytest.fixture(scope="module")
def drawn(model, stair):
    """``drawn(storey)`` -> the stair's own polylines on that plan, by tag."""
    return cache(lambda storey: {
        n.tag: n for n in build_floorplan(model, storey).nodes
        if isinstance(n, Polyline) and n.layer == "A-STAIR" and n.uid == stair.uid})


@pytest.fixture(scope="module")
def bom(model):
    return bill_of_materials(model)


def _surfaces(stair):
    return {m.child_key: m.z1_m for m in stair.members if m.category in ("tread", "winder")}


def _solids(model, tag, part):
    return [s for s in model.solids if s.tag.startswith(f"{tag}-{part}")]


# ----------------------------------------------------------------- the plan symbol
def test_the_departure_plan_cuts_the_flight_and_breaks_it_once(drawn, stair):
    """The cut is 4'-0" over the 10' datum, z 168". Surfaces start at 129" and climb 7 1/2":
    three winders and three treads (to 166 1/2") are under it. The first winder's nosing is
    the fan's own south edge, drawn once, by the outline."""
    plan = drawn("main")
    keys = set(plan) & set(_surfaces(stair))
    assert keys == {"winder-001", "winder-002", "tread-000", "tread-001", "tread-002"}
    south = LineString([(x, 56.5) for x in (245.375, 281.375)])
    assert any(LineString(n.points).buffer(1e-3).covers(south) for tag, n in plan.items()
               if tag.startswith("winder-edge-"))
    breaks = [plan[tag] for tag in sorted(plan) if tag.startswith("ST-W-break")]
    assert [n.tag for n in breaks] == ["ST-W-break-0", "ST-W-break-1"]
    # The break stands where the walk crosses the cut, within a going.
    cut = inch(120).meters + PLAN_CUT_HEIGHT_M
    route = stair_walk_stations(stair)
    lo, hi = next(pair for pair in pairwise(route) if pair[0][2] <= cut < pair[1][2])
    t = (cut - lo[2]) / (hi[2] - lo[2])
    at = [sum(end[j] for end in s[:2]) / 2 / _IN for s in (lo, hi) for j in (0, 1)]
    crossing = Point(at[0] + (at[2] - at[0]) * t, at[1] + (at[3] - at[1]) * t)
    assert LineString(breaks[0].points).distance(crossing) < 10.0


def test_the_arrival_plan_draws_the_flight_in_its_well_and_not_the_turn_under_deck(drawn, stair):
    plan, surfaces = drawn("upper"), set(_surfaces(stair))
    assert surfaces & set(plan) == {k for k in surfaces if k.startswith("tread-")} | {"winder-002"}
    well = box(HEAD, SOUTH_EDGE, EAST_FACE, NORTH_FACE).buffer(0.01)
    assert all(well.covers(LineString(n.points))
               for tag, n in plan.items() if tag.startswith("winder"))
    assert not [tag for tag in plan if "-break" in tag]


def test_the_travel_line_walks_the_fan_with_an_arrow_and_a_tick(drawn, stair):
    """Every vertex is a walking station's midpoint, never one straight run across the fan."""
    plan = drawn("main")
    travel, arrow, tick = (plan[f"ST-W-{part}"] for part in ("travel", "arrow", "start"))
    mids = {(round((a[0] + b[0]) / 2 / _IN, 6), round((a[1] + b[1]) / 2 / _IN, 6))
            for a, b, _ in stair_walk_stations(stair)}
    points = [(round(x, 6), round(y, 6)) for x, y in travel.points]
    assert set(points[:-1]) <= mids and len(points) == len(set(points)) >= 4
    # North up the east wall, then west: the turn is in the line.
    assert points[0][0] - points[-1][0] > 40 and points[-1][1] - points[0][1] > 24
    assert len(arrow.points) == 3 and arrow.points[1] == travel.points[-1]
    (ax, ay), (bx, by) = tick.points
    (px, py), (qx, qy) = travel.points[:2]
    assert math.dist(((ax + bx) / 2, (ay + by) / 2), (px, py)) < 1e-6
    assert abs((bx - ax) * (qx - px) + (by - ay) * (qy - py)) < 1e-6


# ----------------------------------------------------------------- the wall rail
def test_the_wall_rail_climbs_the_turn_as_one_bar(model):
    """36" over the first nosing (165" at y 56 1/2"), never falling, no station out of step
    with its neighbours: the straight run must not borrow the fan's elevation below it."""
    [rail] = _solids(model, "RL-HAND", "RAIL")
    path = rail.sweep.path
    assert all(a[2] <= b[2] + 1e-9 for a, b in pairwise(path))
    first = inch(56.5).meters
    a, b = next((a, b) for a, b in pairwise(path) if a[1] <= first <= b[1] and a[1] != b[1])
    assert a[2] + (b[2] - a[2]) * (first - a[1]) / (b[1] - a[1]) == pytest.approx(
        inch(165).meters, abs=inch(1 / 8).meters)
    zs = []
    for a, b in pairwise(path):
        steps = max(math.ceil(math.dist(a[:2], b[:2]) / 0.25), 1)
        zs += [a[2] + (b[2] - a[2]) * k / steps for k in range(steps)]
    kinks = sorted(abs(m - (lo + hi) / 2) for lo, m, hi in zip(zs, zs[1:], zs[2:], strict=False))
    assert kinks[-2] < inch(3).meters  # the flight junction is the one real kink
    assert not _solids(model, "RL-HAND", "POST")


def test_an_arm_past_its_brackets_reach_warns():
    rail = next(r for r in RAILINGS if r.tag == "RL-HAND")
    spec = WallMountSpec(bracket_product="B", projection_min=inch(2), projection_max=inch(2.5),
                         source="test")
    assert not _reach_findings(rail, 0, inch(2.5).meters, spec)
    [warn] = _reach_findings(rail, 0, inch(3).meters, spec)
    assert warn.check_id == "geometry.railing_bracket_reach"


def test_the_wall_mount_names_its_parts_and_the_skirt_is_cut_level(model):
    assert {s.product for s in _solids(model, "RL-HAND", "BRACKET")} == {"BRACKET-1"}
    assert {s.product for s in _solids(model, "RL-HAND", "RETURN")} == {"RETURN-1"}
    skirt = _solids(model, "RL-SKIRT", "PANEL")
    assert max(s.z1_m for s in skirt) == pytest.approx(inch(227.375).meters)


# ----------------------------------------------------------------- the underside
def test_the_underside_boards_the_straight_flight_and_never_the_boxes(model, stair):
    boards = {m.child_key: m for m in stair.members if m.category == "stair_soffit"}
    assert "soffit-flight" in boards and not any("winder" in key for key in boards)
    ceiling = next(c.z0_m for c in model.ceilings if c.room_ref == "RM-STUDY")
    faces = [m for key, m in boards.items() if "-face-" in key]
    assert faces and max(m.z1_m for m in faces) <= ceiling + 1e-4
    # 14.84" plumb (11 7/8" at 7 1/2:10) puts the board's foot at 224.875", under the 227.5" ceiling.
    head = boards["soffit-flight-head"]
    assert (head.z0_m, head.z1_m) == pytest.approx((inch(224.875).meters, ceiling), abs=1e-4)
    [flight] = [u for u in stair.undersides if u.role == "flight"]
    assert len(flight.free_edges) == 2 and flight.coating == "latex-paint"


# ----------------------------------------------------------------- the stock
def test_a_winder_blank_is_its_outline_with_the_grain_on_the_nosing(stair):
    """The note's three panels, projected along and square to their nosings."""
    winders = sorted((m for m in stair.members if m.category == "winder"),
                     key=lambda m: m.child_key)
    assert [winder_blank_in(m, stair.nosing_depth_m) for m in winders] == [
        pytest.approx(b, abs=0.01) for b in ((29.17, 36.0), (29.89, 54.02), (25.53, 45.65))]


def test_every_piece_is_milled_and_none_is_a_landing(bom):
    rows = [r for r in bom["hardwood"] if r["tags"] == ["ST-W"]]
    pieces = {use: sum(r["pieces"] for r in rows if r["use"] == use)
              for use in {r["use"] for r in rows}}
    assert (pieces["stair tread"], pieces["stair winder"], pieces["stair riser"]) == (12, 3, 16)
    for row in rows:
        if row["use"] in ("stair tread", "stair winder"):
            assert row["finished_thickness_in"] == pytest.approx(1.0)
            assert (row["nominal_stock"], row["milling_profile"]) == ("5/4", "bullnose")
    # Two raked risers cross the fan: 36" across by 20" along, 41.18" long.
    assert sorted({r["finished_length_in"] for r in rows if r["use"] == "stair riser"}) == [
        36.0, pytest.approx(math.hypot(36, 20), abs=0.01)]
    # The installer's row states the same 1" board the mill cuts, not the box's 2x.
    assert {(r["use"], r["thickness_in"]) for r in bom["stair_treads"] if r["tags"] == ["ST-W"]
            and r["use"] == "winder"} == {("winder", 1.0)}
    [finish] = bom["stair_finish"]
    assert (finish["treads"], finish["risers"], finish["landing_decks"]) == (15, 16, 0)


def test_the_raked_skirt_bills_one_lite_not_pickets(model, bom):
    """A rake draws its bay as stepped bands, but the bay is one sheet."""
    [row] = [r for r in bom["railings"] if r["tags"] == ["RL-SKIRT"]]
    assert len(_solids(model, "RL-SKIRT", "PANEL")) > row["panel_count"] == 1
    assert row["panel_area_sqft"] > 0 and not row.get("baluster_count")


def test_a_winder_nosing_under_a_strip_of_deck_is_drawn_either_side_of_it():
    from types import SimpleNamespace

    from typehaus.emit.draw.scene import SceneBuilder
    from typehaus.emit.draw.stair_symbol import _emit_risers, _SegmentLedger

    winder = SimpleNamespace(category="winder", plan_outline=None, child_key="winder-1",
                             nosing_line=((0.0, 0.0), (1.0, 0.0)))
    b = SceneBuilder("plan")
    _emit_risers(b, SimpleNamespace(uid="S"), {"f": [winder]}, _SegmentLedger(),
                 box(0.4, -1, 0.6, 1))
    spans = sorted(tuple(round(x * _IN, 3) for x, _ in node.points) for node in b._nodes)
    assert spans == [(0.0, 0.4), (0.6, 1.0)]
