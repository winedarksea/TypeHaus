"""R312 guards and window fall protection.

Split out of ``rules.py``. The stair-well guard rule below was the only guard rule in the
CODE tier, and ``structural.deck_guard`` the only other one anywhere — between them they
covered stair wells and decks, leaving every interior raised edge (a loft rail, an open
stair landing, a floor edge over a stairwell-adjacent drop) unmeasured.
"""

from __future__ import annotations

from typehaus.checks._authoring import defect
from typehaus.checks.code.residential._common import (
    _fail,
    _na,
    _pass,
    _unknown,
    finished_floor_range_m,
)
from typehaus.checks.code.residential.edge_coverage import (
    _GUARD_MIN_HEIGHT,
    _GUARD_TRIGGER_DROP,
    _ROOF_CLOSES_EDGE_M,
    _closures_at,
    _outward_normals,
    _roof_closed_run,
    _stair_throat_quads,
    _uncovered_runs,
)
from typehaus.checks.code.residential.inner_decks import (
    carried_intervals,
    decks_inside,
    inner_edges,
    without_voids,
)
from typehaus.checks.code.residential.roof_closures import well_closures
from typehaus.checks.code.residential.stairless import no_stairs
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN, inch
from typehaus.resolve.guard_lines import guard_lines
from typehaus.resolve.ownership import children_of
from typehaus.resolve.slab_clip import floor_outline
from typehaus.resolve.solid_categories import in_slab_family

# --- R312.1 guards at stair-well openings ----------------------------------------------
# The heights and the coverage derivation live in ``edge_coverage``; these are this
# module's own tolerances for reading a *well* edge.
_GUARD_GAP_TOL_M = 0.05       # uncovered slivers under ~2" are corner laps, not open sides
# An inner deck's guards stand in from both its edges, so a run ends short of its corner. The
# slot left past the end is R312.1.3's: under a 4" sphere.
_INNER_GAP_TOL_M = inch(4).meters - 1e-6
_GUARD_PLANE_TOL_M = 0.15     # a railing path within 6" of the well edge guards that edge
_GUARD_WALL_FACE_TOL_M = 0.05  # the void is cut to the finished well, i.e. the wall face
_GUARD_BASE_TOL_M = 0.15      # railing base matched to the walking surface (deck_guard's tol)

# R312.2: an operable window whose sill sits under 24" above the finished floor, with more
# than 72" of fall to the grade outside, needs an opening control or a guard.
_WINDOW_FALL_SILL = inch(24)
_WINDOW_FALL_DROP = inch(72)


