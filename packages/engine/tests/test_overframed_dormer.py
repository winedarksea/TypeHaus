"""An overframed dormer on a truss roof: the trusses run unbroken, the deck stays but for a vent.

The box (``_box_house.py``) takes 8:12 trusses bearing east and west and a 6' gable dormer on
the west slope. Its walls' bases are the deck top the integrity check names: the front wall at
its high edge (145.69"), the cheeks below their low end, ending where their plates meet it.
"""

from __future__ import annotations

import pytest
from _box_house import BOX_MAIN
from _helpers import HOUSES, check_context, copy_house
from shapely.geometry import LineString, Polygon

from typehaus.checks.registry import run_checks
from typehaus.findings import Result
from typehaus.source.loader import load_plan

_ROOFS = '''
ROOFS = [
    Roof(tag="RF-MAIN", form=RoofForm.GABLE, pitch=Pitch(8, 12), bearing_refs=("W-102", "W-104"),
         assembly="TRUSS_ROOF", overhang=inch(12), ridge_direction="y"),
    Roof(tag="RF-DM", form=RoofForm.GABLE, pitch=Pitch(8, 12), bearing_refs=("W-DM-S", "W-DM-N"),
         assembly="DORMER_ROOF", overhang=inch(12), ridge_direction="x", ridge_seat="board"),
]
DORMERS = [
    Dormer(tag="DM-W", host_roof="RF-MAIN", roof="RF-DM", front_wall=("W-DM-F", "W-DM-FE"),
           cheek_walls=("W-DM-S", "W-DM-N"), framing="overframed"),
]
'''
_NODES = '''    Node(tag="N-DM-F1", position=pt(ft(2), ft(7))),
    Node(tag="N-DM-FC", position=pt(ft(2), ft(10))),
    Node(tag="N-DM-F2", position=pt(ft(2), ft(13))),
    Node(tag="N-DM-B1", position=pt(ft(6, 6), ft(7)), open_end=True),
    Node(tag="N-DM-B2", position=pt(ft(6, 6), ft(13)), open_end=True),
]'''
_WALLS = '''    Wall(tag="W-DM-F", start_node="N-DM-F1", end_node="N-DM-FC",
         assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         alignment=face("stud-ext"), base_elevation=inch(145.69), top=ToRoof(roof_ref="RF-DM")),
    Wall(tag="W-DM-FE", start_node="N-DM-FC", end_node="N-DM-F2",
         assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         alignment=face("stud-ext"), base_elevation=inch(145.69), top=ToRoof(roof_ref="RF-DM")),
    Wall(tag="W-DM-S", start_node="N-DM-F1", end_node="N-DM-B1",
         assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         base_elevation=inch(139.5), top=inch(43), structural_role=StructuralRole.BEARING),
    Wall(tag="W-DM-N", start_node="N-DM-B2", end_node="N-DM-F2",
         assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         base_elevation=inch(139.5), top=inch(43), structural_role=StructuralRole.BEARING),
]'''
_TRUSS = '''
TRUSS_ROOF = Assembly(tag="TRUSS_ROOF", layers=(
    Layer(name="truss", material_ref="spf", thickness=inch(11.875),
          function=LayerFunction.STRUCTURE,
          framing=FramingSpec(member="2x4", roof_frame="truss", spacing=inch(24),
                              heel_height=inch(16), chord_member="2x4", web_member="2x4")),
    Layer(name="deck", material_ref="osb", thickness=inch(0.625),
          function=LayerFunction.SHEATHING),
    Layer(name="roofing", material_ref="standing-seam", thickness=inch(0.06),
          function=LayerFunction.CLADDING),
))
DORMER_ROOF = Assembly(tag="DORMER_ROOF", layers=(
    Layer(name="rafter", material_ref="spf", thickness=inch(5.5),
          function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
    *TRUSS_ROOF.layers[1:],
))
ASSEMBLIES = [*ASSEMBLIES, TRUSS_ROOF, DORMER_ROOF]
'''


