"""The species-split wood order (plans/TODO.md §Hardwood, 2026-08-02).

``wood_surfaces`` is a rollup, so every quantity here is reconciled against the model's
own geometry rather than hard-coded — and each mirrored row's overlap contract with its
primary section (``envelope_layers`` / ``floor_finishes`` / ``structural_solids``) is
pinned from both sides, so neither section can drift or double-bill unnoticed.
"""

from __future__ import annotations

import dataclasses

import pytest
from _helpers import CATLIN

from typehaus.model.enums import LayerFunction
from typehaus.resolve.face_extent import face_run_m
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.geometry import length, sub
from typehaus.takeoff.bom import bill_of_materials
from typehaus.takeoff.cost_codes import cost_code
from typehaus.takeoff.envelope import replaced_finish_m2
from typehaus.takeoff.hardwood import hardwood_takeoff
from typehaus.takeoff.wood_surfaces import wood_surfaces_takeoff

_M2_TO_FT2 = 10.7639104
_M_TO_FT = 3.280839895


@pytest.fixture(scope="module")
def bom(catlin_model):
    return bill_of_materials(catlin_model)


def _wall_net_ft2(catlin_model, wall) -> float:
    """The envelope-layers wall convention: run x mean top, net of openings."""
    openings = sum(o.width_m * o.height_m for o in catlin_model.openings
                   if o.host_wall == wall.tag)
    run = length(sub(wall.axis[1], wall.axis[0]))
    mean_top = ((wall.top_z0_m or wall.z1_m) + (wall.top_z1_m or wall.z1_m)) / 2.0
    return max(0.0, run * (mean_top - wall.z0_m) - openings) * _M2_TO_FT2


def _liner_net_ft2(catlin_model, wall, material_ref="catlin-sauna-shiplap") -> float:
    """The same convention for a *banded* liner layer: run x band height, net of the
    openings inside the band. W-B-S2's liner stops at the sauna's 7'-6" ceiling while its
    host foundation wall runs 9'-0", so billing the wall's face would buy 13.7 sf of
    basswood for concrete nobody sees."""
    area = 0.0
    for layer in wall.layers:
        if layer.material_ref != material_ref:
            continue
        start, end = layer.run_span_m or (0, length(sub(wall.axis[1], wall.axis[0])))
        bottom, top = layer.band(wall)
        # A finish run is its drawn polygon (a board stops at the corner), not the axis.
        covered = face_run_m(layer, end-start) * (top-bottom)
        for opening in catlin_model.openings:
            if opening.host_wall != wall.tag:
                continue
            width = max(0, min(end, opening.center_along_m+opening.width_m/2)
                        - max(start, opening.center_along_m-opening.width_m/2))
            lower = wall.base_ref_z_m + opening.sill_m
            height = max(0, min(top, lower+opening.height_m)-max(bottom, lower))
            covered -= width * height
        area += max(0, covered)
    return area * _M2_TO_FT2


# --- the sauna liner ---------------------------------------------------

