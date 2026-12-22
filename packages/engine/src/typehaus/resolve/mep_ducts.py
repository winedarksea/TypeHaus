"""Resolving a duct run: its section, its elevations, its solid, its developed length.

Split out of :mod:`typehaus.resolve.mep` when ``DuctRun`` gained the pipe stack, for the
reason AGENTS.md gives — that module was already at its page budget, and this is the same
seam ``mep_slope`` and ``mep_sleeves`` were cut along.

Everything here is the pipe machinery, reused rather than re-written: the same elevation
solver (``mep_slope``, now with the check-id prefix as a parameter), the same mitred sweep
kernel (``sweep.py``), the same one-swept-solid-per-run emitter. A vertical riser needs no
new concept: it is a repeated plan point at two elevations, exactly as a drain drop is.
"""

from __future__ import annotations

import math

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import DuctRouting
from typehaus.model.mep import DuctRun
from typehaus.quantities import inch
from typehaus.resolve.framing.soffit import soffit_clear_section
from typehaus.resolve.geometry import bbox, length, sub
from typehaus.resolve.mep_queries import duct_bay_occupancy
from typehaus.resolve.mep_slope import _pipe_vertex_z
from typehaus.resolve.model import ResolvedDuct, ResolvedModel
from typehaus.resolve.round_solids import PIPE_FACETS
from typehaus.resolve.sweep import rect_profile, round_profile

_DEFAULT_SPACING_M = inch(16).meters


def _duct_section(duct: DuctRun) -> tuple[tuple[float, float, float | None] | None,
                                          list[Finding]]:
    """``(width_m, depth_m, diameter_m | None)`` for the run, or a finding saying why not.

    A round duct reports its diameter as *both* plan dimensions. Every consumer that
    measures a duct against something — a joist bay, a soffit cavity, a sheet-metal
    schedule — is asking how much room it takes up, and a 6" round takes 6" either way; the
    diameter rides alongside for the two consumers that need to know it is round (the sweep
    profile and the take-off key, because 6" spiral and 6x6 rectangular are two orders).
    """
    has_rect = duct.width is not None and duct.depth is not None
    if duct.diameter is not None and (duct.width is not None or duct.depth is not None):
        return None, [Finding(
            severity=Severity.ERROR, check_id="integrity.duct_run_section",
            message=(f"duct run {duct.tag} states both a diameter and a rectangular "
                     "section — a duct is round or it is rectangular, not both"),
            element_tags=(duct.tag,), result=Result.FAIL)]
    if duct.diameter is not None:
        d = duct.diameter.meters
        return (d, d, d), []
    if has_rect:
        assert duct.width is not None and duct.depth is not None  # narrowed by has_rect
        return (duct.width.meters, duct.depth.meters, None), []
    return None, [Finding(
        severity=Severity.ERROR, check_id="integrity.duct_run_section",
        message=(f"duct run {duct.tag} states no section — give it a diameter (round) or "
                 "a width and depth (rectangular)"),
        element_tags=(duct.tag,), result=Result.FAIL)]


def _derived_base_z(model: ResolvedModel, duct: DuctRun, storey, floor) -> float:
    """The underside a run with no authored elevation sits on.

    Three cavities, in the order a reader would look: the soffit it names, the joist bay it
    names, then the storey datum. The last is the fallback the IFC emitter has always used
    and is kept exactly so every duct authored before elevations existed resolves where it
    already resolved — the difference is that now *every* consumer sees that z, not only
    the IFC file.
    """
    if duct.soffit_ref:
        soffit = next((s for s in model.soffits if s.tag == duct.soffit_ref), None)
        if soffit is not None:
            section = soffit_clear_section(soffit)
            if section is not None:
                return section.z[0]
            return soffit.z0_m
    if duct.routing is DuctRouting.JOIST_BAY and floor is not None and floor.members:
        return floor.members[0].z0_m
    return storey.elevation.meters


def _duct_vertex_z(model: ResolvedModel, duct: DuctRun, path: list[tuple[float, float]],
                   storey, floor, depth_m: float) -> tuple[list[float], list[Finding]]:
    """Absolute centreline z per path vertex — authored where authored, derived otherwise."""
    authored = (duct.elevations is not None or duct.start_elevation is not None
                or duct.end_elevation is not None)
    if authored:
        z, findings = _pipe_vertex_z(duct, path, storey.elevation.meters, prefix="duct")
        if z is not None:
            return z, findings
        return [], findings
    base = _derived_base_z(model, duct, storey, floor)
    return [base + depth_m / 2.0] * len(path), []


