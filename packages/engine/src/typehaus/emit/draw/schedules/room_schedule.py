"""A-603: each room's finishes, read off the floors, walls and ceilings around it, and the
fixtures and appliances that stand in it. A dash is a finish nobody has stated, never a guess.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from typehaus.emit.draw.open_items import OpenItem, open_cell, open_items_table
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.component_words import (
    NONE,
    level_order,
    material_name,
    us_spelling,
)
from typehaus.emit.draw.schedules.opening_facts import counted, product_name
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.paint import has_paint_schedule, paint_mark
from typehaus.emit.draw.typography import inches_fraction
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence, storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_SF_PER_M2 = 10.7639
_OUTDOORS = "Outside"
PRODUCTS = "finishes.products"   #: the open item of fixtures nobody has picked
_COAT_IN = 0.03   #: a ceiling layer thinner than this is a coat, not a board


def _not_habitable(model: ResolvedModel) -> tuple[str, ...]:
    from typehaus.emit.draw.floor_sheet.room_names import NOT_HABITABLE

    names = [sentence(room_name(model, r.tag).lower()) for r in model.rooms
             if r.occupancy in NOT_HABITABLE]
    if not names:
        return ()
    return (f"Not a habitable room, a finished closet for desk work (IRC R202): "
            f"{', '.join(sorted(names))}.",)


def room_finish_tables(model: ResolvedModel) -> list[ScheduleBlock]:
    from typehaus.emit.draw.schedules.specifications import interior_trim_blocks

    order = {room.tag: (level_order(model, room.storey), room_name(model, room.tag))
             for room in model.rooms}
    rows = []
    for room in sorted(model.rooms, key=lambda r: order[r.tag]):
        walls, wall_paint = _wall_finish(model, room)
        ceiling, ceiling_paint = _ceiling_finish(model, room)
        rows.append((room_name(model, room.tag), storey_name(room.storey or ""),
                     _say(model, [room.floor_finish] if room.floor_finish else []),
                     _base_finish(model, room), walls, wall_paint, ceiling, ceiling_paint,
                     f"{room.area_m2 * _SF_PER_M2:,.0f}"))
    fixtures = _fixture_rows(model, order)
    gaps = open_items_table(model, _unchosen(model))
    index = view_index(model)
    where = index.cite("schedule.paint") if has_paint_schedule(model) else ""
    if where and where == index.cite("schedule.finishes"):
        where = "the paint schedule"
    return [
        ScheduleTable("ROOM FINISH SCHEDULE",
                      ("ROOM", "LEVEL", "FLOOR", "BASE", "WALLS", "WALL PAINT", "CEILING",
                       "CEILING PAINT", "AREA SF"), tuple(rows),
                      ("Walls and ceilings list every surface in the room.",
                       *_not_habitable(model),
                       *((f"PT marks: see {where}.",) if where else ()))),
        ScheduleTable("FIXTURES AND APPLIANCES", ("ROOM", "ITEM", "PRODUCT", "QTY", "SIZE"),
                      fixtures),
        *interior_trim_blocks(model),
        *([gaps] if gaps is not None else []),
    ]


def _chosen(kind: Any) -> bool:
    """A product, or a name that already carries the maker's model number."""
    return bool(getattr(kind, "product_ref", None) or re.search(r"\b[A-Z]+-?\d{2,}", kind.name))


def _unchosen(model: ResolvedModel) -> list[OpenItem]:
    """The fixtures and appliances named by kind only."""
    names = sorted({sentence(us_spelling(kind.name)) for _s, _i, kind in _placed(model)
                    if not _chosen(kind)})
    return [OpenItem(f"Fixtures and appliances with no product chosen: {'; '.join(names)}.",
                     "Owner, before ordering", key=PRODUCTS)] if names else []


def _placed(model: ResolvedModel) -> Iterator[tuple[str, Any, Any]]:
    """Every fixture and appliance, by level, with its type."""
    types = {item.tag: item for item in (*model.plan.library.fixture_types,
                                         *model.plan.library.appliance_types)}
    for storey in model.plan.storeys:
        for item in model.plan.storey_elements(storey.tag):
            if item.element_kind in {"Fixture", "Appliance"} and item.type_ref in types:
                yield storey.tag, item, types[item.type_ref]


def _fixture_rows(model: ResolvedModel, order: dict) -> tuple[tuple[str, ...], ...]:
    outdoors, found = _on_exterior_face(model), []
    for _storey, item, kind in _placed(model):
        room = getattr(item, "room", None)
        inside = room if room and item.tag not in outdoors else None
        name = sentence(us_spelling(kind.name))
        product = product_name(model, getattr(kind, "product_ref", None))
        found.append((order.get(inside, (1e6, "")), (
            room_name(model, inside) if inside else _OUTDOORS, name,
            product if product != NONE and product not in name else
            NONE if _chosen(kind) else open_cell(PRODUCTS, NONE),
            " x ".join(inches_fraction(round(d.inches * 8) / 8) for d in kind.footprint))))
    found.sort(key=lambda entry: (entry[0], entry[1]))
    return tuple((room, name, product, str(n), size)
                 for n, (room, name, product, size) in counted(row for _key, row in found))


