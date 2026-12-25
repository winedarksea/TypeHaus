"""What the set's tables say: one numbered list of open items, no empty column, no machine words.

The tables are built, never drawn: the cheap path over every word they print.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

import pytest

from typehaus.emit.draw import open_items
from typehaus.emit.draw.foundation_notes import foundation_general_notes
from typehaus.emit.draw.open_item_register import count_line, numbered
from typehaus.emit.draw.open_items import DUE, OpenItem
from typehaus.emit.draw.open_items import TITLE as OPEN_ITEMS
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.table_facts import informative
from typehaus.emit.draw.sheet_bind import index_bound
from typehaus.emit.draw.sheets import build_sheet_index
from typehaus.emit.draw.view_index import set_view_index
from typehaus.jurisdictions.minnesota import MN_2020

REGISTER = "general.open_items"
#: What a program writes and a builder does not.
_MACHINE = {
    "a bad plural": r"sss\b|\b1 (?:coils|nails|screws|places|pieces|bolts|items|circuits)\b",
    "a placeholder": r"\((?:untyped|unnamed|none|n/a)\)|\[color\]",
    "a program's value": r"\b(?:True|False|nan|null)\b|\bNone[,)]|\bn/a\b",
    "code": r"\b[a-z]+_[a-z_]+\b|\w\(\)|[{}]|<[a-z]",
}
_UNNUMBERED = re.compile(r"\bnot stated\b|\bunknown\b|\btbd\b|\bprovisional\b|\bpending\b", re.I)


def row_cells(row: object) -> tuple[str, ...]:
    """A section row is one cell; a drawn cell has no words here."""
    return (row,) if isinstance(row, str) else row if isinstance(row, tuple) else ()


class _Set:
    """One house's full set: its tables' words by view, and its register."""

    def __init__(self, model, sheets) -> None:
        self.model, self.sheets = model, sheets
        self.index = next(i for sheet in sheets if (i := index_bound(sheet)))
        self.tables: dict[str, list] = {}
        with set_view_index(self.index):
            for view in (view for sheet in sheets for view in sheet.views):
                if view.blocks is not None:
                    self.tables[view.id] = list(view.blocks(model))
            self.notes = foundation_general_notes(model, MN_2020)

    def words(self) -> Iterator[tuple[str, str]]:
        yield from (("foundation notes", note) for note in self.notes)
        for view, blocks in self.tables.items():
            for block in blocks:
                yield view, block.title
                yield from ((view, note) for note in block.notes)
                for row in getattr(block, "rows", ()):
                    yield from ((view, cell) for cell in row_cells(row))


@pytest.fixture(scope="module")
def catlin_set(catlin_sheet_index, catlin_model_ro) -> _Set:
    return _Set(catlin_model_ro, catlin_sheet_index())


@pytest.fixture(scope="module")
def starter_set(starter_dir) -> _Set:
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model, _findings = resolve(load_plan(starter_dir).plan)
    return _Set(model, build_sheet_index(model))


@pytest.fixture(params=["catlin_set", "starter_set"])
def house(request) -> _Set:
    return request.getfixturevalue(request.param)


def test_the_tables_use_a_builders_words(house):
    tags = {e.tag for e in house.model.plan.all_elements() if re.search(r"[A-Z]-[A-Z]", e.tag)}
    said = [(view, why, text) for view, text in house.words() for why, bad in _MACHINE.items()
            if re.search(bad, text)]
    said += [(view, "a model tag", text) for view, text in house.words()
             if tags & set(re.findall(r"[\w-]+", text))]
    assert not said


def test_what_nobody_has_given_is_a_numbered_open_item(house):
    register = house.index.holds
    listed = {item.item.text for item in register.holds}
    loose = [(view, text) for view, text in house.words() if _UNNUMBERED.search(text)
             and text not in listed and not re.search(r"\bopen items? \d", text, re.I)]
    assert not loose
    numbers = [hold.number for hold in register.holds]
    assert numbers == list(range(1, len(numbers) + 1))
    cited = {(view, int(n)) for view, text in house.words() if view != REGISTER
             for found in re.findall(r"\bopen items? ([\d, and]+)", text, re.I)
             for n in re.findall(r"\d+", found)}
    assert cited and {n for _view, n in cited} <= set(numbers)
    # The SHEET column takes in every sheet that prints the number.
    assert not [(view, n) for view, n in cited if view not in register.holds[n - 1].views]
    assert all(register.places[n] for n in numbers)
    for view, blocks in house.tables.items():
        for table in (b for b in blocks if b.title == OPEN_ITEMS and view != REGISTER):
            for number, text, *_ in table.rows:
                assert register.holds[int(number) - 1].item.text == text


def test_the_permit_set_lists_its_own_items_first():
    found = [("schedule.paint", OpenItem("color", "Owner, before ordering")),
             ("schedule.panels", OpenItem("wire", "Electrician, before rough-in", key="wire")),
             ("plan.power", OpenItem("feeder", "Electrician", key="feeder")),
             ("site.plan", OpenItem("survey", "Land surveyor"))]
    permit = {"schedule.panels", "site.plan", "schedule.load"}
    cited = {"feeder": ["plan.power", "schedule.load"]}   # a permit sheet's cell names it
    full, ours = (numbered(found, permit, cited, full=every) for every in (True, False))
    assert [(h.number, h.item.text) for h in full.holds] == [
        (1, "feeder"), (2, "survey"), (3, "wire"), (4, "color")]
    assert ours.holds == full.holds[:3] and ours.elsewhere == 1


def test_items_of_one_row_print_as_one_under_all_their_names():
    def line(name, **said):
        return OpenItem(f"{name}. No answer yet.", "Designer", key=name, broad=True, row="code",
                        names=(name,), whole="No answer yet: {}.", **said)

    held = numbered([("general.cover", line("stairs")), ("general.cover", line("radon")),
                     ("general.cover", line("guards")),
                     ("foundation.plan", OpenItem("Radon: no vent.", "Designer", key="radon"))],
                    cited={"guards": ["plan.main"]})
    assert [h.item.text for h in held.holds] == ["No answer yet: stairs, guards.",
                                                 "Radon: no vent."]
    assert held.find("guards") is held.find("stairs")
    assert held.find("guards").views == ("general.cover", "plan.main")


def test_due_says_one_of_five_things():
    """The constructor holds it, so a mistyped phrase fails where the sheet is built."""
    assert len(DUE) == 5
    assert OpenItem("x", "Engineer, before the pour").due == "Before the pour"
    with pytest.raises(ValueError, match="open item due"):
        OpenItem("x", "Engineer, before lunch")
    # A hold no test house prints would raise in someone's `haus print`, so read them all.
    # A task page's "Phase: ..., before siding" says when its job is, not who closes what.
    said = {f"Before {due}" for path in Path(open_items.__file__).parent.rglob("*.py")
            for due in re.findall(r'"(?!Phase: )[^"\n]*[A-Za-z], before ([a-z -]+)"[,)}]',
                                  path.read_text())}
    assert said and said <= set(DUE)


def test_the_cover_counts_what_the_register_lists(house):
    with set_view_index(house.index):
        counted = int(count_line().split()[0])
    rows = [row for block in house.tables[REGISTER] for row in getattr(block, "rows", ())
            if not isinstance(row, str)]
    held = house.index.holds.holds
    assert len(rows) == len(held)   # the full set's register adds its own sheets' items last
    assert counted == sum(hold.permit for hold in held)


def test_a_column_or_row_that_says_nothing_is_not_printed():
    table = informative(ScheduleTable("T", ("MARK", "SIZE", "RAIL", "CHECKED BY"), (
        "MAIN FLOOR", ("A", "2x4", "—", ""), "UPPER FLOOR", ("B", "—", "—", ""))))
    assert table.columns == ("MARK", "SIZE", "CHECKED BY")   # a blank column is a place to write
    assert table.rows == ("MAIN FLOOR", ("A", "2x4", ""))
    bare = ScheduleTable("T", ("MARK", "SIZE"), (("A", "—"),))
    assert informative(bare) is bare
