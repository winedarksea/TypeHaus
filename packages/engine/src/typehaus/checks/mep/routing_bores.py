"""``mep.run_through_stud``/``_plate``/``_header`` — what the trades cut out of a wall.

IRC R602.6 and R602.6.1 have been on the Minnesota profile's **not-covered** list since the
profile was written, which was honest and is no longer necessary. A run drawn through a wall
is a bore somebody drills, and until now nothing said whether the hole was legal — while
``mep.wet_wall_occupancy`` cheerfully priced a run's travel *along* a wall by the number of
studs it would go through.

The rules themselves are :mod:`typehaus.resolve.mep_bores`, stated once where the router can
reach them too: a check that graded a different limit from the one the search aims at would
make the loop impossible to close.

**The actual stud positions, never "the wall is empty".** ``ResolvedWall.members`` carries
each stud's own plan point and its orientation, so a staggered wall — whose studs alternate
between two rows — is graded against the studs that resolved rather than against a spacing.
That is the case the reviewer's framing policy calls out by name.

**One finding per (run, wall), naming the worst cut.** A 2" branch travelling twelve feet
down a wet wall bores nine studs; nine findings would bury the one that matters, and the
count is in the message.

**A header is collected and honestly ungraded.** ``mep.run_through_header`` exists because
the member list left headers out, so a run over a door met nothing at all and the report was
silent about the one member carrying an opening's whole load. No IRC table publishes a bore
limit for a header, so the verdict is UNKNOWN with the numbers — except a penetration as deep
as the member, which is the header's removal and needs no table to fail.

``Tier.STRUCTURAL`` and no ``PermitItemSpec``: the same footing as
``mep.run_member_crossing``. ``CheckReport.counts()`` counts any ``Result.FAIL`` regardless
of severity.

``houses/catlin/notes/framing_bore_limits.md`` is the hand-worked oracle.
"""

from __future__ import annotations

import re
from typing import Any

from typehaus.checks._authoring import failed as _fail
from typehaus.checks._authoring import not_applicable as _na
from typehaus.checks._authoring import passed as _pass
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.mep._format import plan_point
from typehaus.checks.mep.routing_bore_scope import bearing_wall_tags as bearing_wall_tags
from typehaus.checks.mep.run_moves import (
    Track,
    clear_by,
    elevation,
    leg_name,
    moves_text,
    with_moves,
)
from typehaus.checks.mep.wall_field import STUD_CATEGORIES, is_top_plate, wall_field
from typehaus.checks.mep.wall_field import plate_ties as plate_ties
from typehaus.checks.registry import CheckContext, Tier, check, shared
from typehaus.findings import Finding

_STUD = "mep.run_through_stud"
_PLATE = "mep.run_through_plate"
_HEADER = "mep.run_through_header"
#: A header laid flat is one 2x (``flat 2xN nonbearing``); an on-edge header is ``N-2xM``.
_FLAT_PROFILE = re.compile(r"^2x\d+$")


def _crossings(ctx: CheckContext) -> list:
    """``(run tag, wall, [MemberCut])`` for every run that meets a wall's framing.

    Shared by the three bore checks for one check run (``registry.shared``); read-only.
    """
    from typehaus.resolve.mep_envelopes import run_polylines

    def build() -> list:
        field = wall_field(ctx)
        return [(tag, wall, [cut for _leg, cut in cuts])
                for _kind, tag, path, z in run_polylines(ctx.model)
                for wall, cuts in field.cuts(tag, path, z)]

    return shared(ctx, "routing_bores.crossings", build)


def _stud_planes(ctx: CheckContext) -> dict:
    """What stands IN or AGAINST each wall (``wall_cavity``), for one check run; read-only."""
    from typehaus.checks.mep.framing_envelope import legs

    return shared(ctx, "routing_bores.stud_planes",
                  lambda: wall_field(ctx).cavity.verdicts(legs(ctx.model)))


