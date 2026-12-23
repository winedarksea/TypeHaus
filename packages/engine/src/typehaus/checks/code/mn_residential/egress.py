"""R310 emergency escape and R311.3 landings (R311.1/R311.2: ``egress_door.py``).

Split out of ``rules.py``. R310.1 is two rules, not one: every *sleeping room* needs an
escape opening, and so does every *basement* whether or not anyone sleeps in it. Only the
first was encoded.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points

from typehaus.checks.code.mn_residential._common import (
    _fail,
    _pass,
    _room_windows,
    _rooms_by_storey,
    _storey_is_below_grade,
    _unknown,
    _wall_is_exterior,
    basement_rooms_needing_escape,
)
from typehaus.checks.code.mn_residential.egress_door import designated_egress_doors
from typehaus.checks.code.mn_residential.egress_route import door_well_verdict
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import SLEEPING_OCCUPANCIES
from typehaus.quantities import inch
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.model_window_seat import window_frame_dimensions
from typehaus.resolve.slab_clip import floor_outline
from typehaus.resolve.solid_categories import in_slab_family

_MIN_EGRESS_WIDTH = inch(20)
_MIN_EGRESS_HEIGHT = inch(24)
_MAX_EGRESS_SILL = inch(44)
_MIN_EGRESS_AREA_SF = 5.7  # grade-floor 5.0; upper 5.7 (R310.2.1)


def _window_type(ctx: CheckContext, opening):
    library = getattr(ctx.plan, "library", None)
    types = library.window_types if library is not None else ()
    return next((t for t in types if t.tag == opening.type_ref), None)


def _net_clear_dimensions_m(opening, window_type=None) -> tuple[float, float] | None:
    frame = window_frame_dimensions(opening)
    dimensions = list(frame[:2] if frame is not None
                      else (opening.width_m, opening.height_m))
    for index, axis in enumerate(("width", "height")):
        exact = getattr(window_type, f"net_clear_{axis}", None)
        deduction = getattr(window_type, f"net_clear_{axis}_deduction", None)
        if exact is None and deduction is None and getattr(window_type, "product_ref", None):
            # A selected product without clear-opening data cannot inherit an RO-sized
            # escape opening. That would let an unverified tilt-turn mask a failed casement.
            return None
        if deduction is not None:
            if frame is None:
                return None
            dimensions[index] -= deduction.meters
        elif exact is not None:
            dimensions[index] = exact.meters
    return dimensions[0], dimensions[1]


def _meets_r310_2_1(opening, *, grade_floor: bool, window_type=None,
                    floor_offset_m: float = 0.0) -> bool:
    """Does this opening satisfy the R310.2.1 net-clear dimensions?

    Published exact openings override nominal dimensions; custom-size formulas deduct
    from the flashed frame. A selected product with missing clear-opening data cannot pass.
    Unselected schematic types retain their legacy nominal estimate.
    """
    dimensions = _net_clear_dimensions_m(opening, window_type)
    if dimensions is None:
        return False
    width_m, height_m = dimensions
    seat = getattr(opening, "window_seat", None)
    # ``floor_offset_m``: the wall base above the floor (a foundation wall stands on its footing).
    sill_m = opening.sill_m + (seat.sill_rise_m if seat is not None else 0.0) + floor_offset_m
    area_sf = width_m * height_m * 10.7639
    minimum = 5.0 if grade_floor else _MIN_EGRESS_AREA_SF
    return (width_m >= _MIN_EGRESS_WIDTH.meters
            and height_m >= _MIN_EGRESS_HEIGHT.meters
            and area_sf >= minimum
            and sill_m <= _MAX_EGRESS_SILL.meters)


def egress_window_rooms(ctx: CheckContext) -> dict[str, str]:
    """Window tag -> the sleeping room it is a compliant R310 escape opening for: every
    exterior window of that room meeting R310.2.1, as ``egress_windows`` selects them."""
    out: dict[str, str] = {}
    sleeping = {occupancy.value for occupancy in SLEEPING_OCCUPANCIES}
    for room in ctx.model.rooms:
        if room.occupancy not in sleeping:
            continue
        for opening in _room_windows(ctx, room, Point, Polygon, exterior_only=True):
            if _meets_r310_2_1(opening, grade_floor=False,
                               window_type=_window_type(ctx, opening)):
                out.setdefault(opening.tag, room.tag)
    return out


@check(Tier.CODE, "code.R310_egress")
def egress_windows(ctx: CheckContext) -> list[Finding]:
    """Every sleeping room needs a compliant emergency escape opening (R310)."""
    from typehaus.checks.code.mn_residential.egress_openings import (
        escape_openings,
        shortfall_words,
        too_small,
    )

    out: list[Finding] = []
    escapes, relied = egress_window_rooms(ctx), escape_openings(ctx)
    for room in ctx.plan.all_elements():
        if room.element_kind != "Room" or room.occupancy not in SLEEPING_OCCUPANCIES:
            continue
        resolved_room = next((item for item in ctx.model.rooms if item.tag == room.tag), None)
        # `exterior_only=True` — R310.1's opening has to reach "a public way, yard or court".
        # An interior transom into the next room reaches none of them, and without this the
        # selector, which bands on proximity to the room boundary alone, would credit one as
        # this bedroom's way out of a fire. See `_room_windows`.
        wins = _room_windows(ctx, resolved_room, Point, Polygon, exterior_only=True)
        best = next((op for op in sorted(wins, key=lambda op: op.tag not in relied)
                     if _meets_r310_2_1(op, grade_floor=False,
                                        window_type=_window_type(ctx, op))), None)
        small = too_small(ctx, [tag for tag, owner in escapes.items() if owner == room.tag])
        if small:   # no size of its own stated, and a sister window's shows it short
            out.append(_unknown("code.R310_egress", f"{room.tag}: no window's clear opening is "
                                "stated, and " + "; ".join(map(shortfall_words, small)),
                                (room.tag, *(r.tag for r in small)), "R310.2.1"))
        elif best is not None:
            out.append(_pass("code.R310_egress",
                             f"{room.tag} has egress window {best.tag}", "R310.1"))
        elif not wins:
            out.append(_fail("code.R310_egress",
                             f"sleeping room {room.tag} has no window on an exterior wall to "
                             "escape through", (room.tag,), "R310.1"))
        else:
            dimensions = []
            for opening in wins:
                clear = _net_clear_dimensions_m(opening, _window_type(ctx, opening))
                size = (f'{clear[0] / .0254:.2f}" × {clear[1] / .0254:.2f}" clear'
                        if clear is not None else "clear opening unresolved")
                dimensions.append(f"{opening.tag}: {size}")
            out.append(_fail("code.R310_egress",
                             f"sleeping room {room.tag} has no verified compliant escape "
                             f"window ({'; '.join(dimensions)})",
                             (room.tag, *(op.tag for op in wins)), "R310.2"))
    return out


def storey_escape(ctx: CheckContext, storey, rooms_by_storey) -> tuple[Any, list]:
    """The basement ``storey``'s first compliant escape opening, and what its doors read."""
    # Openings anywhere on this storey's LEVEL, not just under its own tag. R310.1 asks
    # for an opening "into a public way, yard or court", and a court is by definition
    # another structure: the sunken garden's archways are the basement's way out and are
    # filed on the court's own storey. Requiring the host wall to carry this storey's tag
    # made the answer depend on which building a wall happened to be filed under, which
    # is the axis the storey key stopped carrying (→ PlanModel.level_of).
    here = set(ctx.plan.level_of(storey.tag))
    door_notes: list[tuple[str, str]] = []
    for opening in ctx.model.openings:
        wall = ctx.model.wall(opening.host_wall)
        if wall is None or wall.storey not in here:
            continue
        if not _wall_is_exterior(ctx, wall, rooms_by_storey):
            continue
        if not opening.is_door:
            if _meets_r310_2_1(opening, grade_floor=True,
                               window_type=_window_type(ctx, opening),
                               floor_offset_m=wall.base_ref_z_m - storey.elevation.meters):
                return opening, []
            continue
        # An exterior door opens onto a floor, and R310.1 asks that floor to reach "a
        # public way, yard or court": a door into a deep walled court needs a route out.
        result, text = door_well_verdict(ctx, opening, wall, rooms_by_storey)
        if result == "pass":
            return opening, [("pass", text)]
        door_notes.append((result, text))
    return None, door_notes


