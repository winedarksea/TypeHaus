# haus: editable
from library import (
    FOUNDATION_WALL_8_XPS4,
    HOUSE_ROOF,
    HOUSE_WALL_2X4_WITH_CI,
    HOUSE_WALL_2X6_WITH_ZIPR,
    INT_2X4_PARTITION,
    INT_2X6_BRG,
    INT_2X6_PLUMBING,
    ALL_MATERIALS,
)
from typehaus import ConstructionRule, inch

# The starter uses library assemblies directly (no local overrides yet).
# HOUSE_WALL_2X4_WITH_CI is carried but unused: it is the alternative the "2x4-ci" variant
# (variants.toml) selects, and a swap can only reference an assembly the plan library holds.
MATERIALS = ALL_MATERIALS
ASSEMBLIES = [HOUSE_WALL_2X6_WITH_ZIPR, HOUSE_WALL_2X4_WITH_CI, HOUSE_ROOF,
              INT_2X4_PARTITION, INT_2X6_BRG, INT_2X6_PLUMBING, FOUNDATION_WALL_8_XPS4]
EXT_WALL = "HOUSE_WALL_2X6_WITH_ZIPR"

# A PT sill where framed walls and joists land on concrete (IRC R317.1).
CONSTRUCTION_RULES = [
    ConstructionRule(tag="CR-CONC-TO-FRAMED-SILL", applies_to="wall:framed_on_concrete",
                     kind="bearing_plate", dimension=inch(1.5), takeoff_category="pt-sill-plate"),
]
