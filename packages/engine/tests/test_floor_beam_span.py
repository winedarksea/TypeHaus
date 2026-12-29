"""``structural.floor_beam_span`` - a floor beam's takedown against its published load row.

The starter's numbers are hand-worked in ``houses/starter/notes/starter_basis.md`` §5, Catlin's
in ``houses/catlin/notes/center_beams.md`` and ``spiral_column_load.md``.
"""

from __future__ import annotations

import math
from copy import copy
from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.structural import floor_beam_span
from typehaus.checks.structural.floor_beam_span import _grade, _post_seats
from typehaus.findings import Result
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.hung import hung_connections
from typehaus.model.refs import PublishedSpan
from typehaus.quantities import ft
from typehaus.resolve import beam_points, beam_stack, header_points
from typehaus.resolve.beam_bearings import BeamBearing, BeamLine, BeamSpan, beam_lines
from typehaus.resolve.beam_stack import lies_on_walls
from typehaus.resolve.beam_stairs import flights_on
from typehaus.resolve.beam_takedown import (
    BeamTakedown,
    Load,
    _end_shears,
    _equivalent_plf,
    _moments,
    _Underivable,
)
from typehaus.resolve.header_loads import _Load

_FT = 0.3048


def _row(**over):
    return PublishedSpan(**{
        "source": "maker", "table": "row", "member": "3-1.75x11.875 LVL", "span": ft(4),
        "condition": "dry", "capacity_plf": 1000.0, "live_capacity_plf": 800.0,
        "shear_lb": 11850.0, **over})


def _hall(ctx, row):
    """Catlin's BM-M-HALL: 3.55' c-c under 18' of deck, so 900 plf total, 720 live."""
    lines = {line.beam.tag: line for line in beam_lines(ctx.plan, ctx.model)}
    line = lines["BM-M-HALL"]
    line.beam = line.beam.model_copy(update={"published_span": row})
    return _grade(ctx, line, BeamTakedown(ctx, lines))[0]


def test_a_row_passes_fails_and_is_missed(catlin_ctx):
    ok = _hall(catlin_ctx, _row())
    assert ok.result is Result.PASS and "900 plf <= 1,000" in ok.message
    assert _hall(catlin_ctx, _row(capacity_plf=890.0)).result is Result.FAIL
    live = _hall(catlin_ctx, _row(live_capacity_plf=700.0))
    assert live.result is Result.FAIL and "720 plf live" in live.message
    assert _hall(catlin_ctx, _row(shear_lb=1500.0)).result is Result.FAIL
    assert _hall(catlin_ctx, _row(member="2-1.75x11.875 LVL")).result is Result.UNKNOWN
    bare = _hall(catlin_ctx, None)
    assert bare.result is Result.UNKNOWN and "no published load row" in bare.message


def test_catlin_beams_match_the_hand_takedown(catlin_ctx):
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    takedown = BeamTakedown(catlin_ctx, lines)
    hand = {"BM-M-HALL": (3.55, 900, 720, 1598), "BM-S-HALL": (8.27, 1168, 742, 4829),
            "BM-S-BATH-E": (4.06, 282, 200, 572), "BM-S-GALLERY": (8.375, 152, 127, 737),
            "BM-S-NOOK-E": (5.11, 53.1, 42.5, 114), "BM-S-NOOK-N": (1.94, 23.6, 18.9, 22.9),
            "BM-M-SPIRAL": (17.53, 227, 154, 1385)}
    for tag, (feet, total, live, shear) in hand.items():
        (span,) = lines[tag].spans()
        demand = takedown.demand(lines[tag])
        assert span.length_m / _FT == pytest.approx(feet, abs=0.01), tag
        assert (demand.total_plf, demand.live_plf, demand.shear_lb) == pytest.approx(
            (total, live, shear), rel=0.01), tag
        assert [f.result for f in _grade(catlin_ctx, lines[tag], takedown)][0] is Result.PASS, tag


