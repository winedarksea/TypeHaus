"""``engineering/column_head_joint.py`` against ``houses/catlin/notes/north_entry_piers.md`` §9.

The note was worked by hand before the module. Section capacities are pinned to the note's
numbers; demands are pinned where the note quotes an upstream record, and re-derived off
the resolved piers where they are a plain load sum another stream may move.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.engineering.column_head_geometry import (
    BeamFrame,
    confinement_ratio,
    lever_in,
    seat_centroid,
)
from typehaus.engineering.item import Status
from typehaus.model import HeadConnector
from typehaus.model.structure import Post
from typehaus.quantities import pt

#: The four landing piers left on 2026-09-21: the landing is tied to the garage stem
#: (§10) and they lean, so they have no head joint to grade (`test_deck_tie.py`).
_HEADS = ("PT-BW-RE", "PT-BW-RNE", "PT-SG-BF1", "PT-SG-BF3", "PT-SG-BR1", "PT-SG-BR3")


def _record(ctx, tag):
    return ctx.engineering[f"column_head_joint/{tag}"]


def _state(record, prefix):
    return next(s for s in record.limit_states if s.name.startswith(prefix))


def _input(record, name):
    return next(q.value for q in record.inputs if q.name == name)


def test_every_lateral_column_is_computed_and_none_is_deferred(catlin_cast_ctx):
    from typehaus.engineering.deferred import DEFERRALS
    from typehaus.engineering.registry import keys_of

    assert "column_head_joint" not in DEFERRALS
    assert tuple(keys_of("column_head_joint", catlin_cast_ctx.engineering.context)) == _HEADS
    for tag in _HEADS:
        assert _record(catlin_cast_ctx, tag).status != Status.NO_CALC


def test_active_kdat_heads_are_wood_connectors_not_cast_joints(catlin_ctx):
    from typehaus.engineering.registry import keys_of

    keys = set(keys_of("column_head_joint", catlin_ctx.engineering.context))
    assert keys == {"PT-SG-BF1", "PT-SG-BF3", "PT-SG-BR1", "PT-SG-BR3"}
    for tag, head in (("PT-BW-RE", "ACE6Z"), ("PT-BW-RNE", "ACE6Z")):
        wood = catlin_ctx.engineering[f"wood_roof_post/{tag}"]
        assert wood.status is Status.OK
        assert any(state.name == f"{head} head uplift" for state in wood.limit_states)


def test_section_capacities_reproduce_9d_9e_9f(catlin_cast_ctx):
    """φV_c, A_v,min, φT_th and φB_n — the note's arithmetic, one column's worth."""
    record = _record(catlin_cast_ctx, "PT-SG-BR1")
    assert _state(record, "column shear").capacity == pytest.approx(12_218.8, abs=0.1)
    assert _state(record, "A_v,min").demand == pytest.approx(0.10607, abs=1e-5)
    assert _state(record, "A_v,min").capacity == pytest.approx(0.22)
    assert _state(record, "column torsion").capacity == pytest.approx(1_499.47, abs=0.01)
    assert _state(record, "bearing at the seat").capacity == pytest.approx(67_681.25)


def test_the_head_is_asked_for_no_moment_and_it_is_an_assumption_not_a_ratio(catlin_cast_ctx):
    """B-11: 2.0 / 2.1 is a k-factor consistency statement, not the sheet's nearest-to-limit
    row. It moved from a limit state (0.952) to a note, and the design method is declared."""
    record = _record(catlin_cast_ctx, "PT-BW-RE")
    assert not any(s.name.startswith("head moment") for s in record.limit_states)
    notes = " ".join(record.notes)
    assert "HEAD MOMENT TRANSFER, an assumption and not a row" in notes
    assert "R6.2.5" in notes and "k = 2.1" in notes
    assert "DESIGN METHOD" in notes and "ALLOWABLE STRESS" in notes and "STRENGTH design" in notes


def test_canopy_columns_reproduce_9b_9c_9e(catlin_cast_ctx):
    # E-W with torsion (§9b): RNE takes the +0.40 lb increment, RE's -0.40 relief is not
    # credited. Column shear is the base shear / 0.6 (§9d).
    # 2026-10-31, heel at the outside face, the columns on x 29.719' and cast one 3/4" pack
    # under the soffit: the hand pass at the 16.4479' shaft reads the N-S head force 332.81 lb
    # (canopy_garage_diaphragm.md §7, E13 line); 333.69 with the screen 1in west
    # (north_entry_piers.md §10m); these pinned the engine's 334.28, 0.18% over it. 2026-11-18,
    # columns 3/16" out behind the garage's 7/16" ZIP: the hand pass reads 333.80 with the
    # panel k held at 9,970.5 (G_a 11; canopy_garage_diaphragm.md §11), where the engine reads
    # 334.33, the same 0.16% over. The screen's 7/16" row doubles G_a to 22, stiffening the
    # panel, which sheds 0.84 lb off each column: 333.49 (column shear 679.46). 2026-12-25 (§13):
    # p 15.183 psf from the ground at the canopy, 304.90 lb and 379.16 / 0.6 = 631.9.
    for tag, e_w, shear in (("PT-BW-RE", 304.90, 631.93),
                            ("PT-BW-RNE", 304.90, 631.93)):
        record = _record(catlin_cast_ctx, tag)
        assert record.status == Status.OK
        lateral = _state(record, "connector lateral, wind")
        assert lateral.demand == pytest.approx(e_w, abs=0.05)
        assert lateral.capacity == 1350.0 and lateral.ratio == pytest.approx(0.226, abs=1e-3)
        assert _state(record, "connector uplift").demand == pytest.approx(367.31, abs=0.1)
        assert _state(record, "connector uplift").capacity == 2560.0
        assert "the rated set" in _state(record, "connector uplift").citation
        assert _state(record, "column shear").demand == pytest.approx(shear, abs=0.1)
        # N-S head force 342.52 lb ASD with torsion, not the 142.27 k/Σk share (§9e).
        torsion = _state(record, "column torsion")
        assert torsion.demand == pytest.approx(116.45, abs=0.02)  # 304.90 x 2.75/12 / 0.6
        assert _input(record, "torsion_lever") == pytest.approx(2.75)
        combined = _state(record, "connector combined")
        assert combined.ratio == pytest.approx(0.369, abs=1e-3)
        assert "§9 Limitations item 4" in combined.citation
        assert "combined_unity_unverified" not in {q.name for q in record.inputs}
    assert _input(_record(catlin_cast_ctx, "PT-BW-RE"), "seat_eccentricity") == pytest.approx(0.0)
    assert _input(_record(catlin_cast_ctx, "PT-BW-RNE"), "seat_eccentricity") == pytest.approx(0.0)


def test_guard_columns_grade_the_guard_at_cd_one(catlin_cast_ctx):
    """The balcony pair is graded on FL11473 R6 Table 3's 1-PLY row (owner decision 8): uplift
    1,920, F1 1,115, F2 900 for the pair, the lower lateral (900) the capacity. §23."""
    for tag in ("PT-SG-BF1", "PT-SG-BR3"):
        record = _record(catlin_cast_ctx, tag)
        assert record.status == Status.OK
        guard = _state(record, "connector lateral, guard")
        assert guard.capacity == pytest.approx(562.5)               # 900 / C_D 1.6
        assert guard.ratio == pytest.approx(0.3556, abs=1e-4)
        wind = _state(record, "connector lateral, wind")
        # E-W (deck 508 + plank edge 21 + guard 286) / 4 columns, ASD; the curtains are stowed: the shaft's own
        # wind acts below the head and is not on the tie.
        assert wind.demand == pytest.approx(203.6, abs=0.2) and wind.capacity == 900.0
        # B-06: a sealed deck takes wind uplift, 0.6 q G C_f less 0.6 D on 47.12 ft2.
        uplift = _state(record, "connector uplift")
        # By the beam's STATICS area (gravity's): BF 40.70, BR 53.55 ft2, (17.00 - 6.0) psf up.
        assert uplift.demand == pytest.approx(
            448.2 if tag.startswith("PT-SG-BF") else 589.7, abs=1.0)
        assert uplift.capacity == 1920.0 and "sealed deck" in uplift.citation
        combined = _state(record, "connector combined")
        assert combined.ratio == pytest.approx(
            0.460 if tag.startswith("PT-SG-BF") else 0.533, abs=2e-3)
        notes = " ".join(record.notes)
        assert "NO INTERNAL PRESSURE" in notes and "SEALED" in notes
        assert any("stowed" in basis.statement for basis in record.bases)
    sg = _record(catlin_cast_ctx, "PT-SG-BR1")
    # 203.6 lb ASD / 0.6 = 339.4 lb at strength (the guard's 320 lb is smaller), x the 1.75"
    # beam-face lever / 12.
    assert _state(sg, "column torsion").demand == pytest.approx(49.5, abs=0.05)


def test_bearing_demand_is_the_head_reaction(catlin_cast_ctx):
    from typehaus.engineering.pier_basis import cast_piers

    piers = {p.tag: p for p in cast_piers(catlin_cast_ctx.engineering.context)}
    for tag in _HEADS:
        pier = piers[tag]
        expected = 1.2 * (pier.dead_lb - pier.self_weight_lb) + 1.6 * pier.live_lb
        assert _state(_record(catlin_cast_ctx, tag), "bearing").demand == pytest.approx(expected)


def test_the_prop_reaction_is_exported_not_back_solved(catlin_cast_ctx):
    """The torsion-corrected force ``roof_moment`` grades the base on, never below k/Σk."""
    from typehaus.engineering.diaphragm_shares import column_head_reactions
    from typehaus.engineering.roof_moment import frame_cases_of

    heads = column_head_reactions(catlin_cast_ctx.engineering.context)
    for case in frame_cases_of(
            catlin_cast_ctx.engineering.context, "RF-BW-CANOPY"):
        for tag in ("PT-BW-RE", "PT-BW-RNE"):
            direct = case.columns_governing.shares[tag] * case.diaphragm_shear_lb
            assert heads[tag][case.axis] == pytest.approx(case.column_forces_lb[tag])
            assert heads[tag][case.axis] >= direct - 1e-9


# --- geometry, independent of the house ---------------------------------------------------

def _frame(start=(-43.0, 0.0), length=43.0, width=3.0):
    return BeamFrame(tag="BM", origin=start, u=(1.0, 0.0), length_in=length, width_in=width)


def test_a_square_columns_depth_reads_its_own_bars():
    """By hand, 12" less 2" cover, a #4 tie and half a #6: 12 - 2 - 0.5 - 0.375 = 9.125"."""
    from types import SimpleNamespace

    from typehaus.engineering.column_cage import parse_cage
    from typehaus.engineering.column_head_joint import _shear_section

    pier = SimpleNamespace(round_section=False, diameter_in=12.0, specified_cover_in=2.0)
    cage = parse_cage('(4) #6 vertical, #4 ties @ 10" o.c.')
    assert _shear_section(pier, cage) == pytest.approx((12.0, 9.125))


