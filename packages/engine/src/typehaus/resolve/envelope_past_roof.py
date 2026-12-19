"""A dormer cheek is envelope: exterior above the host roof, though a room lies on each face."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.resolve.envelope_geometry import _face_probe_lines, carries_a_weather_skin

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel


#: How far a flat wall top must stand past the roof deck over a face to be out of doors.
_PAST_ROOF_M = 0.15


def past_roof(model: ResolvedModel) -> frozenset[str]:
    """Skinned flat-topped walls whose top rises past a roof deck over either face.

    A dormer's cheek wall has a room on each face in plan, but on the host-roof side the
    room's ceiling follows that roof down and the wall stands outdoors above it.
    """
    from shapely.geometry import Polygon

    from typehaus.resolve.roof_geometry import roof_height_at

    roofs = [(roof, Polygon(roof.footprint)) for roof in getattr(model, "roofs", ())
             if len(roof.footprint) >= 3]
    out = set()
    for wall in model.walls:
        if wall.top_z0_m is not None or not carries_a_weather_skin(wall):
            continue
        for line in _face_probe_lines(wall):
            if line is None or line.length <= 0:
                continue
            mid = line.interpolate(0.5, normalized=True)
            for roof, outline in roofs:
                if not outline.covers(mid):
                    continue
                deck = roof_height_at(roof, (mid.x, mid.y))
                if wall.z0_m < deck < wall.z1_m - _PAST_ROOF_M:
                    out.add(wall.uid)
    return frozenset(out)
