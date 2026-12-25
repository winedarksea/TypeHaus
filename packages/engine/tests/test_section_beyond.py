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


@pytest.mark.parametrize(("plates", "lines"), [
    ((100.0,), {1}),                                  # the figure slides clear of the one line
    (tuple(float(z) for z in range(5, 200, 5)), {1, 2}),    # nowhere clear: the lines open
])
def test_no_level_line_strikes_a_height_figure(plates, lines) -> None:
    """An eave plate halfway up a one-storey house stands at its height figure's middle."""
    from typehaus.emit.draw.annotate import dim_text_box as text_box
    from typehaus.emit.draw.scene import ArchDimension, Polyline, SceneBuilder
    from typehaus.emit.draw.section_levels import Rung, emit_ladder
    from typehaus.emit.draw.section_place import ClearPaper
    from typehaus.emit.draw.typography import feet_inches_8th

    b = SceneBuilder(name="ladder", units="in")
    ladder = [Rung(0.0, ("MAIN FLOOR",), chained=True),
              *(Rung(z, ("Top of eave plate",)) for z in plates),
              Rung(200.0, ("ROOF RIDGE",), chained=True)]
    emit_ladder(b, ClearPaper(0.5, ()), ladder, 0.0, lambda _z: -10.0)
    nodes = b.build().nodes
    figure = next(n for n in nodes if isinstance(n, ArchDimension))
    u0, z0, u1, z1 = text_box(figure.model_copy(update={"text": feet_inches_8th(200.0)}),
                              0.0, figure.text_along, 0.5)
    drawn = [n.points for n in nodes if isinstance(n, Polyline) and n.points[0][1] in plates]
    assert {sum(p[0][1] == z for p in drawn) for z in plates} == lines
    assert not [p for p in drawn if z0 < p[0][1] < z1
                and p[0][0] < u1 - 1e-6 and p[-1][0] > u0 + 1e-6]


def test_a_measured_dimension_reserves_the_room_its_printed_figure_takes() -> None:
    """Every layout pass boxes a dimension from the figure it prints, authored or measured."""
    from typehaus.emit.draw.annotate import dim_label
    from typehaus.emit.draw.annotate import dim_text_box as text_box
    from typehaus.emit.draw.scene import ArchDimension, NamedPoint

    ends = (NamedPoint(xy=(0.0, 0.0), name="W"), NamedPoint(xy=(24.0, 0.0), name="E"))
    measured = ArchDimension(ends=ends, p0=(0.0, 0.0), p1=(24.0, 0.0), offset=6.0)
    authored = measured.model_copy(update={"text": dim_label(measured)})
    assert text_box(measured, 6.0, 0.0, 1.0) == text_box(authored, 6.0, 0.0, 1.0)
