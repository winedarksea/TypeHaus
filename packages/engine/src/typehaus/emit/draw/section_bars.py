"""The reinforcement a section across a retaining wall draws, off the bars as placed.

A bar the cut goes through is a dot. The nearest of each set that runs with the cut is a line,
hooks and laps too, though it stands a few inches behind it.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point

from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.foundation_reinforcement import reinforcement_schedule
from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Pt
from typehaus.quantities import M_PER_IN

if TYPE_CHECKING:
    from typehaus.emit.draw.schedule_block import ScheduleTable
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.geometry_slice import CutPlane
    from typehaus.resolve.model import ResolvedModel

LAYER = "S-FNDN-RBAR"
_INK = "#1a1a1a"
_LEAST_IN = 0.032     #: a dot is drawn no smaller than this across, paper
_WITH_M = 0.02        #: a bar runs with the cut while it strays no further across it
_REACH_M = 0.8        #: half the widest spacing: a set further off than this is not at the cut
_SAME_IN = 1.5        #: two lines of a set nearer than this are one bar and its lap


def cut_bars(model: ResolvedModel, plane: CutPlane, cut: Cut, scale: float) -> list[IRNode]:
    """Every bar of the walls and footings cut, as dots and lines."""
    out: list[IRNode] = []
    for host in model.rebar:
        shape = cut.by_uid.get(host.host_uid)
        if shape is None or host.host_kind not in ("FoundationWall", "Footing"):
            continue
        near = shape.buffer(24.0)   # a wall's hook ends in the footing under it
        out += [_line(points) for points in _along(host, plane)
                if near.contains(LineString(points))]
        for at, wide in _through(host, plane):
            if shape.buffer(0.5).contains(Point(at)):
                size = max(wide, _LEAST_IN * 12.0 / scale)
                ring = tuple(Point(at).buffer(size / 2.0, quad_segs=3).exterior.coords)[:-1]
                out += [Hatch(boundary=ring, pattern="SOLID", layer=LAYER, fill=_INK),
                        Polyline(points=ring, layer=LAYER, closed=True, lineweight=PROFILE)]
    return out


def cut_steel(model: ResolvedModel, cut: Cut) -> ScheduleTable:
    """The foundation sheet's reinforcement rows for the marks cut."""
    marks = foundation_marks(model)
    tags = {item.tag for item in (*model.walls, *model.solids) if item.uid in cut.by_uid}
    return reinforcement_schedule(model, {mark for tag, mark in (
        *marks.wall.items(), *marks.footing.items()) if tag in tags})


def _line(points: list[Pt]) -> Polyline:
    return Polyline(points=tuple(points), layer=LAYER, lineweight=PROFILE)


def _flat(path, plane: CutPlane) -> list[Pt]:
    return [(p[plane.u_index] / M_PER_IN, p[2] / M_PER_IN) for p in path]


def _runs_with(bar, plane: CutPlane) -> float | None:
    """How far off the cut a bar that runs with it stands."""
    across = [p[plane.perp_index] - plane.station_m for p in bar.path]
    if max(across) - min(across) > _WITH_M:
        return None
    return abs(across[0])


def _along(host, plane: CutPlane) -> Iterator[list[Pt]]:
    """The nearest bar of each set and face that runs with the cut."""
    held: dict[tuple, list[tuple[float, list[Pt]]]] = {}
    for bar in host.bars:
        off = _runs_with(bar, plane)
        if off is None or off > _REACH_M:
            continue
        path = _flat((*bar.path, bar.path[0]) if bar.closed else bar.path, plane)
        held.setdefault((bar.role, bar.bar), []).append((round(off, 3), path))
    for bars in held.values():
        bars.sort(key=lambda item: (item[0], item[1]))
        drawn: list[LineString] = []
        for _off, path in bars:
            line = LineString(path)
            if all(line.hausdorff_distance(other) > _SAME_IN for other in drawn):
                drawn.append(line)
                yield path


def _through(host, plane: CutPlane) -> Iterator[tuple[Pt, float]]:
    """Where each other bar goes through the cut, and how thick it is, model inches."""
    for bar in host.bars:
        if _runs_with(bar, plane) is not None:
            continue
        path = (*bar.path, bar.path[0]) if bar.closed else bar.path
        for p, q in zip(path, path[1:], strict=False):
            a, b = (v[plane.perp_index] - plane.station_m for v in (p, q))
            if a * b > 0.0 or a == b:
                continue
            share = a / (a - b)
            at = tuple(p[i] + share * (q[i] - p[i]) for i in range(3))
            yield _flat([at], plane)[0], bar.diameter_m / M_PER_IN
