"""S-103 and IRC R602.10 — braced wall lines, the panels on them, and what they owe.

MNSPECT's most-cited residential omission, and this set had none. The spike result that
shaped the module is asserted here so it cannot be lost: **the lines are derivable and the
panels are not**. What changed on 2026-09-22 is that the panels are now AUTHORED
(``BracedWallPanel``) rather than absent — so the contract that used to be "UNKNOWN, always"
is now "UNKNOWN wherever a braced line carries no panel", which is the same rule with
something to compare against.
"""

from __future__ import annotations

import re
from copy import copy
from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.registry import CheckContext, Preferences
from typehaus.checks.structural.braced_wall import (
    braced_wall_line_spacing,
    braced_wall_panels,
)
from typehaus.checks.structural.braced_wall_panels import braced_wall_panel_rules
from typehaus.checks.structural.bracing_eval import braced_storeys, evaluate_storey, story_location
from typehaus.checks.structural.bracing_tables import (
    MAX_LINE_SPACING_FT,
    STORY_FIRST_OF_THREE,
    STORY_FIRST_OF_TWO,
    STORY_TOP,
)
from typehaus.emit.draw.braced_wall_linework import BWL_LAYER
from typehaus.emit.draw.braced_wall_marks import line_marks
from typehaus.emit.draw.bracedwallplan import build_braced_wall_plan, has_braced_wall_content
from typehaus.emit.draw.scene import Polyline, Text
from typehaus.findings import Result
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.model.braced_wall import BracedWallPanel
from typehaus.quantities import inch
from typehaus.resolve.braced_walls import (
    KIND_BRACED,
    KIND_ENGINEERED,
    KIND_GABLE_END,
    KIND_INFILL,
    KIND_INTERIOR,
    KIND_PLATE,
    METHOD_UNRATED,
    METHOD_WSP,
    _is_envelope,
    _method,
    braced_wall_lines,
    is_service_penetration,
    resolved_braced_wall_panels,
)


def _ctx(model):
    return CheckContext(plan=model.plan, model=model, preferences=Preferences(),
                        profile=MN_2020)


# --- the six structural facts, kept -----------------------------------------------------

def test_structural_role_is_not_the_input_and_never_was(catlin_model_ro):
    roles = {getattr(wall, "structural_role", None) for wall in catlin_model_ro.walls}
    assert roles == {None}


def test_each_framed_storey_gets_its_four_perimeter_lines(catlin_model_ro):
    for storey in ("main", "second", "attic"):
        lines = braced_wall_lines(catlin_model_ro, storey)
        assert len(lines) == 4, f"{storey}: {[line.tag for line in lines]}"
        assert {line.direction for line in lines} == {"x", "y"}
        assert all(abs(line.length_ft - 36.0) < 0.5 for line in lines)
    # The garage carries its OWN four and nothing else; `W-BW-SCREEN` is the north entry
    # canopy's shear panel and belongs to another structure four feet away.
    garage = braced_wall_lines(catlin_model_ro, "garage")
    assert len(garage) == 4, [line.tag for line in garage]
    assert all(abs(line.length_ft - 24.0) < 0.5 for line in garage)
    assert not [line for line in garage if "W-BW-SCREEN" in line.wall_tags]

    entry = braced_wall_lines(catlin_model_ro, "entry-low")
    assert [line.wall_tags for line in entry] == [("W-BW-SCREEN",)]


def test_a_poured_wall_is_not_a_braced_wall_line(catlin_model_ro):
    basement = braced_wall_lines(catlin_model_ro, "basement")
    assert len(basement) < 8, [line.tag for line in basement]
    assert not [line for line in basement if "SG" in line.tag], \
        "the sunken garden's retaining walls are not braced wall lines"


def test_the_method_follows_the_sheathing(catlin_model_ro):
    main = {line.tag: line.method for line in braced_wall_lines(catlin_model_ro, "main")}
    assert set(main.values()) == {METHOD_WSP}
    attic = {line.tag: line.method for line in braced_wall_lines(catlin_model_ro, "attic")}
    assert METHOD_UNRATED in attic.values()


