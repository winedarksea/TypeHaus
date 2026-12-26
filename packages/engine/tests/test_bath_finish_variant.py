"""The finish override swaps every themed product, keeping types, placement and plumbing fixed."""

from _helpers import CATLIN

from typehaus.source import load_plan

SWAPS = {
    "PROD-MOEN-6702": "PROD-MOEN-6702BN",
    "PROD-DELTA-T14459": "PROD-DELTA-T14459-SS",
    "PROD-DELTA-52535": "PROD-DELTA-52535-SS",
    "PROD-MOEN-YG0412CH": "PROD-MOEN-YG0412BN",
    "PROD-KINGSTON-CC2101": "PROD-KINGSTON-CC2108",
}
THEMED_FURNITURE = {
    "FT-MOEN-ALIGN-TOWEL-HOOK-THEME": ("PROD-MOEN-YB0403CH", "PROD-MOEN-YB0403BN"),
    "FT-TP-FLOOR-THEME": ("PROD-KINGSTON-CC2101", "PROD-KINGSTON-CC2108"),
}


def _swapped(value, key=""):
    if isinstance(value, dict):
        return {k: _swapped(v, k) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(_swapped(v, key) for v in value)
    if key == "product_ref":
        return SWAPS.get(value, value)
    return {("finish", "chrome"): "brushed-nickel",
            ("faucet", "faucet-chrome"): "faucet-brushed-nickel"}.get((key, value), value)


def test_brushed_nickel_changes_only_the_themed_products(catlin_plan):
    variant = load_plan(CATLIN, parameter_overrides={"finish.bath_theme": "brushed-nickel"}).plan
    assert variant is not None
    before = {entry.tag: entry for entry in catlin_plan.library.fixture_types}
    after = {entry.tag: entry for entry in variant.library.fixture_types}
    changed = {tag for tag in before if before[tag] != after[tag]}
    assert len(changed) == 5  # four vanity types and the suite's tub-shower
    assert "FX-TUBSHOWER-60-DIVERTED-RH" in changed
    for tag in changed:
        assert after[tag].model_dump() == _swapped(before[tag].model_dump())
    products = {entry.tag for entry in variant.library.products}
    assert set(SWAPS) | set(SWAPS.values()) <= products

    before, after = ({entry.tag: entry for entry in plan.library.furniture_types}
                     for plan in (catlin_plan, variant))
    assert {tag: (before[tag].product_ref, after[tag].product_ref)
            for tag in before if before[tag] != after[tag]} == THEMED_FURNITURE
    assert tuple(variant.all_elements()) == tuple(catlin_plan.all_elements())
