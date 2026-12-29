"""The printed A-1xx plan: catlin's main floor at 3/8", a sheet each side of the match line."""

from __future__ import annotations

from dataclasses import replace
from itertools import combinations

import pytest

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.part import storey_views
from typehaus.emit.draw.floorplan_sheet import floorplan_sheet
from typehaus.emit.draw.scene import Text
from typehaus.emit.draw.schedules.tables import fold
from typehaus.emit.draw.sheet_writer import ARCH_D, set_paper

_STYLE = {style[1]: style for style in (NAME, TAG, NOTE)}


@pytest.mark.slow
@pytest.mark.parametrize("half, says, never", [
    (0, {"MATCH LINE", "GARAGE, NORTH: SEE A-102.1", "KEY PLAN", "UTILITY CLOSET", "ESCAPE"},
     "D3"),
    (1, {"MATCH LINE", "HOUSE, SOUTH: SEE A-102", "KEY PLAN", "D3"}, "UTILITY CLOSET")])
def test_each_side_of_the_match_line_prints_at_three_eighths_with_clear_lettering(
        catlin_model_ro, half, says, never) -> None:
    views = storey_views(model_at_level(catlin_model_ro, "main"), "main", ARCH_D)
    assert [view.id for view in views] == ["plan.main", "plan.main.garage"]
    with set_paper(ARCH_D):
        scene = floorplan_sheet("main", views[half])(catlin_model_ro)
    assert scene.frame is not None and scene.frame.scale == 0.375
    texts = [n for n in scene.nodes if isinstance(n, Text)]
    said = {t.content for t in texts}
    assert says <= said and never not in said
    assert not any(word in t for t in said for word in ("TIER", "RM-", "W-M-"))
    canvas, slack = Canvas(scene.frame.scale), 0.04 * 12.0 / scene.frame.scale
    boxes = [(t.content, canvas.extent(t.anchor, t.content, _STYLE[t.height_pt], t.align,
                                       t.rotation)) for t in texts]
    over = [(a, b) for (a, p), (b, q) in combinations(boxes, 2)
            if min(p[2], q[2]) - max(p[0], q[0]) > slack
            and min(p[3], q[3]) - max(p[1], q[1]) > slack]
    assert not over


def test_a_storey_with_no_room_past_the_line_takes_one_sheet(catlin_model_ro) -> None:
    level = model_at_level(catlin_model_ro, "basement")
    view, = storey_views(level, "basement", ARCH_D)
    assert (view.half, view.beyond, view.beyond_view) == ("S", "GARAGE FOUNDATION", "")
    assert not storey_views(model_at_level(catlin_model_ro, "second"), "second", ARCH_D)[0].half


def test_a_garage_to_the_south_leaves_the_house_its_number(catlin_model_ro) -> None:
    def over(ring):
        return [(x, -y) for x, y in ring]

    level = model_at_level(catlin_model_ro, "main")
    turned = replace(
        level,
        walls=[replace(w, axis=tuple(over(w.axis)), layers=[
            replace(layer, polygon=over(layer.polygon)) for layer in w.layers])
            for w in level.walls],
        rooms=[replace(r, clear_face=over(r.clear_face)) for r in level.rooms])
    views = storey_views(turned, "main", ARCH_D)
    assert [(v.id, v.name, v.half) for v in views] == [
        ("plan.main", "HOUSE", "N"), ("plan.main.garage", "GARAGE", "S")]


def test_an_inside_door_is_set_out_from_the_studs_beside_it(catlin_model_ro) -> None:
    """D23: its rough opening starts 2 1/4" off the studs north of it, and the sheet says so."""
    from typehaus.emit.draw.floor_sheet.jambs import jambs

    model = model_at_level(catlin_model_ro, "main")
    jamb = next(j for j in jambs(model, "main", ()) if j.opening.tag == "D-M-BATH1")
    assert jamb.distance == 2.25 and not jamb.ends_wall
    view = storey_views(model, "main", ARCH_D)[0]
    with set_paper(ARCH_D):
        scene = floorplan_sheet("main", view)(catlin_model_ro)
    at = jamb.point((jamb.edge + jamb.face) / 2.0)
    # D21a's string is at the same corner, so each says which door it is.
    texts = {n.content for n in scene.nodes if isinstance(n, Text)}
    assert 'D21a: 4"' in texts
    # Too short for a string beside that one: words on a line, which name what it is off.
    near = [n for n in scene.nodes if isinstance(n, Text) and n.content == 'D23: RO 2 1/4"'
            and abs(n.anchor[0] - at[0]) + abs(n.anchor[1] - at[1]) < 96.0]
    assert near and "OFF THE STUDS" in texts


def test_a_no_break_space_holds_a_size_together() -> None:
    assert fold("2'-8\u00a01/4\" wide", 0.5) == ["2'-8\u00a01/4\"", "wide"]
