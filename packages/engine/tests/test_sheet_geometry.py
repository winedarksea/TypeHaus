"""One frame for every page, and a review-stamp space nothing prints in."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.paper import ARCH_D, LEDGER
from typehaus.emit.draw.scene import Frame, Hatch, Polyline, Scene
from typehaus.emit.draw.sheet_geometry import (
    ReviewStamp,
    border_box,
    content_box,
    keep_out,
    set_review_stamp,
    stamp_box,
    table_box,
    title_box,
    viewport_box,
)
from typehaus.emit.draw.stamp_clear import clear_of

STAMP = ReviewStamp(5.0, 3.0, 5.0, 1.0)


def test_the_frame_on_24x36():
    assert border_box(ARCH_D) == (0.5, 0.5, 35.5, 23.5)
    assert title_box(ARCH_D) == (31.5, 0.5, 35.5, 23.5)
    assert content_box(ARCH_D) == pytest.approx((0.6, 0.6, 31.4, 23.4))


@pytest.mark.parametrize("size", [ARCH_D, ARCH_D[::-1], LEDGER])
def test_drawings_and_tables_share_the_content_box(size):
    x0, y0, x1, y1 = content_box(size)
    x, y, w, h = viewport_box(size)
    tx0, ty0, tx1, ty1 = table_box(size)
    assert (x, x + w, y + h) == pytest.approx((x0, x1, y1))
    assert (tx0, ty0, tx1) == (x0, y0, x1) and ty1 < y1 and y > y0
    assert x1 < title_box(size)[0]


def test_the_stamp_space_is_absent_until_a_set_asks():
    assert stamp_box(ARCH_D) is None
    with set_review_stamp(STAMP):
        assert stamp_box(ARCH_D) == (26.0, 1.0, 31.0, 4.0)
    assert keep_out(ARCH_D) is None


def _framed(*nodes, scale=0.25):
    scene = Scene(name="t", nodes=nodes)
    return scene, Frame(paper=ARCH_D, viewport=viewport_box(ARCH_D), center=(0.0, 0.0),
                        scale=scale, scale_label="x")


def _box(x0, y0, x1, y1):
    return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def test_a_drawing_slides_clear_at_its_own_scale():
    # 24" x 20" of paper, centred: its corner lands in the space, and 6.8" of width is spare.
    scene, frame = _framed(Hatch(boundary=_box(-576, -480, 576, 480), pattern="SOLID"))
    with set_review_stamp(STAMP):
        placed, clear = clear_of(scene, frame, keep_out(ARCH_D))
    assert clear and placed.scale == frame.scale
    right = placed.viewport[0] + placed.viewport[2] / 2 + (576 - placed.center[0]) / 48
    assert right <= 25.9 + 1e-6


def test_an_l_shaped_drawing_keeps_its_place_round_the_space():
    ell = ((-720, -500), (400, -500), (400, -200), (720, -200), (720, 500), (-720, 500))
    scene, frame = _framed(Polyline(points=ell, closed=True, layer="A-WALL"))
    with set_review_stamp(STAMP):
        placed, clear = clear_of(scene, frame, keep_out(ARCH_D))
    assert clear and placed.center == frame.center


def test_a_drawing_with_no_clear_position_says_so():
    lines = [Polyline(points=((-730, y), (730, y)), layer="A-WALL") for y in range(-530, 531, 20)]
    scene, frame = _framed(*lines)
    with set_review_stamp(STAMP):
        placed, clear = clear_of(scene, frame, keep_out(ARCH_D))
    assert not clear and placed.center == frame.center
