"""Shared MEP derivations — the query API over an already-resolved model.

Not a resolver: nothing here appends to ``ResolvedModel``. These are the geometric
questions both the checks (``mep.wet_wall_occupancy``, ``mep.sleeve_coverage``,
``mep.pipe_sizing``) and the plumbing/HVAC takeoffs ask, split out of ``resolve/mep.py``
at the divider that already marked the seam so the reader and the finding can never
disagree (same invariant as takeoff/hvac.py heating_zones <-> checks/mep/hvac.py).

``resolve/mep.py`` imports from this module, never the other way round: the resolver is
the caller, so the dependency runs resolver -> queries and the ``checks`` <-> ``resolve``
cycle stays broken.

The CONCRETE half moved to ``resolve/mep_concrete.py`` on 2026-09-19 (this file was 622
lines, over AGENTS.md's 500). ``concrete_bands``, ``concrete_crossings`` and
``_CONCRETE_SOLID_CATEGORIES`` are re-exported below so ``routing/obstacles.py``,
``resolve/mep_sleeves.py``, ``resolve/mep.py`` and ``tests/test_concrete_bands.py`` keep
the spelling they were written with. New callers should import from ``mep_concrete``.
"""

from __future__ import annotations

from typehaus.model.enums import DuctRouting, LayerFunction
from typehaus.quantities import M_PER_IN, inch
from typehaus.resolve.bay_edges import BayEdge, bay_edges, edges_over
from typehaus.resolve.bay_edges import faces as edge_faces
from typehaus.resolve.bay_edges import stations as edge_stations
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.geometry import length, sub
from typehaus.resolve.mep_concrete import (  # noqa: F401  (re-exported: see the note above)
    _CONCRETE_SOLID_CATEGORIES,
    concrete_bands,
    concrete_crossings,
)
from typehaus.resolve.mep_crossings import member_window
from typehaus.resolve.mep_tie_ins import drain_tie_ins
from typehaus.resolve.model import (
    EDGE_RIM_PREFIX,
    FramedMember,
    ResolvedConduitRun,
    ResolvedFloor,
    ResolvedModel,
    ResolvedPipeRun,
    Ring,
)

#: Fallback breadth for a bay boundary whose profile the section reader cannot parse. It is
#: solid-sawn 2x, the narrowest thing a floor is ever framed in, so an unparsed profile errs
#: toward a WIDER clear bay and a quieter check rather than a confident false conflict.
_JOIST_BREADTH_FALLBACK_M = inch(1.5).meters
#: What actually bounds a joist bay. ``blocking`` sits BETWEEN joists and ``rim``/``header``
#: run around the perimeter, so none of the three is a bay edge; a ``trimmer`` or a
#: ``sister_joist`` is one, because both are a doubled joist at an opening. So is an edge rim
#: (``EDGE_RIM_PREFIX``), laid on the field's outermost line: it bounds the end bay.
_BAY_EDGE_CATEGORIES = ("joist", "trimmer", "sister_joist")
_PIPE_CAVITY_CLEARANCE_M = inch(0.25).meters  # boring/annular allowance inside a stud bay


