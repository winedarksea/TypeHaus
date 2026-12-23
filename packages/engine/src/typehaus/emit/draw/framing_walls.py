"""The walls under a framing plan: bearing walls filled, the rest a light outline, all cut at
their openings. S-101 draws the storey below, S-102 the walls its roof seats on."""

from __future__ import annotations

from collections.abc import Collection, Iterable

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.foundation_legend import KeyRow
from typehaus.emit.draw.lineweights import LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, SceneBuilder
from typehaus.resolve.braced_walls import is_service_penetration
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.overlay import difference, intersection, union_all

BEARING_LAYER, CONTEXT_LAYER = "S-WALL", "S-WALL-CNTX"
WALL_FILL = "#ececec"   #: a screen: the framing over it is the work
_BESIDE_M = 0.25        #: a wall this near a deck or roof stands under it


def emit_walls(b: SceneBuilder, model: ResolvedModel, walls: Iterable[ResolvedWall],
               bearing: Collection[str]) -> list[Polygon]:
    """Draw ``walls`` and return the shapes of the bearing ones."""
    solid: list[Polygon] = []
    light: list[Polygon] = []
    for wall in walls:
        shape = union_all([Polygon(la.polygon) for la in wall.layers if len(la.polygon) > 2])
        if shape is None or shape.is_empty:
            continue
        holes = [h for op in model.openings if op.host_wall == wall.tag
                 and not is_service_penetration(op) and (h := _hole(wall, op)) is not None]
        pieces = polygons(difference(shape, union_all(holes)) if holes else shape)
        if wall.tag not in bearing:
            light += pieces
            continue
        for piece in pieces:
            solid.append(piece)
            b.add(Hatch(boundary=ring(piece), pattern="SOLID", fill=WALL_FILL,
                        layer=BEARING_LAYER))
        for hole in holes:
            for jamb in polygons(intersection(shape, hole)):
                b.add(Polyline(points=ring(jamb), layer=CONTEXT_LAYER, closed=True,
                               lineweight=REFERENCE))
    if light:
        rest = difference(union_all(light), union_all(solid)) if solid else union_all(light)
        _outline(b, rest, CONTEXT_LAYER, LIGHT)
    if solid:
        _outline(b, union_all(solid), BEARING_LAYER, PROFILE)
    return solid


def walls_under(walls: Iterable[ResolvedWall], areas: Iterable[Polygon],
                keep: Collection[str]) -> list[ResolvedWall]:
    """The walls under ``areas`` and those named in ``keep``: not the outline of a garage
    beside the floor being framed, which reads as part of it."""
    under = [area.buffer(_BESIDE_M) for area in areas]
    return [w for w in walls if w.tag in keep or any(
        (line := LineString(w.axis)).intersection(area).length > 0.5 * line.length
        for area in under)]


def _outline(b: SceneBuilder, shape, layer: str, weight: float) -> None:
    for piece in polygons(shape):
        for line in (piece.exterior, *piece.interiors):
            b.add(Polyline(points=tuple(to_in(p) for p in line.coords[:-1]), layer=layer,
                           closed=True, lineweight=weight))


def _hole(wall: ResolvedWall, opening) -> Polygon | None:
    """The opening through its wall, wider than any wall is thick."""
    centre = opening_center(wall, opening)
    if centre is None:
        return None
    _origin, (tx, ty), _normal, _length = wall_frame(wall)
    half = opening.width_m / 2.0
    return LineString([(centre[0] - tx * half, centre[1] - ty * half),
                       (centre[0] + tx * half, centre[1] + ty * half)]).buffer(1.0, cap_style=2)


def polygons(shape) -> list[Polygon]:
    if shape is None or shape.is_empty:
        return []
    return [g for g in getattr(shape, "geoms", (shape,)) if isinstance(g, Polygon)
            and g.area > 1e-5]


def ring(shape: Polygon) -> tuple[tuple[float, float], ...]:
    return tuple(to_in(p) for p in shape.exterior.coords[:-1])


def wall_swatch(at: tuple[float, float], pt: float) -> list[IRNode]:
    x, y, w, h = at[0], at[1] - 3.5 * pt, 30.0 * pt, 7.0 * pt
    box = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    return [Hatch(boundary=box, pattern="SOLID", fill=WALL_FILL, layer=BEARING_LAYER),
            Polyline(points=box, layer=BEARING_LAYER, closed=True, lineweight=PROFILE)]


def light_swatch(at: tuple[float, float], pt: float) -> list[IRNode]:
    x, y, w, h = at[0], at[1] - 3.5 * pt, 30.0 * pt, 7.0 * pt
    return [Polyline(points=((x, y), (x + w, y), (x + w, y + h), (x, y + h)),
                     layer=CONTEXT_LAYER, closed=True, lineweight=LIGHT)]


def wall_rows(bearing: bool, rest: bool, where: str) -> list[KeyRow]:
    return [*([KeyRow(f"Bearing wall {where}", wall_swatch)] if bearing else []),
            *([KeyRow(f"Other wall {where}", light_swatch)] if rest else [])]
