"""The cut across retaining and court walls no other section of the set goes through.

A free wall holds earth and carries nothing: a foundation wall this tall with no framed wall and
no floor of a building on it. Walls of one pour or block, one thickness and one height are one
wall to the reader, and one cut shows as many different ones as a straight line can.
"""

from __future__ import annotations

import logging
import textwrap
from collections.abc import Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from shapely.geometry import LineString

from typehaus.emit.draw.layer_words import _build_up
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import ArchDimension, NamedPoint, SceneBuilder, Text
from typehaus.emit.draw.section_ground import stone_foot
from typehaus.emit.draw.typography import TAG_PT, feet_inches_8th
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals

if TYPE_CHECKING:
    from typehaus.emit.draw.section_place import ClearPaper
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.model import ResolvedModel, ResolvedWall

_TALL_M = 2.5 * M_PER_FT      #: a curb needs no section
_REACH_M = 30.0 * M_PER_FT    #: walls further apart than this are not one drawing
_PAST_M = 26.0 * M_PER_IN     #: ground shown past the outer walls
_UNDER_M = 1.0 * M_PER_FT
_UNDER_STONE_M = 0.4 * M_PER_FT
_OVER_M = 4.5 * M_PER_FT      #: enough above them for a guard
_END_M = 1.0 * M_PER_FT       #: a cut stays this far off a wall's end
_BESIDE_IN = 9.0              #: a wall's height stands this far off its face
_ON_M = 1.0 * M_PER_FT        #: how much of a wall may have another on it
_GROUND = {"planting_soil": "Planting soil", "planting_fill": "Stone fill"}
_LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class WallCut:
    """A cut's axis, its station, what it shows (metres) and the walls it goes across."""

    axis: str
    station: float
    crop: tuple[tuple[float, float], tuple[float, float]]
    walls: tuple[str, ...]


def free_walls(model: ResolvedModel) -> list[ResolvedWall]:
    """Foundation walls that stand by themselves, tallest first."""
    framed = [w for w in model.walls if not w.is_foundation]
    site = {s.tag for b in model.plan.buildings() if b.kind == "sitework"
            for s in model.plan.storeys_of(b.tag)}

    def loaded(wall: ResolvedWall) -> bool:
        band = LineString(wall.axis).buffer(wall.thickness_m, cap_style=2)
        above = [w.axis for w in framed if abs(w.z0_m - wall.z1_m) < 2.0 * M_PER_FT]
        return any(LineString(axis).intersection(band).length > _ON_M for axis in above)

    def borne(wall: ResolvedWall) -> bool:
        """A floor or roof names it as a bearing, or a room stands against it."""
        named = any(wall.tag in (getattr(getattr(model.plan.by_tag(f.tag), "joists", None),
                                         "bearing_refs", None) or ()) for f in model.floors)
        return named and wall.storey not in site

    return sorted((w for w in model.walls if w.is_foundation and w.z1_m - w.z0_m >= _TALL_M
                   and wall_core(w) is not None and not loaded(w) and not borne(w)),
                  key=lambda w: (w.z0_m - w.z1_m, w.tag))


def wall_core(wall: ResolvedWall):
    return next((la for la in wall.layers if la.function == "structure"), None)


def _kind(wall: ResolvedWall) -> tuple:
    core = wall_core(wall)
    return (core.material_ref, round(core.thickness_m / M_PER_IN, 1),
            round((wall.z1_m - wall.z0_m) / M_PER_IN))


def _run(wall: ResolvedWall) -> tuple[str, float, tuple[float, float]] | None:
    """``(the axis a cut across it runs along, where along that axis it stands, its length)``."""
    (x0, y0), (x1, y1) = wall.axis[0], wall.axis[-1]
    if abs(x1 - x0) < 0.01:
        return "x", x0, (min(y0, y1), max(y0, y1))
    if abs(y1 - y0) < 0.01:
        return "y", y0, (min(x0, x1), max(x0, x1))
    return None


def wall_cuts(model: ResolvedModel, drawn: Iterable[tuple[CutPlane, tuple | None]],
              ) -> list[WallCut]:
    """A cut for each different free wall that none of the sections ``drawn`` already crosses."""
    walls = [(w, run) for w in free_walls(model) if (run := _run(w)) is not None]
    drawn = list(drawn)
    left = {_kind(w) for w, _run_ in walls} - {
        _kind(w) for w, run in walls for plane, crop in drawn if _crossed(w, run, plane, crop)}
    out: list[WallCut] = []
    while left:
        best = min(_options(walls),
                   key=lambda o: (-len({_kind(w) for w in o[2]} & left), -len(o[2]),
                                  _blocked(model, o[0], o[1]), o[3], o[0], o[1]),
                   default=None)
        if best is None or not (shown := {_kind(w) for w in best[2]} & left):
            break
        axis, station, across, _off = best
        crop = _crop(model, across, CutPlane(axis=axis, station_m=station))
        out.append(WallCut(axis, station, crop, tuple(w.tag for w in across)))
        left -= shown
    return out


def _crossed(wall, run, plane: CutPlane, crop) -> bool:
    axis, at, (low, high) = run
    if plane.axis != axis or not low < plane.station_m < high:
        return False
    return crop is None or (min(crop[0][0], crop[1][0]) < at < max(crop[0][0], crop[1][0])
                            and min(crop[0][1], crop[1][1]) < wall.z0_m + _UNDER_M)


