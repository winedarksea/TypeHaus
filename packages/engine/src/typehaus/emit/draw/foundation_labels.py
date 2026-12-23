"""Where S-100's callouts go: candidates beside what each names, for the layout solver.

Everything is worked out at the scale the plan prints at, so an offset is a paper distance.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.annotation_layout import AnnotationRequest, Candidate
from typehaus.emit.draw.callouts import (
    bubble_radius_in,
    callout_nodes,
    detail_view_id,
    is_starred,
)
from typehaus.emit.draw.foundation_geometry import Pt, Run
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import TAG_PT, model_in_per_pt
from typehaus.emit.draw.view_index import ViewRef, view_index
from typehaus.model.enums import ConditionKind
from typehaus.resolve.model import ResolvedModel

LAYER = "A-ANNO-TEXT"
Bounds = tuple[float, float, float, float]
_STATIONS = (0.5, 0.3, 0.7, 0.1, 0.9)
_STANDOFFS_PT = (13.0, 22.0, 34.0, 50.0, 70.0, 100.0)
LANE_PT = 34.0  #: how far past the drawing a callout may reach before the dimensions start


@dataclass(frozen=True)
class Label:
    """A callout: its words, the point it names, and where it may stand (model inches)."""

    key: str
    text: str
    target: Pt
    spots: tuple[Candidate, ...]
    priority: int = 0


def add_label(b: SceneBuilder, label: Label) -> None:
    uid = f"layout-label:{label.key}"
    first = label.spots[0]
    b.add(Text(anchor=first.at, content=label.text, height_pt=TAG_PT, layer=LAYER,
               align=first.align, uid=uid))
    b.add_annotation_request(AnnotationRequest(
        key=label.key, text=label.text, target=label.target, candidates=label.spots,
        height_pt=TAG_PT, priority=label.priority, layer=LAYER, uid=uid,
        clear_leaders=True, side_column=False))


def run_label(run: Run, index: int, scale: float, within: Bounds) -> Label:
    """``FW2 / F1 / B1`` off either side of a run, leadered to the wall it names."""
    per_pt = model_in_per_pt(scale)
    text = " / ".join(run.parts)
    target = to_in(run.at(0.5))
    spots = []
    half = run.half_width / 0.0254
    normal = (0.0, 1.0) if run.along == 0 else (1.0, 0.0)
    for off in _STANDOFFS_PT:
        for share in _STATIONS:
            base = to_in(run.at(share))
            for side in (1.0, -1.0):
                reach = half + off * per_pt
                # The shoulder leans along the run, so a leader never reads as a wall line.
                for lean in (8.0, -8.0, 30.0, -30.0):
                    slip = lean * per_pt * (1.0 if share <= 0.5 else -1.0)
                    at = (base[0] + normal[0] * side * reach + (slip if run.along == 0 else 0.0),
                          base[1] + normal[1] * side * reach + (slip if run.along == 1 else 0.0))
                    spots.append((base, Candidate(at, "left" if at[0] >= target[0] else "right",
                                                  leader=True)))
    return _aimed(f"foundation:run-{index:02d}", text, target, spots, scale, within, 50)


def _aimed(key: str, text: str, target: Pt, spots: list[tuple[Pt, Candidate]], scale: float,
           within: Bounds, priority: int) -> Label:
    """Keep the spots whose lettering stays over the drawing or in the lane beside it."""
    per_pt = model_in_per_pt(scale)
    width, height = (v * per_pt for v in text_extent(text, TAG_PT))
    lane = LANE_PT * per_pt
    kept = []
    for _base, spot in spots:
        x0 = spot.at[0] - (width if spot.align == "right" else
                           width / 2 if spot.align == "center" else 0.0)
        if (x0 >= within[0] - lane and spot.at[1] - height / 2 >= within[1] - lane
                and x0 + width <= within[2] + 2.5 * lane and spot.at[1] <= within[3] + lane):
            kept.append(spot)
    return Label(key, text, target, tuple(kept) or tuple(s for _b, s in spots), priority)


def point_label(key: str, text: str, at: Pt, clear_m: float, scale: float, within: Bounds,
                priority: int = 60, angles: Iterable[int] = range(0, 360, 15),
                bare: bool = False, first: int = 30) -> Label:
    """``text`` round a point feature ``clear_m`` in half-size, stepping outward; ``bare``
    needs no leader where it stands right beside the point."""
    per_pt = model_in_per_pt(scale)
    x, y = to_in(at)
    spots = []
    for off in (6.0, *_STANDOFFS_PT):
        for angle in sorted(angles, key=lambda a: (min(abs(a - first), abs(a - 360 - first)), a)):
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            reach = clear_m / 0.0254 + off * per_pt
            to = (x + c * reach, y + s * reach)
            if bare and off == 6.0:
                spots.append(((x, y), Candidate(to, "center" if abs(c) < 0.1 else
                                                "left" if c > 0 else "right")))
                continue
            if abs(c) < 0.1:  # a plumb leader would run down the words' own edge
                to = (to[0] + (10.0 * per_pt if s > 0 else -10.0 * per_pt), to[1])
            spots.append(((x, y), Candidate(to, "left" if to[0] >= x else "right", leader=True)))
    return _aimed(key, text, (x, y), spots, scale, within, priority)


def area_label(key: str, long: str, short: str, shape: Polygon, scale: float,
               within: Bounds, taken: Iterable[Polygon] = ()) -> Label:
    """The long words inside ``shape`` where they fit, else the mark alone, inside or led to."""
    per_pt = model_in_per_pt(scale)
    x0, y0, x1, y1 = (v / 0.0254 for v in shape.bounds)
    ring = Polygon([to_in(p) for p in shape.exterior.coords],
                   [[to_in(p) for p in hole.coords] for hole in shape.interiors])
    blocked = [Polygon([to_in(p) for p in t.exterior.coords]) for t in taken]
    middle = ring.representative_point()
    for text in (long, short):
        width, height = (v * per_pt for v in text_extent(text, TAG_PT))
        spots = []
        for i in range(1, 12):
            for j in range(1, 12):
                at = (x0 + (x1 - x0) * i / 12, y0 + (y1 - y0) * j / 12)
                cell = box(at[0] - width / 2, at[1] - height / 2,
                           at[0] + width / 2, at[1] + height / 2)
                if ring.contains(cell) and not any(
                        text == long and cell.intersects(b) for b in blocked):
                    off = math.dist(at, ((x0 + x1) / 2, (y0 + y1) / 2))
                    spots.append((off, Candidate(at, "center")))
        if spots:
            spots.sort(key=lambda item: item[0])
            centre = spots[0][1].at
            inside = tuple(s for _d, s in spots)
            if text == short:  # or led to, where a line runs through every place inside
                inside += point_label(key, short, (middle.x * 0.0254, middle.y * 0.0254), 0.0,
                                      scale, within).spots
            return Label(key, text, centre, inside, 80 if text == long else 78)
    return point_label(key, short, (middle.x * 0.0254, middle.y * 0.0254), 0.0, scale, within)


def foundation_detail_refs(model: ResolvedModel) -> list[tuple[str, ViewRef, tuple[str, ...]]]:
    """``(view id, reference, tags cut)`` for each leading foundation detail this set prints."""
    from typehaus.emit.draw.details import derive_detail_slices

    index = view_index(model)
    found = [(view_id, ref, tuple(derived.condition.element_tags))
             for derived in derive_detail_slices(model)
             if derived.condition.kind is ConditionKind.WALL_FOUNDATION and is_starred(derived)
             and (ref := index.ref(view_id := detail_view_id(derived))) is not None]
    return sorted(found, key=lambda f: (f[1].sheet, f[1].bubble))


def cut_wall(model: ResolvedModel, tags: Iterable[str]):
    """The foundation wall a detail's bubble stands beside."""
    return next((w for tag in tags if (w := model.wall(tag)) is not None and w.is_foundation),
                None)


