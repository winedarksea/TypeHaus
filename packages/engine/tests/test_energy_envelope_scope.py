"""What the block load counts, and what it comes to — pinned, because nothing pinned it.

**No test or golden held any absolute block-load number before this file.**
``houses/catlin/out/`` is gitignored and every energy assertion in the suite was relational
or structural, so the whole-house scope could drift 20% in either direction and the suite
stayed green. It did drift: a review found every component line wrong, in both directions,
by 0.5–2.0 kBtu/h, with a total that survived by cancellation. This file is the coverage
that would have caught it.

Two kinds of test here, and the second kind is the one worth reading:

* ``test_the_catlin_block_load_is_pinned`` holds the numbers. A diff on it is a diff on a
  Btu/h figure, which tells a reviewer that something moved and nothing about what.
* the rest hold the **classifications** — the sorted wall set, which slab is an interior
  floor and why, which wall is graded at the court floor. A diff on one of those is
  readable in review in a way a Btu/h number is not, and each one is aimed at a specific
  wrong answer the derivation was measured against.

Oracled by ``houses/catlin/notes/block_load_basis.md``; the arithmetic behind §§1-3 is in
``test_energy_ground.py``.
"""

from __future__ import annotations

import pytest

from typehaus.checks.building_science.wwr import _facade_for_wall
from typehaus.checks.registry import Preferences
from typehaus.energy import estimate_block_load
from typehaus.resolve.envelope_geometry import (
    carries_a_weather_skin,
    envelope_geometry,
)
from typehaus.resolve.solid_categories import in_slab_family

# --- the pinned result ---------------------------------------------------------------------

# 31,672.5 -> 31,057.0 (2026-09-24): conditioned volume is finish-face area x height now,
# 46,159 -> 41,291 ft3, which takes 610 Btu/h off infiltration (note §6).
# WIN-M-LIV-S2 (2026-09-27) replaces 10 sf of insulated wall with tempered glass:
# windows gain 2.50 UA, walls lose 0.29 UA, and heating rises to 31,250 Btu/h.
# WIN-M-LIV-E3 (2026-10-03) added 9 sf: +2.25 window UA, -0.207 wall UA.
# WIN-M-DINING-E (2026-10-16) replaces E3 and EAST-MID (18 sf total) with a 21 sf picture
# unit: +3 sf net glass, +0.75 window UA, -0.063 wall UA. The updated block load is pinned.
# 2026-10-21, R310: WIN-S-SUITE1/2 27x36 -> 27x54 (+6.75 sf at U-0.25) and WIN-S-PLANT3
# 27x36 -> 27x54 (+3.375 sf at U-0.14): +2.160 window UA, -0.229 wall UA, x85 F = +164.
# 2026-10-21, named products (plan/window_types.py, plan/door_types.py): window UA
# 68.284 -> 48.673 over the same 290.8 sf, door UA 24.0 -> 18.0 (U-0.20 -> 0.15) — -25.611
# x 85 F = -2,177. Cooling: conduction -25.611 x 15 F = -384; the 10:30 glass +753 (SHGC by
# product; notes/solar_gain_basis.md); AED excursion 740 -> 684. D-M-ENTRY opaque again
# (later that day): -301.0 of north glass, -13.9 of excursion -> 21,705.3.
# 2026-10-25 French pairs: 100 sf x (0.21 - 0.15) = +6 UA, x85 F = +510 heating.
# 2026-10-29 D-M-ENTRY's derived RO: its 37-5/8 x 82 unit replaces the 36 x 80 void,
# +1.43 sf of door from wall, +0.18 UA, +15.4 heating, +2.7 cooling.
# 29,997.3 before the door holds released (2026-10-29): D-M-PORCH bills its published unit.
# The court backup's 2" EPS came off (2026-11-04, the brick moved flush onto the strips):
# heating 30,170.7 -> 30,182.8, cooling 20,231.9 -> 20,337.4.
# 2026-11-16 east facade rebalance (dining triad, BED3 27x48, BED3-N gone): +11.7 sf glass.
# 2026-12-27 gable windows: +29.71 sf of glass from wall, +4.387 window UA, -0.685 wall UA,
# x85 F = +314.7 on 30,337.5; cooling +633.5 (+55.5 conduction, the rest glass and excursion).
# 2026-12-28 flankers variant-only: -11.46 sf glass, heating -123.6, cooling -524.2.
_HEATING_BTUH = 30_528.6
# SENSIBLE, and the tonnage is the TOTAL over 12,000. The Manual-J-shaped cooling pass
# (hourly glass at one house-wide peak hour + AED excursion, internal gains, occupant
# latent) moved this from 22,154.4 and the tonnage from 1.8462: the hourly walk took 5.2
# kBtu/h off the glass, the internal gains put 2.8 back, the latent 1.4, and the roof's
# sol-air term — live once the owner stated the panel colour — put 329 back on top.
# WIN-A-S2/-S3 WT-1436 -> WT-1424 (c3c46cff): -2.33 sf glass, 21,021.1 -> 20,867.9.
# Restoring WIN-M-LIV-S2 raises the 10:30 glass peak and the cooling result below.
# The same west glass lifts the day's average more than its 10:30 peak, so the AED
# excursion falls 1,070 -> 740 and cooling 21,847 -> 21,707 while the glass peak rises 162.
# French pairs: +90 conduction -1,452.2 peak glass -183.2 AED = -1,545.4 sensible.
# 2026-11-04 (notes/block_load_basis.md Revisions): the glass is the daily average plus the
# excursion, not the peak plus it (-3,216.4); summer 90 -> 88 F (-598.9); the air-side
# latent at 88/72 F against 75 F / 50% (+4,676.4).
# 2026-11-11: RM-A-STUDIO is a craft room, six occupants not seven (notes/solar_gain_basis.md):
# exactly -230 sensible and -200 latent off 16,525.7 / 6,077.3.
_COOLING_SENSIBLE_BTUH = 17_193.2
_LATENT_BTUH = 5_878.3
_COOLING_TONS = 1.9226
_INTERNAL_SENSIBLE_BTUH = 2_580.0

