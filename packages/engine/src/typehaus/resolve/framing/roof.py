"""Deterministic gable/shed roof framing from resolved roof planes (M3).

Two declarative framing modes, chosen per roof assembly's STRUCTURE ``FramingSpec``:

* **rafter** (default) — plain sloped members spanning eave→ridge (a shed's, low eave→high
  edge: ``rafter_runs``). The eave birdsmouth is
  part of the rafter's own solid: a :class:`~typehaus.resolve.model.SeatCut` on the member,
  which ``geometry_members.member_solid`` turns into a notched ``GSweep`` every emitter
  reads. It was an annotation string, then a separate ``seat_cut`` block occupying the same
  volume twice; it is now geometry, stated once.
* **truss** — a fabricated top-chord + bottom-chord + web assembly with a *raised heel* at
  the eave bearing, so full insulation depth carries over the top plate. The heel lift of the
  roof surface is applied during the envelope stage (``roof_geometry.apply_truss_heel_lift``),
  so the plane this module frames to is already final. The two end trusses are gable-end
  trusses carrying the rake overhang (``roof_gable``).

Also resolves an authored ridge :class:`Beam` (WP4) for *rafter* roofs, seated one of two ways
(``Roof.ridge_seat``). **Hung:** each rafter is trimmed back by half the beam's width, cut plumb
at the beam's face and hung there on a sloped hanger, with the beam's top flush with the rafter
tops. **Bearing:** the rafters run to the centreline and sit on the Beam as a double-beveled
plate (``roof_ridge_closure``). ``checks/structural/ridge.py`` grades both. A truss roof carries
its own ridge, so it emits no ridge Beam advisory.
"""

from __future__ import annotations

import math
from dataclasses import replace

from typehaus.findings import Finding, Result, Severity, element_error
from typehaus.model.assembly import FramingSpec
from typehaus.model.enums import ConditionKind, LayerFunction
from typehaus.model.floors import FloorSystem
from typehaus.model.spatial import Roof
from typehaus.model.structure import Beam
from typehaus.quantities import M_PER_IN, inch
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.rafter_runs import rafter_runs, runs_per_station
from typehaus.resolve.framing.ridge_board import ridge_boards
from typehaus.resolve.framing.roof_ceiling_joists import ceiling_joists
from typehaus.resolve.framing.roof_eave import eave_blocking
from typehaus.resolve.framing.roof_gable import (
    build_truss_layout,
    gable_end_members,
    is_gable_end_position,
    roof_framing_stock,
    truss_member,
)
from typehaus.resolve.framing.roof_gable_edge import edge_overhang_m, gable_edges, on_gable
from typehaus.resolve.framing.roof_lines import EXTRA_RAFTER_KEY, extra_rafter_lines
from typehaus.resolve.framing.roof_opening import frame_roof_openings
from typehaus.resolve.framing.roof_rakes import rafter_rakes
from typehaus.resolve.framing.roof_ridge_closure import (
    RIDGE_CLOSURE_CONNECTION,
    RIDGE_PLATE_CONNECTION,
    plate_ring,
    ridge_closures,
)
from typehaus.resolve.framing.roof_stiffeners import bearing_stiffeners
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.model import (
    BoundaryCondition,
    FramedMember,
    ResolvedModel,
    ResolvedRoof,
    SeatCut,
)
from typehaus.resolve.roof_bearing import resolved_bearings
from typehaus.resolve.roof_geometry import (
    ridge_beam_top_m,
    ridge_seat_plumb_m,
    roof_ridge_coordinate,
    roof_slope_factor,
    roof_structure_framing,
    roof_structure_plumb_depth_m,
)

_RAFTER_CONNECTION = {"hung": "ridge:adjustable-slope-hanger;eave:birdsmouth",
                      "bearing": f"{RIDGE_PLATE_CONNECTION};eave:birdsmouth",
                      "board": "ridge:board;eave:birdsmouth"}
_SHED_CONNECTION = "eave:birdsmouth"  # no ridge to hang from: the head bears on the high wall
_RIDGE_DETAIL = {"hung": "lvl-ridge-hanger", "bearing": "ridge-beveled-plate"}
# How much of a beam's run its declared bearing walls may miss and still read as
# continuous support. A stud bay — below it the beam is bridging a gap no wider than
# the plate already spans, above it there is a real span the refs are not describing.
_SUPPORT_GAP_TOL_M = inch(16.0).meters


