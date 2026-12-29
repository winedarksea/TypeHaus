"""Framing bill-of-materials takeoff — grouped by size AND type, bucketed by length."""

from __future__ import annotations

import pytest

from typehaus.takeoff import (
    _board_feet_per_ft,
    _order_length_ft,
    bill_of_materials,
    framing_bom_by_size,
    framing_takeoff,
    structural_solids_takeoff,
)
from typehaus.resolve.strap_braces import STRAP_CATEGORY
from typehaus.takeoff.ceiling_framing import ceiling_lining_members
from typehaus.takeoff.framing import _bucket_cut_lengths
from typehaus.takeoff.steel import steel_members_takeoff
from typehaus.takeoff.sheet_rips import rip_stock

from _helpers import CATLIN, frames_structure

# Walking-surface materials that bill somewhere other than the lumber order.
_NOT_LUMBER = {"composite-deck", "trex-enhance-basics", "concrete", "oak-tread", "oak-floor-custom", "oak-floor-bought", "oak-riser",
               "plywood-subfloor"}


def test_order_length_rounds_up_to_stock() -> None:
    assert _order_length_ft(7.5) == 8
    assert _order_length_ft(8.0) == 8
    assert _order_length_ft(8.1) == 10
    assert _order_length_ft(15.9) == 16
    assert _order_length_ft(19.5) == 20
    # Past the longest stock length, round up to the next even foot.
    assert _order_length_ft(21.0) == 22
    assert _order_length_ft(36.0) == 36


def test_a_full_height_stud_buys_the_precut_it_fits() -> None:
    assert _order_length_ft(103 / 12, "2x6", precut=True) == 104.625 / 12
    assert _order_length_ft(92 / 12, "2x6", precut=True) == 92.625 / 12
    assert _order_length_ft(96 / 12, "2x6", precut=True) == 8  # 8' beats the 104 5/8" PET
    assert _order_length_ft(103 / 12, "2x6") == 10


def test_board_feet_parses_dimensional_and_builtup_profiles() -> None:
    assert _board_feet_per_ft("2x6") == 1.0            # 2*6/12
    assert _board_feet_per_ft("2-2x8") == 8.0 / 3.0    # 2 plies * 2*8/12
    assert _board_feet_per_ft("11.875 I-joist") is None  # engineered, not dimensional
    # A sheet good swept as a member is not sawn stock and has no board-foot figure, even
    # though ``_PROFILE_RE`` matches the leading "6x0.375" of it perfectly happily.
    assert _board_feet_per_ft("6x0.375 panel") is None
    assert _board_feet_per_ft("4x1.4375 stiffener panel") is None
    assert _board_feet_per_ft("12x5 panel") is None


def _girt_returns(model) -> list:
    """The one lumber layer of the wall skin over a truss (#184)."""
    return [ext.member for ext in model.wall_skin_extensions if ext.function == "furring"]


def _ripped(model, profile, material):
    return rip_stock(profile, model.plan.library.material(material or ""))


def _joined(members) -> int:
    """A girt through a wall joint is one board, each wall owning a part: the parts past one."""
    parts = [(m.board, m.profile) for m in members if m.board]
    return len(parts) - len(set(parts))


