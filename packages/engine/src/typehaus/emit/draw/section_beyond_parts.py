"""What stands behind a section's cut plane, one candidate an object, in the view's (u, z).

Read off the geometry IR like the elevations, by the same view and faces
(``elevation_project``), but clipped at the plane: a floor the cut crosses shows only the
part past it. Pipes, ducts, wires, hardware and trim are never collected; each is a decision
to keep the cut leading.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_components.sauna_seating import _part_vertices
from typehaus.emit.draw.elevation_project import (
    ElevationView,
    solid_faces,
    solid_vertices,
    view_for,
)
from typehaus.emit.draw.section_truss import z_at
from typehaus.model.placeable_symbols import place_local, symbol_geometry
from typehaus.resolve import overlay
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.truss_sticks import truss_sticks
from typehaus.resolve.geometry_ir import ElementGeometry, GBox, GPrism, GSolid, GSweep
from typehaus.resolve.geometry_members import member_uid
from typehaus.resolve.geometry_slice import CutPlane
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.solid_categories import in_slab_family

UZ = tuple[float, float]

_THIN_M = 1e-5
_PLANE_M = 0.02          #: walls whose near faces agree this well are one surface
_BESIDE_M = 0.6          #: a solid this far outside the view cannot touch a line in it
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


def seen_parts(model: ResolvedModel, plane: CutPlane, reach_m: float, pane: BaseGeometry,
               bodies: frozenset[str] = frozenset()) -> list[Seen]:
    """Every object in ``pane`` (metres) whose near edge is within ``reach_m`` past the plane,
    unsorted, less such solids of it as stand clear of the pane. ``bodies``
    are the furnishings the drawing cuts, by uid: the rest of each is drawn too."""
    looker = _Looker(plane, reach_m, pane)
    geometry = model.geometry
    sticks = {f"{host.uid}::framing" for group in (model.stairs, model.braces) for host in group}
    roofs = {f"{roof.uid}::framing": roof for roof in model.roofs}
    of_wall = {f"{wall.uid}{end}": wall.uid for wall in model.walls
               for end in ("", "::framing", "::skin")}
    walls: dict[tuple, Seen] = {}
    out: dict[tuple, Seen] = {}
    for element in geometry.elements:
        kind = element.kind
        if element.uid in of_wall:
            looker.add(walls, element, "wall", of_wall[element.uid])
        elif kind == "opening":
            looker.add_unit(out, element)
        elif kind == "roof":
            looker.add(out, element, "roof")
        elif kind in _WHOLE or kind in _LOOSE:
            looker.add(out, element, kind)
        elif in_slab_family(kind):
            looker.add(out, element, "slab")
        elif element.uid in sticks:
            looker.add_members(out, element)
        elif element.uid in roofs:
            looker.add_roof_framing(out, element, roofs[element.uid])
    for floor in model.floors:
        looker.add_floor(out, geometry, floor)
    for wall in walls.values():   # its studs and layers are one face, and so are walls in line
        _absorb(out, ("wall", round(wall.depth / _PLANE_M)), "wall", wall.depth, wall.shapes)
    for obj in model.canvas_objects:
        if obj.uid in bodies:
            looker.add_body(out, model, obj)
    return list(out.values())


def buried_parts(model: ResolvedModel, plane: CutPlane, reach_m: float,
                 pane: BaseGeometry) -> list[Seen]:
    """The posts past the plane and the pads they stand on, for the ground to hide."""
    looker = _Looker(plane, reach_m, pane)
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
    def __init__(self, plane: CutPlane, reach_m: float, pane: BaseGeometry) -> None:
        self.pane = pane.buffer(_BESIDE_M).bounds
        self.view = looking(plane)
        self.near = self.view.depth_of(plane.station_m, plane.station_m)
        self.far = self.near + reach_m

    def _in_pane(self, solid: GSolid) -> bool:
        u0, z0, u1, z1 = self.pane
        corners = solid_vertices(solid)
        us = [self.view.u_of(x, y) for x, y, _z in corners]
        return (min(us) <= u1 and max(us) >= u0 and min(c[2] for c in corners) <= z1
                and max(c[2] for c in corners) >= z0)

    def _span(self, solid: GSolid) -> tuple[float, float]:
        depths = [self.view.depth_of(x, y) for x, y, _z in solid_vertices(solid)]
        return (min(depths), max(depths)) if depths else (float("inf"), float("-inf"))

    def _look(self, solids: Iterable[GSolid]) -> Iterator[tuple[float, BaseGeometry]]:
        for solid in solids:
            low, high = self._span(solid)
            if high <= self.near + _PAST_M or low > self.far \
                    or not self._in_pane(solid):
                continue
            shape = self._shadow(solid, low < self.near)
            if shape is not None and not shape.is_empty:
                yield max(low, self.near) - self.near, shape

    def add(self, out: dict, element: ElementGeometry, family: str, owner: str = "") -> None:
        found = list(self._look(s for part in element.parts for s in part.solids))
        if not found:
            return
        depth = min(d for d, _shape in found)
        _absorb(out, (family, owner or element.uid), family, depth, [shape for _d, shape in found])

    def add_members(self, out: dict, element: ElementGeometry) -> None:
        """Treads, stringers and braces, each on its own."""
        for index, part in enumerate(element.parts):
            for depth, shape in self._look(part.solids):
                role = part.catalog.role if part.catalog is not None else ""
                _absorb(out, (element.uid, index), role or "member", depth, [shape])

    def add_roof_framing(self, out: dict, element: ElementGeometry, roof) -> None:
        """Trusses and rafters that run across the view, a truss as its sticks. One running
        away from the viewer is a strip on end: a truss's joins the chords the cut shows, a
        rafter's says nothing and is left out."""
        members = {member_uid(m): m for m in roof.members}
        for index, part in enumerate(element.parts):
            member = members.get(part.member_uid)
            truss = getattr(member, "truss", None)
            if member is None:
                continue
            if self._runs_away(member.p0, member.p1):
                if truss is not None and (strip := self._on_end(member)) is not None:
                    # In front of the roof's own underside, which starts at the plane.
                    _absorb(out, (element.uid, index), "truss_end", -_PAST_M, [strip])
                continue
            shapes = list(self._look(part.solids))
            if truss is not None and shapes:
                shapes = [(shapes[0][0], shape) for shape in self._truss(member)]
            for depth, shape in shapes:
                _absorb(out, (element.uid, index), "truss" if truss else "rafter", depth, [shape])

    def _on_end(self, member) -> BaseGeometry | None:
        """What stands past the plane of a truss seen from its end, one ply wide."""
        d0, d1 = (self.view.depth_of(*p[:2]) for p in (member.p0, member.p1))
        if not min(d0, d1) < self.near < max(d0, d1):
            return None
        section = cross_section(member.profile)
        sticks = truss_sticks(member, section)
        run = math.dist(member.p0[:2], member.p1[:2])
        here = run * (self.near - d0) / (d1 - d0)
        cut = [z for stick in sticks for z in z_at(stick, here) or ()]
        zs = [z for stick in sticks for s, z in stick
              if 0.0 <= s <= run and self.near < d0 + (d1 - d0) * s / run <= self.far]
        if not zs or not cut:
            return None
        # A roof that climbs away from the plane is over the cut one, out of sight.
        top = min(max(zs), max(cut))
        u, half = self.view.u_of(*member.p0[:2]), section.width_m / 2.0
        return box(u - half, min(zs), u + half, top) if top > min(zs) else None

    def _runs_away(self, p0, p1) -> bool:
        view = self.view
        across = abs(view.u_of(p1[0], p1[1]) - view.u_of(p0[0], p0[1]))
        return abs(view.depth_of(p1[0], p1[1]) - view.depth_of(p0[0], p0[1])) > across

    def _truss(self, member) -> Iterator[BaseGeometry]:
        u0, u1 = self.view.u_of(*member.p0[:2]), self.view.u_of(*member.p1[:2])
        run = math.dist(member.p0[:2], member.p1[:2]) or 1.0
        for stick in truss_sticks(member, cross_section(member.profile)):
            yield Polygon([(u0 + (u1 - u0) * s / run, z) for s, z in stick]).buffer(0)

    def add_body(self, out: dict, model: ResolvedModel, obj) -> None:
        """The parts of one furnishing past the plane."""
        row = next((t for t in model.plan.library.furniture_types if t.tag == obj.type_ref), None)
        if row is None:
            return
        width, depth = (length.meters for length in row.footprint)
        parts = symbol_geometry(row.plan_symbol, width, depth, obj.body_z1_m - obj.body_z0_m)[1]
        view = self.view
        for index, part in enumerate(parts):
            corners = _part_vertices(part)
            at = place_local([(x, y) for x, y, _z in corners], obj.position, obj.rotation_degrees)
            points = [(view.u_of(*xy), corner[2] + obj.body_z0_m, view.depth_of(*xy))
                      for xy, corner in zip(at, corners, strict=True)]
            past = [p for p in points if p[2] > self.near + _PAST_M]
            shape = MultiPoint([p[:2] for p in past]).convex_hull
            if isinstance(shape, Polygon) and shape.area > _THIN_M:
                near = max(min(p[2] for p in points), self.near) - self.near
                _absorb(out, (obj.uid, index), "body", near, [shape])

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
        convex: list[UZ] | None = [] if _is_block(solid) else None
        for face in solid_faces(solid):
            points = [(view.u_of(x, y), z, view.depth_of(x, y)) for x, y, z in face]
            if crosses:
                points = _past(points, 2, self.near)
            if convex is not None:
                convex += [p[:2] for p in points]
                continue
            if len(points) < 3:
                continue
            us, zs = [p[0] for p in points], [p[1] for p in points]
            if max(us) - min(us) < _THIN_M or max(zs) - min(zs) < _THIN_M:
                continue
            polygon = Polygon([p[:2] for p in points])
            polygon = polygon if polygon.is_valid else polygon.buffer(0)
            if not polygon.is_empty:
                faces.append(polygon)
        if convex:
            shape = LineString(convex).convex_hull   # one line builds faster than its points
            return shape if isinstance(shape, Polygon) and shape.area > _THIN_M ** 2 else None
        return overlay.union_all(faces) if faces else None


def _is_block(solid: GSolid) -> bool:
    """A four-sided stick: its shadow is the hull of its corners, with nothing to join."""
    return (isinstance(solid, GBox) and len(solid.corners_bottom) == 4
            or isinstance(solid, GSweep) and len(solid.profile) == 4)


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