def test_a_sheet_exists_for_every_level_that_has_lines(catlin_model_ro, catlin_sheet_index):
    from typehaus.emit.draw.datum import model_at_level

    levels = [primary.tag for primary, _here in catlin_model_ro.plan.levels()
              if has_braced_wall_content(model_at_level(catlin_model_ro, primary.tag),
                                         primary.tag)]
    numbers = [s.number for s in catlin_sheet_index() if s.number.startswith("S-103")]
    assert len(numbers) == len(levels) > 0


def test_line_spacing_passes_and_names_the_clause(catlin_model_ro):
    findings = braced_wall_line_spacing(_ctx(catlin_model_ro))
    assert len(findings) == 1
    assert findings[0].result is Result.PASS
    assert findings[0].code_ref == "IRC R602.10.1.3"
    assert f"{MAX_LINE_SPACING_FT:.0f}'" in findings[0].message


# --- the kinds, which are what decides who owes a length --------------------------------

def test_a_line_is_classified_by_what_it_is_measured_to_be(catlin_model_ro):
    kinds = {(line.storey, line.tag): line.kind
             for storey in ("basement", "main", "attic", "entry-low")
             for line in braced_wall_lines(catlin_model_ro, storey)}
    assert kinds[("attic", "BWL-W-A-E1")] == KIND_PLATE
    assert kinds[("attic", "BWL-W-A-N1")] == KIND_GABLE_END
    assert kinds[("basement", "BWL-W-B-SA-N")] == KIND_INTERIOR
    assert kinds[("entry-low", "BWL-W-BW-SCREEN")] == KIND_ENGINEERED
    assert kinds[("main", "BWL-W-A-E1")] == KIND_BRACED


def test_a_line_is_infill_only_between_walls_as_high_as_it_is(catlin_model_ro):
    """A framed line on stem walls is braced by nothing but its own panels."""
    model = catlin_model_ro
    foot = model.wall("W-B-S2-FR").z0_m
    stems = [replace(w, z1_m=min(w.z1_m, foot)) if w.is_foundation else w for w in model.walls]
    for walls, kind in ((model.walls, KIND_INFILL), (type(model.walls)(stems), KIND_BRACED)):
        line = next(line for line in braced_wall_lines(replace(model, walls=walls), "basement")
                    if "W-B-S2-FR" in line.wall_tags)
        assert line.kind == kind


def test_the_engineered_screen_flips_back_if_its_shear_panel_goes(catlin_model):
    """The marker is `Wall.shear_panel` and nothing else — remove it and the line is an
    ordinary braced wall line again, which is what keeps this out of a second vocabulary."""
    wall = catlin_model.plan.by_tag("W-BW-SCREEN")
    assert wall.shear_panel is not None
    stripped = wall.model_copy(update={"shear_panel": None})
    plan = catlin_model.plan.with_elements(
        "entry-low", [stripped if e is wall else e
                      for e in catlin_model.plan.storey_elements("entry-low")])
    catlin_model.plan = plan
    line = braced_wall_lines(catlin_model, "entry-low")[0]
    assert line.kind == KIND_BRACED


def test_a_habitable_attic_is_not_a_story_and_the_count_says_so(catlin_model_ro):
    """IRC R325.6 in the model's own terms: the attic carries no `braced` line (its east and
    west sides are rafter plates), so it never enters the story count."""
    assert braced_storeys(catlin_model_ro, "house") == ["main", "second"]
    assert story_location(catlin_model_ro, "main")[0] == STORY_FIRST_OF_TWO
    assert story_location(catlin_model_ro, "second")[0] == STORY_TOP
    assert story_location(catlin_model_ro, "attic")[0] is None
    assert story_location(catlin_model_ro, "basement")[0] is None
    row, words = story_location(catlin_model_ro, "main")
    assert "2 story" in words and "main, second" in words


def test_the_attic_is_graded_against_r325_6_not_assumed(catlin_model):
    """R325.6's four conditions hold at catlin (the reading is printed on every line); an
    attic deck hanging past the storey below fails condition 4 and the attic is a story."""
    import dataclasses

    from typehaus.checks.structural.habitable_attic import attic_reading

    reading = attic_reading(catlin_model, "attic")
    assert [c.number for c in reading.conditions] == [1, 2, 3, 4]
    assert not reading.is_story, reading.describe()
    first = evaluate_storey(catlin_model, "main")[0]
    assert any("counting the attic as a story is NOT taken" in n for n in first.not_taken)
    index = next(i for i, f in enumerate(catlin_model.floors) if f.storey == "attic")
    deck = catlin_model.floors[index]
    wide = tuple((x + (1.0 if x > 5 else 0.0), y) for x, y in deck.deck_outline)
    catlin_model.floors[index] = dataclasses.replace(deck, deck_outline=wide)
    assert not attic_reading(catlin_model, "attic").conditions[3].holds
    assert braced_storeys(catlin_model, "house") == ["main", "second", "attic"]
    assert story_location(catlin_model, "main")[0] == STORY_FIRST_OF_THREE