def test_a_spiral_kit_with_no_weight_leaves_its_beam_unknown(catlin_ctx, monkeypatch):
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    ((stair, resolved, centred),) = beam_points.spirals_on(
        catlin_ctx.plan, catlin_ctx.model, lines["BM-M-SPIRAL"])
    bare = stair.model_copy(update={
        "spiral": stair.spiral.model_copy(update={"kit_weight_lb": None})})
    monkeypatch.setattr(beam_points, "spirals_on", lambda *_: [(bare, resolved, centred)])
    finding = _grade(catlin_ctx, lines["BM-M-SPIRAL"], BeamTakedown(catlin_ctx, lines))[0]
    assert finding.result is Result.UNKNOWN and "kit_weight_lb" in finding.message


def test_a_deck_outdoors_is_not_read_without_its_snow(catlin_ctx):
    """A header or a beam it reaches would otherwise pass on dead and live load alone."""
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    line, takedown = lines["BM-M-HALL"], BeamTakedown(catlin_ctx, lines)
    deck = catlin_ctx.plan.by_tag("FS-S-WEST").model_copy(update={"service": "deck"})
    with pytest.raises(_Underivable, match="snow"):
        takedown._floor(line, deck, (0.0, line.length_m))


def test_a_point_on_a_header_matches_the_hand_note():
    """header_spans_r602_7.md section 5b: 2,281 lb, 20.74" along 29.24", on 3,201 plf."""
    at = 20.74 * 0.0254
    line = Load(0.0, 29.24 * 0.0254, 3201.0, 0.0, 0.0, "line")
    demand, shear = header_points.with_points(line, (Load(at, at, 2281.0, 0.0, 0.0, "BM"),))
    assert (demand, shear) == pytest.approx((4381, 5517), rel=0.005)


def test_a_post_is_read_on_the_beam_under_it(catlin_ctx, monkeypatch):
    """Too much on its end fails; not walked is UNKNOWN where no span would say so."""
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    line, takedown = lines["BM-M-SPIRAL"], BeamTakedown(catlin_ctx, lines)

    def seats(parts):
        monkeypatch.setattr(floor_beam_span, "post_load", lambda *_: parts)
        return [f.result for f in _post_seats(catlin_ctx, line, takedown)]

    # Over 425 psi on both ends: P-S-NOOK is 12.25 sq in, P-S-LAND 19.25 (8,181 lb).
    assert seats((9000.0, 0.0, 0.0)) == [Result.FAIL] * 2
    assert seats("why") == []
    monkeypatch.setattr(line, "spans", lambda: [])
    assert seats("why") == [Result.UNKNOWN] * 2


def test_a_stair_hung_on_a_beams_face_loads_it(catlin_ctx):
    """ST-A-STEPS on BM-S-GALLERY, center_beams.md §1: 433 lb at 6.79', and every stringer the
    hangers find on a beam is in that beam's load."""
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    line, takedown = lines["BM-S-GALLERY"], BeamTakedown(catlin_ctx, lines)
    steps = [x for x in takedown.loads(line) if x.what == "ST-A-STEPS"]
    pounds = [(x.dead + x.live) * (1 if x.point else (x.hi - x.lo) / _FT) for x in steps]
    assert sum(pounds) == pytest.approx(433, abs=1)
    middle = sum(p * (x.lo + x.hi) / 2 for p, x in zip(pounds, steps, strict=True)) / sum(pounds)
    assert middle / _FT == pytest.approx(6.79, abs=0.01)
    # Bending alone: study_void.md §2 adds the loads' own peaks and finds 0.08.
    (span,) = line.spans()
    moment = max(_moments(takedown.loads(line), (1.0, 1.0, 0.0), span))
    assert moment == pytest.approx(1302, rel=0.005) and moment / 17800 < 0.08

    model = catlin_ctx.model
    hung = {(c.carrier_tag, c.member_key) for c in hung_connections(
        model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)
        if c.member_category == "stringer" and c.carrier_tag in lines}
    assert hung == {(tag, f"{m.parent_uid}:{m.child_key}") for tag, on in lines.items()
                    for _stair, rows in flights_on(model, on, lines.values()) for m, *_ in rows}
    # One that names the beam in bearing_refs is counted once.
    stair = next(s for s in model.stairs if s.tag == "ST-A-STEPS")
    takedown = BeamTakedown(catlin_ctx, lines)
    takedown.index.on_beams["BM-S-GALLERY"].append(
        _Load("ST-A-STEPS", True, footprint=tuple(stair.outline)))
    assert len([x for x in takedown.loads(line) if x.what == "ST-A-STEPS"]) == len(steps)
    # A second flight, or a stringer that does not reach the face, may bear on it another way.
    (short, *rest) = [m for m in stair.members if m.category == "stringer"]
    others = [m for m in stair.members if m.category != "stringer"]
    away = replace(short, p0=(short.p0[0] - 1, short.p0[1]), p1=(short.p1[0] - 1, short.p1[1]))
    for partly in (replace(stair, layout="u_split_landing"),
                   replace(stair, members=(*others, away, *rest))):
        ctx = SimpleNamespace(plan=catlin_ctx.plan, model=copy(model))
        ctx.model.stairs = [partly if s is stair else s for s in model.stairs]
        takedown = BeamTakedown(ctx, lines)
        takedown.index.on_beams["BM-S-GALLERY"].append(
            _Load("ST-A-STEPS", True, footprint=tuple(stair.outline)))
        assert takedown.loads(line) == "ST-A-STEPS bears on the line as a point"


