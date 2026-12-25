"""Sliding-snow exposure and rafter-span screens (checks/structural/snow.py).

Both checks are advisory table/geometry screens, and their edges matter more than their
centres: what they report UNKNOWN on is the promise that they never bluff. These fixtures are
synthetic on purpose — the catlin house has exactly one sliding-snow pair and one rafter
profile, so it can pin the landed behaviour but not the boundaries.
"""

from __future__ import annotations

import pytest
from _box_plan import STUD_WALL, box_library, box_plan, box_project, box_roof
from _helpers import check_context

from typehaus.checks.registry import CheckContext, Preferences
from typehaus.checks.structural.snow import rafter_span, sliding_snow
from typehaus.findings import Authority, Result
from typehaus.model import (
    Assembly,
    Connector,
    ConnectorKind,
    FramingSpec,
    GlazingPanel,
    Layer,
    LayerFunction,
    Material,
    Pitch,
    PlanModel,
    RoofForm,
    StructuralRole,
    face,
    ft,
    inch,
    pt,
)

_MATERIALS = (
    Material(tag="spf", name="SPF framing", r_per_inch=1.25, permeability_perm_in=2.9),
    Material(tag="ply", name="Structural plywood", r_per_inch=1.25, permeability_perm_in=0.30),
)
_ASSEMBLY = Assembly(tag="EXT", layers=(
    Layer(name="stud", material_ref="spf", thickness=inch(5.5),
          function=LayerFunction.STRUCTURE),
    Layer(name="sheathing", material_ref="ply", thickness=inch(0.5),
          function=LayerFunction.SHEATHING),
))
_ROOF_ASSEMBLY = Assembly(tag="ROOF", layers=(
    Layer(name="deck", material_ref="ply", thickness=inch(0.625),
          function=LayerFunction.SHEATHING),
))


def _plan(*, ground_snow_psf: float | None = 50.0, canopy_top_ft: float | None = 6.0,
          extras=()) -> PlanModel:
    """A 20' x 14' gabled box, optionally with a flat canopy off its south eave.

    The ridge runs in x, so the roof sheds north and south; the canopy sits just south of the
    footprint, which is the geometry the check is looking for.
    """
    library = box_library(materials=_MATERIALS, assemblies=(_ASSEMBLY, _ROOF_ASSEMBLY))
    bearing = {"structural_role": StructuralRole.BEARING}
    roof = box_roof(compass=True, uid="R000000s01", tag="RF-TEST", pitch=Pitch(4, 12),
                    assembly="ROOF")
    canopy = ()
    if canopy_top_ft is not None:
        canopy = (GlazingPanel(
            uid="G000000s01", tag="GL-CANOPY",
            outline=(pt(ft(4), ft(-4)), pt(ft(12), ft(-4)),
                     pt(ft(12), ft(-1)), pt(ft(4), ft(-1))),
            thickness=inch(0.625), top_elevation=ft(canopy_top_ft), plane="horizontal"),)
    return box_plan(roof, *canopy, *extras, library=library,
                    project=box_project(ground_snow_load_psf=ground_snow_psf),
                    compass=True, alignment=face("sheathing-ext"),
                    each={"W-S": bearing, "W-N": bearing})


def _context(plan: PlanModel) -> CheckContext:
    return check_context(plan, profile=None)


def _guards(count: int = 3) -> tuple:
    return tuple(
        Connector(uid=f"C000000s{i:02d}", tag=f"CN-SNOW-{i}",
                  kind=ConnectorKind.SNOW_GUARD, position=pt(ft(4 + 4 * i), ft(0.5)),
                  elevation=ft(9), size="S-5! ColorGard", connects=("RF-TEST",))
        for i in range(1, count + 1))


# --- sliding snow --------------------------------------------------------------------


def test_discharge_onto_a_lower_glazed_canopy_fails() -> None:
    findings = sliding_snow(_context(_plan()))
    hits = [f for f in findings if f.result is Result.FAIL]
    assert hits, [f.message for f in findings]
    assert "GL-CANOPY" in hits[0].message
    assert "snow retention or an engineered impact load is required" in hits[0].message
    # Advisory, never presented as engineering.
    assert hits[0].message.startswith("[advisory, not engineering]")


