"""Shapely shapes memoised on their coordinate VALUES, for rings re-read many times a stage.

Keyed on the rings themselves (never an object id), so an in-place model change is a new key
and nothing can go stale. Shapely geometries are immutable, so callers may share them.
"""

from __future__ import annotations

from functools import lru_cache

from shapely.geometry import Point, Polygon

from typehaus.resolve.overlay import union_all

_MAX_SHAPES = 4096


@lru_cache(maxsize=_MAX_SHAPES)
def ring_polygon(ring: tuple) -> Polygon:
    return Polygon(ring)


@lru_cache(maxsize=_MAX_SHAPES)
def ring_centroid(ring: tuple) -> Point:
    return Polygon(ring).centroid


@lru_cache(maxsize=_MAX_SHAPES)
def rings_union(rings: tuple):
    return union_all([Polygon(ring) for ring in rings])
