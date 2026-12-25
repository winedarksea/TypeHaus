"""What a spiral's rules must not pass, on ``test_spiral_stair``'s kit, and the note's headroom."""

from __future__ import annotations

import dataclasses
import re
from types import SimpleNamespace

import pytest
from _helpers import check_context
from shapely.geometry import Polygon, box
from test_spiral_stair import BEARING, CX, RULE, _found, _guard, _plan, _spec

from typehaus.checks.code.residential import spiral_headroom
from typehaus.checks.code.residential.inner_decks import carried_intervals
from typehaus.checks.code.residential.spiral_doors import door_over_spiral
from typehaus.checks.code.residential.spiral_platform import clear_way
from typehaus.checks.code.residential.spiral_stair import _guards
from typehaus.findings import Result
from typehaus.model import (
    DeckLayer,
    FloorOpening,
    FloorOpeningEdgeInterval,
    FloorOpeningPocketClosure,
    FloorSystem,
    JoistReinforcement,
    JoistSpec,
    SpiralRailSpec,
)
from typehaus.quantities import ft, inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.floor_opening_pockets import drop_occupied_guard_pockets
from typehaus.resolve.framing.roof_lines import extra_rafter_lines
from typehaus.resolve.stairs.spiral import resolve_spiral_stair
from typehaus.resolve.stairs.spiral_geometry import resolve_spiral

IN = 0.0254


@pytest.fixture(scope="module")
def ctx():
    return check_context(plan=_plan())


def _bearing(line, plate, plies):
    floor = FloorSystem(
        uid="FSMAIN0001", tag="FS-M", subfloor=DeckLayer(material_ref="wood", thickness=inch(.75)),
        joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="x",
                         bearing_refs=("W-0", "W-12", "W-24"), extra_lines=(inch(line),)),
        reinforcements=(JoistReinforcement(at=pt(inch(CX), inch(line)), plies=plies,
                                           source="notes/x.md"),))
    spec = _spec(base_plate_diameter=inch(plate) if plate else None,
                 center=pt(inch(CX), inch(74)), platform_size=(inch(31), inch(30)))
    (finding,) = _found(check_context(plan=_plan(
        spec, main=(floor,), base_elevation=inch(.75), top_elevation=ft(9))), BEARING)
    return finding


@pytest.mark.parametrize(("line", "plate", "plies", "result"), [
    (70, 8, 4, Result.PASS),
    (74, 8, 4, Result.FAIL),  # the plies all stand to one side of the authored line
    (70, 14, 4, Result.FAIL),
    (70, None, 4, Result.PASS)])  # unsized: the column is graded
def test_the_whole_plate_bears_on_the_pack(line, plate, plies, result):
    finding = _bearing(line, plate, plies)
    assert finding.result is result, finding.message
    assert ("base plate up to" in finding.message) is (plate is None and result is Result.PASS)


def test_the_largest_plate_it_names_is_no_larger_than_the_pack_bears():
    """The near corner is the pack's south face, 5.25" off, where the block ends 1.25" over."""
    most = float(re.search(r'up to ([\d.]+)"', _bearing(70, None, 4).message)[1])
    assert most == 10.7  # 2 x hypot(5.25, 1.25) = 10.79, rounded down
    assert _bearing(70, most, 4).result is Result.PASS
    assert _bearing(70, most + 0.25, 4).result is Result.FAIL


def _stair(treads, centre, rise=(121.5, 241.5)):
    well = FloorOpening(uid="FO00000009", tag="FO-9", outline=tuple(
        pt(inch(x), inch(y)) for x, y in ((240, 40), (320, 40), (320, 110), (240, 110))))
    plan = _plan(_spec(treads, center=pt(inch(centre), inch(74))))
    authored = next(e for e in plan.elements["main"] if e.tag == "ST-1")
    stair, findings = resolve_spiral_stair(authored, well, *(inch(z).meters for z in rise))
    assert not findings
    return stair


@pytest.mark.parametrize(("treads", "centre", "boxed", "under", "ceiling", "column"), [
    (13, 278, None, 75.14, 77.04, 77.92), (12, 277, None, 81.08, 77.54, 78.42),
    (12, 277, (275, 277), 81.08, 78.54, 78.42)])
