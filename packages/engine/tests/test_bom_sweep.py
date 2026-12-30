"""The eight families that were resolved for months and reached no order.

The original TODO item's premise was stale — hangers, connectors, sill anchors and screws
*do* bill, and 15 tests pin them. The real gaps were elsewhere, and this file covers them:
plumbing, ducts, sleeves, footing beddings, openings, non-sheathing envelope layers, floor
finishes and stair treads.

The coverage *gate* lives in ``test_framing_takeoff.py`` beside the section list it extends;
this file is the per-section behaviour behind it.
"""

from __future__ import annotations

import math

import pytest

from typehaus.model import Railing, Wall
from typehaus.takeoff.bom import bill_of_materials

_M2_TO_FT2 = 10.7639104


@pytest.fixture(scope="module")
def bom(catlin_model):
    return bill_of_materials(catlin_model)


# --- railings: the run, the frame, and what fills it ---------------------------------------

def test_railing_rows_bill_every_authored_guard_by_its_run(catlin_model, bom):
    """One count per authored railing or guard wall, grouped by product, at its plan run."""
    elements = [e for storey in catlin_model.plan.storeys
                for e in catlin_model.plan.storey_elements(storey.tag)]
    railings = {e.tag: e for e in elements if isinstance(e, Railing)}
    guard_walls = {e.tag for e in elements if isinstance(e, Wall) and e.guard}
    rows = bom["railings"]
    assert sorted(t for row in rows for t in row["tags"]) == sorted([*railings, *guard_walls])
    assert all(row["count"] == len(row["tags"]) for row in rows)
    for row in rows:
        if row["style"] == "masonry":
            # A wall-as-guard buys no posts and no bracket kits: its volume bills as wall.
            assert set(row["tags"]) <= guard_walls
            assert row["post_count"] == 0 and row["bracket_count"] == 0
            continue
        run = sum(math.dist((a.x.meters, a.y.meters), (b.x.meters, b.y.meters))
                  for tag in row["tags"]
                  for a, b in zip(railings[tag].path, railings[tag].path[1:], strict=False))
        assert row["length_ft"] == pytest.approx(run / 0.3048, abs=0.05), row["tags"]
        assert {railings[t].type_ref for t in row["tags"]} == {row["type"]}


def test_the_untyped_group_key_is_also_what_gets_emitted():
    """The defect: the group *key* was ``"(untyped railing)"`` and the emitted ``type`` was
    a raw ``None``, so the estimator matched on ``"None"``. The reader's key and the
    estimator's key are now the same string."""
    from _railing_fixtures import railing, resolve_railings

    from typehaus.takeoff.railings import UNTYPED_RAILING, railing_takeoff

    [row] = railing_takeoff(resolve_railings([railing("RL-UNTYPED")]))
    assert row["type"] == UNTYPED_RAILING


def test_railing_infill_counts_reconcile_against_the_models_own_solids(catlin_model, bom):
    """The bill's picket count is the model's picket count. Summed rather than asserted per
    row, because a per-row number can be right while a whole railing is missing from the
    grouping.

    Scoped to the baluster guards: ``railing_infill`` is the category for
    every style of infill solid, and RL-A-FLIGHT-SKIRT's are panel lites, billed as
    ``panel_count``/``panel_area_sqft`` and never as a picket. Counting the raw category
    against ``baluster_count`` would report the panel as a missing picket, which is why the
    panel assertion below counts it on its own terms."""
    from typehaus.model.structure import Railing

    picketed = {e.tag for storey in catlin_model.plan.storeys
                for e in catlin_model.plan.storey_elements(storey.tag)
                if isinstance(e, Railing) and e.infill == "balusters"}
    billed = sum(int(row.get("baluster_count") or 0) for row in bom["railings"])
    drawn = len([s for s in catlin_model.solids if s.category == "railing_infill"
                 and any(s.tag.startswith(f"{tag}-") for tag in picketed)])
    assert billed == drawn


def test_railing_post_counts_reconcile_against_the_models_own_posts(catlin_model, bom):
    billed = sum(int(row["post_count"]) for row in bom["railings"])
    drawn = len([s for s in catlin_model.solids
                 if s.category == "railing" and "POST" in s.tag])
    assert billed == drawn


def test_a_wall_mounted_rail_bills_brackets_rather_than_posts(catlin_model, bom):
    """The five handrails have no posts at all — they are screwed to a wall — and the box of
    brackets that carries them is what an order for one contains."""
    billed = sum(int(row["bracket_count"]) for row in bom["railings"])
    # Fascia attachment plates also contain "BRACKET" in their tags, but they belong
    # to the fascia mounted railing takeoff rather than these wall mounted handrails.
    drawn = len([s for s in catlin_model.solids
                 if s.category == "railing" and "-BRACKET" in s.tag
                 and "-FASCIA-BRACKET" not in s.tag])
    assert billed == drawn > 0