def test_framing_takeoff_reconciles_and_groups(catlin_model) -> None:
    members = [*catlin_model.all_members(), *_girt_returns(catlin_model)]
    assert members  # the catlin model frames thousands of members

    rows = framing_takeoff(catlin_model)
    # Every (profile, category, material) triple is present exactly once and total pieces
    # reconcile 1:1 with the members this table is responsible for. Material is part of the
    # key because a KDAT 2x4 outrigger and an SPF 2x4 stud are the same profile and not the
    # same purchase.
    keys = [(row["profile"], row["category"], row["material"]) for row in rows]
    assert len(keys) == len(set(keys))
    # The one family this table does NOT bill: a panel member cut from a sheet good, which
    # is ordered by the SHEET in `sheet_goods` (→ takeoff/sheet_rips.py). Billing it here as
    # well would order the plywood twice. Everything else still reconciles piece for piece.
    ripped = [m for m in members if _ripped(catlin_model, m.profile, m.material) is not None]
    assert ripped, "catlin has plywood bucks and web stiffeners; this should not be empty"
    # And the other family it does not bill: a stair whose walking surface is not lumber.
    # A finish tread is ordered by the PIECE (`separate_stair_wear_members`); a CAST one
    # is not ordered at all, because the pour that is the tier is a `Slab` with its own row.
    # Both still resolve as members — every code rule that grades a stair measures them.
    # The oak flights' treads, winders and landings are finish pieces the same way.
    not_lumber = [m for m in members if m.category in {"tread", "winder", "landing", "riser"}
                  and m.material in _NOT_LUMBER]
    assert not_lumber, "catlin has composite and cast treads; this should not be empty"
    # And steel straps, which are hardware (`takeoff/strap_braces.py`).
    straps = [m for m in members if m.category == STRAP_CATEGORY]
    hardware = [m for m in members if m.category == "hanger" and m.material == "steel"]
    # And members a kit ships: a pocket frame's split studs, billed with the kit.
    kit = [m for m in members if m.supplied_by]
    assert kit, "catlin has two pocket doors; this should not be empty"
    # And the eave strip-in, a membrane billed by area in `takeoff/envelope`.
    membrane = [m for m in members if m.category == "membrane"]
    # And stair skirts (bought trim, `interior_trim`) and gypsum undersides (`sheet_goods`).
    skirts = [m for m in members if m.category in ("stair_skirt", "stair_soffit")]
    # Plus the framed ceiling linings, derived for the order only (→ takeoff/ceiling_framing).
    # A plywood strip lining bills as a rip, not here.
    ceiling = [m for m in ceiling_lining_members(catlin_model)
               if _ripped(catlin_model, m.profile, m.material) is None]
    assert ceiling, "catlin frames the sauna, plant-room and ESS ceilings; this should not be empty"
    # Plus a ceiling hatch's two end blocks (→ resolve/attic_accesses.py).
    blocks = sum(len(a.block_lengths_m) for a in catlin_model.attic_accesses)
    joined = _joined(members)
    assert joined, "catlin's facades are split into walls; this should not be empty"
    assert sum(int(row["pieces"]) for row in rows) == (
        len(members) - joined - len(ripped) - len(not_lumber) - len(straps) - len(hardware)
        - len(kit)
        - len(membrane) - len(skirts) + len(ceiling) + blocks)
    assert not any(_ripped(catlin_model, str(row["profile"]), row["material"]) for row in rows)

    for row in rows:
        # Sticks, not pieces: short cuts nest several to a stock length, so a group's bucket
        # count is at most its piece count and is only equal when nothing nested. A
        # SPLICEABLE group is the one exception and runs the other way — a continuously
        # supported member is bought in stock lengths and joined on site, so one 36' ridge
        # is two sticks rather than one over-length special order.
        sticks = sum(bucket["count"] for bucket in row["stock"])
        assert sticks > 0
        if not row["spliceable"]:
            assert sticks <= row["pieces"]
        assert row["order_length_ft"] >= row["cut_length_ft"]  # ordered >= cut

    # The ridge is the house's only spliceable row, and it must not have quietly gone back to
    # one over-length stick: 36 ft is three 12s, exact, each about 92 lb a ply — a two-man
    # lift rather than a crane pick.
    ridge = next(row for row in rows if row["category"] == "ridge_beam")
    assert ridge["spliceable"] and ridge["pieces"] == 1
    assert [(b["length_ft"], b["count"]) for b in ridge["stock"]] == [(12, 3)]
    assert ridge["order_length_ft"] == pytest.approx(36.0)

    # Nesting is what keeps a short-piece row honest: the catlin truss's ~4,150 three-and-a-
    # half-inch girt blocks are about 1,212 lineal feet of 2x4 between them, and must not
    # order one 8-ft stick apiece.
    blocks = [row for row in rows if row["category"] == "truss_block"]
    assert blocks
    for row in blocks:
        # A row whose whole cut is under one stick still buys that stick (the door sill
        # beam's six 9 1/4" seats: 4.6 ft of each ply, one 8 ft 2x6 a ply).
        shortest = min(b["length_ft"] for b in row["stock"])
        assert row["order_length_ft"] < max(1.5 * row["cut_length_ft"], shortest + 1e-9)

    # Head cripples over a door are a short-cut family too — an 18" stud above a garage
    # overhead-door header is ~1.5 ft of 2x6 — so the same nesting has to reach them. This
    # pins the BOM path for the family rather than leaving it incidental to the sweep.
    cripples = next(row for row in rows
                    if row["profile"] == "2x6" and row["category"] == "cripple")
    assert cripples["order_length_ft"] < 2 * cripples["cut_length_ft"]

    # A known dimensional profile carries a board-foot rollup; every stud is a real size.
    studs = [row for row in rows if row["category"] == "stud"]
    assert studs and all(row["board_feet"] for row in studs)


def test_splicing_never_buys_more_wood_than_one_stick_would() -> None:
    """The handling cap is a preference, not a licence to waste offcut.

    A run past ``_MAX_SPLICE_PIECE_FT`` splices only when the pieces order no more feet than
    the single stick would have. 36 ft is three 12s against one 36 — a tie, so it splices and
    the crane goes away. 13 ft is one 14 against 8+8 — three feet of offcut to avoid a lift
    nobody needed, so it stays whole.
    """
    def ordered(length_ft: float, spliceable: bool) -> float:
        buckets = _bucket_cut_lengths([length_ft], "2-1.75x14 LVL", spliceable)
        return sum(k * v for k, v in buckets.items())

    assert ordered(36.0, True) == 36 == ordered(36.0, False)
    assert dict(_bucket_cut_lengths([36.0], "2-1.75x14 LVL", True)) == {12: 3}
    assert ordered(13.0, True) == ordered(13.0, False) == 14
    for length in (13.0, 18.0, 21.0, 25.0, 30.0, 36.0, 41.0):
        assert ordered(length, True) <= ordered(length, False)
        assert ordered(length, True) >= length


