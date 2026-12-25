"""2024 IRC R403.5 crushed stone footings — ``code.R403_5_crushed_stone_footings``.

The rule has four independent ways to say no and they are answered by four different
people, so each is exercised on its own: the SCOPE (the jurisdiction's seismic category and
the designer's ``unbalanced_fill``), the STONE (a supplier's ticket), the CONSOLIDATION (the
excavator's method) and the SIZE (Table R403.4, against the wall the footing carries).

Graded on a box of four ICF stem walls (6" core, 2 1/2" EPS each face) on 20" x 8" stone
footings, the shape the rule was written for.
"""

from __future__ import annotations

import dataclasses
from functools import cache

import pytest
from _box_plan import box_library, box_plan, box_project, box_storey, resolved

from typehaus.checks.code.residential.crushed_stone_footings import (
    _structure_width_in,
    crushed_stone_footings,
)
from typehaus.checks.registry import CheckContext, Preferences
from typehaus.findings import Result
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.model import (
    Assembly,
    CrushedStoneSpec,
    Footing,
    FoundationWall,
    Layer,
    LayerFunction,
    Material,
    face,
    ft,
    inch,
)

_MATERIALS = (Material(tag="concrete", name="Concrete", r_per_inch=0.08),
              Material(tag="eps", name="EPS", r_per_inch=4.0))


def _eps(name: str) -> Layer:
    return Layer(name=name, material_ref="eps", thickness=inch(2.5),
                 function=LayerFunction.INSULATION)


_ICF = Assembly(tag="ICF6", layers=(
    _eps("eps-out"), Layer(name="concrete", material_ref="concrete", thickness=inch(6),
                           function=LayerFunction.STRUCTURE), _eps("eps-in")))


@cache
def _house():
    """(plan, model, findings) with four stone footings under the four walls."""
    footings = tuple(
        Footing(uid=f"FT0000000{i}", tag=f"FT-{i}", under=f"W-{side}", width=inch(20),
                depth=inch(8), material="crushed_stone", stone=CrushedStoneSpec())
        for i, side in enumerate("SENW", 1))
    plan = box_plan(
        *footings, library=box_library(materials=_MATERIALS, assemblies=(_ICF,)),
        project=box_project(grade=ft(0)), storey=box_storey("garage", elevation=ft(-4)),
        compass=True, wall_type=FoundationWall, assembly=_ICF.tag,
        alignment=face("concrete-ext"), top_elevation=ft(0), bottom_elevation=ft(-4),
        unbalanced_fill=ft(0))
    return plan, resolved(plan)


def _ctx(profile=MN_2020, **edits) -> CheckContext:
    """The box, with ``edits`` as ``{tag: {field: value}}`` applied to copies."""
    plan, model = _house()
    if edits:
        plan = plan.model_copy(deep=True)
        for el in plan.all_elements():
            for field, value in edits.get(el.tag.replace("-", "_"), {}).items():
                object.__setattr__(el, field, value)
    return CheckContext(plan=plan, model=model, preferences=Preferences(), profile=profile)


def _findings(ctx):
    return crushed_stone_footings(ctx)


def _one(ctx):
    found = _findings(ctx)
    assert len(found) == 1, [f.message for f in found]
    return found[0]


def _only(ctx, result):
    found = [f for f in _findings(ctx) if f.result is result]
    assert len(found) == 1, [f.message for f in _findings(ctx)]
    return found[0]


# ------------------------------------------------------------------ the passing box
def test_conforming_stone_footings_pass() -> None:
    """Table R403.4's one-storey conventional light-frame row wants D = 4" and, for a wall
    narrower than its first column, the widest published W (17"): 20" x 8" clears both."""
    found = _findings(_ctx())
    assert {f.result for f in found} == {Result.PASS}, [f.message for f in found]
    assert sorted(t for f in found for t in f.element_tags) == ["FT-1", "FT-2", "FT-3", "FT-4"]
    assert all("Seismic Design Category A" in f.message for f in found)


def test_the_six_inch_icf_core_is_below_table_r403_4s_first_column() -> None:
    """The column is the WALL's poured width: 6" of concrete in an 11" assembly, under the
    table's 8" first column. Reading the assembly would put it in the 12" column."""
    ctx = _ctx()
    assert _structure_width_in(ctx, "W-S") == pytest.approx(6.0, abs=1e-6)
    assert all('17" W' in f.message for f in _findings(ctx))


def test_minnesota_states_a_seismic_design_category_at_last() -> None:
    """R403.5 is scoped on it: a JURISDICTION fact, on the profile beside frost depth."""
    assert MN_2020.seismic_design_category == "A"


