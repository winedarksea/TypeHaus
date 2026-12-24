"""What a viewer standing at the cut sees behind it, in light line and no fill.

``section_poche.present`` calls ``seen_beyond`` for a drawing tall enough to stand in; the
cut itself is the first thing in the way, so nothing beyond ever crosses it. Objects are
taken near to far and each hides what is behind it. What the ground hides is left out, but
for the posts drawn above it and their pads, which are dashed.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from shapely.affinity import scale
from shapely.geometry import MultiLineString, MultiPolygon, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import linemerge
from shapely.prepared import prep

from typehaus.emit.draw.lineweights import FAINT, REFERENCE
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.scene import IRNode, Polyline
from typehaus.emit.draw.section_beyond_parts import Seen, buried_parts, seen_parts
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel

BEYOND_LAYER = "A-WALL-BEYD"

#: A view shorter than this is a joint, not a room: it shows its cut and nothing behind it.
_STANDING_M = 7.0 * 12.0 * M_PER_IN
#: How far past the plane is looked: as far as the view is wide, between these.
_NEAR_M, _FAR_M = 8.0 * 12.0 * M_PER_IN, 24.0 * 12.0 * M_PER_IN
_CLOSE_M = 6.0 * 12.0 * M_PER_IN   #: nearer than this takes the heavier of the two pens
_GAP_M = 4.0 * M_PER_IN            #: a hollow this wide in a cut wall or roof is not looked through
_PLENUM_M = 24.0 * M_PER_IN        #: a wall top this near the floor over it is above a ceiling
_SLIVER_M = 0.4 * M_PER_IN
_FACE_SLIVER_M = 2.0 * M_PER_IN    #: a strip of wall, roof or floor thinner than this is noise
_FACES = frozenset({"wall", "roof", "floor", "slab"})
_EDGE_M = 1e-3
_TICK_M = 1.5 * M_PER_IN
_TOL_M = 1e-4


@dataclass
class Beyond:
    """The lines behind a cut, and where they run (model inches) for lettering to avoid."""

    nodes: list[IRNode] = field(default_factory=list)
    lines: BaseGeometry = field(default_factory=MultiLineString)


def reach_of(window) -> float | None:
    """How far past its plane a view ``((u0, z0), (u1, z1))`` metres looks; ``None`` for none."""
    (u0, z0), (u1, z1) = window
    if abs(z1 - z0) < _STANDING_M:
        return None
    return min(_FAR_M, max(_NEAR_M, abs(u1 - u0)))


def seen_beyond(model: ResolvedModel, plane: CutPlane, cut, window,
                bodies: frozenset[str] = frozenset()) -> Beyond:
    """The outlines past ``plane`` inside ``window`` (metres) that ``cut`` does not hide."""
    reach = reach_of(window)
    if reach is None or model.geometry is None:
        return Beyond()
    return memo(model, ("beyond", plane, window, bodies),
                lambda: _seen_beyond(model, plane, cut, window, reach, bodies))


def _seen_beyond(model: ResolvedModel, plane: CutPlane, cut, window, reach: float,
                 bodies: frozenset[str]) -> Beyond:
    (u0, z0), (u1, z1) = window
    under = min(s.bounds[1] for s in (cut.solid, cut.earth) if not s.is_empty) * M_PER_IN
    pane = box(min(u0, u1), max(min(z0, z1), under), max(u0, u1), max(z0, z1))
    parts = seen_parts(model, plane, reach, pane, bodies)
    out = Beyond()
    drawn: list[BaseGeometry] = []
    solid = closed_off(model, plane, cut, window)
    seen: set = set()
    for part, lines in _visible(parts, solid, pane):
        seen.add(part.key)
        weight = REFERENCE if part.depth < _CLOSE_M else FAINT
        out.nodes += _polylines(lines, weight, "CONTINUOUS")
        drawn.append(lines)
    for lines in _in_the_ground(model, plane, reach, cut, pane, seen):
        out.nodes += _polylines(lines, FAINT, "DASHED")
        drawn.append(lines)
    if drawn:
        out.lines = _inches(overlay.union_all(drawn))
    return out


def _visible(parts: Iterable[Seen], covered: BaseGeometry, pane: Polygon):
    """``(part, its lines)`` near to far, each hiding what stands behind it."""
    ready = prep(covered)
    for part in sorted(parts, key=lambda p: (p.depth, str(p.key))):
        shape = part.shape
        if not shape.intersects(pane) or ready.contains(shape):
            continue
        shape = _areas(overlay.intersection(shape, pane))
        left = _areas(overlay.difference(shape, covered))
        thin = (_FACE_SLIVER_M if part.family in _FACES else _SLIVER_M) / 2.0
        open_ = left.buffer(-thin, join_style="mitre").buffer(thin + _EDGE_M, join_style="mitre")
        if part.family in ("railing", "railing_infill", "spiral_stair_rail", "truss_end"):
            open_ = left   # a baluster or one ply of truss is thinner than the sliver test
        if open_.is_empty:
            continue
        lines = _edges(part.shape, overlay.intersection(open_.buffer(_EDGE_M), pane))
        covered = _areas(overlay.union_all([covered, shape]))
        ready = prep(covered)
        if not lines.is_empty:
            yield part, lines


def _areas(shape: BaseGeometry) -> BaseGeometry:
    """``shape`` without the points and lines a touching overlay leaves in it."""
    if isinstance(shape, (Polygon, MultiPolygon)):
        return shape
    return MultiPolygon([p for g in getattr(shape, "geoms", ()) for p in getattr(g, "geoms", (g,))
                         if isinstance(p, Polygon)])


def _edges(shape: BaseGeometry, showing: BaseGeometry) -> BaseGeometry:
    outline = shape.simplify(_TOL_M, preserve_topology=True).boundary
    found = overlay.intersection(outline, showing)
    lines = [g for g in getattr(found, "geoms", (found,))
             if g.geom_type == "LineString" and g.length > _TOL_M]
    if not lines:
        return MultiLineString()
    joined = linemerge(lines) if len(lines) > 1 else lines[0]
    kept = [g for g in getattr(joined, "geoms", (joined,)) if g.length > _TICK_M]
    return MultiLineString(kept)


def closed_off(model: ResolvedModel, plane: CutPlane, cut, window) -> BaseGeometry:
    """Everything a viewer at the cut cannot see into (metres)."""
    return memo(model, ("closed off", plane, window), lambda: _hidden(model, plane, cut))


def _hidden(model: ResolvedModel, plane: CutPlane, cut) -> BaseGeometry:
    """What the cut stands in front of: its material, the soil, and the hollows inside its
    walls, floors and ceilings (metres)."""
    shells = {e.uid for group in (model.walls, model.roofs) for e in group}
    shapes = [cut.solid, cut.earth]
    for uid in shells & set(cut.by_uid):
        gap = _GAP_M / M_PER_IN
        shapes.append(cut.by_uid[uid].buffer(gap, join_style="mitre")
                      .buffer(-gap, join_style="mitre"))
    solid = _metres(overlay.union_all([s for s in shapes if not s.is_empty]))
    bands = floor_bands(model, plane)
    return _areas(overlay.union_all([solid, *bands, *_over_ceilings(model, plane, bands),
                                     *_over_walls(model, cut, bands),
                                     *_in_soffits(model, plane)]))


def floor_bands(model: ResolvedModel, plane: CutPlane) -> list[Polygon]:
    """Each floor the plane crosses, deck to underside, metres."""
    out = []
    for floor in model.floors:
        zs = [z for m in floor.members for z in (m.z0_m, m.z1_m)]
        element = model.geometry.by_uid(floor.uid)
        if not zs or element is None:
            continue
        top = max(z for p in element.parts for s in p.solids for z in (getattr(s, "z1_m", 0.0),)) \
            if element.parts else max(zs)
        for u0, u1 in _deck_spans(element, plane):
            out.append(box(u0, min(zs), u1, max(top, max(zs))))
    return out


def _deck_spans(element, plane: CutPlane) -> list[tuple[float, float]]:
    from typehaus.resolve.geometry_slice import slice_part

    return [(min(u for u, _z in p.outline), max(u for u, _z in p.outline))
            for part in element.parts for p in slice_part(part, plane)]


def _over_ceilings(model: ResolvedModel, plane: CutPlane, bands: list[Polygon]) -> list[Polygon]:
    """The space between a ceiling and the floor over it."""
    out = []
    for solid in model.solids:
        if solid.category != "ceiling":
            continue
        for u0, u1 in ring_intervals(tuple(map(tuple, solid.outline)), plane):
            over = [b.bounds[1] for b in bands if b.bounds[0] < u1 and b.bounds[2] > u0
                    and b.bounds[1] > solid.z0_m - 0.05]
            if over and min(over) > solid.z0_m:
                out.append(box(u0, solid.z0_m, u1, min(over)))
    return out


def _over_walls(model: ResolvedModel, cut, bands: list[Polygon]) -> list[Polygon]:
    """The gap between a cut wall's top and the floor close over it."""
    out = []
    for wall in model.walls:
        shape = cut.by_uid.get(wall.uid)
        for part in getattr(shape, "geoms", (shape,)) if shape is not None else ():
            u0, _z, u1, top = (v * M_PER_IN for v in part.bounds)
            over = [b.bounds[1] for b in bands if b.bounds[0] < u1 and b.bounds[2] > u0
                    and 0.0 < b.bounds[1] - top < _PLENUM_M]
            if over:
                out.append(box(u0, top, u1, min(over)))
    return out