@check(Tier.CODE, "code.R310_1_storey_egress")
def basement_storey_egress(ctx: CheckContext) -> list[Finding]:
    """R310.1 — a basement needs its own escape opening (MN: every basement but a
    mechanical-only one of 200 sf or less; ``basement_rooms_needing_escape``).

    The sibling rule ``code.R310_egress`` walks sleeping rooms; this walks *storeys*. A
    finished basement rec room with no bedroom in it is the case both an inspector and the
    old checklist missed: nobody sleeps there, so no room-level rule fires, and the only way
    out in a fire is back up the stair the fire is in.

    Openings are counted broadly and deliberately: an exterior door satisfies R310.1 outright
    (a walkout basement is the ordinary way to comply), and an opening is *not* filtered on
    having a resolved window type. This house's sunken-garden archways are ``RoughOpening``
    elements with ``type_ref=None`` — 64 sf of unobstructed opening each — and a
    type-ref filter would have reported a false FAIL against them.
    """
    from typehaus.checks.code.mn_residential.egress_openings import shortfall_words, too_small

    cid, code = "code.R310_1_storey_egress", "R310.1"
    out: list[Finding] = []
    rooms_by_storey = _rooms_by_storey(ctx)
    for storey in ctx.plan.storeys:
        rooms = basement_rooms_needing_escape(ctx, storey)
        if rooms is None:
            out.append(_unknown(cid, f"storey {storey.tag} is all mechanical rooms but one did "
                                "not resolve, so the 200 sf exemption cannot be measured",
                                (storey.tag,), code))
            continue
        if not rooms:
            continue
        below = _storey_is_below_grade(ctx, storey)
        if below is None:
            out.append(_unknown(cid, f"storey {storey.tag} holds rooms but the "
                                "site states no average-grade datum, so it cannot be "
                                "classified as a basement", (storey.tag,), code))
            continue
        if not below:
            continue
        room_tags = {room.tag for room in rooms}
        found, door_notes = storey_escape(ctx, storey, rooms_by_storey)
        small = too_small(ctx, [found.tag]) if found is not None else []
        if small:
            out.append(_unknown(cid, f"basement storey {storey.tag}: {shortfall_words(small[0])}",
                                (storey.tag, found.tag), "R310.2.1"))
        elif found is not None:
            kind = "door" if found.is_door else "opening"
            extra = f"; {door_notes[0][1]}" if door_notes and found.is_door else ""
            out.append(_pass(cid, f"basement storey {storey.tag} escapes through exterior "
                             f"{kind} {found.tag}{extra}", code))
        elif door_notes:
            joined = "; ".join(text for _result, text in door_notes)
            if any(result == "fail" for result, _text in door_notes):
                out.append(_fail(cid, f"basement storey {storey.tag}: no exterior door reaches "
                                 f"grade: {joined}", (storey.tag, *sorted(room_tags)),
                                 "R310.3.2.1"))
            else:
                out.append(_unknown(cid, f"basement storey {storey.tag}: {joined}",
                                    (storey.tag,), "R310.3.2.1"))
        else:
            out.append(_fail(cid, f"basement storey {storey.tag} "
                             f"({', '.join(sorted(room_tags))}) has no exterior escape "
                             "opening meeting R310.2.1", (storey.tag, *sorted(room_tags)),
                             code))
    return out