@check(Tier.CODE, "code.R312_1_guard")
def stairwell_guard(ctx: CheckContext) -> list[Finding]:
    """R312.1 — every open side of a stair well's walking surface carries a guard.

    Each STAIR floor opening's four edges are classified against the resolved geometry:
    an edge is covered where a wall's plan footprint stands at it full guard height,
    where an authored Railing runs along it at >= 36" with its base on the walking
    surface, or where the stair itself enters (the throat — that side is the stairway,
    R311's problem, not an open side). Whatever length remains is an open side with no
    guard: a FAIL naming the edge and the uncovered interval. A railing that runs an
    edge under 36" fails on height rather than counting as coverage, and a house with
    no stair wells reports UNKNOWN — never PASS by absence — unless it is proved to be on one
    level (``stairless``), which is N/A.
    """
    from shapely.geometry import Polygon

    from typehaus.model.floors import FloorOpening, FloorOpeningPurpose, FloorSystem
    from typehaus.resolve.floor_opening_pockets import pocket_closure_intervals
    from typehaus.resolve.floor_openings import _rectangular_opening_box
    from typehaus.resolve.intervals import cut

    cid, code = "code.R312_1_guard", "R312.1"
    openings_by_tag = {e.tag: e for e in ctx.plan.all_elements()
                       if isinstance(e, FloorOpening)}
    hosts = [(fs, opening_tag) for fs in ctx.plan.all_elements()
             if isinstance(fs, FloorSystem) for opening_tag in fs.openings]
    wells = [(fs, openings_by_tag[tag]) for fs, tag in hosts
             if tag in openings_by_tag
             and openings_by_tag[tag].purpose is FloorOpeningPurpose.STAIR]
    if not wells:
        return [no_stairs(ctx, cid, code, "no stair floor openings in the plan")]

    all_railings = guard_lines(ctx.plan)
    out: list[Finding] = []
    for fs, opening in wells:
        floor = next((f for f in ctx.model.floors if f.tag == fs.tag), None)
        if floor is None or not floor.deck_outline:
            out.append(_unknown(cid, f"{opening.tag}: host floor {fs.tag} resolved no "
                                "deck to measure a walking surface from",
                                (opening.tag, fs.tag), code))
            continue
        box = _rectangular_opening_box(opening)
        if box is None:
            out.append(_unknown(cid, f"{opening.tag}: outline is not an axis-aligned "
                                "rectangle", (opening.tag,), code))
            continue
        minx, maxx, miny, maxy = box
        surface = floor.deck_top_at((minx + maxx) / 2.0, (miny + maxy) / 2.0)
        closures = well_closures(ctx, floor.storey, surface, (minx, miny, maxx, maxy))
        railings = [(r, r.height.meters + 1e-9 >= _GUARD_MIN_HEIGHT.meters)
                    for r in all_railings
                    if abs(r.base_elevation.meters - surface) < _GUARD_BASE_TOL_M]
        stair_quads = _stair_throat_quads(ctx, surface)
        well = Polygon([(minx, miny), (maxx, miny), (maxx, maxy), (minx, maxy)])
        inner = decks_inside(ctx.model, fs.tag, well, surface)

        edges = (("west", 0, minx, miny, maxy), ("east", 0, maxx, miny, maxy),
                 ("south", 1, miny, minx, maxx), ("north", 1, maxy, minx, maxx))
        gaps: list[str] = []
        roof_closed: list[str] = []
        short_guards: list = []
        guarding_tags: set[str] = set()
        for name, across, edge_across, along0, along1 in edges:
            p0 = (edge_across, along0) if across == 0 else (along0, edge_across)
            p1 = (edge_across, along1) if across == 0 else (along1, edge_across)
            runs, short, used = _uncovered_runs(
                p0, p1, closures, railings, stair_quads, gap_tol_m=_GUARD_GAP_TOL_M,
                plane_tol_m=_GUARD_PLANE_TOL_M, wall_face_tol_m=_GUARD_WALL_FACE_TOL_M)
            # A resolved pocket is proof that this stretch is behind an actual, connected
            # wall enclosure.  It is deliberately applied after ordinary edge coverage:
            # furniture never reaches this list, and an invalid authored closure never
            # resolves into it.
            for start, end, tag in pocket_closure_intervals(
                    ctx.model, opening.tag, name, abs(along1 - along0)):
                runs = cut(runs, start, end)
                used.add(tag)
            for start, end in carried_intervals(inner, well, p0, p1):
                runs = cut(runs, start, end)
            # Those two cuts come after the sliver filter: a deck's end meeting a stair leaves one.
            runs = [(a, b) for a, b in runs if b - a > _GUARD_GAP_TOL_M]
            short_guards.extend(short)
            guarding_tags |= used
            # Stations are metres from ``p0``; the edges are authored low-to-high along
            # their own axis, so the station is the offset from ``along0``.
            for station0, station1 in runs:
                lo, hi = along0 + station0, along0 + station1
                q0 = (edge_across, lo) if across == 0 else (lo, edge_across)
                q1 = (edge_across, hi) if across == 0 else (hi, edge_across)
                if _roof_closed_run(ctx, q0, q1, surface):
                    roof_closed.append(f"{name} edge {lo / .3048:.2f}'..{hi / .3048:.2f}'")
                    continue
                gaps.append(f"{name} edge {lo / .3048:.2f}'..{hi / .3048:.2f}' "
                            f"({(hi - lo) / .3048:.2f}')")
        for tag, q0, q1 in inner_edges(inner, well):
            runs, short, used = _uncovered_runs(
                q0, q1, closures, railings, stair_quads, gap_tol_m=_INNER_GAP_TOL_M,
                plane_tol_m=_GUARD_PLANE_TOL_M, wall_face_tol_m=_GUARD_WALL_FACE_TOL_M)
            short_guards.extend(short)
            guarding_tags |= used
            gaps += [f"{tag}'s edge from ({q0[0] / .3048:.2f}', {q0[1] / .3048:.2f}') "
                     f"({(hi - lo) / .3048:.2f}')" for lo, hi in runs
                     if not _roof_closed_run(ctx, q0, q1, surface)]
        if gaps:
            out.append(_fail(cid, f"{opening.tag}: open side(s) with no guard, wall or "
                             f"stair entry — {'; '.join(gaps)}",
                             (opening.tag, fs.tag), code))
        elif short_guards:
            names = sorted({r.tag for r in short_guards})
            worst = min(r.height.inches for r in short_guards)
            out.append(_fail(cid, f"{opening.tag}: guard(s) {', '.join(names)} run the "
                             f"well edge at {worst:.0f}\", under the 36\" R312.1.2 "
                             "minimum", (opening.tag, *names), code))
        else:
            note = ""
            if roof_closed:
                inches = _ROOF_CLOSES_EDGE_M / M_PER_IN
                note = (f"; {', '.join(roof_closed)} carries no guard because the roof "
                        f"structure stands under {inches:.0f} inches over the deck there "
                        "— no walking surface, so R312.1.1 does not reach it")
            out.append(_pass(cid, f"{opening.tag}: every open side is guarded "
                             f"({', '.join(sorted(guarding_tags)) or 'walls'} and the "
                             f"stair throat close the well){note}", code))
    return out


