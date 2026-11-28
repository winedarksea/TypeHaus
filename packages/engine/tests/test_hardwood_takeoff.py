"""The milling schedule — yield arithmetic, glue-up flagging, and the no-double-billing
contract (→ takeoff/hardwood.py).

Two things are being defended here. The first is that this section is a **view**: it
re-presents wood that is already ordered somewhere else, and a row that mirrors another
section has to say so, or a caller summing sections buys the same oak twice. The second is
that rough stock is not finished stock — a schedule that reported finished dimensions to a
sawyer would under-order every piece in the house.
"""

from __future__ import annotations

import pytest

M_TO_IN = 39.37007874


@pytest.fixture(scope="module")
def rows(catlin_model_ro):
    from typehaus.takeoff.hardwood import hardwood_takeoff

    return hardwood_takeoff(catlin_model_ro)


@pytest.fixture(scope="module")
def supply(catlin_model_ro):
    """The widest board a row was laid up against: its stock's own, else the house's 18"."""
    widths = {m.tag: m.max_board_width_in for m in catlin_model_ro.plan.library.materials}
    return lambda row: widths.get(row["material"]) or 18.0


def _use(rows, name):
    return [row for row in rows if row["use"] == name]


# --- the view contract ---------------------------------------------------------------------

def test_every_shared_row_declares_where_it_really_bills(rows):
    """``wood_surfaces``'s contract, followed: a mirror row names its primary section.

    Only the stools and the shelf boards are this section's own — everything else (the
    ash and walnut tops included) the BOM already orders under another name.
    """
    mirrors = ("also_in_framing", "also_in_stair_finish", "also_in_wood_surfaces",
               "also_in_floor_finishes", "also_in_envelope_layers",
               "also_in_structural_solids", "also_in_countertops", "also_in_interior_trim",
               "also_in_placeables")
    for row in rows:
        own = row["use"] in ("window stool", "shelf") and not row.get("also_in_countertops")
        flagged = any(row.get(flag) for flag in mirrors)
        assert own != flagged, (
            f"{row['use']} / {row['material']}: a row is either this section's own or a "
            f"mirror of another, never both and never neither")


def test_the_schedule_is_declared_unpriced(rows):
    """It reaches the BOM but never the estimate — the fabrication labour is an allowance."""
    from typehaus.cli.prices import UNPRICED_VIEWS

    assert "hardwood" in UNPRICED_VIEWS
    assert rows, "catlin resolves hardwood; the waiver is not covering an empty section"


def test_coverage_rows_reconcile_with_wood_surfaces_to_the_digit(rows, catlin_model_ro):
    """Area and board feet come straight off the ``wood_surfaces`` row, never re-derived."""
    from collections import defaultdict

    from typehaus.takeoff.hardwood import _COVERAGE_KINDS
    from typehaus.takeoff.wood_surfaces import wood_surfaces_takeoff

    source = defaultdict(list)
    for row in wood_surfaces_takeoff(catlin_model_ro):
        entry = _COVERAGE_KINDS.get(row["kind"])
        if entry is not None:
            source[(row["material"], entry[0])].append(
                (row["order_area_sqft"], row["board_feet"]))
    coverage = [row for row in rows if row["pieces"] is None]
    assert coverage
    actual = defaultdict(list)
    for row in coverage:
        actual[(row["material"], row["use"])].append(
            (row["coverage_sqft"], row["rough_board_feet"]))
    for key, quantities in actual.items():
        assert sorted(quantities) == sorted(source[key]), key


def test_a_panelling_band_with_no_species_stays_out(rows):
    """``wood_surfaces`` carries the sauna's tile splash; a milling schedule must not."""
    assert all(row["species"] is not None for row in rows)
    assert "tile" not in {row["material"] for row in rows}


def test_factory_oak_floor_stays_priced_and_visible_but_out_of_custom_milling(starter_dir):
    """Species describes the surface; explicit sourcing decides whether a sawyer sees it."""
    from typehaus.resolve import resolve
    from typehaus.source import load_plan
    from typehaus.takeoff.finishes import floor_finish_rows
    from typehaus.takeoff.hardwood import hardwood_takeoff
    from typehaus.takeoff.wood_surfaces import wood_surfaces_takeoff

    loaded = load_plan(starter_dir)
    assert loaded.plan is not None
    model, findings = resolve(loaded.plan)
    assert not [finding for finding in findings if finding.severity.value == "error"]
    floor = next(row for row in floor_finish_rows(model) if row["finish"] == "oak")
    wood = next(row for row in wood_surfaces_takeoff(model) if row["material"] == "oak")
    material = next(item for item in model.plan.library.materials if item.tag == "oak")
    assert floor["order_area_sqft"] > floor["net_area_sqft"] > 0
    assert wood["species"] == "oak" and wood["net_area_sqft"] == floor["net_area_sqft"]
    assert material.finish == "strip-floor" and material.finish_thickness_in == 0.75
    assert material.requires_custom_milling is False
    assert hardwood_takeoff(model) == []


