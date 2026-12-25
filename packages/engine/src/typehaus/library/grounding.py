"""Grounding parts a ``GroundingStandard`` and the IBT name (NEC 250, decision #123).

Specification class: each product names the listing a part must carry, not a SKU. A house that
has picked its parts lists its own rows instead of these.
"""

from __future__ import annotations

from typehaus import DeviceKind, ElectricalDeviceType, Product, inch

_SRC = "specification class; any part carrying the stated listing"

GND_ROD = Product(tag="GND-ROD-58X8", brand="TBD",
                  name="5/8 in x 8 ft copper-bonded ground rod, UL 467", source=_SRC)
GND_ACORN = Product(tag="GND-ACORN-58", brand="TBD",
                    name="5/8 in acorn rod clamp, direct burial, UL 467", source=_SRC)
GND_UFER_CLAMP = Product(tag="GND-UFER-CLAMP", brand="TBD",
                         name="Rebar-to-conductor clamp, #4 bar to #4 Cu, listed for concrete "
                              "encasement, UL 467", source=_SRC)
GND_IBT = Product(tag="GND-IBT", brand="TBD",
                  name="Intersystem bonding termination, 3+ terminals, UL 467", source=_SRC)

GROUNDING_PRODUCTS = (GND_ROD, GND_ACORN, GND_UFER_CLAMP, GND_IBT)

GROUNDING_DEVICE_TYPES = (
    ElectricalDeviceType(tag="ED-T-IBT", kind=DeviceKind.JUNCTION_BOX,
                         name="Intersystem bonding termination (NEC 250.94)",
                         product_ref=GND_IBT.tag, ibt=True, bonding_terminals=3,
                         footprint=(inch(4), inch(1.5)), height=inch(2), needs=frozenset(),
                         ports=(), source=_SRC),
)
