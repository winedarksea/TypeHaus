"""The eight families that were resolved for months and reached no order.

The original TODO item's premise was stale — hangers, connectors, sill anchors and screws
*do* bill, and 15 tests pin them. The real gaps were elsewhere, and this file covers them:
plumbing, ducts, sleeves, footing beddings, openings, non-sheathing envelope layers, floor
finishes and stair treads.

The coverage *gate* lives in ``test_framing_takeoff.py`` beside the section list it extends;
this file is the per-section behaviour behind it.
"""

from __future__ import annotations

import pytest

from typehaus.takeoff.bom import bill_of_materials

_M2_TO_FT2 = 10.7639104


@pytest.fixture(scope="module")
def bom(catlin_model):
    return bill_of_materials(catlin_model)


# --- railings: the run, the frame, and what fills it ---------------------------------------

def test_railing_rows_still_bill_every_guard_by_its_run(bom):
    """``length_ft`` is what prices a railing and none of the new columns may disturb it:
    ten authored railings, grouped by product and storey, at their plan run.

    RL-SG-PORCH replaced the porch's masonry parapet, but the ``style == "masonry"`` group
    this test excludes is not empty any more: on 2026-09-11 the breezeway's guard moved into
    the screen line, so W-BW-SCREEN is a wall doing a guard's job and bills as one row. It
    prices at zero here by design — its volume already billed through ``wall_structure`` —
    which is what keeps a wall-as-guard from being ordered twice."""
    rows = [row for row in bom["railings"] if row["style"] != "masonry"]
    # The flight guard stops at the newel; RL-A-FLIGHT-SKIRT closes the band under it.
    # 19 since 2026-10-13: RL-BW-GARAGE-E left with the garage's interior landing; 20 since
    # 2026-10-30, with ST-SG-PORCH's ADA handrail RL-SG-PSTAIR-HR; 21 since 2026-10-31, when
    # RL-S-STAIRHEAD's partition leg became RL-S-STAIRHEAD-N; 23 since 2026-11-04, when the
    # porch guard split at its four cast columns (six pieces) and the two PTHRESH cheeks left;
    # 22 since 2026-11-05, when W-S-WELL-KNEE replaced RL-S-STAIRHEAD-N; 23 since 2026-11-27,
    # when RL-SG-PORCH-GATE (the court ladder's exit leaf) split off RL-SG-PORCH's east end;
    # 22 since 2026-12-06, when the ladder moved to a porch hatch and the gate went.
    assert sum(int(row["count"]) for row in rows) == 22
    masonry = [row for row in bom["railings"] if row["style"] == "masonry"]
    assert [row["tags"] for row in masonry] == [["W-BW-SCREEN"]]
    assert all(row["post_count"] == 0 and row["bracket_count"] == 0 for row in masonry), \
        "a wall-as-guard buys no posts and no bracket kits"
    by_type = {}
    for row in rows:
        by_type[row["type"]] = by_type.get(row["type"], 0.0) + float(row["length_ft"])
    # 40.3, not 38.3: RL-SG-BALCONY's two side legs each run 12" longer, since the balcony's
    # front plane sits south of the porch's.
    #
    # Split in two on 2026-09-03: RL-SG-PORCH became a SURFACE guard on its own type_ref
    # (its west and east legs land on 12" concrete wall tops and buy no bracket kit), and
    # the fascia type is the balcony's alone.
    #
    # The surface product went 36.3 -> 42.7 LF on 2026-09-03 and over five runs, not one:
    # RL-SG-PORCH LOST 3.0 (33.3) when its east leg opened for ST-SG-PORCH, and the stair
    # brought 3.7 each of PSTAIR-S/N and 1.0 each of PTHRESH-S/N. Splitting that leg on
    # 2026-09-04 moved 5.2 LF from RL-SG-PORCH to RL-SG-PORCH-NE and changed the TOTAL by
    # nothing: the doorway is 3'-0" wherever it sits in the run. Six runs now, still 42.7.
    # `length_ft` is the PLAN run of the path, so the two raked PSTAIR runs read ~1.9 LF
    # light between them against the rail actually cut — flagged on the price row.
    #
    # 42.7 again since 2026-09-16: for one day the porch deck's north edge sat 4.685" south
    # (1" off W-B-BRICK's face), which took 0.78 LF off RL-SG-PORCH's west leg and the NE
    # stub. The wythe dropped to -8" instead and the deck went back to the cladding line.
    #
    # 40.8, not 40.3, since 2026-09-03: RL-SG-BALCONY follows the deck edge, and
    # `joist_cantilever_in` went 6" -> 9" so the plank drips clear of the 12" columns
    # instead of onto them. The U gained 3" on each of its two side legs.
    #
    # 38.8 / 40.7 since the 17'-0" court (2026-09): both front legs lost exactly the 2'-0"
    # the court did — RL-SG-BALCONY 21'-6" -> 19'-6" (8'-3" to 27'-9", sides 9'-8" each),
    # RL-SG-PORCH's south leg 19'-0" -> 17'-0" (9'-6" to 26'-6"). No side leg moved.
    #
    # 39.95 since 2026-10-30: ST-SG-PORCH widened north 36" -> 45", so its doorway in the
    # east leg grew 9" and RL-SG-PORCH-NE lost 0.75 LF. The raked runs kept their length.
    #
    # 40.41 since 2026-10-31: the doorway closed to the stair guards' lines, 2 3/4" inside
    # each flight edge, so RL-SG-PORCH and -NE each gained 2 3/4" (one post per junction).
    # Rear mounts stop 2 3/16 inches short of the sheet: 462.875 inches of guard datum.
    assert by_type["RAILING-EXT-ALUMINUM-FASCIA"] == pytest.approx(38.6, abs=0.05)
    # 40.6 since 2026-11-04: the porch deck's north edge followed W-B-BRICK 3/8" north.
    # Landing-mounted stair foot bases extend both guards by 3 inches net.
    # 36.8 later that day: the columns are the porch guard's posts, so the four 12" spans
    # through them, the PTHRESH cheeks and the plank's corners left the run.
    assert by_type["RAILING-EXT-ALUMINUM-SURFACE"] == pytest.approx(36.8, abs=0.1)
    # 27.3 for RAILING-INT-STAIR-GUARD: RL-M-STAIRHEAD's 4 1/2" and RL-A-STAIR's run joined the
    # group, but the well's east leg is inside the roof past x=29'-4 1/2" (a 42" guard's top
    # at 282" meets the roof underside there) and carries nothing — a raked ToRoof partition,
    # W-A-GC-S, closes that stretch instead, since the east edge has no R312.1.1 walking
    # surface to guard. RL-A-FLIGHT-GUARD's 10'-0" raked run down ST-S2A's open side (its own
    # handrail, role="guard_and_handrail", billed once) makes up the rest. The guard product
    # bills by its RUN, so a shorter run must bill shorter — the failure mode this test
    # catches is a railing that quietly keeps billing a length it no longer runs.
    # 22.5 since 2026-09-16: the attic well's south edge moved to y=5'-4" and the two rails
    # stopped overlapping — RL-A-FLIGHT-GUARD ends at the 26'-5 3/8" newel (10'-0" -> 6'-0")
    # and RL-A-STAIR starts at the head (x 22'-5 3/8", plus a 5 5/8" return).
    # 22.1 since 2026-09-23: RL-M-STAIRHEAD's 0.4 LF left with it.
    # 26.2 since 2026-09-25: RL-S-STAIRHEAD's 4'-2" leg along ST-M2S's well partition.
    # 26.3 since 2026-09-28: FO-A-STAIR's header went 3/4" west for ST-S2A's head riser
    # board, and RL-A-STAIR with it.
    # 32.7 for 2026-10-08 (a 21 5/8" return and a full ten-foot flight guard); 26.8 since
    # 2026-10-09: the deck edge is the flight's south face, so RL-A-STAIR is one 8'-0 1/8"
    # line and RL-A-FLIGHT-GUARD stops at the 25'-5 1/8" newel (6'-0"). 26.5 since
    # 2026-10-31: the second-storey well's three legs each stop 1.518" short at a shared
    # corner post, where their fascia bracket lines meet. 26.1 since 2026-10-31: RL-A-STAIR
    # stops 5 1/2" further west under the heel-anchored roof plane (decision #109). 21.5
    # since 2026-11-05: W-S-WELL-KNEE took RL-S-STAIRHEAD-N's 4'-0 1/2" and 6" of the head.
    # 19.8 since 2026-11-15: RL-A-FLIGHT-GUARD's newel moved east, under the study ceiling.
    assert by_type["RAILING-INT-STAIR-GUARD"] == pytest.approx(19.8, abs=0.1)
    # 45.6 over four storey groups, and this is the catch-all: every guard or handrail that
    # names no `type_ref` lands here. RL-A-HANDRAIL's 13.0 runs beside ST-S2A's winder fan as
    # well as its straight flight (per R311.7.8.2, measured by `code.R311_7_8_handrail`
    # rather than read off `continuous=True`); RL-G-SERVICE adds 3'-8" on the garage stair;
    # the two main-storey and two second-storey stair handrails make up 29.0 between them.
    #
    # 36.7 -> 45.6 on 2026-09-11: RL-BW-ENTRY and RL-BW-GARAGE-E joined the main group with
    # the extruded garage. **Both are EXTERIOR guards sitting in the untyped bucket**, which
    # is a gap rather than a design — they price off the catch-all rate in prices.toml
    # instead of an aluminium guard product — and it is recorded here so the number moving
    # is what says so.
    #
    # 47.3 since 2026-09-16: RL-A-FLIGHT-SKIRT's 1'-8 3/8" raked panel under the attic deck.
    # 47.5 since 2026-09-28: RL-G-SERVICE and the two upper-flight rails reach their lowest
    # riser, one head riser board further out (3/4" + 3/4" + 1 1/4").
    # The handrail wraps both outer turn faces (50.8 for 2026-10-08, the skirt gone).
    # 52.3 since 2026-10-09: the skirt is back under the newel (+1.7), and the 48 1/4"
    # turn takes 2" off the handrail.
    # 42.9 later that day: ST-B2M's two rails left for RAILING-INT-TI-HANDRAIL-42 (9.9 LF,
    # the W rail now running to the top nosing), and the dark-steel rails moved 3/8" off
    # their walls for R311.7.8.2's clearance.
    # 9.7 since 2026-10-13: the W rail stops 3 1/8" short, where W-M-STRW's face ends.
    # 9.5 since 2026-10-21: the W rail's return moved 1 1/2" north to the L's corner studs.
    # 39.9 since 2026-10-13: RL-BW-GARAGE-E's 3'-0" left with the garage's interior landing,
    # and RL-G-SERVICE's run went 3'-7 3/4" -> 3'-7 1/4" (head to its new 1 1/2" return).
    # The attic handrail's 10 3/8" lead-in clears WIN-S-STUDY3's lower jamb.
    # 2026-10-22: the dark-steel handrails carry RAILING-INT-ALUM-HANDRAIL; the
    # untyped bucket keeps the rest. Their sum is the same 40.8 LF.
    # 41.8 since 2026-11-08: RL-A-HANDRAIL's return moved south of WIN-S-STUDY3's new jamb.
    # 2026-11-15: nothing is untyped. RL-BW-ENTRY is a wall rail (5.6) and RL-A-FLIGHT-SKIRT
    # a panel (1.7, 3.3 since its newel moved east); the interior handrails keep 34.2.
    assert "(untyped railing)" not in by_type
    assert by_type["RAILING-INT-ALUM-HANDRAIL"] == pytest.approx(34.2, abs=0.1)
    assert by_type["RAILING-EXT-ALUM-HANDRAIL"] == pytest.approx(5.6, abs=0.1)
    assert by_type["RAILING-INT-SKIRT-PANEL"] == pytest.approx(3.3, abs=0.1)
    assert by_type["RAILING-INT-TI-HANDRAIL-42"] == pytest.approx(9.5, abs=0.1)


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


