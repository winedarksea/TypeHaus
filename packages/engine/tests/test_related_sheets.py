"""The title strip's related sheets: what each kind of sheet leads to, only what prints."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.emit.draw import related_sheets, title_block
from typehaus.emit.draw.pdf_navigation import collect_links
from typehaus.emit.draw.save_sheet import sheet_texts
from typehaus.emit.draw.view_index import ViewIndex, ViewRef, set_view_index

SHEETS = {
    "G-001": ("Cover sheet", ["general.cover"]), "G-002": ("Notes", ["general.notes"]),
    "S-100": ("Foundation plan", ["foundation.plan"]),
    "S-100.1": ("Garage foundation plan", ["foundation.plan.garage"]),
    "S-101": ("Upper floor framing plan", ["framing.upper"]),
    "S-102": ("Roof framing plan", ["roof_framing.main"]),
    "S-103": ("Braced wall plans", ["bracing.main", "bracing.upper"]),
    "A-101": ("Main floor plan", ["plan.main"]), "A-102": ("Upper floor plan", ["plan.upper"]),
    "A-201": ("North and south elevations", ["elevation.north", "elevation.south"]),
    "A-301": ("Building section", ["section.center"]),
    "A-401": ("Enlarged bath plan", ["enlarged.bath.BATH"]),
    "A-501": ("Ridge detail", ["detail.D-RIDGE"]), "A-502": ("Bench detail", ["detail.D-BENCH"]),
    "A-520": ("Wall to foundation details", ["detail.wall_foundation:A|B"]),
    "A-601": ("Door schedule", ["schedule.doors"]),
    "A-602": ("Window schedule", ["schedule.windows"]),
}


@pytest.fixture
def model(monkeypatch):
    monkeypatch.setattr(related_sheets, "_callers",
                        lambda _m, _i: {"detail.wall_foundation:A|B": ("A-301",)})
    storey = SimpleNamespace(tag="upper")
    index = ViewIndex(refs={view: ViewRef("1", number) for number, (_t, views) in SHEETS.items()
                            for view in views},
                      titles={number: title for number, (title, _v) in SHEETS.items()})
    with set_view_index(index):
        yield SimpleNamespace(
            rooms=[SimpleNamespace(tag="BATH", storey="upper")],
            plan=SimpleNamespace(
                levels=lambda: [(storey, (storey,))], elements_of_kind=lambda _kind: [
                    SimpleNamespace(tag="D-RIDGE", condition_key=None, notes_key="roof_ridge:R"),
                    SimpleNamespace(tag="D-BENCH", condition_key=None, notes_key=None)],
                project=SimpleNamespace(name="A house", number="7")))


def _rows(model, number):
    return {row.title: row.sheets for row in related_sheets.related_rows(model, number)}


def test_a_floor_plan_leads_to_its_own_framing_rooms_and_openings(model):
    upper = _rows(model, "A-102")
    assert upper["Upper floor framing plan"] == ("S-101",)
    assert upper["Enlarged bath plan"] == ("A-401",)
    assert upper["Door and window schedules"] == ("A-601", "A-602")
    main = _rows(model, "A-101")      # no floor framed under it, no room enlarged on it
    assert main["Foundation plan"] == ("S-100",) and "Enlarged bath plan" not in main


def test_a_detail_leads_to_its_caller_and_a_schedule_to_the_plans(model):
    assert _rows(model, "A-520")["Building section"] == ("A-301",)
    assert _rows(model, "A-301")["Wall to foundation details"] == ("A-520",)
    assert _rows(model, "A-602")["Floor plans"] == ("A-101", "A-102")


def test_a_detail_the_house_drew_leads_only_where_its_condition_says(model):
    assert set(_rows(model, "A-502")) == {"Building section", "Sheet index, general notes"}
    ridge = _rows(model, "A-501")
    assert ridge["Roof framing plan"] == ("S-102",) and "Foundation plan" not in ridge


def test_each_floor_on_a_bracing_sheet_leads_to_what_holds_it_up(model):
    rows = _rows(model, "S-103")
    assert rows["Upper floor framing plan"] == ("S-101",)
    assert rows["Foundation plan"] == ("S-100",), "not the garage's"


def test_every_sheet_lists_others_once_and_a_continuation_its_first_page(model):
    for number in SHEETS:
        listed = [s for sheets in _rows(model, number).values() for s in sheets]
        assert number not in listed and len(listed) == len(set(listed))
        assert set(listed) <= set(SHEETS)
    assert _rows(model, "A-601.1")["Door schedule"] == ("A-601",)


def test_the_strip_links_what_it_lists_and_names_the_project_once(model):
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(36.0, 24.0))
    try:
        with collect_links() as links, title_block.set_issue_id("ab12-3"):
            title_block._draw_chrome(fig, model, "A-102", "Upper floor plan", "x", (36.0, 24.0))
        said = [t.get_text() for t in fig.axes[0].texts]
        read = sheet_texts(fig)
    finally:
        plt.close(fig)
    assert {link.target for link in links} >= {"S-101", "A-401", "A-601", "A-602", "G-001"}
    assert said.count("A house") == 1 and "ab12-3" in said
    assert "S-101" in said and "S-101" not in read, "a signpost is no reference"


def test_a_narrow_strip_links_every_number_and_measures_what_it_draws():
    import matplotlib.pyplot as plt

    from typehaus.emit.draw.related_sheets import RelatedRow
    from typehaus.emit.draw.title_cells import draw_related, related_height

    six = ("A-301", "A-302", "A-303", "A-304", "A-330", "A-605")
    short, long = RelatedRow(six[:2], "Sections"), RelatedRow(six, "Sections")
    fig, ax = plt.subplots()
    try:
        with collect_links() as links:
            foot = draw_related(ax, (0.0, 3.6, 10.0), "A-102", (long, short), 1.0)
        at = {t.get_text(): t.get_position()[1] for t in ax.texts[1:7]}
        words = [t.get_text() for t in ax.texts]
    finally:
        plt.close(fig)
    assert [link.target for link in links] == [*six, *six[:2]]
    assert all(link.rect[0] >= 0.0 and link.rect[2] <= 3.6 for link in links)
    assert not any(word.startswith("+") for word in words)
    # The run A-301 to A-304 holds together; the other two stand under it.
    assert len({at[n] for n in six[:4]}) == 1 and at["A-330"] == at["A-605"] < at["A-301"]
    assert foot == pytest.approx(10.0 - related_height((long, short), 3.6 - 0.28, 1.0))
    one, two = (related_height((row,), 3.32, 1.0) for row in (short, long))
    assert one < two, "one line where it fits"
