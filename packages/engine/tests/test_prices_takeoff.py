"""prices.toml — user-supplied $ / $-range estimates on the takeoff and variant compare.

Type:Haus ships no default prices; these tests cover the loader (load-if-exists, loud on a
malformed file), the range arithmetic, the honest-about-unpriced estimate, and the two CLI
surfaces (`haus takeoff`, `haus variants compare`) with and without the file present.
"""

from __future__ import annotations

import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from typer.testing import CliRunner

from typehaus.pricing.prices import PriceRange, estimate_costs, load_prices
from _helpers import CATLIN, HOUSES, copy_house

_SAMPLE = """\
[framing]
"2x4" = 0.72
"2x6" = { low = 0.95, high = 1.35 }

[sheet_goods]
osb = 22.50

[hardware]
LUS210 = 1.85

[concrete]
slab = { low = 180, high = 240 }

[floor_heat]
electric = 12.0

[placeables]
dishwasher-24 = { low = 700, high = 1100 }
"""


def test_price_range_arithmetic_and_formatting() -> None:
    exact = PriceRange(0.72, 0.72)
    assert exact.is_exact
    assert exact.times(100).fmt() == "$72.00"
    spread = PriceRange(0.95, 1.35)
    assert spread.times(10).fmt() == "$9.50 – $13.50"
    # A negative quantity (a compare delta that removes material) keeps ends sorted.
    negative = spread.times(-10)
    assert (negative.low, negative.high) == (-13.5, -9.5)
    assert negative.fmt(signed=True) == "-$13.50 – -$9.50"
    assert exact.times(10).fmt(signed=True) == "+$7.20"


def test_load_prices_is_load_if_exists(tmp_path: Path) -> None:
    assert load_prices(tmp_path) is None  # no file: no prices, no error
    (tmp_path / "prices.toml").write_text(_SAMPLE)
    prices = load_prices(tmp_path)
    assert prices is not None
    assert prices.framing["2x4"].is_exact
    assert (prices.framing["2x6"].low, prices.framing["2x6"].high) == (0.95, 1.35)
    assert prices.placeables["dishwasher-24"].high == 1100


@pytest.mark.parametrize("body, message", [
    ("[lumber]\n\"2x4\" = 1.0\n", "unknown section"),
    ("[framing]\n\"2x4\" = { low = 2.0, high = 1.0 }\n", "low <= high"),
    ("[framing]\n\"2x4\" = -1.0\n", "negative"),
    ("[framing]\n\"2x4\" = \"cheap\"\n", "must be a number"),
])
def test_a_malformed_prices_file_errors_loudly(tmp_path: Path, body: str, message: str) -> None:
    """A mistyped price must never be silently priced at zero."""
    (tmp_path / "prices.toml").write_text(body)
    with pytest.raises(ValueError) as error:
        load_prices(tmp_path)
    assert message in str(error.value)


def test_estimate_costs_prices_what_it_can_and_confesses_the_rest(tmp_path: Path) -> None:
    (tmp_path / "prices.toml").write_text(_SAMPLE)
    prices = load_prices(tmp_path)
    bom = {
        "framing_by_size": [
            {"profile": "2x4", "order_length_ft": 100},
            {"profile": "2x6", "order_length_ft": 10},
            {"profile": "11.875 I-joist", "order_length_ft": 50},  # unpriced
        ],
        "sheet_goods": [{"material": "osb", "sheets": 4}],
        "hardware": [{"part_number": "LUS210", "count": 10}],
        "structural_solids": [{"category": "slab", "volume_cubic_yards": 2.0}],
        "floor_heat": [{"system": "electric", "wire_length_ft": 10.0}],
        "placeables": [{"type": "dishwasher-24", "count": 1}],
    }
    estimate = estimate_costs(bom, prices)
    framing = estimate["sections"]["framing"]
    assert framing["subtotal"] == {"low": pytest.approx(81.5), "high": pytest.approx(85.5)}
    assert estimate["sections"]["sheet_goods"]["subtotal"]["low"] == pytest.approx(90.0)
    assert estimate["sections"]["concrete"]["subtotal"] == {"low": 360.0, "high": 480.0}
    assert estimate["total"] == {
        "low": pytest.approx(81.5 + 90.0 + 18.5 + 360.0 + 120.0 + 700.0),
        "high": pytest.approx(85.5 + 90.0 + 18.5 + 480.0 + 120.0 + 1100.0),
    }
    assert estimate["unpriced"] == [{"section": "framing", "key": "11.875 I-joist",
                                     "quantity": 50, "unit": "LF"}]
    assert "$" in estimate["total_fmt"]


