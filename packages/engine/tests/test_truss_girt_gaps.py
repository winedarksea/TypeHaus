"""Which holes the girts are framed round, and where a block could miss the studs, on
``_girt_shell_house``: a facade seam, a door header, a small sleeve."""

from __future__ import annotations

from dataclasses import replace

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

from typehaus.model import RoughOpening, inch
from typehaus.resolve import resolve
from typehaus.resolve.framing.openings import framed_around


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


def test_blocks_stay_on_module_across_a_seam_with_wall_start_studs():
    model, _ = resolve(girt_shell_plan(stud_origin="wall-start"))
    courses: dict[float, list[float]] = {}
    for tag in ("W-3a", "W-3b"):  # no openings on this facade
        for m in model.wall(tag).members:
            if m.category == "truss_block" and _tier(m) == "2":
                courses.setdefault(round(m.z0_m, 6), []).append(m.p0[0])
    assert len(courses) > 2
    for stations in courses.values():
        row = sorted(stations)
        bays = [b - a for a, b in zip(row, row[1:], strict=False)]
        assert max(bays) <= 35.5 * IN + 1e-6 and min(bays) >= 3.5 * IN - 1e-6


@pytest.mark.xfail(strict=True, reason="truss_girts snap(): a block over a door header lands "
                   "between cripples and laps no wood")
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


@pytest.mark.parametrize("sill_in", [48, 30])
def test_a_small_framed_sleeve_has_wood_behind_its_jamb_blocks(sill_in):
    """7" in a clear bay. The end blocks bear on the rough sill and the head nailer; a course
    at 48" blocks the posts between them, on an upright each side. At 30" no course does."""
    sleeve = RoughOpening(uid="SLEEVE0002", tag="RO-SMALL", host="W-4", width=inch(7),
                          height=inch(7), sill_height=inch(sill_in),
                          position=_at("N-4", 44.5 / 12), penetration_for=("DR-X",))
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
