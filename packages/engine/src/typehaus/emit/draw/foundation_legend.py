"""S-100's plan key: each line and symbol the drawing uses, drawn once beside its name."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from shapely.geometry import LineString, Polygon, box
from shapely.strtree import STRtree

from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.annotation_layout import Candidate, annotation_polygon
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE
from typehaus.emit.draw.scene import (
    ArchDimension,
    Hatch,
    IRNode,
    Polyline,
    Scene,
    SceneBuilder,
    Symbol,
    Text,
)
from typehaus.emit.draw.structural_dimensions import drawn_box
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, model_in_per_pt

CONCRETE_FILL = "#c9c9c9"
SOLID_FILL = "#111111"
TILE_LINE = "PHANTOM"
_PREFIXES = (("FW", "wall"), ("F", "footing"), ("B", "footing bed"), ("P", "pad"),
             ("C", "cast column"), ("S", "slab"), ("GB", "grade beam"))
_ROW_PT = 16.0
_SWATCH_PT = 30.0

Pt = tuple[float, float]


def dot(at: Pt, half: float, layer: str) -> Hatch:
    x, y = at
    return Hatch(boundary=((x - half, y - half), (x + half, y - half), (x + half, y + half),
                           (x - half, y + half)), pattern="SOLID", fill=SOLID_FILL, layer=layer)


def dots(at: Pt, half: float, layer: str) -> list[IRNode]:
    """A ``dot`` lettering keeps off: the layout reads outlines, not fills."""
    mark = dot(at, half, layer)
    return [mark, Polyline(points=mark.boundary, closed=True, layer=layer, lineweight=PROFILE)]


def triangle(at: Pt, half: float, layer: str) -> Hatch:
    x, y = at
    return Hatch(boundary=((x - half, y - half * 0.8), (x + half, y - half * 0.8),
                           (x, y + half)), pattern="SOLID", fill=SOLID_FILL, layer=layer)


@dataclass(frozen=True)
class KeyRow:
    text: str
    draw: Callable[[Pt, float], list[IRNode]]  #: (left middle, model inches a point)


def _line(layer: str, weight: float, style: str) -> Callable[[Pt, float], list[IRNode]]:
    return lambda at, pt: [Polyline(
        points=((at[0], at[1]), (at[0] + _SWATCH_PT * pt, at[1])), layer=layer,
        lineweight=weight, linetype=style)]


def _wall(at: Pt, pt: float) -> list[IRNode]:
    x, y, w, h = at[0], at[1] - 3.5 * pt, _SWATCH_PT * pt, 7.0 * pt
    ring = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    return [Hatch(boundary=ring, pattern="SOLID", fill=CONCRETE_FILL, layer="S-FNDN"),
            Polyline(points=ring, layer="S-FNDN", closed=True, lineweight=CUT)]


def _middle(at: Pt, pt: float) -> Pt:
    return at[0] + _SWATCH_PT * pt / 2.0, at[1]


def key_rows(prefixes: set[str], *, tile: str, sleeves: bool, straps: bool,
             anchors: bool, electrode: bool) -> list[KeyRow]:
    """The rows this plan needs, in the order a crew meets them."""
    names = [f"{prefix} {word}" for prefix, word in _PREFIXES if prefix in prefixes]
    rows = [*(KeyRow(", ".join(names[i:i + 4]), lambda _a, _p: [])
              for i in range(0, len(names), 4)),
            KeyRow("Foundation wall or column", _wall),
            KeyRow("Footing or pad below", _line("S-FNDN-FTNG", LIGHT, "HIDDEN")),
            KeyRow("Slab edge or step", _line("A-SLAB", PROFILE, "CONTINUOUS"))]
    if tile:
        rows.append(KeyRow(tile, _line("P-STRM-TILE", LIGHT, TILE_LINE)))
    if anchors:
        rows.append(KeyRow("Sill anchor", lambda at, pt: [
            dot(_middle(at, pt), 1.3 * pt, "S-FNDN-ANCH")]))
    if straps:
        rows.append(KeyRow("Cast-in hold-down strap, see braced wall plans", lambda at, pt: [
            triangle(_middle(at, pt), 4.5 * pt, "S-FNDN-ANCH")]))
    if sleeves:
        rows.append(KeyRow("Cast-in sleeve, numbered in the sleeve schedule", lambda at, pt: [
            Symbol(name="sleeve", insert=_middle(at, pt), layer="P-SANR-PIPE",
                   params={"width_in": 5.0})]))
    if electrode:
        rows.append(KeyRow("Footing with the grounding electrode bar",
                           _line("E-GRND", PROFILE, "CONTINUOUS")))
    return rows


def legend_size(rows: list[KeyRow], scale: float) -> tuple[float, float]:
    pt = model_in_per_pt(scale)
    width = max(text_extent(row.text, DIM_STRING_PT)[0] for row in rows)
    return (width + _SWATCH_PT + 8.0) * pt, (len(rows) * _ROW_PT + 22.0) * pt


def emit_legend(b: SceneBuilder, rows: list[KeyRow], at: Pt, scale: float) -> None:
    """The key with its top left at ``at``, model inches."""
    pt = model_in_per_pt(scale)
    x, y = at
    b.add(Text(anchor=(x, y - 8.0 * pt), content="PLAN KEY", height_pt=ROOM_NAME_PT,
               layer="A-ANNO-TEXT"))
    y -= 27.0 * pt
    for row in rows:
        swatch = row.draw((x, y), pt)
        for node in swatch:
            b.add(node)
        b.add(Text(anchor=(x + ((_SWATCH_PT + 8.0) * pt if swatch else 0.0), y),
                   content=row.text, height_pt=DIM_STRING_PT, layer="A-ANNO-TEXT"))
        y -= _ROW_PT * pt


def key_place(b: SceneBuilder, rows: Sequence[KeyRow], within: tuple[float, float, float, float],
              scale: float) -> Pt:
    """The key's top left: a free corner of the plan or inside its strings, where it costs no
    paper, else the highest free place east of it."""
    size, pt, scene = legend_size(rows, scale), model_in_per_pt(scale), b.build()
    for bounds in (within, drawn_box(scene.nodes, scale)):
        if bounds and (at := clear_corner(scene, size, bounds, scale)) is not None:
            return at
    x, top = within[2] + 40.0 * pt, within[3]
    while top - size[1] > within[1]:
        at = clear_corner(scene, size, (x, top - size[1], x + size[0], top + 1e-6), scale)
        if at is not None:
            return at
        top -= 12.0
    return x, within[3]


def clear_corner(scene: Scene, size: tuple[float, float], bounds: tuple[float, float, float, float],
                 scale: float) -> Pt | None:
    """The top left of a free ``size`` rectangle inside ``bounds``, lowest first."""
    shapes = []
    pt = model_in_per_pt(scale)
    for node in scene.nodes:
        if isinstance(node, Polyline) and len(node.points) > 1:
            shapes.append(LineString([*node.points, node.points[0]]
                                     if node.closed else node.points))
        elif isinstance(node, Text):
            shapes.append(annotation_polygon(
                Candidate(node.anchor, node.align, rotation=node.rotation), node.content,
                node.height_pt or DIM_STRING_PT, scale).buffer(3.0 * pt))
        elif isinstance(node, ArchDimension):
            axis = 1 if abs(node.p1[1] - node.p0[1]) < 1e-6 else 0
            ends = [tuple(v + (node.offset if i == axis else 0.0) for i, v in enumerate(p))
                    for p in (node.p0, node.p1)]
            shapes.append(LineString(ends).buffer(14.0 * pt))
    tree = STRtree(shapes)
    width, height = size
    x0, y0, x1, y1 = bounds
    step = 6.0
    # A room is not a margin: nothing may be keyed inside a slab.
    slabs = [Polygon(n.points) for n in scene.nodes
             if isinstance(n, Polyline) and n.closed and n.layer == "A-SLAB"
             and len(n.points) > 2]
    y = y0
    while y + height <= y1:
        x = x0
        while x + width <= x1:
            cell = box(x, y, x + width, y + height).buffer(6.0 * pt)
            if not len(tree.query(cell, predicate="intersects")) and not any(
                    s.intersects(cell) for s in slabs):
                return x, y + height
            x += step
        y += step
    return None
