"""``structural.truss_reactions`` — a fabricator's published reactions, and the chain below.

Graded against catlin's own two trussed roofs, with rows quoted onto a copy of the roof
element: the guards are the substance (a quote on ground snow alone must not read as a PASS
under a roof-step drift), and the connector read is ``published``'s own.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from typehaus.checks.structural.truss_reactions import truss_reactions
from typehaus.engineering.snow_drift import drift_reach
from typehaus.findings import Result
from typehaus.model import PublishedCapacity, PublishedReaction


@pytest.fixture(scope="module")
def ctx(catlin_ctx):
    return catlin_ctx


def _heel(capacity: float = 900.0) -> PublishedCapacity:
    return PublishedCapacity(source="Simpson C-C-2024 p. 330", table="H2.5A, uplift 160",
                             member="H2.5A", capacity_lb=capacity,
                             condition="SPF, 10d nails as scheduled")


def _row(**over) -> PublishedReaction:
    fields = dict(source="Fabricator job 0000 rev A (sealed)", table="B1 north heel",
                  member="T1", uplift_lb=640.0, condition="as scheduled",
                  ground_snow_psf=50.0, drift_psf=50.3, wind_speed_mph=115.0,
                  exposure="B", connector=_heel())
    fields.update(over)
    return PublishedReaction(**fields)


def _with_rows(ctx, tag: str, *rows: PublishedReaction):
    element = ctx.plan.by_tag(tag).model_copy(update={"published_reactions": rows})

    class _Plan:
        def __getattr__(self, name):
            return getattr(ctx.plan, name)

        def by_tag(self, wanted):
            return element if wanted == tag else ctx.plan.by_tag(wanted)

    return SimpleNamespace(plan=_Plan(), model=ctx.model, preferences=ctx.preferences,
                           engineering=ctx.engineering)


def _finding(ctx, tag):
    """The first finding about the roof's PUBLISHED rows (not the specified-reaction ones)."""
    return next(f for f in truss_reactions(ctx)
                if tag in f.element_tags and "supporting structure" not in f.message)


@pytest.mark.catlin
def test_catlin_specifies_reactions_and_the_component_is_unknown(ctx) -> None:
    """Decision 20: RF-GARAGE's heel closes (design 178 lb <= the 260 lb three-nail row); the
    canopy's 289 lb needs all five truss nails (UNKNOWN, no silent pass at 450); the component
    is not yet confirmed on both until a supplier row is quoted."""
    findings = truss_reactions(ctx)
    assert {f.result for f in findings} == {Result.UNKNOWN, Result.PASS}
    passes = [f for f in findings if f.result is Result.PASS]
    assert len(passes) == 2 and all(f.element_tags == ("RF-GARAGE",) for f in passes)
    unknown = [f for f in findings if f.result is Result.UNKNOWN]
    assert sum("NOT CLOSED until the heel condition" in f.message for f in unknown) == 2
    waiting = [f for f in unknown if "NOT YET CONFIRMED" in f.message]
    assert {f.element_tags for f in waiting} == {("RF-BW-CANOPY",), ("RF-GARAGE",)}
    assert not any(f.engineering_item for f in findings)


def test_a_supplier_row_over_the_specified_uplift_fails(ctx) -> None:
    findings = truss_reactions(_with_rows(ctx, "RF-BW-CANOPY", _row(uplift_lb=520.0)))
    over = [f for f in findings if f.result is Result.FAIL and "over the 450 lb" in f.message]
    assert over, [f.message for f in findings]
    ok = truss_reactions(_with_rows(ctx, "RF-BW-CANOPY", _row(uplift_lb=250.0)))
    assert any(f.result is Result.PASS and "component confirmed" in f.message for f in ok)
    # Within 450 but over the three-nail row: confirmed only with the five-nail heel shown.
    between = truss_reactions(_with_rows(ctx, "RF-BW-CANOPY", _row(uplift_lb=430.0)))
    assert any(f.result is Result.UNKNOWN and "three-nail row" in f.message for f in between)


