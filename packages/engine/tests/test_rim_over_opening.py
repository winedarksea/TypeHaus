"""The floor's rim as the header of a gable end's lower wall, on TJ-8000 p.6's 1-ply rows."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import resolved
from _girt_shell_house import girt_shell_plan
from test_roof_gable_edge import _roof_of

from typehaus.checks.structural import _rim_over_opening
from typehaus.checks.structural.header_spans import flat_2x4_nonbearing_header, header_span
from typehaus.findings import Result
from typehaus.library.rim_boards import header_row, rim_board
from typehaus.model import JoistSpec, OpeningPosition, Window, ft
from typehaus.model.enums import StructuralRole

#: In W-2 from 4', 28" wide, so one full-height stud each side is enough.
_DOOR = "D-RAISED"


def _ctx(spec="2-2x6", density=30.0, window_ft=None, **joists):
    """The gable end's main wall W-2, NONBEARING, under an I-joist floor with edge rims."""
    plan = _roof_of(girt_shell_plan())
    extra = () if window_ft is None else (Window(
        uid="WIN0000009", tag="WIN-OVER", host="W-U-2a", type_ref="WT", sill_height=ft(2),
        position=OpeningPosition(mode="from_node", node="N-U-2", offset=ft(window_ft))),)
    plan = plan.with_elements("upper", (*(
        e.model_copy(update={"joists": JoistSpec(
            member="11.875 TJI 230", direction="y", edge_rims=("lo", "hi"),
            bearing_refs=("W-1a", "W-1b", "W-3a", "W-3b"), **joists)})
        if e.tag == "FS-1" else e for e in plan.elements["upper"]), *extra))
    change = {"W-2": {"structural_role": StructuralRole.NONBEARING}, _DOOR: {"header_spec": spec}}
    plan = plan.with_elements("main", tuple(
        e.model_copy(update=change.get(e.tag, {})) for e in plan.elements["main"]))
    library = plan.library.model_copy(update={"materials": tuple(
        m.model_copy(update={"density": density}) for m in plan.library.materials),
        "door_types": tuple(d.model_copy(update={"width": ft(2, 4)})
                            for d in plan.library.door_types)})
    site = plan.project.site.model_copy(update={"ground_snow_load_psf": 50.0})
    plan = plan.model_copy(update={"library": library, "project": plan.project.model_copy(
        update={"site": site})})
    return SimpleNamespace(plan=plan, model=resolved(plan))


def _said(ctx, check=header_span):
    return [f for f in check(ctx) if _DOOR in f.element_tags]


def test_the_rows_are_page_6s() -> None:
    board = rim_board(1.25, 11.875)
    assert header_row(board, 2.875) == (3.0, 1589.0) and header_row(board, 6.03) == (6.5, 731.0)
    assert header_row(board, 8.1) is None


def test_a_rim_whole_over_the_opening_is_its_header() -> None:
    [found] = _said(_ctx())
    assert found.result is Result.PASS and "so the header is a nailer" in found.message
    assert "of the 1,589 plf at 3'" in found.message
    flat = _said(_ctx("flat 2x6 nonbearing"), flat_2x4_nonbearing_header)
    assert [f.result for f in flat] == [Result.PASS] and "nailers" in flat[0].message


@pytest.mark.parametrize(("changes", "why"), [
    ({"edge_rim_trim": (ft(3.5), ft(0))}, "past the opening"),
    ({"edge_rim_trim": (ft(5), ft(0))}, "it ends over the opening"),
    ({"density": 4000.0}, "it is asked for"),
    ({"window_ft": 2.5}, "W-U-2a's jamb pack loads it at a point")])
def test_a_rim_that_misses_a_condition_is_not_counted(changes, why) -> None:
    """The header is then read off Table R602.7, never left N/A."""
    [found] = _said(_ctx(**changes))
    assert why in found.message and "R602.7(1)" in found.message
    assert found.result in (Result.PASS, Result.FAIL)
    [flat] = [f for f in _said(_ctx("flat 2x6 nonbearing", **changes), flat_2x4_nonbearing_header)
              if why in f.message]
    assert flat.result is Result.ADVISORY and "alone under that" in flat.message


def test_a_hole_over_the_opening_is_not_allowed(monkeypatch) -> None:
    ctx = _ctx()
    [floor] = [f for f in ctx.model.floors if f.tag == "FS-1"]
    z = floor.deck_z0_m - ft(0.5).meters
    path = tuple((ft(x).meters, ft(5).meters) for x in (18, 22))
    monkeypatch.setattr(_rim_over_opening, "run_radii", lambda _model: {"CD-X": 0.012})
    monkeypatch.setattr(_rim_over_opening, "run_polylines",
                        lambda _model: [("conduit", "CD-X", path, (z, z))])
    [found] = _said(ctx)
    assert "CD-X is bored through it over the opening" in found.message
