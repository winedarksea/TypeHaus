"""Furniture plans with a room key. The numbers are local to each floor."""

from __future__ import annotations

from typing import Any

from shapely import maximum_inscribed_circle
from shapely.geometry import Polygon

from typehaus.emit.draw._shared import is_masonry_host
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.floor_sheet import features, labels
from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.floor_sheet.ceiling_lines import (
    HEADS_IN,
    emit_ceiling_lines,
    headroom_area,
    letter_ceiling_lines,
)
from typehaus.emit.draw.floor_sheet.dims import emit_dimensions
from typehaus.emit.draw.floor_sheet.equipment import emit_equipment, name_equipment
from typehaus.emit.draw.floor_sheet.part import part_window, storey_views
from typehaus.emit.draw.floor_sheet.walls import cut_walls, emit_walls
from typehaus.emit.draw.floor_sheet.wells import emit_well_lines
from typehaus.emit.draw.paper import ARCH_D
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.sheet_furniture import _draw_north_arrow
from typehaus.emit.draw.sheet_style import (
    BODY,
    BODY_HEAD,
    CAPTION,
    clip_text,
    text_width,
    wrap_text,
)
from typehaus.emit.draw.siteplan_frame import ring_in
from typehaus.emit.draw.summary.page import (
    ACCENT,
    BOTTOM,
    GRAY,
    LEFT,
    LETTER,
    RIGHT,
    TOP,
    drawing,
    fit,
    marker,
    rule,
    text,
)
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_FT
from typehaus.resolve.model import ResolvedModel, ResolvedRoom

_PLAN = (LEFT, BOTTOM, 6.88, TOP)
_KEY = 7.06
_SPANS = RIGHT - 0.53
_MARK_IN = 0.23
_INITIAL_SCALE = 0.125
_NAME_COST = 0.85  # Prefer a bare number when the name would run over the furniture.


def _plan(model: ResolvedModel, storey: str, scale: float) -> Canvas:
    view = storey_views(model, storey, ARCH_D)[0]
    canvas = Canvas(scale, part_window(model, storey, scale, view)[1])
    walls = emit_walls(canvas, model, storey)
    decks = features.emit_decks(canvas, model, storey)
    features.emit_columns(canvas, model, storey)
    features.emit_guards(canvas, model, storey)
    features.emit_placeables(canvas, model, storey, decks)
    if any(is_masonry_host(model.plan, w) for w in cut_walls(model, storey)):
        machines = emit_equipment(canvas, model, storey)
        if sum(r.storey == storey for r in model.rooms) == 1:
            name_equipment(canvas, machines, model, storey)
        if not view.half:
            labels.emit_garage_below(canvas, model, storey, walls.convex_hull, cite=False)
    emit_well_lines(canvas, model, storey)
    rings, _ = labels.emit_voids(canvas, model, storey, walls)
    features.emit_stair_plan(canvas, model, storey, rings, spare=True)
    labels.emit_surface_names(canvas, model, storey, decks, spare=True)
    letter_ceiling_lines(canvas, emit_ceiling_lines(canvas, model, storey))
    emit_dimensions(canvas, model, storey, "SW", only="overall")
    return canvas


def display_room(model: ResolvedModel, room: ResolvedRoom) -> str:
    words = room_name(model, room.tag).title().split()
    full = {"Wic": "Walk-in closet", "Cl": "Closet", "Bed": "Bedroom"}
    return " ".join(full.get(word, word) for word in words)


