"""Bought spiral stair kits: the maker's dimensions once, the house's placement as arguments.

A kit is authored as ``Stair(layout="spiral", spiral=mylen_condor_60(center=..., ...))``.
Identity and geometry only, no price. Pick the tread count off ``MYLEN_CONDOR_60_RISE``: the
kit covers a range, and spacers on the column set the riser.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model import Product, SpiralDetail, SpiralRailSpec, SpiralSpec
from typehaus.quantities import Length, Point2D, deg, inch

_MANUAL = "Condor 42/60 installation instructions (mylenstairs.com, read 2026-12-21)"

MYLEN_CONDOR_60 = Product(
    tag="PROD-MYLEN-CONDOR-60", brand="Mylen Stairs", model="Condor 60 in. Steel Black",
    name="60 in. black powder-coated steel spiral stair kit with square platform",
    url="https://mylenstairs.com/stair-kits/condor-60-steel-black/",
    source=f"{_MANUAL}: tread hubs 8.5 in. (bottom 5.75), column about 10 in. past the rise, "
           "3/8 x 3 in. lags at base and platform, platform rail posts 1/4 in. off the column. "
           "Mylen code sheet: 1.5 in. round rail, 34-38 in. high. Rise 93.5-104.5 in. with 10 "
           "treads, 110.5-123.5 in. with 12, 119-133 in. with 13. Base plate 6 in. diameter: "
           "maker's figure given by the owner 2026-12-21. From Mylen's Reroute 60 "
           "guide, taken as the same: 30 deg treads, 31 x 31 in. platform, 26 in. clear path. "
           "Kit weight 528 lb: a reseller's listing for the 60 in. kit, tread count not stated. "
           "CONFIRM at order: platform depth (scaled 3.75-3.9 in. off the manual), column "
           "height over the platform, kit weight.")

STAIR_KIT_PRODUCTS = (MYLEN_CONDOR_60,)

#: Tread count to the floor-to-floor rise its kit covers.
MYLEN_CONDOR_60_RISE: dict[int, tuple[Length, Length]] = {
    10: (inch(93.5), inch(104.5)), 12: (inch(110.5), inch(123.5)), 13: (inch(119), inch(133))}
#: ``Stair.width`` and ``Stair.tread_thickness`` for the kit.
MYLEN_CONDOR_60_CLEAR_WIDTH = inch(26)
MYLEN_CONDOR_60_TREAD_THICKNESS = inch(2)

#: The reseller's figure above, taken for every tread count. Weigh the crates.
MYLEN_CONDOR_60_WEIGHT_LB = 528.0

#: Scaled off the manual's figures or assumed; no check reads these.
MYLEN_CONDOR_60_DETAIL = SpiralDetail(
    hub_diameter=inch(4), hub_height=inch(8.5), bottom_hub_height=inch(5.75),
    spacer_diameter=inch(3.875), flange_depth=inch(4.75), sheet_thickness=inch(0.1875),
    base_plate_thickness=inch(0.25), base_collar_diameter=inch(4), base_collar_height=inch(2),
    baluster_foot_diameter=inch(3.5), column_cap_height=inch(0.375),
    handrail_overrun=inch(3), guard_post=inch(1.25), guard_bottom_gap=inch(3.5))


def mylen_condor_60(*, center: Point2D, tread_count: int,
                    platform_quadrant: Literal["ne", "nw", "sw", "se"],
                    platform_sides: tuple[Literal["north", "south", "east", "west"], ...],
                    guard_ties: tuple[Point2D, ...] = (),
                    cover_material: str | None = None,
                    cover_thickness: Length | None = None) -> SpiralSpec:
    """The kit placed: ``platform_sides`` are the platform rails ordered with it.

    A cover is the house's own glued sheet, never part of the kit.
    """
    if tread_count not in MYLEN_CONDOR_60_RISE:
        raise ValueError(f"no Condor 60 rise range is recorded for {tread_count} treads")
    return SpiralSpec(
        center=center, diameter=inch(60), tread_count=tread_count, tread_angle=deg(30),
        column_diameter=inch(3.5), base_plate_diameter=inch(6),
        platform_quadrant=platform_quadrant, platform_size=(inch(31), inch(31)),
        # The deep end of the scaled range: the safe reading for the headroom under it.
        platform_thickness=inch(3.9),
        product_ref=MYLEN_CONDOR_60.tag, kit_weight_lb=MYLEN_CONDOR_60_WEIGHT_LB,
        cover_material=cover_material,
        cover_thickness=cover_thickness, detail=MYLEN_CONDOR_60_DETAIL,
        rail=SpiralRailSpec(
            baluster_gap=inch(4.125), platform_baluster_gap=inch(3.9),
            baluster_diameter=inch(1), ends="safety_terminal",
            platform_sides=platform_sides, guard_ties=guard_ties))
