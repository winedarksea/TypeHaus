"""ConstructionRule application pass (#45): authored returns -> geometry + BOM + overlay.

The four Catlin returns (CR-CONC-TO-FRAMED-SILL, CR-SAUNA-LINER-RETURN,
CR-FOUNDATION-FOAM-RETURN, CR-PORCH-MASONRY-RETURN) are authored on
``PlanModel.construction_rules``. These tests assert each emits a resolved return and a
take-off row, and carries the overlay metadata a detail recipe binds to — without touching
framing members.

A return is documentation + take-off, *not* render geometry: a correctly-placed return
duplicates the mitred layer polygon its host wall already draws, so the pass must emit no
``ResolvedSolid`` — one would render as a gray fin floating off the house in 3D and as a
phantom concrete rectangle in every building section.
"""

from __future__ import annotations

import dataclasses

import pytest
from shapely.geometry import Polygon

from typehaus.takeoff import construction_returns_takeoff


_RULE_TAGS = {
    "CR-CONC-TO-FRAMED-SILL",
    "CR-SAUNA-LINER-RETURN",
    "CR-FOUNDATION-FOAM-RETURN",
    "CR-PORCH-MASONRY-RETURN",
    "CR-LIVING-CEIL-RC",
}


def test_all_authored_returns_are_emitted(catlin_model) -> None:
    """Every authored ConstructionRule produces at least one resolved return."""
    emitted = {ret.tag for ret in catlin_model.construction_returns}
    assert _RULE_TAGS <= emitted, _RULE_TAGS - emitted


def test_every_authored_predicate_has_a_finder(catlin_model) -> None:
    """A rule whose ``applies_to`` no finder answers is inert: the pass skips it, the return
    never exists, and nothing in the build says so. The registry is the contract."""
    from typehaus.resolve.construction import _FINDERS

    predicates = {rule.applies_to for rule in catlin_model.plan.library.construction_rules}
    assert predicates <= set(_FINDERS), predicates - set(_FINDERS)


def test_returns_carry_valid_quantity_geometry(catlin_model) -> None:
    """Each return has a real (positive-area, valid) plan polygon and a z extent — the
    quantity the take-off and the overlay recipe measure."""
    for ret in catlin_model.construction_returns:
        poly = Polygon(ret.outline)
        assert poly.is_valid and poly.area > 0.0, ret.tag
        assert ret.z1_m > ret.z0_m, ret.tag


def test_returns_emit_no_solids(catlin_model) -> None:
    """Regression guard: no return may reach ``model.solids``.

    A solid here duplicated geometry the host wall already draws (z-fighting in 3D) and put
    49 phantom concrete rectangles on layer S-FNDN in every section and detail sheet. Both
    the uid and the old ``return:`` category prefix are checked, so neither route comes back.
    """
    return_uids = {ret.uid for ret in catlin_model.construction_returns}
    assert return_uids  # the guard is only meaningful if returns exist at all
    assert not [s for s in catlin_model.solids if s.uid in return_uids]
    assert not [s for s in catlin_model.solids if s.category.startswith("return:")]


def test_a_rim_shared_by_two_decks_is_foamed_once(catlin_model) -> None:
    """The plant room's two walls each cross two bands, and two decks meet in each band."""
    foam = [r for r in catlin_model.construction_returns if r.tag == "CR-PLANT-RIM-FOAM"]
    assert len({(r.element_tags[0], r.z1_m) for r in foam}) == len(foam) == 4
    (row,) = [r for r in construction_returns_takeoff(catlin_model)
              if r["category"] == "rim-spray-foam"]
    assert row["length_ft"] == pytest.approx(50.2, abs=0.1)


def test_a_rim_batt_takes_a_deck_and_never_a_room(catlin_model) -> None:
    """A wet room's rim holds foam alone; a deck's batt counts the walls standing on it, not
    the ones under it."""
    from typehaus.model import ConstructionRule
    from typehaus.resolve.construction import apply_construction_rules
    from typehaus.resolve.construction_rim import _find_rim_cavity_batt

    def rule(scope):
        return ConstructionRule(tag="T", applies_to="wall:rim_cavity_batt", kind="blocking",
                                scope_ref=scope)

    batts = list(_find_rim_cavity_batt(catlin_model, rule("FS-S-WEST")))
    assert batts and {r.storey for r in batts} == {"second"}
    assert not any(r.air_vapor_continuity for r in batts)

    assert not list(_find_rim_cavity_batt(catlin_model, rule("RM-S-PLANT")))
    library = catlin_model.plan.library.model_copy(
        update={"construction_rules": (rule("RM-S-PLANT"),)})
    plan = catlin_model.plan.model_copy(update={"library": library})
    model = dataclasses.replace(catlin_model, plan=plan, construction_returns=[],
                                solids=list(catlin_model.solids))
    (finding,) = apply_construction_rules(model)
    assert finding.check_id == "integrity.construction_rule" and not model.construction_returns