def test_framing_by_size_rolls_up_types(catlin_model) -> None:
    rows = framing_takeoff(catlin_model)
    by_size = framing_bom_by_size(catlin_model)

    # One row per distinct (profile, material), and the piece totals match the detailed takeoff.
    assert ({(row["profile"], row["material"]) for row in by_size}
            == {(row["profile"], row["material"]) for row in rows})
    assert sum(int(row["pieces"]) for row in by_size) == sum(
        int(row["pieces"]) for row in rows
    )
    # 2x4 is used by several member types in the catlin frame.
    two_by_four = next(row for row in by_size if row["profile"] == "2x4")
    assert len(set(two_by_four["types"])) > 1


def test_structural_solids_account_for_every_resolved_solid(catlin_model) -> None:
    """The member cut list cannot see concrete or standalone structure; this row set can.

    The reconciliation is against every solid that is a THING TO MEASURE, which since the
    derived connector markers landed is no longer every solid. A marker stands for a part
    billed by part number in the hardware section, off the joint that located it, never off
    its box — so counting it here would bill five hundred connectors twice, once as a part
    and once as a phantom volume. ``ResolvedSolid.derived`` is that distinction and this is
    the invariant that would otherwise quietly absorb it.

    A ROLLED STEEL MEMBER is the second such distinction (2026-09-20) and it works the same
    way: it is measured, but by the FOOT of its AISC section in ``steel_members``, because a
    $/cy rate cannot tell an L3-1/2x3-1/2x1/4 from an L3-1/2x3-1/2x3/8 and in practice billed
    a lintel at $0. Counting it here as well would bill it twice, so the reconciliation is
    against the two tables TOGETHER — which is the honest statement: every measured solid is
    billed exactly once, somewhere.
    """
    rows = structural_solids_takeoff(catlin_model)
    steel = steel_members_takeoff(catlin_model)
    steel_tags = {tag for row in steel for tag in row["tags"]}
    assert steel_tags, "no steel member in the fixture — the rule cannot prove anything"
    assert steel_tags.isdisjoint({tag for row in rows for tag in row["tags"]})
    # These parts have dedicated area or lineal-foot takeoffs.
    measured = [solid for solid in catlin_model.solids
                if not solid.derived and solid.tag not in steel_tags
                and solid.category not in {"fireblock", "window_return", "passage_return",
                                           "tub_insulation_return",
                                           "bug_screen", "sill_plate", "sill_gasket",
                                           "grounding_electrode", "grounding_conductor"}]
    assert measured, "every solid is derived — the fixture is wrong, not the rule"
    assert sum(int(row["count"]) for row in rows) == len(measured)
    assert {tag for row in rows for tag in row["tags"]} == {
        solid.tag for solid in measured}
    assert sum(int(row["count"]) for row in steel) == len(steel_tags)
    # Concrete is ordered by the yard, so the volume rollup has to be real.
    footings = next(row for row in rows if row["category"] == "footing")
    assert footings["volume_cubic_yards"] > 0