# --- the panels -------------------------------------------------------------------------

def test_every_braced_line_on_the_house_and_garage_passes(catlin_model_ro):
    findings = braced_wall_panels(_ctx(catlin_model_ro))
    graded = [f for f in findings if f.result is Result.PASS]
    lines = {(storey, panel.line_tag)
             for storey in ("main", "second", "garage")
             for panel in resolved_braced_wall_panels(catlin_model_ro, storey)[0]}
    assert lines and len(graded) == len(lines), [f.message[:60] for f in findings]
    assert not [f for f in findings if f.result in (Result.FAIL, Result.UNKNOWN)]
    assert braced_wall_panel_rules(_ctx(catlin_model_ro))[0].result is not Result.FAIL


def test_the_garage_door_piers_need_no_portal_frame(catlin_model_ro):
    """48" of pier against Table R602.10.5's CS-WSP row at an 84" adjacent opening — the
    graded fact `OVERHEAD_DOOR_OFFSET` now is."""
    panels, _ = resolved_braced_wall_panels(catlin_model_ro, "garage")
    piers = [p for p in panels if p.line_tag == "BWL-W-G-N"]
    assert len(piers) == 2
    assert all(abs(p.length_in - 48.0) < 0.1 for p in piers)
    assert all(p.adjacent_opening_height_in == pytest.approx(84.0, abs=0.1) for p in piers)
    evaluation = next(e for e in evaluate_storey(catlin_model_ro, "garage")
                      if e.line.tag == "BWL-W-G-N")
    assert all(g.contributes_in > 0 for g in evaluation.panels)
    assert evaluation.ok


def test_the_ne_corner_carries_its_two_main_floor_devices(catlin_model_ro):
    """Owner's option (c): both main lines at that corner end in a 17" sliver, so the panel
    nearest the corner takes an 800-lb hold-down. The second floor's pair went with
    WIN-S-BED3-N (2026-11-16): both upper lines run sheathed into the corner."""
    refs = {ref for storey in ("main", "second")
            for panel in resolved_braced_wall_panels(catlin_model_ro, storey)[0]
            for ref in panel.hold_down_refs}
    assert refs == {"CN-M-BWHD-NE-E", "CN-M-BWHD-NE-N"}
    for ref in refs:
        assert catlin_model_ro.plan.by_tag(ref) is not None


def test_a_sub_minimum_run_contributes_nothing_and_says_so(catlin_model_ro):
    """Main E1's 17" end sliver is not authored at all; this is the same rule from the
    other side — a panel SHORTER than Table R602.10.5's row buys zero feet."""
    from typehaus.checks.structural.bracing_eval import _grade_panel

    panels, _ = resolved_braced_wall_panels(catlin_model_ro, "main")
    panel = next(p for p in panels if p.line_tag == "BWL-W-A-E1")
    short = panel.__class__(**{**panel.__dict__, "u1_m": panel.u0_m + inch(20).meters})
    grade = _grade_panel(short, 108.0)
    assert grade.contributes_in == 0.0
    assert "minimum" in grade.reason


def test_a_nine_inch_service_penetration_does_not_split_a_panel(catlin_model_ro):
    """AO-M-ERV-OA sits inside BWP-M-N3B-0000 and the panel is whole across it. No code
    section states the 24" x 24" threshold — it is this engine's, and it is stated."""
    port = next(o for o in catlin_model_ro.openings if o.tag == "AO-M-ERV-OA")
    assert is_service_penetration(port)
    panels, _ = resolved_braced_wall_panels(catlin_model_ro, "main")
    panel = next(p for p in panels if "BWP-M-N3B-0000" in p.tags)
    assert panel.contains_opening == ()
    # 75 5/8" since D-M-ENTRY's derived RO took 2 3/8" of BWP-M-N3-0042 (2026-10-29).
    assert panel.length_in == pytest.approx(75.625, abs=0.1)


