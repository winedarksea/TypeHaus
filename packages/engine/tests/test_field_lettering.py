"""What a sheet letters at 24x36 its site pages letter too: no table, level or note goes missing
between the two editions. And a floor's overview leads to every one of its pages and back."""

from __future__ import annotations

import re
from io import BytesIO

import pytest
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.text import Text

from typehaus.emit.draw.field.write import draw_sheet_pages, index_of, plan_sheets
from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.pdf_navigation import SheetLink, collect_links
from typehaus.emit.draw.save_sheet import read_sheets
from typehaus.emit.draw.sheet_geometry import title_box
from typehaus.emit.draw.sheet_writer import set_paper
from typehaus.emit.draw.sheets import build_sheet_index, draw_sheet
from typehaus.resolve import resolve
from typehaus.source import load_plan
from typehaus.takeoff.trade_sheets import AUTHORED_DETAILS, selects

#: The legend, a section, the house's wall section, a framing plan, shared details, schedules.
SHEETS = ("general.symbols", "section.center", AUTHORED_DETAILS, "framing.main",
          "detail.wall_roof*", "schedule.doors")

#: What may differ, all of it: the title strip (read past, by its place), a drawing's caption
#: (in the foot strip where the drawing fills its page), a scale bar's figures at another
#: length, the notes column's heading for drawings that share it, and a schedule's pointer to
#: its next sheet, for the site pages have their own.
NOTE_HEADS = {"DETAIL", "DETAILS", "VIEW", "VIEWS", "LINES", "SCALE"}
BAR = re.compile(r"\d+'|\d+\"|\d,?")


def _words(texts) -> set[str]:
    return {word.strip(".,:;()·") for text in texts for word in text.split()} - {""}


def _off_the_strip(fig) -> list[str]:
    edge = title_box(ARCH_D)[0]
    return [t.get_text() for t in fig.findobj(Text)
            if t.get_transform().transform(t.get_position())[0] / fig.dpi < edge
            and not t.get_text().startswith("Schedule continues on ")]


@pytest.fixture(scope="module")
def starter_set(starter_dir):
    model, _report = resolve(load_plan(starter_dir).plan)
    return model, build_sheet_index(model, paper=ARCH_D, sets="full")


def test_site_pages_letter_all_a_sheet_does(starter_set):
    model, index = starter_set
    specs = [next(s for s in index if any(selects(which, v.id) for v in s.views))
             for which in SHEETS]
    with set_paper(ARCH_D):
        planned, _cover = plan_sheets(specs, model, None)
        for spec, pages in zip(specs, planned, strict=True):
            sheet, field = [], []
            with PdfPages(BytesIO()) as pdf:
                with read_sheets(lambda _n, fig, to=sheet: to.extend(_off_the_strip(fig))):
                    draw_sheet(pdf, spec, model)
                with read_sheets(lambda _n, fig, to=field: to.extend(
                        t.get_text() for t in fig.findobj(Text))):
                    draw_sheet_pages(pdf, model, pages, index_of(spec), "")
            captions = _words(view.title.upper() for view in spec.views)
            lost = {word for word in _words(sheet) - _words(field) - captions - NOTE_HEADS
                    if not BAR.fullmatch(word)}
            assert not lost, f"{spec.number}: {sorted(lost)}"


def test_a_floor_opens_on_an_overview_that_leads_to_its_pages_and_back(starter_set):
    model, index = starter_set
    spec = next(s for s in index if any(v.id == "plan.main" for v in s.views))
    (sheet,), _cover = plan_sheets([spec], model, None)
    whole, *rest = sheet.pages
    (drawing, _cell), = whole.drawings
    assert drawing.smallest_pt() >= 8.99 and not drawing.crowded()
    parts = [i for i, page in enumerate(rest, start=1) if page.part is not None]
    assert len(parts) > 1 and [zone.ahead for zone in whole.zones] == parts
    with collect_links() as links, PdfPages(BytesIO()) as pdf:
        draw_sheet_pages(pdf, model, sheet, index_of(spec), "")
    made = {(link.sheet, link.target) for link in links if isinstance(link, SheetLink)}
    for i in parts:
        assert {(sheet.label(0), sheet.label(i)), (sheet.label(i), sheet.label(0))} <= made