def test_bill_of_materials_carries_every_section(catlin_solar_model) -> None:
    bom = bill_of_materials(catlin_solar_model)
    assert set(bom) == {"framing", "framing_by_size", "fabricated_members",
                        "structural_solids",
                        # Base and door casing by the LF (``takeoff/interior_trim.py``).
                        "interior_trim",
                        # Its painted share by the LF of enamel (``takeoff/trim_paint.py``).
                        "trim_paint",
                        # Rolled steel members by the FOOT of a named AISC section — taken
                        # OUT of ``structural_solids`` above, because a member bought by the
                        # foot must not also bill by the yard (``takeoff/steel.py``).
                        "steel_members",
                        # Reinforcing steel by the pound. Its own section since 2026-09-03;
                        # before that it rode invisibly inside the
                        # ``[concrete]``/``[wall_structure]`` $/cy rates.
                        "reinforcement",
                        # The sill seal under the bearing plates, by the lineal
                        # foot and by product — its own section because
                        # ``construction_returns`` reconciles 1:1 with the resolved returns
                        # (→ ``takeoff/anchors.sill_gasket_rows``).
                        "construction_returns", "sill_gaskets",
                        "sheet_goods", "glazing_panels",
                        "glazing_trim", "hardware", "placeables", "shelving", "floor_heat",
                        "electrical_devices", "panel_schedule", "service_load",
                        "conduit", "conduit_fittings", "electrical_boxes", "conductors",
                        "electrical_labels",
                        # One row per refrigerant set, its kit (``takeoff/linesets.py``, #139).
                        "linesets",
                        # One row per burner pipe, its hangers (``takeoff/appliance_vents.py``).
                        "appliance_vents",
                        "grounding", "grounding_conductors",
                        "solar",
                        # The list view of ``solar["by_product"]`` that
                        # [solar_modules] prices — every price plan
                        # reads a list and ``solar`` is a dict of summaries.
                        "solar_modules", "backup_power",
                        "luminaire_schedule", "lighting_controls", "light_runs",
                        "light_run_materials", "lighting_load", "track_lighting_materials",
                        # Structured cabling.
                        "data_devices", "data_raceways", "poe_budget",
                        # Resolved-but-unbilled families.
                        "floor_finishes", "envelope_layers", "openings", "stair_finish",
                        # Finish treads, winders and landings by the piece.
                        "stair_treads",
                        # Species wood rollup: sauna liner, panelings,
                        # timber posts and species floors in sf/bf.
                        "wood_surfaces",
                        # Work surfaces by the square foot a slab yard quotes —
                        # the cabinets under them bill as carcasses in `placeables`.
                        "countertops",
                        "cladding_trim",
                        # The milling schedule: the same wood as a cut list in
                        # rough stock, plus the derived stools and shelf boards.
                        "hardwood",
                        "footing_bedding", "excavation",
                        "pipe_runs", "pipe_fittings", "ducts", "sleeves",
                        # Railings got their own takeoff category in 33bac47; this list and
                        # the `haus takeoff` payload both missed it, so guard rail and cable
                        # infill were billed nowhere the CLI could see.
                        "railings",
                        # The rainscreen's base vent/insect closure — derived off the wall
                        # stack, so it is billed by the lineal foot rather than authored.
                        "bug_screens",
                        # Stormwater by the foot and the piece: gutter, leader, trench,
                        # soakaway. Billed only as cubic feet of aluminium and stone before.
                        "drainage",
                        # Illustrative planting, counted and unpriced (takeoff/planting.py).
                        "planting",
                        # The supply system's protection budget and the hot-line
                        # insulation, neither of which anything could see before
                        # `PipeAccessory` and `PipeRun.insulation` existed.
                        "plumbing_specialties", "install_parts", "pipe_insulation",
                        # Duct elbows off the runs' own 3D polylines and duct wrap by the
                        # foot — neither visible until `DuctRun` gained elevations and an
                        # `insulation` field (the ERV pass).
                        "duct_fittings", "duct_insulation",
                        # Parts, hangers and sealant off the standard (#114).
                        "duct_parts", "duct_supports", "duct_sealing",
                        # A hung machine's trapeze.
                        "equipment_hangers",
                        # Metal-wall penetrations and mounts (#142).
                        "wall_penetrations",
                        # Escape wells and window bucks (#172).
                        "window_wells",
                        # A round column's reveal bead and bed (Post.top).
                        "column_trim",
                        # A spiral stair bought whole.
                        "stair_kits",
                        # The species-wood rollup (hardwood pass).
                        "wood_surfaces",
                        # Edge trim by the lineal foot: the fascia/soffit/flashing family,
                        # authored runs and derived roof trim alike (→ takeoff/edge_trim.py).
                        "edge_trim", "roofing",
                        # Framing-top membrane by the foot: joist/beam tape,
                        # which `framing` (sticks by profile, house-wide) and
                        # `structural_solids` (beams by the yard) both cannot address.
                        "member_protection",
                        # Firestop sealant by the foot of fireblock penetration.
                        "fireblock_sealant", "drywall_trims",
                        # Heater cable by the foot, the electrical twin of
                        # `pipe_insulation` — a traced AND lagged run is the outdoor norm.
                        "freeze_protection",
                        # Monolithic wall structure: a STRUCTURE layer that
                        # frames no members and is not a solid reached no row at all —
                        # 43 of catlin's 154 walls, ~131 cy (→ takeoff/wall_structure.py).
                        "wall_structure"}
    # These sections may be empty for this design: no outdoor pipe run needs freeze cable;
    # no shelf uses separate-purchase procurement; and glazing panels/trims are optional
    # take-off families for other houses; catlin's roofs are metal (no shingles) and it has no
    # escape well or concrete-wall window, and burns no fuel (no burner vent). Keep the
    # sections in the contract because a house that does use them still needs the order line.
    empty = {name for name, section in bom.items() if not section}
    assert empty <= {"appliance_vents", "freeze_protection", "glazing_panels", "glazing_trim", "roofing",
                     "shelving", "stair_kits", "window_wells"}, \
        f"BOM section(s) came back empty: {sorted(empty)}"
    # The framing section still reconciles 1:1 with the resolved members, less the panel
    # members that bill by the sheet in `sheet_goods` instead — and less the stair treads
    # that are not lumber at all. This line had no second term and was RED at HEAD: the
    # north entry's composite treads left the lumber order on 2026-09-10 and this assertion
    # was never told, so it read four pieces short and said nothing about which four. The
    # cast treads that replaced them are the same case (→ the same subtraction in
    # `test_framing_takeoff_reconciles_and_groups`).
    members = [*catlin_solar_model.all_members(), *_girt_returns(catlin_solar_model)]
    ripped = sum(1 for m in members
                 if _ripped(catlin_solar_model, m.profile, m.material) is not None)
    not_lumber = sum(1 for m in members if m.category in {"tread", "winder", "landing", "riser"}
                     and m.material in _NOT_LUMBER)
    assert not_lumber, "catlin has treads that are not lumber; this should not be zero"
    straps = sum(1 for m in members if m.category == STRAP_CATEGORY)
    hardware = sum(1 for m in members if m.category == "hanger" and m.material == "steel")
    kit = sum(1 for m in members if m.supplied_by)
    membrane = sum(1 for m in members if m.category == "membrane")
    skirts = sum(1 for m in members if m.category in ("stair_skirt", "stair_soffit"))
    ceiling = sum(1 for m in ceiling_lining_members(catlin_solar_model)
                  if _ripped(catlin_solar_model, m.profile, m.material) is None)
    blocks = sum(len(a.block_lengths_m) for a in catlin_solar_model.attic_accesses)
    assert sum(int(row["pieces"]) for row in bom["framing"]) == (
        len(members) - _joined(members) - ripped - not_lumber - straps - hardware - kit - membrane - skirts
        + ceiling + blocks)


