"""Where a girt block's screw goes (``resolve/girt_screws.py``), rule by rule, and the count that
keeps a missed screw from slipping in."""

from __future__ import annotations

import math
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _girt_shell_house import girt_shell

from typehaus.checks.structural.girt_block_backing import block_backings
from typehaus.resolve.framing.girt_support_spacing import (
    complete_support_stations,
    onto_wood,
    rail_reader,
)
from typehaus.resolve.framing.truss_girts import truss_girt_bands
from typehaus.resolve.girt_piece_supports import held_along, loose_boards, support_pieces
from typehaus.resolve.girt_runs import boards_of, cuts_for
from typehaus.resolve.girt_screws import (
    GirtWall,
    Wood,
    _slide,
    find_screw,
    girt_walls,
    screw_in_wood,
)
from typehaus.resolve.model import FramedMember, ResolvedWall
from typehaus.resolve.sheet_layout_backing import Frame
from typehaus.takeoff.framing import framing_takeoff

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
    found = find_screw(read, block, s * IN)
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


def _joint(*studs, blocks=()):
    """Two 48" boards butted at 48", on 16" studs with a 32" block module."""
    boards = _wood(0, 48, 24, 27.5), _wood(48, 96, 24, 27.5)
    layer = SimpleNamespace(function="sheathing", polygon=[(0.0, 0.0), (96 * IN, 0.0)])
    wall = ResolvedWall("w", "W", "", "", ((0.0, 0.0), (96 * IN, 0.0)), (), 0.0, 9.0,
                        members=blocks)
    object.__setattr__(wall, "layers", (layer,))
    return GirtWall(wall, Frame((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), 0.0, 1.0), 96 * IN,
                    tuple(_wood(c - 0.75, c + 0.75) for c in studs), boards, _RADIUS, _EDGE, True,
                    32 * IN)


def _driven(read, *stations):
    return replace(read, wall=replace(read.wall, members=tuple(
        replace(b, screw=(s * IN, 0.0, 25.75 * IN))
        for i, s in enumerate(stations) for b in (_block(s, key=f"block-2-001-{i:02d}"),))))


def test_two_boards_butted_at_a_joint_are_each_held_by_their_own_screw():
    """A block on the joint's stud holds neither board (its screw needs 1.04" of each), so each
    takes one on the next stud in: 16" from the joint, inside half of 32 + 3 1/2"."""
    studs = (0.75, 16, 32, 48, 64, 80, 95.25)
    model = SimpleNamespace(openings=[], walls=[])
    read = _joint(*studs)
    joint = _block(48, key="block-2-001-09")
    assert find_screw(read, joint, 48 * IN) is None
    # Held as one 96" stick: 16, 48 (the joint) and 80. As two boards, both are loose.
    held = _driven(read, 16, 80)
    held = replace(held, wall=replace(held.wall, members=(*held.wall.members, joint)))
    assert len(list(loose_boards([held]))) == 2
    fixed = support_pieces(model, [held])[0]
    at = sorted(round(fixed.screw_at(b)[0] / IN, 2) for b in fixed.wall.members)
    assert at == [16, 32, 64, 80] and not list(loose_boards([fixed]))
    assert joint.child_key not in {b.child_key for b in fixed.wall.members if not b.screw}
    # With no stud on one side of the joint, that board stays loose and is reported.
    bare = support_pieces(model, [replace(held, backing=held.backing[:4])])
    assert [round(b.parts[0][1].s0 / IN) for b in loose_boards(bare)] == [48]


def test_a_doors_sill_beam_takes_no_field_block():
    """Its two seats hold it, and it stands outboard of the girts where a block falls short."""
    beam, model = _wood(16, 80, 24, 29.5), SimpleNamespace(openings=[], walls=[])
    read = _driven(replace(_joint(16, 32, 48, 64, 80), girts=(beam,)), 16, 80)
    assert len(support_pieces(model, [read])[0].wall.members) > 2
    seated = replace(read, girts=(replace(beam, seated=True),))
    assert support_pieces(model, [seated])[0].wall.members == read.wall.members
    assert not list(loose_boards([seated]))


def test_a_long_board_is_cut_on_the_stud_midway_between_two_blocks():
    """36 ft, blocks at 16, 48, 80 ... 400, 416: a 20 ft and a 16 ft stick is the least lumber, and
    16" x an even number is a stud between two blocks. No joint asks for a block."""
    held = [s * IN for s in (*range(16, 401, 32), 416)]
    studs = [s * IN for s in range(0, 433, 16)]
    module, face = 32 * IN, 3.5 * IN
    cuts = cuts_for(432 * IN, held, studs, module, face)
    assert [round(c / IN, 3) for c in cuts] in ([192], [240])
    assert cuts_for(240 * IN, held[:7], studs, module, face) == []
    # Screws too far apart to leave both sides of any joint held: no cut is invented.
    assert cuts_for(432 * IN, [s * IN for s in range(16, 432, 80)], studs, module, face) is None


