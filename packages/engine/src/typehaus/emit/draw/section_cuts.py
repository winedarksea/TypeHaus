"""Where a house is cut: the building sections every set draws, placed by rule.

The centre cut always prints. A house that drew no such section itself also gets one across the
main roof's ridge, for the trusses, the eaves and the floors at once, and one down each main
stair no full cut already runs down, and one across the retaining and court walls none of these
goes through (:mod:`section_walls`). Where the centre cut itself crosses the ridge it is that
section, and stands on a truss. Ids and numbers are the cut's own: a section the house
draws later renumbers none of these.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.view_titles import slice_title, storey_name
from typehaus.model.enums import SliceKind
from typehaus.model.views import Slice
from typehaus.quantities import M_PER_FT, M_PER_IN, m, pt
from typehaus.resolve import compass
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedStair

CENTER, CROSS, STAIR = "section.center", "section.cross", "section.stair"
WALLS, GARAGE = "section.walls", "section.garage"

_WALL_CLEAR_M = 2.0 * M_PER_IN     #: air between a cut and a wall beside it
_STATION_STEP_M = 3.0 * M_PER_IN
_STATION_STEPS = 24
_GABLE_CLEAR_M = 3.0 * M_PER_FT    #: a cross cut this near a gable end shows only its framing
_OFF_WALK = 0.2                    #: and a stair's own does, clear of the plan's walking arrow
_LANE_SHARE = 0.25                 #: of a flight's width, how far off its middle a cut may run
_MIDDLE = (0.2, 0.8)               #: of the house's length: a stair past this is cut on its own
_STAIR_PAST_M = 3.0 * M_PER_FT     #: what a stair's own cut shows past its ends
_UNDER_M = 1.5 * M_PER_FT
_OVER_M = 9.0 * M_PER_FT
#: What a foot of room on a cross cut is worth to its reader.
_ROOMS = {"living": 3.0, "kitchen": 3.0, "dining": 3.0, "media": 3.0, "bedroom": 2.0,
          "office": 2.0, "hobby": 2.0, "hallway": 1.0, "foyer": 1.0}
_WINDOW, _DOOR, _ASIDE = 12.0, -4.0, -25.0   #: head and sill; a gap in a wall; a stair or dormer


@dataclass(frozen=True)
class BuildingCut:
    """One building section of the set."""

    id: str
    view: Slice
    title: str
    authored: bool = False
    stairs: tuple[str, ...] = field(default=())   #: the stairs it runs down
    walls: tuple[str, ...] = ()                    #: the free walls it was made for

    @property
    def plane(self) -> CutPlane:
        return section_plane(self.view)

    @property
    def crop(self):
        return (self.view.crop[0].xy_m, self.view.crop[1].xy_m) if self.view.crop else None


@dataclass(frozen=True)
class Lane:
    """One straight flight: across the cut that runs down it, along it, and its climb, metres."""

    stair: ResolvedStair
    axis: str
    across: tuple[float, float]
    along: tuple[float, float]
    climb: tuple[float, float]

    @property
    def middle(self) -> float:
        return sum(self.across) / 2.0

    def cut_at(self, axis: str, station: float) -> bool:
        spare = 0.1 * (self.across[1] - self.across[0])
        return axis == self.axis and self.across[0] + spare < station < self.across[1] - spare


def section_plane(view: Slice) -> CutPlane:
    """A section ``Slice``'s cut plane."""
    axis = view.cut_direction or "x"
    origin = view.cut_origin.xy_m
    return CutPlane(axis=axis, station_m=origin[1] if axis == "x" else origin[0])


def center_section_view(model: ResolvedModel) -> Slice:
    """The centre cut's slice."""
    return building_cuts(model)[0].view


def building_cuts(model: ResolvedModel) -> tuple[BuildingCut, ...]:
    """Every building section of the house: centre cut, derived cuts, authored ones, wall cuts."""
    return memo(model, "building cuts", lambda: _building_cuts(model))


