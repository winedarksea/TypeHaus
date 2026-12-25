"""R311.7.5.1 at the two ends of a flight — the risers nothing used to measure.

A flight's interior is uniform by construction: the generator lays every tread on the same
design rise, so ``structural.stair_riser_uniformity`` can only ever find a generator bug
there. The building is at the two ends, where the flight meets a floor it did not draw, and
both older rules close the loop on the flight's own design riser rather than on that floor.

catlin's ST-B2M is the case this exists for. It derived its rise from the storey table,
which on a wood bay is the TOP OF JOISTS, so it climbed 9'-1 7/16" to the joists and left an
8 1/4" step onto a living-room floor 15/16" higher — over R311.7.5.1's 7 3/4" cap and its
3/8" spread, and PASSING in both older checks. The first test below reproduces exactly that
and asserts the new rule fails it; the rest pin the pieces it is built from.
"""

from __future__ import annotations

import pytest

from typehaus.checks.code.mn_residential.stair_end_risers import stair_end_risers
from typehaus.checks.code.mn_residential.stair_nosings import tread_depth
from typehaus.checks.code.mn_residential.stairs import stair_geometry
from typehaus.checks.structural.stairs import stair_riser_uniformity
from typehaus.findings import Result
from typehaus.library import ALL_MATERIALS
from typehaus.model import (
    DeckLayer,
    FloorOpening,
    FloorOpeningPurpose,
    JoistSpec,
    Occupancy,
    PlanModel,
    Room,
    Slab,
    Stair,
)
from typehaus.quantities import ft, inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.walking_surface import (
    deck_owning_opening,
    room_finish_at,
    surfaces_at,
)

from _box_plan import WOOD, box_floor, box_library, box_plan, box_shell, box_storey
from _helpers import check_context

_FT = 0.3048
_IN = 0.0254


def _by_tag(findings, tag):
    return next(f for f in findings if tag in f.message)


def _with_element_replaced(plan, tag, **updates):
    """A copy of ``plan`` with one element swapped for an edited copy of itself.

    ``PlanModel.elements`` is a storey-keyed mapping of frozen tuples and there is no
    in-place edit; rebuilding the mapping is the supported move (model elements are
    pydantic, so ``model_copy`` and not ``dataclasses.replace``).
    """
    rebuilt = {}
    for storey, group in plan.elements.items():
        rebuilt[storey] = tuple(
            element.model_copy(update=updates)
            if getattr(element, "tag", None) == tag else element
            for element in group)
    return plan.model_copy(update={"elements": rebuilt})


# ------------------------------------------------------------------ 1. the regression
@pytest.mark.slow
def test_a_flight_stopping_at_the_joist_tops_fails(catlin_plan):
    """ST-B2M, rewound to the datum-derived rise that shipped until 2026-09-11.

    ``top_elevation`` back at 0'-0" is precisely what omitting both fields used to compute,
    so this is the real historical geometry and not a synthetic one. The FAIL has to name
    the 8.32" riser: a spread-only message would not tell the reader the step is also over
    the absolute cap.
    """
    rewound = _with_element_replaced(catlin_plan, "ST-B2M", top_elevation=inch(0.0))
    ctx = check_context(plan=rewound)
    finding = _by_tag(stair_end_risers(ctx), "ST-B2M")
    assert finding.result is Result.FAIL
    assert "8.32" in finding.message and "7.75" in finding.message

    # And the two rules that already existed still pass it — which is the whole point.
    assert _by_tag(stair_geometry(ctx), "ST-B2M").result is Result.PASS
    assert _by_tag(stair_riser_uniformity(ctx), "ST-B2M").result is Result.PASS


# ------------------------------------------------------------- 2. the house as it stands
@pytest.mark.catlin
def test_every_catlin_flight_meets_its_floors(catlin_model):
    """All six flights, both ends, measured — no UNKNOWN and no FAIL.

    An UNKNOWN here is not a lesser pass: it means the surface at one end of a flight is not
    in the model, which is what the porch stair's deliberately unmodelled threshold board
    would report if the probe reach were shorter than R311.7.6's landing.
    """
    findings = stair_end_risers(check_context(model=catlin_model))
    assert {f.result for f in findings} == {Result.PASS}
    assert len(findings) == len(catlin_model.stairs) == 6


def test_the_end_risers_equal_the_design_riser_exactly(catlin_model):
    """Every flight is drawn between the two surfaces it really meets, to the micron.

    Not a restatement of the PASS above: that allows R311.7.5.1's 3/8". Nothing in this
    house should be spending any of it, and a flight that starts to is a flight whose ends
    have drifted from its floors.
    """
    ctx = check_context(model=catlin_model)
    for finding in stair_end_risers(ctx):
        assert "within 0.00\"" in finding.message, finding.message


