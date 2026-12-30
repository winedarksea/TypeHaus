"""Minnesota sanitary cleanout audit and physical Catlin deliverables."""

from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from typehaus.checks.mep.drain_cleanouts import drain_cleanouts, required_cleanout_locations
from typehaus.emit.draw.plumbingplan import build_plumbing_plan
from typehaus.emit.draw.scene import Symbol, Text
from typehaus.jurisdictions import get_profile
from typehaus.model.fixture_class import FixtureClass
from typehaus.quantities import ft
from typehaus.resolve.cleanout_rules import building_drains
from typehaus.resolve.mep_tie_ins import drain_tie_ins
from typehaus.resolve.model import ResolvedDrainCleanout, ResolvedPipeRun
from typehaus.takeoff.plumbing import plumbing_takeoff


#: The fixtures the bare models below may serve, by tag.
_FIXTURES = {"FX-UTILITY": FixtureClass.LAUNDRY_SINK, "FX-K-BASIN": FixtureClass.KITCHEN_SINK}


def _model(path, z, *, tag="PR-SEWER", serves=(), sanitary=True, cleanouts=()):
    run = ResolvedPipeRun(uid="TEST000001", tag=tag, storey="basement", system="drain",
                          path=tuple(path), diameter_m=ft(0, 3).meters,
                          z_start_m=z[0], z_end_m=z[-1], z_m=tuple(z),
                          length_m=sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
                                        + (z[i + 1] - z[i]) ** 2) ** 0.5
                                       for i, (a, b) in enumerate(zip(path, path[1:],
                                                                       strict=False))),
                          serves=serves, sanitary=sanitary)
    types = [SimpleNamespace(tag=kind.value, fixture_class=kind) for kind in _FIXTURES.values()]
    placed = [SimpleNamespace(tag=tag, element_kind="Fixture", type_ref=kind.value)
              for tag, kind in _FIXTURES.items()]
    plan = SimpleNamespace(storeys=(SimpleNamespace(elevation=ft(0)),),
                           all_elements=lambda: placed,
                           library=SimpleNamespace(fixture_types=types, appliance_types=()))
    return SimpleNamespace(pipe_runs=[run], drain_cleanouts=list(cleanouts), plan=plan)


def _cleanout(*, accessible=True, width=24, depth=24):
    return ResolvedDrainCleanout(
        uid="TESTCO0001", tag="CO-TEST", storey="basement",
        pipe_ref="PR-SEWER", position=(0.0, 0.0), fitting_z_m=0.0,
        cap_position=(0.0, 0.0), cap_z_m=ft(1).meters,
        direction="one_way", access="floor", wall_ref=None,
        clear_width_m=ft(0, width).meters,
        clear_depth_m=ft(0, depth).meters, accessible=accessible,
        diameter_m=ft(0, 3).meters)


def test_short_line_vertical_and_above_floor_exceptions():
    short = _model(((0, 0), (ft(4).meters, 0)), (0, -0.01))
    assert required_cleanout_locations(short) == []
    sink = _model(short.pipe_runs[0].path, (0, -0.01), serves=("FX-UTILITY",))
    assert [r.reason for r in required_cleanout_locations(sink)] == ["upper terminal"]
    vertical = _model(((0, 0), (ft(1).meters, 0)), (0, -ft(1).meters))
    assert required_cleanout_locations(vertical) == []
    # Above the lowest floor only a kitchen sink's line needs one: the building drain is found
    # from what drains to it and a kitchen sink is its type's class, whatever either is tagged.
    for serves, reasons in ((("FX-UTILITY",), []), (("FX-K-BASIN",), ["upper terminal"])):
        above = _model(((0, 0), (ft(10).meters, 0)), (ft(1).meters, ft(1).meters - .01),
                       tag="PR-UPPER", serves=serves)
        above.pipe_runs += _model(((9, 9), (9, 10)), (-1, -1.1),
                                  serves=tuple(_FIXTURES)).pipe_runs
        assert [r.reason for r in required_cleanout_locations(above)
                if r.pipe_ref == "PR-UPPER"] == reasons
    assert required_cleanout_locations(_model(((0, 0), (ft(120).meters, 0)),
                                             (0, -0.1), sanitary=False)) == []


