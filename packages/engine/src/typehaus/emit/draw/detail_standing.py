"""What a detail tall enough to stand in gets when it has a sheet to itself: broken edges,
plain wall taken out so it prints larger, levels and room names.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.detail_dims import text_box
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.scene import (
    ArchDimension,
    Frame,
    Hatch,
    IRNode,
    Leader,
    Polyline,
    Scene,
    SceneBuilder,
)
from typehaus.emit.draw.section_beyond import BEYOND_LAYER
from typehaus.emit.draw.section_breaks import Shortened, crop_breaks, shortened
from typehaus.emit.draw.section_levels import FLOOR_WORDS, Rung, rungs_met
from typehaus.emit.draw.section_place import ClearPaper, broken_round
from typehaus.emit.draw.section_poche import Cut
from typehaus.emit.draw.sheet_frame import current_paper, view_scale
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.sheet_style import LABEL, text_width
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_caption import CAPTION_IN
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

TALL_SCALE = 1.0         #: plenty for a wall section: plain wall is broken out to reach it
LEVELS_IN = 2.6          #: the levels past the right column, paper
_SIDES_IN = 4.4          #: the two label columns and the dimensions
_UNDER_IN = 0.9          #: the dimensions under a footing
_PLAIN_IN = 36.0         #: a wall layer longer than this can be broken
_CELL_CLEAR_IN = 6.0   #: plain wall kept each side of a cell's break
_INDOORS_IN = 36.0       #: more drawn than this past the ground is the inside
_CELL_AIR_IN = 0.15      #: paper over and under a cell's drawing


@dataclass
class Standing:
    """The drawing's parts as they stand on the sheet, heights mapped by ``at_z``."""

    drawn: Sequence[IRNode]
    dimensions: list[IRNode]
    callouts: list[Callout]
    solid: BaseGeometry
    earth: BaseGeometry
    crop: tuple
    frame: Frame
    levels: list[Rung]
    ladder: bool = True   #: the levels stand in a column of their own; else floors are labels
    at_z: Callable[[float], float] = float


def stand(model: ResolvedModel, plane: CutPlane, crop, frame: Frame, notes: bool, cut: Cut, *,
          drawn, dimensions, callouts, pieces, most: float | None = None) -> Standing:
    """``pieces`` are the cut's own nodes, read for where the plain wall is; ``most`` is the
    largest scale the house allows."""
    out = Standing(drawn, dimensions, [*callouts, *_exposed(cut)], cut.solid, cut.earth, crop,
                   frame, rungs_met(model, plane, cut, crop))
    _outdoors(out)
    larger = _shortened(pieces, cut, crop, frame, notes, min(most or TALL_SCALE, TALL_SCALE))
    if larger is None:
        breaks = crop_breaks(model, plane, cut, crop, 12.0 / frame.scale)
    else:
        short, out.frame = larger
        per = 12.0 / out.frame.scale
        out.at_z = short.z
        out.drawn = short.nodes(n for n in drawn if getattr(n, "layer", "") != BEYOND_LAYER
                                or not _crosses(n, short.bands))
        breaks = short.nodes(crop_breaks(model, plane, cut, crop, per, view_beyond=False))
        breaks += short.marks(short.shape(union_all([cut.solid, cut.earth])), per)
        out.dimensions = short.nodes(dimensions)
        out.callouts = [short.callout(c) for c in out.callouts]
        out.solid, out.earth = short.shape(cut.solid), short.shape(cut.earth)
        out.levels = [replace(rung, z_in=short.z(rung.z_in)) for rung in out.levels]
        out.crop = tuple((u, short.z(z / M_PER_IN) * M_PER_IN) for u, z in crop)
    out.drawn = (*out.drawn, *breaks)
    out.ladder = _ladder_fits(crop, out.frame, notes)
    if not out.ladder:   # each floor is a label instead
        out.levels = [r for r in out.levels if r.lines[-1].startswith(FLOOR_WORDS)]
        out.callouts += [Callout(text=f"{r.lines[0].capitalize()}: {r.lines[-1].lower()}",
                                 at=(out.solid.bounds[2], r.z_in), side=1, label=True)
                         for r in out.levels]
    return out


def _outdoors(out: Standing) -> None:
    """A grade line left of the building is named at the ground: its level line would run
    through the rooms to reach the ladder."""
    for rung in [r for r in out.levels if r.grade and r.met_u is not None
                 and r.met_u < out.solid.bounds[2] - _INDOORS_IN]:
        out.levels.remove(rung)
        out.callouts.append(Callout(text=rung.lines[0].capitalize(), at=(rung.met_u, rung.z_in),
                                    side=-1, label=True))


def fit_cell(pieces, cut: Cut | None, crop, frame: Frame, most: float,
             beside_in: float) -> tuple[Shortened | None, Frame]:
    """The largest scale up to ``most`` a cell holds with ``beside_in`` of paper beside the
    drawing, plain wall, glass or door broken out where that is what it takes."""
    if view_scale() is not None or cut is None:
        return None, frame
    (u0, z0), (u1, z1) = (tuple(v / M_PER_IN for v in corner) for corner in crop)
    _x, _y, wide, tall = frame.viewport
    heights = _heights(pieces, cut)
    for scale, label in ARCH_SCALES:
        per = 12.0 / scale
        if scale > most or (u1 - u0) / per + beside_in > wide:
            continue
        if scale <= frame.scale and (z1 - z0) / per <= tall:
            break
        surplus = (z1 - z0) - (tall - _CELL_AIR_IN) * per
        short = shortened(heights, (z0, z1), surplus, per, _CELL_CLEAR_IN) \
            if surplus > 0.0 else None
        if surplus <= 0.0 or short is not None:
            return short, frame.model_copy(update={"scale": scale, "scale_label": label})
    return None, frame