def frame_roofs(model: ResolvedModel) -> list[Finding]:
    """Attach roof-plane framing (rafters or trusses) at the assembly's spacing."""
    findings: list[Finding] = []
    framed: list[ResolvedRoof] = []
    for roof in model.roofs:
        spec = roof_structure_framing(model, roof)
        if spec is not None and spec.roof_frame == "truss":
            findings += extra_rafter_lines(_roof_element(model, roof), [], trussed=True)[1]
            if roof.form == "shed":
                findings.append(element_error(
                    "integrity.roof_truss_form", f"roof {roof.tag} is a shed framed in trusses, "
                    "and the only truss drawn here is a symmetric gable: no truss is laid. Frame "
                    "it with rafters", roof.tag))
                framed.append(roof)
                continue
            framed.append(replace(roof, members=_frame_trusses(model, roof, spec)))
            continue
        gables = gable_edges(model, roof)
        rafters, line_findings = _roof_rafters(model, roof, gables)
        findings.extend(line_findings)
        beams, beam_findings = _resolve_ridge_beams(model, roof)
        findings.extend(beam_findings)
        beam_member = beams[0] if beams else None
        element = _roof_element(model, roof)
        seat = element.ridge_seat if element is not None else "hung"
        if beam_member is not None:
            if seat == "hung":
                beam_width_m = cross_section(beam_member.profile).width_m
                rafters = tuple(_trim_rafter_to_beam(r, roof, beam_width_m) for r in rafters)
            model.conditions.append(_ridge_condition(roof, beam_member, seat))
        rafters = _seat_rafters(model, roof, rafters)
        connection = _SHED_CONNECTION if roof.form == "shed" else _RAFTER_CONNECTION[seat]
        rafters = tuple(replace(r, connection=connection) for r in rafters)
        stock = roof_framing_stock(model.plan)
        rafters, rakes = rafter_rakes(roof, rafters, stock)
        blocks = eave_blocking(roof, element.eave_blocking if element else None, rafters, gables,
                               _eave_plumb_cuts(model, roof), _bearing_plate_top(model, roof))
        if seat == "bearing":
            blocks += _segment_closures(model, roof, rafters, beams, stock, gables)
            findings += _shallow_closure(roof, blocks, stock.ridge_closure_member)
        members = (rafters + bearing_stiffeners(rafters, beam_member is not None, stock) + blocks
                   + beams + rakes + ceiling_joists(model, roof, rafters))
        # ``replace`` (not reconstruction) so bearing_z_m / layer_edge_setbacks survive.
        framed.append(replace(roof, members=members))
    model.roofs = frame_roof_openings(model, framed)
    return findings + ridge_boards(model)  # after the openings: a dormer's ties are framed there


def _segment_closures(model, roof, rafters, beams, stock, gables) -> tuple[FramedMember, ...]:
    """Ridge closures per beam segment, over the rafters that land on that segment."""
    axis = 0 if roof.ridge_direction == "x" else 1
    out: list[FramedMember] = []
    for index, beam in enumerate(beams):
        lo, hi = sorted((beam.p0[axis], beam.p1[axis]))
        own = tuple(r for r in rafters if lo - 1e-6 <= r.p1[axis] <= hi + 1e-6)
        ends = tuple(g for g in gables if lo - 1e-6 <= g.end <= hi + 1e-6)
        for block in ridge_closures(roof, own, beam, roof_structure_plumb_depth_m(model, roof),
                                    _pitch(roof), stock.ridge_closure_member, ends):
            out.append(block if index == 0 else replace(
                block, child_key=f"{block.child_key}-s{index}"))
    return tuple(out)


def _shallow_closure(roof, blocks, stock: str) -> list[Finding]:
    """The closure is ripped from its stock, so a deeper block cannot be cut."""
    need = max((v for block in blocks if block.connection == RIDGE_CLOSURE_CONNECTION
                for _u, v in block.section_ring or ()), default=0.0)
    if need <= cross_section(stock).depth_m + 1e-6:
        return []
    return [Finding(
        severity=Severity.WARN, check_id="structural.ridge_support", result=Result.UNKNOWN,
        message=f"roof {roof.tag}: its ridge closure blocks are {need / M_PER_IN:.1f}\" deep and "
                f"cannot be cut from {stock}. State a deeper "
                "RoofFramingStandard.ridge_closure_member", element_tags=(roof.tag,))]