def test_100_foot_spacing_and_cumulative_turns():
    long_line = _model(((0, 0), (ft(110).meters, 0)), (0, -0.1))
    requirements = required_cleanout_locations(long_line)
    assert [r.reason for r in requirements] == ["upper terminal", "100 ft spacing"]
    assert requirements[1].point[0] == pytest.approx(ft(100).meters, abs=0.02)
    parent = _model(((ft(60).meters, 0), (ft(120).meters, 0)),
                    (-0.01, -0.02)).pipe_runs[0]
    child = _model(((0, 0), (ft(60).meters, 0)), (0, -0.01), tag="PR-CHILD").pipe_runs[0]
    chained = _model(((0, 0), (ft(1).meters, 0)), (0, -0.001))
    chained.pipe_runs = [parent, child]
    assert any(r.pipe_ref == parent.tag and r.reason == "100 ft spacing"
               and r.point[0] == pytest.approx(ft(100).meters, abs=0.02)
               for r in required_cleanout_locations(chained))
    turned = _model(((0, 0), (ft(6).meters, 0), (ft(6).meters, ft(6).meters),
                     (ft(12).meters, ft(6).meters)), (0, -0.01, -0.02, -0.03))
    assert any(r.reason == "cumulative turns >135 deg"
               for r in required_cleanout_locations(turned))


def test_a_branch_entering_a_plumb_stack_starts_its_turns_over():
    """90 degrees into the stack, two more past its foot: the drop between them resets the sum."""
    ten = ft(10).meters
    stack = _model(((ten, 0), (ten, 0), (ten, ten), (2 * ten, ten)),
                   (3.0, 0.0, -0.05, -0.1)).pipe_runs[0]
    model = _model(((0, 0), (ten / 2, 0), (ten / 2, 1), (ten, 0)), (2.1, 2.07, 2.05, 2.0),
                   tag="PR-K", serves=("FX-K-BASIN",))
    model.pipe_runs.append(stack)
    assert [(r.pipe_ref, r.reason) for r in required_cleanout_locations(model)
            if r.pipe_ref == stack.tag] == [(stack.tag, "upper terminal")]


def _run(tag, path, z, serves=()):
    return _model(path, z, tag=tag, serves=serves).pipe_runs[0]


_ROOM = SimpleNamespace(clear_face=((0, 0), (10, 0), (10, 10), (0, 10)))


def _drains_out(rooms, *runs):
    model = _model(((0, 0), (1, 0)), (0, 0))
    model.pipe_runs, model.rooms = list(runs), rooms
    drains = {r.tag: r for r in runs}
    return building_drains(model, drains, drain_tie_ins(list(runs)))


@pytest.mark.parametrize("end", [12, 9.5], ids=["main-drawn-outside", "main-stops-inside"])
def test_an_ejector_line_below_the_main_is_not_the_building_drain(end):
    main = _run("PR-MAIN", ((1, 5), (end, 5)), (1.0, 0.9))
    branches = (_run("PR-K", ((3, 1), (3, 5)), (1.2, 1.1), ("FX-K-BASIN",)),
                _run("PR-U", ((5, 1), (5, 5)), (1.2, 1.1), ("FX-UTILITY",)))
    ejector = _run("PR-EJECTOR", ((1, 8), (4, 8)), (-0.3, -0.4), ("FX-B-WC",))
    assert _drains_out([_ROOM], main, *branches, ejector) == {"PR-MAIN"}


def test_every_main_that_leaves_is_a_building_drain():
    mains = [_run(f"PR-{side}", ((1, y), (12, y)), (z, z - .1))
             for side, y, z in (("NORTH", 8, 0.0), ("SOUTH", 2, -0.5))]
    branches = [_run("PR-A", ((3, 6), (3, 8)), (1, 0.9), ("FX-A",)),
                _run("PR-B", ((3, 4), (3, 2)), (1, 0.9), ("FX-B",))]
    assert _drains_out([_ROOM], *mains, *branches) == {"PR-NORTH", "PR-SOUTH"}


def test_a_branch_arriving_below_the_main_does_not_replace_it():
    main = _run("PR-MAIN", ((1, 5), (9, 5)), (1.0, 0.9), ("FX-UTILITY",))
    low = _run("PR-LOW", ((3, 1), (3, 5)), (0.2, 0.1), ("FX-K-BASIN", "FX-B-WC"))
    assert _drains_out([], main, low) == {"PR-MAIN"}


