"""R308.4.5 reaches a wet room on the far face of a wall that is not centred on its axis."""

from __future__ import annotations

from types import SimpleNamespace

from shapely.geometry import Point, Polygon

from typehaus.checks.code.residential import glazing
from typehaus.model.enums import Occupancy


def test_a_wet_room_beyond_a_face_aligned_wall_is_reached(monkeypatch):
    monkeypatch.setattr(glazing, "floor_offset_m", lambda ctx, wall: 0.0)
    # The whole 0.4 m wall stands to one side of its axis.
    layer = SimpleNamespace(polygon=[(0, 0), (3, 0), (3, 0.4), (0, 0.4)])
    wall = SimpleNamespace(axis=[(0, 0), (3, 0)], thickness_m=0.4, depth_layers=lambda: [layer])
    window = SimpleNamespace(sill_m=1.0, height_m=0.6, width_m=0.6, center_along_m=1.5,
                             tag="W")
    room = SimpleNamespace(tag="BATH", occupancy=Occupancy.BATHROOM.value)
    face = Polygon([(0, 0.4), (3, 0.4), (3, 2), (0, 2)])
    reasons = glazing._hazard_reasons(None, window, wall, None, None, (), [(room, face)], [],
                                      Point)
    assert [clause for clause, _why in reasons] == ["R308.4.5"]
