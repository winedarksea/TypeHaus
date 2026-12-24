"""The lines a builder looks for in a detail: water, air and vapor, sheet metal, and the
window or door itself as a light profile.

A membrane is a heavy dashed line, flashing a heavy solid one, and the cut's own outlines
step back so both show. Every line stands for a layer or a part the cut already draws.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box
from shapely.ops import linemerge

from typehaus.emit.draw.detail_components.config import ICE
from typehaus.emit.draw.detail_layers import _spec
from typehaus.emit.draw.lineweights import CUT, FAINT, FLASHING, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.palette import library_hatch
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Pt
from typehaus.emit.draw.section_breaks import along as off_the_crop
from typehaus.emit.draw.section_poche import _PATT, _SHEET, _WOOD, _polygon

WATER = "detail-line:water"
AIR = "detail-line:air"
FLASHED = "detail-line:flashing"
UNIT = "detail-component:opening-unit-"
_LAYER = "A-DETL-CMPT"
_PARTED_IN = 0.036        #: paper between a heavy dashed line and the face it runs along
_SHEET_MAX_IN = 0.4       #: a membrane layer thicker than this is a space, not a sheet
_CLOSURE = re.compile(r".*-closure-\d+-")
_THICK_METAL = "#d9d9d6"
_CLAD = "#a8a8a5"
_WHITE = "#ffffff"
_GLASS = "#eaf1f4"
_CHAMBER_IN = 0.95        #: a profile thinner than this is one outline

#: What the notes say of each line drawn, heaviest first.
KEY = ((WATER, "Heavy dashed line: water-resistive or waterproofing layer."),
       (AIR, "Light dashed line: air barrier or vapor retarder."),
       (FLASHED, "Heavy solid line: flashing."),
       (ICE, "Heavy solid line on the roof deck: ice barrier."))


@dataclass
class _Found:
    """The control lines gathered off the layers, still one piece a layer."""

    water: list[LineString] = field(default_factory=list)
    air: list[LineString] = field(default_factory=list)


def control_lines(model, nodes: Sequence[IRNode], per: float, crop) -> list[IRNode]:
    """The cut's ``nodes`` with its sheets as dashed lines, its outlines at an object line's
    weight and open at the crop, and its thick metals light."""
    hosts = {h.uid: h for h in (*model.walls, *model.roofs)}
    walls = {w.uid for w in model.walls}
    outward = _outward(model, nodes, walls)
    library = model.plan.library
    found, sheets, metals = _Found(), set(), {}
    for node in nodes:
        if not (isinstance(node, Polyline) and node.closed and node.uid in hosts):
            continue
        name = (node.tag or "").partition("/")[2] or (
            _CLOSURE.sub("", node.tag) if _CLOSURE.match(node.tag or "") else "")
        layer = _spec(model, hosts[node.uid], name) if name else None
        ring = _polygon(node.points)
        if layer is None or ring is None:
            continue
        side = outward.get(node.uid, 1.0) if node.uid in walls else None
        control = {getattr(c, "value", c) for c in layer.control}
        sheet = layer.function.value == "membrane" or (
            library_hatch(library, layer.material_ref, None) == "membrane"
            and layer.function.value == "drainage")
        kind = found.water if "water" in control else found.air \
            if control & {"air", "vapor"} and (sheet or "air" in control) else None
        if sheet and layer.thickness.inches <= _SHEET_MAX_IN:
            sheets.add(node.points)
            if kind is None:   # a drainage sheet: a plain line
                metals[node.points] = _THICK_METAL
                sheets.discard(node.points)
                continue
            off = _PARTED_IN * per if kind is found.water else 0.0
            kind += _faces(ring, side, outer=kind is found.water, off=off)
        elif kind is not None:
            kind += _faces(ring, side, outer=True,
                           off=_PARTED_IN * per if kind is found.water else 0.0)
        elif layer.function.value == "cladding":
            metals[node.points] = _CLAD
    out: list[IRNode] = []
    for node in nodes:
        ring = getattr(node, "points", None) or getattr(node, "boundary", None)
        if ring in sheets:
            continue
        if isinstance(node, Hatch) and node.fill == _SHEET:
            thick = _thin_side(ring) > 0.2
            node = node.model_copy(update={"fill": metals.get(
                ring, _THICK_METAL if thick else _SHEET)})
        if isinstance(node, Polyline) and node.uid is None and node.closed \
                and node.layer == "A-WALL" and node.lineweight >= CUT:
            out += _outline(node, crop)
            continue
        if isinstance(node, Polyline) and node.uid is None and not node.closed \
                and node.layer == "A-WALL" and node.lineweight >= CUT:
            node = node.model_copy(update={"lineweight": PROFILE})
        out.append(node)
    return [*out, *_joined(found.water, CUT, WATER), *_joined(found.air, PROFILE, AIR)]


def _outward(model, nodes, walls: set[str]) -> dict[str, float]:
    """``wall uid -> 1`` where its outer face is at the drawing's right, else -1."""
    order = {w.uid: [layer.name for layer in w.depth_layers()] for w in model.walls}
    at: dict[str, dict[str, float]] = {}
    for node in nodes:
        if isinstance(node, Polyline) and node.closed and node.uid in walls and "/" in (
                node.tag or ""):
            us = [u for u, _z in node.points]
            at.setdefault(node.uid, {})[node.tag.partition("/")[2]] = (min(us) + max(us)) / 2.0
    out = {}
    for uid, places in at.items():
        ranked = [places[name] for name in order[uid] if name in places]
        out[uid] = -1.0 if len(ranked) > 1 and ranked[-1] < ranked[0] else 1.0
    return out


