"""Where a building's soil facts come from, and in what order.

A :class:`JurisdictionProfile` is shared by every house that names it, so any soil class or
bearing value it carries can only be a *presumptive regional* figure — IRC Table R401.4.1's
default, or a metro-wide read of the glacial till, not the actual site.

:class:`Site` states these facts too, beside ``ground_snow_load_psf`` and
``design_wind_speed_mph``, which are exactly the same kind of thing. The site wins; the
profile is the fallback. A house with no soils report states neither and is graded on the
presumption, unchanged — which is what keeps every existing plan and every test fixture
that builds its own profile green.
"""

from __future__ import annotations

from typehaus.engineering.soil import expansive_words, presumptive, retained_words
from typehaus.findings import Finding, unknown
from typehaus.jurisdictions import JurisdictionProfile
from typehaus.model.plan import PlanModel
from typehaus.model.project import Site
from typehaus.model.site import SoilBasis


def _site(plan: PlanModel) -> Site | None:
    return plan.project.site


def site_soil_class(plan: PlanModel, profile: JurisdictionProfile | None) -> str | None:
    """The soil class governing this building: the site's, else the profile's, else None."""
    site = _site(plan)
    return ((site.soil_class if site is not None else None)
            or (profile.soil_class if profile is not None else None))


def retained_soil_class(plan: PlanModel, profile: JurisdictionProfile | None) -> str | None:
    """The soil a foundation wall holds back: the stated backfill, else the site's soil."""
    site = _site(plan)
    return (site.backfill_class if site is not None else None) or site_soil_class(plan, profile)


def retained_soil_words(plan: PlanModel, profile: JurisdictionProfile | None) -> str:
    """:func:`retained_soil_class` as a finding or a sheet prints it: ``GW stated backfill``."""
    site = _site(plan)
    return retained_words(site_soil_class(plan, profile),
                          site.backfill_class if site is not None else None)


def plastic_soil_words(plan: PlanModel, profile: JurisdictionProfile | None) -> str:
    """What a bearing check adds to its reading on a highly plastic soil, or one the soils
    report finds expansive; else ``""``."""
    return expansive_words(site_soil_class(plan, profile),
                           getattr(site_soil_basis(plan, profile), "expansive", None))


def expansive_soil(plan: PlanModel, profile: JurisdictionProfile | None,
                   check_id: str) -> list[Finding]:
    """One UNKNOWN where the soil bears and may still move: MH or CH with no report's word on
    it, or a report that finds it expansive."""
    words = plastic_soil_words(plan, profile)
    if not words:
        return []
    found = getattr(site_soil_basis(plan, profile), "expansive", None)
    return [unknown(check_id, f"the site's soil is {site_soil_class(plan, profile)}{words}",
                    fix="have the foundation designed for the soils report's findings" if found
                    else "state the soils report's word: SoilBasis(provenance=\"geotechnical\", "
                        "source=..., expansive=False) in Site.soil_basis")]


def site_soil_basis(plan: PlanModel, profile: JurisdictionProfile | None) -> SoilBasis | None:
    """Where the governing soil class came from, or ``None`` if nobody has said.

    Only the SITE can carry this: a profile's class is regional by construction, so a house
    falling back on one is graded on a presumption no matter what it says about itself —
    which is why the profile fallback is not read here at all. ``None`` reads as presumed
    downstream (``engineering/soil.soil_is_presumed``).
    """
    site = _site(plan)
    if site is None or site.soil_class is None:
        return None  # the profile's class is governing, and a profile's class is regional
    return site.soil_basis


def site_soil_bearing_psf(
    plan: PlanModel, profile: JurisdictionProfile | None,
) -> float | None:
    """The bearing value every reader grades on — S-001, the footing checks, the calcs.

    The site's stated value, else IRC Table R401.4.1's row for the governing soil class,
    else the profile's number (a site with no class at all). The class row comes first
    because a profile number beside a declared class was two answers: S-001 printed the
    profile's 1,500 psf while the engineering records read GM at 2,000.
    """
    site = _site(plan)
    value = site.soil_bearing_psf if site is not None else None
    if value is not None:
        return value
    row = presumptive(site_soil_class(plan, profile), retained=False)
    if row is not None:
        return row.allowable_bearing_psf
    return profile.soil_bearing_psf if profile is not None else None


def cast_well_assumption(
    plan: PlanModel, profile: JurisdictionProfile | None,
) -> tuple[float | None, str]:
    """``(the owner's assumed psf for a cast window well's footing, why it does not apply)``.

    A stated soil that is worse always wins: the site's own figure, a soils report's weaker
    class, CL, MH or CH, or a lower figure from the house's own place file (or from the place
    where no class is known, the only case its figure is read)."""
    site = _site(plan)
    assumed = site.cast_well_soil_bearing_psf if site is not None else None
    if assumed is None:
        return None, ""
    if site.soil_bearing_psf is not None:
        return assumed, f"the site states {site.soil_bearing_psf:,.0f} psf"
    soil = (site_soil_class(plan, profile) or "").upper()
    if soil in ("CL", "MH", "CH"):
        return assumed, f"the soil is {soil}"
    row = presumptive(soil, retained=False)
    basis = site_soil_basis(plan, profile)
    if basis is not None and basis.provenance == "geotechnical" and row is not None \
            and row.allowable_bearing_psf < assumed:
        return assumed, f"the soils report classes the ground {soil}"
    place = profile.soil_bearing_psf if profile is not None else None
    if place is not None and place < assumed and (profile.extends or not soil):
        return assumed, f"{profile.name} states {place:,.0f} psf"
    return assumed, ""


def governing_frost_depth_in(
    plan: PlanModel, profile: JurisdictionProfile | None,
) -> float | None:
    """The deeper of the site's frost depth and the place's; None when neither states one."""
    site = _site(plan)
    stated = (site.frost_depth.inches if site is not None and site.frost_depth is not None
              else None, profile.frost_depth_in if profile is not None else None)
    return max((depth for depth in stated if depth is not None), default=None)


def frost_depth_basis(plan: PlanModel, profile: JurisdictionProfile | None) -> str:
    """Whose depth :func:`governing_frost_depth_in` is, where the site's or the house's file
    states another; ``""`` where there is one figure only."""
    site = _site(plan)
    own = site.frost_depth.inches if site is not None and site.frost_depth is not None else None
    if profile is None or profile.frost_depth_in is None:
        return ""
    place = profile.frost_depth_in
    if own is not None and own > place:
        return f"the site's; {profile.name}'s {place:g}\" is shallower"
    whose = [profile.frost_depth_note] if profile.frost_depth_note else []
    if own is not None and own < place:
        whose.append(f"{'' if whose else profile.name + chr(39) + 's; '}the site's {own:g}\" was "
                     "read and is shallower, so it does not govern")
    return "; ".join(whose)


def soil_bearing_basis(plan: PlanModel, profile: JurisdictionProfile | None) -> str:
    """Where :func:`site_soil_bearing_psf` came from, in a sheet's words."""
    site = _site(plan)
    if site is not None and site.soil_bearing_psf is not None:
        return "this site"
    soil_class = site_soil_class(plan, profile)
    if presumptive(soil_class, retained=False) is not None:
        return f"presumptive for {soil_class}, IRC Table R401.4.1"
    return "presumptive, IRC Table R401.4.1"