def test_a_raking_guards_top_rail_is_longer_than_its_plan_run(bom):
    """``length_ft`` is a plan projection by design; the cap stock a rake consumes is not.
    The aluminium handrails all serve stairs, so every one of their rows must show the slope.

    All are ``mount="wall"``, so the station walk this is read off is their *brackets*.
    It was their posts until the resolver stopped drawing posts under a rail that is screwed
    to a wall, at which point this quantity silently went to zero — a rake's worth of cap
    stock dropping out of the order."""
    for row in bom["railings"]:
        if row["type"] not in ("RAILING-INT-ALUM-HANDRAIL", "RAILING-EXT-ALUM-HANDRAIL"):
            continue
        assert float(row["top_rail_length_ft"]) > float(row["length_ft"]), row


def test_the_railing_frame_row_in_structural_solids_is_still_the_frame_alone(bom):
    """Infill landing back on ``category="railing"`` would inflate this row and the plan
    sheet at once.

    Not pinned to a solid count any more: a raking rail is now banded finely enough to draw
    as one continuous bar and a round one is faceted on top of that, so the count is a
    function of stair slope and rail diameter. What has to hold is that there is exactly one
    frame row and that the infill is still filed in its own categories beside it."""
    frame = [row for row in bom["structural_solids"]
             if row["category"] == "railing" and row["assembly"] == "RAILING_DARK_METAL"]
    assert len(frame) == 1 and int(frame[0]["count"]) > 0
    assert [row for row in bom["structural_solids"]
            if row["category"] in ("railing_infill", "railing_glass")]


# --- floor finishes: the half of S3 that makes a finish purchasable ------------------------

def test_floor_finishes_reconcile_against_the_houses_own_floor_area(catlin_model, bom):
    """The summed net finish area must equal the area of the rooms it covers. A row that
    quietly reads zero means the string lookup failed, and that is exactly what an
    area-total reconciliation catches and a per-row assertion does not."""
    field_rows = [row for row in bom["floor_finishes"] if "under" not in row]
    billed = sum(float(row["net_area_sqft"]) for row in field_rows)
    # The finished floor, not the gross room: stair wells and chases take no finish
    # (resolve/room_finish.py), which is ~200 sf of wells the rooms wrap.
    resolved = sum(room.field_area_m2 + sum(zone.area_m2 for zone in room.finish_zones)
                   for room in catlin_model.rooms) * _M2_TO_FT2
    assert billed == pytest.approx(resolved, rel=1e-3)
    gross = sum(room.area_m2 for room in catlin_model.rooms) * _M2_TO_FT2
    assert billed < gross


def _finish_rooms(model) -> dict:
    """finish -> the rooms authoring it (their field or a zone)."""
    rooms: dict = {}
    for room in model.rooms:
        for finish in {room.floor_finish, *(zone.finish for zone in room.finish_zones)}:
            rooms.setdefault(finish, set()).add(room.tag)
    return rooms


def test_every_finish_row_resolved_a_real_material(catlin_model, bom):
    """An UNKNOWN row is the feature — it surfaces a typo'd finish string — but the catlin
    house must not have one. ``finish: None`` is the one row naming the unfinished rooms."""
    unknown = [row for row in bom["floor_finishes"]
               if not row["known"] and row["finish"] is not None]
    assert unknown == [], unknown
    assert {row["finish"] for row in bom["floor_finishes"]
            if "under" not in row} == set(_finish_rooms(catlin_model))


def test_the_unfinished_rooms_are_listed_and_bill_nothing(catlin_model, bom):
    """The row exists so a floor is not silently missing from the schedule, and orders
    zero. Area, room list and order are asserted separately: any one alone would read a
    real change as a saving."""
    bare = [room for room in catlin_model.rooms if room.floor_finish is None]
    assert bare
    row = next(row for row in bom["floor_finishes"] if row["finish"] is None)
    assert row["rooms"] == sorted(room.tag for room in bare)
    area = sum(room.field_area_m2 for room in bare) * _M2_TO_FT2
    assert float(row["net_area_sqft"]) == pytest.approx(area, abs=0.5)
    assert float(row["order_area_sqft"]) == 0.0


