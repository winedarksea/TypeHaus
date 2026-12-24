"""The starter's vented truss roof (decision 167): raised-heel trusses, a flat ceiling, R-60.

Inside -> out: a Class II vapour-retarder primer on 1/2" gypsum (R806.2's 1/300 condition),
the bottom chords buried in blown cellulose, the vented attic, the deck, underlayment and
shingles. The fill is a ``CavityFill``: it adds no thickness to the stack and is a parallel
path with the chords, so ``framing_factor`` is the 2x4 chord at 24" o.c. (1.5/24). The heel
is 15.5": under a 1 1/2" baffle it leaves 13.7" over the plate, past the 11.2" that R-38 takes
uncompressed, which IECC R402.2.1 accepts for R-49; R-60 (17.3" installed) over the field
(notes/p0_reads.md §3).
"""

from __future__ import annotations

from typehaus.model import (
    Assembly,
    CavityFill,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    inch,
)

#: Room side first: the primer is the ceiling's Class II retarder; the taped board its air barrier.
TRUSS_CEILING_LINING = (
    Layer(name="vr-primer", material_ref="vapor-retarder-primer", thickness=inch(0.01),
          function=LayerFunction.FINISH, control={ControlLayer.VAPOR}),
    Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.5),
          function=LayerFunction.FINISH, control={ControlLayer.AIR}),
)

HOUSE_ROOF_TRUSS_VENTED = Assembly(
    tag="HOUSE_ROOF_TRUSS_VENTED",
    label=("raised-heel trusses @24\", R-60 blown cellulose, 7/16\" OSB, synthetic underlayment, "
           "shingles"),
    layers=(
        Layer(name="truss", material_ref="spf", thickness=inch(3.5),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x4", roof_frame="truss", spacing=inch(24),
                                  chord_member="2x4", web_member="2x4",
                                  heel_height=inch(15.5)),
              control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="blown-cellulose", thickness=inch(17.3),
                                framing_factor=0.0625)),
        Layer(name="deck", material_ref="osb", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING),
        Layer(name="underlayment", material_ref="roof-underlayment-synthetic",
              thickness=inch(0.02), function=LayerFunction.MEMBRANE,
              control={ControlLayer.WATER}),
        Layer(name="roofing", material_ref="asphalt-shingle", thickness=inch(0.25),
              function=LayerFunction.CLADDING),
    ),
    default_lining=TRUSS_CEILING_LINING,
    source="Starter decision 167: raised-heel 2x4 trusses @24\" (IRC R802.10), blown "
           "cellulose to R-60 settled (MN 1322 R402.1.2 asks R-49), OC TruDefinition Duration",
)


# The overframed dormer over the cold attic (decision 168): nothing on it is a thermal
# boundary, so no fill, no lining. 2x6 rafters on the cheeks, the main roof's deck and roofing.
DORMER_ROOF_2X6_COLD = Assembly(
    tag="DORMER_ROOF_2X6_COLD",
    label="2x6 rafters @16\", 7/16\" OSB, synthetic underlayment, shingles (cold attic dormer)",
    layers=(
        Layer(name="rafter", material_ref="spf", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x6", spacing=inch(16))),
        Layer(name="deck", material_ref="osb", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING),
        Layer(name="underlayment", material_ref="roof-underlayment-synthetic",
              thickness=inch(0.02), function=LayerFunction.MEMBRANE,
              control={ControlLayer.WATER}),
        Layer(name="roofing", material_ref="asphalt-shingle", thickness=inch(0.25),
              function=LayerFunction.CLADDING),
    ),
    source="Starter decision 168: an attic dormer's roof, IRC R802.4 2x6 rafters",
)
