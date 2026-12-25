"""Solid-trade parity between the engine table and the three.js viewer.

``solidMaterials.ts`` imports ``ui/src/generated/vocabulary.json`` (generated from
``SOLID_CATEGORY_TRADE`` by ``emit/vocabulary_manifest.py``), so nothing on the TypeScript
side can disagree with the table. What remains possible is the checked-in JSON going stale
relative to ``SOLID_CATEGORY_TRADE``, which ``test_the_checked_in_manifest_matches_a_fresh_build``
below catches.

The bug this guards against: every ``ResolvedSolid`` handed to the ``concrete`` trade
whatever its category, which files standalone ``Beam``/``Post`` solids away from the studs
and rafters they carry (an authored *ridge* beam is exempt — the resolver re-types it as a
``FramedMember``), and puts routed pipe solids behind the Concrete toggle instead of
Plumbing.
"""

from __future__ import annotations

import json

import pytest
from _helpers import REPO_ROOT

from typehaus.emit.trade_rules import solid_trades
from typehaus.emit.trades import (
    DRAINAGE_CATEGORIES,
    FALLBACK_TRADE,
    SOLID_CATEGORY_TRADE,
    TRADES,
    solid_trade,
)
from typehaus.emit.vocabulary_manifest import build_vocabulary_manifest
from typehaus.resolve.assembly_material import solid_material_ref

VOCABULARY_JSON = REPO_ROOT / "ui" / "src" / "generated" / "vocabulary.json"

# Categories that ride the fallback on purpose, so "unclassified" stays a meaningful signal.
# Keep the reasons in emit/trades.py, next to the table. Currently empty — what is left on
# the concrete fallback is pours and what is cast into them.
DELIBERATELY_UNCLASSIFIED: set[str] = set()


@pytest.fixture(scope="module")
def catlin_solid_categories(catlin_model_ro) -> set[str]:
    return {solid.category.lower() for solid in catlin_model_ro.solids}


def test_every_trade_in_the_table_is_one_the_ui_honours() -> None:
    unknown = sorted(set(SOLID_CATEGORY_TRADE.values()) - TRADES)
    assert not unknown, f"SOLID_CATEGORY_TRADE names trades the UI has no group for: {unknown}"
    assert FALLBACK_TRADE in TRADES


def test_the_checked_in_manifest_matches_a_fresh_build() -> None:
    """ui/src/generated/vocabulary.json is checked into git and is what
    ui/src/three/solidMaterials.ts actually imports for ``SOLID_CATEGORY_TRADE`` — there is
    no longer a second, independently authored TypeScript table to compare against.
    Regenerate the manifest in memory and diff it against the file on disk, to catch the
    checked-in copy going stale relative to ``SOLID_CATEGORY_TRADE``."""
    fresh = build_vocabulary_manifest()
    checked_in = json.loads(VOCABULARY_JSON.read_text())
    for key in ("solidTrades", "solidTradeSets", "solidTradeFallback", "trades",
                "tradeLabels", "tradeGroups", "layerFunctions", "layerFunctionTrades",
                "canvasDomainTrades", "recordFamilyTrades", "solidCategoryLabels",
                "metallicSolidCategories", "roofSkinMemberCategories"):
        assert fresh[key] == checked_in[key], key
    assert fresh["solidTrades"] == checked_in["solidTrades"], (
        "ui/src/generated/vocabulary.json is stale — regenerate it "
        "(typehaus.emit.vocabulary_manifest.write_vocabulary_manifest) after this change to "
        "emit/trades.py")


def test_every_emitted_solid_category_is_classified(catlin_solid_categories) -> None:
    """A new solid category must be routed on purpose, not silently poured into concrete."""
    unclassified = sorted(catlin_solid_categories
                          - set(SOLID_CATEGORY_TRADE)
                          - DELIBERATELY_UNCLASSIFIED)
    assert not unclassified, (
        "these categories fall through to the concrete fallback; route them in "
        f"emit/trades.py or add them to DELIBERATELY_UNCLASSIFIED: {unclassified}")


