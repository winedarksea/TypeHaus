"""C-101's planted ground: the edge of the beds, the pockets in the paving, and any bed that
stands at the top of a drop with nothing to stop a fall."""

from __future__ import annotations

from dataclasses import dataclass

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.site_metrics import OPEN_ROOF, buildings
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.model.landscape import PlantingBed
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all

DROP = "site.bed_drop"        #: the open item of a bed over a drop
_DROP_M = 30.0 * M_PER_IN     #: IRC R312.1.1
_GUARD_M = 36.0 * M_PER_IN    #: IRC R312.1.2
_REACH_M = 0.6                #: a bed this near a lower floor stands over it: a wall between
_EDGE_M = 0.6                 #: a shorter bit of edge is a corner's


@dataclass(frozen=True)
class BedDrop:
    shape: Polygon      #: the bed, plan metres
    storey: str         #: whose floor is under it
    where: str          #: what that floor is called
    drop_m: float


def bed_outlines(model: ResolvedModel) -> list[tuple[PlantingBed, Polygon]]:
    return [(bed, Polygon([p.xy_m for p in bed.outline]).buffer(0))
            for bed in model.plan.elements_of_kind("PlantingBed")
            if bed.grid is not None and len(bed.outline) >= 3]


def pocket_points(model: ResolvedModel) -> list[tuple[float, float]]:
    """Each planted hole in the paving."""
    from typehaus.resolve.landscape import pocket_centres

    return [(x, y) for bed in model.plan.elements_of_kind("PlantingBed")
            if bed.pockets is not None
            for _tag, x, y, _top in pocket_centres(model, bed.pockets.slab_refs)]


def bed_drops(model: ResolvedModel) -> list[BedDrop]:
    """Each bed whose edge is 30 inches or more over an outdoor floor, where no guard, and no
    wall as high as one, stands along that edge."""
    beds = bed_outlines(model)
    if not beds:
        return []
    from typehaus.checks.guard_lines import guard_lines
    from typehaus.resolve.solid_categories import is_pour_slab

    grade = model.plan.project.site.grade
    covered = union_all([Polygon(), *(b.footprint for b in buildings(model)
                                      if b.label != OPEN_ROOF)])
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
                out.append(BedDrop(shape, floor.storey, _floor_name(
                    model, open_air, grade is not None and floor.z1_m < grade.meters - _DROP_M),
                                   ground - floor.z1_m))
    return out


def _floor_name(model: ResolvedModel, shape, sunken: bool) -> str:
    from typehaus.emit.draw.plan_labels import room_name

    return next((f"the {room_name(model, r.tag).lower()}" for r in model.rooms
                 if len(r.clear_face) >= 3
                 and shape.buffer(0.1).covers(Polygon(r.clear_face).representative_point())),
                "the sunken court" if sunken else "the floor below")


def drop_words(drops: list[BedDrop]) -> str:
    """``A planted bed stands 9'-1 1/2" over the sunken court with no guard at its edge``."""
    worst = max(drops, key=lambda d: d.drop_m)
    return (f"A planted bed stands {feet_inches_8th(worst.drop_m / M_PER_IN)} over "
            f"{worst.where} with no guard at its edge")


def drop_items(model: ResolvedModel) -> list[OpenItem]:
    """The model does not say whether a bed is walked on, so somebody must."""
    drops = bed_drops(model)
    return [OpenItem(f"{drop_words(drops)}. Confirm that the bed is planted ground nobody walks "
                     "on, or add a guard (IRC R312.1).", "Designer and building official",
                     key=DROP)] if drops else []


def drop_note(model: ResolvedModel, storey: str) -> str:
    """For the plan of the floor below."""
    from typehaus.emit.draw.open_items import cited

    drops = [d for d in bed_drops(model) if d.storey in model.plan.level_of(storey)]
    return f"{drop_words(drops)}{cited(DROP)}." if drops else ""

