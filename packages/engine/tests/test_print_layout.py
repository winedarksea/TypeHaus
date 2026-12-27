"""``[[print.sheets]]`` and the view index: what a house may arrange, and what then points where."""

from __future__ import annotations

import re
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _helpers import CATLIN as CATLIN_DIR
from _helpers import STARTER, copy_house

from typehaus.checks.registry import Preferences
from typehaus.emit.draw.paper import ARCH_D
from typehaus.preferences import load_preferences
from typehaus.preferences.print_layout import PrintLayoutError, parse_sheet_layouts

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


def _index(model, report, preferences=None, sets="full", paper=ARCH_D):
    from typehaus.emit.draw.sheets import build_sheet_index

    return build_sheet_index(model, preferences, paper=paper, report=report, sets=sets)


@pytest.fixture(scope="module")
def laid_out(catlin_model_ro, catlin_model_report):
    """``(printed, every)`` for a layout, as ``build_sheet_index`` settles them before it
    draws every table to count its pages: that count is nine tenths of a build."""
    from typehaus.emit.draw import sheets
    from typehaus.emit.draw.house_layout import checked_overrides, kept

    def arrange(preferences=None, sets="full"):
        every = sheets._every(catlin_model_ro, preferences, None, ARCH_D, None,
                              catlin_model_report, True)
        checked_overrides(every, preferences)
        return [spec for sheet in every
                if (spec := kept(sheet, sets, preferences)) is not None], every

    return arrange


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


def test_merged_views_move_their_references(laid_out):
    """Two elevations on one sheet; the permit set drops one by id."""
    from typehaus.emit.draw.house_layout import index_of

    merged, every = laid_out(_prefs(NORTH_SOUTH))
    numbers = [sheet.number for sheet in merged]
    assert "A-202" not in numbers and numbers.count("A-201") == 1
    refs = index_of(merged, every)
    assert refs.cite("elevation.south") == "2/A-201"
    assert refs.cite("elevation.east") == "A-203"
    permit, _every = laid_out(_prefs(NORTH_SOUTH, permit_drop=("elevation.south",)), "permit")
    sheet = next(s for s in permit if s.number == "A-201")
    assert [view.id for view in sheet.views] == ["elevation.north"]


def test_tables_share_a_sheet_and_are_cited_by_its_number(laid_out):
    """Tables beside a drawing go by the sheet; the cover still stands alone."""
    from typehaus.emit.draw.house_layout import index_of

    row = {"number": "E-603", "title": "Elevation and low voltage",
           "views": ["schedule.data", "elevation.north", "schedule.labels"]}
    merged, every = laid_out(_prefs(row))
    refs = index_of(merged, every)
    assert [refs.cite(view) for view in row["views"]] == ["E-603"] * 3
    assert not {"E-605", "A-201"} & {sheet.number for sheet in merged}
    with pytest.raises(PrintLayoutError, match="general.cover is a page of its own"):
        laid_out(_prefs({**row, "number": "G-001", "views": ["general.cover", "schedule.data"]}))


@pytest.mark.slow
def test_a_number_a_schedule_continues_on_to_is_taken(
        catlin_model_ro, catlin_model_report, monkeypatch):
    """The bid packages and the check read every page of a view; its reference is the first."""
    from typehaus.emit.draw import sheet_bind
    from typehaus.emit.draw.house_layout import index_of

    monkeypatch.setattr(sheet_bind, "paginate", lambda *_a, **_k: [(), ()])
    full = _index(catlin_model_ro, catlin_model_report)
    refs = index_of(full, full)
    assert refs.cite("schedule.hardware") == "S-602"
    assert refs.sheets("schedule.hardware")[:2] == ("S-602", "S-602.1")
    with pytest.raises(PrintLayoutError, match=r"S-602\.1.*another number"):
        _index(catlin_model_ro, catlin_model_report,
               _prefs({**NORTH_SOUTH, "number": "S-602.1"}))