# --- rough-stock yield ----------------------------------------------------------------------

def test_rough_stock_always_exceeds_the_finished_piece(rows):
    """The whole reason the section exists. Width loss to straight-lining and jointing, a
    defect-and-trim length allowance, and the stock's own thickness over the dressed one."""
    for row in _use(rows, "window stool") + _use(rows, "shelf") + _use(rows, "stair tread"):
        assert row["rough_board_feet"] > row["finished_board_feet"], row["use"]


def test_a_stool_is_scheduled_at_its_rough_size_from_five_quarter_stock(rows):
    stools = [row for row in _use(rows, "window stool") if row["material"] == "oak-stool"]
    # See test_millwork.py: 12 derive bought white oak (13 until WIN-S-BED3-N went,
    # 2026-11-16) and two circulation stools use it too. The east row's three are 1 1/4"
    # ash-stool-6q (test below).
    assert stools and sum(row["pieces"] for row in stools) == 14
    assert {row["species"] for row in stools} == {"oak"}
    for row in stools:
        assert row["nominal_stock"] == "5/4"
        assert row["nominal_quarters"] == 5
        assert row["milling_profile"] == "eased"
        assert row["layup"] == "one board"
        assert row["boards_per_piece"] == 1
        assert row["finished_thickness_in"] == pytest.approx(1.0)
        assert row["stock_note"] is None, "a 10\" stool comes off one 18\" board"


def test_ash_slabs_and_walnut_tops_are_cut_listed(rows):
    """Custom-milled countertops reach the mill; the stone stays the slab yard's."""
    tops = {tag: row for row in _use(rows, "countertop") for tag in row["tags"]}
    assert set(tops) == {"CT-M-LIV-E-N", "CT-M-BED-DESK"}
    # The owner's ash runs to ~11" (Material.max_board_width_in), so the 25" slab is three.
    slab = tops["CT-M-LIV-E-N"]
    assert slab["nominal_stock"] == "6/4"
    assert slab["layup"] == "edge-glued panel" and slab["boards_per_piece"] == 3
    assert slab["finished_thickness_in"] == pytest.approx(1.25)
    assert slab["finished_length_in"] == pytest.approx(114.625, abs=0.01)
    assert all(row["also_in_countertops"] for row in tops.values())
    # All five living-room stools are 6/4 ash: one ash thickness at the mill.
    ash = [row for row in _use(rows, "window stool") if row["material"].startswith("ash-")]
    assert sum(row["pieces"] for row in ash) == 5
    assert not any(row["also_in_countertops"] for row in ash), "own stock, not slab remnant"
    assert {row["nominal_stock"] for row in ash} == {"6/4"}


def test_the_yield_arithmetic_is_the_documented_one(rows):
    """Re-derived from the module's own named constants, so a silent change to either the
    width loss or the length allowance fails here rather than in a mill's invoice."""
    from typehaus.takeoff.hardwood import _LENGTH_ALLOWANCE, _WIDTH_LOSS_IN

    row = max(_use(rows, "window stool"), key=lambda r: r["pieces"])
    rough_sf = (row["pieces"] * (row["finished_width_in"] + _WIDTH_LOSS_IN)
                * row["finished_length_in"] * (1.0 + _LENGTH_ALLOWANCE) / 144.0)
    assert row["rough_surface_sqft"] == pytest.approx(round(rough_sf, 1), abs=0.05)
    assert row["rough_board_feet"] == pytest.approx(
        round(rough_sf * row["nominal_quarters"] / 4.0, 1), abs=0.05)


def test_a_tng_or_shiplap_face_exceeds_its_coverage(rows):
    """The tongue and the lap are face width the mill saws and the wall never sees."""
    liner = next(row for row in _use(rows, "wall liner"))
    assert liner["milling_profile"] == "shiplap"
    assert liner["rough_surface_sqft"] > liner["coverage_sqft"]
    floor = next(row for row in _use(rows, "floor"))
    assert floor["milling_profile"] == "T&G"
    assert floor["rough_surface_sqft"] > floor["coverage_sqft"]


