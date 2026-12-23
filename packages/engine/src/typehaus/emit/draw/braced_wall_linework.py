"""S-103's drawing: walls with their openings, panels as solid bars outside them, each line's
bubbles and its chain of panel edges. Offsets are printed points at the sheet's scale."""

from __future__ import annotations

import math
from collections.abc import Sequence

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import _dimension_label, to_in
from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.braced_wall_marks import HoldDown, SheetLine
from typehaus.emit.draw.dimension_rows import dimension_offsets, snap_chain
from typehaus.emit.draw.foundation_legend import SOLID_FILL, triangle
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.scene import (
    ArchDimension,
    Hatch,
    NamedPoint,
    Polyline,
    SceneBuilder,
    Text,
)
from typehaus.emit.draw.structural_dimensions import outside_words
from typehaus.emit.draw.typography import ROOM_NAME_PT, TAG_PT, model_in_per_pt
from typehaus.quantities import M_PER_IN
from typehaus.resolve.braced_walls import KIND_ENGINEERED, is_service_penetration
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, intersection, union_all

BWL_LAYER = "S-WALL-BRCE"
CONTEXT_LAYER = "S-WALL-CNTX"
WALL_FILL = "#dcdcdc"

_BAR_PT = (4.0, 10.0)      #: a panel's bar, off the wall's outside face
_MARK_PT = 19.0            #: its mark's middle
_CHAIN_PT = 44.0           #: the chain of panel edges
_SPACING_PT = 24.0         #: line spacing, past the chain
_BUBBLE_GAP_PT = 6.0
BUBBLE_PT = 11.0
_CLEAR_M = 0.6             #: past a line's end before another wall counts as in its way


