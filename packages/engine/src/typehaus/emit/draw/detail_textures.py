"""How each cut material is textured in a printed detail, so the sheet reads in gray.

Tone alone goes first in a photocopy: foam, batt, wood, sheathing, soil and stone each get
line work of their own, spaced in paper inches so a detail at 3/4" and one at 3" look alike.
Marks stop where another piece is drawn over the material.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

import shapely
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.lineweights import FAINT, REFERENCE
from typehaus.emit.draw.palette import library_hatch
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Pt
from typehaus.emit.draw.section_place import TEXTURE
from typehaus.emit.draw.section_poche import (
    _BATT,
    _EARTH,
    _FOAM,
    _PATT,
    _STONE,
    _WOOD,
    LOOSE_FILL,
    _polygon,
)
from typehaus.resolve.overlay import difference, union_all

_FOAM_IN, _SHEET_IN = 0.11, 0.055      #: line spacing, paper inches
_EARTH_IN, _STONE_IN, _LOOSE_IN = 0.42, 0.15, 0.17
_LOOPS_MAX_IN = 13.0      #: a deeper bed of insulation is blown in, not a batt
_LOOPS_MIN_IN = 0.9
_INK = "A-DETL-CMPT"      #: a dark pen: the wall patterns' own is lost in a photocopy
_LEAST_IN = 0.05          #: a sliver takes no marks, paper
_ACROSS_IN = 13.0         #: a stick no longer than this on the cut is cut across
#: Sticks that stand in the wall: a short piece of one is still seen along.
_UPRIGHT = ("stud", "king", "jack", "cripple", "post", "sister")


def stone_marks(nodes: Sequence[IRNode], library, per: float) -> list[IRNode]:
    """``nodes`` with the pebbles of its washed stone, which in gray is else the soil's tone,
    and the curls of its blown insulation.
    Tagged so lettering stands on them, and they stop round it."""
    marked = _marked(list(nodes), library, per, ("stone", "loose"))
    return [*nodes, *(n.model_copy(update={"tag": TEXTURE}) for n in marked)]


def textured(nodes: Sequence[IRNode], library, per: float) -> list[IRNode]:
    """``nodes`` with each cut material's marks; ``per`` is model inches a paper inch."""
    nodes = _webbed([n for n in nodes if not _zigzag(n)])
    return [*nodes, *_marked(nodes, library, per, tuple(_DRAW) + ("wood",))]


def _marked(nodes: list[IRNode], library, per: float, kinds: tuple[str, ...]) -> list[IRNode]:
    fills = [(i, n, shape) for i, n in enumerate(nodes) if isinstance(n, Hatch)
             and (shape := _shape(n.boundary)) is not None]
    names = {n.points: n.tag or "" for n in nodes
             if isinstance(n, Polyline) and n.closed and n.layer == "S-FRAM"}
    marks: list[IRNode] = []
    for k, (_i, node, shape) in enumerate(fills):
        kind = kind_of(node, library)
        if kind not in kinds:
            continue
        over = [s for _j, _n, s in fills[k + 1:] if s.intersects(shape)]
        left = difference(shape, union_all(over)) if over else shape
        left = left.buffer(-0.01 * per).buffer(0.01 * per)
        if left.is_empty or left.area < (_LEAST_IN * per) ** 2:
            continue
        lines = _crossed(node, shape, left, names) if kind == "wood" else _DRAW[kind](left, per)
        marks += _strokes(lines, REFERENCE if kind in ("foam", "batt", "wood") else FAINT)
    return marks


def _zigzag(node: IRNode) -> bool:
    """The building section's own batt mark, redrawn here."""
    return isinstance(node, Polyline) and node.layer == _PATT and not node.closed \
        and node.uid is None


def _shape(ring: Sequence[Pt]) -> Polygon | None:
    return _polygon(ring)


def kind_of(node: Hatch, library) -> str | None:
    ref = node.material or ""
    if node.fill == _EARTH or ref == "soil" or node.pattern == "soil":
        return "soil"
    if node.fill == _STONE:
        return "stone"
    if node.fill == _FOAM:
        return "spray" if "spray" in ref else "foam"
    if node.fill == _BATT:
        return "loose" if any(word in ref for word in LOOSE_FILL) else "batt"
    if node.fill == _WOOD:
        return "sheet" if library_hatch(library, node.material, None) == "osb" else "wood"
    return None


def _strokes(lines: BaseGeometry | None, weight: float) -> list[IRNode]:
    if lines is None or lines.is_empty:
        return []
    return [Polyline(points=tuple(part.coords), layer=_INK, lineweight=weight)
            for part in getattr(lines, "geoms", (lines,))
            if part.geom_type == "LineString" and part.length > 1e-3]


