"""The nails and screws a published built-up beam row names."""

from typehaus.hardware.catalog import (
    EXPOSURE_DRY,
    ROLE_PLY_FASTENER,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON

_TJ = "Weyerhaeuser TJ-9000 (July 2026)"


def _screw(tag: str, model: str, name: str, source: str) -> StructuralHardware:
    return StructuralHardware(tag=tag, name=name, role=ROLE_PLY_FASTENER, manufacturer=_SIMPSON,
                              model=model, exposure=EXPOSURE_DRY, finish=None, source=source)


PLY_FASTENERS = (
    StructuralHardware(
        tag="nail-0131-3", name="10d nail, 0.131in x 3in", role=ROLE_PLY_FASTENER,
        manufacturer="generic", model="10d 0.131x3", exposure=EXPOSURE_DRY, finish="bright",
        source=f"{_TJ} p.28: 10d (0.131 x 3) face nails; ASTM F1667.",
    ),
    _screw("simpson-sdw22338", "SDW22338", "Strong-Drive SDW EWP-Ply screw, 3-3/8in",
           f"{_TJ} p.28; strongtie.com/sdw (0.220 x 3-3/8, read 2026-12-27)."),
    _screw("simpson-sdw22500", "SDW22500", "Strong-Drive SDW EWP-Ply screw, 5in",
           f"{_TJ} p.28; strongtie.com/sdw (0.220 x 5, read 2026-12-27)."),
    _screw("simpson-sdw22634", "SDW22634", "Strong-Drive SDW EWP-Ply screw, 6-3/4in",
           f"{_TJ} p.30 (6-3/4in SDW22, one face); maker's part SDW22634-R50 (0.220 x 6-3/4)."),
)
