# haus: editable
from library import (
    CAPE_ATTIC_FLOOR,
    CAPE_ROOF_2X12_VENTED,
    FOUNDATION_WALL_8_XPS4,
    HOUSE_WALL_2X4_CI_VINYL,
    HOUSE_WALL_2X6_OSB_WRAP_VINYL,
    HOUSE_WALL_2X6_ZIP_VINYL,
    INT_2X4_PARTITION,
    INT_2X6_BRG,
    INT_2X6_PLUMBING,
    ALL_MATERIALS,
)
from typehaus import ConstructionRule, inch

# The starter uses library assemblies directly (no local overrides yet). The OSB and 2x4
# walls are carried but unused: they are what the "osb-housewrap" and "2x4-ci-vinyl"
# variants (variants.toml) select, and a swap can only reference an assembly held here.
MATERIALS = ALL_MATERIALS
ASSEMBLIES = [HOUSE_WALL_2X6_ZIP_VINYL, HOUSE_WALL_2X6_OSB_WRAP_VINYL, HOUSE_WALL_2X4_CI_VINYL,
              CAPE_ROOF_2X12_VENTED, CAPE_ATTIC_FLOOR, INT_2X4_PARTITION, INT_2X6_BRG,
              INT_2X6_PLUMBING, FOUNDATION_WALL_8_XPS4]
EXT_WALL = "HOUSE_WALL_2X6_ZIP_VINYL"

# A PT sill where framed walls and joists land on concrete (IRC R317.1).
CONSTRUCTION_RULES = [
    ConstructionRule(tag="CR-CONC-TO-FRAMED-SILL", applies_to="wall:framed_on_concrete",
                     kind="bearing_plate", dimension=inch(1.5), takeoff_category="pt-sill-plate"),
]
