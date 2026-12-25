"""Nothing the occupant's space contains may stand above the roof structure over it.

Every other relationship between an element and the roof is owned somewhere: a bearing
wall's top by ``resolve/roof_geometry.apply_to_roof_wall_tops``, the cladding lap by
``resolve/envelope``, member-against-member by ``checks/structural/interference``. The gap
this closes is the one nobody owned — an element authored with an explicit elevation, under
a roof that later moved. A pitch change can drop the clear height at an eave from feet to
inches; nothing previously graded a railing, duct, pipe or vent against the roof plane it
sits under, so ``haus check`` could report 0 FAIL while only the 3D view showed an element
poking through the roof.

**Subject.** An allowlist, keyed to the rule's own sentence rather than to a denylist of
whatever exists today (the lesson ``code.R305_ceiling_height`` drew): the things that hang
in occupied air and are authored at an elevation of their own — MEP distribution and
terminals, and guards. Deliberately *not* in scope, each because something else owns it:

* structure and envelope — a ``ToRoof`` wall is *supposed* to rise into the roof plane, and
  ``interference`` grades framing against framing;
* roof trim and roof-mounted parts (fascia, gutter, snow guard, seam clamp) — they live on
  the roof by definition, and so does a vent riser's termination leg straight up through it
  (a ``VentRun`` with no ``wall_ref``);
* anything below the storey the roof covers, anything outside the roof's plan footprint,
  and anything wholly above the roof's ridge — it passes over that roof, not under it.

**Measure.** The roof's *structural* underside at the element's own plan position
(``roof_underside_at``) — what a wall below must reach, not the exterior plane. The finish
ceiling hangs below that, so this is the generous end: an element that fails here fails by
more than it says, never by less.
"""

from __future__ import annotations

from typehaus.checks._authoring import none_found
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result, Severity
from typehaus.quantities import M_PER_IN
from typehaus.resolve.roof_geometry import roof_underside_at

_CHECK_ID = "integrity.element_above_roof"
#: What calls for a rail or a run, or is one: drawn with no solid, it is a gap and not an absence.
_NEEDS_RUNS = frozenset({"Stair", "Fixture", "Appliance", "Equipment", "Railing", "DuctRun",
                         "PipeRun", "ConduitRun"})

#: Solid categories in the rule's subject. Prefixes cover the duct/pipe/conduit families,
#: whose category carries the system (``pipe_water_hot``, ``duct_return``) and would
#: otherwise have to be enumerated system by system and re-enumerated on every new one.
_SUBJECT_PREFIXES = ("duct_", "conduit_")
_SUBJECT_CATEGORIES = frozenset({
    "railing", "railing_infill",          # R312.1 guards and their infill
    "pipe_drain", "pipe_vent",            # DWV
    "pipe_sump_discharge",                # a pump's pressure line
    "pipe_refrigerant",                   # a lineset
    "pipe_flue", "pipe_combustion_air",   # a burner's pipes
    "pipe_water_cold", "pipe_water_hot",  # supply
    "vent",                               # vent risers and terminations
    "backflow_preventer", "shutoff", "main_shutoff", "vacuum_breaker",
    "water_hammer_arrestor",              # in-line plumbing devices
})

#: Buried and in-slab families share the plumbing prefixes but are never in occupied air.
# duct_support: the hanger's top is its member's, graded as framing; the solid has no link to
# its record (resolve/duct_supports), so the whole category is excluded rather than narrowed.
_NEVER_IN_AIR = frozenset({"drain_tile", "drywell", "sump", "pipe_sleeve",
                           "leader_extension", "rain_garden_media", "rain_garden_stone",
                           "area_drain", "area_drain_riser", "planting_soil",
                           "planting_fill", "sub_slab", "duct_support"})

#: The roof's structural underside is where a *wall* stops. A duct strapped tight to the
#: underside, or a guard scribed to it, reads a hair over on rounding alone. One inch is
#: below anything a trade could act on and well under the smallest real error seen (4 3/4").
_TOLERANCE_M = 1.0 * M_PER_IN


