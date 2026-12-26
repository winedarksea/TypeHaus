"""The floor's rim as the header of a gable end's lower wall, on TJ-8000 p.6's 1-ply rows."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import resolved
from _girt_shell_house import girt_shell_plan
from test_roof_gable_edge import _roof_of

from typehaus.checks.structural import _header_alone, _opening_loads, _rim_over_opening
from typehaus.checks.structural._header_alone import header_alone
from typehaus.checks.structural._opening_loads import OpeningLoads, opening_loads
from typehaus.checks.structural._rim_over_opening import rim_over
from typehaus.checks.structural.header_spans import (
    _headers,
    flat_2x4_nonbearing_header,
    header_span,
)
from typehaus.findings import Result
from typehaus.library.rim_boards import header_row, rim_board
from typehaus.model import JoistSpec, OpeningPosition, Window, ft
from typehaus.model.enums import StructuralRole
from typehaus.resolve.beam_takedown import Load
from typehaus.resolve.framing.header_choice import span_stations
from typehaus.resolve.header_loads import LoadIndex
from typehaus.resolve.rim_loads import RimLoad

#: In W-2 from 4', 28" wide, so one full-height stud each side is enough.
_DOOR = "D-RAISED"


def _ctx(spec="2-2x6", density=30.0, window_ft=None, **joists):
    """The gable end's main wall W-2, NONBEARING, under an I-joist floor with edge rims."""
    plan = _roof_of(girt_shell_plan())
    joists = {"edge_rim_board": "1.3E TimberStrand LSL", **joists}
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


def _rim(ctx):
    index = LoadIndex.of(ctx.plan, ctx.model)
    [(wall, header, seen)] = [(w, h, seen) for w, h, op, seen in _headers(ctx) if op.tag == _DOOR]
    lo, hi = span_stations(seen)
    return rim_over(ctx, wall, header, opening_loads(ctx, index, wall, lo, hi), lo, hi)


def test_a_flat_header_under_a_whole_named_rim_is_a_nailer() -> None:
    [flat] = _said(_ctx("flat 2x6 nonbearing"), flat_2x4_nonbearing_header)
    assert flat.result is Result.PASS and "of the 1,589 plf at 3'" in flat.message
    assert "no splice, hole or point load" in flat.message


@pytest.mark.parametrize(("changes", "why"), [
    ({"edge_rim_board": None}, "the plan does not name the rim board"),
    ({"edge_rim_board": "OSB"}, "no maker's header row is read here for a 1.25x11.875 rim of OSB"),
    ({"edge_rim_trim": (ft(3.5), ft(0))}, "past the opening"),
    ({"edge_rim_trim": (ft(5), ft(0))}, "it ends over the opening"),
    ({"density": 2000.0}, "over 675 on 1 stud(s)"),
    ({"density": 4000.0}, "it is asked for"),
    ({"window_ft": 2.5}, "WIN-OVER's jamb loads it at a point")])
def test_a_rim_that_misses_a_condition_is_not_counted(changes, why) -> None:
    assert why in "; ".join(_rim(_ctx(**changes)).missing)


def test_a_header_carries_all_that_stands_over_it_or_fails() -> None:
    """The table's roof row alone passes each of these."""
    [light] = _said(_ctx(window_ft=2.5))
    assert light.result is Result.PASS and "lb from WIN-OVER's jamb" in light.message
    [heavy] = _said(_ctx(density=4000.0))
    assert heavy.result is Result.FAIL and "R602.7(1)" in heavy.message
    [flat] = _said(_ctx("flat 2x6 nonbearing", density=4000.0), flat_2x4_nonbearing_header)
    assert flat.result is Result.FAIL and "it is asked for" in flat.message


def test_a_load_that_cannot_be_sized_is_unknown(monkeypatch) -> None:
    monkeypatch.setattr(_opening_loads, "rim_point_loads", lambda _model, _floor, _rim: [
        RimLoad(ft(5).meters, ft(5.3).meters, "PT-X")])
    [found] = _said(_ctx())
    assert found.result is Result.UNKNOWN and "PT-X stands on it" in found.message


def test_the_header_alone_is_the_hand_worked_one(monkeypatch) -> None:
    """600 plf dead + live and 1,000 lb of live at midspan, on 4' clear and two jacks."""
    lo, hi = 0.0, ft(4).meters
    mid = hi / 2
    over = OpeningLoads((Load(lo, hi, 200.0, 400.0, 0.0, "line"),
                         Load(mid, mid, 0.0, 1000.0, 0.0, "a post")), "")
    monkeypatch.setattr(_header_alone, "_wall_over",
                        lambda *_args: Load(lo, hi, 0.0, 0.0, 0.0, "no wall over it"))
    alone = header_alone(None, None, SimpleNamespace(profile="2-2x8"), over, 2, lo, hi)
    # 4.25' c-c: M = 600 x 4.25^2 / 8 + 1,000 x 4.25 / 4 = 2,417 lb-ft over 26.28 in3.
    by = {what: (stress, allowed) for what, stress, allowed, _ratio in alone.states}
    assert by["bending"] == pytest.approx((2417.2 * 12 / 26.281, 1050.0), rel=2e-3)
    assert by["shear"] == pytest.approx((1.5 * 1775 / 21.75, 135.0), rel=2e-3)
    assert by["bearing"] == pytest.approx((1850 / 9.0, 425.0), rel=2e-3)


def test_a_hole_over_the_opening_is_not_allowed(monkeypatch) -> None:
    ctx = _ctx()
    [floor] = [f for f in ctx.model.floors if f.tag == "FS-1"]
    z = floor.deck_z0_m - ft(0.5).meters
    path = tuple((ft(x).meters, ft(5).meters) for x in (18, 22))
    monkeypatch.setattr(_rim_over_opening, "run_radii", lambda _model: {"CD-X": 0.012})
    monkeypatch.setattr(_rim_over_opening, "run_polylines",
                        lambda _model: [("conduit", "CD-X", path, (z, z))])
    assert "CD-X is bored through it over the opening" in _rim(ctx).missing
