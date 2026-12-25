"""The steel east posts, against ``notes/canopy_garage_diaphragm.md`` §5.

The pure functions are exercised on the note's own inputs, so an arithmetic regression and a
geometry change do not look the same; the landed assertions at the foot read the house.
"""

from __future__ import annotations

import pytest

from typehaus.engineering.item import Status
from typehaus.engineering.steel_post import (
    PUBLISHED,
    bolt_double_shear_lb,
    flexural_buckling_ksi,
    slender_limit,
)


def test_e3_flexural_buckling_matches_the_note() -> None:
    """KL/r 49.18 -> F_e 118.35, F_cr 41.90 ksi, P_n 141.19, P_n/Ω 84.54 kip."""
    section = PUBLISHED["HSS4x4x0.25"]
    klr = 74.75 / section.radius_in
    assert klr == pytest.approx(49.18, abs=0.01)
    fe, fcr = flexural_buckling_ksi(50.0, klr)
    assert fe == pytest.approx(118.35, abs=0.02)
    assert fcr == pytest.approx(41.90, abs=0.01)
    assert fcr * section.area_in2 / 1.67 == pytest.approx(84.54, abs=0.02)


def test_e3_takes_the_elastic_branch_past_the_transition() -> None:
    """E3-3: F_cr = 0.877 F_e once F_y/F_e passes 2.25 — the branch the note never reaches."""
    fe, fcr = flexural_buckling_ksi(50.0, 200.0)
    assert 50.0 / fe > 2.25
    assert fcr == pytest.approx(0.877 * fe)


def test_e7_the_wall_is_nonslender() -> None:
    """Table B4.1a case 6: 1.40 sqrt(29,000/50) = 33.72 against b/t 14.2."""
    assert slender_limit("hss", 50.0) == pytest.approx(33.72, abs=0.01)
    assert PUBLISHED["HSS4x4x0.25"].slender_ratio < slender_limit("hss", 50.0)
    assert slender_limit("hss_round", 46.0) == pytest.approx(0.11 * 29000.0 / 46.0)


def test_the_saddle_bolt_yield_modes_match_the_note() -> None:
    """NDS §12.3.1 double shear, steel side plates, perpendicular to grain: III_s governs."""
    z, modes = bolt_double_shear_lb(0.625, 5.5, 0.25, 0.50, perpendicular=True,
                                    fes_psi=87_000.0, fyb_psi=45_000.0)
    assert modes["I_m"] == pytest.approx(1941.6, abs=0.5)
    assert modes["I_s"] == pytest.approx(5437.5, abs=0.5)
    assert modes["III_s"] == pytest.approx(1421.1, abs=0.5)
    assert modes["IV"] == pytest.approx(1769.3, abs=0.5)
    assert z == modes["III_s"]
    assert 2 * z * 1.6 * 0.7 == pytest.approx(3183.3, abs=1.0)


@pytest.fixture(scope="module")
def record(catlin_steel_ctx):
    return catlin_steel_ctx.engineering["steel_post/PT-BW-RE"]


def test_the_landed_record_reproduces_section_5(record) -> None:
    assert record.status is Status.OK, record.summary
    states = {s.name: s for s in record.limit_states}
    rows = {
        "slenderness KL/r, §E2": (48.77, 200.0),
        "axial, flexural buckling §E3": (3423.4, 84794.2),
        "combined axial and drag, §H1.1": (0.02225, 1.0),
        "saddle bolts, uplift": (367.31, 3183.3),  # 40 ft2 x (15.183 - 6.0), §13
        "PT-BW-RE base anchor tension (breakout / pullout / steel)": (612.19, 4528.2),  # 367.31 / 0.6
    }
    for name, (demand, capacity) in rows.items():
        assert states[name].demand == pytest.approx(demand, rel=2e-3), name
        assert states[name].capacity == pytest.approx(capacity, rel=2e-3), name


def test_both_east_posts_are_graded_and_nothing_else_is_steel(catlin_steel_ctx) -> None:
    keys = {k for k in catlin_steel_ctx.engineering if k.startswith("steel_post/")}
    assert keys == {"steel_post/PT-BW-RE", "steel_post/PT-BW-RNE"}