# R311.3: a landing or floor on each side of an exterior door, 36" in the direction of
# travel and no narrower than the door.
_MIN_LANDING_DEPTH = inch(36)
# Minn. R. 1309.0311 subp. 1 (read 2026-10-28). R311.3.1, not amended: the required egress
# door's landing is at most 1.5" below the threshold, or 7.75" on the exterior side where the
# door does not swing over it. MN R311.3.2: any OTHER exterior door's landing is at most
# 7.75" below the top of the threshold, with no swing condition; its exception (a stair under
# 30" outside) is ``egress_interior_step.exterior_stair_exemption``.
_MAX_LANDING_STEP_DOWN = inch(1.5)
_MAX_NONREQUIRED_STEP_DOWN = inch(7.75)


@check(Tier.CODE, "code.R311_3_exterior_landing")
def exterior_door_landing(ctx: CheckContext) -> list[Finding]:
    """R311.3 — every exterior door lands on something 36" deep and no more than a step down.

    The landing is not a distinct element in this model and does not need to be: what R311.3
    asks for is a *surface*, and four kinds of authored surface already are one — an
    ``ImperviousSurface`` hardscape (a stoop or walk), a slab, a deck's ``deck_outline``, and
    a stair's landing platform. The test is coverage: project a 36"-deep rectangle outward
    from the door and ask whether one of them covers it.

    Every candidate is filtered by elevation first, and that is not a refinement — it is what
    makes the rule mean anything. In the plan frame a second-floor deck door sits directly
    over the sunken garden, and a coverage test that ignores z reports that the door
    "lands on" a slab twenty feet below it. So a surface qualifies only if its top sits at
    the threshold or within one riser under it, which is also exactly R311.3.1's own
    measurement — presence and step-down turn out to be one test, not two.
    """
    cid, code = "code.R311_3_exterior_landing", "R311.3"
    door_types = {t.tag: t for t in ctx.plan.library.door_types}
    rooms_by_storey = _rooms_by_storey(ctx)
    surfaces = _landing_surfaces(ctx, union=True)
    tilted = tilted_decks(ctx)
    egress_tags = {door.tag for door in designated_egress_doors(ctx)}
    storeys = {s.tag: s for s in ctx.plan.storeys}
    out: list[Finding] = []
    for opening in ctx.model.openings:
        if not opening.is_door:
            continue
        door_type = door_types.get(opening.type_ref)
        if door_type is None or not getattr(door_type, "exterior", False):
            continue
        if getattr(getattr(door_type, "operation", None), "value", None) == "overhead":
            # A sectional garage door is a vehicular opening. R311.3 is about the floor or
            # landing on each side of a door people walk through; requiring a 36" stoop at
            # the head of a driveway would be reading it against its own subject.
            continue
        wall = ctx.model.wall(opening.host_wall)
        storey = storeys.get(wall.storey) if wall else None
        if wall is None or storey is None:
            out.append(_unknown(cid, f"{opening.tag} resolves no host wall and storey to "
                                "project a landing from", (opening.tag,), code))
            continue
        if not surfaces:
            out.append(_unknown(cid, f"{opening.tag} is an exterior door but the plan models "
                                "no walk, slab, deck or stair landing to measure against",
                                (opening.tag,), code))
            continue
        patch = _landing_patch(ctx, wall, opening, rooms_by_storey)
        if patch is None:
            out.append(_unknown(cid, f"{opening.tag} has a degenerate host-wall axis",
                                (opening.tag,), code))
            continue
        # ``sill_m`` is measured up from the host wall's sill datum, which is what
        # ``base_ref_z_m`` answers — never the storey datum and never ``z0_m`` (a wall
        # extended down over the rim starts 13 7/16" under its own floor). The two agree
        # for an ordinary wall and differ by exactly the curb for a framed wall standing
        # on one (``Wall.base_elevation``): reading the storey put D-B-SUNKEN's threshold
        # 7 1/4" low and reported its step down into the sunken garden as 0.0".
        from typehaus.resolve.doorway_heights import installed_threshold_elevation

        threshold, threshold_basis = installed_threshold_elevation(opening, wall)
        if threshold is None:
            out.append(_unknown(cid, f"{opening.tag}: {threshold_basis}; cannot grade "
                                "the landing from the rough sill", (opening.tag,), code))
            continue
        from typehaus.checks.code.mn_residential.egress_interior_step import (
            exterior_stair_exemption,
            interior_step_verdict,
        )

        inside, inside_text = interior_step_verdict(ctx, opening, threshold,
                                                    opening.tag in egress_tags)
        if inside == "fail":
            out.append(_fail(cid, f"{opening.tag}: {inside_text}", (opening.tag,), code))
        elif inside == "unknown":
            out.append(_unknown(cid, f"{opening.tag}: {inside_text}; the interior side "
                                "of R311.3 is ungraded", (opening.tag,), code))
        # A tilted deck is read where the foot lands: its own edge nearest the door.
        (ax, ay), (bx, by) = list(patch.exterior.coords)[:2]
        at_door = Point((ax + bx) / 2.0, (ay + by) / 2.0)
        in_plan = [(name, tilted[name].deck_top_at(*nearest_points(poly, at_door)[0].coords[0])
                    if name in tilted else top)
                   for name, poly, top in surfaces
                   if poly.intersection(patch).area >= patch.area * _LANDING_COVERAGE]
        covered = [(name, top) for name, top in in_plan
                   if threshold - _MAX_NONREQUIRED_STEP_DOWN.meters - 1e-6 <= top
                   <= threshold + _MAX_STEP_UP_M]
        exempt = (exterior_stair_exemption(ctx, opening, patch)
                  if not covered and opening.tag not in egress_tags else None)
        if exempt is not None:
            out.append(_pass(cid, f"{opening.tag} needs no exterior landing: {exempt}"
                             + (f"; inside, {inside_text}" if inside == "pass" else ""), code))
            continue
        if not covered:
            nearest = min(in_plan, key=lambda item: abs(item[1] - threshold), default=None)
            hint = "" if nearest is None else (
                f" ({nearest[0]} covers the patch in plan but stands "
                f"{abs(nearest[1] - threshold) / .0254:.2f}\" "
                + ("above" if nearest[1] > threshold else "below") + " the threshold)")
            out.append(_fail(cid, f"{opening.tag} has no landing: nothing at threshold height "
                             f"covers the 36\"-deep patch outside it{hint}; R311.3 requires a "
                             "floor or landing on each side of every exterior door",
                             (opening.tag,), code))
            continue
        name, top = max(covered, key=lambda item: item[1])
        swings = _swings_over(opening, patch)
        ok, why = landing_step_verdict(threshold - top, opening.tag in egress_tags, swings)
        text = f"{opening.tag} lands on {name}, {why}" + (
            f"; inside, {inside_text}" if inside == "pass" else "")
        out.append(_pass(cid, text, code) if ok else _fail(cid, text, (opening.tag,), code))
    return out