def _heights(pieces, cut: Cut) -> list[tuple[float, float]]:
    return [span for n in pieces if isinstance(n, Polyline) and n.closed
            and (n.uid or "opening-unit" in (n.tag or "")) for span in _stands(n)] + [
        (z, z) for run in cut.ground for _u, z in run]


def _exposed(cut) -> list[Callout]:
    if not cut.exposed:
        return []
    ring = max(cut.exposed, key=lambda r: r.area)
    return [Callout(text="Exposed ducts" if len(cut.exposed) > 1 else "Exposed duct",
                    at=(ring.centroid.x, ring.centroid.y))]


def _ladder_fits(crop, frame: Frame, notes: bool) -> bool:
    """Whether the paper is this drawing's own and wide enough for its levels too."""
    if view_scale() is not None:
        return False
    wide = abs(crop[1][0] - crop[0][0]) / M_PER_IN / 12.0 * frame.scale
    return wide + _SIDES_IN + LEVELS_IN <= viewport_box(current_paper(), notes_panel=notes)[2]


def named_rooms(scene: Scene, model: ResolvedModel, plane, cut, crop, at_z) -> Scene:
    """Room names where the finished drawing leaves them clear paper."""
    from typehaus.emit.draw.section_annotate import (
        dimension_box,
        drawn_shapes,
        faint_shapes,
        room_names,
    )

    per = 12.0 / scene.frame.scale
    mapped = replace(cut, solid=Polygon(), earth=Polygon(), by_uid={})
    fills = [Polygon(n.boundary).buffer(0) for n in scene.nodes if isinstance(n, Hatch)]
    floors = [box(u0, at_z(z0) - 1.0, u1, at_z(z1)) for floor in model.floors
              if floor.uid in cut.by_uid for u0, z0, u1, z1 in (cut.by_uid[floor.uid].bounds,)]
    paper = ClearPaper(scene.frame.scale,
                       [*drawn_shapes(model, mapped, scene.nodes), *fills, *floors],
                       faint_shapes(scene.nodes))
    paper.take(lettering(scene.nodes, per))
    for node in scene.nodes:
        if isinstance(node, Leader):
            paper.take_line(LineString([node.at, node.to]).buffer(0.05 * per))
        elif isinstance(node, ArchDimension):
            paper.take(dimension_box(paper, node))
    names = SceneBuilder(name="rooms", units="in")
    roofs = [cut.by_uid[r.uid] for r in model.roofs if r.uid in cut.by_uid]
    room_names(names, paper, model, plane, crop, union_all(roofs), at_z, beside=False)
    nodes = broken_round(scene.nodes, BEYOND_LAYER, paper.labels())
    return scene.model_copy(update={"nodes": (*nodes, *names.build().nodes)})


def _crosses(node: IRNode, bands) -> bool:
    """A line beyond that a break would shorten and that is not simply plumb."""
    us, zs = zip(*node.points, strict=True)
    return max(us) - min(us) > 0.1 and any(min(zs) < high and max(zs) > low
                                           for low, high in bands)


def _shortened(nodes, cut, crop, frame: Frame, notes: bool, most: float,
               ) -> tuple[Shortened, Frame] | None:
    """A wall section too tall for a larger scale, with plain wall broken out so it fits."""
    if view_scale() is not None or frame.scale >= most:
        return None
    (u0, z0), (u1, z1) = (tuple(v / M_PER_IN for v in corner) for corner in crop)
    room = viewport_box(current_paper(), notes_panel=notes)
    heights = _heights([n for n in nodes if getattr(n, "uid", None)], cut)
    for scale, label in ARCH_SCALES:
        per = 12.0 / scale
        if not frame.scale < scale <= most or (u1 - u0) / per + _SIDES_IN > room[2]:
            continue
        surplus = (z1 - z0) - (room[3] - CAPTION_IN - _UNDER_IN) * per
        if surplus > 0.0 and (found := shortened(heights, (z0, z1), surplus, per)) is not None:
            return found, frame.model_copy(update={"scale": scale, "scale_label": label})
    return None


def _stands(node: Polyline) -> list[tuple[float, float]]:
    """The heights an outline takes up: its two ends if it is plain wall, else all of it."""
    shape = Polygon(node.points)
    u0, low, u1, high = shape.bounds
    plumb = high - low > _PLAIN_IN and shape.area > 0.98 * (u1 - u0) * (high - low)
    return [(low, low), (high, high)] if plumb else [(low, high)]


def lettering(nodes, per: float) -> BaseGeometry:
    """The paper the labels and dimension strings take."""
    scale = 12.0 / per
    boxes = [box(*text_box(node if node.text else node.model_copy(
                 update={"text": feet_inches_8th(math.dist(node.p0, node.p1))}),
                 node.offset, node.text_along, scale))
             for node in nodes if isinstance(node, ArchDimension)]
    for node in nodes:
        if isinstance(node, Leader) and node.text:
            lines = node.text.split("\n")
            wide = max(text_width(line, LABEL) for line in lines) * per
            side = 1.0 if node.at[0] > node.to[0] else -1.0
            half = 0.09 * len(lines) * per
            far = node.at[0] + side * wide
            boxes.append(box(min(node.at[0], far), node.at[1] - half,
                             max(node.at[0], far), node.at[1] + half))
    return union_all(boxes)
