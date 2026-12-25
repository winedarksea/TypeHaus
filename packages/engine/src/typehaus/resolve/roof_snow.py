"""Balanced flat-roof snow off the site's ground snow and the derived thermal boundary.

:func:`roof_load` is the uniform load every rafter, ridge, header and beam read takes. It has
C_e = C_t = I_s = 1.0 and no slope reduction, so an unheated roof is held to the one ground snow
it was graded at before. ASCE 7-16 §7.3's minimum for a low-slope roof is not in this repository's
notes, so it is neither applied nor cited; IRC R301.6's roof live load is the least a roof is
graded at. Hand sums: ``tests/notes/roof_loads_by_ground_snow.md``.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.loads import ROOF_DEAD_PSF, ROOF_LIVE_LOAD_PSF
from typehaus.resolve.envelope_geometry import envelope_geometry
from typehaus.resolve.model import ResolvedModel, ResolvedRoof

#: ASCE 7-16 Table 7.3-2 thermal factor: a roof over heated space, and an unheated or
#: open-air one (a garage, a canopy).
SNOW_CT_HEATED = 1.0
SNOW_CT_UNHEATED = 1.2


def roof_snow_thermal_factor(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """C_t off the derived thermal boundary, never an authored flag.

    A cold vented attic over heated space (Table 7.3-2's 1.1) is not distinguished.
    """
    heated, _ = envelope_geometry(model).is_envelope_roof(roof)
    return SNOW_CT_HEATED if heated else SNOW_CT_UNHEATED


@dataclass(frozen=True)
class RoofLoad:
    """What a roof carries at the site's ground snow, psf of plan."""

    #: The flat-roof snow, or the roof live load where that is more.
    variable_psf: float
    words: str  # "S 35 psf"

    @property
    def symbol(self) -> str:
        """"S" or "L_r", as a load combination names it."""
        return self.words.split()[0]

    @property
    def total_psf(self) -> float:
        return self.variable_psf + ROOF_DEAD_PSF


NO_GROUND_SNOW = "the site states no ground snow load (Site.ground_snow_load_psf)"


def ground_snow_psf(plan) -> float | None:
    site = getattr(getattr(plan, "project", None), "site", None)
    ground = getattr(site, "ground_snow_load_psf", None)
    return None if ground is None else float(ground)


#: The one ground snow an unheated roof is graded at while C_t is held at 1.0 here.
UNHEATED_GRADED_AT_PSF = 50.0


def roof_load(plan, model: ResolvedModel, roof: ResolvedRoof | None = None) -> RoofLoad | str:
    """What ``roof`` carries at the site's ground snow, or why that is not known.

    ``None``: the reader cannot tell which roof, and takes the plan's worst.
    """
    ground = ground_snow_psf(plan)
    if ground is None:
        return NO_GROUND_SNOW
    if abs(ground - UNHEATED_GRADED_AT_PSF) > 1e-6:
        for each in (model.roofs if roof is None else (roof,)):
            c_t = roof_snow_thermal_factor(model, each)
            if c_t > SNOW_CT_HEATED:
                return (f"{each.tag} is over unheated space, so it holds more snow (thermal "
                        f"factor {c_t:g}) than this read counts; such a roof is graded only at "
                        f"{UNHEATED_GRADED_AT_PSF:g} psf ground snow, and the site's is "
                        f"{ground:g} psf")
    return roof_load_at(ground, SNOW_CT_HEATED)


def roof_load_at(ground_psf: float, c_t: float) -> RoofLoad:
    """The flat-roof snow at a stated thermal factor, or the roof live load where that is more."""
    snow = flat_roof_snow_psf(ground_psf, c_t)
    if snow >= ROOF_LIVE_LOAD_PSF:
        return RoofLoad(snow, f"S {snow:g} psf")
    return RoofLoad(ROOF_LIVE_LOAD_PSF,
                    f"L_r {ROOF_LIVE_LOAD_PSF:g} psf (IRC R301.6; the snow is {snow:g} psf)")


def flat_roof_snow_psf(ground_psf: float, c_t: float) -> float:
    """p_f = 0.7 C_e C_t I_s p_g (ASCE 7 eq. 7.3-1) at C_e = I_s = 1.0."""
    return 0.7 * c_t * ground_psf
