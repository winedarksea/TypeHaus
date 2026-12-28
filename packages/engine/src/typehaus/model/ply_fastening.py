"""How a built-up member's plies are joined."""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import HausModel
from typehaus.quantities import Length


class PlyFastening(HausModel):
    """How a multi-ply beam's plies are fastened together, read against the maker's schedule
    (Weyerhaeuser TJ-9000 p.28 side-loaded, p.30 top-loaded)."""

    fastener: Literal["10d", "12d-16d", "screw"]
    rows: int
    spacing: Length
    faces: Literal["one", "both"] = "one"
    # Screws the maker adds beside point loads, over the rows (TJ-9000 p.29), all of them.
    at_point_loads: int = 0
    # The catalogued part the row names, e.g. "SDW22500". None: not billed.
    part: str | None = None
