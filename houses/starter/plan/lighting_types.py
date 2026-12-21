"""Starter luminaire types: library classes, no product (a house picks its own).

NOT ``# haus: editable``: type data, not geometry. The placed lights are in
``plan/electrical.py`` and ``plan/electrical_upper.py``.

- 6" wafer in the finished rooms, on a grid where a room has a lux target (kitchen,
  study); the wet-listed 4" can in the baths (NEC 410.10(D)).
- 36" linear bar pendant over the dining table.
- 4' shop lights in the unfinished basement, between the hung ducts; a keyless lampholder
  at its stair and at the attic hatch.
- Full-cutoff wet sconce at the exterior doors.
- Each bath (decision #180): a Hinkley Karlie over a plain mirror, damp listed with
  replaceable A19 lamps, and a GFCI with its own dusk guide light.
"""

from __future__ import annotations

from library.electrical import ALL_ELECTRICAL_DEVICE_TYPES
from library.lighting import KARLIE_2_CHROME, KARLIE_3_CHROME, luminaire_class

from typehaus import FurnitureType, Mount, MountKind, Product, inch

LUMINAIRE_TYPES = (*(luminaire_class(tag) for tag in (
    "ED-T-LT-CAN6", "ED-T-LT-CAN4-WET", "ED-T-LT-PENDANT-BAR", "ED-T-LT-SHOP4",
    "ED-T-LT-KEYLESS", "ED-T-LT-SCONCE-EXT")), KARLIE_2_CHROME[1], KARLIE_3_CHROME[1])

# Leviton GFNL2-W, catlin's bath pick: the vanity GFCI is also the night light.
GFNL2 = Product(
    tag="PROD-LEVITON-GFNL2-W", brand="Leviton", model="GFNL2-W", sku="GFNL2-W",
    name="SmartlockPro GFCI with dusk-sensing LED guide light, 20 A TR, white",
    url="https://leviton.com/products/gfnl2-w",
    source="Catlin's selection (houses/catlin/plan/device_types.py); body as the library GFCI.")
GFCI_GUIDE = next(t for t in ALL_ELECTRICAL_DEVICE_TYPES
                  if t.tag == "ED-T-RECEPTACLE-GFCI").model_copy(update={
    "tag": "ED-T-RECEPTACLE-GFCI-GUIDE", "name": "GFCI receptacle, dusk guide light",
    "product_ref": GFNL2.tag})
DEVICE_TYPES = (GFCI_GUIDE,)


def _mirror(width: int, height: int, screw: float) -> FurnitureType:
    """``screw``: the cleat's two screws, each this far off centre, 3" under the top."""
    return FurnitureType(
        tag=f"FT-MIRROR-PLAIN-{width}X{height}", name=f"Plain mirror, {width} x {height} in.",
        footprint=(inch(width), inch(1)), height=inch(height), mount=Mount(kind=MountKind.WALL),
        wall_fixing_points=((inch(-screw), inch(height - 3)), (inch(screw), inch(height - 3))),
        plan_symbol="plain-soft-rectangle-mirror-chrome",
        source="Generic: any plain glass mirror on a hanging cleat. The screw spacing is this "
               "house's, set to the studs and backing behind each bath's mirror.")


MIRROR_TYPES = (_mirror(24, 30, 6), _mirror(48, 30, 14))
LIGHTING_PRODUCTS = (KARLIE_2_CHROME[0], KARLIE_3_CHROME[0], GFNL2)
