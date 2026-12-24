"""A window's jamb cut level through its middle: one for each way the house sets a window.

A head and a sill lie in an upright cut; the jamb's side flashing, post and buck only in a
level one. Every shape is a slice of the resolved piece. The drawing is the plan turned so
that outdoors is at the bottom and the opening at the right.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, replace

from shapely.geometry import LineString, Polygon, box
from shapely.ops import transform

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_components.stack_dimensions import dim, dim_text
from typehaus.emit.draw.detail_flashing import (
    BUCK,
    MEMBRANE,
    flashing_steps,
    order_note,
    parts_of,
    step_of,
)
from typehaus.emit.draw.detail_lines import _CLAD
from typehaus.emit.draw.lineweights import CUT_HEAVY, LIGHT, PROFILE
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Scene, Text
from typehaus.emit.draw.section_poche import _SHEET
from typehaus.quantities import M_PER_IN, m, pt
from typehaus.resolve.geometry_ir import GBox, GMesh, GPrism, GSweep
from typehaus.resolve.geometry_slice import CutPlane, slice_solid, sweep_mesh
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all

PART = "jamb"
_WALL_M, _OPEN_M = 0.20, 0.13    #: the wall shown beside the opening, and the glass
_AIR_M = 0.045
_THIN_IN = 0.1                   #: sheet and membrane: a heavy line, not an outline
_WOOD = "#e2d2b3"


@dataclass(frozen=True)
class _Turn:
    """Plan metres to the drawing's inches: along the wall, then in from outdoors."""

    origin: tuple[float, float]
    right: tuple[float, float]
    up: tuple[float, float]

    def point(self, xy) -> tuple[float, float]:
        dx, dy = xy[0] - self.origin[0], xy[1] - self.origin[1]
        return ((dx * self.right[0] + dy * self.right[1]) / M_PER_IN,
                (dx * self.up[0] + dy * self.up[1]) / M_PER_IN)


def setting(model: ResolvedModel, wall, opening) -> tuple | None:
    """How a window is held, for telling one jamb from another; None with nothing flashed."""
    parts = parts_of(model, opening)
    if opening.kind != "window" or MEMBRANE not in parts:
        return None
    seat = opening.window_seat
    outer = getattr(seat, "outer_m", None)
    return BUCK in parts, outer is not None and outer < -M_PER_IN, bool(seat and seat.metal_trim)


def jamb_details(model: ResolvedModel, details: Iterable) -> list:
    """One level cut a setting, a child of the first detail drawn of it."""
    from typehaus.emit.draw.detail_derive import _condition_opening, _host_wall

    found: dict[tuple, object] = {}
    for derived in details:
        if derived.condition.kind.value != "opening_perimeter" or derived.part is not None:
            continue
        opening, wall = _condition_opening(model, derived.condition), _host_wall(
            model, derived.condition)
        how = setting(model, wall, opening) if opening is not None and wall is not None else None
        if how is not None and how not in found:
            low, high = _depths(model, wall, opening)
            view = derived.view.model_copy(update={
                "tag": f"{derived.view.tag}-JAMB", "crop": (
                    pt(m(-_WALL_M), m(low - _AIR_M)), pt(m(_OPEN_M), m(high + _AIR_M)))})
            found[how] = replace(derived, view=view, part=PART)
    return list(found.values())


def _turn(model: ResolvedModel, wall, opening) -> _Turn:
    """The jamb at the drawing's left of the opening, its rough edge at u = 0."""
    from typehaus.resolve.compass import wall_outward_normal

    (x0, y0), (x1, y1) = wall.axis
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    along = ((x1 - x0) / length, (y1 - y0) / length)
    out = wall_outward_normal(wall, model)
    up = (-out[0], -out[1])
    right = (up[1], -up[0])    # a turn of the plan, never its mirror
    sign = 1.0 if right[0] * along[0] + right[1] * along[1] > 0 else -1.0
    at = opening.center_along_m - sign * opening.width_m / 2.0
    return _Turn((x0 + along[0] * at, y0 + along[1] * at), right, up)


