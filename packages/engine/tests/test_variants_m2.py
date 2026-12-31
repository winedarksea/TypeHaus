"""WP2.14 — declared house variants, their overrides, and the compare surfaces.

``test_variant_compare.py`` covers the compare *engine* on ad-hoc selections; this module
covers the declared side: ``variants.toml`` parsing, the override vocabulary, the envelope /
check deltas the compare view shows, the assembly delta compare (#53), and the CLI.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from typehaus.analysis import assembly_metrics
from typehaus.diff.assembly_compare import compare_assemblies
from typehaus.diff.compare import VariantSelection, compare_variants, variant_plan
from typehaus.diff.variants import (
    LayerThicknessOverride,
    apply_layer_thickness,
    find_variant,
    load_variants,
)
from typehaus.source import load_plan

_ZIPR = "HOUSE_WALL_2X6_ISS_VINYL"
_ZIPR_S = "HOUSE_WALL_2X6_ISS_VINYL_S"  # the south wall, its stud grid from the layout line
_ZIP_PLAIN = "HOUSE_WALL_2X6_ZIP_VINYL"
_CI_2X4 = "HOUSE_WALL_2X4_CI_VINYL"
_OSB = "HOUSE_WALL_2X6_OSB_WRAP_VINYL"
_ZIPR_LAYER = "zip"


@pytest.fixture(scope="module")
def starter_variants(starter_dir: Path):
    return load_variants(starter_dir)


def test_starter_declares_a_baseline_and_its_overrides(starter_variants):
    names = [spec.name for spec in starter_variants]
    assert names == ["as-authored", "zip-plain", "osb-housewrap", "2x4-ci-vinyl", "zip-r6-kraft", "finished-basement"]
    baseline = find_variant(starter_variants, "as-authored")
    assert baseline.override_count == 0
    assert find_variant(starter_variants, "osb-housewrap").assembly_swaps == {_ZIPR: _OSB, _ZIPR_S: _OSB}
    assert find_variant(starter_variants, "2x4-ci-vinyl").assembly_swaps == {_ZIPR: _CI_2X4, _ZIPR_S: _CI_2X4}


def test_a_house_without_the_file_declares_no_variants(tmp_path: Path):
    assert load_variants(tmp_path) == ()


@pytest.mark.parametrize(("text", "said"), [
    ('[[variants]]\nname = "a"', "unknown key(s) variants"),
    ('[[variant]]\nname = "a"\nassembly_swap = { A = "B" }',
     "variant 'a': unknown key(s) assembly_swap"),
    ('[[variant]]\nname = "a"\nlayer_thickness = [{ assembly = "A", layer = "b" }]',
     "missing thickness_in"),
])
def test_a_misspelled_variant_is_refused(tmp_path: Path, text, said):
    (tmp_path / "variants.toml").write_text(text)
    with pytest.raises(ValueError) as error:
        load_variants(tmp_path)
    assert said in str(error.value)


def test_an_unknown_variant_name_names_the_ones_that_exist(starter_variants):
    with pytest.raises(ValueError) as error:
        find_variant(starter_variants, "nope")
    assert "2x4-ci" in str(error.value)


def test_layer_thickness_override_rewrites_the_authored_assembly(starter_dir: Path):
    plan = load_plan(starter_dir).plan
    original = next(layer for layer in plan.library.assembly(_ZIPR).layers
                    if layer.name == _ZIPR_LAYER)
    assert original.thickness.inches == pytest.approx(0.4375)

    bumped = apply_layer_thickness(
        plan, (LayerThicknessOverride(assembly=_ZIPR, layer=_ZIPR_LAYER, thickness_in=1.4375),))
    layer = next(item for item in bumped.library.assembly(_ZIPR).layers
                 if item.name == _ZIPR_LAYER)
    assert layer.thickness.inches == pytest.approx(1.4375)
    # The base plan is untouched: a variant never mutates what it was derived from.
    assert next(item for item in plan.library.assembly(_ZIPR).layers
                if item.name == _ZIPR_LAYER).thickness.inches == pytest.approx(0.4375)
    # ...and the wall it thickens gets the R-value the extra sheathing buys.
    before = assembly_metrics(plan.library.resolve_assembly(_ZIPR), plan.library)
    after = assembly_metrics(bumped.library.resolve_assembly(_ZIPR), bumped.library)
    assert after.r_value.value.r_us > before.r_value.value.r_us
    assert after.thickness_in == pytest.approx(before.thickness_in + 1.0)


@pytest.mark.parametrize("override, message", [
    (LayerThicknessOverride(assembly="NO_SUCH", layer="x", thickness_in=1.0), "NO_SUCH"),
    (LayerThicknessOverride(assembly=_ZIPR, layer="no-such-layer", thickness_in=1.0),
     "no-such-layer"),
])
def test_an_override_that_matches_nothing_is_an_error_not_a_no_op(starter_dir: Path,
                                                                 override, message):
    plan = load_plan(starter_dir).plan
    with pytest.raises(ValueError) as error:
        apply_layer_thickness(plan, (override,))
    assert message in str(error.value)


def test_a_swap_to_an_assembly_the_plan_cannot_resolve_is_rejected(starter_dir: Path):
    """The failure mode this guards: the walls silently vanish and compare reads as deletion."""
    with pytest.raises(ValueError) as error:
        variant_plan(VariantSelection(house=starter_dir, swaps={_ZIPR: "NOT_IN_LIBRARY"}))
    assert "NOT_IN_LIBRARY" in str(error.value)


def test_declared_variants_build_and_compare_with_envelope_and_check_deltas(
        starter_dir: Path, starter_variants):
    baseline = find_variant(starter_variants, "as-authored").selection(starter_dir)
    swapped = find_variant(starter_variants, "2x4-ci-vinyl").selection(starter_dir)
    report = compare_variants(baseline, swapped)

    assert report.label_a == "as-authored" and report.label_b == "2x4-ci-vinyl"
    assert report.diff.substantive(), "a thinner exterior wall must move geometry"
    assert report.quantity_deltas, "2x6 studs become 2x4 studs in the takeoff"
    # The envelope roll-up names both walls: one leaves the design, the other enters it.
    assemblies = {item.assembly for item in report.envelope_deltas}
    assert assemblies == {_ZIPR, _ZIPR_S, _CI_2X4}
    assert all(item.note for item in report.envelope_deltas if item.delta is None)
    # Losing R-value moves a code check — the answer the compare view exists to give.
    assert any(item.check_id == "code.energy_prescriptive" for item in report.check_deltas)


def test_layer_thickness_variant_thickens_walls_without_changing_the_takeoff(
        starter_dir: Path, starter_variants):
    baseline = find_variant(starter_variants, "as-authored").selection(starter_dir)
    thicker = VariantSelection(house=starter_dir, label="thicker-zip", layer_thickness=tuple(
        LayerThicknessOverride(assembly=tag, layer=_ZIPR_LAYER, thickness_in=1.4375)
        for tag in (_ZIPR, _ZIPR_S)))
    report = compare_variants(baseline, thicker, include_checks=False)
    # Walls resize; only the doors, devices, hoods and hose bibbs on the exterior face ride the 1"
    # thicker skin out. Nothing appears or drops. The garage door's
    # lining (D-108) stretches.
    moved = {c.tag for c in report.diff.substantive() if c.kind.value != "resized"}
    assert moved == {"D-101", "ED-Ext-HP-DISC", "ED-Ext-LT1", "ED-Ext-LT2",
                     "ED-Ext-RC1", "ED-Ext-RC2", "ED-M-IBT", "ED-M-METER", "EQ-M-VT-FURN-EX",
                     "EQ-M-VT-FURN-IN", "EQ-M-HOOD-ERV-OA", "EQ-M-HOOD-ERV-EA",
                     "EQ-M-HOOD-RANGE", "FX-HB-WEST", "FX-HB-EAST"}
    assert all(c.kind.value == "moved" for c in report.diff.substantive() if c.tag in moved)
    envelope = {(item.assembly, item.metric): item for item in report.envelope_deltas}
    assert envelope[(_ZIPR, "thickness_in")].delta == pytest.approx(1.0)
    assert envelope[(_ZIPR, "r_value")].delta > 0
    # Sheathing thickness is not a framing member: the stud takeoff must not move. Only the
    # 1/4" vinyl soffit panels, which run from the finished wall face to the fascia, narrow
    # as the skin grows outward: same piece count, each re-sized.
    def soffit(profile: str) -> bool:
        return profile.endswith(" panel") and "0.25" in profile.split(" ")[0].split("x")
    assert all(soffit(d.profile) for d in report.quantity_deltas)
    pieces = [d for d in report.quantity_deltas if d.metric == "pieces"]
    assert sum(d.variant - d.baseline for d in pieces) == 0


def test_assembly_delta_compare_reads_r_thickness_layers_and_stc(starter_dir: Path):
    library = load_plan(starter_dir).plan.library
    comparison = compare_assemblies(library, [_ZIP_PLAIN, _CI_2X4, "INT_2X4_PARTITION"])
    assert comparison.baseline_tag == _ZIP_PLAIN
    assert [item.tag for item in comparison.metrics] == [_ZIP_PLAIN, _CI_2X4, "INT_2X4_PARTITION"]

    deltas = {item.metric: item for item in comparison.deltas[_CI_2X4]}
    assert deltas["r_value"].delta > 0        # 13+5: the foam out-does the 2x6's studs
    assert deltas["thickness_in"].delta == pytest.approx(-1.0, abs=0.01)
    # STC is a lab test, never computed: unknown on both sides stays an unknown delta.
    assert deltas["stc"].delta is None
    partition = {item.metric: item for item in comparison.deltas["INT_2X4_PARTITION"]}
    # 36.0 until 2026-08-31, when the preset's cavity was emptied (owner: where sound
    # isolation matters the house uses INT_2X4_RC, not a batt) and its rating went to the
    # uninsulated, USG-tested 34 — STC 34 is the 16"-o.c. row of UL U305/U314; the same
    # build is 37 at 24" o.c. What this line pins is that a LAB VALUE reaches the compare
    # at all, not the number itself.
    assert partition["stc"].candidate == 34.0

    payload = comparison.as_dict()
    assert set(payload) == {"baseline", "assemblies", "deltas"}
    assert json.loads(comparison.to_json()) == payload


def test_assembly_compare_needs_two_real_assemblies(starter_dir: Path):
    library = load_plan(starter_dir).plan.library
    with pytest.raises(ValueError):
        compare_assemblies(library, [_ZIPR])
    with pytest.raises(ValueError):
        compare_assemblies(library, [_ZIPR, "NOT_AN_ASSEMBLY"])


def _run(*args: str):
    from typehaus.cli.app import app

    return CliRunner().invoke(app, list(args))


def test_cli_lists_variants_and_writes_the_catalog(starter_dir: Path):
    result = _run("variants", "list", str(starter_dir), "--json")
    assert result.exit_code == 0, result.output
    catalog = json.loads((starter_dir / "out" / "variants.json").read_text())
    assert {item["name"] for item in catalog} == {"as-authored", "zip-plain", "osb-housewrap", "2x4-ci-vinyl", "zip-r6-kraft", "finished-basement"}


def test_cli_assembly_compare_renders_the_delta_row(starter_dir: Path):
    result = _run("variants", "assemblies", _ZIPR, _CI_2X4, "--house", str(starter_dir))
    assert result.exit_code == 0, result.output
    assert "r_value" in result.output
    written = json.loads((starter_dir / "out" / "assembly_compare.json").read_text())
    assert written["baseline"] == _ZIPR


def test_cli_compare_writes_compare_json(starter_dir: Path):
    result = _run("variants", "compare", "as-authored", "osb-housewrap",
                  "--house", str(starter_dir), "--no-checks")
    assert result.exit_code == 0, result.output
    payload = json.loads((starter_dir / "out" / "compare.json").read_text())
    assert payload["variants"] == {"a": "as-authored", "b": "osb-housewrap"}
    assert payload["envelope_deltas"]


def test_cli_rejects_an_undeclared_variant(starter_dir: Path):
    result = _run("variants", "compare", "as-authored", "nope", "--house", str(starter_dir))
    assert result.exit_code == 1
    assert "nope" in result.output