def test_a_panel_across_a_window_is_reported(catlin_model):
    """R602.10.2: a panel is a FULL-HEIGHT section of wall."""
    panel = BracedWallPanel(uid="TESTBWP001", tag="BWP-TEST-BAD", wall_ref="W-M-E1",
                            start=inch(0.0), width=inch(120.0))
    catlin_model.plan = catlin_model.plan.with_elements(
        "main", [*catlin_model.plan.storey_elements("main"), panel])
    findings = braced_wall_panel_rules(_ctx(catlin_model))
    bad = [f for f in findings if "BWP-TEST-BAD" in f.element_tags]
    assert bad and any("FULL-HEIGHT" in f.message for f in bad)


def test_an_unrated_device_is_named_and_refused(catlin_model):
    """A hold-down whose part publishes no allowable is not a hold-down for R602.10.7."""
    from typehaus import pt
    from typehaus.checks.structural.braced_wall_panels import _hold_down
    from typehaus.model.enums import ConnectorKind
    from typehaus.model.structure import Connector

    device = Connector(uid="TESTHD0001", tag="CN-TEST-UNRATED", kind=ConnectorKind.HOLD_DOWN,
                       position=pt(inch(0.0), inch(0.0)), size="STHD")  # family, no row
    catlin_model.plan = catlin_model.plan.with_elements(
        "main", [*catlin_model.plan.storey_elements("main"), device])

    class _Panel:
        hold_down_refs = ("CN-TEST-UNRATED",)

    ok, sentence = _hold_down(catlin_model, _Panel())
    assert not ok
    assert "no allowable tension" in sentence


def test_a_braced_line_with_no_panel_is_still_unknown(catlin_model):
    """The old contract, kept: decision #32, a rule that cannot evaluate never passes.

    Do NOT close it by deriving panels from the sheathed length of a line. Sheathing a wall
    is not bracing it, and counting sheathed feet would report PASS on a house with no
    hold-downs in it.
    """
    keep = [e for e in catlin_model.plan.storey_elements("garage")
            if not isinstance(e, BracedWallPanel)]
    catlin_model.plan = catlin_model.plan.with_elements("garage", keep)
    findings = [f for f in braced_wall_panels(_ctx(catlin_model))
                if f.message.startswith("UNKNOWN") and "garage" in f.message]
    assert len(findings) == 4
    assert all("no braced wall PANEL is modelled" in f.message for f in findings)
    assert all("BracedWallPanel" in (f.fix_hint or "") for f in findings)


def test_a_building_with_no_framed_envelope_earns_not_applicable(catlin_model_ro):
    stripped = copy(catlin_model_ro)
    stripped.walls = []
    findings = braced_wall_panels(_ctx(stripped))
    assert len(findings) == 1
    assert findings[0].result is Result.NOT_APPLICABLE


def test_the_basement_south_line_prints_the_other_reading(catlin_model_ro):
    """Decision #17/#79: framed infill in an R404 box is N/A, and the finding argues it."""
    finding = next(f for f in braced_wall_panels(_ctx(catlin_model_ro))
                   if "BWL-W-A-S1" in f.element_tags and "basement" in f.message)
    assert finding.result is Result.NOT_APPLICABLE
    assert "R404" in finding.message
    assert "the other reading" in finding.message or "read the other way" in finding.message


# --- the sheet ---------------------------------------------------------------------------

def _sheet(model, storey):
    """The scene and its schedule blocks by title."""
    blocks = []
    scene = build_braced_wall_plan(model, storey, collect=blocks)
    return scene, {block.title: block for block in blocks}


def _drawn(scene):
    return [n.content for n in scene.nodes if isinstance(n, Text)]


def test_the_sheet_draws_the_panels_and_the_rows_it_read(catlin_model_ro):
    scene, blocks = _sheet(catlin_model_ro, "main")
    drawn = _drawn(scene)
    panels = [row[0] for row in blocks["BRACED WALL PANEL SCHEDULE"].rows]
    holds = [row[0] for row in blocks["HOLD-DOWN SCHEDULE"].rows]
    assert panels and holds
    assert all(drawn.count(mark) == 1 for mark in panels + holds)
    assert "R602.10.8" in repr(blocks["BRACED WALL NOTES"]), "the conditions the PASS rests on"
    assert [n for n in scene.nodes if isinstance(n, Polyline) and n.layer == BWL_LAYER]
    said = repr(blocks) + " ".join(drawn)
    assert not re.search(r"BWL-|BWP-|CN-M-|not modelled", said), "model ids stay off the sheet"


