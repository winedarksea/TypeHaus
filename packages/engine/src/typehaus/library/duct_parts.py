"""Opt-in stock duct parts: name them in ``Library.products`` / ``duct_product_types``.

A house with a bought SKU authors its own row under the same tag instead. In no ``ALL_*`` list.
"""

from __future__ import annotations

from typehaus.model import DuctProductType, Product
from typehaus.quantities import inch

_STOCK = "Stock galvanized duct fitting, any maker; no submittal read (house standard)"


def _elbow(d: int) -> Product:
    return Product(tag=f"PROD-DUCT-ELBOW-{d}", brand="Any", model=f"{d} in. adjustable elbow",
                   name=f"{d} in. adjustable 90 degree galvanized elbow", source=_STOCK)


DUCT_ELBOW_3 = _elbow(3)
DUCT_ELBOW_4 = _elbow(4)
DUCT_ELBOW_5 = _elbow(5)
DUCT_ELBOW_6 = _elbow(6)
DUCT_ELBOW_7 = _elbow(7)

DUCT_MASTIC = Product(
    tag="PROD-DUCT-MASTIC", brand="Any", model="UL 181B-M duct mastic, 1 gal",
    name="UL 181A-M/B-M water-based duct sealant, 1 gal", source=_STOCK)

DUCT_STRAP = Product(
    tag="PROD-DUCT-STRAP", brand="Any", model="1 in. x 22 ga hanger strap",
    name="1 in. galvanized duct strapping, 22 ga", source=_STOCK)

LINESET_KIT = Product(
    tag="PROD-LINESET-KIT", brand="(retail)", model="Pre-insulated line set",
    name="Pre-insulated ACR line set", source="Retail line set, any maker; size off the run")

#: 3 in. round, for a stack in a 2x4 partition; eps and bend length as the 4 in. galvanized row.
DUCT_T_GALV_3 = DuctProductType(
    tag="DUCT-T-GALV-3", name="3in galvanized snap-lock round duct", material="galvanized",
    nominal_diameter=inch(3), bore_diameter=inch(3), roughness_m=0.0000914, max_cfm=30.0,
    bend_equivalent_length=inch(24),
    source="Stock 3 in. galvanized round pipe and adjustable elbows, any maker")
