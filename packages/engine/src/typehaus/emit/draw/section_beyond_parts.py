"""What stands behind a section's cut plane, one candidate an object, in the view's (u, z).

Read off the geometry IR like the elevations, by the same view and faces
(``elevation_project``), but clipped at the plane: a floor the cut crosses shows only the
part past it. Pipes, ducts, wires, hardware and trim are never collected; each is a decision
to keep the cut leading.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

from shapely.geometry import Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_project import (
    ElevationView,
    solid_faces,
    solid_vertices,
    view_for,
)
from typehaus.resolve import overlay
from typehaus.resolve.geometry_ir import ElementGeometry, GPrism, GSolid
from typehaus.resolve.geometry_slice import CutPlane
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.solid_categories import in_slab_family

UZ = tuple[float, float]

_THIN_M = 1e-5
_PLANE_M = 0.02          #: walls whose near faces agree this well are one surface
_PAST_M = 0.004          #: how far past the plane a solid must reach to be seen
_WHOLE = frozenset({"column", "beam", "soffit", "railing", "eave_soffit", "fascia"})
#: Drawn bar by bar: each shows as its own line, so none may hide its neighbours whole.
_LOOSE = frozenset({"railing_infill", "railing_glass", "spiral_stair_column",
                    "spiral_stair_platform", "spiral_stair_rail"})
_BURIED = frozenset({"column", "pad", "footing"})
#: The parts a window or door reads by at 1/2"; its fins, stops and hardware do not.
_UNIT = frozenset({"frame", "glass", "sash", "mullion", "leaf", "bifold_leaf", "jamb_liner",
                   "glazing", "sliding_stile"})
_PANES = frozenset({"glass", "leaf", "bifold_leaf", "glazing"})


@dataclass
class Seen:
    """One object past the cut: its near edge's depth and its outline."""

    key: tuple
    depth: float
    shapes: list[BaseGeometry] = field(default_factory=list)
    family: str = ""

    @property
    def shape(self) -> BaseGeometry:
        return self.shapes[0] if len(self.shapes) == 1 else overlay.union_all(self.shapes)


def looking(plane: CutPlane) -> ElevationView:
    """An ``x`` cut looks toward +y and a ``y`` cut toward -x, so u never runs backward."""
    return view_for("south" if plane.axis == "x" else "east")


def seen_parts(model: ResolvedModel, plane: CutPlane, reach_m: float) -> list[Seen]:
    """Every object whose near edge is within ``reach_m`` past the plane, unsorted."""
    looker = _Looker(plane, reach_m)
    geometry = model.geometry
    stairs = {f"{stair.uid}::framing" for stair in model.stairs}
    roofs = {f"{roof.uid}::framing" for roof in model.roofs}
    studs = {f"{wall.uid}::framing" for wall in model.walls}
    braces = {f"{brace.uid}::framing" for brace in model.braces}
    out: dict[tuple, Seen] = {}
    for element in geometry.elements:
        kind = element.kind
        if kind in ("wall", "wall_skin"):
            looker.add(out, element, "wall", surface=True)
        elif kind == "opening":
            looker.add_unit(out, element)
        elif kind == "roof":
            looker.add(out, element, "roof")
        elif kind in _WHOLE:
            looker.add(out, element, kind)
        elif kind in _LOOSE:
            looker.add(out, element, kind)
        elif in_slab_family(kind):
            looker.add(out, element, "slab")
        elif element.uid in stairs or element.uid in roofs or element.uid in braces:
            looker.add_members(out, element)
        elif element.uid in studs:
            looker.add(out, element, "wall", surface=True)
    for floor in model.floors:
        looker.add_floor(out, geometry, floor)
    return list(out.values())


def buried_parts(model: ResolvedModel, plane: CutPlane, reach_m: float) -> list[Seen]:
    """The posts past the plane and the pads they stand on, for the ground to hide."""
    looker = _Looker(plane, reach_m)
    out: dict[tuple, Seen] = {}
    posts = [s for s in model.solids if s.category == "column"]
    for solid in model.solids:
        if solid.category not in _BURIED:
            continue
        if solid.category != "column" and not any(_stands_on(post, solid) for post in posts):
            continue
        element = model.geometry.by_uid(solid.uid)
        if element is not None:
            looker.add(out, element, solid.category)
    return list(out.values())


def _stands_on(post, pad) -> bool:
    ring = post.outline
    at = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    xs, ys = [p[0] for p in pad.outline], [p[1] for p in pad.outline]
    return (min(xs) <= at[0] <= max(xs) and min(ys) <= at[1] <= max(ys)
            and abs(pad.z1_m - post.z0_m) < 0.05)