@pytest.fixture(scope="module")
def ctx(tmp_path_factory):
    from typehaus.source.fmt import fmt_house

    dst = copy_house(HOUSES / "empty", tmp_path_factory.mktemp("dormer") / "box")
    main = BOX_MAIN.replace("from typehaus import (", "from typehaus import (Dormer, Pitch, "
                            "Roof, RoofForm, StructuralRole, ToRoof, face, ")
    main = main.replace("ft(20))),\n]", "ft(20))),\n" + _NODES, 1)
    main = main.replace("top=ft(9)),\n]", "top=ft(9)),\n" + _WALLS, 1)
    (dst / "plan/storeys/main.py").write_text(main + _ROOFS)
    assemblies = dst / "plan/assemblies.py"
    assemblies.write_text("from typehaus import Assembly, FramingSpec, Layer, LayerFunction, "
                          "inch\n" + assemblies.read_text() + _TRUSS)
    manifest = dst / "plan/manifest.py"
    manifest.write_text(manifest.read_text().replace(
        "*placeables.MAIN_PLACEABLES]", "*placeables.MAIN_PLACEABLES, *main.ROOFS, *main.DORMERS]"))
    fmt_house(dst)
    result = load_plan(dst)
    assert result.plan is not None, [f.message for f in result.findings]
    return check_context(plan=result.plan)


def _roof(ctx, tag):
    return next(r for r in ctx.model.roofs if r.tag == tag)


def test_trusses_run_unbroken_under_the_dormer(ctx) -> None:
    host = _roof(ctx, "RF-MAIN")
    (record,) = ctx.model.overframed_dormers
    trusses = [m for m in host.members if m.category == "roof_truss"]
    assert len(trusses) == 11 and not ctx.model.roof_openings
    assert record.members == ("truss-004", "truss-005", "truss-006", "truss-007")
    assert not any(m.child_key.startswith("opening-") for m in host.members)


def test_roofing_is_cut_and_the_deck_kept_but_for_a_vent_between_chords(ctx) -> None:
    host = _roof(ctx, "RF-MAIN")
    (plane,) = [p for p in host.planes if p.holes]
    (hole,) = plane.holes
    (vent,) = plane.deck_holes
    assert Polygon(vent).within(Polygon(hole))
    chords = [LineString([m.p0, m.p1]).buffer(0.019, cap_style="flat") for m in host.members
              if m.category == "roof_truss"]
    assert not any(c.intersects(Polygon(vent).buffer(-1e-4)) for c in chords)
    kept = Polygon(hole).area - Polygon(vent).area
    assert host.deck_area_m2 == pytest.approx(host.surface_area_m2 + kept * (13 ** 0.5 / 3))
    assert sorted(j.kind for j in host.junctions).count("valley") == 2


def test_cheek_plates_rake_on_the_deck(ctx) -> None:
    (record,) = ctx.model.overframed_dormers
    a, b, c = record.deck_top
    wall = ctx.model.wall("W-DM-S")
    (sole,) = [m for m in wall.members if m.child_key == "plate-bottom"]
    assert sole.z0_m == pytest.approx(a * sole.p0[0] + b * sole.p0[1] + c)
    assert sole.z0_end_m == pytest.approx(a * sole.p1[0] + b * sole.p1[1] + c)
    assert all(m.z0_m >= sole.z0_m for m in wall.members if m.category == "stud")
    front = ctx.model.wall("W-DM-F")
    assert any(m.child_key == "plate-bevel-sill" for m in front.members)


@pytest.mark.parametrize(("cid", "expected"), [
    ("integrity.dormer", Result.PASS),
    ("structural.roof_opening_framing", Result.NOT_APPLICABLE),
])
def test_checks(ctx, cid, expected) -> None:
    found = [f for f in run_checks(ctx, only=(cid,)).findings if "DM-W" in f.element_tags]
    assert [f.result for f in found] == [expected], [f.message for f in found]


def test_truss_order_carries_the_dormer(ctx) -> None:
    from typehaus.emit.draw.schedules.truss_criteria import truss_criteria_tables

    rows = {row[0]: row[1] for table in truss_criteria_tables(ctx.model, ctx.preferences)
            for row in table.rows if len(row) == 2}
    assert rows["Dormer framed on the roof"].startswith("Stands on trusses 5 to 8 from the ")


def test_a_dormer_ridge_over_the_host_ridge_fails(ctx, monkeypatch) -> None:
    from dataclasses import replace

    host, own = _roof(ctx, "RF-MAIN"), _roof(ctx, "RF-DM")
    roofs = [replace(own, ridge_z_m=host.ridge_z_m + 0.1) if r is own else r
             for r in ctx.model.roofs]
    monkeypatch.setattr(ctx.model, "roofs", roofs)
    (found,) = [f for f in run_checks(ctx, only=("integrity.dormer",)).findings
                if "DM-W" in f.element_tags]
    assert found.result == Result.FAIL and "runs over the host ridge" in found.message
