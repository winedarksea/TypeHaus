"""The site edition's task pages: each door and window on exactly one, saying what its schedule
row says."""

from __future__ import annotations

from collections import Counter

from _box_house import box_house

from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tasks.crop import window
from typehaus.emit.draw.field.tasks.marked import named
from typehaus.emit.draw.field.write import index_of, plan_task_pages
from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.scene import Frame, Polyline, Scene, Text
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.sheets import build_sheet_index
from typehaus.emit.draw.view_index import set_view_index
from typehaus.resolve import resolve
from typehaus.source import load_plan


def _rows(table: ScheduleTable, columns: set[str]) -> Counter:
    """How many units each line of ``table`` is for, by its cells under ``columns``."""
    out: Counter = Counter()
    for row in table.rows:
        said = dict(zip(table.columns, row, strict=True))
        out[tuple((c, said[c]) for c in sorted(columns))] += int(said.get("QTY", 1))
    return out


def test_every_opening_is_on_one_page_with_its_schedule_row(tmp_path):
    model, _report = resolve(load_plan(box_house(tmp_path / "box")).plan)
    index = build_sheet_index(model, paper=ARCH_D, sets="full")
    tasks = plan_task_pages(index, model, None, {})
    assert "openings" in {trade for task in tasks for trade in task.trades}
    shown = [piece.block for task in tasks for page in task.pages for piece in page.pieces]
    for view, title in (("schedule.windows", "WINDOWS"), ("schedule.doors", "DOORS")):
        tables = [b for b in shown if isinstance(b, ScheduleTable) and b.title == title]
        spec, blocks_of = next((s, v.blocks) for s in index for v in s.views if v.id == view)
        with set_view_index(index_of(spec)):   # open items under the set's own numbers
            blocks = blocks_of(model)
        schedule = next(b for b in blocks if isinstance(b, ScheduleTable)
                        and "ROUGH OPENING" in b.columns)
        common = set(schedule.columns).intersection(*(t.columns for t in tables)) - {"QTY"}
        assert {"MARK", "ROUGH OPENING", "SILL ABOVE\u00a0SLAB"} <= common
        assert sum((_rows(t, common) for t in tables), Counter()) == _rows(schedule, common)


def test_a_one_letter_mark_is_no_article_and_a_number_no_size():
    known = {"A", "C", "1", "2", "3", "F1", "F2", "F3"}
    assert named("A 48-inch minimum panel, 3 ft from the end", known) == set()
    assert named("Lines 2, 3 and C also carry the canopy roof", known) == {"2", "3", "C"}
    assert named("1, 2", known) == {"1", "2"}
    assert named("Bear footings F1 to F3 on 2 ft of stone", known) == {"F1", "F2", "F3"}


def test_a_string_cut_by_the_crop_prints_no_figure_and_no_ticks():
    def line(*points):
        return Polyline(points=points, layer="A-ANNO-DIMS")

    def said(right: float) -> tuple[set[str], int]:
        part = window(plan, (-1.0, -1.0, right, 1.0)).scene.nodes
        return ({n.content for n in part if isinstance(n, Text)},
                sum(isinstance(n, Polyline) and len(n.points) == 2 for n in part))

    # 10'-0", then a 2" span lettered beside itself, then 5'-0"
    ticks = [line((x - 3, -3), (x + 3, 3)) for x in (0, 120, 122, 182)]
    figures = [Text(anchor=(x, 4), content=text, layer="A-ANNO-DIMS")
               for x, text in ((60, "10'-0\""), (128, '2"'), (152, "5'-0\""))]
    frame = Frame(paper=(17, 11), viewport=(0, 0, 16, 10), center=(0, 0), scale=0.25,
                  scale_label='1/4" = 1\'-0"')
    plan = Drawing("plan", Scene(name="plan", nodes=(*ticks, *figures)), frame)
    assert said(5.0) == ({"10'-0\"", '2"', "5'-0\""}, 4)
    assert said(3.0) == ({"10'-0\""}, 3)      # the 2" read only beside the 5'-0"
    assert said(1.0) == (set(), 0)
