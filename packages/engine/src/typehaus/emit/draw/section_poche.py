"""The building section's poché: quiet materials inside one heavy cut line.

``build_section`` returns every layer of the cut at detail weight. At 1/2" and smaller that
is a texture, not a drawing: this pass keeps the geometry and gives it the pens of a building
section. Heavy round what is cut, hairlines between layers, a few light materials, the ground.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiPolygon, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import linemerge

from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, FAINT, LIGHT
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.palette import detail_fill, library_hatch
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Pt, Scene
from typehaus.emit.draw.section_beyond import closed_off, reach_of, seen_beyond
from typehaus.emit.draw.section_breaks import along as off_the_crop
from typehaus.emit.draw.section_ceilings import layered
from typehaus.emit.draw.section_clip import clip_polygon
from typehaus.emit.draw.section_ground import open_runs, stone_foot
from typehaus.emit.draw.section_truss import STICK
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.site_earth import site_grade_elevation_m
from typehaus.resolve.site_surface import ground_surface, open_ground_along
from typehaus.resolve.slab_layers import CATEGORY as SUB_SLAB
from typehaus.resolve.solid_categories import SOLID_CATEGORIES, is_pour_category

_RUNS = frozenset({"plumbing", "mechanical", "electrical"})
_IN_THE_GROUND = "backfill_"   #: soil the ground drawn here already stands for
_DRAIN = "drain_column"        #: washed stone against a wall, laid over that ground
_PATT = "A-WALL-PATT"

_BATT = "#f4f1e6"
_WOOD = "#e2d2b3"
_BOARD = "#f3f3f1"
_CONCRETE = "#d2d2d0"
_STONE = "#e4e0d6"
_SHEET = "#4a4a4a"       #: metal, membranes and claddings: a dark line, not a colour
_EARTH = "#ece6da"
_FOAM = "#dcebe4"
_FILLS = {"batt": _BATT, "lumber": _WOOD, "osb": _WOOD, "gypsum": _BOARD,
          "concrete": _CONCRETE, "masonry": "#d8cabb", "gravel": _STONE, "metal": _SHEET,
          "membrane": _SHEET, "siding": "#8a8a88", "airgap": "#ffffff", "glass": "#dfe9ee",
          "foam": _FOAM}
#: Families that keep a printed pattern; every other one reads by tone alone.
_PATTERNED = {"concrete": "concrete", "masonry": "masonry"}
#: What a unit wall's material is called, where its catalog hatch is a pour's.
_UNITS = ("block", "brick", "cmu", "masonry", "veneer")

#: Insulation blown in: no batt, so no batt's mark.
LOOSE_FILL = ("blown", "loose")
_FOAMS = ("foam", "xps", "eps", "polyiso")
_ELEVATION_IN = 48.0     #: a member longer than this on the cut is seen along, not cut
_SEAM_IN = 0.3           #: gaps the cut outline closes over
_BATT_MIN_IN = 2.0
_REACH_IN = 20.0         #: ground and site work drawn past the building
_EARTH_UNDER_M = 8.0 * M_PER_IN
_EARTH_UNDER_STONE_M = 2.0 * M_PER_IN
_SAMPLE_M = 24.0 * M_PER_IN


@dataclass
class Cut:
    """What the section cut, model inches: annotation keeps clear of it and points at it."""

    solid: BaseGeometry                      #: every cut outline, merged
    by_uid: dict[str, BaseGeometry] = field(default_factory=dict)
    ground: list[list[Pt]] = field(default_factory=list)   #: finished grade runs, left first
    earth: BaseGeometry = field(default_factory=Polygon)
    #: What is drawn behind it: lettering keeps off these lines where it can.
    beyond: BaseGeometry = field(default_factory=Polygon)
    #: The big ducts and pipes left showing in a room, by name (``section_runs``).
    exposed: list[tuple[str, Polygon]] = field(default_factory=list)
    drains: list[Polygon] = field(default_factory=list)   #: the drain stone against its walls
    stone: list[Polygon] = field(default_factory=list)    #: the stone under its slabs and courts

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        return self.solid.bounds


def present(scene: Scene, model: ResolvedModel, plane: CutPlane, crop=None,
            beyond: bool = True, bodies: frozenset[str] = frozenset(),
            ) -> tuple[list[IRNode], Cut | None]:
    """``scene``'s nodes with a building section's pens, and what they cut. ``beyond`` draws
    what stands behind a view tall enough to stand in (``section_beyond``), with the rest of
    the ``bodies`` (furnishing uids) the caller draws cut."""
    solids = {s.uid: s for s in model.solids}
    roofs = {r.uid for r in model.roofs}
    walls = {w.uid for w in model.walls}
    library = model.plan.library
    span = _building_span(scene, walls | roofs)
    standing = beyond and crop is not None and reach_of(crop) is not None
    runs: list[Polyline] = []
    kept: list[IRNode] = []
    framed: dict[str, list[Polygon]] = {}
    sticks: list[Polygon] = []   # chords and webs: no heavy line, a truss is mostly air
    pours: list[Polygon] = []
    beds: list[Polygon] = []
    batts: list[Polygon] = []
    drains: list[Polygon] = []
    dropped: set[tuple[Pt, ...]] = set()
    along: set[tuple[Pt, ...]] = set()
    for node in layered(scene.nodes if crop is not None else _within(scene, span), model):
        if isinstance(node, Hatch):
            if node.boundary not in dropped and node.boundary not in along:
                drawn = _material(node, library)
                if len(drawn) > 1:   # one zigzag where two fills share a bay
                    bay = _polygon(node.boundary)
                    shared = bay is not None and any(
                        bay.intersection(other).area > 0.3 * bay.area for other in batts)
                    batts += [bay] if bay is not None and not shared else []
                    drawn = drawn[:1] if shared else drawn
                kept += drawn
            continue
        if not isinstance(node, Polyline) or not node.closed:
            kept.append(_hairline(node) if isinstance(node, Polyline)
                        and node.layer in _LAYER_LINES else node)
            continue
        solid = solids.get(node.uid or "")
        row = SOLID_CATEGORIES.get(solid.category) if solid is not None else None
        if solid is not None and solid.category == _DRAIN:
            drains += [ring] if (ring := _polygon(node.points)) is not None else []
            dropped.add(node.points)
            continue
        if solid is not None and (solid.category.startswith(_IN_THE_GROUND)
                                  or (row is not None and row.trade in _RUNS and crop is None)):
            dropped.add(node.points)
            continue
        if solid is not None and (solid.category == "drain_tile"
                                  or (row is not None and row.trade in _RUNS)):
            along.add(node.points)   # an outline, no fill: it is there, and it is not the subject
            if standing and solid.category != "drain_tile":
                runs.append(node)
                continue
            kept.append(_hairline(node))
            continue
        ring = _polygon(node.points)
        if ring is None:
            continue
        if solid is not None and is_pour_category(solid.category):
            pours.append(ring)
        if solid is not None and solid.category == "window_well_stone":
            beds.append(ring)   # a court's gravel lies on the ground
        if node.uid:
            framed.setdefault(node.uid or "", []).append(ring)
            if (node.tag or "").endswith(STICK):
                sticks.append(ring)
        if beyond and node.layer == "S-FRAM" and _seen_along(ring):   # a joint tones them all
            along.add(node.points)
        if solid is not None and solid.category == "french_drain":
            kept.append(Hatch(boundary=node.points, pattern="SOLID", layer=_PATT, fill=_STONE))
        kept.append(_hairline(node))
    if not framed:
        return kept, None
    by_uid = {uid: union_all(rings) for uid, rings in framed.items()}
    held = {id(ring) for ring in sticks}
    shell = [union_all([r for r in rings if id(r) not in held])
             for uid, rings in framed.items() if uid in walls or uid in roofs]
    pours += _cast_layers(kept, dropped | along, library)
    concrete = union_all(pours)
    cut = Cut(union_all(list(by_uid.values())), by_uid)
    under, bedded = _under_slab(model, plane, crop or _window(span), cut.solid)
    earth, ground = _ground(model, plane, cut, crop, pours, span, bedded + beds)
    cut.ground, cut.earth, cut.stone = ground, earth, bedded + beds
    cut.drains = _parts(intersection(union_all(drains), earth)) if drains else []
    edges = crop if beyond else None
    lines = [*_outlines(union_all(shell) if shell else Polygon(), "A-WALL", CUT, edges),
             *_outlines(concrete, "A-WALL", CUT_HEAVY, edges)]
    behind: list[IRNode] = []
    if beyond:
        seen = seen_beyond(model, plane, cut, crop or _drawn_window(cut), bodies)
        behind, cut.beyond = seen.nodes, seen.lines
    if runs:
        from typehaus.emit.draw.section_runs import exposed

        kept += exposed(cut, model, runs, _scaled(closed_off(model, plane, cut, crop)))
    return [*_fill(earth, _EARTH), *under, *behind, *kept, *lines], cut


def _drawn_window(cut: Cut) -> tuple[Pt, Pt]:
    """What an uncropped cut covers, metres."""
    shapes = [cut.solid, *([] if cut.earth.is_empty else [cut.earth])]
    bounds = [s.bounds for s in shapes]
    return ((min(b[0] for b in bounds) * M_PER_IN, min(b[1] for b in bounds) * M_PER_IN),
            (max(b[2] for b in bounds) * M_PER_IN, max(b[3] for b in bounds) * M_PER_IN))


def _building_span(scene: Scene, building: set[str]) -> tuple[float, float]:
    us = [u for node in scene.nodes if isinstance(node, Polyline) and node.uid in building
          for u, _z in node.points] or [0.0]
    return min(us) - _REACH_IN, max(us) + _REACH_IN


def _window(span: tuple[float, float], unit: float = M_PER_IN) -> tuple[Pt, Pt]:
    return ((span[0] * unit, -1e9), (span[1] * unit, 1e9))


def _within(scene: Scene, span: tuple[float, float]) -> Iterable[IRNode]:
    """The scene's nodes, a walk or drive cut off ``span`` where it runs on past the building."""
    window = _window(span, 1.0)
    for node in scene.nodes:
        name = "points" if isinstance(node, Polyline) else "boundary"
        ring = getattr(node, name, None)
        if not ring or all(span[0] <= u <= span[1] for u, _z in ring):
            yield node
        elif len(ring) > 2 and len(kept := clip_polygon(ring, window)) > 2:
            yield node.model_copy(update={name: tuple(kept)})