# --- R312.1.1/.1.2 guard height at every raised walking surface ------------------------
# How far a railing's base may sit from the surface it guards and still be its guard.
_EDGE_RAILING_BASE_TOL_M = 0.15
# A railing whose path runs within this of the edge is guarding that edge.
_EDGE_RAILING_PLANE_TOL_M = 0.20
# Uncovered run under this is a corner lap or a resolution sliver, not an open side.
_EDGE_GAP_TOL_M = 0.30


#: How far a wall's footprint may stand off a deck edge and still be the wall that closes
#: it. 6", not the well rule's 2": a *well* void is cut to the finished wall face, whereas a
#: deck's own outline is the subfloor sheet, which stops at the framing and leaves the
#: finish, the ledger and the framing gap between it and the resolved wall polygon —
#: FS-SG-PORCH's north edge stands 2 3/4" off W-M-S1's cladding face and is plainly closed
#: by it.
_EDGE_WALL_FACE_TOL_M = 0.15
#: A slab under a foot wide is a wall's cap, not a surface anyone walks on.
_CAP_HALF_M = inch(6).meters - 1e-6


def is_wall_cap(solid) -> bool:
    """Whether a slab-family solid is too narrow to walk on."""
    from shapely.geometry import Polygon

    return Polygon(solid.outline).buffer(-_CAP_HALF_M).is_empty


#: Steps outboard of an edge at which to ask what walking surface is beside it. Two floor
#: systems of one storey abut across the wall or beam between them, so their deck outlines
#: never touch; a foot of reach spans that and no more.
_EDGE_NEIGHBOUR_PROBE_M = (0.08, 0.16, 0.24, 0.32)


