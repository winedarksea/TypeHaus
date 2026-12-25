"""Glulam reference design values by material, one table for ``glulam_beam`` and ``roof_beam``.

NDS Supplement Table 5A, bending about x-x with the tension zone in tension, DRY, before any
adjustment. A layup not here has no values, and a record on it is INCOMPLETE, never graded
as another species.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GlulamValues:
    """One layup's design values, psi, and its §5.3.6 volume exponent ``x``."""

    combination: str
    fb: float
    #: Shear parallel to grain.
    fv: float
    #: Compression perpendicular to grain (bearing).
    fc_perp: float
    e: float
    volume_x: float
    #: Tension parallel to grain; ``None`` where no reader has needed it.
    ft: float | None = None
    #: The layup in words, as the design-criteria page prints it.
    source: str = ""


#: Southern pine, balanced layup (ANSI A190.1 / APA EWS): the combination Anthony Power
#: Preserved and Boise Cascade both stock in a treated beam.
SP_24F_V5M1 = GlulamValues("24F-V5M1/SP", 2_400.0, 300.0, 740.0, 1_800_000.0, 20.0,
                           source="24F-V5M1/SP glulam, southern pine (ANSI A190.1 / APA EWS)")
#: Douglas fir: Rosboro Treated X-Beam's layup.
DF_24F_V4 = GlulamValues("24F-V4 DF", 2_400.0, 265.0, 650.0, 1_800_000.0, 10.0, ft=1_100.0,
                         source="24F-V4 glulam, Douglas fir (NDS Supplement Table 5A)")

BY_MATERIAL = {"glulam-treated": SP_24F_V5M1, "glulam-treated-df": DF_24F_V4}

#: IRC Table R301.7 — the deflection limit for a floor member under live load.
LIVE_DEFLECTION_DENOMINATOR = 360.0

#: AWC NDS 2018 Table 5.3.1 wet-service factors for structural glued laminated timber: these
#: are the whole reason a glulam quoted off a supplier's dry table is 25% optimistic outdoors.
WET_FB = 0.80
WET_FV = 0.875
WET_FC_PERP = 0.53
WET_E = 0.833
WET_FT = 0.80


def volume_factor(width_in: float, depth_in: float, span_ft: float, x: float) -> float:
    """AWC NDS 2018 §5.3.6 ``C_V = (21/L)^(1/x) (12/d)^(1/x) (5.125/b)^(1/x)``, capped at 1.0.

    The size effect that makes a deep glulam weaker per square inch than a shallow one.
    ``C_V`` and the beam stability factor ``C_L`` are NOT cumulative, the LESSER applies, and
    where a joist field or deck holds the compression edge ``C_L`` is 1.0, so ``C_V`` governs.
    """
    exponent = 1.0 / x
    return float(min(1.0, (21.0 / span_ft) ** exponent * (12.0 / depth_in) ** exponent
                     * (5.125 / width_in) ** exponent))
