"""S-101 and S-102: what the floor and roof framing plans and their schedules carry."""

from __future__ import annotations

import re

import pytest

from typehaus.emit.draw.framing_levels import framed_levels
from typehaus.emit.draw.framing_schedule import (
    build_storey_framing_schedules,
    storey_framing_findings,
)
from typehaus.emit.draw.framingplan import build_framing_plan
from typehaus.emit.draw.roof_framing_level import roof_frame
from typehaus.emit.draw.roof_framing_notes import roof_framing_findings, roof_framing_notes
from typehaus.emit.draw.roof_framing_schedule import build_roof_framing_schedule, truss_schedule
from typehaus.emit.draw.roofframingplan import build_roof_framing_plan
from typehaus.emit.draw.scene import Leader, Text

pytestmark = pytest.mark.slow


def _texts(scene) -> list[str]:
    return [node.content for node in scene.nodes if isinstance(node, Text)]


def _joined(scene) -> str:
    return "\n".join(_texts(scene) + [node.text for node in scene.nodes
                                      if isinstance(node, Leader)])


# --- S-101 floor framing ------------------------------------------------------


def test_s101_carries_joist_direction_size_and_spacing(catlin_model):
    scene = build_framing_plan(catlin_model, "second")
    heads = [node.boundary for node in scene.nodes
             if getattr(node, "pattern", "") == "SOLID" and len(node.boundary) == 3]
    assert any(abs(tip[1] - (a[1] + b[1]) / 2) < 1e-6 for tip, a, b in heads)  # one spans x
    text = _joined(scene)
    assert 'TJI 230 @ 16" O.C.' in text and "LONGEST" in text


def test_s101_schedules_headers_over_their_openings(catlin_model):
    levels = framed_levels(catlin_model, "second")
    headers = {table.title: table for table in build_storey_framing_schedules(catlin_model, levels)}
    table = headers["HEADER SCHEDULE: WALLS BELOW THIS FLOOR"]
    assert table.rows
    assert any(row[1].startswith("(2) 2x") for row in table.rows)      # size
    assert any("'-" in row[2] for row in table.rows)                 # span in feet-inches
    assert any(row[5].startswith(("W", "D")) for row in table.rows)  # keyed to openings


def test_s101_draws_the_load_path_beam_to_post_to_support(catlin_model):
    # Scoped to the LEVEL, the way S-101 itself is built. The balcony's cast columns stand on
    # `court-upper` — its own building, the same datum as `second` — so asking the raw model
    # about one storey finds the beams that bear on those columns and not the columns, which
    # is a load path drawn half-way (→ emit/draw/datum).
    from typehaus.emit.draw.datum import model_at_level

    scoped = model_at_level(catlin_model, "second")
    levels = framed_levels(scoped, "second")
    tables = {table.title: table for table in build_storey_framing_schedules(catlin_model, levels)}
    load_path = tables["BEAM AND POST SCHEDULE"]
    beams = [row for row in load_path.rows if row[1] == "Beam"]
    posts = [row for row in load_path.rows if row[1] in ("Post", "Cast column")]
    assert beams and posts
    assert any(posts[0][0] in row[4] for row in beams)             # beam bears on posts
    assert all(row[4] for row in posts)                            # post bears on something
    scene = build_framing_plan(scoped, "second")
    assert "S-BEAM" in scene.by_layer() and "S-COLS" in scene.by_layer()
    assert "HARDWARE ON THIS PLAN" in _joined(scene)


def test_s101_marks_bearing_walls_below(catlin_model):
    scene = build_framing_plan(catlin_model, "second")
    assert "S-WALL" in scene.by_layer()
    assert "Bearing wall below" in _joined(scene)  # the key names the fill


def test_s101_member_schedule_counts_match_the_resolved_deck(catlin_model):
    levels = framed_levels(catlin_model, "second")
    table = next(t for t in build_storey_framing_schedules(catlin_model, levels)
                 if t.title == "JOIST AND FLOOR FRAMING SCHEDULE")
    joists = [m for level in levels for m in level.floor.members if m.category == "joist"]
    rows = [row for row in table.rows if row[1] == "Floor joist"]
    assert sum(int(row[4]) for row in rows) == len(joists)
    assert '11-7/8" TJI 230' in {row[2] for row in rows}


def test_s101_says_where_the_braced_wall_lines_are(catlin_model):
    levels = framed_levels(catlin_model, "second")
    ids = {finding.check_id for finding in storey_framing_findings(catlin_model, levels)}
    text = _joined(build_framing_plan(catlin_model, "second"))
    assert "Braced wall lines, panels and hold-downs are on" in text
    assert not [check for check in ids if check in text], "a check id is for the report"


def test_s101_is_not_a_floor_plan_or_an_energy_view(catlin_floorplan, catlin_model):
    framing = build_framing_plan(catlin_model, "second")
    assert framing.to_json() != catlin_floorplan("second").to_json()
    layers = framing.by_layer()
    assert "S-FRAM" in layers and "A-FURN" not in layers


# --- S-102 roof framing -------------------------------------------------------


def test_s102_carries_roof_members_ridge_and_pitch(catlin_model):
    frame = roof_frame(catlin_model, ["RF-HOUSE"])
    marks = {row[0] for row in build_roof_framing_schedule(catlin_model, frame).rows}
    assert {"R1", "RB1"} <= marks
    assert "slope " in roof_framing_notes(catlin_model, frame)[0]
    scene = build_roof_framing_plan(catlin_model, "RF-HOUSE")
    assert "S-FRAM" in scene.by_layer() and "S-BEAM" in scene.by_layer()
    assert "RB1" in _joined(scene)


def test_s102_schedules_the_truss_for_a_truss_roof(catlin_model):
    """One member per truss, so one schedule mark: the sheet says "T1", not a chord/web
    breakdown the fabricator's own plate layout owns."""
    frame = roof_frame(catlin_model, ["RF-GARAGE"])
    trusses = {row[0] for row in truss_schedule(catlin_model, frame).rows}
    assert trusses and all(re.fullmatch(r"T\d+", mark) for mark in trusses)
    marks = {row[0] for row in build_roof_framing_schedule(catlin_model, frame).rows} | trusses
    assert not {mark for mark in marks if mark.startswith(("TC", "BC", "TW", "TH"))}


def test_s102_draws_roofs_that_meet_in_one_plan(catlin_model):
    """Each keeps the marks it carries alone, and every one is called out on the plan."""
    tags = ("RF-GARAGE", "RF-BW-CANOPY")
    frame = roof_frame(catlin_model, tags)
    rows = truss_schedule(catlin_model, frame).rows
    assert {row[0] for row in rows} == {
        row[0] for tag in tags
        for row in truss_schedule(catlin_model, roof_frame(catlin_model, [tag])).rows}
    text = _joined(build_roof_framing_plan(catlin_model, tags))
    assert all(re.search(rf"\b{row[0]}\b", text) for row in rows)


def test_s102_names_its_missing_inputs(catlin_model):
    roof = next(item for item in catlin_model.roofs if item.tag == "RF-HOUSE")
    ids = {finding.check_id for finding in roof_framing_findings(catlin_model, roof)}
    assert "sheet.roof_framing.design_loads" in ids
