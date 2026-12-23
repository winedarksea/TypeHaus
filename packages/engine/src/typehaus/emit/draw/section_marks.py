"""What a building section says of the cut itself: a truss roof's heel and overhang where it
crosses the ridge; the risers, headroom, landings and rails of a stair it runs down.

Each number is the one its schedule prints. A cut that crosses neither gains nothing.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator, Sequence
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw.key_marks import lead_key
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import ArchDimension, IRNode, NamedPoint, Pt, SceneBuilder
from typehaus.emit.draw.section_cuts import Lane, stair_lanes
from typehaus.quantities import M_PER_IN

if TYPE_CHECKING:
    from typehaus.emit.draw.section_place import ClearPaper
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.geometry_slice import CutPlane
    from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedStair

_LOG = logging.getLogger(__name__)
_GUARD_M = 1.3       #: the top of a guard on the floor a stair arrives at
_RAIL_IN = 1.5       #: a rail's own lines are this near its middle
_REACH_M = 1.5       #: a stair's rail is this near its walking line
_BESIDE_M = 0.45     #: a guard this near a stair's outline guards it


def cut_lanes(model: ResolvedModel, plane: CutPlane, crop) -> list[Lane]:
    """The flights ``plane`` runs down inside ``crop``."""
    return [lane for lane in stair_lanes(model) if lane.cut_at(plane.axis, plane.station_m)
            and (crop is None or crop[0][0] <= lane.along[0] and lane.along[1] <= crop[1][0]
                 and crop[0][1] <= lane.climb[0] and lane.climb[1] <= crop[1][1])]


def _stairs(lanes: Sequence[Lane]) -> list[ResolvedStair]:
    return list({lane.stair.uid: lane.stair for lane in lanes}.values())


def headroom_dimensions(model: ResolvedModel, plane: CutPlane, crop) -> list[IRNode]:
    """The least headroom over each flight the cut runs down, where it is least."""
    from typehaus.emit.draw.schedules.guard_schedule import ft_text
    from typehaus.emit.draw.schedules.stairs import least_headroom
    from typehaus.resolve.overhead import OverheadIndex

    out: list[IRNode] = []
    for lane in cut_lanes(model, plane, crop):
        low, high = lane.across
        found = least_headroom(
            model, lane.stair, memo(model, "overhead index", lambda: OverheadIndex(model)),
            lambda x, y, low=low, high=high: low <= (x, y)[plane.perp_index] <= high)
        if found is None or found[2] is None:
            continue
        x, y, z = found[2]
        u, foot, head = ((x, y)[plane.u_index] / M_PER_IN, z / M_PER_IN,
                         (z + found[0]) / M_PER_IN)
        ends = (NamedPoint(xy=(u, foot), name="nosing"), NamedPoint(xy=(u, head), name="overhead"))
        out.append(ArchDimension(ends=ends, p0=(u, foot), p1=(u, head), offset=0.0,
                                 text=f"{ft_text(found[0])} headroom"))
    return out


def cut_marks(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
              cut: Cut, crop) -> None:
    """Bare names led to what they measure, each on clear paper or reported lost."""
    lanes = cut_lanes(model, plane, crop)
    marks = [*(_eave_marks(model, plane, cut) if crop is None else ()),
             *_flight_marks(lanes, plane), *_landing_marks(lanes, plane),
             *_rail_marks(model, lanes, plane, cut)]
    for texts, targets in marks:
        if not any(lead_key(b, paper, text, target, boxed=False)
                   for text in texts for target in targets):
            report(_LOG, "lost", texts[0], "no clear paper", "no clear paper for %s", texts[0],
                   box=(*targets[0], *targets[0]))


Mark = tuple[tuple[str, ...], list[Pt]]   #: wordings, longest first, and places to point at


# --- the eave -----------------------------------------------------------------------------
def _eave_marks(model: ResolvedModel, plane: CutPlane, cut: Cut) -> Iterator[Mark]:
    from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
    from typehaus.emit.draw.roof_tables import footprint_box, roof_overhangs

    sides = ("west", "east") if plane.axis == "x" else ("south", "north")
    for roof in model.roofs:
        shape, truss = cut.by_uid.get(roof.uid), _truss(roof, plane)
        if shape is None or truss is None:
            continue
        over = roof_overhangs(model, roof)
        x0, x1, y0, y1 = footprint_box(roof)
        edges = (x0, x1) if plane.axis == "x" else (y0, y1)
        found: dict[str, list[Pt]] = {}
        for side, edge, way in zip(sides, edges, (1.0, -1.0), strict=True):
            wide = over.get(side, 0.0)
            u = (edge + way * wide / 2.0) / M_PER_IN
            chord = shape.intersection(LineString([(u, -1e6), (u, 1e6)]))
            if wide > 0.05 and not chord.is_empty:
                found.setdefault(f"Overhang {dim_text(wide / M_PER_IN)}", []).append(
                    (u, chord.bounds[1]))
        yield from (((text,), at) for text, at in found.items())
        ends = sorted(point[plane.u_index] for point in (truss.p0, truss.p1))
        rise = (truss.z0_m + truss.truss.heel_m / 2.0) / M_PER_IN
        heel = dim_text(truss.truss.heel_m / M_PER_IN)
        inch = 2.0
        yield (f"Truss heel {heel}", f"Heel {heel}"), [
            (ends[1] / M_PER_IN - inch, rise), (ends[0] / M_PER_IN + inch, rise)]


def _truss(roof: ResolvedRoof, plane: CutPlane):
    """The roof's truss nearest the cut, where they run the same way."""
    if roof.ridge_direction == plane.axis or roof.host_roof is not None:
        return None
    perp = plane.perp_index
    return min((member for member in roof.members
                if member.category == "roof_truss" and member.truss is not None
                and not member.truss.gable and abs(member.p0[perp] - member.p1[perp]) < 0.05),
               key=lambda member: abs(member.p0[perp] - plane.station_m), default=None)


