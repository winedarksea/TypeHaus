"""``[[print.sheets]]`` and the view index: what a house may arrange, and what then points where."""

from __future__ import annotations

import re
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _helpers import STARTER, copy_house

from typehaus.checks.print_layout import PrintLayoutError, parse_sheet_layouts
from typehaus.checks.registry import Preferences
from typehaus.emit.draw.paper import ARCH_D

NORTH_SOUTH = {"number": "A-201", "title": "North and south elevations",
               "views": ["elevation.north", "elevation.south"]}


def _prefs(*rows, **options) -> Preferences:
    base = Preferences()
    return replace(base, print_options=replace(
        base.print_options, sheets=parse_sheet_layouts(rows), **options))


@pytest.mark.parametrize(("rows", "said"), [
    ([{**NORTH_SOUTH, "number": "A201"}], "reads like A-201"),
    ([{**NORTH_SOUTH, "views": []}], "views is empty"),
    ([{**NORTH_SOUTH, "sheet": 1}], "unknown key sheet"),
    ([NORTH_SOUTH, {**NORTH_SOUTH, "views": ["elevation.east"]}], "used twice"),
    ([NORTH_SOUTH, {**NORTH_SOUTH, "number": "A-202"}], "already on A-201"),
])
def test_a_malformed_layout_names_the_fault(rows, said):
    with pytest.raises(PrintLayoutError, match=said):
        parse_sheet_layouts(rows)


def _index(model, report, preferences=None, sets="full"):
    from typehaus.emit.draw.sheets import build_sheet_index

    return build_sheet_index(model, preferences, paper=ARCH_D, report=report, sets=sets)


@pytest.mark.parametrize(("prefs", "said"), [
    (lambda: _prefs({**NORTH_SOUTH, "views": ["elevation.nort"]}), "did you mean elevation.north"),
    (lambda: _prefs({**NORTH_SOUTH, "number": "A-203", "views": ["elevation.north"]}),
     "already on A-203"),
    (lambda: _prefs(permit_drop=("elevation.nort",)), "permit_drop"),
])
def test_a_layout_naming_nothing_stops_before_drawing(catlin_model_ro, catlin_model_report,
                                                      prefs, said):
    with pytest.raises(PrintLayoutError, match=said):
        _index(catlin_model_ro, catlin_model_report, prefs())


def test_merged_views_move_their_references(catlin_model_ro, catlin_model_report):
    """Two elevations on one sheet; the permit set drops one by id."""
    from typehaus.emit.draw.house_layout import index_of

    merged = _index(catlin_model_ro, catlin_model_report, _prefs(NORTH_SOUTH))
    numbers = [sheet.number for sheet in merged]
    assert "A-202" not in numbers and numbers.count("A-201") == 1
    refs = index_of(merged, merged)
    assert refs.cite("elevation.south") == "2/A-201"
    assert refs.cite("elevation.east") == "A-203"
    permit = _index(catlin_model_ro, catlin_model_report,
                    _prefs(NORTH_SOUTH, permit_drop=("elevation.south",)), sets="permit")
    sheet = next(s for s in permit if s.number == "A-201")
    assert [view.id for view in sheet.views] == ["elevation.north"]


def test_views_that_do_not_fit_say_their_sizes():
    pytest.importorskip("matplotlib")
    from typehaus.emit.draw.scene import Polyline, Scene
    from typehaus.emit.draw.sheet_spec import SheetView
    from typehaus.emit.draw.sheet_writer import set_paper
    from typehaus.emit.draw.view_sheet import write_view_sheet

    def scene(_model):
        ring = ((0.0, 0.0), (600.0, 0.0), (600.0, 400.0), (0.0, 400.0), (0.0, 0.0))
        return Scene(name="box", nodes=(Polyline(points=ring, layer="A-WALL"),))

    views = tuple(SheetView(f"plan.{n}", n, scene, scale="1/4\" = 1'-0\"") for n in "abcdef")
    big = tuple(replace(v, scale="1/2\" = 1'-0\"") for v in views)
    with set_paper(ARCH_D), pytest.raises(PrintLayoutError, match=r"plan\.a at 1/2.* needs 2\d"):
        write_view_sheet(None, SimpleNamespace(), "A-101", "Plans", views=big)


