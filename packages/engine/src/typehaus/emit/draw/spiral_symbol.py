"""What a spiral's plan symbol draws beside its treads: the column and the platform."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.scene import Polyline, SceneBuilder
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.stairs.spiral_geometry import SPIRAL_FACETS


def emit_spiral(b: SceneBuilder, stair, cut_z: float) -> Polygon | None:
    """Draw them, and return the platform where this plan sees it: it hides the treads
    under it. A plan cut below the platform shows the column alone."""
    spiral = stair.spiral

    def ring(points, lineweight, tag: str) -> None:
        b.add(Polyline(points=tuple(_in(point) for point in points), closed=True,
                       layer="A-STAIR", lineweight=lineweight, uid=stair.uid, tag=tag))

    ring(circle_outline(spiral.center, spiral.column_radius_m, SPIRAL_FACETS), PROFILE,
         f"{stair.tag}-column")
    if spiral.platform_z1_m > cut_z:
        return None
    ring(spiral.platform, LIGHT, f"{stair.tag}-platform")
    return Polygon(spiral.platform)