@pytest.mark.catlin
def test_the_hall_beams_load_has_wood_all_the_way_down(catlin_ctx):
    """notes/center_beams.md §6: no check reads a wall's point load through a floor, so the
    block's seat, its stock and the studs under it are held here. The plate the block stands on
    is the one the floor stands on, and the added studs stand on the wall's one sole plate."""
    model, inch_ = catlin_ctx.model, 0.0254
    solid = {s.tag: s for s in model.solids}
    block, pack = solid["P-M-C3-SQUASH"], solid["P-B-CN-C3"]
    above, below = model.wall("W-M-C3"), model.wall("W-B-CN")
    sole = [m for m in above.members if m.child_key.startswith("plate-bottom")]
    assert {m.material for m in sole} == {"df-l-no2"}
    assert block.z1_m == pytest.approx(sole[0].z0_m)
    tops = [m for m in below.members if m.child_key.startswith("plate-top")]
    assert block.z0_m == pytest.approx(max(m.z1_m for m in tops))
    assert block.z0_m / inch_ == pytest.approx(-11.875)
    (floor_sole,) = [m for m in below.members if m.child_key.startswith("plate-bottom")]
    assert (pack.z0_m, pack.z1_m) == pytest.approx((floor_sole.z1_m, min(m.z0_m for m in tops)))
    lo, hi = (f(y for _, y in block.outline) / inch_ for f in (min, max))
    ends = [m.p0[1] / inch_ for m in above.members if m.child_key in ("corner-end", "stud-000")]
    assert len(ends) == 2 and all(lo < y - 0.75 and y + 0.75 < hi for y in ends)
    stud, = (m for m in below.members if m.child_key == "stud-000")
    assert lo < min(y for _, y in pack.outline) / inch_ + 0.25 and stud.p0[1] / inch_ + 0.75 < hi


def _hall_from(ctx, node):
    """BM-M-HALL's own findings, its south end at ``node``."""
    plan = ctx.plan
    lines = {line.beam.tag: line for line in beam_lines(plan, ctx.model)}
    old = lines["BM-M-HALL"]
    beam = old.beam.model_copy(update={"start_node": node})
    lines["BM-M-HALL"] = line = BeamLine(plan, ctx.model, beam, old.top_z)
    return _grade(ctx, line, BeamTakedown(ctx, lines))


def test_a_beam_standing_over_another_loads_its_plate_and_studs(catlin_ctx):
    """center_beams.md section 5. From the wall corner, a 2 3/4" lap: BM-S-HALL's 4,962 lb and
    this beam's 1,683 are 6,309 lb together (437 psi), and the plate fails. 1" more takes it."""
    row, south, north = _hall_from(catlin_ctx, "N-M-C2")
    assert south.result is Result.FAIL and "BM-S-HALL standing over it: 6,309 lb" in south.message
    assert (row.result, north.result) == (Result.PASS, Result.PASS)
    assert "end shear 1,580" in row.message  # over the lap, so not in the span
    _, south, _ = _hall_from(catlin_ctx, "N-M-C2-BM-S")
    assert south.result is Result.PASS and "6,486 lb needs 2.9\"" in south.message
    assert "2 stud(s) under it, 393 psi" in south.message