def test_active_kdat_east_posts_are_wood_not_steel(catlin_ctx) -> None:
    assert not {key for key in catlin_ctx.engineering if key.startswith("steel_post/")}
    for tag, head in (("PT-BW-RE", "ACE6Z"), ("PT-BW-RNE", "ACE6Z")):
        record = catlin_ctx.engineering[f"wood_roof_post/{tag}"]
        assert record.status is Status.OK, record.summary
        assert {state.name for state in record.limit_states} >= {
            "NDS wet-service axial", f"{head} head uplift",
            "CBSTQ66Z-SDS2 base, uplift + lateral along the beam"}


def _regraded(catlin_steel_ctx, tag, **update):
    """``steel_post/PT-BW-RE`` with one element of the plan changed."""
    from dataclasses import replace

    from typehaus.engineering.roof_lateral import roof_winds
    from typehaus.engineering.steel_post import _one

    ctx = catlin_steel_ctx.engineering.context
    wind = roof_winds(ctx)["RF-BW-CANOPY"]
    post = next(p for p in wind.pinned if p.tag == "PT-BW-RE")
    element = ctx.plan.by_tag(tag).model_copy(update=update)

    class _Plan:
        def by_tag(self, wanted):
            return element if wanted == tag else ctx.plan.by_tag(wanted)

        def all_elements(self):
            return [element if e.tag == tag else e for e in ctx.plan.all_elements()]

        def __getattr__(self, name):
            return getattr(ctx.plan, name)

    return _one(replace(ctx, plan=_Plan()), post, wind)


@pytest.mark.parametrize("tag, update, names", [
    ("PT-BW-RE", {"size": "HSS5x5x0.3125"}, "HSS5x5x0.3125"),
    ("CN-BW-SADDLE-RE", {"saddle": None}, "states `saddle`"),
    ("CN-BW-SBASE-RE", {"anchor": None}, "states `anchor`"),
])
def test_what_the_house_does_not_state_is_missing_not_guessed(
        catlin_steel_ctx, tag, update, names) -> None:
    result = _regraded(catlin_steel_ctx, tag, **update)
    assert result.status is Status.INCOMPLETE and not result.limit_states
    assert len(result.missing) == 1 and names in result.missing[0]


def test_the_saddle_graded_is_the_one_stated(catlin_steel_ctx) -> None:
    """§5: III_s 1,421.1 lb x 1.6 x 0.7 a bolt, so three bolts are 4,774.9 lb and not 3,183.3."""
    saddle = catlin_steel_ctx.plan.by_tag("CN-BW-SADDLE-RE").saddle
    result = _regraded(catlin_steel_ctx, "CN-BW-SADDLE-RE",
                       saddle=saddle.model_copy(update={"bolts": 3}))
    state = next(s for s in result.limit_states if s.name == "saddle bolts, uplift")
    assert state.capacity == pytest.approx(4774.9, rel=2e-3)


@pytest.mark.parametrize("tag, field, part, value", [
    ("CN-BW-SADDLE-RE", "saddle", "bolt_yield_psi", 46_000.0),
    ("CN-BW-SADDLE-RE", "saddle", "plate_bearing_psi", 58_000.0),
    ("CN-BW-SBASE-RE", "anchor", "threads_per_inch", 10.0),
])
def test_a_seal_goes_stale_when_a_stated_bolt_or_plate_property_changes(
        catlin_steel_ctx, tag, field, part, value) -> None:
    from typehaus.engineering import fingerprint

    stated = getattr(catlin_steel_ctx.plan.by_tag(tag), field)
    assert getattr(stated, part) != value
    changed = _regraded(catlin_steel_ctx, tag, **{
        field: stated.model_copy(update={part: value})})
    as_stated = _regraded(catlin_steel_ctx, tag, **{field: stated})
    assert fingerprint(changed) != fingerprint(as_stated)
    assert any(part in q.name and q.value == value for q in changed.inputs)


def test_a_steel_roof_post_on_a_site_with_no_wind_basis_is_still_listed() -> None:
    from test_wood_roof_post_calcs import _porch

    from typehaus.engineering.steel_post import compute

    (record,) = compute(_porch(wind=False, SW={"size": "HSS4x4x0.25"}))
    assert (record.key, record.status) == ("PT-SW", Status.INCOMPLETE)
    assert any("a site wind basis" in gap for gap in record.missing)
