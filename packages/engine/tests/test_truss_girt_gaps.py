"""Which holes the girts are framed round, and where a block could miss the studs, on
``_girt_shell_house``: a facade seam, a door header, a small sleeve."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from _girt_shell_house import _at, girt_shell, girt_shell_plan
from test_truss_girt_geometry import (
    _HORIZONTAL,
    _STUDLIKE,
    IN,
    _openings,
    _station,
    _tier,
)

from typehaus.checks.structural.girt_block_backing import girt_block_backing
from typehaus.findings import Result
from typehaus.model import RoughOpening, inch
from typehaus.resolve import resolve
from typehaus.resolve.framing.girt_jamb_backing import head_backing
from typehaus.resolve.framing.openings import framed_around
from typehaus.resolve.girt_screws import Wood, screw_in_wood


def _lap(block, wall) -> float:
    """The widest stud contact of a block, metres; negative where it misses."""
    centre = _station(block, wall)
    return max((min(centre + 1.75 * IN, _station(m, wall) + 0.75 * IN)
                - max(centre - 1.75 * IN, _station(m, wall) - 0.75 * IN)
                for m in wall.members if m.category in _STUDLIKE
                and m.z0_m < block.z1_m - 1e-9 and block.z0_m < m.z1_m - 1e-9), default=-1.0)


def _on_a_horizontal(block, wall) -> bool:
    centre = _station(block, wall)
    for m in wall.members:
        if m.category in _HORIZONTAL and m.p0 != m.p1:
            lo, hi = sorted((_station(m, wall), _station(m, wall, 1)))
            if lo <= centre <= hi and m.z0_m < block.z1_m and block.z0_m < m.z1_m:
                return True
    return False


def test_a_bored_penetration_is_invisible_and_a_big_sleeve_is_framed():
    shell = girt_shell()[1]
    """The line is size, not kind: 2 1/2" is drilled through, 12 1/2" interrupts the girts."""
    wall = shell.wall("W-4")
    hosted = {o.tag: (i, o) for i, o in enumerate(
        o for o in shell.openings if o.host_wall == "W-4")}
    framed = {o.tag for o in _openings(shell, wall)}
    assert framed == {"RO-SLEEVE"}
    for tag, (index, opening) in hosted.items():
        assert opening.penetration_for
        keys = [m.child_key for m in wall.members
                if m.child_key in (f"buck-head-{index:03d}", f"ladder-head-outer-girt-{index:03d}")
                or m.child_key.startswith(f"strapping-jamb-outer-girt-{index:03d}-")]
        assert bool(keys) == (tag == "RO-SLEEVE"), (tag, keys)
    bore = hosted["RO-BORE"][1]
    # 4" is drilled, 4 1/2" is framed, and so is a small hole that names no penetration.
    for size, named, expected in ((4, True, False), (4.5, True, True), (2.5, False, True)):
        hole = replace(bore, width_m=size * IN, height_m=size * IN,
                       penetration_for=bore.penetration_for if named else ())
        assert framed_around(hole) is expected, (size, named)


def _hole(tag: str, host: str, node: str, edge_in: float, *, width: float, height: float,
          sill: float) -> RoughOpening:
    return RoughOpening(uid=f"HOLE{tag[-6:]:0>6}", tag=tag, host=host, width=inch(width),
                        height=inch(height), sill_height=inch(sill),
                        position=_at(node, edge_in / 12), penetration_for=("DR-X",))


@pytest.mark.parametrize("hole", [None, ("W-3a", 5.5), ("W-3b", 5.5), ("W-3a", 4), ("W-3b", 4)])
def test_one_block_carries_each_course_at_a_seam_with_wall_start_studs(hole):
    """W-3a owns the seam. A hole in either wall may take its place there: the course is then
    blocked on the other wall's end stud, or by neither where the jamb post is in the way."""
    extra = () if hole is None else (
        _hole("RO-SEAM", hole[0], "N-P2", hole[1], width=20, height=30, sill=30),)
    model, _ = resolve(girt_shell_plan(stud_origin="wall-start", extra=extra))
    walls = [model.wall(tag) for tag in ("W-3a", "W-3b")]
    seam = walls[0].axis[1][0]
    blocks = [m for w in walls for m in w.members if m.category == "truss_block"]
    studs = [m.p0[0] for w in walls for m in w.members if m.category in _STUDLIKE]
    field: dict[float, list[float]] = {}
    for block in blocks:
        if block.child_key[len("block-2-"):][:3].isdigit():  # a field course's, not a hole's
            field.setdefault(round(block.z0_m, 6), []).append(block.p0[0])
    for z, stations in field.items():
        beside = [b.p0[0] for b in blocks if "-jamb-" in b.child_key
                  and abs(b.z0_m - z) < 3.5 * IN - 1e-6]
        row = sorted([*stations, *beside])
        bays = [b - a for a, b in zip(row, row[1:], strict=False)]
        assert min(bays) >= 3.5 * IN - 1e-6
        if hole is None:
            assert max(bays) <= 35.5 * IN + 1e-6
        at_seam = [x for x in stations if abs(x - seam) < 3.5 * IN]
        # The screw is at the block's centre: 0.7" of wood each side of it, in one stud.
        assert all(min(abs(x - s) for s in studs) <= 0.05 * IN for x in at_seam)
        assert at_seam or (hole is not None and hole[1] == 4 and beside)
    assert len(field) > 2