# ``(kind, area_ft2, ua_btu_per_hour_f)`` in the order the report emits them.
# The 17'-0" court (2026-09-22): W-B-S2-FR/-S3-FR lost 1' each (2 x 8.52' = -17.0 sf), the
# concrete W-B-S1/-S4 gained 1' each (+12.2 sf buried, +2.6 sf proud).
_COMPONENTS = (
    # 27" -> 27 1/2" ROs (2026-10-23): 2.8 sf from walls (3186.9 / 72.587) to windows
    # (290.8 / 48.673).
    # W-B-S2-FR/-S3-FR stop at their plates under W-M-S1/-S2's band (#107, 2026-10-31): the
    # band was counted twice, −25.2 sf.
    # The court backup's EPS off (2026-11-04): the proud walkout loses R-8 (11.677 -> 11.766)
    # and the shell it bounds re-cuts walls, roof and glass by a few sf.
    # East facade rebalance (2026-11-16): +11.7 sf from walls to windows.
    # Six gable windows (2026-12-27): 29.71 sf from walls to windows.
    ("walls", 3132.7, 71.625),
    ("foundation_walls", 775.5, 28.604),
    ("foundation_walls_above_grade", 255.7, 11.766),
    ("roof", 1544.4, 29.059),
    ("slab", 1296.0, 25.468),
    # WIN-S-HALL-N took the Drutex tilt-turn (2026-12-26): 51.590 -> 51.223, same area.
    ("windows", 323.56, 53.892),
    # Two revised catalog pairs use assembled unit area, not their wider framed ROs. D-M-PORCH
    # left its held 60x80 void for its 62 9/16 x 82 unit (2026-10-29): +2.29 sf.
    ("doors", 128.30, 25.66),
)

# The whole envelope, by tag. 50 walls.
_ENVELOPE_WALLS = (
    "W-A-N1", "W-A-N2", "W-A-N2B", "W-A-S1", "W-A-S2", "W-A-S3",
    "W-B-E1", "W-B-E2", "W-B-N1", "W-B-N2", "W-B-N3", "W-B-N4",
    "W-B-S1", "W-B-S2", "W-B-S2-FR", "W-B-S3", "W-B-S3-FR", "W-B-S4",
    "W-B-W1", "W-B-W2",
    "W-M-E1", "W-M-N1", "W-M-N1B", "W-M-N2", "W-M-N3", "W-M-N3B",
    "W-M-S1", "W-M-S2", "W-M-W1", "W-M-W1B", "W-M-W1C", "W-M-W2", "W-M-W3", "W-M-W4",
    "W-S-E1", "W-S-E2", "W-S-E3", "W-S-E4", "W-S-N1", "W-S-N1B", "W-S-N2", "W-S-N3",
    "W-S-N3B", "W-S-S1", "W-S-S2", "W-S-W1", "W-S-W1B", "W-S-W2", "W-S-W3", "W-S-W4",
)

