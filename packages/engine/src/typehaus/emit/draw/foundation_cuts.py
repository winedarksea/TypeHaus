"""Where a retaining wall section cuts the foundation plan: its line, arrows and bubble."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from typing import TYPE_CHECKING

from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw.annotate import text_extent
from typehaus.emit.draw.callouts import CALLOUT_LAYER, bubble_radius_in, callout_nodes
from typehaus.emit.draw.lineweights import CUT, REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Hatch, Polyline, Pt, SceneBuilder, Text
from typehaus.emit.draw.section_cuts import building_cuts
from typehaus.emit.draw.structural_dimensions import drawn_box
from typehaus.emit.draw.typography import TAG_PT, model_in_per_pt
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN

if TYPE_CHECKING:
    from typehaus.emit.draw.foundation_views import Part
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)
_TAIL_PT = 14.0     #: the end of the line and its turn to the arrow
_OUT_PT = (3.0, 14.0, 30.0)


def emit_wall_cuts(b: SceneBuilder, model: ResolvedModel, part: Part, scale: float) -> None:
    """Each cut made for its walls, marked as the floor plans mark theirs."""
    index, per_pt = view_index(model), model_in_per_pt(scale)
    for cut in building_cuts(model):
        ref, crop, plane = index.ref(cut.id), cut.crop, cut.plane
        if ref is None or not cut.walls or crop is None:
            continue
        along_x = plane.axis == "x"

        def on(u: float, off: float = 0.0, station=plane.station_m / M_PER_IN,
               along_x=along_x) -> Pt:
            """``u`` along the line, ``off`` the way the section looks."""
            return (u, station + off) if along_x else (station - off, u)

        low, high = sorted((crop[0][0] / M_PER_IN, crop[1][0] / M_PER_IN))
        if not part.holds(on((low + high) / 2.0)[1] * M_PER_IN):
            continue
        tail = _TAIL_PT * per_pt
        b.add(Polyline(points=(on(low), on(high)), layer=CALLOUT_LAYER, lineweight=REFERENCE,
                       linetype="PHANTOM"))
        for end, sign in ((low, -1.0), (high, 1.0)):
            b.add(Polyline(points=(on(end - sign * tail), on(end), on(end, 0.5 * tail)),
                           layer=CALLOUT_LAYER, lineweight=CUT))
            b.add(Hatch(boundary=(on(end, tail), on(end - 0.22 * tail, 0.5 * tail),
                                  on(end + 0.22 * tail, 0.5 * tail)),
                        pattern="SOLID", layer=CALLOUT_LAYER, fill="#111111"))
        radius = bubble_radius_in(scale, ref.sheet)
        found = _clearest(b, scale, [
            (end, on(end + sign * (radius + out * per_pt), back * radius), on(end))
            for out in _OUT_PT for end, sign in ((low, -1.0), (high, 1.0))
            for back in (0.0, -1.0)], radius)
        (named, at, foot), clash = found
        if clash:
            report(_LOG, "overlap", f"section mark {ref}", "on other lettering",
                   "the section %s mark has no place of its own", ref,
                   box=(at[0] - radius, at[1] - radius, at[0] + radius, at[1] + radius))
        gap = LineString([foot, at]).difference(Point(at).buffer(radius))
        if gap.length > 0.5 * per_pt:
            b.add(Polyline(points=tuple(gap.coords), layer=CALLOUT_LAYER, lineweight=REFERENCE))
        b.extend(callout_nodes(at, ref.bubble, ref.sheet, scale))
        words = f"{ref.bubble}/{ref.sheet}"
        wide, tall = (v * per_pt for v in text_extent(words, TAG_PT))
        end, sign = (high, 1.0) if named == low else (low, -1.0)
        reach = (wide if along_x else tall) / 2.0 + 3.0 * per_pt
        b.add(Text(anchor=on(end + sign * reach), content=words, height_pt=TAG_PT,
                   layer=CALLOUT_LAYER, align="center"))


Spot = tuple[float, Pt, Pt]


def _clearest(b: SceneBuilder, scale: float, spots: list[Spot],
              radius: float) -> tuple[Spot, bool]:
    """The first spot on the least linework and no lettering, and whether it still is on some."""
    shapes = list(_shapes(b, scale))
    lines, words = STRtree([s for s, text in shapes if not text]), [s for s, t in shapes if t]

    def rank(spot: Spot) -> tuple[int, int]:
        disc = Point(spot[1]).buffer(radius)
        return (sum(1 for word in words if word.intersects(disc)),
                len(lines.query(disc, predicate="intersects")))

    best = min(spots, key=rank)
    return best, rank(best)[0] > 0


def _shapes(b: SceneBuilder, scale: float) -> Iterator[tuple]:
    for node in b.build().nodes:
        if isinstance(node, Polyline) and len(node.points) > 1:
            yield LineString([*node.points, node.points[0]] if node.closed else node.points), False
        elif isinstance(node, Hatch) and len(node.boundary) > 2:
            yield Polygon(node.boundary), False
        elif isinstance(node, Text) and (found := drawn_box([node], scale)) is not None:
            yield box(*found), True
