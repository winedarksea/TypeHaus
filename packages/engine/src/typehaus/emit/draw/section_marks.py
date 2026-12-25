"""What a building section says of the cut itself: a truss roof's heel and overhang where it
crosses the ridge; the risers, headroom, landings and rails of a stair it runs down.

Each number is the one its schedule prints. A cut that crosses neither gains nothing.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator, Sequence
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw.annotate import dim_text_box
from typehaus.emit.draw.key_marks import lead_key
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import ArchDimension, IRNode, NamedPoint, Polyline, Pt, SceneBuilder
from typehaus.emit.draw.section_cuts import Lane, flight_lanes, stair_lanes, uncut_stairs
from typehaus.emit.draw.typography import clear_height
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
_ON_IN = 1.0         #: a cut this near a truss's middle goes through it
_INSIDE_IN = 0.3     #: a heel's string stands this far inside its bearing, paper
_TICK_IN = 0.05      #: half an end tick of a string too short for arrows, paper
_SLIDES = 8          #: places to try each way along a string for its figure


def cut_lanes(model: ResolvedModel, plane: CutPlane, crop,
              lanes: Sequence[Lane] | None = None) -> list[Lane]:
    """The flights ``plane`` runs down inside ``crop``."""
    lanes = stair_lanes(model) if lanes is None else lanes
    return [lane for lane in lanes if lane.cut_at(plane.axis, plane.station_m)
            and (crop is None or crop[0][0] <= lane.along[0] and lane.along[1] <= crop[1][0]
                 and crop[0][1] <= lane.climb[0] and lane.climb[1] <= crop[1][1])]


def _court_lanes(model: ResolvedModel) -> list[Lane]:
    """The flights of the steps down into a sunken court: on one level, so no stair lane."""
    steps = {well.cast.steps_ref for well in getattr(model, "window_wells", ())
             if well.cast is not None}
    return [lane for stair in model.stairs if stair.tag in steps and stair.spiral is None
            and stair.storey == stair.to_storey for lane in flight_lanes(model, stair)]


def _stairs(lanes: Sequence[Lane]) -> list[ResolvedStair]:
    return list({lane.stair.uid: lane.stair for lane in lanes}.values())


def headroom_dimensions(model: ResolvedModel, plane: CutPlane, crop,
                        paper: ClearPaper) -> list[IRNode]:
    """The least headroom over each flight the cut runs down, where it is least; its figure
    slid along the string to where the fewest lines beyond cross it."""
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
        out.append(_clear(paper, ArchDimension(
            ends=ends, p0=(u, foot), p1=(u, head), offset=0.0,
            text=f"{clear_height(found[0] / M_PER_IN)} headroom")))
    return out


def _clear(paper: ClearPaper, dim: ArchDimension) -> ArchDimension:
    _x0, low, _x1, high = dim_text_box(dim, 0.0, 0.0, paper.scale)
    room = max((dim.p1[1] - dim.p0[1] - (high - low)) / 2.0, 0.0)
    slides = [room * k / _SLIDES for k in range(-_SLIDES, _SLIDES + 1)]
    spots = {slide: box(*dim_text_box(dim, 0.0, slide, paper.scale)) for slide in slides}
    with paper.over_faint():
        free = [slide for slide in slides if paper.free(spots[slide])]
    if not free:
        report(_LOG, "overlap", dim.text or "", "no clear paper", "%s is lettered over the "
               "drawing", dim.text, box=(*dim.p0, *dim.p1))
        return dim
    return dim.model_copy(update={"text_along": min(free, key=lambda slide: (
        round(paper.faint_run(spots[slide]), 1), abs(slide), slide))})


def cut_marks(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
              cut: Cut, crop) -> None:
    """Bare names led to what they measure, each on clear paper or reported lost."""
    lanes = cut_lanes(model, plane, crop)
    if crop is None:
        _heels(b, paper, model, plane, cut)
    court = cut_lanes(model, plane, crop, _court_lanes(model))
    marks = [*(_eave_marks(model, plane, cut) if crop is None else ()),
             *_flight_marks([*lanes, *court], plane), *_landing_marks(lanes, plane),
             *_rail_marks(model, lanes, plane, cut)]
    for texts, targets in marks:
        if not any(lead_key(b, paper, text, target, boxed=False, reaches=(reach,))
                   for reach in (1.0, 2.5) for text in texts for target in targets):
            report(_LOG, "lost", texts[0], "no clear paper", "no clear paper for %s", texts[0],
                   box=(*targets[0], *targets[0]))


def report_uncut_stairs(model: ResolvedModel) -> None:
    """A stair no section goes through is said, once for the set."""
    from typehaus.emit.draw.schedules.guard_schedule import stair_name

    for stair in uncut_stairs(model):
        what = "spiral stair" if stair.spiral is not None else "stair with no straight flight"
        name = stair_name(model, stair).lower()
        report(_LOG, "note", f"stair section, {name}", f"none is drawn: a {what}",
               "no section is drawn through the %s, %s", what, name)


Mark = tuple[tuple[str, ...], list[Pt]]   #: wordings, longest first, and places to point at


# --- the eave -----------------------------------------------------------------------------
def _eave_marks(model: ResolvedModel, plane: CutPlane, cut: Cut) -> Iterator[Mark]:
    from typehaus.emit.draw.roof_dimensions import footprint_box
    from typehaus.emit.draw.roof_tables import roof_length
    from typehaus.resolve.roof_overhangs import roof_overhangs

    sides = ("west", "east") if plane.axis == "x" else ("south", "north")
    for roof in model.roofs:
        shape = cut.by_uid.get(roof.uid)
        if shape is None or not _trusses(roof, plane):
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
                found.setdefault(f"Overhang {roof_length(wide)}", []).append(
                    (u, chord.bounds[1]))
        yield from (((text,), at) for text, at in found.items())


def _heels(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
           cut: Cut) -> None:
    """The heel of each roof truss the cut goes through, from the plate to the top of
    the top chord at the outside face of the bearing, which a line ties the string to. It is too
    short for its figure, which is led to it."""
    from typehaus.emit.draw.roof_tables import roof_length

    for roof in model.roofs:
        on = [truss for truss in _trusses(roof, plane) if roof.uid in cut.by_uid
              and abs(truss.p0[plane.perp_index] - plane.station_m) < _ON_IN * M_PER_IN]
        if not on:
            continue
        low, heel = on[0].z0_m / M_PER_IN, on[0].truss.heel_m
        text = f"{roof_length(heel)} truss heel"
        ends = sorted(point[plane.u_index] / M_PER_IN for point in (on[0].p0, on[0].p1))
        for end, way in ((ends[1], -1.0), (ends[0], 1.0)):
            u = end + way * paper.inches(_INSIDE_IN)
            top, tick = low + heel / M_PER_IN, paper.inches(_TICK_IN)
            if lead_key(b, paper, text, (u, (low + top) / 2.0), (0.0, 1.0), boxed=False):
                b.extend([Polyline(points=points, layer="A-ANNO-DIMS", lineweight=REFERENCE)
                          for points in (((u, low), (u, top)),
                                         ((u - tick, low), (u + tick, low)),
                                         ((end, top), (u + way * tick, top)))])
                break
        else:
            report(_LOG, "lost", text, "no clear paper", "no clear paper for %s", text,
                   box=(ends[1], low, ends[1], low))


def _trusses(roof: ResolvedRoof, plane: CutPlane) -> list:
    """The roof's trusses that run the way the cut does, its gable ends left out."""
    if roof.ridge_direction == plane.axis or roof.host_roof is not None:
        return []
    perp = plane.perp_index
    return [member for member in roof.members
            if member.category == "roof_truss" and member.truss is not None
            and not member.truss.gable and abs(member.p0[perp] - member.p1[perp]) < 0.05]