def test_every_printed_number_is_the_checks_own(catlin_model_ro):
    """The garage shares the main level's sheet and not its story stack."""
    marks = line_marks(catlin_model_ro)
    graded = 0
    for primary, here in catlin_model_ro.plan.levels():
        if not has_braced_wall_content(catlin_model_ro, primary.tag):
            continue
        evaluations = {marks[storey.tag, e.line.tag]: e for storey in here
                       for e in evaluate_storey(catlin_model_ro, storey.tag)}
        graded += len(evaluations)
        _scene, blocks = _sheet(catlin_model_ro, primary.tag)
        if not evaluations:
            assert "BRACED WALL LINE SCHEDULE" not in blocks
            assert "designated" not in repr(blocks)
            continue
        table = blocks["BRACED WALL LINE SCHEDULE"]
        printed = {row[0]: dict(zip(table.columns, row, strict=True)) for row in table.rows}
        assert set(printed) == set(evaluations)
        for mark, e in evaluations.items():
            assert printed[mark]["REQUIRED"] == f"{e.required_ft:.2f}'"
            assert printed[mark]["PROVIDED"] == f"{e.provided_ft:.2f}'"
            assert printed[mark]["RESULT"] == "Meets"
        table = blocks["REQUIRED LENGTH, FACTOR BY FACTOR"]
        seen = []
        for row in table.rows:
            factors = [float(m) for cell in row for m in re.findall(r"× ([\d.]+)", cell)]
            base = float(row[table.columns.index("BASE")].rstrip("'"))
            for mark in row[0].split(", "):
                seen.append(mark)
                e = evaluations[mark]
                assert row[-1] == f"{e.required_ft:.2f}'"
                product = base
                for factor in factors:
                    product *= factor
                assert product == pytest.approx(e.required_ft, abs=0.01)
        assert sorted(seen) == sorted(evaluations)
        table = blocks["BRACED WALL PANEL SCHEDULE"]
        counts = table.columns.index("COUNTS")
        for mark, e in evaluations.items():
            total = sum(float(row[counts].rstrip("'")) for row in table.rows
                        if row[0].split(".")[0] == mark)
            assert total == pytest.approx(e.provided_ft, abs=0.05)
    assert graded == 12


def _storey_edit(model, storey, tag, **update):
    model.plan = model.plan.with_elements(storey, [
        e.model_copy(update=update) if e.tag == tag else e
        for e in model.plan.storey_elements(storey)])


def _rows(model, storey, title):
    table = _sheet(model, storey)[1][title]
    return [dict(zip(table.columns, row, strict=True)) for row in table.rows]


def test_enough_length_without_an_end_condition_does_not_meet(catlin_model_ro):
    """The result is the checks' whole verdict, not R602.10.3's length alone."""
    from typehaus.emit.draw.braced_wall_marks import hold_downs, sheet_lines
    from typehaus.emit.draw.braced_wall_schedule import _feet, _places, line_result

    catlin_model = copy(catlin_model_ro)
    held = next(s for s in sheet_lines(catlin_model, "main")
                if any(end.condition in (2, 5) for end in s.ends))
    assert held.evaluation.ok and line_result(held) == "Meets"
    device = next(end.device for end in held.ends if end.device)
    _storey_edit(catlin_model, next(tag for tag, els in catlin_model.plan.elements.items()
                                    if any(e.tag == device for e in els)), device, size="STHD")
    lines = sheet_lines(catlin_model, "main")
    after = next(s for s in lines if s.mark == held.mark)
    assert after.evaluation.ok, "the length still stands"
    assert line_result(after) == "FAILS: end condition"
    row = next(r for r in _rows(catlin_model, "main", "BRACED WALL LINE SCHEDULE")
               if r["LINE"] == held.mark)
    assert row["RESULT"] == "FAILS: end condition"
    hold = next(h for h in hold_downs(catlin_model, "main", lines) if h.tag == device)
    assert not hold.panel and hold.uncounted == "tension not published"
    # Nothing to compare against is not a failure, and not a pass.
    bare = replace(after, evaluation=replace(after.evaluation, panels=()), findings=())
    assert line_result(bare).startswith("Not evaluated")
    # A hair short prints more decimals than the two that would read as equal.
    e = after.evaluation
    base = replace(e.base, value=e.base.value * (e.provided_ft + 0.001) / e.required_ft)
    short = replace(after, evaluation=replace(e, base=base), findings=())
    places = _places(short.evaluation)
    assert line_result(short) == "FAILS: length" and places > 2
    assert _feet(short.evaluation.required_ft, places) != _feet(e.provided_ft, places)