def test_a_ridge_off_its_walls_is_never_read_as_a_plate(catlin_ctx):
    """RB-HOUSE hands the roof down as a plate only because walls are under it from end to end,
    the gables included. Spanning to a second support, or running past the wall it names onto
    nothing, its reaction is a point this does not size."""
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    ridge, hall = lines["RB-HOUSE"], lines["BM-S-HALL"]
    assert lies_on_walls(catlin_ctx.model, ridge)
    (on,) = ridge.bearings
    ridge.bearings = (BeamBearing(on.refs, on.lo, on.lo + 0.1, "wall"),
                      BeamBearing(on.refs, 25 * _FT, 25 * _FT + 0.1, "wall"))
    loads = BeamTakedown(catlin_ctx, lines).loads(hall)
    assert isinstance(loads, str) and "RB-HOUSE" in loads

    ridge.bearings = (on,)
    (x0, y0), (x1, y1) = ridge.axis
    ridge.axis, ridge.length_m = ((x0, y0), (x1, y1 + 4 * _FT)), ridge.length_m + 4 * _FT
    assert not lies_on_walls(catlin_ctx.model, ridge)
    loads = BeamTakedown(catlin_ctx, lines).loads(hall)
    assert isinstance(loads, str) and "RB-HOUSE" in loads


def test_an_end_hung_in_trimmers_needs_its_hanger(catlin_ctx):
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    line, takedown = lines["BM-S-GALLERY"], BeamTakedown(catlin_ctx, lines)
    assert _grade(catlin_ctx, line, takedown)[0].result is Result.PASS
    line.beam = line.beam.model_copy(update={"tag": "BM-UNHUNG"})  # no hanger names it
    (bare,) = _grade(catlin_ctx, line, takedown)
    assert bare.result is Result.UNKNOWN and "no joist hanger is authored" in bare.message


def test_a_tail_past_its_only_bearing_is_not_lying_throughout(catlin_ctx):
    lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
    line, takedown = lines["BM-M-HALL"], BeamTakedown(catlin_ctx, lines)
    for tail_in, result in ((0.0, Result.PASS), (11.0, Result.UNKNOWN)):
        line.bearings = (BeamBearing(("W",), 0.0, line.length_m - tail_in * 0.0254, "wall"),)
        assert [f.result for f in _grade(catlin_ctx, line, takedown)] == [result]


def test_a_beam_off_both_plan_axes_says_it_cannot_be_walked(catlin_ctx):
    """The same beam under the same deck, turned: it was read as if it ran along x."""
    def loads(turn):
        lines = {line.beam.tag: line for line in beam_lines(catlin_ctx.plan, catlin_ctx.model)}
        line = lines["BM-M-HALL"]
        (x, y), length = line.axis[0], line.length_m
        line.direction = (math.cos(turn), math.sin(turn))
        line.axis = (line.axis[0], (x + length * math.cos(turn), y + length * math.sin(turn)))
        takedown = BeamTakedown(catlin_ctx, lines)
        with pytest.raises(_Underivable, match="along neither plan axis"):
            takedown._roof(line, "RF", (0.0, length))
        return takedown.loads(line)

    assert "along neither plan axis" in loads(math.radians(45))


def test_a_point_load_reads_as_its_equivalent_uniform_load():
    end = BeamBearing(("W",), 0.0, 0.0, "wall")
    span = BeamSpan(end, BeamBearing(("W",), 10 * _FT, 10 * _FT, "wall"), 0.0, 10 * _FT)
    dead = (1.0, 0.0, 0.0)
    uniform = Load(0.0, 10 * _FT, 100.0, 0.0, 0.0, "w")
    middle = Load(5 * _FT, 5 * _FT, 1000.0, 0.0, 0.0, "p")
    assert _equivalent_plf([uniform], dead, span) == pytest.approx(100.0, rel=1e-3)
    # PL/4 = wL²/8 -> 2P/L = 200 plf; deflection asks 1.6P/L = 160, so moment governs.
    assert _equivalent_plf([uniform, middle], dead, span) == pytest.approx(300.0, rel=1e-3)
    near = Load(1 * _FT, 1 * _FT, 1000.0, 0.0, 0.0, "p")
    assert _end_shears([near], dead, span) == pytest.approx((900.0, 100.0))