def _run(*args: str):
    from typehaus.cli.app import app

    return CliRunner().invoke(app, list(args))


@pytest.fixture()
def unpriced_starter(starter_dir: Path, tmp_path: Path) -> Path:
    """A disposable copy of the starter house without the prices it keeps in this repo."""
    house = tmp_path / "house"
    copy_house(starter_dir, house)
    shutil.rmtree(house / "prices", ignore_errors=True)
    (house / "prices.toml").unlink(missing_ok=True)
    return house


@pytest.fixture()
def priced_starter(unpriced_starter: Path) -> Path:
    """The same copy carrying a sample prices.toml."""
    (unpriced_starter / "prices.toml").write_text(_SAMPLE)
    return unpriced_starter


def test_cli_takeoff_reports_dollar_estimates_with_prices_present(priced_starter: Path) -> None:
    result = _run("takeoff", str(priced_starter))
    assert result.exit_code == 0, result.output
    assert "Cost estimate" in result.output
    assert "$" in result.output


def test_cli_takeoff_headline_counts_unpriced_and_strict_exits_1(
        priced_starter: Path) -> None:
    result = _run("takeoff", str(priced_starter), "--summary")
    assert result.exit_code == 0, result.output
    assert "unpriced row group(s)" in result.output.split("construction total", 1)[1]
    assert _run("takeoff", str(priced_starter), "--summary", "--strict").exit_code == 1


def test_a_price_no_row_reads_is_named(priced_starter: Path) -> None:
    with (priced_starter / "prices.toml").open("a") as toml:
        toml.write('\n[wall_penetrations]\nblock = { low = 4, high = 6, unit = "SF" }\n'
                   '[trim_paint]\n"mistyped [key]" = 1.0\n')
    said = " ".join(_run("takeoff", str(priced_starter), "--summary").output.split())
    assert "trim_paint:mistyped [key]" in said
    # The starter's lap-siding blocks name no product, so they price as "block".
    assert "wall_penetrations:block" not in said


def test_a_house_without_a_standard_says_what_is_not_billed(starter_dir: Path) -> None:
    from typehaus.resolve import resolve
    from typehaus.source import load_plan
    from typehaus.takeoff.unmodeled import unmodeled_procurement
    from typehaus.takeoff.wall_penetrations import wall_penetration_takeoff

    def missing(model) -> set:
        return {row["type"] for row in unmodeled_procurement(model)
                if row["units"] and str(row["reason"]).startswith("no ")}

    model, _ = resolve(load_plan(starter_dir).plan)
    assert missing(model) == {"BoxStandard", "PaintStandard"}
    kept = {storey: tuple(e for e in group if e.element_kind != "TrimStandard")
            for storey, group in model.plan.elements.items()}
    bare = replace(model, plan=model.plan.model_copy(update={"elements": kept}))
    assert missing(bare) == {"BoxStandard", "PaintStandard", "TrimStandard"}
    [blocks] = wall_penetration_takeoff(model)
    assert (blocks["item"], blocks["product"], blocks["count"]) == ("block", None, 12)


def test_cli_takeoff_still_works_without_prices() -> None:
    result = _run("takeoff", str(HOUSES / "empty"))
    assert result.exit_code == 0, result.output
    assert "Cost estimate" not in result.output


def test_cli_variants_compare_shows_dollar_ranges(priced_starter: Path) -> None:
    result = _run("variants", "compare", "as-authored", "2x4-ci-vinyl",
                  "--house", str(priced_starter), "--no-checks")
    assert result.exit_code == 0, result.output
    assert "$" in result.output  # the Δ $ (est) column landed
    assert "framing" in result.output


def test_cli_variants_compare_still_works_without_prices(unpriced_starter: Path) -> None:
    result = _run("variants", "compare", "as-authored", "2x4-ci-vinyl",
                  "--house", str(unpriced_starter), "--no-checks")
    assert result.exit_code == 0, result.output
    assert "$" not in result.output


# --- every BOM table is priced, declared a view, or listed unpriced -------------------------
# The estimate refuses to price a rate with nothing to multiply; the mirror of that rule is
# what `unpriced` reports — a table no plan named at all must still surface, or it resolves,
# exports and stays invisible to every cost surface (as catlin's LED run materials once did,
# until [light_run_materials] was given a plan of its own). These three pin the sweep.

