"""Framing plan builder — first plan-view joist rendering, real S-101.n (→ 20)."""

from __future__ import annotations

from pathlib import Path

import pytest

from typehaus.emit.draw.framingplan import build_framing_plan
from typehaus.emit.draw.scene import Hatch, Polyline, Text
from typehaus.resolve import resolve
from typehaus.source import load_plan


@pytest.fixture(scope="module")
def starter_model(starter_dir: Path):
    result = load_plan(starter_dir)
    model, findings = resolve(result.plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return model


def test_starter_wires_floor_system(starter_model):
    # houses/starter/plan/storeys/{main,upper}.py:FLOOR are wired to real FloorSystems.
    assert [f.tag for f in starter_model.floors] == ["FS-MAIN", "FS-UPPER"]


def test_catlin_second_floor_joist_count_matches_resolved(catlin_model_ro):
    """One sheet per STOREY, so the count is every deck on it — three, not one."""
    floors = [f for f in catlin_model_ro.floors if f.storey == "second"]
    assert len(floors) > 1, "the storey merge is only interesting on a multi-deck storey"
    scene = build_framing_plan(catlin_model_ro, "second")
    floor_uids = {floor.uid for floor in floors}
    joist_nodes = [n for n in scene.by_layer()["S-FRAM"]
                   if isinstance(n, Polyline) and n.uid in floor_uids]
    assert len(joist_nodes) == sum(len(floor.members) for floor in floors)


def test_framing_plan_ghosts_bearing_storey_and_fills_bearing_walls(catlin_model_ro):
    """Every bearing wall below is filled, whichever deck names it; the rest are outlined."""
    from shapely.geometry import Point, Polygon

    scene = build_framing_plan(catlin_model_ro, "second")
    layers = scene.by_layer()
    filled = [Polygon(n.boundary) for n in layers["S-WALL"] if isinstance(n, Hatch)]

    def bears(tag: str) -> bool:
        (x0, y0), (x1, y1) = catlin_model_ro.wall(tag).axis
        return any(shape.distance(Point((x0 + (x1 - x0) * t) / 0.0254,
                                        (y0 + (y1 - y0) * t) / 0.0254)) < 0.5
                   for shape in filled for t in (0.1, 0.3, 0.5, 0.7, 0.9))

    assert all(bears(tag) for tag in ("W-M-W2", "W-M-C2", "W-M-E1"))
    assert not bears("W-M-LS"), "a partition is an outline"
    assert any(isinstance(n, Polyline) for n in layers["S-WALL-CNTX"])


def test_framing_plan_has_span_callout(catlin_model_ro):
    scene = build_framing_plan(catlin_model_ro, "second")
    texts = [n.content for n in scene.nodes if isinstance(n, Text) and n.layer == "S-FRAM"]
    assert any("TJI 230" in t and "O.C." in t for t in texts)


def test_framing_plan_draws_stair_opening(catlin_model_ro):
    scene = build_framing_plan(catlin_model_ro, "second")
    layers = scene.by_layer()
    assert "S-FRAM-OPEN" in layers
    opening_tags = {n.tag for n in layers["S-FRAM-OPEN"] if isinstance(n, Polyline)}
    assert "FO-S-STAIR" in opening_tags


def test_every_floor_opening_marked_on_the_plan_is_set_out_in_the_table(catlin_model_ro):
    blocks: list = []
    scene = build_framing_plan(catlin_model_ro, "main", collect=blocks)
    rows = next(b for b in blocks if b.title == "FLOOR OPENINGS").rows
    words = " ".join([*(n.content for n in scene.nodes if isinstance(n, Text)),
                      *(r.text for r in scene.annotation_requests)]).split()
    assert {row[0] for row in rows} == {word for word in words if word.startswith("FO")}
    assert all("—" not in row[2:5] for row in rows)


def test_stair_opening_clips_joists_and_uses_declared_west_bearing(catlin_model_ro):
    floor = next(floor for floor in catlin_model_ro.floors if floor.tag == "FS-S-WEST")
    opening = catlin_model_ro.plan.by_tag("FO-S-STAIR")
    ys = [point.xy_m[1] for point in opening.outline]
    west_face = min(point.xy_m[0] for point in opening.outline)
    crossing_joists = [member for member in floor.members if member.category == "joist"
                       and min(ys) - 1e-9 <= member.p0[1] <= max(ys) + 1e-9]
    assert crossing_joists
    # The opening is drawn to the finished well, so the clip is W-M-STRW's stair-side face
    # (x=10'-3 1/8", its 1/2" MDO since 2026-10-23); joists resume at the centre bearing line. Nothing is emitted for the
    # 3 3/8" of deck between the well's east edge and that line — that is bearing seat.
    assert west_face / 0.3048 == pytest.approx(10 + 3.125 / 12)
    assert all(member.p1[0] <= west_face + 1e-9 or member.p0[0] >= 18 * 0.3048 - 1e-9
               for member in crossing_joists)
    headers = [member for member in floor.members if member.category == "header"
               and "FO-S-STAIR" in member.child_key]
    # Only the southern gap on the west edge is headed; the remaining edge bears on wall.
    (header,) = headers
    assert header.child_key == "header-FO-S-STAIR-0"
    # 9 1/4" since the 2026-10-21 bath 1 rework moved the L corner 1 1/2" north.
    assert header.length_m / 0.0254 == pytest.approx(9.25)


def test_framing_plan_scene_snapshot_is_deterministic(catlin_model_ro):
    a = build_framing_plan(catlin_model_ro, "second")
    b = build_framing_plan(catlin_model_ro, "second")
    assert a.to_json() == b.to_json()


def test_framing_plan_dxf_round_trips(catlin_model_ro, tmp_path: Path):
    import ezdxf

    from typehaus.emit.draw.dxf_writer import write_dxf

    scene = build_framing_plan(catlin_model_ro, "second")
    path = write_dxf(scene, tmp_path / "framing.dxf")
    doc = ezdxf.readfile(path)
    assert doc.units == 1
    names = {layer.dxf.name for layer in doc.layers}
    assert {"S-FRAM", "S-WALL", "S-WALL-CNTX"} <= names


# --- one sheet per storey -----------------------------------------------------


def test_marks_are_unique_across_a_multi_deck_storey(catlin_model_ro):
    """The merge is only honest if the marks are: decks share a joist mark only when the
    joists are alike in size and spacing."""
    from typehaus.emit.draw.framing_levels import (
        framed_levels,
        joist_spacing_in,
        scheduled_members,
    )

    levels = framed_levels(catlin_model_ro, "main")
    assert len(levels) > 1
    marks = levels[0].marks
    assert all(level.marks is marks for level in levels), "one shared table"
    members = {(marks[f"{level.floor.tag}/joist/{joist.profile}"], joist.profile,
                joist_spacing_in(level.system))
               for level in levels for joist in scheduled_members(level, "joist")}
    assert len(members) == len({mark for mark, *_spec in members}) > 1


def test_a_beam_two_decks_share_gets_one_mark(catlin_model_ro):
    """Beams are keyed on globally unique element tags, so numbering them in one pass over
    the storey's decks makes a shared beam one mark for free."""
    from typehaus.emit.draw.framing_levels import framed_levels
    from typehaus.emit.draw.framing_schedule import build_storey_framing_schedules

    levels = framed_levels(catlin_model_ro, "second")
    shared = [beam.tag for level in levels for beam, _span in level.beams]
    assert len(shared) > len(set(shared)), "catlin's second storey shares a beam"
    table = next(t for t in build_storey_framing_schedules(catlin_model_ro, levels)
                 if t.title.startswith("BEAM AND POST"))
    beams = [row for row in table.rows if row[0].startswith("BM")]
    assert len(beams) == len(set(shared)), "a shared beam is scheduled once"
    marks = [row[0] for row in table.rows]
    assert len(marks) == len(set(marks))


def test_walls_below_are_drawn_once_not_once_per_deck(catlin_model_ro):
    """Six coincident copies of one wall is not a heavier line — it is a broken DXF."""
    layers = build_framing_plan(catlin_model_ro, "main").by_layer()
    for layer in ("S-WALL", "S-WALL-CNTX"):
        drawn = [n.points for n in layers[layer] if isinstance(n, Polyline)]
        assert drawn and len(drawn) == len(set(drawn)), layer


def test_locating_ties_to_an_overall_that_leaves_the_veneer_out(catlin_model_ro):
    """D1-105/D1-108: S-101.1's N-S LOCATING runs through both overall faces, and the
    overall is the basement's face, not W-B-BRICK's (it read 36'-9 5/8")."""
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.scene import ArchDimension

    sheet = model_at_level(catlin_model_ro, "main")
    dims = [n for n in build_framing_plan(sheet, "main").nodes
            if isinstance(n, ArchDimension) and abs(n.p1[1] - n.p0[1]) > abs(n.p1[0] - n.p0[0])]
    overall = [n for n in dims if n.ends[0].name.startswith("O/A")]
    assert len(overall) == 1
    lo, hi = sorted((overall[0].p0[1], overall[0].p1[1]))
    assert hi - lo == pytest.approx(432.0, abs=1e-6)
    stations = {round(v, 4) for n in dims if n.ends[0].name.startswith("LOC")
                for v in (n.p0[1], n.p1[1])}
    assert {round(lo, 4), round(hi, 4)} <= stations
