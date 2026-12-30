"""S-100: what the foundation plan and its schedules carry, all of it off the resolved model."""

from __future__ import annotations

import re
from dataclasses import replace

import pytest
from _helpers import check_context

from typehaus.checks.structural.braced_wall_panels import braced_wall_panel_rules
from typehaus.emit.draw.foundation_anchorage import anchorage_schedule
from typehaus.emit.draw.foundation_holds import cast_holds
from typehaus.emit.draw.foundation_marks import (
    cast_sleeves,
    footing_steps,
    foundation_marks,
    walls_text,
)
from typehaus.emit.draw.foundation_notes import foundation_general_notes, radon_control_notes
from typehaus.emit.draw.foundation_open_items import (
    foundation_open_items,
    foundation_sheet_findings,
)
from typehaus.emit.draw.foundation_reinforcement import reinforcement_schedule
from typehaus.emit.draw.foundation_schedule import build_foundation_schedules
from typehaus.emit.draw.foundationplan import build_foundation_plan
from typehaus.emit.draw.scene import Leader, Polyline, Text
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.findings import Result
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.model.mep import Sump
from typehaus.resolve.foundation_walls import concrete_polygon, foundation_walls
from typehaus.resolve.ground_slabs import slabs_on_grade

pytestmark = pytest.mark.slow


def _texts(scene) -> list[str]:
    return [node.content for node in scene.nodes if isinstance(node, Text)]


def _joined(scene) -> str:
    return "\n".join(_texts(scene) + [node.text for node in scene.nodes
                                      if isinstance(node, Leader)])


def test_s100_carries_footings_pads_and_slabs_from_every_storey(catlin_model):
    scene = build_foundation_plan(catlin_model, profile=MN_2020)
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
    assert titles == ["FOOTING AND PAD SCHEDULE", "FOUNDATION LOCATIONS",
                      "FOUNDATION WALL SCHEDULE", "FOOTING BED SCHEDULE", "SLAB-ON-GRADE SCHEDULE",
                      "FOUNDATION REINFORCEMENT SCHEDULE", "CAST COLUMN SCHEDULE",
                      "SILL ANCHOR SCHEDULE", "HOLD-DOWNS CAST IN THE CONCRETE",
                      "CAST-IN SLEEVE SCHEDULE"]


@pytest.mark.parametrize("house", ["catlin_model", "starter_model"])
def test_s100_marks_on_the_plan_and_schedule_rows_are_the_same_set(house, request):
    """The callout register both ways, off the plan alone, its tables taken away."""
    model = request.getfixturevalue(house)
    scene = build_foundation_plan(model, profile=MN_2020, collect=[])
    called = {(kind, mark) for item in scene.annotation_requests
              for kind in ["sleeve" if ":sleeve-" in item.key else "mark"]
              for mark in re.findall(r"\b\d+\b" if kind == "sleeve" else
                                     r"\b(?:(?:FW|GB|HD|F|B|P|C|S)\d+|SUMP|AREA DRAIN)\b",
                                     item.text)}
    keyed = {("sleeve" if table.columns[0] == "NO." else "mark", row[0])
             for table in build_foundation_schedules(model)
             if table.columns[0] in ("MARK", "NO.") for row in table.rows
             if not isinstance(row, str)}  # a section line
    assert called == keyed