def test_authored_snow_guards_turn_the_same_geometry_into_a_pass() -> None:
    """Only the retention changes — the exposure is identical, and still described."""
    findings = sliding_snow(_context(_plan(extras=_guards())))
    assert not [f for f in findings if f.result is Result.FAIL]
    hit = next(f for f in findings if "GL-CANOPY" in f.message)
    assert hit.result is Result.PASS
    assert "snow retention authored on RF-TEST" in hit.message
    # PASS means authored, not adequate — the message has to keep saying so.
    assert "manufacturer's calculation" in hit.message


def test_a_guard_on_a_different_roof_does_not_mitigate_this_one() -> None:
    stray = (Connector(uid="C000000s99", tag="CN-SNOW-X",
                       kind=ConnectorKind.SNOW_GUARD, position=pt(ft(8), ft(0.5)),
                       elevation=ft(9), size="S-5! ColorGard",
                       connects=("RF-SOMEWHERE-ELSE",)),)
    findings = sliding_snow(_context(_plan(extras=stray)))
    assert [f.result for f in findings if "GL-CANOPY" in f.message] == [Result.FAIL]


def test_no_lower_surface_in_the_discharge_band_passes() -> None:
    findings = sliding_snow(_context(_plan(canopy_top_ft=None)))
    assert [f.result for f in findings] == [Result.PASS]
    assert "no pitched roof discharges" in findings[0].message


def test_a_canopy_above_the_eave_is_not_a_target() -> None:
    """Sliding snow goes down. A surface at or above the eave cannot be landed on."""
    findings = sliding_snow(_context(_plan(canopy_top_ft=30.0)))
    assert [f.result for f in findings] == [Result.PASS]


def test_unknown_without_a_ground_snow_load() -> None:
    findings = sliding_snow(_context(_plan(ground_snow_psf=None)))
    assert [f.result for f in findings] == [Result.UNKNOWN]
    assert "ground_snow_load_psf" in findings[0].message


def test_no_snow_nothing_slides() -> None:
    findings = sliding_snow(_context(_plan(ground_snow_psf=0.0)))
    assert [f.result for f in findings] == [Result.NOT_APPLICABLE]


# --- rafter spans --------------------------------------------------------------------


def test_rafter_span_unknown_without_a_ground_snow_load() -> None:
    findings = rafter_span(_context(_plan(ground_snow_psf=None)))
    assert [f.result for f in findings] == [Result.UNKNOWN]


