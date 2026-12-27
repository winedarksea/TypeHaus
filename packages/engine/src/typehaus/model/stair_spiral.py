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
    #: Clear between the platform guard's pickets; ``None`` spaces them as the stair's.
    platform_baluster_gap: Length | None = None
    #: Where an adjoining guard ends: two bars reach it from the kit's nearest post.
    guard_ties: tuple[Point2D, ...] = ()


class SpiralDetail(HausModel):
    """Shapes the drawing shows and no check reads, each scaled or assumed, never published.

    An unset field leaves its part out, or plain. A figure the maker does publish belongs on
    :class:`SpiralSpec`, where the checks measure it.
    """

    #: The sleeve each tread is welded to, where ``SpiralSpec.hub_diameter`` is unpublished.
    hub_diameter: Length | None = None
    #: Hub height down from the tread's top; the spacer stack fills the rest of the riser.
    hub_height: Length | None = None
    bottom_hub_height: Length | None = None
    spacer_diameter: Length | None = None
    #: The side flanges' depth at the hub, tapering to ``tread_thickness`` at the rim.
    flange_depth: Length | None = None
    #: Plate thickness of the flanges and of the platform, drawn as an open-bottomed pan.
    sheet_thickness: Length | None = None
    #: The plate drawn, where ``SpiralSpec.base_plate_diameter`` is unpublished.
    base_plate_diameter: Length | None = None
    base_plate_thickness: Length | None = None
    base_collar_diameter: Length | None = None
    #: Floor to the collar's top, plate included.
    base_collar_height: Length | None = None
    #: The bracket under the first baluster, which runs to the floor.
    baluster_foot_diameter: Length | None = None
    baluster_foot_thickness: Length | None = None
    #: Rounded top edge of the column's cap, inside ``column_above_platform``.
    column_cap_height: Length | None = None
    #: How far the handrail runs past its first and last balusters.
    handrail_overrun: Length | None = None
    #: The platform guard's square tube, and the clear under its bottom rail.
    guard_post: Length | None = None
    guard_bottom_gap: Length | None = None

    @model_validator(mode="after")
    def _positive(self) -> SpiralDetail:
        for name in type(self).model_fields:
            value = getattr(self, name)
            if value is not None and value.meters <= 0:
                raise ValueError(f"{name} must be positive")
        return self


class SpiralSpec(HausModel):
    """One column, ``tread_count`` identical treads and a quarter platform at the arrival.

    The riser is derived: rise / (``tread_count`` + 1), the platform being the last step.
    ``Stair.turn_direction`` "right" climbs clockwise in plan. The platform is a rectangle
    with one corner on ``center``, reaching into ``platform_quadrant``; the climber meets it
    across the edge its last tread ends at. ``Stair.width`` is the maker's published clear
    path and ``Stair.tread_thickness`` the tread's. Both thicknesses include the cover, whose
    top is the walking surface.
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
    #: ``None``: the column is graded, and the check states the most plate that bears.
    base_plate_diameter: Length | None = None
    column_above_platform: Length = inch(36)
    rail: SpiralRailSpec | None = None
    #: A sheet glued to every tread and the platform, held ``cover_setback`` off the edges.
    cover_material: str | None = None
    cover_thickness: Length | None = None
    cover_setback: Length = inch(0.25)
    detail: SpiralDetail | None = None
    #: The whole kit, borne by the column. ``None`` leaves a beam under it UNKNOWN.
    kit_weight_lb: float | None = None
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
        if self.kit_weight_lb is not None and self.kit_weight_lb <= 0:
            raise ValueError("kit_weight_lb must be positive")
        if self.hub_diameter is not None and not (
                self.column_diameter.meters <= self.hub_diameter.meters < self.diameter.meters):
            raise ValueError("the hub must be at least the column and inside the diameter")
        if min(*(side.meters for side in self.platform_size),
               self.platform_thickness.meters) <= 0:
            raise ValueError("the platform needs positive sides and thickness")
        if (self.cover_material is None) != (self.cover_thickness is None):
            raise ValueError("a cover states both its material and its thickness")
        if self.cover_thickness is not None and not (
                0 < self.cover_thickness.meters < self.platform_thickness.meters
                and self.cover_setback.meters >= 0):
            raise ValueError("the cover must be thinner than the platform it lies on")
        drawn = self.detail.hub_diameter if self.detail is not None else None
        if drawn is not None and not (
                self.column_diameter.meters < drawn.meters < self.diameter.meters):
            raise ValueError("the drawn hub must be over the column and inside the diameter")
        return self


register_constructor("SpiralRailSpec", SpiralRailSpec)
register_constructor("SpiralDetail", SpiralDetail)
register_constructor("SpiralSpec", SpiralSpec)
