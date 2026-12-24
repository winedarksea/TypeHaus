"""HVAC plan builder — M-101 (→ Permit-ready plan set Phase 3)."""

from __future__ import annotations

import math
from pathlib import Path

from shapely.geometry import LineString, Point, box

from typehaus.emit.draw.dxf_writer import SYMBOL_NAMES_WITH_DEDICATED_GLYPH as DXF_GLYPHS
from typehaus.emit.draw.hvacplan import build_hvac_plan, duct_storeys, has_hvac_content
from typehaus.emit.draw.pdf_writer import SYMBOL_NAMES_WITH_DEDICATED_GLYPH as PDF_GLYPHS
from typehaus.emit.draw.scene import Polyline, Symbol, Text
from typehaus.model.enums import DuctSystem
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
    names = {f"register-{system.value}" for system in DuctSystem}
    assert names <= PDF_GLYPHS and names <= DXF_GLYPHS  # else a register draws as a window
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


def _loose_ends(model) -> list[tuple]:
    """Every end of a drawn duct that stops on a plan with nothing there to say why."""
    from typehaus.emit.draw.trade_sheet.duct_flow import duct_flows
    from typehaus.emit.draw.trade_sheet.duct_runs import arrives, shown_ducts

    levels = [primary.tag for primary, _here in model.plan.levels()]
    on = {e.tag: i for i, (_primary, here) in enumerate(model.plan.levels())
          for storey in here for e in model.plan.storey_elements(storey.tag)}
    shown = [{p.duct.tag: p for p in shown_ducts(model, tag)} for tag in levels]
    ducts = {d.tag: d for d in model.ducts}
    loose = []

    def there(tag: str, level: int, other: str | None) -> bool:
        return 0 <= level < len(levels) and (tag in shown[level] or on.get(other) == level)

    for level, parts in enumerate(shown):
        for tag, part in parts.items():
            ends = duct_flows(model)[tag].ends
            for i, at in ((i, p) for i, run in enumerate(part.runs) for p in (run[0], run[-1])):
                marks = [r for r in part.risers if math.dist(r.at, at) < 0.03]
                onward = [level + step for r in marks for step, goes in ((1, r.up), (-1, r.down))
                          if goes]
                mine = [m for m, p in zip(ends, (ducts[tag].path[0], ducts[tag].path[-1]),
                                          strict=True) if math.dist(p, at) < 0.03]
                lands = any(m.kind == "cap" or on.get(m.other) == level or (
                    m.other in parts and (parts[m.other].passes(at) or any(
                        math.dist(r.at, at) < 0.6 for r in parts[m.other].risers)
                        or any(LineString(run).distance(Point(at)) <= ducts[m.other].width_m
                               for run in parts[m.other].runs))) for m in mine)
                goes = onward and all(there(tag, k, m.other) for k in onward for m in ends
                                      if m in mine or not mine)
                turns = any(j != i and math.dist(p, at) < 0.03
                            for j, run in enumerate(part.runs) for p in (run[0], run[-1]))
                if not (goes or lands or turns):
                    loose.append((levels[level], tag, at))
    for tag, flow in duct_flows(model).items():     # and what a duct serves shows it or names it
        for m in flow.ends:
            if m.other in on and m.kind != "cap" and tag not in shown[on[m.other]] and not arrives(
                    model, ducts[tag], m.other, levels[on[m.other]]):
                loose.append((levels[on[m.other]], tag, m.other))
    return loose


def test_no_duct_stops_on_a_plan_unexplained(catlin_model_ro):
    """Each end of a drawn duct is at a register, a machine or a duct of that plan, or is marked
    up or down to a plan that has the rest: a jog over the floor line splits nothing."""
    assert _loose_ends(catlin_model_ro) == []


def test_no_starter_duct_stops_on_a_plan_unexplained(starter_dir):
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    assert _loose_ends(resolve(load_plan(starter_dir).plan)[0]) == []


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


def test_only_crowded_equipment_is_drawn_again_larger():
    from typehaus.emit.draw.trade_sheet.closeup import clusters

    pair = [box(0, 0, 20, 20), box(30, 0, 50, 20)]
    ducts = [LineString([(x, -10), (x, 30)]) for x in range(0, 50, 5)]
    assert clusters(pair, [*pair, *ducts]) == [(-24, -24, 74, 44)]
    assert clusters(pair, [*pair, *ducts[:2]]) == []
    assert clusters(pair[:1], [*pair, *ducts]) == []


def test_hoods_are_placed_from_the_wall_corner(catlin_model_ro):
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.trade_sheet.hvac import equipment_on
    from typehaus.emit.draw.trade_sheet.outdoors import wall_openings_table

    level = model_at_level(catlin_model_ro, "second")
    table = wall_openings_table(level, "second", equipment_on(level, "second"))
    # The discharge hood and no indoor head: 24.6" east, off a cladding face 7" west of the axis.
    (row,) = table.rows
    assert row[2:] == ("2'-7\u00a07/8\" from its west end, north wall", "7'-0\"")


def test_a_reducer_closes_the_gap_between_the_ducts_it_joins(catlin_model_ro):
    """The south supply starts 18" past its trunk's end: the reducer is what is between."""
    from typehaus.emit.draw.trade_sheet.duct_reducers import reducers
    from typehaus.emit.draw.trade_sheet.duct_runs import shown_ducts

    shown = shown_ducts(catlin_model_ro, "second")
    found, = (one for one in reducers(catlin_model_ro, shown) if one.duct == "DU-S-HP-SUP")
    assert math.dist(*found.ends) > 18.0
    ends = {(p[0] / M_PER_IN, p[1] / M_PER_IN) for part in shown for run in part.runs
            if part.duct.tag in ("DU-S-HP-SUP", "DU-S-HP-SOUTH") for p in (run[0], run[-1])}
    assert all(any(math.dist(end, at) < 0.1 for at in ends) for end in found.ends)
    assert reducers(catlin_model_ro, shown_ducts(catlin_model_ro, "basement")) == []


def test_stale_air_is_named_by_where_it_goes_not_by_its_type(catlin_model_ro):
    from typehaus.emit.draw.schedules.mechanical import duct_rows
    from typehaus.emit.draw.trade_sheet.duct_flow import air_of
    from typehaus.emit.draw.trade_sheet.marks import duct_marks

    ducts = {d.tag: d for d in catlin_model_ro.ducts}
    air = {tag: air_of(catlin_model_ro, duct) for tag, duct in ducts.items()}
    assert ducts["DU-B-ERV-RET-TRUNK"].system == "return"
    assert air["DU-B-ERV-RET-TRUNK"] == air["DU-M-ERV-R-BATH1"] == "stale_air"
    assert air["DU-S-HP-RET"] == "return"       # to the heat pump
    assert air["DU-ERV-EA"] == "exhaust"        # from the ERV to its hood
    printed = {row[0]: row[1] for row in duct_rows(catlin_model_ro)}
    assert printed[duct_marks(catlin_model_ro)["DU-M-ERV-EXH-FEED"]] == "Stale air to ERV"