def test_floor_finish_rows_match_the_authored_room_groups(catlin_model, bom):
    rows = {row["finish"]: row for row in bom["floor_finishes"] if "under" not in row}
    for finish, rooms in _finish_rooms(catlin_model).items():
        assert set(rows[finish]["rooms"]) == rooms, finish
    lvp_area = sum(room.field_area_m2 for room in catlin_model.rooms
                   if room.floor_finish == "lvp") * _M2_TO_FT2
    assert float(rows["lvp"]["net_area_sqft"]) == pytest.approx(lvp_area, abs=0.05)


def test_a_finish_is_ordered_with_its_waste_not_at_bare_polygon_area(bom):
    """Plank and tile are cut to the room; bare area under-orders every time. Tile carries
    the most — every perimeter cut is scrap — and sealed concrete carries none, because a
    sealer is measured by coverage rate rather than cut to fit."""
    rows = {row["finish"]: row for row in bom["floor_finishes"]}
    assert float(rows["catlin-tile-jume-onyx-blue"]["waste_pct"]) > float(
        rows["oak-floor-custom"]["waste_pct"])
    assert float(rows["sealed-concrete"]["waste_pct"]) == 0.0
    for row in bom["floor_finishes"]:
        if row["finish"] is None:
            continue
        expected = float(row["net_area_sqft"]) * (1 + float(row["waste_pct"]) / 100.0)
        # Net area is displayed to 0.1 SF; ordering uses the unrounded area.
        assert float(row["order_area_sqft"]) >= expected - 0.15, row["finish"]


def test_a_finish_brings_the_layer_it_implies(bom):
    companions = {(row["under"], row["finish"]): row for row in bom["floor_finishes"]
                  if "under" in row}
    assert set(companions) == {
        ("catlin-theater-carpet", "catlin-bedroom-carpet-pad"),
        ("catlin-carpet-raised", "catlin-bedroom-carpet-pad"),
        ("catlin-plant-vinyl-raised", "catlin-plant-sureply"),
        ("catlin-tile-limestone", "catlin-ditra-heat"),
        ("catlin-tile-kaleo-brick", "catlin-ditra-xl"),
        ("catlin-tile-jume-onyx-blue", "tile-uncoupling-membrane"),
    }
    for row in companions.values():
        assert row["known"], row
        assert float(row["order_area_sqft"]) > 0


def test_an_unknown_finish_bills_as_unknown_rather_than_as_nothing(catlin_model):
    """The behaviour the whole UNKNOWN path exists for. Point a room at a finish string no
    material answers to: it must appear, named, not silently vanish."""
    from dataclasses import replace

    from typehaus.takeoff.finishes import floor_finish_rows

    patched = replace(
        catlin_model,
        rooms=[replace(room, floor_finish="oka") if room.tag == "RM-M-LIVING" else room
               for room in catlin_model.rooms])
    rows = {row["finish"]: row for row in floor_finish_rows(patched)}
    assert "oka" in rows
    assert rows["oka"]["known"] is False
    assert rows["oka"]["material"] == "UNKNOWN"
    assert float(rows["oka"]["net_area_sqft"]) > 0


# --- the MEP families ---------------------------------------------------------------------

def test_pipe_runs_bill_by_system_and_diameter(catlin_model, bom):
    """3" DWV and 3/4" copper are different orders, so diameter is part of the key. Length
    is the resolver's developed length, so a drop through a floor is not billed as the zero
    plan length it projects to."""
    rows = bom["pipe_runs"]
    # water_hot joined the other three when the plumbing pass authored the hot trunks and
    # branches off the water heaters — before that the only supply modelled was the cold
    # feed to the hydrant.
    assert {row["system"] for row in rows} == {"drain", "vent", "water_cold", "water_hot",
                                               "sump_discharge", "radon", "refrigerant"}
    # Two lineset sizes stay two rows: the liquid line is in the key.
    assert len([row for row in rows if row["system"] == "refrigerant"]) == 2
    # The VentRun chase stacks bill beside the authored runs, one row per size (2026-11-19).
    from typehaus.takeoff.mep import vent_riser_pieces

    pieces = vent_riser_pieces(catlin_model)
    billed = {tag for row in rows for tag in row["tags"]}
    assert billed == {run.tag for run in catlin_model.pipe_runs} | {p[1] for p in pieces}
    total = sum(float(row["length_ft"]) for row in rows)
    assert total == pytest.approx((sum(run.length_m for run in catlin_model.pipe_runs)
                                   + sum(p[3] for p in pieces)) * 3.280839895, rel=1e-3)