def _depths(model: ResolvedModel, wall, opening) -> tuple[float, float]:
    turn = _turn(model, wall, opening)
    vs = [turn.point(p)[1] * M_PER_IN for layer in wall.layers if layer.polygon
          for p in layer.polygon]
    return min(vs), max(vs)


def level_slices(solid, z: float) -> list[list[tuple[float, float]]]:
    """The plan rings of ``solid`` at height ``z``."""
    if isinstance(solid, GPrism):
        if not solid.z0_m <= z <= solid.z1_m:
            return []
        shape = Polygon(solid.ring).buffer(0)
        if solid.voids:
            shape = difference(shape, union_all([Polygon(v).buffer(0) for v in solid.voids]))
        return [list(g.exterior.coords)[:-1] for g in getattr(shape, "geoms", [shape])
                if not g.is_empty]
    if isinstance(solid, GBox):
        ring = []
        for low, high in zip(solid.corners_bottom, solid.corners_top, strict=True):
            if not min(low[2], high[2]) <= z <= max(low[2], high[2]) or low[2] == high[2]:
                return []
            t = (z - low[2]) / (high[2] - low[2])
            ring.append((low[0] + (high[0] - low[0]) * t, low[1] + (high[1] - low[1]) * t))
        return [ring]
    mesh = sweep_mesh(solid) if isinstance(solid, GSweep) else solid
    if not isinstance(mesh, GMesh):
        return []
    stood = GMesh(tuple((x, up, y) for x, y, up in mesh.positions), mesh.triangles)
    return [list(profile.outline)
            for profile in slice_solid(stood, CutPlane(axis="x", station_m=z))]


def jamb_scene(model: ResolvedModel, derived, frame, notes: Iterable[str] = ()) -> Scene:
    """The jamb as a sheet's cell prints it."""
    from typehaus.emit.draw.detail_derive import _condition_opening, _host_wall
    from typehaus.emit.draw.detail_dims import settle
    from typehaus.emit.draw.detail_layout import with_columns
    from typehaus.emit.draw.detail_textures import textured
    from typehaus.emit.draw.detail_visible import visible
    from typehaus.emit.draw.section_poche import _outlines

    wall = _host_wall(model, derived.condition)
    opening = _condition_opening(model, derived.condition)
    (u0, v0), (u1, v1) = ((v / M_PER_IN for v in corner.xy_m) for corner in derived.view.crop)
    draw = _Drawing(model, wall, opening, box(u0, v0, u1, v1))
    layers = draw.layers()
    pieces, labels = draw.pieces()
    per = 12.0 / frame.scale
    solid = union_all([Polygon(n.points).buffer(0) for n in layers if isinstance(n, Polyline)
                       and n.closed and len(n.points) > 2])
    nodes = [*layers, *_outlines(solid, "A-WALL", CUT_HEAVY, ((u0 * M_PER_IN, v0 * M_PER_IN),
                                                            (u1 * M_PER_IN, v1 * M_PER_IN))),
             *pieces]
    callouts = visible([*draw.layer_labels(layers), *labels], nodes)
    dims = settle(draw.strings(per), frame.scale, pieces, solid)
    nodes = textured([*nodes, *_break(u0, solid, per)], model.plan.library, per)
    low, high = solid.bounds[1], solid.bounds[3]
    pad = 0.13 * per
    nodes += [Text(anchor=(u0 / 2.0, at), content=word, height_pt=9.4, layer="A-ANNO-TEXT",
                   align="center")
              for word, at in (("Outside", low - 2.2 * pad), ("Inside", high + 1.2 * pad))]
    steps = flashing_steps(model, wall, opening)
    scene = Scene(name=f"detail-{derived.view.tag}", units="in", nodes=(*nodes, *dims),
                  frame=frame.model_copy(update={
                      "center": ((u0 + u1) / 2.0, (v0 + v1) / 2.0)}),
                  notes=tuple([*notes, *_set_this_way(model, wall, opening), *order_note(steps)]))
    crop = ((u0 * M_PER_IN, v0 * M_PER_IN), (u1 * M_PER_IN, v1 * M_PER_IN))
    return with_columns(scene, callouts, crop, scene.frame, True, solid, Polygon())


