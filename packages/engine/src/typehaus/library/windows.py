"""Reusable 16-inch framing-module window presets.

These are dimensional/performance presets, not a claim that one manufacturer stocks every
combination.  A house selects the applicable preset and procurement verifies the final unit.
"""

from __future__ import annotations

from typehaus import WindowType, u_us
from typehaus.quantities import ft, inch

_SOURCE = (
    "Reusable 16-inch framing-module window preset; select a listed manufacturer "
    "configuration that meets the declared whole-window performance values."
)
_STANDARD_U_FACTOR = u_us(0.25)
_STANDARD_FRAME_DEPTH = inch(3.25)


def _window(
    tag: str,
    width,
    height,
    operation: str,
    *,
    tempered: bool = False,
    u_factor=_STANDARD_U_FACTOR,
    frame_depth=_STANDARD_FRAME_DEPTH,
    source: str = _SOURCE,
) -> WindowType:
    return WindowType(
        tag=tag,
        width=width,
        height=height,
        operation=operation,
        tempered=tempered,
        u_factor=u_factor,
        frame_depth=frame_depth,
        shgc=0.35,
        vt=0.5,
        source=source,
    )


_EGRESS_TT = (
    "Basement escape unit, inswing. Basis: Window Well Supply TTW-3642 (Aluplast 4000 uPVC), "
    "36 x 42 in. frame, 30 x 36-3/4 in. clear when turned (7.65 sf; R310.2.1 asks 5.7), read "
    "2026-12-23 at windowwellsupply.com. A seller's sheet: CONFIRM the clear opening and the "
    "NFRC label on the unit ordered."
)

WINDOW_TYPES_16_INCH_MODULE = (
    _window("WT-1424", inch(14), ft(2), "awning"),
    _window("WT-1436", inch(14), ft(3), "casement"),
    _window("WT-1448", inch(14), ft(4), "casement"),
    _window("WT-2464", inch(24), ft(5, 4), "casement"),
    _window("WT-2736", inch(27), ft(3), "casement"),
    _window("WT-2748", inch(27), ft(4), "casement"),
    _window("WT-2754", inch(27), ft(4, 6), "casement"),
    _window("WT-2764", inch(27), ft(5, 4), "casement"),
    _window("WT-3036", inch(30), ft(3), "casement"),
    _window("WT-3048", inch(30), ft(4), "casement"),
    _window("WT-3660", ft(3), ft(5), "casement"),
    _window("WT-3660-FIX", ft(3), ft(5), "fixed"),
    _window("WT-1424-FIX", inch(14), ft(2), "fixed"),
    _window("WT-1424-FIX-T", inch(14), ft(2), "fixed", tempered=True),
    _window("WT-2736-FIX", inch(27), ft(3), "fixed"),
    _window("WT-2736-FIX-T", inch(27), ft(3), "fixed", tempered=True),
    _window("WT-2748-FIX-T", inch(27), ft(4), "fixed", tempered=True),
    # A small fixed unit for an attic dormer's gable (decision 168).
    _window("WT-2024-FIX", inch(20), ft(2), "fixed"),
    _window("WT-1424-T", inch(14), ft(2), "awning", tempered=True),
    _window("WT-2736-T", inch(27), ft(3), "casement", tempered=True),
    # One stud line, with its king/jack packs clear of end studs 16" either side: the unit
    # for a wall too short to frame a 24" or wider one on its middle stud.
    _window("WT-2036-T", inch(20), ft(3), "casement", tempered=True),
    _window("WT-2748-T", inch(27), ft(4), "casement", tempered=True),
    _window("WT-2754-T", inch(27), ft(4, 6), "casement", tempered=True),
    _window("WT-3036-T", inch(30), ft(3), "casement", tempered=True),
    _window("WT-3048-T", inch(30), ft(4), "casement", tempered=True),
    # Tilt-turn twins of the casements, same presets: no label claimed until one is in hand.
    _window("WT-2736-TT", inch(27), ft(3), "tilt_turn"),
    _window("WT-2748-TT", inch(27), ft(4), "tilt_turn"),
    _window("WT-2748-TT-T", inch(27), ft(4), "tilt_turn", tempered=True),
    _window("WT-3048-TT", inch(30), ft(4), "tilt_turn"),
    _window("WT-3048-TT-T", inch(30), ft(4), "tilt_turn", tempered=True),
    _window("WT-3642-TT", ft(3), ft(3, 6), "tilt_turn", source=_EGRESS_TT),
    # R308.4.7: over a patio whose stair foot is within 5' of the glass.
    _window("WT-3642-TT-T", ft(3), ft(3, 6), "tilt_turn", tempered=True, source=_EGRESS_TT),
    _window("WT-2736-HP", inch(27), ft(3), "fixed", u_factor=u_us(0.14), frame_depth=inch(4)),
    _window("WT-2754-HP", inch(27), ft(4, 6), "fixed", u_factor=u_us(0.14), frame_depth=inch(4)),
    _window("WT-3048-HP", inch(30), ft(4), "fixed", u_factor=u_us(0.14), frame_depth=inch(4)),
)