def test_returns_contribute_takeoff_rows(catlin_model) -> None:
    """Each return's take-off category bills a BOM row with a positive count and length."""
    rows = construction_returns_takeoff(catlin_model)
    categories = {row["category"] for row in rows}
    assert {"pt-sill-plate", "sauna-liner-return", "foundation-foam-return",
            "masonry-corner-return", "resilient-channel"} <= categories, categories
    for row in rows:
        assert row["count"] >= 1
        assert row["length_ft"] > 0.0
    # Rows reconcile 1:1 with the resolved returns, less the sills a wall frames as its own
    # sole plate: that board bills once, in framing, as treated stock.
    from typehaus.resolve.sill_solids import framed_on_the_pour

    framed = [r for r in catlin_model.construction_returns
              if framed_on_the_pour(catlin_model, r)]
    assert framed
    assert sum(row["count"] for row in rows) == len(catlin_model.construction_returns) - len(framed)
    plates = [m for tag in {t for r in framed for t in r.element_tags[1:]}
              if (w := catlin_model.wall(tag)) is not None for m in w.members
              if m.child_key.startswith("plate-bottom") and abs(m.z0_m - w.frame_base_z_m) < 1e-3]
    assert plates and all(m.material == "pt-syp" for m in plates)


def test_sill_plate_is_pt_bearing_and_carries_overlay_metadata(catlin_model) -> None:
    """The concrete-to-framed sill is a PT bearing plate landing on the concrete top, with
    the lap/sealant/element-tag data an overlay recipe needs.

    Two cases share the rule and the plate. A wall on a *wall* also carries the
    ``wall_foundation:`` boundary condition the detail sheet binds to; a wall on a *slab*
    (every basement partition, and several more of them) carries none, because a
    slab-to-partition junction is not a wall stack and the condition deriver has nothing to
    name. It is still the same IRC R317.1 plate and still has to be ordered."""
    sills = [r for r in catlin_model.construction_returns
             if r.tag == "CR-CONC-TO-FRAMED-SILL"]
    assert sills
    for sill in sills:
        assert sill.kind == "bearing_plate"
        # Treated, not spf (IRC R317.1), and plain PT, not KDAT: the wall pins it flat. The
        # rate does not follow it — ``construction_returns`` prices on the category.
        assert sill.material_ref == "pt-syp"
        assert sill.lap_m > 0.0
        assert sill.sealant is not None
        assert len(sill.element_tags) >= 2  # the concrete element + the framed wall
    on_walls = [s for s in sills if s.condition_key is not None]
    on_slabs = [s for s in sills if s.condition_key is None]
    assert on_walls and on_slabs, "both cases are live on this house"
    assert all(s.condition_key.startswith("wall_foundation:") for s in on_walls)
    # Only the basement slab since SL-M-DECK became FS-M-NE (decision #112): the pantry
    # partitions that stood on its cap now stand on plywood and take no treated plate.
    assert {s.element_tags[0] for s in on_slabs} == {"SL-B-FLOOR"}


def test_sauna_liner_return_declares_air_vapor_continuity(catlin_model) -> None:
    """The sauna hot-side liner return carries the vapour/air continuity claim (it is the
    control layer that must wrap onto the concrete, not merely butt)."""
    liners = [r for r in catlin_model.construction_returns
              if r.tag == "CR-SAUNA-LINER-RETURN"]
    assert liners
    assert all(r.air_vapor_continuity and r.returning_layer == "foil-polyiso"
               for r in liners)


def test_foundation_foam_return_is_thermal(catlin_model) -> None:
    """The exterior foundation foam return maintains thermal continuity around the corner."""
    foam = [r for r in catlin_model.construction_returns
            if r.tag == "CR-FOUNDATION-FOAM-RETURN"]
    assert foam
    assert all(r.thermal_continuity for r in foam)
    assert all(r.material_ref in ("xps", "icf-eps") for r in foam)


# --- floor system landing on a concrete wall ----------------------------------
# There is no ``CR-DECK-ON-CONCRETE-SILL`` rule: a framed wall and the joists beside it land
# on ONE board, so two rules over the same run would be a double-bill. There is no
# ``floor:on_concrete_wall`` finder — ``wall:framed_on_concrete`` takes the union of the two
# runs instead (``resolve/construction_sills.py``). The test below is what measures it.


