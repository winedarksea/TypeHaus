"""The detail bubbles on the framing and foundation plans: the wall, eave and ridge details
every set prints, each led to a place on the plan it is cut from."""

from __future__ import annotations

import logging
import math
from collections.abc import Collection, Iterable, Iterator, Sequence
from dataclasses import dataclass

from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.callouts import (
    bubble_radius_in,
    callout_nodes,
    detail_view_id,
    is_starred,
)
from typehaus.emit.draw.foundation_geometry import Pt, Run
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Hatch, Polyline, SceneBuilder, Symbol, Text
from typehaus.emit.draw.structural_dimensions import drawn_box
from typehaus.emit.draw.typography import model_in_per_pt
from typehaus.emit.draw.view_index import ViewRef, view_index
from typehaus.model.enums import ConditionKind
from typehaus.resolve.model import ResolvedModel, ResolvedWall

_LOG = logging.getLogger(__name__)
_JOINT_M = 2.2        #: an authored detail no wider than this draws one joint
_LONG_M = 0.9         #: a wall this long has room for a detail callout beside it
_SEAT_M = 0.08        #: a wall stops this near the joists or the deck it carries
_STRIP = 2.0          #: or it is a wall section: this many times as tall as it is wide
_SHARES = (0.72, 0.28, 0.5, 0.86, 0.14)
_OFFS_PT = (10.0, 20.0, 32.0, 46.0, 64.0)


@dataclass(frozen=True)
class PlanDetail:
    view_id: str
    ref: ViewRef
    run: Run                    #: the wall, or the ridge or eave line, it is cut across
    share: float | None = None  #: how far along it the cut is, where the house placed it


def foundation_details(model: ResolvedModel) -> list[PlanDetail]:
    walls = [w for w in model.walls if w.is_foundation]
    low = min((s.z0_m for s in model.solids if s.category in ("footing", "pad")), default=None)
    band = (low, low + 0.1) if low is not None else None
    return _found(model, (ConditionKind.WALL_FOUNDATION,), walls, band)


def floor_details(model: ResolvedModel, levels: Sequence,
                  walls: Sequence[ResolvedWall]) -> list[PlanDetail]:
    """``levels`` and the ``walls`` under them; a deck edge is a wall below its joists."""
    tops = [level.floor.deck_z0_m for level in levels if level.floor.deck_outline]
    band = (min(tops) - 0.1, max(tops)) if tops else None
    decks = [(min(m.z0_m for m in level.floor.members) - _SEAT_M, level.floor.deck_z0_m + _SEAT_M)
             for level in levels if level.floor.members]
    return _found(model, (ConditionKind.STOREY_STACK, ConditionKind.STACK_WIDTH_CHANGE),
                  walls, band, decks=decks)


def _under(model: ResolvedModel, tags: Iterable[str],
           decks: Sequence[tuple[float, float]]) -> list[str]:
    """The lower wall of a joint, where its top is at one of ``decks``: height ranges."""
    lower = min((w for tag in tags if (w := model.wall(tag)) is not None),
                key=lambda w: w.z0_m, default=None)
    return [lower.tag] if lower is not None and any(
        lo <= lower.z1_m <= hi for lo, hi in decks) else []


def roof_details(model: ResolvedModel, frame) -> list[PlanDetail]:
    """The eaves, rakes and ridge of a ``RoofFrame``."""
    from typehaus.emit.draw.roof_framing_level import drawn_members

    tags = {roof.tag for roof in frame.roofs}
    zs = [z for roof in frame.roofs for m in drawn_members(roof) for z in (m.z0_m, m.z1_m)]
    lines = []
    for roof in frame.roofs:
        x0, y0, x1, y1 = Polygon(roof.footprint).bounds
        middle = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        lines.append(((x0, middle[1]), (x1, middle[1])) if roof.ridge_direction == "x" else
                     ((middle[0], y0), (middle[0], y1)))
    return _found(model, (ConditionKind.WALL_ROOF, ConditionKind.ROOF_RIDGE), frame.walls,
                  (min(zs), max(zs)) if zs else None, tags, lines)


