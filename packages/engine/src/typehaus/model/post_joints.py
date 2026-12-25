"""The parts of a post's head and foot that no product report rates: the house states them.

A stirrup's report stops at the anchor under it, and a shop-made saddle has no report at all.
Their bolts are sized by the engineering kinds (``holdown_anchor``, ``steel_post``) from these
facts; where a joint states none, the record names it.
"""

from __future__ import annotations

from pydantic import model_validator

from typehaus.model.base import HausModel
from typehaus.quantities import Length


class CastInAnchor(HausModel):
    """One headed bolt cast into the concrete under a post base or a panel's hold-down."""

    diameter: Length
    length: Length  # overall, end to end
    projection: Length  # what stands above the pour: plate, washer, nut and spare thread
    threads_per_inch: int  # the tensile stress area is the thread's
    grade: str  # as ordered, e.g. "ASTM F1554 Gr 36"
    tensile_psi: float
    yield_psi: float

    @model_validator(mode="after")
    def _numbers_are_sane(self) -> CastInAnchor:
        if min(self.diameter.meters, self.threads_per_inch, self.tensile_psi, self.yield_psi) <= 0:
            raise ValueError("CastInAnchor dimensions and strengths must be positive")
        if self.length.meters <= self.projection.meters:
            raise ValueError("CastInAnchor.length must reach below its projection")
        return self


class BoltedSaddle(HausModel):
    """A shop-made U-saddle: through-bolts in double shear between two steel side plates."""

    bolts: int
    bolt_diameter: Length
    side_plate: Length  # thickness of each side plate
    bolt_yield_psi: float  # F_yb, NDS 2018 §12.3
    plate_bearing_psi: float  # F_es of the side plate, NDS 2018 §12.3

    @model_validator(mode="after")
    def _numbers_are_sane(self) -> BoltedSaddle:
        if min(self.bolts, self.bolt_diameter.meters, self.side_plate.meters,
               self.bolt_yield_psi, self.plate_bearing_psi) <= 0:
            raise ValueError("BoltedSaddle dimensions and strengths must be positive")
        return self