# The eight stem walls of the DETACHED garage plus the retired breezeway screen wall. They
# are filed on the house's own ``main`` storey key because they share the plan frame.
_DETACHED_GARAGE_WALLS = (
    "W-GF-E", "W-GF-N", "W-GF-N2", "W-GF-S-DR",
    "W-GF-S1", "W-GF-S2", "W-GF-S3", "W-GF-W",
)

# The walls ``both_faces_interior`` is the ONLY test that excludes: they bound a conditioned
# room, they carry a skin or are cast as foundation, and there is interior space on both
# faces. The naive "conditioned on exactly one side" rule kept them. The three basement
# centre pours (W-B-CN/CN2/CS2) left with decision #112: framed now, neither cast nor skinned.
_INTERIOR_BUT_BOUNDING = ("W-M-TUBDK-S", "W-M-TUBDK-W")


def _report(model):
    return estimate_block_load(model, Preferences(
        ach50=1.0, window_u=0.25, infiltration_storeys=2.0,
        adequate_overhang_ft=0.0))


# --- 1. the numbers -------------------------------------------------------------------------

@pytest.mark.catlin
def test_the_catlin_block_load_is_pinned(catlin_model_ro) -> None:
    """The only test that holds an absolute figure, and the only one that would have caught
    any of the six defects this file was written for.

    ``rel=0.005`` is deliberate: tighter and a shapely or libm difference between platforms
    breaks it, looser and a real half-kBtu/h component error hides inside it.
    """
    report = _report(catlin_model_ro)
    assert report.unknown_inputs == (), report.unknown_inputs
    assert report.heating_load_btu_per_hour == pytest.approx(_HEATING_BTUH, rel=0.005)
    assert report.cooling_load_btu_per_hour == pytest.approx(
        _COOLING_SENSIBLE_BTUH, rel=0.005)
    assert report.latent_btu_per_hour == pytest.approx(_LATENT_BTUH, rel=0.005)
    assert report.cooling_tons == pytest.approx(_COOLING_TONS, rel=0.005)
    # A ton is a TOTAL, so the tonnage is the sensible AND the latent over 12,000. It was
    # sensible-only, which under-stated every selection by the latent share.
    assert report.cooling_tons == pytest.approx(
        (report.cooling_load_btu_per_hour + report.latent_btu_per_hour) / 12000.0)


def test_zone_glass_is_not_scaled_by_volume_share(catlin_model_ro) -> None:
    """A zone's glass is walked over its own openings, so the zones' daily averages partition
    the house's. Scaling it by volume share too cut each zone's glass about in half. The 2%
    is the glass in rooms no heat pump zone lists."""
    from typehaus.takeoff.hvac import heating_zones

    preferences = Preferences(ach50=1.0, window_u=0.25, infiltration_storeys=2.0,
                              adequate_overhang_ft=0.0)
    zones, _ = heating_zones(catlin_model_ro, preferences)
    parts = sum(estimate_block_load(catlin_model_ro, preferences,
                                    rooms=frozenset(zone.rooms)).solar_btu_per_hour
                for zone in zones if zone.rooms)
    # RM-S-PLANT is in no zone since 2026-11-12 (its own heater), and has the most glass.
    parts += estimate_block_load(catlin_model_ro, preferences,
                                 rooms=frozenset({"RM-S-PLANT"})).solar_btu_per_hour
    assert parts == pytest.approx(_report(catlin_model_ro).solar_btu_per_hour, rel=0.02)