def _building_cuts(model: ResolvedModel) -> tuple[BuildingCut, ...]:
    drawn = [item for item in model.plan.elements_of_kind("Slice")
             if item.kind.value in ("section", "detail") and item.cut_origin is not None]
    lanes = [lane for lane in stair_lanes(model) if not any(_shows(item, lane) for item in drawn)]
    roof = _main_roof(model)
    across = None
    if roof is not None and not any(_crosses_ridge(item, roof) for item in drawn):
        across = "y" if roof.ridge_direction == "x" else "x"
    if roof is not None and across == "x" and _frames(roof, "x", ("roof_truss",)):
        middle = _across_station(model, roof, lanes, "x")
    else:
        middle = _center_station(model)
    along = _slice(1, "HOUSE-CENTER", "x", middle)
    left = [lane for lane in lanes if not _shows(along, lane)]
    crossed = None
    if roof is not None and across == "y":
        crossed = _slice(2, "HOUSE-CROSS", "y", _across_station(model, roof, left, "y"))
        left = [lane for lane in left if not _shows(crossed, lane)]
    name = "Long section" if crossed is not None else "Building section"
    out = [_cut(model, CENTER, along, name, lanes)]
    if crossed is not None:
        out.append(_cut(model, CROSS, crossed, "Cross section", lanes))
    out += _stair_cuts(model, left)
    authored = [BuildingCut(f"section.{item.tag}", item, slice_title(item), authored=True)
                for item in model.plan.elements_of_kind("Slice")
                if item.kind is SliceKind.SECTION]
    drawn += [cut.view for cut in out]
    return (*out, *authored, *_garage_cuts(model, drawn), *_wall_cuts(model, drawn))


def _seen(drawn: Sequence[Slice]) -> list:
    return [(section_plane(view), tuple(corner.xy_m for corner in view.crop) if view.crop
             else None) for view in drawn]


def _garage_cuts(model: ResolvedModel, drawn: Sequence[Slice]) -> Iterator[BuildingCut]:
    from typehaus.emit.draw.section_garage import garage_cut

    if (cut := garage_cut(model, _seen(drawn))) is not None:
        view = _slice(70, "GARAGE", cut.axis, cut.station, cut.crop)
        yield BuildingCut(GARAGE, view, f"Garage section, looking {_looking(model, view)}")


def _wall_cuts(model: ResolvedModel, drawn: Sequence[Slice]) -> Iterator[BuildingCut]:
    from typehaus.emit.draw.section_walls import wall_cuts

    for number, cut in enumerate(wall_cuts(model, _seen(drawn)), 80):
        view = _slice(number, f"WALLS-{cut.walls[0]}", cut.axis, cut.station, cut.crop)
        yield BuildingCut(f"{WALLS}.{cut.walls[0]}", view,
                          f"Retaining wall section, looking {_looking(model, view)}",
                          walls=cut.walls)


def _slice(number: int, name: str, axis: str, station: float, crop=None) -> Slice:
    origin = pt(m(0), m(station)) if axis == "x" else pt(m(station), m(0))
    return Slice(uid=f"RNDSEC{number:05d}", tag=f"SECTION-{name}", kind=SliceKind.SECTION,
                 cut_origin=origin, cut_direction=axis,
                 crop=crop and tuple(pt(m(u), m(z)) for u, z in crop))


def _cut(model: ResolvedModel, view_id: str, view: Slice, name: str,
         lanes: Sequence[Lane]) -> BuildingCut:
    stairs = tuple(dict.fromkeys(lane.stair.tag for lane in lanes if _shows(view, lane)))
    through = f" through the stair{'s' * (len(stairs) > 1)}" if stairs else ""
    return BuildingCut(view_id, view, f"{name}{through}, looking {_looking(model, view)}",
                       stairs=stairs)


def _looking(model: ResolvedModel, view: Slice) -> str:
    """The way the reader faces, by true compass. An ``x`` cut looks up the plan, ``y`` left."""
    from typehaus.emit.draw.elevation import FACE_NAMES

    way = (0.0, 1.0) if section_plane(view).axis == "x" else (-1.0, 0.0)
    return FACE_NAMES[compass.facade_name(way, model.plan.project.site)].lower()


# --- the house ----------------------------------------------------------------------------
def _dwelling(model: ResolvedModel) -> set[str]:
    return {storey.tag for building in model.plan.buildings() if building.kind == "dwelling"
            for storey in model.plan.storeys_of(building.tag)}


def _main_roof(model: ResolvedModel) -> ResolvedRoof | None:
    """The dwelling's largest roof."""
    here = _dwelling(model)
    return max((roof for roof in model.roofs if roof.storey in here and roof.host_roof is None
                and roof.footprint), key=lambda roof: (roof.surface_area_m2, roof.tag),
               default=None)


def _spans(ring, axis: int) -> tuple[float, float]:
    values = [point[axis] for point in ring]
    return min(values), max(values)


