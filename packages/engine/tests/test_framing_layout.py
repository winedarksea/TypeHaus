"""Setting out from the structural plans alone: first members, strings, trusses, pads."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.foundation_locations import locations_schedule
from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.foundationplan import build_foundation_plan
from typehaus.emit.draw.framing_layout import floor_fields, layouts, roof_fields
from typehaus.emit.draw.framing_levels import framed_levels
from typehaus.emit.draw.framingplan import build_framing_plan, walls_below
from typehaus.emit.draw.roof_framing_level import roof_frame
from typehaus.emit.draw.roofframingplan import build_roof_framing_plan
from typehaus.emit.draw.scene import ArchDimension, Text
from typehaus.emit.draw.truss_lines import truss_line_marks
from typehaus.emit.draw.typography import model_in_per_pt


def _fields(model):
    for storey in ("main", "second", "attic"):
        levels = framed_levels(model, storey)
        yield storey, floor_fields(levels), walls_below(model, levels)
    for roof in model.roofs:
        yield roof.tag, roof_fields(model, roof_frame(model, [roof.tag])), model.walls


def test_every_deck_is_laid_out_from_a_wall_to_a_member_that_is_there(catlin_model_ro):
    for name, fields, walls in _fields(catlin_model_ro):
        found = layouts(catlin_model_ro, fields, walls)
        assert found, name
        stations = {(f.axis, s) for f in fields for s in f.stations}
        for layout in found:
            assert (layout.axis, layout.first) in stations, name
            # The arrow runs to more members on the spacing the string states.
            following = layout.first + layout.sign * layout.spacing
            assert any(axis == layout.axis and abs(s - following) < 0.013
                       for axis, s in stations), (name, layout.words)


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