def test_ducts_and_sleeves_bill_every_resolved_record(catlin_model, bom):
    assert ({tag for row in bom["ducts"] for tag in row["tags"]}
            == {duct.tag for duct in catlin_model.ducts})
    # A framed-wall duct seal bills as a `wall-seal` kit in duct_fittings, not as a sleeve.
    seals = {s.tag for s in catlin_model.sleeves
             if s.serves_duct and s.host_category == "framed_wall"}
    assert seals == {tag for row in bom["duct_fittings"]
                     if str(row["fitting"]).startswith("wall-seal-") for tag in row["tags"]}
    assert ({tag for row in bom["sleeves"] for tag in row["tags"]}
            == {sleeve.tag for sleeve in catlin_model.sleeves} - seals)
    assert (sum(int(row["count"]) for row in bom["sleeves"])
            == len(catlin_model.sleeves) - len(seals))


def test_footing_bedding_bills_stone_fabric_and_tile(catlin_model, bom):
    """The browser BOM billed these and the engine did not, so `haus takeoff` and the viewer
    disagreed about whether the stone under every footing was part of the order."""
    rows = bom["footing_bedding"]
    assert ({tag for row in rows for tag in row["tags"]}
            == {bedding.tag for bedding in catlin_model.footing_beddings})
    # An aggregate bedding — one with real stone under it. FB-B-BRICK used to be the odd
    # one out here (the veneer plinth's "bedding" claimed a 2" XPS sheet and billed stone
    # instead, which is the contradiction that retired it on 2026-09-05); every bedding left
    # is a genuine aggregate bed, so the filter simply picks the first with fabric.
    row = next(r for r in rows if float(r["geotextile_sqft"]) > 0 and r["drain_tile"])
    assert float(row["volume_cubic_yards"]) > 0
    assert float(row["drain_tile_ft"]) > 0
    # Tile rows group on the product, not just on "there is tile": a row that says only a
    # footage cannot be priced or bought.
    tile_rows = [r for r in rows if r["drain_tile"]]
    assert tile_rows
    for tile_row in tile_rows:
        assert float(tile_row["drain_tile_diameter_in"]) == pytest.approx(4.0, abs=0.01)
        assert tile_row["drain_tile_sock"] is True
        assert "HDPE" in str(tile_row["drain_tile_material"])
    # And where a run discharges is part of the key, not a note. The house tile does not
    # daylight (corrected 2026-09-05): its invert is -124 7/16", 7'-6 1/2" BELOW site grade,
    # so it falls to the SM-B-RADON pit and is pumped up. The court's beds run no pipe at all
    # (2026-09-23) and bill stone and fabric with no tile footage. The four court-face beds
    # drain by gravity into the court soakaway (2026-11-02).
    assert {r["drain_tile_discharge"] for r in tile_rows} == {"SM-B-RADON", "FB-SG-W2",
                                                              "FB-SG-E2"}
    court = [r for r in rows if any(tag.startswith("FB-SG-") for tag in r["tags"])]
    assert court and all(not r["drain_tile"] and float(r["drain_tile_ft"]) == 0 for r in court)
    assert {tag for r in court for tag in r["tags"] if tag.startswith("FB-SG-")} == {
        # FB-SG-BRKBM, the veneer beam's bed, is brick-only since 2026-11-24.
        "FB-SG-W1", "FB-SG-E1", "FB-SG-W2", "FB-SG-E2", "FB-SG-S", "FB-SG-ARCH"}


def test_drainage_bills_the_whole_storm_run_by_the_foot(catlin_model, bom):
    """Gutter and leader were billed only as solids — cubic feet of aluminium, which is not
    how either is bought. Every authored run belongs on the order, and so does the channel a
    roof derives along its own eave: an estimator buying gutter does not care which."""
    from typehaus.library.trim.metal_sales import FORMED_GUTTERS
    from typehaus.model.trim import Downspout, Gutter

    rows = bom["drainage"]
    billed = {tag for row in rows for tag in row["tags"]}
    # A panel maker's formed gutter bills by part under [cladding_trim]; every other by the foot.
    authored = {element.tag for storey in catlin_model.plan.storeys
                for element in catlin_model.plan.storey_elements(storey.tag)
                if isinstance(element, Downspout)
                or (isinstance(element, Gutter) and element.product not in FORMED_GUTTERS)}
    assert authored <= billed, sorted(authored - billed)
    assert any(tag.startswith("RF-GARAGE:") for tag in billed), \
        "the garage's derived eave gutter is aluminium somebody has to buy"

    for row in rows:
        if row["category"] in ("area_drain", "srw_cap_adhesive"):   # bought by the piece
            assert int(row["count"]) > 0, row
            continue
        assert float(row["length_ft"]) > 0 or float(row["aggregate_cubic_yards"]) > 0, row
    # SRW chart drain: 74.7 LF of leg axes + a stub per outlet column; a tube per 60 LF of cap.
    srw = {row["category"]: row for row in rows if row["category"].startswith("srw_")}
    assert 78.0 < float(srw["srw_drain"]["length_ft"]) < 80.0, srw
    assert srw["srw_cap_adhesive"]["count"] == 2, srw
    leaders = [row for row in rows if row["category"] == "downspout"]
    assert leaders
    # A leader is billed by its drop; its plan run is a point.
    assert all(float(row["length_ft"]) > 0 for row in leaders)
    wells = [row for row in rows if row["category"] == "drywell"]
    assert wells and all(float(row["aggregate_cubic_yards"]) > 0 for row in wells)


