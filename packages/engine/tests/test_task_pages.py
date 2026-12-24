"""The site edition's task pages: each door and window on exactly one, saying what its schedule
row says."""

from __future__ import annotations

from collections import Counter
from types import SimpleNamespace

import pytest
from _box_house import box_house

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tasks.crop import window
from typehaus.emit.draw.field.tasks.details import DetailBook
from typehaus.emit.draw.field.tasks.joint_pages import joint_tasks
from typehaus.emit.draw.field.tasks.marked import named
from typehaus.emit.draw.field.write import index_of, on_page, plan_task_pages
from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.scene import Frame, Polyline, Scene, Text
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleTable
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.sheets import build_sheet_index
from typehaus.emit.draw.view_caption import Caption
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


def _foundation(view: str, mark: str) -> Drawing:
    """A 30' x 20' footing plan with one detail bubbled on it."""
    outline = Polyline(points=((0, 0), (360, 0), (360, 240), (0, 240)), layer="S-FNDN",
                       closed=True)
    words = [Text(anchor=(180, 130), content="1", layer="A-ANNO-REFR"),
             Text(anchor=(180, 115), content="A-520", layer="A-ANNO-REFR"),
             Text(anchor=(150, 90), content=mark, layer="S-ANNO")]
    frame = Frame(paper=(36, 24), viewport=(0, 0, 34, 22), center=(180, 120), scale=0.25,
                  scale_label='1/4" = 1\'-0"')
    return Drawing(view, Scene(name=view, nodes=(outline, *words)), frame,
                   Caption("1", "Plan", frame.scale_label, frame.scale))


def test_a_foundation_task_is_once_and_cites_its_continuation_sheet():
    def sheet(number: str, title: str, view: str) -> SheetSpec:
        return SheetSpec(number, title, views=(SheetView(view, title),))

    def content(view: str, mark: str) -> Content:
        return Content(drawings=(_foundation(view, mark),), blocks=(ScheduleTable(
            "FOOTINGS", ("MARK", "SIZE"), ((mark, "16 in"),)),))

    house, garage = "foundation.plan", "foundation.plan.garage"
    sheets = [sheet("S-100", "Foundation plan", house),
              sheet("S-100.1", "Foundation plan schedules", house),
              sheet("S-105", "Garage foundation plan", garage)]
    contents = {"S-100": content(house, "F1"), "S-100.1": content(house, "F1"),
                "S-105": content(garage, "F2")}
    detail = _foundation("detail", "X")
    book = SimpleNamespace(sizes=lambda _ref: (detail,), keyed=lambda _ends: [],
                           cited=lambda _ends: [])
    with on_page(None):
        tasks = list(joint_tasks(sheets, contents, book))
    assert [(t.title, t.parents, t.covers) for t in tasks] == [
        ("Foundation: plan", ("S-100", "S-100.1", "A-520"), "F1"),
        ("Garage foundation: plan", ("S-105", "A-520"), "F2")]
    notes = [piece.block for page in tasks[0].pages for piece in page.pieces
             if piece.block.title == "NOTES"]
    assert notes[0].notes[-1].endswith("are on S-100 and S-100.1.")


@pytest.mark.parametrize("here, said", [
    (("N3", "N7"), ('W2 2 15/16" \u00b7 W3 3 11/16"', '  5/A-570 and 6/A-570 draw W1, 2 15/16".')),
    (("N7",), ('W3 3 11/16"', '  5/A-570 and 6/A-570 draw W1, 2 15/16".')),
    (("N3",), ()),       # as drawn
    (("OPEN",), ()),     # no depth stated
])
def test_frame_depths_unlike_the_one_drawn_lead_their_own_block(monkeypatch, here, said):
    from typehaus.emit.draw.detail_components import opening_cover
    from typehaus.emit.draw.field.tasks import details

    depths = {"DRAWN": '2 15/16"', "N3": '2 15/16"', "N7": '3 11/16"', "OPEN": ""}
    marks = {"DRAWN": "W1", "N3": "W2", "N7": "W3", "OPEN": "W4"}
    for module in (details, opening_cover):
        monkeypatch.setattr(module, "opening_type_marks", lambda _model: marks)
        monkeypatch.setattr(module, "frame_depth_text", lambda _model, o: depths[o.tag])
    openings = [SimpleNamespace(tag=tag) for tag in here]
    book = SimpleNamespace(model=None, of=lambda _ref: SimpleNamespace(tag="DRAWN"))
    found = DetailBook.frames(book, {"5/A-570": openings, "6/A-570": openings})
    assert found == ([NoteBlock("FRAME DEPTH HERE", said, numbered=False)] if said else [])
