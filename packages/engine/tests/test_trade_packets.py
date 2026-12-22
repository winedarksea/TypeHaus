"""``haus print --packet``: which sheets of the full set one crew gets, and what it is told of
the rest. Selection only; nothing here draws a sheet."""

from __future__ import annotations

import pytest
from _helpers import CATLIN
from typer.testing import CliRunner

from typehaus.checks.code.mn_residential.profile import get_profile
from typehaus.cli.app import app
from typehaus.emit.draw.packet import cited_elsewhere, packet_sheets, sheets_named
from typehaus.emit.draw.view_index import DEFAULT_SHEETS, SERIES_SHEETS
from typehaus.emit.trades import TRADES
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
    got = packet_sheets(index, ("plumbing",), ("main",), {})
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
