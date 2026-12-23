"""What an elevation letters about its roofs and footings: slope, ridge and bearing depth."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from shapely.affinity import scale
from shapely.geometry import MultiPoint, Point
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.elevation_project import ElevationView, VisiblePiece
from typehaus.emit.draw.key_marks import pitch_marks, slope_words
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import SceneBuilder, Text
from typehaus.emit.draw.section_place import ClearPaper
from typehaus.emit.draw.typography import TAG_PT
from typehaus.emit.draw.view_titles import building_words, roof_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof

#: A roof's edge trim and overhang stand this far off its planes.
_REACH_M = 0.7
_UNDER_M = 0.05
_LOG = logging.getLogger(__name__)
_MIN_FOOTING_IN = 36.0   #: a shorter run of footing takes no label


def roofs_shown(model: ResolvedModel, view: ElevationView,
                pieces: Sequence[VisiblePiece]) -> dict[str, BaseGeometry]:
    """The roofs this facade shows, by uid, as their planes project: model inches.

    A gable seen on its end shows its rake, not its planes, so what is asked is whether the
    first thing seen just under the roof's own line stands within the roof's depth.
    """
    out = {}
    for roof in model.roofs:
        points, depths = _corners(roof, view)
        if len(points) < 3:
            continue
        shape = MultiPoint(points).convex_hull
        u0, _z0, u1, _z1 = shape.bounds
        for share in (0.28, 0.5, 0.72):
            u = u0 + share * (u1 - u0)
            top = max((z for z in (_top_at(shape, u),) if z is not None), default=None)
            if top is None:
                continue
            probe = Point(u, top - _UNDER_M)
            seen = next((p for p in pieces if p.geometry.intersects(probe)), None)
            if seen is not None and (min(depths) - _REACH_M <= seen.candidate.near_depth
                                     <= max(depths) + _REACH_M):
                out[roof.uid] = MultiPoint([(u_ / M_PER_IN, z / M_PER_IN)
                                            for u_, z in points]).convex_hull
                break
    return out


def _corners(roof: ResolvedRoof, view: ElevationView) -> tuple[list, list[float]]:
    points, depths = [], []
    for plane in roof.planes:
        a, b, c = plane.equation
        for x, y in plane.outline:
            points.append((view.u_of(x, y), a * x + b * y + c))
            depths.append(view.depth_of(x, y))
    return points, depths


def _top_at(shape: BaseGeometry, u: float) -> float | None:
    from shapely.geometry import LineString

    chord = shape.intersection(LineString([(u, -1e4), (u, 1e4)]))
    return None if chord.is_empty else chord.bounds[3]


def emit_slopes(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, axis: str,
                roofs: dict[str, BaseGeometry], busy: BaseGeometry) -> None:
    """The slope triangle on a gable, and the slope in words on a roof seen face-on."""
    for roof in pitch_marks(b, paper, model, axis, roofs):
        _slope_beside(b, paper, f"{roof_name(model, roof.tag)} {slope_words(model, roof)}".upper(),
                      roofs[roof.uid], busy)
    for roof in model.roofs:
        pitch = getattr(model.plan.by_tag(roof.tag), "pitch", None)
        if roof.uid not in roofs or pitch is None or roof.ridge_direction != axis:
            continue
        text = slope_words(model, roof)
        u0, z0, u1, z1 = roofs[roof.uid].bounds
        for up in (0.5, 0.3, 0.7):
            for share in (0.5, 0.35, 0.65, 0.2, 0.8):
                at = (u0 + share * (u1 - u0), z0 + up * (z1 - z0))
                spot = paper.text_box(at, text, TAG_PT)
                if paper.free(spot, over_drawing=True) and not spot.intersects(busy):
                    b.add(Text(anchor=at, content=text, height=TAG_PT * paper.per_pt,
                               height_pt=TAG_PT, align="center", layer="A-ANNO-TEXT"))
                    paper.take(spot)
                    break
            else:
                continue
            break
        else:
            report(_LOG, "lost", text, "no clear paper", "no clear paper for %r", text)


def _slope_beside(b: SceneBuilder, paper: ClearPaper, text: str, roof: BaseGeometry,
                  busy: BaseGeometry) -> None:
    """The slope in words beside a small gable, where the triangle does not fit over it."""
    u0, z0, u1, z1 = roof.bounds
    out = paper.text_size(text, TAG_PT)[0] / 2.0 + paper.inches(0.12)
    for up in (0.5, 0.8, 0.2, 1.0, 0.0):
        for u in (u1 + out, u0 - out):
            at = (u, z0 + up * (z1 - z0))
            spot = paper.text_box(at, text, TAG_PT)
            if paper.free(spot, over_drawing=True) and not spot.intersects(busy):
                b.add(Text(anchor=at, content=text, height=TAG_PT * paper.per_pt,
                           height_pt=TAG_PT, align="center", layer="A-ANNO-TEXT"))
                paper.take(spot)
                return
    report(_LOG, "lost", text, "no clear paper", "no clear paper for %r", text)


def emit_footing_labels(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel,
                        hidden: Sequence, grade_z: float) -> None:
    """Where each building's lowest footing bears, and how deep that is."""
    owners = {found.building for found in hidden if found.kind == "footing"}
    reach: dict[tuple[str | None, float], tuple[float, float]] = {}
    for found in hidden:
        if found.kind != "footing":
            continue
        for part in getattr(found.shape, "geoms", (found.shape,)):
            u0, z0, u1, _z1 = (v / M_PER_IN for v in part.bounds)
            key = (found.building, round(z0, 2))
            old = reach.get(key, (u0, u1))
            reach[key] = (min(old[0], u0), max(old[1], u1))
    reach = {key: (u0, u1) for key, (u0, u1) in reach.items() if u1 - u0 >= _MIN_FOOTING_IN}
    lowest = {who: min(z for w, z in reach if w == who) for who, _ in reach}
    line = TAG_PT * paper.per_pt
    for (who, z0), (u0, u1) in sorted(reach.items(), key=lambda kv: kv[0][1]):
        if z0 != lowest[who]:
            continue
        whose = ("Bottom of footing" if len(owners) == 1
                 else f"{building_words(model, who)} footing bottom")
        text = (f"{whose} {feet_inches_signed(z0 * M_PER_IN)}, "
                f"{feet_inches_signed(grade_z - z0 * M_PER_IN)} below grade")
        for down, share in ((d, s) for d in (1.1, 1.4, 1.7, 2.6, 4.0)
                            for s in (0.5, 0.45, 0.4, 0.55, 0.6, 0.3, 0.7, 0.2, 0.8)):
            at = (u0 + share * (u1 - u0), z0 - down * line)
            # text_size allows for capitals; these are lower case.
            spot = scale(paper.text_box(at, text, TAG_PT, pad_pt=3.5), 0.87, 1.0)
            if paper.free(spot):
                b.add(Text(anchor=at, content=text, height=line, height_pt=TAG_PT,
                           align="center", layer="A-ANNO-DIMS"))
                paper.take(spot)
                break
        else:
            report(_LOG, "lost", text, "no clear paper", "no clear paper for %r", text,
                   dimension_kind="foundation")
