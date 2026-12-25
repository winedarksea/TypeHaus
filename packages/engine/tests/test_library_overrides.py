"""A house overrides library rows by tag without touching the library."""

import pytest

from typehaus import Material
from typehaus.library import with_house_rows, with_product_refs, with_replacements, with_updates
from typehaus.takeoff.product_labels import product_labels


def _mat(tag):
    return Material(tag=tag, name=tag, r_per_inch=1.0)


def test_with_product_refs_copies_matching_rows():
    a, b = _mat("a"), _mat("b")
    out = with_product_refs([a, b], {"b": "PROD-X"})
    assert [m.tag for m in out] == ["a", "b"]
    assert out[0] is a and out[1].product_ref == "PROD-X"
    assert b.product_ref is None  # the original is untouched


def test_with_product_refs_raises_on_unmatched_tag():
    with pytest.raises(ValueError, match="nope"):
        with_product_refs([_mat("a")], {"nope": "PROD-X"})


@pytest.mark.parametrize(("key", "field"), [
    ("prodct_ref", "product_ref"), ("perm_rating", "permeability_perm_in")])
def test_with_updates_refuses_a_key_that_is_no_field(key, field):
    """``perm_rating`` is an old name a source file may still use; a copy would drop it."""
    with pytest.raises(ValueError, match=f"{key}.*{field}"):
        with_updates([_mat("a")], {"a": {key: None}})


def test_a_house_row_stands_in_for_the_library_row_of_its_tag():
    a, b, c = _mat("a"), _mat("b"), _mat("c")
    mine = Material(tag="a", name="mine", r_per_inch=1.0)
    assert with_replacements([a, b], [mine]) == (mine, b)  # in place
    assert with_house_rows([a, b], [mine, c]) == (b, mine, c)  # the house's rows last
    with pytest.raises(ValueError, match="'c'"):
        with_replacements([a, b], [c])


@pytest.mark.catlin
def test_catlin_waterproofing_names_bituthene(catlin_plan):
    label = product_labels(catlin_plan)[("envelope_layers", "waterproofing")]
    assert "Bituthene 3000" in label