def emit_detail_refs(b: SceneBuilder, model: ResolvedModel, scale: float,
                     window: tuple[float, float], keep_off: Iterable[Pt] = ()) -> None:
    """A detail bubble beside the wall it cuts, on the clearest paper within reach and away
    from ``keep_off``, points another callout is led to."""
    busy = [Point(to_in(p)) for p in keep_off]
    lines = [LineString([*n.points, n.points[0]] if n.closed else n.points)
             for n in b.build().nodes if isinstance(n, Polyline) and len(n.points) > 1]
    tree = STRtree(lines)
    radius = bubble_radius_in(scale)
    per_pt = model_in_per_pt(scale)
    placed: list[Polygon] = []
    for _view_id, ref, tags in foundation_detail_refs(model):
        wall = cut_wall(model, tags)
        if wall is None:
            continue
        run = Run((), *wall.axis, wall.thickness_m / 2.0, True)
        if not window[0] <= run.at(0.5)[1] < window[1]:
            continue
        best = None
        for index, (share, side, off) in enumerate(
                (share, side, off) for off in (10.0, 20.0, 32.0, 46.0)
                for share in (0.72, 0.28, 0.5, 0.86, 0.14) for side in (-1.0, 1.0)):
            x, y = to_in(run.at(share))
            reach = (run.half_width / 0.0254 + off * per_pt + radius) * side
            at = (x, y + reach) if run.along == 0 else (x + reach, y)
            disc = box(at[0] - radius, at[1] - radius, at[0] + radius, at[1] + radius)
            hits = len(tree.query(disc, predicate="intersects"))
            clash = sum(1 for other in placed if other.intersects(disc.buffer(2 * per_pt)))
            clash += sum(1 for p in busy if disc.distance(p) < 1.5 * radius)
            rank = (clash, hits, index)
            if best is None or rank < best[0]:
                best = (rank, at, (x, y), disc)
        assert best is not None
        _rank, at, foot, disc = best
        placed.append(disc)
        gap = math.dist(at, foot)
        edge = tuple(a + (f - a) * radius / gap for a, f in zip(at, foot, strict=True))
        b.add(Polyline(points=(edge, foot), layer="A-ANNO-REFR", lineweight=REFERENCE))
        for node in callout_nodes(at, ref.bubble, ref.sheet, scale):
            b.add(node)
