"""The tone under an elevation's lines: glass, and the shadow an eave or rake casts on the wall
under it. Light falls from the upper left at 45 degrees, so a shadow is as deep as the overhang.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import shapely
from shapely import affinity
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_linework import inches
from typehaus.emit.draw.elevation_project import ElevationView, VisiblePiece
from typehaus.emit.draw.scene import Hatch, SceneBuilder
from typehaus.resolve import overlay
from typehaus.resolve.ceiling_over import polygon_parts
from typehaus.resolve.model import ResolvedModel

GLASS, SHADOW, GLASS_IN_SHADOW = "#dfe5e9", "#dedede", "#c3cbd1"
TONE_LAYER = "A-WALL-PATT"

_NEAREST_M, _FARTHEST_M = 0.08, 1.3   #: an overhang between these throws a shadow worth drawing
_PLANE_M = 0.05
_EAVE_M = 0.25   #: gutter, fascia and roof edge together
_FLAT = 0.02
_MIN_TONE_M2 = 0.004


def emit_tone(b: SceneBuilder, model: ResolvedModel, view: ElevationView,
              pieces: Sequence[VisiblePiece], sky: BaseGeometry) -> None:
    """Shadow on walls, then glass, lit and shaded. Under every line of the drawing."""
    shade = _shadows(_casters(model, view, pieces), pieces, sky)
    walls = [p.geometry for p in pieces if p.candidate.family in ("body", "trim", "door", "sash")]
    glass = [p.geometry for p in pieces if p.candidate.family == "glaz"]
    if shade is not None and walls:
        _fill(b, overlay.intersection(shade, _areas(overlay.union_all(walls))), SHADOW)
    if glass:
        panes = _areas(overlay.intersection(_areas(overlay.union_all(glass)), sky))
        dark = _areas(overlay.intersection(panes, shade)) if shade is not None else Polygon()
        _fill(b, overlay.difference(panes, dark) if not dark.is_empty else panes, GLASS)
        _fill(b, dark, GLASS_IN_SHADOW)


def _casters(model: ResolvedModel, view: ElevationView,
             pieces: Sequence[VisiblePiece]) -> list[tuple[float, BaseGeometry]]:
    """Each roof part's depth and outline there. A slope seen face-on recedes behind its eave,
    so only the eave's own strip of it stands at the eave's depth."""
    away = {roof.uid for roof in model.roofs
            if any(abs(plane.equation[1 if view.u_axis == "x" else 0]) > _FLAT
                   for plane in roof.planes)}
    parts = [(p.candidate.uid.split("::")[0].split("-")[0], p) for p in pieces
             if p.candidate.kind in ("roof", "roof_edge")]
    eaves: dict[str, float] = {}
    for uid, part in parts:
        eaves[uid] = min(part.silhouette.bounds[1], eaves.get(uid, math.inf))
    out = []
    for uid, part in parts:
        shape = part.silhouette
        if uid in away:
            u0, z0, u1, _z1 = shape.bounds
            top = eaves[uid] + _EAVE_M
            if z0 >= top:
                continue
            shape = overlay.intersection(shape, shapely.box(u0, z0, u1, top))
        out.append((part.candidate.near_depth, shape))
    return out


def _shadows(casters: Sequence[tuple[float, BaseGeometry]], pieces: Sequence[VisiblePiece],
             sky: BaseGeometry) -> BaseGeometry | None:
    """What the roofs' overhangs shade, on every plane of wall behind them."""
    planes: dict[int, list[VisiblePiece]] = {}
    for piece in pieces:
        if piece.candidate.family in ("body", "sash", "glaz", "door"):
            planes.setdefault(round(piece.candidate.near_depth / _PLANE_M), []).append(piece)
    out = []
    for members in planes.values():
        depth = min(p.candidate.near_depth for p in members)
        wall = _areas(overlay.intersection(
            _areas(overlay.union_all([p.geometry for p in members])), sky))
        if wall.is_empty:
            continue
        for near, shape in casters:
            reach = depth - near
            if _NEAREST_M < reach < _FARTHEST_M:
                cast = overlay.intersection(_swept(shape, reach), wall)
                out += polygon_parts(cast)
    return _areas(overlay.union_all(out)) if out else None


def _areas(shape: BaseGeometry) -> shapely.MultiPolygon:
    """``shape`` without the stray lines an overlay leaves, which the next overlay refuses."""
    return shapely.MultiPolygon(polygon_parts(shape))


def _swept(shape: BaseGeometry, reach: float) -> BaseGeometry:
    """All that ``shape`` passes over on its way down and right by ``reach``."""
    parts = []
    for part in polygon_parts(shape):
        ring = list(part.exterior.coords)
        parts += [part, affinity.translate(part, reach, -reach)]
        parts += [face for (x0, y0), (x1, y1) in zip(ring, ring[1:], strict=False)
                  if (face := Polygon([(x0, y0), (x1, y1), (x1 + reach, y1 - reach),
                                       (x0 + reach, y0 - reach)])).area > 1e-9
                  and face.is_valid]
    return overlay.union_all(parts)


def _fill(b: SceneBuilder, shape: BaseGeometry, tint: str) -> None:
    for part in polygon_parts(inches(shape)):
        if part.area < _MIN_TONE_M2 * 1550.0:
            continue
        for piece in _solid_rings(part):
            b.add(Hatch(boundary=tuple(piece.exterior.coords[:-1]), pattern="SOLID",
                        layer=TONE_LAYER, fill=tint))


def _solid_rings(part: Polygon) -> list[Polygon]:
    """``part`` cut into pieces with no holes: a scene fill is one ring."""
    if not part.interiors:
        return [part]
    cut = part.interiors[0].centroid.x
    x0, y0, x1, y1 = part.bounds
    halves = (shapely.box(x0, y0, cut, y1), shapely.box(cut, y0, x1, y1))
    return [piece for half in halves for found in polygon_parts(overlay.intersection(part, half))
            for piece in _solid_rings(found)]
