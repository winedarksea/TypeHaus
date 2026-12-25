"""Finish walking surfaces bill by the piece (a winder: test_winder_symbol_and_takeoff.py)."""

from __future__ import annotations

from _stair_house import stair_house

from typehaus.takeoff.sheet_goods import sheet_goods_takeoff
from typehaus.takeoff.stairs import stair_tread_takeoff


def test_no_stair_surface_is_a_sheet_good() -> None:
    """Oak flights once ordered "4 sheets 4x8" of tread stock through the framing RFQ."""
    assert not [row for row in sheet_goods_takeoff(stair_house())
                if str(row["material"]).startswith(("tread-oak", "riser-oak", "floor-oak"))]


def test_the_oak_flight_bills_owner_furnished_pieces() -> None:
    rows = stair_tread_takeoff(stair_house())
    oak = [r for r in rows if "oak" in str(r["material"])]
    count = {use: sum(r["pieces"] for r in oak if r["use"] == use)
             for use in ("tread", "winder", "landing")}
    assert count == {"tread": 14, "winder": 0, "landing": 2}
    assert {r["stair"] for r in oak} == {"ST-LEVEL"}
    assert all(r["supply"] == "owner-milled" for r in oak)
    # The carpeted flight's only finish pieces are its bought ply risers, never oak.
    split = [r for r in rows if r["stair"] == "ST-SPLIT"]
    assert {(r["use"], r["material"], r["supply"]) for r in split} == {
        ("riser", "plywood-subfloor", "purchased")}
    assert sum(r["pieces"] for r in split) == 16
    # The landing field is the floor oak, 3/4"; its nosing is a millwork detail.
    [landing] = [r for r in rows if r["use"] == "landing"]
    assert (landing["material"], landing["thickness_in"]) == ("floor-oak", 0.75)
