"""The parcel, four façades and a representative cut through the envelope."""

from __future__ import annotations

from typing import Any

from shapely.geometry import Polygon

from typehaus.emit.draw.cover_elevation import draw_elevation, street_facing
from typehaus.emit.draw.elevation import display_facing, keys_by_display
from typehaus.emit.draw.elevation_annotate import feet_inches_signed, merged_levels
from typehaus.emit.draw.floor_sheet.canvas import NOTE, Canvas
from typehaus.emit.draw.lineweights import CUT, LIGHT
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.schedules.cover_data import building_rows, survey_status
from typehaus.emit.draw.section import build_section
from typehaus.emit.draw.section_cuts import CROSS, building_cuts
from typehaus.emit.draw.section_keys import Key, section_keys
from typehaus.emit.draw.section_place import ClearPaper
from typehaus.emit.draw.section_poche import Cut, present
from typehaus.emit.draw.sheet_furniture import _draw_north_arrow
from typehaus.emit.draw.sheet_style import BODY, BODY_HEAD, CAPTION, wrap_text
from typehaus.emit.draw.site_metrics import (
    OPEN_ROOF,
    buildings,
    lot_area_ft2,
    lot_line_dimensions,
)
from typehaus.emit.draw.siteplan_dims import beside
from typehaus.emit.draw.siteplan_facts import DRIVE, unnamed
from typehaus.emit.draw.siteplan_frame import ring_in, shape_in
from typehaus.emit.draw.siteplan_ground import BUILDING, LOT, draw_shape, planting
from typehaus.emit.draw.siteplan_sheet import _outworks, _paving
from typehaus.emit.draw.summary.floors import display_room
from typehaus.emit.draw.summary.page import (
    ACCENT,
    BOTTOM,
    GRAY,
    LEFT,
    LETTER,
    RIGHT,
    TOP,
    Box,
    drawing,
    fit,
    marker,
    rule,
    small_pens,
    text,
)
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

_SECTION = (LEFT, 1.25, 6.25, TOP)
_KEY = 6.5
_HOUSE = "#cadcd8"
_PAIR_WIDTH = 4.94


def _face(fig: Any, model: ResolvedModel, facing: str, box: Box) -> None:
    if draw_elevation(fig, model, facing, box) is None:
        raise ValueError(f"No {facing} elevation to draw")
    small_pens(fig.axes[-1])


def _site_data(ax: Any, model: ResolvedModel, left: float, floors: dict[str, float],
               footprint: float) -> None:
    details = {r.label: r.value for r in building_rows(model)}
    lot = lot_area_ft2(model.plan.project.site)
    garage = sum(r.area_m2 for r in model.rooms if r.occupancy == "garage") / M_PER_FT**2
    rows = [("Bedrooms", details.get("Bedrooms")),
            ("Ridge above grade", details.get("Height", "").split(",")[0]),
            ("Garage inside", f"{garage:,.0f} sq ft" if garage else None),
            ("Lot area", f"{lot:,.0f} sq ft" if lot else None),
            ("Building coverage", f"{footprint / lot:.1%}" if lot and footprint else None)]
    right = (left + RIGHT) / 2 - 0.17
    text(ax, left, 3.12, "HOUSE AND LOT", BODY_HEAD, color=ACCENT)
    text(ax, right + 0.34, 3.12, "PAGE  /  HEATED AREA", BODY_HEAD, color=ACCENT)
    text(ax, RIGHT, 3.12, "SQ FT", BODY_HEAD, color=ACCENT, align="right")
    y = 2.94
    for label, value in rows:
        if value:
            rule(ax, left, right, y)
            text(ax, left, y - 0.19, label, BODY)
            text(ax, right, y - 0.19, value, BODY_HEAD, align="right")
            y -= 0.38
    y = 2.94
    for n, (tag, area) in enumerate(floors.items(), 2):
        rule(ax, right + 0.34, RIGHT, y)
        text(ax, right + 0.34, y - 0.19, f"{n:02}", BODY_HEAD, color=ACCENT)
        text(ax, right + 0.65, y - 0.19, storey_name(tag), BODY)
        text(ax, RIGHT, y - 0.19, f"{area:,.0f}", BODY, align="right")
        y -= 0.38
    rule(ax, right + 0.34, RIGHT, y, ACCENT)
    text(ax, right + 0.34, y - 0.20, "Heated total", BODY_HEAD)
    text(ax, RIGHT, y - 0.20, f"{sum(floors.values()):,.0f}", align="right")