_LAYER_LINES = frozenset({"A-WALL", "A-WALL-FINI", "A-WALL-INSU", "A-WALL-PATT", "A-ROOF"})


def _hairline(node: Polyline) -> Polyline:
    weight = LIGHT if node.layer == "S-FRAM" else FAINT
    return node.model_copy(update={"lineweight": weight, "layer":
                                   "A-WALL" if node.layer in _LAYER_LINES else node.layer})


def _polygon(points: Sequence[Pt]) -> Polygon | None:
    if len(points) < 3:
        return None
    ring = Polygon(points)
    ring = ring if ring.is_valid else ring.buffer(0)
    return ring if isinstance(ring, Polygon) and ring.area > 1e-6 else None


def _seen_along(ring: Polygon) -> bool:
    u0, z0, u1, z1 = ring.bounds
    return math.hypot(u1 - u0, z1 - z0) > _ELEVATION_IN and ring.area > 4.0 * _ELEVATION_IN


def family_drawn(node: Hatch, library) -> str | None:
    """The family a cut material is drawn as."""
    family = library_hatch(library, node.material, None) if node.material else node.pattern
    if family not in _FILLS and node.pattern in _FILLS:
        family = node.pattern
    if "crushed" in (node.material or ""):
        family = "gravel"   # a stone footing is not a pour, whatever its catalog hatch
    if family == "membrane" and _thickness(node.boundary) > 0.4:
        family = "airgap"   # no sheet is this thick: it is the space the sheet faces
    return "foam" if any(word in (node.material or "") for word in _FOAMS) else family


