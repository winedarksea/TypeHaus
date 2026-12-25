"""What a lot line is measured to, for ``code.site_setback`` and the drawings that say.

The main setback runs to every building footprint and every wall not shown to be a yard wall.
A yard wall (retaining, or a court's) and a cast court are held to their own limit
(``ZoningLimits.yard_wall_setback_ft``)."""

from __future__ import annotations

from typing import Any

import shapely
from shapely.geometry import LineString

from typehaus.model.structure import FoundationWall
from typehaus.resolve.building_outlines import buildings
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.site_earth import open_excavation_floors, site_grade_elevation_m

#: A floor this far under grade is a dug court; a walk or drive pad is not.
_COURT_DEPTH_M = 0.6


def _built(model: ResolvedModel) -> list[tuple[str, Any]]:
    return [(b.label.lower(), b.footprint) for b in buildings(model)]


def _yard_walls(model: ResolvedModel) -> list[Any]:
    """Foundation walls shown to be yard walls: clear of every building, nothing framed on
    them, and retaining soil or standing round a dug court. Anything less is a building's."""
    built = union_all([shape for _label, shape in _built(model)]).buffer(0.3)
    deep = site_grade_elevation_m(model) - _COURT_DEPTH_M
    courts = [floor for _tag, floor, z in open_excavation_floors(model) if z <= deep]
    framed = [LineString(w.axis).buffer(0.15) for w in model.walls
              if not w.is_foundation and not getattr(model.plan.by_tag(w.tag), "guard", False)]
    out = []
    for wall in model.walls:
        element, line = model.plan.by_tag(wall.tag), LineString(wall.axis)
        if not isinstance(element, FoundationWall) or built.covers(line.centroid):
            continue
        if any(above.intersection(line).length > 0.3 for above in framed):
            continue
        retains = (element.srw is not None or element.retained_side is not None
                   or (element.unbalanced_fill is not None and element.unbalanced_fill.meters > 0))
        if retains or any(line.distance(floor) < 0.6 for floor in courts):
            out.append(wall)
    return out


def main_setback_shapes(model: ResolvedModel) -> list[tuple[str, Any]]:
    """``(tag or building label, geometry)``: the building footprints, an open roofed porch
    among them, then each other wall not inside one that is not a yard wall."""
    built = _built(model)
    inside = union_all([shape for _label, shape in built]).buffer(0.01)
    yard = {wall.tag for wall in _yard_walls(model)}
    return built + [(wall.tag, line) for wall in model.walls if wall.tag not in yard
                    and not inside.covers(line := LineString(wall.axis))]


def setback_points(model: ResolvedModel) -> list[tuple[str, tuple[float, float]]]:
    """The corners of :func:`main_setback_shapes`."""
    return [(tag, (float(x), float(y))) for tag, shape in main_setback_shapes(model)
            for x, y in shapely.get_coordinates(shape)]


def yard_wall_points(model: ResolvedModel) -> list[tuple[str, tuple[float, float]]]:
    """``(tag, point)``: yard walls at their faces, and a cast court's outline."""
    points = [(wall.tag, p) for wall in _yard_walls(model)
              for layer in wall.layers for p in layer.polygon]
    return points + [(well.tag, p) for well in model.window_wells if well.cast is not None
                     for p in well.outer_ring]