# ------------------------------------------------------------------------- the scope gates
def test_a_profile_that_states_no_category_reports_unknown() -> None:
    """Never a silent pass on the friendliest row."""
    found = _one(_ctx(dataclasses.replace(MN_2020, seismic_design_category=None)))
    assert found.result is Result.UNKNOWN
    assert "R301.2.2.1" in found.message
    assert len(found.element_tags) == 4, "the UNKNOWN names every footing it could not grade"


def test_category_d_fails_them_all_at_once() -> None:
    """One finding: the category is the jurisdiction's, not a footing's."""
    found = _one(_ctx(dataclasses.replace(MN_2020, seismic_design_category="D1")))
    assert found.result is Result.FAIL
    assert "A, B and C" in found.message


def test_a_house_with_no_stone_footing_earns_not_applicable() -> None:
    """N/A from positive evidence of absence (decision #32), never an empty list."""
    concrete = {f"FT_{i}": {"material": "concrete"} for i in range(1, 5)}
    found = _one(_ctx(**concrete))
    assert found.result is Result.NOT_APPLICABLE
    assert "every one is cast concrete" in found.message


def test_a_wall_that_retains_refuses_the_section() -> None:
    """R403.5's first condition: a NONRETAINING foundation."""
    found = _only(_ctx(W_S={"unbalanced_fill": ft(3.5)}), Result.FAIL)
    assert "NONRETAINING" in found.message
    assert set(found.element_tags) == {"FT-1", "W-S"}


def test_a_wall_that_states_nothing_is_unknown_not_a_pass() -> None:
    """The derived proxy is not evidence, and the check says which field would settle it."""
    found = _only(_ctx(W_S={"unbalanced_fill": None}), Result.UNKNOWN)
    assert "conservative proxy" in found.message


# -------------------------------------------------------------------- R403.4.1, term by term
@pytest.mark.parametrize("field,value,needle", [
    ("gradation", "MnDOT Class 5 aggregate base", "ASTM C33"),
    ("max_size", inch(1.0), 'exceeds the 1/2"'),
    ("min_size", inch(1.0 / 32.0), 'finer than the 1/16"'),
    ("angular", False, "angular"),
    ("free_of_fines", False, "organic, clayey or silty"),
    ("lift_thickness", inch(18), 'exceed the 8"'),
    ("consolidation", "tracked in with the excavator bucket", "vibratory plate"),
])
def test_each_r403_4_1_requirement_is_graded_by_name(field, value, needle) -> None:
    """Seven requirements, seven separate ways to fail, and each says which one.

    This is the whole reason ``CrushedStoneSpec`` is a model rather than the free-text
    ``aggregate`` string ``FootingBedding`` carries: a checker has to answer R403.4.1 term by
    term, and reading a gradation out of a substring is guessing. The parametrisation IS the
    specification — a requirement added to the section without a row here is one nothing
    grades.
    """
    found = _only(_ctx(FT_1={"stone": CrushedStoneSpec(**{field: value})}), Result.FAIL)
    assert needle in found.message
    assert found.element_tags == ("FT-1",)


def test_a_stone_footing_naming_no_stone_is_unknown() -> None:
    """Not a FAIL: nobody has said what the stone is. The finding names the constructor."""
    assert "CrushedStoneSpec" in _only(_ctx(FT_1={"stone": None}), Result.UNKNOWN).message


# ------------------------------------------------------------------------ Table R403.4, size
def test_a_shallow_footing_fails_on_the_tables_floor() -> None:
    """D = 4" is Table R403.4's minimum at every soil bearing value it publishes."""
    assert "minimum D of 4" in _only(_ctx(FT_1={"depth": inch(3)}), Result.FAIL).message


def test_a_narrow_footing_fails_against_the_widest_published_w() -> None:
    """16" under a 6" wall: under 17", and the message carries the extrapolation argument."""
    message = _only(_ctx(FT_1={"width": inch(16)}), Result.FAIL).message
    assert "NARROWER than Table R403.4's first column" in message
    assert "footnote a" in message


# ------------------------------------------------------------------ catlin, the real one
@pytest.mark.catlin
def test_catlins_eight_garage_footings_pass_on_stone(catlin_ctx) -> None:
    """Eight 20" x 8" strips under the garage's ICF stem runs: Table R403.4's one-storey row
    wants D = 4" and W up to 17", and both authored dimensions clear it."""
    found = _findings(catlin_ctx)
    assert {f.result for f in found} == {Result.PASS}, [
        f.message for f in found if f.result is not Result.PASS]
    tags = sorted(t for f in found for t in f.element_tags)
    assert len(tags) == 8, tags  # nine until FT-GF-N-DR retired, 2026-09-23
    assert all(t.startswith("FT-GF-") for t in tags), tags
    assert all("Seismic Design Category A" in f.message for f in found)

