"""The E-2xx lighting plans and the E-602 schedule that makes them readable.

Two things are worth holding still here. The sheet index has to carry both — a plan whose
marks resolve nowhere is a puzzle — and the plans must emit only node types the writers
implement, because the whole point of drawing glyphs rather than naming ``Symbol`` markers
was to add no new writer vocabulary.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from typehaus.emit.draw.lightingplan import build_lighting_plan, has_lighting_content
from typehaus.emit.draw.scene import Polyline, Symbol, Text
from typehaus.model.placeable_symbols import symbol_names


def test_the_sheet_index_carries_a_lighting_plan_per_level_plus_the_schedule(
        catlin_model_ro, catlin_sheet_index):
    # Per LEVEL, not per storey: the garage's luminaires are drawn on the main floor's
    # lighting plan, the floor it opens onto (→ emit/draw/datum).
    from typehaus.emit.draw.datum import model_at_level

    numbers = [sheet.number for sheet in catlin_sheet_index()]
    # E-202.1 is E-202's far side of a match line.
    lighting = [number for number in numbers if number.startswith("E-2") and "." not in number]
    expected = [primary.tag for primary, _here in catlin_model_ro.plan.levels()
                if has_lighting_content(model_at_level(catlin_model_ro, primary.tag),
                                        primary.tag)]
    assert lighting == [f"E-{200 + index}" for index in range(1, len(expected) + 1)]
    assert "E-602" in numbers
    # The power sheets are untouched: two series, two readers.
    assert [n for n in numbers if n.startswith("E-1")]
    assert numbers.index("E-601") < numbers.index("E-602")
    # ...and neither reaches the permit set: DSI's checklist names no E drawings, and
    # E-602 exists to serve the E-2xx sheets.
    permit = {sheet.number for sheet in catlin_sheet_index(sets="permit")}
    assert not [n for n in permit if n.startswith("E-2")]
    assert "E-602" not in permit and "E-601" in permit


def test_every_storey_with_luminaires_gets_a_sheet(catlin_model):
    """Including the garage, which is the storey that used to run generic fixtures."""
    lit = {storey.tag for storey in catlin_model.plan.storeys
           if has_lighting_content(catlin_model, storey.tag)}
    assert {"basement", "main", "garage", "second", "attic"} == lit


def test_the_plan_emits_only_known_node_types_and_no_symbol_markers(catlin_model):
    """D2: glyphs are drawn geometry, so the ``Symbol`` vocabulary stays frozen."""
    scene = build_lighting_plan(catlin_model, "main")
    assert scene.nodes
    for node in scene.nodes:
        assert isinstance(node, (Polyline, Text)), type(node).__name__
    assert not [node for node in scene.nodes if isinstance(node, Symbol)]
    # And it did not quietly grow the symbol vocabulary to get its glyphs.
    assert "recessed-can" in symbol_names()


def test_fixtures_are_labelled_with_their_mark_not_their_tag(catlin_model):
    scene = build_lighting_plan(catlin_model, "second")
    contents = {node.content for node in scene.nodes if isinstance(node, Text)}
    marks = {product.type_mark for product in catlin_model.plan.library.electrical_device_types
             if getattr(product, "type_mark", None)}
    assert {"A", "L"} <= contents <= (contents | marks)
    assert not [text for text in contents if text.startswith("ED-S-BED1-")]


def test_light_runs_are_drawn_with_their_length(catlin_model):
    scene = build_lighting_plan(catlin_model, "second")
    run = next(r for r in catlin_model.light_runs if r.tag == "LR-S-HALL-GAP")
    cove = [node for node in scene.nodes
            if isinstance(node, Polyline) and node.tag == run.tag]
    assert len(cove) == 1 and len(cove[0].points) == len(run.path)
    assert cove[0].layer == "E-LITE-COVE"
    length_ft = run.length_m * 3.280839895013123
    assert any(isinstance(node, Text) and f"{length_ft:.1f} LF" in node.content
               for node in scene.nodes)


def test_light_run_ticks_mark_every_end_cap_and_corner(catlin_model):
    """A short cross-hatch at every fitting a straight length of channel cannot be on its
    own: two end caps (path endpoints) plus one per interior vertex where it turns."""
    # No catlin run turns since the sauna's rail went straight (2026-11-25), so one is given
    # a corner on a copy of the model's run list (restored below).
    from dataclasses import replace
    runs = catlin_model.light_runs
    index, base = next((i, r) for i, r in enumerate(runs) if r.storey == "basement")
    (ax, ay), (bx, by) = base.path[0], base.path[-1]
    corner = ((ax + bx) / 2 + (by - ay) * 0.25, (ay + by) / 2 - (bx - ax) * 0.25)
    run = replace(base, path=(base.path[0], corner, base.path[-1]), z_path_m=())
    runs[index] = run
    try:
        scene = build_lighting_plan(catlin_model, run.storey)
    finally:
        runs[index] = base
    cove_polylines = [node for node in scene.nodes
                      if isinstance(node, Polyline) and node.layer == "E-LITE-COVE"]
    # One 2-point polyline per path vertex is a tick; the run itself is the one polyline
    # whose point count matches its own path and whose tag is the run's tag.
    ticks = [node for node in cove_polylines
             if node.tag != run.tag and len(node.points) == 2]
    assert len(ticks) >= len(run.path), (
        "expected at least one tick per path vertex across every run on this sheet")


def test_psu_leader_connects_a_run_to_its_shared_supply(catlin_model):
    """Runs sharing one PSU draw one leader each, and every leader reaches the PSU's position;
    the PSU marker appears once per supply, not once per run.

    The kitchen's WE1/WE2 runs share ED-M-KITCH-LT-PSU, a wall-mounted supply, so its point
    is read through `placed_xy`.
    """
    from typehaus.resolve.placeables import placed_xy

    _M_TO_IN = 39.37007874015748
    scene = build_lighting_plan(catlin_model, "main")
    psu = next(element for storey in catlin_model.plan.storeys
              for element in catlin_model.plan.storey_elements(storey.tag)
              if element.tag == "ED-M-KITCH-LT-PSU")
    psu_xy = placed_xy(catlin_model, psu)
    psu_in = (psu_xy[0] * _M_TO_IN, psu_xy[1] * _M_TO_IN)
    leaders = [node for node in scene.nodes
              if isinstance(node, Polyline) and node.linetype == "DASHED"
              and any(pt == pytest.approx(psu_in, abs=1e-6) for pt in node.points)]
    shared_runs = [r for r in catlin_model.light_runs if r.psu_ref == "ED-M-KITCH-LT-PSU"]
    assert len(leaders) == len(shared_runs) == 2
    # Eight run supplies on the main sheet since 2026-11-08 (second kitchen driver; seven
    # after 2026-11-03, when the two bath night-light drivers retired).
    psu_labels = [node for node in scene.nodes if isinstance(node, Text) and node.content == "PSU"]
    supplies = {r.psu_ref for r in catlin_model.light_runs if r.storey == "main"}
    assert len(supplies) == 8
    # A driver feeding a derived 24 V lead (decision #137) is labelled with its mark ("DR8"), or
    # counted in its bank's one label ("DRV x4 / CTRL x4"), not "PSU": one per supply either way.
    import re

    def counted(kind, mark):
        return sum(int(m.group(1)) if (m := re.search(kind + r" x(\d+)", n.content)) else
                   bool(re.fullmatch(mark + r"\d+", n.content))
                   for n in scene.nodes if isinstance(n, Text))
    # 9 since 2026-11-21: the laundry bar is line voltage, its PureEdge supply gone.
    assert len(psu_labels) + counted("DRV", "DR") == 9, "incl. the pantry jambs"
    assert counted("CTRL", "LC") == 4


def test_switch_legs_are_dashed_and_only_drawn_where_both_ends_are_on_the_sheet(catlin_model):
    scene = build_lighting_plan(catlin_model, "basement")
    legs = [node for node in scene.nodes
            if isinstance(node, Polyline) and node.layer == "E-LITE-CIRC"]
    assert legs and all(node.linetype == "DASHED" and len(node.points) == 2
                        for node in legs)
    # The stair cans are 3-way with a main-storey switch; that leg has no second end here,
    # so the basement sheet draws one leg for each, not two.
    can = next(e for e in catlin_model.plan.storey_elements("basement")
               if e.tag == "ED-B-STAIR-LAND-CAN1")
    assert len(can.controlled_by) == 2
    basement_switches = {element.tag for element in
                         catlin_model.plan.storey_elements("basement")
                         if element.element_kind == "ElectricalDevice"
                         and element.kind.value == "switch"}
    assert len([tag for tag in can.controlled_by if tag in basement_switches]) == 1


def test_the_legend_lists_only_the_forms_on_that_sheet(catlin_model):
    """A legend that lists a chandelier on a sheet with no chandelier is boilerplate."""
    second = {node.content for node in build_lighting_plan(catlin_model, "second").nodes
              if isinstance(node, Text)}
    basement = {node.content for node in build_lighting_plan(catlin_model, "basement").nodes
                if isinstance(node, Text)}
    assert any("CHANDELIER" in text for text in second)
    assert not any("CHANDELIER" in text for text in basement)
    assert any("FLAT PANEL" in text for text in basement)
    assert not any("FLAT PANEL" in text for text in second)
    assert "LUMINAIRE LEGEND" in second and "LUMINAIRE LEGEND" in basement


def test_the_lighting_plan_round_trips_through_the_dxf_writer(catlin_model, tmp_path: Path):
    """The new E-LITE-COVE / E-LITE-CIRC layers have to exist in the writer's table."""
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    out = write_dxf(build_lighting_plan(catlin_model, "main"), tmp_path / "e202.dxf")
    doc = ezdxf.readfile(str(out))
    layers = {layer.dxf.name for layer in doc.layers}
    assert {"E-LITE", "E-LITE-COVE", "E-LITE-CIRC"} <= layers


def test_the_pdf_writer_now_honours_the_ir_linetype():
    """It used to ignore ``Polyline.linetype``, so dashed conduit printed solid."""
    from typehaus.emit.draw.pdf_writer import _LINETYPE_MPL

    assert _LINETYPE_MPL["DASHED"] == "--"
    assert _LINETYPE_MPL["CONTINUOUS"] == "-"
    assert _LINETYPE_MPL.get("NOT-A-LINETYPE") is None  # falls back to solid, never vanishes