def test_the_sauna_liner_bills_net_of_the_shower_splash(catlin_model, bom):
    """The basswood order covers the walls, less tile; the ceiling is aspen (below)."""
    rows = bom["wood_surfaces"]
    basswood = next(row for row in rows if row["material"] == "catlin-sauna-shiplap")
    liner_walls = [w for w in catlin_model.walls
                   if any(ly.function == LayerFunction.FINISH.value
                          and ly.material_ref == "catlin-sauna-shiplap" for ly in w.layers)]
    # W-B-S2, the sauna's south face, joined the set on 2026-08-18 — a liner variant of the
    # sunken-garden foundation wall, banded to the room's 7'-6" ceiling. **It became two
    # walls on 2026-08-28**: the south face is a framed wall (W-B-S2-FR) on a 7 1/4" curb
    # (W-B-S2), and BOTH carry the liner, because stopping it at the curb top would leave a
    # strip of bare concrete at the bottom of the hot side's vapour control. Four walls
    # became five; the liner area did not gain a face, it gained a joint.
    # **W-B-S1B joined and left on 2026-09-05.** The rotation ran the sauna's south face
    # 3'-10" west of the excavation onto the buried 8" pour, and the shrink pulled the room
    # back to the excavation edge the same day — so the face is one substrate again and five
    # is five. The liner area barely moved either way; what the shrink removed is a JOINT.
    # **W-B-SA-N2 joined on 2026-09-07, and it is the same joint story a third time.** The
    # north face split at N-B-HALL-S so the new hall's west partition could tee onto a shared
    # node instead of dying mid-wall; same assembly, same 7'-6" top, same `interior_room`. The
    # liner did not gain a FACE, only a seam, so the recomputed area below is the check that
    # matters and it does not move. **W-B-SA-N2 left the set on 2026-11-25**: the bath took the
    # sauna's north 2', and the wall past W-B-SA-N is the hall's.
    assert {w.tag for w in liner_walls} == {"W-B-SA-W", "W-B-SA-N", "W-B-CS",
                                            "W-B-S2", "W-B-S2-FR"}
    gross = sum(_liner_net_ft2(catlin_model, w) for w in liner_walls)
    sauna = next(room for room in catlin_model.rooms if room.tag == "RM-B-SAUNA")
    assert float(basswood["net_area_sqft"]) == pytest.approx(gross, abs=0.05)
    ceiling = next(row for row in rows if row["material"] == "catlin-sauna-ceiling-shiplap")
    assert float(ceiling["net_area_sqft"]) == pytest.approx(
        sauna.area_m2 * _M2_TO_FT2, abs=0.05)
    assert ceiling["species"] == "aspen"  # willow 2026-10-16..18
    assert basswood["species"] == "basswood"
    assert basswood["also_in_envelope_layers"] is True
    # 4/4 shiplap (5/4 until 2026-10-16): 1.1 bf per ordered square foot — 4/4 thickness x
    # a 5-1/2" face over 5" of coverage. A profile change must not alter the covered area.
    # The tolerance is 0.06, not 0.05: the
    # takeoff rounds board_feet to one decimal, so half a rounding step is 0.05 exactly and
    # a tolerance of 0.05 fails on float slop whenever the true value lands on the step —
    # which it did on 2026-08-15, when the sauna's north partition stopped being extended
    # to the deck and the liner area moved onto the boundary.
    assert float(basswood["board_feet"]) == pytest.approx(
        float(basswood["order_area_sqft"]) * 1.1, abs=0.06)

    # The sauna's tile splash retired with its shower (2026-11-25): no tile row, no deduction.
    assert not any(row["material"] == "tile" for row in rows)


def test_the_bath2_shower_surround_bills_as_its_own_override(bom):
    """The cast shower surrounds — the second finish-replacing band in this house and the
    first that is not the sauna's tile.

    ``acrylic-shower-panel`` (the DreamLine QWALL-2 backwalls) is RM-A-STUBATH's since
    2026-11-05 and RM-B-BATH's since 2026-11-26: two 3'-0" x 75 5/8" bands each, 75.6 SF net, $0 in
    ``[wood_surfaces]`` (the kit is priced on the fixture). RM-M-BATH2 took ``solid-surface-panel``
    floor to ceiling, two 3'-0" x 8'-10" bands, 53.0 SF net (the 4.8 SF knee-wall span went to
    the Corian stall face on 2026-10-22). It is priced in
    ``[wood_surfaces]`` as an UNSPLIT UPGRADE DELTA and not at a full rate, because
    ``[fixtures]``'s ``FX-SHOWER-36`` row already buys "36x36 curbed pan plus its three-wall
    surround panels" with its labour — a full rate here would buy these same two walls
    twice. What this row prices is the difference between that kit-grade surround and a
    specified cast panel.

    ``species`` is deliberately unset (it is what gates ``haus millwork``, and a cast panel
    is not a board), and so is ``stock_bf_per_sqft`` — so no board-foot column, and the band
    draws at the 1/2" default, which is the panel's actual thickness.
    """
    # Solid surface: BATH2's 47.9 sf net since the 96" panel stops on its base (2026-11-01;
    # D-M-BATH2's derived RO still takes the west 1/4" up to its head).
    expected = {"acrylic-shower-panel": (75.6, 84.0), "solid-surface-panel": (47.9, 53.0)}
    for material, (net, ordered) in expected.items():
        row = next(r for r in bom["wood_surfaces"] if r["material"] == material)
        assert row["kind"] == "override"
        assert float(row["net_area_sqft"]) == pytest.approx(net, abs=0.05)
        assert float(row["order_area_sqft"]) == ordered
        assert not row.get("species")
        # Billed here and nowhere else: the panel is in no assembly layer and no floor
        # finish, which is also why the Glaser walk never reaches it.
        assert not row.get("also_in_envelope_layers")