def _mineral_body(ref: str, library) -> str | None:
    material = library.material(ref) if library is not None and ref else None
    return material.mineral_body if material is not None else None


def laid_in_units(ref: str, library) -> bool:
    """Brick, block or a coat on it, not a pour, of a material whose catalog hatch is a pour's:
    its ``mineral_body``, or its tag where it states none."""
    body = _mineral_body(ref, library)
    return body == "masonry" if body else "concrete" not in ref


def _material(node: Hatch, library) -> list[IRNode]:
    """One cut material: a light tone, a pattern for the pours, a zigzag for a batt."""
    family, ref = family_drawn(node, library), node.material or ""
    own = family == "concrete" and laid_in_units(ref, library)
    units = own and (_mineral_body(ref, library) == "masonry" or any(w in ref for w in _UNITS))
    fill = ((None if own else _FILLS.get(family or ""))
            or _lighter(node.fill or detail_fill(node.material, None)))
    out: list[IRNode] = [node.model_copy(update={
        "fill": fill, "pattern": "masonry" if units
        else _PATTERNED.get(family or "", "SOLID")})]
    if family == "batt" and len(node.boundary) == 4 and not any(w in ref for w in LOOSE_FILL):
        out += _zigzag(node.boundary)
    return out


def _thickness(ring: Sequence[Pt]) -> float:
    return min(math.dist(p, q) for p, q in zip(ring, (*ring[1:], ring[0]), strict=True))


