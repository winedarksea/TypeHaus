"""S-100's linework: concrete, footings, slab edges, drain tile, anchors and sleeves."""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.foundation_geometry import court_walls, merged
from typehaus.emit.draw.foundation_holds import cast_holds
from typehaus.emit.draw.foundation_legend import (
    CONCRETE_FILL,
    TILE_LINE,
    dot,
    triangle,
)
from typehaus.emit.draw.foundation_marks import (
    FoundationMarks,
    bearing_solids,
    cast_columns,
    cast_sleeves,
    grade_beams,
)
from typehaus.emit.draw.foundation_openings import emit_formed_openings
from typehaus.emit.draw.foundation_reinforcement import electrode_footings
from typehaus.emit.draw.lineweights import CUT, FAINT, LIGHT, PROFILE
from typehaus.emit.draw.scene import Hatch, Polyline, Scene, SceneBuilder, Symbol
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.foundation_walls import concrete_polygon, foundation_walls
from typehaus.resolve.ground_slabs import slabs_on_grade
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import polygons, union_all

#: Drain tile runs on the footing's edge; it is drawn this far off so both lines read.
_TILE_OFFSET_M = 5.0 * M_PER_IN


def _outline(b: SceneBuilder, shape: Polygon, layer: str, weight: float, *, style="CONTINUOUS",
             fill: str | None = None, uid: str | None = None, tag: str | None = None) -> None:
    if fill is not None:
        b.add(Hatch(boundary=tuple(_in(p) for p in _keyhole(shape)), pattern="SOLID",
                    fill=fill, layer=layer))
    for ring in (shape.exterior, *shape.interiors):
        b.add(Polyline(points=tuple(_in(p) for p in ring.coords[:-1]), layer=layer, closed=True,
                       lineweight=weight, linetype=style, uid=uid, tag=tag))


def _keyhole(shape: Polygon) -> list[tuple[float, float]]:
    """One ring that fills ``shape`` and not its holes: each hole joined at its nearest vertex."""
    ring = list(shape.exterior.coords)
    for hole in shape.interiors:
        inner = list(hole.coords)
        i, j = min(((i, j) for i in range(len(ring)) for j in range(len(inner) - 1)),
                   key=lambda ij: (ring[ij[0]][0] - inner[ij[1]][0]) ** 2
                   + (ring[ij[0]][1] - inner[ij[1]][1]) ** 2)
        loop = inner[j:-1] + inner[:j + 1]
        ring = ring[:i + 1] + loop + ring[i:]
    return ring


def plan_geometry(model: ResolvedModel, marks: FoundationMarks, scale: float) -> Scene:
    b = SceneBuilder(name="geometry", units="in")
    per_pt = model_in_per_pt(scale)
    _emit_footings(b, model)
    walls = _emit_walls(b, model, marks)
    emit_formed_openings(b, model)
    _emit_slabs(b, model, walls)
    _emit_courts(b, model)
    _emit_drainage(b, model)
    _emit_columns(b, model)
    for wall_anchor in (s for s in model.solids if s.category == "connector_embedded"):
        x0, y0, x1, y1 = Polygon(wall_anchor.outline).bounds
        if not any(strap.tag == wall_anchor.tag for strap in model.embedded_straps):
            b.add(dot(_in(((x0 + x1) / 2, (y0 + y1) / 2)), 1.3 * per_pt, "S-FNDN-ANCH"))
    for hold in cast_holds(model):
        b.add(triangle(_in(hold.at), 4.5 * per_pt, "S-FNDN-ANCH"))
    for sleeve in cast_sleeves(model):
        b.add(Symbol(name="sleeve", insert=_in(sleeve.center), layer="P-SANR-PIPE",
                     params={"width_in": 5.0, "avoid_pt": 7.0}))
    return b.build()


def _emit_walls(b: SceneBuilder, model: ResolvedModel, marks: FoundationMarks):
    """Each mark's concrete as one outline, its insulation as light lines beside it."""
    by_mark: dict[str, list] = {}
    for wall in foundation_walls(model):
        by_mark.setdefault(marks.wall[wall.tag], []).append(wall)
        for layer in wall.layers:
            if layer.function == "insulation" and not layer.is_cavity and len(layer.polygon) > 2:
                b.add(Polyline(points=tuple(_in(p) for p in layer.polygon), layer="S-FNDN",
                               closed=True, lineweight=FAINT, uid=wall.uid, tag=wall.tag))
    shapes = []
    for walls in by_mark.values():
        for shape in merged([concrete_polygon(wall) for wall in walls]):
            inside = [w for w in walls if shape.buffer(0.02).contains(concrete_polygon(w))]
            _outline(b, shape, "S-FNDN", CUT, fill=CONCRETE_FILL, uid=(inside or walls)[0].uid,
                     tag=(inside or walls)[0].tag)
            shapes.append(shape)
    return union_all(shapes) if shapes else Polygon()


