"""Every girt block's screw finds framing: ``structural.girt_block_backing``.

The crossing screw runs through girt, block and sheathing into a stud, plate, header or post
(``structural.girt_fastening`` grades that screw). ``resolve/girt_screws.py`` places it; this reads
the placed point. FAIL where the block stands over an empty bay, where any of the screw's shank
is outside the wood behind, where it misses the girt in front, or where a girt board, a
head or sill course or a jamb post is not held near both its ends
(``resolve/girt_piece_supports.py``; one-tier walls). UNKNOWN where no framing or sheathing is
read, or none past the wall's plates.
Edge and end distances are ``structural.girt_screw_edge``'s, a rim's hold ``girt_screw_rim``'s.

* Graded against the members, floor rims and posts whose face touches the sheathing's back
  (``sheet_layout_backing``).
* A door sill's seats carry several screws of their own, which are not placed: they are listed,
  and UNKNOWN where one is not over wood.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.girt_screw_rim import rim_screws
from typehaus.findings import Finding, defect, not_applicable, passed, unknown
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.girt_sill_course import sill_block_screws
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY
from typehaus.resolve.framing.truss_girts import truss_girt_bands
from typehaus.resolve.girt_piece_supports import loose_boards
from typehaus.resolve.girt_screws import GirtWall, girt_walls, screw_in_wood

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
    """The wall's blocks that stand on the sheathing, over its framing or a floor's."""
    return [b for b in read.wall.members if b.category == BLOCK_CATEGORY and read.on_framing(b)]


@dataclass
class Backing:
    """One wall's blocks, sorted by what is behind them; each as ``(station, block)``."""

    bare: list = field(default_factory=list)      #: no wood behind
    missed: list = field(default_factory=list)    #: the screw is not wholly in wood
    unread: list = field(default_factory=list)    #: past the plates, with nothing modelled there
    seats: list = field(default_factory=list)     #: a door sill beam's seats
    adrift: list = field(default_factory=list)    #: those of them not over wood
    loose: list = field(default_factory=list)     #: girt pieces not held near both ends
    graded: int = 0                               #: screws read
    rim: int = 0                                  #: of those, in a floor's rim


def block_backings(model) -> dict[str, Backing]:
    """Every girt wall graded, by tag; one whose sheathing face is not read is left out."""
    reads = girt_walls(model)
    out = {read.wall.tag: _blocks_of(read) for read in reads}
    for board in loose_boards(reads):  # once, on the first wall it crosses
        if not any(wood.laps(reads[n].station(b), 0.0, b.z0_m, b.z1_m)
                   for n, wood, _back in board.parts for _s, b in out[reads[n].wall.tag].unread):
            n, wood, _back = board.parts[0]
            out[reads[n].wall.tag].loose.append(wood)
    return out


def _blocks_of(read: GirtWall) -> Backing:
    out, wall = Backing(), read.wall
    foot = min(m.z0_m for m in wall.members if m.category == "plate")
    for block in graded_blocks(read):
        s, half = read.station(block), cross_section(block.profile).depth_m / 2.0
        at = read.screw_at(block)
        held = screw_in_wood(read.backing, *at, read.radius)
        past = (block.z1_m <= foot + _TOL_M
                or block.z0_m >= _wall_top(wall, s, read.run) - _TOL_M)
        if sill_block_screws(block) is not None:
            out.seats.append((s, block))
            if not held:
                out.adrift.append((s, block))
            continue
        out.graded += 1
        if not any(w.laps(s, half, block.z0_m, block.z1_m) for w in read.backing):
            (out.unread if past else out.bare).append((s, block))
        elif block.screw is None or not held or not any(
                g.edge(*at) >= read.radius - _TOL_M for g in read.girts if not g.seated):
            out.missed.append((s, block))
    out.rim = len(rim_screws(read))
    return out


def _named(wall, blocks) -> str:
    named = "; ".join(f"station {s / M_PER_IN:.1f} in, {(b.z0_m - wall.z0_m) / M_PER_IN:.1f} "
                      f"in up" for s, b in blocks[:_NAMED])
    return named + (f"; and {len(blocks) - _NAMED} more" if len(blocks) > _NAMED else "")


def _pieces(wall, loose) -> str:
    named = "; ".join(f"stations {g.s0 / M_PER_IN:.1f} to {g.s1 / M_PER_IN:.1f} in, "
                      f"{(g.z0 - wall.z0_m) / M_PER_IN:.1f} in up" for g in loose[:_NAMED])
    return named + (f"; and {len(loose) - _NAMED} more" if len(loose) > _NAMED else "")


@check(Tier.STRUCTURAL, _ID)
def girt_block_backing(ctx: CheckContext) -> list[Finding]:
    """Each girt block's screw is in framing, and each girt is held near both ends."""
    out: list[Finding] = []
    walls, graded, rim = 0, 0, 0
    seats: Counter[str] = Counter()
    backings = block_backings(ctx.model)
    for wall in ctx.model.walls:
        if truss_girt_bands(ctx.model.plan, wall.assembly) is None:
            continue
        tags = (wall.tag,)
        found = backings.get(wall.tag)
        if found is None:
            out.append(unknown(_ID, f"{wall.tag}: no framing and sheathing to read behind its "
                                    f"girt blocks", tags, code=_CODE))
            continue
        walls, graded, rim = walls + 1, graded + found.graded, rim + found.rim
        if found.seats:
            seats[wall.tag] = len(found.seats)
        if found.bare:
            out.append(defect(_ID, f"{wall.tag}: {len(found.bare)} girt block(s) with no framing "
                                   f"behind the sheathing, at {_named(wall, found.bare)}", tags,
                              code=_CODE, fix="put a stud, cripple or blocking behind each, or "
                                              "move the opening that displaced it"))
        if found.missed:
            out.append(defect(_ID, f"{wall.tag}: {len(found.missed)} girt screw(s) not wholly in "
                                   f"the girt and the framing, in blocks at "
                                   f"{_named(wall, found.missed)}", tags, code=_CODE,
                              fix="add a stud, cripple or blocking within reach of the block, or "
                                  "move the opening that displaced it"))
        if found.loose:
            out.append(defect(_ID, f"{wall.tag}: {len(found.loose)} girt board(s) with no screw "
                                   f"within half a bay of an end, a bay past the block "
                                   f"module, or no place to cut a long one, at "
                                   f"{_pieces(wall, found.loose)}", tags, code=_CODE,
                              fix="put a stud, cripple or blocking behind the girt near that end"))
        if found.unread:
            out.append(unknown(_ID, f"{wall.tag}: {len(found.unread)} girt block(s) past the "
                                    f"wall's plates have no rim modelled behind them, at "
                                    f"{_named(wall, found.unread)}", tags, code=_CODE))
        if found.adrift:
            out.append(unknown(_ID, f"{wall.tag}: {len(found.adrift)} door sill seat(s) are not "
                                    f"over framing at the block's centre, at "
                                    f"{_named(wall, found.adrift)}", tags, code=_CODE))
    if out:
        return out
    if not walls:
        return [not_applicable(_ID, "no wall carries girts on blocks", code=_CODE)]
    note = f", {rim} of them in a floor's rim (structural.girt_screw_rim)" if rim else ""
    if seats:
        named = ", ".join(f"{tag} {n}" for tag, n in sorted(seats.items()))
        note += (f"; {sum(seats.values())} door sill seats ({named}) carry screws of their own, "
                 f"not placed here")
    return [passed(_ID, f"{graded} girt screw(s) on {walls} wall(s), each into framing{note}; "
                        f"every girt is held near both ends", code=_CODE)]