# ------------------------------------------------------- 3. the walking-surface helper
def test_a_storey_datum_is_not_a_walking_surface(catlin_model):
    """The 15/16" this whole rule turns on: joist tops, subfloor, then the plank."""
    deck = deck_owning_opening(catlin_model, "main", "FO-M-STAIR")
    assert deck is not None
    _tag, deck_top = deck
    storey = catlin_model.plan.storey("main")
    assert storey.elevation.meters == pytest.approx(0.0)
    # The subfloor sheet is 3/4" of the gap...
    assert deck_top == pytest.approx(inch(0.75).meters, abs=1e-9)
    # ...and RM-M-LIVING's plank is the rest.
    room, finish, depth = room_finish_at(catlin_model, "main", (12.0 * _FT, 26.4 * _FT))
    assert (room, finish) == ("RM-M-LIVING", "lvp")
    assert deck_top + depth * _IN == pytest.approx(inch(0.75 + 7 / 25.4).meters, abs=1e-6)


def test_a_coating_is_a_sourced_zero_not_a_missing_number(catlin_model):
    """RM-B-STAIR is sealed concrete: the slab top IS the surface, and that is authored.

    ``Material.coating`` already said a sealer has no plane of its own, so the finish depth
    is 0.0 rather than ``None`` — the difference between a basement flight that measures and
    one that reports UNKNOWN.
    """
    room, finish, depth = room_finish_at(
        catlin_model, "basement", (15.8 * _FT, 26.4 * _FT))
    assert (room, finish) == ("RM-B-STAIR", "sealed-concrete")
    assert depth == 0.0


@pytest.mark.slow
def test_an_unstated_finish_depth_is_unknown_not_zero(catlin_model):
    """Strip the plank's thickness and the flight must refuse to answer.

    Falling back to the deck top would under-measure by exactly the number that went
    missing, and would do it silently — a PASS by absence.
    """
    library = catlin_model.plan.library
    stripped = [material.model_copy(update={"finish_thickness_in": None})
                if material.tag == "lvp" else material
                for material in library.materials]
    plan = catlin_model.plan.model_copy(update={
        "library": library.model_copy(update={"materials": tuple(stripped)})})
    ctx = check_context(plan=plan)
    finding = _by_tag(stair_end_risers(ctx), "ST-B2M")
    assert finding.result is Result.UNKNOWN
    assert "'lvp'" in finding.message


def test_surfaces_are_found_across_storey_filing(catlin_model):
    """ST-G-SERVICE is filed on ``garage`` at both ends and arrives on a ``main`` deck.

    A storey-scoped lookup finds only SL-G-FLOOR, 2'-10" under the flight's own foot, and
    reports a 27" top riser. ``surfaces_at`` asks the physical question instead. Since
    2026-10-13 the flight rises straight to D-G-SERVICE's threshold and the deck it arrives
    on is FS-BW-FLOOR outside the door (the interior landing FS-BW-GARAGE retired).
    """
    outside = {surface.deck_tag: surface.deck_top_m
               for surface in surfaces_at(catlin_model, (8.25 * _FT, 42.95 * _FT))}
    assert outside.get("FS-BW-FLOOR") == pytest.approx(0.0, abs=1e-9), outside
    inside = {surface.deck_tag: surface.deck_top_m
              for surface in surfaces_at(catlin_model, (8.25 * _FT, 46.0 * _FT))}
    # The slab falls 1/8"/ft north: 46'-0" is 21.2' south of the door line, 2.65" up.
    door_line = 67 + 2.625 / 12
    assert inside.get("SL-G-FLOOR") == pytest.approx(
        inch(-34 + (door_line - 46.0) * 0.125).meters, abs=1e-9), inside
    assert "FS-BW-GARAGE" not in inside


def test_hardscape_counts_as_a_surface_a_flight_foots_on(catlin_model):
    """An ImperviousSurface is a surface; the entry flight's foot picks SL-WK-C over it.

    ST-BW-ENTRY sprang from a paver field until 2026-09-23. The walk now runs to its foot,
    1" over the passage floor's grade, and the flight springs from the walk. The passage
    surface was split at the tiers' landing edge (x 9'-7") on 2026-11-01, so the surface
    under this probe is the tiers' own row.
    """
    found = {surface.deck_tag: surface.deck_top_m
             for surface in surfaces_at(catlin_model, (12.0 * _FT, 39.0 * _FT))}
    assert found["'north entry tiers'"] == pytest.approx(inch(-34).meters)
    finding = _by_tag(stair_end_risers(check_context(model=catlin_model)), "ST-BW-ENTRY")
    assert finding.result is Result.PASS
    assert "off SL-WK-C" in finding.message