def _clearing(ctx: CheckContext, tag: str, wall_tag: str, part: str,
              cut: Any = None, leg: int = 0) -> tuple[str, str]:
    """``(where it is, the moves)`` for a run that fails ``wall_tag``'s studs or top plate."""
    from typehaus.resolve.mep_envelopes import run_polylines

    field = wall_field(ctx)
    track = next(Track(kind, t, tuple(path), tuple(z))
                 for kind, t, path, z in run_polylines(ctx.model) if t == tag)
    where = leg_name(ctx, tag, leg)
    if cut is not None:
        leg = next(i for wall, cuts in field.cuts(tag, track.path, track.z)
                   if wall.tag == wall_tag for i, c in cuts if c == cut)
        where = (f"{leg_name(ctx, tag, leg)} at {plan_point(cut.station)}, centreline at "
                 f"{elevation(ctx, tag, cut.z_m)}")

    def failing(t: Track) -> set[int]:
        return {i for wall, what, i in field.faults(t.kind, t.tag, t.path, t.z)
                if (wall, what) == (wall_tag, part)}

    crossing = {leg}
    if part == "top plate":  # read whole: every leg that turns inside the plate has to clear
        now = failing(track)
        for step in (-1, 1):
            beside = leg + step
            while beside in now:
                crossing.add(beside)
                beside += step
    moves = clear_by(ctx, track, leg, lambda t: not crossing & failing(t))
    return where, moves_text(ctx, moves, f"clear {wall_tag}'s {part}", [track])


def _margin(verdict: Any) -> float:
    """What ranks two cuts: a size over its limit and an edge short of 5/8" on one scale."""
    return float("inf") if verdict.margin_in is None else verdict.margin_in


@check(Tier.STRUCTURAL, _STUD)
def run_through_stud(ctx: CheckContext) -> list[Finding]:
    """Every stud a run would have to bore, against IRC R602.6.

    A bore over the limit is a FAIL with the number; an **engineered** stud — an LVL post, a
    built-up column — is UNKNOWN, because it is cut to the fabricator's chart and no IRC
    table describes it. Reporting a confident PASS about one of those would be the worst of
    the three answers.

    **A notch is not proposed and an existing one is still graded.** This check reads the
    run's outside diameter and asks for a bore, which is what a trade drills; where the
    model authors a notch, ``mep_bores.stud_notch`` is the predicate and it is reached the
    same way.
    """
    field = wall_field(ctx)
    roles, lagging = field.roles, field.lagging
    # Per WALL first (``wall_cavity``): a run standing beside or too big for the cavity is
    # that, whichever studs it happens to clip; one standing between studs is still graded.
    cavity = dict(_stud_planes(ctx))  # a copy: entries are popped below
    out: list[Finding] = []
    seen = 0
    for tag, wall, cuts in _crossings(ctx):
        studs = [cut for cut in cuts if cut.category in STUD_CATEGORIES]
        standing = cavity.get((tag, wall.tag))
        if standing is not None and not standing.ok:
            continue  # reported below, once
        if not studs:
            continue
        cavity.pop((tag, wall.tag), None)
        seen += 1
        verdicts = [(cut, field.stud(wall.tag, cut)) for cut in studs]
        bad = [(cut, v) for cut, v in verdicts if v.ok is False]
        unsure = [(cut, v) for cut, v in verdicts if v.ok is None]
        lag = lagging.get(tag)
        where = (f"{tag} would bore {len(studs)} member(s) of {wall.tag} "
                 f"({roles.get(wall.tag, 'non-bearing')}"
                 f"{'; ' + lag[1] if lag else ''})")
        if bad:
            cut, verdict = min(bad, key=lambda item: _margin(item[1]))
            place, moves = _clearing(ctx, tag, wall.tag, "studs", cut)
            out.append(_fail(
                _STUD, f"{where}: the worst is {cut.member_key} — {verdict.basis}. That is "
                       f"{place}",
                (tag, wall.tag),
                fix=with_moves(moves, verdict.remedy or (
                    "take the run to a clear bay, or drop to a smaller "
                    "branch if its fixture-unit load allows one. Never a notch, and never "
                    "a reinforcement this engine added on its own"))))
        elif unsure:
            cut, verdict = unsure[0]
            out.append(_unknown(
                _STUD, f"{where}: {cut.member_key} is not graded — {verdict.basis}",
                (tag, wall.tag)))
        else:
            worst = min(verdicts, key=lambda item: _margin(item[1]))
            out.append(_pass(_STUD, f"{where}: the tightest is {worst[0].member_key} — "
                                    f"{worst[1].basis}", (tag, wall.tag)))
    for (tag, wall_tag), verdict in sorted(cavity.items()):
        seen += 1
        if verdict.ok:
            out.append(_pass(_STUD, verdict.message, (tag, wall_tag)))
            continue
        place, moves = _clearing(ctx, tag, wall_tag, "studs", leg=verdict.leg)
        out.append(_fail(_STUD, f"{verdict.message}. That is {place}", (tag, wall_tag),
                         fix=with_moves(moves, verdict.fix or "")))
    if not seen:
        return [_na(_STUD, "no run's leg meets a stud of any resolved wall, so nothing in "
                           "this model is bored through framing", ())]
    return out


