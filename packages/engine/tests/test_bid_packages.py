"""A bid package is an unpriced per-trade view of the BOM (decision #71).

    .venv/bin/python -m pytest packages/engine/tests/test_bid_packages.py --bless

rewrites the framing golden from the current build; read the diff before committing it.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from _helpers import CATLIN, HOUSES, REPO_ROOT, copy_house
from typer.testing import CliRunner

from typehaus.cli.app import app
from typehaus.emit.draw.view_index import view_index
from typehaus.pricing.prices import ESTIMATE_PLANS
from typehaus.takeoff.bid_package import build_bid_packages, is_mirrored
from typehaus.takeoff.bid_recipes import RECIPES, SHAPES, _validate
from typehaus.takeoff.bom import bill_of_materials
from typehaus.takeoff.bom_walk import walk_bom
from typehaus.takeoff.labels import LabelIndex
from typehaus.takeoff.solid_sections import SOLID_SECTIONS
from typehaus.vocabulary.trades import TRADES

GOLDEN = REPO_ROOT / "packages" / "engine" / "tests" / "fixtures" / "bid_goldens" / "framing.md"
runner = CliRunner()


def test_every_recipe_and_shape_names_a_real_section_and_trade() -> None:
    _validate()
    sections = {plan[0] for plan in ESTIMATE_PLANS}
    assert set(SHAPES) <= sections
    assert set(RECIPES) <= TRADES
    for recipe in RECIPES.values():
        assert set(recipe.section_order) <= sections


@pytest.fixture(scope="module")
def packages(catlin_solar_model):
    bom = bill_of_materials(catlin_solar_model)
    labels = LabelIndex.from_plan(catlin_solar_model.plan)
    return bom, build_bid_packages(catlin_solar_model, bom, labels=labels,
                                   views=view_index(catlin_solar_model))


def test_every_bom_row_lands_in_exactly_one_package(packages) -> None:
    """Every walked row is in exactly one package, except the solids whose product is
    billed in a dedicated section (a pipe's volume beside the pipe by the foot) and the
    unresolved floor-finish row — those are left out on purpose, never doubled."""
    bom, built = packages
    walked = [(item.section, item.qualified_key) for item in walk_bom(bom)
              if not is_mirrored(item)]
    placed = [(line.section, line.key) for p in built.values() for line in p.lines]
    # A lumber size is one line per stock length (→ takeoff/lumber_order): one key, many sticks.
    framing = [pair for pair in placed if pair[0] == "framing"]
    assert set(framing) == {pair for pair in walked if pair[0] == "framing"}
    assert sorted(set(placed) - set(framing)) == sorted(set(walked) - set(framing))
    assert len(placed) - len(framing) == len([pair for pair in walked if pair[0] != "framing"])
    assert set(built) <= TRADES
    mirrored = [item for item in walk_bom(bom) if is_mirrored(item)]
    sections = (*SOLID_SECTIONS, "floor_finishes")
    assert mirrored and all(item.section in sections for item in mirrored)


def test_quantities_take_the_unit_a_sub_quotes_in(packages) -> None:
    """audit:2026-09-12 — a wood beam is board feet, brick is wall face, a PV module is a
    module, a truss is a truss, aggregate under the green is a yard."""
    _bom, built = packages
    by_key = {(line.section, line.key): line for p in built.values() for line in p.lines}
    assert by_key[("timber", "beam:BEAM_KDAT")].unit == "bf"
    # The fireplace surround: the house's one brick since the court face went LP (2026-11-24).
    assert by_key[("wall_structure", "FIREPLACE_BRICK_WYTHE:brown-brick")].unit == "SF"
    aptos = "Aptos DNA-108-BF10-410W (datasheet 06/2025), 67.7 x 44.6 x 1.3 in"
    assert by_key[("solar_modules", aptos)].unit == "ea"
    assert by_key[("framing", "24 roof truss")].unit == "ea"
    assert by_key[("envelope_layers", "usga-choker-sand:2.0")].unit == "cy"
    footing = next(line for line in built["concrete"].lines if line.key.startswith("footing"))
    assert footing.unit == "cy"
    assert ("solids", "pipe_drain") not in by_key


def test_unpriced_by_default_and_priced_needs_an_estimate(packages, catlin_solar_model) -> None:
    _bom, built = packages
    for package in built.values():
        assert not package.priced
        assert all(line.total is None and line.unit_price is None for line in package.lines)
        assert "total" not in package.as_dict()
    with pytest.raises(ValueError):
        build_bid_packages(catlin_solar_model, bill_of_materials(catlin_solar_model), priced=True,
                           views=view_index(catlin_solar_model))


def test_the_framing_package_reads_as_a_cut_list(packages) -> None:
    _bom, built = packages
    framing = built["framing"]
    assert framing.groups[0].section == "framing"
    lumber = framing.groups[0].lines
    assert {line.unit for line in lumber} == {"pc", "ea"}
    assert any("PET" in line.description for line in lumber)
    assert all(line.application for line in lumber)
    assert all("(" in line.description for line in lumber)
    assert "S-100" in framing.sheets
    # The derived details are on shared sheets of their own, and the model alone finds them.
    assert any(number.startswith("A-54") for number in framing.sheets)


def _strip_hash(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not line.startswith("**Model hash:**"))


def test_framing_golden(request, tmp_path: Path) -> None:
    out = tmp_path / "framing.md"
    result = runner.invoke(app, ["bids", str(CATLIN), "--trade", "framing", "--md", str(out)])
    assert result.exit_code == 0, result.output
    rendered = out.read_text(encoding="utf-8")
    if request.config.getoption("--bless"):
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text(rendered, encoding="utf-8")
        pytest.skip("blessed the framing bid golden")
    assert GOLDEN.exists(), "no golden yet — run with --bless"
    assert _strip_hash(rendered) == _strip_hash(GOLDEN.read_text(encoding="utf-8"))


def test_priced_is_refused_without_prices() -> None:
    result = runner.invoke(app, ["bids", str(HOUSES / "empty"), "--priced"])
    assert result.exit_code == 2

pytestmark = pytest.mark.slow


def test_a_house_with_no_walls_yet_still_prints_its_packages(tmp_path: Path) -> None:
    house = str(copy_house(HOUSES / "empty", tmp_path / "empty"))
    for args in (["bids", house, "--all", "--out", str(tmp_path / "bids")], ["handoff", house]):
        result = CliRunner().invoke(app, args)
        assert result.exit_code == 0, result.output
    printed = CliRunner().invoke(app, ["print3d", house])
    assert printed.exit_code == 1 and "nothing to print yet" in printed.output