def test_a_girt_runs_through_a_wall_joint_and_stops_at_a_corner_and_an_opening():
    """The shell's south facade is two walls. One board crosses their joint; the 2x4s that meet at
    a corner, or stop either side of a window, are their own; each wall keeps its own part."""
    model = girt_shell()[1]
    parts = {}
    for wall in model.walls:
        for m in wall.members:
            if m.board is not None:
                parts.setdefault(m.board, []).append((wall.tag, m))
    assert {tuple(sorted(tag for tag, _m in p)) for p in parts.values()} >= {("W-1a", "W-1b")}
    for board, members in parts.items():
        assert math.dist(*board) <= 20 * 12 * IN + 1e-6
        assert len({tag for tag, _m in members}) == len(members) > 1
        assert sum(m.length_m for _t, m in members) == pytest.approx(math.dist(*board), abs=2e-3)
        level = {m.p0[1] for _t, m in members} | {m.p1[1] for _t, m in members}
        assert len(level) == 1 or len({m.p0[0] for _t, m in members}) == 1
    reads = girt_walls(model)
    seam = next(b for b in boards_of(reads, 3.5 * IN) if len(b.parts) == 2)
    assert held_along(reads, seam)
    # And it is bought as one stick.
    row = next(r for r in framing_takeoff(model) if r["category"] == "strapping")
    girts = [m for m in model.all_members() if m.category == "strapping"]
    assert row["pieces"] == len(girts) - sum(len(p) - 1 for p in parts.values())


def _tally(model):
    """``(screws graded, faults, overlapping pairs)`` over every girt wall."""
    graded, faults, overlapping, backings = 0, [], 0, block_backings(model)
    for wall in model.walls:
        if truss_girt_bands(model.plan, wall.assembly) is None:
            continue
        read = backings[wall.tag]
        faults += [(wall.tag, b.child_key) for _s, b in read.bare + read.missed]
        faults += [(wall.tag, round(g.s0 / IN), round(g.z0 / IN)) for g in read.loose]
        graded += read.graded
        blocks = [m for m in wall.members if m.category == "truss_block" and m.screw]
        overlapping += sum(
            max(abs(a.p0[0] - b.p0[0]), abs(a.p0[1] - b.p0[1]), abs(a.z0_m - b.z0_m))
            < 3.5 * IN - 1e-6 for i, a in enumerate(blocks) for b in blocks[i + 1:])
    return graded, faults, overlapping


def test_a_whole_shell_with_an_outlooker_gable_has_no_loose_girt_and_no_missed_screw():
    """Its rake nailer runs under the outlookers, onto the end rafter and the raked plates. (The
    course over the wall's own plates has no rim modelled behind it, and is UNKNOWN.)"""
    model = girt_shell()[1]
    graded, faults, overlapping = _tally(model)
    assert graded > 200 and faults == [] and overlapping == 0
    lookout = next(m for m in model.roofs[0].members if m.category == "outlooker"
                   and 1.0 < m.p0[1] < 2.0)
    wall = model.wall("W-U-4b") if model.wall("W-U-4b").axis[0][1] < 1 else model.wall("W-U-2a")
    rake = next(m for m in wall.members if "-rake-" in m.child_key and m.p0 != m.p1)
    share = (lookout.p0[1] - rake.p0[1]) / (rake.p1[1] - rake.p0[1])
    slope = (rake.z0_end_m - rake.z0_m) / (rake.p1[1] - rake.p0[1])
    assert rake.z1_m + share * (rake.z0_end_m - rake.z0_m) <= lookout.z0_m + 1e-6
    # A square block's upper corner stays under the nailer's top, and so out of the roof deck.
    blocks = [m for m in wall.members if m.category == "truss_block" and "-rake-" in m.child_key]
    assert blocks and all(
        b.z1_m <= rake.z1_m + slope * (b.p0[1] - rake.p0[1]) - abs(slope) * 1.75 * IN + 1e-6
        for b in blocks)


@pytest.mark.catlin
def test_no_catlin_girt_screw_misses(catlin_model_ro):
    graded, faults, overlapping = _tally(catlin_model_ro)
    assert graded > 1300 and faults == [] and overlapping == 0