def wet_wall_occupancy(run: ResolvedPipeRun, model: ResolvedModel) -> list[dict]:
    """Validate every in-wall segment of a routed run against its declared host wall.

    Returns plain-dict problems (kind, segment, wall, message) — the check turns them
    into findings, the takeoff lists them. Kinds: ``missing_wall`` (ref resolves to no
    wall), ``outside_wall`` (segment escapes the structure footprint), ``too_shallow``
    (cavity cannot take the pipe), ``long_horizontal`` (advisory: horizontal in-wall
    travel beyond one stud bay in a single-layout wall — a staggered wall's continuous
    cavity is exempt, that is its point)."""
    from shapely.geometry import LineString, Point, Polygon

    problems: list[dict] = []
    if not run.wall_refs:
        return problems
    for i in range(len(run.path) - 1):
        wall_tag = run.wall_refs[i] if i < len(run.wall_refs) else None
        if wall_tag is None:
            continue
        seg = (run.path[i], run.path[i + 1])
        wall = model.wall(wall_tag)
        if wall is None:
            problems.append(dict(
                kind="missing_wall", segment=i, wall=wall_tag,
                message=f"{run.tag} segment {i} names missing wall {wall_tag}"))
            continue
        structure = next((ly for ly in wall.layers if ly.function == "structure"), None)
        if structure is None or len(structure.polygon) < 3:
            problems.append(dict(
                kind="outside_wall", segment=i, wall=wall_tag,
                message=f"{run.tag} segment {i}: wall {wall_tag} has no structure layer"))
            continue
        radius = run.diameter_m / 2.0
        footprint = Polygon(structure.polygon)
        vertical = length(sub(seg[0], seg[1])) < 1e-6
        shape = (Point(seg[0]) if vertical else LineString(seg)).buffer(radius)
        if not footprint.buffer(1e-4).contains(shape):
            problems.append(dict(
                kind="outside_wall", segment=i, wall=wall_tag,
                message=(f"{run.tag} segment {i} (Ø{run.diameter_m / 0.0254:.1f}\") leaves "
                         f"the structure footprint of {wall_tag}")))
        cavity = structure.thickness_m - _PIPE_CAVITY_CLEARANCE_M
        if run.diameter_m > cavity + 1e-9:
            problems.append(dict(
                kind="too_shallow", segment=i, wall=wall_tag,
                message=(f"{run.tag} segment {i} Ø{run.diameter_m / 0.0254:.1f}\" exceeds "
                         f"{wall_tag}'s {structure.thickness_m / 0.0254:.1f}\" cavity "
                         f"less {_PIPE_CAVITY_CLEARANCE_M / 0.0254:.2f}\" clearance")))
        if vertical:
            if run.z_m is not None:
                lo, hi = sorted((run.z_m[i], run.z_m[i + 1]))
                if lo < wall.z0_m - 1e-6 or hi > wall.z1_m + 1e-6:
                    problems.append(dict(
                        kind="outside_wall", segment=i, wall=wall_tag,
                        message=(f"{run.tag} segment {i} drop {lo:.2f}–{hi:.2f}m exceeds "
                                 f"{wall_tag}'s extent {wall.z0_m:.2f}–{wall.z1_m:.2f}m")))
        else:
            layout, stud_bay_m = _stud_layout(model, wall)
            travel = length(sub(seg[0], seg[1]))
            if layout != "staggered" and travel > stud_bay_m + 1e-9:
                problems.append(dict(
                    kind="long_horizontal", segment=i, wall=wall_tag,
                    message=(f"{run.tag} segment {i} runs {travel / 0.3048:.1f}' "
                             f"horizontally inside single-layout wall {wall_tag} — "
                             "every stud on the way gets bored")))
    return problems


def _stud_layout(model: ResolvedModel, wall) -> tuple[str, float]:
    """The wall's stud layout ("single" | "staggered" | "double") and spacing, metres."""
    assembly = model.plan.library.resolve_assembly(wall.assembly)
    spec = next((layer.framing for layer in (assembly.layers if assembly else ())
                 if layer.function is LayerFunction.STRUCTURE and layer.framing is not None), None)
    if spec is None:
        return "single", DEFAULT_SPACING.meters
    return spec.layout.value, (spec.spacing or DEFAULT_SPACING).meters


def conduit_vertical_profile(run: ResolvedConduitRun) -> tuple[Ring, list[float]] | None:
    """A conduit's path and per-vertex z, in the same shape a ``PipeRun`` resolves to.

    A ``ConduitRun`` travels its plan polyline flat at ``z_start_m`` and rises vertically at
    its last point (→ model/mep.py ConduitRun), so the riser is expressed the way pipe runs
    express one: the final plan point repeated, carrying the two different elevations.

    Public because ``typehaus.routing`` needs the same reconstruction and may not import
    ``takeoff`` (the leaf rule, ``tests/test_package_leaves.py``), where the other reading of
    "a ConduitRun rises at its last point" lives as ``takeoff.runs.conduit_vertex_z``. One
    fact, and the copy on the ``resolve`` side is the one a leaf can reach.

    **The reconstruction is the FALLBACK.** A run that authors ``elevations`` is placed in z
    and its own numbers are returned unchanged; only a run holding two endpoints and the
    convention gets a rebuilt profile, and :func:`schematic_conduits` is how a check reports
    that it is grading a drawing convention rather than a measurement."""
    if getattr(run, "z_m", None) and len(run.z_m) == len(run.path) >= 2:
        # A run that AUTHORS a per-vertex profile is placed in z, and its own numbers
        # outrank the convention. Nothing is repeated and nothing is invented.
        return list(run.path), list(run.z_m)
    if run.z_start_m is None or run.z_end_m is None or len(run.path) < 2:
        return None
    path = list(run.path)
    z = [run.z_start_m] * len(path)
    if abs(run.z_end_m - run.z_start_m) > 1e-9:
        path.append(path[-1])
        z.append(run.z_end_m)
    return path, z