# Every collection on ``ResolvedModel`` is either billed by a BOM section or waived here with
# the reason it is not billable. This is the test that would catch the drift where a family
# is resolved but reaches no order, silently, because the section list only ever asserted
# its own contents.
#
# Adding a collection to ResolvedModel now forces a decision here — bill it, or say why not.
_BOM_WAIVED_COLLECTIONS: dict[str, str] = {
    "clear_zones": "finite empty reservations; they contain no purchased material",
    "embedded_straps": "where each placed STHD sits; the parts bill as connector rows and "
                       "their No. 4 bars under rebar",
    "plan": "the authored source, not a resolved quantity",
    "wall_abutments": "where a lower roof covers a wall face; the cut siding bills off its layers",
    "roof_openings": "a dormer hole's header span, read by R806.3; its header and trimmers "
                     "bill as roof members",
    "overframed_dormers": "the truss order's dormer load; its plates bill as wall and roof "
                          "members, its kept deck through the roof's deck area",
    "shower_enclosures": "a shower door's swing geometry; the door bills with its fixture "
                         "under `placeables`",
    "junctions": "derived wall-meeting topology; the framing it implies bills as members",
    "conditions": "boundary-condition keys for transition matching — an index, not material",
    "stack_edges": "assembly-change edges the detail pipeline keys on; no quantity",
    "layout_lines": "the derived wall-line chains those edges are pairs of — a shared "
                    "origin for bands and stud layout, not an element and not material",
    "canvas_objects": "the normalized placeable view; billed as `placeables` off the same "
                      "records, and billing both would double every appliance",
    "floor_opening_pocket_closures": "validated guard evidence over already-billed walls; "
                                     "the relation adds no physical material",
    "timings": "resolve instrumentation",
    "stacked_ladders": "station records; their blocks bill as `floors` members",
    "plant_models": "procedural render meshes the plants instance; the plants themselves "
                    "bill as `planting`",
    "_tag_index": "a derived lookup cache over the collections above, not a collection of "
                  "its own material — every element it points to is billed under its own "
                  "collection's entry",
    "_envelope_geometry": "the derived thermal boundary, cached beside `_tag_index` for "
                          "the same reason (→ resolve/envelope_geometry.py). "
                          "A CLASSIFICATION of walls, slabs and roofs already billed under "
                          "their own entries — it says which of them the block load sums, "
                          "and orders nothing",
    "braces": "diagonal braces are FramedMembers under `all_members()`, so `framing` "
              "already carries them piece for piece",
    "soffits": "the framing host beside the soffit's own ResolvedSolid: its ladder "
               "members are FramedMembers under `all_members()` (billed by `framing`) "
               "and the finished box bills as that solid under `structural_solids`, so "
               "billing the record too would order the same chase twice",
    "roofs": "same split as walls — `framing` for the sticks, `envelope_layers` and "
             "`sheet_goods` for the skin",
    "floors": "same split — joists in `framing`, subfloor and ceiling in `sheet_goods`",
    "stairs": "carriage in `framing`, walking surfaces in `stair_finish` and, where they "
              "are a finish material, by the piece in `stair_treads`",
    "light_runs": "billed as `light_runs` by the lineal foot (a dict, not a row list)",
    "led_leads": "billed in `light_run_materials` as `lead_<awg>awg` by the foot and one "
                 "`tape_connector` per feed (decision #137)",
    "solar_panels": "billed as `solar` (a dict summary of installed wattage)",
    "slab_floor_plans": "the authored plan behind a slab clipped at its footings, read as "
                        "floor; the slab itself bills as its solid",
    "geometry": "the derived-geometry IR: a second view of collections already billed "
                "above (a stud is one FramedMember and one GPart), so billing it would "
                "double-count the whole house",
}