class _Looker:
    def __init__(self, plane: CutPlane, reach_m: float) -> None:
        self.view = looking(plane)
        self.near = self.view.depth_of(plane.station_m, plane.station_m)
        self.far = self.near + reach_m

    def _span(self, solid: GSolid) -> tuple[float, float]:
        depths = [self.view.depth_of(x, y) for x, y, _z in solid_vertices(solid)]
        return (min(depths), max(depths)) if depths else (float("inf"), float("-inf"))

    def _look(self, solids: Iterable[GSolid]) -> Iterator[tuple[float, BaseGeometry]]:
        for solid in solids:
            low, high = self._span(solid)
            if high <= self.near + _PAST_M or low > self.far:
                continue
            shape = self._shadow(solid, low < self.near)
            if shape is not None and not shape.is_empty:
                yield max(low, self.near) - self.near, shape

    def add(self, out: dict, element: ElementGeometry, family: str,
            surface: bool = False) -> None:
        found = list(self._look(s for part in element.parts for s in part.solids))
        if not found:
            return
        depth = min(d for d, _shape in found)
        key = (family, round(depth / _PLANE_M)) if surface else (family, element.uid)
        _absorb(out, key, family, depth, [shape for _d, shape in found])

    def add_members(self, out: dict, element: ElementGeometry) -> None:
        """Treads and truss sticks, each on its own: a truss hides nothing behind its webs."""
        for index, part in enumerate(element.parts):
            for depth, shape in self._look(part.solids):
                role = part.catalog.role if part.catalog is not None else ""
                _absorb(out, (element.uid, index), role or "member", depth, [shape])

    def add_unit(self, out: dict, element: ElementGeometry) -> None:
        """A window or door: its outline, then its glass or leaf a hair nearer."""
        parts = [part for part in element.parts if part.key.split(":")[0] in _UNIT]
        whole = list(self._look(s for part in parts for s in part.solids))
        if not whole:
            return
        depth = min(d for d, _shape in whole)
        _absorb(out, ("unit", element.uid), "unit", depth, [s for _d, s in whole])
        for index, part in enumerate(parts):
            if part.key.split(":")[0] in _PANES:
                for _d, shape in self._look(part.solids):
                    _absorb(out, ("pane", element.uid, index), "pane", depth - 1e-4, [shape])

    def add_floor(self, out: dict, geometry, floor) -> None:
        """A floor's edge: its deck, down to the underside of what carries it."""
        element = geometry.by_uid(floor.uid)
        found = list(self._look(s for part in element.parts for s in part.solids)) \
            if element is not None else []
        if not found:
            return
        under = min((m.z0_m for m in floor.members), default=None)
        shapes = []
        for _depth, shape in found:
            u0, z0, u1, z1 = shape.bounds
            shapes.append(box(u0, min(z0, under if under is not None else z0), u1, z1))
        _absorb(out, ("floor", floor.uid), "floor", min(d for d, _s in found), shapes)

    def _shadow(self, solid: GSolid, crosses: bool) -> BaseGeometry | None:
        view = self.view
        if isinstance(solid, GPrism) and solid.top is None:   # a plumb prism casts a box
            ring = [(view.u_of(x, y), view.depth_of(x, y)) for x, y in solid.ring]
            if crosses:
                ring = _past(ring, 1, self.near)
            us = [u for u, _d in ring]
            if not us or max(us) - min(us) < _THIN_M or solid.z1_m - solid.z0_m < _THIN_M:
                return None
            return box(min(us), solid.z0_m, max(us), solid.z1_m)
        faces = []
        for face in solid_faces(solid):
            points = [(view.u_of(x, y), z, view.depth_of(x, y)) for x, y, z in face]
            if crosses:
                points = _past(points, 2, self.near)
            if len(points) < 3:
                continue
            us, zs = [p[0] for p in points], [p[1] for p in points]
            if max(us) - min(us) < _THIN_M or max(zs) - min(zs) < _THIN_M:
                continue
            polygon = Polygon([p[:2] for p in points])
            polygon = polygon if polygon.is_valid else polygon.buffer(0)
            if not polygon.is_empty:
                faces.append(polygon)
        return overlay.union_all(faces) if faces else None


def _absorb(out: dict, key: tuple, family: str, depth: float, shapes: list) -> None:
    kept = out.setdefault(key, Seen(key, depth, family=family))
    kept.depth = min(kept.depth, depth)
    kept.shapes += shapes


def _past(points: list, axis: int, near: float) -> list:
    """The part of a ring past the plane: one half-space of a Sutherland-Hodgman clip."""
    out = []
    for index, here in enumerate(points):
        before = points[index - 1]
        if (here[axis] >= near) != (before[axis] >= near):
            t = (near - before[axis]) / (here[axis] - before[axis])
            out.append(tuple(a + (b - a) * t for a, b in zip(before, here, strict=True)))
        if here[axis] >= near:
            out.append(here)
    return out