def _ruled(shape: BaseGeometry, gap: float, angle: float) -> BaseGeometry:
    """Parallel lines ``gap`` apart, off one origin so two pieces of a layer line up."""
    turn = math.radians(angle)
    across = (-math.sin(turn), math.cos(turn))
    u0, z0, u1, z1 = shape.bounds
    corners = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    off = [u * across[0] + z * across[1] for u, z in corners]
    along = [u * math.cos(turn) + z * math.sin(turn) for u, z in corners]
    a, b = min(along) - 1.0, max(along) + 1.0
    lines = []
    for k in range(math.floor(min(off) / gap), math.ceil(max(off) / gap) + 1):
        d = k * gap
        lines.append(LineString([
            (t * math.cos(turn) + d * across[0], t * math.sin(turn) + d * across[1])
            for t in (a, b)]))
    return shape.intersection(MultiLineString(lines))


def _foam(shape: BaseGeometry, per: float) -> BaseGeometry:
    """Rigid board: a crosshatch."""
    return shapely.unary_union([line for angle in (45.0, -45.0)
                                for line in _lines(_ruled(shape, _FOAM_IN * per, angle))])


def _sheet(shape: BaseGeometry, per: float) -> BaseGeometry:
    """Sheathing and subfloor: close short strokes across the panel."""
    return _ruled(shape, _SHEET_IN * per, 60.0)


def _lines(shape: BaseGeometry) -> list:
    return [g for g in getattr(shape, "geoms", (shape,))
            if g.geom_type == "LineString" and not g.is_empty]


def _batt(shape: BaseGeometry, per: float) -> BaseGeometry | None:
    """The insulation loops across each bay; a deep loose bed is scattered marks."""
    out = []
    for part in getattr(shape, "geoms", (shape,)):
        if part.geom_type != "Polygon":
            continue
        box = part.minimum_rotated_rectangle
        if box.geom_type != "Polygon":
            continue
        a, b, c = list(box.exterior.coords)[:3]
        wide, long = sorted((math.dist(a, b), math.dist(b, c)))
        if wide < _LOOPS_MIN_IN or wide < 0.08 * per:
            continue
        if wide > _LOOPS_MAX_IN:
            out += _lines(_loose(part, per))
            continue
        run = (b, c) if math.dist(b, c) >= math.dist(a, b) else (a, b)
        out += _lines(part.intersection(_loops(box, wide, long, run)))
    return MultiLineString(out) if out else None


def _loops(box: Polygon, wide: float, long: float, run: tuple[Pt, Pt]) -> LineString:
    """One continuous looping line from end to end of the bay."""
    turn = math.degrees(math.atan2(run[1][1] - run[0][1], run[1][0] - run[0][0]))
    pitch = long / max(1, round(long / (0.62 * wide)))
    steps = max(12, round(long / pitch * 24))
    points = []
    for k in range(steps + 1):
        angle = 2.0 * math.pi * k * (long / pitch) / steps
        points.append((pitch * angle / (2.0 * math.pi) - 0.17 * pitch * math.sin(2.0 * angle)
                       - long / 2.0, 0.47 * wide * math.cos(angle)))
    line = rotate(LineString(points), turn, origin=(0.0, 0.0))
    return translate(line, box.centroid.x, box.centroid.y)


def _scattered(shape: BaseGeometry, gap: float) -> list[tuple[Pt, int]]:
    """Staggered points inside ``shape`` with a turning index."""
    u0, z0, u1, z1 = shape.bounds
    out = []
    for row in range(math.floor(z0 / gap), math.ceil(z1 / gap) + 1):
        for col in range(math.floor(u0 / gap) - 1, math.ceil(u1 / gap) + 1):
            u = (col + (0.5 if row % 2 else 0.0) + 0.13 * ((row * 5 + col * 3) % 4 - 1.5)) * gap
            out.append(((u, row * gap), row * 7 + col * 3))
    return out


def _marks(shape: BaseGeometry, lines: list[LineString]) -> BaseGeometry | None:
    kept = shape.intersection(MultiLineString(lines)) if lines else None
    return MultiLineString(_lines(kept)) if kept is not None and _lines(kept) else None


def _loose(shape: BaseGeometry, per: float) -> BaseGeometry:
    """Blown-in insulation: short curls every way."""
    size = 0.045 * per
    lines = []
    for (u, z), turn in _scattered(shape, _LOOSE_IN * per):
        curl = [(-size, 0.0), (-0.3 * size, 0.55 * size), (0.3 * size, -0.55 * size), (size, 0.0)]
        lines.append(translate(rotate(LineString(curl), 47.0 * turn, origin=(0.0, 0.0)), u, z))
    return _marks(shape, lines) or MultiLineString()


def _soil(shape: BaseGeometry, per: float) -> BaseGeometry | None:
    """Earth: threes of short slanting strokes, each group turned from the last."""
    size = 0.075 * per
    lines = []
    for (u, z), turn in _scattered(shape, _EARTH_IN * per):
        slant = 1.0 if turn % 2 else -1.0
        for k in (-1, 0, 1):
            x = u + 0.55 * k * size
            lines.append(LineString([(x - slant * size / 2.0, z - size / 2.0),
                                     (x + slant * size / 2.0, z + size / 2.0)]))
    return _marks(shape, lines)


