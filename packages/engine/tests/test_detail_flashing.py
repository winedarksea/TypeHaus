"""What a detail tells a crew: which piece a label is on, and what goes on before what."""

from __future__ import annotations

from shapely.geometry import Point, box

from typehaus.emit.draw.callouts import detail_pages
from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_flashing import flashing_steps, opening_of
from typehaus.emit.draw.detail_jamb import PART, setting
from typehaus.emit.draw.detail_visible import visible
from typehaus.emit.draw.scene import Polyline


def _piece(tag: str, *bounds: float) -> Polyline:
    return Polyline(points=tuple(box(*bounds).exterior.coords)[:-1], layer="S-FRAM",
                    closed=True, tag=tag)


def test_a_label_is_on_the_part_of_its_layer_no_other_piece_covers():
    batt = Callout(text="batt", shape=box(0, 0, 5, 40), own=r"stud-")
    plate, stud = _piece("plate-top-1", 0, 30, 5, 40), _piece("stud-1", 0, 0, 5, 5)
    left = visible([batt], [plate, stud])[0].shape
    assert not left.contains(Point(2, 35)) and left.contains(Point(2, 2))
    assert visible([batt], [_piece("header-1", -5, -5, 9, 45)]) == []


def test_each_way_a_window_is_set_has_one_jamb_and_its_order_laps_low_before_high(
        catlin_model_ro):
    model = catlin_model_ro
    cells = [item for page in detail_pages(model) for _cell, item in page.cells
             if getattr(item, "condition", None) is not None]
    here = [(item, found) for item in cells if (found := opening_of(model, item))]
    ways = {setting(model, *found) for _item, found in here} - {None}
    jambs = [setting(model, *found) for item, found in here if item.part == PART]
    assert ways and sorted(jambs, key=str) == sorted(ways, key=str)
    for _item, (wall, opening) in here:
        keys = [step.key for step in flashing_steps(model, wall, opening)]
        if "head" in keys:
            assert keys.index("membrane") < keys.index("unit") < keys.index("head")
        if "pan" in keys:
            assert keys.index("pan") < keys.index("unit")
