"""An interior partition's framing stops 3/4" under the structure over it — and only that.

Two things are pinned here and the second is the one that keeps getting re-collapsed:

1. **Where the framing tops out.** In the attic, the rafter SOFFIT less the gap, raked — not
   the roof deck plane, which put a double top plate through the full depth of a TJI 230.
   Everywhere else, the joist or SIP soffit less the gap.
2. **That ``z1_m`` never moves DOWN with it.** The body — the layer prisms, the gypsum bill,
   the stair-enclosure extent, the wet wall a riser climbs — belongs to ``platform.py``.
   Cutting it at the joist soffit as well opens a 12-5/8" slot in ``ST-S2A``'s enclosure
   (``code.R312_1_1_stair_open_side``) and leaves ``PR-B-CW-HYD-RISER`` and the two suite
   risers outside their own wet wall (``mep.wet_wall_occupancy`` x3). Four new FAILs on a
   house the gate holds at its two deliberate ones.

And the two gates that decide WHICH walls: a wall something bears on is not a partition
however little the author wrote on it (``bearing_refs``, swept generically because a
``Stair`` and a ``FloorOpening`` carry the field too), and a room inside a room is not one
either (``runs_full_storey_height``).
"""

from __future__ import annotations

import math

import pytest

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.resolve.partition import (
    DEFLECTION_GAP_M,
    bearing_ref_tags,
    is_interior_partition,
    runs_full_storey_height,
    takes_a_deflection_gap,
)
from typehaus.resolve.roof_geometry import roof_underside_at
from typehaus.takeoff.partition_fasteners import partition_deflection_screw_rows

_IN = 0.0254

#: Every attic partition — the seven ``ToRoof`` walls the rake used to run to the deck.
_ATTIC = ("W-A-BA-E", "W-A-BATH-S", "W-A-HALL-S", "W-A-SN", "W-A-STU-N",
          "W-A-STU-W")

#: Walls that pass :func:`is_interior_partition` and must NOT move: a room inside a room
#: (the sauna hot room), the tub-deck curbs, the three fireplace wythe piers, a screen skirt.
#: Three of them sit inside ``platform._MAX_BAND_M``, so that guard does not save them.
#: (``W-M-FIRE-STUB`` became ``-STUB-S``/``-M``/``-N`` on 2026-09-19 — three 12" piers with
#: the joist pockets as gaps between them. Same wythe, same z band, three tags.)
_NOT_FULL_HEIGHT = ("W-B-SA-N", "W-B-SA-W", "W-M-TUBDK-S", "W-M-TUBDK-W",
                    "W-M-FIRE-STUB-S", "W-M-FIRE-STUB-M", "W-M-FIRE-STUB-N",
                    "W-BW-SCREEN-SKIRT")


def test_the_gap_is_three_quarters_of_an_inch() -> None:
    """The SDPW sleeve, and the number the whole rule turns on."""
    assert round(DEFLECTION_GAP_M / _IN, 9) == 0.75


def test_every_attic_partition_rakes_to_the_rafter_soffit(catlin_model_ro) -> None:
    """Both endpoint elevations, against ``roof_underside_at`` at the wall's lower face.

    A wall across the rafters has a flat top: read at its axis, its low face ran into the
    rafter (W-A-STU-W by 7/8"). Its faces come off its layers, since a furred axis is off-centre.
    """
    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-HOUSE")
    for tag in _ATTIC:
        wall = catlin_model_ro.wall(tag)
        assert wall is not None, tag
        assert wall.plate_top_z_m is None, f"{tag} rakes; it has no flat plate"
        (x0, y0), (x1, y1) = wall.axis
        run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        nx, ny = -(y1 - y0) / run, (x1 - x0) / run
        offsets = [(px - x0) * nx + (py - y0) * ny
                   for layer in wall.layers for px, py in layer.polygon]
        for (x, y), top in zip(wall.axis, (wall.top_z0_m, wall.top_z1_m), strict=True):
            expected = min(roof_underside_at(catlin_model_ro, roof, (x + nx * f, y + ny * f))
                           for f in (min(offsets), max(offsets))) - DEFLECTION_GAP_M
            assert top == pytest.approx(expected, abs=1e-9), tag


def test_the_attic_plate_is_a_foot_below_the_deck_it_used_to_reach(catlin_model_ro) -> None:
    """The size of the bug, stated: an 11-7/8" rafter, plumb at 6:12 (#109), plus the gap."""
    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-HOUSE")
    from typehaus.resolve.roof_geometry import roof_height_at

    wall = catlin_model_ro.wall("W-A-STU-N")
    deck = roof_height_at(roof, wall.axis[0])
    assert (deck - wall.top_z0_m) / _IN == pytest.approx(
        11.875 * math.hypot(1.0, 0.5) + 0.75, abs=1e-6)


