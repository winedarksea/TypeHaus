"""Head under a roof a dormer cuts: the host's strip outside its holes, the dormer's inside.

``roof_headroom_region`` reads one roof's planes; a dormer's room stands in its host's hole,
under the dormer roof or its flat ceiling ties (decision #160). Every head-area reader goes
through :func:`headroom_region`, and skips a dormer roof itself (:func:`over_its_host`).
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.roof_geometry import roof_headroom_region


def over_its_host(roof) -> bool:
    """A dormer roof: its head is read through its host's hole, never on its own footprint."""
    return getattr(roof, "host_roof", None) is not None


def headroom_region(model, roof, elevation_m: float, head_m: float, depth_m: float):
    """Plan region under ``roof`` with ``head_m`` of clear head; ``depth_m`` is the plumb
    structure and lining under the deck plane."""
    region = roof_headroom_region(roof, elevation_m, head_m + depth_m)
    holes = [Polygon(ring) for plane in getattr(roof, "planes", ()) for ring in plane.holes]
    if not holes:
        return region
    hole = union_all(holes)
    out = difference(region, hole) if not region.is_empty else region
    for dormer in (r for r in model.roofs if getattr(r, "host_roof", None) == roof.tag):
        ties = [m.z0_m for m in dormer.members if m.connection == "dormer:ceiling-tie"]
        if ties and min(ties) - elevation_m + 1e-9 < head_m:
            continue  # the flat ceiling caps the dormer below this head
        inside = roof_headroom_region(dormer, elevation_m, head_m + depth_m)
        if not inside.is_empty:
            out = union_all([out, intersection(inside, hole)])
    return out


def ceiling_at(model, roof, point, depth_m: float) -> float:
    """The ceiling over ``point`` under ``roof``: the dormer's (roof or ties) in its hole."""
    from shapely.geometry import Point

    from typehaus.resolve.roof_geometry import roof_height_at

    for plane in getattr(roof, "planes", ()):
        if any(Polygon(ring).covers(Point(point)) for ring in plane.holes):
            for dormer in (r for r in model.roofs if getattr(r, "host_roof", None) == roof.tag):
                ties = [m.z0_m for m in dormer.members if m.connection == "dormer:ceiling-tie"]
                return min([roof_height_at(dormer, point) - depth_m, *ties])
    return roof_height_at(roof, point) - depth_m