def test_a_hold_down_with_no_position_is_still_scheduled(catlin_model_ro):
    from typehaus.emit.draw.braced_wall_marks import hold_downs, sheet_lines

    catlin_model = copy(catlin_model_ro)
    lines = sheet_lines(catlin_model, "main")
    before = hold_downs(catlin_model, "main", lines)
    credited = next(h for h in before if h.panel)
    owner = next(tag for tag, els in catlin_model.plan.elements.items()
                 if any(e.tag == credited.tag for e in els))
    _storey_edit(catlin_model, owner, credited.tag, position=None)
    catlin_model.embedded_straps = [s for s in catlin_model.embedded_straps
                                    if s.tag != credited.tag]
    rows = _rows(catlin_model, "main", "HOLD-DOWN SCHEDULE")
    assert len(rows) == len(before)
    assert rows[-1]["FROM END OF LINE"] == "Location not given"
    assert rows[-1]["FOR"] == f"End of panel {credited.panel}"


def test_a_line_keeps_its_mark_on_every_floor(catlin_model_ro):
    marks = line_marks(catlin_model_ro)
    main, second = ({m for (tag, _line), m in marks.items() if tag == storey}
                    for storey in ("main", "second"))
    assert second <= main


def test_the_sheet_labels_a_line_that_owes_no_length(catlin_model_ro):
    said = repr(_sheet(catlin_model_ro, "attic")[1]["LINES WITH NO REQUIRED PANEL LENGTH"])
    assert "Gable end" in said
    assert "Rafter plate" in said


def test_a_shear_panel_schedule_must_name_a_nailed_sheathing_layer(catlin_model_ro):
    """`ShearPanelSpec.sheathing_layer` is the drift guard for a re-layered assembly."""
    from typehaus.checks.integrity.shear_panel_layer import shear_panel_layer

    plan = catlin_model_ro.plan
    assert shear_panel_layer(_ctx(catlin_model_ro))[0].result is Result.PASS
    wall = plan.by_tag("W-BW-SCREEN")
    drifted = wall.model_copy(update={"shear_panel": wall.shear_panel.model_copy(
        update={"sheathing_layer": "mdo-in-1"})})
    moved = plan.with_elements("entry-low", [drifted if e is wall else e
                                             for e in plan.storey_elements("entry-low")])
    finding = shear_panel_layer(CheckContext(plan=moved, model=catlin_model_ro,
                                             preferences=Preferences(), profile=MN_2020))[0]
    assert finding.result is Result.FAIL and "not a SHEATHING layer" in finding.message


def test_foam_backed_panels_take_their_own_nailing(starter_dir):
    """ESR-3373 Table 1, R-3 (method WSP only): 4"/12", never Table R602.3(3)'s 6"/12"."""
    from typehaus.checks.structural._r602_sheathing_nailing import REPORT, TABLE, panel_nailing
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    starter_model = resolve(load_plan(starter_dir).plan)[0]
    found = {(n.foam_in > 0, n.source, n.edge_in, n.field_in) for wall in starter_model.walls
             if (n := panel_nailing(starter_model, wall, "WSP")) is not None and n.source}
    assert (True, REPORT, 4.0, 12.0) in found
    assert all(source == REPORT for foam, source, *_oc in found if foam)
    assert all(source == TABLE for foam, source, *_oc in found if not foam)


def test_only_a_whole_tag_token_marks_an_assembly_interior() -> None:
    def envelope(tag):
        return _is_envelope(SimpleNamespace(assembly=tag))

    assert envelope("EXT_2X6_PAINTED") and envelope("EXT-JOINT-2X6")
    assert not envelope("INT_2X6_BRG") and not envelope("FOUNDATION_WALL_8_INT")
    assert not envelope("PARTITION_2X4") and not envelope("")