def test_a_bad_layout_stops_the_print_with_its_message(tmp_path):
    from typer.testing import CliRunner

    from typehaus.cli.app import app

    house = tmp_path / "starter"
    copy_house(STARTER, house)
    with (house / "preferences.toml").open("a", encoding="utf-8") as prefs:
        prefs.write('\n[[print.sheets]]\nnumber = "A201"\ntitle = "x"\nviews = ["plan.main"]\n')
    result = CliRunner().invoke(app, ["print", str(house)])
    assert result.exit_code == 1
    assert "print blocked: preferences.toml [[print.sheets]] A201" in result.output


def test_a_section_bubble_and_its_detail_link_to_each_other(catlin_model_ro, catlin_model_report):
    pytest.importorskip("matplotlib")
    from matplotlib import pyplot as plt

    from typehaus.emit.draw.pdf_navigation import collect_links
    from typehaus.emit.draw.sheet_geometry import border_box
    from typehaus.emit.draw.sheet_writer import compose_sheet, set_paper

    sheets = {s.number: s for s in _index(catlin_model_ro, catlin_model_report)}
    section, detail = sheets["A-301"], sheets["A-580"]
    with collect_links() as links, set_paper(ARCH_D):
        plt.close(compose_sheet(section.scene(catlin_model_ro), section, catlin_model_ro,
                                size=ARCH_D))
        detail.page(SimpleNamespace(savefig=lambda fig: None), catlin_model_ro, "A-580",
                    detail.title)
    assert ("A-301", "A-580") in {(link.sheet, link.target) for link in links}
    assert ("A-580", "A-301") in {(link.sheet, link.target) for link in links}
    x0, y0, x1, y1 = border_box(ARCH_D)
    for link in links:
        a, b, c, d = link.rect
        assert x0 <= a < c <= x1 and y0 <= b < d <= y1, link


@pytest.fixture(scope="module")
def starter_model(starter_dir):
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    return resolve(load_plan(starter_dir).plan)[0]


#: G is G-0xx only: a shackle's model number is G-209.
_CITED = re.compile(r"\b(?:G-0\d\d|[CSAPME]-\d{3})(?:\.\d+)*\b")


@pytest.mark.slow
@pytest.mark.parametrize("house", ["catlin", "starter"])
def test_every_sheet_a_drawing_or_note_cites_is_in_the_set(house, request):
    """Both sets, off the printed text. A family is cited by its head (S-101 for S-101.1)."""
    pytest.importorskip("matplotlib")
    from typehaus.emit.draw.sheet_writer import set_paper
    from typehaus.emit.draw.view_index import view_index

    model = request.getfixturevalue("catlin_model_ro" if house == "catlin" else "starter_model")
    report = (request.getfixturevalue("catlin_model_report") if house == "catlin" else
              __import__("typehaus.checks", fromlist=["x"]).run_from_model(model, [], None))
    for sets in ("full", "permit"):
        index = _index(model, report, sets=sets)
        numbers = {s.number for s in index} | {s.number.partition(".")[0] for s in index}
        missing = {}
        with set_paper(ARCH_D):
            for sheet, text in _printed(index, model):
                if lost := set(_CITED.findall(text)) - numbers:
                    missing.setdefault(sheet, set()).update(lost)
        assert not missing, (sets, missing)
        if sets == "full":  # outside a print the house index says what the full set prints
            asked = view_index(model)
            for sheet in index:
                if not sheet.number.partition(".")[2] and not sheet.title.endswith("(cont.)"):
                    for view in sheet.views:
                        if view.id in asked.known or view.detail is not None:
                            assert asked.ref(view.id).sheet == sheet.number


def _printed(index, model):
    """``(sheet, text)`` for everything lettered on every page of the set."""
    from matplotlib import pyplot as plt
    from matplotlib.text import Text

    from typehaus.emit.draw.sheet_writer import compose_sheet

    class Pages:
        def savefig(self, fig, **_kw):
            self.text = [t.get_text() for t in fig.findobj(Text)]

    for sheet in index:
        pages = Pages()
        if sheet.page is not None:
            sheet.page(pages, model, sheet.number, sheet.title)
        else:
            fig = compose_sheet(sheet.scene(model), sheet, model, size=sheet.size)
            pages.savefig(fig)
            plt.close(fig)
        yield from ((sheet.number, text) for text in pages.text)