def test_a_listed_detail_takes_nothing_else_out_of_the_permit_set(catlin_model_ro, laid_out):
    """A page is in the permit set for its starred details: list them all elsewhere and the
    rest still print, and a full-set view listed beside a permit one prints with it."""
    from typehaus.emit.draw.callouts import detail_pages, detail_view_id, is_starred
    from typehaus.emit.draw.house_layout import left_out

    def permit(*rows):
        prefs = _prefs(*rows)
        found, _every = laid_out(prefs, "permit")
        return {v.id for s in found for v in s.views}, left_out(found, prefs)

    page = next(p for p in detail_pages(catlin_model_ro)
                if 0 < sum(is_starred(d) for _n, d in p.cells) < len(p.cells))
    starred = [detail_view_id(d) for _n, d in page.cells if is_starred(d)]
    row = {"number": "A-650", "title": "Details", "views": [*starred, "plumbing.main"]}
    before, _said = permit()
    after, said = permit(row)
    assert after == before | {"plumbing.main"} and not said
    after, said = permit({**row, "views": ["plumbing.main"]})
    assert after == before
    assert len(said) == 1 and said[0].startswith("A-650 Details") and "permit_add" in said[0]


def test_the_permit_legend_and_notes_cite_only_what_it_prints(catlin_model_ro, laid_out):
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.schedules.architectural import symbol_rows
    from typehaus.emit.draw.schedules.structural_notes import where_to_find
    from typehaus.emit.draw.view_index import set_view_index

    permit, every = laid_out(
        _prefs(permit_drop=("schedule.engineering", "schedule.windows")), "permit")
    with set_view_index(index_of(permit, every)):
        legend = " ".join(" ".join(row) for row in symbol_rows(catlin_model_ro))
        limits = " ".join(where_to_find(catlin_model_ro, None))
    cited = set(_CITED.findall(legend))
    assert "A-601" in cited and cited <= {s.number for s in permit}
    assert "S-603" not in limits and "in the full set" in limits and "none" not in limits


def test_twenty_views_pack_at_once():
    from itertools import combinations

    from typehaus.emit.draw.sheet_geometry import overlaps
    from typehaus.emit.draw.view_pack import pack

    keep = (26.0, 0.0, 30.0, 4.0)
    boxes = [(4.0 + i % 3, 2.0 + i % 4 * 0.5) for i in range(20)]
    rects = pack(boxes, (0.0, 0.0, 30.0, 22.0), keep)
    assert rects is not None and not any(overlaps(r, keep) for r in rects)
    assert not any(overlaps(a, b) for a, b in combinations(rects, 2))
    # Two rows of two: only the short row fits beside the kept-clear corner.
    assert pack([(5.0, 5.0)] * 3, (0.0, 0.0, 11.0, 11.0), (6.0, 0.0, 11.0, 5.0)) is not None


@pytest.mark.parametrize("width", [2.4, 3.2, 4.5, 6.0, 9.0])
def test_a_caption_stays_in_its_lane(width):
    pytest.importorskip("matplotlib")
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    from typehaus.emit.draw.view_caption import Caption, draw_caption

    caption = Caption("12", "Overframed dormer cheek wall at the roof deck", "1-1/2\" = 1'-0\"",
                      1.5, "A-301.2")
    fig = plt.figure(figsize=ARCH_D)
    draw_caption(fig, caption, 3.0, 10.0, width, ARCH_D, "A-501")
    high = caption.size(width)[1]
    draw = fig.canvas.get_renderer()
    for artist in (*fig.axes[0].texts, *fig.axes[0].patches, *fig.axes[0].lines):
        box = artist.get_window_extent(draw).transformed(fig.dpi_scale_trans.inverted())
        assert box.x0 >= 2.95 and box.x1 <= 3.0 + width + 0.05, artist
        assert 10.0 - high - 0.05 <= box.y0 and box.y1 <= 10.05, artist
    plt.close(fig)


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


@pytest.mark.slow
def test_a_section_bubble_and_its_detail_link_to_each_other(catlin_model_ro, catlin_sheet_index):
    pytest.importorskip("matplotlib")
    from matplotlib import pyplot as plt

    from typehaus.emit.draw.pdf_navigation import SheetLink, collect_links
    from typehaus.emit.draw.sheet_geometry import border_box
    from typehaus.emit.draw.sheet_writer import compose_sheet, set_paper

    sheets = {s.number: s for s in catlin_sheet_index(paper=ARCH_D)}
    section, detail = sheets["A-301"], sheets["A-580"]
    with collect_links() as links, set_paper(ARCH_D):
        plt.close(compose_sheet(section.scene(catlin_model_ro), section, catlin_model_ro,
                                size=ARCH_D))
        detail.page(SimpleNamespace(savefig=lambda fig: None), catlin_model_ro, "A-580",
                    detail.title)
    links = [link for link in links if isinstance(link, SheetLink)]
    assert ("A-301", "A-580") in {(link.sheet, link.target) for link in links}
    assert ("A-580", "A-301") in {(link.sheet, link.target) for link in links}
    x0, y0, x1, y1 = border_box(ARCH_D)
    for link in links:
        a, b, c, d = link.rect
        assert x0 <= a < c <= x1 and y0 <= b < d <= y1, link