def test_edge_trim_bills_the_authored_runs_and_the_derived_roof_trim_by_the_foot(
        catlin_model, bom):
    """Fascia, soffit and flashing were billed only as solids/members — cubic feet of PVC,
    which is not how a fascia board is bought. Every authored edge run reaches the order,
    and so does the trim a roof derives along its own edges."""
    from typehaus.model.trim import EaveSoffit, Fascia, Flashing

    rows = bom["edge_trim"]
    billed = {tag for row in rows for tag in row["tags"]}
    authored = {element.tag for storey in catlin_model.plan.storeys
                for element in catlin_model.plan.storey_elements(storey.tag)
                if isinstance(element, (Fascia, EaveSoffit, Flashing))}
    assert authored, "fixture regression: the Catlin house lost its edge trim"
    assert authored <= billed, sorted(authored - billed)
    for row in rows:
        assert float(row["length_ft"]) > 0, row
    # The balcony's PVC fascia bills its authored path, mirrored (not primary) in solids.
    fascia = next(row for row in rows
                  if row["category"] == "fascia" and "TR-SG-FASCIA" in row["tags"])
    assert fascia["also_in_structural_solids"] and not fascia["also_in_framing"]
    # The garage roof's derived fascia boards bill too, mirrored in the framing cut list.
    derived = [row for row in rows if row["also_in_framing"]]
    assert any(tag.startswith("RF-GARAGE:") for row in derived for tag in row["tags"]), \
        "the garage's derived fascia/soffit is trim somebody has to buy"
    # A derived gutter must NOT appear here: `drainage` bills it, and one channel on two
    # orders is double-billing.
    assert not any(row["category"] == "gutter" for row in rows)
    # The derived drip edge, panel rake and closed ridge are Image II catalog pieces now:
    # they leave edge_trim and bill once per run in `cladding_trim`.
    assert not any(row["category"] == "drip_edge" for row in rows)
    assert not any("-drip-edge-" in tag for row in rows for tag in row["tags"])
    faces = {f"{roof.tag}:{m.child_key[:-len('-drip-edge-face')]}"
             for roof in catlin_model.roofs for m in roof.members
             if m.category == "drip_edge" and m.child_key.endswith("-face")}
    assert faces
    roof_tags = {tag for row in bom["cladding_trim"] if row["kind"] == "roof"
                 for tag in row["tags"]}
    house_rakes = {tag for tag in faces if tag.startswith("RF-HOUSE:rake")}
    assert faces - house_rakes <= roof_tags


# --- openings, envelope, stairs -----------------------------------------------------------

def test_openings_bill_by_type_and_cover_every_opening(catlin_model, bom):
    """A-601 drew this schedule all along; it just never reached the BOM."""
    rows = bom["openings"]
    hatches = {a.tag for a in catlin_model.attic_accesses}  # ceiling hatch kits (#173)
    assert sum(int(row["count"]) for row in rows) == len(catlin_model.openings) + len(hatches)
    assert {tag for row in rows for tag in row["tags"]} == {
        opening.tag for opening in catlin_model.openings} | hatches
    assert {"door", "window"} <= {row["kind"] for row in rows}
    # DoorType.function rides on the row so an [allowances] driver can filter on it.
    types = {t.tag: t for t in catlin_model.plan.library.door_types}
    for row in rows:
        want = types[row["type"]].function if row["kind"] == "door" and row["type"] else None
        assert row["function"] == want
    assert any(row["function"] == "closet" for row in rows)