def test_a_covered_heel_passes_and_names_no_item(ctx) -> None:
    finding = _finding(_with_rows(ctx, "RF-BW-CANOPY", _row()), "RF-BW-CANOPY")
    assert finding.result is Result.PASS, finding.message
    assert finding.engineering_item is None


def test_an_undersized_heel_connector_fails(ctx) -> None:
    finding = _finding(_with_rows(ctx, "RF-BW-CANOPY", _row(connector=_heel(500.0))),
                       "RF-BW-CANOPY")
    assert finding.result is Result.FAIL


def test_a_quote_on_ground_snow_alone_is_refused_under_the_drift(ctx) -> None:
    finding = _finding(_with_rows(ctx, "RF-BW-CANOPY", _row(drift_psf=None)),
                       "RF-BW-CANOPY")
    assert finding.result is Result.UNKNOWN
    assert "ordinary trusses" in finding.message


def test_the_canopy_drift_reaches_the_garages_two_southern_trusses(ctx) -> None:
    """notes/north_entry_piers.md §3a: 9.8 ft from the canopy's south edge is 3.80 ft into
    RF-GARAGE, over truss-000 (y 43.318) and truss-001 (45.219); truss-002 (47.219) is out."""
    garage = next(r for r in ctx.model.roofs if r.tag == "RF-GARAGE")
    reach = drift_reach(ctx.model, ctx.preferences, ctx.engineering, garage)
    assert reach.trusses == {"truss-000", "truss-001"} and reach.source == "RF-BW-CANOPY"
    assert "RF-BW-CANOPY" in reach.why and "3.80 ft" in reach.why


@pytest.mark.parametrize("member, result", [
    ("truss-001", Result.UNKNOWN),   # a drift truss, quoted on ground snow alone
    ("T1", Result.UNKNOWN),          # a mark the model cannot place: held to the drift
    ("truss-005", Result.PASS),      # an ordinary truss needs no drift
])
def test_the_garage_drift_guard_is_per_truss(ctx, member, result) -> None:
    finding = _finding(_with_rows(ctx, "RF-GARAGE", _row(member=member, drift_psf=None)),
                       "RF-GARAGE")
    assert finding.result is result, finding.message
    if result is Result.UNKNOWN:
        assert "truss-000, truss-001 of RF-GARAGE are drift trusses" in finding.message


def test_with_no_drift_width_the_neighbour_is_held_whole(ctx) -> None:
    from dataclasses import replace

    prefs = replace(ctx.preferences, structural=replace(ctx.preferences.structural,
                                                         roof_beam_drift_width_ft=None))
    garage = next(r for r in ctx.model.roofs if r.tag == "RF-GARAGE")
    reach = drift_reach(ctx.model, prefs, ctx.engineering, garage)
    assert len(reach.trusses) == 13 and "roof_beam_drift_width_ft" in reach.why


def test_a_garage_drift_truss_quoted_with_the_drift_passes(ctx) -> None:
    finding = _finding(_with_rows(ctx, "RF-GARAGE", _row(member="truss-000")), "RF-GARAGE")
    assert finding.result is Result.PASS, finding.message


@pytest.mark.parametrize("over, words", [
    ({"ground_snow_psf": 40.0}, "40 psf ground snow"),
    ({"ground_snow_psf": None}, "states no ground snow"),
    ({"wind_speed_mph": 105.0}, "105 mph"),
    ({"wind_speed_mph": None}, "no wind basis"),
    ({"exposure": "C"}, "Exposure C"),
])
def test_a_row_run_at_a_milder_basis_is_refused(ctx, over, words) -> None:
    finding = _finding(_with_rows(ctx, "RF-BW-CANOPY", _row(**over)), "RF-BW-CANOPY")
    assert finding.result is Result.UNKNOWN
    assert words in finding.message


def test_a_row_with_no_connector_is_unknown_with_the_hint(ctx) -> None:
    finding = _finding(_with_rows(ctx, "RF-BW-CANOPY", _row(connector=None)),
                       "RF-BW-CANOPY")
    assert finding.result is Result.UNKNOWN
    assert "PublishedReaction.connector" in (finding.fix_hint or "")


def test_the_row_round_trips() -> None:
    row = _row()
    assert PublishedReaction.model_validate(row.model_dump()) == row
