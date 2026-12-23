"""Every sheet a page names in words opens it, at the drawing named; one that is not there is
reported."""

from __future__ import annotations

from io import BytesIO

import matplotlib
import pytest

from typehaus.emit.draw.pdf_navigation import (
    add_link,
    add_navigation,
    add_place,
    collect_links,
    report_dead_references,
)
from typehaus.emit.draw.print_report import collect_issues
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.sheet_references import references
from typehaus.emit.draw.view_index import ViewIndex, ViewRef


@pytest.mark.parametrize("text, found", [
    ("See 3/A-501, S-100.", [("A-501", "3"), ("S-100", "")]),
    ("S-101.1 to S-101.4", [("S-101.1", ""), ("S-101.4", "")]),
    ("A-601/A-602 (A-603.1)", [("A-601", ""), ("A-602", ""), ("A-603.1", "")]),
    ("circuit A-14, ESR-2920, TJ-4000, 1/2 ASTM A-325 bolt, HTT4-A-1001", []),
])
def test_a_reference_is_a_sheet_number_and_nothing_like_one(text, found):
    assert [(sheet, bubble) for _s, _e, sheet, bubble in references(text)] == found


def test_a_family_of_views_cites_the_sheets_that_exist():
    index = ViewIndex(refs={view: ViewRef("1", sheet) for view, sheet in (
        ("foundation.plan", "S-100"), ("framing.a", "S-101.1"), ("framing.b", "S-101.2"),
        ("framing.c", "S-101.3"), ("roof_framing.d", "S-102.1"), ("bracing.a", "S-103.1"),
        ("bracing.b", "S-103.2"), ("plan.a", "A-101"))})
    assert index.series("framing") == "S-101.1 to S-101.3"
    assert index.series("framing", "roof_framing") == "S-101.1 to S-102.1"
    assert index.series("bracing") == "S-103.1 and S-103.2"
    assert index.series("framing", "bracing") == "S-101.1 to S-101.3, S-103.1, S-103.2"
    assert index.series("plan") == "A-101" and index.series("hvac") == ""


def test_words_link_to_the_drawing_they_name_and_a_dead_one_is_reported(tmp_path):
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from pypdf import PdfReader

    index = [("A-101", "Plan"), ("A-501", "Details")]
    out = BytesIO()
    with collect_links() as links, collect_issues() as issues:
        with PdfPages(out) as pdf:
            fig = plt.figure(figsize=(36.0, 24.0))
            fig.text(1 / 36, 0.5, "Eave: 3/A-501, and S-101. Head as 9/A-501.", fontsize=12)
            fig.text(0.5, 0.5, "A-501", fontsize=12, rotation=90)
            for y, words in ((0.804, "3"), (0.796, "A-501")):   # a mark: number over sheet
                fig.text(0.8, y, words, fontsize=9, ha="center", va="center")
            add_link("A-101", (17.0, 11.0, 19.0, 14.0), "A-501")   # the drawing's own
            save_sheet(pdf, fig, "A-101")
            fig = plt.figure(figsize=(36.0, 24.0))
            add_place("A-501", "3", (10.0, 10.0, 15.0, 15.0))
            save_sheet(pdf, fig, "A-501")
        report_dead_references([number for number, _title in index])
    assert [(i.kind, i.sheet, i.what) for i in issues] == [
        ("reference", "A-101", "S-101"), ("reference", "A-101", "9/A-501")]
    path = tmp_path / "set.pdf"
    path.write_bytes(out.getvalue())
    add_navigation(path, index, links, (36.0, 24.0))
    notes = [ref.get_object() for ref in PdfReader(path).pages[0]["/Annots"]]
    assert [note["/Dest"][1] for note in notes] == ["/Fit", "/FitR", "/Fit", "/FitR"]
    for note in (notes[1], notes[3]):
        assert [float(v) / 72 for v in note["/Dest"][2:]] == [9.75, 9.75, 15.25, 15.25]
    x0, _y0, x1, _y1 = (float(v) / 72 for v in notes[1]["/Rect"])
    assert 1.3 < x0 < 1.6 and 0.5 < x1 - x0 < 0.75   # over "3/A-501" alone
