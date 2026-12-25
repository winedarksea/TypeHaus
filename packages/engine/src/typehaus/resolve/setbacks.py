"""What a lot line is measured to, for ``code.site_setback`` and the drawings that say.

The main setback runs to the buildings. A retaining or garden wall, and a cast court, are held to
their own limit (``ZoningLimits.yard_wall_setback_ft``), so they are listed apart."""

from __future__ import annotations

from shapely.geometry import LineString, Point

from typehaus.resolve.building_outlines import buildings
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

Points = list[tuple[str, tuple[float, float]]]


def _clear_of_buildings(model: ResolvedModel):
    """The walls standing clear of every building, and the ground the buildings cover."""
    footprints = [b.footprint for b in buildings(model)]
    if not footprints:  # nothing to tell a yard wall from a building's: every wall is one
        return [], None
    built = union_all(footprints).buffer(0.3)
    return [w for w in model.walls if not built.covers(LineString(w.axis).centroid)], built


def setback_points(model: ResolvedModel) -> Points:
    """``(tag, point)``: the axis ends of every building's walls."""
    clear = {w.tag for w in _clear_of_buildings(model)[0]}
    return [(wall.tag, p) for wall in model.walls if wall.tag not in clear for p in wall.axis]


def yard_wall_points(model: ResolvedModel) -> Points:
    """``(tag, point)``: yard walls at their faces, and a cast court's outline."""
    walls, built = _clear_of_buildings(model)
    points = [(wall.tag, p) for wall in walls for layer in wall.layers for p in layer.polygon
              if not built.covers(Point(p))]
    return points + [(well.tag, p) for well in model.window_wells if well.cast is not None
                     for p in well.outer_ring]
