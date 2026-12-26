"""Hold authored plumbing endpoints to each fixture's declared connection stations."""

from __future__ import annotations

from math import dist, hypot

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.mep._format import plan_point
from typehaus.checks.mep.run_ends import delta_words, end_name, end_place, reach_text
from typehaus.checks.mep.run_moves import height_from
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model import Service
from typehaus.model.placeables import ServicePort
from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_sleeves import placed_port_point
from typehaus.resolve.model import ResolvedPipeRun

CHECK_ID = "mep.fixture_port_connection"
PLUMBING_SERVICES = (Service.DRAIN, Service.WATER_HOT, Service.WATER_COLD)


@check(Tier.INTEGRITY, CHECK_ID)
def fixture_port_connection(ctx: CheckContext) -> list[Finding]:
    """Grade plan and elevation independently; missing elevations cannot establish a joint.

    Fixtures and appliances alike: a washer's inlet is the same kind of station as a lav's.
    A port with a ``hose_length`` is reached by the product's own connector, so it passes
    when a serving endpoint lies within that reach instead of on the port.
    """
    library = ctx.plan.library
    types = {entry.tag: entry for entry in (*library.fixture_types, *library.appliance_types)}
    storeys = {element.tag: storey for storey in ctx.plan.storeys
               for element in ctx.plan.storey_elements(storey.tag)}
    preferences = ctx.preferences.plumbing
    drain_runs = {run.tag: run for run in ctx.model.pipe_runs if run.system == Service.DRAIN.value}
    out: list[Finding] = []
    placeables = (*ctx.plan.elements_of_kind("Fixture"), *ctx.plan.elements_of_kind("Appliance"))
    for fixture in placeables:
        fixture_type = types.get(fixture.type_ref)
        if fixture_type is None:
            continue
        # ``drain_position`` overrides the type's first DRAIN port, the one the drain derives from.
        first_drain = next((p for p in fixture_type.ports if p.service is Service.DRAIN), None)
        for port in fixture_type.ports:
            if port.service not in PLUMBING_SERVICES:
                continue
            point = placed_port_point(ctx.model, fixture.tag, port)
            if point is None:
                continue
            tags = (fixture.tag, port.tag)
            if port is first_drain and fixture.drain_position is not None:
                drift = dist(fixture.drain_position.xy_m, point[:2])
                if drift > preferences.fixture_port_exact_tolerance_in * M_PER_IN:
                    out.append(failed(
                        CHECK_ID, f"{fixture.tag} authored drain_position drifts "
                        f'{drift / M_PER_IN:.2f}" from DRAIN port {port.tag}: the port is '
                        f"{delta_words(fixture.drain_position.xy_m, point)} of it", tags,
                        fix=f"set drain_position to {plan_point(point)}, where the type puts it"))
            # The rough-in for a hose is the open receptor. The trap arm starts
            # downstream and its endpoint is not a hose connection.
            receptor_ref = getattr(fixture, "drain_receptor_ref", None)
            if port is first_drain and receptor_ref is not None:
                z = point[2] + storeys[fixture.tag].elevation.meters
                out.append(_open_receptor_connection(
                    (*point[:2], z), port, tags, receptor_ref,
                    drain_runs.get(receptor_ref)))
                continue
            runs = [run for run in ctx.model.pipe_runs
                    if fixture.tag in run.serves and run.system == port.service.value]
            if not runs:
                continue
            # Runs can be authored on another storey; compare absolute project elevations.
            point = (*point[:2], point[2] + storeys[fixture.tag].elevation.meters)
            storey = storeys[fixture.tag].tag
            endpoints = [(run, index, (*run.path[index], run.z_m[index]))
                         for run in runs if len(run.path) >= 2 and len(run.z_m) == len(run.path)
                         for index in (0, len(run.path) - 1)]
            nearest = min(endpoints, key=lambda end: dist(end[2], point), default=None)
            detail = (f"nearest endpoint is {end_name(ctx, *nearest[:2])} at "
                      f"{end_place(ctx, *nearest[:2])}, "
                      f'{dist(nearest[2], point) / M_PER_IN:.2f}" away'
                      if nearest is not None else "no serving endpoint has a resolved elevation")
            message = (f"{fixture.tag} {port.service.value} port {port.tag} at "
                       f"{plan_point(point)}, {height_from(ctx, storey, point[2])}: {detail}")
            if port.hose_length is not None:
                reach = port.hose_length.meters
                matching = next((run.tag for run, _i, end in endpoints
                                 if dist(end, point) <= reach), None)
                message += f'; {port.hose_length.meters / M_PER_IN:.1f}" connector'
            else:
                tolerance = (preferences.fixture_port_exact_tolerance_in if port.is_exact()
                             else preferences.fixture_port_approximate_tolerance_in) * M_PER_IN
                matching = next((run.tag for run, _i, end in endpoints
                                 if hypot(end[0] - point[0], end[1] - point[1]) <= tolerance
                                 and abs(end[2] - point[2]) <= tolerance), None)
            if not port.is_exact():
                out.append(unknown(CHECK_ID, message + "; approximate station", tags))
            elif matching is not None:
                out.append(passed(CHECK_ID, message + f"; connected by {matching}", tags))
            elif nearest is None or port.hose_length is not None:
                out.append(failed(CHECK_ID, message, tags))
            else:
                run, index, end = nearest
                out.append(failed(
                    CHECK_ID, f"{message}. The port is {delta_words(end, point)} of that end",
                    tags, fix=reach_text(ctx, "pipe", run, index, point,
                                         f"{fixture.tag}'s port {port.tag}") or None))
    return out or [not_applicable(CHECK_ID, "no served fixture plumbing ports", ())]


def _open_receptor_connection(
    port_point: tuple[float, float, float],
    port: ServicePort,
    port_tags: tuple[str, str],
    receptor_ref: str,
    receptor: ResolvedPipeRun | None,
) -> Finding:
    tags = (*port_tags, receptor_ref)
    if receptor is None or not receptor.z_m or receptor.z_m[0] is None:
        return failed(CHECK_ID, f"{tags[0]} requires a located drain receptor {receptor_ref}", tags)
    reach_in = dist(port_point, (*receptor.path[0], receptor.z_m[0])) / M_PER_IN
    message = f'{tags[0]} drain hose to {receptor_ref}: {reach_in:.1f}" straight-line reach'
    hose_length = port.hose_length
    if hose_length is None or not port.is_exact():
        return unknown(CHECK_ID, message + ". Confirm the supplied hose and installed route.", tags)
    if reach_in > hose_length.inches:
        return failed(CHECK_ID, message + f' exceeds the {hose_length.inches:.1f}" hose', tags)
    return passed(CHECK_ID, message + f' is within the {hose_length.inches:.1f}" hose', tags)