@check(Tier.CODE, "code.R312_1_guard_height")
def raised_surface_guard_height(ctx: CheckContext) -> list[Finding]:
    """R312.1.1 — a walking surface more than 30" above what is below it needs a 36" guard.

    Between them, ``code.R312_1_guard`` (stair wells) and ``structural.deck_guard`` (decks)
    covered two shapes of the same requirement and left the general one unmeasured: any
    raised walking surface. A loft, a mezzanine, an open landing, a floor that steps down to
    a lower one, **a slab step** — all of them are R312.1.1 and none had a rule.

    The census is every framed floor deck *and* every ``slab`` solid. There is no
    ``ResolvedModel.slabs``, and a raised slab is the same walking surface a framed deck is:
    ``SL-G-STEP-0``'s 34" drop was in neither this rule's census nor ``code.R312_1_guard``'s
    and so was graded by nothing at all.

    **Coverage, not proximity.** Each edge is graded run by run through
    :func:`_uncovered_runs`, the derivation ``code.R312_1_guard`` uses. The predicate this
    rule started with was a plain ``LineString`` distance from the guard path to the *whole*
    edge, which a guard satisfies by covering the midpoint however much of either end is
    open: ``RL-SG-PORCH``'s east leg carries a 3'-0" doorway to ``ST-SG-PORCH`` and that
    test reported PASS with the doorway, without it, and would have with a 12'-0" one.

    An uncovered run is then put to three questions, each of which can end it:

    * **What is beside it?** Probed *outboard*, not at the midpoint on the edge itself. Two
      floor systems of one storey abut across the wall between them and their deck outlines
      never touch, so an on-the-line probe reads every interior seam as a fall to grade.
    * **How far is the fall?** To the highest surface out there, or to the site grade when
      nothing is modeled under it. With no grade datum this is an UNKNOWN, never a PASS: a
      30" trigger cannot be evaluated without knowing where the bottom is.
    * **Is it roofed too low to stand in?** The attic deck's gable edges run out under the
      eaves, where there is no walking surface on either side to guard.
    """
    from shapely.geometry import LineString, Point, Polygon

    cid, code = "code.R312_1_guard_height", "R312.1.1"
    # (tag, ring, datum, top at a plan point): a tilted deck's drop is read where it is.
    surfaces = [(floor.tag, list(floor.deck_outline), floor.deck_z1_m, floor.deck_top_at)
                for floor in ctx.model.floors
                if floor.deck_outline and len(floor.deck_outline) >= 3]
    surfaces += [(solid.tag, list(floor_outline(ctx.model, solid)), solid.z1_m,
                  lambda _x, _y, z=solid.z1_m: z)
                 for solid in ctx.model.solids
                 if in_slab_family(solid.category) and len(solid.outline) >= 3
                 and solid.dish is None  # a dish is inside its slab's ring
                 and not is_wall_cap(solid)]
    if not surfaces:
        return [_unknown(cid, "no floor decks or slabs resolve, so there is no raised "
                         "walking surface to measure", (), code)]
    voids = {floor.tag: floor.open_voids for floor in ctx.model.floors}
    # A spiral kit's platform is walked onto from the deck it bolts to.
    plates = [(Polygon(s.spiral.platform), lambda _x, _y, z=s.spiral.platform_z1_m: z)
              for s in ctx.model.stairs
              if s.spiral is not None and len(s.spiral.platform) >= 3]
    grade = ctx.plan.project.site.grade
    # A pure handrail is no guard: under 36" by design, it would read as a short one.
    railings = [g for g in guard_lines(ctx.plan)
                if getattr(g.source, "role", "guard") != "handrail"]
    out: list[Finding] = []
    for tag, ring, surface, top_at in surfaces:
        neighbours = [(without_voids(other_ring, voids.get(other_tag, ())), other_at)
                      for other_tag, other_ring, _z, other_at in surfaces if other_tag != tag]
        neighbours += plates
        outward = _outward_normals(ring)
        closures = _closures_at(ctx, surface)
        near_railings = [(r, r.height.meters + 1e-9 >= _GUARD_MIN_HEIGHT.meters)
                         for r in railings
                         if abs(r.base_elevation.meters - surface)
                         < _EDGE_RAILING_BASE_TOL_M]
        quads = _stair_throat_quads(ctx, surface)
        unguarded: list[str] = []
        unknown_edges: list[str] = []
        short: list[str] = []
        for index, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1], strict=True)):
            seg = LineString([a, b])
            if seg.length <= _EDGE_GAP_TOL_M:
                continue
            runs, low, _used = _uncovered_runs(
                a, b, closures, near_railings, quads, gap_tol_m=_EDGE_GAP_TOL_M,
                plane_tol_m=_EDGE_RAILING_PLANE_TOL_M,
                wall_face_tol_m=_EDGE_WALL_FACE_TOL_M)
            short.extend(r.tag for r in low)
            nx, ny = outward[index]
            for station0, station1 in runs:
                start, stop = seg.interpolate(station0), seg.interpolate(station1)
                mx, my = (start.x + stop.x) / 2.0, (start.y + stop.y) / 2.0
                here = top_at(mx, my)
                beside = [z_at(mx + nx * step, my + ny * step)
                          for step in _EDGE_NEIGHBOUR_PROBE_M for poly, z_at in neighbours
                          if poly.covers(Point(mx + nx * step, my + ny * step))]
                below = max(beside) if beside else None
                if below is not None and below >= here - _GUARD_TRIGGER_DROP.meters:
                    continue  # the walking surface carries on across this edge
                if below is None:
                    if grade is None:
                        unknown_edges.append(f"({mx / .3048:.0f}', {my / .3048:.0f}')")
                        continue
                    below = grade.meters
                if here - below <= _GUARD_TRIGGER_DROP.meters + 1e-9:
                    continue  # under 30" — no guard required
                if _roof_closed_run(ctx, (start.x, start.y), (stop.x, stop.y), here):
                    continue  # roofed under 30" — no walking surface on either side of it
                unguarded.append(
                    f"({start.x / .3048:.1f}', {start.y / .3048:.1f}')..."
                    f"({stop.x / .3048:.1f}', {stop.y / .3048:.1f}') "
                    f"{(station1 - station0) / .3048:.1f}' of open side over a "
                    f"{(here - below) / .3048:.1f}' drop")
        # ``defect``, not ``failed``: this catch-all line is staged on the permit checklist
        # (``blocking=False``), and an ERROR would close the gate through the back door.
        if unguarded:
            out.append(defect(cid, f'{tag}: unguarded edge(s) over a 30" drop — '
                              f"{'; '.join(unguarded)}", (tag,), code))
        elif short:
            names = sorted(set(short))
            out.append(defect(cid, f"{tag}: guard(s) {', '.join(names)} stand under "
                              'the 36" R312.1.2 minimum', (tag, *names), "R312.1.2"))
        elif unknown_edges:
            out.append(_unknown(cid, f"{tag}: edge(s) at {', '.join(unknown_edges)} "
                                "have nothing modeled beneath them and the site states no "
                                'grade datum, so the 30" trigger cannot be evaluated',
                                (tag,), code))
        else:
            out.append(_pass(cid, f'{tag}: every edge over a 30" drop is closed by a '
                             'wall, a 36" guard or a stair entry', code))
    return out