def test_a_centred_square_plate_confines_at_2_42():
    assert confinement_ratio(_frame(start=(-20.0, 0.0), length=40.0), (0.0, 0.0), 3.5, 3.5,
                             6.0) == pytest.approx(2.4244, abs=1e-4)


def test_a_beam_ending_on_the_axis_seats_half_the_pack():
    assert seat_centroid(_frame(), (0.0, 0.0), 3.5, 3.5) == pytest.approx((-0.875, 0.0))
    assert seat_centroid(_frame(), (5.0, 0.0), 3.5, 3.5) is None


def test_a_torque_lever_is_the_perpendicular_offset():
    points = [(0.0, 2.25), (0.0, -2.25)]
    assert lever_in(points, (1.0, 0.0)) == pytest.approx(2.25)
    assert lever_in(points, (0.0, 1.0)) == pytest.approx(0.0)
    assert lever_in(points, None) == pytest.approx(2.25)


# --- the model field and its integrity cross-check ----------------------------------------

_HGAM = dict(tie="HGAM10", tie_count=2, uplift_lb=585.0, lateral_lb=460.0,
             load_duration_factor=1.6, bearing="SS316-SHIM-35", bearing_width_in=3.5,
             bearing_length_in=3.5, source="FL11473 Table 1")


def test_head_connector_round_trips_on_a_post():
    post = Post(uid="XXXXXXXXXX", tag="PT-X", position=pt(0, 0),
                head_connector=HeadConnector(**_HGAM))
    restored = Post.model_validate(post.model_dump())
    assert restored == post and restored.head_connector.lateral_lb == 460.0
    head = post.head_connector
    assert HeadConnector.model_validate_json(head.model_dump_json()) == head


