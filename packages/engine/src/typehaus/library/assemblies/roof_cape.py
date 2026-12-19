"""The vented Cape roof (decisions 18-19) and the flat attic floor under its peak.

Rafter bays are batt-filled to the 1-1/2" baffle channel; the channel left over (rafter
depth less the fills) is what ``resolve/roof_vent_paths.py`` reads as the R806.3 vent space.
The 2x12 is 11-1/4", so the 10-1/4" R-38C sits at 9-3/4" and is credited at that depth; the
polyiso is 2-1/2" (not decision 19's 2") so the stack still makes R-49 nominal.
"""

from __future__ import annotations

from typehaus.library.assemblies._layers import PAINT_FINISH
from typehaus.model import (
    Assembly,
    CavityFill,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    inch,
)

#: Room side first: paint, 1/2" gypsum on 1x3 strapping over taped foil-faced polyiso,
#: the ceiling's air barrier and Class I retarder. Shared by the slope and the flat.
CAPE_CEILING_LINING = (
    PAINT_FINISH,
    Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.5),
          function=LayerFunction.FINISH),
    Layer(name="strapping", material_ref="air-barrier", thickness=inch(0.75),
          function=LayerFunction.AIRGAP),
    Layer(name="polyiso", material_ref="polyiso-foil", thickness=inch(2.5),
          function=LayerFunction.INSULATION,
          control={ControlLayer.THERMAL, ControlLayer.AIR, ControlLayer.VAPOR}),
)

CAPE_ROOF_2X12_VENTED = Assembly(
    tag="CAPE_ROOF_2X12_VENTED",
    label="2x12 @16\" vented: R-38C + baffle, 5/8\" OSB, synthetic underlayment, shingles",
    layers=(
        Layer(name="rafter", material_ref="spf", thickness=inch(11.25),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x12", spacing=inch(16)),
              control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="fiberglass-r38c-kraft", thickness=inch(9.75),
                                framing_factor=0.1)),
        Layer(name="deck", material_ref="osb", thickness=inch(0.625),
              function=LayerFunction.SHEATHING),
        Layer(name="underlayment", material_ref="roof-underlayment-synthetic",
              thickness=inch(0.02), function=LayerFunction.MEMBRANE,
              control={ControlLayer.WATER}),
        Layer(name="roofing", material_ref="asphalt-shingle", thickness=inch(0.25),
              function=LayerFunction.CLADDING),
    ),
    default_lining=CAPE_CEILING_LINING,
    source="Starter Cape decisions 18-19; OC R-38C (10021569-H), OC Raft-R-Mate 1-1/2\" "
           "channel (PDS 102899-I), OC TruDefinition Duration (10014283-L)",
)

#: The flat ceiling at 8' under the vented peak: 2x6 ceiling joists, loose fill over them.
CAPE_ATTIC_FLOOR = Assembly(
    tag="CAPE_ATTIC_FLOOR",
    label="2x6 ceiling joists @16\", blown fiberglass 15\" over polyiso",
    layers=(
        Layer(name="ceiling-joist", material_ref="spf", thickness=inch(5.5),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x6", spacing=inch(16)),
              control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="blown-fiberglass", framing_factor=0.1)),
        Layer(name="attic-fill", material_ref="blown-fiberglass", thickness=inch(9.5),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
    ),
    default_lining=CAPE_CEILING_LINING,
)
