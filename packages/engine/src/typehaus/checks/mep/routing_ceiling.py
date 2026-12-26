"""``mep.run_in_finished_volume`` — a run hanging in a room somebody lives in.

``mep.run_over_void`` asks whether there is anything to strap a run to.
``mep.run_through_opening`` asks what it goes through. Neither asks the question a person
standing in the room asks, which is whether the pipe is *in the room*, and
``run_route_efficiency``'s docstring used to say why: "the model has no per-room ceiling
plane". It has had one since the ceiling work — :class:`~typehaus.resolve.model.ResolvedCeiling`
— and this check is what that record makes writable.

Named for the predicate rather than "below the ceiling", because the same predicate covers a
riser standing in the middle of a room, which no ceiling comparison would catch.

**Three things decide real findings from arithmetic here**, and all three were measured
rather than reasoned:

**The band has a floor, and it is the storey datum.** ``ResolvedCeiling`` carries no floor
plane. Without a lower edge a basement main is graded against every room stacked above it
and the naive count on catlin is 435 rows; with it, 66. The storey base is the honest edge —
below it the run is in some other storey's business.

**Depth is the severity, not length.** Ranking by crossing length puts the long shallow runs
on top; ranking by intrusion puts the real defects there. ``PR-B-KITCH-DRAIN`` hangs 9.9"
below the gym's ceiling for 9.1 ft and 6.7" below the theater's for 14.5 ft — genuinely bad,
and still not the worst. ``PR-A-STUBATH-DRAIN``'s dog-leg (fixed before this check landed;
``test_run_in_finished_volume`` puts it back) dived through **the suite bath's entire
107 1/2" of height**. The message leads with the depth, and the depth is clamped to the
room: a pipe whose bottom is under the storey datum is on its way through the floor, and
"116 inches below the ceiling" of a 107-inch room is not a number anybody can use.

**The clip is three-dimensional.** The plan piece inside the room is projected back onto the
segment's own parameter and intersected with the interval where the pipe's *surface* is
actually in the air — the same lesson
:func:`~typehaus.checks.mep.routing_geometry.crossing_band` records for openings. Without
it, a segment that merely passes overhead at one end reads as being in the room for its
whole length.

**The attic is graded against the roof.** A ``FollowRoof`` room has no flat plane, so its
ceiling is the roof structure's underside less the lining
(:mod:`~typehaus.resolve.sloped_ceiling`), cut at the ridge,
and only where that finished ceiling clears R304.3's 5'-0" over the floor. A run
under a lower rake is not graded but NAMED in an UNKNOWN: with no knee wall the eave is
still finished room, and only an unmodeled box would hide it — unless the room declares
``exposed_services``, whose PASS then names it. A room whose roof cannot be resolved is
named in an UNKNOWN too.

**The terminal grace is capped at ``terminal_grace_in`` of plan length** (#94a): it once
excused ``PR-A-STUBATH-VENT``'s 6'-4" across the bath whole. Casework a countertop sits on is
cover for a pipe. The fixture's trim is the bounded version: legs from a pipe
run's end inside a served fixture's footprint and under its top (an open sink's trap and
drop) are its connection, not transit.

**A room may answer this in words.** Boxing a run out with a ``Soffit`` was the only
authored answer until 2026-09-13, which made a soffit the engine's idea of a ceiling
rather than the owner's: three of catlin's existed for no other reason, and all three were
retired the same week once their rooms could say it instead. ``Room.exposed_services``
is the other answer — a sentence saying the room's ceiling is deliberately open — and it is
positive evidence, not a suppression: the PASS quotes it back, so the report carries the
decision instead of a silence. It retires the ceiling comparison for that room and **only**
that comparison; every run crossing it is measured again against
``MepPreferences.exposed_service_headroom_ft``, because nothing else in the engine asks
whether somebody walks into the pipe (``code.R305_ceiling_height`` measures the structure
overhead and has never seen a run).

**Nothing runs IN the board** (:mod:`.routing_board`): neither test above sees a run
buried in the lining's own thickness, so a third pass grades it in every flat-ceilinged
room, declared or not.

**Known soft spot.** The wall exemption asks only whether the run is inside a wall's plan
footprint and z band — see
:func:`~typehaus.checks.mep.routing_geometry.wall_cover`. A 12" cast foundation wall
satisfies that and cannot host a 2" drain. ``mep.wet_wall_occupancy`` and
``mep.sleeve_coverage`` own that question, which is the right division of labour and exactly
why a reroute must not "fix" a crossing by hugging a concrete wall.
"""

