"""Dated price sheets: which one prices a row, and what the estimate says about it (#193)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from typehaus.pricing.price_file import load_prices
from typehaus.pricing.prices import estimate_costs
from typehaus.resolve import resolve
from typehaus.source import load_plan
from typehaus.takeoff import bill_of_materials
from typehaus.takeoff.estimate_csv import estimate_rows

_REPO = Path(__file__).resolve().parents[3]


def _house(tmp_path: Path, prices: str = "", **sheets: str) -> Path:
    """``house_<stem>`` and ``shared_<stem>`` keywords become sheets in those folders."""
    house = tmp_path / "houses" / "h"
    (house / "prices").mkdir(parents=True)
    (tmp_path / "prices").mkdir()
    (house / "prices.toml").write_text(
        prices or '[book]\nuse = ["../../prices"]\nplace = "US-MN"\nas_of = 2026-12-24\n')
    for name, body in sheets.items():
        layer, _, stem = name.partition("_")
        folder = house / "prices" if layer == "house" else tmp_path / "prices"
        (folder / f"{stem}.toml").write_text(body)
    return house


def _sheet(kind: str, day: str, row: str, place: str = "US", extra: str = "") -> str:
    return (f'[sheet]\nkind = "{kind}"\ndate = {day}\nplace = "{place}"\nseller = "S"\n{extra}\n'
            f"[framing]\n{row}\n")


def _low(house: Path, key: str = "2x6") -> float | None:
    price = load_prices(house).framing.get(key)
    return None if price is None else price.low


@pytest.mark.parametrize(("sheets", "expected"), [
    # the house's own sheet beats a newer shared one
    ({"house_a": _sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'),
      "shared_b": _sheet("retail", "2026-12-01", '"2x6" = { material = 2 }')}, 1),
    # sourced beats guess, though the guess is newer
    ({"shared_a": _sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'),
      "shared_b": _sheet("guess", "2026-12-01", '"2x6" = { material = 2 }')}, 1),
    # nearer beats newer
    ({"shared_a": _sheet("retail", "2026-01-01", '"2x6" = { material = 1 }', "US-MN"),
      "shared_b": _sheet("retail", "2026-12-01", '"2x6" = { material = 2 }')}, 1),
    # newest on or before as_of
    ({"shared_a": _sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'),
      "shared_b": _sheet("retail", "2026-12-01", '"2x6" = { material = 2 }'),
      "shared_c": _sheet("retail", "2026-12-25", '"2x6" = { material = 3 }')}, 2),
    # another state's price is never used unpinned
    ({"shared_a": _sheet("retail", "2026-12-01", '"2x6" = { material = 1 }', "US-CA")}, None),
])
def test_selection_order(tmp_path, sheets, expected) -> None:
    assert _low(_house(tmp_path, **sheets)) == expected


def test_a_pin_beats_the_order_and_an_inline_row_beats_the_pin(tmp_path) -> None:
    head = '[book]\nuse = ["../../prices"]\nplace = "US-MN"\nas_of = 2026-06-01\n'
    pins = '[pins]\n"framing:2x6" = "ca"\n'
    house = _house(tmp_path, head + pins,
                   house_a=_sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'),
                   shared_ca=_sheet("retail", "2026-12-01", '"2x6" = { material = 2 }', "US-CA"))
    assert _low(house) == 2
    (house / "prices.toml").write_text(head + pins + '[framing]\n"2x6" = 5\n')
    assert _low(house) == 5
    (house / "prices.toml").write_text(head + '[pins]\n"framing:2x6" = "gone"\n')
    assert _low(house) == 1
    assert "matches no sheet" in load_prices(house).book.notices[0]


def test_halves_are_chosen_separately_and_a_lone_half_never_replaces_installed(tmp_path) -> None:
    house = _house(tmp_path, shared_a=_sheet(
        "guide", "2026-01-01", '"2x6" = { material = 1, labour = 4 }\n"2x8" = { installed = 9 }'),
        shared_b=_sheet("retail", "2026-06-01",
                        '"2x6" = { material = 2 }\n"2x8" = { material = 3 }'))
    prices = load_prices(house)
    split = prices.framing["2x6"]
    assert (split.material.low, split.labour.low, split.low) == (2, 4, 6)
    assert [(s.part, s.sheet) for s in split.sources] == [("material", "b"), ("labour", "a")]
    assert prices.framing["2x8"].low == 9 and prices.framing["2x8"].basis == "installed"
    assert any("installed price" in notice for notice in prices.book.notices)
    # once the other half exists too, the newer split replaces the installed price
    (house / "prices" / "c.toml").write_text(
        _sheet("guide", "2026-07-01", '"2x8" = { labour = 5 }'))
    assert load_prices(house).framing["2x8"].low == 8


def test_halves_in_different_units_and_dropped_labour_are_errors(tmp_path) -> None:
    head = '[sheet]\nkind = "retail"\ndate = 2026-01-01\n'
    house = _house(tmp_path, house_a=head + "[concrete]\nslab = { material = 1, unit = 'SF' }\n",
                   house_b=head + "[concrete]\nslab = { labour = 1 }\n")
    with pytest.raises(ValueError, match="same unit"):
        load_prices(house)
    (house / "prices" / "b.toml").unlink()
    sheet = house / "prices" / "a.toml"
    sheet.write_text(head + '[framing]\n"2x4" = { material = 1, labour = 1 }\n'
                            '"2x4:kdat" = { material = 2 }\n')
    with pytest.raises(ValueError, match="labour = 0"):
        load_prices(house)
    sheet.write_text(sheet.read_text().replace("material = 2", "material = 2, labour = 0"))
    assert load_prices(house).framing["2x4:kdat"].low == 2


def test_a_shops_labour_is_a_guess_and_any_source_beats_any_guess(tmp_path) -> None:
    house = _house(
        tmp_path,
        house_a=_sheet("retail", "2026-06-01", '"2x6" = { material = 1, labour = 5 }\n'
                       '"2x8" = { material = 1, labour = 5, labour_kind = "quote" }'),
        shared_b=_sheet("guide", "2026-01-01", '"2x6" = { material = 2, labour = 4 }\n'
                        '"2x8" = { material = 2, labour = 4 }'))
    framing = load_prices(house).framing
    # the house's shelf price stands, and its guessed labour gives way to a shared source
    assert (framing["2x6"].material.low, framing["2x6"].labour.low) == (1, 4)
    assert framing["2x8"].labour.low == 5


def test_buys_divides_the_price_as_sold(tmp_path) -> None:
    head = '[sheet]\nkind = "retail"\ndate = 2026-01-01\n[hardware]\n'
    house = _house(tmp_path, house_a=head + 'SCREW = { material = 50, buys = "250 ea" }\n')
    assert load_prices(house).hardware["SCREW"].low == pytest.approx(0.2)
    (house / "prices" / "a.toml").write_text(
        head + 'SCREW = { material = 50, buys = "5 lb" }\n')
    with pytest.raises(ValueError, match="billed by the ea"):
        load_prices(house)


def test_a_missing_folder_is_a_notice_and_unpriced_rows(tmp_path) -> None:
    house = _house(tmp_path, '[book]\nuse = ["../elsewhere"]\nplace = "US"\n')
    prices = load_prices(house)
    assert "'../elsewhere' was not found" in prices.book.notices[0]
    estimate = estimate_costs(_BOM, prices)
    assert estimate["total"]["high"] == 0 and len(estimate["unpriced"]) == 1


def test_shared_sheets_may_not_carry_allowances(tmp_path) -> None:
    body = '[sheet]\nkind = "guess"\n[allowances]\npermit = { installed = 900 }\n'
    with pytest.raises(ValueError, match="one house's own scope"):
        load_prices(_house(tmp_path / "x", shared_a=body))
    assert load_prices(_house(tmp_path / "y", house_a=body)).allowances["permit"].low == 900


_BOM = {"framing_by_size": [{"profile": "2x6", "order_length_ft": 100.0}]}


def test_the_estimate_says_what_it_rests_on(tmp_path) -> None:
    house = _house(
        tmp_path, shared_a=_sheet("quote", "2026-01-01", '"2x6" = { labour = 3 }',
                                  extra="valid_until = 2026-02-01"),
        shared_b=_sheet("retail", "2026-12-01", '"2x6" = { material = 1, tax_included = true }'),
        shared_c=_sheet("retail", "2026-12-01", '"2x6" = { material = 2, tax_included = true }'))
    estimate = estimate_costs(_BOM, load_prices(house))
    facts = estimate["provenance"]
    assert {k: v["high"] for k, v in facts["by_kind"].items()} == {"quote": 300, "retail": 200}
    assert set(facts["by_age"]) == {"90 days or less", "181 days to a year"}
    assert facts["expired"][0]["valid_until"] == "2026-02-01"
    assert facts["ties"][0]["files"] == ["../../prices/b.toml", "../../prices/c.toml"]
    assert estimate["sections"]["framing"]["rows"][0]["tax_included"] is True
    row = estimate_rows(estimate)[0]
    assert (row["price_date"], row["price_kind"]) == ("2026-12-01; 2026-01-01", "retail; quote")


def test_a_house_without_sheets_is_untouched(tmp_path) -> None:
    (tmp_path / "prices.toml").write_text('[framing]\n"2x6" = 1\n')
    prices = load_prices(tmp_path)
    estimate = estimate_costs(_BOM, prices)
    assert prices.book is None and "provenance" not in estimate
    assert "sources" not in estimate["sections"]["framing"]["rows"][0]


def test_private_sheets_price_the_house_and_stay_out_of_git(tmp_path) -> None:
    house = _house(tmp_path, shared_a=_sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'))
    (house / "prices" / "private").mkdir()
    (house / "prices" / "private" / "q.toml").write_text(
        _sheet("quote", "2026-01-01", '"2x6" = { material = 7 }'))
    assert _low(house) == 7
    for path in ("prices/private/q.toml", "houses/catlin/prices/private/q.toml"):
        assert subprocess.run(["git", "check-ignore", "-q", path], cwd=_REPO).returncode == 0


def test_the_public_bundle_leaves_every_price_file_out(tmp_path) -> None:
    house = _house(tmp_path, shared_a=_sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'),
                   house_b=_sheet("retail", "2026-01-01", '"2x6" = { material = 1 }'))
    (house / "preferences.toml").write_text("")
    script = (f"import {{ houseFiles }} from '{_REPO}/ui/scripts/house-files.mjs';"
              f"for (const pub of [true, false]) console.log(Object.keys("
              f"houseFiles('{house}', '{tmp_path}/prices', pub)).sort().join(' '));")
    out = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True,
                         text=True, check=True).stdout.splitlines()
    assert out[0] == "preferences.toml"
    assert out[1] == "../../prices/a.toml preferences.toml prices.toml prices/b.toml"


def test_starter_is_priced_from_the_shared_sheets_alone(tmp_path, starter_dir) -> None:
    """The sheets carry over: three lines of policy price a house with none of its own."""
    model, _ = resolve(load_plan(starter_dir).plan)
    house = tmp_path / "houses" / "h"
    house.mkdir(parents=True)
    shutil.copytree(_REPO / "prices", tmp_path / "prices",
                    ignore=shutil.ignore_patterns("private"))
    (house / "prices.toml").write_text(
        '[book]\nuse = ["../../prices"]\nplace = "US-MN"\nas_of = 2026-12-24\n')
    estimate = estimate_costs(bill_of_materials(model), load_prices(house))
    assert estimate["total"]["low"] > 0
    rows = [r for s in estimate["sections"].values() for r in s["rows"]]
    assert all(source["file"].startswith("../../prices/")
               for r in rows for source in r.get("sources", ()))