def test_a_bom_table_no_plan_reads_surfaces_as_unpriced(tmp_path) -> None:
    """The hole itself: an undeclared table is listed, summed by (key, unit)."""
    (tmp_path / "prices.toml").write_text(_SAMPLE)
    estimate = estimate_costs({
        "framing_by_size": [{"profile": "2x4", "order_length_ft": 100}],
        "gadget_stock": [
            {"item": "tape", "unit": "LF", "quantity": 3.3},
            {"item": "tape", "unit": "LF", "quantity": 6.7},
            {"item": "end_cap", "unit": "EA", "quantity": 4},
        ],
    }, load_prices(tmp_path))
    assert [row for row in estimate["unpriced"] if row["section"] == "gadget_stock"] == [
        {"section": "gadget_stock", "key": "end_cap", "quantity": 4.0, "unit": "EA"},
        {"section": "gadget_stock", "key": "tape", "quantity": 10.0, "unit": "LF"},
    ]
    # Listed, never priced at zero: the total is the framing and nothing else.
    assert estimate["total"] == {"low": pytest.approx(72.0), "high": pytest.approx(72.0)}


def test_a_declared_view_is_not_reported_as_a_hole(tmp_path) -> None:
    """`electrical_devices` is the same objects [placeables] already prices per type."""
    from typehaus.pricing.prices import UNPRICED_VIEWS

    (tmp_path / "prices.toml").write_text(_SAMPLE)
    estimate = estimate_costs({
        "placeables": [{"type": "dishwasher-24", "count": 1}],
        "electrical_devices": [{"kind": "receptacle", "type": "ED-T-RECEP", "count": 40}],
    }, load_prices(tmp_path))
    assert "electrical_devices" in UNPRICED_VIEWS
    assert not [row for row in estimate["unpriced"] if row["section"] == "electrical_devices"]


def test_mirrored_sheathing_bills_once_and_rips_still_bill(tmp_path) -> None:
    """The hung sheet row (also in envelope SF) is skipped and listed; the rip stays priced."""
    (tmp_path / "prices.toml").write_text(
        '[sheet_goods]\n"struct-1-plywood" = 30\n"struct-1-plywood:buck rip" = 20\n'
        '[envelope_layers]\n"struct-1-plywood" = 2.0\n')
    sheet = {"material": "struct-1-plywood", "sheets": 10}
    estimate = estimate_costs({
        "sheet_goods": [
            {**sheet, "scope": "exterior wall", "also_in_envelope_layers": True},
            {**sheet, "scope": "buck rip"}],
        "envelope_layers": [{"scope": "wall", "function": "sheathing",
                             "material": "struct-1-plywood", "net_area_sqft": 100.0}],
    }, load_prices(tmp_path))
    assert estimate["sections"]["sheet_goods"]["subtotal"]["low"] == pytest.approx(200.0)
    assert estimate["sections"]["envelope_layers"]["subtotal"]["low"] == pytest.approx(200.0)
    assert [(r["scope"], r["priced_in"]) for r in estimate["priced_elsewhere"]] == [
        ("exterior wall", "envelope_layers")]
    assert not estimate["unpriced"]


@pytest.mark.catlin
def test_every_catlin_bom_table_is_priced_declared_or_unpriced(
        catlin_model, catlin_areas) -> None:
    """The completeness guarantee, against the real house.

    This is the test a *new* takeoff table trips: it will be neither read by a plan nor
    named in UNPRICED_VIEWS, so it has to show up in `unpriced` — loud by default, which is
    the whole point of the sweep. Fixing it is a one-line decision, not a silent omission.
    """
    from typehaus.pricing.prices import ESTIMATE_PLANS, UNPRICED_VIEWS, estimate_costs
    from typehaus.takeoff import bill_of_materials

    bom = bill_of_materials(catlin_model)
    prices = load_prices(CATLIN)
    estimate = estimate_costs(bom, prices, catlin_areas)
    read = {bom_key for _, bom_key, *_ in ESTIMATE_PLANS}
    listed = {row["section"] for row in estimate["unpriced"]}
    orphans = {
        name for name, table in bom.items()
        if name not in read and name not in UNPRICED_VIEWS
        and isinstance(table, list) and table and name not in listed
    }
    assert not orphans, f"BOM tables reaching no cost surface at all: {sorted(orphans)}"
    # And the table that motivated the sweep has left the report the only honest way: it is
    # PRICED now ([light_run_materials], 2026-09-19), not merely not-an-orphan.
    assert "light_run_materials" in read
    assert "light_run_materials" not in listed