def _found(model: ResolvedModel, kinds: Collection[ConditionKind],
           walls: Sequence[ResolvedWall], band: tuple[float, float] | None,
           roofs: Collection[str] = (), ridges: Sequence[tuple[Pt, Pt]] = (),
           decks: Sequence[tuple[float, float]] | None = None) -> list[PlanDetail]:
    """``decks``: the heights a joint of two walls must be at to be called."""
    from typehaus.emit.draw.details import derive_detail_slices
    from typehaus.emit.draw.model_memo import memo
    from typehaus.resolve.detail_keys import detail_keys

    index = view_index(model)
    by_tag = {wall.tag: wall for wall in walls}
    places: dict[str, list[tuple[str, ...]]] = {}  # everywhere each joint occurs
    for condition, key, _opening in memo(model, "detail_keys", lambda: detail_keys(model)):
        places.setdefault(key, []).append(condition.element_tags)
    out = []
    here = [(d, detail_view_id(d)) for d in derive_detail_slices(model)
            if d.condition.kind in kinds]
    # A page with a starred detail prints whole in every set, so its other cells are called
    # too, wherever a wall is long enough to hold both its mark and a bubble.
    pages = {ref.sheet for d, view_id in here if is_starred(d) and (ref := index.ref(view_id))}
    for derived, view_id in here:
        tags = [t for t in places.get(derived.key, [derived.condition.element_tags])
                if not roofs or roofs & set(t)]
        ref = index.ref(view_id)
        if ref is None or ref.sheet not in pages or not tags:
            continue
        found = [by_tag[tag] for some in tags for tag in (
            some if decks is None else _under(model, some, decks)) if tag in by_tag]
        wall = max(found, key=lambda w: round(math.dist(*w.axis), 3), default=None)
        if wall is not None and not is_starred(derived) and math.dist(*wall.axis) < _LONG_M:
            continue
        line = _wall_run(wall) if wall is not None else (
            Run((), *ridges[0], 0.0, False)
            if ridges and derived.condition.kind is ConditionKind.ROOF_RIDGE else None)
        if line is not None:
            out.append(PlanDetail(view_id, ref, line))
    if band is not None:
        out += _authored(model, index, walls, band, ridges)
    return sorted(out, key=lambda f: (f.ref.sheet, f.ref.bubble))


def _authored(model: ResolvedModel, index, walls: Sequence[ResolvedWall],
              band: tuple[float, float],
              ridges: Sequence[tuple[Pt, Pt]]) -> Iterator[PlanDetail]:
    """The house's own joint details and wall sections cut through ``band``, a height range."""
    from typehaus.emit.draw.section import section_plane

    for view in model.plan.elements_of_kind("Slice"):
        if view.kind.value != "detail" or view.crop is None or view.cut_origin is None:
            continue
        (u0, z0), (u1, z1) = view.crop[0].xy_m, view.crop[1].xy_m
        if (u1 - u0 > _JOINT_M and z1 - z0 < _STRIP * (u1 - u0)
                or z1 < band[0] or z0 > band[1]
                or (ref := index.ref(view_id := detail_view_id(view))) is None):
            continue
        plane = section_plane(view)
        runs = [Run((), *line, 0.0, False) for line in ridges] + [_wall_run(w) for w in walls]
        for run in runs:
            at, lo, hi = (run.start[plane.u_index],
                          *sorted((run.start[plane.perp_index], run.end[plane.perp_index])))
            if run.along == plane.perp_index and (
                    u0 - run.half_width <= at <= u1 + run.half_width) and (
                    lo <= plane.station_m <= hi):
                share = (plane.station_m - run.start[plane.perp_index]) / (
                    run.end[plane.perp_index] - run.start[plane.perp_index])
                yield PlanDetail(view_id, ref, run, share)
                break


def _wall_run(wall: ResolvedWall) -> Run:
    return Run((), *wall.axis, wall.thickness_m / 2.0, True)


