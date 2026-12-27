"""Cost codes, and the $/sf denominator.

Two small things an export cannot do without. Neither existed: ``grep`` for nahb /
masterformat / uniformat / cost_code returned nothing anywhere in the repo, and no gross
area metric existed either — so a $/sf figure had no honest denominator at all.
"""

from __future__ import annotations

import pytest

from typehaus.pricing.prices import ESTIMATE_PLANS
from typehaus.takeoff.cost_codes import KEY_PATTERNS, SECTION_CODES, cost_code
from typehaus.takeoff.space_summary import build_space_summary, gross_area_sf
from typehaus.vocabulary.trades import TRADES

# Spaces that must never be billed as conditioned floor area
# (memory: catlin-house-conditioned-sqft).
_NEVER_CONDITIONED = ("garage", "sunken garden", "porch", "balcony", "breezeway")


def test_every_estimate_section_has_a_default_code() -> None:
    assert {name for name, *_ in ESTIMATE_PLANS} == set(SECTION_CODES)


def test_every_code_names_a_trade_the_viewer_actually_has() -> None:
    """The trade column reuses ``vocabulary/trades.TRADES`` rather than inventing a parallel
    vocabulary — that set is already shared with ui/src/state/vocabulary.ts and pinned by
    test_solid_trade_parity.py, and a second one would drift from it within a release."""
    named = {code.trade for code in SECTION_CODES.values()}
    named |= {code.trade for _, _, code in KEY_PATTERNS}
    assert named <= TRADES


def test_a_key_pattern_beats_the_section_default() -> None:
    assert cost_code("concrete", "slab_on_grade").nahb == "1300"
    assert cost_code("concrete", "footing_wall").nahb == "1200"
    electric, hydronic = (cost_code("floor_heat", key) for key in ("electric", "hydronic"))
    assert (electric.csi, electric.trade) == ("23 83 13", "electrical")
    assert (hydronic.csi, hydronic.trade) == ("23 83 16", "mechanical")
    assert cost_code("concrete", "anything_else").nahb == SECTION_CODES["concrete"].nahb


def test_a_house_override_beats_both_but_only_for_nahb() -> None:
    """Decision #28: the house owns its own numbers, and custom cost codes are the
    residential norm. MasterFormat is not the builder's to rename, so csi and trade stay."""
    code = cost_code("framing", "2x6", {"framing": "06-100"})
    assert code.nahb == "06-100"
    assert code.csi == SECTION_CODES["framing"].csi
    assert code.trade == "framing"


def test_a_per_key_override_beats_a_section_override() -> None:
    overrides = {"framing": "06-100", "framing:2x6": "06-110"}
    assert cost_code("framing", "2x6", overrides).nahb == "06-110"
    assert cost_code("framing", "2x4", overrides).nahb == "06-100"


def test_an_unknown_section_raises_rather_than_inventing_a_code() -> None:
    with pytest.raises(KeyError, match="no cost code"):
        cost_code("not_a_section", "x")


# --- the $/sf denominator -----------------------------------------------------------------

def test_gross_area_is_reported_per_storey_and_overall(catlin_model) -> None:
    gross = gross_area_sf(catlin_model)
    assert gross["overall"] == pytest.approx(sum(gross["storeys"].values()), abs=0.2)
    assert gross["overall"] > 0


def test_gross_exceeds_conditioned_because_it_includes_the_walls(catlin_model) -> None:
    """Rooms stop at the finish face, so a room-sum understates the building by its whole
    envelope thickness — about 6% on a 36x36 house with 12" foundation walls. That is the
    difference between the two figures and the reason both are reported."""
    summary = build_space_summary(catlin_model)["overall"]
    assert summary["gross_sf"] > summary["conditioned_sf"]
    assert summary["gross_sf"] < summary["conditioned_sf"] * 1.6


def test_the_conditioned_denominator_excludes_every_unconditioned_space(catlin_model) -> None:
    """The pin memory `catlin-house-conditioned-sqft` asks for: the garage is the plan's
    only ``conditioned=False`` Room, and the sunken garden, porch, balcony and breezeway
    contribute nothing *because they are not Rooms at all*. That is a property of the plan,
    not of a filter, so it can move without anyone noticing — hence this test."""
    conditioned = [room for room in catlin_model.rooms if room.conditioned]
    for room in conditioned:
        label = f"{room.tag} {room.occupancy}".lower()
        assert not any(word.split()[0] in label for word in _NEVER_CONDITIONED), room.tag
    summary = build_space_summary(catlin_model)["overall"]
    expected = sum(room.area_m2 for room in conditioned) * 10.7639
    assert summary["conditioned_sf"] == pytest.approx(expected, abs=0.5)