def _options(walls):
    """``(axis, station, the walls cut there, how far off a wall's middle)``, worth trying."""
    for axis in "xy":
        runs = [(w, at, span) for w, (own, at, span) in walls if own == axis]
        for _wall, middle, (low, high) in runs:
            for share in (0.5, 0.35, 0.65, 0.25, 0.75):
                station = low + share * (high - low)
                cut = [w for w, at, (a, b) in runs if a + _END_M < station < b - _END_M
                       and abs(at - middle) < _REACH_M]
                if cut:
                    yield axis, station, cut, abs(share - 0.5)


def _blocked(model: ResolvedModel, axis: str, station: float) -> int:
    """Posts and beams the cut would slice lengthwise or stand in."""
    plane = CutPlane(axis=axis, station_m=station)
    return sum(1 for s in model.solids if s.category in ("column", "beam", "stair")
               and len(s.outline) >= 3 and ring_intervals(tuple(s.outline), plane))


def _crop(model: ResolvedModel, walls, plane: CutPlane,
          ) -> tuple[tuple[float, float], tuple[float, float]]:
    at = [_run(w)[1] for w in walls]  # type: ignore[index]
    feet = [s.z0_m for s in model.solids if s.category == "footing" and any(
        abs(s.z1_m - w.z0_m) < 0.05 and LineString(w.axis).distance(
            LineString(s.outline).centroid) < w.thickness_m + LineString(w.axis).length
        for w in walls)]
    low = min([*feet, *(w.z0_m for w in walls)]) - _UNDER_M
    stone = stone_foot(model, plane, (min(at), max(at)))
    low = low if stone is None else min(low, stone - _UNDER_STONE_M)
    return ((min(at) - _PAST_M, low),
            (max(at) + _PAST_M, max(w.z1_m for w in walls) + _OVER_M))


def ground_names(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, cut: Cut) -> None:
    """What the ground between the walls is made of, each kind once, lettered inside it."""
    named: dict[str, list] = {}
    for solid in model.solids:
        ring = cut.by_uid.get(solid.uid)
        words = _GROUND.get(solid.category) or (
            _build_up(model, solid.assembly, "")
            if solid.category == "slab_band" and solid.assembly else "")
        if ring is not None and words:
            named.setdefault(words, []).append(ring)
    for words, rings in named.items():
        spot = next((found for ring in sorted(rings, key=lambda r: -r.area)
                     if (found := _inside(paper, words, ring)) is not None), None)
        if spot is None:
            at = max(rings, key=lambda r: r.area).centroid
            report(_LOG, "lost", words, "no clear paper", "no clear paper to name %r", words,
                   box=(at.x, at.y, at.x, at.y))
            continue
        for at, line in spot:
            b.add(Text(anchor=at, content=line, height=TAG_PT * paper.per_pt, height_pt=TAG_PT,
                       layer="A-ANNO-TEXT", align="center"))
            paper.take(paper.text_box(at, line, TAG_PT))


def _inside(paper: ClearPaper, words: str, ring) -> list[tuple[tuple[float, float], str]] | None:
    """``(place, line)`` for ``words`` set in the middle of ``ring``, wrapped to its width."""
    u0, z0, u1, z1 = ring.bounds
    pitch = 1.3 * TAG_PT * paper.per_pt
    for lines in range(1, 5):
        wrapped = textwrap.wrap(words, max(8, -(-len(words) // lines) + 3 * (lines > 1)))
        if len(wrapped) * pitch > z1 - z0:
            return None
        if max(paper.text_size(line, TAG_PT)[0] for line in wrapped) > 0.94 * (u1 - u0):
            continue
        for share in (0.5, 0.35, 0.65, 0.25, 0.75):
            top = z0 + share * (z1 - z0) + (len(wrapped) - 1) * pitch / 2.0
            out = [(((u0 + u1) / 2.0, top - k * pitch), line) for k, line in enumerate(wrapped)]
            if all(paper.free(paper.text_box(at, line, TAG_PT), True) for at, line in out):
                return out
    return None


def wall_heights(model: ResolvedModel, tags: Iterable[str]) -> list[ArchDimension]:
    """The height of each different wall of a cut, once, on its outer side."""
    walls = sorted((w for w in model.walls if w.tag in set(tags)), key=lambda w: _run(w)[1])
    middle = (_run(walls[0])[1] + _run(walls[-1])[1]) / 2.0
    out, seen = [], set()
    for wall in walls:
        if _kind(wall) in seen:
            continue
        seen.add(_kind(wall))
        at = _run(wall)[1]
        off = wall.thickness_m / 2.0 / M_PER_IN + _BESIDE_IN
        u = at / M_PER_IN + (off if at > middle else -off)
        p0, p1 = (u, wall.z0_m / M_PER_IN), (u, wall.z1_m / M_PER_IN)
        out.append(ArchDimension(ends=(NamedPoint(xy=p0), NamedPoint(xy=p1)), p0=p0, p1=p1,
                                 offset=0.0, text=feet_inches_8th(p1[1] - p0[1])))
    return out
