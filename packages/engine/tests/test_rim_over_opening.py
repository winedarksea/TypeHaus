"""The floor's rim as the header of a gable end's lower wall, on TJ-8000 p.6's 1-ply rows."""

from __future__ import annotations

import copy
from dataclasses import replace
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
from typehaus.resolve.assembly_weight import wall_line_plf
from typehaus.resolve.beam_takedown import Load
from typehaus.resolve.framing.header_choice import span_stations
from typehaus.resolve.framing.solver import _structure_polygon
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


def _loads(ctx):
    index = LoadIndex.of(ctx.plan, ctx.model)
    [(wall, header, seen)] = [(w, h, seen) for w, h, op, seen in _headers(ctx) if op.tag == _DOOR]
    lo, hi = span_stations(seen)
    return wall, header, opening_loads(ctx, index, wall, lo, hi), lo, hi


def _rim(ctx, **over):
    wall, header, loads, lo, hi = _loads(ctx)
    return rim_over(ctx, wall, header, replace(loads, **over), lo, hi)


def test_a_flat_header_under_a_whole_named_rim_is_a_nailer() -> None:
    [flat] = _said(_ctx("flat 2x6 nonbearing"), flat_2x4_nonbearing_header)
    assert flat.result is Result.PASS and "of the 1,589 plf at 3'" in flat.message
    assert "within 12\" of either side of it, no hole" in flat.message
    assert "149 lb on the 1 full-height stud(s)" in flat.message


@pytest.mark.parametrize(("changes", "why"), [
    ({"edge_rim_board": None}, "set JoistSpec.edge_rim_board on FS-1; read here: 1.3E"),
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


def test_an_opening_above_sends_what_is_over_its_sill_to_its_jambs() -> None:
    """WIN-OVER, 36" wide from 30" along, its sill 24" up a wall 161.46" high. The strip is the west
    gable's by hand (test_roof_gable_edge): 21.70 dead, 50.63 snow."""
    ctx = _ctx(window_ft=2.5)
    *_, over, lo, _hi = _loads(ctx)
    own, _basis = wall_line_plf(ctx, ctx.model.wall("W-U-2a"))
    dead = 21.70 + own * (161.46 - 24) / 161.46
    [_line, cut] = [load for load in over.loads if not load.point]
    assert (cut.dead, cut.snow) == pytest.approx((-dead, -50.63), abs=0.02)
    assert (cut.lo, cut.hi) == pytest.approx((lo, ft(5.5).meters))
    [inside], [beside] = over.points, over.beside
    for jamb, inches in ((inside, 67.5), (beside, 28.5)):
        assert (jamb.dead, jamb.snow) == pytest.approx((dead * 1.5, 50.63 * 1.5), abs=0.05)
        assert jamb.lo == pytest.approx(ft(inches / 12).meters)


def test_what_lands_on_the_studs_beside_the_opening_is_in_the_rims_end() -> None:
    ctx = _ctx()
    *_, hi = _loads(ctx)
    at = hi + ft(1 / 12).meters
    bare, more = _rim(ctx), _rim(ctx, beside=(Load(at, at, 100.0, 300.0, 0.0, "a post"),))
    assert more.end_lb == pytest.approx(bare.end_lb + 400) and not more.missing
    far = _rim(ctx, beside=(Load(at + 1, at + 1, 100.0, 300.0, 0.0, "a post"),))
    assert far.end_lb == bare.end_lb
    assert "over 675 on 1 stud(s)" in "; ".join(
        _rim(ctx, beside=(Load(at, at, 0.0, 600.0, 0.0, "a post"),)).missing)
    assert "PT-X lands on the studs beside the opening" in "; ".join(
        _rim(ctx, beside_unknown=((at, "PT-X"),)).missing)


def test_a_floor_with_no_joist_on_the_walls_line_still_loads_it() -> None:
    """With FS-1's edge rim gone, half the bay to its next joist is still the wall's."""
    ctx = _ctx()
    before = _loads(ctx)[2].loads[0]
    x = ctx.model.wall("W-2").axis[0][0]
    ctx.model = copy.copy(ctx.model)
    ctx.model.floors = [replace(floor, members=tuple(
        m for m in floor.members if abs(m.p0[0] - x) > ft(3.5 / 12).meters))
        if floor.tag == "FS-1" else floor for floor in ctx.model.floors]
    [floor] = [f for f in ctx.model.floors if f.tag == "FS-1"]
    gap = min(abs(m.p0[0] - x) for m in floor.members if m.category == "joist")
    after = _loads(ctx)[2].loads[0]
    assert before.live > 0
    assert after.live == pytest.approx(gap / 2 / ft(1).meters * 40)

    # A drawn deck counts where it laps the studs by the 1 1/2" a joist needs.
    wall = ctx.model.wall("W-2")
    band = sorted(p[0] for p in _structure_polygon(wall))
    for lap_in, on in ((2.0, True), (0.25, False)):
        edge = band[0] + ft(lap_in / 12).meters
        deck = ((0.0, 0.0), (edge, 0.0), (edge, ft(14).meters), (0.0, ft(14).meters))
        drawn = replace(floor, deck_outline=deck)
        assert bool(_opening_loads.lines_over(SimpleNamespace(floors=[drawn], wall=None), wall,
                                              ft(4).meters, ft(6).meters)) is on
