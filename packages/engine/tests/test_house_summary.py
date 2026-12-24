"""The home print stays legible at US Letter size and separate from the permit set."""

from pathlib import Path

import pytest
from _helpers import copy_house
from pypdf import PdfReader
from shapely.geometry import Polygon
from typer.testing import CliRunner

from typehaus.cli.app import app
from typehaus.emit.draw.section_keys import Key
from typehaus.emit.draw.summary import write_house_summary
from typehaus.emit.draw.summary.floors import _spans
from typehaus.emit.draw.summary.views import representative_keys


def test_spans_round_each_axis_of_an_irregular_room_independently():
    room = Polygon([(0, 0), (125.8, 0), (125.8, 53), (80, 53), (80, 143.6), (0, 143.6)])
    assert _spans(room) == "10'-6\" × 12'-0\""


def test_only_one_located_example_per_assembly_in_roof_to_slab_order():
    target = ((0.0, 0.0), (1.0, 0.0), "")
    keys = [Key(mark, "", "", "", "", () if mark == "FL1" else (target,))
            for mark in ("S1", "EW2", "EW3", "IW1", "FL1", "FL2", "RF1", "CW2")]
    assert [key.mark for key in representative_keys(keys)] == ["RF1", "EW2", "FL2", "CW2", "S1"]


def _pages(path: Path, floors: list[str]) -> list[str]:
    pages = PdfReader(path).pages
    titles = ["SITE PLAN", *floors, "Exterior elevations", "Roof to foundation"]
    contents = []
    for page, title in zip(pages, titles, strict=True):
        assert (page.mediabox.width, page.mediabox.height) == (792, 612)
        words = " ".join(page.extract_text().split())
        assert title in words
        assert "Not for permit or construction / Do not scale" in words
        contents.append(words)
    assert all("MAX. SPANS" in words for words in contents[1:-2])
    assert all(side in contents[-2] for side in ("South", "North", "East", "West"))
    assert "Concrete slab" in contents[-1] and "exterior wall" in contents[-1]
    return contents


@pytest.mark.slow
def test_starter_summary_command_keeps_the_existing_permit_pdf(starter_dir, tmp_path):
    house = copy_house(starter_dir, tmp_path / "home")
    permit = house / "out" / "permit_set.pdf"
    permit.parent.mkdir(exist_ok=True)
    permit.write_bytes(b"existing")
    result = CliRunner().invoke(app, ["summary", str(house)], catch_exceptions=False)
    assert result.exit_code == 0, result.output
    assert permit.read_bytes() == b"existing"
    pages = _pages(house / "out" / "house_summary.pdf", ["Basement", "Main floor", "Upper floor"])
    assert "PLACEHOLDER LOT" in pages[0]
    assert "GARAGE FOUNDATION" in pages[1] and "EQUIPMENT BY ROOM" in pages[1]
    assert "Garage" in pages[2]


@pytest.mark.slow
def test_catlin_gets_an_attic_plan_and_no_separate_garage(catlin_model_ro, tmp_path):
    path = write_house_summary(catlin_model_ro, tmp_path / "out" / "summary.pdf")
    pages = _pages(path, ["Basement", "Main floor", "Second floor", "Attic"])
    assert "SUNKEN COURT" in pages[1]
    assert "Garage" not in pages[2]
    assert "HEADROOM" in pages[4] and "Studio" in pages[4]