def _in_soffits(model: ResolvedModel, plane: CutPlane) -> list[Polygon]:
    """The inside of each dropped enclosure the plane crosses, which its board closes."""
    return [box(u0, soffit.z0_m, u1, soffit.z1_m) for soffit in model.soffits
            for u0, u1 in ring_intervals(tuple(map(tuple, soffit.outline)), plane)]


def _in_the_ground(model: ResolvedModel, plane: CutPlane, reach: float, cut, pane: Polygon,
                   seen: set) -> list[BaseGeometry]:
    """Buried posts and their pads, where a post is drawn above; near ones hide far ones."""
    if cut.earth.is_empty:
        return []
    earth = _metres(cut.earth)
    parts = buried_parts(model, plane, reach, pane)
    posts = [p for p in parts if p.family == "column" and p.key in seen]
    pads = [p for p in parts if p.family != "column"
            and any(p.shape.distance(post.shape) < 0.05 for post in posts)]
    behind = overlay.difference(pane, earth)
    return [lines for _part, lines in _visible([*posts, *pads], behind, pane)]


def _polylines(lines: BaseGeometry, weight: float, linetype: str) -> list[IRNode]:
    out: list[IRNode] = []
    for line in getattr(lines, "geoms", (lines,)):
        ring = tuple((u / M_PER_IN, z / M_PER_IN) for u, z in line.coords)
        closed = len(ring) > 3 and ring[0] == ring[-1]
        out.append(Polyline(points=ring[:-1] if closed else ring, layer=BEYOND_LAYER,
                            closed=closed, lineweight=weight, linetype=linetype))
    return out


def _metres(shape: BaseGeometry) -> BaseGeometry:
    return scale(shape, M_PER_IN, M_PER_IN, origin=(0.0, 0.0))


def _inches(shape: BaseGeometry) -> BaseGeometry:
    return scale(shape, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0.0, 0.0))
