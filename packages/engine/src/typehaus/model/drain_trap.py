"""Where a drawn trap's outlet meets the trap arm: the house's set-out, not the product's."""

from __future__ import annotations

from typehaus.model.base import HausModel
from typehaus.quantities import Length


class DrainTrapSetout(HausModel):
    """The heights that fix a trap's outlet over the body it hangs from.

    A pipe is measured from the storey datum and the body from the finished floor, so the
    floor's own build-up stands between them.
    """

    arm_start_above_storey: Length
    floor_buildup: Length
    body_base_above_floor: Length

    @property
    def outlet_above_base_in(self) -> float:
        return (self.arm_start_above_storey.inches - self.floor_buildup.inches
                - self.body_base_above_floor.inches)
