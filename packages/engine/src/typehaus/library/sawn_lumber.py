"""Reference values of sawn dimension lumber, read off the published table, never derived."""

from __future__ import annotations

SOURCE = ("AWC NDS 2018 Supplement Table 4A, SPF No. 1/No. 2, with its C_F and C_fu; C_D, NDS "
          "Table 2.3.2 (read 2026-12-25)")
#: SPF No. 1/No. 2, psi. SPF is the softest framing species sold here.
FB_PSI, FV_PSI, FC_PERP_PSI = 875.0, 135.0, 425.0
#: Nominal width: (C_F on Fb edgewise at 2"-3" thick, C_fu at 2"-3" thick). C_fu multiplies the
#: size-adjusted value when the load is on the wide face.
_FACTORS = {4: (1.5, 1.1), 6: (1.3, 1.15), 8: (1.2, 1.15), 10: (1.1, 1.2), 12: (1.0, 1.2)}
#: C_D by the shortest load in the combination: dead, occupancy live, snow.
CD_DEAD, CD_LIVE, CD_SNOW = 0.9, 1.0, 1.15


def fb_psi(nominal_width: int, flat: bool) -> float | None:
    """Fb x C_F (x C_fu when flat), before C_D; None for a width the table is not read at."""
    factors = _FACTORS.get(nominal_width)
    return None if factors is None else FB_PSI * factors[0] * (factors[1] if flat else 1.0)
