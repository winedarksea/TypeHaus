"""A vented 2x12 rafter roof under standing seam (``HOUSE_ROOF``).

The bays are vented soffit to ridge (IRC R806.1): the batt stops 1-1/2" under the deck, the
channel a stock baffle holds, over R806.3's 1" minimum. It has no foam at the deck, so it is not
an R806.5 unvented roof. The house states both ends of the path or R806.2 reads UNKNOWN:

* eaves: ``Roof.overhang`` with ``eave_trim=EaveTrim(soffit_vented=True, soffit_material=...)``;
* ridge: ``EaveTrim.ridge_vent_nfva_in2_per_ft``, or the house's ``RoofingStandard``.

The channel costs batt, so the Cape roof's polyiso lining under the rafters carries the rest
of the R-value.
"""

from __future__ import annotations

from typehaus.library.assemblies.roof_cape import CAPE_CEILING_LINING
from typehaus.model import (
    Assembly,
    CavityFill,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    inch,
)

HOUSE_ROOF = Assembly(
    tag="HOUSE_ROOF",
    label="2x12 vented: mineral wool + baffle, 5/8\" OSB, membrane, standing seam",
    layers=(
        Layer(name="rafter", material_ref="spf", thickness=inch(11.25),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x12"),
              control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="mineral-wool", thickness=inch(9.75),
                                framing_factor=0.1)),
        Layer(name="deck", material_ref="osb", thickness=inch(0.625),
              function=LayerFunction.SHEATHING),
        Layer(name="membrane", material_ref="air-barrier", thickness=inch(0.02),
              function=LayerFunction.MEMBRANE,
              control={ControlLayer.AIR, ControlLayer.WATER}),
        Layer(name="roofing", material_ref="standing-seam", thickness=inch(0.06),
              function=LayerFunction.CLADDING),
    ),
    default_lining=CAPE_CEILING_LINING,
)
