"""Planting beds that stand at the top of a drop with nothing to stop a fall."""

from __future__ import annotations

from dataclasses import dataclass

from shapely.geometry import LineString, Polygon

from typehaus.quantities import M_PER_IN
from typehaus.resolve.building_outlines import OPEN_ROOF, buildings
from typehaus.resolve.guard_lines import guard_lines
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all
from typehaus.resolve.solid_categories import is_pour_slab

_DROP_M = 30.0 * M_PER_IN     #: IRC R312.1.1
_GUARD_M = 36.0 * M_PER_IN    #: IRC R312.1.2
_REACH_M = 0.6                #: a bed this near a lower floor stands over it: a wall between
_EDGE_M = 0.6                 #: a shorter bit of edge is a corner's


@dataclass(frozen=True)
class BedDrop:
    tag: str
    shape: Polygon      #: the bed, plan metres
    storey: str         #: whose floor is under it
    floor: object       #: that floor's open-air outline
    sunken: bool        #: it is well below grade
    drop_m: float


def bed_outlines(model: ResolvedModel) -> list[tuple]:
    """``(bed, plan polygon)`` of each planting bed that is drawn."""
    return [(bed, Polygon([p.xy_m for p in bed.outline]).buffer(0))
            for bed in model.plan.elements_of_kind("PlantingBed")
            if bed.grid is not None and len(bed.outline) >= 3]


def ungraded_beds(model: ResolvedModel) -> list[str]:
    """Beds with no ground to read: none of their own on a site with no grade."""
    if model.plan.project.site.grade is not None:
        return []
    return [bed.tag for bed, _shape in bed_outlines(model) if bed.ground_elevation is None]


def bed_drops(model: ResolvedModel) -> list[BedDrop]:
    """Each bed whose edge is 30 inches or more over an outdoor floor, where no guard, and no
    wall as high as one, stands along that edge."""
    beds = bed_outlines(model)
    if not beds:
        return []
    grade = model.plan.project.site.grade
    covered = roofed_cover(model)
    floors = [(s, open_air) for s in model.solids
              if is_pour_slab(s.category) and len(s.outline) >= 3
              and (open_air := difference(Polygon(s.outline).buffer(0), covered)).area > 1.0]
    out = []
    for bed, shape in beds:
        level = bed.ground_elevation or grade
        if level is None:
            continue
        ground = level.meters
        stops = [LineString([p.xy_m for p in g.path]).buffer(_REACH_M)
                 for g in guard_lines(model.plan) if len(g.path) > 1
                 and g.base_elevation.meters + g.height.meters >= ground + _GUARD_M - 0.02]
        stops += [LineString(w.axis).buffer(_REACH_M) for w in model.walls
                  if w.z0_m < ground < w.z1_m - _GUARD_M + 0.02]
        for floor, open_air in floors:
            if ground - floor.z1_m < _DROP_M - 1e-6:
                continue
            edge = shape.exterior.intersection(open_air.buffer(_REACH_M))
            if stops:
                edge = edge.difference(union_all(stops))
            if edge.length > _EDGE_M:
                sunken = grade is not None and floor.z1_m < grade.meters - _DROP_M
                out.append(BedDrop(bed.tag, shape, floor.storey, open_air, sunken,
                                   ground - floor.z1_m))
    return out


def roofed_cover(model: ResolvedModel) -> Polygon:
    """Plan area under roofed, walled buildings."""
    return union_all([Polygon(), *(b.footprint for b in buildings(model)
                                   if b.label != OPEN_ROOF)])