from __future__ import annotations

from typehaus.checks._authoring import defect, passed, unknown
from typehaus.checks.mep._format import plan_point
from typehaus.checks.mep.routing_air import RoomAir, Row
from typehaus.checks.mep.routing_geometry import run_polylines
from typehaus.checks.mep.run_moves import (
    Track,
    clear_by,
    elevation,
    leg_name,
    moves_text,
    with_moves,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result


@check(Tier.ADVISORY, "mep.run_in_finished_volume")
def run_in_finished_volume(ctx: CheckContext) -> list[Finding]:
    """A pipe, duct or raceway may not hang in the open air of a finished room.

    ADVISORY: no IRC section says a duct may not cross a living room, and there is no
    citation to hang a ``PermitItemSpec`` on. It is the buildability twin of
    ``mep.run_over_void``, and ``CheckReport.counts()`` counts a FAIL regardless of
    severity, so it holds a clean house to the same standard a code check would.

    A room whose ``Room.exposed_services`` states a reason is not graded against its
    ceiling plane at all — its ceiling is authored as deliberately open — but every run
    crossing it is still held to the headroom line. See the module note.

    A room is finished unless its occupancy is in
    :data:`~typehaus.model.enums.EXPOSED_SERVICE_OCCUPANCIES` — a mechanical room's ceiling
    is a service plane and pipe hangs there by design — unless ``Room.closed_to_services``
    says why this one is not (a walk-in closet somebody dresses in). Everything else is
    graded, hallways and stairwells included: those are the rooms people look *up* in.
    """
    cid = "mep.run_in_finished_volume"
    rules = ctx.preferences.mep
    runs = run_polylines(ctx)
    if not runs:
        return [unknown(cid, "no pipe, duct or conduit run is modeled, so there is no "
                             "route to grade", ())]
    if not ctx.model.ceilings:
        return [unknown(cid, f"{len(runs)} runs: this model resolves no ceiling plane, so "
                             "there is nothing to say a room's air ends at", ())]

    air = RoomAir(ctx)
    hangs = air.hangs(runs)
    graded, follow_roof, declared = air.graded, air.follow_roof, air.declared
    crossings, eave_seen, ungraded = hangs.crossings, hangs.eave_seen, hangs.ungraded
    tracks = {tag: Track(kind, tag, tuple(path), tuple(z)) for kind, tag, path, z in runs}

    def deepest(tag: str, leg: int, point: tuple[float, float]) -> str:
        return f". Its deepest place is on {leg_name(ctx, tag, leg)} at {plan_point(point)}"

    def heights(tag: str, row: Row) -> str:
        """The centreline at the deepest place, and the one that would pass there."""
        needs = ("" if row.needs_m is None else
                 f"; it would pass there at {elevation(ctx, tag, row.needs_m)} or higher")
        return f", centreline at {elevation(ctx, tag, row.z_m)}{needs}"

    def out_of(tag: str, room: str, leg: int) -> str:
        track = tracks[tag]
        moves = clear_by(ctx, track, leg,
                         lambda t: not air.fails([(t.kind, t.tag, t.path, t.z)], room))
        return moves_text(ctx, moves, f"clear {room}", [track])

    out: list[Finding] = []
    for (tag, room), row in sorted(hangs.worst.items()):
        if air.hidden(row):
            continue
        place = deepest(tag, row.leg, row.point) + heights(tag, row)
        out.append(defect(
            cid,
            f"run {tag} hangs {row.intrusion_in:.1f}\" below {room}'s finished ceiling for "
            f"{row.exposure_ft:.2f} ft — that is inside the room, not above it{place}",
            (tag, room),
            fix=with_moves(
                out_of(tag, room, row.leg),
                "reroute it out of the room, take it into a wall, author a Soffit that "
                "boxes it out. Dropping the room's whole ceiling to hide one corridor is "
                "not the same fix: clear height is read by lighting, code.R305 and the "
                "takeoff. If the ceiling is meant to be open, say so on the Room: "
                "`exposed_services=\"<why>\"` is an answer this check reads and quotes")))

    from typehaus.checks.mep.routing_board import board_rows

    for (tag, room), (length_ft, depth_in, board, leg, point) in sorted(
            board_rows(ctx, runs, air.vertical_radii, rules.min_ceiling_exposure_ft).items()):
        out.append(defect(
            cid,
            f"run {tag} lies {depth_in:.2f}\" into {room}'s ceiling board ({board}) "
            f"for {length_ft:.2f} ft — a run goes above the board or below it, never in it"
            f"{deepest(tag, leg, point)}",
            (tag, room),
            fix=with_moves(
                out_of(tag, room, leg),
                "lift it into the bay above the board or drop it clear below the face; an "
                "exposed_services room still hangs its runs below the board")))

    head_label = _feet_inches(rules.exposed_service_headroom_ft)
    for (tag, room), row in sorted(hangs.low.items()):
        if row.exposure_ft < rules.min_ceiling_exposure_ft:
            continue
        place = deepest(tag, row.leg, row.point) + heights(tag, row)
        out.append(defect(
            cid,
            f"run {tag} hangs {row.intrusion_in:.1f}\" below the {head_label} headroom line "
            f"in {room} for {row.exposure_ft:.2f} ft — {room}'s services are deliberately "
            "exposed, but this one is in the way of somebody's head, which is a different "
            f"question{place}",
            (tag, room),
            fix=with_moves(
                out_of(tag, room, row.leg),
                "lift it, reroute it, or box THIS run out. Declaring the ceiling open is "
                "not an answer to head height: code.R305_ceiling_height measures the "
                "structure overhead and never sees a run")))

    for room in sorted(declared):
        if room in follow_roof:
            continue
        if not any(ceiling.room_ref == room for ceiling, *_ in graded):
            out.append(unknown(
                cid,
                f"{room} declares its services deliberately exposed (\"{declared[room]}\") "
                "but resolves no finished ceiling plane here, so the declaration grades "
                "nothing and no run was measured against it",
                (room,)))
            continue
        if any(key[1] == room and row.exposure_ft >= rules.min_ceiling_exposure_ft
               for key, row in hangs.low.items()):
            continue  # reported above; a row under the threshold does not void the PASS
        seen = crossings[room]
        # An empty set is not a quiet pass: it says the declaration is not what is carrying
        # this room today — a Soffit or a wall still covers everything crossing it — and a
        # reader deciding whether that box can go needs to be told which of the two answered.
        evidence = (f"so the {len(seen)} run(s) under its ceiling are the design, not a "
                    "defect "
                    f"({', '.join(sorted(seen))}), and each still clears the {head_label} "
                    "headroom line"
                    if seen else
                    "though nothing currently hangs in its open air: a Soffit or a wall "
                    "still covers every run that crosses it")
        if eave_seen[room]:
            evidence += (f"; in its eave, under 5'-0\" of head, "
                         f"{', '.join(sorted(eave_seen[room]))} lie open by the same choice")
        out.append(passed(
            cid, f"{room}: services are deliberately exposed — \"{declared[room]}\" — "
                 + evidence,
            (room,) + tuple(sorted(seen | eave_seen[room]))))

    if not any(finding.result is Result.FAIL for finding in out):
        planes = len({id(entry[0]) for entry in graded})
        out.append(passed(cid, f"{len(runs)} runs against {planes} finished ceiling "
                               "plane(s): none hangs in a room's air", ()))
    if follow_roof:
        out.append(unknown(
            cid,
            f"{len(follow_roof)} room(s) follow a roof that does not resolve (Room.ceiling is "
            "FollowRoof, so there is no plane to compare a run against) and are "
            f"NOT graded: {', '.join(sorted(follow_roof))}",
            tuple(sorted(follow_roof))))
    in_eaves = sorted(key for key, row in hangs.eaves.items() if not air.hidden(row))
    if in_eaves:
        out.append(unknown(
            cid,
            f"{len(in_eaves)} run(s) lie in a finished room's eave, under less than R304.3's "
            "5'-0\" of head, which is not graded (a boxed eave chase is not modeled, and an "
            f"open one is still in the room): {', '.join(f'{t} in {r}' for t, r in in_eaves)}",
            tuple(sorted({part for key in in_eaves for part in key}))))
    if ungraded:
        out.append(unknown(cid, f"{len(ungraded)} run(s) carry no resolved elevations and "
                                f"are not graded: {', '.join(sorted(ungraded)[:6])}",
                           tuple(sorted(ungraded))))
    return out


def _feet_inches(feet: float) -> str:
    """``6.667`` -> ``6'-8"``. The headroom line is a dimension and reads as one."""
    total = round(feet * 12)
    return f"{total // 12}'-{total % 12}\""