def test_a_raked_partition_plate_is_cut_where_it_meets_its_sole(catlin_model_ro) -> None:
    for tag in (*_ATTIC, "W-A-SN-EAST"):
        members = catlin_model_ro.wall(tag).members
        sole = max(m.z1_m for m in members if m.child_key.startswith("plate-bottom"))
        for m in members:
            if m.category == "raked_plate":
                assert min(m.z0_m, m.z0_end_m) >= sole - 1e-9, (tag, m.child_key)


def test_a_storey_line_partition_moves_its_plate_and_not_its_body(catlin_model_ro) -> None:
    """**The two-tops contract, as a test, so nobody re-collapses it.**

    ``W-M-BAE`` is lifted through the main floor's joist band to the second-storey datum.
    Its plate stops 3/4" under the 11-7/8" I-joist soffit; its body still runs the full
    storey line, because that is what closes the band and what the stair enclosure and the
    wet walls are measured against.
    """
    # W-M-HS3 until 2026-11-06, when FO-A-HALL's edge over it made it BEARING (#116).
    wall = catlin_model_ro.wall("W-M-BAE")
    assert wall.plate_top_z_m / _IN == pytest.approx(107.375, abs=1e-6)
    assert wall.z1_m / _IN == pytest.approx(120.0, abs=1e-6)


def test_the_body_never_sinks_below_the_plate_on_any_partition(catlin_model_ro) -> None:
    """The whole of the "shape A" guard, swept rather than spot-checked."""
    refs = bearing_ref_tags(catlin_model_ro.plan)
    for wall in catlin_model_ro.walls:
        if not takes_a_deflection_gap(catlin_model_ro, wall, refs):
            continue
        top = wall.plate_top_z_m if wall.plate_top_z_m is not None else wall.z1_m
        assert top <= wall.z1_m + 1e-9, wall.tag


def test_a_partition_whose_plate_rises_takes_its_body_with_it(catlin_model_ro) -> None:
    """``W-B-BA-N`` authors 8'-0" in a 8'-0 1/16" storey and reaches nothing. It does now.

    The plate rises 13/16" to meet the joist soffit less the gap, and the body follows,
    because drywall runs to the top plate. Rising is the safe direction: it closes a gap,
    and cannot open one in a stair enclosure or a wet wall.
    """
    wall = catlin_model_ro.wall("W-B-BA-N")
    assert wall.plate_top_z_m / _IN == pytest.approx(-12.625, abs=1e-6)
    assert wall.z1_m == pytest.approx(wall.plate_top_z_m, abs=1e-9)


@pytest.mark.parametrize("tag", _NOT_FULL_HEIGHT)
def test_a_room_inside_a_room_is_left_alone(catlin_model_ro, tag: str) -> None:
    refs = bearing_ref_tags(catlin_model_ro.plan)
    wall = catlin_model_ro.wall(tag)
    assert wall is not None, tag
    assert is_interior_partition(catlin_model_ro, wall, refs), \
        f"{tag} is what the full-height gate exists to catch, not what another gate catches"
    assert not runs_full_storey_height(catlin_model_ro, wall), tag
    assert wall.plate_top_z_m is None or wall.plate_top_z_m == pytest.approx(wall.z1_m)


@pytest.mark.parametrize("tag", ("W-S-SN3",))
def test_a_wall_something_bears_on_is_not_a_partition(catlin_model_ro, tag: str) -> None:
    """A ``FloorOpening``'s ``bearing_refs`` holds it.

    That is no ``Wall``/``Roof``/``FloorSystem``, which is why the sweep is generic. Lower it
    and the deck hole's header loses its support.
    """
    refs = bearing_ref_tags(catlin_model_ro.plan)
    assert tag in refs
    wall = catlin_model_ro.wall(tag)
    assert not takes_a_deflection_gap(catlin_model_ro, wall, refs)
    assert wall.z1_m / _IN == pytest.approx(240.0, abs=1e-6)


def test_a_wall_carrying_only_a_ledger_on_its_side_keeps_its_gap(catlin_model_ro) -> None:
    """ST-S2A's landing is screwed to W-S-SS2's studs, 18" down: the floor over it still sags."""
    refs = bearing_ref_tags(catlin_model_ro.plan)
    wall = catlin_model_ro.wall("W-S-SS2")
    assert not is_interior_partition(catlin_model_ro, wall, refs)
    assert takes_a_deflection_gap(catlin_model_ro, wall, refs)
    assert wall.plate_top_z_m / _IN == pytest.approx(227.375, abs=1e-6)