def test_what_cannot_be_read_is_unknown():
    """No building drain, and a possible sink of no known class, are both said."""
    flat = _model(((0, 0), (ft(10).meters, 0)), (0, -0.01))
    flat.pipe_runs = [replace(flat.pipe_runs[0], z_m=None)]
    (finding,) = drain_cleanouts(SimpleNamespace(model=flat))
    assert finding.result.value == "unknown" and "building drain" in finding.message
    path = ((0, 0), (ft(10).meters, 0))
    house = _model(path, (1.0, 0.99), tag="PR-UPPER", serves=("FX-NEW",))
    house.pipe_runs.append(_run("PR-SEWER", ((9, 9), (9, 10)), (-1, -1.1), tuple(_FIXTURES)))
    placed = house.plan.all_elements()
    house.plan.library.fixture_types.append(
        SimpleNamespace(tag="acme", fixture_class=None, plan_symbol="acme-sink"))
    placed.append(SimpleNamespace(tag="FX-NEW", element_kind="Fixture", type_ref="acme"))
    assert ["PR-UPPER" in f.message and "FX-NEW" in f.message
            for f in drain_cleanouts(SimpleNamespace(model=house))
            if f.result.value == "unknown"] == [True]


def test_missing_inaccessible_and_insufficient_clearance_fail():
    model = _model(((0, 0), (ft(10).meters, 0)), (0, -0.01))
    assert any(f.result.value == "fail" and "missing" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))
    model.drain_cleanouts = [_cleanout(accessible=False)]
    assert any(f.result.value == "fail" and "inaccessible" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))
    model.drain_cleanouts = [replace(_cleanout(), clear_width_m=ft(1).meters)]
    assert any(f.result.value == "fail" and "clear" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))
    model.drain_cleanouts = [replace(_cleanout(), pipe_ref="PR-WRONG")]
    assert any(f.result.value == "fail" and "not connected" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))
    model.drain_cleanouts = [replace(_cleanout(), fitting_z_m=ft(-8).meters)]
    assert any(f.result.value == "fail" and "missing upper terminal" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))


def test_two_way_grade_cleanout_substitutes_for_building_drain_terminal():
    model = _model(((0, 0), (ft(10).meters, 0)), (0, -0.01))
    model.plan.project = SimpleNamespace(site=SimpleNamespace(grade=ft(0)))
    two_way = replace(_cleanout(), position=(ft(10).meters, 0),
                      cap_position=(ft(10).meters, 0), fitting_z_m=-0.01,
                      cap_z_m=0, direction="two_way", access="grade")
    model.drain_cleanouts = [two_way]
    assert not any("missing upper terminal" in f.message
                   for f in drain_cleanouts(SimpleNamespace(model=model)))
    model.drain_cleanouts = [replace(two_way, direction="one_way")]
    assert any("missing upper terminal" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))


def test_two_way_inside_the_wall_substitutes_for_the_upper_terminal():
    """707.4 exception 4: inside the building wall near the drain/sewer connection."""
    model = _model(((0, 0), (ft(10).meters, 0)), (0, -0.01))
    inside = replace(_cleanout(), position=(ft(7).meters, 0), cap_position=(ft(7).meters, 0),
                     fitting_z_m=-0.01, direction="two_way", access="floor")
    for cleanout, substitutes in ((inside, True),
                                  (replace(inside, direction="one_way"), False),
                                  (replace(inside, position=(ft(5).meters, 0)), False)):
        model.drain_cleanouts = [cleanout]
        missing = any("missing upper terminal" in f.message
                      for f in drain_cleanouts(SimpleNamespace(model=model)))
        assert missing is not substitutes


@pytest.mark.catlin
def test_catlin_sewer_cleanout_is_inside_by_the_north_exit(catlin_model_ro):
    sewer = next(c for c in catlin_model_ro.drain_cleanouts if c.tag == "CO-B-SEWER")
    main = next(r for r in catlin_model_ro.pipe_runs if r.tag == "PR-B-MAIN-DRAIN")
    assert (sewer.access, sewer.direction) == ("floor", "two_way")
    assert main.path[-1][1] > ft(36).meters  # leaves north, toward the street
    assert sewer.position[1] < ft(36).meters  # inside FT-B-N4