def test_s100_tables_share_one_origin_and_locate_every_sump(starter_model):
    """A cast court reaches south of the house; no table may set out from its corner."""
    walls = [concrete_polygon(w).bounds for w in foundation_walls(starter_model)]
    x0, y0, y1 = (min(b[0] for b in walls), min(b[1] for b in walls), max(b[3] for b in walls))
    tables = {t.title: t.rows for t in build_foundation_schedules(starter_model)}
    located = tables["FOUNDATION LOCATIONS"]
    assert any(row[3].endswith(f"to {made_ft_in_m(y1 - y0)}") for row in located
               if row[1] == "Wall")
    spot = {s.tag: (s.center[0], s.center[1]) for s in cast_sleeves(starter_model)}
    marks = foundation_marks(starter_model)
    for rows, points in (
            (tables["CAST-IN SLEEVE SCHEDULE"], {marks.sleeve[t]: at for t, at in spot.items()}),
            (tables["HOLD-DOWNS CAST IN THE CONCRETE"],
             {h.mark: h.at for h in cast_holds(starter_model)})):
        for row in rows:
            x, y = points[row[0]]
            assert row[-2:] == (made_ft_in_m(x - x0), made_ft_in_m(y - y0)), row
    sumps = [e for e in starter_model.plan.all_elements() if isinstance(e, Sump)]
    assert sumps
    for sump in sumps:
        x, y = sump.position.xy_m
        assert ("SUMP", "Pit, radon vent", made_ft_in_m(x - x0), made_ft_in_m(y - y0)) in located


def test_s100_schedules_size_bearing_elevation_and_thickness(catlin_model):
    marks = foundation_marks(catlin_model)
    tables = {table.title: {row[0]: row for row in table.rows}
              for table in build_foundation_schedules(catlin_model)}
    strip = tables["FOOTING AND PAD SCHEDULE"][marks.footing["FT-B-S1"]]
    assert strip[2] == '25" wide × 15" deep' and strip[3] == "-10'-4 1/2\""
    walls = tables["FOUNDATION WALL SCHEDULE"].values()
    # The 12" court walls: a drainage board is never called a membrane, and 5/16" is not 1/4".
    for tag in ("W-SG-E1", "W-SG-E2"):
        row = tables["FOUNDATION WALL SCHEDULE"][marks.wall[tag]]
        assert row[1] == '12"' and row[4].endswith("LF") and row[5:] == ("0'-0\"", "-9'-1 1/2\"")
        assert row[2] == 'Cast-in-place concrete, 5/16" Dimpled HDPE drainage board'
        assert row[3].startswith("5,000 psi")
    assert all(row[1].endswith('"') and row[4].endswith("LF") for row in walls)
    slabs = tables["SLAB-ON-GRADE SCHEDULE"]
    # Eighths are kept: a 3 1/2" slab is not rounded to 4", nor a 6 5/8" step to 7".
    for tag, thick in (("SL-B-FLOOR", '3 1/2"'), ("SL-G-FLOOR", '4"'),
                       ("SL-M-HP1PAD", '4"'), ("SL-BW-TIER1", '6 5/8"')):
        assert slabs[marks.slab[tag]][2] == thick, tag
    # Foam wings, growing medium and framed decks are not pours.
    assert not {tag for tag in marks.slab
                if tag.startswith("SL-SG-FROST-") or tag in ("SL-SG-FIELD", "SL-M-DECK")}


def test_s100_notes_state_frost_drainage_and_steps(catlin_model):
    notes = " | ".join(foundation_general_notes(catlin_model, MN_2020))
    assert '42" below the lowest adjacent finished grade' in notes
    assert "draining to the sump" in notes and "daylight" not in notes
    assert "not part of the frost-protected section" in notes
    assert "Footing bed B1, B2: Dig to undisturbed native soil" in notes
    # Steps are real junctions, not every pair of elevations.
    steps = footing_steps(catlin_model)
    assert steps and all(lower.z0_m < upper.z0_m for lower, upper, _at in steps)
    assert 'STEP 5"' in _joined(build_foundation_plan(catlin_model, profile=MN_2020))