def site_page(fig: Any, ax: Any, model: ResolvedModel, floors: dict[str, float]) -> None:
    site = model.plan.project.site
    built = buildings(model)
    c = Canvas(1 / 20)
    parcel = ring_in([p.xy_m for p in site.parcel]) if len(site.parcel) >= 3 else None
    if parcel is not None:
        draw_shape(c, parcel, LOT, CUT, linetype="PHANTOM")
    gardens = planting(c, model)
    covered = union_all([Polygon(), *(shape_in(b.footprint) for b in built
                                     if b.label != OPEN_ROOF)])
    paving = _paving(c, model, site, covered)
    yards = _outworks(c, model, covered)
    for building in built:
        open_roof = building.label == OPEN_ROOF
        draw_shape(c, shape_in(building.footprint), BUILDING, LIGHT if open_roof else CUT,
                   None if open_roof else _HOUSE, "DASHED" if open_roof else "CONTINUOUS")
    narrow = parcel is not None and parcel.bounds[2] - parcel.bounds[0] < 0.5 * (
        parcel.bounds[3] - parcel.bounds[1])
    x = 3.84 if narrow else 5.89
    box = (LEFT + 0.19, 1.35, x - 0.34, 6.88)
    if parcel is not None:
        _, _, per = fit(Scene(name="Site", nodes=tuple(c.finished())), box)
        edge_labels = Canvas(12 / per)
        points = [p.xy_m for p in site.parcel]
        outside = -0.18 if Polygon(points).exterior.is_ccw else 0.18
        streets = {s.edge: "STREET" if unnamed(s.name) else s.name.upper() for s in site.streets}
        for i, length, _ in lot_line_dimensions(site):
            label = f"{length:g} ft"
            if i in streets:
                label = f"{streets[i]} / {label}"
            if edge_labels.size(label, NOTE)[0] < length * 12:
                beside(edge_labels, points[i], points[(i + 1) % len(points)], label,
                       outside, NOTE, LOT)
        nodes = (*c.finished(), *edge_labels.finished())
    else:
        nodes = tuple(c.finished())
    plan = drawing(fig, Scene(name="Site plan", nodes=nodes), box)
    _draw_north_arrow(fig, model, (9.8, 7.22, 0.79, 0.79), LETTER)
    for building in built:
        if building.label == OPEN_ROOF:
            continue
        point = shape_in(building.footprint).representative_point()
        label = building.label.replace(" AND ATTACHED ", "\n+ ATTACHED ").replace("DETACHED ", "")
        text(plan, point.x, point.y, label, BODY_HEAD, align="center")
    for garden, _ in gardens:
        gx, gy = garden.centroid.coords[0]
        tall = garden.bounds[3] - garden.bounds[1] > 2 * (garden.bounds[2] - garden.bounds[0])
        text(plan, gx, gy, "Rain garden" if tall else "Rain\ngarden", BODY,
             align="center", color=ACCENT, rotation=90 if tall else 0,
             bbox=dict(facecolor="#f2f8ee", edgecolor="none", pad=0.5))
    for word, surface in paving:
        if word == DRIVE:
            point = surface.representative_point()
            text(plan, point.x, point.y, "Drive", BODY, align="center", color=GRAY)
    decks = [shape for shape, words in yards if words == "DECK"]
    for shape, words in yards:
        if isinstance(words, list) and words[0] == "SUNKEN COURT":
            centre = shape.difference(union_all(decks)).representative_point()
            text(plan, centre.x, centre.y, "Sunken\ncourt", BODY, align="center", color=GRAY)
    face = street_facing(model)
    front = face or keys_by_display(model)["north"]
    faces = [front]
    if narrow:
        faces.append({"north": "south", "south": "north", "east": "west", "west": "east"}[front])
    width = (RIGHT - x + 0.25) / len(faces)
    for i, key in enumerate(faces):
        start = x + i * width
        _face(fig, model, key, (start, 3.85, start + width - 0.25, TOP))
        title = display_facing(model, key).title() + " elevation"
        text(ax, start, 3.61, title + ("   /   Street side" if key == face else ""), color=ACCENT)
    _site_data(ax, model, x, floors, sum(b.area_ft2 for b in built))
    text(ax, (box[0] + box[2]) / 2, 0.98, survey_status(model)[0], BODY_HEAD,
         align="center", color=GRAY)