@pytest.mark.parametrize("bad", [{"source": " "}, {"tie_count": 0}, {"lateral_lb": 0.0},
                                 {"bearing_length_in": None}])
def test_a_half_quoted_connector_is_refused(bad):
    with pytest.raises(ValueError):
        HeadConnector(**{**_HGAM, **bad})


def _integrity(head):
    from typehaus.checks.integrity.head_connector import head_connector_agrees

    post = Post(uid="XXXXXXXXXX", tag="PT-X", position=pt(0, 0), head_connector=head)
    return head_connector_agrees(SimpleNamespace(
        plan=SimpleNamespace(all_elements=lambda: [post])))


def test_quoted_values_agree_with_the_catalog():
    assert _integrity(HeadConnector(**_HGAM)) == []


_HETA = dict(tie="HETA20Z", tie_count=2, set_rated=True, uplift_lb=2560.0,
             lateral_lb=1350.0, load_duration_factor=1.6, bearing="SS316-SHIM-35",
             bearing_width_in=3.5, bearing_length_in=3.5, source="FL11473 Table 3")


def test_a_set_rated_pair_quotes_the_catalog_row_as_is():
    assert _integrity(HeadConnector(**_HETA)) == []


def test_a_set_of_one_is_refused():
    with pytest.raises(ValueError, match="set_rated"):
        HeadConnector(**{**_HETA, "tie_count": 1})