def _lighter(colour: str, share: float = 0.45) -> str:
    if not (colour.startswith("#") and len(colour) == 7):
        return colour
    parts = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(c + (255 - c) * share):02x}" for c in parts)


def _zigzag(ring: Sequence[Pt]) -> list[IRNode]:
    """The batt symbol along a four-cornered bay, whichever way the bay runs."""
    a, b, c, d = ring
    if math.dist(a, b) > math.dist(b, c):   # run along the long pair of sides
        a, b, c, d = b, c, d, a
    width, run = math.dist(a, b), (math.dist(a, d) + math.dist(b, c)) / 2.0
    if width < _BATT_MIN_IN or run < width:
        return []
    steps = max(2, round(run / (width * 0.55)))

    def at(across: float, up: float) -> Pt:
        left = (a[0] + (d[0] - a[0]) * up, a[1] + (d[1] - a[1]) * up)
        right = (b[0] + (c[0] - b[0]) * up, b[1] + (c[1] - b[1]) * up)
        return (left[0] + (right[0] - left[0]) * across,
                left[1] + (right[1] - left[1]) * across)

    return [Polyline(points=tuple(at(0.08 if i % 2 else 0.92, i / steps)
                                  for i in range(steps + 1)), layer=_PATT, lineweight=FAINT)]


def _cast_layers(nodes: list[IRNode], apart: set[tuple[Pt, ...]], library) -> list[Polygon]:
    """The cast layers of the cut walls."""
    return [ring for node in nodes
            if isinstance(node, Hatch) and node.pattern == "concrete" and node.material
            and node.boundary not in apart
            and not laid_in_units(node.material, library)
            and (ring := _polygon(node.boundary)) is not None]


def _outlines(shape: BaseGeometry, layer: str, weight: float, crop=None) -> list[IRNode]:
    """The heavy line round ``shape``, open where ``crop``'s edge cuts it off."""
    if shape.is_empty:
        return []
    closed = shape.buffer(_SEAM_IN, join_style="mitre").buffer(-_SEAM_IN, join_style="mitre")
    rings = [ring for part in _parts(closed) for ring in (part.exterior, *part.interiors)]
    out = []
    for ring in rings:
        left = ring if crop is None else off_the_crop(LineString(ring.coords), crop)
        if crop is None or left.length > ring.length - 0.1:
            out.append(Polyline(points=tuple(ring.coords)[:-1], layer=layer, closed=True,
                                lineweight=weight))
            continue
        joined = left if left.geom_type == "LineString" else linemerge(left)
        out += [Polyline(points=tuple(line.coords), layer=layer, lineweight=weight)
                for line in getattr(joined, "geoms", (joined,)) if line.length > 0.1]
    return out


def _parts(shape: BaseGeometry) -> list[Polygon]:
    if isinstance(shape, Polygon):
        return [] if shape.is_empty else [shape]
    return [part for part in getattr(shape, "geoms", ())
            if isinstance(part, (Polygon, MultiPolygon)) for part in _parts(part)]


def _fill(shape: BaseGeometry, colour: str) -> list[IRNode]:
    """``shape`` toned; a hole is cut open by splitting at its middle."""
    out: list[IRNode] = []
    for part in _parts(shape):
        if part.interiors:
            u0, z0, u1, z1 = part.bounds
            mid = part.interiors[0].centroid.x
            for half in (box(u0, z0, mid, z1), box(mid, z0, u1, z1)):
                out += _fill(intersection(part, half), colour)
            continue
        out.append(Hatch(boundary=tuple(part.exterior.coords)[:-1], pattern="SOLID",
                         layer=_PATT, fill=colour))
    return out