def on_pipe_segment(point: tuple[float, float], start: tuple[float, float],
                    end: tuple[float, float], tol: float = 1e-6) -> bool:
    """True when ``point`` lies on the plan segment ``start``–``end`` (endpoints included)."""
    (px, py), (ax, ay), (bx, by) = point, start, end
    cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    if abs(cross) > tol:
        return False
    dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
    length_sq = (bx - ax) ** 2 + (by - ay) ** 2
    return -tol <= dot <= length_sq + tol


def pipe_elevations_at(run, point: tuple[float, float], tol: float = 1e-6,
                       *, risers: bool = True) -> list[float]:
    """EVERY elevation at which ``run`` passes over ``point`` in plan, in path order.

    The values are pipe **centrelines**, per ``model/mep.py``'s note on
    ``PipeRun.elevations``.

    A plan path can visit one point more than once at different heights —
    PR-B-MAIN-DRAIN passes (3', 15'-6") at the ceiling where the collector turns and again
    9'-8" lower where the drop through the slab lands. Which of those a caller wants is the
    caller's question, and the two callers want opposite answers: a gravity branch ties into
    the DEEPEST leg (:func:`pipe_invert_at`), while a pressurised branch tees into whichever
    leg is at ITS elevation, which on a riser is usually not the lowest. Collapsing the list
    here is what made ``supply_tie_ins`` impossible to write against this module.

    ``risers=False`` drops the vertical legs — a zero-length plan segment, which is how
    every riser in this repo is authored: one plan point, two elevations. **The drain
    caller needs that and it is not a detail.** A drain ties into a SLOPING leg that passes
    beneath it; a riser standing at the arrival point is some branch's own drop, and
    counting its foot made the collector read yards deeper than it is — two false
    ``mep.drain_tie_in`` FAILs and five ``mep.pipe_sizing`` ones, measured. A supply tee
    lands on a riser all the time, so supply keeps them.
    """
    if run.z_m is None:
        return []
    out: list[float] = []
    for index in range(len(run.path) - 1):
        start, end = run.path[index], run.path[index + 1]
        seg_len = length(sub(end, start))
        if seg_len <= tol:
            # ** on_pipe_segment IS TRUE FOR EVERY POINT AGAINST A ZERO-LENGTH SEGMENT **
            # — its cross product and its dot product are both zero and its length_sq is
            # zero, so the range test passes trivially. Asking it about a riser makes every
            # run carrying one a candidate for every point in the house. Test coincidence
            # directly instead, and never route a riser through that predicate.
            if risers and length(sub(point, start)) <= tol:
                out.extend((run.z_m[index], run.z_m[index + 1]))
            continue
        if not on_pipe_segment(point, start, end, tol):
            continue
        travelled = length(sub(point, start))
        fraction = travelled / seg_len
        out.append(run.z_m[index]
                   + (run.z_m[index + 1] - run.z_m[index]) * fraction)
    return out


def pipe_invert_at(run, point: tuple[float, float], tol: float = 1e-6) -> float | None:
    """The run's elevation where ``point`` sits on its plan path, or None if it doesn't.

    The value is the pipe's **centreline**, per ``model/mep.py``'s note on
    ``PipeRun.elevations``; the name is older than the convention and is kept because
    ``drain_tie_ins`` compares one run's value against another's, where the offset cancels.

    Takes the *deepest* of :func:`pipe_elevations_at`, not the first: the deeper leg is the
    one a buried branch actually ties into. **That is a drain rule and it breaks supply** —
    a riser visiting one plan point at two heights comes back as the low one, which rejects
    a legitimate tee by hundreds of inches — so a pressurised caller reads the list.

    ``risers=False`` keeps this function byte-identical to what it was before the split:
    a drain's receiver is a sloping leg, never the foot of somebody's riser.
    """
    candidates = pipe_elevations_at(run, point, tol, risers=False)
    return min(candidates) if candidates else None


