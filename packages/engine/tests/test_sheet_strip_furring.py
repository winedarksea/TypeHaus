"""A plywood-strip furring member is drawn and billed at its own size (the sauna liner)."""
from types import SimpleNamespace as NS

import pytest
from shapely.geometry import box

from typehaus.emit.draw.detail_layers import _tidy
from typehaus.library import ALL_MATERIALS
from typehaus.model.assembly import FramingSpec
from typehaus.model.enums import LayerFunction
from typehaus.quantities import inch
from typehaus.resolve.framing.furring import frame_wall_furring
from typehaus.resolve.model import ResolvedLayer, ResolvedWall
from typehaus.takeoff.ceiling_framing import _runs
from typehaus.takeoff.sheet_rips import rip_stock

_SPEC = FramingSpec(member="3.5x0.5 panel", direction="horizontal", laid="edge")


def test_strip_stands_three_and_a_half_tall_in_a_half_inch_band():
    ring = ((0, 0), (3, 0), (3, inch(.5).meters), (0, inch(.5).meters))
    layer = ResolvedLayer("strips", "struct-1-plywood", "furring", inch(.5).meters, ring)
    wall = ResolvedWall("w", "W", "main", "A", ((0, 0), (3, 0)), (layer,), 0, 2.4)
    assembly = NS(layers=(NS(name="strips", framing=_SPEC, function=layer.function),))
    plan = NS(library=NS(resolve_assembly=lambda _tag: assembly), by_tag=lambda _tag: None)
    assembly.layers[0].function = LayerFunction.FURRING
    members, findings = frame_wall_furring(plan, wall, [])
    assert not findings and members
    plywood = next(m for m in ALL_MATERIALS if m.tag == "struct-1-plywood")
    for member in members:
        assert member.material == plywood.tag
        assert member.z1_m - member.z0_m == pytest.approx(inch(3.5).meters)
        assert rip_stock(member.profile, plywood).width_in == 3.5


def test_ceiling_strips_lay_their_wide_face_on_the_ceiling():
    runs = _runs(box(0, 0, 2.0, 1.0), _SPEC)
    assert runs[0][0][0] == pytest.approx(inch(1.75).meters)


def test_a_strips_width_keeps_its_half_inch_beside_a_half_inch_thickness():
    assert _tidy('1/2" x 3 1/2" horizontal furring') == '1/2" x 3\u00a01/2" horizontal furring'
    assert _tidy('1/2" Acme 1/2" board') == '1/2" Acme board'