def test_the_oak_floor_finally_carries_board_feet(rows):
    """It printed none until ``oak`` authored ``stock_bf_per_sqft`` — 4/4, so bf == sf."""
    floor = next(row for row in _use(rows, "floor"))
    assert floor["rough_board_feet"] == pytest.approx(floor["coverage_sqft"], abs=0.05)


# --- the glue-up flag -------------------------------------------------------------------

def test_a_panel_is_declared_only_when_no_ONE_BOARD_could_do_it(rows, supply):
    """The width test is on the ROUGH face, and the distinction is the whole flag.

    A mill has to find a board it can straight-line and joint DOWN to the finished face, so
    the question is never "is the finished piece under 18-inch" — it is "is the rough
    piece". The pantry is the case that proves it: 18" finished against an 18" supply reads
    clear on the finished number and is 3/4" short on the real one, so it lays up as two
    boards rather than one.
    """
    from typehaus.takeoff.hardwood import _WIDTH_LOSS_IN

    pantry = next(row for row in _use(rows, "shelf") if "SB-M-PANTRY" in row["tags"])
    assert pantry["finished_width_in"] == pytest.approx(18.0)
    assert pantry["layup"] == "edge-glued panel"
    assert pantry["boards_per_piece"] == 2
    assert pantry["board_width_in"] == pytest.approx(9.0)
    assert pantry["rough_width_in"] == pytest.approx(9.0 + _WIDTH_LOSS_IN)
    # And the rule, over every piece row: a panel is declared when and only when one board
    # of the declared supply could not yield the finished face.
    # The supply is the material's own `max_board_width_in` where it declares one.
    for row in rows:
        if row["layup"] not in ("one board", "edge-glued panel"):
            continue
        too_wide = row["finished_width_in"] + _WIDTH_LOSS_IN > supply(row) + 1e-9
        assert (row["layup"] == "edge-glued panel") == too_wide, row["material"]


def test_a_panel_names_the_boards_it_is_actually_made_of(rows, supply):
    """A bare "too wide" tells a sawyer nothing; the split is the actionable number."""
    panels = [row for row in rows if row["layup"] == "edge-glued panel"]
    assert panels, "the reference house lays up shelves, counters, stools and the table"
    for row in panels:
        assert row["boards_per_piece"] >= 2
        assert row["board_width_in"] * row["boards_per_piece"] == pytest.approx(
            row["finished_width_in"], abs=0.01)
        assert f'{row["boards_per_piece"]} boards' in row["stock_note"]
        assert f'{supply(row):.2f}"' in row["stock_note"], "the note names its supply"


def test_a_shelf_inside_the_board_width_stays_one_board(rows, supply):
    """The complement, and the assertion that keeps the panel call from being vacuous.

    Note the filter is on the FINISHED face plus the jointing loss, not on
    ``rough_width_in`` — that column is per BOARD, so a panel's is small by construction and
    filtering on it would quietly re-admit the panels this test exists to exclude.
    """
    from typehaus.takeoff.hardwood import _WIDTH_LOSS_IN

    narrow = [row for row in _use(rows, "shelf")
              if row["finished_width_in"] + _WIDTH_LOSS_IN <= supply(row)]
    assert narrow and all(row["layup"] == "one board" for row in narrow)
    assert all(row["boards_per_piece"] == 1 for row in narrow)


def test_a_shelf_deeper_than_it_is_wide_is_milled_front_to_back(rows):
    """Grain runs the longer plan dimension, so a board's width is the shorter one.

    RM-S-BATH1's 18-1/2" x 29-1/4" alcove shelf was the case that proved it; since
    2026-10-18 it is bought plywood behind a locust nosing, so it leaves the mill and only
    its one-board nosings stay (14" since the furred tub end narrowed the alcove, 2026-11-08).
    The rule still holds for every shelf that remains."""
    assert not any("SB-S-BATH1" in row["tags"] for row in _use(rows, "shelf"))
    nosing = next(row for row in _use(rows, "furniture")
                  if row["location"] == "shelf nosing" and row["material"] == "locust-shelf-4q"
                  and row["finished_length_in"] == pytest.approx(14.0))
    assert nosing["layup"] == "one board"
    for row in _use(rows, "shelf"):
        assert row["finished_width_in"] <= row["finished_length_in"]


