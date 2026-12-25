"""``structural.masonry_movement_joint`` — BIA TN 18A Eq. 1 on a wythe between two returns.

The small case: a 10' clay wythe with a stud return 1/2" past each end. By hand, run 120",
two joints so 60" each: 0.0009 x 60 = 0.054" against 1/2" x 50% = 0.25", d/c 0.216; one
joint takes all 120", d/c 0.432; Class 12.5 on one joint is 0.108 / 0.0625 = 1.728.

The Catlin oracle (``notes/sunken_garden_veneer_beam.md`` §6g, variant ``court-face-brick``)
runs in the ``catlin`` tier.
"""

from __future__ import annotations

import pytest
from _box_plan import STUD_WALL, WOOD, box_library, box_plan
from _helpers import check_context

from typehaus import library as lib
from typehaus.checks.structural.masonry_joint import masonry_movement_joint
from typehaus.findings import Result
from typehaus.model import (
    Assembly,
    Layer,
    LayerFunction,
    Material,
    MovementJoint,
    Node,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.takeoff.edge_trim import edge_trim_takeoff

_BRICK = next(m for m in lib.ALL_MATERIALS if m.tag == "brick")
_WYTHE = Assembly(tag="WYTHE", layers=(
    Layer(name="air", material_ref="air", thickness=inch(1), function=LayerFunction.AIRGAP),
    Layer(name="wythe", material_ref="brick", thickness=inch(3.5),
          function=LayerFunction.STRUCTURE)))
_Y = inch(-12)


def _joint(tag: str, x0: float, x1: float, abuts: str, pct: float | None = 50.0):
    """A joint across the gap ``x0``..``x1`` (inches) at the wythe's line."""
    return MovementJoint(uid=f"{tag:X<10}"[:10], tag=tag, host_ref="W-V", abuts=abuts,
                         path=(pt(inch(x0), _Y), pt(inch(x1), _Y)), top_elevation=ft(8),
                         depth=ft(8), thickness=inch(0.25), material="silicone",
                         backer="rod", compression_pct=pct)


def _plan(*joints, wythe=_WYTHE):
    """Wythe x 24"..144"; each return's near face 1/2" past an end."""
    nodes = [Node(uid=f"NV0000000{i}", tag=f"N-V{i}", position=pt(inch(x), y), open_end=True)
             for i, (x, y) in enumerate((
                 (24, _Y), (144, _Y), (20.75, inch(-36)), (20.75, inch(12)),
                 (147.25, inch(-36)), (147.25, inch(12))))]
    walls = [Wall(uid="WV00000001", tag="W-V", start_node="N-V0", end_node="N-V1",
                  assembly="WYTHE", top=ft(8))]
    walls += [Wall(uid=f"WR0000000{i}", tag=tag, start_node=f"N-V{a}", end_node=f"N-V{b}",
                   assembly="EXT", top=ft(8))
              for i, (tag, a, b) in enumerate((("W-RW", 2, 3), ("W-RE", 4, 5)), 1)]
    library = box_library(materials=(WOOD, _BRICK, Material(tag="air", name="Air")),
                          assemblies=(STUD_WALL, wythe))
    return box_plan(*nodes, *walls, *joints, library=library)


def _ends(west=True, east=True, **east_fields):
    out = []
    if west:
        out.append(_joint("MJ-W", 23.5, 24, "W-RW"))
    if east:
        fields = {"x0": 144, "x1": 144.5, "abuts": "W-RE", **east_fields}
        out.append(_joint("MJ-E", **fields))
    return tuple(out)


def _grade(*joints):
    findings = masonry_movement_joint(check_context(_plan(*joints)))
    return {f.element_tags[0]: f for f in findings}, findings


def test_both_ends_pass_at_the_hand_ratio() -> None:
    by_tag, _ = _grade(*_ends())
    for tag in ("MJ-W", "MJ-E"):
        assert by_tag[tag].result is Result.PASS
        assert '120.000" run over 2 joint(s)' in by_tag[tag].message
        assert "d/c 0.216" in by_tag[tag].message
        assert '0.500" drawn, 0.500" measured' in by_tag[tag].message


def test_a_missing_joint_is_a_fail_naming_the_end() -> None:
    by_tag, findings = _grade(*_ends(east=False))
    miss = next(f for f in findings if "no MovementJoint" in f.message)
    assert miss.result is Result.FAIL and "N-V1 end" in miss.message
    assert "d/c 0.432" in by_tag["MJ-W"].message  # one joint takes the whole run


def test_a_joint_drawn_off_the_gap_fails() -> None:
    by_tag, _ = _grade(*_ends(x1=144.375))
    assert by_tag["MJ-E"].result is Result.FAIL and "no longer fits" in by_tag["MJ-E"].message


@pytest.mark.parametrize(("pct", "result", "ratio"), [
    (25.0, Result.PASS, "0.864"),  # one joint, the whole run
    (12.5, Result.FAIL, "1.728"),
])
def test_a_less_compressible_seal_is_graded_not_assumed(pct, result, ratio) -> None:
    by_tag, _ = _grade(*_ends(west=False, pct=pct))
    assert by_tag["MJ-E"].result is result and f"d/c {ratio}" in by_tag["MJ-E"].message


def test_an_unstated_capability_is_unknown() -> None:
    by_tag, _ = _grade(*_ends(pct=None))
    assert by_tag["MJ-E"].result is Result.UNKNOWN
    assert "compression_pct" in by_tag["MJ-E"].message


def test_a_wythe_with_no_cavity_is_out_of_subject() -> None:
    """A brick fireplace face has no weather behind it: no end of it needs a joint."""
    solid = _WYTHE.model_copy(update={"layers": _WYTHE.layers[1:]})
    [finding] = masonry_movement_joint(check_context(_plan(wythe=solid)))
    assert finding.result is Result.NOT_APPLICABLE
    assert "over a drained cavity" in finding.message


def test_the_joints_bill_by_the_foot() -> None:
    from typehaus.resolve import resolve

    model, _ = resolve(_plan(*_ends()))
    rows = [r for r in edge_trim_takeoff(model) if r["category"] == "movement_joint"]
    assert sorted(t for r in rows for t in r["tags"]) == ["MJ-E", "MJ-W"]
    assert sum(r["length_ft"] for r in rows) == pytest.approx(16.0, abs=0.1)
    assert all("rod" in r["material"] for r in rows)


# --- Catlin: the note's hand pass ------------------------------------------------------

#: §6k, by hand.
_ORACLE = {"run_in": 203.0, "movement_in": 0.09135, "ratio": 0.365}


@pytest.fixture(scope="module")
def findings(request):
    return masonry_movement_joint(request.getfixturevalue("catlin_brick_ctx"))


def _named(found, tag):
    return next(f for f in found if f.message.startswith(f"[advisory, not engineering] {tag}"))


@pytest.mark.catlin
def test_catlin_both_ends_pass_at_the_hand_ratios(findings) -> None:
    east, west = _named(findings, "MJ-B-BRICK-E"), _named(findings, "MJ-B-BRICK-W")
    assert east.result is Result.PASS and west.result is Result.PASS
    assert f"{_ORACLE['run_in']:.3f}\" run over 2 joint(s)" in east.message
    assert f"= {_ORACLE['movement_in']:.4f}\"" in east.message
    for joint in (east, west):
        assert f"d/c {_ORACLE['ratio']:.3f}" in joint.message
        assert "0.500\" drawn, 0.500\" measured" in joint.message


@pytest.mark.catlin
def test_the_fireplace_wythe_is_out_of_subject(findings) -> None:
    """No cavity, no weather: only W-B-BRICK is an anchored veneer."""
    assert all("W-B-BRICK" in f.message for f in findings)