@check(Tier.CODE, "code.R312_2_window_fall_protection")
def window_fall_protection(ctx: CheckContext) -> list[Finding]:
    """R312.2 — an operable window with a sill under 24" and a drop over 72" outside.

    Applicability is geometry — sill height above the finished floor, fall height to the grade
    outside — and both are resolved. R312.2 is then satisfied by a window opening control,
    a fall-prevention device, or a guard at the window.

    Compliance is read off ``WindowType.fall_protection``, which is what makes FAIL a fair
    verdict here: there is now an authored change that clears it. Before that field existed
    this rule could only report UNKNOWN, because failing a house for a condition it had no
    way to declare compliance with is not a code check, it is a dead end.
    """
    cid, code = "code.R312_2_window_fall_protection", "R312.2"
    grade = ctx.plan.project.site.grade
    if grade is None:
        return [_unknown(cid, "the site states no average-grade datum, so no window's "
                         "exterior drop can be measured", (), code)]
    window_types = {t.tag: t for t in ctx.plan.library.window_types}
    storeys = {s.tag: s for s in ctx.plan.storeys}
    triggered: list[tuple[str, float, str]] = []
    unsettled: list[str] = []
    cleared = 0
    for opening in ctx.model.openings:
        if opening.is_door or opening.type_ref is None:
            continue
        window_type = window_types.get(opening.type_ref)
        if window_type is None:
            continue
        operation = getattr(getattr(window_type, "operation", None), "value", None)
        if operation == "fixed":
            continue
        wall = ctx.model.wall(opening.host_wall)
        storey = storeys.get(wall.storey) if wall else None
        if storey is None:
            continue
        sill_z = wall.base_ref_z_m + opening.sill_m
        floor_least, floor_most = finished_floor_range_m(ctx, wall, opening)
        if (sill_z - floor_most >= _WINDOW_FALL_SILL.meters - 1e-6
                or sill_z - grade.meters <= _WINDOW_FALL_DROP.meters):
            cleared += 1
        elif (sill_z - floor_least >= _WINDOW_FALL_SILL.meters - 1e-6
              and window_type.fall_protection == "none"):
            unsettled.append(opening.tag)
        else:
            triggered.append((opening.tag, (sill_z - floor_least) / M_PER_IN,
                              window_type.fall_protection))
    out: list[Finding] = [
        _unknown(cid, f"{tag}: the floor covering inside states no depth, and that depth "
                 "decides whether its sill is under 24\" above the finished floor", (tag,), code)
        for tag in sorted(unsettled)]
    if not triggered and not unsettled:
        return [_pass(cid, f"no operable window has a sill under 24\" with more than 72\" of "
                      f"drop outside ({cleared} operable window(s) checked)", code)]
    for tag, sill_in, protection in sorted(triggered):
        if protection == "none":
            out.append(_fail(cid, f"{tag} sits {sill_in:.2f}\" above the finished floor, under "
                             "24\", with more than 72\" of fall outside and declares no fall "
                             "protection; R312.2 requires an opening control, a fall-prevention "
                             "device, or a guard", (tag,), code))
        else:
            out.append(_pass(cid, f"{tag} triggers R312.2 and its type declares a "
                             f"{protection}", code))
    return out