def _top_probes(solid) -> list[tuple[float, float, float]]:
    """``(x, y, top_z)`` probes for one solid — each plan point paired with ITS OWN top.

    The solid's ``z1_m`` alone will not do. A swept run's z lives on the sweep path, and a
    raked one climbs: catlin's ``RL-A-HANDRAIL`` rises 9'-2" as it follows the flight west,
    so its high end stands under the ridge while its low end stands under the eave. Grading
    the whole solid's maximum against the underside at every plan point condemns it for
    being tall where the roof is tall — which is the shape of a false positive, and a check
    that cries wolf about a correct handrail is worse than no check.

    So a swept solid is probed vertex by vertex, each against the roof over that vertex,
    with the sweep profile's own half-height added back on. Only an extruded solid — one
    top plane over one outline — is probed at its ``z1_m``.
    """
    sweep = getattr(solid, "sweep", None)
    path = getattr(sweep, "path", None) if sweep is not None else None
    if path is None and isinstance(sweep, dict):
        path = sweep.get("path")
    if path:
        profile = getattr(sweep, "profile", None)
        if profile is None and isinstance(sweep, dict):
            profile = sweep.get("profile")
        half = max((abs(pt[1]) for pt in (profile or ())), default=0.0)
        return [(pt[0], pt[1], pt[2] + half) for pt in path]
    top = solid.z1_m
    if top is None:
        return []
    return [(pt[0], pt[1], top) for pt in (solid.outline or ())]


def _through_roof_terminations(ctx: CheckContext) -> frozenset[str]:
    """Uids of vent risers with no ``wall_ref``: their termination leg rises through the roof."""
    from typehaus.model.mep import VentRun

    return frozenset(e.uid for e in ctx.plan.all_elements()
                     if isinstance(e, VentRun) and e.wall_ref is None)


def _is_through_term(solid, through: frozenset[str]) -> bool:
    """The termination leg of a through-roof riser, owned by uid (``RISER_LEGS``)."""
    from typehaus.resolve.ownership import parent_uid
    from typehaus.resolve.vent_termination import RISER_LEGS

    uid = solid.uid or ""
    return parent_uid(uid) in through and uid.endswith(f"-{RISER_LEGS[-1][0]}")


def _bearing_boxes(ctx: CheckContext) -> list:
    """``(roof, (minx, miny, maxx, maxy))`` for every roof with a bearing footprint."""
    from typehaus.resolve.roof_geometry import roof_bearing_footprint

    out = []
    for roof in ctx.model.roofs:
        footprint = roof_bearing_footprint(ctx.model, roof)
        if footprint is None:
            continue
        xs = [corner[0] for corner in footprint]
        ys = [corner[1] for corner in footprint]
        out.append((roof, (min(xs), min(ys), max(xs), max(ys))))
    return out


def _lowest_roof_over(ctx: CheckContext, point: tuple[float, float], boxes: list,
                      bottom_z: float = float("-inf")):
    """The lowest roof structure over a plan point, as ``(roof, underside_z)``, or
    ``(None, hole_roof)`` when the point sits in a hole whose covering roof is absent.

    A roof whose ridge is BELOW the element's own bottom is not over it: the element passes
    above that roof (a house vent outlet over a canopy on the next structure), and only a
    roof it could come up against is in the question.

    Bearing footprint rather than ``ResolvedRoof.footprint``: the latter is expanded by the
    overhang and the cladding lap, so it reaches past the wall to ground a duct has every
    right to stand over. Where more than one roof covers a point — a wing tucked under a
    main run — the *lowest* one is the binding constraint, because that is the one an
    element standing there would come up against first.
    """
    best = None
    holed = None
    for roof, (minx, miny, maxx, maxy) in boxes:
        if not (minx <= point[0] <= maxx and miny <= point[1] <= maxy):
            continue
        if roof.ridge_z_m <= bottom_z:
            continue
        if _in_hole(roof, point):
            holed = roof.tag
            continue
        underside = roof_underside_at(ctx.model, roof, point)
        if best is None or underside < best[1]:
            best = (roof, underside)
    if best is None and holed is not None:
        # The hole's own roof (a dormer's) can reach past its bearing box to the valley.
        cover = [r for r in ctx.model.roofs if r.tag != holed and r.ridge_z_m > bottom_z
                 and _covers(r.footprint, point)]
        if not cover:
            return None, holed
        best = min(((r, roof_underside_at(ctx.model, r, point)) for r in cover),
                   key=lambda pair: pair[1])
    return best, None