def test_a_quoted_795_is_an_error():
    findings = _integrity(HeadConnector(**{**_HGAM, "lateral_lb": 795.0}))
    assert len(findings) == 1 and "lateral_lb" in findings[0].message
    assert findings[0].severity.value == "error"


def test_a_head_connector_swap_that_does_not_govern_stales_the_seal(catlin_cast_ctx) -> None:
    import dataclasses

    from typehaus.engineering import fingerprint
    from typehaus.engineering.column_head_joint import _one
    from typehaus.engineering.pier_basis import cast_piers

    ctx = catlin_cast_ctx.engineering.context
    pier = next(p for p in cast_piers(ctx) if p.tag == "PT-SG-BR1")
    post = ctx.plan.by_tag("PT-SG-BR1")

    def graded(**row):
        swapped = post.model_copy(update={
            "head_connector": post.head_connector.model_copy(update=row)})

        class Plan:
            def by_tag(self, tag):
                return swapped if tag == post.tag else ctx.plan.by_tag(tag)

            def __getattr__(self, name):
                return getattr(ctx.plan, name)

        return _one(dataclasses.replace(ctx, plan=Plan()), pier, None)

    sealed, moved = graded(), graded(lateral_lb=post.head_connector.lateral_lb + 5.0)
    assert round(moved.governing.ratio, 2) == round(sealed.governing.ratio, 2)
    assert fingerprint(moved) != fingerprint(sealed)