def test_a_house_local_structural_panel_rates_its_wall() -> None:
    from typehaus.model import Library, Material

    library = Library(materials=(
        Material(tag="osb-7-16", name="OSB", structural_panel=True),
        Material(tag="fibreboard", name="Fibreboard")))

    def method(*refs):
        return _method(library, [SimpleNamespace(layers=[
            SimpleNamespace(material_ref=ref, function="sheathing") for ref in refs])])

    assert method("osb-7-16") == METHOD_WSP
    assert method("osb-7-16", "fibreboard") == METHOD_UNRATED
    assert method("not-in-library") == METHOD_UNRATED


@pytest.mark.parametrize("category", ["C", "D1", None])
def test_wind_alone_passes_no_bracing_above_seismic_category_b(catlin_model_ro, category):
    ctx = _ctx(catlin_model_ro)
    stated = {rule: rule(ctx) for rule in (
        braced_wall_line_spacing, braced_wall_panels, braced_wall_panel_rules)}
    assert all(any(f.result is Result.PASS for f in found) for found in stated.values())
    ctx.profile = replace(MN_2020, seismic_design_category=category)
    for rule, before in stated.items():
        after = rule(ctx)
        assert Result.PASS not in {f.result for f in after}
        assert any(f.result is Result.UNKNOWN and "on wind alone" in f.message for f in after)
        assert len(after) == len(before)
    unread = "category C from the seismic tables" if category == "C" else "R602.10.3(3) and (4)"
    assert any(unread in f.message for f in braced_wall_panels(ctx))
    ctx.profile = replace(MN_2020, seismic_design_category="B")
    assert [f.message for f in braced_wall_panels(ctx)] == [
        f.message for f in stated[braced_wall_panels]]


def test_a_line_short_for_wind_fails_in_every_seismic_category(catlin_model_ro):
    """The check, S-103, the framer's handoff and the surplus reader say one thing."""
    from typehaus.checks.structural.bracing_surplus import surplus_reader
    from typehaus.schedule.handoff import braced_walls

    model, line = copy(catlin_model_ro), "BWL-W-A-E1"
    _keep, *cut = [p for p in resolved_braced_wall_panels(model, "main")[0] if p.line_tag == line]
    others = {t for p in cut for t in p.tags}
    model.plan = model.plan.with_elements(
        "main", [e for e in model.plan.storey_elements("main") if e.tag not in others])
    in_d1 = replace(MN_2020, seismic_design_category="D1")
    ctx = _ctx(model)
    ctx.profile = in_d1
    main = {f.element_tags[0]: f for f in braced_wall_panels(ctx) if "main:" in f.message}
    assert main[line].result is Result.FAIL and "for wind alone" in main[line].message
    assert {f.result for tag, f in main.items() if tag != line} == {Result.UNKNOWN}

    blocks = []
    build_braced_wall_plan(model, "main", collect=blocks, profile=in_d1)
    rows = next(b.rows for b in blocks if b.title == "BRACED WALL LINE SCHEDULE")
    assert sum("FAILS: length" in row[7] for row in rows) == 1
    assert sum(row[5] == "Open" for row in rows) == len(rows) - 1
    told = str(blocks)
    assert "the required length shown is for wind alone" in told
    assert "the required length is not determined" in told

    label = next(i.label for i in braced_walls(model, in_d1) if i.id == "braced_walls:main")
    assert "required length not determined" in label and "short for wind alone" in label
    assert "provided against" not in next(
        i.label for i in braced_walls(catlin_model_ro, in_d1) if i.id == "braced_walls:main")

    read = surplus_reader(model, "D1")
    walls = {ln.tag: ln.wall_tags[0] for ln in braced_wall_lines(model, "main")}
    _tag, provided, required = read(walls[line])
    assert provided < required
    assert read(walls["BWL-W-A-N1"]) is None


def test_a_house_local_panel_takes_the_span_rated_nail_row():
    from typehaus.checks.structural._r602_sheathing_nailing import _span_rated_panel
    from typehaus.model import Material

    assert _span_rated_panel(Material(tag="my-osb", name="OSB", structural_panel=True))
    assert not _span_rated_panel(Material(tag="t111", name="Siding", structural_panel=True,
                                          siding_panel=True))
    assert not _span_rated_panel(None)