def test_headroom_measures_the_notes_layouts(ctx, monkeypatch, treads, centre, boxed, under,
                                             ceiling, column):
    """The note's sloped ceiling, H(x) = 216.04 - x/2 over the attic floor, and nothing else."""
    stair = _stair(treads, centre)
    top = stair.spiral.platform_z1_m
    model = dataclasses.replace(ctx.model, stairs=[stair], floors=[], solids=[], ceilings=[
        SimpleNamespace(tag="CEIL", z0_m=None,
                        outline=[(0, 0), (11, 0), (11, 11), (0, 11)])])
    monkeypatch.setattr(spiral_headroom, "sloped_plane", lambda *_: SimpleNamespace(
        z_at=lambda at: top + (216.04 - at[0] / IN / 2) * IN))
    bodies = [SimpleNamespace(tag="BOX", footprint=[
        (boxed[i] * IN, y * IN) for i, y in ((0, 74), (1, 74), (1, 105), (0, 105))])
              ] if boxed else []
    monkeypatch.setattr(spiral_headroom, "fixed_bodies", lambda *_: bodies)
    measured = spiral_headroom.measure_headroom(model, stair)
    low = {(c.over, c.under): c.height_m / IN for c in measured.clearances}
    assert low["treads", "its own platform"] == pytest.approx(under, abs=0.01)
    assert low["treads", "CEIL"] == pytest.approx(column, abs=0.01)
    assert low["platform", "CEIL"] == pytest.approx(min(ceiling, column), abs=0.01)
    walking, _ = spiral_headroom.walking_platform(model, stair.spiral)
    east = walking.bounds[2] / IN
    assert 216.04 - east / 2 == pytest.approx(ceiling, abs=0.01)


def test_a_body_across_the_platform_cuts_the_way(ctx):
    stair = ctx.model.stairs[0]
    plate = Polygon(stair.spiral.platform)
    x0, y0, x1, y1 = plate.bounds
    west = [((x0, y1), (x0, y0), (-1.0, 0.0))]
    # The arrival edge runs from the column's face, so it is 29.25 of the platform's 31.
    assert clear_way(stair, plate, west) / IN == pytest.approx(29.25, abs=0.05)
    spanning = plate.difference(box(x0, y0 + 0.2, x1, y0 + 0.3))
    assert clear_way(stair, spanning, west) / IN < 10
    assert clear_way(stair, plate.difference(box(x0, y0, x0 + 0.1, y1)), west) == 0.0
    north = [((x1, y1), (x0, y1), (0.0, 1.0))]
    assert clear_way(stair, spanning, north) == 0.0
    assert clear_way(stair, plate, []) == 0.0


def test_a_notch_between_two_contacts_stays_open():
    well = box(0, 0, 10, 8)
    deck = box(0, 0, 9, 3).difference(box(3, -1, 5, 2))
    spans = sorted(carried_intervals([("FS-L", deck)], well, (0, 0), (10, 0)))
    assert spans == [pytest.approx((0, 3)), pytest.approx((5, 9))]


@pytest.mark.parametrize(("sector", "operation", "result"), [
    ((200, 45, 230, 60), "swing", Result.FAIL),      # over the treads, from the upper floor
    ((180, 80, 200, 100), "swing", Result.ADVISORY),  # over the platform, a landing
    ((300, 80, 320, 100), "swing", Result.PASS),
    ((300, 45, 330, 60), "swing", Result.PASS),
    ((300, 45, 330, 60), "double_swing", Result.FAIL)])  # its twin sweeps x 200..230
def test_a_door_leaf_over_the_spiral(ctx, sector, operation, result):
    leaf = [(x * IN, y * IN) for x, y in box(*sector).exterior.coords]
    door = SimpleNamespace(tag="D-1", type_ref="DT", is_door=True, host_wall="W", sill_m=0.0,
                           swing_clearance=leaf, height_m=80 * IN, center_along_m=265 * IN)
    wall = SimpleNamespace(base_ref_z_m=108 * IN, z0_m=108 * IN, axis=((0.0, 0.0), (10.0, 0.0)))
    model = SimpleNamespace(openings=[door], wall=lambda _tag: wall)
    (stair,) = ctx.model.stairs
    library = SimpleNamespace(door_types=(SimpleNamespace(tag="DT", operation=operation),))
    (finding,) = door_over_spiral(SimpleNamespace(
        model=model, plan=SimpleNamespace(library=library)), stair, "x", "R311.7.6")
    assert finding.result is result, finding.message


@pytest.mark.parametrize(("operation", "x", "result"), [
    ("swing", 200, Result.UNKNOWN), ("slide", 200, Result.PASS), ("swing", 400, Result.PASS)])
