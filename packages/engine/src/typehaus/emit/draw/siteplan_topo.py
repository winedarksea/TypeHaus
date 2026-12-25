"""C-101 topography: contours, spot elevations, and what the sheet may claim about them."""

from __future__ import annotations

import math

from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Symbol
from typehaus.emit.draw.siteplan_labels import add_point_label
from typehaus.emit.draw.typography import DIM_TEXT_PT
from typehaus.model.project import Site
from typehaus.quantities import FT_PER_M

_DRAINAGE_RADIUS_FT = 40.0
_STRUCTURE_MARK_IN = 6.0

# A contour this close to a grade spot has to agree with it within this much.
_NEAR_FT = 10.0
_AGREE_FT = 1.0


def contours_shown(site: Site) -> bool:
    """False where unsurveyed contours contradict the grade spots the design is built on."""
    if not site.contours:
        return False
    if site.parcel_basis == "survey":
        return True
    from shapely.geometry import LineString, Point

    for contour in site.contours:
        if len(contour.points) < 2:
            continue
        line = LineString([p.xy_m for p in contour.points])
        for spot in site.spot_elevations:
            apart_ft = abs(spot.elevation.meters - contour.elevation.meters) * FT_PER_M
            if (spot.kind == "grade" and apart_ft > _AGREE_FT
                    and line.distance(Point(spot.position.xy_m)) * FT_PER_M <= _NEAR_FT):
                return False
    return True


def topography_notes(site: Site) -> list[str]:
    """What the sheet's elevations are, and which survey deliverables it does not carry."""
    if site.parcel_basis == "survey":
        return []
    notes = []
    if site.spot_elevations:
        notes.append("SPOT ELEVATIONS ARE PROPOSED FINISHED GRADES, IN FEET FROM THE MAIN "
                     "FLOOR (0.0'). THEY ARE NOT SURVEY SHOTS. \"STRUCTURE EL.\" IS THE TOP OF "
                     "BUILT WORK, NOT GRADE." if any(s.kind != "grade" for s in
                                                    site.spot_elevations) else
                     "SPOT ELEVATIONS ARE PROPOSED FINISHED GRADES, IN FEET FROM THE MAIN "
                     "FLOOR (0.0'). THEY ARE NOT SURVEY SHOTS.")
    if contours_shown(site):
        notes.append("CONTOURS ARE DESIGN CONTOURS IN FEET FROM THE MAIN FLOOR, NOT "
                     "SURVEYED TOPOGRAPHY.")
    notes.append("EXISTING TOPOGRAPHY, TOP OF BLOCK ELEVATION AND TREE INVENTORY ARE SURVEY "
                 "DELIVERABLES AND ARE NOT SHOWN ON THIS SHEET.")
    return notes


def emit_contours(builder: SceneBuilder, site: Site) -> None:
    if not contours_shown(site):
        return
    for contour_index, contour in enumerate(site.contours):
        pts = [p.xy_m for p in contour.points]
        if len(pts) < 2:
            continue
        builder.add(Polyline(points=tuple(_in(p) for p in pts), layer="C-TOPO-MINR",
                             lineweight=REFERENCE, linetype="CONTINUOUS"))
        add_point_label(builder, key=f"contour-{contour_index}",
                        text=f"{contour.elevation.meters * FT_PER_M:+.1f}'",
                        target=_in(pts[0]), layer="C-TOPO-MINR", height_pt=DIM_TEXT_PT,
                        priority=20, preferred_direction=(-1.0, 0.0), leader=False,
                        avoid_obstacles=False)


def emit_spot_elevations(builder: SceneBuilder, site: Site) -> None:
    """Every spot, and a downhill arrow between grade spots; a structure's top is no slope."""
    grades = []
    for spot_index, spot in enumerate(site.spot_elevations):
        x, y = _in(spot.position.xy_m)
        elevation_ft = spot.elevation.meters * FT_PER_M
        text = f"EL. {'+' if elevation_ft >= 0 else '-'}{abs(elevation_ft):.1f}'"
        if spot.kind == "grade":
            grades.append((spot.position.xy_m, spot.elevation.meters))
            builder.add(Symbol(name="spot-elev", insert=(x, y), layer="A-SITE-ANNO"))
        else:
            d = _STRUCTURE_MARK_IN
            builder.add(Polyline(points=((x - d, y - d), (x + d, y - d), (x + d, y + d),
                                         (x - d, y + d)), closed=True, layer="A-SITE-ANNO",
                                 lineweight=LIGHT))
            text = f"STRUCTURE {text}"
        add_point_label(builder, key=f"spot-elevation-{spot_index}", text=text, target=(x, y),
                        layer="A-SITE-ANNO", height_pt=DIM_TEXT_PT, priority=65)
    radius_m = _DRAINAGE_RADIUS_FT / FT_PER_M
    for (x, y), elevation_m in grades:
        lower = [((ox, oy), math.hypot(ox - x, oy - y)) for (ox, oy), oe in grades
                 if oe < elevation_m - 1e-6 and math.hypot(ox - x, oy - y) <= radius_m]
        if not lower:
            continue
        (dx, dy), _ = min(lower, key=lambda item: item[1])
        builder.add(Polyline(points=(_in((x, y)), _in((dx, dy))), layer="C-TOPO-ARRW",
                             lineweight=LIGHT))
        builder.add(Symbol(name="span-arrow", insert=_in(((x + dx) / 2, (y + dy) / 2)),
                           rotation=math.degrees(math.atan2(dy - y, dx - x)), scale=12.0,
                           layer="C-TOPO-ARRW"))
