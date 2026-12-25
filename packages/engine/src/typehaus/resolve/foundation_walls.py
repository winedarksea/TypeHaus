"""Which walls are the foundation's, and what of each the forms hold, in plan."""

from __future__ import annotations

from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.overlay import union_all


def foundation_walls(model: ResolvedModel) -> list[ResolvedWall]:
    """Every wall the resolver marked as foundation, in tag order."""
    return sorted((wall for wall in model.walls if wall.is_foundation), key=lambda w: w.tag)


def concrete_polygon(wall: ResolvedWall) -> BaseGeometry:
    """The wall's STRUCTURE layers in plan: what the forms hold, or the block."""
    rings = [layer.polygon for layer in wall.layers
             if layer.function == "structure" and not layer.is_cavity and len(layer.polygon) > 2]
    if not rings:
        rings = [layer.polygon for layer in wall.layers if len(layer.polygon) > 2]
    return union_all([Polygon(ring) for ring in rings])