def test_roof_bay_fill_routes_foam_and_batts_to_their_own_trades(catlin_model_ro) -> None:
    fills = [solid for solid in catlin_model_ro.solids if "-bay-fill-" in solid.uid]
    by_material = {solid.material: solid_trades(solid.category, solid.material) for solid in fills}
    assert by_material["closed-cell-spray-foam"] == ("spray_foam",)
    assert any("fiberglass" in material and trades == ("insulation",)
               for material, trades in by_material.items() if material)


def test_standalone_beams_and_posts_are_framing(catlin_model) -> None:
    """The regression this table was written for: BM-M-HALL and BM-S-HALL rendered under
    Concrete while RB-HOUSE — the same authored element kind — rendered under Framing."""
    by_tag = {solid.tag: solid for solid in catlin_model.solids}
    for tag in ("BM-M-HALL", "BM-S-HALL", "BM-SG-LDGW"):
        assert tag in by_tag, f"fixture regression: the Catlin house lost {tag}"
        assert solid_trade(by_tag[tag].category) == "framing"
    posts = [s for s in catlin_model.solids if s.category == "column"]
    assert posts, "fixture regression: the Catlin house lost its posts"
    assert all(solid_trade(s.category) == "framing" for s in posts)


def test_a_cast_column_is_concrete_in_the_viewer_too(catlin_model) -> None:
    """The material-aware verdict used to live only in ``takeoff/cost_codes``, so the six
    cast piers drew under the Framing toggle while billing to the concrete sub. One rule,
    ``solid_trades``, now serves the viewer, the glTF and the BOM."""
    plan = catlin_model.plan
    posts = [s for s in catlin_model.solids if s.category == "column"]
    by_trade: dict[str, set[str]] = {}
    for solid in posts:
        trade = solid_trades(solid.category, solid_material_ref(plan, solid))[0]
        by_trade.setdefault(trade, set()).add(solid.assembly or "")
    assert "PIER_CONCRETE_12" in by_trade["concrete"]
    assert "SUNKEN_GARDEN_COLUMN_12" in by_trade["concrete"]
    assert "ELM_TIMBER" in by_trade["framing"]
    assert set(by_trade) == {"concrete", "framing"}
    assert solid_trades("column", "concrete") == ("concrete",)
    assert solid_trades("column", "kdat") == ("framing",)
    assert solid_trades("column", None) == ("framing",)


def test_routed_pipe_runs_are_plumbing(catlin_model) -> None:
    pipes = [s for s in catlin_model.solids if s.category.startswith("pipe_")]
    assert pipes, "fixture regression: the Catlin house lost its routed plumbing"
    assert {solid_trade(s.category) for s in pipes
            if s.category != "pipe_refrigerant"} == {"plumbing"}
    assert solid_trade("pipe_refrigerant") == "mechanical"  # a lineset (#139)


def test_the_whole_stormwater_run_is_one_trade(catlin_model) -> None:
    """The whole stormwater run — gutter, leader, sump pit — is one IFC system, though the
    gutter and leader are their own bid (decision #115)."""
    assert solid_trade("sump") == "drainage"
    assert solid_trade("gutter") == solid_trade("downspout") == "gutters"
    assert {"gutter", "downspout", "sump",
            "drain_tile", "french_drain", "drywell",
            "rain_garden_media", "rain_garden_stone", "leader_extension",
            "area_drain", "area_drain_riser", "drain_column"} == DRAINAGE_CATEGORIES
    leaders = [s for s in catlin_model.solids if s.category == "downspout"]
    assert leaders, "fixture regression: the Catlin house lost its downspouts"


def test_solid_trade_falls_back_rather_than_raising() -> None:
    assert solid_trade("no_such_category") == FALLBACK_TRADE
    assert solid_trade(None) == FALLBACK_TRADE
    assert solid_trade("") == FALLBACK_TRADE
    assert solid_trade("  BEAM  ") == "framing"
