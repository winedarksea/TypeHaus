"""One found route turned into a :class:`RouteProposal`: leads, gravity, concealment."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

from typehaus.routing.drive.endpoints import Endpoints
from typehaus.routing.drive.route_fall import _fall
from typehaus.routing.drive.route_metadata import placed
from typehaus.routing.drive.route_pipe_ties import vent_before_drop
from typehaus.routing.drive.route_ports import attach_priced

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.proposal import RouteProposal


def one_proposal(model: ResolvedModel, ends: Endpoints, found: Any, target: str,
                 suffix: str, slope: float | None, explain: bool,
                 problems: list[str], *, space: Any = None) -> RouteProposal | None:
    """One found route, given its elevations and its concealment, or None with a reason."""
    from typehaus.routing.drive.drain_line import arrival_m
    from typehaus.routing.gravity import HeadBudget, minimum_slope
    from typehaus.routing.proposal import RouteProposal, bay_note, concealment
    from typehaus.routing.trades import conduit as conduit_trade

    points, lead_notes, lead_bends, lead_terms = attach_priced(
        found.polyline(), ends, space.cost if space is not None else None)
    if ends.tie_is_the_goal:
        # The search ran riser -> trunk because the fixture end is the fixed one; the run is
        # authored trunk -> riser, and every reader downstream (the dialect, `serves`, the
        # tie-in derivation itself) reads path[0] as the tee. No gravity profile is
        # involved, so this really is the one line it looks like.
        points = list(reversed(points))

    def line(searched: list) -> list:
        """Held legs join at the search origin: a drain's or vent's head, a supply's
        fixture tail (``hold_upstream``), which the reversal has just put last."""
        return ([*searched, *ends.held] if ends.tie_is_the_goal
                else [*ends.held, *searched])

    # **A route of one point is not a run.** It means the origin was already standing on the
    # goal — which is a true and useful FINDING, and on catlin it is exactly the one the
    # vent merge is about: PR-S-BATH1-VENT's origin sits 0.9" from PR-S-SUITEBATH-VENT's
    # north leg. But "paste this" is the wrong thing to say about it, and printing a 1-tuple
    # of points emits dialect that will not even parse. So it is reported, never proposed.
    # A plumb run (a stack duct, a lav's stub 5" below its branch) is a run, not that finding.
    plumb = (not ends.falls and len({round(z, 3) for _x, _y, z in points}) > 1
             and (ends.tie_is_the_goal or not _on_the_root(ends)))
    if len({(round(x, 6), round(y, 6)) for x, y, _z in points}) < 2 and not plumb:
        problems.append(
            f"{target + suffix}: its origin already stands on what it is being routed to, "
            "so the shortest route is no route at all. That is not a lane to paste — it is "
            "a finding: the two are already in one place, and what to do about it (land "
            "this run's fixtures on the other, or move one of them) is a judgement, not a "
            "search")
        return None
    notes: list[str] = lead_notes
    if found.tidied:
        notes.append(f"straightened after the search: {found.tidied} fewer bend(s), no dearer")
    if ends.via:
        from typehaus.routing.drive.route_ways import note as via_note

        notes.append(via_note(ends))
    if ends.falls:
        grade = slope if slope is not None else (
            getattr(found, "grade_in_per_ft", None) or minimum_slope(ends.diameter_m))
        if getattr(found, "grade_note", ""):
            notes.append(f"condensate {found.grade_note}")

        def fall(plan: list, vent: Any = None) -> tuple[list, str] | None:
            developed_ft = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
                               for a, b in zip(plan, plan[1:], strict=False)) / 0.3048
            wet, start_m = getattr(found, "wet", None), getattr(found, "start_m", None)
            takeoff = vent or getattr(found, "takeoff_xy", None)
            fall_m = grade * developed_ft * 0.0254
            # An arm vented where it ties enters a plumb pipe's side at its own height.
            head_m = (ends.weir if takeoff is not None
                      and math.dist(takeoff, plan[-1][:2]) < 1e-4 else start_m)
            budget = HeadBudget(ceiling_m=ends.weir,
                                required_m=(wet.join[2] if wet is not None else
                                            arrival_m(ends, plan[-1], head_m, fall_m)),
                                developed_ft=developed_ft, diameter_m=ends.diameter_m)
            return _fall(plan, ends.origin, budget, grade, target + suffix, problems,
                         start_m=start_m,
                         takeoff_xy=takeoff)

        def vented(plan: list, laid: tuple[list, str] | None) -> tuple[list, str] | None:
            """``laid`` with its drop below the vent already on it, where it came before."""
            vent = None if laid is None else vent_before_drop(model, ends, plan, laid[0])
            if vent is None:
                return laid
            before = len(problems)
            again = fall(plan, vent)
            if again is not None and _clear_to(model, space, again[0], vent):
                return again
            del problems[before:]
            notes.append(f"drops more than its own {ends.diameter_m / 0.0254:g}\" before the vent "
                         "on it, which makes an S-trap: nothing is clear for the drop below it")
            return laid

        fallen, compacted = None, _compacted(model, space, points, ends.via or ends.pins)
        if compacted is not None:
            before = len(problems)
            fallen = vented(compacted[0], fall(compacted[0]))
            if fallen is not None and not _diagonals_clear(model, space, fallen[0]):
                fallen = None
            if fallen is not None:
                notes.append(compacted[1])
            else:
                del problems[before:]  # a refused pair is not the route's refusal
        if fallen is None:
            fallen = vented(points, fall(points))
        if fallen is None:
            return None
        points, note = fallen
        notes.append(note)

    routing, floor_ref, soffit_ref = (None, None, None)
    if ends.kind == "duct":
        routing, floor_ref, soffit_ref = concealment(
            model, found.corridor_tags, points, ends.depth_m or ends.diameter_m)
        note = bay_note(model, found.corridor_tags, ends.radius_m)
        if note:
            notes.append(note)
    if ends.kind == "pipe":
        from typehaus.routing.risers import hub_notes
        from typehaus.routing.trades.pipe import coupling_disclosure

        if space is not None and space.members is not None:
            notes.extend(hub_notes(space.members, points))

        couplings = coupling_disclosure(line(points),ends.echo.get("material"))
        if couplings:
            notes.append(couplings)
    if ends.kind == "conduit":
        disclosed = conduit_trade.disclosure(conduit_trade.legalize(list(points)))
        if disclosed:
            notes.append(disclosed)

    after, wet_vent = tuple(ends.after_paste), None
    if getattr(found, "wet", None) is not None:
        from typehaus.routing.drive.route_fixture_wet import disclosure

        wet_notes, wet_after = disclosure(found.wet, ends.fixture)
        notes += wet_notes
        after += tuple(wet_after)
        wet_vent = {"parent": found.wet.parent, "join_in": round(found.wet.arm_in, 2),
                    "upsize": [list(u) for u in found.wet.upsize],
                    "name_on_vent": list(found.wet.name_on_vent)}
    proposal = RouteProposal(
        tag=f"{target}-PROPOSED{suffix}", kind=ends.kind, points=line(points),
        diameter_m=ends.diameter_m, width_m=ends.width_m, depth_m=ends.depth_m,
        serves=ends.serves, system=ends.system, bends=found.bends + lead_bends,
        cost=found.cost + sum(lead_terms.values()),
        terms={**found.terms, **lead_terms} if explain else {}, notes=notes, routing=routing,
        floor_ref=floor_ref, soffit_ref=soffit_ref, echo=dict(ends.echo),
        after=after, wet_vent=wet_vent, duct_standard=_duct_standard(model, ends)).snapped()
    # After snapping: the indices must be the pasted run's own.
    proposal = placed(model, target, proposal)
    return proposal.with_pull_points(ends.pull_boxes) if ends.kind == "conduit" else proposal


def _duct_standard(model: Any, ends: Endpoints) -> Any:
    """The house's ``DuctStandard`` for a duct proposal's fittings, else None."""
    if ends.kind != "duct":
        return None
    from typehaus.resolve.duct_standard import duct_standard

    return duct_standard(getattr(model, "plan", None))[0]


def _compacted(model: Any, space: Any, points: list,
               ways: tuple = ()) -> tuple[list, str] | None:
    """The plan route with its short jogs as 45-degree pairs (oracle §10), or None. A pair
    that would cut the corner off a ``--via`` point keeps its jog."""
    if space is None:
        return None
    from typehaus.quantities import M_PER_IN
    from typehaus.routing.compaction import compact_offsets, segment_clear
    from typehaus.routing.waypoints import missed

    out, made = compact_offsets(
        points, space.cost.offset_jog_max_in * M_PER_IN,
        lambda candidate, i: (segment_clear(space, model, candidate[i], candidate[i + 1])
                              and missed(candidate, ways) is None))
    if not made:
        return None
    return out, (f"offset: {made} short jog(s) drawn as a pair of 1/8 bends rather than "
                 "two 90s, each re-checked against obstacles and member windows")


def _diagonals_clear(model: Any, space: Any, points: list) -> bool:
    """Every oblique plan leg, at its graded invert, still clear (``segment_clear``)."""
    from typehaus.routing.compaction import segment_clear

    return all(segment_clear(space, model, a, b)
               for a, b in zip(points, points[1:], strict=False)
               if abs(b[0] - a[0]) > 1e-6 and abs(b[1] - a[1]) > 1e-6)


def _clear_to(model: Any, space: Any, points: list, vent: tuple[float, float]) -> bool:
    """The legs down to the foot of the drop at ``vent``, each clear at its new height."""
    from typehaus.routing.compaction import segment_clear

    last = max(i for i, p in enumerate(points) if math.dist(p[:2], vent) <= 1e-3)
    return space is None or all(segment_clear(space, model, a, b)
                                for a, b in zip(points[:last], points[1:last + 1], strict=True))


def _on_the_root(ends: Endpoints) -> bool:
    """Whether the origin is already joined to the line it ties to: within a fitting of it."""
    from typehaus.planmath import nearest_on_segment
    from typehaus.resolve.mep_envelopes import joint_tolerance_m

    near = joint_tolerance_m() * 2.0 ** 0.5
    return any(nearest_on_segment(ends.origin, a, b)[0] <= near
               for path in ends.root_paths for a, b in zip(path, path[1:], strict=False)
               if len(a) > 2 and len(b) > 2)