# collection name -> the BOM section(s) that bill it.
_BOM_COVERAGE: dict[str, tuple[str, ...]] = {
    # Walls bill by their parts. A waiver whose text read "`framing` for the studs,
    # `envelope_layers` for the stack" was once the false claim the missing-concrete bug
    # lived inside: `envelope_layers` never billed STRUCTURE, so a
    # wall whose core is a pour or a masonry course reached no row at all.
    # `test_every_wall_layer_is_billed_or_waived` below is the assertion that says so.
    "walls": ("framing", "envelope_layers", "wall_structure"),
    "alarm_heads": ("placeables",),  # one row per typed head
    "openings": ("openings",),
    "solids": ("structural_solids",),
    # Laid-out bars (decision #75), billed as counted pieces by `takeoff/reinforcement.py`.
    "rebar": ("reinforcement",),
    "construction_returns": ("construction_returns",),
    "floor_heat": ("floor_heat",),
    "rooms": ("floor_finishes",),
    "panelings": ("wood_surfaces",),
    "pipe_runs": ("pipe_runs", "pipe_fittings", "pipe_insulation"),
    "pipe_accessories": ("plumbing_specialties", "install_parts"),
    "drain_cleanouts": ("plumbing_specialties",),
    "sleeves": ("sleeves",),
    "ducts": ("ducts", "duct_fittings", "duct_insulation"),
    # Parts, hangers and sealant off the DuctStandard (#114).
    "duct_parts": ("duct_parts", "duct_sealing"),
    "duct_supports": ("duct_supports",),
    "equipment_hangers": ("equipment_hangers",),
    "wall_penetrations": ("wall_penetrations",),
    "mount_blocks": ("wall_penetrations",),
    "window_wells": ("window_wells",),
    # A ceiling hatch: the kit in [openings], its end blocks in [framing] (#173).
    "attic_accesses": ("openings", "framing"),
    "conduits": ("conduit", "conduit_fittings", "conductors"),
    "device_boxes": ("electrical_boxes",),
    "electrical_labels": ("electrical_labels",),
    "linesets": ("linesets",),
    "appliance_vents": ("appliance_vents", "pipe_runs", "pipe_fittings"),
    "grounding": ("grounding", "grounding_conductors"),
    "footing_beddings": ("footing_bedding",),
    "wall_columns": ("excavation",),
    "excavations": ("excavation",),
    # The paneling records (sauna liner, wainscot, tile splash) roll up by species/material.
    "panelings": ("wood_surfaces",),
    # The resolved layer stack per room: ``sheet_goods``'s "ceiling" scopes bill off it
    # (``takeoff/ceiling_areas``).
    "ceilings": ("sheet_goods",),
    # A free wall end's board; its paint rides ``envelope_layers``' coating rows.
    "wall_ends": ("sheet_goods",),
    # Derived interior millwork — the stools and the shelf banks — scheduled as a cut list
    # in rough stock. Unpriced by design (see ``UNPRICED_VIEWS``), but not unread: this is
    # the section that says how much oak the mill has to saw.
    # A stone stool is the slab yard's, so the stools reach both (→ takeoff/countertops.py).
    "window_stools": ("hardwood", "countertops"),
    "window_returns": ("envelope_layers", "drywall_trims"),
    # A leafless through opening's wrap: its return strips ride envelope_layers' finish rows.
    "passage_wraps": ("envelope_layers",),
    # Beads and LED shadow-gap beads by the LF, off the DrywallStandard (#103).
    "drywall_trims": ("drywall_trims",),
    "eave_sealing_runs": ("cladding_trim",),
    "shelf_banks": ("hardwood",),
    # The work surfaces, by the square foot a slab yard quotes. Not "hardwood": a
    # countertop is a purchased fabricated top, not stock the owner's mill saws.
    "countertops": ("countertops",),
    # Derived base and door casing, by the LF; custom-milled stock lists again as a cut list.
    "jamb_fills": ("envelope_layers",),  # Local ccSPF replaces the host cavity batt area.
    "base_runs": ("interior_trim", "hardwood"),
    "door_casings": ("interior_trim", "hardwood"),
    # Illustrative planting, counted by type and deliberately unpriced.
    "plants": ("planting",),
    # A hang point's saddle and swivel; its LVL line bills as a joist under ``framing``.
    "suspension_anchors": ("hardware",),
    # A chase fireblock: the sheet by area, the annulus seal by the foot.
    "fireblocks": ("sheet_goods", "fireblock_sealant"),
    # Hung wall sheathing counts its sheets off the laid pieces (#146).
    "sheet_layouts": ("sheet_goods",),
    # The wall skin above the plate: areas on the wall's rows, its eave girt by the stick.
    "wall_skin_extensions": ("envelope_layers", "framing"),
    "skin_sheet_layouts": ("sheet_goods",),
}


