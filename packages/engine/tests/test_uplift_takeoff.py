"""Uplift hardware (takeoff/uplift.py) on the small house in ``_uplift_house``.

Guards the double-billing hand-off to authored ``Connector`` elements and the hung-vs-bearing
boundary with ``takeoff/hangers.py``.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import replace

import pytest
from _box_plan import resolved
from _uplift_house import connector, uplift_house, uplift_plan

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.hardware.config import UpliftTieRules
from typehaus.joints.derive import derived_joints
from typehaus.joints.posts import is_squash_block
from typehaus.model import ConnectorKind
from typehaus.takeoff.anchors import coil_strap_rows
from typehaus.takeoff.hangers import hung_connections
from typehaus.takeoff.hardware import hardware_takeoff
from typehaus.takeoff.uplift import bearing_connections, lateral_tie_plate_rows, uplift_rows
from typehaus.takeoff.uplift_joints import (
    post_base_anchor_rows,
    post_base_rows,
    post_beam_strap_rows,
)

RULES = CONFIG.uplift


@pytest.fixture(scope="module")
def house():
    return uplift_house()


@pytest.fixture(scope="module")
def hung():
    """The ridge hung in its beam, so the beam bears on the wall and no joist bears on it."""
    return resolved(uplift_plan(ridge_seat="hung"))


@pytest.fixture(scope="module")
def connections(house):
    return bearing_connections(house, RULES)


def _members(model, roof_tag: str, category: str) -> list:
    roof = next(r for r in model.roofs if r.tag == roof_tag)
    return [m for m in roof.members if m.category == category]


def _per_joint(rows, part: str = "H2.5A") -> int:
    return sum(r["count"] for r in rows if r["part_number"] == part
               and not r["scope"].endswith("continuous bearing"))


def _continuous(rows) -> list:
    return [r for r in rows if r["scope"].endswith("continuous bearing")]


# --- bearing ties ---------------------------------------------------------------------


def test_every_rafter_is_tied_at_its_eave_and_its_ridge_plate(house, connections) -> None:
    rafters = _members(house, "RF", "rafter")
    tied = [c for c in connections if c.assembly_tag == "RF"]
    assert rafters and len(tied) == 2 * len(rafters)
    supports = Counter(c.support_tag for c in tied)
    assert {supports.pop("W-U1"), supports.pop("W-U3")} == {len(rafters) // 2}
    assert list(supports.values()) == [len(rafters)]  # the ridge plate takes the other end


def test_an_ijoist_roof_takes_h8_above_3_in_12_and_h25a_at_it(house) -> None:
    """NW-D217 note 1: the H2.5A family stops at 3:12 on a roof I-joist."""
    low = resolved(uplift_plan(pitch=3))
    for model, part in ((house, "H8"), (low, "H2.5A")):
        rows = [r for r in uplift_rows(model, RULES) if r["scope"] == "rafter bearing"]
        assert {r["part_number"] for r in rows} == {part}


def test_a_truss_is_tied_at_both_ends_and_authored_ties_stand_the_roof_down(
        house, connections) -> None:
    trusses = _members(house, "RF-G", "roof_truss")
    tied = [c for c in connections if c.assembly_tag == "RF-G"]
    assert trusses and len(tied) == 2 * len(trusses)
    assert {c.support_tag for c in tied} == {"W-G1", "W-G3"}
    assert not [c for c in connections
                if c.member_category in {"top_chord", "bottom_chord", "truss_heel"}]

    tie = connector("CN00000011", "CN-TRTIE", ConnectorKind.HURRICANE_TIE, "H2.5ASS",
                    ("RF-G", "W-G1"), 30, 0)
    authored = bearing_connections(resolved(uplift_plan(main=(tie,))), RULES)
    assert not [c for c in authored if c.assembly_tag == "RF-G"]


def test_a_floor_is_tied_along_its_whole_bearing_line(house) -> None:
    """``FS-2`` names ``W-1a`` only; the joists past its end land on ``W-1b``."""
    every = bearing_connections(house, replace(RULES, tie_floor_joists_on_walls=True))
    south = Counter(c.support_tag for c in every
                    if c.assembly_tag == "FS-2" and c.support_tag != "W-3")
    assert set(south) == {"W-1a", "W-1b"}
    floor = next(f for f in house.floors if f.tag == "FS-2")
    assert sum(south.values()) == sum(m.category == "joist" for m in floor.members)


def test_a_joist_on_a_wall_takes_no_tie_unless_its_sill_on_concrete_is_named(
        house, connections) -> None:
    """``JoistSpec.sill_tie`` (Minn. R. 1309.0404); framed plates stay toe-nailed."""
    floor = [c for c in connections if c.assembly_tag.startswith("FS-")]
    assert Counter((c.assembly_tag, c.support_tag, c.sill_tie) for c in floor
                   if c.support_tag.startswith("W-")).keys() == {
        ("FS-1", "W-B1", "A35Z"), ("FS-1", "W-B3", "A35Z")}
    assert [c for c in floor if c.support_tag == "BM-DROP"], "deck joists on beams stay tied"
    bare = bearing_connections(resolved(uplift_plan(sill_tie=None)), RULES)
    assert not [c for c in bare if c.assembly_tag == "FS-1"]


def test_a_hung_end_is_never_also_a_bearing(house, connections) -> None:
    """The one-sided elevation test is the whole boundary with ``hangers.py``."""
    hung_on = {c.carrier_tag for c in hung_connections(house, CONFIG.hanger_detection)}
    assert "BM-FLUSH" in hung_on  # a declared bearing of FS-D that its joists hang in
    assert not [c for c in connections if c.support_tag == "BM-FLUSH"]


def test_an_authored_tie_at_a_joint_stands_down_only_that_assembly(connections) -> None:
    """A tie holding a beam to its post says nothing about the joists bearing on the beam."""
    def on_deck(tie):
        model = resolved(uplift_plan(main=(tie,)))
        return [c for c in bearing_connections(model, RULES) if c.assembly_tag == "FS-D"]

    derived = len([c for c in connections if c.assembly_tag == "FS-D"])
    below = connector("CN00000012", "CN-SEAT", ConnectorKind.HURRICANE_TIE, "HETA20Z",
                      ("BM-DROP", "P-WOOD"), 62, 0)
    assert derived and len(on_deck(below)) == derived
    deck = connector("CN00000013", "CN-DECK", ConnectorKind.HURRICANE_TIE, "H2.5A",
                     ("FS-D", "BM-DROP"), 62, 0)
    assert not on_deck(deck)


def test_a_tie_row_names_the_rule_it_came_from(hung) -> None:
    """Both rules buy one part; the scope and basis tell them apart."""
    ties = [r for r in uplift_rows(hung, RULES) if r["part_number"] == "H2.5A"]
    assert _continuous(ties) and len(ties) > len(_continuous(ties))
    for row in ties:
        assert row["count"] > 0
        if row in _continuous(ties):
            assert "o.c. plus both ends" in row["basis"]
        else:
            assert "per bearing joint" in row["basis"]
            assert sum(row["by_storey"].values()) == row["count"]


def test_a_beam_that_bears_everywhere_is_tied_at_a_pitch(house, hung) -> None:
    """A 20' ridge: a fencepost count, not 20 / 4. A bearing plate is screwed instead."""
    [ridge] = _continuous(uplift_rows(hung, RULES))
    assert (ridge["size"], ridge["count"]) == ("2-1.75x16 LVL", int(20 / 4) + 1)
    assert not _continuous(uplift_rows(house, RULES))