@pytest.mark.parametrize("house", ["catlin_model", "starter_model"])
def test_s100_speaks_to_the_crew_not_the_model(house, request):
    """No element tag, check id or modelling word prints; what is missing is an open item."""
    model = request.getfixturevalue(house)
    text = _joined(build_foundation_plan(model, profile=MN_2020))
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
    assert table.columns == ("CAST INTO", "ANCHOR", "MAX SPACING", "FROM PLATE ENDS",
                             "QTY")
    pitch = CONFIG.sill_plate_anchors.mudsill_anchor_pitch_ft
    # The printed pitch and count are the takeoff's own.
    assert all(row[2] == f"{pitch:.0f}'-0\" O.C." for row in table.rows), table.rows
    takeoff = mudsill_anchor_rows(catlin_model, CONFIG.sill_plate_anchors,
                                  CONFIG.sill_plate_takeoff_category)
    assert sum(int(row[-1]) for row in table.rows) == sum(r["count"] for r in takeoff)
    # A mudsill over a wall and a partition plate on the slab are two details.
    assert {row[0].split()[0] for row in table.rows} == {"Top", "Slab"}


def test_s100_schedules_the_authored_reinforcement(catlin_model):
    table = reinforcement_schedule(catlin_model)
    assert table.columns == ("IN", "BARS", "COVER", "LAP")
    rows = {row[1:] for row in table.rows}
    # No lap class is authored for the basement walls, so none is claimed.
    assert ('Vertical: #5 @ 41", interior face\nHorizontal: 3 rows of #4, interior face',
            '1 1/4"', "Not stated") in rows
    assert ('Bottom, across: #5 @ 12"\nTop, across: #5 @ 12"\nBottom, lengthwise: #4 @ 18"',
            '3"', "Class B") in rows
    assert all("#" in row[1] or row[1].startswith("None") for row in table.rows)


def test_s100_prints_no_reinforcement_schedule_for_a_plain_pour(catlin_model, monkeypatch):
    import typehaus.emit.draw.foundation_reinforcement as schedule

    monkeypatch.setattr(schedule, "_reinforced_elements", lambda model: [])
    monkeypatch.setattr(schedule, "stated_walls", lambda model: [])
    assert {row[1:] for row in reinforcement_schedule(catlin_model).rows} == {
        ("None", "—", "—"), ("Not stated", "—", "—"), ("None; fiber only", "—", "—"),
        ("None; #4 grounding electrode bar where shown", "—", "—")}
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
            '1 1/4"', "Not stated") in rows
    # A plain footing is allowed and says so; a plain wall is somebody's question.
    plain = next(row for row in rows if row[1] == "Not stated")
    assert basement not in plain[0].replace(",", " ").split() and garage in plain[0]
    items = foundation_open_items(starter_model, MN_2020)
    assert any("steel is specified. Confirm plain concrete" in item.text for item in items)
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
    notes = " | ".join(foundation_general_notes(catlin_model, MN_2020))
    # The garage, raised-garden and court walls: no room below grade stands behind them.
    spared = walls_text({mark for tag, mark in marks.wall.items()
                         if tag.startswith(("W-GF-", "W-RG-", "W-SG-"))})
    assert f"No waterproofing is needed on {spared}:" in notes
    assert not any("aterproof" in item.text
                   for item in foundation_open_items(catlin_model, MN_2020))
    monkeypatch.setattr(items, "waterproofing_verdict",
                        lambda model: ({"W-SG-S"}, {"W-SG-S"}))
    failed, = [item for item in foundation_open_items(catlin_model, MN_2020)
               if "aterproof" in item.text]
    assert failed.text.startswith(f"Wall {marks.wall['W-SG-S']}:")


def test_s100_fiber_answers_for_the_steel(catlin_model, starter_model):
    """Macro fiber at a stated dose closes the slab and curb items; a mix without it does not."""
    marks = foundation_marks(catlin_model)
    items = " | ".join(item.text for item in foundation_open_items(catlin_model, MN_2020))
    assert "no reinforcing steel is specified" not in items and "joint" not in items
    slabs = next(t for t in build_foundation_schedules(catlin_model) if "SLAB" in t.title)
    assert {row[6] for row in slabs.rows} == {"None; fiber only"}
    steel = {row[0]: row[1] for row in reinforcement_schedule(catlin_model).rows}
    curbs = f"{marks.wall['W-B-S2']}, {marks.wall['W-B-S3']}"
    assert steel[curbs] == "None; fiber only"
    assert any(item.text.startswith("Slabs") and "no reinforcing steel" in item.text
               for item in foundation_open_items(starter_model, MN_2020))