def test_the_garage_is_counted_in_gross_but_not_in_conditioned(catlin_model) -> None:
    """A builder does price garage square footage — separately, and at a different rate —
    so it belongs in gross and never in conditioned."""
    summary = build_space_summary(catlin_model)
    garage = next(row for row in summary["storeys"] if row["storey"] == "garage")
    assert garage["conditioned_sf"] == 0.0
    assert garage["unconditioned_sf"] > 0.0
    assert garage["gross_sf"] > garage["unconditioned_sf"]


def test_an_enclosure_with_no_room_in_it_is_not_floor_area(catlin_model) -> None:
    """The sunken garden's retaining walls stand on the basement storey and enclose no
    Room. Counting them would have added ~1,170 sf of "floor area" nobody builds or buys —
    which the first draft of this metric did.

    ** THE DISJOINT-POLYGON ASSUMPTION BROKE ON 2026-09-05. ** The "encloses a Room" rule
    only ever reached the court because the court was its own *separate* polygon in the wall
    union, so it could be dropped whole. W-SG-BRKBM — a grade beam bearing on W-SG-W1/E1 to
    carry W-B-BRICK clear of the house footing — makes one connected mass from the house
    wall to the court's south end, and the court stopped being a separate polygon and became
    a HOLE in the house's. `Polygon(poly.exterior)` filled it, and the basement reported
    1,965 sf: 610 sf of open sky counted as floor area. `_exterior_shells_by_storey` keeps a
    hole that lies over an open excavation floor now.

    ** AND THE SAME ASSUMPTION BROKE AGAIN AT GRADE ON 2026-09-12. ** The raised garden's
    apron used to stop 9" short of the court walls, so it too was a disjoint polygon with no
    Room in it and was dropped whole. Butting those two returns against the concrete — the
    notch was a hole in a retaining wall — merged the apron into the same mass, and the ring
    between apron and court is the terrace's washed-stone bed: 255 sf of garden, over no
    excavation (it stands 3'-4" ABOVE the yard) and so invisible to the rule above. It went
    onto the basement's gross floor area. `_exterior_shells_by_storey` keeps a hole that
    nothing is built over now as well as one over an excavation.

    ** AND THE BUILDING AXIS CLOSED THE LEFTOVER ON 2026-09-13. ** What used to be pinned
    here as honest-but-left-over is gone: the court walls' and the apron's own CONCRETE AND
    BLOCK sat inside the house basement's merged shell, so the basement carried ~160 sf more
    than the storeys above it (~86 sf of court wall, ~74 sf of SRW apron). Those walls are the
    COURT's and the YARD's, and now they are filed on those buildings' own storeys — where no
    Room sits, so they are not floor area at all. Which is this test's title: the rule was
    always right, and it only ever failed to reach walls that had nowhere else to be filed.
    """
    gross = gross_area_sf(catlin_model)["storeys"]
    # The basement is the HOUSE's basement: within a few sf of the floor above it, not 160
    # over. It is slightly *under* main, which is the footprint difference and nothing else.
    assert abs(gross["basement"] - gross["main"]) < 60, (gross["basement"], gross["main"])
    # And an enclosure with no room in it is not floor area — the court's retaining walls and
    # the raised garden's apron enclose open ground, and report exactly zero.
    for storey in ("court-low", "yard-low"):
        assert gross[storey] == 0.0, (storey, gross[storey])


# --- the section name is not the trade ---------------------------------------------------
#
# ``[concrete]`` in a prices.toml prices the whole ``structural_solids`` scope, not "the
# concrete". Until ``cost_codes._solid_code`` existed, every row in it inherited
# ``SECTION_CODES["concrete"]``, so the solid elm timbers, six painted 6x6 pillars, the
# breezeway's multiwall polycarbonate, 4.35 cy of #57 washed stone and two framed-and-taped
# duct soffits all exported under NAHB 1300 / CSI 03 30 00 CAST-IN-PLACE CONCRETE — and
# ``haus tasks`` scheduled them into the concrete sub's work package.


@pytest.mark.parametrize("key,trade", [
    ("column:ELM_TIMBER", "framing"),
    ("column:POST_CONCEALED_SPF", "framing"),
    ("glazing:BREEZEWAY_GLAZED_WALL", "openings"),
    ("glazing:GLAZED_WALL_MULTIWALL_16MM", "openings"),
    ("bug_screen:EXT_2X6", "siding"),
    ("drywell", "drainage"),
    ("drain_tile", "drainage"),
    ("sump", "drainage"),
    ("soffit", "drywall"),
    ("beam", "framing"),
])
def test_a_solid_that_is_not_a_pour_is_not_filed_as_concrete(key, trade) -> None:
    code = cost_code("concrete", key)
    assert code.trade == trade
    assert code.csi != "03 30 00"