def _containing_floor(model: ResolvedModel, storey_tag: str, direction: str,
                      point: tuple[float, float], fallback):
    """Find the same-direction FloorSystem containing ``point`` on this storey.

    Siblings from the same x-spanning deck split share a joist ``direction``; a duct that
    crosses the split boundary needs the floor under each segment, not the one named by
    ``floor_ref`` alone. Falls back to ``fallback`` (the named ``floor_ref``'s floor) when
    no sibling's deck outline contains the point — e.g. a duct that briefly runs outside
    any deck footprint."""
    for f in model.floors:
        if f.storey != storey_tag or f.direction != direction or not f.deck_outline:
            continue
        (x0, y0), (x1, y1) = bbox(list(f.deck_outline))
        if x0 - 1e-6 <= point[0] <= x1 + 1e-6 and y0 - 1e-6 <= point[1] <= y1 + 1e-6:
            return f
    return fallback


def _bay_occupancy(model: ResolvedModel, duct: DuctRun, storey_tag: str,
                   path: list[tuple[float, float]], floor, width_m: float, depth_m: float,
                   z: list[float]) -> tuple[tuple[str, ...], tuple[tuple[float, float], ...],
                                            bool]:
    conflicts: list[str] = []
    crossings: list[tuple[float, float]] = []
    depth_ok = True
    if floor is None:
        return (), (), True
    # Each segment validates against whichever sibling FloorSystem (same storey, same joist
    # direction) contains its midpoint, so a duct spanning a split deck resolves against
    # both halves instead of reporting UNKNOWN past the named floor_ref's edge.
    for k, (a, b) in enumerate(zip(path, path[1:], strict=False)):
        midpoint = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        seg_floor = _containing_floor(model, storey_tag, floor.direction, midpoint, floor)
        system = model.plan.by_tag(seg_floor.tag)
        bearing_walls = [model.wall(tag)
                         for tag in getattr(system.joists, "bearing_refs", ())]
        bearing_walls = _bearing_lines(model, [w for w in bearing_walls if w is not None])
        spacing_m = (system.joists.spacing.meters if system.joists.spacing is not None
                     else _DEFAULT_SPACING_M)
        seg_conflicts, seg_crossings, seg_depth_ok = duct_bay_occupancy(
            [a, b], width_m, depth_m, duct.routing, seg_floor, bearing_walls, spacing_m,
            z_m=(z[k], z[k + 1]),
        )
        conflicts.extend(seg_conflicts)
        crossings.extend(seg_crossings)
        depth_ok = depth_ok and seg_depth_ok
    return tuple(conflicts), tuple(crossings), depth_ok


def _bearing_lines(model: ResolvedModel, named: list) -> list:
    """The named walls and every wall continuing them: ``bearing_refs`` names one per line."""
    out = {wall.tag: wall for wall in named}
    for wall in named:
        (x0, y0), (x1, y1) = wall.axis
        length = math.hypot(x1 - x0, y1 - y0) or 1.0
        for other in model.walls:
            if other.storey == wall.storey and all(
                    abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / length < 0.05
                    for x, y in other.axis):
                out[other.tag] = other
    return list(out.values())


def _emit_wrap(model: ResolvedModel, duct: DuctRun, storey_tag: str,
               path: list[tuple[float, float]], z: list[float],
               diameter_m: float | None) -> None:
    """A round run's stated wrap as its own swept solid, clipped at its wall's sheathing."""
    from typehaus.resolve.duct_standard import duct_standard
    from typehaus.resolve.duct_wrap import wrap_path
    from typehaus.resolve.mep_envelopes import insulation_thickness_m
    from typehaus.resolve.model import ResolvedSolid, SolidSweep
    from typehaus.resolve.sweep import clean_path, sweep_plan_silhouette, sweep_z_extent

    standard, _ = duct_standard(model.plan)
    row = standard.insulation(duct.insulation) if standard is not None else None
    thickness = (row.thickness.meters if row is not None else
                 insulation_thickness_m(duct.insulation) if duct.insulation else None)
    if diameter_m is None or not thickness:
        return
    points = wrap_path(model, duct.tag, clean_path(
        [(p[0], p[1], zi) for p, zi in zip(path, z, strict=False)]))
    if len(points) < 2:
        return
    sweep = SolidSweep(path=tuple(points),
                       profile=round_profile(diameter_m / 2.0 + thickness, PIPE_FACETS))
    z0, z1 = sweep_z_extent(sweep)
    model.solids.append(ResolvedSolid(
        uid=f"{duct.uid or duct.tag}-wrap", tag=f"{duct.tag}-WRAP", storey=storey_tag,
        category="insulation_wrap", outline=sweep_plan_silhouette(sweep), z0_m=z0, z1_m=z1,
        sweep=sweep))