#: G is G-0xx only: a shackle's model number is G-209.
_CITED = re.compile(r"\b(?:G-0\d\d|[CSAPME]-\d{3})(?:\.\d+)*\b")


@pytest.mark.slow
@pytest.mark.parametrize("house", ["catlin", "starter"])
def test_every_sheet_a_drawing_or_note_cites_is_in_the_set(house, request):
    """Both sets, off the printed text."""
    pytest.importorskip("matplotlib")
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.sheet_geometry import review_stamp_for, set_review_stamp
    from typehaus.emit.draw.sheet_writer import set_paper
    from typehaus.emit.draw.view_index import view_index

    model = request.getfixturevalue("catlin_model_ro" if house == "catlin" else "starter_model")
    report = (request.getfixturevalue("catlin_model_report") if house == "catlin" else
              __import__("typehaus.checks", fromlist=["x"]).run_from_model(model, [], None))
    prefs = load_preferences(CATLIN_DIR if house == "catlin" else STARTER)
    for sets in ("full", "permit"):
        index = _index(model, report, prefs, sets=sets)
        numbers = {s.number for s in index}
        missing = {}
        # as a print does: the stamp's corner decides how many schedule sheets there are
        with set_paper(ARCH_D), set_review_stamp(review_stamp_for(prefs)):
            for sheet, text in _printed(index, model):
                if lost := set(_CITED.findall(text)) - numbers:
                    missing.setdefault(sheet, set()).update(lost)
        assert not missing, (sets, missing)
        if sets == "full":  # outside a print, a reference reads as the full set prints it
            assert view_index(model).refs == index_of(index, index).refs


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


def test_views_read_together_share_a_sheet_where_they_fit(laid_out):
    """With no layout: the certificate joins the energy sheet, four elevations too large for
    two sheets stay apart, and a view the house lists is left where it puts it."""
    from typehaus.emit.draw.house_layout import index_of

    def cites(*rows):
        found, every = laid_out(_prefs(*rows))
        refs = index_of(found, every)
        return [refs.cite(view) for view in (
            "general.energy", "general.ventilation", "elevation.north", "elevation.south",
            "schedule.hardware", "schedule.engineering")]

    assert cites() == ["G-004", "G-004", "A-201", "A-202", "S-602", "S-602"]
    alone = {"number": "G-005", "title": "Certificate", "views": ["general.ventilation"]}
    assert cites(alone) == ["G-004", "G-005", "A-201", "A-202", "S-602", "S-602"]


def test_the_reading_route_goes_site_main_floor_then_the_rest(laid_out, catlin_model_ro):
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.reading_route import MAX_STOPS, reading_route

    found, every = laid_out(_prefs(NORTH_SOUTH), "permit")
    refs = index_of(found, every)
    stops = [stop.number for stop in reading_route(catlin_model_ro, refs)]
    assert stops[:2] == [refs.cite("site.plan"), refs.cite("plan.main")]
    assert len(stops) == len(set(stops)) == MAX_STOPS
    assert stops.index(refs.cite("plan.second")) < stops.index("A-201") < stops.index("A-301")
    # What a framer and a plan checker open first stays; the lesser plans give way.
    assert {refs.cite(view) for view in ("roof_framing.RF-HOUSE", "bracing.main",
                                         "schedule.doors", "schedule.windows")} <= set(stops)
    assert not {refs.cite("plan.attic"), refs.cite("plan.main.garage")} & set(stops)


def test_a_grouped_drawing_steps_down_to_its_floor_and_no_further():
    from typehaus.emit.draw.sheet_spec import SheetView
    from typehaus.emit.draw.view_sheet import smaller

    views = (SheetView("elevation.north", "North", scale="3/8\" = 1'-0\""),)
    floor = "1/4\" = 1'-0\""
    down = smaller(views, floor)
    assert down is not None and down[0].scale == floor
    assert smaller(down, floor) is None