@pytest.mark.catlin
def test_every_component_line_is_pinned_not_only_the_total(catlin_model_ro) -> None:
    """**The total was right to 1% while every one of its parts was wrong.** A sum is not
    coverage: five corrections of 0.5-2.0 kBtu/h each moved this house's heating figure by
    17 Btu/h, because they pushed in both directions. Pin the parts."""
    report = _report(catlin_model_ro)
    actual = tuple((c.kind, c.area_ft2, c.ua_btu_per_hour_f) for c in report.components)
    assert [kind for kind, _, _ in actual] == [kind for kind, _, _ in _COMPONENTS]
    for (kind, area, ua), (_, want_area, want_ua) in zip(actual, _COMPONENTS, strict=True):
        assert area == pytest.approx(want_area, rel=0.005), kind
        assert ua == pytest.approx(want_ua, rel=0.005), kind


def test_the_two_ground_coupled_components_carry_the_derived_ground_delta(
        catlin_model_ro) -> None:
    """Note §1: 45.14 °F, derived as ``70 - (46.858 - 22)``. It was 23 °F — the annual mean
    — which is nearly a factor of two on every below-grade surface in the house."""
    report = _report(catlin_model_ro)
    by_kind = {c.kind: c for c in report.components}
    assert by_kind["foundation_walls"].heating_delta_f == pytest.approx(45.14, abs=0.01)
    assert by_kind["slab"].heating_delta_f == pytest.approx(45.14, abs=0.01)
    for kind in ("walls", "foundation_walls_above_grade", "roof", "windows", "doors"):
        assert by_kind[kind].heating_delta_f == pytest.approx(85.0), kind


# --- 2. the classifications -----------------------------------------------------------------

@pytest.mark.catlin
def test_the_envelope_wall_set_is_exactly_these_tags(catlin_model_ro) -> None:
    """A diff on this list is readable in review; a diff on a Btu/h number is not.

    The derivation that produced it was measured against the naive alternative — "a wall is
    envelope when conditioned space stands on exactly one side of it", probed off the wall
    faces — which moved 25 walls, 12 right and 13 wrong. The three tests this composes are
    each aimed at one family of those 13 (→ ``envelope_geometry``'s module docstring).
    """
    geometry = envelope_geometry(catlin_model_ro)
    actual = tuple(sorted(wall.tag for wall in catlin_model_ro.walls
                          if geometry.is_envelope_wall(wall)))
    assert actual == tuple(sorted(_ENVELOPE_WALLS))


def test_the_detached_garage_stem_is_not_the_houses_envelope(catlin_ctx) -> None:
    """Two halves of what LOOKS like one question, and they have opposite answers.

    The garage is detached and unconditioned, so its nine stem walls carry no UA against the
    house's interior setpoint and must be out of the block load. But ``GARAGE_ICF_6`` must
    stay IN ``conditioned_envelope_assemblies``, because the condensation FAIL on it is what
    ``houses/catlin/guide/decks-garage.md`` (Garage base band and stem) records as the reason
    for the coil band's 1/4" vented standoff — a real detail on a real wall.

    They are held in one test because the hazard is that they look like the same question.
    Strengthening ``_storey_is_conditioned`` — the obvious way to drop the garage — deletes
    that FAIL, which is why that function was deliberately left alone and only its uses in
    the block load were removed.
    """
    from typehaus.checks.building_science.condensation import (
        conditioned_envelope_assemblies,
    )

    geometry = envelope_geometry(catlin_ctx.model)
    for tag in _DETACHED_GARAGE_WALLS:
        wall = catlin_ctx.model.wall(tag)
        assert wall is not None, tag
        assert not geometry.is_envelope_wall(wall), tag
        assert not geometry.bounds_conditioned_space(wall), tag
    assert "GARAGE_ICF_6" in conditioned_envelope_assemblies(catlin_ctx)