def _pitch(roof: ResolvedRoof) -> float:
    return math.sqrt(max(roof_slope_factor(roof) ** 2 - 1.0, 0.0))


def _roof_element(model: ResolvedModel, roof: ResolvedRoof) -> Roof | None:
    element = model.plan.by_tag(roof.tag)
    return element if isinstance(element, Roof) else None


# --- rafter mode -------------------------------------------------------------------------

def _roof_rafters(model: ResolvedModel, roof: ResolvedRoof, gables
                  ) -> tuple[tuple[FramedMember, ...], list[Finding]]:
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    if assembly is None:
        return (), extra_rafter_lines(_roof_element(model, roof), [])[1]
    structure = next((layer for layer in assembly.layers
                      if layer.function is LayerFunction.STRUCTURE
                      and layer.framing is not None), None)
    if structure is None or structure.framing is None:
        return (), extra_rafter_lines(_roof_element(model, roof), [])[1]
    spacing = (structure.framing.spacing or DEFAULT_SPACING).meters
    depth = structure.thickness.meters
    profile = structure.framing.member
    # Stations repeat along the ridge over the *bearing walls'* extent, not the footprint,
    # whose rake edges lap the cladding: no rafter is centred out on the rake.
    along_low, along_high = _bearing_along_extent(model, roof)
    # Rafters repeat along the ridge and span perpendicular to it.
    count = int(round((along_high - along_low) / spacing))
    positions = [min(along_high, along_low + index * spacing) for index in range(count + 1)]
    if positions[-1] < along_high - 1e-9:
        positions.append(along_high)
    # End rafters sit fully inside the bearing extent: inset by half the member's width.
    half_width = cross_section(profile).width_m / 2.0
    if len(positions) >= 2 and along_high - along_low > 2.0 * half_width:
        positions[0] = along_low + half_width
        positions[-1] = along_high - half_width
    regular = runs_per_station(roof) * len(positions)
    extra, findings = extra_rafter_lines(_roof_element(model, roof), positions)
    positions = positions + extra  # last, so every regular line keeps its child key
    members: list[FramedMember] = []
    # The IR's vertical extent is the TRUE plumb depth, so every solid has the joist's real
    # perpendicular depth and the birdsmouth notch is real (decision #109).
    plumb = depth * roof_slope_factor(roof)
    for index, run in enumerate(rafter_runs(roof, positions, _eave_plumb_cuts(model, roof))):
        if index < regular and on_gable(gables, roof, run.foot, run.head, half_width):
            continue
        length = math.hypot(run.head[0] - run.foot[0], run.head[1] - run.foot[1],
                            run.head_z_m - run.foot_z_m)
        members.append(FramedMember(
            roof.uid, f"rafter-{index:03d}" if index < regular
            else f"{EXTRA_RAFTER_KEY}{index - regular:02d}", "rafter", profile, run.foot, run.head,
            run.foot_z_m - plumb, run.foot_z_m, length,
            z0_end_m=run.head_z_m - plumb, z1_end_m=run.head_z_m,
        ))
    return tuple(members), findings


def _eave_plumb_cuts(model: ResolvedModel, roof: ResolvedRoof) -> tuple[float | None, float | None]:
    """Plumb-cut plane per eave side (low, high): the bearing wall's stud exterior face.

    Only a zero-overhang eave is cut — an authored overhang means the tails carry it, and
    cutting them at the wall would amputate the eave. ``None`` = leave that side's tails
    at the footprint edge.
    """
    element = _roof_element(model, roof)
    if element is None:
        return (None, None)
    span_ax = 1 if roof.ridge_direction == "x" else 0
    eave_edges = ("south", "north") if roof.ridge_direction == "x" else ("west", "east")
    # Only a WALL has a stud face to plumb-cut to. A canopy header is a beam: its eave
    # tail stops at the footprint edge, which is where a zero-overhang beam-borne eave
    # genuinely ends — there is no cladding standing proud of it to lap.
    walls = [b.wall for b in resolved_bearings(model, element.bearing_refs) if b.wall is not None]
    if not walls:
        return (None, None)
    coords = [point[span_ax] for point in roof.footprint]
    cuts: list[float | None] = []
    for edge_name, bound, outer in ((eave_edges[0], min(coords), min),
                                    (eave_edges[1], max(coords), max)):
        if edge_overhang_m(element, edge_name) > 0.01:
            cuts.append(None)
            continue
        wall = min(walls, key=lambda w: abs(w.axis[0][span_ax] - bound))
        studs = [layer for layer in wall.depth_layers() if layer.function == "structure"]
        faces = [point[span_ax] for layer in studs for point in layer.polygon]
        cuts.append(outer(faces) if faces else None)
    return (cuts[0], cuts[1])


