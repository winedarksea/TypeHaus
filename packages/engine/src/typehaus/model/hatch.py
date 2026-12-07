"""A purchased floor hatch: a lid in a framed ``FloorOpening(purpose=HATCH)``.

Rides on ``FurnitureType.hatch`` the way ``LadderSpec`` rides on ``ladder``: the type's
W x D is the frame's outside, the placeable lies in the deck, and ``clear_*`` is the hole a
climber passes. ``code.R310_1_storey_egress`` reads it where a ladder exits through a floor
(``LadderSpec.exit == "hatch"``); R310.4 asks that a device on the route open from inside
without key, tool or special knowledge.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from typehaus.model.base import HausModel
from typehaus.model.registry import register_constructor
from typehaus.quantities import Length


class HatchSpec(HausModel):
    clear_width: Length  # along the type's footprint width
    clear_depth: Length  # along its depth
    #: R310.4: opens from below with no key, tool or special knowledge. ``None`` is unstated.
    inside_release: bool | None = None
    assist: Literal["spring", "gas", "none"] = "none"
    hold_open: bool = False
    rated_load_psf: float = Field(default=0.0, ge=0)

    @model_validator(mode="after")
    def _positive(self) -> HatchSpec:
        if self.clear_width.meters <= 0 or self.clear_depth.meters <= 0:
            raise ValueError("hatch clear opening must be positive")
        return self


register_constructor("HatchSpec", HatchSpec)
