from types import SimpleNamespace

import pytest

from typehaus.takeoff.cladding_trim import cladding_trim_takeoff


def test_inventory_groups_stock_by_part_and_length():
    def piece(tag, stock, length):
        return SimpleNamespace(category="cladding_trim", product="WIDE_OUTSIDE_CORNER",
                               trim_stock_length_in=stock, trim_length_m=length, tag=tag)

    model = SimpleNamespace(plan=None, solids=[piece("long", 243.0, 5.0),
                                    piece("short-a", 122.0, 1.0),
                                    piece("short-b", 122.0, 2.0)])
    rows = [r for r in cladding_trim_takeoff(model) if r["kind"] == "trim"]
    assert [(row["part"], row["stock_length_in"], row["count"]) for row in rows] == [
        ("58132XX", 122.0, 2), ("58136XX", 243.0, 1),
    ]
    assert rows[0]["cut_length_ft"] == pytest.approx(3.0 / 0.3048, abs=0.01)


def test_inventory_rejects_missing_stock_metadata():
    model = SimpleNamespace(plan=None, solids=[SimpleNamespace(category="cladding_trim", product=None,
                                                    trim_length_m=None,
                                                    trim_stock_length_in=None, tag="missing")])
    with pytest.raises(ValueError, match="missing"):
        cladding_trim_takeoff(model)


def test_a_rake_face_past_the_stock_leg_is_a_row_not_a_crash():
    from typehaus.takeoff.cladding_trim import TrimRows, _rake

    rows = TrimRows()
    _rake(rows, 3.0, "RF:rake-lo-0", 3.0, barge=True)
    [row] = rows.finish()
    assert row["part"].startswith("custom-rake-edge") and row["unit"] == "LF"


def test_a_metal_ridge_that_names_no_ridge_kit_bills_no_image_ii_part(monkeypatch):
    from types import SimpleNamespace as NS

    from typehaus.takeoff import cladding_trim

    cap = NS(category="ridge_cap", connection="ridge:closed-cap", child_key="ridge",
             material="steel", length_m=3.0)
    monkeypatch.setattr(cladding_trim, "image_ii_covering", lambda *_: False)
    monkeypatch.setattr(cladding_trim, "image_ii_ridge", lambda *_: False)
    rows = cladding_trim.TrimRows()
    model = NS(roofs=[NS(tag="RF", members=[cap])])
    cladding_trim.roof_edge_rows(model, rows)
    assert [row["part"] for row in rows.finish()] == ["formed-ridge-cap-steel"]
