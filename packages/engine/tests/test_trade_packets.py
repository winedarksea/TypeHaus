"""``haus print --packet``: which sheets of the full set one crew gets, and what it is told of
the rest."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from _helpers import CATLIN
from typer.testing import CliRunner

from typehaus.checks.code.mn_residential.profile import get_profile
from typehaus.cli.app import app
from typehaus.emit.draw.packet import (
    cited_elsewhere,
    left_out,
    packet_sheets,
    packet_views,
    sheets_named,
)
from typehaus.emit.draw.view_index import DEFAULT_SHEETS, SERIES_SHEETS
from typehaus.emit.trades import TRADES
from typehaus.takeoff.framing_views import NOT_MARKED, SAME_FRAMING, framing_left_out
from typehaus.takeoff.trade_sheets import (
    AUTHORED_DETAILS,
    EVERY_PACKET,
    OPEN_ITEM_TRADES,
    TRADE_VIEWS,
    detail_trades,
    item_trades,
    selects,
    views_for,
)


def test_every_trade_has_a_row_and_every_selector_names_a_view(catlin_sheet_index):
    assert set(TRADE_VIEWS) == TRADES
    known = {view.id for sheet in catlin_sheet_index() for view in sheet.views}
    known |= set(DEFAULT_SHEETS) | {f"{family}.x" for family in SERIES_SHEETS}
    selectors = {s for row in (*TRADE_VIEWS.values(), EVERY_PACKET) for s in row}
    assert not {s for s in selectors if not any(selects(s, view) for view in known)}
    assert selects(AUTHORED_DETAILS, "detail.SL-D-RIDGE")
    assert not selects(AUTHORED_DETAILS, "detail.wall_roof:A|B")


def test_every_permit_item_finds_its_trades():
    assert {trade for row in OPEN_ITEM_TRADES.values() for trade in row} <= TRADES
    ids = get_profile("mn-2020").permit_check_ids()
    assert not {i for i in ids if item_trades((i,)) is None}
    assert not {p for p in OPEN_ITEM_TRADES if not any(i.startswith(p) for i in ids)}
    assert item_trades(("code.NEC_250_52_ufer",)) == {"electrical", "concrete"}
    assert item_trades(("integrity.*",)) is None  # nobody's in particular, so everybody's


def test_the_plumber_gets_the_plumbing_sheets_and_no_bracing(catlin_sheet_index):
    index = catlin_sheet_index()
    got = packet_sheets(index, packet_views(index, ("plumbing",), ("main",), {}))
    views = {view.id for sheet in got for view in sheet.views}
    assert {*EVERY_PACKET, "plan.main", "foundation.plan", "schedule.plumbing"} <= views
    assert {v for sheet in index for view in sheet.views
            if (v := view.id).startswith("plumbing.")} <= views
    assert not any(v.startswith(("bracing.", "framing.", "plan.second")) for v in views)
    order = [sheet.number for sheet in index]
    numbers = [sheet.number for sheet in got]
    assert numbers == sorted(numbers, key=order.index)

    left = cited_elsewhere(got, index, {"A-102": {"S-100", "A-601"}, "A-601": {"S-601"}})
    assert [(c.number, c.cited_on) for c in left] == [("A-601", ("A-102",))]


def test_a_detail_goes_to_the_trades_it_names(catlin_model_ro):
    named = detail_trades(catlin_model_ro)
    shower = "detail.SL-D-SHOWER"
    assert views_for(("tile",), [shower], named) == (shower,)
    assert views_for(("roofing",), [shower], named) == ()
    assert views_for(("roofing",), ["detail.UNNAMED"], named) == ("detail.UNNAMED",)


def test_a_framer_gets_one_floor_line_detail_a_build_and_only_marked_sections(
        catlin_model_ro, catlin_sheet_index):
    index = catlin_sheet_index()
    named = detail_trades(catlin_model_ro)
    ids = [view.id for sheet in index for view in sheet.views]
    out = framing_left_out(catlin_model_ro, ids, named)
    framer = packet_views(index, ("framing",), ("main",), named, out)
    floors = {v for v in ids if v.startswith("detail.storey_stack:")}
    assert 0 < len(floors & framer) < len(floors) / 2
    # The commonest finish stands for the build; its siblings are out.
    assert "detail.storey_stack:rim:EXT_2X6_BOARD_BATTEN" in framer
    assert "detail.storey_stack:rim:EXT_2X6" in out
    assert "detail.storey_stack:rim:INT_2X6_BRG_HALF|INT_2X6_BRG_RC_HALF" in out
    assert "section.center" in framer
    assert not any(v.startswith("section.SL-") for v in framer)
    assert floors <= packet_views(index, ("spray_foam",), (), named, out)   # framing's rule only
    # An unmarked wall section stays where the set has no other.
    alone = "section.SL-S-WALLTYP-E"
    assert alone not in framing_left_out(catlin_model_ro, ["section.center", alone], {})
    told = left_out(index, framer, out, whole=False)
    assert {line.why for line in told} == {SAME_FRAMING, NOT_MARKED}


def test_a_reference_is_read_off_the_lettering():
    numbers = {"S-100", "S-101.1", "S-101.2", "S-102", "A-501", "A-104"}
    assert sheets_named("3/A-501. See S-100.", numbers) == {"A-501", "S-100"}
    assert sheets_named("Framing plans, S-101:", numbers) == {"S-101.1", "S-101.2"}
    assert sheets_named("S-100 to S-102", numbers) == numbers - {"A-501", "A-104"}
    assert sheets_named("PD-S-100 DNA-108", numbers) == set()


@pytest.mark.parametrize(("name", "said"), [
    ("plumbers", "envelope"), ("roofing", "--packet envelope")])
def test_an_unknown_crew_stops_at_once_and_names_the_crews(name, said):
    result = CliRunner().invoke(app, ["print", str(CATLIN), "--packet", name])
    assert result.exit_code == 2
    assert said in result.output


def test_reduced_and_site_page_packets_stand_side_by_side(
        catlin_model_ro, catlin_sheet_index, catlin_model_report, tmp_path, monkeypatch):
    """Both editions of one small packet: the manifest keeps both, and the site pages say what
    they lack and link only to pages they have."""
    from pypdf import PdfReader

    from typehaus.checks import evaluate_permit_checklist
    from typehaus.cli.packets import write_packet_set
    from typehaus.emit.draw.paper import ARCH_D, LEDGER

    profile = get_profile("mn-2020")
    keep = {*EVERY_PACKET, "schedule.casework", "general.energy"}
    index = [sheet for sheet in catlin_sheet_index()
             if any(view.id in keep for view in sheet.views)]
    monkeypatch.setattr("typehaus.emit.draw.sheets.build_sheet_index", lambda *a, **k: index)
    monkeypatch.setattr("typehaus.takeoff.bom.bill_of_materials", lambda _model: {})
    monkeypatch.setattr("typehaus.takeoff.bid_package.build_bid_packages",
                        lambda *a, **k: {"countertops": SimpleNamespace(storeys=())})
    for field in (False, True):
        write_packet_set(
            "all", tmp_path, catlin_model_ro, None, profile,
            catlin_model_report, evaluate_permit_checklist(catlin_model_report, profile),
            size=ARCH_D if field else LEDGER, paper="ledger", issue="FOR TEST", sealed=False,
            content_hash="abcd", field=field)
    folder = tmp_path / "out" / "packets"
    rows = {row["edition"]: row for row in json.loads(
        (folder / "manifest.json").read_text())["packets"]}
    assert {e: row["pdf"] for e, row in rows.items()} == {
        "sheet": "countertops.pdf", "field": "countertops_field.pdf"}
    assert rows["sheet"]["issue_id"] == rows["field"]["issue_id"]

    pdf = PdfReader(folder / "countertops_field.pdf")
    assert len(pdf.pages) == len(rows["field"]["sheets"])
    front, cover = (pdf.pages[n].extract_text() for n in (0, 1))
    assert "SHEETS IN THIS PACKET" in front and "ON HOLD" in front
    assert "Not in packet" in cover       # the energy sheet's row of the index
    first = next(n for n, row in enumerate(rows["field"]["sheets"])
                 if row["number"][:2] not in ("PK", "G-"))
    opened = {a.get_object()["/Dest"][0].idnum for a in pdf.pages[0]["/Annots"]}
    assert pdf.pages[first].indirect_reference.idnum in opened