def test_envelope_bills_more_than_the_sheathing(bom):
    """`sheet_goods` bills exactly one layer function. Insulation, drywall, cladding and the
    WRB are most of the envelope by area and were reaching no order at all."""
    functions = {row["function"] for row in bom["envelope_layers"]}
    assert {"insulation", "cladding", "membrane"} <= functions
    assert "sheathing" in functions
    # The overlap with sheet_goods is flagged, so a caller summing both cannot double-count —
    # and only where there IS one. `sheet_goods_takeoff` walks walls, roofs and floor systems
    # and has never walked a slab-family solid, so the base courses and platform layers bill
    # here and nowhere else. Flagging them would point a reader at a row that does not exist.
    sheathing = [row for row in bom["envelope_layers"] if row["function"] == "sheathing"]
    assert sheathing
    from typehaus.resolve.solid_categories import in_slab_family

    assert all(row["also_in_sheet_goods"] for row in sheathing
               if not in_slab_family(row["scope"]))
    assert not any(row["also_in_sheet_goods"] for row in sheathing
                   if in_slab_family(row["scope"]))
    assert not any(row["also_in_sheet_goods"] for row in bom["envelope_layers"]
                   if row["function"] != "sheathing" and row["scope"] != "ceiling")


def test_a_roof_ceiling_bills_off_the_bearing_plane_not_the_deck(catlin_model, bom):
    """A roof's ``default_lining`` and its layers' ``CavityFill`` were read by nothing.

    The roof loop walked bare ``assembly.layers``, so the gypsum ceiling under ROOF's
    rafters, its 5.5" cavity batts, and the garage attic's blown fill all reached no order —
    the same class of miss as ``ceiling_below`` above, one plane further up.

    The plane matters as much as the fact. ``surface_area_m2`` is sloped AND runs out to the
    fascia; a ceiling stops at the bearing wall, and on a truss it lies flat. The garage is
    the clean case: 24'-0" square inside its bearings, 26'-8" square once the 1'-4" eaves are
    on, so billing the ceiling off the deck would order 30% too much of it."""
    from typehaus.resolve.roof_geometry import roof_ceiling_area_m2

    rows = [row for row in bom["envelope_layers"] if row["scope"] == "roof ceiling"]
    assert rows, "roof default_lining and cavity fill reached no order"

    garage = next(roof for roof in catlin_model.roofs if roof.tag == "RF-GARAGE")
    # Trussed: flat bottom chord, so the pitch never enters the ceiling area.
    assert roof_ceiling_area_m2(catlin_model, garage) * 10.7639 == pytest.approx(576.0, abs=0.5)
    assert garage.surface_area_m2 > roof_ceiling_area_m2(catlin_model, garage)

    blown = [row for row in rows if row["material"] == "blown-fiberglass"]
    assert len(blown) == 1, "the garage attic fill is a cavity, not a layer"
    assert blown[0]["function"] == "insulation (cavity)", "must read as the wall path does"
    assert float(blown[0]["net_area_sqft"]) == pytest.approx(576.0, abs=0.5)

    house = next(roof for roof in catlin_model.roofs if roof.tag == "RF-HOUSE")
    # Rafter-framed: the lining follows the slope, so the same bearing rectangle is lifted
    # by the slope factor — but it still stops short of the deck's overhung area.
    house_ceiling = roof_ceiling_area_m2(catlin_model, house)
    assert house_ceiling > 0.0
    assert house_ceiling < house.surface_area_m2

    # Only cavity fill is left on this plane: the board under it is a ceiling and bills
    # between the walls (test_ceiling_board_bills_between_the_walls_once).
    assert {row["function"] for row in rows} == {"insulation (cavity)"}


def test_stair_finish_bills_treads_risers_and_landings(catlin_model, bom):
    """Stringers bill as lumber through `framing`; a milled tread is a different order from
    a different supplier, counted by the piece."""
    rows = {row["stair"]: row for row in bom["stair_finish"]}
    assert set(rows) == {stair.tag for stair in catlin_model.stairs}
    for stair in catlin_model.stairs:
        row = rows[stair.tag]
        surfaces = len([m for m in stair.members if m.category in ("tread", "winder")])
        assert int(row["treads"]) == surfaces
        # The riser boards the flight actually resolved (Stair.riser_thickness).
        assert int(row["risers"]) == len([m for m in stair.members if m.category == "riser"])
    # The U-stairs have landing decks; the winder stair's boxes are winder treads instead.
    assert int(rows["ST-B2M"]["landing_decks"]) == 2
    assert int(rows["ST-S2A"]["landing_decks"]) == 0