def test_starter_beams_match_the_hand_takedown(starter_dir):
    from typehaus.checks.run import build_context_from_model
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    model, findings = resolve(plan)
    ctx = build_context_from_model(model, findings, starter_dir)
    lines = {line.beam.tag: line for line in beam_lines(plan, model)}
    takedown = BeamTakedown(ctx, lines)
    hand = {"BM-MAIN-W": (11.10, 1415, 1040, 7860), "BM-MAIN-E": (10.41, 791, 629, 7372),
            "BM-FLUSH": (9.76, 650, 520, 3199)}
    for tag, (feet, total, live, shear) in hand.items():
        (span,) = lines[tag].spans()
        demand = takedown.demand(lines[tag])
        assert span.length_m / _FT == pytest.approx(feet, abs=0.01)
        assert (demand.total_plf, demand.live_plf, demand.shear_lb) == pytest.approx(
            (total, live, shear), rel=0.005)
    # BM-FLUSH's end stands on W-102 over BM-MAIN-E's end: the sill takes 3,823 + 3,266 lb.
    main_e = takedown.demand(lines["BM-MAIN-E"])
    assert main_e.over[1] == ("BM-FLUSH",) or main_e.over[0] == ("BM-FLUSH",)
    assert min(main_e.reactions_lb) == pytest.approx(7089, rel=0.005)
    # Three studs under every beam end on a stud wall (decision #178).
    half = 5.5 / 2 * 0.0254
    for tag, wall_tag in (("BM-MAIN-W", "W-B-STR-S"), ("BM-MAIN-E", "W-B-STR-S"),
                          ("BM-FLUSH", "W-113"), ("BM-FLUSH", "W-102")):
        (span,) = lines[tag].spans()
        end = span.left if wall_tag in span.left.refs else span.right
        at = lines[tag].point(min(max(span.lo, end.lo), end.hi) if end is span.left else span.hi)
        wall = next(w for w in model.walls if w.tag == wall_tag)
        studs = {(round(m.p0[0], 4), round(m.p0[1], 4)) for m in wall.members
                 if m.category in ("stud", "king", "corner") and m.p0 == m.p1
                 and max(abs(m.p0[0] - at[0]), abs(m.p0[1] - at[1])) <= half + 0.02}
        assert len(studs) >= 3, (tag, wall_tag, studs)
    # The flush beam 3/4" behind the stair well's edge carries it: no header beside the beam.
    assert not [m for f in model.floors for m in f.members
                if m.child_key.startswith("header-FO-BSMT-STAIR")]


def _on_wall(tag, end, soffit):
    """A 3 m beam from the origin to ``end``, its near bearing on walls W and W2."""
    line = BeamLine.__new__(BeamLine)
    line.beam, line.section = SimpleNamespace(tag=tag), SimpleNamespace(width_m=0.1, depth_m=0.24)
    line.axis, line.length_m = ((0.0, 0.0), end), 3.0
    line.direction = (end[0] / 3.0, end[1] / 3.0)
    line.soffit_z, line.top_z = soffit, soffit + 0.24
    near = SimpleNamespace(kind="wall", lo=0.0, hi=0.14, length_m=0.14, refs=("W", "W2"))
    line.spans = lambda: [SimpleNamespace(left=near, right=SimpleNamespace(kind="post"))]
    return line


_CORNER = ((-0.1, -0.1), (0.2, -0.1), (0.2, 0.2), (-0.1, 0.2))


