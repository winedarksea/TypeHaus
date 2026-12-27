"""Every girt block's screw finds framing: ``structural.girt_block_backing``.

The crossing screw runs through girt, block and sheathing into a stud, plate, header or post
(``structural.girt_fastening`` grades that screw). ``resolve/girt_screws.py`` places it; this reads
the placed point. FAIL where the block stands over an empty bay, where any of the screw's shank
is outside the wood behind, or where it misses the girt in front. UNKNOWN where no framing or
sheathing is read, and for a door sill seat, whose several screws are not placed. Edge and end
distances are ``structural.girt_fastening``'s.

* Graded from the foot of the wall's sole plate to its framed top, against the members and
  posts whose face touches the sheathing's back (``sheet_layout_backing``).
* A block opposite a floor is counted in the message and not graded: no rim is modelled there.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, defect, not_applicable, passed, unknown
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.girt_sill_course import sill_block_screws
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY
from typehaus.resolve.framing.truss_girts import truss_girt_bands
from typehaus.resolve.girt_screws import read_girt_wall, screw_in_wood

_ID = "structural.girt_block_backing"
_CODE = "ICC-ES ESR-1078 (revised 2026-12)"
_TOL_M = 1e-6
_NAMED = 6


def _wall_top(wall, station: float, run: float) -> float:
    if wall.plate_top_z_m is not None:
        return wall.plate_top_z_m
    if wall.top_z0_m is None or wall.top_z1_m is None:
        return wall.z1_m
    t = min(1.0, max(0.0, station / run))
    return wall.top_z0_m + (wall.top_z1_m - wall.top_z0_m) * t


def graded_blocks(read) -> list:
    """The wall's blocks with framing opposite, sole plate to framed top."""
    wall = read.wall
    foot = min(m.z0_m for m in wall.members if m.category == "plate")
    return [b for b in wall.members if b.category == BLOCK_CATEGORY and read.on_framing(b)
            and b.z1_m > foot + _TOL_M
            and b.z0_m < _wall_top(wall, read.station(b), read.run) - _TOL_M]


def bare_blocks(model, wall) -> tuple[list, list, list, int, int] | None:
    """``(bare blocks, screws missing, sill seats not read, graded, opposite a floor)``, or None
    where no sheathing face is read."""
    read = read_girt_wall(model, wall)
    if read is None:
        return None
    bare, missed, seats, graded = [], [], [], graded_blocks(read)
    for block in graded:
        s, half = read.station(block), cross_section(block.profile).depth_m / 2.0
        if not any(w.laps(s, half, block.z0_m, block.z1_m) for w in read.backing):
            bare.append((s, block))
            continue
        at = read.screw_at(block)
        held = screw_in_wood(read.backing, *at, read.radius)
        if sill_block_screws(block) is not None:  # a door sill beam's seat: several screws
            if not held:
                seats.append((s, block))
        elif not held or not screw_in_wood(read.girts, *at, read.radius):
            missed.append((s, block))
    count = sum(m.category == BLOCK_CATEGORY and read.on_framing(m) for m in wall.members)
    return bare, missed, seats, len(graded), count - len(graded)


def _named(wall, blocks) -> str:
    named = "; ".join(f"station {s / M_PER_IN:.1f} in, {(b.z0_m - wall.z0_m) / M_PER_IN:.1f} "
                      f"in up" for s, b in blocks[:_NAMED])
    return named + (f"; and {len(blocks) - _NAMED} more" if len(blocks) > _NAMED else "")


@check(Tier.STRUCTURAL, _ID)
def girt_block_backing(ctx: CheckContext) -> list[Finding]:
    """Each block under a girt has framing where its screw is driven."""
    out, walls, graded, floor = [], 0, 0, 0
    for wall in ctx.model.walls:
        if truss_girt_bands(ctx.model.plan, wall.assembly) is None:
            continue
        read = bare_blocks(ctx.model, wall)
        if read is None:
            out.append(unknown(_ID, f"{wall.tag}: no framing and sheathing to read behind its "
                                    f"girt blocks", (wall.tag,), code=_CODE))
            continue
        bare, missed, seats, here, opposite = read
        walls, graded, floor = walls + 1, graded + here, floor + opposite
        if bare:
            out.append(defect(_ID, f"{wall.tag}: {len(bare)} girt block(s) with no framing "
                                   f"behind the sheathing, at {_named(wall, bare)}", (wall.tag,),
                              code=_CODE, fix="put a stud, cripple or blocking behind each, or "
                                              "move the opening that displaced it"))
        if missed:
            out.append(defect(_ID, f"{wall.tag}: {len(missed)} girt screw(s) not wholly in the "
                                   f"girt and the framing, in blocks at {_named(wall, missed)}",
                              (wall.tag,), code=_CODE,
                              fix="add a stud, cripple or blocking within reach of the block, or "
                                  "move the opening that displaced it"))
        if seats:
            out.append(unknown(_ID, f"{wall.tag}: {len(seats)} door sill seat(s) lap framing, but "
                                    f"where each of their screws lands is not modelled, at "
                                    f"{_named(wall, seats)}", (wall.tag,), code=_CODE))
    if out:
        return out
    if not walls:
        return [not_applicable(_ID, "no wall carries girts on blocks", code=_CODE)]
    note = f"; {floor} opposite a floor are not graded, where no rim is modelled" if floor else ""
    return [passed(_ID, f"{graded} girt block(s) on {walls} wall(s), each screw into framing{note}",
                   code=_CODE)]
