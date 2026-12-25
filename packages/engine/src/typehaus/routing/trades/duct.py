"""Duct. What differs from pipe comes from the section rather than the trade.

**The radius is half the LARGER plan dimension.** A rectangular duct turning a corner
sweeps its own diagonal, and no throat radius is read to say otherwise (``duct_fittings``
prices that elbow as fabricated, take-off unknown), so the inflation is the conservative
one. A round duct is the degenerate case and comes out right by the same rule. What a turn
costs in straight duct is ``duct_fittings``' and ``duct_search``'s, not this module's.

``houses/catlin/notes/mep_duct_routing_basis.md`` is the oracle, and §3 says the thing this
module must not paper over: the model gives each run **one centreline per bay**, so it
cannot place two lanes side by side, and a proposal into an occupied bay has to say so.
"""

from __future__ import annotations

from typehaus.routing.corridors import Corridor


def radius_m(*, diameter_m: float | None = None, width_m: float = 0.0,
             depth_m: float = 0.0) -> float:
    """Half the larger plan dimension. See the module note on why not the smaller."""
    if diameter_m:
        return diameter_m / 2.0
    return max(width_m, depth_m) / 2.0


def bay_occupancy_note(corridor: Corridor, radius_m_value: float) -> str | None:
    """What this proposal rode, and beside what — or None for an empty channel.

    ``corridors.soffit_corridors`` and ``floor_corridors`` report the width that is LEFT,
    so a route that still fits an occupied channel is legal and is not silent about it.

    **An occupied channel always gets a sentence now** (2026-09-19), not only a tight one.
    Since ``corridor_lanes`` can offer a second lane beside a bay's centreline and
    ``graph._corridor_levels`` can offer an occupied channel its two tiers, "which lane, at
    which tier" stopped being obvious from the run's own coordinates — and a proposal a
    reader has to reverse-engineer a station from is one nobody will paste.
    """
    tight = 2.0 * radius_m_value > corridor.clear_width_m - 1e-9
    if not corridor.occupants and not tight:
        return None
    lane = (f"{corridor.tag} — station {corridor.station / 0.0254:.2f}\", "
            f"{corridor.clear_width_m / 0.0254:.1f}\" of clear section, this run wants "
            f"{2 * radius_m_value / 0.0254:.1f}\"")
    if corridor.occupants:
        lane += (f"; already held at the tightest tier "
                 f"({corridor.occupied_z / 0.0254:.2f}\") by "
                 f"{', '.join(corridor.occupants)}"
                 if corridor.occupied_z is not None
                 else f"; already held by {', '.join(corridor.occupants)}")
    if tight:
        lane += (". The model gives each run one centreline per channel, so it cannot "
                 "place two lanes side by side and neither can this proposal")
    return lane
