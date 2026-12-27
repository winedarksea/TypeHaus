"""The girt screws' edge and end distances against ESR-1078 Table 6: one finding a house.

``structural.girt_screw_edge`` reports it. Table 6 (axial loading) asks 4D of edge and 10D of end
distance; half a 2x stud's 1-1/2 in face is less than 4D, so no row covers the screw and the
answer is UNKNOWN until an engineer or the maker gives one.
"""

from __future__ import annotations

from typehaus.checks._authoring import structural_advisory
from typehaus.checks.registry import CheckContext
from typehaus.checks.structural import girt_fastening_table as table
from typehaus.checks.structural.girt_block_backing import graded_blocks
from typehaus.findings import Finding, Result
from typehaus.quantities import M_PER_IN
from typehaus.resolve.girt_screws import GirtWall

_TOL_IN = 1e-3


def edge_finding(ctx: CheckContext, check_id: str, reads: list[GirtWall], crossing,
                 suction_psf: float | None, load_lb: float | None) -> Finding | None:
    """The one UNKNOWN for every girt screw short of Table 6, or None where all meet it."""
    code = f"ICC-ES ESR-1078 ({table.REVISION}), Table 6"
    edge, end = table.AXIAL_EDGE_D * table.THREAD_DIAMETER_IN, \
        table.AXIAL_END_D * table.THREAD_DIAMETER_IN
    edges: list[float] = []
    ends: list[float] = []
    tags = []
    for read in reads:
        placed = [b for b in graded_blocks(read) if b.screw is not None]
        near = [max((w.edge(*read.screw_at(b)) for w in read.backing), default=0.0) / M_PER_IN
                for b in placed]
        far = [read.end_distance(b) / M_PER_IN for b in placed]
        edges += near
        ends += far
        if any(x < edge - _TOL_IN for x in near) or any(x < end - _TOL_IN for x in far):
            tags.append(read.wall.tag)
    short = [x for x in edges if x < edge - _TOL_IN]
    close = [x for x in ends if x < end - _TOL_IN]
    if not short and not close:
        return None
    text = []
    if short:
        text.append(
            f"{len(short)} of {len(edges)} girt screws stand {min(short):.2f} to {max(short):.2f} "
            f"in from the edge of the stud or board they enter; the report asks "
            f"{table.AXIAL_EDGE_D}D = {edge:.2f} in ({table.AXIAL_EDGE_PREDRILLED_D}D = "
            f"{table.AXIAL_EDGE_PREDRILLED_D * table.THREAD_DIAMETER_IN:.2f} in in a lead hole), "
            f"and a 2x stud's face gives 0.75 in at most")
    if close:
        text.append(
            f"{len(close)} stand {min(close):.2f} to {max(close):.2f} in from the end of their "
            f"girt or post, where it asks {table.AXIAL_END_D}D = {end:.2f} in "
            f"({table.AXIAL_END_PREDRILLED_D}D = "
            f"{table.AXIAL_END_PREDRILLED_D * table.THREAD_DIAMETER_IN:.2f} in in a lead hole)")
    text.append(
        f"FastenMaster's {table.HEADLOK_TER} rates a HeadLOK through foam into a 2x stud at about "
        f"{table.HEADLOK_TER_LB:g} lb and states no stud edge distance: related, but another "
        f"screw, 2 in into the stud and no wood block")
    longer = crossing.through_in + table.HEADLOK_TER_PENETRATION_IN
    option = f"a HeadLOK {longer:g} in long, which reaches that report's 2 in into the stud"
    if suction_psf is not None and load_lb is not None:
        area = table.tributary_area_ft2(crossing.block_in, crossing.course_in)
        option += (f" ({table.HEADLOK_TER_LB:g} lb over {area:.2f} sf = "
                   f"{table.HEADLOK_TER_LB / area:.1f} psf against {suction_psf:.1f} psf of "
                   f"suction by its tributary area; short of the {load_lb:.0f} lb this check "
                   f"counts with continuity)" if load_lb > table.HEADLOK_TER_LB else
                   f" ({table.HEADLOK_TER_LB:g} lb against {load_lb:.0f} lb)")
    return structural_advisory(
        check_id, "; ".join(text), tuple(sorted(tags)), Result.UNKNOWN, code=code,
        fix_hint=f"an engineer's acceptance; FastenMaster's written edge and end distances for "
                 f"this screw in a 2x stud; or {option}")