def test_panel_infill_is_billed_by_its_lite_not_as_a_picket(catlin_model_ro):
    """A synthetic raked panel guard retains coverage after Catlin's skirt is removed."""
    from _railing_fixtures import infill_of, railing, resolve_railings

    from typehaus.quantities import inch
    from typehaus.takeoff.railings import railing_takeoff

    stair = next(s for s in catlin_model_ro.stairs if s.tag == "ST-S2A")
    path = catlin_model_ro.plan.by_tag("RL-A-FLIGHT-GUARD").path
    model = resolve_railings([railing("RL-PANEL", path=path, height=inch(18.75),
                                     serves_stair=stair.tag, infill="panel")], stairs=[stair])
    [row] = railing_takeoff(model)
    # A rake draws each bay as stepped bands, but a bay is one sheet.
    assert len(infill_of(model, "RL-PANEL")) > row["panel_count"] == 1
    assert row["panel_area_sqft"] > 0
    assert not row.get("baluster_count")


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


def test_every_finish_row_resolved_a_real_material(bom):
    """An UNKNOWN row is the feature — it surfaces a typo'd finish string — but the catlin
    house must not have one, or something is genuinely unbilled.

    ``finish: None`` is NOT that row and is deliberately excluded here. ``floor_finish_rows``
    emits one such row, once, naming every room that carries no finish at all — a different
    statement from "this string did not resolve", and one the catlin house now makes on
    purpose. It gets its own assertion below."""
    unknown = [row for row in bom["floor_finishes"]
               if not row["known"] and row["finish"] is not None]
    assert unknown == [], unknown
    assert {row["finish"] for row in bom["floor_finishes"] if "under" not in row} == {
        "catlin-theater-carpet", "catlin-carpet-raised", "lvp", "oak-floor-custom",
        "catlin-tile-limestone", "catlin-tile-kaleo-brick",
        "catlin-tile-jume-onyx-blue", "sealed-concrete",
        "catlin-rubber-stall-mat", "catlin-plant-vinyl-raised",
        "catlin-vinyl-gatsby", None}