def _faces(ring: Polygon, side: float | None, outer: bool, off: float) -> list[LineString]:
    """The long face of ``ring``: a wall layer's on its outer ``side`` (or its middle), a
    roof layer's top; ``off`` stands the line clear of it."""
    u0, z0, u1, z1 = ring.bounds
    if side is not None:
        if u1 - u0 > z1 - z0:   # the cut runs along this wall
            return []
        u = ((u1 if side > 0 else u0) + side * off) if outer else (u0 + u1) / 2.0
        return [LineString([(u, z0), (u, z1)])]
    under = translate(ring, 0.0, -0.05).buffer(0.01)
    top = ring.exterior.difference(under)
    parts = linemerge(top) if top.geom_type == "MultiLineString" else top
    thick = _thin_side(tuple(ring.exterior.coords)[:-1])
    return [translate(part, 0.0, off / 3.0) for part in getattr(parts, "geoms", (parts,))
            if part.length > max(1.0, 2.0 * thick)]


def _thin_side(ring: Sequence[Pt]) -> float:
    """A band's own thickness: its area over half its outline."""
    shape = Polygon(ring)
    return 2.0 * shape.area / shape.length if shape.length else 0.0


def _joined(lines: list[LineString], weight: float, tag: str) -> list[IRNode]:
    """One dashed line a run of pieces, so the dashes do not start again at each."""
    if not lines:
        return []
    runs: dict[tuple, list] = {}
    loose = []
    for line in lines:
        (a, b), (c, d) = line.coords[0], line.coords[-1]
        if len(line.coords) == 2 and abs(a - c) < 1e-6:
            runs.setdefault((round(a, 1),), []).append((min(b, d), max(b, d), a))
        else:
            loose.append(line)
    for spans in runs.values():
        low, high, u = None, None, 0.0
        for z0, z1, u in sorted(spans):
            if low is not None and z0 - high < 0.6:
                high = max(high, z1)
                continue
            if low is not None:
                loose.append(LineString([(u, low), (u, high)]))
            low, high = z0, z1
        loose.append(LineString([(u, low), (u, high)]))
    return [Polyline(points=tuple(line.coords), layer=_LAYER, lineweight=weight,
                     linetype="DASHED", tag=tag) for line in loose]


def _outline(node: Polyline, crop) -> list[IRNode]:
    """The cut's outline, open where the drawing's edge and not the building stops it."""
    line = off_the_crop(LineString([*node.points, node.points[0]]), crop)
    parts = linemerge(line) if line.geom_type == "MultiLineString" else line
    return [Polyline(points=tuple(part.coords), layer=node.layer, lineweight=PROFILE)
            for part in getattr(parts, "geoms", (parts,)) if part.length > 0.1]