def test_every_resolved_collection_is_billed_or_waived(catlin_model) -> None:
    """The coverage gate. A new ResolvedModel collection must be billed or explicitly
    waived — silence is what let plumbing, ducts, sleeves, beddings, openings, envelope
    layers, floor finishes and stair treads go unordered."""
    import dataclasses

    from typehaus.resolve.model import ResolvedModel

    collections = {f.name for f in dataclasses.fields(ResolvedModel)}
    classified = set(_BOM_COVERAGE) | set(_BOM_WAIVED_COLLECTIONS)
    assert collections <= classified, (
        f"unclassified ResolvedModel collection(s): {sorted(collections - classified)} — "
        "bill them in bom.py or waive them in _BOM_WAIVED_COLLECTIONS with a reason")
    # No stale entries either: a waiver for a collection that no longer exists is a lie the
    # next reader would believe.
    assert classified <= collections, (
        f"stale entr(ies): {sorted(classified - collections)}")

    bom = bill_of_materials(catlin_model)
    for collection, sections in sorted(_BOM_COVERAGE.items()):
        if not getattr(catlin_model, collection):
            continue  # nothing resolved on this fixture; the section is still wired
        for section in sections:
            assert bom.get(section), (
                f"{collection} is resolved on catlin but its BOM section "
                f"{section!r} is empty")


# The layer-level twin of the collection sweep above. "walls are billed by their parts" is
# only true if *every* part is billed, and nothing checked that: `envelope_layers` quietly
# excluded STRUCTURE, so 43 walls' worth of concrete and masonry reached no order for months
# while the collection-level gate stayed green. A layer function that is not billed must be
# named here with the reason — keyed by function, and the reason has to survive reading.
_WAIVED_LAYER_FUNCTIONS: dict[str, str] = {
    "airgap": "an air gap is nothing at all — a void between layers, with no material",
}

# `resolve/framing/furring.py` frames every FURRING layer that carries a FramingSpec, so
# this asserts the claim rather than waiving it — a monolithic wall (W-B-CS, a
# `struct-1-plywood` liner band over concrete) has to reach a BOM section, not go silent.


def test_every_wall_layer_is_billed_or_waived(catlin_model) -> None:
    """Every layer of every wall reaches a BOM section, or its function is waived above."""
    from typehaus.model.enums import LayerFunction
    from typehaus.takeoff.envelope import _BILLABLE, envelope_layer_takeoff
    from typehaus.takeoff.wall_structure import stair_framed_walls, wall_structure_takeoff

    stair_framed = stair_framed_walls(catlin_model)
    envelope = {(str(row["scope"]), str(row["function"]), str(row["material"]))
                for row in envelope_layer_takeoff(catlin_model)}
    monolithic = {tag for row in wall_structure_takeoff(catlin_model)
                  for tag in row["tags"]}
    billable = {function.value for function in _BILLABLE}

    for wall in catlin_model.walls:
        scope = "foundation wall" if wall.is_foundation else "wall"
        for layer in wall.layers:
            if getattr(layer, "is_cavity", False):
                assert (scope, "insulation (cavity)", layer.material_ref) in envelope, (
                    f"{wall.tag}: cavity layer {layer.material_ref} is billed nowhere")
                continue
            function = layer.function
            if function in billable:
                assert (scope, function, layer.material_ref) in envelope, (
                    f"{wall.tag}: {function} layer {layer.material_ref} is billed nowhere")
            elif function == LayerFunction.STRUCTURE.value:
                framed = frames_structure(wall) or wall.tag in stair_framed
                assert framed or wall.tag in monolithic, (
                    f"{wall.tag}: its {layer.material_ref} STRUCTURE layer frames no "
                    "members and is not in `wall_structure` — it is billed nowhere")
            elif function == LayerFunction.FURRING.value:
                # A FURRING layer bills as lineal-foot lumber in the framing cut list, and
                # only if *this* layer resolved members there — including on walls whose
                # structure is a pour and frames none. Keyed by layer name (the child_key
                # `resolve/framing/furring.py` mints) rather than by category alone, so a
                # second furring layer cannot ride on the first one's strapping.
                source_layer = layer.source_layer_name or layer.name
                assert any(member.category == "strapping"
                           and member.child_key.startswith(f"strapping-{source_layer}-")
                           for member in wall.members), (
                    f"{wall.tag}: its {layer.material_ref} FURRING layer {layer.name!r} "
                    "frames no strapping — it is billed nowhere")
            else:
                assert function in _WAIVED_LAYER_FUNCTIONS, (
                    f"{wall.tag}: layer function {function!r} is neither billed nor waived "
                    "— bill it or add it to _WAIVED_LAYER_FUNCTIONS with the reason")