def test_envelope_layers_nets_the_splash(catlin_model, bom):
    """The overlap contract from the other side: ``envelope_layers`` bills the liner net of
    the tile splash too (2026-10-18; it billed the 45 SF behind the shower until then), so
    the priced row and the mill order are the same area."""
    liner_rows = [row for row in bom["envelope_layers"]
                  if row["material"] == "catlin-sauna-shiplap"
                  and row["scope"] in ("wall", "foundation wall")]
    assert liner_rows, "the liner must keep its envelope_layers billing"
    liner_walls = [w for w in catlin_model.walls
                   if any(ly.function == LayerFunction.FINISH.value
                          and ly.material_ref == "catlin-sauna-shiplap" for ly in w.layers)]
    gross = sum(_liner_net_ft2(catlin_model, w) for w in liner_walls)
    billed = sum(float(r["net_area_sqft"]) for r in liner_rows)
    assert billed == pytest.approx(gross, abs=0.1)
    basswood = next(row for row in bom["wood_surfaces"]
                    if row["material"] == "catlin-sauna-shiplap")
    # Each envelope row rounds to 0.1 on its own (4.7 + 199.6), so the sum can sit 0.1 off the row.
    assert billed == pytest.approx(float(basswood["net_area_sqft"]), abs=0.11)


def test_a_replacing_band_nets_only_the_finish_on_its_own_face(catlin_model):
    """A bath surround takes its face's gypsum, except a glass-mat backer, which it is glued
    to (BATH2, #27); the sauna liner and the gym face are left alone (the sauna's tile splash
    retired on 2026-11-25)."""
    replaced = replaced_finish_m2(catlin_model)
    assert not {layer for wall, layer in replaced if wall in ("W-B-CS", "W-B-SA-N2")}
    bath = {p.wall_tag for p in catlin_model.panelings if p.tag == "WP-B-BATH-SURR"}
    assert bath and all(any(w == wall for w, _ in replaced) for wall in bath), "paint nets"
    stubath = {p.wall_tag for p in catlin_model.panelings if p.tag == "WP-A-STUBATH-SURR"}
    bath2 = {p.wall_tag for p in catlin_model.panelings if p.tag == "WP-M-BATH2-SURR"}
    assert {w for w, layer in replaced if layer.startswith("gwb") and w in stubath | bath2} == (
        stubath)
    assert bath2 and all(any(w == wall for w, _ in replaced) for wall in bath2), "paint nets"


def test_sauna_ceiling_is_priced_and_on_the_mill_order(catlin_model, bom):
    """Since 2026-10-16 the ceiling is its own material (aspen), so walls and ceiling are
    two mill rows and two priced rows; until then they were one basswood order."""
    ceiling_ref = "catlin-sauna-ceiling-shiplap"
    sauna = next(room for room in catlin_model.rooms if room.tag == "RM-B-SAUNA")
    expected_area = sauna.area_m2 * _M2_TO_FT2
    priced = next(row for row in bom["envelope_layers"]
                  if row["scope"] == "ceiling"
                  and row["function"] == LayerFunction.FINISH.value
                  and row["material"] == ceiling_ref)
    assert float(priced["net_area_sqft"]) == pytest.approx(expected_area, abs=0.05)
    assert cost_code("envelope_layers", ceiling_ref, row=priced).trade == "millwork"

    surfaces = {row["material"]: row for row in bom["wood_surfaces"]
                if row["material"] in (ceiling_ref, "catlin-sauna-shiplap")}
    assert "RM-B-SAUNA" in surfaces[ceiling_ref]["tags"]
    assert "W-B-CS" in surfaces["catlin-sauna-shiplap"]["tags"]
    assert all(row["also_in_envelope_layers"] for row in surfaces.values())

    mill = {row["material"]: row for row in hardwood_takeoff(catlin_model)
            if row["material"] in surfaces}
    assert mill[ceiling_ref]["use"] == "ceiling liner"
    assert mill["catlin-sauna-shiplap"]["use"] == "wall liner"
    for ref, mill_row in mill.items():
        assert mill_row["tags"] == surfaces[ref]["tags"]
        assert mill_row["coverage_sqft"] == surfaces[ref]["order_area_sqft"]
        assert mill_row["rough_board_feet"] == surfaces[ref]["board_feet"]
        assert mill_row["also_in_envelope_layers"] is True


# --- the walnut wainscot -------------------------------------------------------------------