def _label(plan: Any, c: Canvas, shape: Polygon, name: str, number: int) -> None:
    size = _MARK_IN * c.per
    wide = (text_width(name, BODY_HEAD) + 0.10) * c.per
    block = (max(wide, size), size + 0.20 * c.per)
    spot = c.best(block, labels._grid(c, shape, *block))
    if spot and spot[1] < _NAME_COST:
        x, y = spot[0]
        marker(plan, x, y + 0.09 * c.per, number)
        text(plan, x, y - 0.115 * c.per, name, BODY_HEAD, align="center", zorder=52,
             bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    else:
        at = c.best((size, size), labels._grid(c, shape, size, size))
        point = at[0] if at else maximum_inscribed_circle(shape).coords[0]
        marker(plan, point[0], point[1], number)


def _headroom(ax: Any, model: ResolvedModel, rooms: list[tuple[ResolvedRoom, Polygon]],
              top: float) -> None:
    """The attic key shows how much of the floor has standing room under the roof."""
    rows = []
    for n, (room, _) in enumerate(rooms, 1):
        bands = [headroom_area(model, room, head) for head in HEADS_IN]
        if all(band is not None for band in bands):
            rows.append((n, display_room(model, room), [b.area / M_PER_FT**2 for b in bands]))
    if not rows or top - 0.26 * len(rows) < 1.84:
        return
    ends = (RIGHT - 0.83, RIGHT)
    text(ax, _KEY, top, "HEADROOM  /  SQ FT", BODY_HEAD, color=ACCENT)
    for x, head in zip(ends, HEADS_IN, strict=True):
        text(ax, x, top, f"{head / 12:.0f} FT +", BODY_HEAD, align="right", color=ACCENT)
    rule(ax, _KEY, RIGHT, top - 0.15)
    for i, (n, name, areas) in enumerate(rows):
        y = top - 0.32 - i * 0.26
        text(ax, _KEY, y, f"{n:02}", BODY_HEAD, color=ACCENT)
        text(ax, _KEY + 0.26, y, clip_text(name, 1.68, BODY), BODY)
        for x, area in zip(ends, areas, strict=True):
            text(ax, x, y, f"{area:,.0f}", BODY, align="right")


def _equipment(ax: Any, model: ResolvedModel, rooms: list[tuple[ResolvedRoom, Polygon]],
               top: float) -> None:
    """Link the principal machines to their rooms, leaving fittings to the trade sheets."""
    from typehaus.takeoff.hvac import hvac_units

    positions = {room.tag: n for n, (room, _) in enumerate(rooms, 1)}
    kinds = {"furnace", "air_handler", "ducted_air_handler", "erv", "battery", "inverter",
             "water_heater", "sauna_heater", "indoor_head"}
    items = sorted((positions[u.room], u.name) for u in hvac_units(model)
                   if u.room in positions and u.kind in kinds and u.name)
    rows = [(n, wrap_text(name, RIGHT - _KEY - 0.27, BODY)) for n, name in items]
    if not rows:
        return
    leading = 0.166
    room = top - 1.62 - sum(len(lines) * leading for _, lines in rows)
    if room < 0.025 * len(rows):
        return
    text(ax, _KEY, top, "EQUIPMENT BY ROOM", BODY_HEAD, color=ACCENT)
    rule(ax, _KEY, RIGHT, top - 0.14)
    y = top - 0.31
    for n, lines in rows:
        text(ax, _KEY, y, f"{n:02}", BODY_HEAD, color=ACCENT)
        for line in lines:
            text(ax, _KEY + 0.26, y, line, BODY)
            y -= leading
        y -= min(0.18, room / len(rows))


def _spans(shape: Polygon) -> str:
    x0, y0, x1, y1 = shape.bounds
    return " × ".join(feet_inches_8th(d, 1) for d in (x1 - x0, y1 - y0))


def floor_page(fig: Any, ax: Any, house: ResolvedModel, storey: str, area: float) -> None:
    model = model_at_level(house, storey)
    # The fitted scale sets arrowheads and clearances. Never shrink a sheet's lettering.
    rough = _plan(model, storey, _INITIAL_SCALE)
    _, _, per = fit(Scene(name=storey, nodes=tuple(rough.finished())), _PLAN)
    c = _plan(model, storey, 12 / per)
    plan = drawing(fig, Scene(name=storey, nodes=tuple(c.finished())), _PLAN)
    _draw_north_arrow(fig, house, (9.8, 7.22, 0.79, 0.79), LETTER)
    rooms = []
    for room in model.rooms:
        if room.storey != storey or len(room.clear_face) < 3:
            continue
        shape = ring_in(room.clear_face)
        if not shape.is_empty and c.holds(shape.representative_point().coords[0]):
            rooms.append((room, shape))
    rooms.sort(key=lambda pair: (pair[0].occupancy == "garage", -pair[0].area_m2))
    level = next(s for s in house.plan.storeys if s.tag == storey)
    text(ax, _KEY, 6.94, "HEATED FLOOR AREA", BODY_HEAD, color=ACCENT)
    text(ax, _KEY, 6.61, f"{area:,.0f} sq ft", fontsize=18)
    text(ax, RIGHT, 6.94, "FLOOR LEVEL", BODY_HEAD, align="right", color=ACCENT)
    text(ax, RIGHT, 6.61, feet_inches_signed(level.elevation.meters), align="right", fontsize=14)
    text(ax, _KEY, 6.25, "To the outer structural face, excluding garage.", CAPTION, color=GRAY)
    text(ax, _KEY, 5.86, "ROOM", BODY_HEAD, color=ACCENT)
    text(ax, _SPANS, 5.86, "MAX. SPANS", BODY_HEAD, color=ACCENT, align="right")
    text(ax, RIGHT, 5.86, "SQ FT", BODY_HEAD, color=ACCENT, align="right")
    rule(ax, _KEY, RIGHT, 5.71)
    basement = any(is_masonry_host(model.plan, w) for w in cut_walls(model, storey))
    pitch = min(0.30 if basement else 0.38, (5.71 - 1.51) / max(len(rooms), 1))
    if pitch < _MARK_IN:
        raise ValueError(f"Too many rooms on {storey} for the letter-size room key")
    for n, (room, shape) in enumerate(rooms, 1):
        name = display_room(model, room)
        _label(plan, c, shape, name, n)
        y = 5.71 - (n - 0.5) * pitch
        text(ax, _KEY, y, f"{n:02}", BODY_HEAD, color=ACCENT)
        span = _spans(shape)
        space = _SPANS - _KEY - 0.37 - text_width(span, BODY)
        text(ax, _KEY + 0.26, y, clip_text(name, space, BODY), BODY)
        text(ax, _SPANS, y, span, BODY, align="right")
        text(ax, RIGHT, y, f"{room.area_m2 / M_PER_FT**2:,.0f}", BODY, align="right")
        rule(ax, _KEY, RIGHT, y - pitch / 2)
    extra = _equipment if basement else _headroom
    extra(ax, model, rooms, 5.38 - len(rooms) * pitch)
    text(ax, _KEY, 1.21, "Room sizes are inside finished walls. Spans give the", BODY, color=GRAY)
    text(ax, _KEY, 1.01, "widest and deepest points, rounded to the inch.", BODY, color=GRAY)
