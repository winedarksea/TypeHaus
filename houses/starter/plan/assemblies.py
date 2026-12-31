# haus: editable
from library import (
    HOUSE_ROOF_TRUSS_VENTED,
    DORMER_ROOF_2X6_COLD,
    DORMER_WALL_2X4_ZIP_VINYL,
    FOOTING_CAPILLARY_COAT,
    FOOTING_STRIP,
    FOUNDATION_WALL_8_WP_DIMPLE_POLYISO,
    HOUSE_WALL_2X4_CI_VINYL,
    HOUSE_WALL_2X6_ISS_VINYL,
    HOUSE_WALL_2X6_OSB_WRAP_VINYL,
    HOUSE_WALL_2X6_ZIP_VINYL,
    INT_2X4_BATT_HALF,
    INT_2X4_PARTITION,
    INT_2X4_STAGGERED_X_HALF,
    INT_2X6_BRG,
    GWB_LINING_HALF,
    INT_2X6_PLUMBING,
    POST_DFL_NO2,
    SILL_ON_FOUNDATION,
    SLAB_4_XPS2_POLY10_STONE4,
    ALL_MATERIALS,
)
from typehaus import Assembly, CavityFill, ConstructionRule, Continuity, ControlLayer, FramingSpec, Layer, LayerFunction, Transition, inch


# The plain-ZIP, OSB, 2x4 and ZIP-R6 walls are carried but unused: they are what the "zip-plain",
# "osb-housewrap", "2x4-ci-vinyl" and "zip-r6-kraft" variants (variants.toml) select, and a swap
# can only reference an assembly held here.
MATERIALS = ALL_MATERIALS

