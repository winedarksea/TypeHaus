"""The finished-grade surface and the sheet draped on it (``resolve/site_surface.py``)."""

from __future__ import annotations

import pytest
from shapely.geometry import Polygon, box

from typehaus.resolve.overlay import union_all
from typehaus.resolve.site_earth import earth_plane_void_rings, site_grade_elevation_m
from typehaus.resolve.site_surface import GroundSurface, earth_sheet_mesh, ground_surface


def test_the_surface_falls_off_the_wall_through_its_stations() -> None:
    """Grade 0 at the wall, 3 down at 4 out, 6 down at 9: -4.2 at 6 (hand: 3 + 3 x 2/5)."""
    surface = GroundSurface(0.0, [(5.0, -4.0, -3.0), (8.0, -9.0, -6.0)], box(0, 0, 10, 10))
    assert surface.z_at(5, 0) == surface.z_at(5, 5) == 0.0
    assert surface.z_at(5, -4) == pytest.approx(-3.0)
    assert surface.z_at(2, -6) == pytest.approx(-4.2)
    assert surface.z_at(2, -30) == pytest.approx(-6.0)
    assert surface.highest_along([(4, 0), (6, 0), (6, -4), (4, -4)]) == 0.0


def test_no_stations_leaves_a_flat_site() -> None:
    surface = GroundSurface(-0.5, [], None)
    assert surface.flat and surface.z_at(3, 4) == -0.5


def test_catlin_sheet_reads_its_stations_and_tiles_the_open_parcel(catlin_model_ro) -> None:
    site = catlin_model_ro.plan.project.site
    surface = ground_surface(catlin_model_ro)
    for spot in site.spot_elevations:
        if spot.kind == "grade":
            assert surface.z_at(*spot.position.xy_m) == pytest.approx(spot.elevation.meters)
    mesh = earth_sheet_mesh(catlin_model_ro)
    voids = union_all([Polygon(r) for r in earth_plane_void_rings(catlin_model_ro)])
    open_ground = Polygon([p.xy_m for p in site.parcel]).difference(voids)
    # Signed areas: every triangle faces up, and together they are the open ground.
    signed = [((q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1])) / 2
              for p, q, r in (tuple(mesh.positions[i] for i in t) for t in mesh.triangles)]
    assert min(signed) > -1e-9
    assert sum(signed) == pytest.approx(open_ground.area, rel=1e-6)
    assert max(z for *_xy, z in mesh.positions) <= site_grade_elevation_m(catlin_model_ro) + 1e-6
