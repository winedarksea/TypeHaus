"""Girt screws driven into a floor's rim board: one finding a house (``structural.girt_screw_rim``).

ESR-1078 §3.3 takes sawn lumber, glulam and the face of CLT, and wants the point buried in the
main member. A rim board is engineered wood, and a thin one is less than the thread past the
sheathing, so no row covers either. The hand reading (note, "The screws into the rim") is printed
for scale; it is not a pass.
"""

from __future__ import annotations

from collections import Counter

from typehaus.checks._authoring import structural_advisory
from typehaus.checks.structural import girt_fastening_table as table
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.girt_screws import GirtWall
from typehaus.resolve.model import FramedMember


def _sawn(stock: str) -> bool:
    """A nominal size (``2x12``, with or without its species) is sawn; a rim board or LSL is not."""
    return stock.partition(":")[0].replace("x", "").isdigit()


def rim_screws(read: GirtWall) -> list[tuple[str, FramedMember]]:
    """``(stock, block)`` for each screw held only by a floor member that is not sawn lumber."""
    out = []
    for block in read.wall.members:
        if block.screw is None or not read.on_framing(block):
            continue
        at = read.screw_at(block)
        held = [w for w in read.backing if w.edge(*at) >= read.radius - 1e-6]
        if held and all(w.stock and not _sawn(w.stock) for w in held):
            out.append((max(held, key=lambda w: w.edge(*at)).stock, block))
    return out


def rim_finding(check_id: str, reads: list[GirtWall], crossing,
                suction_psf: float | None) -> Finding | None:
    """The one UNKNOWN for screws into rim boards, or None where there are none."""
    count: Counter[str] = Counter()
    worst: dict[str, float] = {}
    tags = set()
    for read in reads:
        for stock, block in rim_screws(read):
            count[stock] += 1
            tags.add(read.wall.tag)
            if suction_psf is not None and block.screw is not None:
                height = read.cladding_height(block, crossing.course_in * M_PER_IN) / M_PER_IN
                pull = (table.crossing_demand_lb(suction_psf, crossing.block_in, height)
                        + table.prying(crossing.block_in, height, crossing.girt_in,
                                       crossing.block_depth_in, crossing.panel_in,
                                       crossing.girt_density,
                                       (block.screw[2] - block.z0_m) / M_PER_IN)[2])
                worst[stock] = max(worst.get(stock, 0.0), pull)
    if not count:
        return None
    past = crossing.length_in - crossing.through_in
    text = []
    for stock, n in sorted(count.items()):
        thick = cross_section(stock).width_m / M_PER_IN
        thread = min(thick, past)
        hold = (table.nds_wood_screw_withdrawal_per_in(table.LSL_WITHDRAWAL_FACE_SG,
                                                       crossing.diameter_in)
                * thread * table.C_D_WIND)
        line = f"{n} into {stock}, {thread:g} in of thread"
        if past > thick + 1e-6:
            line += f" with the point {past - thick:g} in through it"
        if stock in worst:
            line += (f" (if it is TimberStrand LSL, NDS 12.2.2.1 at its face's SG "
                     f"{table.LSL_WITHDRAWAL_FACE_SG:g} reads {hold:.0f} lb against "
                     f"{worst[stock]:.0f} lb)")
        text.append(line)
    return structural_advisory(
        check_id, f"{sum(count.values())} girt screws hold in a floor's rim, not a stud: "
                  f"{'; '.join(text)}. ESR-1078 §3.3 covers sawn lumber, glulam and CLT, no other "
                  f"engineered wood, and wants the point buried, so the report does not rate them",
        tuple(sorted(tags)), Result.UNKNOWN,
        code=f"ICC-ES ESR-1078 ({table.REVISION}), §3.3",
        fix_hint="an engineer's acceptance, or FastenMaster's written withdrawal for this screw "
                 "in the rim board bought")
