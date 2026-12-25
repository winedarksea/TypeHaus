"""The one trim catalog a ``product`` key is looked up in: Metal Sales' parts, LP SmartSide
boards, vinyl siding accessories and the generic shop-brake profiles no single maker's kit
supplies (``generic.py``)."""

from typehaus.library.trim import generic, lp_smartside, metal_sales, vinyl
from typehaus.model.cladding_trim import METAL_PANEL_FINISHES, TrimCondition
from typehaus.model.trim_profile import TrimProfile

PROFILES = {**metal_sales.PROFILES, **lp_smartside.PROFILES, **vinyl.PROFILES,
            **generic.PROFILES}
SUPPLIES = {**metal_sales.SUPPLIES, **vinyl.SUPPLIES}
RIB_CLOSURES = metal_sales.RIB_CLOSURES


def trim_profiles(plan) -> dict[str, TrimProfile]:
    """The shared profiles and the ones ``plan``'s house defines (``Library.trim_profiles``)."""
    own = getattr(getattr(plan, "library", None), "trim_profiles", None)
    return {**PROFILES, **own} if own else PROFILES


def soffit_receiver(product: str | None, plan=None) -> TrimProfile | None:
    """``product``'s profile where it receives a soffit's wall edge and offers a flange under it."""
    profile = trim_profiles(plan).get(product or "")
    return profile if profile is not None and profile.soffit_flange_y_in is not None else None


def _drawable(material, key: str, condition: TrimCondition, plan) -> bool:
    if condition is TrimCondition.PANEL_END:
        return key in SUPPLIES
    if condition is TrimCondition.PANEL_TOP:
        return key in RIB_CLOSURES
    top = condition in (TrimCondition.EAVE_TOP, TrimCondition.RAKE_TOP)
    if top and key in RIB_CLOSURES:
        return True
    profile = trim_profiles(plan).get(key)
    if profile is None or (top and profile.receiver_throat_in is None):
        return False
    # With no section of its own: a metal wall's jamb and sill, braked to the reveal, and a
    # head that takes the drip section (a door's, or a window's off a metal wall).
    metal = material.finish in METAL_PANEL_FINISHES
    return bool(profile.section_in) or condition is TrimCondition.DOOR_HEAD or (
        condition in (TrimCondition.OPENING_JAMB, TrimCondition.OPENING_SILL) if metal
        else condition is TrimCondition.OPENING_HEAD)


def kit_part(material, condition: TrimCondition, plan=None) -> str | None:
    """The part ``material``'s kit names for ``condition``; None where it names none, or one
    this catalog cannot draw or bill (``integrity.cladding_trim_coverage`` reports both)."""
    key = material.trim_kit.get(condition) if material is not None else None
    return key if key and _drawable(material, key, condition, plan) else None