def standing_beside(ctx: CheckContext) -> frozenset[tuple[str, str]]:
    """(run, wall) pairs whose run is not IN the wall but against it (``wall_cavity``)."""
    return frozenset(key for key, verdict in _stud_planes(ctx).items()
                     if verdict.kind == "beside")


@check(Tier.STRUCTURAL, _PLATE)
def run_through_plate(ctx: CheckContext) -> list[Finding]:
    """A top plate cut for a run, against IRC R602.6.1.

    **Over 50% is conditional, not illegal**, and saying so is the whole value of this
    check: a cut plate with a 16 ga tie across it is built every day. Since 2026-09-19 the
    model can say the tie is there — ``PlateTie`` — so the absence of one IS evidence of
    absence and the verdict is an honest FAIL naming what to author, rather than the
    permanent UNKNOWN that stood while the model had no vocabulary for a strap. The engine
    still never adds the strap itself: that is a structural detail a person draws.

    A penetration **as wide as the plate** is not a plate cut at all — it interrupts the
    plate, which is a framed opening with a header over it. Those are UNKNOWN here and are
    graded, as far as anything grades them, by ``mep.run_through_header``. So is a run laid
    across the plate through its whole thickness: the plate is severed whatever the width.
    The cut is each ply's whole crossing, not one leg's (``resolve/mep_plate_loss``).
    """
    field = wall_field(ctx)
    beside = standing_beside(ctx)
    out: list[Finding] = []
    seen = 0
    for tag, wall, cuts in _crossings(ctx):
        if (tag, wall.tag) in beside:
            continue  # not in the wall at all: ``mep.run_through_stud`` says so, once
        plates = [cut for cut in cuts if is_top_plate(cut)]
        if not plates:
            continue
        seen += 1
        verdicts = [(cut, field.plate(tag, wall.tag, cut)) for cut in plates]
        bad = [(cut, v) for cut, v in verdicts if v.ok is False]
        unsure = [(cut, v) for cut, v in verdicts if v.ok is None]
        where = f"{tag} passes through {len(plates)} top plate(s) of {wall.tag}"
        if bad:
            cut, verdict = bad[0]
            place, moves = _clearing(ctx, tag, wall.tag, "top plate", cut)
            out.append(_fail(
                _PLATE, f"{where}: {cut.member_key} — {verdict.basis}. That is {place}",
                (tag, wall.tag),
                fix=(f"{verdict.remedy}: PlateTie(uid=\"\", tag=\"PTIE-{wall.tag}\", "
                     f"wall=\"{wall.tag}\", product=\"Simpson PSPN516Z\") — or take the run "
                     f"where the plate is not cut past half its width. {moves}").strip()))
        elif unsure:
            cut, verdict = unsure[0]
            out.append(_unknown(_PLATE, f"{where}: {cut.member_key} is not graded — "
                                        f"{verdict.basis}", (tag, wall.tag)))
        else:
            cut, verdict = verdicts[0]
            out.append(_pass(_PLATE, f"{where}: {verdict.basis}", (tag, wall.tag)))
    if not seen:
        return [_na(_PLATE, "no run passes through a top plate of any resolved wall", ())]
    return out


