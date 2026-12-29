"""Picking several variants at once: how their overrides merge, and what is refused."""

from __future__ import annotations

import pytest

from typehaus.diff.variant_combine import combine_variants, select_variants
from typehaus.diff.variants import load_catalog
from typehaus.findings import HouseInputError

_TOML = """
[[area]]
name = "siding"
label = "Siding"
[[area]]
name = "windows"
label = "Windows"

[[variant]]
name = "board"
area = "siding"
assembly_swaps = { WALL = "WALL_BOARD" }
parameters = { trim = "wide", colour = "red" }
[[variant]]
name = "brick"
area = "siding"
[[variant]]
name = "fewer"
area = "windows"
label = "Fewer windows"
layer_thickness = [{ assembly = "WALL", layer = "foam", thickness_in = 2 }]
parameters = { trim = "none", colour = "red" }
[[variant]]
name = "bigger"
area = "windows"
parameters = { count = 3 }
"""

_RULE = """
[[combine]]
of = ["fewer", "board"]
parameters = { trim = "narrow" }
"""


@pytest.fixture
def house(tmp_path):
    def write(extra: str = ""):
        (tmp_path / "variants.toml").write_text(_TOML + extra)
        return tmp_path
    return write


def test_settings_that_do_not_overlap_all_apply(house):
    combined = combine_variants(load_catalog(house()), ["bigger", "board"])
    assert combined.key == "board,bigger"  # the file's area order, however they were asked for
    assert combined.spec.assembly_swaps == {"WALL": "WALL_BOARD"}
    assert combined.spec.parameter_overrides == {"trim": "wide", "colour": "red", "count": 3}
    assert combined.notes == ()


def test_on_an_overlap_the_later_area_wins_and_says_so(house):
    combined = combine_variants(load_catalog(house()), ["fewer", "board"])
    assert combined.spec.parameter_overrides == {"trim": "none", "colour": "red"}
    assert [(item.layer, item.thickness_in) for item in combined.spec.layer_thickness] == [
        ("foam", 2.0)]
    [note] = combined.notes  # one, for trim: both set the same colour
    assert "trim" in note and note.endswith("Fewer windows wins.")


def test_a_combine_rule_decides_only_when_all_its_variants_are_picked(house):
    catalog = load_catalog(house(_RULE))
    both = combine_variants(catalog, ["fewer", "board"])
    assert both.spec.parameter_overrides["trim"] == "narrow" and both.notes == ()
    assert combine_variants(catalog, ["board"]).spec.parameter_overrides["trim"] == "wide"


def test_two_choices_for_one_area_are_refused(house):
    with pytest.raises(HouseInputError, match="pick one"):
        select_variants(house(), "board,brick")


@pytest.mark.parametrize(("extra", "said"), [
    ('[[combine]]\nof = ["fewer", "nope"]', "unknown variant"),
    ('[[combine]]\nof = ["board", "brick"]', "different areas"),
    ('[[variant]]\nname = "x"\narea = "roof"', "unknown area 'roof'"),
])
def test_a_catalog_that_names_nothing_real_is_refused(house, extra, said):
    with pytest.raises(HouseInputError, match=said):
        load_catalog(house(extra))