def _crosses_ridge(view: Slice, roof: ResolvedRoof) -> bool:
    """Whether a section the house drew shows this roof from eave to eave."""
    plane = section_plane(view)
    if plane.axis == roof.ridge_direction or not _between(
            plane.station_m, _spans(roof.footprint, plane.perp_index)):
        return False
    if view.crop is None:
        return True
    (u0, z0), (u1, z1) = (corner.xy_m for corner in view.crop)
    low, high = _spans(roof.footprint, plane.u_index)
    return (min(u0, u1) < low + 0.2 * (high - low) and max(u0, u1) > high - 0.2 * (high - low)
            and max(z0, z1) > roof.ridge_z_m - 0.3)


def _perp(axis: str) -> int:
    """The coordinate a cut along ``axis`` stands at."""
    return 1 if axis == "x" else 0


def _between(value: float, span: tuple[float, float]) -> bool:
    return span[0] < value < span[1]


# --- down a stair -------------------------------------------------------------------------
def stair_lanes(model: ResolvedModel) -> list[Lane]:
    """Every straight flight of the dwelling's stairs from one storey to another."""
    return memo(model, "stair lanes", lambda: _stair_lanes(model))


def _stair_lanes(model: ResolvedModel) -> list[Lane]:
    here, out = _dwelling(model), []
    for stair in model.stairs:
        if stair.spiral is not None or stair.storey == stair.to_storey \
                or not {stair.storey, stair.to_storey} <= here:
            continue
        out += flight_lanes(model, stair)
    return out


def flight_lanes(model: ResolvedModel, stair: ResolvedStair) -> list[Lane]:
    """``stair``'s own straight flights."""
    flights: dict[str, list] = defaultdict(list)
    for member in stair.members:
        if member.category == "tread" and member.riser_line is not None:
            flights[member.child_key.rsplit("-", 1)[0]].append(member)
    base = stair.base_elevation_m if stair.base_elevation_m is not None \
        else model.plan.storey(stair.storey).elevation.meters
    top = stair.arrival_elevation_m if stair.arrival_elevation_m is not None \
        else model.plan.storey(stair.to_storey).elevation.meters
    out = []
    for treads in flights.values():
        a, b = treads[0].riser_line
        axis = "x" if abs(a[1] - b[1]) > abs(a[0] - b[0]) else "y"
        points = [point for tread in treads for point in tread.riser_line]
        out.append(Lane(stair, axis, _spans(points, 1 if axis == "x" else 0),
                        _spans(points, 0 if axis == "x" else 1), (base, top)))
    return out


def _shows(view: Slice, lane: Lane) -> bool:
    """Whether ``view`` runs down this flight and shows all of its stair's climb."""
    plane = section_plane(view)
    if not lane.cut_at(plane.axis, plane.station_m):
        return False
    if view.crop is None:
        return True
    (u0, z0), (u1, z1) = (corner.xy_m for corner in view.crop)
    return (min(u0, u1) <= lane.along[0] and max(u0, u1) >= lane.along[1]
            and min(z0, z1) <= lane.climb[0] and max(z0, z1) >= lane.climb[1])


def _best_lane(lanes: Sequence[Lane], axis: str) -> tuple[float, list[Lane]] | None:
    """The station down most stairs, and the flights it runs down. Of a pair of flights side by
    side the near one is cut, so the other stands behind it."""
    found = [(lane.middle, [other for other in lanes if other.cut_at(axis, lane.middle)])
             for lane in lanes if lane.axis == axis]
    near = 1.0 if axis == "x" else -1.0
    return min(found, key=lambda item: (-len({lane.stair.tag for lane in item[1]}),
                                        round(near * item[0], 3)), default=None)


def _down_a_stair(model: ResolvedModel, lanes: Sequence[Lane], roof: ResolvedRoof,
                  axis: str) -> float | None:
    """A station for the cut across the ridge that runs down a stair near the house's middle,
    on a truss where one stands over the flight."""
    best = _best_lane(lanes, axis)
    if best is None:
        return None
    middle, cut = best
    low, high = _spans(roof.footprint, _perp(axis))
    if not _between((middle - low) / (high - low), _MIDDLE):
        return None
    along = _Along(model, axis)
    spare = _LANE_SHARE * min(lane.across[1] - lane.across[0] for lane in cut)
    trusses = [at for at in _frames(roof, axis, ("roof_truss",)) if abs(at - middle) <= spare]
    steps = trusses + [middle + spare * k / 4.0 for k in range(-4, 5)]
    return min(steps, key=lambda at: (along.sliced(at), at not in trusses,
                                      round(abs(at - middle), 6), at))