def _bearing_along_extent(model: ResolvedModel, roof: ResolvedRoof) -> tuple[float, float]:
    """The bearing walls' extent along the ridge axis (footprint extremes fallback).

    The same technique ``_frame_trusses`` uses: rafter stations come from the walls that
    carry them, not from a footprint that laps the cladding at the rakes.
    """
    xs = [point[0] for point in roof.footprint]
    ys = [point[1] for point in roof.footprint]
    fallback = ((min(xs), max(xs)) if roof.ridge_direction == "x" else (min(ys), max(ys)))
    element = _roof_element(model, roof)
    if element is None:
        return fallback
    ridge_ax = 0 if roof.ridge_direction == "x" else 1
    lo = hi = None
    for bearing in resolved_bearings(model, element.bearing_refs):
        r0, r1 = bearing.axis[0][ridge_ax], bearing.axis[1][ridge_ax]
        low, high = min(r0, r1), max(r0, r1)
        lo = low if lo is None else min(lo, low)
        hi = high if hi is None else max(hi, high)
    if lo is None or hi is None or hi - lo <= 1e-9:
        return fallback
    return lo, hi


def _seat_rafters(
    model: ResolvedModel, roof: ResolvedRoof, rafters: tuple[FramedMember, ...]
) -> tuple[FramedMember, ...]:
    """Give every rafter its low-end birdsmouth, as part of its own solid.

    The heel is the bearing's outer face; the seat runs inward to where the rafter's
    underside meets the plate top. Both are read off the rafter as resolved, so the seat is
    what the plane (``rafter_seat.rafter_eave_z_m``) actually gives, not the input restated.
    A ``SeatCut`` on the member, not a block beside it: ``member_solid`` notches it.
    """
    plate_top = _bearing_plate_top(model, roof)
    element = _roof_element(model, roof)
    if plate_top is None or not rafters or element is None:
        return rafters
    span_ax = 1 if roof.ridge_direction == "x" else 0
    spans = [bearing.support_span(span_ax)
             for bearing in resolved_bearings(model, element.bearing_refs)]
    seated: list[FramedMember] = []
    for rafter in rafters:
        seat = _rafter_seat(rafter, plate_top, spans, span_ax)
        seated.append(rafter if seat is None else replace(rafter, seat=seat))
    return tuple(seated)


def _rafter_seat(rafter: FramedMember, plate_top: float, spans, span_ax: int) -> SeatCut | None:
    """The birdsmouth at ``rafter.p0`` (its eave end) on the support under it, or None."""
    (ex, ey), (rx, ry) = rafter.p0, rafter.p1
    run = math.hypot(rx - ex, ry - ey)
    along = rafter.p1[span_ax] - rafter.p0[span_ax]
    if run < 1e-9 or abs(along) < 1e-9 or rafter.z0_end_m is None or not spans:
        return None
    inward = along > 0
    # The support whose outer face lies nearest the eave end: the heel sits on it.
    lo, hi = min(spans, key=lambda span: abs(span[0 if inward else 1] - rafter.p0[span_ax]))
    outer, inner = (lo, hi) if inward else (hi, lo)
    heel_t = (outer - rafter.p0[span_ax]) / along
    if not -1e-6 <= heel_t < 0.5:
        return None
    heel_t = max(heel_t, 0.0)
    slope = (rafter.z0_end_m - rafter.z0_m) / run
    underside_at_heel = rafter.z0_m + slope * run * heel_t
    if slope <= 1e-9 or underside_at_heel >= plate_top - 1e-9:
        return None  # the underside clears the plate: nothing to notch
    heel = (ex + (rx - ex) * heel_t, ey + (ry - ey) * heel_t)
    return SeatCut(plate_top_z_m=plate_top, heel=heel,
                   seat_run_m=(plate_top - underside_at_heel) / slope,
                   bearing_run_m=abs(inner - outer))