def test_ceiling_board_bills_between_the_walls_once(catlin_model):
    """Ceiling board bills off the rooms' ceilings plus faces no Room claims, never a deck's
    or roof's gross outline: that ran the board over every wall top (~630 SF on catlin), and
    the room liners billed twice. A liner's sheet row mirrors its priced SF row."""
    from typehaus.takeoff.ceiling_areas import ceiling_area_m2, unroomed_ceilings

    bom = bill_of_materials(catlin_model)

    def board(ceilings) -> float:
        return sum(area for layers, area in ceilings
                   if any(layer.material_ref == "gwb" for layer in layers)) * 10.7639

    rooms = board((c.layers, ceiling_area_m2(catlin_model, c))
                  for c in catlin_model.ceilings)
    halls = board((p.layers, p.area_m2) for p in unroomed_ceilings(catlin_model))
    assert 100 < halls < 120  # FO-A-HALL's sloped attic ceiling, ~109 SF
    ceiling = {(row["scope"], row["material"]): row for row in bom["sheet_goods"]
               if row["scope"].startswith("ceiling")}
    assert float(ceiling[("ceiling", "gwb")]["net_area_sqft"]) == pytest.approx(
        rooms + halls, abs=0.5)
    assert not any(row["material"] == "gwb" for row in bom["envelope_layers"]
                   if "ceiling" in row["scope"])

    liners = {row["material"]: row for row in bom["envelope_layers"]
              if row["scope"] == "ceiling" and row["also_in_sheet_goods"]}
    for (scope, material), row in ceiling.items():
        if scope == "ceiling lining":
            assert row["also_in_envelope_layers"]
            assert row["net_area_sqft"] == pytest.approx(liners[material]["net_area_sqft"])
    # RM-B-WORKSHOP's own Type X replaces the deck's board; it does not bill on top of it.
    workshop = sum(ceiling_area_m2(catlin_model, c) for c in catlin_model.ceilings
                   if c.room_ref == "RM-B-WORKSHOP")
    assert float(ceiling[("ceiling lining", "gwb-x")]["net_area_sqft"]) == pytest.approx(
        workshop * 10.7639, abs=0.5)

def test_conductors_bill_beside_the_raceway_they_pull_through(catlin_solar_model):
    """`conduit_takeoff` bills the pipe and none of the wire, so an estimate built on it
    buys half an electrical rough-in. Labelled an estimate, because a conduit run carries no
    circuit assignment in the model."""
    from typehaus.takeoff.raceways import conductor_takeoff

    rows = conductor_takeoff(catlin_solar_model)  # the variant has trunks naming no circuit
    assert rows and all(float(row["length_ft"]) > 0 for row in rows)
    assert all("estimate" in str(row["basis"]) for row in rows)
    assert {int(row["poles"]) for row in rows} == {1, 2}


# --- rainscreen base closure ---------------------------------------------------------------

def test_bug_screens_bill_the_exterior_perimeter_once_not_once_per_storey(catlin_model, bom):
    """The base screen closes the *bottom* of a rainscreen cavity. The cladding runs past
    every floor line uninterrupted, so a house with three storeys of the same wall still has
    one screened base — billing per wall would order three times what is installed.

    Reconciled against the walls themselves: exactly the walls whose cavity starts at their
    own base, which on catlin is the main-storey perimeter (the garage has no rainscreen
    cavity), with the stock laps the U is cut with.
    """
    from typehaus.resolve.rainscreen_closures import (
        BUG_SCREEN_LAP_IN,
        base_run_spans,
        cavity_base_run,
        screens_rainscreen_base,
    )

    rows = {row["kind"]: row for row in bom["bug_screens"]}
    base = rows["BASE_SCREEN"]
    screened = [wall for wall in catlin_model.walls
                if screens_rainscreen_base(catlin_model, wall)]
    runs = [run for wall in screened if (run := cavity_base_run(catlin_model, wall))]
    # Each run stops at a door reaching the base, so it is laid per stretch.
    spans = [span for run in runs for span in base_run_spans(catlin_model, run.wall, run)]
    laps = (int(base["count"]) - len(spans)) * BUG_SCREEN_LAP_IN * 0.0254
    expected = (sum(b - a for a, b in spans) + laps) * 3.280839895
    assert float(base["length_ft"]) == pytest.approx(expected, abs=0.2)
    assert base["tags"] == sorted(wall.tag for wall in screened)
    # Every screened wall is a ground-tier one (the main perimeter and the court's LP face);
    # nothing stacked on a rainscreen qualifies.
    assert {wall.storey for wall in screened} == {"main", "basement"}


def test_bug_screen_rows_are_one_per_kind(bom):
    """One order line per kind of closure — never one per wall or per storey."""
    rows = bom["bug_screens"]
    kinds = [row["kind"] for row in rows]
    assert sorted(kinds) == ["BAND_OUTLET_STRIP", "BASE_SCREEN", "PANEL_END_STRIP"]
    assert all(float(row["length_ft"]) > 0 for row in rows)
    assert all(row["material"] == "perforated-aluminum-insect-closure" for row in rows)