def accumulated_serves(pipe_runs) -> dict[str, tuple[str, ...]]:
    """Per drain run: the union of ``serves`` tags over its whole upstream subtree.

    Fixture tags are re-listed across runs by authoring convention (a fixture may appear
    on both its branch and the main), so the accumulation is a *union keyed by fixture
    tag* — summing per-branch loads would double-count. The result feeds
    ``branch_load``, which keeps its UNKNOWN-not-partial contract: one untabulated tag
    anywhere upstream makes the downstream run's load unknowable.
    """
    drains = [r for r in pipe_runs if r.system == "drain"]
    tie_ins = drain_tie_ins(drains)
    children: dict[str, list[str]] = {}
    for child_tag, parent_tag in tie_ins.items():
        children.setdefault(parent_tag, []).append(child_tag)
    by_tag = {r.tag: r for r in drains}

    def collect(tag: str, seen: set) -> set:
        if tag in seen:  # cycle guard: mutual geometric matches must not recurse forever
            return set()
        seen.add(tag)
        tags = set(by_tag[tag].serves)
        for child in children.get(tag, ()):
            tags |= collect(child, seen)
        return tags

    return {run.tag: tuple(sorted(collect(run.tag, set()))) for run in drains}


def is_parallel_to_floor(path: list[tuple[float, float]], floor) -> bool:
    """Whether every segment of ``path`` runs parallel to the floor's joist axis."""
    along_x = floor.direction == "x"
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        perp_a = a[1] if along_x else a[0]
        perp_b = b[1] if along_x else b[0]
        if abs(perp_a - perp_b) >= 1e-6:
            return False
    return True


def bay_edge_members(floor: ResolvedFloor) -> list[FramedMember]:
    """The floor members that actually bound a joist bay, edge rims included.

    Reading every member manufactures phantom bay edges out of blocking (which sits
    mid-bay by definition) and out of the rim, and a phantom edge inside a bay is what
    turns a legal parallel run into a "straddles a joist line" conflict.
    """
    return [m for m in floor.members
            if m.category in _BAY_EDGE_CATEGORIES or m.child_key.startswith(EDGE_RIM_PREFIX)]


def _field_members(floor: ResolvedFloor) -> list[FramedMember]:
    """The bay edges less the edge rims: what sets the field's spacing and section."""
    return [m for m in bay_edge_members(floor) if not m.child_key.startswith(EDGE_RIM_PREFIX)]


def _station(floor: ResolvedFloor, member: FramedMember) -> float:
    return member.p0[1] if floor.direction == "x" else member.p0[0]


def bay_edge_spans(floor: ResolvedFloor) -> list[BayEdge]:
    """The bay edges as stretches: each joist line with the along interval it reaches."""
    return bay_edges(floor, bay_edge_members(floor))


def joist_line_stations(floor: ResolvedFloor,
                        span: tuple[float, float] | None = None) -> list[float]:
    """Sorted stations of this floor's joist lines, on the axis *across* the joists.

    ``span`` (along the joists) keeps only the lines whose member reaches it: a short ply
    is a line over its own length. Public because two checks need the same lines from
    opposite directions:
    ``duct_bay_occupancy`` below asks whether one run straddles one, and
    ``mep.duct_joist_bay_occupancy`` asks whether one lies *between* two runs — a joist
    between two ducts is what makes them two bays' worth of air rather than a hanger-gap
    conflict. An edge rim's station is its own centreline, set to the stud face.
    """
    return edge_stations(edges_over(bay_edge_spans(floor), span))


def bay_edge_faces(floor: ResolvedFloor,
                   span: tuple[float, float] | None = None) -> list[tuple[float, float]]:
    """Each bay edge's (low, high) faces across the joists, sorted: a 1 1/4" rim is not a
    3 1/2" chord, so a bay is measured face to face, not centre to centre. ``span`` as in
    ``joist_line_stations``."""
    return edge_faces(edges_over(bay_edge_spans(floor), span))


