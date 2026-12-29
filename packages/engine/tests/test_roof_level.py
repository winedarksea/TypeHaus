"""What the 3D "Roof" level hides (``resolve/roof_level.py``, decision #188)."""

from _helpers import check_context

from typehaus.resolve.roof_level import roof_level_uids
from typehaus.source import load_plan


def _tags(model, uids, category):
    return {s.tag for s in model.solids if s.category == category and s.uid in uids}


def test_catlin_roof_level(catlin_solar_model_ro):
    model = catlin_solar_model_ro
    uids = set(roof_level_uids(model))
    assert {"INSUL-RF-HOUSE-1", "INSUL-RF-HOUSE-2"} <= _tags(model, uids, "insulation")
    assert "CEIL-RM-A-STUDIO" in _tags(model, uids, "ceiling")
    straps = {s.uid for s in model.solids if s.product == "LSTA18" and s.derived}
    assert straps and straps <= uids
    assert model.solar_panels and {p.uid for p in model.solar_panels} <= uids
    assert not {w.uid for w in model.walls} & uids
    # Trim on the gable skin goes with it.
    assert "TRIM-W-G-N-RAKE_TOP-22" in _tags(model, uids, "cladding_trim")
    # Filed under the attic because its deck hangs them, but not the roof's.
    assert not any(tag.startswith("CEIL-RM-S-") for tag in _tags(model, uids, "ceiling"))


def test_starter_roof_level(starter_dir):
    model = check_context(plan=load_plan(starter_dir).plan).model
    uids = set(roof_level_uids(model))
    assert "INSUL-CEIL-RM-Primary-1" in _tags(model, uids, "insulation")
    assert _tags(model, uids, "attic_access")
    assert {w.tag for w in model.walls if w.uid in uids} == {
        "W-DM-F", "W-DM-FE", "W-DM-E", "W-DM-W"}
    # The J up the house wall beside the garage names its roof but stands on the wall.
    trims = _tags(model, uids, "cladding_trim")
    assert {"W-102-ROOF-LINE-RF-GARAGE-1-1", "W-202-ROOF-LINE-RF-GARAGE-1-1"} <= trims
    assert "W-102-ABUT-END-LO-1" not in trims
    lifted = _tags(model, uids, "ceiling")
    assert "CEIL-RM-Primary" in lifted and "CEIL-RM-Kitchen" not in lifted
