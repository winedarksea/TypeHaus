"""Where a girt block's screw goes (``resolve/girt_screws.py``), rule by rule, and the count that
keeps a missed screw from slipping in."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _girt_shell_house import girt_shell

from typehaus.checks.structural.girt_block_backing import bare_blocks
from typehaus.resolve.framing.girt_support_spacing import (
    complete_support_stations,
    onto_wood,
    rail_reader,
)
from typehaus.resolve.framing.truss_girts import truss_girt_bands
from typehaus.resolve.girt_screws import GirtWall, Wood, _screw, _slide, screw_in_wood
from typehaus.resolve.model import FramedMember
from typehaus.resolve.sheet_layout_backing import Frame

IN = 0.0254
_RADIUS, _EDGE = 0.0945 * IN, 1.04 * IN


def _wood(s0, s1, z0=0.0, z1=100.0, slope=0.0):
    return Wood(s0 * IN, s1 * IN, z0 * IN, z1 * IN, slope)


def _block(s, z0=24.0, key="block-2-001-00"):
    at = (s * IN, 0.0)
    return FramedMember("w", key, "truss_block", "3-2x4", at, at, z0 * IN, (z0 + 3.5) * IN,
                        3.5 * IN)


def _wall(backing, girt=(-3.75, 98.0), z0=24.0, skin=(0.0, 98.0)):
    layer = SimpleNamespace(function="sheathing", polygon=[(s * IN, 0.0) for s in skin])
    wall = SimpleNamespace(tag="W", layers=(layer,), base_ref_z_m=0.0)
    return GirtWall(wall, Frame((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), 0.0, 1.0), 98 * IN,
                    tuple(backing), (_wood(*girt, z0, z0 + 3.5),), _RADIUS, _EDGE, True)


def _at(read, block, s):
    found = _screw(read, block, s * IN)
    return None if found is None else tuple(v / IN for v in found)


def test_the_screw_takes_the_studs_centreline_4d_inside_the_block():
    """A jamb post centred on its stud's edge: 0.75" to the centreline, 1.75 - 1.04 = 0.71" to
    go. One already off by 0.4" gets there."""
    read = _wall([_wood(41.25, 42.75)])
    assert _at(read, _block(41.25), 41.25) == pytest.approx((41.96, 25.75))
    assert _at(read, _block(41.6), 41.6) == pytest.approx((42.0, 25.75))
    assert _at(read, _block(39.0), 39.0) is None   # the stud is out of the screw's reach


@pytest.mark.parametrize(("board", "z"), [((25.75 + 0.25, 27.5), 26.46), ((24.0, 25.5), 25.04)])
def test_at_a_rough_sill_or_head_it_moves_up_or_down(board, z):
    """The board's near edge is 1/4" off the block's centre: 0.71" puts the screw 0.46" in."""
    assert _at(_wall([_wood(0, 98, *board)]), _block(50), 50) == pytest.approx((50, z))


def test_a_block_at_a_wall_end_slides_to_the_sheathings_end():
    """The girt runs 3 3/4" past the wall and its end stud is at 0-1 1/2". The block goes from
    2 1/2" to 1 3/4", flush with the sheathing, its screw to 1.04"."""
    read, block = _wall([_wood(0.0, 1.5)]), _block(2.5)
    model = SimpleNamespace(openings=[], walls=[])
    s, at = _slide(model, read, block, 2.5 * IN, [])
    assert s / IN == pytest.approx(1.75) and at[0] / IN == pytest.approx(1.04)
    assert screw_in_wood(read.backing, *at, _RADIUS)
    # Not onto another block, nor into the wall that stands past the corner.
    assert _slide(model, read, block, 2.5 * IN, [_block(0.0, 26.0)]) is None
    beside = SimpleNamespace(tag="X", z0_m=0.0, z1_m=3.0, layers=(SimpleNamespace(
        function="sheathing", is_cavity=False,
        polygon=[(x * IN, y * IN) for x, y in ((-1, -9), (0.5, -9), (0.5, 9), (-1, 9))]),))
    assert _slide(SimpleNamespace(openings=[], walls=[beside]), read, block, 2.5 * IN, []) is None


def test_a_block_over_a_board_its_screw_cannot_reach_gives_way_to_the_nearest_sticks():
    """A niche's sill tops out 0.44" up a 3 1/2" block at 96": no screw reaches it. Blocks on the
    jack each side instead, no bay past 32 + 3.5"."""
    sill = SimpleNamespace(category="sill", p0=(71 * IN, 0.0), p1=(105 * IN, 0.0), z0_m=36.4 * IN,
                           z1_m=37.9 * IN, z0_end_m=None, profile="2x6")
    z0, face = 37.44 * IN, 3.5 * IN
    behind = rail_reader([sill], lambda m: m.p0[0], face, (), face / 2 - _EDGE, _RADIUS)
    assert not behind(96 * IN, z0)
    sticks = tuple((c * IN, 15 * IN, 62 * IN) for c in (64, 70.25, 105.75, 130.25))
    shared = {"face": face, "verticals": sticks, "z0": z0, "bounds": (0.0, 160 * IN),
              "in_void": lambda _s: False}
    moved = onto_wood([64 * IN, 96 * IN, 130.25 * IN], bay=16 * IN, limit=35.5 * IN,
                      lap=0.75 * IN, behind=behind, **shared)
    out = complete_support_stations(moved, spacing=32 * IN, **shared)
    assert [s / IN for s in out] == pytest.approx([64, 70.25, 105.75, 130.25])


def _tally(model):
    """``(graded, faulty blocks, overlapping pairs)`` over every girt wall."""
    graded, faulty, overlapping = 0, [], 0
    for wall in model.walls:
        if truss_girt_bands(model.plan, wall.assembly) is None:
            continue
        read = bare_blocks(model, wall)
        assert read is not None, wall.tag
        faulty += [(wall.tag, b.child_key) for _s, b in read[0] + read[1]]
        graded += read[3]
        blocks = [m for m in wall.members if m.category == "truss_block" and m.screw]
        overlapping += sum(
            max(abs(a.p0[0] - b.p0[0]), abs(a.p0[1] - b.p0[1]), abs(a.z0_m - b.z0_m))
            < 3.5 * IN - 1e-6 for i, a in enumerate(blocks) for b in blocks[i + 1:])
    return graded, faulty, overlapping


def test_only_a_rake_nailer_over_an_outlooker_gable_has_screws_with_no_wood():
    """That gable's plates stop a rafter below the deck, so its nailer has nothing behind it.
    ``test_roof_gable_edge`` has the gable whose plates reach the deck, with no fault."""
    graded, faulty, overlapping = _tally(girt_shell()[1])
    assert graded > 150 and overlapping == 0
    assert faulty and all(tag.startswith(("W-U-2", "W-U-4")) and "-rake-" in key
                          for tag, key in faulty)


@pytest.mark.catlin
def test_no_catlin_girt_screw_misses(catlin_model_ro):
    graded, faulty, overlapping = _tally(catlin_model_ro)
    assert graded > 1000 and faulty == [] and overlapping == 0
