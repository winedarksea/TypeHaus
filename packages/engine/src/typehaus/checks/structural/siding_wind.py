"""IRC 2018 Table R703.11.2: the design wind pressure vinyl siding over foam must resist.

ASD psf, suction. Values assume mean roof height <= 30 ft, 10 sf at zone 5. Case 1 has
interior gypsum wallboard; Case 2 does not. Linear interpolation in speed; > 130 mph is
not allowed. Source: https://up.codes/viewer/minnesota/irc-2018/chapter/7/wall-covering
"""

from __future__ import annotations

from itertools import pairwise

MAX_MEAN_ROOF_HEIGHT_FT = 30.0
_SPEEDS = (110.0, 115.0, 120.0, 130.0)
_TABLE = {  # (case, exposure) -> psf at each speed
    (1, "B"): (44.0, 49.2, 51.8, 62.2), (1, "C"): (61.6, 68.9, 72.5, 87.0),
    (1, "D"): (73.1, 81.7, 86.0, 103.2), (2, "B"): (62.9, 70.3, 74.0, 88.8),
    (2, "C"): (88.1, 98.4, 103.6, 124.3), (2, "D"): (104.4, 116.7, 122.8, 147.4),
}


def required_psf(speed_mph: float, exposure: str, gypsum: bool) -> float | None:
    """Required resistance, or None where the table says "not allowed" / is off its range."""
    row = _TABLE.get((1 if gypsum else 2, exposure))
    if row is None or speed_mph > _SPEEDS[-1]:
        return None
    if speed_mph <= _SPEEDS[0]:
        return row[0]  # the table starts at 110; a lower speed takes its row (conservative)
    for (v0, p0), (v1, p1) in pairwise(zip(_SPEEDS, row, strict=True)):
        if speed_mph <= v1:
            return p0 + (p1 - p0) * (speed_mph - v0) / (v1 - v0)
    return None