@pytest.mark.catlin
def test_every_catlin_hardware_part_reaches_a_price(catlin_model) -> None:
    """No connector may reach the BOM without a dollar figure in the house's price file.

    The orphan sweep above is per-TABLE: `hardware` is priced, so a new part number inside it
    is invisible there — it lands in `unpriced` as one row among fifty and nobody reads it.
    This is the per-PART twin, and it is the acceptance test for adding hardware: a rule that
    bills an LTP4 the price file has never heard of fails here, at the part, by name.

    Deliberately asserted against `houses/catlin` rather than a fixture. The engine ships no
    prices (`plans/01-decisions.md` #28), so "is this part priced" is only ever a question
    about a real house, and the reference house is the one held to a complete answer.
    """
    from typehaus.takeoff.hardware import hardware_takeoff

    prices = load_prices(CATLIN)
    missing = sorted({str(row["part_number"]) for row in hardware_takeoff(catlin_model)
                      if row["count"] and str(row["part_number"]) not in prices.hardware})
    assert not missing, (
        "hardware billed but not priced — add a [hardware] row keyed on the part number "
        f"in houses/catlin/prices.toml: {missing}")


# --- three tables the model resolves fully but nothing prices without a price section -------
#
# The model resolves both the route and the wire for ``conductors`` (and the equivalent for
# ``solar_modules`` and ``data_raceways``); what's missing without a price section is the
# price, not the quantity.

def test_the_three_new_electrical_sections_join_their_tables(tmp_path) -> None:
    (tmp_path / "prices.toml").write_text("""
[conductors]
"1" = 0.30
"2" = 0.80
[solar_modules]
"Aptos 440 W module" = 3.00
[data_raceways]
"data" = 4.00
"spare" = 5.00
""")
    prices = load_prices(tmp_path)
    assert prices is not None
    from typehaus.pricing.prices import estimate_costs

    estimate = estimate_costs({
        "conductors": [{"poles": 1, "length_ft": 2_000.0},
                       {"poles": 2, "length_ft": 1_000.0}],
        "solar_modules": [{"product": "Aptos 440 W module", "panels": 12, "watts": 5_280.0}],
        "data_raceways": [{"service": "data", "length_ft": 200.0},
                          {"service": "spare", "length_ft": 28.0}],
    }, prices)
    assert estimate["sections"]["conductors"]["subtotal"]["low"] == 1_400.0
    # $/W, which is how the trade quotes and the one place a modelled quantity meets the
    # trade's own unit exactly.
    solar = estimate["sections"]["solar_modules"]["rows"][0]
    assert (solar["quantity"], solar["unit"]) == (5_280.0, "W")
    assert estimate["sections"]["data_raceways"]["subtotal"]["low"] == 940.0


def test_solar_is_a_dict_and_solar_modules_is_the_priced_view(catlin_model) -> None:
    """Every ``ESTIMATE_PLANS`` entry reads a LIST, and ``solar`` is a dict of summaries —
    panel and watt totals and the per-string cold-Voc check. Both keys ship: the dict is the
    UI's contract and the list is what carries a price."""
    from typehaus.takeoff.bom import bill_of_materials

    bom = bill_of_materials(catlin_model)
    assert isinstance(bom["solar"], dict) and isinstance(bom["solar_modules"], list)
    assert bom["solar_modules"] == bom["solar"]["by_product"]


def test_data_raceways_and_conduit_partition_the_runs(catlin_model) -> None:
    """The double-count this section could make, checked against the house rather than
    asserted in a comment. ``conduit_takeoff`` skips every run whose service is data or
    unset; ``data_raceway_takeoff`` takes exactly those. No run may bill in both."""
    from typehaus.takeoff.bom import bill_of_materials

    bom = bill_of_materials(catlin_model)
    power = {tag for row in bom["conduit"] for tag in row["tags"]}
    low_voltage = {tag for row in bom["data_raceways"] for tag in row["tags"]}
    assert power and low_voltage and not (power & low_voltage)


