"""11x17 field pages: the cuts cover the drawing, the lettering holds, the pages stay few."""

from __future__ import annotations

import pytest
from shapely import box
from shapely.ops import unary_union

from typehaus.emit.draw.field import tiles
from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.pages import plan_sheet
from typehaus.emit.draw.field.strip import STRIP_IN
from typehaus.emit.draw.field.tiles import OVERLAP_IN, RIGHT, beside, cuts, inside, tilings
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.scene import Frame, Polyline, Scene, Text
from typehaus.emit.draw.sheet_geometry import border_box, content_box, set_title_strip

ROOM = (15.0, 8.5)


@pytest.mark.parametrize("ink", [(0, 0, 14, 8), (-3, 2, 25, 9), (1, 1, 34.3, 22.7)])
def test_the_cuts_cover_the_drawing(ink):
    tiles = tilings(ink, ROOM, [], lambda rect: rect)[0]
    cores = [box(*one.core) for one in tiles]
    assert unary_union(cores).symmetric_difference(box(*ink)).area < 1e-6
    assert sum(core.area for core in cores) == pytest.approx(box(*ink).area)
    for one in tiles:
        assert one.window[2] - one.window[0] <= ROOM[0] + 1e-6
        assert one.window[3] - one.window[1] <= ROOM[1] + 1e-6
    for left in tiles:
        for i in beside(left, tiles, RIGHT):
            assert left.window[2] - tiles[i].window[0] == pytest.approx(2 * OVERLAP_IN)


def test_a_cut_moves_off_a_room_name():
    name = (9.0, 11.0, 6.0)
    (at,) = cuts(0.0, 20.0, ROOM[0], [name])
    assert not name[0] < at < name[1]


def test_a_cut_that_only_just_fits_is_found():
    side = tiles.OVERLAP_IN + tiles.LANE_IN
    length = 2 * (7.97 - side) - 0.005
    (at,) = cuts(0.0, length, 7.97, [])
    assert max(at, length - at) <= 7.97 - side + 1e-6


def _drawing(wide_ft: float, deep_ft: float) -> Drawing:
    w, d = wide_ft * 12.0, deep_ft * 12.0
    outline = Polyline(points=((0, 0), (w, 0), (w, d), (0, d)), layer="A-WALL", closed=True)
    names = [Text(anchor=(w * i / 5, d * j / 5), content=f"ROOM {i}{j}", layer="A-ANNO",
                  height_pt=9.0, align="center") for i in range(1, 5) for j in range(1, 5)]
    frame = Frame(paper=(36, 24), viewport=(0, 0, 34, 22), center=(w / 2, d / 2), scale=0.25,
                  scale_label='1/4" = 1\'-0"')
    return Drawing("plan", Scene(name="plan", nodes=(outline, *names)), frame)


def test_field_pages_letter_every_name_whole_on_few_pages():
    drawing = _drawing(100.0, 60.0)     # 25 x 15 in
    with set_title_strip(STRIP_IN):
        sheet = plan_sheet("A-101", "Floor plan", Content(drawings=(drawing,)))
        x0, y0, x1, y1 = content_box(LEDGER)
    assert y0 >= border_box(LEDGER)[1] + STRIP_IN
    assert 2 <= len(sheet.pages) <= 4
    assert sheet.label(1) == f"A-101 - 2 of {len(sheet.pages)}"
    assert drawing.smallest_pt() >= 8.99
    windows = [page.part[1][page.part[2]].window for page in sheet.pages]
    for letters, _weight in drawing.letters.values():
        assert any(inside(letters, window) for window in windows)
    assert all(w[2] - w[0] <= x1 - x0 and w[3] - w[1] <= y1 - y0 for w in windows)


def test_a_drawing_that_fits_is_one_whole_page():
    with set_title_strip(STRIP_IN):
        sheet = plan_sheet("A-101", "Floor plan", Content(drawings=(_drawing(40.0, 28.0),)))
    assert len(sheet.pages) == 1 and sheet.pages[0].drawings


def _plan(*nodes) -> list:
    frame = Frame(paper=(36, 24), viewport=(0, 0, 34, 22), center=(0, 0), scale=0.25,
                  scale_label='1/4" = 1\'-0"')
    with set_title_strip(STRIP_IN):
        sheet = plan_sheet("P-101", "Plan", Content(drawings=(
            Drawing("plan", Scene(name="plan", nodes=nodes), frame),)))
    return [page.part[1][page.part[2]] for page in sheet.pages if page.part]


def _box(x0: float, y0: float, x1: float, y1: float, layer: str) -> Polyline:
    return Polyline(points=((x0, y0), (x1, y0), (x1, y1), (x0, y1)), layer=layer, closed=True)


def test_a_page_of_background_alone_is_left_out_unless_it_letters_something():
    house, garage = _box(0, 0, 720, 336, "A-WALL"), _box(720, 0, 1400, 336, "S-WALL-CNTX")
    figure = Text(anchor=(1200, 100), content="24'-0\"", layer="A-ANNO-DIMS", height_pt=10.0)
    assert len(_plan(house, garage, figure)) == 2
    assert len(_plan(house, garage)) == 1


def test_a_narrow_part_under_a_wide_one_is_one_page():
    wide, narrow = _box(0, 0, 1300, 400, "A-WALL"), _box(500, -400, 800, 0, "A-WALL")
    names = [Text(anchor=(x, y), content="ROOM", layer="A-ANNO", height_pt=9.0)
             for x, y in ((300, 200), (900, 200), (650, -200))]
    pages = _plan(wide, narrow, *names)
    assert len(pages) == 3
    assert pages[2].core[2] - pages[2].core[0] < 7.0
