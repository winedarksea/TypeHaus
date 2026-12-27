"""Wall drain columns and the over-dig (resolve/wall_column.py, resolve/excavation*.py).

The catlin numbers are oracled against houses/catlin/notes/foundation_aggregate_and_backfill.md.
"""

from __future__ import annotations

import itertools

import pytest
from _helpers import CATLIN
from shapely.geometry import Point, Polygon, box

from typehaus.pricing.price_file import load_prices
from typehaus.resolve.excavation import dug_plan_at
from typehaus.resolve.excavation_slices import Hole, levels, slice_hole
from typehaus.takeoff.excavation import excavation_takeoff

#: The hand note's totals (§6-7), and how close a modelled number must land. Cut, cap and
#: the rows built on them differ for the reason §7 states (per-bed cones topped at their own
#: grade); each tolerance sits just over that stated gap. §7d (2026-11-05) for the deeper strips,
#: §7e (2026-11-23) for the raised-garden bases 4" lower, §7g for the stone beside the footings.
HAND = {"drain-column-stone": (50.7, 0.01), "drain-column-geotextile": (1419.0, 0.01),
        "cut": (1073.1, 0.015), "backfill": (377.6, 0.01), "cap": (68.1, 0.10),
        "haul-off": (791.0, 0.01)}


def _columns(model):
    return [s for s in model.solids if s.category == "drain_column"]


def test_columns_close_corners_never_double_and_stay_out_of_the_beds(catlin_model_ro):
    columns = _columns(catlin_model_ro)
    assert columns
    for a, b in itertools.combinations(columns, 2):
        if min(a.z1_m, b.z1_m) - max(a.z0_m, b.z0_m) > 1e-6:
            assert Polygon(a.outline).intersection(Polygon(b.outline)).area < 1e-4, (a.tag, b.tag)
    for column, bed in itertools.product(columns, catlin_model_ro.footing_beddings):
        if min(column.z1_m, bed.z1_m) - max(column.z0_m, bed.stone_z0_m) > 1e-6:
            overlap = Polygon(column.outline).intersection(Polygon(bed.outline)).area
            assert overlap < 1e-4, (column.tag, bed.tag)  # m2: rounding slivers only
    # The house's outside corners are stone: a point just off each one, diagonally.
    house = [c for c in columns if c.tag.startswith("FB-B-")]
    x0 = min(x for c in house for x, _ in c.outline)
    x1 = max(x for c in house for x, _ in c.outline)
    y1 = max(y for c in house for _, y in c.outline)
    for corner in ((x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05)):
        assert any(Polygon(c.outline).contains(Point(corner)) for c in house), corner


@pytest.mark.parametrize("h_per_v, toe, expected_cut, expected_cap",
                         [(0.0, 0.0, 300.0 + 3 * 26.0, 0.5 * 26.0),
                          (1.0, 0.0, 300.0 + 204.0, 55.667),
                          (1.0, 1.0, 300.0 + 26.0 + 102.667, 36.667)])
def test_a_hand_rectangle_digs_what_the_formula_says(h_per_v, toe, expected_cut, expected_cap):
    """A 10 m square house with a 1 m x 10 m bed off its east face, 3 m deep, 1 m working
    space. The dig outside the house at reach r is (1+2r)(10+2r) - 10r = 10 + 12r + 4r^2,
    which is 26 m2 at r = 1 and integrates to 204 m3 over r = 1..4 (55.667 over the top
    0.5 m, r = 3.5..4, the cap). A 1 m plumb toe holds r = 1 for the first metre (26 m3),
    then r = 1..3 gives 102.667 (36.667 over r = 2.5..3)."""
    outline = box(0, 0, 10, 10)
    hole = Hole(outline, [(box(10, 0, 11, 10), 0.0, 3.0, True)], [(outline, 0.0)], [],
                grade=3.0, z_struct=0.0, working_space=1.0, h_per_v=h_per_v, cap=0.5, toe=toe)
    cut, fill, cap, _zones, prisms = slice_hole(hole, levels(0.0, 3.0, 0.05, []))
    assert cut == pytest.approx(expected_cut, rel=1e-3)
    assert fill == pytest.approx(expected_cut - 300.0, rel=1e-3)
    assert cap == pytest.approx(expected_cap, rel=1e-3)
    assert {category for category, *_ in prisms} == {"backfill_native", "backfill_cap"}


def test_takeoff_matches_the_hand_note_and_the_allowances_are_gone(catlin_model_ro):
    rows = {row["item"]: float(row["quantity"]) for row in excavation_takeoff(catlin_model_ro)}
    for item, (hand, tolerance) in HAND.items():
        assert rows[item] == pytest.approx(hand, rel=tolerance), item
    allowances = load_prices(CATLIN).allowances
    for retired in ("foundation-free-draining-backfill",
                    "site-excavation-sunken-garden-drained-backfill"):
        assert retired not in allowances


def test_the_dig_holds_the_stone_beside_a_footing(catlin_model_ro):
    dig = next(iter(catlin_model_ro.plan.elements_of_kind("Excavation")))
    shouldered = [b for b in catlin_model_ro.footing_beddings
                  if b.tile_offset_m and b.tag in dig.hosts]
    assert shouldered
    for bed in shouldered:
        dug = dug_plan_at(catlin_model_ro, dig, bed.z0_m + 0.01)
        assert Polygon(bed.drawn_outline).difference(dug.buffer(1e-6)).area < 1e-6, bed.tag
