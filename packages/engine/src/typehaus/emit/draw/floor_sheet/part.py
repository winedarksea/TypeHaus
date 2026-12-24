"""What one sheet draws of a storey, at one scale: the plan, or its side of a match line.

A storey too long for the scale it wants is cut where open ground crosses it, a sheet to each
side that has rooms. ``storey_views`` settles that off the walls alone, before any drawing.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in, wall_face_bounds
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet import features, labels
from typehaus.emit.draw.floor_sheet.canvas import TAG, Box, Canvas
from typehaus.emit.draw.floor_sheet.ceiling_lines import (
    emit_ceiling_lines,
    letter_ceiling_lines,
)
from typehaus.emit.draw.floor_sheet.dims import (
    LAYER,
    Frame,
    emit_dimensions,
    emit_overall,
    plan_faces,
)
from typehaus.emit.draw.floor_sheet.equipment import (
    emit_equipment,
    emit_wall_pipes,
    name_equipment,
)
from typehaus.emit.draw.floor_sheet.jambs import emit_jambs, reserve_lengths
from typehaus.emit.draw.floor_sheet.outdoor import (
    emit_outdoor_sizes,
    emit_radon,
    name_radon,
    outside_posts,
    string,
)
from typehaus.emit.draw.floor_sheet.refs import (
    emit_match_line,
    emit_references,
    enlarged_refs,
    reserve_cuts,
    section_cuts,
)
from typehaus.emit.draw.floor_sheet.room_names import emit_room_names, room_rows
from typehaus.emit.draw.floor_sheet.wall_steps import emit_steps, step_point
from typehaus.emit.draw.floor_sheet.wall_types import SheetWalls, emit_wall_marks
from typehaus.emit.draw.floor_sheet.walls import cut_walls, emit_walls, wall_shape
from typehaus.emit.draw.floor_sheet.wells import emit_well_lines, name_wells
from typehaus.emit.draw.foundation_views import view_at
from typehaus.emit.draw.key_plan import (
    KeyPart,
    KeyPlan,
    outline,
    part_names,
    rooms_beside,
)
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.schedules.opening_facts import escape_words
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

LARGEST = 0.375       #: the largest scale a floor plan prints at
CAPTION_IN = 0.62     #: at the sheet's lower left, for the view's title and scale bar
_STRIP_IN = 0.40      #: paper between a wall and the match line past it, for its marks
_LEAST_PAST_IN = 1.4  #: a side of the plan never takes less for its strings
_TOL_IN = 1.0
_FAR = 1e6


@dataclass(frozen=True)
class StoreyView:
    """One sheet of a storey: ``half`` is its side of the match line, "" where there is none."""

    id: str
    half: str = ""              #: "S" or "N"
    name: str = ""              #: "HOUSE", "GARAGE"
    beyond: str = ""            #: what is past the line
    beyond_view: str = ""       #: the view that draws it, "" for the foundation plan


@dataclass
class Part:
    canvas: Canvas
    box: Box                                  #: what it covers, model inches
    openings: list = field(default_factory=list)
    alarms: set[str] = field(default_factory=set)
    walls: set[str] = field(default_factory=set)
    chases: bool = False
    pipes: bool = False                       #: a drain or vent shows in a wall
    slopes: bool = False                      #: ceiling height lines show
    faces: tuple[float, float, float, float] | None = None   #: outside faces, metres
    types: SheetWalls | None = None
    decks: bool = False
    jambs: bool = False                       #: an opening is set out where it stands
    steps: bool = False                       #: a wall's studs step, by a figure there
    rooms: tuple = ()                         #: rows of what small rooms could not letter
    centers: dict = field(default_factory=dict)   #: ``Frame.centers``
    foundation: str = "foundation.plan"       #: the view that draws what it stands on

    def size(self) -> tuple[float, float]:
        """Paper inches."""
        per = self.canvas.per
        return (self.box[2] - self.box[0]) / per, (self.box[3] - self.box[1]) / per


def match_height(model: ResolvedModel, storey: str) -> tuple[float, float] | None:
    """``(from, to)``: the open strip a match line may run in, between two blocks of the plan."""
    return memo(model, ("match height", storey), lambda: _match_height(model, storey))


def _match_height(model: ResolvedModel, storey: str) -> tuple[float, float] | None:
    shapes = [wall_shape(w).bounds for w in cut_walls(model, storey)]
    if not shapes:
        return None
    low, high = min(b[1] for b in shapes), max(b[3] for b in shapes)
    best = None
    for y in sorted({b[3] for b in shapes}):
        under = [b for b in shapes if b[3] <= y + _TOL_IN]
        over = [b for b in shapes if b[1] >= y - _TOL_IN]
        if len(under) + len(over) < len(shapes) or min(y - low, high - y) < 0.2 * (high - low):
            continue
        # A lone screen wall may cross the strip; what stands across the plan bounds it.
        broad = [b[1] for b in over if b[2] - b[0] > 48.0]
        cost = max(y - low, high - y)
        if broad and (best is None or cost < best[0]):
            best = (cost, y, min(broad))
    return None if best is None else best[1:]


def fits(model: ResolvedModel, storey: str, scale: float, broken: bool,
         paper: tuple[float, float]) -> bool:
    """Whether the walls alone, with the least their strings take, could fit: a cheap no."""
    _vx, _vy, vw, vh = viewport_box(paper)
    vh -= CAPTION_IN
    faces = wall_face_bounds(cut_walls(model, storey))
    if faces is None:
        return False
    x0, x1, y0, y1 = (v / M_PER_IN * scale / 12.0 for v in faces)
    if x1 - x0 + 2 * _LEAST_PAST_IN > vw:
        return False
    if not broken:
        return y1 - y0 + 2 * _LEAST_PAST_IN <= vh
    strip = match_height(model, storey)
    if strip is None:
        return False
    at = strip[0] * scale / 12.0
    return max(at - y0, y1 - at) + _LEAST_PAST_IN <= vh


def storey_views(model: ResolvedModel, storey: str, paper: tuple[float, float],
                 ) -> tuple[StoreyView, ...]:
    """The sheets ``storey`` takes, its own number first. ``model`` is the level's."""
    whole = StoreyView(f"plan.{storey}")
    rungs = [scale for scale, _label in ARCH_SCALES if scale <= LARGEST]
    broken = next((cut for scale in rungs for cut in (False, True)
                   if fits(model, storey, scale, cut, paper)), False)
    strip = match_height(model, storey) if broken else None
    if strip is None:
        return (whole,)
    at = (strip[0] + _TOL_IN) * M_PER_IN
    own = rooms_beside((r for r in model.rooms if r.storey == storey), at)
    names = part_names(*(rooms or beyond for rooms, beyond in
                         zip(own, rooms_beside(model.rooms, at), strict=True)))
    # The house keeps the storey's number, whichever side of the line it is on.
    first = names.index("HOUSE") if "GARAGE" in names else int(bool(own[1]) and not own[0])
    other = 1 - first
    second = f"{whole.id}.{names[other].split()[0].lower()}" if own[other] else ""
    beyond = names[other] if second else f"{names[other]} FOUNDATION"
    views = [StoreyView(whole.id, "SN"[first], names[first], beyond, second)]
    if second:
        views.append(StoreyView(second, "SN"[other], names[other], names[first], whole.id))
    return tuple(views)


