"""Simpson LRUZ sloped hangers for a single 2x sawn rafter on a ridge or ledger (C-C-2026
pp. 126-127, read 2026-12-25).

p. 126: "Used with solid sawn rafters"; "May be sloped down from 0 (0:12 pitch) to 49 (14:12).
For slopes greater than 45, allowable downloads are 0.85 of table loads"; "May be sloped up from
0 to 45".
p. 127's minimum ridge depths list each size against its own nominal rafter at every pitch.
Loads are the SPF/HF column at 0.148 x 3 nails, for a carrier 3" thick or more. Footnote 2's
other case, a single 2x carrier at 0.81 of the load with 0.148 x 1 1/2 face nails, is not carried:
``joints/authored.py`` picks no LRUZ there.
"""

from __future__ import annotations

from typehaus.hardware.catalog import (
    ROLE_SLOPED_JOIST_HANGER,
    AllowableLoads,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON


def _lru(size: str, height: str, face: int, joist: int, uplift: float, floor: float,
         snow: str) -> StructuralHardware:
    model = f"LRU{size}Z"
    return StructuralHardware(
        tag=f"simpson-{model.lower()}-rafter-hanger",
        name=f"{model} field-sloped face-mount rafter hanger, 2x{size[1:]} (ZMAX)",
        role=ROLE_SLOPED_JOIST_HANGER,
        manufacturer=_SIMPSON,
        model=model,
        fits_nominal=(f"2x{size[1:]}",),
        source=f"Simpson Strong-Tie {model}: 18 ga, W 1-9/16\", H {height}\", B 1-15/16\" "
               "(C-C-2026 p. 126); sloped down 0 to 49 degrees or up 0 to 45, no skew",
        allowable=AllowableLoads(
            uplift_lb=uplift,
            download_lb=floor,
            load_duration_factor=1.0,
            species="SPF/HF, a carrier 3\" thick or more; sloped down past 45 degrees, "
                    "download is 0.85 of it",
            fasteners=f"({face}) 0.148\" x 3\" into the header, ({joist}) 0.148\" x 3\" "
                      "double-shear through the rafter into the header",
            citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2026 p. 126, "
                      f"{model}, 0.148 x 3 row, SPF/HF: uplift (160) {uplift:,.0f}, floor (100) "
                      f"{floor:,.0f}, snow (115) {snow} lb. download_lb is the floor column"),
        ),
    )


LRU_RAFTER_HANGERS = (
    _lru("26", "5-1/4", 4, 5, 515.0, 745.0, "850"),
    _lru("28", "6-15/16", 6, 5, 690.0, 905.0, "905"),
    _lru("210", "8-3/16", 6, 7, 875.0, 1115.0, "1,275"),
    _lru("212", "10-11/16", 6, 7, 1120.0, 1115.0, "1,230"),
)
