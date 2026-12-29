"""R311.7.5.1 at a flight's two ends: the first and last risers against the real floors.

Split out of ``stairs.py`` unchanged but for a spiral's own 9 1/2" cap (R311.7.10.1).
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import MAX_STAIR_RISER, _fail, _pass, _unknown
from typehaus.checks.code.residential.stairless import no_stairs
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, not_applicable
from typehaus.quantities import inch
from typehaus.resolve.stairs.foot import foot_point
from typehaus.resolve.stairs.walkline import (
    WALKING_CATEGORIES,
    ascent_probes,
    finished_step_elevation,
)

_MAX_SPIRAL_RISER = inch(9.5)  # R311.7.10.1
# R311.7.5.1: the greatest riser in a flight may exceed the smallest by 3/8", and no riser
# may exceed 7 3/4". Both limits are measured between WALKING SURFACES, which is the whole
# difficulty — see ``stair_end_risers``.
_MAX_RISER_VARIATION = inch(0.375)
#: How far a candidate surface may sit from where a riser off the end tread would put it
#: before it is judged to be a different surface entirely rather than a mis-met one. Two
#: risers: generous enough that a flight landing a whole riser out is still MEASURED (and
#: fails), tight enough that the slab 2'-10" under a garage flight is not mistaken for the
#: bridge deck it actually arrives on.
_END_SURFACE_BAND_RISERS = 2.0


@check(Tier.CODE, "code.R311_7_5_1_stair_end_risers")
def stair_end_risers(ctx: CheckContext) -> list[Finding]:
    """Measure the first and last risers against the floors they actually meet.

    Everything between two treads is uniform by construction, so a flight's real risk is at
    its two ends — and nothing here measured them. ``code.R311_7_stair_geometry`` grades the
    flight's arrival against the *storey elevation*, and ``structural.stair_riser_uniformity``
    derives its arrival as ``springing + riser_count * rise``; both close the loop on the
    flight's own design riser, so a flight that lands somewhere other than the floor is
    uniform and compliant in both. A storey elevation is the TOP OF JOISTS: on catlin the
    floor underfoot is 15/16" higher, and the basement flight climbed to the joists and left
    an 8 1/4" step onto the living room at 0 FAIL (plans/TODO.md).

    So both end risers are measured. At a head that owns a floor opening the arrival deck is
    the one the well is cut in — authoritative, and the only answer available inside a well,
    since every point of the well is in the hole. Everywhere else the flight is stepped off
    at several fractions of a going and every surface standing there is collected; at
    either end decking hides the joists it lies on (``underfoot``). Which one the flight
    means is then an ELEVATION question, answered by taking the candidate nearest where a
    riser off the end tread would put it: a stair filed on one storey may well arrive on a
    deck filed on another, and picking by storey reported a 27" riser on the garage service
    flight for exactly that reason.

    **Never PASS by absence.** A covering whose installed depth the catalog does not state
    reports UNKNOWN naming the finish, not the deck under it — reporting structure as the
    surface would under-measure by precisely the thing that is missing. So does a flight
    whose end sits more than two risers from every modelled surface: that is not a flight
    meeting its floor badly, it is a floor nobody drew. The one earned NOT_APPLICABLE is a
    flight with fewer than two walking surfaces, which has no riser to measure.
    """
    from typehaus.checks.code.residential.court_notch_step import MIN_TREAD_M, notch_step
    from typehaus.checks.code.residential.stair_arrival import head_threshold
    from typehaus.resolve.stairs.spiral_landing import spiral_landing
    from typehaus.resolve.walking_surface import (
        FloorSurface,
        deck_owning_opening,
        finish_depth_in,
        laid_on,
        own_finish,
        room_finish_at,
        underfoot,
    )
    from typehaus.resolve.walking_surface import surfaces_at as _surfaces_at

    cid, code = "code.R311_7_5_1_stair_end_risers", "R311.7.5.1"
    if not ctx.model.stairs:
        return [no_stairs(ctx, cid, code)]
    out: list[Finding] = []
    for stair in ctx.model.stairs:
        walking = sorted(finished_step_elevation(stair, member) for member in stair.members
                         if member.category in WALKING_CATEGORIES)
        if len(walking) < 2:
            out.append(not_applicable(cid, f"{stair.tag} resolves fewer than two walking "
                                       "surfaces, so it has no riser to measure",
                                       (stair.tag,), code))
            continue
        # ``ResolvedStair`` carries no opening reference — the authored element does, and
        # ``resolve/stairs/dispatch.py`` has already refused any stair whose opening no deck
        # on the destination storey owns, so a tag here is a tag that resolves.
        opening_tag = getattr(ctx.plan.by_tag(stair.tag), "floor_opening", None)
        band = _END_SURFACE_BAND_RISERS * stair.riser_height_m
        met: dict[str, tuple[float, str]] = {}
        gap: str | None = None
        step = notch_step(ctx.model, stair)
        for at_top in (False, True):
            label = "head" if at_top else "foot"
            storey = stair.to_storey if at_top else stair.storey
            end_tread = walking[-1] if at_top else walking[0]
            wanted = end_tread + (stair.riser_height_m if at_top else -stair.riser_height_m)
            probes = ascent_probes(stair.members, stair.going_depth_m, at_top)
            if not probes:
                gap = f"{stair.tag} has no run direction to step off at the {label}"
                break
            threshold = head_threshold(ctx.model, stair) if at_top and not opening_tag else None
            if threshold is not None:
                # A landing-less head steps onto the door's threshold, not the deck past it.
                crest, door_tag, basis = threshold
                if crest is None:
                    gap = f"{stair.tag} rises to {door_tag}, whose {basis}"
                    break
                met[label] = (crest, f"{door_tag}'s threshold ({basis})")
                continue
            candidates = []
            deck = (deck_owning_opening(ctx.model, storey, opening_tag)
                    if at_top and opening_tag else None)
            landing = (spiral_landing(ctx.model, stair)
                       if at_top and stair.spiral is not None else None)
            if landing is not None:  # it arrives short of the well's deck, on a landing
                candidates = [(s.deck_tag, s.deck_top_m, s.room_tag, s.finish_ref, s.finish_in)
                              for s in landing.decks]
            elif deck is not None:
                deck_tag, deck_top = deck
                own = own_finish(ctx.model, deck_tag)  # outranks the room's, as in surfaces_at
                # The well's own deck is the arrival, but its FINISH belongs to the room the
                # flight steps out into — read at the probes, since a Room's axis cell is
                # not cut by a floor opening.
                for probe in probes:
                    room_tag, finish_ref, finish_in = room_finish_at(
                        ctx.model, storey, probe)
                    if own is not None:
                        finish_ref, finish_in = own, finish_depth_in(ctx.model, own)
                    arrival = FloorSurface(deck_tag, deck_top, room_tag, finish_ref, finish_in)
                    candidates += [
                        (s.deck_tag, s.deck_top_m, s.room_tag, s.finish_ref, s.finish_in)
                        for s in underfoot([arrival, *laid_on(
                            ctx.model, storey, deck_tag, deck_top, probe)])]
                    if room_tag is not None:
                        break
            else:
                seen = set()
                for probe in probes:
                    for surface in underfoot(_surfaces_at(ctx.model, probe)):
                        key = (surface.deck_tag, round(surface.deck_top_m, 6))
                        if key in seen:
                            continue
                        seen.add(key)
                        candidates.append((surface.deck_tag, surface.deck_top_m,
                                           surface.room_tag, surface.finish_ref,
                                           surface.finish_in))
            near = [row for row in candidates
                    if abs(row[1] + (row[4] or 0.0) * 0.0254 - wanted) <= band]
            if not near:
                gap = (f"{stair.tag} resolves no deck, slab or hardscape within two risers "
                       f"of where its {label} riser lands "
                       f"({wanted / .0254:+.1f}\" in the project frame), so the surface it "
                       "meets there is unmeasured")
                break
            if at_top and step is not None and max(
                    row[1] for row in near) - step.top_m > stair.riser_height_m / 2:
                wanted = step.top_m + stair.riser_height_m  # one more riser, off the notch
            elif at_top:
                step = None  # the ground outside is level with the notch: no step of its own
            deck_tag, deck_top, room_tag, finish_ref, finish_in = min(
                near, key=lambda row: abs(row[1] + (row[4] or 0.0) * 0.0254 - wanted))
            falling = next((s for s in ctx.model.solids
                            if s.tag == deck_tag and s.lifts), None)
            authored = ctx.model.plan.by_tag(stair.tag)
            if falling is not None and not at_top and authored.start is not None:
                deck_top = falling.top_at(*foot_point(authored))  # read under the riser
            if finish_in is None:
                gap = (f"{stair.tag}'s {label} meets {deck_tag} under {room_tag}'s "
                       f"{finish_ref!r} finish, whose installed thickness the material "
                       "catalog does not state, so the surface underfoot is unknown")
                break
            met[label] = (deck_top + finish_in * 0.0254, deck_tag)
        if gap is not None:
            out.append(_unknown(cid, gap, (stair.tag,), code))
            continue
        first = walking[0] - met["foot"][0]
        last = met["head"][0] - walking[-1]
        onto = met["head"][1]
        risers = [first, stair.riser_height_m, last]
        if step is not None:
            last, beyond = step.top_m - walking[-1], met["head"][0] - step.top_m
            risers = [first, stair.riser_height_m, last, beyond]
            onto = f"{step.tag}'s notch, {beyond / .0254:.2f}\" onto {onto}"
        spread = max(risers) - min(risers)
        tallest = max(risers)
        detail = (f"{first / .0254:.2f}\" off {met['foot'][1]}, "
                  f"{stair.riser_height_m / .0254:.2f}\" typical, "
                  f"{last / .0254:.2f}\" onto {onto}")
        limit, rule = ((MAX_STAIR_RISER, "R311.7.5.1") if stair.spiral is None
                       else (_MAX_SPIRAL_RISER, "R311.7.10.1"))
        if step is not None and step.depth_m < MIN_TREAD_M:
            out.append(_fail(cid, f"{stair.tag}'s top step is {step.tag}'s notched wall, "
                             f"{step.depth_m / .0254:.2f}\" deep; R311.7.5.2 asks 10\"",
                             (stair.tag, step.tag), "R311.7.5.2"))
        elif tallest > limit.meters + 1e-6:
            out.append(_fail(cid, f"{stair.tag} has a {tallest / .0254:.2f}\" riser "
                             f"({detail}); {rule} caps a riser at {limit.inches:g}\"",
                             (stair.tag,), code))
        elif spread > _MAX_RISER_VARIATION.meters + 1e-6:
            out.append(_fail(cid, f"{stair.tag} risers vary by {spread / .0254:.2f}\" "
                             f"({detail}); R311.7.5.1 allows 3/8\" between the largest and "
                             "the smallest", (stair.tag,), code))
        else:
            out.append(_pass(cid, f"{stair.tag} meets its floors within "
                             f"{spread / .0254:.2f}\" ({detail})", code))
    return out
