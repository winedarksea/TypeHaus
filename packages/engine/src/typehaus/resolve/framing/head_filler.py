"""A ripped filler between a header and the plate when the gap is too short for cripples.

A 2x12 header under an 8' plate line leaves ~1 1/4": no cripple fits (``MIN_STUD_LINE_M``),
but left void it is a hole in the wall's nailing face, and a sheet joint landing over a
wide opening's header has no backing there (R602.10/R604 panel edges on framing). Framers
rip a block to the gap; it lies full stud depth, flush with the sheathing face.
A flat R602.7.4 header is not filled: its open head is that exception's point.
"""

from __future__ import annotations

from collections.abc import Callable

from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.short_members import MIN_STUD_LINE_M
from typehaus.resolve.framing.tables import member_actual
from typehaus.resolve.model import FramedMember

_MIN_GAP_M = 0.25 * M_PER_IN  # below this it is shimmed, not blocked
_LEVEL_TOL_M = 1e-6


def head_filler(parent_uid: str, opening_index: int, member: str, left, right,
                left_station: float, right_station: float, header_top: float,
                top_at: Callable[[float], float], opening_tag: str) -> FramedMember | None:
    """The filler over ``header-<i>``, or None where cripples fit, the gap is a shim, or
    the plate rakes over it."""
    top_l, top_r = top_at(left_station), top_at(right_station)
    if abs(top_l - top_r) > _LEVEL_TOL_M:
        return None
    gap = top_l - header_top
    if not _MIN_GAP_M <= gap < MIN_STUD_LINE_M:
        return None
    span = right_station - left_station
    return FramedMember(parent_uid, f"headfill-{opening_index}", "blocking", member,
                        left, right, header_top, top_l, span,
                        plan_width_m=member_actual(member)[1] * M_PER_IN,
                        opening_tag=opening_tag)