def landing_step_verdict(step_m: float, egress: bool, swings_over: bool) -> tuple[bool, str]:
    """``(ok, reason)`` for a landing ``step_m`` below the threshold (1309.0311 subp. 1)."""
    step = f'{step_m / .0254:.1f}" below the threshold'
    if step_m <= _MAX_LANDING_STEP_DOWN.meters + 1e-6:
        return True, f'{step} (<= 1.5")'
    if step_m > _MAX_NONREQUIRED_STEP_DOWN.meters + 1e-6:
        return False, f'{step}; R311.3 allows at most 7.75"'
    if not egress:
        return True, (f'{step} (MN R311.3.2: <= 7.75" for an exterior door other than '
                      "the egress door, swing or not)")
    if swings_over:
        return False, (f"{step}, and the egress door swings out over it; R311.3.1 allows "
                       '7.75" only where it does not, so the limit here is 1.5"')
    return True, f'{step}, the egress door clear of it (R311.3.1, <= 7.75" outside)'


#: How far a landing may stand ABOVE the threshold and still be the one it serves: a board
#: over a sill, not a step up. R311.3.1 itself bounds only the step down.
_MAX_STEP_UP_M = 0.05


def tilted_decks(ctx: CheckContext) -> dict:
    """Decks on tilted bearings, and falling pours, by tag. ``_landing_surfaces`` lists them at
    their datum and never merges them; a caller reads one where it stands (``deck_top_at``)."""
    from types import SimpleNamespace

    out = {f.tag: f for f in ctx.model.floors if f.deck_plane is not None}
    out.update({s.tag: SimpleNamespace(deck_top_at=s.top_at) for s in ctx.model.solids
                if s.lifts})
    return out