def test_s100_a_stone_footing_has_no_mix_and_no_steel_to_state(catlin_model):
    mark = foundation_marks(catlin_model).footing["FT-GF-E"]
    table = next(t for t in build_foundation_schedules(catlin_model) if "FOOTING" in t.title)
    assert next(row for row in table.rows if row[0] == mark)[4] == "None; crushed stone, see note"
    steel = {row[1]: row[0] for row in reinforcement_schedule(catlin_model).rows}
    assert steel["None"].startswith("F2, FW6")
    assert steel["None; #4 grounding electrode bar where shown"] == "F1"


def test_s100_leaves_joints_to_the_crew_but_guards_the_slab_that_is_a_strut(
        catlin_model, starter_model):
    marks = foundation_marks(catlin_model)
    notes = " | ".join(foundation_general_notes(catlin_model, MN_2020))
    assert "contractor's layout" in notes and "8'-9\"" in notes
    assert f"Slab {marks.slab['SL-B-FLOOR']} carries the retaining walls' thrust" in notes
    assert "thrust" not in " | ".join(foundation_general_notes(starter_model, MN_2020))


@pytest.mark.parametrize("value, text", [(0.3125, '5/16"'), (3.5, '3 1/2"'), (6.6, '6 5/8"'),
                                         (12.0, '12"'), (-1.0625, '-1 1/16"')])
def test_inches_keep_their_sixteenths(value, text):
    from typehaus.emit.draw.typography import inches_16th

    assert inches_16th(value) == text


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
    foundation = build_foundation_plan(catlin_model, profile=MN_2020)
    assert foundation.to_json() != catlin_floorplan("basement").to_json()
    assert "A-DOOR" not in foundation.by_layer()


def test_each_pour_carries_its_own_hold_downs(catlin_model):
    """The crew on one sheet of a plan cut in two has the figures for every HD it draws."""
    from typehaus.emit.draw.foundation_views import match_line

    marks = []
    for part in match_line(catlin_model):
        plan = build_foundation_plan(catlin_model, part=part, collect=[])
        drawn = {item.text for item in plan.annotation_requests if item.text.startswith("HD")}
        table, = [t for t in build_foundation_schedules(catlin_model, part)
                  if t.title.startswith("HOLD-DOWNS")]
        assert table.own_sheet and {row[0] for row in table.rows} == drawn
        assert "SSTB16:" in " ".join(table.notes) or "SSTB16" not in str(table.rows)
        marks.append(drawn)
    assert all(marks) and not marks[0] & marks[1]


def test_portal_frame_bolts_are_asked_for_before_the_pour(starter_model):
    # The starter's garage front is Method CS-G; the same panels as portal frames ask for bolts.
    plan = starter_model.plan.with_elements("garage", tuple(
        el.model_copy(update={"method": "CS-PF"}) if getattr(el, "method", None) == "CS-G" else el
        for el in starter_model.plan.elements["garage"]))
    portals = replace(starter_model, plan=plan)
    assert not [i for i in foundation_open_items(starter_model, MN_2020)
                if "Portal frame" in i.text]
    item, = [i for i in foundation_open_items(portals, MN_2020) if "Portal frame" in i.text]
    assert item.due == "Before the pour" and "two 1/2\" anchor bolts" in item.text
    marks = foundation_marks(portals)
    assert {marks.wall["W-GF-S1"], marks.wall["W-GF-S3"]} == set(re.findall(r"FW\d+", item.text))
    # The check says it before any sheet is printed.
    def bolts(model):
        return [f for f in braced_wall_panel_rules(check_context(model=model))
                if "anchor bolts" in f.message]
    asked = bolts(portals)
    assert len(asked) == 2 and {f.result for f in asked} == {Result.UNKNOWN}
    assert not bolts(starter_model)