def part_window(model: ResolvedModel, storey: str, scale: float, view: StoreyView,
                ) -> tuple[float | None, Box | None]:
    """Where the match line of ``view`` runs, model inches, and its side of it."""
    strip = match_height(model, storey) if view.half else None
    if strip is None:
        return None, None
    y = min(strip[0] + _STRIP_IN * 12.0 / scale, (strip[0] + strip[1]) / 2.0)
    return y, (-_FAR, -_FAR, _FAR, y) if view.half == "S" else (-_FAR, y, _FAR, _FAR)


def emit_part_line(c: Canvas, house: ResolvedModel, model: ResolvedModel, storey: str,
                   view: StoreyView, frame: Frame, y: float) -> None:
    """The match line at ``y``, and the sheet past it."""
    where = _beyond_sheet(house, view, match_height(model, storey))
    emit_match_line(c, y, frame, view.half == "S", (
        "MATCH LINE", f"{view.beyond}, {'NORTH' if view.half == 'S' else 'SOUTH'}"
        + (f": SEE {where}" if where else "")))


def draw_part(house: ResolvedModel, storey: str, scale: float, view: StoreyView,
              ) -> Part | None:
    model, half = model_at_level(house, storey), view.half
    y, window = part_window(model, storey, scale, view)
    if half and y is None:
        return None
    c = Canvas(scale, window)
    c.name = view.id
    poche = emit_walls(c, model, storey)
    faces, sides = plan_faces(c, model, storey)[1], {"S": "SWE", "N": "NWE"}.get(half, "SWEN")
    if faces is None:
        return None
    cuts = section_cuts(house, storey, faces, sides)
    crossed = reserve_cuts(c, cuts)
    pipes = emit_wall_pipes(c, model, storey)
    features.emit_columns(c, model, storey)
    decks = features.emit_decks(c, model, storey)
    features.emit_guards(c, model, storey)
    features.emit_placeables(c, model, storey, decks)
    emit_well_lines(c, model, storey)
    machines = emit_equipment(c, model, storey)
    slopes = emit_ceiling_lines(c, model, storey)
    rings, chases = labels.emit_voids(c, model, storey, poche)
    labels.emit_overhead_hatches(c, model, storey)
    features.emit_stair_plan(c, model, storey, rings)
    alarms = labels.emit_alarms(c, model, storey)
    enlarged = enlarged_refs(house, storey)
    cut = emit_room_names(c, model, storey, enlarged, small=True, building=poche)
    shown = labels.emit_opening_marks(c, model, storey, escape_words(model), poche)
    name_wells(c, model, storey)
    labels.emit_appliance_names(c, model, storey)
    radon = emit_radon(c, model, storey)
    name_equipment(c, machines, model, storey)
    name_radon(c, radon)
    labels.emit_passage_widths(c, model, storey)
    reserve_lengths(c, model, storey)
    cut += emit_room_names(c, model, storey, enlarged, small=False, building=poche)
    letter_ceiling_lines(c, slopes)
    if not half and "masonry" in _wall_kinds(model, storey):
        labels.emit_garage_below(c, model, storey, poche.convex_hull)
    labels.emit_open_wells(c, model, storey)
    labels.emit_ladders(c, model, storey)
    labels.emit_surface_names(c, model, storey, decks)
    types = emit_wall_marks(c, house, storey)
    emit_outdoor_sizes(c, model, storey, decks)
    far, main = {"S": "N", "N": "S"}.get(half, ""), view.id == f"plan.{storey}"
    posts = _posts(c, model, storey) if main and not half or not main else ()
    frame = emit_dimensions(c, model, storey, "SWEN", past=None if y is None else (far, y),
                            posts=posts, cuts=crossed)
    if frame is None:
        return None
    if y is not None and not main:
        _emit_gap(c, model, storey, frame, posts, half, view.beyond)
    if y is not None and main:
        _emit_whole_length(c, model, storey, frame, y, half, crossed.get("W", ()))
    # No mark stands past the match line: that ground is on the other sheet.
    emit_references(c, house, storey, frame, sides, cuts)
    jambs = emit_jambs(c, model, storey, frame.located, poche, frame.inside,
                       [step_point(s, s.near / M_PER_IN, s.where / M_PER_IN) for s in frame.steps])
    steps = emit_steps(c, frame.steps, poche)
    if y is not None:
        emit_part_line(c, house, model, storey, view, frame, y)
    bounds = c.bounds()
    assert bounds is not None
    under = {"foundation": view_at(house, (bounds[1] + bounds[3]) / 2.0 * M_PER_IN)} if half else {}
    return Part(c, bounds, shown, alarms, _wall_kinds(model, storey), chases, types=types,
                decks=bool(decks), jambs=jambs, steps=steps, rooms=room_rows(cut),
                pipes=pipes, slopes=bool(slopes), faces=faces,
                centers=frame.centers, **under)


