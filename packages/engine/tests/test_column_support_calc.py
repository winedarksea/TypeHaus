"""``engineering/column_support.py`` against ``notes/balcony_moment_columns.md`` §11 / §13c.

The note is hand-worked in a separate pass; the numbers below are ITS, and the engine is what
is being checked. Two refusals are pinned too, because a limit state nobody can break on
purpose is not being tested: an embedment past the stem, and a joint with no roughening.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import CATLIN

from typehaus.engineering.item import Status, sheet_spec


#: §11a-§11d as re-worked through §13c-§19, and again in §25 (2026-11-23): beam statics and the
#: planter (off here), the wind of §24, the floor-empty
#: guard pair, the flexible base's delta, and the general-equation development of §21.
#: (demand, capacity) of the worst §2.3.1 case of each state.
_ORACLE = {
    "PT-SG-BR1": {"bearing": (13_127.7, 38_943), "tension": (9_162, 16_740),
                  "shear": (761.6, 45_635), "development": (12.73, 48.0)},
    "PT-SG-BF1": {"bearing": (12_768.7, 38_697), "tension": (9_212.5, 16_740),
                  "shear": (761.6, 45_580), "development": (12.73, 48.0)},
}
_LABELS = {"bearing": "bearing on the wall top", "tension": "dowel tension across the joint",
           "shear": "shear friction across the cold joint",
           "development": "dowel development into the stem"}


def _results(plan):
    from typehaus.engineering import EngineeringContext, EngineeringResults
    from typehaus.preferences import load_preferences
    from typehaus.resolve import resolve

    model, _ = resolve(plan)
    stated = load_preferences(CATLIN)
    preferences = replace(stated, structural=replace(stated.structural, balcony_planter={}))
    return EngineeringResults(EngineeringContext(
        plan=plan, model=model, soil_class="GM", seismic_design_category="A",
        preferences=preferences))


@pytest.fixture(scope="module")
def results(catlin_plan):
    return _results(catlin_plan)


def _state(record, column, key):
    return next(s for s in record.limit_states if s.name == f"{column}: {_LABELS[key]}")


@pytest.mark.slow
@pytest.mark.parametrize("column", sorted(_ORACLE))
@pytest.mark.parametrize("key", sorted(_LABELS))
def test_the_joint_reproduces_the_note(results, column, key) -> None:
    record = results["column_support/W-SG-W1"]
    state = _state(record, column, key)
    demand, capacity = _ORACLE[column][key]
    assert state.demand == pytest.approx(demand, rel=0.003)
    assert state.capacity == pytest.approx(capacity, rel=0.003)


@pytest.mark.slow
def test_both_walls_are_computed_and_pass(results) -> None:
    for wall in ("W-SG-W1", "W-SG-E1"):
        record = results[f"column_support/{wall}"]
        assert record.status is Status.OK, record.missing
        # The dowel tension governs since W1/E1 took W2's stem steel (free body §15n).
        assert record.governing.name.endswith("dowel tension across the joint")
        # The not-graded list moved from a note to the sheet's "does not cover" table.
        assert any("base_rotation" in row.why for row in sheet_spec("column_support").not_covered)
        # B-05: nothing is handed to "the engineer of record" any more.
        assert not any("engineer of record" in note for note in record.notes)


@pytest.mark.slow
def test_a_flush_round_takes_no_confinement_credit(results) -> None:
    """§11a: the 12" round on a 12" stem — √(A2/A1) is 1.0, read off the wall, not assumed."""
    record = results["column_support/W-SG-W1"]
    root = next(q for q in record.inputs if q.name == "PT-SG-BR1.sqrt_A2_A1")
    assert root.value == pytest.approx(1.0)
    footprint = _state_named(record, "PT-SG-BR1: footprint on the wall top")
    assert footprint.ok and footprint.is_detailing


def _state_named(record, name):
    return next(s for s in record.limit_states if s.name == name)


@pytest.mark.slow
def test_the_development_is_graded_once_here_and_deck_post_points_to_it(results) -> None:
    """B-08: one limit state, one row. `column_support` carries the dowel development (the
    general equation, 12.73" of 48"); `deck_post` no longer prints it for a wall base."""
    state = _state_named(results["column_support/W-SG-W1"],
                         "PT-SG-BR1: dowel development into the stem")
    assert (state.demand, state.capacity) == pytest.approx((12.73, 48.0), abs=0.01)
    assert "§25.4.2.4" in state.citation and "26.0" not in state.citation
    record = results["deck_post/PT-SG-BR1"]
    assert not any(s.name == "dowel anchorage into the base" for s in record.limit_states)
    assert any("graded once" in n for n in record.notes)


@pytest.mark.slow
@pytest.mark.parametrize("column,stem,capacity,footing", [
    ("PT-SG-BR1", 10_541.5, 32_802.0, 46.11), ("PT-SG-BF1", 10_427.5, 45_820.5, 23.69)])
def test_the_stem_and_the_footing_are_rows_with_the_spread_stopped_at_the_pour(
        results, column, stem, capacity, footing) -> None:
    """§22 / §27 (B-05, D-R3): plain concrete below the 48" dowels over a 45 deg spread, the
    moment AND its shear's lever (M_u + V_u x, x = 48") and the spread stopped at the pour's
    free end: the rear column stands 23.3" from it (spread 77", phi M_n 32,802 lb-ft), the front
    one is unclipped (108", 45,820)."""
    record = results["column_support/W-SG-W1"]
    below = _state_named(record, f"{column}: stem flexure below the dowels")
    assert below.demand == pytest.approx(stem, rel=0.003)
    assert below.capacity == pytest.approx(capacity, rel=0.002)
    assert "M_u + V_u x" in below.citation
    under = _state_named(record, f"{column}: footing bearing under the column point")
    assert under.demand == pytest.approx(footing, rel=0.01) and under.capacity == 2_000.0
    assert not any("strut" in s.name for s in record.limit_states)   # no prop to receive


@pytest.mark.slow
def test_each_stem_is_a_cantilever_under_e_w_wind_plus_the_retained_soil(results) -> None:
    """§27 (verifier 2026-11-23): all four columns push both stems the same way, so the
    porch cannot prop one against the other; the SOIL pushes inward on both, so the porch DOES
    prop it. Per foot: the columns' M + V H over the union of their spreads (18.9') = 1,495, plus
    the PROPPED soil 1.6 x 60 psf/ft (the court's at-rest basis) x 6.29'^3 / 15 = 1,590, against
    #5 @ 10" hooked into the footing (free body §15n), d 8.6875": phi M_n = 0.9 x 0.372 x 60,000
    x (8.6875 - 0.2188) / 12 = 14,177; d/c 0.218. (It credited #6 @ 38" at 5,340 until
    2026-11-24, bars that started 3" above the joint.)"""
    for wall in ("W-SG-W1", "W-SG-E1"):
        record = results[f"column_support/{wall}"]
        state = _state_named(record, f"{wall}: stem as a cantilever under E-W wind and the "
                                     f"retained soil")
        assert state.capacity == pytest.approx(14_177.0, rel=0.001)
        assert state.demand == pytest.approx(3_085.0, rel=0.01)
        assert "cannot prop one against the other" in state.citation
        assert "PROPPED retained soil 1.6 x 60" in state.citation
        notes = " ".join(record.notes)
        assert "WHAT CARRIES THE LATERAL LOAD" in notes
        assert any("0.92" in basis.statement for basis in record.bases)  # owner acceptance


@pytest.mark.slow
def test_a_stem_turned_ninety_degrees_reads_the_wind_across_it(results, monkeypatch) -> None:
    """The stem took plan-x wind whichever way it ran. Turn the wall and its columns' winds
    together and the demand is the same; turn the wall alone and it is not."""
    import dataclasses

    from typehaus.engineering import column_support as cs
    from typehaus.engineering import column_support_stem as stem

    ctx, piers = results.context, cs._moment_columns(results.context)
    turned = [dataclasses.replace(p, wind_x_base=p.wind_y_base, wind_y_base=p.wind_x_base)
              for p in piers]
    (x0, y0), (x1, y1) = ctx.model.wall("W-SG-E1").axis
    assert stem.push_axis(ctx, "W-SG-E1", piers) == "x"
    here = [p for p in turned if cs.pier_wall(ctx, p) == "W-SG-E1"]
    alone = [p for p in piers if cs.pier_wall(ctx, p) == "W-SG-E1"]

    def cantilever(which):
        return next(s for s in cs._one(ctx, "W-SG-E1", which).limit_states
                    if "stem as a cantilever" in s.name)

    before = cantilever(alone)
    monkeypatch.setattr(stem, "push_axis", lambda *_a: "y")
    after = cantilever(here)
    assert after.demand == pytest.approx(before.demand)
    assert "under N-S wind" in after.name and "E-W" not in after.citation
    assert cantilever(alone).demand != pytest.approx(before.demand, rel=0.02)
    # The axis itself, off the wall: a wall along plan x is bent by the y wind.
    monkeypatch.undo()
    flat = type("W", (), {"axis": ((x0, y0), (x0 + abs(y1 - y0), y0))})()
    model = type("M", (), {"wall": staticmethod(lambda _tag: flat)})()
    assert stem.push_axis(type("C", (), {"model": model})(), "W-SG-E1", piers) == "y"


@pytest.mark.slow
def test_the_soil_prop_is_compression_through_the_joists_not_the_anchors(results) -> None:
    """§30: 237 lb/ft service (60 x 6.29'^2 / 10) x 1.0' o.c. on a 1.5" x 11.25" joist end
    bearing on the ledger face: 14.0 psi against Fc-perp 565 x 0.67 = 378.6 (0.04)."""
    for wall in ("W-SG-W1", "W-SG-E1"):
        record = results[f"column_support/{wall}"]
        state = _state_named(record, f"{wall}: soil prop, joist end bearing on the ledger")
        assert state.demand == pytest.approx(237.4 / (1.5 * 11.25), rel=0.01)
        assert state.capacity == pytest.approx(565.0 * 0.67, rel=1e-6)
        assert "COMPRESSION" in state.citation and "carry none of it" in state.citation
        assert "THE SOIL'S PROP IS COMPRESSION" in " ".join(record.notes)


def _mutated(tmp_path, old, new):
    from _helpers import copy_house

    from typehaus.source import load_plan

    house = copy_house(CATLIN, tmp_path / "house")
    source = house / "params" / "sunken_garden.py"
    text = source.read_text()
    assert old in text
    source.write_text(text.replace(old, new))
    loaded = load_plan(house)
    assert loaded.plan is not None
    return loaded.plan


_DOWEL = 'embedment=inch(48.0), projection=inch(30.0),\n                joint_surface="roughened"'


@pytest.mark.slow
def test_an_embedment_past_the_stem_is_refused(tmp_path) -> None:
    plan = _mutated(tmp_path, _DOWEL, _DOWEL.replace("48.0", "200.0"))
    state = _state(_results(plan)["column_support/W-SG-W1"], "PT-SG-BR1", "development")
    assert state.capacity == pytest.approx(109.4375 - 3.0, abs=0.01)
    assert "REFUSED" in state.citation


@pytest.mark.slow
def test_no_roughening_is_graded_at_0_6(tmp_path) -> None:
    plan = _mutated(tmp_path, _DOWEL, "embedment=inch(48.0), projection=inch(30.0)")
    record = _results(plan)["column_support/W-SG-W1"]
    mu = next(q for q in record.inputs if q.name == "PT-SG-BR1.shear_friction_mu")
    assert mu.value == 0.6
    state = _state(record, "PT-SG-BR1", "shear")
    # mu 0.6 on the same (Avf fy - tension) the roughened 1.0 reads: 38,549 x 0.6.
    assert state.capacity == pytest.approx(0.6 * 45_635, rel=0.003)


@pytest.mark.slow
def test_no_embedment_is_incomplete_naming_the_field(tmp_path) -> None:
    plan = _mutated(tmp_path, _DOWEL, 'projection=inch(30.0), joint_surface="roughened"')
    record = _results(plan)["column_support/W-SG-W1"]
    assert record.status is Status.INCOMPLETE
    assert any("BarSpec.embedment" in m for m in record.missing)


def test_the_stem_row_credits_only_bars_that_cross_the_footing_joint() -> None:
    """free body §15n: a straight vertical starts at cover above the base and crosses nothing;
    a hooked one runs from the footing mat, and a dowel row is laid one per vertical."""
    from typehaus.engineering.column_support_stem import joint_vertical
    from typehaus.model.rebar import BarSpec, ReinforcementSpec
    from typehaus.quantities import inch

    straight = BarSpec(role="vertical", bar=6, spacing=inch(38.0))
    assert joint_vertical(ReinforcementSpec(bars=(straight,))) is None
    hooked = straight.model_copy(update={"hooks": ("start",)})
    assert joint_vertical(ReinforcementSpec(bars=(hooked,))) is hooked
    dowel = BarSpec(role="dowels", bar=5, embedment=inch(12.0), projection=inch(30.0))
    crossing = joint_vertical(ReinforcementSpec(bars=(straight, dowel)))
    assert (crossing.bar, float(crossing.spacing.inches)) == (5, 38.0)


@pytest.mark.slow
@pytest.mark.parametrize("item", ["column_support/W-SG-E1", "thermal_break_transfer/W-SG-ARCH"])
def test_a_different_soil_class_stales_the_records_that_bear_on_it(results, item) -> None:
    """GM to GP moved the allowable bearing and the house's sliding under an unmoved seal."""
    import dataclasses

    from typehaus.engineering import EngineeringResults, fingerprint

    gravel = EngineeringResults(dataclasses.replace(results.context, soil_class="GP"))[item]
    assert round(gravel.governing.ratio, 2) == round(results[item].governing.ratio, 2)
    assert fingerprint(gravel) != fingerprint(results[item])