def _hole_charts(ctx: CheckContext) -> dict[str, object]:
    """``{opening tag: PublishedHole}`` — the maker's chart, where the house quoted one.

    The Door instance's own row wins over its DoorType's, the ``header_spec`` precedence
    exactly; a ``RoughOpening`` carries its own and has no type to fall back to.
    """
    from typehaus.model import Door, RoughOpening

    by_type = {door_type.tag: door_type.published_hole
               for door_type in ctx.model.plan.library.door_types
               if door_type.published_hole is not None}
    out: dict[str, object] = {}
    for element in ctx.model.plan.all_elements():
        if isinstance(element, Door):
            chart = element.published_hole or by_type.get(element.type_ref)
        elif isinstance(element, RoughOpening):
            chart = element.published_hole
        else:
            continue
        if chart is not None:
            out[element.tag] = chart
    return out


def flat_nonbearing_openings(ctx: CheckContext) -> frozenset[str]:
    """Openings headed by an R602.7.4 flat nailer in a wall authored NONBEARING.

    Both halves, the ``structural.flat_2x4_nonbearing_header`` preconditions: a flat header
    in a wall nobody has called nonbearing is a FAIL there, and stays a header here. Read
    off the resolved member, so a derived flat head counts as much as an authored one.
    """
    from typehaus.model.enums import StructuralRole

    plan = ctx.model.plan
    return frozenset(
        member.opening_tag for wall in ctx.model.walls
        if getattr(plan.by_tag(wall.tag), "structural_role", None) is StructuralRole.NONBEARING
        for member in wall.members
        if member.category == "header" and member.opening_tag
        and _FLAT_PROFILE.match(member.profile))


def _bearing_inset_m(ctx: CheckContext, cut) -> float | None:
    """How much of a header's length is bearing rather than clear span, per end.

    A header runs over its jack stacks and lands on the king inner faces, so its ends are
    NOT its bearings: the chart's "8 inches from the bearing" is measured from the jack's
    inner face, which is the rough opening's own edge. The inset is therefore half the
    difference between the member and the opening it spans — one reading, no jack count.
    """
    opening = _opening(ctx, cut)
    if opening is None or cut.member_length_m <= 0.0:
        return None
    framed = opening.width_m + opening.pocket_run_m
    return max(0.0, (cut.member_length_m - framed) / 2.0)


def _opening(ctx: CheckContext, cut):
    if not cut.opening_tag:
        return None
    for opening in ctx.model.openings:
        if opening.tag == cut.opening_tag:
            return opening
    return None


def _from_bearing_in(ctx: CheckContext, cut) -> float | None:
    from typehaus.quantities import M_PER_IN

    inset = _bearing_inset_m(ctx, cut)
    if inset is None:
        return None
    return (cut.from_end_m - inset) / M_PER_IN


def _span_in(ctx: CheckContext, cut) -> float | None:
    from typehaus.quantities import M_PER_IN

    opening = _opening(ctx, cut)
    if opening is None:
        return None
    return (opening.width_m + opening.pocket_run_m) / M_PER_IN


def _holes_per_member(crossings) -> dict[tuple[str, str], list]:
    """Every header cut in this house, keyed by the member it is in.

    A chart's minimum spacing is a fact about the MEMBER, not about one run: two runs that
    each drill a legal hole an inch apart have between them a cut no chart allows, and a
    per-run pass cannot see it. The R502.8.1 ``nearest_cut_in`` precedent, one member along.
    """
    out: dict[tuple[str, str], list] = {}
    for _tag, wall, cuts in crossings:
        for cut in cuts:
            if cut.category == "header":
                out.setdefault((wall.tag, cut.member_key), []).append(cut)
    return out