def test_the_gate_answers_the_same_before_and_after_the_pass(catlin_solar_model_ro) -> None:
    """Partitions, including the four new study return/rear segments; W-M-WELL and
    W-B-WELL left, standing in their wells to the floor above; W-M-HS3/-HS4 left as BEARING (#116);
    W-S-BD-N1B joined as NONBEARING (owner, 2026-11-06); W-S-STE, the suite tub's west end
    (2026-11-28, in for W-S-SBF); W-S-CLN-S, full height once SF-S-HP1 retired (2026-11-11);
    the basement replan's W-B-BT-N/-N2/-W and W-B-CL-E (2026-11-25): 66. W-B-CW/-CW3 gone (2026-12-21): 64;
    W-B-CW2 gone and W-B-BT-N/-N2 re-split as -NW/-N the same day: 63.
    The battery closet's W-B-ESS-W/-S gone (2026-12-30): 61.

    Not a tautology: the pass MOVES the plate it selects on, so a full-height tolerance
    measured only upward would drop ``W-B-CE`` — whose plate lands 1-11/16" below its
    storey line — the moment it had been treated as a partition. The fastener take-off asks
    this question of the resolved model, so it has to be a fixed point.
    """
    refs = bearing_ref_tags(catlin_solar_model_ro.plan)
    tags = [w.tag for w in catlin_solar_model_ro.walls
            if takes_a_deflection_gap(catlin_solar_model_ro, w, refs)]
    assert len(tags) == 61
    assert "W-B-CE" in tags


def test_a_partition_standing_in_a_well_is_boarded_through_the_floor_band(catlin_model_ro) -> None:
    """No deck is over a wall in the hole: its board meets the wall above, and the well's
    lining carries a drawn coat on every edge."""
    def board_top(tag: str) -> float:
        wall = catlin_model_ro.wall(tag)
        # AR below, plain above (``gwb-a`` + ``gwb-a-upper``): the board's top is the higher.
        return max(layer.band(wall)[1] for layer in wall.layers
                   if layer.name in ("gwb-a", "gwb-a-upper")) / _IN

    assert board_top("W-B-WELL") == pytest.approx(1.0255906, abs=1e-6)
    assert board_top("W-M-WELL") == pytest.approx(121.5, abs=1e-6)
    films = [s for s in catlin_model_ro.solids
             if s.category == "opening_lining" and s.material == "paint-wall"]
    # A lining cut round the stair's ledger or head strip is several pieces of one edge.
    assert len({s.tag for s in films if s.tag.startswith("FO-M-STAIR")}) == 4
    assert len({s.tag for s in films if s.tag.startswith("FO-S-STAIR")}) == 4
    ends = {end.node for end in catlin_model_ro.wall_ends}
    assert {"N-M-WELL-S", "N-M-WELL-N", "N-S-KNEE-S", "N-S-KNEE-N"} <= ends
    beads = [t for t in catlin_model_ro.drywall_trims
             if t.kind == "outside_corner" and "W-M-WELL" in t.tags]
    assert len(beads) == 4


# --- the SDPW schedule -----------------------------------------------------------------


@pytest.fixture(scope="module")
def sdpw_rows(catlin_model_ro):
    return partition_deflection_screw_rows(catlin_model_ro, CONFIG.partition_deflection)


def test_the_part_is_chosen_by_the_top_plate_and_not_by_length(sdpw_rows) -> None:
    """A single plate takes the SDPW14500, a double one the SDPW19600.

    Single: 3/4" head offset + 1 1/2" plate + 3/4" gap + 3/4" penetration = 3 3/4", past the
    3 1/2" screw. Double: 5 1/4", which the 5" screw is not published for anyway
    (notes/partition_top_deflection.md §3).
    """
    billed = [row for row in sdpw_rows if row["count"]]
    parts = {row["part_number"]: row for row in billed}
    assert set(parts) == {"SDPW14500", "SDPW19600"}
    for row in billed:
        double = row["part_number"] == "SDPW19600"
        assert row["size"] == ("6 in" if double else "5 in")
        assert ("double 2x top plate" if double else "single 2x top plate") in row["basis"]
    # Two gapped walls keep two plates: W-S-SS2 and W-B-WELL-HEAD.
    assert sum(r["count"] for r in billed if r["part_number"] == "SDPW19600") < 12


