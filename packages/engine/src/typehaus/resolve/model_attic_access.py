"""The derived record of one ceiling hatch into a truss attic (``resolve/attic_accesses.py``)."""

from __future__ import annotations

from dataclasses import dataclass

Pt = tuple[float, float]


@dataclass(frozen=True)
class ResolvedAtticAccess:
    """An ``AtticAccess`` placed in its ceiling, between its chords (decision #173).

    ``roof_ref``/``ceiling_ref`` are None where the hatch is not under a truss roof or not in
    one flat ceiling of its storey; ``chords`` is the uncut chord pair either side, ``cut``
    any chord the ring crosses. Heights are absolute: the chord bottom is the ceiling's
    structure plane, the chord top the attic floor (R807.1's applicability datum), and
    ``headroom_m`` is R807.1's own reading, roof framing underside over the opening less the
    chord bottom. ``blocks`` are the two chord-deep blocks closing the ring's ends, plan rings.
    """

    uid: str
    tag: str
    storey: str
    ring: tuple[Pt, ...]
    short_m: float
    long_m: float
    roof_ref: str | None = None
    ceiling_ref: str | None = None
    room_ref: str | None = None
    ceiling_z_m: float | None = None  # the board's room face
    chords: tuple[str, ...] = ()
    cut: tuple[str, ...] = ()
    chord_bottom_z_m: float | None = None
    chord_top_z_m: float | None = None
    headroom_m: float | None = None
    block_profile: str | None = None
    blocks: tuple[tuple[Pt, ...], ...] = ()
    block_lengths_m: tuple[float, ...] = ()