def test_the_unfinished_rooms_are_the_two_attic_lofts_and_bill_nothing(bom):
    """The unfinished attic rooms carry no floor finish: bulk storage walks on FS-ATTIC's
    plywood and nothing goes over it. The row exists so the floor is not silently missing
    from the schedule — but it orders zero, because there is nothing to order.

    ** 2026-09-09: 965.3 -> 609.5 SF, and RM-A-STUDIO LEFT THIS ROW. ** The studio took
    sheet vinyl over a plain `plywood-subfloor` deck (storeys/attic_studio.py), which
    retired both the sanded-panel premium and the sealer allowance it used to need. What is
    left here is the two genuinely unfinished lofts. RM-A-STUBATH is billed separately
    (`catlin-vinyl-gatsby` since 2026-11-03), and FO-A-HALL's stair-hall void left the
    schedule entirely because there is no deck there.

    This row is asserted on its area AND separately on ordering zero AND on its room list:
    any one of the three alone would read a real change as a saving."""
    row = next(row for row in bom["floor_finishes"] if row["finish"] is None)
    assert row["rooms"] == ["RM-A-EAST-UNFIN", "RM-A-POCKET"]
    # 564.1 between finish faces (607.6 while the clear face was axis-derived); 559.0 net
    # of the ERV/vent/radon chases through RM-A-POCKET's and RM-A-EAST-UNFIN's floor, and
    # 559.6 after the 1/2" walls moved the attic faces (2026-10-23); 556.2 once System 1's
    # air handler moved onto RM-A-EAST-UNFIN's deck and its four duct chases cut it (2026-11-11).
    assert float(row["net_area_sqft"]) == pytest.approx(556.2, abs=0.5)
    assert float(row["order_area_sqft"]) == 0.0


