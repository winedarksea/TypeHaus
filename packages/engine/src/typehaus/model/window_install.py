"""``WindowCasing``, and a flanged window's install fasteners (decision #147).

``WindowInstallFastening`` is placed as ``WindowType.install_fastening``;
``takeoff/window_fasteners.py`` counts the fin fasteners round each placed unit's perimeter, the
corner fasteners and any jamb straps. A flanged type without one is listed as unmodelled
procurement, never graded.
"""

from __future__ import annotations

from pydantic import Field, field_validator

from typehaus.model.base import HausModel, positive
from typehaus.model.registry import register_constructor
from typehaus.quantities import Length, mm


class WindowCasing(HausModel):
    """The flat casing round a window on a clad wall, on the cladding plane.

    ``width`` is what a sided wall returns into, not a craftsman casing: with the frame's own
    face beside it, 2 1/2" reads far too heavy. ``applied=False`` is a wall whose siding or
    stucco runs to the unit.
    """

    applied: bool = True
    width: Length = mm(32)
    depth: Length = mm(19)  # proud of the cladding

    _positive = field_validator("width", "depth")(positive)


class WindowInstallFastening(HausModel):
    """Fin fastener and pitch, its first fastener off each corner, and optional straps."""

    part: str
    fin_pitch_in: float = Field(gt=0)
    corner_offset_in: float = Field(ge=0)
    jamb_straps_per_side: int = Field(default=0, ge=0)
    strap_part: str | None = None
    code_row: str = ""
    source: str = ""


register_constructor("WindowCasing", WindowCasing)