# --- the stair ----------------------------------------------------------------------------
def _flight_marks(lanes: Sequence[Lane], plane: CutPlane) -> Iterator[Mark]:
    from typehaus.emit.draw.schedules.guard_schedule import in_text

    for lane in lanes:
        stair = lane.stair
        riser = in_text(stair.riser_height_m)
        text = (f"{stair.riser_count} risers at {riser}" if stair.layout == "straight"
                else f"Risers {riser}")
        if targets := _nosings([lane], plane, (0.5,)):
            yield (text,), targets


def _nosings(lanes: Sequence[Lane], plane: CutPlane,
             shares: tuple[float, ...] = (0.7, 0.95, 0.3)) -> list[Pt]:
    """The nosings nearest these shares of each flight's run."""
    from typehaus.resolve.stairs.walkline import flight_walklines

    out = []
    for lane in lanes:
        line = [point for run in flight_walklines(lane.stair, flights_only=True) for point in run
                if lane.across[0] <= point[plane.perp_index] <= lane.across[1]]
        for share in shares if line else ():
            at = lane.along[0] + share * (lane.along[1] - lane.along[0])
            near = min(line, key=lambda point: abs(point[plane.u_index] - at))
            out.append((near[plane.u_index] / M_PER_IN, near[2] / M_PER_IN - 1.0))
    return out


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
    """The rails the reader sees: those of these stairs, and the guards round them. A stair
    whose handrails all stand out of sight says where they are."""
    from typehaus.emit.draw.schedules.guard_schedule import _rail_faces, _sides, in_text

    said: set[tuple[str, str]] = set()
    climb = (min((lane.climb[0] for lane in lanes), default=0.0),
             max((lane.climb[1] for lane in lanes), default=0.0) + _GUARD_M)
    for stair in _stairs(lanes):
        around = Polygon(stair.outline).buffer(_BESIDE_M)
        hands: list = []
        seen = False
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
            if rail.serves_stair and rail.role in ("handrail", "guard_and_handrail"):
                hands.append((rail, height))
                seen = seen or bool(targets)
            kind = {"handrail": "Handrail", "guard": "Guard"}.get(rail.role, "Guard and handrail")
            key = (stair.tag if rail.serves_stair else "", f"{kind} {height}")
            if targets and key not in said:
                said.add(key)
                yield (key[1],), targets
        if hands and not seen:
            height = " and ".join(sorted({height for _rail, height in hands}))
            side = " and ".join(sorted(_sides(model, hands[0][0], Polygon(stair.outline))))
            where = "Handrails both sides" if len(hands) > 1 else f"Handrail {side} side"
            yield (f"{where}, {height} above nosings", f"{where}, {height}"), _nosings(
                [lane for lane in lanes if lane.stair is stair], plane)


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