def _under_slab(model: ResolvedModel, plane: CutPlane, crop, solid_cut: BaseGeometry,
                ) -> tuple[list[IRNode], list[Polygon]]:
    """Insulation and stone below the slabs, which the bare cut leaves to the details, stopped
    at the footings and beds they meet."""
    out: list[IRNode] = []
    bedded: list[Polygon] = []
    for solid in model.solids:
        if solid.category != SUB_SLAB or solid.z1_m - solid.z0_m < 1.0 * M_PER_IN:
            continue
        for u0, u1 in ring_intervals(tuple(map(tuple, solid.outline)), plane):
            shape = _scaled(_cropped(box(u0, solid.z0_m, u1, solid.z1_m), crop))
            # What insulates is foam; the rest under a slab or a walk is its stone base.
            stone = not getattr(model.plan.library.material(solid.material), "r_per_inch", 0.0)
            bedded += _parts(shape) if stone else []
            for part in _parts(difference(shape, solid_cut)):
                ring = tuple(part.exterior.coords[:-1])
                out += [Hatch(boundary=ring, pattern="SOLID", layer=_PATT, fill=_STONE if stone
                              else _lighter(detail_fill(solid.material, None))),
                        Polyline(points=ring, layer="A-WALL", closed=True, lineweight=FAINT)]
    return out, bedded


def _cropped(shape: BaseGeometry, crop) -> BaseGeometry:
    if crop is None:
        return shape
    (u0, z0), (u1, z1) = crop
    return intersection(shape, box(min(u0, u1), min(z0, z1), max(u0, u1), max(z0, z1)))


def _ground(model: ResolvedModel, plane: CutPlane, cut: Cut, crop, pours: list[Polygon],
            span: tuple[float, float], bedded: list[Polygon],
            ) -> tuple[BaseGeometry, list[list[Pt]]]:
    """The soil against the building and the finished grade over it, model inches.

    Heights come off ``ground_surface`` and the runs off ``open_ground_along``, so the line
    meets each foundation at its grade and never crosses an interior or a sunken court.
    """
    if crop is None:
        lo, hi = (v * M_PER_IN for v in span)
    else:
        lo, hi = (v * M_PER_IN for v in (cut.bounds[0] - _REACH_IN, cut.bounds[2] + _REACH_IN))
        lo, hi = max(lo, crop[0][0]), min(hi, crop[1][0])
    axis = 0 if plane.axis == "x" else 1

    def at(u: float) -> tuple[float, float]:
        return (u, plane.station_m) if axis == 0 else (plane.station_m, u)

    surface = memo(model, "ground surface", lambda: ground_surface(model))
    grade = site_grade_elevation_m(model)
    low = [g for g in pours if g.bounds[1] * M_PER_IN < grade]
    floor = (min(g.bounds[1] for g in low) * M_PER_IN if low else grade) - _EARTH_UNDER_M
    stone = stone_foot(model, plane, (lo, hi))
    if stone is not None:
        floor = min(floor, stone - _EARTH_UNDER_STONE_M)
    soil: list[BaseGeometry] = []
    runs: list[list[Pt]] = []
    open_ground = memo(model, ("open ground", plane, lo, hi), lambda: open_ground_along(
        model, LineString([at(lo), at(hi)]))) if hi > lo else []
    for run in open_ground:
        a, b = sorted(point[axis] for point in (run.coords[0], run.coords[-1]))
        steps = 1 if surface.flat else max(1, math.ceil((b - a) / _SAMPLE_M))
        line = [(u, surface.z_at(*at(u)))
                for u in (a + (b - a) * k / steps for k in range(steps + 1))]
        if crop is not None and not all(crop[0][1] <= z <= crop[1][1] for _u, z in line):
            continue
        runs.append([(u / M_PER_IN, z / M_PER_IN) for u, z in line])
        soil.append(Polygon([*line, (b, floor), (a, floor)]))
    # Under every pour on the ground: slabs, walks and footings, not a suspended deck.
    for part in pours:
        a, _z, b, _top = (v * M_PER_IN for v in part.bounds)
        if _z <= grade and floor < _z:
            soil.append(box(a, floor, b, _z))
    for part in bedded:   # a slab over stone is on the ground, wherever grade is
        a, _z, b, _top = (v * M_PER_IN for v in part.bounds)
        soil.append(box(a, min(floor, _z - _EARTH_UNDER_M), b, _z))
    if not soil:
        return Polygon(), []
    inches = _scaled(union_all(_parts(_cropped(union_all(soil), crop))))
    return difference(inches, cut.solid.buffer(0.02)), open_runs(sorted(runs), cut.solid)


def _scaled(shape: BaseGeometry) -> BaseGeometry:
    from shapely.affinity import scale

    return scale(shape, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0.0, 0.0))
