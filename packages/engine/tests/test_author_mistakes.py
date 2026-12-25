"""An author's mistake is named: the element, the bad name, the storey and the nearest name.

Each case breaks one reference in a small house and reads the resolver's ERROR.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _helpers import BUNGALOW
from test_envelope_resolution import _envelope_plan

from typehaus.model import ConstructionRule, WallPaneling, face, ft, inch, m, pt
from typehaus.model.paneling import PanelingSubstrate
from typehaus.resolve import resolve


@pytest.fixture(scope="module")
def bungalow():
    from typehaus.source import load_plan

    return load_plan(BUNGALOW).plan


def _errors(findings, check_id):
    return [f for f in findings if f.check_id == check_id and f.severity.value == "error"]


def _named(findings, check_id, tag, bad, nearest, storey=None):
    """The one finding of ``check_id``, saying all four things."""
    (finding,) = _errors(findings, check_id)
    assert finding.element_tags == (tag,)
    assert repr(bad) in finding.message and tag in finding.message
    assert storey is None or f"on storey {storey}" in finding.message
    assert repr(nearest) in finding.fix_hint


def _swap(plan, storey, tag, **update):
    return plan.with_elements(storey, [
        e.model_copy(update=update) if e.tag == tag else e for e in plan.storey_elements(storey)])


def _with_library(plan, **update):
    return plan.model_copy(update={"library": plan.library.model_copy(update=update)})


def test_a_construction_rule_with_an_unknown_predicate_is_named():
    rule = ConstructionRule(tag="CR-X", applies_to="wall:framed-on-concrete", kind="blocking")
    _, findings = resolve(_with_library(_envelope_plan(), construction_rules=(rule,)))
    _named(findings, "integrity.construction_rule", "CR-X", rule.applies_to,
           "wall:framed_on_concrete")


def test_substrates_on_a_wall_with_no_finish_layer_are_an_error_not_a_crash():
    plan = _envelope_plan()
    band = WallPaneling(uid="PANEL00009", tag="WP-X", room="RM-M", material_ref="wood",
                        replaces_wall_finish=True,
                        substrates=(PanelingSubstrate(material_ref="wood", thickness=inch(0.5)),))
    model, findings = resolve(plan.with_elements(
        "main", (*plan.storey_elements("main"), band)))
    assert _errors(findings, "integrity.paneling_ref")
    assert {p.tag for p in model.panelings} == {"WP-X"}  # the band stands, its substrate does not


def test_a_wall_naming_a_missing_node_assembly_or_face_is_named(bungalow, tmp_path):
    from typehaus.checks.run import run_from_model
    from typehaus.emit.ifc import emit_ifc

    plan = _swap(bungalow, "main", "W-N3", assembly="HOUSE_WALL_2X6_ZIP_VINLY")  # two receptacles
    plan = _swap(plan, "main", "W-X1", start_node="N-SXX")
    plan = _swap(plan, "main", "W-E5", alignment=face("studd-ext"))
    model, findings = resolve(plan)
    _named(findings, "integrity.wall_assembly", "W-N3", "HOUSE_WALL_2X6_ZIP_VINLY",
           "HOUSE_WALL_2X6_ZIP_VINYL", "main")
    _named(findings, "integrity.unknown_node", "W-X1", "N-SXX", "N-SX", "main")
    _named(findings, "integrity.wall_alignment", "W-E5", "studd-ext", "stud-ext", "main")
    # The devices the lost wall hosts stand nowhere, and no reader falls over them.
    assert model.wall("W-N3") is None
    assert len(_errors(run_from_model(model, findings).findings, "integrity.wall_assembly")) == 1
    emit_ifc(model, tmp_path / "model.ifc")


def test_a_face_binds_the_layer_it_names_not_one_sharing_a_first_word():
    from types import SimpleNamespace as Layer

    from typehaus.resolve.wall_alignment import face_offset_from_interior

    added = [(Layer(name=name), depth, False)
             for name, depth in (("gwb-a", 0.0127), ("gwb-b", 0.0159), ("concrete-core", 0.2))]

    def offset(role):
        return face_offset_from_interior(added, face(role), 0.2286)

    assert offset("gwb-b-ext") == pytest.approx(0.0286)
    assert offset("concrete-int") == pytest.approx(0.0286)  # the alias: same first word
    assert offset("gwbb-ext") == pytest.approx(0.1143)  # no such face: centred


def test_an_opening_naming_a_missing_type_or_a_far_node_is_named(bungalow):
    from typehaus.model import from_node

    plan = _swap(bungalow, "main", "D-3", type_ref="DT-INT-SWING32-SCC")
    plan = _swap(plan, "main", "WIN-3", position=from_node("N-SXX", inch(70)))
    model, findings = resolve(plan)
    _named(findings, "integrity.unknown_opening_type", "D-3", "DT-INT-SWING32-SCC",
           "DT-INT-SWING32-SC", "main")
    _named(findings, "integrity.opening_node", "WIN-3", "N-SXX", "N-SX", "main")
    assert {"D-3", "WIN-3"} <= {o.tag for o in model.openings}  # both still drawn


def test_a_placeable_naming_a_missing_type_or_room_is_named(bungalow):
    storey = next(s.tag for s in bungalow.storeys
                  if any(e.tag == "ED-RC4" for e in bungalow.storey_elements(s.tag)))
    plan = _swap(bungalow, storey, "ED-RC4", type_ref="ED-T-RECEPTACL")
    plan = _swap(plan, storey, "ED-RC5", room="RM-Bedroomm-1")
    plan = _swap(plan, storey, "ED-RC6", type_ref=None)  # allowed: only a named type must exist
    model, findings = resolve(plan)
    _named(findings, "integrity.unknown_placeable_type", "ED-RC4", "ED-T-RECEPTACL",
           "ED-T-RECEPTACLE", storey)
    _named(findings, "integrity.unknown_room", "ED-RC5", "RM-Bedroomm-1", "RM-Bedroom-1", storey)
    assert next(o for o in model.canvas_objects if o.tag == "ED-RC5").room == "RM-Bedroom-1"


def test_a_device_on_a_wall_of_another_storey_is_told_where_to_be_declared(bungalow):
    beside = bungalow.storeys[0].model_copy(update={"tag": "beside", "uid": "STBESIDE00"})
    moved = {"ED-RC4", "ED-RC5"}
    devices = [e for e in bungalow.storey_elements("main") if e.tag in moved]
    plan = bungalow.model_copy(update={"storeys": (*bungalow.storeys, beside)})
    plan = plan.with_elements("main", [e for e in plan.storey_elements("main")
                                       if e.tag not in moved])
    plan = plan.with_elements("beside", [devices[0].model_copy(update={"room": None}),
                                         *devices[1:]])
    _, findings = resolve(plan)
    told = [f for f in findings if f.check_id == "integrity.placeable_room_mismatch"]
    assert {f.element_tags for f in told} == {("ED-RC4",), ("ED-RC5",)}
    assert all("declared on storey beside, but wall W-" in f.message
               and "are on storey main" in f.message for f in told)


def test_two_rooms_seeded_in_one_space_do_not_both_claim_it():
    plan = _envelope_plan()
    first = next(e for e in plan.storey_elements("main") if e.tag == "RM-M")
    second = first.model_copy(update={"uid": "RM00000009", "tag": "RM-K",
                                      "seed": pt(ft(15), ft(10))})
    model, findings = resolve(plan.with_elements(
        "main", (*plan.storey_elements("main"), second)))
    (finding,) = _errors(findings, "integrity.room_seed_shared")
    assert finding.element_tags == ("RM-M", "RM-K")
    assert [r.tag for r in model.rooms if r.storey == "main"] == ["RM-M"]


def test_an_l_shaped_floor_opening_is_reported_and_the_floor_stands():
    from _floor_opening_fixtures import _deck_plan

    plan = _deck_plan()
    hole = next(e for e in plan.all_elements() if e.element_kind == "FloorOpening")
    storey = next(s.tag for s in plan.storeys if hole in plan.storey_elements(s.tag))
    whole, _ = resolve(plan)
    (x0, y0), _, (x1, y1), _ = (p.xy_m for p in hole.outline)
    ring = [(x0, y0), (x1, y0), (x1, y1), ((x0 + x1) / 2, y1), ((x0 + x1) / 2, (y0 + y1) / 2),
            (x0, (y0 + y1) / 2)]
    model, findings = resolve(_swap(plan, storey, hole.tag,
                                    outline=tuple(pt(m(x), m(y)) for x, y in ring)))
    assert _errors(findings, "integrity.floor_opening_shape")
    assert [f.tag for f in model.floors] == [f.tag for f in whole.floors]
    assert any(member.category == "joist" for member in model.floors[0].members)


def test_a_gutter_on_a_misspelt_or_raking_edge_is_not_dropped_in_silence(bungalow):
    from pydantic import ValidationError

    from typehaus.checks.integrity.gutter_edges import gutter_edges
    from typehaus.model import EaveGutter, EaveTrim, Roof

    def gutter(*edges):
        return EaveGutter(material="aluminum", depth=inch(5), thickness=inch(6),
                          top_drop=inch(1), edges=edges)

    with pytest.raises(ValidationError, match="'north', 'south', 'east' or 'west'"):
        gutter("sout")
    roof = next(e for e in bungalow.all_elements() if isinstance(e, Roof))
    storey = next(s.tag for s in bungalow.storeys if roof in bungalow.storey_elements(s.tag))
    level, rake = ("south", "east") if roof.ridge_direction == "x" else ("east", "south")
    for edges, bad in (((level,), 0), ((level, rake), 1)):
        trim = EaveTrim(gutter=gutter(*edges))
        plan = _swap(bungalow, storey, roof.tag, eave_trim=trim)
        findings = gutter_edges(SimpleNamespace(plan=plan))
        assert len(_errors(findings, "integrity.gutter_edges")) == bad


def test_a_missing_floor_opening_or_roof_is_named():
    """Each was skipped without a word: no hole, a flat ceiling, a flat wall top."""
    from _box_plan import box_floor, box_plan, box_roof

    from typehaus.model import FloorOpening, FollowRoof, Room, ToRoof

    def plan(hole, roof):
        ring = tuple(pt(ft(x), ft(y)) for x, y in ((8, 4), (12, 4), (12, 7), (8, 7)))
        return box_plan(
            box_floor(openings=(hole,)), box_roof(),
            FloorOpening(uid="FO00000001", tag="FO-STAIR", purpose="chase", outline=ring),
            Room(uid="RM00000001", tag="RM-1", name="Loft", seed=pt(ft(2), ft(2)),
                 occupancy="bedroom", ceiling=FollowRoof(roof_ref=roof)),
            each={"W-2": {"top": ToRoof(roof_ref=roof)}})

    _, findings = resolve(plan("FO-STAR", "RF-1"))
    _named(findings, "integrity.unknown_floor_opening", "FS-1", "FO-STAR", "FO-STAIR", "main")
    roofless = _errors(findings, "integrity.unknown_roof")
    assert sorted(f.element_tags for f in roofless) == [("RM-1",), ("W-2",)]
    assert all("'RF-1'" in f.message and "'RF'" in f.fix_hint for f in roofless)
    _, findings = resolve(plan("FO-STAIR", "RF"))
    assert not [f for f in findings if f.check_id.startswith("integrity.unknown_")]