def _covers(ring, point: tuple[float, float]) -> bool:
    from shapely.geometry import Point, Polygon

    return len(ring) >= 3 and Polygon(ring).covers(Point(point))


def _in_hole(roof, point: tuple[float, float]) -> bool:
    """Whether the point lies in a hole cut through the roof (a dormer's): the dormer's own
    roof, not this one, is over it."""
    from shapely.geometry import Point, Polygon

    probe = Point(point)
    return any(Polygon(ring).covers(probe) for plane in roof.planes
               for ring in getattr(plane, "holes", ()) if len(ring) >= 3)


@check(Tier.INTEGRITY, _CHECK_ID)
def element_above_roof(ctx: CheckContext) -> list[Finding]:
    roofs = list(ctx.model.roofs)
    if not roofs:
        return [Finding(
            severity=Severity.WARN, result=Result.UNKNOWN, check_id=_CHECK_ID,
            message="UNKNOWN — no roof resolves, so there is no plane to grade against",
            element_tags=(),
        )]

    graded = 0
    through = _through_roof_terminations(ctx)
    boxes = _bearing_boxes(ctx)  # per roof, not per probe: ~2,300 probes on catlin
    worst: dict[str, tuple[float, float, float, str]] = {}
    holed: dict[str, str] = {}  # tag -> the roof whose hole it stands in, uncovered
    for solid in ctx.model.solids:
        category = solid.category or ""
        if category in _NEVER_IN_AIR:
            continue
        if not (category in _SUBJECT_CATEGORIES
                or any(category.startswith(p) for p in _SUBJECT_PREFIXES)):
            continue
        tag = solid.tag or solid.uid or category
        if _is_through_term(solid, through):
            continue  # built to pass the roof; its 12" over it is mep.vent_termination_height's
        probes = _top_probes(solid)
        if not probes:
            continue
        graded += 1
        for x, y, top in probes:
            point = (x, y)
            over_roof, hole_roof = _lowest_roof_over(ctx, point, boxes, solid.z0_m)
            if over_roof is None:
                if hole_roof is not None:
                    holed.setdefault(tag, hole_roof)
                continue
            roof, underside = over_roof
            over = top - underside
            if over > _TOLERANCE_M and over > worst.get(tag, (0.0,))[0]:
                worst[tag] = (over, top, underside, roof.tag)

    if not graded:
        calls = any(e.element_kind in _NEEDS_RUNS for e in ctx.plan.all_elements())
        return [none_found(
            _CHECK_ID, not calls and ctx.model.walls,
            "no railing, duct, pipe or vent solid resolves, so there is nothing in this "
            "rule's subject to grade",
            "no stair, fixture, appliance or equipment is drawn, and no railing, duct, "
            "pipe or vent: nothing stands to pass the roof")]

    findings: list[Finding] = []
    if holed:
        findings.append(Finding(
            severity=Severity.WARN, result=Result.UNKNOWN, check_id=_CHECK_ID,
            message=(f"UNKNOWN — {', '.join(sorted(holed))} stand under a dormer hole whose "
                     "dormer roof does not resolve, so nothing over them is graded"),
            element_tags=tuple(sorted(holed)),
        ))
    if not worst and not holed:
        return [Finding(
            severity=Severity.WARN, result=Result.PASS, check_id=_CHECK_ID,
            message=(f"every one of {graded} railing/duct/pipe/vent solids stands under the "
                     f"roof structure above it"),
            element_tags=(),
        )]

    for tag, (over, top, underside, roof_tag) in sorted(
            worst.items(), key=lambda kv: -kv[1][0]):
        findings.append(Finding(
            severity=Severity.ERROR, result=Result.FAIL, check_id=_CHECK_ID,
            message=(f"{tag} tops out at {top / .3048:.2f}', "
                     f"{over / M_PER_IN:.1f}\" above {roof_tag}'s underside "
                     f"({underside / .3048:.2f}') over it"),
            element_tags=(tag,),
            fix_hint=("lower the element, or move it in plan to where the roof is high "
                      "enough — the underside is the roof structure's, so the finished "
                      "ceiling is lower still"),
        ))
    return findings