def test_the_elm_posts_are_sawn_to_section_not_laminated_from_boards(rows):
    """The tudor posts are milled 6-1/4" square out of an elm log. They are not a stack.

    Regression: the row builder had one boolean for "bigger than the stock" and could turn
    a sawn piece into a glue-up. Laminating an 8/4 stack is a real way to make a post — it
    is simply not how these two are made, and the difference is 93 rough board feet of
    elm.
    """
    post = next(row for row in _use(rows, "timber post"))
    assert post["material"] == "elm-timber" and post["pieces"] == 2
    assert post["layup"] == "sawn timber"
    assert post["boards_per_piece"] == 1
    assert post["nominal_stock"] == "timber", "a timber has no nominal quarter stock"
    assert post["nominal_quarters"] is None
    # The only loss is the skim that takes the saw marks off, on both cross-section faces.
    from typehaus.takeoff.hardwood import _TIMBER_DRESS_ALLOWANCE_IN

    assert post["rough_width_in"] == pytest.approx(6.25 + _TIMBER_DRESS_ALLOWANCE_IN)
    assert "sawn" in post["stock_note"] and "dressed back" in post["stock_note"]
    # Still more rough than finished — but by the skim, not by a factor of five.
    assert post["finished_board_feet"] < post["rough_board_feet"]
    assert post["rough_board_feet"] < post["finished_board_feet"] * 1.5


def test_the_elm_material_does_not_claim_to_be_board_stock(catlin_model_ro):
    """The fix's other half, and the one that would otherwise drift back.

    ``nominal_quarters`` on a timber is what let the schedule reach for a lamination count.
    A sawn section has no nominal stock, and the material has to say so.
    """
    elm = next(m for m in catlin_model_ro.plan.library.materials
               if m.tag == "elm-timber")
    assert elm.nominal_quarters is None
    assert elm.species == "elm"


# --- stairs ------------------------------------------------------------------------------

def test_only_the_two_oak_flights_are_scheduled(rows, catlin_model_ro):
    """29 treads: ST-M2S's 14 and ST-S2A's 15. ST-B2M is carpeted and the garage flight is
    KDAT, and until ``MillworkStandard`` said so that split lived in a price comment."""
    treads = _use(rows, "stair tread") + _use(rows, "stair winder")
    assert sum(row["pieces"] for row in treads) == 29
    scheduled = {tag for row in treads for tag in row["tags"]}
    assert scheduled == {"ST-M2S", "ST-S2A"}
    assert all(row["milling_profile"] == "bullnose" for row in treads)


def test_a_tread_is_scheduled_lying_flat(rows):
    """Thickness is the narrow face of the section whichever order the profile names them
    in — ``deck 11x1`` and ``tapered tread`` parse to opposite orders. A winder's is its
    z-range, since ``tapered tread`` parses to a nominal section."""
    for use in ("stair tread", "stair winder"):
        for row in _use(rows, use):
            assert row["finished_thickness_in"] == pytest.approx(1.0)
            assert row["finished_width_in"] > row["finished_thickness_in"]
            assert row["nominal_stock"] == "5/4"