def test_the_wall_sills_bill_as_pt_sill_plate(catlin_model) -> None:
    rows = [row for row in construction_returns_takeoff(catlin_model)
            if row["category"] == "pt-sill-plate"]
    assert rows
    assert sum(row["length_ft"] for row in rows) > 19.0


def test_the_basement_mudsill_covers_every_bearing_wall_end_to_end(catlin_model) -> None:
    """One board per pour, and it runs the whole pour — union across both.

    A pour can carry more wall than framed wall stacks on it; the bare remainder is where a
    floor bears alone. Each plate is full-length and names the floor systems on it as well
    as the wall above, so a second rule over the same run would be an obvious double-bill.
    """
    plate = {r.element_tags[0]: r for r in catlin_model.construction_returns
             if r.tag == "CR-CONC-TO-FRAMED-SILL"}
    # W-B-STR, W-B-CS and (decision #112) W-B-CN/CN2/CS2 are 2x6 bearing walls on footings,
    # so their plates are ``_framed_on_slab`` returns keyed on SL-B-FLOOR, not wall stacks.
    for tag in ("W-B-W1", "W-B-E1", "W-B-E2"):
        wall = catlin_model.wall(tag)
        assert tag in plate, f"{tag} bears a floor and carries no mudsill"
        run = ((wall.axis[1][0] - wall.axis[0][0]) ** 2
               + (wall.axis[1][1] - wall.axis[0][1]) ** 2) ** 0.5
        assert abs(plate[tag].length_m - run) < 0.05, f"{tag} has a bare stretch"
        assert abs(plate[tag].z0_m - wall.z1_m) < 1e-6  # on the pour, not the framed base
    assert "FS-M-NE" in plate["W-B-E2"].element_tags


# --- resilient channel under a ceiling ----------------------------------------
# The living room's ceiling gypsum hangs on channel instead of straight off the second
# floor's joists (FS-S-WEST/FS-S-EAST, the great room straddles both), so footfall from
# the bedrooms above does not arrive as impact noise. It is the
# one return billed from an *area*: the runs cross the joists at 16" o.c., so the total run
# is the ceiling field over that spacing (the same derivation radiant-wire length uses).
# The rule is scoped to RM-M-LIVING — the rest of that deck's ceiling is screwed direct.
_RC_TAG = "CR-LIVING-CEIL-RC"
_RC_SPACING_M = 16 * 0.0254


def _rc(model):
    rcs = [r for r in model.construction_returns if r.tag == _RC_TAG]
    assert len(rcs) == 1, rcs
    return rcs[0]


def _living_room(model):
    return next(r for r in model.rooms if r.tag == "RM-M-LIVING")


def _stair_hole(model) -> Polygon:
    opening = next(element for element in model.plan.all_elements()
                   if getattr(element, "tag", None) == "FO-S-STAIR")
    return Polygon([point.xy_m for point in opening.outline])


def test_the_ceiling_channel_is_scoped_to_one_room(catlin_model) -> None:
    """RM-M-LIVING is a great room that straddles the second floor's x=18' split, so its
    ceiling channel is one continuous field billed against both halves — FS-S-WEST (the
    truss half) and FS-S-EAST (I-joist, unchanged) — rather than either alone. The field
    is the room's clear face itself — the same polygon the rooms stage publishes,
    re-derived here because this pass runs long before that stage fills ``model.rooms``.
    """
    rc = _rc(catlin_model)
    assert rc.kind == "furring"
    assert rc.takeoff_category == "resilient-channel"
    assert set(rc.element_tags) == {"FS-S-WEST", "FS-S-EAST", "RM-M-LIVING"}
    assert rc.returning_layer == "gwb"  # the membrane it carries, authored on the deck
    # The clear face is the finish face, which runs to the well's edge, so the well cuts
    # the outline rather than sitting in it as a hole.
    field = Polygon(_living_room(catlin_model).clear_face).difference(_stair_hole(catlin_model))
    assert Polygon(rc.outline).area == pytest.approx(field.area)
    # A field, not a junction lap: there is no boundary condition for an overlay to join on.
    assert rc.condition_key is None


def test_the_ceiling_channel_leaves_the_stair_well_out(catlin_model) -> None:
    """No ceiling hangs under FO-S-STAIR, so no channel is ordered for it — ~70 sqft of
    RM-M-LIVING, 10% of the room and of the channel."""
    rc = _rc(catlin_model)
    room = Polygon(_living_room(catlin_model).clear_face)
    hole = _stair_hole(catlin_model)
    assert hole.intersection(room).area > 5.0  # the guard only bites if they overlap
    assert rc.length_m * _RC_SPACING_M == pytest.approx(room.difference(hole).area)
    assert rc.length_m * _RC_SPACING_M < room.area - 5.0


