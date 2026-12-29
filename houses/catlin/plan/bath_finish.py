"""One owner parameter, ``finish.bath_theme``, for every themed bath metal: the vanity faucets, and
in RM-S-SUITEBATH the tub trim, head, entry bar, hooks, paper stand and mirror light. Utility
faucets stay stainless. A themed type keeps its tag; only the product under it changes."""

from library.placeables import FAUCET_CHROME

from typehaus.model import Material, ProductPart
from typehaus.source.parameter_overrides import parameter

THEME = parameter("finish.bath_theme", "chrome")


def themed(chrome, nickel):
    """The one of a pair the theme takes; an unknown theme raises."""
    return {"chrome": chrome, "brushed-nickel": nickel}[THEME]


_SUFFIX = themed("", "BN")
THEME_FAUCET_PART = ProductPart(role="faucet", product_ref=f"PROD-MOEN-6702{_SUFFIX}")
# The 6702 ships its metal pop-up, so the drain takes the faucet's finish.
THEME_MATERIAL_REFS = {role: f"faucet-{THEME}" for role in ("faucet", "metal")}
UTILITY_FAUCET_PART = ProductPart(role="faucet", product_ref="PROD-KRAUS-KBF-1401-SFS")
UTILITY_MATERIAL_REFS = {"faucet": "faucet-stainless"}
FAUCET_MATERIALS = (
    FAUCET_CHROME,
    Material(tag="faucet-brushed-nickel", name="Brushed nickel faucet finish", color="#aaa79e", finish="brushed"),
    Material(tag="faucet-stainless", name="Spot-free stainless faucet finish", color="#aeb6b8", finish="brushed"),
)