def test_the_three_count_rules_are_three_rows(catlin_solar_model_ro) -> None:
    """Perpendicular crossings, a pitch under a parallel member, blocked bays between them.

    Splitting the parallel case in two is not optional: coding only the blocking branch
    would call for blocking in the bays that already have a joist in them.
    """
    counts: dict = {}
    sdpw_rows = partition_deflection_screw_rows(catlin_solar_model_ro, CONFIG.partition_deflection)
    for row in sdpw_rows:  # a scope splits by required length (the attic reads a wider gap)
        counts[row["scope"]] = counts.get(row["scope"], 0) + row["count"]
    # Current plan counts: 105 perpendicular crossings (106 until the 2026-10-21 bath 1
    # rework moved N-S-W1/-V2/-BA1 1 1/2" north and W-S-BW2 lost one), 12 parallel-member
    # pitches, and 71 blocked bays between parallel members (a trimmer takes the screw since
    # 2026-09-25). Keep each condition separate because each uses a different landing rule.
    # 105 -> 106 (decision #112): W-B-CE, refused under SL-M-DECK, is under FS-M-NE's trusses
    # and bills the one rim its axis crosses at x=36' (a crossing outranks the parallel truss).
    # 106 -> 107 (2026-11-02): at 16" o.c. W-B-CE also crosses one FS-M-NE truss.
    # 71 -> 63 blocked bays (2026-11-06): W-M-HS3/-HS4 are BEARING (#116), no gapped top.
    # 63 -> 67: W-S-BD-N1B is NONBEARING (owner, 2026-11-06) and parallel to FS-ATTIC.
    # 67 -> 69: W-S-SBF, the suite tub's furred end (2026-11-08), parallel to FS-ATTIC.
    # 107 -> 108 (2026-11-09): W-B-HALL-W crosses FS-M-WEST's added BATH2 drain joist, y=186".
    # 69 -> 72 (2026-11-11): W-S-CLN-S runs full height under FS-ATTIC since SF-S-HP1 retired.
    # 108 -> 110 (2026-11-20): W-B-WELL-HEAD frames its own plates and crosses two joists.
    # 110 -> 108 (2026-11-20): FO-M-ERV-OA's north pack stops at x=55", short of W-B-ESS-W.
    # 108 -> 109 (345438a75, 2026-11-22): FS-S-WEST's new north LSL edge rim; W-M-MECH-E's
    # axis runs to the north wall's line and crosses it, as W-B-CE's does its rim (#112).
    # 109/12/72 -> 119/14/73 (2026-11-25, basement replan): the bath band's W-B-BT-N/-N2/-W and
    # the alcove's W-B-CL-E are new partitions under the main-floor joists, and the reshaped
    # W-B-BA-E now has wood over it (billed, no longer refused).
    # 119/14/73 -> 91/20/180 (2026-11-27, plate extent): `classify` reads the top plate's own
    # extent, not the node-to-node axis, so a crossing past the plate's end is no screw (27
    # walls move; every drop is 0.1-8.9" beyond the plate, a rim/block over the abutting wall).
    # A wall whose only "crossing" was such a phantom falls to its parallel-member scope:
    # W-B-BT-N2 (W-B-BT-N since 2026-12-21), W-B-CE, W-M-BDN1/-BDN2, W-M-CLN2, W-M-HS1, W-M-MUDC-N, W-M-PAN-S, W-M-STOS,
    # W-S-BD-N/-BD1/-BD2, W-S-CH-S, W-S-CLN, W-S-PS1, W-S-SN1 -> blocked bays (+107 screws);
    # W-B-ESS-S, W-M-MECH-S -> under a parallel member. Walls that lose one real-count
    # phantom and stay perpendicular: W-A-BA-E, W-B-CW, W-B-ESS-W, W-M-PAN-E, W-S-BW1/-BW4,
    # W-S-CH-W (-1 each); W-M-MECH-E 3 -> 1 (north LSL rim and ERV-chase trimmer dropped).
    # 91/180 -> 93/178 (2026-11-28, suite tub option R): W-S-SBF and its two blocked bays are
    # gone; W-S-STE, the tub's west end, runs north-south and crosses FS-ATTIC's y=240"/256".
    # 93 -> 94 (2026-12-19): W-B-CL-E crosses FS-M-STAIR's new joist line at y=268".
    # 94/178 -> 93/175 -> 93/172 (2026-12-21): W-B-CW and W-B-CW3 are gone, then W-B-CW2.
    # 20/172 -> 28/167 (2026-12-21): FO-A-STAIR runs wall to wall in y, so its trimmer packs
    # stand over W-S-S2's and W-S-SS1/-SS2's plates where blocked bays were.
    # 28/167 -> 25/171 (2026-12-25): FO-A-STAIR moved 34" east, and its packs with it.
    # 93/25 -> 91/27 (2026-12-26): W-S-STE runs east-west, along FS-ATTIC's joists.
    # 91 -> 90 (2026-12-28): the closet door left W-B-ESS-W, W-B-ESS-S now runs through their
    # corner, and the shorter plate stops clear of the joist at y=373".
    # 90/27 -> 85/25 (2026-12-30): the battery closet's two walls are gone, W-B-ESS-W's five
    # crossings and W-B-ESS-S's two pitches.
    assert counts == {
        "partition top plate, perpendicular framing above": 85,
        "partition top plate, under a parallel member": 25,
        "partition top plate, blocking between parallel members": 171,
    }


