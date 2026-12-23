"""What a section draws past its cut: hidden by what is nearer, and never behind the cut."""

from __future__ import annotations

import pytest
from shapely.geometry import Polygon, box

from typehaus.emit.draw.section import build_section, center_section_view, section_plane
from typehaus.emit.draw.section_beyond import _visible, reach_of
from typehaus.emit.draw.section_beyond_parts import Seen
from typehaus.emit.draw.section_breaks import Shortened
from typehaus.emit.draw.section_callouts import _parallel
from typehaus.emit.draw.section_poche import present


def test_a_near_thing_hides_a_far_one():
    near = Seen(("near",), 1.0, [box(0, 0, 2, 2)], "column")
    far = Seen(("far",), 2.0, [box(1, 0, 3, 2)], "column")
    behind = Seen(("behind",), 3.0, [box(0.5, 0.5, 1.5, 1.5)], "column")
    seen = {part.key: lines for part, lines in
            _visible([behind, far, near], Polygon(), box(-9, -9, 9, 9))}
    assert set(seen) == {("near",), ("far",)}
    assert seen[("far",)].bounds[0] == pytest.approx(2.0, abs=0.01)


def test_nothing_beyond_runs_through_the_cut(catlin_model_ro):
    view = center_section_view(catlin_model_ro)
    plane = section_plane(view)
    _scene, cut = present(build_section(catlin_model_ro, view), catlin_model_ro, plane, None)
    assert cut.beyond.length > 100.0
    inside = cut.solid.buffer(-0.5)
    assert cut.beyond.intersection(inside).length < 1.0


def test_a_short_joint_detail_looks_at_nothing_past_its_cut():
    assert reach_of(((0.0, 0.0), (1.0, 1.0))) is None
    assert reach_of(((0.0, 0.0), (4.0, 6.0))) is not None


def test_a_shortened_wall_loses_only_its_band():
    short = Shortened(((20.0, 80.0),), 4.0)
    assert [short.z(z) for z in (0.0, 20.0, 80.0, 96.0)] == [0.0, 20.0, 24.0, 40.0]
    assert short.shape(box(0, 0, 5, 96)).bounds[3] == pytest.approx(40.0)


def test_an_eave_detail_does_not_point_at_a_rake():
    class Wall:
        def __init__(self, *axis):
            self.axis = axis

    eave = Wall((0.0, 0.0), (9.0, 0.0))
    assert _parallel(eave, Wall((9.0, 5.0), (0.0, 5.0)))
    assert not _parallel(eave, Wall((0.0, 0.0), (0.0, 5.0)))