def test_the_sunken_garden_walkout_walls_are_envelope(catlin_brick_model_ro) -> None:
    """The two walls the scope fix ADDS, and the veneer wythe it must still keep out.

    ``W-B-S2-FR`` / ``W-B-S3-FR`` are framed walls standing in the open air of the sunken
    court; no room polygon reaches them and the old rule wanted a cladding layer, so they
    were envelope only by luck of that layer. ``W-B-BRICK`` is a glazed-brick wythe standing
    1" off the court wall — the envelope it appears to be is already counted behind it — and
    its two unglazed rough openings have no window type, so admitting it takes the whole
    block load to UNKNOWN over 0.34 sf of hole.
    """
    geometry = envelope_geometry(catlin_brick_model_ro)
    for tag in ("W-B-S2-FR", "W-B-S3-FR"):
        assert geometry.is_envelope_wall(catlin_brick_model_ro.wall(tag)), tag
    brick = catlin_brick_model_ro.wall("W-B-BRICK")
    assert not geometry.is_envelope_wall(brick)
    # Excluded on GEOMETRY — its body is 0.154 m off the nearest conditioned room's face —
    # not on the ``"W-B-BRICK"`` tag prefix this used to carry.
    assert not geometry.bounds_conditioned_space(brick)

    report = _report(catlin_brick_model_ro)
    brick_openings = {opening.tag for opening in catlin_brick_model_ro.openings
                      if opening.host_wall == "W-B-BRICK"}
    assert brick_openings  # the wythe really does host two, so this is a real exclusion
    assert not any(tag in item for tag in brick_openings
                   for item in report.unknown_inputs)
    # And the real glazing in that elevation is the court wall's, on the south facade.
    for tag in ("D-B-SUNKEN", "WIN-B-SAUNA"):
        opening = next(o for o in catlin_brick_model_ro.openings if o.tag == tag)
        host = catlin_brick_model_ro.wall(opening.host_wall)
        assert geometry.is_envelope_wall(host), tag
        assert _facade_for_wall(host, catlin_brick_model_ro) == "S", tag


def test_a_chase_and_an_unmodelled_attic_void_are_interior(catlin_model_ro) -> None:
    """``both_faces_interior`` is the only one of the three tests that excludes these,
    and it is why the rule needs an interior REGION rather than a room-coverage test.

    ``INTERIOR = fill_holes(⋃ rooms ∪ ⋃ wall bodies) − ⋃ wall bodies``. Filling the holes is
    what turns a bath chase and an unmodelled attic void into interior — no room polygon
    covers either — and subtracting the bodies back out is what stops the 1" gap behind
    ``W-B-BRICK`` reading as interior for ``W-B-S2-FR``. A morphological closing reaches
    neither: they are holes, not concavities.

    Pinned as a SET so the repair is not quietly simplified back out.
    """
    geometry = envelope_geometry(catlin_model_ro)
    caught = tuple(sorted(
        wall.tag for wall in catlin_model_ro.walls
        if geometry.bounds_conditioned_space(wall)
        and (carries_a_weather_skin(wall) or wall.is_foundation)
        and geometry.both_faces_interior(wall)))
    assert caught == tuple(sorted(_INTERIOR_BUT_BOUNDING))


def test_an_interior_floor_between_two_conditioned_storeys_carries_no_ua(
        catlin_model_ro) -> None:
    """A slab is envelope when EXACTLY ONE side is conditioned, and the assertion is on the
    REASON rather than on the outcome, so a slab that drops out for the wrong reason fails.

    ``SL-M-TUBDK`` has a bathroom above and the mechanical room below (``SL-M-DECK``, the
    other, became a joisted floor in decision #112). It was in the block load, billed as an
    envelope floor at a soil ΔT. The two yard pads are the other error in the same list —
    conditioned on NEITHER side, 6.9 and 9.3 sf of concrete under an outdoor condenser — and
    they were excluded from the MN table by a named tag and from nothing else.
    """
    geometry = envelope_geometry(catlin_model_ro)
    by_tag = {solid.tag: solid for solid in catlin_model_ro.solids
              if in_slab_family(solid.category)}
    is_envelope, reason = geometry.is_envelope_slab(by_tag["SL-M-TUBDK"])
    assert not is_envelope
    assert reason.count("conditioned") == 2, reason
    for tag in ("SL-M-HP1PAD", "SL-SG-HPPAD"):
        is_envelope, reason = geometry.is_envelope_slab(by_tag[tag])
        assert not is_envelope, tag
        assert reason == "above=outside(None) below=outside(None)", (tag, reason)
    # The basement floor is the one that IS envelope, and the garage floor faces a BUFFER —
    # a third answer, which is what lets the next house name the gap instead of guessing a
    # garage temperature.
    assert geometry.is_envelope_slab(by_tag["SL-B-FLOOR"])[0]
    assert "buffer" in geometry.is_envelope_slab(by_tag["SL-G-FLOOR"])[1]
    assert not geometry.is_envelope_slab(by_tag["SL-G-FLOOR"])[0]


