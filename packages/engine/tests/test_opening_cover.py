"""An opening's schedule row and the enlarged detail it cites give one frame depth."""

from __future__ import annotations

from types import SimpleNamespace as NS

from typehaus.emit.draw.callouts import detail_sheets, detail_view_id
from typehaus.emit.draw.detail_components.opening_cover import cover_faults, frame_depth_text
from typehaus.emit.draw.detail_sheet import _build, _grid
from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.scene import Text
from typehaus.emit.draw.schedules import opening_facts
from typehaus.emit.draw.view_index import view_index


def test_every_row_finds_its_own_frame_depth_at_the_detail_it_cites(catlin_model_ro):
    model = catlin_model_ro
    items = [NS(id=detail_view_id(detail), bubble="1", detail=detail)
             for _number, detail in detail_sheets(model) if getattr(detail, "part", None)]
    size = ARCH_D
    scenes = {view_index(model).cite(item.id): (item, scene) for item in items
              for scene, _rect in _build(model, [item], _grid(size)[1], size)}
    marks, refs = opening_type_marks(model), opening_facts.detail_refs(model)
    asked = 0
    for opening in model.openings:
        ref = refs.get(opening.tag)
        for cited in {ref.head, ref.sill} & set(scenes) if ref and marks.get(opening.tag) else ():
            lines = [n.content for n in scenes[cited][1].nodes if isinstance(n, Text)]
            depth = frame_depth_text(model, opening) or "Not stated"
            row, = [ln for ln in lines if ln.startswith(f"{depth}: ")]
            assert marks[opening.tag] in row.partition(": ")[2].split(", ")
            asked += 1
    assert asked > 60
    assert not any(cover_faults(model, item.detail, scene) for item, scene in scenes.values())
    # A detail lettered with another unit's depth is reported.
    item, scene = next(iter(scenes.values()))
    wrong = scene.model_copy(update={"nodes": tuple(
        n.model_copy(update={"content": "9 9/16\"" + n.content[n.content.index(":"):]})
        if isinstance(n, Text) and '": ' in n.content else n for n in scene.nodes)})
    assert cover_faults(model, item.detail, wrong)


def test_rows_alike_take_a_place_along_the_facade(monkeypatch):
    at = {"a": (0.0, 1.0), "b": (0.0, 9.0), "c": (0.1, 4.0), "d": (4.0, 0.0)}
    monkeypatch.setattr(opening_facts, "opening_center", lambda _wall, o: at[o.tag])
    monkeypatch.setattr(opening_facts, "facade",
                        lambda _model, o: "South" if o.tag == "d" else "West")
    model = NS(wall=lambda ref: ref, plan=NS(project=NS(site=None)))
    pairs = [(NS(tag=t, host_wall="w", sill_m=0.0), ("W1", "BED", hinge))
             for t, hinge in (("a", "L"), ("b", "R"), ("c", "L"), ("d", "L"))]
    rows = opening_facts.located(model, pairs, alike=2, column=1, noun="unit")
    assert [row for _o, row in rows] == [
        ("W1", "BED, west wall, north unit", "R"), ("W1", "BED, west wall, middle unit", "L"),
        ("W1", "BED, west wall, south unit", "L"), ("W1", "BED, south wall", "L")]