def clear_bay_width_m(floor: ResolvedFloor) -> float | None:
    """The clear width between two of this floor's joists, derived from the resolved lines.

    ``duct_bay_occupancy`` takes its spacing from the caller because it is grading one run
    against an authored ``JoistSpec``; a reader that has only a ``ResolvedFloor`` — the
    duct-against-duct occupancy check — has to recover it from the members. The *median*
    line-to-line step, not the minimum: an end strip and a doubled line at an opening are
    both narrower than the field and neither is the bay a duct rides in. Edge rims are left
    out: the field is the joists'. None when the floor has fewer than two joist lines.
    """
    edges = _field_members(floor)
    lines = sorted({_station(floor, m) for m in edges})
    if len(lines) < 2:
        return None
    steps = sorted(lines[i + 1] - lines[i] for i in range(len(lines) - 1))
    breadths = {cross_section(m.profile).width_m for m in edges}
    return steps[len(steps) // 2] - max(breadths)


def duct_bay_occupancy(path: list[tuple[float, float]], width_m: float, depth_m: float,
                       routing: DuctRouting, floor, bearing_walls: list,
                       spacing_m: float, z_m: tuple[float, float] | None = None,
                       ) -> tuple[list[str], list[tuple[float, float]], bool]:
    """Validate a duct path against one floor's joist bays and bearing lines.

    ``z_m`` (absolute centreline z at each end) grades the path only where its outline
    enters the floor's member band: a leg hanging in the room below rides no bay and
    crosses no joist, and is ``mep.run_in_finished_volume``'s to grade, not this one's.
    None grades the path as if it were in the band (the old, plan-only reading).

    Returns ``(conflicts, crossings, depth_ok)``. Conflicts are structural FAILs (a
    parallel segment straddling a joist line, too wide for the clear bay, or a
    perpendicular/oblique segment crossing joist lines outside SOFFIT/CHASE routing).
    Bearing-line crossings are always legal (the resolver lays identical perp positions
    on both sides of a bearing line) — they become a drawing note, never a conflict.
    """
    along_x = floor.direction == "x"
    edges = bay_edge_members(floor)
    if z_m is not None and not _in_member_band(edges or floor.members, z_m, depth_m):
        return [], [], True
    spans = bay_edge_spans(floor)  # a line counts only where its member reaches
    member_depth = max((m.z1_m - m.z0_m for m in floor.members), default=depth_m)
    depth_ok = depth_m <= member_depth + 1e-9
    # ``mep_crossings.member_window`` owns every reading of "the window a service gets", so
    # this no longer asks ``open_web_opening_m`` itself. The member is passed explicitly
    # because a bay EDGE is the section a crossing meets, and ``members[0]`` is whichever the
    # resolver emitted first — a rim board on most floors, and a rim board is never an open
    # web.
    #
    # ** ONLY AN OPEN WEB LETS A DUCT THROUGH, AND THE OTHER TWO WINDOWS ARE NOT THE SAME
    # PERMISSION. ** A truss's web is a hole that is already there; an I-joist's
    # flange-to-flange space and R502.8.1's 2"-from-each-edge are the zones a *bored* hole
    # may sit in, and the diameter a duct needs is a fabricator's-chart question this engine
    # does not hold. Reading all three as "a duct may cross here" would silently permit an 8"
    # round hole through an 11 7/8" I-joist web, which no chart allows — so a crossing on
    # anything but an open web still wants a soffit or a chase.
    field = [m for m in edges if not m.child_key.startswith(EDGE_RIM_PREFIX)]
    field_spans = bay_edges(floor, field)
    window = member_window(floor, field[0]) if field else None
    opening_m = (window.height_m
                 if window is not None and window.kind == "open_web" else None)

    conflicts: list[str] = []
    crossings: list[tuple[float, float]] = []  # of a bearing wall; a web passage is not one
    # ** THE BREADTH IS THE MEMBER'S, NOT A CONSTANT. ** A hardcoded 1 1/2" (solid-sawn 2x)
    # applied to every floor whatever it is framed in undercounts a truss or I-joist: an
    # 11 7/8" floor truss has a 3 1/2" chord and an 11 7/8" I-joist a 2 1/2" flange, so on 16"
    # centres a hardcoded breadth credits 14 1/2" of clear bay where a truss leaves 12 1/2"
    # and an I-joist 13 1/2". Two inches is the difference between a 12" duct fitting and not.
    breadths = {cross_section(m.profile).width_m for m in field}
    clear_width_m = spacing_m - (max(breadths) if breadths else _JOIST_BREADTH_FALLBACK_M)
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        pa, pb = (a[1], b[1]) if along_x else (a[0], b[0])
        aa, ab = (a[0], b[0]) if along_x else (a[1], b[1])
        if abs(pa - pb) < 1e-6:
            c = pa
            lo, hi = c - width_m / 2, c + width_m / 2
            reached = edge_stations(edges_over(spans, (aa, ab)))
            straddled = [jl for jl in reached if lo + 1e-6 < jl < hi - 1e-6]
            if straddled:
                conflicts.append(
                    f"segment {i} centered at {c:.3f}m crosses joist line(s) at "
                    f"{[round(v, 3) for v in straddled]}"
                )
            if width_m > clear_width_m + 1e-9:
                conflicts.append(
                    f"segment {i} width {width_m:.3f}m exceeds the {clear_width_m:.3f}m "
                    f"clear bay at {spacing_m / M_PER_IN:.0f}\" o.c."
                )
        else:
            # An edge rim is bored, not crossed in a web: ``mep.run_member_crossing`` grades it.
            crossed = _crossed_lines(field_spans, pa, pb, aa, ab)
            if crossed and routing not in (DuctRouting.SOFFIT, DuctRouting.CHASE):
                if opening_m is not None and depth_m <= opening_m + 1e-9:
                    pass  # legal, and no fire block: the web is an opening already there
                elif opening_m is not None:
                    conflicts.append(
                        f"segment {i} runs perpendicular/oblique across joist line(s) "
                        f"{[round(v, 3) for v in crossed]} — depth "
                        f"{depth_m / M_PER_IN:.1f}\" exceeds the "
                        f"{opening_m / M_PER_IN:.1f}\" opening it gets — "
                        f"{window.basis if window is not None else ''}"
                    )
                else:
                    conflicts.append(
                        f"segment {i} runs perpendicular/oblique across joist line(s) "
                        f"{[round(v, 3) for v in crossed]} — route in a soffit or chase"
                    )
        for wall in bearing_walls:
            (wx0, wy0), (wx1, wy1) = wall.axis
            wc = ((wx0 + wx1) / 2) if along_x else ((wy0 + wy1) / 2)
            if min(aa, ab) - 1e-6 <= wc <= max(aa, ab) + 1e-6:
                t = 0.0 if abs(ab - aa) < 1e-12 else (wc - aa) / (ab - aa)
                perp_at = pa + t * (pb - pa)
                ends = (wy0, wy1) if along_x else (wx0, wx1)
                if not min(ends) - 1e-6 <= perp_at <= max(ends) + 1e-6:
                    continue  # past the end of the wall
                point = (wc, perp_at) if along_x else (perp_at, wc)
                if point not in crossings:  # two walls meeting end to end
                    crossings.append(point)
    return conflicts, crossings, depth_ok


def _crossed_lines(field: list[BayEdge], pa: float, pb: float, aa: float,
                   ab: float) -> list[float]:
    """Field joist lines a segment crosses, where its member reaches the crossing point."""
    out = set()
    for e in field:
        if min(pa, pb) < e.station < max(pa, pb):
            along_at = aa + (e.station - pa) / (pb - pa) * (ab - aa)
            if e.reaches(along_at, along_at):
                out.add(e.station)
    return sorted(out)


def _in_member_band(members: list, z_m: tuple[float, float], depth_m: float) -> bool:
    """Whether a segment's outline (centreline z +- half its depth) overlaps the band the
    members occupy by more than 1/16". Members with no z leave it in (no blind spot)."""
    placed = [m for m in members if m.z0_m is not None and m.z1_m is not None]
    if not placed:
        return True
    low = min(m.z0_m for m in placed)
    high = max(m.z1_m for m in placed)
    bottom, top = min(z_m) - depth_m / 2.0, max(z_m) + depth_m / 2.0
    return min(top, high) - max(bottom, low) > 0.0015875


def schematic_conduits(model: ResolvedModel) -> tuple[str, ...]:
    """Tags of raceways whose z is a reconstruction rather than an authored profile.

    Two end elevations say where a run starts and where it ends and nothing about what it
    does in between. Grading such a run against the "rises at its last point" convention and
    reporting a PASS is the failure mode this exists to prevent: the PASS would be about the
    convention, not about the building. A consumer names these as a coverage gap.
    """
    return tuple(sorted(run.tag for run in model.conduits
                        if not (getattr(run, "z_m", None)
                                and len(run.z_m) == len(run.path))))