@pytest.mark.slow
def test_the_cli_payload_forwards_every_bom_section(catlin_model) -> None:
    """`haus takeoff` builds its own payload from the BOM, and a section it forgets is
    invisible to the estimate and to `haus variants compare`. lighting_controls was dropped
    that way for the entire life of the lighting program."""
    import json

    from typer.testing import CliRunner

    from typehaus.cli.app import app

    house = CATLIN
    result = CliRunner().invoke(app, ["takeoff", str(house), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    # `framing` is forwarded under two keys (the raw counter and `framing_bom`), so it is
    # the one section whose payload name differs from its BOM name.
    expected = set(bill_of_materials(catlin_model)) | {"framing_bom"}
    missing = expected - set(payload)
    assert not missing, f"`haus takeoff` drops: {sorted(missing)}"


def test_placeables_takeoff_reconciles_with_canvas_objects(catlin_model) -> None:
    """The engine twin of the UI BOM's placeablesSection: every free-placed or
    wall-attached product is counted, hosted openings are billed elsewhere, and the
    grouped counts reconcile 1:1 with ``model.canvas_objects``."""
    from typehaus.takeoff.placeables import placeables_takeoff

    rows = placeables_takeoff(catlin_model)
    assert rows, "the catlin house places furniture/appliances/fixtures"
    billable = [item for item in catlin_model.canvas_objects if item.domain != "opening"]
    billable += [head for head in catlin_model.alarm_heads if head.type_ref is not None]
    primary_rows = [row for row in rows if "roles" not in row]
    assert sum(int(row["count"]) for row in primary_rows) == len(billable)
    parts = [row for row in rows if "roles" in row]
    assert parts and all(row["count"] > 0 for row in parts)
    assert {tag for row in rows for tag in row["tags"]} == {item.tag for item in billable}
    assert all(row["domain"] != "opening" for row in rows)
    # Grouping key is (type, domain, storey) — each appears exactly once.
    keys = [(row["type"], row["domain"], row["storey"]) for row in rows]
    assert len(keys) == len(set(keys))


def test_floor_heat_rides_in_the_bom(catlin_model) -> None:
    """The radiant zones moved out of the CLI patch: bill_of_materials carries them."""
    bom = bill_of_materials(catlin_model)
    rows = {row["tag"]: row for row in bom["floor_heat"]}
    assert set(rows) == {zone.tag for zone in catlin_model.floor_heat}
    bath = rows["FH-M-BATH2"]
    zone = next(z for z in catlin_model.floor_heat if z.tag == "FH-M-BATH2")
    assert bath["wire_length_ft"] == round(zone.wire_length_m / 0.3048, 1)
    assert bath["system"] == zone.system and bath["storey"] == zone.storey


def test_stair_finish_flags_the_stairs_a_nosing_allowance_cannot_reach(catlin_model) -> None:
    """``conditioned`` alone billed nosing to an outdoor stair, and ``has_nosing`` is why.

    ``_in_conditioned_space`` reports a stair that lands in no ``Room`` as conditioned — the
    safe default for a finish schedule, since an unrecognised stair should keep its scope
    rather than drop it silently. ST-SG-PORCH is outdoors and stands in no room, so it took
    that default and bought 12.0 LF of nosing it has none of, landing the
    ``finish-transitions-and-stair-nosings`` allowance on 143.4 LF instead of 131.4. An
    allowance driver filter can only *include*, so "all but the outdoor one" is not
    expressible; ``nosing_depth > 0`` is, and it is the physical question the allowance asks.
    """
    from typehaus.takeoff.stairs import stair_finish_takeoff

    rows = {row["stair"]: row for row in stair_finish_takeoff(catlin_model)}
    # The two stairs with no nosing: one cold and recognised, one outdoors and not.
    assert rows["ST-G-SERVICE"]["has_nosing"] is False
    assert rows["ST-G-SERVICE"]["conditioned"] is False
    assert rows["ST-SG-PORCH"]["has_nosing"] is False
    # The trap: the outdoor stair still reads as conditioned, which is why the second
    # column had to exist rather than the first one being tightened.
    assert rows["ST-SG-PORCH"]["conditioned"] is True
    for tag in ("ST-B2M", "ST-M2S"):
        assert rows[tag]["has_nosing"] is True and rows[tag]["conditioned"] is True
    assert rows["ST-S2A"]["has_nosing"] is False  # a steel kit

    billed = sum(float(row["tread_lf"]) for row in rows.values()
                 if row["conditioned"] and row["has_nosing"])
    # 136.4 until ST-M2S's lanes widened 1/16" (2026-10-23); 136.5 until its skirts took
    # 1 1/2" off each of its 14 treads (2026-10-30); 134.8 until they were scribed to the
    # wall faces (41" and 41 1/8", same day); 134.9 until ST-B2M's lanes widened (2026-11-09).
    # 90.4 until ST-A-STEPS' two 36 3/4" treads (2026-12-25).
    assert billed == pytest.approx(96.5)