def _write_room_finish_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                                page: int = 0) -> None:
    write_tables(pdf, model, number, name, room_finish_tables(model), page)


def _say(model: ResolvedModel, refs) -> str:
    """Materials by name, each once."""
    return sentence(", ".join(dict.fromkeys(material_name(model, ref) for ref in refs))) or NONE


def _on_exterior_face(model) -> set[str]:
    """Placeables hosted on an envelope wall's weather face (a wall hydrant): the room such a
    fixture names is only the one behind it."""
    from typehaus.resolve.room_openings import exterior_side, rooms_by_storey

    index = rooms_by_storey(model)
    out = set()
    for obj in model.canvas_objects:
        wall = model.wall(obj.attachment_wall) if obj.attachment_wall else None
        if wall is not None and exterior_side(model, wall, index) == obj.attachment_face:
            out.add(obj.tag)
    return out


def _base_finish(model, room) -> str:
    """Base and height from the room's derived ``base_runs``. A base the floor trade sets
    (resilient, tile, flash cove) is named by its kind."""
    from typehaus.takeoff.interior_trim import _KIND

    names = sorted({f"{inches_fraction(round(run.height_m / M_PER_IN * 8) / 8)} "
                    + (material_name(model, run.material_ref) if run.kind == "trim"
                       else _KIND.get(run.kind, run.kind))
                    for run in model.base_runs if run.room in (room.tag, room.uid)})
    return ", ".join(names) or NONE


def _coat(model, ref: str) -> str:
    """A coat's paint mark, or its name where the paint schedule has none."""
    return paint_mark(model.plan.library, ref) or sentence(material_name(model, ref))


def _wall_finish(model, room) -> tuple[str, str]:
    """``(surfaces, paint marks)``: the room-side board of each bounding wall, the thick layer
    standing furthest toward the room, then any paneling over it."""
    from typehaus.resolve.geometry import normal, sub, unit
    from typehaus.resolve.paneling import _room_side_sign
    from typehaus.resolve.room_walls import bounding_walls

    cx = sum(p[0] for p in room.clear_face) / max(len(room.clear_face), 1)
    cy = sum(p[1] for p in room.clear_face) / max(len(room.clear_face), 1)
    names: set[str] = set()
    marks: set[str] = set()
    for wall, _span in bounding_walls(model, room):
        n = normal(unit(sub(wall.axis[1], wall.axis[0])))
        sign = _room_side_sign(wall, (cx, cy))
        best, face = float("-inf"), None
        coat_reach, coat = float("-inf"), None
        for layer in wall.layers:
            if not layer.material_ref or not layer.polygon:
                continue
            reach = max(((x - wall.axis[0][0]) * n[0] + (y - wall.axis[0][1]) * n[1]) * sign
                        for x, y in layer.polygon)
            if layer.thickness_m <= 0:  # a coating has no depth: the room-side one is the paint
                mark = _coat(model, layer.material_ref)
                if reach > coat_reach + 1e-6:
                    coat_reach, coat = reach, mark
                continue
            if reach > best + 1e-6:
                best, face = reach, layer
        if face is None:
            continue
        name = material_name(model, face.material_ref)
        names.add("open framing" if "framing" in name else name)
        if coat is not None and coat_reach >= best - 1e-6:
            marks.add(coat)
    panels = {material_name(model, p.material_ref) for p in model.panelings
              if p.room in (room.tag, room.uid)}
    return (sentence(", ".join([*sorted(names), *sorted(panels - names)])) or NONE,
            ", ".join(sorted(marks)) or NONE)


def _ceiling_finish(model, room) -> tuple[str, str]:
    """``(boards, paint marks)`` of every ceiling the room resolved: one a deck region."""
    from typehaus.resolve.coatings import is_coating

    library = model.plan.library
    boards: dict[str, None] = {}
    marks: set[str] = set()
    for ceiling in model.ceilings:
        if ceiling.room_ref not in (room.tag, room.uid):
            continue
        for layer in ceiling.layers:  # interior first: coats, then the board they are on
            ref = getattr(layer, "material_ref", "") or ""
            if ref and (is_coating(library, ref) or layer.thickness.inches < _COAT_IN):
                marks.add(_coat(model, ref))
            elif ref:
                boards[ref] = None
                break
    return _say(model, sorted(boards)), ", ".join(sorted(marks)) or NONE