def test_the_ceiling_channel_length_is_its_field_over_the_spacing(catlin_model) -> None:
    """Runs cross the joists at the authored o.c., so the lineal quantity is area/spacing —
    ~525 LF for a 700 sqft ceiling at 16"."""
    rc = _rc(catlin_model)
    assert rc.lap_m == pytest.approx(_RC_SPACING_M)
    room = Polygon(_living_room(catlin_model).clear_face)
    field = room.difference(_stair_hole(catlin_model))
    assert rc.length_m == pytest.approx(field.area / _RC_SPACING_M)
    # The channel field is the room's clear face less the stair hole, derived from the
    # field above and pinned here so the number cannot drift without someone reading why.
    assert rc.length_m / 0.3048 == pytest.approx(472.5, abs=2.0)


def test_the_ceiling_channel_hangs_below_the_joist_soffit(catlin_model) -> None:
    """Under the deck, not in it: the 1/2" band tops out at the joist soffit, one 11-7/8"
    I-joist below the second-storey datum, which is where the gypsum then starts."""
    rc = _rc(catlin_model)
    assert rc.z1_m == pytest.approx(10 * 0.3048 - 11.875 * 0.0254)
    assert rc.z0_m == pytest.approx(rc.z1_m - 0.5 * 0.0254)
    assert rc.thickness_m == pytest.approx(0.5 * 0.0254)


def test_the_ceiling_channel_bills_lineal_feet_of_steel(catlin_model) -> None:
    """It is steel by the foot, not gypsum by the sheet — its own BOM row, beside (not
    inside) the ``sheet_goods`` row FS-SECOND's ``ceiling_below`` bills."""
    rows = [row for row in construction_returns_takeoff(catlin_model)
            if row["category"] == "resilient-channel"]
    assert len(rows) == 1
    assert rows[0]["material"] == "galv-steel"
    # CR-LIVING-CEIL-RC + CR-PLAY-CEIL-RC (theater) share the row
    assert rows[0]["count"] == 2
    returns = [r for r in catlin_model.construction_returns if r.kind == "furring"
               and r.material_ref == "galv-steel"]
    assert rows[0]["length_ft"] == pytest.approx(
        sum(r.length_m for r in returns) / 0.3048, abs=0.1)


def test_a_ceiling_channel_rule_naming_no_room_is_inert(catlin_model) -> None:
    """A stale ``scope_ref`` (a room renamed out from under the rule) must emit nothing —
    not crash, and above all not silently fall back to billing the whole deck."""
    from typehaus.model.assembly import ConstructionRule
    from typehaus.quantities import inch
    from typehaus.resolve.construction import _find_ceiling_channel

    rule = ConstructionRule(tag="CR-STALE", applies_to="floor:ceiling_channel",
                            kind="furring", dimension=inch(16),
                            takeoff_category="resilient-channel",
                            scope_ref="RM-M-NO-SUCH-ROOM")
    assert list(_find_ceiling_channel(catlin_model, rule)) == []


def test_an_unscoped_ceiling_channel_rule_needs_an_authored_deck_outline(catlin_model) -> None:
    """Documented limitation: an unscoped rule bills the deck's own ``outline``, and the
    pass runs before the framing stage that would otherwise derive one. FS-ATTIC authors
    no outline, so an unscoped rule finds nothing on it — scope it, or author the outline.

    FS-M-WEST/FS-M-EAST and FS-S-WEST/FS-S-EAST *do* author one (each splits a whole
    storey's deck between two systems, so each needs its own outline to scope its half),
    so an unscoped rule does reach those four. That is the same statement from the other
    side, and it is asserted here so the limitation stays a limitation of missing outlines
    rather than of decks."""
    from typehaus.model.assembly import ConstructionRule
    from typehaus.quantities import inch
    from typehaus.resolve.construction import _find_ceiling_channel

    rule = ConstructionRule(tag="CR-WHOLE-DECK", applies_to="floor:ceiling_channel",
                            kind="furring", dimension=inch(16),
                            takeoff_category="resilient-channel")
    found = list(_find_ceiling_channel(catlin_model, rule))
    assert sorted({tag for tag in ("FS-M-WEST", "FS-M-EAST", "FS-S-WEST", "FS-S-EAST", "FS-ATTIC")
                   if any(tag in item.uid for item in found)}) == [
        "FS-M-EAST", "FS-M-WEST", "FS-S-EAST", "FS-S-WEST"]