def _wall(tag, base, top, rake=(None, None)):
    return SimpleNamespace(tag=tag, frame_base_z_m=base, z1_m=top, top_z0_m=rake[0],
                           top_z1_m=rake[1], axis=((0.0, 0.0), (0.0, 4.0)))


#: Over the corner, and an L whose notch the corner stands in.
_DECK = ((-1.0, -1.0), (3.0, -1.0), (3.0, 4.0), (-1.0, 4.0))
_ELL = ((-1.0, 1.0), (1.0, 1.0), (1.0, -1.0), (3.0, -1.0), (3.0, 4.0), (-1.0, 4.0))


def _joists(z0, z1, deck=_DECK):
    """A floor's joists round the corner, from ``z0`` to ``z1``."""
    return SimpleNamespace(deck_outline=deck, deck_voids=(), members=[SimpleNamespace(
        category="joist", p0=(x, -1.0), p1=(x, 4.0), z0_m=z0, z1_m=z1) for x in (-1.0, 3.0)])


@pytest.mark.parametrize(("w", "base2", "floors", "followed"), [
    # Trusses 0.95 m (37") deep, seated on W: deeper than the 30" taken for a floor on trust.
    (_wall("W", 2.72, 5.0), 5.97, [_joists(5.0, 5.95)], True),
    # W's top rakes from 4 m to 6: at the corner it is 4 m, 0.3 m of floor under W2.
    (_wall("W", 2.72, 6.0, rake=(4.0, 6.0)), 4.3, [], True),
    # The same gap as the first with nothing drawn in it.
    (_wall("W", 2.72, 5.0), 5.97, [], False),
    # W2 stands on a floor 1 m clear of W: a room is between, and the joists carry W2.
    (_wall("W", 2.72, 5.0), 6.32, [_joists(6.0, 6.3)], None),
    # That floor is an L and W2 is in its notch, so nothing says what holds W2 up.
    (_wall("W", 2.72, 5.0), 6.32, [_joists(6.0, 6.3, _ELL)], False),
    # The floor's joists are on the lower beam itself, and W2 on the floor.
    (_wall("W", 0.0, 2.4), 3.02, [_joists(2.7, 3.0)], True)])
def test_a_beam_end_over_another_is_followed_told_or_left(monkeypatch, w, base2, floors,
                                                          followed):
    """Beam A's end is over the lower beam in plan, on W2; only W stands on the lower beam."""
    monkeypatch.setattr(beam_stack, "structure_ring", lambda wall: _CORNER)
    model = SimpleNamespace(walls=[w, _wall("W2", base2, base2 + 2.5)], floors=floors, solids=[])
    low, high = _on_wall("LOW", (3.0, 0.0), 2.46), _on_wall("A", (3.0, 0.0), base2 + 2.5)
    near = SimpleNamespace(kind="wall", lo=0.0, hi=0.14, length_m=0.14, refs=("W2",))
    high.spans = lambda: [SimpleNamespace(left=near, right=SimpleNamespace(kind="post"))]
    over = beam_stack.beams_over(model, low, [low, high])
    assert [told for *_, told in over] == ([] if followed is None else [followed])
    if followed is False:  # and the beam's load is not known, rather than short
        takedown = BeamTakedown.__new__(BeamTakedown)
        takedown.model, takedown.lines = model, {"LOW": low, "A": high}
        with pytest.raises(_Underivable, match="A ends over the line"):
            takedown._stacked(low, [])


def test_two_beams_at_one_level_both_load_the_beam_below(monkeypatch):
    """Neither carries the other, so both count; a third standing on one of them does not."""
    walls = [_wall("W", 2.72, 5.0), _wall("W2", 5.26, 7.5)]
    monkeypatch.setattr(beam_stack, "structure_ring", lambda wall: _CORNER)
    lines = [_on_wall("A", (3.0, 0.0), 2.46), _on_wall("B", (3.0, 0.0), 5.0),
             _on_wall("C", (0.0, 3.0), 5.0), _on_wall("D", (3.0, 0.0), 7.5)]
    over = beam_stack.beams_over(
        SimpleNamespace(walls=walls, floors=[], solids=[]), lines[0], lines)
    assert [o.beam.tag for o, *_ in over] == ["B", "C"]
