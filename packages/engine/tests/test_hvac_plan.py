"""HVAC plan builder — M-101 (→ Permit-ready plan set Phase 3)."""

from __future__ import annotations

from pathlib import Path

from typehaus.emit.draw.hvacplan import build_hvac_plan, duct_storeys, has_hvac_content
from typehaus.emit.draw.scene import Polyline, Symbol, Text
from typehaus.quantities import M_PER_IN


def test_every_storey_has_hvac_content(catlin_model):
    # ERV distribution reaches all four storeys now (houses/catlin/plan/mep.py).
    for storey in ("basement", "main", "second", "attic"):
        assert has_hvac_content(catlin_model, storey), storey


def test_hvac_plan_symbol_census(catlin_model):
    scene = build_hvac_plan(catlin_model, "second")
    layers = scene.by_layer()
    assert "M-HVAC-SDFF" in layers and "M-HVAC-RDFF" in layers
    # The ensuite shower's dedicated stale pull draws on its own exhaust layer.
    assert "M-HVAC-EXHS" in layers
    registers = [n for n in scene.nodes if isinstance(n, Symbol)
                 and n.name.startswith("register-")]
    # Count read off the plan source, not pinned: every second-storey Register.
    expected = sum(1 for e in catlin_model.plan.storey_elements("second")
                   if e.element_kind == "Register")
    assert len(registers) == expected
    assert any(n.name == "register-exhaust" for n in registers)
    duct_polys = [n for n in scene.nodes if isinstance(n, Polyline)
                 and n.layer in ("M-HVAC-SDFF", "M-HVAC-RDFF", "M-HVAC-EXHS")]
    assert duct_polys


def test_hvac_plan_marks_bearing_wall_crossings_and_not_truss_webs(catlin_model):
    # The main ceiling's ducts lie in the second floor's trusses: they print on main (M1-108).
    scene = build_hvac_plan(catlin_model, "main")
    drawn_on = duct_storeys(catlin_model)
    crossed_ducts = [duct for duct in catlin_model.ducts
                     if drawn_on.get(duct.uid, duct.storey) == "main" and duct.crossings]
    assert {duct.tag for duct in crossed_ducts} == {"DU-M-ERV-R-LIVING", "DU-M-ERV-R-KITCH"}
    assert sum("fire blocking" in note for note in scene.notes) == 1
    assert "every marked crossing" in scene.notes[0]
    for duct in crossed_ducts:
        assert len(duct.crossings) == 1  # the centre bearing line, once
        for x, y in duct.crossings:
            center = (x / M_PER_IN, y / M_PER_IN)
            marks = [node for node in scene.nodes if isinstance(node, Polyline)
                     and len(node.points) == 2
                     and all(abs((node.points[0][axis] + node.points[1][axis]) / 2
                                 - center[axis]) < 1e-6 for axis in (0, 1))]
            assert len(marks) >= 2


def test_hvac_plan_dxf_round_trips(catlin_model, tmp_path: Path):
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    scene = build_hvac_plan(catlin_model, "second")
    path = write_dxf(scene, tmp_path / "hvac.dxf")
    doc = ezdxf.readfile(path)
    assert doc.units == 1
    names = {layer.dxf.name for layer in doc.layers}
    assert {"M-HVAC-SDFF", "M-HVAC-RDFF"} <= names


def test_erv_legs_print_where_they_meet_the_erv(catlin_model):
    """OA/EA are filed on main and lie in the basement ceiling (M1-108); the wrapped OD and
    the ERV's own port tags print with them (M1-002, M1-009)."""
    texts = {n.content for n in build_hvac_plan(catlin_model, "basement").nodes
             if isinstance(n, Text)}
    assert '8" RD OUTDOOR AIR, 1" WRAP = 10" OD' in texts
    assert {'SUPPLY 6" RD', 'RETURN 6" RD', 'OUTDOOR 6" RD', 'EXHAUST 6" RD'} <= texts


def test_air_direction_and_the_floor_a_duct_comes_from(catlin_model_ro):
    """Read off what the ends land on, so an exhaust duct runs from the ERV to its hood."""
    from typehaus.emit.draw.trade_sheet.duct_flow import duct_flows, from_to
    from typehaus.emit.draw.trade_sheet.duct_runs import arrives, shown_ducts

    model = catlin_model_ro
    assert all(flow.forward is not None for flow in duct_flows(model).values())
    by_kind = {duct.tag: duct.system for duct in model.ducts}
    out = [ends for tag, ends in from_to(model).items()
           if by_kind[tag] == "exhaust" and ends[0].endswith(" exhaust")]
    assert out and all(there.startswith("M") for _erv, there in out)

    storeys = {s.tag: {e.tag for e in model.plan.storey_elements(s.tag)}
               for s in model.plan.storeys}
    risen = [(duct, flow.downstream.other) for duct in model.ducts
             for flow in (duct_flows(model)[duct.tag],)
             if duct.system == "supply" and flow.downstream.other in storeys["attic"]
             and flow.downstream.kind == "terminal"]
    assert risen
    for duct, register in risen:       # run under the attic floor, so drawn on the second's
        assert arrives(model, duct, register, "attic") == "below"
        part = next(p for p in shown_ducts(model, "second") if p.duct.uid == duct.uid)
        assert any(riser.up for riser in part.risers)


def test_one_thing_past_the_match_line_is_an_inset(catlin_model_ro):
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.trade_sheet.electric import ELECTRICAL
    from typehaus.emit.draw.trade_sheet.hvac import HVAC
    from typehaus.emit.draw.trade_sheet.sides import lone_side, trade_views

    level, paper = model_at_level(catlin_model_ro, "main"), (36.0, 24.0)
    assert [v.id for v in trade_views(level, "main", paper, HVAC)] == ["hvac.main"]
    assert lone_side(level, "main", paper, HVAC).name == "GARAGE"
    assert len(trade_views(level, "main", paper, ELECTRICAL)) == 2
    assert lone_side(level, "main", paper, ELECTRICAL) is None