# --- the sill seal under those plates ------------------------------------------


def test_the_sill_seal_picks_its_product_from_the_wall(catlin_model) -> None:
    """Peel-and-stick where the plate joint crosses the air barrier, plain foam elsewhere.

    The predicate is a ``cladding`` layer on the framed wall's assembly — a weather skin
    means an envelope wall means the sill is where the air barrier lands on the foundation.
    It is read off the *assembly* rather than the resolved members because sills resolve
    before framing (``takeoff/anchors._is_exterior_framed_wall`` asks the same question of a
    wall that has already been framed, and cannot be used here).
    """
    from typehaus.resolve.construction_sills import (
        SILL_GASKET_FOAM,
        SILL_GASKET_PEEL_STICK,
    )

    sills = [r for r in catlin_model.construction_returns
             if r.tag == "CR-CONC-TO-FRAMED-SILL"]
    assert sills
    by_wall = {}
    for sill in sills:
        for tag in sill.element_tags:
            by_wall[tag] = sill.gasket_product
    # Exterior: the main-storey walls stacked on the perimeter pour.
    assert by_wall["W-M-W1B"] == SILL_GASKET_PEEL_STICK
    assert by_wall["W-M-E1"] == SILL_GASKET_PEEL_STICK
    # Interior: the centre bearing line and the two stair walls — neither is on the air
    # barrier, and neither should be bought the expensive product.
    assert by_wall["W-B-CN"] == SILL_GASKET_FOAM
    assert by_wall["W-B-STR"] == SILL_GASKET_FOAM
    assert by_wall["W-B-STR3"] == SILL_GASKET_FOAM
    # Every sill states a compressed thickness, and it is the in-place joint, not the roll.
    assert all(s.gasket_thickness_m is not None for s in sills)
    assert max(s.gasket_thickness_m for s in sills) < 0.125 * 0.0254 + 1e-9


def test_the_gasket_rows_reconcile_against_the_sill_returns(catlin_model) -> None:
    """The LF billed equals the LF of plate, split by product and by nothing else.

    A gasket row is deliberately NOT a second row inside
    ``construction_returns_takeoff`` — that function reconciles 1:1 with
    ``model.construction_returns`` (asserted above), and the seal is a separate purchase at
    a separate rate from the PT delta the plate row bills.
    """
    from typehaus.takeoff.anchors import sill_gasket_rows

    rows = sill_gasket_rows(catlin_model)
    assert len(rows) >= 2, rows
    gasketed = [r for r in catlin_model.construction_returns
                if r.gasket_product is not None]
    assert sum(int(row["count"]) for row in rows) == len(gasketed)
    total_ft = sum(r.length_m for r in gasketed) * 3.280839895013123
    assert sum(float(row["length_ft"]) for row in rows) == pytest.approx(total_ft, abs=0.2)
    # Every gasketed return is a sill plate; nothing else in the model grows one.
    assert {r.takeoff_category for r in gasketed} == {"pt-sill-plate"}


def test_patio_sill_and_anchors_stop_at_door(catlin_model_ro):
    from typehaus.hardware.config import SillPlateAnchorRules
    from typehaus.joints.sills import mudsill_anchor_stations
    from typehaus.resolve.geometry import unit, sub

    model = catlin_model_ro
    door = next(o for o in model.openings if o.tag == "D-B-SUNKEN")
    wall = model.wall(door.host_wall)
    direction = unit(sub(wall.axis[1], wall.axis[0]))
    def along(point):
        return sum((point[i] - wall.axis[0][i]) * direction[i] for i in (0, 1))
    low, high = door.center_along_m - door.width_m / 2, door.center_along_m + door.width_m / 2
    plates = [r for r in model.construction_returns if wall.tag in r.element_tags
              and r.tag == "CR-CONC-TO-FRAMED-SILL"]
    assert len(plates) >= 2
    for plate in plates:
        positions = [along(p) for p in plate.outline]
        assert max(positions) <= low + 1e-6 or min(positions) >= high - 1e-6
    stations = mudsill_anchor_stations(model, SillPlateAnchorRules(), plates[0].takeoff_category)
    matching = [s for s in stations if s.run_tag == plates[0].tag
                and abs(s.z_m - plates[0].z0_m) < 1e-6
                and abs(s.point_m[1] - wall.axis[0][1]) < wall.thickness_m]
    assert matching
    assert all(not low < along(s.point_m) < high for s in matching)
