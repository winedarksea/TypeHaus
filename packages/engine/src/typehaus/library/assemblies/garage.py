"""An attached, unconditioned two-car garage (decision #171): wall, roof, slab and frost wall.

Nothing here is a thermal boundary: the house wall the garage stands against stays the
envelope, and its garage face takes the R302.6 gypsum. The garage's own walls are the cold
``DORMER_WALL_2X4_ZIP_VINYL`` stack (2x4, ZIP, vinyl; no fill, no lining).
"""

from __future__ import annotations

from typehaus.library.assemblies._layers import CONCRETE_BEARING
from typehaus.model import (
    Assembly,
    ConcreteSpec,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    inch,
)

#: One order for a garage floor and frost wall (road salt off the car) and every other
#: exterior pour: ACI 318-19 Table 19.3.2.1 F3/C2 (5,000 psi, w/cm 0.40, 6% air, Cl- 0.15%).
SALTED_EXTERIOR_MIX = ConcreteSpec(
    fc_psi=5000.0, w_cm_max=0.40, air_content_pct=6.0, air_tolerance_pct=1.5,
    exposure_f="F3", exposure_s="S0", exposure_w="W1", exposure_c="C2",
    chloride_ion_max_pct=0.15)

# R302.6: the garage face of the dwelling wall. The board screws through the house's taped
# sheathing into its studs, slab to roof deck; drawn as a wall so the garage room closes on it.
GARAGE_SEPARATION_GWB_HALF = Assembly(
    tag="GARAGE_SEPARATION_GWB_HALF",
    label="1/2\" gypsum on the dwelling wall's garage face (R302.6), taped, to the roof deck",
    layers=(
        Layer(name="gwb", material_ref="gwb", thickness=inch(0.5),
              function=LayerFunction.FINISH),
    ),
    role="lining",
    source="IRC R302.6 / Table R302.6: not less than 1/2 in. gypsum board applied to the "
           "garage side, carried to the roof deck where the garage has no ceiling",
)

GARAGE_ROOF_TRUSS = Assembly(
    tag="GARAGE_ROOF_TRUSS",
    label="standard-heel trusses @24\", 7/16\" OSB, synthetic underlayment, shingles (open)",
    layers=(
        Layer(name="truss", material_ref="spf", thickness=inch(3.5),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x4", roof_frame="truss", spacing=inch(24),
                                  chord_member="2x4", web_member="2x4")),
        Layer(name="deck", material_ref="osb", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING),
        Layer(name="underlayment", material_ref="roof-underlayment-synthetic",
              thickness=inch(0.02), function=LayerFunction.MEMBRANE,
              control={ControlLayer.WATER}),
        Layer(name="roofing", material_ref="asphalt-shingle", thickness=inch(0.25),
              function=LayerFunction.CLADDING),
    ),
    source="Decision #171: IRC R802.10 standard-heel 2x4 trusses @24\" from the house's "
           "supplier; no ceiling (R302.6 needs none under a roof), the shingles of RF-MAIN",
)

GARAGE_SLAB_4_STONE4 = Assembly(
    tag="GARAGE_SLAB_4_STONE4",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE, concrete=SALTED_EXTERIOR_MIX),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="IRC R506.1 4 in. slab on R506.2.2's 4 in. base; R506.2.3 exempts a garage from "
           "the vapour retarder and nothing over it is heated, so no foam",
)

GARAGE_FROST_WALL_8 = Assembly(
    tag="GARAGE_FROST_WALL_8",
    role="frost_wall",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(8.0),
              function=LayerFunction.STRUCTURE, concrete=SALTED_EXTERIOR_MIX),
    ),
    interfaces=(CONCRETE_BEARING,),
    source="IRC R403.1 / R404.1 plain 8 in. frost wall to 42 in. (Minn. R. 1303.1600), "
           "unbalanced fill under 4 ft (R404.1.1 item 1 needs no design)",
)

GARAGE_ASSEMBLIES = (GARAGE_SEPARATION_GWB_HALF, GARAGE_ROOF_TRUSS, GARAGE_SLAB_4_STONE4,
                     GARAGE_FROST_WALL_8)