def test_the_study_wainscot_reconciles_with_the_rooms_bounding_walls(catlin_model, bom):
    """Walnut = the exposed study walls x 36", less the door; the upholstered north
    wall is omitted. 4/4 shiplap orders 1.1 board feet per square foot.

    The suite band was on this tag 2026-09-05..10-16 and is painted MDF/poplar now; the
    perimeter bound stays scoped to the study's own records."""
    walnut = next(row for row in bom["wood_surfaces"] if row["material"] == "walnut-shiplap")
    assert walnut["kind"] == "paneling"
    assert walnut["species"] == "walnut"
    records = [p for p in catlin_model.panelings if p.material_ref == "walnut-shiplap"]
    resolved = sum(p.area_m2 for p in records) * _M2_TO_FT2
    assert float(walnut["net_area_sqft"]) == pytest.approx(resolved, abs=0.05)
    study = sum(p.area_m2 for p in records if p.room == "RM-M-STUDY-CLOSET") * _M2_TO_FT2
    # Sanity-bound against the room's own clear face: perimeter x 3' is the ceiling
    # before subtracting the upholstered north wall and the door punch.
    room = next(r for r in catlin_model.rooms if r.tag == "RM-M-STUDY-CLOSET")
    ring = list(room.clear_face)
    perimeter = sum(length(sub(ring[i], ring[i - 1])) for i in range(len(ring)))
    north_width = max(x for x, y in ring) - min(x for x, y in ring)
    ceiling = (perimeter - north_width) * _M_TO_FT * 3.0
    assert all(p.wall_tag != "W-M-HS4" for p in records)
    assert ceiling - 7.5 - 3.0 < study < ceiling - 7.5 + 3.0
    assert float(walnut["board_feet"]) == pytest.approx(
        1.1 * float(walnut["order_area_sqft"]), abs=0.05)


def test_the_suite_headboard_band_is_the_sound_walls_full_run_to_six_feet(catlin_model):
    """Painted MDF/poplar over gypsum behind the bed, on two walls only.

    `walls=` is required: room-only scope would panel all eight bounding walls of the L,
    including the window wall and its two flush elm tudor posts. The finish is
    a band 0 to 6'-0", and no opening deductions: neither W-S-SN1 nor W-S-SN2 is punched
    inside the band."""
    band = [p for p in catlin_model.panelings if p.room == "RM-S-SUITE"]
    assert {p.wall_tag for p in band} == {"W-S-SN1", "W-S-SN2"}
    assert all(p.material_ref == "mdf-panel-painted" for p in band)
    assert all(not p.replaces_wall_finish for p in band)
    for p in band:
        assert p.band_z0_m == pytest.approx(0.0, abs=1e-6)
        assert p.band_z1_m * _M_TO_FT == pytest.approx(6.0, abs=1e-6)
    area = sum(p.area_m2 for p in band) * _M2_TO_FT2
    # 52.7, not the 57.8 an axis-derived room read: the run stops at W-S-W3's and W-S-DC2's
    # finish faces (105 1/2" of wall between them), not their centrelines.
    assert area == pytest.approx(52.7, abs=0.5)
    # No punches, so the band is exactly its run x 6'.
    run = sum(p.run_m for p in band) * _M_TO_FT
    assert area == pytest.approx(run * 6.0, abs=0.05)


# --- the elm tudor posts -------------------------------------------------------------------

def test_the_two_elm_posts_bill_as_ten_foot_sections(catlin_model, bom):
    """Two 6-1/8" square posts, each cut just under 9' and ordered as a 10' section:
    20 LF ordered, board feet off the actual section over the ordered length."""
    elm = next(row for row in bom["wood_surfaces"] if row["material"] == "elm-timber")
    assert elm["kind"] == "timber"
    assert elm["species"] == "elm"
    assert int(elm["count"]) == 2
    assert elm["tags"] == ["P-S-TUDOR1", "P-S-TUDOR2"]
    assert int(elm["order_length_ft"]) == 20
    assert float(elm["board_feet"]) == pytest.approx(6.25 * 6.25 / 12.0 * 20.0, abs=0.05)
    assert elm["also_in_structural_solids"] is True
    # The primary billing: the posts stay in structural_solids under their assembly.
    solids = [row for row in bom["structural_solids"]
              if row["category"] == "column" and row["assembly"] == "ELM_TIMBER"]
    assert len(solids) == 1 and int(solids[0]["count"]) == 2


def test_a_custom_actual_profile_parses_as_stated_dimensions() -> None:
    """"6.125x6.125" is actual (decimal) dimensions, not a LUMBER_ACTUAL nominal — it
    must never fall back to the 1.5x5.5 stud section."""
    cs = cross_section("6.125x6.125")
    assert cs.width_m == pytest.approx(6.125 * 0.0254)
    assert cs.depth_m == pytest.approx(6.125 * 0.0254)


