# haus: editable
from library import (
    HOUSE_ROOF,
    HOUSE_WALL_2X6_WITH_ZIPR,
    INT_2X4_PARTITION,
    ALL_MATERIALS,
    ROOFING_ASPHALT_SHINGLE,
    TRIM_PAINTED_1X4,
)

# Library assemblies used directly: an exterior wall, an interior partition, a roof.
MATERIALS = ALL_MATERIALS
ASSEMBLIES = [HOUSE_WALL_2X6_WITH_ZIPR, HOUSE_ROOF, INT_2X4_PARTITION]
EXT_WALL = "HOUSE_WALL_2X6_WITH_ZIPR"

# How the house is trimmed and shingled, from the library. Swap or drop either: without one its
# checks are UNKNOWN and its parts are not counted.
STANDARDS = [TRIM_PAINTED_1X4, ROOFING_ASPHALT_SHINGLE]