@pytest.mark.parametrize(("depth_in", "overhang_in", "form", "span_ft"), [
    # Outer face of the 5 1/2" plate, 2 3/4" off its axis, to the ridge at half the depth.
    (312, 0, "gable", (156 + 2.75) / 12),
    (312, 20, "gable", (156 + 2.75) / 12),   # 14.7 ft with its tail, past the 14.1 ft row
    (156, 20, "shed", (156 + 2 * 2.75) / 12),  # both tails left out
])
def test_a_rafter_spans_between_its_supports_and_not_out_to_the_eave(
        depth_in, overhang_in, form, span_ft) -> None:
    from typehaus.checks.structural.snow import _horizontal_span_ft
    from typehaus.resolve import resolve

    rafters = Assembly(tag="RAFTERS", layers=(Layer(
        name="rafter", material_ref="wood", thickness=inch(9.25),
        function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x10")),))
    plan = box_plan(
        box_roof(assembly="RAFTERS", overhang=inch(overhang_in), form=RoofForm(form)),
        depth=inch(depth_in), library=box_library(assemblies=(STUD_WALL, rafters)),
        project=box_project(ground_snow_load_psf=50.0))
    model, _findings = resolve(plan)
    (roof,) = model.roofs
    framed = [m for m in roof.members if m.category == "rafter"]
    assert _horizontal_span_ft(model, roof, framed) == pytest.approx(span_ft, abs=0.01)
    assert [f.result for f in rafter_span(_context(plan))] == [Result.PASS]


@pytest.mark.parametrize(("ground", "result", "said"), [
    (30.0, Result.PASS, "TJ-4000"),             # 21 + 15 = 36 psf, inside the 55 psf row
    (60.0, Result.UNKNOWN, "published at 55 psf"),  # 42 + 15 = 57 psf, past it
])
def test_a_published_joist_row_is_read_at_the_sites_own_roof_load(
        catlin_model, ground, result, said) -> None:
    """No table reaches a trussed roof, so its item stays the fabricator's at any Pg."""
    plan = catlin_model.plan
    site = plan.project.site.model_copy(update={"ground_snow_load_psf": ground})
    plan = plan.model_copy(update={
        "project": plan.project.model_copy(update={"site": site})})
    findings = {f.element_tags[0]: f for f in rafter_span(CheckContext(
        plan=plan, model=catlin_model, preferences=Preferences(), profile=None))}
    assert findings["RF-HOUSE"].result is result
    assert said in findings["RF-HOUSE"].message
    assert findings["RF-GARAGE"].engineering_item == "rafter/RF-GARAGE"


def test_the_ijoist_roof_is_a_published_table_read_and_the_trussed_ones_are_not(
        catlin_model) -> None:
    """Catlin's three roofs split two ways, and the split is the point.

    RF-HOUSE is framed in 11-7/8" I-joists — an engineered product the sawn-lumber table
    does not publish. Until 2026-09-11 that made it an engineering item waiting for a seal.
    It is not: Weyerhaeuser publishes a horizontal clear span for exactly this joist at
    exactly this spacing and load, the roof authors that row, and reading it is a
    prescriptive act. The two TRUSSED roofs stay engineered, because they resolve no member
    for any table to describe.
    """
    ctx = CheckContext(plan=catlin_model.plan, model=catlin_model,
                       preferences=Preferences(), profile=None)
    findings = rafter_span(ctx)
    assert findings

    house = next(f for f in findings if "RF-HOUSE" in f.element_tags)
    assert house.result is Result.PASS
    assert house.authority is Authority.PRESCRIPTIVE
    assert house.engineering_item is None
    assert "TJ-4000" in house.message
    # The comparison is the HORIZONTAL run to the centreline, 17'-11 1/2". The sloped length
    # is 20.08' and would fail an 18'-4" row that the roof in fact passes.
    assert "17.96'" in house.message and "18.33'" in house.message

    trussed = [f for f in findings if "RF-HOUSE" not in f.element_tags]
    assert {f.engineering_item for f in trussed} == {"rafter/RF-GARAGE",
                                                     "rafter/RF-BW-CANOPY"}
    for finding in trussed:
        assert finding.result is Result.UNKNOWN
        assert finding.authority is Authority.ENGINEERED
        assert "resolves no rafters" in finding.message
        assert "this engine computes none" in finding.message


def test_an_engineered_profile_with_no_authored_row_is_unknown_not_engineered(
        catlin_model) -> None:
    """The house that authors nothing gets a hint, not a delegation.

    This is the behaviour ``engineered()``'s NO_CALC branch used to supply and the grader
    now has to: an off-table profile with no ``PublishedSpan`` is UNKNOWN PRESCRIPTIVE,
    because what is missing is authoring — somebody reading the maker's table — and not a
    professional seal.
    """
    findings = _rafter_findings_with(catlin_model, published=None)
    house = next(f for f in findings if "RF-HOUSE" in f.element_tags)
    assert house.result is Result.UNKNOWN
    assert house.authority is Authority.PRESCRIPTIVE
    assert house.engineering_item is None
    assert "no published table row is authored" in house.message


@pytest.mark.parametrize("edit,expected", [
    ({"member": "11.875 TJI 110"}, "the row is for"),
    ({"spacing": inch(16)}, "indexed at 16\" o.c."),
    ({"load_psf": 40.0}, "published at 40 psf"),
])
def test_a_row_that_stopped_describing_the_model_goes_unknown(catlin_model, edit,
                                                              expected) -> None:
    """Three drift guards, one each. A quoted allowable is true for the row it was read at.

    Retype the joist, change the spacing, or drop the row's load basis under this check's
    own demand, and the quotation stops describing this building. UNKNOWN naming the
    mismatch — never a PASS off a stale row, and never a FAIL, because a row that does not
    describe the member is silent about it rather than damning.
    """
    findings = _rafter_findings_with(catlin_model, edit=edit)
    house = next(f for f in findings if "RF-HOUSE" in f.element_tags)
    assert house.result is Result.UNKNOWN
    assert "no longer describes this member" in house.message
    assert expected in house.message


def test_a_run_past_the_published_row_fails(catlin_model) -> None:
    """The row at the site's own 50 psf: a row for a heavier load would be UNKNOWN."""
    findings = _rafter_findings_with(catlin_model, edit={"span": ft(12), "load_psf": 50.0})
    house = next(f for f in findings if "RF-HOUSE" in f.element_tags)
    assert house.result is Result.FAIL
    assert "past the 12.00'" in house.message


class _PlanWithRow:
    """catlin's plan with RF-HOUSE's authored row edited or removed.

    A stand-in rather than a ``model_copy``: ``PlanModel.elements`` is a dict keyed by kind
    and carries a cached tag index, and the check reads exactly two things off the plan —
    the site's ground snow and ``by_tag``. Rebuilding the whole model to change one field
    would test the copy more than the check.
    """

    def __init__(self, plan, roof):
        self._plan = plan
        self._roof = roof
        self.project = plan.project
        self.library = plan.library

    def by_tag(self, tag):
        return self._roof if tag == "RF-HOUSE" else self._plan.by_tag(tag)


def _rafter_findings_with(catlin_model, *, edit=None, published="keep"):
    """catlin's rafter findings with RF-HOUSE's authored row edited or removed."""
    plan = catlin_model.plan
    roof = plan.by_tag("RF-HOUSE")
    assert roof is not None and roof.published_span is not None
    if published is None:
        roof = roof.model_copy(update={"published_span": None})
    else:
        roof = roof.model_copy(update={
            "published_span": roof.published_span.model_copy(update=edit or {})})
    ctx = CheckContext(plan=_PlanWithRow(plan, roof), model=catlin_model,
                       preferences=Preferences(), profile=None)
    return rafter_span(ctx)


def test_catlin_sliding_snow_has_no_pair_left_to_screen(catlin_model) -> None:
    """The landed house, and since 2026-09-07 the interesting thing is an ABSENCE.

    The garage used to shed SOUTH onto the breezeway's polycarbonate canopy GL-BW-ROOF, 3.0'
    below its eave — a willing 4:12 standing-seam slope over an unwilling target — and six
    ``S-5! ColorGard`` guards answered it. The overhead door turned north, RF-GARAGE's ridge
    turned with it, and **south became a RAKE**. A rake sheds along itself into the eave
    beside it, so nothing discharges over the canopy any more; the guards were deleted rather
    than left standing over nothing. The two slopes now face east (open ground and a cabinet
    at grade, which is not a roof) and west (the window wall and the walk, nothing below).

    ``sliding_snow`` only sees ROOFS below a slope, so it now finds no pair here at all. That
    is the design fact and this test states it as one: **the check going quiet is asserted,
    not assumed.** If a GL-BW-ROOF pair ever comes back, the ridge has turned back and the
    guards owe a return trip — their row is written out in plan/storeys/garage.py.
    """
    ctx = CheckContext(plan=catlin_model.plan, model=catlin_model,
                       preferences=Preferences(), profile=None)
    findings = sliding_snow(ctx)
    assert not [f for f in findings if f.result is Result.FAIL], \
        [f.message for f in findings]
    assert not [f for f in findings if "GL-BW-ROOF" in f.message], \
        ["the canopy is under a rake now, not a slope",
         *(f.message for f in findings if "GL-BW-ROOF" in f.message)]
    assert not [c for c in catlin_model.plan.elements_of_kind("Connector")
                if str(getattr(c, "tag", "")).startswith("CN-G-SNOW-")], \
        "the guards were deleted with their target, not left standing over nothing"


@pytest.mark.parametrize("profile,spacing,expected", [
    ("2x6", 16.0, 9.1),
    ("2x12", 24.0, 13.4),
])
def test_the_span_table_is_keyed_by_profile_and_spacing(profile, spacing, expected) -> None:
    """A rafter table is published per spacing; interpolating between rows is a design."""
    from typehaus.checks.structural.snow import _RAFTER_SPAN_FT

    assert _RAFTER_SPAN_FT[(profile, spacing)] == expected
    assert ("11.875 I-joist", 16.0) not in _RAFTER_SPAN_FT