@pytest.mark.parametrize("key", ["footing", "slab", "pad", "slab:DECK_EPS_INT",
                                 "thermal_break"])
def test_an_actual_pour_still_files_as_concrete(key) -> None:
    assert cost_code("concrete", key).trade == "concrete"


def test_a_laid_deck_in_a_slab_row_needs_its_material_to_say_so() -> None:
    """The one thing a solid's CATEGORY cannot say. "slab" covers 9" of cast concrete and a
    composite plank on 2x8 joists alike, so this is the only case the trade table cannot
    settle on its own — and silence is not evidence, so a row with no assembly stays a
    pour."""
    # A deck plank is laid by the crew that framed the deck (decision #115).
    assert cost_code("concrete", "slab:PORCH_DECK_COMPOSITE",
                     material="composite-deck").trade == "framing"
    assert cost_code("concrete", "slab:BALCONY_DECK_ALUMINUM",
                     material="aluminum-deck").trade == "framing"
    # And a slab that is neither a pour nor a deck files where its material says.
    # FPSF wing foam is the foundation contractor's (adjudicated 2026-09-12).
    assert cost_code("concrete", "slab:FROST_WING_XPS_1IN", material="xps").trade == "concrete"
    assert cost_code("concrete", "slab:GARDEN_PUTTING_GREEN",
                     material="kbg-sod").trade == "landscaping"
    assert cost_code("concrete", "slab:DECK_EPS_INT",
                     material="concrete").trade == "concrete"
    assert cost_code("concrete", "slab", material=None).trade == "concrete"


def test_the_footing_account_survives_the_derivation() -> None:
    """``KEY_PATTERNS`` runs first and carries refinements the category cannot know: a
    footing is NAHB 1200 against flatwork's 1300, two accounts and often two subs."""
    assert cost_code("concrete", "footing").nahb == "1200"
    assert cost_code("concrete", "slab").nahb == "1300"


def test_every_trade_a_solid_category_can_name_has_an_account() -> None:
    """The derivation is keyed on the trade table, so a solid category added there must not
    fall back to the concrete default just because nobody added an account for its trade."""
    from typehaus.takeoff.cost_codes import _SOLID_TRADE_CODES
    from typehaus.vocabulary.trades import SOLID_CATEGORY_TRADE

    # Concrete is absent on purpose: a pour falls through to the footing/flatwork rows.
    assert set(SOLID_CATEGORY_TRADE.values()) <= set(_SOLID_TRADE_CODES) | {"concrete"}


def test_no_catlin_solid_reaches_the_concrete_sub_unless_it_is_concrete(
        catlin_model, catlin_areas) -> None:
    """End to end, against the real house: every priced solid filed under the concrete trade
    is either a pour or a row that never said what it was made of."""
    from typehaus.pricing.prices import estimate_costs, load_prices
    from typehaus.takeoff.bom import bill_of_materials

    prices = load_prices(catlin_model.plan.source_root)
    bom = bill_of_materials(catlin_model)
    material_of = {(row["category"], row.get("assembly")): row.get("structure_material")
                   for row in bom["structural_solids"]}
    concrete_keys = {row["key"] for row in
                     estimate_costs(bom, prices, catlin_areas)["sections"]["concrete"]["rows"]
                     if row["trade"] == "concrete"}
    from typehaus.vocabulary.trade_rules import material_trade

    for key in concrete_keys:
        category, _, assembly = key.partition(":")
        material = material_of.get((category, assembly or None))
        # The one deliberate exception: FPSF wing foam laid in the foundation sequence is
        # the foundation contractor's (adjudicated 2026-09-12).
        laid_foam = category in ("slab", "pad") and material_trade(material) == "insulation"
        assert material in (None, "concrete") or laid_foam, \
            f"{key} bills as concrete but is {material}"


# --- and the converse, which is what let a whole trade slip ------------------------------
#
# ``_NOT_A_POUR`` caught a plank filed as a slab from the day ``_solid_code`` existed, and
# nothing caught a POUR filed as framing. ``solid_trade`` maps ``"column"`` to ``framing`` —
# right for a 6x6 post — so all twelve of catlin's cast concrete columns priced out of
# ``[concrete]``, exported under NAHB 2000 / CSI 06 11 00 / trade ``framing``, scheduled
# into the framer's package after the concrete had cured, and landed in the
# ``weathertight`` milestone instead of ``foundation``. The test above only ever asked the
# other direction, which is exactly why it passed throughout.


