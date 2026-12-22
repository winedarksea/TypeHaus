"""Plan symbols at paper size, black on white: each reads without its colour."""

from __future__ import annotations

import math

from shapely.geometry import Point, Polygon, box

from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, Canvas
from typehaus.emit.draw.lineweights import LIGHT, PROFILE

Pt = tuple[float, float]
WHITE, INK = "#ffffff", "#1a1a1a"


def ring(at: Pt, r: float, n: int = 24) -> list[Pt]:
    return [(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def closed(c: Canvas, points, layer: str, *, weight: float = PROFILE, fill: str | None = WHITE,
           hard: bool = True) -> None:
    """An outline over what is under it."""
    shape = Polygon(points)
    if not c.holds((shape.centroid.x, shape.centroid.y)):
        return
    if fill:
        c.fill(shape, fill)
    c.line(points, layer, weight, closed=True, fixed=True)
    if hard:
        c.keep_clear(shape, HARD)


def square(at: Pt, half: float) -> list[Pt]:
    x, y = at
    return [(x - half, y - half), (x + half, y - half), (x + half, y + half), (x - half, y + half)]


def terminal(c: Canvas, at: Pt, kind: str, layer: str, half_in: float = 0.075) -> None:
    """Supply crossed, return one diagonal, exhaust half solid, transfer barred."""
    h = half_in * c.per
    x, y = at
    closed(c, square(at, h), layer)
    if kind == "exhaust":
        c.fill(Polygon([(x - h, y - h), (x + h, y - h), (x + h, y + h)]), INK)
    if kind in ("supply", "return", "exhaust"):
        c.line([(x - h, y - h), (x + h, y + h)], layer, LIGHT, fixed=True)
    if kind == "supply":
        c.line([(x - h, y + h), (x + h, y - h)], layer, LIGHT, fixed=True)
    if kind == "transfer":
        for t in (-0.4, 0.4):
            c.line([(x - h, y + t * h), (x + h, y + t * h)], layer, LIGHT, fixed=True)


def riser(c: Canvas, at: Pt, r: float, layer: str, fill: str) -> None:
    """A round run seen on end: a circle, crossed."""
    closed(c, ring(at, r), layer, fill=fill)
    k = r * 0.707
    c.line([(at[0] - k, at[1] - k), (at[0] + k, at[1] + k)], layer, LIGHT, fixed=True)
    c.line([(at[0] - k, at[1] + k), (at[0] + k, at[1] - k)], layer, LIGHT, fixed=True)


def cross(c: Canvas, at: Pt, half_in: float = 0.06, layer: str = "A-ANNO-SYMB") -> None:
    h = half_in * c.per
    for s in (1, -1):
        c.line([(at[0] - h, at[1] - s * h), (at[0] + h, at[1] + s * h)], layer, 0.5, fixed=True)
    c.keep_clear(box(at[0] - h, at[1] - h, at[0] + h, at[1] + h), HARD)


def lettered(c: Canvas, at: Pt, text: str, layer: str, *, r_in: float = 0.10,
             boxed: bool = False) -> None:
    """A letter or two in a circle or a box."""
    w = max(r_in * 2.0, c.size(text, NOTE)[0] / c.per + 0.07) / 2.0 * c.per
    h = r_in * c.per
    if boxed or w > h * 1.05:
        x, y = at
        points = [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]
    else:
        points = ring(at, h)
    if not c.holds(at):
        return
    closed(c, points, layer, weight=LIGHT)
    c.text(at, text, NOTE, layer=layer, hard=False)


def dot(c: Canvas, at: Pt, r_in: float, layer: str, solid: bool = True) -> None:
    if c.holds(at):
        points = ring(at, r_in * c.per, 16)
        closed(c, points, layer, weight=LIGHT, fill=INK if solid else WHITE)


def shape_at(at: Pt, r: float):
    return Point(at).buffer(r)