def emit_plan_details(b: SceneBuilder, details: Iterable[PlanDetail], scale: float,
                      keep_off: Iterable[Pt] = (), beside: Iterable = ()) -> None:
    """A bubble beside the line each detail is cut across, on the clearest paper within reach
    and away from lettering and ``keep_off``, points another callout is led to. ``beside``:
    linework and lettering still to be drawn."""
    nodes = [*b.build().nodes, *beside]
    led = [Point(to_in(p)) for p in keep_off]
    busy = [*led] + [Point(n.insert) for n in nodes if isinstance(n, Symbol)]
    lines = [LineString([*n.points, n.points[0]] if n.closed else n.points)
             for n in nodes if isinstance(n, Polyline) and len(n.points) > 1]
    fills = [Polygon(n.boundary) for n in nodes if isinstance(n, Hatch) and len(n.boundary) > 2]
    if not lines:
        return
    tree = STRtree([*lines, *fills])
    words = [box(*found) for n in nodes if isinstance(n, Text)
             and (found := drawn_box([n], scale)) is not None]
    west, south = min(s.bounds[0] for s in lines), min(s.bounds[1] for s in lines)
    per_pt = model_in_per_pt(scale)
    placed: list = []
    for detail in details:
        radius = bubble_radius_in(scale, detail.ref.sheet)
        best = None
        for index, (foot, at) in enumerate(_spots(detail, radius, per_pt)):
            disc = Point(at).buffer(radius + 2.0 * per_pt)
            stem = LineString([foot, at])
            clash = sum(1 for other in placed if other.intersects(disc) or other.crosses(stem))
            clash += sum(1 for p in busy if disc.distance(p) < radius)
            clash += sum(1 for word in words if word.intersects(disc))
            hits = len(tree.query(disc, predicate="intersects"))
            hits += 2 * sum(1 for p in led if disc.distance(p) < 4.0 * radius)  # room for words
            pushes = at[0] + radius < west or at[1] + radius < south  # the strings' side
            rank = (clash, hits, pushes, index)
            if best is None or rank < best[0]:
                best = (rank, at, foot, disc.union(stem))
        assert best is not None
        rank, at, foot, shape = best
        if rank[0]:
            report(_LOG, "overlap", f"detail callout {detail.ref}", "on other lettering",
                   "the %s callout has no place of its own", detail.ref, box=shape.bounds)
        placed.append(shape)
        gap = math.dist(at, foot)
        edge = tuple(a + (f - a) * radius / gap for a, f in zip(at, foot, strict=True))
        b.add(Polyline(points=(edge, foot), layer="A-ANNO-REFR", lineweight=REFERENCE))
        for node in callout_nodes(at, detail.ref.bubble, detail.ref.sheet, scale):
            b.add(node)


def _spots(detail: PlanDetail, radius: float, per_pt: float) -> Iterator[tuple[Pt, Pt]]:
    """``(foot, centre)`` in model inches: past either end of a ridge, else beside the run."""
    run = detail.run
    if not run.is_wall:
        for off in _OFFS_PT:
            for share, side in ((1.0, 1.0), (0.0, -1.0)):
                x, y = to_in(run.at(share))
                reach = (off * per_pt + radius) * side
                yield (x, y), ((x + reach, y) if run.along == 0 else (x, y + reach))
        return
    shares = _SHARES if detail.share is None else tuple(
        min(max(detail.share + slip, 0.03), 0.97) for slip in (0.0, 0.06, -0.06, 0.12, -0.12))
    for off in _OFFS_PT:
        for share in shares:
            x, y = to_in(run.at(share))
            for side in (-1.0, 1.0):
                reach = (run.half_width / 0.0254 + off * per_pt + radius) * side
                yield (x, y), ((x, y + reach) if run.along == 0 else (x + reach, y))


def plan_calls(model: ResolvedModel) -> Iterator[tuple[str, str]]:
    """``(detail view id, sheet)`` for every bubble on a foundation or framing plan."""
    from typehaus.emit.draw.foundation_views import view_at
    from typehaus.emit.draw.framing_levels import framed_levels
    from typehaus.emit.draw.framingplan import walls_below
    from typehaus.emit.draw.model_memo import memo
    from typehaus.emit.draw.roof_framing_level import roof_frame

    index = view_index(model)
    for found in foundation_details(model):
        yield found.view_id, index.cite(view_at(model, found.run.at(0.5)[1]))
    for view_id in index.refs:
        family, _, name = view_id.partition(".")
        if family == "framing":
            levels = memo(model, ("framed_levels", name), lambda n=name: framed_levels(model, n))
            for found in floor_details(model, levels, walls_below(model, levels)):
                yield found.view_id, index.cite(view_id)
        elif family == "roof_framing" and (
                frame := roof_frame(model, tuple(name.split("+")))) is not None:
            for found in roof_details(model, frame):
                yield found.view_id, index.cite(view_id)
