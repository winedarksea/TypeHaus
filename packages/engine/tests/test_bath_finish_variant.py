"""The finish override swaps every themed product, keeping types, placement and plumbing fixed."""

from _helpers import CATLIN

from typehaus.model.canvas import canvas_object_types
from typehaus.source import load_plan

SWAPS = {
    "PROD-MOEN-6702": "PROD-MOEN-6702BN",
    "PROD-DELTA-T14459": "PROD-DELTA-T14459-SS",
    "PROD-DELTA-52535": "PROD-DELTA-52535-SS",
    "PROD-MOEN-YG0412CH": "PROD-MOEN-YG0412BN",
    "PROD-KINGSTON-CC2101": "PROD-KINGSTON-CC2108",
    "PROD-MOEN-T393": "PROD-MOEN-T393BN",
    "PROD-DELTA-T17T": "PROD-DELTA-T17T-SS",
    "PROD-MOEN-26008": "PROD-MOEN-26008SRN",
}
THEMED_FURNITURE = {
    "FT-MOEN-ALIGN-TOWEL-HOOK-THEME": ("PROD-MOEN-YB0403CH", "PROD-MOEN-YB0403BN"),
    "FT-TP-FLOOR-THEME": ("PROD-KINGSTON-CC2101", "PROD-KINGSTON-CC2108"),
    "FT-MOEN-ALIGN-BATH-TOWEL-THEME": ("PROD-MOEN-YB0424CH", "PROD-MOEN-YB0424BN"),
    "FT-MOEN-ALIGN-TP-THEME": ("PROD-MOEN-YB0408CH", "PROD-MOEN-YB0408BN"),
    "FT-GRAB-24-V-THEME": ("PROD-MOEN-YG0424CH", "PROD-MOEN-YG0424BN"),
}


def _swapped(value, key=""):
    if isinstance(value, dict):
        return {k: _swapped(v, k) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(_swapped(v, key) for v in value)
    if key == "product_ref":
        return SWAPS.get(value, value)
    return {("finish", "chrome"): "brushed-nickel",
            **{(role, "faucet-chrome"): "faucet-brushed-nickel"
               for role in ("faucet", "metal", "chrome")}}.get((key, value), value)


def test_brushed_nickel_changes_only_the_themed_products(catlin_plan):
    variant = load_plan(CATLIN, parameter_overrides={"finish.bath_theme": "brushed-nickel"}).plan
    assert variant is not None
    before = {entry.tag: entry for entry in catlin_plan.library.fixture_types}
    after = {entry.tag: entry for entry in variant.library.fixture_types}
    changed = {tag for tag in before if before[tag] != after[tag]}
    assert len(changed) == 8  # four vanity types, both tubs, Bath2's filler and shower
    assert "FX-TUBSHOWER-60-DIVERTED-RH" in changed
    for tag in changed:
        assert after[tag].model_dump() == _swapped(before[tag].model_dump())
    products = {entry.tag: entry for entry in variant.library.products}
    assert set(SWAPS) | set(SWAPS.values()) <= set(products)
    # Named by one tag in both finishes: the model under it changes.
    assert products["PROD-KOHLER-7272"].model == "K-7272-BN"
    assert products["PROD-DREAMLINE-FLEX-3272"].model == "SHDR-22327200-04"
    lights = {entry.tag: entry for entry in variant.library.electrical_device_types}
    assert lights["ED-T-LT-MIRROR-DAY"].product_ref == "PROD-HINKLEY-54623BN"

    before, after = ({entry.tag: entry for entry in plan.library.furniture_types}
                     for plan in (catlin_plan, variant))
    assert {tag: (before[tag].product_ref, after[tag].product_ref)
            for tag in before if before[tag] != after[tag]} == THEMED_FURNITURE
    assert tuple(variant.all_elements()) == tuple(catlin_plan.all_elements())

    # The colours the 3D view is served: nothing placed keeps a chrome or grey finish.
    placed = {getattr(e, "type_ref", None) for e in variant.all_elements()}
    themed = changed | set(THEMED_FURNITURE) | {"ED-T-LT-MIRROR-DAY", "ED-T-LT-KARLIE-3-THEME"}
    themed &= placed  # FX-CHULTON-30 is catalog only
    assert set(THEMED_FURNITURE) <= themed and "FX-SHOWER-36-THERMO-COMBO" in themed
    before, after = ({t["tag"]: t["model_parts"] for t in canvas_object_types(p, parts_for=themed)}
                     for p in (catlin_plan, variant))
    for tag in themed:
        assert [p["color"] for p in before[tag]] != [p["color"] for p in after[tag]], tag
        stale = {p["color"] for p in after[tag] if p.get("material_ref", "").startswith("faucet-")}
        assert stale <= {"#aaa79e"}, tag