# --- what the recipes add ------------------------------------------------------------------
def part_lines(nodes: Sequence[IRNode]) -> list[IRNode]:
    """The recipes' parts: sheet metal and membranes as single lines, the unit as a profile."""
    out: list[IRNode] = []
    skip = False
    for i, node in enumerate(nodes):
        if skip:
            skip = False
            continue
        band = nodes[i + 1] if isinstance(node, Hatch) and i + 1 < len(nodes) else None
        if isinstance(band, Polyline) and band.points == node.boundary:
            tag = band.tag or ""
            drawn = _unit(tag.removeprefix(UNIT), node, band) if tag.startswith(UNIT) \
                else _single(node, band)
            if drawn is not None:
                out += drawn
                skip = True
                continue
        out.append(node)
    return out


def _single(fill: Hatch, band: Polyline) -> list[IRNode] | None:
    """The middle line of a folded sheet, whose ring is one face out and the other back."""
    tag = band.tag or ""
    sheet = "membrane" in tag or "air-barrier" in tag
    if not sheet and fill.material != "flashing":
        return None
    ring = band.points
    half = len(ring) // 2
    if len(ring) % 2 or half < 2:
        return None
    middle = tuple(((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
                   for a, b in zip(ring[:half], reversed(ring[half:]), strict=True))
    if len(ring) == 4:   # a plain strip: along its long way, whichever corner it starts at
        middle = _strip(ring)
    return [Polyline(points=middle, layer=_LAYER, lineweight=CUT if sheet else FLASHING,
                     linetype="DASHED" if sheet else "CONTINUOUS",
                     tag=WATER if sheet else FLASHED)]


def _strip(ring: Sequence[Pt]) -> tuple[Pt, ...]:
    a, b, c, d = ring

    def mid(p: Pt, q: Pt) -> Pt:
        return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)

    long = LineString([a, b]).length >= LineString([b, c]).length
    return (mid(d, a), mid(b, c)) if long else (mid(a, b), mid(c, d))


def _unit(key: str, fill: Hatch, band: Polyline) -> list[IRNode]:
    """One piece of the window or door: a light profile with its chambers."""
    ring = Polygon(band.points).buffer(0)
    u0, z0, u1, z1 = ring.bounds
    square = len(band.points) == 4
    if key == "glass" or fill.pattern == "glass":
        middle = (u0 + u1) / 2.0
        return [_toned(band, _GLASS), _pen(band, LIGHT),
                _line([(middle, z0), (middle, z1)], FAINT)]
    if fill.pattern == "lumber":
        return [_toned(band, _WOOD), _pen(band, PROFILE)]
    if key == "installation" or min(u1 - u0, z1 - z0) < _CHAMBER_IN or not square:
        return [_toned(band, _THICK_METAL if key == "installation" else _WHITE),
                _pen(band, LIGHT if key == "installation" else PROFILE)]
    out = [_toned(band, _WHITE), _pen(band, PROFILE)]
    if key.startswith("leaf"):   # two skins on a core
        skin = min(0.2, (u1 - u0) / 6.0)
        return [*out, *(_line([(u, z0), (u, z1)], REFERENCE) for u in (u0 + skin, u1 - skin))]
    wall = 0.16 * min(u1 - u0, z1 - z0)
    inner = (u0 + wall, z0 + wall, u1 - wall, z1 - wall)
    if inner[2] - inner[0] < 0.4 or inner[3] - inner[1] < 0.4:
        return out
    out.append(_ring(inner))
    cells = max(1, round((inner[2] - inner[0]) / 1.4))
    for k in range(1, cells):
        u = inner[0] + (inner[2] - inner[0]) * k / cells
        out.append(_line([(u, inner[1]), (u, inner[3])], REFERENCE))
    return out


def _toned(band: Polyline, fill: str) -> Hatch:
    return Hatch(boundary=band.points, pattern="SOLID", layer=_PATT, fill=fill)


def _pen(band: Polyline, weight: float) -> Polyline:
    return band.model_copy(update={"lineweight": weight})


def _line(points: list[Pt], weight: float) -> Polyline:
    return Polyline(points=tuple(points), layer=_LAYER, lineweight=weight)


def _ring(bounds: tuple[float, float, float, float]) -> Polyline:
    ring = tuple(box(*bounds).exterior.coords)[:-1]
    return Polyline(points=ring, layer=_LAYER, closed=True, lineweight=REFERENCE)


def line_key(nodes: Iterable[IRNode]) -> list[str]:
    """What each kind of heavy line on the drawing is, for the sheet's notes."""
    drawn = {getattr(n, "tag", None) for n in nodes}
    return [words for tag, words in KEY if tag in drawn]