def _stair_cuts(model: ResolvedModel, lanes: list[Lane]) -> Iterator[BuildingCut]:
    """A cut of its own down each stair no other section runs down; stairs one over the other
    share one."""
    number = 3
    while lanes:
        found = [best for axis in "xy" if (best := _best_lane(lanes, axis)) is not None]
        middle, cut = max(found, key=lambda item: len({lane.stair.tag for lane in item[1]}))
        stairs = {lane.stair.tag: lane.stair for lane in cut}
        axis = cut[0].axis
        wide = min(lane.across[1] - lane.across[0] for lane in cut)
        station = middle + _OFF_WALK * wide * (-1.0 if axis == "x" else 1.0)
        if not all(lane.cut_at(axis, station) for lane in cut):
            station = middle
        ends = [_spans(stair.outline, 0 if axis == "x" else 1) for stair in stairs.values()]
        base, top = min(lane.climb[0] for lane in cut), max(lane.climb[1] for lane in cut)
        above = min((s.elevation.meters for s in model.plan.storeys if s.tag in _dwelling(model)
                     and top + 0.5 * _OVER_M < s.elevation.meters < top + 1.5 * _OVER_M),
                    default=top + _OVER_M)
        low, high = min(low for low, _high in ends), max(high for _low, high in ends)
        house = _siding(model, {s for stair in stairs.values()
                                for s in (stair.storey, stair.to_storey)},
                        CutPlane(axis=axis, station_m=station), (low, high))
        crop = ((max(low - _STAIR_PAST_M, house[0]), base - _UNDER_M),
                (min(high + _STAIR_PAST_M, house[1]), above + 0.5 * M_PER_FT))
        lowest = min(stairs.values(), key=lambda s: (model.plan.storey(
            s.storey).elevation.meters, s.tag))
        last = max(cut, key=lambda lane: lane.climb[1]).stair
        view = _slice(number, f"STAIR-{lowest.tag}", axis, station, crop)
        yield BuildingCut(
            f"{STAIR}.{lowest.tag}", view,
            f"Stair section, {storey_name(lowest.storey).lower()} to "
            f"{storey_name(last.to_storey).lower()}, looking {_looking(model, view)}",
            stairs=tuple(stairs))
        number += 1
        lanes = [lane for lane in lanes if lane.stair.tag not in stairs]


def _siding(model: ResolvedModel, storeys: set[str], plane: CutPlane,
            stair: tuple[float, float]) -> tuple[float, float]:
    """The faces of the outside walls the cut goes through past either end of a stair: what
    stands outdoors is no part of its section."""
    found = [span for wall in model.walls if wall.storey in storeys
             and (skin := wall.depth_layers()[-1:]) and skin[0].function == "cladding"
             for span in ring_intervals(tuple(skin[0].polygon), plane)]
    return (min((a for a, _b in found if a < stair[0]), default=-1e6),
            max((b for _a, b in found if b > stair[1]), default=1e6))


def uncut_stairs(model: ResolvedModel) -> list[ResolvedStair]:
    """The dwelling's stairs from storey to storey that no section of the set goes through: a
    spiral, or one with no straight flight to run down."""
    here, cuts = _dwelling(model), building_cuts(model)
    shown = {tag for cut in cuts for tag in cut.stairs}

    def through(cut: BuildingCut, stair: ResolvedStair) -> bool:
        low, high = _spans(stair.outline, cut.plane.perp_index)
        along = _spans(stair.outline, cut.plane.u_index)
        return low < cut.plane.station_m < high and (
            cut.crop is None or cut.crop[0][0] < sum(along) / 2.0 < cut.crop[1][0])

    laned = {lane.stair.tag for lane in stair_lanes(model)}
    return [stair for stair in model.stairs if stair.storey != stair.to_storey
            and {stair.storey, stair.to_storey} <= here and stair.tag not in shown | laned
            and not any(through(cut, stair) for cut in cuts)]


# --- clear of the walls -------------------------------------------------------------------
def _center_station(model: ResolvedModel) -> float:
    """Near the dwelling walls' mid ``y``, off any wall that runs along the cut: a section that
    slices a partition lengthwise draws its studs where the room should be."""
    here = _dwelling(model)
    stations = [point[1] for wall in model.walls if wall.storey in here for point in wall.axis]
    middle = (min(stations) + max(stations)) / 2.0 if stations else 0.0
    along = _Along(model, "x", walls_only=True)
    steps = [middle + k * _STATION_STEP_M for k in range(-_STATION_STEPS, _STATION_STEPS + 1)]
    return min(steps, key=lambda at: (along.sliced(at), round(abs(at - middle), 6), at))