# --- the stair ----------------------------------------------------------------------------
def _flight_marks(lanes: Sequence[Lane], plane: CutPlane) -> Iterator[Mark]:
    from typehaus.emit.draw.schedules.guard_schedule import in_text
    from typehaus.resolve.stairs.walkline import flight_walklines

    for lane in lanes:
        stair = lane.stair
        riser = in_text(stair.riser_height_m)
        text = (f"{stair.riser_count} risers at {riser}" if stair.layout == "straight"
                else f"Risers {riser}")
        line = [point for run in flight_walklines(stair, flights_only=True) for point in run
                if lane.across[0] <= point[plane.perp_index] <= lane.across[1]]
        if not line:
            continue
        middle = sum(lane.along) / 2.0
        near = min(line, key=lambda point: abs(point[plane.u_index] - middle))
        yield (text,), [(near[plane.u_index] / M_PER_IN, near[2] / M_PER_IN - 1.0)]


def _landing_marks(lanes: Sequence[Lane], plane: CutPlane) -> Iterator[Mark]:
    from typehaus.emit.draw.schedules.guard_schedule import ft_text
    from typehaus.resolve.framing.profiles import cross_section

    for stair in _stairs(lanes):
        for member in stair.members:
            if member.category != "landing":
                continue
            run = LineString([member.p0[:2], member.p1[:2]])
            deck = run.buffer(cross_section(member.profile).width_m / 2.0, cap_style=2)
            points = list(deck.exterior.coords)
            across = [point[plane.perp_index] for point in points]
            if min(across) < plane.station_m < max(across):
                along = [point[plane.u_index] for point in points]
                yield (f"Landing {ft_text(member.z1_m)}",), [
                    ((min(along) + max(along)) / 2.0 / M_PER_IN, member.z1_m / M_PER_IN)]


def _rail_marks(model: ResolvedModel, lanes: Sequence[Lane], plane: CutPlane,
                cut: Cut) -> Iterator[Mark]:
    """The rails the reader sees: those of these stairs, and the guards round them."""
    from typehaus.emit.draw.schedules.guard_schedule import _rail_faces, in_text

    said: set[tuple[str, str]] = set()
    climb = (min((lane.climb[0] for lane in lanes), default=0.0),
             max((lane.climb[1] for lane in lanes), default=0.0) + _GUARD_M)
    for stair in _stairs(lanes):
        around = Polygon(stair.outline).buffer(_BESIDE_M)
        for rail in model.plan.elements_of_kind("Railing"):
            path = LineString([point.xy_m for point in rail.path])
            if rail.serves_stair == stair.tag:
                targets = _along_flight(model, rail, path, stair, plane)
            elif rail.serves_stair is None and around.contains(path):
                targets = _guard_top(model, rail, path, plane, climb)
            else:
                continue
            targets = [at for at in targets
                       if _drawn(cut, at, guard=rail.serves_stair is None)]
            height = in_text(_rail_faces(model, rail)[0])
            kind = {"handrail": "Handrail", "guard": "Guard"}.get(rail.role, "Guard and handrail")
            key = (stair.tag if rail.serves_stair else "", f"{kind} {height}")
            if targets and key not in said:
                said.add(key)
                yield (key[1],), targets


def _drawn(cut: Cut, at: Pt, guard: bool) -> bool:
    """Whether the rail shows there: a nearer flight or floor may stand in front of it. Only a
    guard is ever cut through."""
    spot = Point(at)
    if cut.solid.distance(spot) < _RAIL_IN:
        return guard and not cut.solid.contains(spot)
    return cut.beyond.distance(spot) < _RAIL_IN


def _seen(path: LineString, plane: CutPlane) -> Iterator[tuple[float, float]]:
    """Points of a rail the cut goes through or that stand beyond it."""
    beyond = 1.0 if plane.axis == "x" else -1.0
    ends = (-1e4, 1e4)
    line = LineString([(u, plane.station_m) if plane.axis == "x" else (plane.station_m, u)
                       for u in ends])
    hit = path.intersection(line)
    if hit.geom_type == "Point":
        yield (hit.x, hit.y)
    for share in (0.3, 0.7, 0.5):
        at = path.interpolate(share, normalized=True)
        if beyond * ((at.x, at.y)[plane.perp_index] - plane.station_m) > 0.0:
            yield (at.x, at.y)


def _along_flight(model: ResolvedModel, rail, path: LineString, stair: ResolvedStair,
                  plane: CutPlane) -> list[Pt]:
    from typehaus.emit.draw.schedules.guard_schedule import _rail_faces
    from typehaus.resolve.stairs.walkline import flight_walklines, walkline_z_at

    lines, top = flight_walklines(stair), _rail_faces(model, rail)[0]
    found = []
    for point in _seen(path, plane):
        z = walkline_z_at(lines, point, _REACH_M)
        if z is not None:
            found.append((point[plane.u_index] / M_PER_IN, (z + top) / M_PER_IN - 1.0))
    return found


def _guard_top(model: ResolvedModel, rail, path: LineString, plane: CutPlane,
               climb: tuple[float, float]) -> list[Pt]:
    tops = [solid.z1_m for solid in model.solids
            if solid.category == "railing" and solid.host_ref == rail.tag]
    if not tops or not climb[0] < max(tops) < climb[1]:
        return []
    return [(point[plane.u_index] / M_PER_IN, max(tops) / M_PER_IN - 1.0)
            for point in _seen(path, plane)]
