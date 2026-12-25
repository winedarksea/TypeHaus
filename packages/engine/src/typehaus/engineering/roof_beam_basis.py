"""What ``roof_beam``'s sawn and glulam halves share: the basis, its version and the design load."""

from __future__ import annotations

from typehaus.engineering.context import EngineeringContext

#: Bumped whenever the arithmetic below changes — it rides in the fingerprint.
#: 2: a GLULAM section is graded (``roof_beam_glulam``), 2026-09-30.
#: 3: a glulam grades its trusses' bottom-chord bearing (``truss_on_beam``), 2026-10-31.
#: 4: per-truss reactions at their own drift, C_b per NDS 3.10.4 (review C-4), 2026-11-23.
#: 5: the placed reactions take the post's own station, not the inset overhang, 2026-12-24.
BASIS_VERSION = "5"
BASIS = ("AWC NDS 2018 Ch. 3 and 4 (sawn) and Ch. 5 (glulam); design snow authored per "
         "ASCE 7 §7.7")


def _design_load_psf(ctx: EngineeringContext) -> tuple[float | None, float]:
    """``(snow psf, dead psf)`` the house states for a roof-carrying beam.

    Snow is ``None`` where the house has not authored one — which is an INCOMPLETE naming
    the missing input, never a default. A defaulted design load is the failure this whole
    module is arranged to avoid: it would publish a ratio against a number nobody chose.
    """
    structural = getattr(getattr(ctx, "preferences", None), "structural", None)
    snow = getattr(structural, "roof_beam_snow_psf", None)
    dead = getattr(structural, "roof_beam_dead_psf", None)
    return (float(snow) if snow else None), float(dead) if dead else 10.0