def _bearing_plate_top(model: ResolvedModel, roof: ResolvedRoof) -> float | None:
    """Top-plate elevation the roof bears on.

    ``ResolvedRoof.bearing_z_m`` carries it since eave_z_m became the deck plane; the
    bearing-wall scan remains as a fallback for directly-constructed roofs in tests.
    """
    if roof.bearing_z_m is not None:
        return roof.bearing_z_m
    element = _roof_element(model, roof)
    if element is None:
        return roof.eave_z_m
    tops = [w.z1_m for tag in element.bearing_refs if (w := model.wall(tag)) is not None]
    return max(tops) if tops else roof.eave_z_m


# --- truss mode --------------------------------------------------------------------------

def _frame_trusses(
    model: ResolvedModel, roof: ResolvedRoof, spec: FramingSpec
) -> tuple[FramedMember, ...]:
    """Raised-heel trusses: **one member per truss**, plus the gable ends' rake framing.

    A truss is bought and set as one plated assembly, so it is resolved, billed and exported
    as one member (``roof_gable.truss_member``) rather than as its chords, webs and heel —
    the same call ``FloorSystem`` already makes for an open-web floor truss. The roof plane
    arrives already lifted by its raised heel (``apply_truss_heel_lift`` in the envelope
    stage), so the member's top rides ``roof.ridge_z_m`` with no heel arithmetic here. The
    two end stations are gable-end drop trusses with rake framing (``roof_gable``).
    Emits nothing if the bearing geometry cannot be resolved.
    """
    layout = build_truss_layout(model, roof, spec)
    if layout is None:
        return ()
    members: list[FramedMember] = []
    for ti, pos in enumerate(layout.positions):
        tag = f"truss-{ti:03d}"
        if is_gable_end_position(layout, ti):
            members.extend(gable_end_members(layout, ti, tag))
            continue
        members.append(truss_member(layout, pos, tag))
    return tuple(members)


# --- ridge beam (rafter roofs) -----------------------------------------------------------

def _find_ridge_beams(
    model: ResolvedModel, roof: ResolvedRoof,
) -> list[tuple[Beam, tuple[float, float], tuple[float, float]]]:
    """Every authored Beam whose node axis lies on the ridge line, in order along it.

    Matches on the infinite line (constant x for a "y"-running ridge, constant y for an
    "x"-running ridge), not on endpoints: a ridge may come in segments, post to post. A beam
    a floor's joists bear on is a floor beam that merely shares the line, never the ridge.
    A shed has no ridge line, so a beam under its middle stays an ordinary beam.
    """
    axis = 1 if roof.ridge_direction == "x" else 0
    ridge_const = roof_ridge_coordinate(roof)
    if ridge_const is None:
        return []
    nodes = {e.tag: e.position.xy_m for e in model.plan.storey_elements(roof.storey)
             if e.element_kind == "Node"}
    floor_refs = {ref for e in model.plan.all_elements()
                  if isinstance(e, FloorSystem) and e.joists is not None
                  for ref in e.joists.bearing_refs}
    found = []
    for element in model.plan.storey_elements(roof.storey):
        if not isinstance(element, Beam) or element.tag in floor_refs:
            continue
        start, end = nodes.get(element.start_node), nodes.get(element.end_node)
        if start is None or end is None:
            continue
        if (abs(start[axis] - ridge_const) < 1e-6 and abs(end[axis] - ridge_const) < 1e-6):
            found.append((element, start, end))
    return sorted(found, key=lambda item: min(item[1][1 - axis], item[2][1 - axis]))


