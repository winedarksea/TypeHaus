"""A sill piece too short for two anchors is one board with the plate in line with it."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.hardware.plan_geometry import centerline_endpoints
from typehaus.resolve.model import ResolvedConstructionReturn
from typehaus.resolve.sill_join import join_short_pieces

_IN = 0.0254
_CATEGORY = CONFIG.sill_plate_takeoff_category


class _Model(SimpleNamespace):
    def wall(self, tag):
        return next((w for w in self.walls if w.tag == tag), None)


def _model(*sills, partitions=()):
    walls = [SimpleNamespace(tag=t, is_foundation=False, layers=(), members=(),
                             frame_base_z_m=9.0) for t in ("A", "B", "C")]
    plan = SimpleNamespace(
        all_elements=lambda: [SimpleNamespace(bearing_refs=[w.tag for w in walls
                                                            if w.tag not in partitions])],
        by_tag=lambda tag: None)
    return _Model(plan=plan, walls=walls, construction_returns=list(sills))


def _sill(wall: str, x0: float, x1: float, y: float = 0.0, width: float = 5.5):
    ring = [(x0, y - width / 2), (x1, y - width / 2), (x1, y + width / 2), (x0, y + width / 2)]
    return ResolvedConstructionReturn(
        uid=f"CR-{wall}-{x0:g}", tag="CR-SILL", storey="b", kind="bearing_plate",
        applies_to="wall:framed_on_concrete", takeoff_category=_CATEGORY, material_ref="pt-syp",
        element_tags=("SLAB", wall), outline=tuple((x * _IN, yy * _IN) for x, yy in ring),
        z0_m=0.0, z1_m=0.0381, thickness_m=width * _IN, length_m=abs(x1 - x0) * _IN, lap_m=0.0381)


@pytest.mark.parametrize("host, short, run", [
    ((0, 60), (60, 67), (0, 67)),    # past the host's far end
    ((67, 7), (7, 0), (0, 67)),      # and drawn the other way
    ((7, 67), (0, 7), (0, 67)),      # before its near end
])
def test_a_short_piece_joins_the_plate_in_line(host, short, run):
    sills = [_sill("A", *host), _sill("B", *short)]
    (board,) = join_short_pieces(_model(), sills)
    assert board.length_m == pytest.approx(67 * _IN)
    assert board.element_tags == ("SLAB", "A", "B")
    ends = sorted(p[0] / _IN for p in centerline_endpoints(list(board.outline)))
    assert ends == pytest.approx(run)


@pytest.mark.parametrize("host", [
    _sill("A", 0, 60, y=1.0),        # out of line
    _sill("A", 0, 60, width=3.5),    # another stock
    _sill("A", 0, 57),               # a gap (a door) between
])
def test_a_short_piece_with_no_plate_in_line_stays_and_fails(host):
    from typehaus.checks.code.mn_residential.foundation_protection import foundation_anchorage

    model = _model()
    model.construction_returns = join_short_pieces(model, [host, _sill("B", 60, 67)])
    assert len(model.construction_returns) == 2
    (finding,) = foundation_anchorage(SimpleNamespace(model=model))
    assert finding.result.name == "FAIL" and "B" in finding.element_tags


def test_a_pinned_partition_neither_joins_nor_is_joined_to():
    sills = [_sill("A", 0, 60), _sill("B", 60, 67), _sill("C", 67, 120)]
    assert len(join_short_pieces(_model(partitions=("B",)), sills)) == 3
    boards = join_short_pieces(_model(partitions=("C",)), sills)
    assert [b.element_tags for b in boards] == [("SLAB", "A", "B"), ("SLAB", "C")]