class _Along:
    """What lies lengthwise along a cut: walls, and unless ``walls_only`` posts and beams."""

    def __init__(self, model: ResolvedModel, axis: str, walls_only: bool = False) -> None:
        here, perp, u = _dwelling(model), _perp(axis), 1 - _perp(axis)
        self._rows = [(wall.axis[0][perp], wall.thickness_m / 2.0 + _WALL_CLEAR_M,
                       abs(wall.axis[1][u] - wall.axis[0][u])) for wall in model.walls
                      if wall.storey in here
                      and abs(wall.axis[1][perp] - wall.axis[0][perp]) < 0.01]
        for solid in () if walls_only else model.solids:
            if solid.category not in ("column", "beam") or len(solid.outline) < 3:
                continue
            low, high = _spans(solid.outline, perp)
            left, right = _spans(solid.outline, u)
            if solid.category == "column" or right - left > high - low:
                self._rows.append(((low + high) / 2.0, (high - low) / 2.0 + _WALL_CLEAR_M,
                                   max(right - left, 1.0)))

    def sliced(self, station: float) -> float:
        return round(sum(run for at, reach, run in self._rows if abs(at - station) < reach), 3)


# --- across the ridge ---------------------------------------------------------------------
def _frames(roof: ResolvedRoof, axis: str,
            kinds: tuple[str, ...] = ("roof_truss", "rafter")) -> list[float]:
    """Where a cut along ``axis`` runs down a truss or rafter, clear of the gable ends."""
    at = _perp(axis)
    low, high = _spans(roof.footprint, at)
    ends = (low + _GABLE_CLEAR_M, high - _GABLE_CLEAR_M)
    return sorted({round((member.p0[at] + member.p1[at]) / 2.0, 4) for member in roof.members
                   if member.category in kinds and abs(member.p0[at] - member.p1[at]) < 0.05
                   and _between(member.p0[at], ends)})


def _across_station(model: ResolvedModel, roof: ResolvedRoof, lanes: Sequence[Lane],
                    axis: str) -> float:
    """The cut across the ridge: down a stair near the middle, else the truss or rafter of
    ``roof`` it shows most from, clear of walls and posts, through the rooms people live in,
    with a window's head and sill in it."""
    if (down := _down_a_stair(model, lanes, roof, axis)) is not None:
        return down
    low, high = _spans(roof.footprint, _perp(axis))
    steps = _frames(roof, axis)
    if not steps:
        count = max(2, int((high - low) / _STATION_STEP_M))
        steps = [low + (high - low) * k / count for k in range(1, count)]
    along, middle = _Along(model, axis), (low + high) / 2.0
    return min(steps, key=lambda at: (along.sliced(at), -_worth(model, roof, at, axis),
                                      round(abs(at - middle), 6), at))


def _worth(model: ResolvedModel, roof: ResolvedRoof, station: float, axis: str) -> float:
    here, plane, perp = _dwelling(model), CutPlane(axis=axis, station_m=station), _perp(axis)
    total = 0.0
    for room in model.rooms:
        use = str(getattr(room.occupancy, "value", room.occupancy))
        if room.storey in here and use in _ROOMS:
            total += _ROOMS[use] * sum(b - a for a, b in ring_intervals(
                tuple(room.clear_face), plane)) / M_PER_FT
    walls = {wall.tag: wall for wall in model.walls if wall.storey in here}
    for opening in model.openings:
        wall = walls.get(opening.host_wall)
        if wall is None or abs(wall.axis[1][1 - perp] - wall.axis[0][1 - perp]) > 0.01:
            continue
        way = 1.0 if wall.axis[1][perp] > wall.axis[0][perp] else -1.0
        at = wall.axis[0][perp] + way * opening.center_along_m
        if abs(at - station) < opening.width_m / 2.0 - _STATION_STEP_M:
            total += _WINDOW if opening.kind == "window" else _DOOR
    aside = [stair.outline for stair in model.stairs if stair.storey in here]
    aside += [other.footprint for other in model.roofs if other.host_roof == roof.tag]
    return round(total + sum(_ASIDE for ring in aside if ring
                             and _between(station, _spans(ring, perp))), 3)