def test_the_house_roof_is_envelope_and_the_two_outbuilding_roofs_are_not(
        catlin_model_ro) -> None:
    """Nothing is above a roof, so the test is one-sided: is conditioned space below it.
    ``RF-GARAGE`` reads *buffer* and ``RF-BW-CANOPY`` reads *outside* — two different facts,
    and the old per-storey screen could tell neither from the house's own roof."""
    geometry = envelope_geometry(catlin_model_ro)
    by_tag = {roof.tag: roof for roof in catlin_model_ro.roofs}
    assert geometry.is_envelope_roof(by_tag["RF-HOUSE"])[0]
    assert not geometry.is_envelope_roof(by_tag["RF-GARAGE"])[0]
    assert "buffer" in geometry.is_envelope_roof(by_tag["RF-GARAGE"])[1]
    assert not geometry.is_envelope_roof(by_tag["RF-BW-CANOPY"])[0]


# --- 3. the grade split ---------------------------------------------------------------------

def test_the_walkout_wall_is_graded_at_the_court_floor_not_the_site_plane(
        catlin_model_ro) -> None:
    """Note §4. ``Site.grade`` is one plane at -0.864 m; the walkout walls span to -2.596 m
    with the court floor at -2.780. Splitting them at the global plane buries **1.73 m of
    open-air wall in soil ΔT** — a 3.7× understatement on the walls the scope fix just
    added.

    And it has to be a directional STRIP, not a radius. ``W-B-S1`` is collinear with the
    walkout and clips the court's corner, so the radial distances are 0.148 m against
    0.100 m — no separation at all. The strip separates them by about 25×.
    """
    from typehaus.resolve.site_earth import (
        open_excavation_floors,
        site_grade_elevation_m,
        strip_grade_elevation_m,
    )

    geometry = envelope_geometry(catlin_model_ro)
    floors = open_excavation_floors(catlin_model_ro)
    # SL-DW-DRIVE is 1" under the site plane at the garage door: real ground, 31' north of
    # the house, so no strip here reaches it.
    assert [tag for tag, _, _ in floors] == ["SL-DW-DRIVE", "SL-SG-FLOOR"]
    site_grade = site_grade_elevation_m(catlin_model_ro)
    assert site_grade == pytest.approx(-0.8636, abs=0.001)

    def graded_at(tag: str) -> tuple[float, str | None]:
        wall = catlin_model_ro.wall(tag)
        strip = geometry.exterior_grade_strip(wall)
        assert strip is not None, tag
        return strip_grade_elevation_m(catlin_model_ro, strip, floors)

    for tag in ("W-B-S2", "W-B-S2-FR", "W-B-S3", "W-B-S3-FR"):
        elevation, governing = graded_at(tag)
        assert governing == "SL-SG-FLOOR", tag
        assert elevation == pytest.approx(-2.780, abs=0.001), tag
    # The collinear neighbour is NOT graded at the court floor, which is the whole point.
    elevation, governing = graded_at("W-B-S1")
    assert governing != "SL-SG-FLOOR"
    assert elevation > -1.1


def test_the_above_grade_band_sees_air(catlin_model_ro) -> None:
    """The split emits THREE wall components, not two, and the third is 256 sf of catlin's
    walkout: cast concrete standing proud of its own local grade, at the 85 °F air ΔT.

    Folded into ``foundation_walls`` it is charged a soil ΔT. Folded into ``walls`` it claims
    to carry cladding, which breaks the ``walls.area_ft2 <= clad_wall_area_ft2`` bound
    ``test_energy_sheet`` asserts. It is a component.
    """
    report = _report(catlin_model_ro)
    by_kind = {c.kind: c for c in report.components}
    proud = by_kind["foundation_walls_above_grade"]
    buried = by_kind["foundation_walls"]
    assert proud.area_ft2 == pytest.approx(255.7, rel=0.005)
    assert proud.ua_btu_per_hour_f == pytest.approx(11.766, rel=0.005)
    assert proud.heating_delta_f == pytest.approx(85.0)
    assert buried.area_ft2 == pytest.approx(775.5, rel=0.005)
    assert buried.ua_btu_per_hour_f == pytest.approx(28.604, rel=0.005)
    # The buried band's U is the soil-path average, so it is BELOW the bare assembly's even
    # though both bands are the same walls at the same R.
    assert (buried.ua_btu_per_hour_f / buried.area_ft2) < (
        0.85 * proud.ua_btu_per_hour_f / proud.area_ft2)