# ------------------------------------------------------ a flight that states no elevations
def _default_flight(**stair) -> PlanModel:
    """A basement slab, a joisted main floor under 3/4" oak, and one flight between them."""
    nodes, walls = box_shell(key="B", prefix="B", top=ft(8))
    outline = (pt(ft(2), ft(5)), pt(ft(15), ft(5)), pt(ft(15), ft(8, 6)), pt(ft(2), ft(8, 6)))
    plan = box_plan(
        FloorOpening(uid="FO00000001", tag="FO-1", purpose=FloorOpeningPurpose.STAIR,
                     outline=outline),
        box_floor(subfloor=DeckLayer(material_ref="wood", thickness=inch(0.75)),
                  openings=("FO-1",)),
        Room(uid="RM00000001", tag="RM-1", seed=pt(ft(1), ft(1)), occupancy=Occupancy.LIVING,
             floor_finish="oak"),
        Stair(uid="SR00000001", tag="S-1", floor_opening="FO-1", from_storey="cellar",
              to_storey="main", width=ft(3), start=pt(ft(2), ft(5, 3)),
              riser_thickness=inch(0.75), **stair),
        library=box_library(materials=(WOOD, *ALL_MATERIALS)))
    cellar = (*nodes, *walls, Slab(
        uid="SL00000001", tag="SL-1", outline=tuple(n.position for n in nodes),
        thickness=inch(4), assembly="EXT"))
    return plan.model_copy(update={
        "storeys": (box_storey("cellar", ft(-9), ft(8)), *plan.storeys),
        "elements": {"cellar": cellar, **plan.elements}})


def test_a_flight_with_no_elevations_climbs_finished_floor_to_finished_floor():
    ctx = check_context(plan=_default_flight(tread_material="oak"))
    (stair,) = ctx.model.stairs
    assert stair.base_elevation_m / _IN == pytest.approx(-108.0)  # the bare slab
    assert stair.arrival_elevation_m / _IN == pytest.approx(1.5)  # 3/4" sheet, 3/4" oak
    assert [f.result for f in stair_end_risers(ctx)] == [Result.PASS]
    # The arrival floor's nosing is the flight's own tread stock, so the last tread is as
    # deep as the rest.
    assert [f.result for f in tread_depth(ctx)] == [Result.PASS]


def _decked_flight(**stair) -> PlanModel:
    """``_default_flight`` with no subfloor: 1" boards on the joists at both of its ends."""
    plan = _default_flight(tread_material="oak", **stair)
    cellar, main = plan.elements["cellar"], plan.elements["main"]
    corners = tuple(e.position for e in cellar if e.element_kind == "Node")
    boards = {"outline": corners, "thickness": inch(1), "assembly": "EXT",
              "datum": "walking_surface"}
    foot = box_floor(uid="FS00000002", tag="FS-2", outline=corners,
                     joists=JoistSpec(direction="y", bearing_refs=("W-B1", "W-B3")))
    return plan.model_copy(update={"elements": {
        "cellar": (*(e for e in cellar if e.tag != "SL-1"), foot,
                   Slab(uid="SL00000002", tag="SL-2", **boards)),
        "main": (*(e.model_copy(update={"subfloor": None}) if e.tag == "FS-1" else e
                   for e in main),
                 Slab(uid="SL00000003", tag="SL-3", openings=("FO-1",), **boards))}})


def test_a_flight_between_boards_laid_on_joists_climbs_board_to_board():
    ctx = check_context(plan=_decked_flight())
    (stair,) = ctx.model.stairs
    assert stair.base_elevation_m / _IN == pytest.approx(-107.0)  # 1" boards, no finish
    assert stair.arrival_elevation_m / _IN == pytest.approx(1.75)  # 1" boards, 3/4" oak
    (finding,) = stair_end_risers(ctx)
    assert finding.result is Result.PASS
    assert "off SL-2" in finding.message and "onto SL-3" in finding.message


def test_the_joists_under_the_boards_are_not_an_end_of_the_flight():
    """Authored joist top to joist top, each end is measured to the boards, 1" and more off."""
    (finding,) = stair_end_risers(check_context(plan=_decked_flight(
        base_elevation=ft(-9), top_elevation=inch(0))))
    assert finding.result is Result.FAIL
    assert "off SL-2" in finding.message and "onto SL-3" in finding.message


def test_an_authored_rise_still_wins():
    ctx = check_context(plan=_default_flight(
        base_elevation=ft(-9), top_elevation=inch(0)))
    (stair,) = ctx.model.stairs
    assert (stair.base_elevation_m, stair.arrival_elevation_m) == (
        pytest.approx(-9 * _FT), pytest.approx(0.0))


def test_a_flight_with_no_known_tread_stock_names_the_field_to_author():
    (finding,) = tread_depth(check_context(plan=_default_flight()))
    assert finding.result is Result.FAIL and "head_nosing_material" in finding.message


def test_a_winder_derives_the_elevations_its_house_authors():
    """``ST-W`` states 121.5" and 241.5": 3/4" sheet and 3/4" oak on the 10' and 20' joists."""
    from _winder_house import WINDER_STAIR, winder_plan

    authored, derived = (resolve(winder_plan(stair=stair))[0].stairs[0] for stair in (
        WINDER_STAIR, WINDER_STAIR.model_copy(update={
            "base_elevation": None, "top_elevation": None})))
    assert derived.members == authored.members
    assert derived.arrival_elevation_m == authored.arrival_elevation_m