# How much of the 36" patch a surface must cover to be its landing. Not 1.0: the patch is
# projected from the wall *axis* offset by half the wall thickness, so its inner edge can
# clip a stoop authored to the finished face.
_LANDING_COVERAGE = 0.85


def _swings_over(opening: Any, patch: Any) -> bool:
    """Does the door leaf sweep over the landing R311.3.2 is measuring?

    ``swing_clearance`` is the resolved quarter-circle of the leaf in the plan frame and
    ``patch`` is the 36" landing rectangle outside the door, so the question is literally
    whether the two overlap — no second outward-sign convention to keep in step with
    ``_landing_patch``'s.

    The leaf always brushes the patch edge it is hinged on, so a bare ``intersects`` would
    answer True for every door in the house. The test is *area*, against a tenth of the
    sweep: a door swinging in clips the patch with a corner, a door swinging out puts most
    of its quarter-circle on it.

    No resolved sweep — a fixed leaf, a stand-in wall in a unit fixture — answers False.
    Absence of a sweep is not evidence of one over the landing.
    """
    from shapely.geometry import Polygon

    sweep = getattr(opening, "swing_clearance", None)
    if not sweep or len(sweep) < 3:
        return False
    leaf = Polygon(sweep)
    if not leaf.is_valid or leaf.area <= 1e-9:
        return False
    return bool(leaf.intersection(patch).area > leaf.area * 0.10)


