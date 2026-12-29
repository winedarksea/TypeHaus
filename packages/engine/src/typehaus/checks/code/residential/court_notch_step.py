"""A cast court's wall, notched one riser under the ground outside, is its stair's top step."""

from __future__ import annotations

from typing import NamedTuple

from typehaus.resolve.model import ResolvedModel, ResolvedStair

#: R311.7.5.2's least tread, with a metre round-trip.
MIN_TREAD_M = 10 * 0.0254 - 1e-6


class NotchStep(NamedTuple):
    top_m: float
    depth_m: float
    tag: str


def notch_step(model: ResolvedModel, stair: ResolvedStair) -> NotchStep | None:
    """The notched wall top ``stair`` climbs to, where it is the well's way out."""
    for well in model.window_wells:
        cast = well.cast
        if (cast is not None and cast.steps_ref == stair.tag and cast.steps_found
                and cast.notch_sill_m is not None
                and abs(cast.notch_sill_m - stair.arrival_elevation_m) < stair.riser_height_m / 2):
            return NotchStep(cast.notch_sill_m, cast.thickness_m, well.tag)
    return None


__all__ = ["MIN_TREAD_M", "NotchStep", "notch_step"]