def test_a_hinged_door_with_no_swing_beside_the_spiral_is_not_passed(ctx, operation, x, result):
    door = SimpleNamespace(tag="D-1", type_ref="DT", is_door=True, host_wall="W", sill_m=0.0,
                           swing_clearance=(), height_m=80 * IN, width_m=32 * IN,
                           center_along_m=60 * IN)
    wall = SimpleNamespace(base_ref_z_m=108 * IN, z0_m=108 * IN,
                           axis=((x * IN, 0.0), (x * IN, 144 * IN)))
    kind = SimpleNamespace(tag="DT", operation=operation)
    found = door_over_spiral(SimpleNamespace(
        model=SimpleNamespace(openings=[door], wall=lambda _tag: wall),
        plan=SimpleNamespace(library=SimpleNamespace(door_types=(kind,)))),
        ctx.model.stairs[0], "x", "R311.7.6")
    assert [f.result for f in found] == [result]


def test_the_open_riser_exemption_names_its_source(ctx):
    (finding,) = _found(ctx, "code.R311_7_5_1_open_risers")
    assert finding.result is Result.NOT_APPLICABLE and "exception 1" in finding.message


def test_the_size_message_states_what_it_assumed(ctx):
    size = next(f for f in _found(ctx, RULE) if "walkline radius" in f.message)
    assert "R311.7.5.2.1's method" in size.message and "read as the column" in size.message


@pytest.mark.parametrize(("stair_gap", "platform_gap", "result"), [
    (4.125, 3.9, Result.PASS), (4.125, None, Result.FAIL), (3.9, None, Result.PASS),
    (3.9, 4.125, Result.FAIL), (4.5, 3.9, Result.FAIL)])
def test_the_platform_guard_takes_its_own_gap(stair_gap, platform_gap, result):
    rail = SpiralRailSpec(
        baluster_gap=inch(stair_gap), platform_sides=("east",),
        platform_baluster_gap=inch(platform_gap) if platform_gap else None)
    spiral = resolve_spiral(_spec(rail=rail), "right", inch(26).meters, 0.0, 3.0)
    finding = _guards(SimpleNamespace(tag="ST-1", spiral=spiral))
    assert finding.result is result, finding.message


def test_a_cover_lies_inside_the_platforms_thickness_once():
    """79 9/16" is 9 risers of 9 1/16" less the 2" plate, cover included (12 risers climb the
    108" storey and its 3/4" sheet)."""
    ctx = check_context(plan=_plan(_spec(cover_material="wood", cover_thickness=inch(0.125))))
    (stair,) = ctx.model.stairs
    low = next(c for c in spiral_headroom.measure_headroom(ctx.model, stair).clearances
               if c.under == "its own platform")
    assert low.height_m / IN == pytest.approx(79.5625, abs=1e-6)


def _pocket(guard):
    closure = FloorOpeningPocketClosure(
        uid="PC00000001", tag="PC-1", opening_ref="FO-1", wall_refs=(), guard_refs=("RL-P",),
        edge_interval=FloorOpeningEdgeInterval(edge="south", start=inch(0), end=inch(84)),
        pocket_outline=tuple(pt(inch(x), inch(y)) for x, y in (
            (168, 24), (252, 24), (252, 38), (168, 38))), source="test")
    return resolve(_plan(second=(guard, closure)))


def test_a_guarded_pocket_cannot_be_entered_or_furnished():
    guard = _guard("RLPOCKET01", "RL-P", (168, 38), (168, 24), (252, 24), (252, 38))
    model, findings = _pocket(guard)
    assert [c.tag for c in model.floor_opening_pocket_closures] == ["PC-1"]
    _, gated = _pocket(guard.model_copy(update={"gate": True}))
    assert any("has a gate" in f.message for f in gated)
    model.canvas_objects.append(SimpleNamespace(
        tag="FURN-1", kind="Furniture", storey="second",
        footprint=[(x * IN, y * IN) for x, y in ((180, 26), (200, 26), (200, 36), (180, 36))]))
    (refused,) = drop_occupied_guard_pockets(model)
    assert "furnished with FURN-1" in refused.message
    assert model.floor_opening_pocket_closures == []


def test_an_extra_line_on_an_unframed_roof_is_refused():
    from typehaus.model.enums import RoofForm

    roof = SimpleNamespace(tag="RF-1", form=RoofForm.GABLE, extra_lines=(inch(36),))
    kept, (finding,) = extra_rafter_lines(roof, [])
    assert not kept and "no rafter field" in finding.message
    assert finding.severity.value == "error"