@pytest.mark.catlin
def test_catlin_cleanouts_have_plan_schedule_and_three_solids(catlin_model_ro):
    model = catlin_model_ro
    # No turn cleanouts on the slab branches since 2026-11-10 (BATH-TURN, SAUNA-TURN, STACK-BASE);
    # the 2026-11-25 replan's one 3" bath/sauna branch has CO-B-SAUNA-HEAD alone (CO-B-BATH left).
    assert len(model.drain_cleanouts) == 15  # two on the leader risers (2026-12-26)
    washer_cleanout = next(item for item in model.drain_cleanouts if item.tag == "CO-M-WASH")
    assert washer_cleanout.pipe_ref == "PR-B-WASH-DRAIN"
    wc2_cleanouts = {item.tag: item for item in model.drain_cleanouts
                     if item.pipe_ref == "PR-B-WC2-DRAIN"}
    assert set(wc2_cleanouts) == {"CO-B-WC2-HEAD"}
    assert all(item.access == "ceiling" for item in wc2_cleanouts.values())
    assert not any(r.pipe_ref.startswith("PR-A-")
                   for r in required_cleanout_locations(model))
    assert all(f.result.value == "pass"
               for f in drain_cleanouts(SimpleNamespace(model=model)))
    schedule = {row["tag"] for row in plumbing_takeoff(model)["takeoff"]["cleanouts"]}
    for cleanout in model.drain_cleanouts:
        assert cleanout.tag in schedule
        # By uid: tag CO-B-BATH is a prefix of CO-B-BATH-TURN.
        components = [s for s in model.solids
                      if s.uid == cleanout.uid or s.uid.startswith(cleanout.uid + "-")]
        assert {s.category for s in components} == {
            "cleanout_fitting", "cleanout_extension", "cleanout_cap"}
        assert len(components) == (5 if cleanout.direction == "two_way" else 3)
        # A storm wye on a leader riser is a meshed fitting; the rest are swept tube.
        assert all((s.body_mesh if cleanout.system == "storm" else s.sweep) is not None
                   for s in components)
        if cleanout.access == "floor":
            cap_solid = next(s for s in components if s.category == "cleanout_cap")
            extension = next(s for s in components if s.category == "cleanout_extension")
            assert cap_solid.z1_m == pytest.approx(cleanout.cap_z_m)
            assert extension.z1_m <= cleanout.cap_z_m + 1e-8
        scene = build_plumbing_plan(model, cleanout.storey)
        assert any(isinstance(n, Symbol) and n.name == "cleanout"
                   and n.insert == pytest.approx(tuple(v / 0.0254
                                                        for v in cleanout.cap_position))
                   for n in scene.nodes)
        assert any(isinstance(n, Text) and cleanout.tag in n.content for n in scene.nodes)


def test_minnesota_permit_checklist_includes_cleanouts():
    profile = get_profile("mn-2020")
    assert any("mep.drain_cleanouts" in item.check_ids for item in profile.permit_items)


def test_floor_cap_covered_by_fixture_fails(catlin_model_ro):
    model = copy.copy(catlin_model_ro)
    original = next(c for c in model.drain_cleanouts if c.tag == "CO-B-SEWER")
    wc = next(item for item in model.canvas_objects if item.tag == "FX-B-BATH-WC")
    model.drain_cleanouts = [replace(c, cap_position=wc.position) if c.tag == original.tag else c
                             for c in model.drain_cleanouts]
    assert any(f.result.value == "fail" and "hidden by FX-B-BATH-WC" in f.message
               for f in drain_cleanouts(SimpleNamespace(model=model)))


def test_catlin_ifc_cleanout_components_are_sanitary_and_represented(catlin_ifc_path: Path,
                                                                      catlin_model_ro):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    f = ifcopenshell.open(str(catlin_ifc_path))
    def members_of(name):
        system = next(s for s in f.by_type("IfcDistributionSystem") if s.Name == name)
        return {member.Name for rel in f.by_type("IfcRelAssignsToGroup")
                if rel.RelatingGroup == system for member in rel.RelatedObjects}

    members = {"drain": members_of("Sanitary"), "storm": members_of("Stormwater")}
    fittings = {e.Name: e for e in f.by_type("IfcPipeFitting")}
    for cleanout in catlin_model_ro.drain_cleanouts:
        for tag in (cleanout.tag, cleanout.tag + "-EXT", cleanout.tag + "-CAP"):
            assert tag in members[cleanout.system]
            assert fittings[tag].Representation is not None

pytestmark = pytest.mark.slow