def _resolve_ridge_beams(
    model: ResolvedModel, roof: ResolvedRoof
) -> tuple[tuple[FramedMember, ...], list[Finding]]:
    found = _find_ridge_beams(model, roof)
    if not found:
        if roof.form != "gable" or getattr(_roof_element(model, roof), "ridge_seat", "") == "board":
            return (), extra_rafter_lines(_roof_element(model, roof), [])[1]
        return (), [Finding(
            severity=Severity.WARN, check_id="structural.ridge_support",
            message=f"roof {roof.tag} has no authored ridge Beam — the ridge line has "
                    "no modeled support member (advisory, not engineering)",
            element_tags=(roof.tag,), result=Result.UNKNOWN,
        )]
    plumb = ridge_seat_plumb_m(model, roof)
    bearing = plumb is not None and roof.form == "gable"
    members = []
    for index, (beam, start, end) in enumerate(found):
        section = cross_section(beam.size)
        depth = section.depth_m
        z1 = ridge_beam_top_m(roof, section.width_m, plumb)
        length = math.hypot(end[0] - start[0], end[1] - start[1])
        # The first segment keeps the historical key, so a one-piece ridge is unchanged.
        key = "ridge-beam" if index == 0 else f"ridge-beam-{index}"
        members.append(FramedMember(
            beam.uid, key, "ridge_beam", beam.size, start, end, z1 - depth, z1, length,
            continuously_supported=_continuously_supported(model, beam, start, end),
            connection=RIDGE_PLATE_CONNECTION if bearing else None,
            section_ring=plate_ring(section.width_m, depth, _pitch(roof)) if bearing else None,
        ))
    return tuple(members), []


def _continuously_supported(
    model: ResolvedModel, beam: Beam, start: tuple[float, float], end: tuple[float, float],
) -> bool:
    """Do the walls this beam declares bearing on cover its whole run?

    A beam held up everywhere is spanning nowhere, so it may be butt-spliced over any bearing
    point and bought in stock lengths, and it is tied down at a pitch rather than at two ends
    (see ``FramedMember.continuously_supported``). One that reaches between supports is
    neither of those things.

    The refs are the authored claim; this measures whether they actually reach. A bearing line
    written as three wall segments is easy to leave a third of a gap in — catlin's
    ``RB-HOUSE`` named W-A-C1 and W-A-C2 and omitted W-A-C1B, the middle 3'-9", for a year.
    """
    axis = 0 if abs(end[0] - start[0]) >= abs(end[1] - start[1]) else 1
    lo, hi = sorted((start[axis], end[axis]))
    spans: list[tuple[float, float]] = []
    for ref in beam.bearing_refs:
        wall = model.wall(ref)
        if wall is None:
            continue
        (w0, w1) = wall.axis
        spans.append(tuple(sorted((w0[axis], w1[axis]))))  # type: ignore[arg-type]
    if not spans:
        return False
    reach = lo
    for span_lo, span_hi in sorted(spans):
        if span_lo > reach + _SUPPORT_GAP_TOL_M:
            return False  # a gap: the beam spans it, whatever the refs claim
        reach = max(reach, span_hi)
    return reach >= hi - _SUPPORT_GAP_TOL_M


def _trim_rafter_to_beam(rafter: FramedMember, roof: ResolvedRoof,
                         beam_width_m: float) -> FramedMember:
    """Pull the rafter's ridge end back by half the beam width, staying on the roof plane.

    Interpolates along the member's own endpoint elevations (both already on the roof
    plane) rather than off ``roof.eave_z_m`` — the plumb-cut tail starts inboard of the
    footprint edge, where the plane is already above the eave elevation.
    """
    ex, ey = rafter.p0
    rx, ry = rafter.p1
    dx, dy = rx - ex, ry - ey
    horiz_run = math.hypot(dx, dy)
    trim = min(beam_width_m / 2.0, horiz_run * 0.5)
    if horiz_run < 1e-9 or trim <= 0.0:
        return rafter
    fraction = (horiz_run - trim) / horiz_run
    new_p1 = (ex + dx * fraction, ey + dy * fraction)
    ridge_top = rafter.z1_end_m if rafter.z1_end_m is not None else roof.ridge_z_m
    new_top = rafter.z1_m + (ridge_top - rafter.z1_m) * fraction
    depth = rafter.z1_m - rafter.z0_m
    new_bottom = new_top - depth
    new_length = math.hypot(new_p1[0] - ex, new_p1[1] - ey, new_top - rafter.z1_m)
    return replace(rafter, p1=new_p1, length_m=new_length, z0_end_m=new_bottom, z1_end_m=new_top)


def _ridge_condition(roof: ResolvedRoof, beam_member: FramedMember,
                     seat: str) -> BoundaryCondition:
    assemblies = (roof.assembly,)
    return BoundaryCondition(
        kind=ConditionKind.ROOF_RIDGE, assemblies=assemblies, detail=_RIDGE_DETAIL[seat],
        element_tags=(roof.tag, beam_member.parent_uid), key=f"roof_ridge:{roof.tag}",
    )
