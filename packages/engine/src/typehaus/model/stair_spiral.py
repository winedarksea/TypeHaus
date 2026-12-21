"""A spiral stair kit: the authored geometry ``Stair.layout="spiral"`` resolves from."""

from __future__ import annotations

from typing import Literal

from pydantic import model_validator

from typehaus.model.base import HausModel
from typehaus.model.registry import register_constructor
from typehaus.quantities import Angle, Length, Point2D, inch

#: A platform side by plan compass name (project north).
PlatformSide = Literal["north", "south", "east", "west"]


class SpiralRailSpec(HausModel):
    """The kit's outer rail: a helical handrail on balusters, and the platform's guard."""

    #: Top of the handrail plumb above the nosing line; the platform guard's top above it.
    height: Length = inch(36)
    platform_height: Length = inch(36)
    diameter: Length = inch(1.5)
    #: Clear between balusters; ``None`` is unread and grades UNKNOWN.
    baluster_gap: Length | None = None
    baluster_diameter: Length = inch(0.75)
    #: How the handrail's ends finish (R311.7.8.2); ``None`` is unread and grades UNKNOWN.
    ends: Literal["newel", "return", "safety_terminal"] | None = None
    #: Platform edges the kit's rail closes. The step-off edge stays off this list.
    platform_sides: tuple[PlatformSide, ...] = ()


class SpiralSpec(HausModel):
    """One column, ``tread_count`` identical treads and a quarter platform at the arrival.

    The riser is derived: rise / (``tread_count`` + 1), the platform being the last step.
    ``Stair.turn_direction`` "right" climbs clockwise in plan. The platform is a rectangle
    with one corner on ``center``, reaching into ``platform_quadrant``; the climber meets it
    across the edge its last tread ends at. ``Stair.width`` is the maker's published clear
    path and ``Stair.tread_thickness`` the tread's.
    """

    center: Point2D
    diameter: Length
    tread_count: int
    tread_angle: Angle
    column_diameter: Length
    #: The tread's hub sleeve; ``None`` (unpublished) reads the column instead.
    hub_diameter: Length | None = None
    platform_quadrant: Literal["ne", "nw", "sw", "se"]
    platform_size: tuple[Length, Length]  # plan x, plan y
    platform_thickness: Length
    #: ``None`` (unpublished): the column's own footprint stands in for the plate.
    base_plate_diameter: Length | None = None
    column_above_platform: Length = inch(36)
    rail: SpiralRailSpec | None = None
    product_ref: str | None = None

    @model_validator(mode="after")
    def _buildable(self) -> SpiralSpec:
        radius = self.diameter.meters / 2
        if self.tread_count < 3:
            raise ValueError("a spiral needs at least three treads")
        if not 0 < self.tread_angle.degrees < 90:
            raise ValueError("tread_angle must be between 0 and 90 degrees")
        if not 0 < self.column_diameter.meters / 2 < radius:
            raise ValueError("the column must fit inside the spiral's diameter")
        if self.hub_diameter is not None and not (
                self.column_diameter.meters <= self.hub_diameter.meters < self.diameter.meters):
            raise ValueError("the hub must be at least the column and inside the diameter")
        if min(*(side.meters for side in self.platform_size),
               self.platform_thickness.meters) <= 0:
            raise ValueError("the platform needs positive sides and thickness")
        return self


register_constructor("SpiralRailSpec", SpiralRailSpec)
register_constructor("SpiralSpec", SpiralSpec)