def _set_this_way(model: ResolvedModel, wall, opening) -> list[str]:
    """The marks this one jamb is typical of."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.opening_facts import join_marks

    walls, marks = {w.tag: w for w in model.walls}, opening_type_marks(model)
    how, drawn = setting(model, wall, opening), marks.get(opening.tag)
    same = join_marks(marks.get(o.tag) for o in model.openings if o.host_wall in walls
                      and setting(model, walls[o.host_wall], o) == how)
    return [f"Typical jamb of {same} ({drawn} drawn)."] if drawn and same != drawn else []


def _break(u: float, solid, per: float) -> list[IRNode]:
    from typehaus.emit.draw.section_breaks import _PAST_IN, _ZIG_IN, _broken

    _a, low, _b, high = solid.bounds
    past = _PAST_IN * per
    return [_broken((low - past, high + past), u, True, _ZIG_IN * per, 1.0)]


class _Drawing:
    """The level cut's pieces, turned and cropped."""

    def __init__(self, model: ResolvedModel, wall, opening, window) -> None:
        self.model, self.wall, self.opening, self.window = model, wall, opening, window
        self.turn = _turn(model, wall, opening)
        self.z = wall.base_ref_z_m + opening.sill_m + opening.height_m / 2.0
        self.steps = flashing_steps(model, wall, opening)

    def _rings(self, solids) -> list[tuple]:
        out = []
        for solid in solids:
            for ring in level_slices(solid, self.z):
                shape = Polygon([self.turn.point(p) for p in ring])
                shape = (shape if shape.is_valid else shape.buffer(0)).intersection(self.window)
                out += [tuple(g.exterior.coords)[:-1] for g in getattr(shape, "geoms", [shape])
                        if g.geom_type == "Polygon" and g.area > 1e-4]
        return out

    def _region(self, ring, layer: str, tag: str, material: str | None, uid=None,
                weight: float = LIGHT, fill: str | None = None) -> list[IRNode]:
        from typehaus.emit.draw.palette import library_hatch
        from typehaus.emit.draw.section_poche import _material

        family = library_hatch(self.model.plan.library, material, "") if material else None
        hatch = Hatch(boundary=ring, pattern=family or "SOLID", layer="A-WALL-PATT",
                      material=material, fill=fill)
        return [Polyline(points=ring, layer=layer, closed=True, lineweight=weight, tag=tag,
                         uid=uid),
                *([hatch] if fill else _material(hatch, self.model.plan.library))]

    def layers(self) -> list[IRNode]:
        """The wall's own layers, the framing's bay filled as the house fills it."""
        element = self.model.geometry.by_uid(self.wall.uid)
        out: list[IRNode] = []
        for part in element.parts if element is not None else ():
            if part.catalog is None:
                continue
            for ring in self._rings(part.solids):
                drawn = self._region(ring, "A-WALL", f"{self.wall.tag}/{part.catalog.name}",
                                     part.catalog.material_ref, self.wall.uid)
                out += [n.model_copy(update={"fill": _CLAD}) if isinstance(n, Hatch)
                        and n.fill == _SHEET else n for n in drawn]
        gone = box(0.0, -1e3, 1e3, 1e3)
        for layer in self.wall.layers:
            if not layer.name.endswith("-cavity") or not layer.polygon:
                continue
            shape = difference(Polygon([self.turn.point(p) for p in layer.polygon]),
                               gone).intersection(self.window)
            if shape.geom_type == "Polygon" and not shape.is_empty:
                out += self._region(tuple(shape.exterior.coords)[:-1], "A-WALL",
                                    f"{self.wall.tag}/{layer.name}", layer.material_ref,
                                    self.wall.uid)
        return out

    def layer_labels(self, nodes: list[IRNode]) -> list[Callout]:
        """The layers' names; read turned a quarter, since they lie along this cut."""
        from typehaus.emit.draw.detail_layers import layer_callouts

        def over(at):
            return (at[1], at[0])

        turned = [n.model_copy(update={"points": tuple(map(over, n.points))})
                  for n in nodes if isinstance(n, Polyline)]
        return [replace(c, side=-1, shape=transform(lambda x, y: (y, x), c.shape))
                for c in layer_callouts(self.model, turned, None)]

    def pieces(self) -> tuple[list[IRNode], list[Callout]]:
        """Framing, buck, membrane, trim and the unit, and the words beside them."""
        nodes: list[IRNode] = []
        labels: dict[str, tuple] = {}
        for member in self.wall.members:
            if member.category in ("stud", "jack", "king", "strapping", "buck", "corner"):
                for ring in self._rings([_member(member)]):
                    nodes += self._region(ring, "S-FRAM", member.child_key, None, self.wall.uid,
                                          fill=_WOOD)
                    if words := _member_words(member, ring):
                        labels.setdefault(words, _middle(ring))
        for solid in self.model.solids:
            if solid.host_ref == self.opening.tag:
                nodes += self._solid(solid, labels)
        element = self.model.geometry.by_uid(self.opening.uid)
        for part in element.parts if element is not None else ():
            for ring in self._rings(part.solids):
                nodes += self._unit(part, ring, labels)
        return nodes, [Callout(text=words, at=at, side=1, label=True)
                       for words, at in labels.items()]

    def _solid(self, solid, labels: dict) -> list[IRNode]:
        element = self.model.geometry.by_uid(solid.uid)
        out: list[IRNode] = []
        words = self._said(solid)
        for part in element.parts if element is not None else ():
            for ring in self._rings(part.solids):
                shape = Polygon(ring)
                if 2.0 * shape.area / shape.length < _THIN_IN:
                    out.append(Polyline(points=(*ring, ring[0]), layer="S-FRAM",
                                        lineweight=PROFILE, tag=solid.tag))
                    at = _on_line(ring)
                else:
                    out += self._region(ring, "S-FRAM", solid.tag, solid.material, solid.uid)
                    at = _middle(ring)
                if words:
                    labels.setdefault(words, at)
        return out

    def _said(self, solid) -> str:
        from typehaus.emit.draw.schedules.component_words import material_name

        if solid.category == MEMBRANE:
            return f"Side flashing membrane{step_of(self.steps, 'membrane')}"
        if solid.category == BUCK:
            return "Treated buck"
        if solid.category == "cladding_trim":
            return "Jamb trim"
        if solid.category == "window_return" and "paint" not in solid.tag.lower():
            return f"{material_name(self.model, solid.material)} return".capitalize()
        return ""

    def _unit(self, part, ring, labels: dict) -> list[IRNode]:
        from typehaus.emit.draw.detail_components.geometry import closed_region
        from typehaus.emit.draw.detail_components.opening_unit import _PATTERN

        name = part.key.split(":")[0]
        fill, pattern = _PATTERN.get(part.material_key, ("metal-dark", "metal"))
        if name == "frame":
            labels.setdefault(f"Window frame{step_of(self.steps, 'unit')}", _middle(ring))
        from typehaus.emit.draw.detail_lines import part_lines

        return part_lines(closed_region(list(ring), f"opening-unit-{name}", fill, pattern,
                                        lineweight=PROFILE))

    def strings(self, per: float) -> list[IRNode]:
        """The space left for shims between the rough opening and the frame."""
        seat = self.opening.window_seat
        gap = getattr(seat, "jamb_inset_m", None)
        if not gap:
            return []
        high = self.window.bounds[3]
        return [dim((0.0, high), (gap / M_PER_IN, high), 0.0,
                    f"{dim_text(gap / M_PER_IN)} shim space", along=1.2 * per)]


def _member(member):
    from typehaus.resolve.geometry_build import member_solid

    return member_solid(member)


def _member_words(member, ring) -> str:
    from typehaus.emit.draw.section_poche import _thickness

    if member.category == "buck":
        return f"{dim_text(round(_thickness(ring) * 16) / 16)} plywood buck"
    if member.category in ("jack", "king"):
        return f"{member.profile} {member.category} stud"
    if re.match(r"strapping-jamb-", member.child_key):
        return f"{member.profile} jamb post"
    return ""


def _middle(ring) -> tuple[float, float]:
    point = Polygon(ring).representative_point()
    return (point.x, point.y)


def _on_line(ring) -> tuple[float, float]:
    """The middle of a thin piece's longest side."""
    a, b = max(zip(ring, (*ring[1:], ring[0]), strict=True),
               key=lambda side: LineString(side).length)
    return (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
