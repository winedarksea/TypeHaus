"""Vertical stacking pass (#43): derive wall-line stacks + storey-stack conditions."""

from __future__ import annotations

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import ConditionKind
from typehaus.quantities import ft, inch
from typehaus.resolve.assembly_equivalence import drawn_assembly
from typehaus.resolve.layout_lines import collinear_overlap, stack_tolerance
from typehaus.resolve.lining_openings import lining_assemblies
from typehaus.resolve.model import BoundaryCondition, ResolvedModel, ResolvedWall, StackEdge
from typehaus.resolve.roof_intersection import deck_walls

_TOL = inch(0.5).meters  # datum-face alignment tolerance
_MIN_OVERLAP = ft(2).meters


def _total_thickness(rw: ResolvedWall) -> float:
    return rw.thickness_m


def _shared_run(plan, lower: ResolvedWall, upper: ResolvedWall) -> tuple[float, float] | None:
    return collinear_overlap(lower.axis, upper.axis, stack_tolerance(plan, lower, upper, _TOL))


def _axis_match(plan, lower: ResolvedWall, upper: ResolvedWall) -> float:
    """Return overlap length in meters if the two wall axes are collinear, else 0.

    Measured on the **raw node axes** at ``_TOL``. ``layout_lines`` asks the same question
    of the same arithmetic but on the datum face, and the two answers differ by more than
    ``_TOL`` on real walls — the tolerance is not shared, only the arithmetic is.
    """
    run = _shared_run(plan, lower, upper)
    return 0.0 if run is None else max(0.0, run[1] - run[0])


def resolve_stacking(model: ResolvedModel) -> list[Finding]:
    """Derive stack edges between adjacent storeys and emit boundary conditions."""
    plan = model.plan
    ordered = sorted(plan.storeys, key=lambda s: s.elevation.meters)
    findings: list[Finding] = []
    walls_by_storey: dict[str, list[ResolvedWall]] = {}
    on_deck = deck_walls(plan)
    linings = lining_assemblies(plan)  # a board on a wall's face stacks on nothing
    for rw in model.walls:
        if rw.tag in on_deck or rw.assembly in linings:
            continue
        walls_by_storey.setdefault(rw.storey, []).append(rw)

    # For each wall, stack against the first storey above that carries a collinear
    # wall. Interleaved storeys of *other* freestanding structures (the catlin garage
    # storey sits between main and second) must not break a structure's own stack.
    for index, lower_s in enumerate(ordered):
        lowers = walls_by_storey.get(lower_s.tag, [])
        for lw in lowers:
            candidates: list[tuple[ResolvedWall, float]] = []
            for upper_s in ordered[index + 1:]:
                uppers = walls_by_storey.get(upper_s.tag, [])
                candidates = [
                    (uw, ov) for uw in uppers
                    if (ov := _axis_match(plan, lw, uw)) >= _MIN_OVERLAP
                ]
                if candidates:
                    break
            if not candidates:
                continue
            if len(candidates) > 1:
                # ambiguous only if authored tiebreaker absent
                authored = plan.by_tag(lw.tag)
                stacks_on = getattr(authored, "stacks_on", None)
                chosen_all = None
                chosen = next((c for c in candidates
                               if getattr(plan.by_tag(c[0].tag), "stacks_on", None) == lw.tag),
                              None)
                if chosen is None and stacks_on is None and _disjoint(plan, lw, candidates):
                    chosen_all = candidates  # end to end along the lower wall: each stacks
                elif chosen is None and stacks_on is None:
                    findings.append(
                        Finding(
                            severity=Severity.ERROR,
                            check_id="integrity.stack_ambiguous",
                            message=f"ambiguous vertical stack over {lw.tag}",
                            element_tags=(lw.tag, *(c[0].tag for c in candidates)),
                            fix_hint="set Wall.stacks_on on the upper wall to disambiguate",
                            result=Result.FAIL,
                        )
                    )
                    continue
                if chosen_all is None:
                    candidates = [chosen] if chosen else candidates[:1]
            standing = _standing_on(plan, lw, lowers)
            for uw, ov in candidates:
                between = sum(_axis_match(plan, sw, uw) for sw in standing)
                _stack(model, plan, lw, uw, ov, conditions=ov - between >= _MIN_OVERLAP)
            for uw in standing:
                _emit_conditions(model, plan, lw, uw, rim=False)
    return findings


def _standing_on(plan, lw: ResolvedWall, same_storey: list[ResolvedWall]) -> list[ResolvedWall]:
    """The framed walls of its own storey standing on a foundation curb. The curb meets those,
    not the storey above; they meet that one themselves."""
    if not lw.is_foundation:
        return []
    return [uw for uw in same_storey if not uw.is_foundation
            and abs(uw.z0_m - lw.z1_m) <= _TOL and _axis_match(plan, lw, uw) >= _MIN_OVERLAP]


def _disjoint(plan, lower: ResolvedWall, candidates) -> bool:
    """Whether the candidates' runs on ``lower`` sit end to end, none overlapping another."""
    runs = sorted(_shared_run(plan, lower, uw) or (0.0, 0.0)
                  for uw, _ov in candidates)
    return all(nxt[0] >= cur[1] - _TOL for cur, nxt in zip(runs, runs[1:], strict=False))


def _stack(model: ResolvedModel, plan, lw: ResolvedWall, uw: ResolvedWall, ov: float,
           conditions: bool = True) -> None:
    model.stack_edges.append(
        StackEdge(lower_wall=lw.tag, upper_wall=uw.tag, overlap_m=ov,
                  width_change=_width_change(lw, uw))
    )
    if conditions:
        _emit_conditions(model, plan, lw, uw)


def _width_change(lw: ResolvedWall, uw: ResolvedWall) -> bool:
    return abs(_total_thickness(lw) - _total_thickness(uw)) > _TOL


def _emit_conditions(model: ResolvedModel, plan, lw: ResolvedWall, uw: ResolvedWall,
                     rim: bool = True) -> None:
    asms = tuple(sorted({lw.assembly, uw.assembly}))
    drawn = "|".join(sorted({drawn_assembly(plan, a) for a in asms}))
    kinds = [(ConditionKind.STOREY_STACK, "rim", "storey_stack:rim")] if rim else []
    if lw.is_foundation and not uw.is_foundation:
        kinds.append((ConditionKind.WALL_FOUNDATION, "foundation-to-framed", "wall_foundation"))
    if _width_change(lw, uw):
        kinds.append((ConditionKind.STACK_WIDTH_CHANGE, "width-change", "stack_width_change"))
    model.conditions.extend(
        BoundaryCondition(kind=kind, assemblies=asms, detail=detail,
                          element_tags=(lw.tag, uw.tag), key=f"{prefix}:{drawn}")
        for kind, detail, prefix in kinds)