# R312.1.3: a 4" sphere must not pass through the guard's infill. The stair-side triangle
# formed by tread, riser and bottom rail gets 6" instead, which is the one place the code
# relaxes rather than tightens.
_GUARD_SPHERE = inch(4)

#: The resolved categories the infill lands in (→ resolve/railings/parts.py). Posts and rails
#: keep ``"railing"`` and are deliberately not measured here: the gap between two posts is
#: what the infill fills, not an opening.
_INFILL_CATEGORIES = ("railing_infill", "railing_glass")

#: How far off the bay's own line an infill solid may sit and still be in that bay. A guard
#: turning a corner puts two legs' worth of pickets within reach of one bay's station range;
#: this is what separates them. Generous enough for a thick panel centred on the guard line.
_GUARD_INFILL_PLANE_TOL_M = 0.05

#: Two solids whose projections agree to this are in the same band of a raking run — the
#: grouping that lets a sloped cable guard be measured band by band rather than as one smear.
_BAND_TOL_M = 1e-4


@check(Tier.CODE, "code.R312_1_3_guard_opening_limit")
def guard_opening_limit(ctx: CheckContext) -> list[Finding]:
    """R312.1.3 — a 4" sphere must not pass through a required guard.

    The rule that stops a guard from being a guard in name only. A 36"-tall rail with two
    horizontal members is exactly the fixture that passes every height check and fails this
    one, and it is a common enough mistake that "cable rail spacing" is its own trade term.

    ``baluster_spacing`` is deliberately not ``post_spacing``: the posts are the structural
    rhythm (typically 4'-6'), the balusters are the infill between them. Conflating the two
    would pass every guard in every house.

    The verdict is then **cross-checked against the resolved geometry**: the largest clear
    gap between adjacent infill solids, measured bay by bay, both along the run and up it.
    An authored field can disagree with the drawn geometry — a guard whose drawn opening and
    whose authored opening disagree is a resolver bug, worth surfacing here rather than
    trusting either half alone: ``panel`` passes only because a lite is *drawn* edge to edge
    rather than on a claim, and ``mesh``/``cable`` are graded on what the model actually
    shows.

    Guard *walls* (a masonry parapet, ``Wall.guard``) are censused too and pass by
    construction — solid masonry admits nothing, the same reasoning ``infill == "panel"``
    already gets.
    """
    from typehaus.model.elements import Wall
    from typehaus.model.structure import Railing

    cid, code = "code.R312_1_3_guard_opening_limit", "R312.1.3"
    guards = [g for g in guard_lines(ctx.plan)
              if not isinstance(g.source, Railing)
              or g.source.role in ("guard", "guard_and_handrail")]
    guard_walls = [e for e in ctx.plan.all_elements()
                   if isinstance(e, Wall) and e.guard]
    if not guards and not guard_walls:
        # No guard and no guard wall: R312.1.3 governs a guard's openings. Whether an edge
        # needed one is code.R312_1_guard_height's question, graded on its own.
        return [_na(cid, "no guard or guard wall in this plan; whether an edge needs one is "
                         "graded by code.R312_1_guard_height", (), code)]
    out: list[Finding] = []
    for wall in guard_walls:
        # "Masonry" was the only kind of guard wall this house had when the branch was
        # written, and it is a claim rather than a reading — `W-BW-SCREEN` is a sheathed KDAT
        # panel and the report called it masonry. What R312.1.3 actually turns on is that the
        # wall is SOLID, which is true of both, so that is what it now says.
        out.append(_pass(cid, f"{wall.tag} is a solid wall standing as a guard — no opening "
                         "for a 4\" sphere", code))
    for guard in guards:
        out.append(_grade_guard(ctx, guard, cid, code))
    return out


