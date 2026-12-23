"""S-100/S-101/S-102 as complete structural sheets, not reused floor or energy views.

Covers what each sheet must *carry* (footings + schedule; joist direction, headers, member
schedule; roof framing), and that each is derived from the resolved model rather than being
a copy of another sheet's builder.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from typehaus.emit.draw.foundation_anchorage import anchorage_schedule
from typehaus.emit.draw.foundation_marks import footing_steps, foundation_marks, slabs_on_grade
from typehaus.emit.draw.foundation_notes import foundation_general_notes, radon_control_notes
from typehaus.emit.draw.foundation_open_items import (
    foundation_sheet_findings,
    open_items_schedule,
)
from typehaus.emit.draw.foundation_reinforcement import reinforcement_schedule
from typehaus.emit.draw.foundation_schedule import build_foundation_schedules
from typehaus.emit.draw.foundationplan import build_foundation_plan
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
from typehaus.emit.draw.scene import Leader, Polyline, Text


@pytest.fixture(scope="module")
def starter_model(starter_dir: Path):
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    return resolve(load_plan(starter_dir).plan)[0]


def _texts(scene) -> list[str]:
    return [node.content for node in scene.nodes if isinstance(node, Text)]


def _joined(scene) -> str:
    return "\n".join(_texts(scene) + [node.text for node in scene.nodes
                                      if isinstance(node, Leader)])


# --- S-100 foundation ---------------------------------------------------------


def test_s100_carries_footings_pads_and_slabs_from_every_storey(catlin_model):
    scene = build_foundation_plan(catlin_model)
    tags = {node.tag for node in scene.by_layer()["S-FNDN-FTNG"] if isinstance(node, Polyline)}
    assert "FT-B-S1" in tags          # house strip footing, authored on `basement`
    assert "PD-BW-1" not in tags          # breezeway pad, authored on `main` — still foundation
    slab_tags = {node.tag for node in scene.by_layer()["A-SLAB"] if isinstance(node, Polyline)}
    assert {"SL-B-FLOOR", "SL-G-FLOOR"} <= slab_tags


def test_s100_excludes_structural_decks_from_the_slab_schedule(catlin_model):
    # SL-M-DECK spans the basement: framing, not foundation, so it may not appear as
    # slab-on-grade.
    on_grade = {slab.tag for slab in slabs_on_grade(catlin_model)}
    assert "SL-M-DECK" not in on_grade
    marks = foundation_marks(catlin_model)
    assert "SL-M-DECK" not in marks.concrete
    slabs = next(table for table in build_foundation_schedules(catlin_model)
                 if table.title == "SLAB-ON-GRADE SCHEDULE")
    assert {row[0] for row in slabs.rows} == {marks.slab[tag] for tag in on_grade}


def test_s100_has_a_keyed_foundation_schedule(catlin_model):
    titles = [table.title for table in build_foundation_schedules(catlin_model)]
    assert titles == ["FOOTING AND PAD SCHEDULE", "FOUNDATION WALL SCHEDULE",
                      "FOOTING BED SCHEDULE", "SLAB-ON-GRADE SCHEDULE",
                      "FOUNDATION REINFORCEMENT SCHEDULE", "CAST COLUMN SCHEDULE",
                      "SILL ANCHOR SCHEDULE", "CAST-IN SLEEVE SCHEDULE"]


@pytest.mark.parametrize("house", ["catlin_model", "starter_model"])
def test_s100_marks_on_the_plan_and_schedule_rows_are_the_same_set(house, request):
    """The callout register both ways, off the plan alone, its tables taken away."""
    model = request.getfixturevalue(house)
    scene = build_foundation_plan(model, collect=[])
    called = {(kind, mark) for item in scene.annotation_requests
              for kind in ["sleeve" if ":sleeve-" in item.key else "mark"]
              for mark in re.findall(r"\b\d+\b" if kind == "sleeve" else
                                     r"\b(?:FW|GB|F|B|P|C|S)\d+\b", item.text)}
    keyed = {("sleeve" if table.columns[0] == "NO." else "mark", row[0])
             for table in build_foundation_schedules(model)
             if table.columns[0] in ("MARK", "NO.") for row in table.rows}
    assert called == keyed


def test_s100_schedules_size_bearing_elevation_and_thickness(catlin_model):
    marks = foundation_marks(catlin_model)
    tables = {table.title: {row[0]: row for row in table.rows}
              for table in build_foundation_schedules(catlin_model)}
    strip = tables["FOOTING AND PAD SCHEDULE"][marks.footing["FT-B-S1"]]
    assert strip[2] == '25" wide × 15" deep' and strip[3] == "-10.37'"
    walls = tables["FOUNDATION WALL SCHEDULE"].values()
    # The 12" court walls: a drainage board is never called a membrane, and 5/16" is not 1/4".
    for tag in ("W-SG-E1", "W-SG-E2"):
        row = tables["FOUNDATION WALL SCHEDULE"][marks.wall[tag]]
        assert row[1] == '12"' and row[4].endswith("LF") and row[5:] == ("+0.00'", "-9.12'")
        assert row[2] == 'Cast-in-place concrete, 5/16" Dimpled HDPE drainage board'
        assert row[3].startswith("5,000 psi")
    assert all(row[1].endswith('"') and row[4].endswith("LF") for row in walls)
    slabs = tables["SLAB-ON-GRADE SCHEDULE"]
    # Eighths are kept: a 3-1/2" slab is not rounded to 4", nor a 6-5/8" step to 7".
    for tag, thick in (("SL-B-FLOOR", '3-1/2"'), ("SL-G-FLOOR", '3-1/2"'),
                       ("SL-M-HP3PAD", '4"'), ("SL-BW-TIER1", '6-5/8"')):
        assert slabs[marks.slab[tag]][2] == thick, tag
    # Foam wings, growing medium and framed decks are not pours.
    assert not {tag for tag in marks.slab
                if tag.startswith("SL-SG-FROST-") or tag in ("SL-SG-FIELD", "SL-M-DECK")}


def test_s100_notes_state_frost_drainage_and_steps(catlin_model):
    notes = " | ".join(foundation_general_notes(catlin_model))
    assert '42" below the lowest adjacent finished grade' in notes
    assert "draining to the sump" in notes and "daylight" not in notes
    assert "not part of the frost-protected section" in notes
    # Steps are real junctions, not every pair of elevations.
    steps = footing_steps(catlin_model)
    assert steps and all(lower.z0_m < upper.z0_m for lower, upper, _at in steps)
    assert 'STEP 5"' in _joined(build_foundation_plan(catlin_model))


@pytest.mark.parametrize("house", ["catlin_model", "starter_model"])
def test_s100_speaks_to_the_crew_not_the_model(house, request):
    """No element tag, check id or modelling word prints; what is missing is an open item."""
    model = request.getfixturevalue(house)
    text = _joined(build_foundation_plan(model))
    assert "OPEN ITEMS" in text
    for word in ("NOT MODELLED", "MODEL INPUTS", "PLAN SOURCE", "AUTHORED", "sheet.", "O.C. E.W."):
        assert word not in text, word
    assert not re.findall(r"\b(?:FT|FB|PT|PD|SL|SP|SM|W)-[A-Z]+-[A-Z0-9]+", text)


def test_s100_finds_no_gap_where_the_house_answers(catlin_model):
    ids = {finding.check_id for finding in foundation_sheet_findings(catlin_model)}
    assert not ids & {"sheet.foundation.slab_reinforcement",
                      "sheet.foundation.sill_anchorage", "sheet.foundation.waterproofing",
                      "sheet.foundation.vapour_retarder"}


def test_s100_schedules_the_sill_anchorage_it_already_derived(catlin_model):
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
    from typehaus.takeoff.anchors import mudsill_anchor_rows

    table = anchorage_schedule(catlin_model)
    assert table.columns == ("CAST INTO", "ANCHOR", "MAX SPACING", "QTY")
    pitch = CONFIG.sill_plate_anchors.mudsill_anchor_pitch_ft
    # The printed pitch and count are the takeoff's own.
    assert all(row[2] == f"{pitch:.0f}'-0\" O.C." for row in table.rows), table.rows
    takeoff = mudsill_anchor_rows(catlin_model, CONFIG.sill_plate_anchors,
                                  CONFIG.sill_plate_takeoff_category)
    assert sum(int(row[3]) for row in table.rows) == sum(r["count"] for r in takeoff)
    # A mudsill over a wall and a partition plate on the slab are two details.
    assert {row[0].split()[0] for row in table.rows} == {"Top", "Slab"}


def test_s100_schedules_the_authored_reinforcement(catlin_model):
    table = reinforcement_schedule(catlin_model)
    assert table.columns == ("IN", "BARS", "COVER", "LAP")
    rows = {row[1:] for row in table.rows}
    # No lap class is authored for the basement walls, so none is claimed.
    assert ('Vertical: #5 @ 41", interior face\nHorizontal: 3 rows of #4, interior face',
            '1-1/4"', "Not stated") in rows
    assert ('Bottom, across: #5 @ 12"\nTop, across: #5 @ 12"\nBottom, lengthwise: #4 @ 18"',
            '3"', "Class B") in rows
    assert all("#" in row[1] or row[1].startswith("None") for row in table.rows)


def test_s100_prints_no_reinforcement_schedule_for_a_plain_pour(catlin_model, monkeypatch):
    import typehaus.emit.draw.foundation_reinforcement as schedule

    monkeypatch.setattr(schedule, "_reinforced_elements", lambda model: [])
    monkeypatch.setattr(schedule, "stated_walls", lambda model: [])
    assert {row[1:] for row in reinforcement_schedule(catlin_model).rows} == {
        ("None specified", "—", "—"), ("None; fiber only", "—", "—")}
    monkeypatch.setattr(schedule, "unreinforced", lambda model: [])
    titles = [table.title for table in build_foundation_schedules(catlin_model)]
    assert "FOUNDATION REINFORCEMENT SCHEDULE" not in titles
    assert "SILL ANCHOR SCHEDULE" in titles


def test_s100_says_which_walls_have_no_steel_and_prints_steel_stated_in_words(
        starter_model, monkeypatch):
    import typehaus.emit.draw.foundation_reinforcement as schedule

    marks = foundation_marks(starter_model)
    rows = reinforcement_schedule(starter_model).rows
    basement, garage = marks.wall["W-B-N"], marks.wall["W-GF-N"]
    assert (basement, 'Vertical: #6 @ 43", interior face\nHorizontal: 2 rows of #4, interior face',
            '1-1/4"', "Not stated") in rows
    plain = next(row for row in rows if row[1] == "None specified")
    assert basement not in plain[0].replace(",", " ").split() and garage in plain[0]
    items = open_items_schedule(starter_model, []).rows
    assert any("steel is specified. Confirm plain concrete" in row[1] for row in items)
    # A wall with the string alone prints the string.
    wall = starter_model.plan.by_tag("W-B-N")
    monkeypatch.setattr(schedule, "_reinforced_elements", lambda model: [])
    monkeypatch.setattr(schedule, "stated_walls", lambda model: [(wall, '#6 @ 43" o.c.')])
    assert (f"{basement} (1 of 4 {basement})", 'Vertical: #6 @ 43" o.c.', "Not stated",
            "Not stated") in reinforcement_schedule(starter_model).rows


def test_s100_waterproofing_follows_the_checks_verdict(catlin_model, monkeypatch):
    """Walls the rule does not reach are a note; only a wall that fails it is an open item."""
    import typehaus.emit.draw.foundation_open_items as items

    marks = foundation_marks(catlin_model)
    notes = " | ".join(foundation_general_notes(catlin_model))
    assert "No waterproofing is needed on walls FW5 to FW9" in notes
    table = open_items_schedule(catlin_model, [])
    assert not any("aterproof" in row[1] for row in table.rows)
    assert table.notes == ("These items are not part of the open-item count on G-001.",)
    monkeypatch.setattr(items, "waterproofing_verdict",
                        lambda model: ({"W-SG-S"}, {"W-SG-S"}))
    table = open_items_schedule(catlin_model, [])
    failed = next(row for row in table.rows if "aterproof" in row[1])
    assert failed[1].startswith(f"Wall {marks.wall['W-SG-S']}:")
    assert table.notes[0].startswith(f"Item {failed[0]} is part of the open-item count")


def test_s100_fiber_answers_for_the_steel(catlin_model, starter_model):
    """Macro fiber at a stated dose closes the slab and curb items; a mix without it does not."""
    marks = foundation_marks(catlin_model)
    items = " | ".join(row[1] for row in open_items_schedule(catlin_model, []).rows)
    assert "no reinforcing steel is specified" not in items and "joint" not in items
    slabs = next(t for t in build_foundation_schedules(catlin_model) if "SLAB" in t.title)
    assert {row[6] for row in slabs.rows} == {"None; fiber only"}
    steel = {row[0]: row[1] for row in reinforcement_schedule(catlin_model).rows}
    curbs = f"{marks.wall['W-B-S2']}, {marks.wall['W-B-S3']}"
    assert steel[curbs] == "None; fiber only"
    assert any(row[1].startswith("Slabs") and "no reinforcing steel" in row[1]
               for row in open_items_schedule(starter_model, []).rows)


def test_s100_a_stone_footing_has_no_mix_and_no_steel_to_state(catlin_model):
    mark = foundation_marks(catlin_model).footing["FT-GF-E"]
    table = next(t for t in build_foundation_schedules(catlin_model) if "FOOTING" in t.title)
    assert next(row for row in table.rows if row[0] == mark)[4] == "None; crushed stone"
    plain = next(row[0] for row in reinforcement_schedule(catlin_model).rows
                 if row[1] == "None specified")
    assert plain.startswith("F1, F2, FW6")


def test_s100_leaves_joints_to_the_crew_but_guards_the_slab_that_is_a_strut(
        catlin_model, starter_model):
    marks = foundation_marks(catlin_model)
    notes = " | ".join(foundation_general_notes(catlin_model))
    assert "contractor's layout" in notes and "8'-9\"" in notes
    assert f"Slab {marks.slab['SL-B-FLOOR']} carries the retaining walls' thrust" in notes
    assert "thrust" not in " | ".join(foundation_general_notes(starter_model))


@pytest.mark.parametrize("value, text", [(0.3125, '5/16"'), (3.5, '3-1/2"'), (6.6, '6-5/8"'),
                                         (12.0, '12"'), (-1.0625, '-1-1/16"')])
def test_inches_keep_their_sixteenths(value, text):
    from typehaus.emit.draw.structural_common import inches_text

    assert inches_text(value) == text


def test_a_part_of_the_plan_never_drops_a_node_silently():
    from typehaus.emit.draw.foundation_views import Part, clipped
    from typehaus.emit.draw.scene import NamedPoint

    leader = Leader(anchor=NamedPoint(xy=(0.0, 0.0)), at=(1.0, 1.0), to=(0.0, 0.0), text="X")
    with pytest.raises(TypeError, match="Leader"):
        clipped((leader,), Part(hi=1.0))


def test_s100_radon_notes_are_derived_item_by_item(catlin_model):
    notes = " | ".join(radon_control_notes(catlin_model))
    assert '2" XPS rigid insulation, 10 mil' in notes          # the course under the pour
    assert '18" sump with a sealed cover' in notes
    assert '3" radon vent' in notes
    assert '24" diameter × 3 ft space clear' in notes and "panel circuit 47" in notes
    # Rules the model does not record print with their subpart; the pipe under the membrane is
    # the alternative to the interior tile this sump is tied to, so it is not asked for.
    assert "at least 12\" (part 1303.2402, subpart 2)" in notes
    assert "10 ft of perforated pipe" not in notes


def test_a_long_foundation_breaks_at_a_match_line_and_a_compact_one_does_not(
        catlin_model, starter_model):
    """Both parts carry every mark the whole does, and no footing is cut."""
    from shapely.geometry import Polygon

    from typehaus.emit.draw.foundation_marks import bearing_solids
    from typehaus.emit.draw.foundation_views import match_line, view_at

    south, north = match_line(catlin_model)
    assert south.hi == north.lo
    for solid in bearing_solids(catlin_model):
        _x0, y0, _x1, y1 = Polygon(solid.outline).bounds
        assert y1 <= south.hi or y0 >= south.hi, solid.tag
    texts = [_joined(build_foundation_plan(
        catlin_model, dimension_scale=0.25, collect=[], part=part)) for part in (south, north)]
    text = "\n".join(texts)
    for mark in foundation_marks(catlin_model).footing.values():
        assert re.search(rf"\b{mark}\b", text), mark
    assert "HOUSE FOUNDATION, SOUTH: SEE S-100." in text
    assert "GARAGE FOUNDATION, NORTH: SEE S-100.1." in text
    assert south.tie == north.tie
    assert all("TIE POINT T" in sheet.splitlines() for sheet in texts)  # its own label, on both
    assert view_at(catlin_model, north.lo + 1.0) == north.view == "foundation.plan.garage"
    assert view_at(catlin_model, south.tie[1]) == "foundation.plan"
    assert match_line(starter_model) is None


def test_s100_is_not_a_floor_plan(catlin_floorplan, catlin_model):
    foundation = build_foundation_plan(catlin_model)
    assert foundation.to_json() != catlin_floorplan("basement").to_json()
    assert "A-DOOR" not in foundation.by_layer()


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


# --- index --------------------------------------------------------------------


def test_sheet_index_keeps_one_structural_series(catlin_sheet_index):
    sheets = {sheet.number: sheet.title for sheet in catlin_sheet_index()}
    assert sheets["S-100"] == "Foundation plan"
    assert any(number.startswith("S-101") for number in sheets)
    assert sheets["S-102.1"].endswith("roof framing plan")
    assert sheets["S-601"] == "Framing schedule / bill of materials"


def test_structural_scenes_are_deterministic(catlin_model):
    for scene_a, scene_b in (
        (build_foundation_plan(catlin_model), build_foundation_plan(catlin_model)),
        (build_framing_plan(catlin_model, "second"),
         build_framing_plan(catlin_model, "second")),
        (build_roof_framing_plan(catlin_model, "RF-HOUSE"),
         build_roof_framing_plan(catlin_model, "RF-HOUSE")),
    ):
        assert scene_a.to_json() == scene_b.to_json()


def test_structural_sheets_round_trip_to_dxf(catlin_model, tmp_path: Path):
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    for name, scene in (("s100", build_foundation_plan(catlin_model)),
                        ("s101", build_framing_plan(catlin_model, "second")),
                        ("s102", build_roof_framing_plan(catlin_model, "RF-HOUSE"))):
        document = ezdxf.readfile(write_dxf(scene, tmp_path / f"{name}.dxf"))
        assert document.units == 1
        assert "A-ANNO-TABL" in {layer.dxf.name for layer in document.layers}


def test_the_hardware_schedule_is_in_the_index(catlin_sheet_index):
    """S-602 must appear in the index, or the derived hardware counts reach no reader.

    ``hardware_takeoff`` produced screw, anchor and connector quantities that the lumber
    cut list on S-601 structurally cannot carry (a screw has no cut length), and they were
    reaching the CLI only.
    """
    sheets = {spec.number: spec for spec in catlin_sheet_index()}
    assert "S-602" in sheets
    assert "schedule.hardware" in [view.id for view in sheets["S-602"].views]
    # A schedule page composes tables directly rather than building a Scene.
    assert sheets["S-602"].page is not None and sheets["S-602"].scene is None


def test_hardware_schedule_renders_every_derived_row(catlin_model, tmp_path: Path):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.backends.backend_pdf import PdfPages

    from typehaus.emit.draw.sheets import _write_hardware_schedule
    from typehaus.takeoff import hardware_takeoff

    hardware = hardware_takeoff(catlin_model)
    assert hardware, "catlin must derive hardware for this sheet to mean anything"
    # Every row needs the rule behind it — a hardware count nobody can check is not a
    # schedule. The permit sheet no longer prints it (C7-E1); takeoff and bids still do.
    assert all(row["basis"] for row in hardware)

    out = tmp_path / "s104.pdf"
    with PdfPages(out) as pdf:
        _write_hardware_schedule(pdf, catlin_model, "S-602", "Connection hardware schedule")
    assert out.stat().st_size > 0

pytestmark = pytest.mark.slow
