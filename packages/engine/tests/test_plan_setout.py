"""Bath setout strings (I2-005/006) and the A-607 casework rows (I1-106), off the model."""

from __future__ import annotations

import math


def test_a_floor_wc_gets_its_rough_in_and_side_clearances(catlin_model_ro):
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.plan_setout import setout_nodes

    nodes = setout_nodes(model_at_level(catlin_model_ro, "basement"), ("RM-B-BATH",))
    length = {n.ends[0].name[:-2]: math.dist(n.p0, n.p1) for n in nodes}
    # TOTO Drake: 12" rough-in to the finish wall, and UPC 402.5's 15" each side.
    assert abs(length["FX-B-BATH-WC-back"] - 12.0) < 0.25
    beside = [v for k, v in length.items() if k.startswith("FX-B-BATH-WC-beside")]
    assert beside and min(beside) >= 15.0 - 1e-6   # the pan, exactly 15" west
    assert "FX-B-BATH-WC-side" in length           # and the flange off a finished wall
    assert any(n.text.endswith("CLR") for n in nodes if n.ends[0].name.startswith(
        "FX-B-BATH-WC-front"))


def test_a_drain_is_the_authored_point_then_the_port_then_an_open_item(catlin_model_ro):
    from types import SimpleNamespace

    from typehaus.emit.draw.plan_setout import drains, open_setouts, setout_nodes
    from typehaus.library.placeables import LAVATORY, TOILET, TUB

    room = SimpleNamespace(tag="R", storey="S", clear_face=((0, 0), (3, 0), (3, 3), (0, 3)))
    half = [v.meters / 2 for v in TOILET.footprint]
    ring = [(1 + a * half[0], 3 - half[1] + b * half[1])
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    item = SimpleNamespace(tag="W", kind="Fixture", type_ref=TOILET.tag, room="R",
                           footprint=ring, position=(1.0, 3 - half[1]), rotation_degrees=0.0,
                           storey="S", z_m=0.0, body_z0_m=0.0, body_z1_m=0.7)

    def house(kind, authored=None):
        element = SimpleNamespace(tag="W", type_ref=kind.tag, drain_position=authored)
        placed = SimpleNamespace(**{**vars(item), "type_ref": kind.tag})
        library = SimpleNamespace(fixture_types=(kind,))
        plan = SimpleNamespace(
            library=library, by_tag=lambda _tag: element, storeys=(),
            elements_of_kind=lambda _kind: (SimpleNamespace(tag="R", name="Bath 1"),))
        return SimpleNamespace(plan=plan, rooms=(room,), walls=(), canvas_objects=(placed,))

    bare = house(TOILET.model_copy(update={"ports": ()}))
    assert open_setouts(bare, ("R",)) == ["Bath 1 toilet: flange location not set."]
    assert setout_nodes(bare, ("R",)) == []
    authored = house(TOILET, SimpleNamespace(xy_m=(1.0, 2.6)))
    assert drains(authored, ("R",))[0].at == (1.0, 2.6)
    assert not open_setouts(authored, ("R",))
    # An approximate port is one to confirm, whatever product is chosen; a lav's is in the wall.
    tub = drains(house(TUB.model_copy(update={"product_ref": "P"}),
                       SimpleNamespace(xy_m=(1.0, 2.6))), ("R",))[0]
    assert tub.nominal and tub.in_floor and not drains(authored, ("R",))[0].nominal
    assert all(n.text.endswith("*") for n in setout_nodes(
        house(TUB, SimpleNamespace(xy_m=(1.0, 2.6))), ("R",)))
    lav = drains(house(LAVATORY, SimpleNamespace(xy_m=(1.0, 2.6))), ("R",))[0]
    assert lav.nominal and not lav.in_floor


def test_casework_schedule_has_every_top_and_its_hosts(catlin_model_ro):
    from typehaus.emit.draw.schedules.casework import (
        casework_rows,
        countertop_marks,
        countertop_rows,
    )

    tops = {row[0]: row for row in countertop_rows(catlin_model_ro)}
    marks = countertop_marks(catlin_model_ro)
    assert set(tops) == set(marks.values())
    assert len(tops) == len(catlin_model_ro.countertops)
    # K1/K6: 3 cm quartz, top 36" and underside 34 13/16" above the finished floor.
    assert tops[marks["CT-M-KIT-N"]][5:7] == ('36"', '34 13/16"')
    hosted = sum(int(row[2]) for row in casework_rows(catlin_model_ro) if row[6] in tops)
    assert hosted == len({h for top in catlin_model_ro.countertops for h in top.hosts})