def test_floor_finish_rows_match_the_authored_room_groups(catlin_model, bom):
    rows = {row["finish"]: row for row in bom["floor_finishes"] if "under" not in row}
    assert set(rows["lvp"]["rooms"]) == {
        "RM-M-LIVING", "RM-M-STUDY-CLOSET", "RM-M-PANTRY", "RM-M-BATH1",
        "RM-M-LAUNDRY", "RM-M-MUDROOM", "RM-M-MECH", "RM-M-MUD-CLOSET"}
    lvp_area = sum(room.field_area_m2 for room in catlin_model.rooms
                   if room.floor_finish == "lvp") * _M2_TO_FT2
    assert float(rows["lvp"]["net_area_sqft"]) == pytest.approx(lvp_area, abs=0.05)
    assert set(rows["catlin-theater-carpet"]["rooms"]) == {"RM-B-PLAY-N"}
    assert set(rows["catlin-carpet-raised"]["rooms"]) == {
        "RM-M-BED", "RM-M-CLOSET", "RM-S-BED1", "RM-S-BED2", "RM-S-BED3"}
    assert set(rows["oak-floor-custom"]["rooms"]) == {
        "RM-A-STUDY", "RM-S-STUDY2", "RM-S-SUITE", "RM-S-CLOSET",
        "RM-S-HALL", "RM-S-NCLOSET"}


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
    # Three lineset sizes stay three rows: the liquid line is in the key.
    assert len([row for row in rows if row["system"] == "refrigerant"]) == 3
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
    from typehaus.model.trim import Downspout, Gutter

    rows = bom["drainage"]
    billed = {tag for row in rows for tag in row["tags"]}
    # A catalog gutter (`Gutter.product`) bills by part under [cladding_trim] instead.
    authored = {element.tag for storey in catlin_model.plan.storeys
                for element in catlin_model.plan.storey_elements(storey.tag)
                if isinstance(element, Downspout)
                or (isinstance(element, Gutter) and element.product is None)}
    assert authored <= billed, sorted(authored - billed)
    catalog = {element.tag for storey in catlin_model.plan.storeys
               for element in catlin_model.plan.storey_elements(storey.tag)
               if isinstance(element, Gutter) and element.product is not None}
    assert catalog and not catalog & billed, sorted(catalog & billed)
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


