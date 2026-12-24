"""The windows and doors a foundation wall is formed round, and the wells outside them."""

from __future__ import annotations

from collections.abc import Iterator

from shapely.affinity import scale as resized
from shapely.geometry import Polygon

from typehaus.emit.draw.floor_sheet.walls import cuts_through, opening_box
from typehaus.emit.draw.foundation_geometry import concrete_polygon
from typehaus.emit.draw.foundation_labels import Label, point_label
from typehaus.emit.draw.foundation_marks import foundation_walls
from typehaus.emit.draw.foundation_views import Part
from typehaus.emit.draw.lineweights import CUT, LIGHT
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.plan_window_wells import well_title
from typehaus.emit.draw.scene import Hatch, Polyline, SceneBuilder
from typehaus.emit.draw.structural_common import elevation_text
from typehaus.emit.draw.typography import feet_inches_m
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel


def formed_openings(model: ResolvedModel) -> Iterator[tuple]:
    """``(wall, opening, its hole in plan, model inches)``."""
    walls = {wall.tag: wall for wall in foundation_walls(model)}
    for opening in model.openings:
        wall = walls.get(opening.host_wall)
        if wall is not None and cuts_through(opening):
            shape = resized(concrete_polygon(wall), 1 / M_PER_IN, 1 / M_PER_IN, origin=(0, 0))
            hole = opening_box(wall, shape, opening)
            if hole is not None:
                yield wall, opening, hole.intersection(shape)


def emit_formed_openings(b: SceneBuilder, model: ResolvedModel) -> None:
    for wall, _opening, hole in formed_openings(model):
        if not isinstance(hole, Polygon) or hole.is_empty:
            continue
        ring = tuple(hole.exterior.coords[:-1])
        b.add(Hatch(boundary=ring, pattern="SOLID", fill="#ffffff", layer="S-FNDN"))
        b.add(Polyline(points=ring, layer="S-FNDN", closed=True, lineweight=CUT, uid=wall.uid,
                       tag=wall.tag))
    for well in model.window_wells:
        if well.cast is not None:   # drawn with the pours
            continue
        for ring in (well.inner_ring, well.outer_ring):
            b.add(Polyline(points=tuple((x / M_PER_IN, y / M_PER_IN) for x, y in ring),
                           layer="S-FNDN-FTNG", closed=True, lineweight=LIGHT, uid=well.uid,
                           tag=well.tag))


def opening_labels(model: ResolvedModel, part: Part, scale: float, within) -> list[Label]:
    """``W6 OPENING``, its size and bottom level, and the sheet that has its well."""
    marks, wells = opening_type_marks(model), {w.opening_tag: w for w in model.window_wells}
    out = []
    for wall, opening, hole in formed_openings(model):
        at = (hole.centroid.x * M_PER_IN, hole.centroid.y * M_PER_IN)
        if not part.holds(at[1]):
            continue
        lines = [f"{marks.get(opening.tag, '')} OPENING".strip(),
                 f"{feet_inches_m(opening.width_m)} × {feet_inches_m(opening.height_m)}",
                 f"BOTTOM EL. {elevation_text(wall.base_ref_z_m + opening.sill_m)}"]
        if well := wells.get(opening.tag):
            where = view_index(model).cite(f"plan.{well.storey}")
            lines.append(well_title(well) + (f": {where}" if where else ""))
        out.append(point_label(f"foundation:opening-{opening.tag}", "\n".join(lines), at, 0.1,
                               scale, within, 60))
    return out
