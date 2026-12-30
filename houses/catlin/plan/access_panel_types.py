"""The stock panel over the two 14 x 29 in. plumbing access holes (owner: cheap and flush)."""

from typehaus.model import (
    FurnitureType,
    ModelRepresentation,
    Mount,
    MountKind,
    Product,
    inch,
)

OATEY_34044 = Product(
    tag="PROD-OATEY-34044", brand="Oatey", model="34044",
    name="Access Able snap-in access panel, 14 x 29 in., white",
    url="https://www.webstaurantstore.com/oatey-29-x-14-plastic-access-panel-34044/83534044.html",
    source="Oatey submittal LCS1507, read 2026-12-29: white HIPS; flange 17 x 32-1/4 in.; opening "
           "14 x 29-1/2 in.; door 13-3/4 x 29 in.; flush or surface mounted.",
)

ACCESS_PANEL_OATEY_1429 = FurnitureType(
    tag="FT-ACCESS-OATEY-34044", name='Flush snap-in access panel, 14" x 29"',
    product_ref=OATEY_34044.tag, access_opening=True,
    # The door and its seam: flush mounted, the wallboard covers the flange to the door.
    footprint=(inch(14), inch(1)), height=inch(29.25),
    plan_symbol=None, model_representation=ModelRepresentation(symbol="access-panel-door"),
    mount=Mount(kind=MountKind.WALL),
    source="Flush mounted: frame nailed to the studs, wallboard run to the flange's lip, door "
           "snapped on. Opening 14 x 29-1/2 in.; no screws or hinge on the face.",
)

ACCESS_PANEL_PRODUCTS = (OATEY_34044,)