def _beyond_sheet(house: ResolvedModel, view: StoreyView, strip) -> str:
    """The sheet of what is past the line; a stem wall with no room is the foundation plan's."""
    at = strip[1] + 12.0 if view.half == "S" else strip[0] - 12.0
    return view_index(house).where(view.beyond_view or view_at(house, at * M_PER_IN))


def storey_key(house: ResolvedModel, storey: str, view: StoreyView) -> KeyPlan | None:
    """The storey whole, ``view``'s side of it shaded."""
    if not view.half:
        return None
    model = model_at_level(house, storey)
    strip = match_height(model, storey)
    assert strip is not None
    walls = cut_walls(model, storey)
    sides: tuple[list, list] = ([], [])
    for wall in walls:
        sides[sum(p[1] for p in wall.axis) / 2.0 > strip[0] * M_PER_IN].append(wall)
    rooms = rooms_beside((r for r in model.rooms if r.storey == storey), strip[0] * M_PER_IN)
    parts = []
    for half, own, inside in zip("SN", sides, rooms, strict=True):
        shape = outline([*(wall_shape(w) for w in own),
                         *(Polygon([to_in(p) for p in r.clear_face]) for r in inside)])
        here = half == view.half
        where = (view_index(house).where(view.id) if here
                 else _beyond_sheet(house, view, strip))
        if shape is not None:
            parts.append(KeyPart(shape, view.name if here else view.beyond.split(" F")[0], where,
                                 here))
    faces = [wall_face_bounds([w for w in own if len(own) == 1 or _broad(w)]) for own in sides]
    gap = (faces[0][3] / M_PER_IN, faces[1][2] / M_PER_IN) if all(faces) else None
    return KeyPlan(tuple(parts), gap)


