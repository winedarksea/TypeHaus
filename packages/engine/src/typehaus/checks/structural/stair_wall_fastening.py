"""A stair board lying along a wall holds on the fasteners billed for it.

The stations, loads and maker's rows are ``joints/stair_ledger``'s. A board no row covers is
UNKNOWN, never passed.
"""

from __future__ import annotations

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result, not_applicable
from typehaus.joints.stair_ledger import Fastening, stair_fastenings
from typehaus.quantities import M_PER_IN

CHECK_ID = "structural.stair_wall_fastening"


@check(Tier.STRUCTURAL, CHECK_ID)
def stair_wall_fastening(ctx: CheckContext) -> list[Finding]:
    """Grade every stair landing board and ledger along a wall against its maker's row."""
    found = stair_fastenings(ctx.model)
    if not found:
        return [not_applicable(CHECK_ID, "no stair board lies along a wall")]
    return [_finding(record) for record in found]


def _finding(record: Fastening) -> Finding:
    label = f"{record.stair}:{record.member.child_key} on {record.host}"
    tags = (record.stair, record.host)
    if record.problem is not None:
        return _advisory(CHECK_ID, f"{label}: {record.problem}", tags, Result.UNKNOWN,
                         "read the maker's row for this board and wall, or bear the board "
                         "another way")
    worst = record.worst
    pried = worst.demand_lb / worst.capacity_lb < worst.ratio - 1e-9
    load, capacity, way = ((worst.uplift_lb, worst.uplift_capacity_lb, " up") if pried
                           else (worst.demand_lb, worst.capacity_lb, ""))
    reading = ("; a raked ledger on the level row, which loads the ledger across its grain, "
               "its weaker way" if record.raked else "")
    where = "anchors into concrete" if record.concrete else "screws into the studs"
    return _advisory(
        CHECK_ID, f"{label}: {record.count} x {record.item.model} {where}; worst station "
        f"{load:.0f} lb{way} of {capacity:.0f} at "
        f"{worst.at_m / M_PER_IN:.0f}\" (d/c {worst.ratio:.2f}){reading}. "
        f"Row: {record.item.ledger.source}",
        tags, Result.PASS if record.holds else Result.FAIL,
        None if record.holds else "add a stud under the load, or a second board fastener row",
        code=record.item.ledger.source)