def test_small_drawings_hold_their_scale_label_and_a_block_over_the_strip_is_reported():
    import matplotlib.pyplot as plt

    from typehaus.emit.draw.print_report import collect_issues, on_sheet
    from typehaus.emit.draw.schedule_block import DrawnBlock, DrawnCell
    from typehaus.emit.draw.schedules.paged_tables import Piece, draw_pieces
    from typehaus.emit.draw.schedules.tables import lay, least_width, reach
    from typehaus.emit.draw.sheet_geometry import content_box

    block = DrawnBlock("Types", (DrawnCell(1.0, 2.0, (), ("W1",)),), 0.75, "3/4\" = 1'-0\"")
    laid = lay(block, least_width(block))
    assert reach(laid, 0, len(laid.rows)) <= least_width(block) + 0.01
    edge, issues = content_box(ARCH_D)[2], []
    for x in (edge - laid.width, edge - 1.0):
        fig = plt.figure(figsize=ARCH_D)
        with collect_issues() as found, on_sheet("A-601"):
            draw_pieces(fig, [Piece(0, len(laid.rows), x, 20.0, 16.0, laid, block)])
        plt.close(fig)
        issues.append([(issue.kind, issue.what) for issue in found])
    assert issues == [[], [("overlap", "TYPES")]]


def test_drawings_take_their_tight_width_only_where_that_saves_a_sheet():
    from typehaus.emit.draw.schedule_block import DrawnBlock, DrawnCell, ScheduleTable
    from typehaus.emit.draw.schedules.paged_tables import paginate

    cells = tuple(DrawnCell(1.6, 3.0, (), (f"W{n}",)) for n in range(1, 8))
    drawn = DrawnBlock("Types", cells, 0.75, "3/4\" = 1'-0\"", measure=14.0)
    wide = ("ABOVESUBFLOOR",) * 18   # three quarters of the sheet, and boxed: it cannot give

    def pages(count, tight):
        table = ScheduleTable("Doors", wide, (("value",) * 18,) * count, boxed=True)
        return paginate([table, replace(drawn, tight=tight)], ARCH_D)

    assert [len(pages(80, tight)) for tight in (None, 6.0)] == [2, 1]
    # One sheet either way: the drawings stay as wide as they ask.
    def widths(tight):
        return [piece.laid.width for piece in pages(10, tight)[0]]
    assert widths(None) == widths(6.0)


def test_a_boxed_table_is_never_split():
    from typehaus.emit.draw.schedule_block import ScheduleTable
    from typehaus.emit.draw.schedules.paged_tables import paginate

    rows = tuple((f"Item {n}", "value") for n in range(40))
    blocks = [ScheduleTable(f"T{n}", ("ITEM", "VALUE"), rows, boxed=n == 3) for n in range(8)]
    boxed = [piece for page in paginate(blocks, ARCH_D) for piece in page if piece.block.boxed]
    assert [(piece.start, piece.stop) for piece in boxed] == [(0, 40)]


def test_open_items_of_a_shared_sheet_are_one_list():
    """Outside a set they are counted through; in one they keep the register's numbers."""
    from dataclasses import replace

    from typehaus.emit.draw.open_item_register import numbered
    from typehaus.emit.draw.open_items import TITLE, OpenItem, one_list, open_items_table
    from typehaus.emit.draw.schedule_block import ScheduleTable
    from typehaus.emit.draw.view_index import ViewIndex, set_view_index

    a, b, c = (OpenItem(name, "Owner") for name in "abc")
    windows = ScheduleTable("WINDOWS", ("MARK",), [("W1",)])
    doors = ScheduleTable("DOORS", ("MARK",), [("D1",)])

    def shared():
        out = one_list([[doors, open_items_table(None, [a, c])],
                        [windows, open_items_table(None, [b, a])]])
        assert [block.title for block in out] == ["DOORS", "WINDOWS", TITLE]
        return [row[:2] for row in out[2].rows]

    assert shared() == [("1", "a"), ("2", "c"), ("3", "b")]
    index = ViewIndex({}, frozenset({"general.open_items"}))
    with set_view_index(replace(index, holds=numbered([("x", b), ("y", a), ("z", c)]))):
        assert shared() == [("1", "b"), ("2", "a"), ("3", "c")]