def test_duct_prices_qualify_on_diameter_and_fall_back_through_shorter_keys() -> None:
    """``[ducts]`` keys on ``system:material:diameter_in``, most specific first.

    Three things are pinned here, and each one has failed silently in this section before:

    * the exact spelling is ``:3.0``, not ``:3``. ``takeoff/mep.py`` rounds ``diameter_in``
      to 2 dp and the key is built with ``str()`` on that value, so a ``:3`` row matches
      nothing, falls back to the blend and reports no error at all;
    * a diameter the house has not priced falls back to the ``material``-qualified row, and
      a material the model never named (an empty string, which is what the sheet-metal
      trunks carry) falls back to the bare one. That fallback is why widening the qualifier
      cannot change the meaning of any price file already written;
    * the resolved key is *returned*, because ``unpriced`` and the CSV name what they
      looked up.
    """
    from typehaus.pricing.prices import candidate_keys, rate_for

    assert candidate_keys("supply", ("semi_rigid", 3.0)) == [
        "supply:semi_rigid:3.0", "supply:semi_rigid", "supply"]
    # A falsy qualifier truncates rather than spelling `supply::3.0`.
    assert candidate_keys("supply", ("", 3.0)) == ["supply"]

    prices = _prices_from("""
[ducts]
"supply" = 10.0
"supply:semi_rigid" = 5.0
"supply:semi_rigid:3.0" = 2.0
""")
    assert rate_for(prices, "ducts", "supply", ("semi_rigid", 3.0))[0] == \
        "supply:semi_rigid:3.0"
    assert rate_for(prices, "ducts", "supply", ("semi_rigid", 3.0))[1].low == 2.0
    # 6" is not priced, so the material row governs — not the bare one.
    assert rate_for(prices, "ducts", "supply", ("semi_rigid", 6.0))[0] == "supply:semi_rigid"
    # The trunks name no material at all.
    assert rate_for(prices, "ducts", "supply", ("", 0.0))[0] == "supply"
    # And ``:3`` is exactly the miss the comment in prices.toml warns about.
    assert rate_for(prices, "ducts", "supply", ("semi_rigid", 3))[0] == "supply:semi_rigid"
    # Pipe runs chain the same way: copper prices apart, a PEX run (no material) stays bare.
    pipes = _prices_from('[pipe_runs]\n"water_hot" = 1.0\n"water_hot:copper" = 4.0\n')
    assert rate_for(pipes, "pipe_runs", "water_hot", ("copper", 0.75))[0] == "water_hot:copper"
    assert rate_for(pipes, "pipe_runs", "water_hot", ("", 0.5))[0] == "water_hot"


def _prices_from(body: str):
    """A ``Prices`` built from a literal TOML body, via a throwaway house directory."""
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "prices.toml").write_text(body)
        prices = load_prices(Path(tmp))
    assert prices is not None
    return prices


def _estimate_with_retired(tmp_path: Path, retired: str = "") -> tuple:
    """The sample file plus an optional ``[retired]`` block, priced against one BOM row."""
    (tmp_path / "prices.toml").write_text(_SAMPLE + retired)
    prices = load_prices(tmp_path)
    bom = {"framing_by_size": [{"profile": "2x4", "order_length_ft": 100}]}
    return estimate_costs(bom, prices), prices


def test_unused_price_rows_reports_the_mirror_of_unpriced(tmp_path: Path) -> None:
    """A price with no quantity — the half nothing could see.

    ``rate_for`` is called per BOM ROW, so a key no row visits is never looked up: a renamed
    material, a deleted element's row, a typo all price exactly nothing and say exactly
    nothing, while the row still LOOKS like coverage. ``unpriced`` is the other direction (a
    quantity with no price) and has always been reported.
    """
    estimate, _ = _estimate_with_retired(tmp_path)
    rows = estimate.get("unused_price_rows")
    assert rows is not None, "the estimate must carry the lint even when it is empty"
    assert all({"section", "key"} <= set(row) for row in rows)
    reported = {(r["section"], r["key"]) for r in rows}
    # The one row a quantity actually visited is NOT here; its unvisited sibling is.
    assert ("framing", "2x4") not in reported
    assert ("framing", "2x6") in reported
    # Meta tables describe the file rather than price a row, so they are out of scope.
    assert not [r for r in rows if r["section"] in ("basis", "basis_notes", "retired")]


def test_a_declared_retired_row_leaves_the_report_and_moves_no_money(tmp_path: Path) -> None:
    """``[retired]`` is the opt-out that turns ~100 dead keys into a readable report.

    A house keeps a retired product's row on purpose (catlin's ``glazed-green-brick``
    convention), so without a declaration the lint is noise nobody reads twice. The declared
    key must leave the report — and the section is pure metadata, so it cannot move a total.
    """
    plain, _ = _estimate_with_retired(tmp_path)
    declared, prices = _estimate_with_retired(
        tmp_path, '\n[retired]\n"framing:2x6" = "kept as a documented revert"\n')

    assert prices.retired == {"framing:2x6": "kept as a documented revert"}
    before = {(r["section"], r["key"]) for r in plain["unused_price_rows"]}
    after = {(r["section"], r["key"]) for r in declared["unused_price_rows"]}
    assert ("framing", "2x6") in before
    assert before - after == {("framing", "2x6")}
    # Metadata only: declaring a row retired must not move a single number.
    assert declared["total"] == plain["total"]