@pytest.mark.parametrize("offset_in", [28, 36, 52])
def test_every_field_block_over_a_door_header_laps_wood(offset_in):
    model, _ = resolve(girt_shell_plan(seated_in=offset_in))
    wall = model.wall("W-1b")
    top = max(m.z1_m for m in wall.members if m.category in _STUDLIKE)
    run = max(_station(m, wall) for m in wall.members if m.category in _STUDLIKE)
    blocks = [b for b in wall.members if b.category == "truss_block" and _tier(b) == "2"
              and b.z0_m < top and 6 * IN < _station(b, wall) < run - 6 * IN]
    assert blocks
    assert not [b.child_key for b in blocks
                if _lap(b, wall) <= 0 and not _on_a_horizontal(b, wall)]


def _flat_door(**main):
    plan = girt_shell_plan(seated_in=36, **main)
    return plan.with_elements("main", tuple(
        e.model_copy(update={"header_spec": "flat 2x6 nonbearing"}) if e.tag == "D-SEATED" else e
        for e in plan.elements["main"]))


def test_a_block_over_a_flat_header_gets_the_one_cripple_it_needs():
    """R602.7.4 leaves the head open: only a girt block there asks for wood."""
    wall = resolve(_flat_door())[0].wall("W-1b")
    header = next(m for m in wall.members if m.category == "header")
    lo, hi = _station(header, wall), _station(header, wall, 1)
    over = [b for b in wall.members if b.category == "truss_block" and b.z0_m > header.z1_m
            and lo < _station(b, wall) < hi and not _on_a_horizontal(b, wall)]
    cripples = [m for m in wall.members if m.category == "cripple" and m.z0_m >= header.z1_m - 1e-9]
    assert over and {round(_station(b, wall), 6) for b in over} == {
        round(_station(m, wall), 6) for m in cripples}
    assert len(cripples) == len({m.p0 for m in cripples})
    plate = min(m.z0_m for m in wall.members if m.category == "plate" and m.z0_m > header.z1_m)
    assert all((m.z0_m, m.z1_m) == (header.z1_m, plate) for m in cripples)


def test_a_block_over_a_flat_header_in_a_gable_gets_a_cripple_up_to_the_raked_plate():
    plan = girt_shell_plan()
    plan = plan.with_elements("upper", tuple(
        e.model_copy(update={"header_spec": "flat 2x6 nonbearing"}) if e.tag == "WIN-G" else e
        for e in plan.elements["upper"]))
    wall = resolve(plan)[0].wall("W-U-4a")
    header = next(m for m in wall.members if m.category == "header")
    plate = next(m for m in wall.members if m.child_key == "plate-raked-1")

    def underside(member):
        run = (_station(member, wall) - _station(plate, wall)) / plate.length_m
        return plate.z0_m + run * (plate.z0_end_m - plate.z0_m)

    lo, hi = _station(header, wall), _station(header, wall, 1)
    over = {round(_station(b, wall), 6) for b in wall.members
            if b.category == "truss_block" and b.child_key[8:11].isdigit()
            and header.z1_m < b.z0_m and b.z1_m < underside(b) and lo < _station(b, wall) < hi}
    cripples = [m for m in wall.members if m.child_key.startswith("cripple-girt-")]
    assert over and over == {round(_station(m, wall), 6) for m in cripples}
    assert all(m.z0_m == header.z1_m and m.z1_m == pytest.approx(underside(m))
               for m in cripples)


