"""Where a wall's framing stops at an L corner, and the supplemental corner studs.

Two walls meeting at an L share a square of plan the size of one structure band, and only
one wall's framing may occupy it. The junction solver already names that wall
(``ResolvedJunction.framing_owner``) and mitres the two structure-layer polygons across the
square, so the mitre edge carries exactly the two numbers this module needs: projected onto
the wall axis it spans from the *far* face of the neighbour's band (where the owner's
framing runs to) to its *near* face (where the butting wall has to stop).

Why this module exists at all: the framing axis is the datum axis translated onto the
structure layer, but its *endpoints* stayed on the datum node. Both walls' end studs
therefore sat on the node — overhanging the building corner by half a stud and pinwheeling
through each other — and the supplemental corner stud landed outside the corner square. The
3-stud corner pack existed as records but never read as a corner in plan or in 3D.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.resolve.framing.short_members import MIN_STUD_LINE_M
from typehaus.resolve.model import ResolvedModel, Ring

#: This wall's framing runs through the shared corner square (the junction's framing owner).
CORNER_ROLE_OWNER = "owner"
#: This wall's framing stops at the near face of the owner's band and butts it.
CORNER_ROLE_BUTTING = "butting"
#: A free (``open_end``) wall end: nothing to butt, so the end stud sits flush with the
#: plate cut instead of centred on the node with half of it past the wall's own end.
CORNER_ROLE_OPEN = "open"

#: The one corner style whose supplemental stud is laid FLAT. Named rather than counted
#: because it builds the same *number* of sticks as ``"3-stud"`` and differs only in how
#: the backer is turned — a count would not distinguish them.
CORNER_STYLE_CALIFORNIA = "california"

_INSIDE_M = 0.001
_MIDPOINT_FRACTION = 0.5  # framing may never be inset past the wall's own midpoint


@dataclass(frozen=True)
class WallEndFraming:
    """Along-axis stations (m from the framing axis start) for one end of a wall.

    ``plate_station_m`` is where the plates are cut; ``end_stud_station_m`` is the centre of
    the stud that closes the run, one half thickness inboard so the stud's end face is flush
    with the plate cut rather than half of it hanging past the corner.
    """

    plate_station_m: float
    end_stud_station_m: float


@dataclass(frozen=True)
class CornerStud:
    """One supplemental stud in a corner pack: where it stands and how it is turned.

    ``along_axis_m`` is the plan dimension the stud consumes along the wall axis — its
    thickness on edge, its depth laid flat — and is what the next stud in the pack, the
    midpoint guard and the caller's module-clearance limit all measure against.
    ``laid_flat`` is the orientation the caller emits (``normal(d)`` rather than ``d``).
    """

    station_m: float
    along_axis_m: float
    laid_flat: bool = False


def corner_pack_limit(end_stud_station_m: float, studs: tuple[CornerStud, ...],
                      stud_thickness_m: float, at_start: bool) -> float:
    """Innermost station a module stud must clear, stated in ON-EDGE stud terms.

    The module loop keeps one stud thickness between a module station and the pack, which
    is a face-to-face reading only while everything in the pack is one thickness wide. A
    flat backer is wider, so its station is reported shifted inboard by the extra half —
    the module then clears the backer's real face, not its centre line.
    """
    direction_sign = 1.0 if at_start else -1.0
    limits = [end_stud_station_m]
    limits.extend(stud.station_m
                  + direction_sign * (stud.along_axis_m - stud_thickness_m) / 2.0
                  for stud in studs)
    return max(limits) if at_start else min(limits)


def invert_corner_role(role: str | None) -> str | None:
    """Owner <-> butting. The cap plate of a double top plate laps the *opposite* way from
    the wall below it — that reversal is what ties two walls together at a corner, so the
    plate that runs through at one course must stop short at the other."""
    if role == CORNER_ROLE_OWNER:
        return CORNER_ROLE_BUTTING
    if role == CORNER_ROLE_BUTTING:
        return CORNER_ROLE_OWNER
    return None


def neighbour_band_insets(neighbour_polygon: Ring, axis_start, direction,
                          axis_len_m: float, at_start: bool) -> tuple[float, float] | None:
    """(far-face, near-face) insets of the *neighbour's* band, read off its own polygon.

    The mitre-edge reading in :func:`_neighbour_band_insets` is only exact when both walls
    carry the same structure depth: the bisector then crosses each band at its own half
    depth, which is also the other's. Where the depths differ — a 2x4 partition dying into
    the end of a 2x6 bearing wall — the bisector leaves the thinner wall's mitre wedge
    reaching *into* the thicker band, and a rectangular end stud placed on that reading
    pokes through the owner's corner pack. Projecting the neighbour's band directly gives
    the two face stations the corner rule actually wants, for any pair of depths and for
    either wall's ``alignment``. Returns ``None`` when the neighbour has no usable polygon.
    """
    if not neighbour_polygon or len(neighbour_polygon) < 3:
        return None
    insets = []
    for point in neighbour_polygon:
        station = ((point[0] - axis_start[0]) * direction[0]
                   + (point[1] - axis_start[1]) * direction[1])
        insets.append(station if at_start else axis_len_m - station)
    return min(insets), max(insets)


def wall_end_framing(structure_polygon: Ring, axis_start, direction, axis_len_m: float,
                     role: str | None, stud_thickness_m: float,
                     at_start: bool,
                     neighbour_insets: tuple[float, float] | None = None) -> WallEndFraming:
    """Framing limit + end-stud station for one wall end under its corner ``role``.

    ``role`` of ``None`` (a collinear run) keeps the historical behaviour — framing runs to
    the datum endpoint — because only an L corner has a shared square to divide. An
    ``open`` end keeps its plate there too but pulls the end stud flush inside it: a free
    end often dies against something unmodelled as a junction (a concrete wall end).

    ``neighbour_insets`` is the (far, near) pair from :func:`neighbour_band_insets` when the
    caller could resolve the neighbouring wall; without it the mitre edge is read instead,
    which agrees with it wherever the two bands are the same depth.
    """
    if role is None:
        return WallEndFraming(0.0, 0.0) if at_start \
            else WallEndFraming(axis_len_m, axis_len_m)
    if role == CORNER_ROLE_OPEN:
        half = min(stud_thickness_m, axis_len_m) / 2.0
        return WallEndFraming(0.0, half) if at_start \
            else WallEndFraming(axis_len_m, axis_len_m - half)

    outer_inset, inner_inset = neighbour_insets if neighbour_insets is not None else (
        _neighbour_band_insets(
            structure_polygon, axis_start, direction, axis_len_m, at_start
        )
    )
    inset = outer_inset if role == CORNER_ROLE_OWNER else inner_inset
    # A junction the solver could not resolve leaves a square end (outer == inner); both
    # walls then frame to the same station, which is no worse than the datum-node behaviour
    # it replaces. Clamping at the midpoint keeps a very short wall from inverting.
    # A *negative* inset is legitimate and deliberately kept: where the datum axis names a
    # face rather than the band centre, the structure polygon runs past the axis endpoint,
    # and that is exactly where the corner square is.
    #
    # ``neighbour_insets`` (when given) is a real measurement of the *other* wall's band,
    # not a guess — on a short jog wall (e.g. a 6" stub between two junctions) it can
    # legitimately exceed this wall's own midpoint without inverting, because what fixes
    # the inset is the neighbour's thickness, not this wall's length. Only the mitre-edge
    # estimate (no neighbour available) needs the tighter midpoint guard against a skewed
    # or unresolved corner inverting the pack.
    if neighbour_insets is not None:
        inset = min(inset, axis_len_m - stud_thickness_m)
    else:
        inset = min(inset, axis_len_m * _MIDPOINT_FRACTION - stud_thickness_m)
    stud_inset = inset + stud_thickness_m / 2.0
    if at_start:
        return WallEndFraming(inset, stud_inset)
    return WallEndFraming(axis_len_m - inset, axis_len_m - stud_inset)


def corner_stud_stations(end: WallEndFraming, at_start: bool, stud_thickness_m: float,
                         corner_style: str, axis_len_m: float,
                         stud_depth_m: float | None = None) -> tuple[CornerStud, ...]:
    """Supplemental corner studs, packed face-to-face inboard of the end stud.

    One for the default 3-stud corner (end stud + this one + the neighbour's end stud), two
    for the ``4-stud`` box-corner variant, and one *laid flat* for the ``california`` corner
    — the drywall-backer corner, whose backer turns its wide face to the wall axis so the
    corner cavity stays open to insulation instead of being filled with lumber. They are
    deliberately off the regular module: the module studs keep their continuity for
    sheathing, standing-seam panels and floor framing.

    Each stud reports the dimension it actually occupies **along the axis** — a flat stud
    eats its depth (3-1/2"), not its thickness (1-1/2") — because the pack arithmetic, the
    midpoint guard and the caller's module clearance all measure face to face, and a single
    constant is only right while every stud in the pack stands on edge.

    ``stud_depth_m`` is required for ``"california"``; the on-edge styles never read it.
    """
    if corner_style == CORNER_STYLE_CALIFORNIA:
        if stud_depth_m is None:
            raise ValueError("a california corner needs stud_depth_m: its backer is laid "
                             "flat and occupies its depth along the wall axis")
        widths: tuple[float, ...] = (stud_depth_m,)
        laid_flat = True
    else:
        widths = (stud_thickness_m,) * (2 if corner_style == "4-stud" else 1)
        laid_flat = False
    direction_sign = 1.0 if at_start else -1.0
    midpoint = axis_len_m * _MIDPOINT_FRACTION
    studs: list[CornerStud] = []
    cursor, previous_width = end.end_stud_station_m, stud_thickness_m
    for width in widths:
        station = cursor + direction_sign * (previous_width + width) / 2.0
        cursor, previous_width = station, width
        # Never past the wall's own midpoint: on a stub wall the two ends would otherwise
        # pack studs through each other. Graded at the stud's INBOARD FACE, so a wide flat
        # backer is held to the same line a narrow on-edge stud is.
        inboard_face = station + direction_sign * width / 2.0
        if (inboard_face <= midpoint) == at_start:
            studs.append(CornerStud(station_m=station, along_axis_m=width,
                                    laid_flat=laid_flat))
    return tuple(studs)


def corner_stud_stands(stud: CornerStud, underside_at, sole_top_m: float) -> bool:
    """Is there room for a piece that can be nailed between the sole and the top plates? Not at
    a low rake's toe."""
    return underside_at(stud.station_m) - sole_top_m >= MIN_STUD_LINE_M - 1e-9


def corner_studs_lost_at_toe(plan, rw, endpoint: str, style: str) -> int:
    """How many of ``style``'s supplemental studs find no room at a framed wall's owned end."""
    from typehaus.resolve.framing.header_choice import plate_underside_at
    from typehaus.resolve.framing.solver import _framing_axis, structure_layer
    from typehaus.resolve.framing.tables import member_actual

    underside = plate_underside_at(plan, rw)
    soles = [m for m in rw.members if m.child_key.startswith("plate-bottom")]
    if underside is None or not soles:
        return 0
    (x0, y0), (x1, y1) = _framing_axis(rw)
    axis_len = math.hypot(x1 - x0, y1 - y0)
    along = [((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / axis_len
             for m in soles for x, y in (m.p0, m.p1)]
    thickness, depth = (v * 0.0254 for v in member_actual(
        structure_layer(plan, rw.assembly).framing.member))
    at_start = endpoint == "start"
    cut, inboard = (min(along), 1.0) if at_start else (max(along), -1.0)
    studs = corner_stud_stations(WallEndFraming(cut, cut + inboard * thickness / 2.0), at_start,
                                 thickness, style, axis_len, stud_depth_m=depth)
    return sum(not corner_stud_stands(stud, underside, soles[0].z1_m) for stud in studs)


@dataclass(frozen=True)
class CornerJunctions:
    """Which (wall, endpoint) pairs sit at an L corner, and who else is there.

    Shared topology, read off ``model.junctions`` once rather than re-derived per layer:
    the stud module (``solver.frame_model``) and the outrigger/furring corner box
    (``furring.frame_furring``) ask the same question — *does this wall own or butt an L
    corner at this end, and which wall is on the other side of it* — about two different
    bands on the same wall pair, and the junction reading itself does not vary by layer.
    """

    #: wall tag -> the ends where this wall OWNS the L corner (its framing runs through it).
    owner: dict[str, set[str]]
    #: wall tag -> the ends where this wall BUTS an L corner another wall owns.
    butting: dict[str, set[str]]
    #: (wall tag, endpoint) -> (the other wall's tag, the other wall's OWN endpoint at this
    #: same corner) — a caller that needs to measure or frame the neighbour's own end (the
    #: corner box's second rip) needs both, not just which wall it is.
    neighbours: dict[tuple[str, str], tuple[str, str]]


def corner_junctions(model: ResolvedModel) -> CornerJunctions:
    """Every L-corner (wall, endpoint) pair in the model, owner and butting alike.

    Purely topological — no assembly, no authored style — so it is correct for any band a
    caller measures off it (a stud layer's structure polygon, a furring layer's outrigger
    band): only which wall owns which corner, and who its neighbour is, ever changes, and
    that is a property of the junction, not of the layer reading it.
    """
    owner: dict[str, set[str]] = {}
    butting: dict[str, set[str]] = {}
    neighbours: dict[tuple[str, str], tuple[str, str]] = {}
    for junction in model.junctions:
        if junction.kind != "l" or not junction.framing_owner:
            continue
        for item in junction.incidents:
            owned = item.wall_tag == junction.framing_owner
            target = owner if owned else butting
            target.setdefault(item.wall_tag, set()).add(item.endpoint)
            other = next(o for o in junction.incidents if o is not item)
            neighbours[(item.wall_tag, item.endpoint)] = (other.wall_tag, other.endpoint)
    return CornerJunctions(owner=owner, butting=butting, neighbours=neighbours)


def through_wall_at(model: ResolvedModel, junction, polygons: dict[str, Ring]) -> str | None:
    """The framed wall a free end dies into without sharing a node with it, or None.

    ``polygons`` is each stud-framed wall's structure band. The end lands inside one that runs
    square past it, so it is a tee nobody split: the end stud stops at that wall's face, as a
    tee's does.
    """
    x, y = junction.point
    own, along = junction.incidents[0].wall_tag, junction.incidents[0].direction
    for wall in model.walls:
        ring = polygons.get(wall.tag)
        if wall.tag == own or wall.storey != junction.storey or not ring:
            continue
        (ax, ay), (bx, by) = wall.axis[0], wall.axis[-1]
        if abs((bx - ax) * along[0] + (by - ay) * along[1]) > _INSIDE_M:
            continue
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        if (min(xs) + _INSIDE_M < x < max(xs) - _INSIDE_M
                and min(ys) + _INSIDE_M < y < max(ys) - _INSIDE_M):
            return wall.tag
    return None


def _neighbour_band_insets(structure_polygon: Ring, axis_start, direction,
                           axis_len_m: float, at_start: bool) -> tuple[float, float]:
    """(far-face, near-face) inset of the neighbouring wall's band, from the mitre edge.

    The resolved structure polygon is mitred across the shared corner square, so the two
    vertices at this end project onto the axis at the square's two faces. On a square (or
    unresolved) end both project to the same station and the caller degrades gracefully.
    """
    if not structure_polygon:
        return 0.0, 0.0
    insets = []
    for point in structure_polygon:
        station = ((point[0] - axis_start[0]) * direction[0]
                   + (point[1] - axis_start[1]) * direction[1])
        near_start = station <= axis_len_m * _MIDPOINT_FRACTION
        if near_start == at_start:
            insets.append(station if at_start else axis_len_m - station)
    if not insets:
        return 0.0, 0.0
    return min(insets), max(insets)
