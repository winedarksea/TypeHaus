"""One part of a storey's plan, drawn whole at one scale: the plan, or what a match line leaves."""

from __future__ import annotations

from dataclasses import dataclass, field

from shapely.geometry import Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet import features, labels
from typehaus.emit.draw.floor_sheet.canvas import NAME, Box, Canvas
from typehaus.emit.draw.floor_sheet.dims import Frame, emit_dimensions, emit_overall
from typehaus.emit.draw.floor_sheet.refs import emit_match_line, emit_references, enlarged_refs
from typehaus.emit.draw.floor_sheet.walls import cut_walls, emit_walls, wall_shape
from typehaus.emit.draw.lineweights import CUT
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

TITLE_IN = 0.42       #: a part's title over it
_STRIP_IN = 0.40      #: paper between a wall and the match line past it, for its marks
_TOL_IN = 1.0
_FAR = 1e6


@dataclass
class Part:
    canvas: Canvas
    title: str
    box: Box                                  #: what it covers, model inches
    openings: list = field(default_factory=list)
    alarms: set[str] = field(default_factory=set)
    walls: set[str] = field(default_factory=set)
    chases: bool = False

    def size(self) -> tuple[float, float]:
        """Paper inches."""
        per = self.canvas.per
        return (self.box[2] - self.box[0]) / per, (self.box[3] - self.box[1]) / per


def match_height(model: ResolvedModel, storey: str) -> tuple[float, float] | None:
    """``(from, to)``: the open strip a match line may run in, between two blocks of the plan."""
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


def draw_part(house: ResolvedModel, storey: str, scale: float, *, half: str = "") -> Part | None:
    """The whole plan, or its ``"S"``/``"N"`` half of the match line."""
    model, y = model_at_level(house, storey), None
    if half:
        strip = match_height(model, storey)
        if strip is None:
            return None
        y = min(strip[0] + _STRIP_IN * 12.0 / scale, (strip[0] + strip[1]) / 2.0)
    window = (None if y is None else (-_FAR, -_FAR, _FAR, y) if half == "S"
              else (-_FAR, y, _FAR, _FAR))
    c = Canvas(scale, window)
    poche = emit_walls(c, model, storey)
    features.emit_columns(c, model, storey)
    decks = features.emit_decks(c, model, storey)
    features.emit_guards(c, model, storey)
    features.emit_placeables(c, model, storey, decks)
    features.emit_wells(c, model, storey)
    rings, chases = labels.emit_voids(c, model, storey, poche)
    labels.emit_overhead_hatches(c, model, storey)
    features.emit_stair_plan(c, model, storey, rings)
    alarms = labels.emit_alarms(c, model, storey)
    shown = labels.emit_opening_marks(c, model, storey, labels.escape_openings(model), poche)
    labels.emit_appliance_names(c, model, storey)
    labels.emit_room_names(c, model, storey, enlarged_refs(house, storey))
    if not half and "masonry" in _wall_kinds(model, storey):
        labels.emit_garage_below(c, model, storey, poche.convex_hull)
    labels.emit_open_wells(c, model, storey)
    labels.emit_ladders(c, model, storey)
    labels.emit_surface_names(c, model, storey, decks)
    frame = emit_dimensions(c, model, storey, "SWEN", past=y if half == "S" else None)
    if frame is None:
        return None
    if half == "S" and y is not None:
        _emit_whole_length(c, model, storey, frame, y)
    # Each side of the building is marked once: the north part has only its own end.
    emit_references(c, house, storey, frame, {"S": "SWE", "N": "N"}.get(half, "SWEN"))
    if y is not None:
        other = "GARAGE" if half == "S" else "HOUSE"
        emit_match_line(c, y, frame.out["W"], frame.out["E"], half == "S",
                        f"MATCH LINE: SEE {other} PART")
    title = _title(model, storey, half, window)
    bounds = c.bounds()
    assert bounds is not None
    if title:
        c.text((bounds[0], bounds[3] + TITLE_IN * c.per * 0.55), title, NAME, align="left")
        w, _h = c.size(title, NAME)
        rule = bounds[3] + TITLE_IN * c.per * 0.2
        c.line([(bounds[0], rule), (bounds[0] + w, rule)], "A-ANNO-TEXT", CUT, fixed=True,
               anywhere=True)
    bounds = c.bounds()
    assert bounds is not None
    return Part(c, title, bounds, shown, alarms, _wall_kinds(model, storey),
                chases)


def _emit_whole_length(c: Canvas, model: ResolvedModel, storey: str, frame: Frame,
                       y: float) -> None:
    from typehaus.emit.draw._shared import wall_face_bounds

    whole = wall_face_bounds(cut_walls(model, storey))
    if whole is not None:
        length = (whole[3] - frame.faces[2]) / M_PER_IN
        emit_overall(c, frame, frame.faces[2] / M_PER_IN, y, f"{feet_inches_8th(length)} OVERALL")


def _title(model: ResolvedModel, storey: str, half: str, window: Box | None) -> str:
    if not half or window is None:
        return ""
    here = box(*window)

    def rooms(level: str | None) -> list:
        return [r for r in model.rooms if len(r.clear_face) >= 3
                and (level is None or r.storey == level)
                and here.contains(Polygon([to_in(p) for p in r.clear_face]).centroid)]

    own = rooms(storey)
    if own:
        return "GARAGE" if all(str(r.occupancy) == "garage" for r in own) else "HOUSE"
    where = view_index(model).where("foundation.plan")
    over = "GARAGE " if any(str(r.occupancy) == "garage" for r in rooms(None)) else ""
    return f"{over}FOUNDATION" + (f": SEE {where}" if where else "")


def _wall_kinds(model: ResolvedModel, storey: str) -> set[str]:
    from typehaus.emit.draw._shared import is_masonry_host
    from typehaus.emit.draw.plan_dimensions import bearing_wall_tags

    bearing = bearing_wall_tags(model)
    return {"masonry" if is_masonry_host(w) else "bearing" if w.tag in bearing else "framed"
            for w in cut_walls(model, storey)}