class LevelDrawing:
    """The level, drawn into ``b``."""

    def __init__(self, b: SceneBuilder, model: ResolvedModel, lines: Sequence[SheetLine],
                 scale: float, grid: Sequence[SheetLine] = (),
                 holds: Sequence[HoldDown] = ()) -> None:
        self.b, self.model = b, model
        self.lines, self.grid = list(lines), list(grid)
        self.holds = [row for row in holds if row.at is not None and row.line is not None]
        self.pt = model_in_per_pt(scale) * M_PER_IN  #: metres a printed point
        self.scale = scale
        self.solids: list[Polygon] = []
        self.partitions: list[Polygon] = []
        self.openings: list[Polygon] = []
        self.taken: list = []  #: labels and dimension strings already on the paper
        self.depth = {(axis, side): _CHAIN_PT for axis in (0, 1) for side in (-1.0, 1.0)}

    # --- walls -----------------------------------------------------------------------

    def walls(self) -> None:
        """Walls on a line filled and outlined; every other wall a light outline."""
        storeys = {s.line.storey for s in self.lines}
        on_line = {tag for s in self.lines for tag in s.line.wall_tags}
        cut: dict[bool, list[Polygon]] = {True: [], False: []}
        for wall in self.model.walls:
            if wall.storey not in storeys:
                continue
            shape = union_all([Polygon(la.polygon) for la in wall.layers if len(la.polygon) > 2])
            holes = [h for op in self.model.openings if op.host_wall == wall.tag
                     and not is_service_penetration(op) and (h := _hole(wall, op)) is not None]
            pieces = difference(shape, union_all(holes)) if holes else shape
            cut[wall.tag in on_line] += _polygons(pieces)
            if wall.tag in on_line:
                for hole in holes:
                    for ring in _polygons(intersection(shape, hole)):
                        self.openings.append(ring)
                        self.b.add(Polyline(points=_ring(ring), layer=CONTEXT_LAYER, closed=True,
                                            lineweight=REFERENCE))
        for shape in _polygons(difference(union_all(cut[False]), union_all(cut[True]))
                               if cut[False] else None):
            self._outline(shape, CONTEXT_LAYER, LIGHT)
        self.solids, self.partitions = cut[True], cut[False]
        for shape in cut[True]:
            self.b.add(Hatch(boundary=_ring(shape), pattern="SOLID", fill=WALL_FILL,
                             layer="A-WALL"))
        for shape in _polygons(union_all(cut[True]) if cut[True] else None):
            self._outline(shape, "A-WALL", PROFILE)

    def _outline(self, shape: Polygon, layer: str, weight: float) -> None:
        for ring in (shape.exterior, *shape.interiors):
            self.b.add(Polyline(points=tuple(to_in(p) for p in ring.coords[:-1]), layer=layer,
                                closed=True, lineweight=weight))

    def rooms(self) -> None:
        """Room names, where one fits: they say which wall this is."""
        storeys = {s.line.storey for s in self.lines}
        for room in self.model.rooms:
            if room.storey not in storeys or len(room.clear_face) < 3:
                continue
            shape = Polygon(room.clear_face)
            at = shape.centroid if shape.contains(shape.centroid) else shape.representative_point()
            name = room_name(self.model, room.tag)
            step = 6.0 * self.pt
            spots = sorted(((at.x + i * step, at.y + j * step) for i in range(-12, 13)
                            for j in range(-12, 13)), key=lambda p: math.dist(p, (at.x, at.y)))
            spot = next((p for p in spots if shape.contains(self._cell(p, name))
                         and self._free(self._cell(p, name))), None)
            if spot is not None:
                self._label(spot, name, "A-AREA-IDEN")

    def _cell(self, at: tuple[float, float], text: str) -> Polygon:
        """The paper ``text`` takes centred on ``at``, with a hair of air."""
        width, height = (v * self.pt / 2.0 + 1.5 * self.pt for v in text_extent(text, TAG_PT))
        return box(at[0] - width, at[1] - height, at[0] + width, at[1] + height)

    def _free(self, cell: Polygon) -> bool:
        return not any(cell.intersects(shape) for shape in (
            *self.solids, *self.partitions, *self.openings, *self.taken))

    def _label(self, at: tuple[float, float], text: str, layer: str) -> None:
        self.taken.append(self._cell(at, text))
        self.b.add(Text(anchor=to_in(at), content=text, height_pt=TAG_PT, layer=layer,
                        align="center"))

    # --- lines -----------------------------------------------------------------------

    def _face(self, s: SheetLine, side: float) -> float:
        """The wall's face on ``side`` of the line, metres across."""
        axis = 1 if s.line.direction == "x" else 0
        found = [p[axis] for tag in s.line.wall_tags
                 if (w := self._wall(tag, s.line.storey)) is not None
                 for la in w.layers for p in la.polygon]
        return (max if side > 0 else min)(found, default=s.across)

    def _wall(self, tag: str, storey: str):
        return next((w for w in self.model.walls if w.tag == tag and w.storey == storey), None)

    def _at(self, s: SheetLine, along: float, across: float) -> tuple[float, float]:
        return (along, across) if s.line.direction == "x" else (across, along)

    def _along(self, s: SheetLine) -> tuple[float, float]:
        axis = 0 if s.line.direction == "x" else 1
        lo, hi = sorted((s.line.p0[axis], s.line.p1[axis]))
        return lo, hi

    def panels(self) -> None:
        """Each panel a solid bar outside the wall with its mark; one that counts for nothing
        is an open bar."""
        for s in self.lines:
            start = self._along(s)[0]
            side = s.side
            if s.line.kind != KIND_ENGINEERED and (
                    self._crossed(s, side, _BAR_PT[1])
                    > self._crossed(s, -side, _BAR_PT[1]) + 1e-3):
                side = -side  # another building's wall stands in the bar's place
            face = self._face(s, side)
            near, far = (face + side * off * self.pt for off in _BAR_PT)
            turned = 0.0 if s.line.direction == "x" else 90.0
            for mark, grade in s.panels:
                a = start + s.from_start(grade.panel.u0_m, grade.panel.u1_m)
                z = a + grade.panel.u1_m - grade.panel.u0_m
                ring = tuple(to_in(self._at(s, *p)) for p in
                             ((a, near), (z, near), (z, far), (a, far)))
                if grade.contributes_in > 0.0:
                    self.b.add(Hatch(boundary=ring, pattern="SOLID", fill=SOLID_FILL,
                                     layer=BWL_LAYER))
                self.taken.append(LineString([self._at(s, a, far), self._at(
                    s, z, near)]).envelope.buffer(2.0 * self.pt))
                self.b.add(Polyline(points=ring, layer=BWL_LAYER, closed=True,
                                    lineweight=REFERENCE, tag=mark))
                self.b.add(Text(anchor=to_in(self._at(
                    s, (a + z) / 2.0, face + side * _MARK_PT * self.pt)), content=mark,
                    height_pt=TAG_PT, rotation=turned, layer=BWL_LAYER, align="center"))
            if s.line.kind == KIND_ENGINEERED:
                self._shear_wall(s, near, far, turned)

    def _shear_wall(self, s: SheetLine, near: float, far: float, turned: float) -> None:
        lo, hi = self._along(s)
        ring = [self._at(s, *p) for p in ((lo, near), (hi, near), (hi, far), (lo, far))]
        self.b.add(Polyline(points=tuple(to_in(p) for p in ring), layer=BWL_LAYER, closed=True,
                            lineweight=PROFILE))
        step, at = 8.0 * self.pt, lo
        while at + step <= hi:
            self.b.add(Polyline(points=(to_in(self._at(s, at, near)),
                                        to_in(self._at(s, at + step, far))),
                                layer=BWL_LAYER, lineweight=REFERENCE))
            at += step
        self.b.add(Text(anchor=to_in(self._at(s, (lo + hi) / 2.0,
                                              far + s.side * 9.0 * self.pt)),
                        content=s.mark, height_pt=TAG_PT, rotation=turned, layer=BWL_LAYER,
                        align="center"))

    def hold_downs(self, rows: Sequence[HoldDown]) -> None:
        for row in rows:
            if row.at is None:
                continue
            self.b.add(triangle(to_in(row.at), 5.0 * self.pt / M_PER_IN, BWL_LAYER))
            self.taken.append(Point(row.at).buffer(6.0 * self.pt))
        for row in rows:
            if row.at is None:
                continue
            # Nearest clear paper, the room side of the line first.
            inward = -row.line.side if row.line is not None else 0.0
            axis = 1 if row.line is None or row.line.line.direction == "x" else 0
            spots = [(row.at[0] + r * self.pt * math.cos(math.tau * i / 16),
                      row.at[1] + r * self.pt * math.sin(math.tau * i / 16))
                     for r in range(14, 44, 3) for i in range(16)]
            spot = min((p for p in spots if self._free(self._cell(p, row.mark))),
                       key=lambda p: math.dist(p, row.at) + (
                           20.0 * self.pt if (p[axis] - row.at[axis]) * inward < 0 else 0.0),
                       default=spots[4])
            self._label(spot, row.mark, BWL_LAYER)

    # --- dimensions and bubbles ------------------------------------------------------

    def _chain(self, axis: int, stations: Sequence[float], face: float, side: float,
               off_pt: float) -> float:
        """A dimension chain along ``axis``; how far out, points, it reached."""
        ordered = sorted(stations)
        chain = snap_chain([v for i, v in enumerate(ordered)
                            if not i or v - ordered[i - 1] > 0.5 * M_PER_IN])
        if len(chain) < 2:
            return off_pt
        spans = [(b - a) / M_PER_IN for a, b in zip(chain, chain[1:], strict=False)]
        per = self.pt / M_PER_IN
        rows = dimension_offsets(spans, [_dimension_label(v) for v in spans],
                                 side * off_pt * per, self.scale)
        for (a, z), (offset, slide) in zip(zip(chain, chain[1:], strict=False), rows,
                                           strict=True):
            p0, p1 = (((a, face), (z, face)) if axis == 0 else ((face, a), (face, z)))
            string = [(p[0], p[1] + offset * M_PER_IN) if axis == 0
                      else (p[0] + offset * M_PER_IN, p[1]) for p in (p0, p1)]
            self.taken.append(LineString(string).buffer(9.0 * self.pt))
            self.b.add(ArchDimension(
                kind="linear", ends=(NamedPoint(xy=to_in(p0)), NamedPoint(xy=to_in(p1))),
                p0=to_in(p0), p1=to_in(p1), offset=offset, text_along=slide,
                terminator="tick"))
        return max(abs(offset) for offset, _slide in rows) / per

    def dimensions(self) -> None:
        """Panel edges off each line, then the spacing of the parallel lines."""
        for s in self.lines:
            axis = 0 if s.line.direction == "x" else 1
            held = [row.at[axis] for row in self.holds if row.line.mark == s.mark
                    and row.line.line.storey == s.line.storey]
            if not s.panels and not held:
                continue
            lo, hi = self._along(s)
            edges = [lo, hi]
            if not s.panels:  # hold-downs alone, set out from the lines at the corners
                cross = [o.across for o in self._bubbled() if o.line.direction != s.line.direction]
                edges += [*held, *([min(cross), max(cross)] if cross else [])]
            for _mark, grade in s.panels:
                a = lo + s.from_start(grade.panel.u0_m, grade.panel.u1_m)
                edges += [a, a + grade.panel.u1_m - grade.panel.u0_m]
            side = s.side
            if self._crossed(s, side) > self._crossed(s, -side) + 1e-3:
                side = -side  # another building stands outside
            reach = self._chain(axis, edges, self._face(s, side), side, _CHAIN_PT)
            if side == s.side:
                self.depth[axis, side] = max(self.depth[axis, side], reach)
        bounds = self._bounds()
        if bounds is None:
            return
        # Bubbles stand on the same side as the spacing, so the string reads between them.
        side = -1.0
        for axis in (0, 1):
            told = [s.across for s in self._bubbled() if s.line.direction == ("y" if axis == 0
                                                                              else "x")]
            if len(told) < 2:
                continue
            face = bounds[1 - axis]
            off = self.depth[axis, side] + _SPACING_PT
            self.depth[axis, side] = self._chain(axis, told, face, side, off)

    def _crossed(self, s: SheetLine, side: float, off_pt: float = _CHAIN_PT) -> float:
        """Metres of wall a line ``off_pt`` out would overprint on ``side``, corners left out."""
        lo, hi = self._along(s)
        lo, hi = lo + _CLEAR_M, max(lo + _CLEAR_M, hi - _CLEAR_M)
        across = self._face(s, side) + side * off_pt * self.pt
        string = LineString([self._at(s, lo, across), self._at(s, hi, across)])
        return sum(string.intersection(shape).length
                   for shape in (*self.solids, *self.partitions))

    def _bubbled(self) -> list[SheetLine]:
        return [*(s for s in self.lines if s.line.kind != KIND_ENGINEERED), *self.grid]

    def words(self) -> str:
        """What the dimension strings run to."""
        faces = {outside_words(self.model, [w for tag in s.line.wall_tags
                                            if (w := self._wall(tag, s.line.storey))],
                               1 if s.line.direction == "x" else 0, (s.across, s.across))
                 for s in self._bubbled()}
        face = faces.pop().lower() if len(faces) == 1 else "walls"
        if " and " in face:  # where sheathing meets the framing, the framing's own face
            face = next(name for name in face.split(" and ") if name != "sheathing")
        at = f", at the outside of the {face}" if face != "walls" else ""
        bare = {row.line.mark for row in self.holds if not row.line.panels}
        near = [*(["panel edges"] if any(s.panels for s in self.lines) else []),
                *(["hold-downs"] if bare else [])]
        return (f"Dimensions beside a wall run to its {' and '.join(near)}; the others run"
                if near else "Dimensions run") + f" between braced wall lines{at}."

    def _bounds(self) -> tuple[float, float, float, float] | None:
        """The outside faces of the walls on bubbled lines."""
        tags = {(tag, s.line.storey) for s in self._bubbled() for tag in s.line.wall_tags}
        points = [p for w in self.model.walls if (w.tag, w.storey) in tags
                  for la in w.layers for p in la.polygon]
        if not points:
            return None
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        return min(xs), min(ys), max(xs), max(ys)

    def _runs_on(self, s: SheetLine, side: float) -> bool:
        end = self._along(s)[1 if side > 0 else 0] * side
        return any(o is not s and o.line.direction == s.line.direction
                   and abs(o.across - s.across) < 2.0 * BUBBLE_PT * self.pt
                   and self._along(o)[1 if side > 0 else 0] * side > end + 1e-6
                   for o in self._bubbled())

    def bubbles(self) -> None:
        """A bubble at both ends of each line, less an end where a wall stands in its place."""
        bounds = self._bounds()
        if bounds is None:
            return
        radius = BUBBLE_PT * self.pt
        for s in self._bubbled():
            axis = 0 if s.line.direction == "x" else 1
            drawn = 0
            for side in (-1.0, 1.0):
                off = (self.depth[1 - axis, side] + _BUBBLE_GAP_PT) * self.pt
                edge = (bounds[axis + 2] if side > 0 else bounds[axis]) + side * off
                at = self._at(s, edge + side * radius, s.across)
                disc = Point(at).buffer(radius)
                # Another line runs on from this end, or a wall crosses the way out to it.
                way = LineString([self._at(s, self._along(s)[1 if side > 0 else 0]
                                           + side * _CLEAR_M, s.across), at]).union(disc)
                blocked = self._runs_on(s, side) or any(
                    way.intersects(shape) for shape in self.solids)
                if blocked and (drawn or side < 0):
                    continue
                drawn += 1
                end = self._along(s)[1 if side > 0 else 0]
                self.b.add(Polyline(points=(to_in(self._at(s, end, s.across)),
                                            to_in(self._at(s, edge, s.across))),
                                    layer=BWL_LAYER, lineweight=REFERENCE, linetype="CENTER",
                                    tag=s.line.tag))
                self.b.add(Polyline(points=tuple(to_in((
                    at[0] + radius * math.cos(math.tau * i / 36),
                    at[1] + radius * math.sin(math.tau * i / 36))) for i in range(36)),
                    layer=BWL_LAYER, closed=True, tag=s.line.tag,
                    lineweight=LIGHT if s in self.grid else CUT))
                self.b.add(Text(anchor=to_in(at), content=s.mark, height_pt=ROOM_NAME_PT,
                                layer=BWL_LAYER, align="center"))


def _hole(wall, opening) -> Polygon | None:
    """The opening through its wall, wider than any wall is thick."""
    centre = opening_center(wall, opening)
    if centre is None:
        return None
    _origin, (tx, ty), _normal, _length = wall_frame(wall)
    half = opening.width_m / 2.0
    return LineString([(centre[0] - tx * half, centre[1] - ty * half),
                       (centre[0] + tx * half, centre[1] + ty * half)]).buffer(1.0, cap_style=2)


def _polygons(shape) -> list[Polygon]:
    if shape is None or shape.is_empty:
        return []
    return [g for g in getattr(shape, "geoms", (shape,)) if isinstance(g, Polygon)
            and g.area > 1e-5]


def _ring(shape: Polygon) -> tuple[tuple[float, float], ...]:
    return tuple(to_in(p) for p in shape.exterior.coords[:-1])


__all__ = ["BWL_LAYER", "LevelDrawing"]
