"""Setting out from the structural plans alone: first members, strings, trusses, pads."""

from __future__ import annotations

import math

import pytest

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.foundation_locations import locations_schedule
from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.foundationplan import build_foundation_plan
from typehaus.emit.draw.framing_layout import emit_layouts, floor_fields, roof_fields, set_out
from typehaus.emit.draw.framing_levels import framed_levels
from typehaus.emit.draw.framingplan import build_framing_plan, walls_below
from typehaus.emit.draw.plan_details import floor_details
from typehaus.emit.draw.print_report import collect_issues, on_sheet
from typehaus.emit.draw.roof_framing_level import roof_frame
from typehaus.emit.draw.roofframingplan import build_roof_framing_plan
from typehaus.emit.draw.scene import ArchDimension, SceneBuilder, Text
from typehaus.emit.draw.truss_lines import truss_line_marks
from typehaus.emit.draw.typography import model_in_per_pt


def _fields(model):
    for storey in ("main", "second", "attic"):
        here = model_at_level(model, storey)
        levels = framed_levels(here, storey)
        yield storey, floor_fields(levels), walls_below(here, levels)
    for roof in model.roofs:
        yield roof.tag, roof_fields(model, roof_frame(model, [roof.tag])), model.walls


def _told(found, field) -> set[float]:
    """The members of ``field`` a string, an off-spacing note or a list of centers places."""
    if any(deck.field == field for deck in found.listed):
        return set(field.stations)
    told = set()
    for layout in found.strings:
        if layout.axis == field.axis and set(layout.marks) & set(field.marks):
            lo, hi = sorted((layout.first, layout.last))
            told |= {s for s in field.stations if lo - 0.013 <= s <= hi + 0.013 and abs(
                math.remainder(s - layout.first, layout.spacing)) < 0.013}
            told |= {at for _mark, at in layout.off}
    return told


def test_every_member_of_every_deck_can_be_set_out(catlin_model_ro):
    listed = 0
    for name, fields, walls in _fields(catlin_model_ro):
        found = set_out(catlin_model_ro, fields, walls)
        assert not found.lost, name
        listed += len(found.listed)
        for field in fields:
            # An end joist, rafter or truss stands at the wall it is flush with.
            ends = {s for s in field.stations if min(s - field.stations[0],
                                                     field.stations[-1] - s) < 0.013}
            assert set(field.stations) - ends <= _told(found, field), (name, field.marks)
        for layout in found.strings:
            following = layout.first + layout.sign * layout.spacing
            assert any(f.axis == layout.axis and abs(s - following) < 0.013
                       for f in fields for s in f.stations), (name, layout.words)
    # the entry deck beside no wall; the nook and the stair landing with no spacing
    assert listed == 3


def test_a_deck_with_nothing_to_measure_from_is_reported_lost(catlin_model_ro):
    _name, fields, _walls = next(_fields(catlin_model_ro))
    with collect_issues() as issues, on_sheet("S-1"):
        emit_layouts(SceneBuilder(name="s", units="in"), set_out(catlin_model_ro, fields, ()),
                     0.25, (0.0, 0.0, 1.0, 1.0), (0.0, 0.0, 1.0, 1.0))
    assert [(i.kind, i.dimension_kind) for i in issues] == [
        ("lost", "framing_layout")] * len(fields)


def test_a_floor_plan_calls_only_the_joints_of_its_own_deck(catlin_model_ro):
    called = {}
    for storey in ("main", "second"):
        levels = framed_levels(catlin_model_ro, storey)
        called[storey] = {d.view_id for d in floor_details(
            catlin_model_ro, levels, walls_below(catlin_model_ro, levels))
            if "storey_stack" in d.view_id}
    assert called["main"] and called["second"]
    assert not called["main"] & called["second"]


def test_every_string_on_a_structural_plan_says_what_it_runs_to(catlin_model_ro):
    for scale, scene in (
            (0.25, build_foundation_plan(catlin_model_ro, dimension_scale=0.25)),
            (0.375, build_framing_plan(catlin_model_ro, "second", dimension_scale=0.375)),
            (0.5, build_roof_framing_plan(catlin_model_ro, "RF-HOUSE", dimension_scale=0.5))):
        names = [node for node in scene.nodes if isinstance(node, Text)
                 and node.layer == "A-ANNO-DIMS" and "\n" in node.content]
        strings = [node for node in scene.nodes if isinstance(node, ArchDimension)]
        assert strings
        for node in strings:
            across = 0 if abs(node.p1[1] - node.p0[1]) > 1e-6 else 1
            line = node.p0[across] + node.offset
            assert any(name.rotation == (90.0 if across == 0 else 0.0)
                       and abs(name.anchor[across] - line) < 18.0 * model_in_per_pt(scale)
                       for name in names), (scene.name, node)


def test_a_truss_ordered_with_added_loads_is_marked_on_the_plan(catlin_model_ro):
    marks = {mark for lines in truss_line_marks(catlin_model_ro).values()
             for mark in lines.values()}
    drawn = {request.text for storey in ("main", "second") for request in
             build_framing_plan(catlin_model_ro, storey).annotation_requests}
    assert marks and marks <= drawn


def test_every_strip_and_pad_is_located_both_ways(catlin_model_ro):
    marks = foundation_marks(catlin_model_ro)
    table = locations_schedule(catlin_model_ro, marks)
    rows = [row for row in table.rows if len(row) == 4]
    assert set(marks.pad.values()) <= {row[0] for row in rows}
    assert all(row[2] and row[3] for row in rows if row[1] in ("Strip footing", "Pad"))


@pytest.mark.parametrize("words, name", [("RF-1", "roof"), ("RF-HOUSE", "House roof")])
def test_a_sheet_title_never_carries_a_roof_number(catlin_model_ro, words, name):
    from dataclasses import replace

    from typehaus.emit.draw.view_titles import roof_name

    roofs = [replace(roof, tag=words) if roof.tag == "RF-HOUSE" else roof
             for roof in catlin_model_ro.roofs]
    title = roof_name(replace(catlin_model_ro, roofs=type(catlin_model_ro.roofs)(roofs)), words)
    assert title.endswith(name) and "1" not in title
