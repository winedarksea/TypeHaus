"""R305 ceiling height and R401.3 lot drainage (→ 12).

Every rule is tri-state (#32): a rule that cannot evaluate reports UNKNOWN with the reason
and is counted separately, never as a pass.

The rest of the MN residential rules live in topic modules beside it (``egress``,
``stairs``, ``fall_protection``, ``alarms``, ``circulation``, ``fire_separation``,
``ventilation``, ``attic``), all sharing :mod:`._common`.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Polygon

from typehaus.checks.code.mn_residential import lot_drainage
from typehaus.checks.code.mn_residential._common import (
    HABITABLE_OCCUPANCIES,
    SF_PER_M2,
    _fail,
    _foundation_enclosures,
    _pass,
    _room_storey,
    _storey_is_below_grade,
    _unknown,
)
from typehaus.checks.code.mn_residential.room_area import bath_exception_2, walkable_face
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.model.enums import Occupancy
from typehaus.model.refs import FollowRoof
from typehaus.quantities import Length, ft, inch, m
from typehaus.resolve.roof_geometry import roof_underside_depth_m
from typehaus.resolve.roof_headroom import headroom_region

#: Who R305.1 is *about*, as Minn. R. 1309.0305 names them: "habitable space, hallways,
#: bathrooms, toilet rooms, and laundry rooms". This is an ALLOWLIST on purpose. It used to
#: be a denylist of {UNCONDITIONED, GARAGE}, which meant every occupancy anyone added later
#: was silently graded against a habitable-space minimum without a decision being taken —
#: and it is how a storage pocket under an eave came to be judged by a rule that does not
#: reach it. A closet, a workshop, a pantry and a mechanical room are none of the five
#: things the sentence names, and grading one here is a category error, not strict reading.
_R305_SUBJECT = HABITABLE_OCCUPANCIES | frozenset({
    Occupancy.HALLWAY, Occupancy.FOYER, Occupancy.BATHROOM, Occupancy.LAUNDRY,
})

#: The rooms outside that subject are not simply ungraded: Minn. R. 1309.0305 R305.1.1 gives
#: them their own, lower floor — "portions of basements that do not contain habitable space,
#: hallways, bathrooms, toilet rooms, and laundry rooms shall have a ceiling height of not
#: less than 6 feet 8 inches". So a basement utility space is still graded, at 6'-8". Above
#: grade the code says nothing about a closet's head height and neither does this check;
#: stairs have their own rule and their own finding (code.R311_7_2_stair_headroom).
_MIN_BASEMENT_CEILING = inch(80)

_MIN_CEILING = ft(7)
_MIN_SLOPED_CEILING = ft(5)
_MIN_SLOPED_CEILING_FRACTION = 0.5

#: R304.1 — the minimum floor area of a habitable room, and the base R305.1's sloped-ceiling
#: exception measures against. THIS IS THE WHOLE POINT OF THE EXCEPTION: both of its clauses
#: read "the *required* floor area", not "the room", and R304.3 says outright that floor
#: under 5'-0" "shall not be considered as contributing to the minimum required habitable
#: area". A 356 sf attic room has to find 70 good square feet inside itself; the other 286
#: may be any height at all, including none. Grading both clauses against the whole room
#: would make a story-and-a-half impossible to draw, which is a check bug, not a design
#: constraint. It is the reason catlin carried 5'-0" knee walls.
_MIN_HABITABLE_AREA_M2 = 70.0 / SF_PER_M2

# R401.3 lot drainage: pervious ground falls 6" within the first 10', measured from spot
# elevations (code.R401_3_grading, checks/code/mn_residential/lot_drainage.py). Impervious
# surfaces (walks, patios, driveways, slabs abutting the house) need only 2%, evaluated from the
# authored ImperviousSurface hardscapes (code.R401_3_impervious).
_GRADING_BAND = ft(10)
_MIN_IMPERVIOUS_SLOPE = 0.02  # 2% away from the foundation (walks/patios/slabs)
_SLOPE_EPS = 1e-3


@check(Tier.CODE, "code.R305_ceiling_height")
def ceiling_height(ctx: CheckContext) -> list[Finding]:
    """R305.1 clear height, measured to the structure that is actually overhead.

    ``Storey.default_ceiling_height`` is not a measurement — it
    is a convenience number the plan author types once per storey and nothing reconciles
    against the decks. Catlin's basement authors 9'-0" while the joisted halves and the EPS
    deck band over it leave 8'-3 1/2" and 8'-4 1/8" — the storey default runs eight inches
    generous. A room that authored 7'-6" over a deck that left 6'-9" would have PASSED.
    Grading a code minimum against a number the model never checks is grading nothing.

    So the underside is derived (``resolve/ceiling_over.py``, shared with the resilient-
    channel return so the drawing and the check cannot disagree), and the MINIMUM underside
    over the room's clear face governs — a room under two structures gets the lower of them,
    because that is the head somebody walks into. An explicit ``Room.ceiling`` still wins:
    a dropped or vaulted ceiling authored on the room is a statement about the room, not a
    guess about the deck.

    Where nothing covers the room the finding is UNKNOWN, not a pass on the storey default.
    A room with no ceiling element over it is a modelling gap, and saying so is the whole
    point of the tri-state.
    """
    out: list[Finding] = []
    for room in ctx.plan.all_elements():
        if room.element_kind != "Room":
            continue
        minimum, unknown_reason = _applicable_minimum(ctx, room)
        if unknown_reason is not None:
            out.append(_unknown("code.R305_ceiling_height", unknown_reason,
                                (room.tag,), "R305.1"))
            continue
        if minimum is None:
            continue
        if isinstance(room.ceiling, FollowRoof):
            out.append(_follow_roof_ceiling_finding(ctx, room, minimum))
            continue
        if room.ceiling is not None and hasattr(room.ceiling, "meters"):
            out.append(_graded_ceiling(room.tag, room.ceiling, "authored", minimum))
            continue
        derived, source = _derived_clear_height(ctx, room)
        if derived is None:
            out.append(_unknown("code.R305_ceiling_height", source, (room.tag,), "R305.1"))
        else:
            out.append(_graded_ceiling(room.tag, derived, source, minimum))
    return out


def _applicable_minimum(ctx: CheckContext,
                       room: Any) -> tuple[Length | None, str | None]:
    """``(clear height this room owes, UNKNOWN reason)``; both ``None`` where R305 is silent.

    Two tiers and a gap, which is exactly what the amended section says: R305.1's 7'-0" for
    its five named subjects, R305.1.1's 6'-8" for everything else *in a basement*, and
    nothing at all for a closet or a pantry above grade. The gap is deliberate and is not a
    coverage hole to be filled by grading those rooms anyway — a rule invented to keep a
    finding count up is worse than no finding.

    The one genuine unknown is the basement test. ``_storey_is_below_grade`` answers ``None``
    — not ``False`` — where the site states no grade datum, and "we do not know where grade
    is" is not "this storey is above it". A non-subject room on a storey we cannot place is
    a room whose applicable minimum we cannot name, so it reports UNKNOWN rather than
    silently passing out of scope.
    """
    if room.occupancy in _R305_SUBJECT:
        return _MIN_CEILING, None
    storey = _room_storey(ctx, room.tag)
    if storey is None:
        return None, None
    below = _storey_is_below_grade(ctx, storey)
    if below is None:
        return None, ("the site states no grade datum, so whether R305.1.1's 6'-8\" basement "
                      "minimum reaches this room cannot be decided")
    return (_MIN_BASEMENT_CEILING, None) if below else (None, None)


def _graded_ceiling(room_tag: str, height: Length, source: str,
                    minimum: Length) -> Finding:
    if height < minimum:
        return _fail("code.R305_ceiling_height",
                     f"{room_tag} ceiling {height.fmt()} < {minimum.fmt()} minimum ({source})",
                     (room_tag,), "R305.1")
    return _pass("code.R305_ceiling_height",
                 f"{room_tag} ceiling {height.fmt()} >= {minimum.fmt()} ({source})", "R305.1")


def _derived_clear_height(ctx: CheckContext,
                          room: Any) -> tuple[Length | None, str]:
    """``(clear height, source phrase)`` for a room with no authored ceiling.

    ``resolve.rooms`` derives the height once, over decks AND soffits — a walk that stopped
    at ``ceiling_over._is_ceiling_deck``, which admits a ``FloorSystem`` and a non-walking
    ``Slab`` only, would leave a ``Soffit`` invisible to it — and every consumer reads the
    same number: see ``ResolvedRoom.clear_height_m``.

    The height is measured from the room's FINISHED floor — the plane a foot lands on, via
    ``resolve.room_floor.room_finished_floor_elevation``. Measuring from the storey datum
    (the top of joists) read the subfloor sheet and the covering as head room, up to 1 1/2"
    generous over a wood floor and 0" on a bare slab. Nothing is fixable here: this function
    reads ``ResolvedRoom.clear_height_m``, which ``resolve.rooms._clear_head`` computes, and
    that is the only place the datum can be chosen.

    ** THE SOFFITED AREA IS DELIBERATELY NOT A SEPARATE MINIMUM, AND THIS IS THE DECISION. **
    A flat "lowest point in the room must clear 7'-0"" would be wrong, not merely strict:
    SF-S-HP1 covers 47 sf of RM-S-STUDY2's 159 sf, and R305.1 has never asked that every
    square foot of a room be full height — R305.1's own sloped-ceiling exception and R304.3
    both say the opposite, that floor under a low head simply does not count toward the
    required area. The honest reading of a duct box is the same one
    ``_follow_roof_ceiling_finding`` applies to a rake: grade the required floor area, and
    let the room spend its surplus on the low bit. So a room whose UN-SOFFITED area still
    makes R304.1's 70 sf is graded on the deck height, and only a room that cannot is
    graded on the soffit. ``ResolvedRoom.soffit_area_m2`` is what makes that decidable, and
    catlin's two subjects (RM-S-HALL under SF-S-DUCT, RM-S-STUDY2 under SF-S-HP1) both keep
    well over 70 sf clear of their boxes.
    """
    storey = _room_storey(ctx, room.tag)
    resolved = next((item for item in ctx.model.rooms if item.tag == room.tag), None)
    if storey is None or resolved is None or len(resolved.clear_face) < 3:
        return None, "room does not resolve a clear face"
    if resolved.clear_height_m is None:
        return None, "no ceiling element over the room"
    unsoffited = resolved.area_m2 - resolved.soffit_area_m2
    if resolved.soffit_area_m2 > 1e-9 and unsoffited + 1e-9 >= _MIN_HABITABLE_AREA_M2:
        deck = _deck_only_clear_height(ctx, storey, resolved)
        if deck is not None:
            return m(deck), (
                f"clear under the deck; {unsoffited * SF_PER_M2:.0f} sf clear of "
                f"{resolved.soffit_area_m2 * SF_PER_M2:.0f} sf of soffit, which leaves more "
                f"than R304.1's required floor area at full height")
    return m(resolved.clear_height_m), "clear under the lowest ceiling element, soffits included"


def _deck_only_clear_height(ctx: CheckContext, storey: Any, resolved: Any) -> float | None:
    """Height to the deck alone, ignoring soffits — the surplus-area case above.

    Measured off the same FINISHED floor datum ``_clear_head`` uses, or the two branches of
    ``_derived_clear_height`` would report the same room against two different floors.
    """
    from shapely.geometry import Polygon

    from typehaus.resolve.ceiling_over import ceiling_decks_over, ceiling_underside_m
    from typehaus.resolve.room_floor import room_finished_floor_elevation

    face = Polygon([tuple(point) for point in resolved.clear_face])
    undersides = [value for value in
                  (ceiling_underside_m(deck_storey, deck, ctx.plan.library, resolved.tag)
                   for deck_storey, deck in ceiling_decks_over(ctx.plan, storey.tag, face))
                  if value is not None]
    if not undersides:
        return None
    return min(undersides) - room_finished_floor_elevation(ctx.model, resolved)


def _follow_roof_ceiling_finding(ctx: CheckContext, room, minimum: Length) -> Finding:
    """R305.1's sloped-ceiling exception, graded against the REQUIRED floor area.

    Minn. R. 1309.0305, Exception 1: "at least 50 percent of the required floor area of the
    room shall have a ceiling height of at least 7 feet and no portion of the required floor
    area may have a ceiling height of less than 5 feet." Both clauses take *the required
    floor area* as their subject — R304.1's 70 sf — not the room. R304.3 completes the
    thought from the other side: floor under 5'-0" "shall not be considered as contributing
    to the minimum required habitable area for that room". So the sub-5' strip under a rake
    does not disqualify the room; it simply does not count, and a room only has to assemble
    70 good square feet somewhere inside itself.

    That makes the test decidable in closed form. ``roof_headroom_region`` gives NESTED
    regions — the ≥7' area is inside the ≥5' area is inside the room — so the required floor
    area may always be taken from the tallest part of the room downward, and the best
    achievable fraction is ``min(at_seven, required) / required``. There is no packing
    problem to solve.

    A bathroom passes on Exception 1 OR Exception 2 (6'-8" at each fixture's front-clearance
    centre and over 30"x30" of a shower, ``room_area.bath_exception_2``). R304.1's 70 sf is a
    habitable-room figure, so Exception 1 alone asked a 36 sf bath to be a habitable room.

    Head is from the FINISHED floor, as ``_deck_only_clear_height`` measures it, and the
    floor is ``room_area.walkable_face``: a stair well or its pocket is not floor area.

    NOT tested here, and the docstring is the only place that says so:

    * **Exception 2's usability clause** over each fixture ("capable of being used for its
      intended purpose") — a judgement, not a number.
    * **R304.2's 7'-0" minimum horizontal dimension** over that required area: only areas
      are graded here. ``code.R304_2_min_dimension`` (``room_dimension``) grades it.

    Heights are to the finished ceiling: ``roof_underside_depth_m`` (structure plus this
    room's lining, plumbed) is added to each threshold, since ``roof_headroom_region``
    measures to the deck plane. A ``flat_at`` cap below a threshold empties its region.
    """
    roof = next((item for item in ctx.model.roofs if item.tag == room.ceiling.roof_ref), None)
    resolved_room = next((item for item in ctx.model.rooms if item.tag == room.tag), None)
    storey = _room_storey(ctx, room.tag)
    if roof is None or resolved_room is None or storey is None:
        return _unknown("code.R305_ceiling_height", "unresolved roof-following ceiling",
                        (room.tag,), "R305.1")
    depth = roof_underside_depth_m(ctx.model, roof, room.tag)
    if depth is None:
        return _unknown("code.R305_ceiling_height", f"{roof.tag} has no framed structure "
                        "to take a ceiling depth from", (room.tag,), "R305.1")
    elevation = _finished_floor(ctx, resolved_room)
    floor = walkable_face(ctx, resolved_room, storey.tag).intersection(Polygon(roof.footprint))
    area = floor.area

    flat = room.ceiling.flat_at
    flat_head = None if flat is None else storey.elevation.meters + flat.meters - elevation

    def at_or_above(threshold_m: float) -> float:
        if flat_head is not None and flat_head + 1e-9 < threshold_m:
            return 0.0  # the flat part caps the room below this threshold
        region = headroom_region(ctx.model, roof, elevation, threshold_m, depth)
        return 0.0 if region.is_empty or floor.is_empty else floor.intersection(region).area

    at_min, at_five = at_or_above(minimum.meters), at_or_above(_MIN_SLOPED_CEILING.meters)
    if area <= 1e-9:
        return _unknown("code.R305_ceiling_height", "room has no area beneath referenced roof",
                        (room.tag,), "R305.1")
    # A room smaller than R304.1's 70 sf has to make the whole of itself work; a larger one
    # only has to find 70 sf, and may spend the remainder on rake.
    required = min(area, _MIN_HABITABLE_AREA_M2)
    achieved = min(at_min, required) / required
    detail = (f"{required * SF_PER_M2:.0f} sf required floor area, "
              f"{at_five * SF_PER_M2:.0f} sf at or above 5'-0\", "
              f"{at_min * SF_PER_M2:.0f} sf at or above {minimum.fmt()} "
              f"(room is {area * SF_PER_M2:.0f} sf)")
    if at_five + 1e-9 < required:
        miss = f"{room.tag} cannot assemble a required floor area above 5'-0\" — {detail}"
    elif achieved + 1e-9 < _MIN_SLOPED_CEILING_FRACTION:
        miss = (f"{room.tag} has {achieved:.0%} of its required floor area at or above "
                f"{minimum.fmt()}; R305.1's sloped-ceiling exception needs 50% — {detail}")
    else:
        miss = None
    if miss is not None and room.occupancy is Occupancy.BATHROOM:
        verdict, bath = bath_exception_2(ctx, room.tag, roof, depth, elevation)
        if verdict is Result.PASS:
            return _pass("code.R305_ceiling_height",
                         f"{room.tag} follows {roof.tag}: Exception 2 — {bath}",
                         "R305.1 Exception 2")
        if verdict is Result.UNKNOWN:
            return _unknown("code.R305_ceiling_height", f"Exception 1 fails ({miss}) and "
                            f"Exception 2 cannot be graded: {bath}", (room.tag,), "R305.1")
        miss = f"{miss}; Exception 2 also fails: {bath}"
    if miss is not None:
        return _fail("code.R305_ceiling_height", miss, (room.tag,), "R305.1")
    return _pass("code.R305_ceiling_height",
                 f"{room.tag} follows {roof.tag}: {achieved:.0%} of its required floor area "
                 f"at or above {minimum.fmt()} — {detail}", "R305.1")


def _finished_floor(ctx: CheckContext, resolved_room: Any) -> float:
    from typehaus.resolve.room_floor import room_finished_floor_elevation

    return room_finished_floor_elevation(ctx.model, resolved_room)


@check(Tier.CODE, "code.R401_3_grading")
def foundation_grading(ctx: CheckContext) -> list[Finding]:
    """R401.3 lot drainage — grade must fall away from the foundation within 10 feet.

    **Every** foundation enclosure a building stands in is reconstructed from the
    foundation walls (``_foundation_enclosures`` — the house AND the detached garage, but
    not the sunken court, which is an open excavation the site drains into by design). A
    spot elevation outside all of them and within 10' of one is a drainage station, graded
    against the nearest: its stretch of wall must show 6" of fall within 10'
    (``lot_drainage``).
    Impervious-surface grading (2%) is the sibling requirement asserted separately by
    ``code.R401_3_impervious``.

    Until 2026-09-10 this kept only the LARGEST enclosure, so on a site with a detached
    garage the garage was discarded and graded by nothing at all — silently, since the
    house's own stations still answered the rule.
    """
    site = ctx.plan.project.site
    if site.grade is None:
        return [_unknown("code.R401_3_grading", "no average-grade datum on the site",
                         (), "R401.3")]
    if not site.spot_elevations:
        return [_unknown("code.R401_3_grading",
                         "no spot elevations to measure grade slope", (), "R401.3")]
    if not any(wall.is_foundation for wall in ctx.model.walls):
        return [_unknown("code.R401_3_grading", "no foundation walls to grade around",
                         (), "R401.3")]
    enclosures = _foundation_enclosures(ctx)
    if not enclosures:
        return [_unknown("code.R401_3_grading",
                         "could not reconstruct a foundation footprint", (), "R401.3")]

    spots = lot_drainage.stations(site, enclosures)
    if not spots:
        return [_unknown("code.R401_3_grading",
                         "no spot elevations within 10' of the building foundation",
                         (), "R401.3")]
    # A rain-garden floor within 10' is grade too: evidence for its stretch, never graded.
    basins = lot_drainage.basin_stations(ctx.plan, enclosures)
    graded = [(spot, lot_drainage.verdict(spot, spots + basins)) for spot in spots]

    def where(spot) -> str:
        x, y = (c / 0.3048 for c in spot.xy)
        return (f"({x:.1f}', {y:.1f}'): {spot.fall_m / 0.0254:.1f}\" over "
                f"{spot.distance_m / 0.3048:.1f}'")

    short = [where(s) for s, v in graded if v == "short"]
    if short:
        return [_fail("code.R401_3_grading",
                      f"grade does not fall 6\" within the first 10' of the foundation at "
                      f"{'; '.join(short)}, nor at 5% toward a lot line", (), "R401.3")]
    unspotted = [where(s) for s, v in graded if v == "unspotted"]
    if unspotted:
        return [_unknown("code.R401_3_grading",
                         f"no spot within 10' shows the 6\" of fall R401.3 asks for beside "
                         f"{'; '.join(unspotted)} (on pace, but the 6\" point is not "
                         "spotted)", (), "R401.3")]
    excepted = sum(1 for _, v in graded if v == "exception")
    tail = (f"; {excepted} by the exception's 5% to a lot line within 10'" if excepted
            else "")
    cited = lot_drainage.cited_basins(graded, spots, basins)
    if cited:
        tail += f"; the floor of {' and '.join(cited)} read as grade"
    return [_pass("code.R401_3_grading",
                  f"grade falls 6\" within the first 10' of the foundation at all "
                  f"{len(spots)} station(s) or the stretch they lie on{tail}", "R401.3")]


@check(Tier.CODE, "code.R401_3_impervious")
def impervious_surface_grading(ctx: CheckContext) -> list[Finding]:
    """R401.3 — impervious surfaces abutting the house must slope >= 2% away from the foundation.

    Each authored ``ImperviousSurface`` (walk/patio/driveway/slab) whose nearest edge lies
    within 10' of a foundation enclosure is a station, graded against the enclosure it
    abuts — the nearest one. The run away from that foundation comes from the outline
    (far-edge reach minus near-edge reach), the fall from the authored near/far grade
    elevations, and the shallowest surface slope must reach 2%. Mirrors
    ``code.R401_3_grading`` and emits one finding for the worst surface.

    The garage is the reason "every enclosure" matters here too: its driveway starts ON its
    north foundation line and 28'-9" from the house's, so under the old largest-enclosure
    reading it was 10' out of reach and never graded.
    """
    from shapely.geometry import Point

    site = ctx.plan.project.site
    surfaces = getattr(site, "impervious_surfaces", ())
    if not surfaces:
        return []  # no impervious surfaces modeled abutting the foundation; rule does not apply
    enclosures = _foundation_enclosures(ctx)
    if not enclosures:
        return [_unknown("code.R401_3_impervious",
                         "no foundation footprint to grade impervious surfaces against",
                         (), "R401.3")]
    band_m = _GRADING_BAND.meters
    worst: tuple[float, str, float, float] | None = None  # (slope, label, run_m, drop_m)
    stations = 0
    for surface in surfaces:
        verts = [p.xy_m for p in surface.outline]
        if len(verts) < 2:
            continue
        # One enclosure per surface, chosen by the vertex that comes closest to any of
        # them: a surface is graded against the foundation it abuts, and measuring its run
        # off two different rings at once would compare reaches that share no origin.
        boundary = min((enclosure.exterior for enclosure in enclosures),
                       key=lambda ring: min(ring.distance(Point(v)) for v in verts))
        dists = [boundary.distance(Point(v)) for v in verts]
        near_i = min(range(len(verts)), key=dists.__getitem__)
        far_i = max(range(len(verts)), key=dists.__getitem__)
        if dists[near_i] > band_m + 1e-9:
            continue  # surface lies entirely beyond 10' of the foundation
        run_m = dists[far_i] - dists[near_i]
        if run_m <= _SLOPE_EPS:
            continue  # degenerate outline with no reach away from the foundation
        stations += 1
        drop_m = surface.near_elevation.meters - surface.far_elevation.meters
        slope = drop_m / run_m  # positive = falls away from the foundation
        if worst is None or slope < worst[0]:
            worst = (slope, surface.label, run_m, drop_m)
    if worst is None:
        return []  # no impervious surface within 10' of the foundation to grade
    slope, label, run_m, drop_m = worst
    if slope + _SLOPE_EPS < _MIN_IMPERVIOUS_SLOPE:
        fall_in = drop_m / 0.0254
        run_ft = run_m / 0.3048
        return [_fail("code.R401_3_impervious",
                      f"impervious surface '{label}' only falls {slope * 100:.1f}% away from the "
                      f"foundation ({fall_in:+.1f}\" over {run_ft:.1f}'); R401.3 requires "
                      f"{_MIN_IMPERVIOUS_SLOPE * 100:.0f}% for walks/patios/slabs", (), "R401.3")]
    return [_pass("code.R401_3_impervious",
                  f"impervious surfaces slope at least {_MIN_IMPERVIOUS_SLOPE * 100:.0f}% away "
                  f"from the foundation at all {stations} surface(s) within 10' "
                  f"(shallowest {slope * 100:.1f}% at '{label}')", "R401.3")]
