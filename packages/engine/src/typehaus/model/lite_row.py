"""A row of glazed lites set into an otherwise solid door leaf."""

from pydantic import Field, model_validator

from typehaus.model.base import HausModel
from typehaus.quantities import Length


class LiteRow(HausModel):
    """``count`` equal lites, one centred in each equal bay of the door's width.

    ``DoorType.glazed`` makes the whole leaf glass; this keeps the leaf and cuts windows in it.
    """

    count: int = Field(gt=0)
    width: Length  # each lite's frame, outside
    height: Length
    frame_face: Length  # frame face around the visible glass
    center_above_bottom: Length  # lite centreline above the door's bottom

    @model_validator(mode="after")
    def _has_glass(self):
        if not 0 <= 2 * self.frame_face.meters < min(self.width.meters, self.height.meters):
            raise ValueError("a lite's frame must leave some glass")
        return self

    def offsets_m(self, door_width_m: float) -> list[float]:
        """Each lite's centre, measured along the wall from the door's centre."""
        bay = door_width_m / self.count
        return [bay * (index + 0.5) - door_width_m / 2.0 for index in range(self.count)]

    def fits(self, door_width_m: float, door_height_m: float) -> bool:
        half = self.height.meters / 2.0
        return (self.width.meters < door_width_m / self.count
                and half < self.center_above_bottom.meters < door_height_m - half)
