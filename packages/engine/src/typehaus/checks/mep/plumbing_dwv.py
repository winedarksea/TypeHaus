"""Drain, waste and vent checks — everything downstream of a fixture's trap.

Slope, vent termination height and reachability, trap-arm length, and the run-diameter vs
fixture-unit sizing gate. ``mep.wet_wall_occupancy`` and ``structural.wet_wall_bearing``
sit here too: the wet wall is the drain stack's wall, and both rules exist because a bored
or staggered stud is what a DWV riser does to framing.

Sizing tables are read from ``typehaus.takeoff.plumbing_calc`` — the same functions the
plumbing reader uses, so the permit finding and the public page can never disagree.
"""

from __future__ import annotations

import math

from typehaus.checks._authoring import failed as _fail
from typehaus.checks._authoring import passed as _pass
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.mep.plumbing_common import _M_TO_FT, VERTICAL_PLAN_FT, no_plumbing
from typehaus.checks.mep.slope_moves import slope_moves, slope_place
from typehaus.checks.mep.vent_path import evaluate_vent_path
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, defect
from typehaus.jurisdictions.books import UPC
from typehaus.model.enums import Service
from typehaus.model.mep import VentRun
from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_slope import (
    CONDENSATE_CITATION,
    CONDENSATE_CODE,
    CONDENSATE_FLOOR_IN_PER_FT,
    CONDENSATE_PREFERRED_IN_PER_FT,
    minimum_drain_slope_in_per_ft,
    reduced_slope_approval_is_valid,
)
from typehaus.resolve.vent_termination import (
    VENT_TERMINATION_CLEARANCE_M,
    derived_termination_elevation,
    roof_beside,
)

#: The document that governs a drain's grade in Minnesota. NOT IRC P3005.3 — Minn. R.
#: 1309.0010 subp. 3.D deletes IRC chapters 25-33, and P3005 is in chapter 30.
#: ``mep.drain_slope`` is ``Tier.CODE`` and emitted no ``code_ref`` at all before this,
#: a latent ``test_permit_coverage.py`` failure waiting for a house with drains to reach
#: the starter fixture.
_UPC_CODE = "UPC 2018 708.0"
_WALL_CODE = "IRC R602.6"
_SIZING_CODE = "UPC 2018 Tables 702.1, 703.2, 610.3, 610.4"

# A hand-authored termination is a dimension a builder reads off the plan set, so it only
# has to agree with the derived plane to within the 1" the elevation is drawn at.
_TERMINATION_TOLERANCE_M = 0.0254  # 1"


