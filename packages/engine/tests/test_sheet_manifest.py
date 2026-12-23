"""The permit set's on-disk table of contents (``out/permit_set.json``)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from _helpers import CATLIN, copy_house

from typehaus.emit.draw.sheet_manifest import (
    IndexEntry,
    issue_id,
    sheet_manifest,
    write_sheet_manifest,
)

INDEX = [("G-001", "Cover"), ("S-101", "Foundation plan"), ("A-101", "Floor plan")]


def _manifest():
    return sheet_manifest(INDEX, pdf_name="permit_set.pdf", paper="ledger",
                          issue="NOT FOR CONSTRUCTION", printed_at="2026-09-07",
                          engine_version="0.0.0+dev", content_hash="abc123")


def test_pages_are_the_composed_order_one_based():
    sheets = _manifest()["sheets"]
    assert [s["page"] for s in sheets] == [1, 2, 3]
    assert [s["number"] for s in sheets] == ["G-001", "S-101", "A-101"]
    assert sheets[1]["title"] == "Foundation plan"


def test_the_stamp_and_provenance_ride_along():
    manifest = _manifest()
    assert manifest["issue"] == "NOT FOR CONSTRUCTION"
    assert manifest["pdf"] == "permit_set.pdf"
    assert manifest["paper"] == "ledger"
    assert manifest["content_hash"] == "abc123"
    assert manifest["engine_version"] == "0.0.0+dev"


def test_the_id_moves_with_the_model_or_the_layout_and_nothing_else():
    def spec(number="A-101", scale=None):
        return SimpleNamespace(number=number, title="Floor plan", views=(
            SimpleNamespace(id="plan.main", title="Main", bubble="1", scale=scale),))

    first = issue_id("abc123", [spec()])
    assert first == issue_id("abc123", [spec()]) and first.startswith("ABC1-")
    moved = {issue_id("abd123", [spec()]), issue_id("abc123", [spec("A-102")]),
             issue_id("abc123", [spec(scale="1/4")])}
    assert first not in moved and len(moved) == 3

    def layout(scale: str, printed_at: str = "2026-09-07") -> str:
        entry = IndexEntry("A-101", "Floor plan", ({"id": "plan.main", "scale": scale},))
        return sheet_manifest([entry], pdf_name="p.pdf", paper="ledger", issue="",
                              printed_at=printed_at, engine_version="0", content_hash="a",
                              )["layout_hash"]

    assert layout("1/4") == layout("1/4", "2027-01-01") != layout("3/8")


def test_the_file_is_byte_deterministic(tmp_path: Path):
    """Regenerated rather than maintained, so a diff between two prints is a real change."""
    a = write_sheet_manifest(tmp_path / "a.json", _manifest())
    b = write_sheet_manifest(tmp_path / "b.json", _manifest())
    assert a.read_bytes() == b.read_bytes()
    body = a.read_text(encoding="utf-8")
    assert body.endswith("\n")
    assert list(json.loads(body)) == sorted(json.loads(body)), "sort_keys, for a clean diff"


@pytest.mark.slow
def test_haus_print_writes_the_manifest_beside_the_pdf(tmp_path: Path):
    """The WC drain clears the floor truss, so the real draft gate admits this print."""
    pytest.importorskip("matplotlib")
    from typer.testing import CliRunner

    from typehaus.cli.app import app

    house = tmp_path / "catlin"
    copy_house(CATLIN, house)
    result = CliRunner().invoke(app, ["print", str(house), "--fmt", "pdf"])
    assert result.exit_code == 0, result.output

    pdf = house / "out" / "permit_set.pdf"
    manifest_path = house / "out" / "permit_set.json"
    assert pdf.is_file() and manifest_path.is_file()
    from pypdf import PdfReader  # the 11x17 set is the 24x36 set reduced (pdf_reduce)
    assert {(round(float(p.mediabox.width)), round(float(p.mediabox.height)))
            for p in PdfReader(pdf).pages} <= {(1224, 792), (792, 1224)}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    numbers = [sheet["number"] for sheet in manifest["sheets"]]
    assert numbers[0] == "G-001", "the cover is page 1"
    assert any(n.startswith("A-1") for n in numbers), "a floor plan is in the set"
    # catlin authors `[print] issue`, and the house has the last word on the wording of
    # its own submittal — the engine's "NOT FOR CONSTRUCTION" is only the fallback. The
    # default ledger paper is the reduced set, and it says so after the house's words.
    assert manifest["issue"] == "ISSUED FOR PERMIT · REDUCED · DO NOT SCALE", (
        "the house's [print] issue is stamped, qualified on the 11x17 set")
    assert manifest["content_hash"], "the manifest names the model it was printed from"
    assert [s["page"] for s in manifest["sheets"]] == list(
        range(1, len(manifest["sheets"]) + 1))


def test_a_house_authored_issue_is_recorded_verbatim():
    """The manifest is the audit trail: it records whatever was stamped, not a category."""
    manifest = sheet_manifest(INDEX, pdf_name="permit_set_24x36.pdf", paper="arch-d",
                              issue="ISSUED FOR PERMIT", printed_at="2026-09-08",
                              engine_version="0.0.0+dev", content_hash="abc123")
    assert manifest["issue"] == "ISSUED FOR PERMIT"