def test_the_bom_is_json_and_its_section_keys_are_the_uis_contract(bom):
    """The browser renders this payload directly (``/bom``, ``OfflineEngine.bom_json``, and
    ``ui/src/model/engineBom.ts``) — it no longer computes a bill of its own. Two things it
    depends on, neither of which anything else pins:

    * the payload survives ``json.dumps`` unchanged, because that is literally the transport;
    * the section keys are exactly this set, because ``engineBom.ts``'s SECTION_GROUPS
      arranges them by name. A renamed section would silently fall into its "Other" bucket
      and a dropped one would vanish from the view.
    """
    import json

    round_tripped = json.loads(json.dumps(bom))
    assert round_tripped == bom, "the BOM must survive its own transport"

    assert set(bom) == {
        # Structure. `fabricated_members` is not a quantity: it re-presents the made-to-
        # order rows of `framing` with the overall length, clear span and end bearing a
        # fabricator's order needs (→ takeoff/fabrication.py).
        "framing", "framing_by_size", "fabricated_members", "structural_solids",
        # Rolled steel members by the FOOT of a named AISC section — its own section since
        # 2026-09-20, and its members are taken OUT of `structural_solids`: a $/cy rate
        # cannot tell two angles of the same bounding box apart, and billed a lintel at $0.
        "steel_members",
        # Reinforcing steel by the pound — its own section since 2026-09-03, when it stopped
        # riding invisibly inside the [concrete]/[wall_structure] $/cy rates.
        "reinforcement",
        "sheet_goods",
        "construction_returns", "hardware", "footing_bedding",
        # The over-dig and wall drain columns (takeoff/excavation.py).
        "excavation",
        # Escape wells and concrete-wall window bucks (decision #172).
        "window_wells",
        # The sill seal under the bearing plates: its own section because
        # `construction_returns` reconciles 1:1 with the resolved returns.
        "sill_gaskets",
        # Monolithic wall structure: the concrete/masonry wall cores that
        # frame no members and are not solids, so no other section could see them.
        "wall_structure",
        # Envelope & openings
        "envelope_layers", "wood_surfaces", "shelving",
        # The milling schedule — the same wood as a rough-stock cut list.
        "hardwood",
        # The work surfaces, by the square foot a slab yard quotes. Not in
        # `wood_surfaces` and not in `placeables`: the boxes under a top bill as
        # carcasses, and the slab each cabinet SYMBOL draws billed nothing at all.
        "countertops",
        "cladding_trim",
        # Metal-wall sleeves, boots and mounts off the PenetrationStandard (decision #142).
        "wall_penetrations",
        "column_trim",
        # A spiral stair bought whole.
        "stair_kits",
        # Base and door casing by the LF, off the TrimStandard (takeoff/interior_trim.py).
        "interior_trim",
        "glazing_panels", "glazing_trim", "edge_trim", "roofing",
        # Self-adhered membrane over framing tops, by the foot of member.
        "member_protection",
        # Firestop sealant by the foot of fireblock penetration.
        "fireblock_sealant", "drywall_trims", "trim_paint",
        # Self-regulating heater cable by the foot of run traced.
        "freeze_protection",
        "bug_screens", "openings", "floor_finishes", "stair_finish", "stair_treads", "railings",
        # Mechanical & plumbing
        "pipe_runs", "pipe_fittings", "plumbing_specialties", "install_parts", "pipe_insulation",
        "linesets", "appliance_vents",
        "ducts", "duct_fittings", "duct_insulation", "duct_parts", "duct_supports",
        "duct_sealing", "equipment_hangers", "sleeves", "floor_heat", "drainage",
        # Planting — illustrative, counted, unpriced (takeoff/planting.py)
        "planting",
        # Electrical
        "electrical_devices", "panel_schedule", "service_load", "conduit", "conductors",
        # Raceway parts and device boxes by the piece (decision #93).
        "conduit_fittings", "electrical_boxes", "grounding", "grounding_conductors",
        # NEC field labels by the each (resolve/electrical_labels.py).
        "electrical_labels",
            # `solar_modules` is the list view of `solar["by_product"]` that
            # [solar_modules] prices — every ESTIMATE_PLANS entry reads a list, and `solar`
            # is a dict of summaries. Both keys ship: the dict is the UI's contract.
            "solar", "solar_modules", "backup_power",
        # Lighting
        "luminaire_schedule", "lighting_controls", "light_runs", "light_run_materials",
        "lighting_load", "track_lighting_materials",
        # Data & low-voltage
        "data_devices", "data_raceways", "poe_budget",
        # Placeables
        "placeables",
    }, "add the new section to ui/src/model/engineBom.ts SECTION_GROUPS in the same change"