def test_ceiling_board_bills_between_the_walls_once(catlin_model, bom):
    """Ceiling board bills off the rooms' ceilings plus faces no Room claims, never a deck's
    or roof's gross outline: that ran the board over every wall top (~630 SF on catlin), and
    the room liners billed twice. A liner's sheet row mirrors its priced SF row."""
    from typehaus.takeoff.ceiling_areas import ceiling_area_m2, unroomed_ceilings

    def board(ceilings) -> float:
        return sum(area for layers, area in ceilings
                   if any(layer.material_ref == "gwb" for layer in layers)) * 10.7639

    rooms = board((c.layers, ceiling_area_m2(catlin_model, c)) for c in catlin_model.ceilings)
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
    # RM-B-ESS lines its lid with TWO 5/8" Type X layers.
    ess = next(room for room in catlin_model.rooms if room.tag == "RM-B-ESS")
    assert float(ceiling[("ceiling lining", "gwb-x")]["net_area_sqft"]) == pytest.approx(
        2 * ess.area_m2 * 10.7639, abs=0.5)

def test_conductors_bill_beside_the_raceway_they_pull_through(bom):
    """`conduit_takeoff` bills the pipe and none of the wire, so an estimate built on it
    buys half an electrical rough-in. Labelled an estimate, because a conduit run carries no
    circuit assignment in the model."""
    rows = bom["conductors"]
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
        "linesets",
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