def test_the_tie_count_and_pitch_are_configuration(hung) -> None:
    base = uplift_rows(hung, UpliftTieRules())
    doubled = uplift_rows(hung, UpliftTieRules(ties_per_bearing=2))
    assert _per_joint(doubled) == 2 * _per_joint(base) > 0
    tighter = uplift_rows(hung, UpliftTieRules(continuous_bearing_pitch_ft=2.0))
    assert _continuous(tighter)[0]["count"] == int(20 / 2) + 1


# --- post bases, anchors, straps ------------------------------------------------------


def test_a_derived_post_base_skips_authored_joints_and_squash_blocks(house) -> None:
    rows = post_base_rows(house, RULES)
    named = {row["size"]: row["basis"].split(": ")[1] for row in rows}
    assert named == {"4x4": "P-BARE, P-HELD, P-WOOD"}  # every 6x6 is authored
    assert [row["part_number"] for row in rows] == ["ABU44"]
    block = next(e for e in house.plan.all_elements() if e.tag == "P-BLOCK")
    assert is_squash_block(block, RULES)
    assert not is_squash_block(block.model_copy(update={"height": None}), RULES)


def test_the_anchor_follows_the_joint_onto_concrete(house) -> None:
    """Derived or authored, on a pour: a bolt. Not on wood, bearing-only, cast-in or a pier."""
    [row] = post_base_anchor_rows(house, RULES)
    assert sorted(row["tags"]) == ["P-AUTH", "P-BARE", "P-HELD", "P-PIER"]
    assert row["part_number"] == "AB-058-10-SS" and row["count"] == 4


