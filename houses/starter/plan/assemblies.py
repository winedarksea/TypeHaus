# haus: editable
from library import (
    CAPE_ATTIC_FLOOR,
    CAPE_ROOF_2X12_VENTED,
    FOOTING_CAPILLARY_COAT,
    FOUNDATION_WALL_8_WP_DIMPLE_POLYISO,
    HOUSE_WALL_2X4_CI_VINYL,
    HOUSE_WALL_2X6_OSB_WRAP_VINYL,
    HOUSE_WALL_2X6_ZIP_VINYL,
    INT_2X4_PARTITION,
    INT_2X6_BRG,
    INT_2X6_PLUMBING,
    POST_DFL_NO2,
    SLAB_4_POLY10_STONE4,
    ALL_MATERIALS,
)
from typehaus import ConstructionRule, inch

# The starter uses library assemblies directly (no local overrides yet). The OSB and 2x4
# walls are carried but unused: they are what the "osb-housewrap" and "2x4-ci-vinyl"
# variants (variants.toml) select, and a swap can only reference an assembly held here.
MATERIALS = ALL_MATERIALS
ASSEMBLIES = [HOUSE_WALL_2X6_ZIP_VINYL, HOUSE_WALL_2X6_OSB_WRAP_VINYL, HOUSE_WALL_2X4_CI_VINYL,
              CAPE_ROOF_2X12_VENTED, CAPE_ATTIC_FLOOR, INT_2X4_PARTITION, INT_2X6_BRG,
              INT_2X6_PLUMBING, FOUNDATION_WALL_8_WP_DIMPLE_POLYISO,
              SLAB_4_POLY10_STONE4, FOOTING_CAPILLARY_COAT, POST_DFL_NO2]
EXT_WALL = "HOUSE_WALL_2X6_ZIP_VINYL"

# A PT sill where framed walls and joists land on concrete (IRC R317.1).
CONSTRUCTION_RULES = [
    ConstructionRule(tag="CR-CONC-TO-FRAMED-SILL", applies_to="wall:framed_on_concrete",
                     kind="bearing_plate", dimension=inch(1.5), takeoff_category="pt-sill-plate"),
    # Decision 164: 2" of FROTH-PAK in the main deck's band over the basement, left exposed
    # under ESR-3228 §4.6 (IRC R316.5.11).
    ConstructionRule(tag="CR-RIM-FOAM", applies_to="wall:rim_cavity_foam", kind="blocking",
                     dimension=inch(2), takeoff_category="rim-spray-foam", scope_ref="FS-MAIN",
                     material_ref="ccspf-froth-pak"),
]
