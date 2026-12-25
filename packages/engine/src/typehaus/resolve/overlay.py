"""Version-robust GEOS overlay wrappers.

GEOS's noder is not equally forgiving across versions, and the engine runs on two of them:
``.venv`` carries Shapely 2.1.2 / GEOS 3.13.1, while the published web app runs the engine
under Pyodide 0.26.2, whose Shapely is 2.0.2 / **GEOS 3.12.1**
(``ui/src/engine/pyodide/worker.ts``). GEOS 3.13 hardened OverlayNG's noding; 3.12 raises
``TopologyException: found non-noded intersection`` on inputs 3.13 absorbs — including the
mitred basement corner at the NW node of ``houses/catlin``, where unioning the wall bodies
made 3.12's noder manufacture a zero-length ``LINESTRING (A, A)`` out of rings that carry no
duplicate vertex of their own. The house is fine; the noder is not.

The cure is to give the overlay an explicit fixed-precision grid, which routes GEOS through
its snap-rounding noder instead of the floating-point one. ``grid_size`` needs only
GEOS >= 3.9, so it works on both stacks, and one micron is 4e-5 in — orders of magnitude
below any modelling tolerance. It is measured to be free on this model: unioning the wall
layer polygons of every catlin storey gives the same area with and without the grid to
within 6e-14 m2.

Do **not** reach for ``buffer(0)`` instead: it silently drops slivers, and a wall layer
losing a sliver is a takeoff error.
"""

from __future__ import annotations

from typing import Any

import shapely
from shapely.geometry import GeometryCollection, MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry

#: One micron, in meters. See the module docstring for why this is safe.
GRID_SIZE_M = 1e-6


def union_all(geometries: Any) -> Any:
    """``unary_union`` on a fixed-precision grid — safe on GEOS 3.12 as well as 3.13.

    Takes an iterable of geometries or a single (multi-part) geometry, as ``unary_union`` did.
    """
    items = [geometries] if isinstance(geometries, BaseGeometry) else list(geometries)
    if not items:
        return GeometryCollection()
    return shapely.union_all(items, grid_size=GRID_SIZE_M)


def polygons(shape: Any, min_area: float = 0.0) -> list[Polygon]:
    """Every polygon in ``shape``, however nested, in order: an overlay may hand back a lone
    polygon, a mixed collection or nothing (``None`` too). Empties are dropped, and where a
    floor is given, whatever is no larger than ``min_area``."""
    if shape is None or shape.is_empty:
        return []
    if isinstance(shape, Polygon):
        return [shape] if not min_area or shape.area > min_area else []
    return [part for member in getattr(shape, "geoms", ()) for part in polygons(member, min_area)]


def _areal(geometry: Any) -> Any:
    """A mixed collection's polygons alone; anything else as it is.

    Snap-rounding can collapse a sliver to a line and return it beside the polygons, and GEOS
    refuses that collection as an operand of the next gridded overlay ("mixed-dimension").
    """
    if getattr(geometry, "geom_type", None) != "GeometryCollection":
        return geometry
    areas = [polygon for part in geometry.geoms if part.geom_type in ("Polygon", "MultiPolygon")
             for polygon in getattr(part, "geoms", (part,))]
    if not areas:
        return geometry
    return areas[0] if len(areas) == 1 else MultiPolygon(areas)


def difference(geometry: Any, other: Any) -> Any:
    """``a.difference(b)`` on the same fixed-precision grid as :func:`union_all`."""
    return _areal(shapely.difference(_areal(geometry), _areal(other), grid_size=GRID_SIZE_M))


def intersection(geometry: Any, other: Any) -> Any:
    """``a.intersection(b)`` on the same fixed-precision grid as :func:`union_all`."""
    return _areal(shapely.intersection(_areal(geometry), _areal(other), grid_size=GRID_SIZE_M))