# --- the species floors --------------------------------------------------------------------

def test_the_oak_floor_mirrors_floor_finishes_room_for_room(catlin_model, bom):
    """Bought oak is the second floor's, owner-milled oak the attic study's (2026-12-29) —
    and each mirror row must equal its floor_finishes row to the digit, whichever way the
    area got there.

    ** "WHICHEVER WAY" IS NOT DECORATION, and it was a real gap. ** Oak reached this house
    a second way for part of 2026-09-05: an authored ``FinishZone`` over RM-M-LIVING's south
    bay, rather than a ``Room.floor_finish``, because the living room is one polygonized face
    and a second seed in it would bill the floor twice. This mirror read only
    ``room.floor_finish`` and SUBTRACTED every zone, so 231.7 sf of oak was invisible to it
    while its docstring claimed the two sections reconciled — the mill would have been told
    about the two studies and nothing else. The bay is LVP again and no authored species zone
    is left in the house, so the fix is unexercised here; it is still the correct behaviour
    and the next species zone anyone authors will need it."""
    for tag, rooms in {
            "oak-floor-custom": {"RM-A-STUDY"},
            "oak-floor-bought": {"RM-S-STUDY2", "RM-S-SUITE", "RM-S-CLOSET", "RM-S-HALL",
                                 "RM-S-NCLOSET"}}.items():
        oak = next(row for row in bom["wood_surfaces"] if row["material"] == tag)
        assert oak["kind"] == "floor"
        assert set(oak["tags"]) == rooms
        assert oak["also_in_floor_finishes"] is True
        primary = next(row for row in bom["floor_finishes"] if row["finish"] == tag)
        assert set(primary["rooms"]) == rooms
        assert float(oak["net_area_sqft"]) == pytest.approx(
            float(primary["net_area_sqft"]), abs=0.05)


# --- UNKNOWN rows --------------------------------------------------------------------------

def test_an_unresolvable_paneling_material_reports_unknown(catlin_model) -> None:
    """A paneling whose material names nothing must surface as an UNKNOWN row, not bill
    zero — same philosophy as floor_finishes (the resolver also flags it, but the takeoff
    must not depend on someone reading findings)."""
    patched = dataclasses.replace(
        catlin_model,
        panelings=[dataclasses.replace(catlin_model.panelings[0],
                                       material_ref="no-such-wood",
                                       replaces_wall_finish=False)],
    )
    rows = wood_surfaces_takeoff(patched)
    unknown = next(row for row in rows if row["material"] == "UNKNOWN")
    assert unknown["known"] is False
    assert float(unknown["net_area_sqft"]) > 0.0


def test_suite_purchased_paneling_and_trim_are_separately_priced(bom):

    from typehaus.pricing.prices import estimate_costs, load_prices

    sheets = [r for r in bom["wood_surfaces"] if r["material"] == "mdf-panel-painted"]
    assert len(sheets) == 1
    assert sheets[0]["net_area_sqft"] == pytest.approx(52.9, abs=0.1)
    assert sheets[0]["order_area_sqft"] == 59
    assert sheets[0]["board_feet"] is None
    rows = [r for r in bom["interior_trim"] if r["material"] == "poplar-batten-painted"]
    assert {r["kind"] for r in rows} == {"paneling batten", "paneling top rail"}
    assert not any(r["material"] == "cherry-shiplap" for r in bom["wood_surfaces"])
    # Use only the changed procurement sections so this check does not depend on any
    # unrelated trade's incomplete pricing or recompute the whole building estimate.
    prices = dataclasses.replace(load_prices(CATLIN), allowances={})
    priced = estimate_costs({"wood_surfaces": sheets, "interior_trim": rows}, prices, {})
    assert not priced["unpriced"]


def test_a_species_finish_in_a_resolved_ceiling_is_on_the_order(catlin_model, monkeypatch):
    """A deck's or roof's ceiling stack is read, not only a room's authored lining."""
    sauna = next(c for c in catlin_model.ceilings if c.room_ref == "RM-B-SAUNA")
    other = next(c for c in catlin_model.ceilings
                 if not catlin_model.plan.by_tag(c.room_ref).ceiling_lining)
    monkeypatch.setattr(catlin_model, "ceilings",
                        [sauna, dataclasses.replace(other, layers=sauna.layers)])
    rows = wood_surfaces_takeoff(catlin_model)
    aspen = next(r for r in rows if r["material"] == "catlin-sauna-ceiling-shiplap")
    assert {"RM-B-SAUNA", other.room_ref} <= set(aspen["tags"])
