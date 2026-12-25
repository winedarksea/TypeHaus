"""Drainage plan builder (P-2xx) and the C-101 stormwater overlay.

The stormwater family had a BOM section and a real IFC system and no drawing at all: the
buried tile, the drywells and the leaders lived only in 3D. These pin the new per-storey
P-2xx sheets and the site-plan overlay that shows where the roof water goes once it leaves
the building.
"""

from __future__ import annotations



from typehaus.emit.draw.drainageplan import build_drainage_plan, has_drainage_content
from typehaus.emit.draw.scene import Polyline
from typehaus.emit.draw.siteplan import build_site_plan
from typehaus.vocabulary.trades import DRAINAGE_CATEGORIES


def test_the_gate_opens_only_where_stormwater_lives(catlin_model):
    gated = {s.tag for s in catlin_model.plan.storeys
             if has_drainage_content(catlin_model, s.tag)}
    with_solids = {solid.storey for solid in catlin_model.solids
                   if (solid.category or "").lower() in DRAINAGE_CATEGORIES}
    with_derived = {roof.storey for roof in catlin_model.roofs
                    if any(m.category == "gutter" for m in roof.members)}
    assert gated == with_solids | with_derived
    assert gated, "fixture regression: the Catlin house lost its drainage"


def test_the_plan_draws_every_drainage_solid_on_its_storey(catlin_model):
    for storey in sorted({s.tag for s in catlin_model.plan.storeys
                          if has_drainage_content(catlin_model, s.tag)}):
        scene = build_drainage_plan(catlin_model, storey)
        drawn = {node.tag for node in scene.nodes
                 if isinstance(node, Polyline) and node.layer.startswith("P-STRM")}
        expected = {solid.tag for solid in catlin_model.solids
                    if solid.storey == storey
                    and (solid.category or "").lower() in DRAINAGE_CATEGORIES}
        assert expected <= drawn, sorted(expected - drawn)


def test_buried_work_draws_dashed_and_hung_work_solid(catlin_model):
    """A dashed line is the drawing's way of saying "you cannot see this after backfill" —
    tile and trench must never print like a gutter someone can point at."""
    storeys = [s.tag for s in catlin_model.plan.storeys
               if has_drainage_content(catlin_model, s.tag)]
    linetypes: dict = {}
    for storey in storeys:
        for node in build_drainage_plan(catlin_model, storey).nodes:
            if isinstance(node, Polyline) and node.layer.startswith("P-STRM"):
                linetypes.setdefault(node.layer, set()).add(node.linetype)
    assert linetypes.get("P-STRM-TILE", set()) <= {"DASHED"}
    assert "CONTINUOUS" in linetypes.get("P-STRM-GUTR", set())


def test_the_derived_eave_gutter_reaches_a_sheet(catlin_model):
    """The garage roof derives its own channel; it is aluminium somebody installs, and it
    was on no drawing. One band per run — three parallel lines read as three gutters."""
    garage = build_drainage_plan(catlin_model, "garage")
    derived = [node for node in garage.nodes if isinstance(node, Polyline)
               and node.tag and node.tag.startswith("RF-GARAGE:")]
    assert derived
    assert all(node.tag.endswith("-bottom") for node in derived)


def test_the_site_plan_carries_the_stormwater_overlay(catlin_model):
    scene = build_site_plan(catlin_model)
    overlay = [node for node in scene.nodes
               if isinstance(node, Polyline) and node.layer == "C-STRM-DRAN"]
    assert overlay, "C-101 must show where the roof water goes"
    tags = {node.tag for node in overlay}
    drywells = {solid.tag for solid in catlin_model.solids if solid.category == "drywell"}
    assert drywells and drywells <= tags


def test_drainage_sheets_join_the_index_in_the_p200_series(catlin_model_ro,
                                                           catlin_sheet_index):
    from typehaus.emit.draw.datum import model_at_level

    sheets = {s.number: s for s in catlin_sheet_index()}
    numbers = [n for n in sheets if n.startswith("P-2") and "." not in n]
    assert numbers, "the drainage plans must reach the permit set"
    # One sheet per LEVEL, not per storey. A storey is a datum within one building, so the
    # sunken garden's drainage and the basement's are the same sheet, and the garage's is
    # drawn with the main floor it is attached to (→ emit/draw/datum, PlanModel.levels).
    expected = sum(1 for primary, _here in catlin_model_ro.plan.levels()
                   if has_drainage_content(model_at_level(catlin_model_ro, primary.tag),
                                           primary.tag))
    assert len(numbers) == expected
    assert "P-201" in sheets and sheets["P-201"].title.endswith("drainage plan")
    assert sheets["P-201"].north_arrow
    # Full set only: the grading and discharge story a reviewer wants is on C-101.
    permit = {s.number for s in catlin_sheet_index(sets="permit")}
    assert not [n for n in permit if n.startswith("P-2")]