def _grade_guard(ctx: CheckContext, guard, cid: str, code: str) -> Finding:
    drawn = largest_drawn_opening_m(ctx, guard)
    if guard.infill is None:
        return _unknown(cid, f"{guard.tag} states no infill, so the 4\" sphere test "
                        "has nothing to measure", (guard.tag,), code)
    # The authored gap is graded first, because when both are wrong it is the one the author
    # can act on: the drawn opening is a consequence of it, and quoting the consequence sends
    # the reader looking for a resolver bug that is not there.
    if (guard.baluster_spacing is not None
            and guard.baluster_spacing.meters > _GUARD_SPHERE.meters + 1e-9):
        return _fail(cid, f"{guard.tag} leaves {guard.baluster_spacing.inches:.1f}\" "
                     f"between its {guard.infill}; R312.1.3 passes no opening a 4\" "
                     "sphere fits through", (guard.tag,), code)
    if drawn is not None and drawn > _GUARD_SPHERE.meters + 1e-9:
        # The authored field is compliant and the drawing is not. This is the case the
        # cross-check exists for, and geometry wins: what is drawn is what gets built.
        return _fail(cid, f"{guard.tag} draws a {drawn / .0254:.1f}\" clear opening between "
                     f"adjacent {guard.infill}; R312.1.3 passes no opening a 4\" sphere "
                     "fits through", (guard.tag,), code)
    if guard.infill == "panel":
        # A solid panel admits nothing by construction; there is no gap to measure.
        return _pass(cid, f"{guard.tag} is panel-filled — no opening for a 4\" "
                     "sphere", code)
    if guard.baluster_spacing is None:
        return _unknown(cid, f"{guard.tag} is {guard.infill}-filled but states no "
                        "baluster_spacing (the clear gap, not the post rhythm)",
                        (guard.tag,), code)
    if drawn is None:
        return _unknown(cid, f"{guard.tag} holds its {guard.infill} to "
                        f"{guard.baluster_spacing.inches:.1f}\" but resolves no infill "
                        "geometry, so the authored gap cannot be confirmed against what "
                        "the model draws", (guard.tag,), code)
    return _pass(cid, f"{guard.tag} holds its {guard.infill} to "
                 f"{guard.baluster_spacing.inches:.1f}\" (<= 4\"), and draws "
                 f"{drawn / .0254:.1f}\" between adjacent guard members", code)


def _largest_screen_opening_m(ctx: CheckContext, guard) -> float | None:
    """The widest clear opening a resolved slat screen leaves, ends included.

    ``resolve/screens.py`` lays the slats out centred on the run, so the leftover is split
    into two end margins. Those margins are where the screen meets the house cladding and
    the garage wall, and a 4" sphere does not care which kind of gap it is passing through.
    """
    from typehaus.resolve.geometry import length, sub, unit

    prefix = f"{guard.tag}-SLAT-"
    slats = [s for s in ctx.model.solids
             if s.category == "screen_slat" and s.tag.startswith(prefix)]
    if not slats:
        return None
    p0, p1 = (p.xy_m for p in guard.path)
    run = length(sub(p1, p0))
    if run <= 1e-9:
        return None
    axis = unit(sub(p1, p0))
    spans = []
    for slat in slats:
        stations = [(x - p0[0]) * axis[0] + (y - p0[1]) * axis[1] for x, y in slat.outline]
        spans.append((min(stations), max(stations)))
    spans.sort()
    gaps = [spans[0][0], run - spans[-1][1]]
    gaps += [hi[0] - lo[1] for lo, hi in zip(spans, spans[1:], strict=False)]
    return max(max(gaps), 0.0)