def elevations_page(fig: Any, ax: Any, model: ResolvedModel) -> None:
    levels = [(label.removesuffix(" FLOOR"), level.z_m) for level in merged_levels(model)
              for label in level.labels if label in ("GRADE", "RIDGE") or
              (label.endswith(" FLOOR") and level.z_m >= 0)]
    for i, (name, z) in enumerate(levels):
        x = RIGHT - (len(levels) - 1 - i) * 1.26
        text(ax, x, 7.98, name, BODY_HEAD, align="right", color=ACCENT)
        text(ax, x, 7.61, feet_inches_signed(z), BODY_HEAD, align="right", fontsize=11)
    front = street_facing(model)
    faces = list(keys_by_display(model).values())
    if front:
        faces = [front, *[key for key in faces if key != front]]
    for i, key in enumerate(faces):
        left = LEFT if i % 2 == 0 else RIGHT - _PAIR_WIDTH
        y = 4.22 if i < 2 else 1.00
        _face(fig, model, key, (left, y + 0.24, left + _PAIR_WIDTH, y + 2.89))
        label = display_facing(model, key).title()
        text(ax, left, y, label + ("   /   Street side" if key == front else ""), color=ACCENT)


def representative_keys(keys: list[Key]) -> list[Key]:
    """One example per assembly family, each tied to its actual location in this cut."""
    return [key for prefix in ("RF", "EW", "FL", "CW", "S")
            if (key := next((k for k in keys if k.mark.startswith(prefix) and k.targets), None))]


def _section_rooms(view: Any, model: ResolvedModel, plane: CutPlane, cut: Cut, per: float,
                   keys: list[Key]) -> None:
    """Label the spaces the plane passes through, clear of keys and openings beyond."""
    paper = ClearPaper(12 / per, [cut.solid, cut.beyond])
    for key in keys:
        paper.take(paper.text_box(key.targets[0][0], "00", 14))
    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    for room in model.rooms:
        spans = ring_intervals(tuple(room.clear_face), plane)
        if not spans or room.storey not in levels:
            continue
        lo, hi = max(spans, key=lambda span: span[1] - span[0])
        x = (lo + hi) / (2 * M_PER_IN)
        words = display_room(model, room)
        for rise in (0.25, 0.47):
            y = levels[room.storey] / M_PER_IN + per * rise
            bounds = paper.text_box((x, y), words, BODY_HEAD.pt)
            if bounds.bounds[2] > hi / M_PER_IN or not paper.free(bounds):
                continue
            if not (view.get_xlim()[0] < x < view.get_xlim()[1] and
                    view.get_ylim()[0] < y < view.get_ylim()[1]):
                continue
            text(view, x, y, words, BODY_HEAD, color=GRAY, align="center", zorder=45)
            paper.take(bounds)
            break


def section_page(fig: Any, ax: Any, model: ResolvedModel) -> None:
    cuts = building_cuts(model)
    if not cuts:
        raise ValueError("The house has no building section")
    section = next((cut for cut in cuts if cut.id == CROSS), cuts[0])
    nodes, cut = present(build_section(model, section.view), model, section.plane)
    if cut is None:
        raise ValueError("The section does not cut a building")
    scene = Scene(name=section.title, nodes=tuple(nodes))
    view = drawing(fig, scene, _SECTION)
    text(ax, LEFT, 0.99, section.title, CAPTION, color=GRAY)
    keys = representative_keys(section_keys(model, cut, cropped=False))
    _section_rooms(view, model, section.plane, cut, fit(scene, _SECTION)[2], keys)
    text(ax, _KEY, 6.90, "SELECTED ASSEMBLIES", BODY_HEAD, color=ACCENT)
    text(ax, RIGHT, 6.90, "INSULATION", BODY_HEAD, align="right", color=ACCENT)
    y = 6.70
    for n, key in enumerate(keys, 1):
        marker(view, *key.targets[0][0], n)
        rule(ax, _KEY, RIGHT, y)
        text(ax, _KEY, y - 0.21, f"{n:02}", BODY_HEAD, color=ACCENT)
        text(ax, _KEY + 0.30, y - 0.21, key.name, fontsize=10)
        if key.provided.startswith("R-"):
            text(ax, RIGHT, y - 0.21, key.provided, BODY_HEAD, align="right", color=ACCENT)
        y -= 0.43
        for words in wrap_text(key.build_up, RIGHT - _KEY, BODY):
            text(ax, _KEY, y, words, BODY, color=GRAY)
            y -= 0.174
        y -= 0.09
    if y < BOTTOM - 0.18:
        raise ValueError("Selected assemblies overflow the letter-size section")