def test_the_landing_decks_are_scheduled_and_flagged(rows):
    """A landing tread on the edge over the lower flight's head riser, and one at each oak
    stairhead; the upper half-landing's edge carries the upper flight's first riser, so it
    is all field (notes/stair_nosing_basis.md)."""
    nosings = {(row["location"], tuple(row["tags"])): row
               for row in _use(rows, "stair landing nosing")}
    assert set(nosings) == {("landing-lower", ("ST-M2S",)), ("stairhead", ("ST-M2S",)),
                            ("stairhead", ("ST-S2A",))}
    for row in nosings.values():
        assert row["pieces"] == 1 and row["material"] == "oak-tread"
        # The blank is the flight's tread thickness (the lip) x the landing tread's face.
        assert row["finished_thickness_in"] == pytest.approx(1.0)
        assert row["nominal_stock"] == "5/4"
        assert row["finished_width_in"] == pytest.approx(3.5)
        assert row["milling_profile"] == "landing tread"
    # 44.625 until 2026-10-23, 44.687 until 2026-10-30: ST-M2S widened to centre its well
    # partition between W-M-STRW and W-M-C5.
    assert nosings[("landing-lower", ("ST-M2S",))]["finished_length_in"] == \
        pytest.approx(44.812)
    # 42.437 until 2026-10-30: the stairhead nosing now fits between ST-M2S's skirts, which
    # are scribed to W-M-STRW's and W-M-WELL's faces; 41.125 until the partition centred.
    assert nosings[("stairhead", ("ST-M2S",))]["finished_length_in"] == pytest.approx(41.062)
    assert nosings[("stairhead", ("ST-S2A",))]["finished_length_in"] == pytest.approx(36.0)

    boards = {row["location"]: row for row in _use(rows, "stair landing board")}
    closers = {row["location"]: row for row in _use(rows, "stair landing closing board")}
    # Both halves are 41 1/2" deep, standing a riser board past their flights. The lip
    # spends 3/4" riser + 1" nosing of the tread's 3 1/2" in front of the edge, so it covers
    # 1 3/4" of the lower deck: 39 3/4" of field, 12 x 3 1/8" = 37 1/2" and a 2 1/4" rip.
    # The upper is 13 courses (40 5/8") and a 7/8" rip.
    assert {loc: row["pieces"] for loc, row in boards.items()} == {
        "landing-lower": 12, "landing-upper": 13}
    assert "2.250\" coverage" in closers["landing-lower"]["stock_note"]
    assert "0.875\" coverage" in closers["landing-upper"]["stock_note"]
    for row in (*boards.values(), *closers.values()):
        assert row["material"] == "oak-floor-custom"
        assert row["finished_thickness_in"] == pytest.approx(0.75)
        assert row["finished_width_in"] == pytest.approx(3.5)
        assert row["finished_length_in"] == pytest.approx(44.812)  # 44.687 before the 2026-10-30 partition centring
        assert row["milling_profile"] == "T&G"
    assert not _use(rows, "stair landing deck")


def test_a_coverage_field_is_boards_and_never_a_panel(rows):
    """A floor, a wainscot and a liner are tongued or lapped boards, full stop."""
    for use in ("floor", "wainscot", "wall and ceiling liner"):
        for row in _use(rows, use):
            assert row["layup"] == "boards"
            assert row["stock_note"] is None


# --- the exports --------------------------------------------------------------------------

def test_the_csv_and_the_markdown_carry_the_same_rows_and_the_species(rows, tmp_path):
    """Two files, one schedule. A mill gets emailed the Markdown and an estimator opens the
    CSV, so a column that exists in one and not the other is a bug waiting to be argued
    about — both are built from ``_flat_rows`` for exactly that reason.
    """
    import csv as csv_module

    from typehaus.cli.cmd_millwork import MILLWORK_COLUMNS, _flat_rows, _markdown

    assert "species" in MILLWORK_COLUMNS, "the mill sorts its pile by species first"
    assert "layup" in MILLWORK_COLUMNS
    assert "location" in MILLWORK_COLUMNS

    flat = _flat_rows(rows)
    assert len(flat) == len(rows)
    assert all(set(entry) == set(MILLWORK_COLUMNS) for entry in flat)

    path = tmp_path / "milling.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv_module.DictWriter(handle, fieldnames=list(MILLWORK_COLUMNS))
        writer.writeheader()
        writer.writerows(flat)
    read_back = list(csv_module.DictReader(path.open(encoding="utf-8")))
    assert [entry["species"] for entry in read_back] == [
        str(entry["species"]) for entry in flat]
    landing_indexes = [index for index, row in enumerate(rows)
                       if str(row["use"]).startswith("stair landing ")]
    assert len(landing_indexes) == 7
    for index in landing_indexes:
        for column in ("use", "location", "milling_profile", "stock_note", "element_tags"):
            expected = "" if flat[index][column] is None else str(flat[index][column])
            assert read_back[index][column] == expected

    text = _markdown(rows)
    # One table row per schedule row, plus the header and its rule.
    body = [line for line in text.splitlines() if line.startswith("| ")]
    assert len(body) >= len(rows) + 1
    for species in {str(row["species"]) for row in rows}:
        assert species in text
    assert "Rough board feet by species" in text
    assert "sawn timber" in text and "edge-glued panel" in text
    assert "landing-lower" in text and "landing-upper" in text
    assert "rip to 1.00\" face" not in text