def largest_drawn_opening_m(ctx: CheckContext, guard) -> float | None:
    """The widest clear gap between adjacent infill solids, over every bay of the guard.

    Measured in two directions because the two styles open in different ones: pickets leave
    their gaps *along* the run, cable leaves them *up* it, and a sheet leaves none either
    way. Both are the same sphere test, so the larger of the two is the answer.

    ``None`` when the guard resolved no infill at all — which is a different statement from
    "no gap", and is reported as UNKNOWN rather than as a pass.
    """
    from typehaus.model.structure import Railing
    from typehaus.resolve.geometry import length, normal, project_onto_axis, sub, unit
    from typehaus.resolve.railings import guard_post_stations

    # Bay-by-bay, off the guard's own post rhythm — which only a Railing has. A slat screen
    # has no posts and no bays, but it DOES draw its slats, so it is measured directly: the
    # clear run between adjacent slat solids along the screen's own axis, and the two end
    # margins, which are openings in the guard exactly as the gaps between slats are (the
    # resolver centres the slat run and leaves half the remainder at each end).
    if not isinstance(guard.source, Railing):
        return _largest_screen_opening_m(ctx, guard)
    guard = guard.source
    solids = children_of(ctx.model, guard, _INFILL_CATEGORIES)
    if not solids:
        from .short_guard_openings import short_bay_opening_m

        return (short_bay_opening_m(ctx, guard, _GUARD_SPHERE.meters)
                if guard.infill == "balusters" else None)
    # Off the line the guard stands on (a fascia guard's is outboard of its path).
    stations = guard_post_stations(ctx.plan.library, guard)
    if len(stations) < 2:
        return None
    largest = 0.0
    for a, b in zip(stations[:-1], stations[1:], strict=True):
        bay = length(sub(b, a))
        if bay <= 1e-9:
            continue
        axis = unit(sub(b, a))
        across = normal(axis)
        placed: list[tuple[float, float, float, float]] = []
        for solid in solids:
            us = [project_onto_axis(point, a, axis) for point in solid.outline]
            u0, u1 = min(us), max(us)
            # Centred inside this bay, and *on* its line. Both halves matter on a guard that
            # turns a corner: the neighbouring leg shares an endpoint, so a station test
            # alone counts the perpendicular leg's pickets here — they project onto this
            # axis at plausible stations and invent a gap that is not in any bay.
            offsets = [abs(project_onto_axis(point, a, across)) for point in solid.outline]
            if (-1e-6 <= (u0 + u1) / 2.0 <= bay + 1e-6
                    and min(offsets) <= _GUARD_INFILL_PLANE_TOL_M):
                placed.append((u0, u1, solid.z0_m, solid.z1_m))
        if not placed:
            continue
        largest = max(largest, _interior_gap([(u0, u1) for u0, u1, _z0, _z1 in placed]))
        # Group by plan footprint before measuring up: on a rake one bay holds several
        # bands at different elevations, and merging those would smear a real gap shut.
        bands: dict[tuple[int, int], list[tuple[float, float]]] = {}
        for u0, u1, z0, z1 in placed:
            key = (round(u0 / _BAND_TOL_M), round(u1 / _BAND_TOL_M))
            bands.setdefault(key, []).append((z0, z1))
        for spans in bands.values():
            largest = max(largest, _interior_gap(spans))
    return largest


def _interior_gap(intervals: list[tuple[float, float]]) -> float:
    """The widest uncovered run strictly between the merged extremes of ``intervals``."""
    merged: list[list[float]] = []
    for lo, hi in sorted(intervals):
        if merged and lo <= merged[-1][1] + 1e-12:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return max((merged[i + 1][0] - merged[i][1] for i in range(len(merged) - 1)),
               default=0.0)