def _broad(wall) -> bool:
    x0, _y0, x1, _y1 = wall_shape(wall).bounds
    return x1 - x0 > 48.0


def _emit_whole_length(c: Canvas, model: ResolvedModel, storey: str, frame: Frame,
                       y: float, half: str, crossed) -> None:
    whole = wall_face_bounds(cut_walls(model, storey))
    if whole is not None:
        start = frame.faces[2 if half == "S" else 3]
        length = abs(whole[3 if half == "S" else 2] - start) / M_PER_IN
        emit_overall(c, frame, start / M_PER_IN, y, f"{feet_inches_8th(length)} OVERALL",
                     crossed)


def _posts(c: Canvas, model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    walls = [w for w in cut_walls(model, storey) if c.window is None or c.holds(
        ((w.axis[0][0] + w.axis[1][0]) / 2 / M_PER_IN,
         (w.axis[0][1] + w.axis[1][1]) / 2 / M_PER_IN))]
    faces = wall_face_bounds([w for w in walls if _broad(w)] or walls)
    return [] if faces is None else outside_posts(model, storey, faces)


def _emit_gap(c: Canvas, model: ResolvedModel, storey: str, frame: Frame, posts,
              half: str, name: str) -> None:
    """From this building across the match line to the one past it, by the posts between."""
    strip = match_height(model, storey)
    assert strip is not None
    others = [w for w in cut_walls(model, storey) if _broad(w)
              and (wall_shape(w).centroid.y < strip[0] + _TOL_IN) == (half == "N")]
    faces = wall_face_bounds(others)
    if faces is None:
        return
    near, far = (frame.faces[2], faces[3]) if half == "N" else (frame.faces[3], faces[2])
    lo, hi = sorted((near, far))
    ys = [y for y in sorted({round(y, 3) for _x, y in posts}) if lo < y < hi]
    face, stations = frame.faces[0] / M_PER_IN, [v / M_PER_IN for v in (lo, *ys, hi)]
    level = frame.first["W"]   # one string with the garage's own openings, or the house's
    for y in stations:
        c.line([(level - 0.05 * c.per, y), (face - 0.06 * c.per, y)], LAYER, REFERENCE,
               anywhere=True)
    string(c, False, level, stations, anywhere=True)
    end = far / M_PER_IN + (-0.2 if half == "N" else 0.2) * c.per
    c.text((level + 0.1 * c.per, end), f"FACE OF {name}", TAG, layer=LAYER, align="right")


def _wall_kinds(model: ResolvedModel, storey: str) -> set[str]:
    from typehaus.emit.draw._shared import is_masonry_host
    from typehaus.emit.draw.plan_dimensions import bearing_wall_tags

    bearing = bearing_wall_tags(model)
    return {"masonry" if is_masonry_host(w) else "bearing" if w.tag in bearing else "framed"
            for w in cut_walls(model, storey)}