def _nearest(holes, wall_tag: str, cut) -> dict[str, float | None]:
    """The nearest other hole in this member: how far, and how big.

    Both, because the chart's rule is "2 x the diameter of the LARGEST hole" — a fact about
    the PAIR, so grading it on this hole's own diameter would publish the smaller number on
    whichever of the two is smaller.
    """
    from typehaus.quantities import M_PER_IN

    others = [other for other in holes.get((wall_tag, cut.member_key), ())
              if other is not cut]
    if not others:
        return {"nearest_cut_in": None, "nearest_diameter_in": None}
    away, other = min(
        ((((o.station[0] - cut.station[0]) ** 2
           + (o.station[1] - cut.station[1]) ** 2) ** 0.5, o) for o in others),
        key=lambda pair: pair[0])
    return {"nearest_cut_in": away / M_PER_IN, "nearest_diameter_in": other.through_in}


@check(Tier.STRUCTURAL, _HEADER)
def run_through_header(ctx: CheckContext) -> list[Finding]:
    """Every header a run would have to bore — and the admission that nothing grades it.

    Until 2026-09-19 ``leg_crossings`` did not collect headers at all, so a run over a door
    met nothing and the report was silent about the one member in a wall that carries an
    opening's whole tributary load. Silence is not a verdict.

    **No prescriptive table reaches a header** (see ``mep_bores.header_bore``): R502.8.1 is
    floor joists and R602.6 is studs, so an ordinary hole is UNKNOWN with its numbers and
    the remedy is the header designer's allowable, not a fraction this engine picked. The
    determinate case is a penetration as deep as the member — a severed header — and that
    is a FAIL that needs no table.
    """
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.mep_bores import flat_header_cut, header_bore

    def _at(cut) -> str:
        """Where the run meets THIS header, which is not the header's midspan.

        A hole in a bending member is a question about a station along the span, so the
        station is half the finding: "somewhere in header-0" is not actionable.
        """
        return (f'{cut.member_key} at ({cut.station[0] / M_PER_IN:.2f}", '
                f'{cut.station[1] / M_PER_IN:.2f}")')

    charts = _hole_charts(ctx)
    flat = flat_nonbearing_openings(ctx)
    beside = standing_beside(ctx)
    crossings = [c for c in _crossings(ctx) if (c[0], c[1].tag) not in beside]
    holes = _holes_per_member(crossings)
    out: list[Finding] = []
    seen = 0
    for tag, wall, cuts in crossings:
        headers = [cut for cut in cuts if cut.category == "header"]
        if not headers:
            continue
        seen += 1
        verdicts = [(cut, flat_header_cut(cut.profile, cut.through_in)
                     if cut.opening_tag in flat else header_bore(
            cut.profile, cut.diameter_in, through_in=cut.through_in,
            chart=charts.get(cut.opening_tag or ""),
            from_bearing_in=_from_bearing_in(ctx, cut),
            span_in=_span_in(ctx, cut), edge_clear_in=cut.edge_clear_in,
            **_nearest(holes, wall.tag, cut))) for cut in headers]
        bad = [(cut, v) for cut, v in verdicts if v.ok is False]
        unsure = [(cut, v) for cut, v in verdicts if v.ok is None]
        where = f"{tag} would bore {len(headers)} header(s) of {wall.tag}"
        if bad:
            cut, verdict = bad[0]
            out.append(_fail(_HEADER, f"{where}: {_at(cut)} — {verdict.basis}",
                             (tag, wall.tag), fix=verdict.remedy or ""))
        elif unsure:
            cut, verdict = unsure[0]
            out.append(_unknown(_HEADER, f"{where}: {_at(cut)} is not graded — "
                                         f"{verdict.basis}", (tag, wall.tag)))
        else:
            cut, verdict = verdicts[0]
            out.append(_pass(_HEADER, f"{where}: {_at(cut)} — {verdict.basis}",
                             (tag, wall.tag)))
    if not seen:
        return [_na(_HEADER, "no run's leg meets a header of any resolved wall", ())]
    return out
