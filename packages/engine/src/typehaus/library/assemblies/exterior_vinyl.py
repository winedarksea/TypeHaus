"""The plain spec-home wall under vinyl lap siding (decisions #162, #163), and its variants.

Inside -> out: paint, 1/2" gypsum, the batt's kraft facing (its own layer, so the drawings
name the Class II retarder Minn. R. 1309.0702 asks for), a batt-filled stud bay, taped
sheathing as the WRB and air barrier, then vinyl nailed straight to it. The siding's
profile stands 3/4" off the sheathing on its hems; the hollow behind the face is the AIRGAP,
which is what back-vents it (CertainTeed CTS205), and where the Glaser walk stops.
"""

from __future__ import annotations

from typehaus.library.assemblies._layers import GWB_LINING_HALF
from typehaus.model import (
    Assembly,
    CavityFill,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    inch,
)

#: Kraft facing to the stud face. Ahead of the stud, so it is the warm-side retarder.
KRAFT_FACING = Layer(name="kraft", material_ref="kraft-facing", thickness=inch(0.01),
                     function=LayerFunction.MEMBRANE, control={ControlLayer.VAPOR})


def _siding(material_ref: str = "vinyl-lap-siding") -> tuple[Layer, Layer]:
    """The 3/4" projection: the back-vent hollow, then the 0.046" panel."""
    return (
        Layer(name="siding-airspace", material_ref="air-barrier", thickness=inch(0.704),
              function=LayerFunction.AIRGAP),
        Layer(name="cladding", material_ref=material_ref, thickness=inch(0.046),
              function=LayerFunction.CLADDING),
    )


def _stud(member: str, depth_in: float, batt: str) -> Layer:
    return Layer(name="stud", material_ref="spf", thickness=inch(depth_in),
                 function=LayerFunction.STRUCTURE, framing=FramingSpec(member=member),
                 control={ControlLayer.THERMAL}, cavity=CavityFill(material_ref=batt))


_SOURCE = ("Starter Cape decision 13: OC R-20 kraft batt, Huber ZIP System 7/16\" taped "
           "(ESR-1474), CertainTeed Monogram over it (ESR-1066)")

HOUSE_WALL_2X6_ZIP_VINYL = Assembly(
    tag="HOUSE_WALL_2X6_ZIP_VINYL",
    label="2x6 @16\", R-20 kraft batt, 7/16\" ZIP, vinyl lap siding",
    layers=(
        KRAFT_FACING,
        _stud("2x6", 5.5, "fiberglass-r20-kraft"),
        Layer(name="zip", material_ref="zip-sheathing", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, control={ControlLayer.AIR, ControlLayer.WATER},
              sheet_length=inch(108)),  # 4x9: one sheet plate to plate (R602.10.3(2) item 8)
        *_siding(),
    ),
    default_lining=GWB_LINING_HALF,
    source=_SOURCE,
)

# Decision 17's baseline: OSB with housewrap over it, taped, in place of ZIP.
HOUSE_WALL_2X6_OSB_WRAP_VINYL = Assembly(
    tag="HOUSE_WALL_2X6_OSB_WRAP_VINYL",
    label="2x6 @16\", R-20 kraft batt, 7/16\" OSB + housewrap, vinyl lap siding",
    layers=(
        KRAFT_FACING,
        _stud("2x6", 5.5, "fiberglass-r20-kraft"),
        Layer(name="osb", material_ref="osb", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, sheet_length=inch(108)),
        Layer(name="wrb", material_ref="air-barrier", thickness=inch(0.02),
              function=LayerFunction.MEMBRANE, control={ControlLayer.AIR, ControlLayer.WATER}),
        *_siding(),
    ),
    default_lining=GWB_LINING_HALF,
    source="Starter Cape decision 17: 7/16\" OSB and DuPont Tyvek HomeWrap, taped",
)

# Decision 17's 13+5: a 2x4 bay and 1" foam over the taped ZIP; the siding takes 3" nails.
HOUSE_WALL_2X4_CI_VINYL = Assembly(
    tag="HOUSE_WALL_2X4_CI_VINYL",
    label="2x4 @16\", R-13 kraft batt, 7/16\" ZIP, 1\" polyiso, vinyl lap siding",
    layers=(
        KRAFT_FACING,
        _stud("2x4", 3.5, "fiberglass-r13-kraft"),
        Layer(name="zip", material_ref="zip-sheathing", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, control={ControlLayer.AIR, ControlLayer.WATER},
              sheet_length=inch(108)),  # 4x9: one sheet plate to plate (R602.10.3(2) item 8)
        Layer(name="ci", material_ref="polyiso", thickness=inch(1.0),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
        *_siding("vinyl-lap-siding-over-foam"),
    ),
    default_lining=GWB_LINING_HALF,
    source="Starter Cape decision 17: MN R-13+5 (2012 IECC Table R402.1.1, CZ6)",
)

VINYL_WALLS = (HOUSE_WALL_2X6_ZIP_VINYL, HOUSE_WALL_2X6_OSB_WRAP_VINYL, HOUSE_WALL_2X4_CI_VINYL)