def test_a_bare_beam_on_a_wood_post_is_strapped_and_a_cap_stands_it_down(house) -> None:
    """Also ``beam_hold_down``'s joint-to-row parity witness."""
    [row] = post_beam_strap_rows(house, RULES)
    assert row["count"] == 1 and "BM-P->P-BARE" in row["basis"]
    located = Counter(j.role for j in derived_joints(house, CONFIG))["beam_hold_down"]
    billed = sum(r["count"] for r in hardware_takeoff(house, CONFIG)
                 if r.get("role") == "beam_hold_down" and r["scope"] != "modeled connector")
    assert located == billed == 1


# --- tie plates and straps across the floor band --------------------------------------


def test_tie_plates_skip_a_wall_standing_on_concrete(house) -> None:
    [row] = lateral_tie_plate_rows(house, RULES)
    assert row["part_number"] == "LTP4"
    assert set(row["by_storey"]) == {"upper"}  # not ``main``, which stands on the pour
    assert row["count"] == sum(row["by_storey"].values()) > 0


def test_the_wall_runs_are_strapped_not_only_the_corners(house) -> None:
    [row] = coil_strap_rows(house, CONFIG.wall_ties)
    assert row["part_number"] == "CS16" and row["unit"] == "coil"
    # Four 20' x 14' corners, then int(length / 4') straps on each wall between them.
    assert "4 at stacked framed-exterior corners and 16 along the runs" in row["basis"]
    assert row["count"] == row["coils"] >= 1 and row["length_ft"] > 0


# --- the negative and the reference house ---------------------------------------------


def test_a_house_with_no_bearing_declarations_reports_nothing(swinburne_model) -> None:
    """An absent row is reported as unpriced scope; a zero-count row would price as free."""
    assert uplift_rows(swinburne_model, RULES) == []


@pytest.mark.catlin
def test_catlins_bearings_are_tied_at_both_ends_and_no_base_is_bought_twice(
        catlin_model_ro) -> None:
    connections = bearing_connections(catlin_model_ro, RULES)
    for tag, category in (("RF-HOUSE", "rafter"), ("RF-GARAGE", "roof_truss")):
        members = _members(catlin_model_ro, tag, category)
        assert len([c for c in connections if c.assembly_tag == tag]) == 2 * len(members) > 0
    authored = {t for e in catlin_model_ro.plan.all_elements()
                if getattr(e, "kind", None) is ConnectorKind.POST_BASE for t in e.connects}
    derived = post_base_rows(catlin_model_ro, RULES)
    assert derived and not [t for row in derived for t in authored if t in row["basis"]]