# The south wall is HOUSE_WALL_2X6_ISS_VINYL with its stud grid laid out from the layout line
# (`layout_origin="line"`): one phase through W-101W/W-101/W-101E and up the storeys, so the
# centred D-101 sits in a bay and the windows mirrored about it each land on a stud line.
HOUSE_WALL_2X6_ISS_VINYL_S = Assembly(
    tag="HOUSE_WALL_2X6_ISS_VINYL_S",
    role="exterior_wall",
    label="2x6 @16\", R-20 unfaced batt, smart retarder, ZIP-R3, vinyl lap siding, in-line grid",
    layers=(
        Layer(name="smart-vr", material_ref="intello-plus", thickness=inch(0.01),
              function=LayerFunction.MEMBRANE, control={ControlLayer.VAPOR, ControlLayer.AIR}),
        Layer(name="stud", material_ref="spf", thickness=inch(5.5), function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x6", layout_origin="line"), control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="fiberglass-r20")),
        Layer(name="zip-r-foam", material_ref="zip-r3-foam", thickness=inch(0.5),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
        Layer(name="zip", material_ref="zip-sheathing", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, control={ControlLayer.AIR, ControlLayer.WATER},
              sheet_length=inch(108)),
        Layer(name="siding-airspace", material_ref="air-barrier", thickness=inch(0.704),
              function=LayerFunction.AIRGAP),
        Layer(name="cladding", material_ref="vinyl-lap-siding-over-foam", thickness=inch(0.046),
              function=LayerFunction.CLADDING),
    ),
    default_lining=GWB_LINING_HALF,
    source="HOUSE_WALL_2X6_ISS_VINYL (starter decision 167), stud grid from the layout line",
)

# The "zip-r6-kraft" variant's walls: 1" of panel foam, the batt's kraft facing as the retarder.
# Not the default: the monthly Glaser gate reads 102% RH at the foam/OSB plane in January
# (35% indoors). It would pass with the panel's OSB at 2.13 perm; the library takes 2.0.
HOUSE_WALL_2X6_ISS6_VINYL = Assembly(
    tag="HOUSE_WALL_2X6_ISS6_VINYL",
    role="exterior_wall",
    label="2x6 @16\", R-20 kraft batt, ZIP-R6, vinyl lap siding",
    layers=(
        Layer(name="kraft", material_ref="kraft-facing", thickness=inch(0.01),
              function=LayerFunction.MEMBRANE, control={ControlLayer.VAPOR}),
        Layer(name="stud", material_ref="spf", thickness=inch(5.5), function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x6"), control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="fiberglass-r20-kraft")),
        Layer(name="zip-r-foam", material_ref="zip-r6-foam", thickness=inch(1.0),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
        Layer(name="zip", material_ref="zip-sheathing", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, control={ControlLayer.AIR, ControlLayer.WATER},
              sheet_length=inch(108)),
        Layer(name="siding-airspace", material_ref="air-barrier", thickness=inch(0.704),
              function=LayerFunction.AIRGAP),
        Layer(name="cladding", material_ref="vinyl-lap-siding-over-foam", thickness=inch(0.046),
              function=LayerFunction.CLADDING),
    ),
    default_lining=GWB_LINING_HALF,
    source="The same wall with ZIP-R6 and kraft batts: Huber ZIP System R-sheathing R-6 (ESR-3373, HUB 3021), no separate membrane",
)

HOUSE_WALL_2X6_ISS6_VINYL_S = Assembly(
    tag="HOUSE_WALL_2X6_ISS6_VINYL_S",
    role="exterior_wall",
    label="2x6 @16\", R-20 kraft batt, ZIP-R6, vinyl lap siding, in-line grid",
    layers=(
        Layer(name="kraft", material_ref="kraft-facing", thickness=inch(0.01),
              function=LayerFunction.MEMBRANE, control={ControlLayer.VAPOR}),
        Layer(name="stud", material_ref="spf", thickness=inch(5.5), function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x6", layout_origin="line"), control={ControlLayer.THERMAL},
              cavity=CavityFill(material_ref="fiberglass-r20-kraft")),
        Layer(name="zip-r-foam", material_ref="zip-r6-foam", thickness=inch(1.0),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
        Layer(name="zip", material_ref="zip-sheathing", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, control={ControlLayer.AIR, ControlLayer.WATER},
              sheet_length=inch(108)),
        Layer(name="siding-airspace", material_ref="air-barrier", thickness=inch(0.704),
              function=LayerFunction.AIRGAP),
        Layer(name="cladding", material_ref="vinyl-lap-siding-over-foam", thickness=inch(0.046),
              function=LayerFunction.CLADDING),
    ),
    default_lining=GWB_LINING_HALF,
    source="HOUSE_WALL_2X6_ISS6_VINYL, stud grid from the layout line: Huber ZIP System R-sheathing R-6 (ESR-3373, HUB 3021), no separate membrane",
)

# The garage's door wall: DORMER_WALL_2X4_ZIP_VINYL with what Method CS-G asks of it, 1/2" gypsum
# inside (IRC R602.10.4.3; without it the panels must be x1.40 longer) and 9' sheets, so no
# horizontal joint falls inside a panel (R602.10.4.4).
GARAGE_DOOR_WALL_2X4_ZIP_VINYL = Assembly(
    tag="GARAGE_DOOR_WALL_2X4_ZIP_VINYL",
    role="unheated_wall",
    label="2x4 @16\", 1/2\" gypsum inside, 7/16\" ZIP in 9' sheets, vinyl lap siding (garage door wall)",
    layers=(
        Layer(name="stud", material_ref="spf", thickness=inch(3.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x4")),
        Layer(name="zip", material_ref="zip-sheathing", thickness=inch(0.4375),
              function=LayerFunction.SHEATHING, control={ControlLayer.AIR, ControlLayer.WATER},
              sheet_length=inch(108)),
        Layer(name="siding-airspace", material_ref="air-barrier", thickness=inch(0.704),
              function=LayerFunction.AIRGAP),
        Layer(name="cladding", material_ref="vinyl-lap-siding", thickness=inch(0.046),
              function=LayerFunction.CLADDING),
    ),
    default_lining=(Layer(name="gwb-room", material_ref="gwb", thickness=inch(0.5),
                          function=LayerFunction.FINISH),),
    source="DORMER_WALL_2X4_ZIP_VINYL (starter decision 171) with IRC R602.10.4 Method CS-G's gypsum and sheet length",
)

# The generic catalog's unheated-wall rows, for the garage door wall.
TRANSITIONS = [
    Transition(uid="V290J9SB9Z", tag="TR-GARAGE-DOOR-OPENING", title="Garage door opening",
               condition_pattern="opening_perimeter:*GARAGE_DOOR_WALL_*", overlay="window-head-jamb-sill",
               continuity=(Continuity(control="water", from_face="wrb-ext", to_face="wrb-ext"),)),
    Transition(uid="P08WW9T7EG", tag="TR-GARAGE-DOOR-EAVE", title="Garage door wall eave",
               condition_pattern="wall_roof:*GARAGE_DOOR_WALL_*", overlay="overhang-eave",
               continuity=(Continuity(control="water", from_face="wrb-ext", to_face="roof-underlayment"),)),
]

ASSEMBLIES = [HOUSE_WALL_2X6_ISS_VINYL, HOUSE_WALL_2X6_ISS_VINYL_S, HOUSE_WALL_2X6_ZIP_VINYL, HOUSE_WALL_2X6_OSB_WRAP_VINYL, HOUSE_WALL_2X4_CI_VINYL,
              HOUSE_WALL_2X6_ISS6_VINYL, HOUSE_WALL_2X6_ISS6_VINYL_S,
              HOUSE_ROOF_TRUSS_VENTED, DORMER_ROOF_2X6_COLD, DORMER_WALL_2X4_ZIP_VINYL, GARAGE_DOOR_WALL_2X4_ZIP_VINYL, INT_2X4_PARTITION, INT_2X4_BATT_HALF, INT_2X4_STAGGERED_X_HALF, INT_2X6_BRG,
              INT_2X6_PLUMBING, FOUNDATION_WALL_8_WP_DIMPLE_POLYISO,
              SLAB_4_XPS2_POLY10_STONE4, FOOTING_CAPILLARY_COAT, FOOTING_STRIP, POST_DFL_NO2]
EXT_WALL = "HOUSE_WALL_2X6_ISS_VINYL"

# A PT sill where framed walls and joists land on concrete (IRC R317.1).
CONSTRUCTION_RULES = [
    SILL_ON_FOUNDATION,
    # Decision 164: 2" of FROTH-PAK in the main deck's band over the basement, left exposed
    # under ESR-3228 §4.6 (IRC R316.5.11).
    ConstructionRule(tag="CR-RIM-FOAM", applies_to="wall:rim_cavity_foam", kind="blocking",
                     dimension=inch(2), takeoff_category="rim-spray-foam", scope_ref="FS-MAIN",
                     material_ref="ccspf-froth-pak"),
    ConstructionRule(tag="CR-RIM-FOAM-UPPER", applies_to="wall:rim_cavity_foam", kind="blocking",
                     dimension=inch(2), takeoff_category="rim-spray-foam", scope_ref="FS-UPPER",
                     material_ref="ccspf-froth-pak"),
    # An unfaced R-13 batt inboard of the foam at both floors: R-25+3 with the ZIP-R3.
    ConstructionRule(tag="CR-RIM-BATT-MAIN", applies_to="wall:rim_cavity_batt", kind="blocking",
                     dimension=inch(3.5), takeoff_category="rim-batt", scope_ref="FS-MAIN",
                     material_ref="fiberglass-r13"),
    ConstructionRule(tag="CR-RIM-BATT-UPPER", applies_to="wall:rim_cavity_batt", kind="blocking",
                     dimension=inch(3.5), takeoff_category="rim-batt", scope_ref="FS-UPPER",
                     material_ref="fiberglass-r13"),
]