@pytest.mark.parametrize("key", ["column:PIER_CONCRETE_12",
                                 "column:SUNKEN_GARDEN_COLUMN_12"])
def test_a_cast_column_is_filed_with_the_concrete_sub(key) -> None:
    """A cast column is poured with the foundation or it is not poured at all."""
    from typehaus.takeoff.cost_codes import cost_code

    code = cost_code("concrete", key, None, "concrete")
    assert code.trade == "concrete"
    assert code.csi == "03 30 00"
    assert code.nahb == "1300"


@pytest.mark.parametrize("key", ["column:ELM_TIMBER", "column:POST_CONCEALED_SPF",
                                 "column:POST_KDAT"])
def test_a_wood_column_stays_with_the_framer(key) -> None:
    """The other half of the rule, and the one a careless fix would break. ``_IS_A_POUR``
    is consulted only where ``material`` POSITIVELY says concrete; a wood column says wood
    and a row with no assembly says nothing, and neither is evidence of a pour."""
    from typehaus.takeoff.cost_codes import cost_code

    for material in ("wood", None):
        code = cost_code("concrete", key, None, material)
        assert code.trade == "framing", f"{key} at material={material!r}"
        assert code.csi == "06 11 00"


def test_every_catlin_pour_reaches_the_concrete_sub(catlin_model, catlin_areas) -> None:
    """The converse of ``test_no_catlin_solid_reaches_the_concrete_sub_unless_it_is_concrete``,
    end to end on the real house: a priced solid whose ``structure_material`` says concrete
    must be filed on the concrete trade, whatever its category calls it."""
    from typehaus.pricing.prices import estimate_costs, load_prices
    from typehaus.takeoff.bom import bill_of_materials

    prices = load_prices(catlin_model.plan.source_root)
    bom = bill_of_materials(catlin_model)
    material_of = {(row["category"], row.get("assembly")): row.get("structure_material")
                   for row in bom["structural_solids"]}
    rows = estimate_costs(bom, prices, catlin_areas)["sections"]["concrete"]["rows"]
    pours = [row for row in rows
             if material_of.get((row["key"].partition(":")[0],
                                 row["key"].partition(":")[2] or None)) == "concrete"]
    assert pours, "the house has cast solids; if this empties, the walk is broken"
    for row in pours:
        assert row["trade"] == "concrete", f"{row['key']} is a pour filed as {row['trade']}"


# --- facts beat spelling (2026-09-12) ------------------------------------------------------


@pytest.mark.parametrize("row,trade", [
    ({"domain": "electrical"}, "electrical"),
    ({"domain": "electrical", "services": ["power_120"]}, "electrical"),
    ({"domain": "electrical", "services": ["data", "power_120"]}, "low_voltage"),
    ({"domain": "electrical", "services": []}, "low_voltage"),     # a Class 2 controller
    ({"domain": "plumbing"}, "plumbing"),
    ({"domain": "appliance"}, "furniture"),
    ({"domain": "furniture", "type": "CASE-PENINSULA-120", "name": "Peninsula run"},
     "carpentry"),
    ({"domain": "furniture", "type": "FURN-BED-KING", "name": "King bed"}, "furniture"),
    ({"domain": "furniture", "type": "FT-CURTAIN-ROD-48", "name": "Curtain rod, 48\""}, "furniture"),
    ({"domain": "mechanical", "services": ["power_240"], "equipment_kind": "space_heater",
      "name": "Gree FLEXX Ultra electric heat kit, 4.6 kW"}, "mechanical"),
    ({"domain": "mechanical", "services": ["supply_air", "power_240"],
      "equipment_kind": "ducted_air_handler"}, "mechanical"),
    ({"domain": "mechanical", "services": ["water_cold", "water_hot", "power_240"],
      "equipment_kind": "water_heater"}, "plumbing"),
    ({"domain": "mechanical", "services": ["power_240"], "equipment_kind": "inverter"},
     "electrical"),
    ({"domain": "mechanical", "services": ["power_240"], "equipment_kind": "heat_pump"},
     "mechanical"),
])
def test_a_placeable_files_by_its_domain_and_services(row, trade) -> None:
    assert cost_code("placeables", "X", row=row).trade == trade