def _emit_footings(b: SceneBuilder, model: ResolvedModel) -> None:
    """Footings merged where they bear on one plane, so the only lines across are the steps."""
    by_level: dict[float, list] = {}
    for solid in bearing_solids(model):
        by_level.setdefault(round(solid.z0_m, 3), []).append(solid)
    drawn: list[Polygon] = []
    for _level, solids in sorted(by_level.items()):
        for shape in merged([Polygon(s.outline) for s in solids]):
            owner = next(s for s in solids if shape.buffer(0.02).contains(Polygon(s.outline)))
            rest = shape.difference(union_all(drawn)) if drawn else shape
            for piece in polygons(rest):
                _outline(b, piece, "S-FNDN-FTNG", LIGHT, style="HIDDEN", uid=owner.uid,
                         tag=owner.tag)
            drawn.append(shape)
    electrodes = {tag for tag, _bar in electrode_footings(model)}
    for solid in bearing_solids(model):
        if solid.tag in electrodes:
            x0, y0, x1, y1 = Polygon(solid.outline).bounds
            line = (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)) if y1 - y0 > x1 - x0 else (
                (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2))
            b.add(Polyline(points=tuple(_in(p) for p in line), layer="E-GRND",
                           lineweight=PROFILE, uid=solid.uid))
    for beam in grade_beams(model):
        _outline(b, Polygon(beam.outline), "S-FNDN-FTNG", PROFILE, style="HIDDEN", uid=beam.uid,
                 tag=beam.tag)


def _emit_slabs(b: SceneBuilder, model: ResolvedModel, walls) -> None:
    """Slab edges a crew forms; an edge cast against a wall is the wall's own line."""
    against = union_all([walls.buffer(0.08), *(Polygon(s.outline).exterior.buffer(0.03)
                                               for s in bearing_solids(model))])
    for slab in slabs_on_grade(model):
        shape = Polygon(slab.outline)
        for hole in slab.voids:
            shape = shape.difference(Polygon(hole))
        for piece in polygons(shape):
            for ring in (piece.exterior, *piece.interiors):
                if not LineString(ring).intersects(against):
                    b.add(Polyline(points=tuple(_in(p) for p in ring.coords[:-1]), closed=True,
                                   layer="A-SLAB", lineweight=PROFILE, uid=slab.uid,
                                   tag=slab.tag))
                    continue
                free = LineString(ring).difference(against)
                for line in getattr(free, "geoms", (free,)):
                    if isinstance(line, LineString) and line.length > 0.05:
                        b.add(Polyline(points=tuple(_in(p) for p in line.coords),
                                       layer="A-SLAB", lineweight=PROFILE, uid=slab.uid,
                                       tag=slab.tag))


def _emit_courts(b: SceneBuilder, model: ResolvedModel) -> None:
    """A cast court (#191): its walls, footing, and the holes formed in its slab."""
    for shape in court_walls(model):
        _outline(b, shape, "S-FNDN", CUT, fill=CONCRETE_FILL)
    for well in model.window_wells:
        if well.cast is None:
            continue
        for ring in well.cast.footing_plan:
            _outline(b, Polygon(ring), "S-FNDN-FTNG", LIGHT, style="HIDDEN",
                     uid=well.uid, tag=well.tag)
        for ring in well.cast.opening_rings:
            _outline(b, Polygon(ring), "A-SLAB", PROFILE, uid=well.uid, tag=well.tag)
        if well.cast.notch_ring is not None:
            _outline(b, Polygon(well.cast.notch_ring), "S-FNDN", CUT, uid=well.uid, tag=well.tag)


def tile_lines(model: ResolvedModel) -> list[list[tuple[float, float]]]:
    """Closed rings: the drain tile either side of each run of drained footing."""
    beds = [Polygon(bed.outline) for bed in model.footing_beddings if bed.drain_tile]
    return [list(ring.coords) for shape in merged(beds)
            for piece in polygons(shape.buffer(_TILE_OFFSET_M, join_style="mitre"))
            for ring in (piece.exterior, *piece.interiors)]


def _emit_drainage(b: SceneBuilder, model: ResolvedModel) -> None:
    for ring in tile_lines(model):
        b.add(Polyline(points=tuple(_in(p) for p in ring[:-1]), closed=True,
                       layer="P-STRM-TILE", lineweight=LIGHT, linetype=TILE_LINE))
    for sump in sumps(model):
        _outline(b, Polygon(sump.outline), "P-STRM-PIT", PROFILE, uid=sump.uid, tag=sump.tag)


def sumps(model: ResolvedModel) -> list:
    return [s for s in model.solids if s.category == "sump"]


def standing_posts(model: ResolvedModel) -> list:
    """Posts on a pad or footing, and every cast column, that this sheet must locate."""
    supports = {solid.tag for solid in bearing_solids(model)}
    cast = {post.tag for post in cast_columns(model)}
    return sorted((e for e in model.plan.all_elements() if e.element_kind == "Post"
                   and (e.tag in cast or e.supported_by in supports)), key=lambda e: e.tag)


def _emit_columns(b: SceneBuilder, model: ResolvedModel) -> None:
    tags = {post.tag for post in standing_posts(model)}
    for solid in model.solids:
        if solid.category == "column" and solid.tag in tags:
            _outline(b, Polygon(solid.outline), "S-COLS", CUT, fill=CONCRETE_FILL
                     if len(solid.outline) > 4 else "#ffffff", uid=solid.uid, tag=solid.tag)
