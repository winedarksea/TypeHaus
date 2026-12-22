"""The printed A-1xx plan: catlin's main floor at 3/8", broken once, nothing lettered over."""

from __future__ import annotations

from itertools import combinations

from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.floorplan_sheet import floorplan_sheet
from typehaus.emit.draw.scene import Text
from typehaus.emit.draw.schedules.tables import fold
from typehaus.emit.draw.sheet_writer import ARCH_D, set_paper

_STYLE = {style[1]: style for style in (NAME, TAG, NOTE)}


def test_the_main_floor_prints_at_three_eighths_with_clear_lettering(catlin_model_ro) -> None:
    with set_paper(ARCH_D):
        scene = floorplan_sheet("main")(catlin_model_ro)
    assert scene.frame is not None and scene.frame.scale == 0.375
    texts = [n for n in scene.nodes if isinstance(n, Text)]
    said = {t.content for t in texts}
    assert {"HOUSE", "GARAGE", "MATCH LINE: SEE GARAGE PART", "UTILITY CLOSET", "ESCAPE"} <= said
    assert not any(word in t for t in said for word in ("TIER", "RM-", "W-M-"))
    canvas, slack = Canvas(scene.frame.scale), 0.04 * 12.0 / scene.frame.scale
    boxes = [(t.content, canvas.extent(t.anchor, t.content, _STYLE[t.height_pt], t.align,
                                       t.rotation)) for t in texts]
    over = [(a, b) for (a, p), (b, q) in combinations(boxes, 2)
            if min(p[2], q[2]) - max(p[0], q[0]) > slack
            and min(p[3], q[3]) - max(p[1], q[1]) > slack]
    assert not over


def test_a_no_break_space_holds_a_size_together() -> None:
    assert fold("2'-8\u00a01/4\" wide", 0.5) == ["2'-8\u00a01/4\"", "wide"]