@pytest.mark.parametrize("row,trade", [
    ({"scope": "wall", "function": "finish", "material": "gwb"}, "drywall"),
    ({"scope": "wall", "function": "finish", "material": "latex-paint"}, "paint"),
    ({"scope": "wall", "function": "finish", "material": "sauna-shiplap"}, "carpentry"),
    ({"scope": "wall", "function": "cladding", "material": "board-batten-24"}, "siding"),
    ({"scope": "roof", "function": "cladding", "material": "standing-seam"}, "roofing"),
    ({"scope": "roof", "function": "sheathing", "material": "struct-1-plywood"}, "framing"),
    ({"scope": "wall", "function": "insulation (cavity)", "material": "fiberglass"},
     "insulation"),
    ({"scope": "slab", "function": "membrane", "material": "polyethylene"}, "concrete"),
    ({"scope": "slab", "function": "sheathing", "material": "capillary-break-stone"}, "earth"),
    ({"scope": "slab", "function": "finish", "material": "kbg-sod"}, "landscaping"),
])
def test_an_envelope_layer_files_by_function_scope_and_material(row, trade) -> None:
    from typehaus.library.materials import ALL_MATERIALS
    from typehaus.takeoff.solid_sections import STATED_TRADE

    row = {**row, STATED_TRADE: {m.tag: m.trade for m in ALL_MATERIALS if m.trade}}
    assert cost_code("envelope_layers", str(row["material"]), row=row).trade == trade


def test_no_catlin_mep_placeable_bills_as_furniture(catlin_model, catlin_areas) -> None:
    """The audit finding: 105 ED/EQ/REG/FX rows, ~$87k, filed under furniture."""
    from typehaus.pricing.prices import estimate_costs, load_prices
    from typehaus.takeoff.bom import bill_of_materials

    prices = load_prices(catlin_model.plan.source_root)
    bom = bill_of_materials(catlin_model)
    rows = estimate_costs(bom, prices, catlin_areas)["sections"]["placeables"]["rows"]
    assert rows
    for row in rows:
        prefix = row["key"].split("-", 1)[0]
        if prefix in ("ED", "EQ", "REG", "FX"):
            assert row["trade"] != "furniture", row["key"]


def test_catlin_allowances_split_across_their_trades(catlin_model, catlin_areas) -> None:
    from typehaus.pricing.prices import estimate_costs, load_prices
    from typehaus.takeoff.bom import bill_of_materials

    prices = load_prices(catlin_model.plan.source_root)
    bom = bill_of_materials(catlin_model)
    rows = estimate_costs(bom, prices, catlin_areas)["sections"]["allowances"]["rows"]
    by_key = {row["key"]: row["trade"] for row in rows}
    assert by_key["site-general-conditions"] == "general"
    assert by_key["site-scaffolding-and-lift-rental"] == "general"
    assert by_key["permits-mep"] == "general"
    assert by_key["site-excavation-backfill-grading"] == "earth"
    assert by_key["envelope-air-sealing-and-blower-door"] == "insulation"
    assert by_key["paint-trim-residual"] == "paint"
    assert by_key["finish-wall-tile-material"] == "tile"
    assert by_key["masonry-mason-minimum-call-out"] == "masonry"
    assert by_key["insulation-theater-ceiling-batts"] == "insulation"
    assert by_key["drywall-cased-openings"] == "drywall"
    assert by_key["landscaping-seed-and-erosion-blanket"] == "landscaping"
    assert by_key["finish-floor-prep-and-self-levelling"] == "flooring"
    assert "earth" not in {t for k, t in by_key.items() if k.startswith("permits-")}


def test_a_types_authored_bid_trade_wins_over_its_name() -> None:
    from typehaus.takeoff.cost_facts import fact_trade

    row = {"domain": "furniture", "name": "Sofa", "type": "T-1"}
    assert fact_trade("placeables", row) == "furniture"
    assert fact_trade("placeables", {**row, "bid_trade": "carpentry"}) == "carpentry"


@pytest.mark.parametrize(("part", "carrier", "kind", "trade"), [
    ("tubular P-trap with PVC adapter", "appliance", None, "plumbing"),
    ("24V contactor, strap mounted", "appliance", None, "electrical"),
    ("auxiliary drain pan", "equipment", "ducted_air_handler", "mechanical"),
    ("relief valve", "equipment", "water_heater", "plumbing"),
    ("metal bend support", "equipment", "water_manifold", "plumbing"),
    ("washer inlet hoses, braided pair", "appliance", None, "plumbing"),
    ("icemaker water line, 1/4in", "appliance", None, "plumbing"),
    ("gas connector, 48in stainless", "appliance", None, "plumbing"),
    ("dryer duct kit, 4in rigid", "appliance", None, "mechanical"),
])
def test_an_install_part_files_by_what_carries_it_and_what_it_is(part, carrier, kind, trade):
    row = {"part": part, "carrier": carrier, "equipment_kind": kind}
    assert cost_code("install_parts", part, row=row).trade == trade
