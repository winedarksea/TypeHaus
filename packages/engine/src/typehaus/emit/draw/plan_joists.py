"""A toilet's flange against the floor framing under it: the clear distance each way."""

from __future__ import annotations

import math

from typehaus.emit.draw.plan_setout import Drain
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.stone_pieces import inches_text

_CARRIES = frozenset({"joist", "sister_joist", "trimmer"})
_REACH_IN = 24.0        #: past one joist space there is nothing to clear


def joist_words(model: ResolvedModel, drain: Drain | None) -> str:
    """``joists 8" N, 7 1/2" S``: center of the flange to the nearest joist face each way;
    empty over a slab, for a wall outlet, and for anything but a toilet."""
    if drain is None or drain.at is None or not (drain.water_closet and drain.in_floor):
        return ""
    sides: dict[str, float] = {}
    for floor in model.floors:
        if floor.storey != drain.item.storey:  # type: ignore[attr-defined]
            continue
        for member in floor.members:
            length = math.dist(member.p0, member.p1)
            if member.category not in _CARRIES or length < 1e-6:
                continue
            tx, ty = ((member.p1[i] - member.p0[i]) / length for i in (0, 1))
            dx, dy = (drain.at[i] - member.p0[i] for i in (0, 1))
            if not 0.0 <= dx * tx + dy * ty <= length:
                continue
            off = (tx * dy - ty * dx) / M_PER_IN       # + when the flange is left of it
            clear = abs(off) - cross_section(member.profile).width_m / M_PER_IN / 2.0
            nx, ny = (ty, -tx) if off > 0 else (-ty, tx)        # flange to joist
            way = ("E" if nx > 0 else "W") if abs(nx) > abs(ny) else ("N" if ny > 0 else "S")
            if clear <= 0.0:
                return "joist under the flange"
            if clear < min(sides.get(way, _REACH_IN), _REACH_IN):
                sides[way] = clear
    said = [f"{inches_text(math.floor(sides[way] * 8.0 + 1e-6) / 8.0)} {way}".replace(" ", "\u00a0")
            for way in "NESW" if way in sides]
    return f"joists {', '.join(said)}" if said else ""


JOIST_NOTE = ("Joists: from the center of the toilet flange to the nearest joist face on that "
              "side (N, E, S or W).")