def resolve_duct_run(model: ResolvedModel, duct: DuctRun, storey,
                     emit_solids, *, collar_fed: bool = False) -> list[Finding]:
    """Validate one run, give it elevations and a swept solid, and record it.

    ``emit_solids`` is ``resolve.mep._emit_run_solids`` passed in rather than imported:
    ``mep.py`` is the module every call site already imports and it owns that emitter, so
    taking it as an argument keeps the dependency running one way (mep -> mep_ducts) and
    the import cycle unwritten.
    """
    path = [p.xy_m for p in duct.path]
    if len(path) < 2:
        return [Finding(
            severity=Severity.ERROR, check_id="integrity.duct_run_path",
            message=f"duct run {duct.tag} needs >= 2 path points", element_tags=(duct.tag,),
            result=Result.FAIL,
        )]
    section, findings = _duct_section(duct)
    if section is None:
        return findings
    width_m, depth_m, diameter_m = section
    floor = (next((f for f in model.floors if f.tag == duct.floor_ref), None)
             if duct.floor_ref else None)
    z, z_findings = _duct_vertex_z(model, duct, path, storey, floor, depth_m)
    findings.extend(z_findings)
    if not z:
        return findings
    # The floor_ref names the floor; its siblings are on ITS storey, not the duct's. Graded
    # where each leg actually is: one hanging below the floor occupies no bay.
    conflicts, crossings, depth_ok = _bay_occupancy(
        model, duct, floor.storey if floor is not None else storey.tag, path, floor,
        width_m, depth_m, z)
    authored = len(path)
    # Indices name AUTHORED vertices: a path edit that inserts or drops a vertex (a UI
    # write-back patches `path` alone) shifts them silently, so re-read them after one.
    bad = sorted({i for i in duct.adjustable_elbows
                  if not 0 < i < authored - (0 if collar_fed else 1)})
    if bad:
        findings.append(Finding(
            severity=Severity.ERROR, check_id="integrity.duct_adjustable_elbows",
            message=f"{duct.tag}: adjustable_elbows {bad} name no interior turn of its "
                    f"{authored}-vertex path (an end takes one only where it drops onto a "
                    "collar)", element_tags=(duct.tag,), result=Result.FAIL))
    if duct.end_terminal_ref is not None:
        from typehaus.resolve.terminal_necks import terminal_inlet

        inlet = terminal_inlet(model, duct.end_terminal_ref)
        terminal = model.plan.by_tag(duct.end_terminal_ref)
        if inlet is None or getattr(terminal, "duct_ref", None) != duct.tag:
            return findings + [Finding(
                severity=Severity.ERROR, check_id="integrity.duct_terminal_ref",
                message=f"{duct.tag}: end_terminal_ref needs a terminal "
                        "with an inlet naming this duct",
                element_tags=(duct.tag, duct.end_terminal_ref), result=Result.FAIL)]
        z[-1] = inlet[0][2]
        catalog = next(t for t in model.plan.library.register_types if t.tag == terminal.type_ref)
        straight = catalog.neck.inlet.straight_length
        if straight is not None:
            approach = (path[-1][0] + inlet[1][0] * straight.meters,
                        path[-1][1] + inlet[1][1] * straight.meters)
            # Keep this inside the authored last leg; never silently reroute around a wall.
            from typehaus.resolve.mep_soffit import plan_distance_to_segment

            distance, _ = plan_distance_to_segment(approach, path[-2], path[-1])
            if distance > 1e-6 or length(sub(path[-2], path[-1])) <= straight.meters:
                return findings + [Finding(
                    severity=Severity.ERROR, check_id="integrity.duct_terminal_ref",
                    message=f"{duct.tag}: final leg cannot contain the terminal's level approach",
                    element_tags=(duct.tag, duct.end_terminal_ref), result=Result.FAIL)]
            path.insert(-1, approach)
            z.insert(-1, z[-1])
    # After the terminal's approach (inserted before the last vertex) and its inlet z.
    adjustable = tuple((path[j][0], path[j][1], z[j]) for i in duct.adjustable_elbows
                       if 0 < i < authored
                       for j in [len(path) - 1 if i == authored - 1 else i])
    if collar_fed:
        from typehaus.resolve.terminal_drops import drop_onto_collars

        drop_onto_collars(model, duct.tag, path, z, (diameter_m, width_m, depth_m))
    developed = sum(
        math.hypot(length(sub(path[i], path[i + 1])), z[i + 1] - z[i])
        for i in range(len(path) - 1))
    profile = (round_profile(diameter_m / 2.0, PIPE_FACETS) if diameter_m is not None
               else rect_profile(width_m, depth_m))
    emit_solids(model, duct.uid or duct.tag, duct.tag, storey.tag, path, z, profile,
                f"duct_{duct.system.value}")
    _emit_wrap(model, duct, storey.tag, path, z, diameter_m)
    model.ducts.append(ResolvedDuct(
        uid=duct.uid, tag=duct.tag, storey=storey.tag, system=duct.system.value,
        path=path, width_m=width_m, depth_m=depth_m, routing=duct.routing.value,
        floor_ref=duct.floor_ref, crossings=crossings, conflicts=conflicts,
        depth_ok=depth_ok, design_cfm=duct.design_cfm, diameter_m=diameter_m,
        z_m=tuple(z), length_m=developed, material=duct.material,
        insulation=duct.insulation, soffit_ref=duct.soffit_ref,
        adjustable_points=adjustable,
    ))
    return findings
