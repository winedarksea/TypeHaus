"""The one trim catalog a ``product`` key is looked up in: Metal Sales' parts, LP SmartSide
boards, vinyl siding accessories and the generic shop-brake profiles no single maker's kit
supplies (``generic.py``)."""

from typehaus.library.trim import generic, lp_smartside, metal_sales, vinyl
from typehaus.library.trim.profile import TrimProfile

PROFILES = {**metal_sales.PROFILES, **lp_smartside.PROFILES, **vinyl.PROFILES,
            **generic.PROFILES}
SUPPLIES = {**metal_sales.SUPPLIES, **vinyl.SUPPLIES}
RIB_CLOSURES = metal_sales.RIB_CLOSURES


def soffit_receiver(product: str | None) -> TrimProfile | None:
    """``product``'s profile where it receives a soffit's wall edge and offers a flange under it."""
    profile = PROFILES.get(product or "")
    return profile if profile is not None and profile.soffit_flange_y_in is not None else None