def test_the_attic_bills_nine_crossings_and_only_because_the_plates_came_down(
        sdpw_rows) -> None:
    """Before Part 1 the attic gap read -11 7/8" and every one of these was a refusal."""
    attic = sum(r["by_storey"].get("attic", 0) for r in sdpw_rows
                if r["scope"] == "partition top plate, perpendicular framing above")
    # 10 -> 9 (2026-11-27): W-A-BA-E's rafter-036 sits 4.8" past its plate's end.
    assert attic == 9


def test_a_partition_under_a_sip_soffit_is_refused_and_says_so(sdpw_rows) -> None:
    """A screw into a SIP is a different part on a different rule. Never silently billed.

    The refusal rides on the basis of the rows that WERE billed rather than on a zero-count
    row of its own: such a row reaches the per-trade RFQ and the S-series hardware schedule
    as an order line for nothing.
    """
    assert all(row["count"] for row in sdpw_rows), "no row here may be an empty order line"
    for row in sdpw_rows:
        # W-B-CE left this list with SL-M-DECK (decision #112): it is under FS-M-NE now,
        # and W-B-WELL-HEAD when it framed its own top plate (2026-11-20). W-B-BA-E left it
        # with the basement replan (2026-11-25): wood now stands over it. The attic's SN-ER
        # (no wood at all, under a SIP soffit) is the refusal that remains.
        for tag in ("W-A-SN-ER",):
            assert tag in row["basis"], f"{row['scope']} does not name {tag}"


def test_the_blocking_row_says_where_the_blocking_IS_framed(sdpw_rows) -> None:
    """It said "billed nowhere" until 2026-09-19, and that stopped being true.

    ``resolve/floor_blocking.py`` now lays a block between the joists over a partition
    standing in a bay, at the same framing module this count uses. Over a ROOF it still
    does not, and the basis has to keep saying so — this row covers both.
    """
    row = next(r for r in sdpw_rows
               if r["scope"] == "partition top plate, blocking between parallel members")
    assert "framed with the floor" in row["basis"]
    assert "over a ROOF it is not carried" in row["basis"]


def test_the_screw_releases_vertically_and_the_catalog_says_so() -> None:
    """``uplift_lb`` must stay ``None``: this joint deliberately does not hold anything down."""
    from typehaus.hardware.catalog import (
        ROLE_PARTITION_DEFLECTION_SCREW,
        structural_hardware_catalog,
    )

    records = [item for item in structural_hardware_catalog()
               if item.role == ROLE_PARTITION_DEFLECTION_SCREW]
    assert len(records) == 2
    for item in records:
        assert item.allowable is not None, item.tag
        assert item.allowable.uplift_lb is None, item.tag
        assert item.allowable.lateral_f1_lb and item.allowable.lateral_f2_lb
        assert "ER-192" in item.allowable.citation


def test_an_l_with_a_gapped_partition_is_owned_by_the_full_height_wall(catlin_model_ro) -> None:
    """The partition's lowered plates neither own the corner nor lap into it."""
    from shapely.geometry import Polygon

    from typehaus.resolve.framing.footprint import member_footprint

    (corner,) = [j for j in catlin_model_ro.junctions if j.node_tag == "N-M-STRJ"]
    assert corner.kind == "l" and corner.framing_owner == "W-M-STRW"

    def plates(tag):
        return [member_footprint(m) for m in catlin_model_ro.wall(tag).members
                if m.category in ("plate", "stud", "corner")]

    for ring_a, a0, a1 in plates("W-M-STRW"):
        for ring_b, b0, b1 in plates("W-M-STOS2"):
            if min(a1, b1) - max(a0, b0) <= 1e-6:
                continue
            overlap = Polygon(ring_a).intersection(Polygon(ring_b)).area
            assert overlap < 1e-6