def test_a_raked_gable_wall_is_billed_as_a_trapezoid(catlin_model_ro) -> None:
    """Note §5. ``z1_m`` on a ``ToRoof`` wall is the RIDGE, so ``length × (z1 - z0)`` makes
    every gable a rectangle: 657.6 ft² billed against 414.0 ft² real over catlin's attic
    gables, about 470 Btu/h of invented heating."""
    from typehaus.checks.building_science.energy_load import _wall_top_z_m
    from typehaus.checks.building_science.wwr import _wall_length

    geometry = envelope_geometry(catlin_model_ro)
    gables = [wall for wall in catlin_model_ro.walls
              if geometry.is_envelope_wall(wall)
              and wall.top_z0_m is not None and wall.top_z1_m is not None
              and abs(wall.top_z0_m - wall.top_z1_m) > 0.01]
    assert gables, "catlin has raked gable walls, so this is a real correction"
    prism = sum(_wall_length(w) * (w.z1_m - w.z0_m) for w in gables) * 10.7639104167
    trapezoid = sum(_wall_length(w) * (_wall_top_z_m(w) - w.z0_m)
                    for w in gables) * 10.7639104167
    assert trapezoid < prism
    assert prism - trapezoid == pytest.approx(243.6, rel=0.02)


# --- 4. the other two houses ----------------------------------------------------------------

def test_starter_scopes_its_exterior_and_foundation_walls(starter_dir) -> None:
    """The derivation holds on ``houses/starter`` too: every exterior and basement wall in,
    every partition out, and the cold overframed dormer (W-DM-*, over a vented attic) out.
    A scope rule that only works on the house it was written against is the tag-prefix list
    again in a different shape."""
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    result = load_plan(starter_dir)
    assert result.plan is not None
    model, _ = resolve(result.plan)
    geometry = envelope_geometry(model)
    assert sorted(w.tag for w in model.walls if geometry.is_envelope_wall(w)) == [
        "W-101", "W-101E", "W-101W", "W-102", "W-103", "W-103E", "W-103K", "W-103M", "W-103W",
        "W-104", "W-104S", "W-201", "W-201E", "W-201W", "W-202", "W-202N", "W-203",
        "W-203E", "W-203K", "W-203M", "W-203W", "W-204", "W-204C", "W-204D", "W-204S",
        "W-B-E", "W-B-N", "W-B-S", "W-B-W",
    ]


def test_a_house_with_no_conditioned_room_says_so() -> None:
    """``houses/empty`` resolves no rooms and no walls. Every component is zero, the load is
    zero, and the gaps are NAMED — an empty envelope must not read as a tight one."""
    from _helpers import HOUSES

    from typehaus.quantities import degF
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    result = load_plan(HOUSES / "empty")
    assert result.plan is not None
    # The template leaves the design temperatures to the lot, and that is the one gap named.
    model, _ = resolve(result.plan)
    prefs = Preferences(ach50=1.0, window_u=0.25)
    assert estimate_block_load(model, prefs).unknown_inputs == ("Site design temperatures",)
    project = result.plan.project
    site = project.site.model_copy(update={"design_temp_heating": degF(-15),
                                           "design_temp_cooling": degF(90)})
    model, _ = resolve(result.plan.model_copy(
        update={"project": project.model_copy(update={"site": site})}))
    report = estimate_block_load(model, prefs)
    assert report.heating_load_btu_per_hour == 0.0
    assert report.cooling_load_btu_per_hour == 0.0
    assert all(c.ua_btu_per_hour_f == 0.0 for c in report.components)
    assert any("conditioned volume" in item for item in report.unknown_inputs)


# --- 5. the cache ---------------------------------------------------------------------------

def test_the_derivation_is_cached_on_the_ir(catlin_model_ro) -> None:
    """``EnvelopeGeometry`` costs ~30 ms and ``estimate_block_load`` runs eleven times in one
    check pass. Cached on the IR the way ``_tag_index`` is — ``ResolvedModel`` is a mutable
    dataclass with ``__hash__ = None``, so an ``id()``-keyed module map would be unsafe."""
    first = envelope_geometry(catlin_model_ro)
    assert envelope_geometry(catlin_model_ro) is first
    assert catlin_model_ro._envelope_geometry is first