def _condensate_slope(ctx: CheckContext, run, citation: str) -> Finding:
    """IMC 2018 307.2.1: FAIL below 1/8"/ft; PASS with an ADVISORY prefix below the 1/4 target."""
    cid, floor, target = "mep.drain_slope", CONDENSATE_FLOOR_IN_PER_FT, \
        CONDENSATE_PREFERRED_IN_PER_FT
    tags = (run.tag,)
    if run.z_m is not None and len(run.z_m) == len(run.path):
        grades = []
        for i in range(len(run.path) - 1):
            a, b = run.path[i], run.path[i + 1]
            plan_ft = (((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5) * _M_TO_FT
            if plan_ft > VERTICAL_PLAN_FT:
                grades.append(((run.z_m[i] - run.z_m[i + 1]) / M_PER_IN / plan_ft, i))
        if not grades:
            return _pass(cid, f"condensate run {run.tag} is all vertical drop — no horizontal "
                              "segment to hold slope", tags, code=CONDENSATE_CODE)
        flat, leg = min(grades)
        where = f"leg {leg + 1} (path points {leg + 1} to {leg + 2}), its flattest,"
    elif run.z_start_m is not None and run.z_end_m is not None and run.length_m > 1e-9:
        flat = (run.z_start_m - run.z_end_m) / M_PER_IN / (run.length_m * _M_TO_FT)
        where, leg = "overall", None
    else:
        return _unknown(cid, f"condensate run {run.tag} has no authored inverts to check",
                        tags, code=CONDENSATE_CODE)
    if flat < floor - 1e-9:
        return _fail(cid, f"condensate run {run.tag} {where} slopes {flat:.3f}\"/ft, below "
                          f"the {floor}\"/ft minimum — {citation}", tags,
                     code=CONDENSATE_CODE,
                     fix="" if leg is None else slope_moves(ctx, run, floor))
    held = f"condensate run {run.tag} {where} slopes {flat:.3f}\"/ft, >= {floor}\"/ft"
    if flat < target - 1e-9:
        return _pass(cid, f"ADVISORY — {held} (code), under the {target}\"/ft this house "
                          f"prefers: a preference, not a code line — {citation}",
                     tags, code=CONDENSATE_CODE)
    return _pass(cid, f"{held} — {citation}", tags, code=CONDENSATE_CODE)


@check(Tier.CODE, "mep.drain_slope", requires=UPC)
def drain_slope(ctx: CheckContext) -> list[Finding]:
    """Per-segment where the run carries a routed 3D path; whole-run for legacy inverts.

    Vertical drops (zero plan length) are exempt — a stack has no slope to hold. A
    reverse-sloped segment is called out as such, not just as "below minimum".

    **The minimum is UPC 708.0's, not IRC P3005.3's**, and the two disagree: Minn. R.
    1309.0010 subp. 3.D deletes IRC chapters 25-33, and 708.0 is 1/4" per foot at *every*
    size. ``resolve/mep_slope.minimum_drain_slope_in_per_ft`` is the one owner of that rule
    and of the sentence to cite for it, so this check and ``routing/gravity`` cannot reach
    different answers about whether a route is feasible.

    **Condensate (``sanitary=False``) is IMC 2018 307.2.1's, not UPC 708.0's:** 1/8"/ft is the
    FAIL line, and a PASS between 1/8 and 1/4 carries an ADVISORY prefix, because 1/4 is the
    house target and a preference is not code.
    """
    out: list[Finding] = []
    for run in ctx.model.pipe_runs:
        if run.system != "drain":
            continue
        if not run.sanitary:
            out.append(_condensate_slope(ctx, run, ctx.profile.cite(CONDENSATE_CITATION)))
            continue
        approval = getattr(run, "reduced_slope_approval", None)
        if not reduced_slope_approval_is_valid(run.diameter_m, approval):
            out.append(_fail(
                "mep.drain_slope",
                f"pipe run {run.tag} authors a reduced-slope approval ({approval}) on "
                f"{run.diameter_m / M_PER_IN:.2g}\" pipe, but UPC 708.0's exception reaches "
                "only pipe 4\" and larger — there is nothing here a building official could "
                "have approved", (run.tag,), code=_UPC_CODE,
                fix="drop `reduced_slope_approval` and hold 1/4\"/ft, or, if the approval is "
                    "real, check which pipe it was actually granted for"))
            continue
        minimum, citation = minimum_drain_slope_in_per_ft(run.diameter_m, approval)
        citation = ctx.profile.cite(citation)
        if run.z_m is not None and len(run.z_m) == len(run.path):
            worst: tuple[float, int] | None = None
            for i in range(len(run.path) - 1):
                a, b = run.path[i], run.path[i + 1]
                plan_ft = (((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5) * _M_TO_FT
                if plan_ft <= VERTICAL_PLAN_FT:
                    continue  # vertical drop
                seg_slope = (run.z_m[i] - run.z_m[i + 1]) / M_PER_IN / plan_ft
                if worst is None or seg_slope < worst[0]:
                    worst = (seg_slope, i)
            if worst is None:
                out.append(_pass("mep.drain_slope",
                                 f"pipe run {run.tag} is all vertical drop — no "
                                 "horizontal segment to hold slope", (run.tag,),
                                 code=_UPC_CODE))
            elif worst[0] < -1e-9:
                out.append(_fail(
                    "mep.drain_slope",
                    f"pipe run {run.tag} slopes BACKWARD ({worst[0]:.3f}\"/ft) on "
                    f"{slope_place(ctx, run, worst[1])} — water stands in it", (run.tag,),
                    code=_UPC_CODE, fix=slope_moves(ctx, run, minimum)))
            elif worst[0] >= minimum - 1e-9:
                out.append(_pass(
                    "mep.drain_slope",
                    f"pipe run {run.tag}: every segment holds >= {minimum}\"/ft "
                    f"(flattest {worst[0]:.3f}\"/ft) — {citation}", (run.tag,),
                    code=_UPC_CODE))
            else:
                out.append(_fail(
                    "mep.drain_slope",
                    f"pipe run {run.tag} slopes {worst[0]:.3f}\"/ft on "
                    f"{slope_place(ctx, run, worst[1])}, "
                    f"below the {minimum}\"/ft minimum — {citation}", (run.tag,),
                    code=_UPC_CODE, fix=slope_moves(ctx, run, minimum)))
            continue
        if run.z_start_m is None or run.z_end_m is None or run.length_m <= 1e-9:
            out.append(_unknown(
                "mep.drain_slope", f"pipe run {run.tag} has no authored inverts to check",
                (run.tag,), code=_UPC_CODE,
            ))
            continue
        length_ft = run.length_m * 3.280839895
        slope_in_per_ft = (run.z_start_m - run.z_end_m) / M_PER_IN / length_ft
        if slope_in_per_ft >= minimum - 1e-9:
            out.append(_pass(
                "mep.drain_slope",
                f"pipe run {run.tag} slopes {slope_in_per_ft:.3f}\"/ft (>= {minimum}\"/ft "
                f"minimum) — {citation}", (run.tag,), code=_UPC_CODE,
            ))
        else:
            out.append(_fail(
                "mep.drain_slope",
                f"pipe run {run.tag} slopes {slope_in_per_ft:.3f}\"/ft, below the "
                f"{minimum}\"/ft minimum — {citation}", (run.tag,), code=_UPC_CODE,
            ))
    return out or [_unknown("mep.drain_slope", "no drain run is drawn", code=_UPC_CODE)]


@check(Tier.ADVISORY, "mep.vent_termination_height")
def vent_termination_height(ctx: CheckContext) -> list[Finding]:
    """A hand-authored ``roof_termination_elevation`` must agree with the roof it clears.

    The resolver terminates every riser 12" above the roof plane *at the riser's own plan
    point*, so an authored absolute is an assertion, not an input. Flagging the disagreement
    is what catches a riser authored above its own ridge — the plan set prints the authored
    number, and a builder sets the pipe from the print.
    """
    out: list[Finding] = []
    clearance_in = VENT_TERMINATION_CLEARANCE_M / M_PER_IN
    for storey in ctx.plan.storeys:
        for vent in ctx.plan.storey_elements(storey.tag):
            if not isinstance(vent, VentRun):
                continue
            derived = derived_termination_elevation(ctx.model, vent)
            if derived is None and (beside := _top_beside_a_roof(ctx, vent)) is not None:
                out.append(beside)
                continue
            if derived is None:
                out.append(_unknown(
                    "mep.vent_termination_height",
                    f"vent {vent.tag} clears no derivable roof (wall_ref={vent.wall_ref!r})",
                    (vent.tag,),
                ))
                continue
            if vent.roof_termination_elevation is None:
                out.append(_pass(
                    "mep.vent_termination_height",
                    f"vent {vent.tag} terminates at {derived * _M_TO_FT:.2f}', "
                    f"{clearance_in:.0f}\" above the roof plane at its riser", (vent.tag,),
                ))
                continue
            authored = vent.roof_termination_elevation.meters
            delta_in = (authored - derived) / M_PER_IN
            if abs(delta_in) <= _TERMINATION_TOLERANCE_M / M_PER_IN:
                out.append(_pass(
                    "mep.vent_termination_height",
                    f"vent {vent.tag}'s authored termination matches the roof plane "
                    f"{clearance_in:.0f}\" clearance", (vent.tag,),
                ))
            else:
                out.append(defect(
                    "mep.vent_termination_height",
                    f"vent {vent.tag} authors a {authored * _M_TO_FT:.2f}' termination "
                    f"but the roof plane at its riser puts it at "
                    f"{derived * _M_TO_FT:.2f}' — {abs(delta_in):.0f}\" too "
                    f"{'high' if delta_in > 0 else 'low'}", (vent.tag,),
                ))
    return out


def _top_beside_a_roof(ctx: CheckContext, vent: VentRun) -> Finding | None:
    """An authored top graded over the one roof edge the riser stands beside: a riser on a
    wall under the roof's eave line derives no termination of its own."""
    beside = roof_beside(ctx.model, vent)
    if beside is None or vent.roof_termination_elevation is None:
        return None
    roof, surface = beside
    over = vent.roof_termination_elevation.meters - surface
    said = (f"vent {vent.tag}'s authored top stands {over / M_PER_IN:.1f}\" over {roof.tag}'s "
            f"edge beside it, {VENT_TERMINATION_CLEARANCE_M / M_PER_IN:.0f}\" asked")
    grade = _pass if over + 1e-6 >= VENT_TERMINATION_CLEARANCE_M else defect
    return grade("mep.vent_termination_height", said, (vent.tag, roof.tag))


@check(Tier.ADVISORY, "mep.vent_reachability")
def vent_reachability(ctx: CheckContext) -> list[Finding]:
    """Every VENT-needing fixture must have a vent path that reaches the roof.

    Two legal paths, in the order a plumber would prefer them: rise inside the fixture's own
    wet wall where that wall continues to the storey above, or — where it stops at its own
    top plate — take the vent above the flood-level rim and run it to a ``VentRun`` chase
    that does reach the roof.  The second path is authored, never inferred
    (``checks/mep/vent_path.py``), so an unvented water closet still fails loudly.
    """
    out: list[Finding] = []
    types = {t.tag: t for t in ctx.plan.library.fixture_types}
    stacked_lower = {edge.lower_wall for edge in ctx.model.stack_edges}
    for storey in ctx.plan.storeys:
        for fixture in ctx.plan.storey_elements(storey.tag):
            if fixture.element_kind != "Fixture":
                continue
            fixture_type = types.get(fixture.type_ref)
            if fixture_type is None or Service.VENT not in fixture_type.needs:
                continue
            if fixture.wall_ref is None:
                out.append(_unknown(
                    "mep.vent_reachability", f"fixture {fixture.tag} has no wall_ref to vent",
                    (fixture.tag,),
                ))
                continue
            if fixture.wall_ref in stacked_lower:
                out.append(_pass(
                    "mep.vent_reachability",
                    f"fixture {fixture.tag}'s wall {fixture.wall_ref} continues up for the vent",
                    (fixture.tag,),
                ))
                continue
            wall = ctx.model.wall(fixture.wall_ref)
            if wall is None:
                out.append(_unknown(
                    "mep.vent_reachability",
                    f"fixture {fixture.tag} references missing wall {fixture.wall_ref}",
                    (fixture.tag, fixture.wall_ref),
                ))
                continue
            out.append(_vent_path_finding(ctx, fixture, wall))
    return out


def _vent_path_finding(ctx: CheckContext, fixture, wall) -> Finding:
    """Grade the authored offset-vent path for a fixture whose wet wall stops short."""
    path = evaluate_vent_path(ctx.model, fixture.tag, wall)
    tags = (fixture.tag, fixture.wall_ref)
    if path.run_tag is None:
        return defect(
            "mep.vent_reachability",
            f"fixture {fixture.tag}'s wall {fixture.wall_ref} does not continue up to the "
            "storey above and no vent run carries it onward — author a VENT PipeRun from "
            "that wet wall to a VentRun chase", tags,
        )
    if path.chase_tag is None:
        return defect(
            "mep.vent_reachability",
            f"fixture {fixture.tag}'s vent run {path.run_tag} ends at no VentRun chase — "
            "the vent has no way through the roof", (fixture.tag, path.run_tag),
        )
    if not path.touches_wet_wall:
        return defect(
            "mep.vent_reachability",
            f"fixture {fixture.tag}'s vent run {path.run_tag} never reaches its wet wall "
            f"{fixture.wall_ref} — the vent cannot leave the fixture",
            (fixture.tag, path.run_tag, fixture.wall_ref),
        )
    return _pass(
        "mep.vent_reachability",
        f"fixture {fixture.tag} vents through {path.run_tag} to the {path.chase_tag} chase "
        f"({fixture.wall_ref} stops at its own ceiling)", (fixture.tag, path.run_tag),
    )


@check(Tier.CODE, "mep.wet_wall_occupancy")
def wet_wall_occupancy_check(ctx: CheckContext) -> list[Finding]:
    """Every in-wall pipe segment must actually fit the wall it claims (the pipe analogue
    of the duct bay-occupancy rule). Long horizontal travel through a single-layout wall
    is advisory — legal, but every stud on the way gets bored."""
    from typehaus.resolve.mep import wet_wall_occupancy

    cid = "mep.wet_wall_occupancy"
    out: list[Finding] = []
    for run in ctx.model.pipe_runs:
        if not run.wall_refs or not any(w is not None for w in run.wall_refs):
            continue
        problems = wet_wall_occupancy(run, ctx.model)
        if not problems:
            walls = sorted({w for w in run.wall_refs if w is not None})
            out.append(_pass(cid, f"run {run.tag} fits its declared wall(s) "
                                  f"{', '.join(walls)}", (run.tag, *walls),
                                  code=_WALL_CODE))
            continue
        for problem in problems:
            tags = (run.tag, problem["wall"]) if problem["wall"] else (run.tag,)
            if problem["kind"] == "long_horizontal":
                out.append(defect(cid, problem["message"], tags, code=_WALL_CODE))
            else:
                out.append(_fail(cid, problem["message"], tags, code=_WALL_CODE))
    return out or no_plumbing(ctx, cid, code=_WALL_CODE) or [_unknown(
        cid, "no pipe run names the wall it stands in, so none was checked against its studs",
        code=_WALL_CODE, fix="state PipeRun.wall_refs, one wall or None per leg")]


@check(Tier.CODE, "structural.wet_wall_bearing")
def wet_wall_bearing(ctx: CheckContext) -> list[Finding]:
    """A staggered bearing wall passes only where one row of its studs is a legal bearing
    wall by itself (``structural/staggered_bearing.py``, decision #178); a single-row
    bearing wall that hosts plumbing keeps continuous full-depth studs."""
    from typehaus.checks.structural.staggered_bearing import CODE as STAGGERED_CODE
    from typehaus.checks.structural.staggered_bearing import staggered_bearing_read
    from typehaus.model.elements import Wall
    from typehaus.model.enums import LayerFunction, PartitionLayout, StructuralRole
    from typehaus.resolve.header_loads import LoadIndex

    cid = "structural.wet_wall_bearing"
    index: LoadIndex | None = None
    wet_walls = {w for run in ctx.model.pipe_runs for w in run.wall_refs if w is not None}
    out: list[Finding] = []
    for element in ctx.plan.all_elements():
        if not isinstance(element, Wall):
            continue
        assembly = ctx.plan.library.resolve_assembly(element.assembly)
        if assembly is None:
            continue
        spec = next((layer.framing for layer in assembly.layers
                     if layer.function is LayerFunction.STRUCTURE
                     and layer.framing is not None), None)
        if spec is None:
            continue
        staggered = spec.layout is PartitionLayout.STAGGERED
        bearing = element.structural_role is StructuralRole.BEARING
        if staggered and bearing:
            wall = ctx.model.wall(element.tag)
            if wall is None:
                out.append(_unknown(cid, f"staggered bearing wall {element.tag} did not resolve",
                                    (element.tag,), code=STAGGERED_CODE))
                continue
            index = index or LoadIndex.of(ctx.plan, ctx.model)
            load = index.condition(wall, 0.0, math.dist(*wall.axis))
            ok, reading = staggered_bearing_read(wall, assembly, spec, load)
            where = f"staggered bearing wall {element.tag} ({element.assembly})"
            if ok is None:
                out.append(_unknown(cid, f"{where}: {reading}", (element.tag,),
                                    code=STAGGERED_CODE))
            elif ok:
                out.append(_pass(cid, f"{where}: {reading}", (element.tag,),
                                 code=STAGGERED_CODE))
            else:
                out.append(_fail(cid, f"{where}: {reading}", (element.tag,), code=STAGGERED_CODE,
                                 fix="use a continuous-stud assembly, or close the term named"))
        elif bearing and element.tag in wet_walls:
            out.append(_pass(
                cid, f"bearing wall {element.tag} hosts plumbing with continuous "
                     f"{spec.member} studs ({element.assembly})", (element.tag,)))
        elif staggered and element.tag in wet_walls:
            out.append(_pass(
                cid, f"wet wall {element.tag} is non-bearing staggered "
                     f"({element.assembly}) — continuous cavity, no bored studs",
                (element.tag,)))
    return out or no_plumbing(ctx, cid)


@check(Tier.CODE, "mep.pipe_sizing", requires=UPC)
def pipe_sizing(ctx: CheckContext) -> list[Finding]:
    """Run diameter vs the fixture units it carries (MN Plumbing Code / UPC tables in
    takeoff/plumbing_calc.py — the reader shows the same numbers). Drain runs are graded
    on the union of ``serves`` over their whole upstream subtree, derived geometrically
    (``resolve/mep_queries.py::accumulated_serves``) — trusting each run's own ``serves`` list
    let a branch's load silently escape the main it discharges into. Supply runs still
    grade on their authored ``serves`` (no supply topology derivation yet). UNKNOWN
    whenever the serves graph is incomplete: a partial sum passed off as a load is how a
    house ends up with a 1.5" line feeding three fixtures."""
    from typehaus.resolve.mep import accumulated_serves
    from typehaus.resolve.mep_trap_arm import whole_trap_arms
    from typehaus.takeoff.plumbing_calc import (
        branch_load,
        fixture_units,
        required_drain_diameter_in,
        required_supply_size_in,
    )

    cid = "mep.pipe_sizing"
    units_by_tag = {row.tag: row for row in fixture_units(ctx.plan)}
    rolled_up = accumulated_serves(ctx.model.pipe_runs)
    trap_arms = whole_trap_arms(ctx.model)
    out: list[Finding] = []
    for run in ctx.model.pipe_runs:
        if run.system not in ("drain", "water_hot", "water_cold"):
            continue
        serves = rolled_up.get(run.tag, run.serves) if run.system == "drain" else run.serves
        if not serves:
            continue
        if run.tag in trap_arms:
            out.append(_pass(cid, f"run {run.tag} is a trap arm, outside Table 703.2 "
                                  "(note 1); mep.trap_arm_length grades it", (run.tag,),
                                  code=_SIZING_CODE))
            continue
        load, unresolved = branch_load(serves, units_by_tag, run.system)
        if load is None:
            out.append(_unknown(
                cid, f"run {run.tag} serves {', '.join(unresolved)}, which carry no "
                     "fixture-unit table row — its load cannot be summed", (run.tag,),
                code=_SIZING_CODE,
                fix="list only fixtures and appliances in serves: equipment such as a water "
                    "heater has no units of its own, the fixtures it feeds do"
                if any(getattr(ctx.plan.by_tag(t), "element_kind", "") == "Equipment"
                       for t in unresolved) else None))
            continue
        diameter_in = run.diameter_m / M_PER_IN
        classes = [units_by_tag[t].fixture_class for t in serves if t in units_by_tag]
        required = (required_drain_diameter_in(load, classes) if run.system == "drain"
                    else required_supply_size_in(load))
        unit_name = "DFU" if run.system == "drain" else "WSFU"
        if required is None:
            out.append(_fail(
                cid, f"run {run.tag} carries {load:g} {unit_name} — beyond the sizing "
                     "table; it needs an engineered size", (run.tag,), code=_SIZING_CODE))
        elif diameter_in + 0.06 >= required:
            out.append(_pass(
                cid, f"run {run.tag} Ø{diameter_in:.2f}\" carries {load:g} {unit_name} "
                     f"(needs >= {required}\")", (run.tag,), code=_SIZING_CODE))
        else:
            out.append(_fail(
                cid, f"run {run.tag} Ø{diameter_in:.2f}\" carries {load:g} {unit_name} "
                     f"but the table requires {required}\"", (run.tag,),
                code=_SIZING_CODE))
    return out or no_plumbing(ctx, cid, code=_SIZING_CODE)