@pytest.mark.parametrize("sill_in, bare", [(88, ()), (86, ("40.0 in", "72.0 in"))])
def test_a_block_over_a_flat_header_that_gets_no_cripple_is_a_finding(sill_in, bare):
    """A sleeve over the door brings a board across the bay. At 88" that board backs the course
    over it, its top 1 1/4" up the block. At 86" the course passes above it, where nothing can
    carry a cripple."""
    sleeve = _hole("RO-OVER", "W-1b", "N-P1", 49, width=5, height=7.75 if not bare else 5,
                   sill=sill_in)
    model, _ = resolve(_flat_door(extra=(sleeve,)))
    assert not [m for m in model.wall("W-1b").members if m.child_key.startswith("cripple-girt-")]
    findings = girt_block_backing(SimpleNamespace(model=model))
    failed = [f for f in findings if f.result is Result.FAIL and f.element_tags == ("W-1b",)]
    assert len(failed) == bool(bare)
    assert all(f"station {at}, 96.0 in up" in failed[0].message for at in bare)


def test_the_screw_needs_wood_not_just_the_block():
    """A screw 1/4" off a stick the block laps misses it; two abutting sticks are one."""
    in_m = 0.0254
    stick = Wood(104.25 * in_m, 105.75 * in_m, 0.0, 1.0)
    jack = Wood(102.75 * in_m, 104.25 * in_m, 0.0, 1.0)
    assert stick.laps(104 * in_m, 1.75 * in_m, 0.4, 0.5)
    assert not screw_in_wood([stick], 104 * in_m, 0.45, 0.095 * in_m)
    assert screw_in_wood([stick], 104.5 * in_m, 0.45, 0.095 * in_m)
    assert screw_in_wood([stick, jack], 104.25 * in_m, 0.45, 0.095 * in_m)


def test_a_cripple_does_not_cross_a_hole():
    wall = resolve(_flat_door())[0].wall("W-1b")
    pieces = [m for m in wall.members if m.category == "truss_block"]
    frame = SimpleNamespace(
        wall=replace(wall, members=tuple(m for m in wall.members if m.category != "cripple")),
        direction=(1.0, 0.0), station_of=lambda m: _station(m, wall))
    first, second = head_backing(frame, pieces, [], [])
    at = _station(first, wall)
    hole = (at - 0.05, at + 0.05, first.z0_m + 0.1, first.z0_m + 0.2)
    left, = head_backing(frame, pieces, [], [hole])
    assert left.p0 == second.p0


@pytest.mark.parametrize("sill_in", [48, 30])
def test_a_small_framed_sleeve_has_wood_behind_its_jamb_blocks(sill_in):
    """7" in a clear bay. The end blocks bear on the rough sill and the head nailer; a course
    at 48" blocks the posts between them, on an upright each side. At 30" no course does."""
    sleeve = _hole("RO-SMALL", "W-4", "N-4", 44.5, width=7, height=7, sill=sill_in)
    model, _ = resolve(girt_shell_plan(extra=(sleeve,)))
    wall = model.wall("W-4")
    jambs = [m for m in wall.members
             if m.category == "truss_block" and m.child_key.startswith("block-2-jamb-002-")]
    assert len(jambs) == (6 if sill_in == 48 else 4)
    assert not [m.child_key for m in jambs
                if _lap(m, wall) < 0.75 * IN - 1e-6 and not _on_a_horizontal(m, wall)]
    sides = [m for m in wall.members if m.child_key.startswith("cripple-side-")]
    assert len(sides) == (2 if sill_in == 48 else 0)
    assert all(m.profile == "2x6" and m.length_m == pytest.approx(7 * IN) for m in sides)


def test_two_sleeves_side_by_side_share_the_upright_between_them():
    pair = tuple(_hole(f"RO-PAIR-{i}", "W-4", "N-4", edge, width=4.5, height=7, sill=sill)
                 for i, (edge, sill) in enumerate(((41, 47), (48.5, 50))))
    wall = resolve(girt_shell_plan(extra=pair))[0].wall("W-4")
    sticks = [m for m in wall.members if m.category in _STUDLIKE]
    sides = [m for m in sticks if m.child_key.startswith("cripple-side-")]
    assert len(sides) == 1
    assert not [m.child_key for m in sticks if m is not sides[0]
                and abs(_station(m, wall) - _station(sides[0], wall)) < 1.5 * IN - 1e-6
                and m.z0_m < sides[0].z1_m - 1e-6 and sides[0].z0_m < m.z1_m - 1e-6]
    assert not [m.child_key for m in wall.members if m.category == "truss_block"
                and m.child_key.startswith(("block-2-jamb-002-", "block-2-jamb-003-"))
                and _lap(m, wall) < 0.75 * IN - 1e-6 and not _on_a_horizontal(m, wall)]
