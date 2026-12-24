"""A garage apart from the house gets a section of its own, once."""

from shapely.geometry import Polygon

from typehaus.emit.draw.guard_detail import _Row
from typehaus.emit.draw.scene import Hatch, SceneBuilder
from typehaus.emit.draw.section_garage import garage_cut
from typehaus.resolve.geometry_slice import CutPlane


def test_a_garage_no_section_shows_is_cut_footing_to_ridge(catlin_model_ro) -> None:
    cut = garage_cut(catlin_model_ro, [])
    assert cut is not None
    (_u0, low), (_u1, high) = cut.crop
    room = next(r for r in catlin_model_ro.rooms if str(r.occupancy) == "garage")
    ring = Polygon(room.clear_face)
    footings = [s.z0_m for s in catlin_model_ro.solids
                if s.category == "footing" and Polygon(s.outline).intersects(ring.buffer(0.3))]
    assert low < min(footings)
    assert high > min(roof.ridge_z_m for roof in catlin_model_ro.roofs)
    shown = CutPlane(axis=cut.axis, station_m=cut.station)
    assert garage_cut(catlin_model_ro, [(shown, cut.crop)]) is None


def test_a_row_of_panels_moves_its_fills_with_its_lines() -> None:
    b = SceneBuilder(name="row", units="in")
    _Row(b, -50.0).add(Hatch(boundary=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), pattern="SOLID"))
    assert [y for _x, y in b.build().nodes[0].boundary] == [-50.0, -50.0, -49.0]
