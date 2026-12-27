"""Window.header_spec / Window.published_span: an LVL over a window, read off a table.

A window within R602.7's 8' is sized by the table unless it authors both an LVL spec and
the manufacturer's row that sizes it; then `structural.header_prescriptive` grades the row.
"""

from __future__ import annotations

import pytest
from _box_plan import box_library, box_plan, box_project

from typehaus.checks.registry import CheckContext, Preferences
from typehaus.checks.structural.header_prescriptive import header_within_prescriptive
from typehaus.findings import Authority, Result
from typehaus.model import PlanModel, ft, inch
from typehaus.model.elements import Window
from typehaus.model.refs import PublishedSpan, from_node
from typehaus.model.types import WindowType
from typehaus.resolve import resolve
from typehaus.resolve.framing.profiles import cross_section

_ROW = PublishedSpan(
    source="Test header guide", table="roof + floor, 36' width: 2-ply 9-1/4\" LVL",
    member='2-ply 9.25" LVL', span=ft(6, 0), condition="test row", load_psf=60.0)


def _plan(spec: str | None, row: PublishedSpan | None, ground: float | None = 50.0) -> PlanModel:
    """A bare 20x14 box with one 63" window on W-1."""
    window = Window(uid="WE60000001", tag="WIN-1", host="W-1", type_ref="WT-63",
                    position=from_node("N-1", ft(8)), sill_height=ft(2, 10),
                    header_spec=spec, published_span=row)
    library = box_library(window_types=(WindowType(tag="WT-63", width=inch(63),
                                                   height=inch(48)),))
    return box_plan(window, library=library,
                    project=box_project(ground_snow_load_psf=ground))


def _resolve(plan: PlanModel):
    model, findings = resolve(plan)
    assert not [f for f in findings if f.severity.value == "error"], (
        [f.message for f in findings])
    return model


def _header(plan: PlanModel):
    wall = next(w for w in _resolve(plan).walls if w.tag == "W-1")
    return next(m for m in wall.members if m.category == "header")


def _finding(plan: PlanModel):
    ctx = CheckContext(plan=plan, model=_resolve(plan), preferences=Preferences(),
                       profile=None)
    return [f for f in header_within_prescriptive(ctx) if "WIN-1" in f.element_tags]


def test_window_header_spec_reaches_the_framing_solver():
    header = _header(_plan('2-ply 9.25" LVL', _ROW))
    assert header.profile == "2-1.75x9.25 LVL"
    assert header.z1_m - header.z0_m == pytest.approx(inch(9.25).meters)
    assert cross_section(header.profile).plies == 2


def test_a_window_without_a_spec_keeps_the_table_header():
    assert "LVL" not in _header(_plan(None, None)).profile


def test_a_row_that_covers_the_opening_passes_prescriptively():
    (finding,) = _finding(_plan('2-ply 9.25" LVL', _ROW))
    assert finding.result is Result.PASS
    assert finding.authority is Authority.PRESCRIPTIVE
    assert finding.engineering_item is None


def test_a_row_shorter_than_the_opening_fails():
    short = _ROW.model_copy(update={"span": ft(4, 0)})
    (finding,) = _finding(_plan('2-ply 9.25" LVL', short))
    assert finding.result is Result.FAIL


@pytest.mark.parametrize(("ground", "load_psf", "result"), [
    (50.0, None, Result.PASS), (70.0, None, Result.UNKNOWN), (None, None, Result.UNKNOWN),
    (70.0, 64.0, Result.PASS)])  # 0.7 x 70 + 15 = 64
def test_a_row_that_states_no_load_is_read_only_at_50_psf(ground, load_psf, result):
    row = _ROW.model_copy(update={"load_psf": load_psf})
    (finding,) = _finding(_plan('2-ply 9.25" LVL', row, ground))
    assert finding.result is result
    if result is Result.UNKNOWN:
        assert "does not say what load it is for" in finding.message
        assert "load_psf" in finding.fix_hint


def test_a_row_for_another_member_is_unknown():
    (finding,) = _finding(_plan('2-ply 11.875" LVL', _ROW))
    assert finding.result is Result.UNKNOWN


@pytest.mark.parametrize(("spec", "row"), [(None, None), ('2-ply 9.25" LVL', None),
                                          (None, _ROW)])
def test_a_window_authoring_less_than_both_is_left_to_r602_7(spec, row):
    assert _finding(_plan(spec, row)) == []