# Two surfaces are one walking plane if their tops agree within this. One riser would be a
# step, not a landing, so the band is a construction tolerance: a deck board over a stoop, a
# threshold plate against a slab.
_LANDING_PLANE_TOL_M = inch(0.5).meters


def _landing_surfaces(ctx: CheckContext, *, union: bool = False):
    """(label, polygon, top_elevation_m) for every surface that can serve as a landing.

    With ``union=True`` the surfaces sharing one plane are merged too, because R311.3 asks
    for a *landing*, not for one authored element: a door onto a stoop that abuts a deck
    lands on the pair, and testing each alone fails a landing the house really has.
    Bucketed by top elevation, then ``resolve.overlay.union_all`` — fixed precision, never a
    bare ``unary_union`` (the published app's GEOS 3.12 throws where 3.13 does not). A
    multipart union stays split, so two islands with a gap are never one surface, and **the
    LOWEST top governs** a merged entry: the step down a person takes is the honest one.
    Individuals are kept alongside, so a merge can only add a candidate.
    """
    from shapely.geometry import Polygon

    out = []
    for surface in getattr(ctx.plan.project.site, "impervious_surfaces", ()):
        verts = [p.xy_m for p in surface.outline]
        if len(verts) >= 3:
            # The near edge is the one against the building, which is the edge a door lands
            # on; the far edge is lower by the 2% fall R401.3 requires of it.
            out.append((f"'{surface.label}'", Polygon(verts), surface.near_elevation.meters))
    for solid in ctx.model.solids:
        if in_slab_family(solid.category) and len(solid.outline) >= 3:
            out.append((solid.tag, Polygon(floor_outline(ctx.model, solid)), solid.z1_m))
    for floor in ctx.model.floors:
        if floor.deck_outline and len(floor.deck_outline) >= 3:
            out.append((floor.tag, Polygon(floor.deck_outline), floor.deck_z1_m))
    for stair in ctx.model.stairs:
        for member in stair.members:
            if member.category == "landing" and member.plan_outline:
                ring = list(member.plan_outline)
                if len(ring) >= 3:
                    out.append((f"{stair.tag}/{member.child_key}", Polygon(ring), member.z1_m))
    out = [(name, poly, top) for name, poly, top in out
           if poly.is_valid and poly.area > 1e-9]
    tilted = tilted_decks(ctx)
    flat = [item for item in out if item[0] not in tilted]
    return (out + _merged_landing_surfaces(flat)) if union else out


def _merged_landing_surfaces(surfaces):
    """Merge coplanar landing surfaces into one entry per contiguous piece."""
    from typehaus.resolve.overlay import union_all

    merged = []
    for bucket in _plane_buckets(surfaces):
        if len(bucket) < 2:
            continue
        shape = union_all([poly for _n, poly, _t in bucket])
        parts = list(getattr(shape, "geoms", [shape]))
        for part in parts:
            if not part.is_valid or part.area <= 1e-9:
                continue
            members = sorted({name for name, poly, _t in bucket
                              if poly.intersection(part).area > 1e-9})
            if len(members) < 2:
                continue  # a lone surface's own piece; it is already in the list
            tops = [top for name, poly, top in bucket
                    if poly.intersection(part).area > 1e-9]
            merged.append((" + ".join(members), part, min(tops)))
    return merged


def _plane_buckets(surfaces):
    """Group surfaces whose tops agree within ``_LANDING_PLANE_TOL_M``.

    Greedy from the lowest, comparing against the bucket's own seed rather than its last
    member, so a long ramp of near-coplanar surfaces cannot chain its way into one plane.
    """
    buckets: list[list] = []
    for surface in sorted(surfaces, key=lambda item: item[2]):
        if buckets and surface[2] - buckets[-1][0][2] <= _LANDING_PLANE_TOL_M + 1e-9:
            buckets[-1].append(surface)
        else:
            buckets.append([surface])
    return buckets


