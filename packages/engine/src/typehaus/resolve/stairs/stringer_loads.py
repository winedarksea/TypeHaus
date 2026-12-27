"""How wide a strip of its flight each stringer carries."""

from __future__ import annotations

from typehaus.resolve.model import FramedMember, ResolvedStair
from typehaus.resolve.stairs.landing_joists import half_width, run_axis


def stringer_strips(stair: ResolvedStair) -> dict[str, list[tuple[FramedMember, float, float]]]:
    """Stringers by flight, each with its strip across the flight as plan coordinates
    (midpoints; at the ends the outer face, or the tread ends past it)."""
    groups: dict[str, list[FramedMember]] = {}
    for member in stair.members:
        if member.category == "stringer":
            groups.setdefault(member.child_key.rsplit("-", 1)[0], []).append(member)
    out = {}
    for key, stringers in groups.items():
        axis = 1 - run_axis(stringers[0])
        ordered = sorted(stringers, key=lambda m: m.p0[axis])
        cross = [m.p0[axis] for m in ordered]
        prefix = key.replace("stringer", "tread", 1) + "-"
        treads = [p[axis] for m in stair.members if m.category == "tread"
                  and m.child_key.startswith(prefix) for p in (m.p0, m.p1)] or cross
        rows = []
        for index, member in enumerate(ordered):
            left = ((cross[index] + cross[index - 1]) / 2.0 if index
                    else min(cross[index] - half_width(member), *treads))
            right = ((cross[index] + cross[index + 1]) / 2.0 if index + 1 < len(cross)
                     else max(cross[index] + half_width(member), *treads))
            rows.append((member, left, right))
        out[key] = rows
    return out


def stringer_tributaries(stair: ResolvedStair) -> dict[str, list[tuple[FramedMember, float]]]:
    """:func:`stringer_strips` as widths."""
    return {key: [(member, right - left) for member, left, right in rows]
            for key, rows in stringer_strips(stair).items()}