def test_a_shop_built_table_is_cut_from_its_authored_list(rows):
    """FT-CATLIN-DINING-ASH's ``cut_list``: only the ash top is milled; the legs are bought."""
    (top,) = [row for row in _use(rows, "furniture") if row["location"] == "dining table top"]
    assert top["material"] == "ash-6q" and top["species"] == "ash"
    assert top["nominal_stock"] == "6/4"
    assert (top["finished_thickness_in"], top["finished_width_in"],
            top["finished_length_in"]) == (1.25, 42.0, 96.0)
    # 42" off ~11" ash boards (the material's own width, not the house's 18").
    assert top["layup"] == "edge-glued panel" and top["boards_per_piece"] == 5
    assert top["tags"] == ["FURN-M-DINING"] and top["also_in_placeables"]
    assert not top["stock_note"] or "cannot come out" not in top["stock_note"]


def test_a_material_board_width_overrides_the_standard(rows):
    """``Material.max_board_width_in`` is one species' logs and wins over the house's 18"."""
    from typehaus.model import Material
    from typehaus.takeoff.hardwood import _piece_row

    narrow = {"m": Material(tag="m", name="m", species="ash", nominal_quarters=6,
                            requires_custom_milling=True, max_board_width_in=6.0)}
    wide = {"m": Material(tag="m", name="m", species="ash", nominal_quarters=6,
                          requires_custom_milling=True)}
    narrow_row = _piece_row("shelf", "m", narrow, 1, 1.25, 10.0, 30.0, 18.0, ["X"], {})
    wide_row = _piece_row("shelf", "m", wide, 1, 1.25, 10.0, 30.0, 18.0, ["X"], {})
    assert wide_row["layup"] == "one board" and wide_row["boards_per_piece"] == 1
    assert narrow_row["layup"] == "edge-glued panel" and narrow_row["boards_per_piece"] == 2


def test_a_stair_is_billed_once_by_its_own_rows(rows, catlin_model_ro):
    """A stair's members are not framing: ``stair_rows`` owns its millwork, once."""
    stairs = {stair.tag for stair in catlin_model_ro.stairs}
    stair_uids = {stair.uid for stair in catlin_model_ro.stairs}
    for row in rows:
        if row["use"].startswith("stair"):
            continue
        assert not set(row["tags"]) & (stairs | stair_uids), (row["use"], row["tags"])
    assert not {row["use"] for row in rows} & {"riser", "tread", "winder", "landing"}
    treads = _use(rows, "stair tread")
    risers = _use(rows, "stair riser")
    assert {row["material"] for row in treads} == {"oak-tread"}
    assert {row["material"] for row in risers} == {"oak-riser"}
    assert sum(row["pieces"] for row in treads) == 26


def test_elm_screen_rough_stock_and_rendered_parts_agree(rows, catlin_model_ro):
    from typehaus.model.placeable_symbols import model_parts

    screen = next(t for t in catlin_model_ro.plan.library.furniture_types
                  if t.tag == "FT-LIV-SLAT-ELM-FULL")
    cuts = {cut.part: cut for cut in screen.cut_list}
    screen_rows = [row for row in rows if row["material"] == "elm-slat-6q"]
    assert {row["location"]: row["pieces"] for row in screen_rows} == {"slat": 22, "cleat": 2}
    for row in screen_rows:
        assert row["nominal_stock"] == "6/4"
        assert row["finished_thickness_in"] == 1.0
        assert row["finished_width_in"] == 2.5
        assert row["layup"] == "one board"
        assert row["stock_note"] is None
    assert cuts["slat"].length.inches == pytest.approx(103.6875)
    # The screen scribes 1/4" under the living room's resolved ceiling; nothing else grades it.
    living = next(r for r in catlin_model_ro.rooms if r.tag == "RM-M-LIVING")
    assert screen.height.meters <= living.clear_height_m - 0.25 * 0.0254 + 1e-9
    parts = model_parts(screen.plan_symbol, *(d.meters for d in screen.footprint),
                        screen.height.meters)
    slats = [part for part in parts if part["size"][0] < 0.1]
    plates = [part for part in parts if part not in slats]
    assert len(slats) == cuts["slat"].count
    assert len(plates) == cuts["cleat"].count
    for part in slats:
        assert part["size"][0] == pytest.approx(cuts["slat"].thickness.meters)
        assert part["size"][2] == pytest.approx(cuts["slat"].length.meters)
    for part in plates:
        assert part["size"][0] == pytest.approx(cuts["cleat"].length.meters)
        assert part["size"][2] == pytest.approx(cuts["cleat"].thickness.meters)