def _stone(shape: BaseGeometry, per: float) -> BaseGeometry | None:
    """Washed stone: pebbles."""
    lines = []
    for (u, z), turn in _scattered(shape, _STONE_IN * per):
        a, b = ((0.050, 0.030), (0.028, 0.022), (0.040, 0.034), (0.022, 0.018))[turn % 4]
        ring = LineString([(a * per * math.cos(math.pi * k / 4.0),
                            b * per * math.sin(math.pi * k / 4.0)) for k in range(9)])
        up = 0.022 * per * ((turn * 7) % 5 - 2)
        lines.append(translate(rotate(ring, 53.0 * turn, origin=(0.0, 0.0)), u, z + up))
    return _marks(shape, lines)


def _spray(shape: BaseGeometry, per: float) -> BaseGeometry | None:
    """Spray foam: small open curls, unlike the crosshatch of a board."""
    size = 0.034 * per
    lines = []
    for (u, z), turn in _scattered(shape, 0.12 * per):
        arc = [(size * math.cos(math.pi * k / 4.0), size * math.sin(math.pi * k / 4.0))
               for k in range(6)]
        lines.append(translate(rotate(LineString(arc), 73.0 * turn, origin=(0.0, 0.0)), u, z))
    return _marks(shape, lines)


#: Every textured material: its marks, and its name in G-003's key (``schedules.material_key``),
#: which draws its samples with these same functions. ``wood`` takes the X of ``_crossed``.
TEXTURES = {
    "stone": (_stone, "Crushed or washed stone"),
    "wood": (None, "Wood framing cut across"),
    "sheet": (_sheet, "Wood sheathing and subfloor"),
    "batt": (_batt, "Batt insulation"),
    "loose": (_loose, "Blown-in insulation"),
    "foam": (_foam, "Foam board insulation"),
    "spray": (_spray, "Spray foam insulation"),
    "soil": (_soil, "Earth"),
}
_DRAW = {kind: draw for kind, (draw, _words) in TEXTURES.items() if draw is not None}


def _crossed(node: Hatch, shape: Polygon, left: BaseGeometry, names: dict) -> BaseGeometry | None:
    """Lumber cut across its grain carries the X; a stick seen along stays plain."""
    tag = names.get(node.boundary)
    if tag is None or tag.startswith(_UPRIGHT) or len(node.boundary) != 4:
        return None
    a, b, c, d = node.boundary
    wide, long = sorted((math.dist(a, b), math.dist(b, c)))
    if wide < 0.7 or long > _ACROSS_IN or left.area < 0.95 * shape.area:
        return None
    return MultiLineString([[a, c], [b, d]])


def _webbed(nodes: list[IRNode]) -> list[IRNode]:
    """An I-joist cut across is two flanges and a web, not a solid block."""
    flanges: dict[tuple, list] = {}
    for node in nodes:
        if isinstance(node, Polyline) and (node.tag or "").endswith("/flange"):
            flanges.setdefault((node.uid, node.tag.removesuffix("/flange")), []).append(node)
    rings = {n.points: lines for n in nodes if isinstance(n, Polyline) and n.closed
             and len(n.points) == 4 and len(lines := flanges.get((n.uid, n.tag), ())) == 2
             and _tall(n.points)}
    if not rings:
        return nodes
    out: list[IRNode] = []
    for node in nodes:
        lines = rings.get(getattr(node, "points", None) or getattr(node, "boundary", None))
        if lines is None:
            out.append(node)
            continue
        us = [u for u, _z in (node.points if isinstance(node, Polyline) else node.boundary)]
        zs = [z for _u, z in (node.points if isinstance(node, Polyline) else node.boundary)]
        low, high = sorted(line.points[0][1] for line in lines)
        middle = (min(us) + max(us)) / 2.0
        boxes = [(min(us), min(zs), max(us), low), (min(us), high, max(us), max(zs)),
                 (middle - 0.19, low, middle + 0.19, high)]
        for u0, z0, u1, z1 in boxes:
            ring = ((u0, z0), (u1, z0), (u1, z1), (u0, z1))
            if z1 - z0 > 0.1:
                name = "points" if isinstance(node, Polyline) else "boundary"
                out.append(node.model_copy(update={name: ring}))
    return [n for n in out if not (isinstance(n, Polyline)
                                   and (n.tag or "").endswith("/flange")
                                   and any(n in lines for lines in rings.values()))]


def _tall(ring: Iterable[Pt]) -> bool:
    us, zs = zip(*ring, strict=True)
    return max(us) - min(us) < 0.5 * (max(zs) - min(zs))