def _landing_patch(ctx: CheckContext, wall, opening, rooms_by_storey):
    """The 36"-deep rectangle outside the door, in the plan frame."""
    from shapely.geometry import Point, Polygon

    (sx, sy), (ux, uy), (nx, ny), run = wall_frame(wall)
    if run <= 1e-9:
        return None
    cx = sx + ux * opening.center_along_m
    cy = sy + uy * opening.center_along_m
    # Outward is whichever side has no room on it. Both sides roomless (a garden wall) or
    # both occupied cannot happen for a door the type calls exterior, but if it does, the
    # positive normal is as good a guess as any and the coverage test still decides.
    reach = wall.thickness_m / 2.0 + 0.15
    rooms = rooms_by_storey.get(wall.storey, ())
    sign = 1.0
    if any(poly.covers(Point(cx + nx * reach, cy + ny * reach)) for _r, poly in rooms):
        sign = -1.0
    half = max(opening.width_m, 0.1) / 2.0
    depth = _MIN_LANDING_DEPTH.meters
    face = sign * wall.thickness_m / 2.0
    assembly = getattr(opening, "doorway", None)
    placement = assembly.exterior_placement if assembly else None
    if placement and placement.specification.exterior_opening_ref:
        from typehaus.resolve.exterior_door_boundary import exterior_door_boundary

        face, sign = exterior_door_boundary(ctx.model, wall, opening, placement.specification)
    base_x = cx + nx * face
    base_y = cy + ny * face
    corners = [
        (base_x - ux * half, base_y - uy * half),
        (base_x + ux * half, base_y + uy * half),
        (base_x + ux * half + nx * sign * depth, base_y + uy * half + ny * sign * depth),
        (base_x - ux * half + nx * sign * depth, base_y - uy * half + ny * sign * depth),
    ]
    patch = Polygon(corners)
    return patch if patch.is_valid and patch.area > 1e-9 else None


def _required_escape_openings(ctx: CheckContext) -> list:
    """The openings this house *relies on* to satisfy R310.1 — nothing wider.

    R310.2.3's subject is "the escape opening", and R310.1 says which openings those are:
    the one serving each sleeping room, and the one serving a basement holding habitable
    space. Screening every opening in the model on the R310.2.1 dimensions instead reads the
    rule backwards — a 5'-wide arch in a freestanding garden wall and a segmental arch in a
    brick veneer both clear 5.7 sf, and neither is anybody's way out of a bedroom.
    """
    credited: list = []
    seen: set[str] = set()
    for room in ctx.plan.all_elements():
        if room.element_kind != "Room" or room.occupancy not in SLEEPING_OCCUPANCIES:
            continue
        resolved_room = next((item for item in ctx.model.rooms if item.tag == room.tag), None)
        # Same `exterior_only=True` as `egress_windows` above, and it has to be: this list is
        # "the openings R310.1 makes this house depend on", so a window the escape rule cannot
        # credit is not one R310.2.3 should be sizing a well for either.
        for opening in _room_windows(ctx, resolved_room, Point, Polygon, exterior_only=True):
            meets = _meets_r310_2_1(opening, grade_floor=False,
                                    window_type=_window_type(ctx, opening))
            if meets and opening.tag not in seen:
                seen.add(opening.tag)
                credited.append(opening)
                break
    rooms_by_storey = _rooms_by_storey(ctx)
    for storey in ctx.plan.storeys:
        if _storey_is_below_grade(ctx, storey) is not True:
            continue
        if basement_rooms_needing_escape(ctx, storey) == []:
            continue
        for opening in ctx.model.openings:
            wall = ctx.model.wall(opening.host_wall)
            if wall is None or wall.storey != storey.tag:
                continue
            if not _wall_is_exterior(ctx, wall, rooms_by_storey):
                continue
            if opening.is_door or _meets_r310_2_1(
                    opening, grade_floor=True, window_type=_window_type(ctx, opening),
                    floor_offset_m=wall.base_ref_z_m - storey.elevation.meters):
                if opening.tag not in seen:
                    seen.add(opening.tag)
                    credited.append(opening)
                break
    return credited
