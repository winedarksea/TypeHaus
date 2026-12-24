"""The field and packet covers count and number open items as the 24x36 cover does."""

from __future__ import annotations

from functools import partial
from types import SimpleNamespace

from typehaus.emit.draw.cover_sheets import CoverPlan
from typehaus.emit.draw.field import write
from typehaus.emit.draw.issue_status import OpenItems
from typehaus.emit.draw.open_item_register import VIEW, numbered
from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.schedules.cover import _seal_lines
from typehaus.emit.draw.sheet_bind import bound
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.view_index import ViewIndex, ViewRef, set_view_index


def test_the_field_cover_counts_and_numbers_the_register(monkeypatch):
    def item(text: str, due: str) -> tuple[str, OpenItem]:
        return ("v", OpenItem(text, "Owner", due=due))

    # One is due later than the rest, and one is on no sheet of the permit set.
    held = numbered([item("Seal", "Before permit"), item("Survey", "Before permit"),
                     item("Unlisted", "Before framing"),
                     ("other", OpenItem("Full set only", "Owner"))],
                    permit={"v"})
    index = ViewIndex(refs={VIEW: ViewRef("1", "G-006")}, holds=held)
    plan = CoverPlan(
        name="House", address="", survey=("SURVEY PENDING", ""),
        items=OpenItems(to_seal=("Seal",), other=("Survey",)),
        engineering="ENGINEERING NOT SEALED", register="", trusses=(), deferral_rule="",
        blocks=(), facing="", caption="", elevation_sheet="")
    spec = bound(SheetSpec("G-001", "Cover sheet", page=partial(print, plan=plan)), index)

    # The blocks themselves, before any page wraps their words.
    monkeypatch.setattr(write, "plan_sheet", lambda number, title, content: SimpleNamespace(
        pages=(), content=content))
    sheet = write.plan_cover(spec, (), [])
    said = [line for block in sheet.content.blocks for line in getattr(block, "notes", ())]

    total = sum(hold.permit for hold in held.holds)
    assert total == 3
    assert f"{total} open items · {held.counts()[0]} due before permit · See G-006" in said
    for name in ("Seal", "Survey"):
        assert f"{held.find(name).number}. {name}" in said
    with set_view_index(index):
        big = _seal_lines(plan)
    assert big[-1] == "1 ENGINEERING ITEM OPEN, 2 OTHER ITEMS OPEN"
    assert all(line in said for line in big)
