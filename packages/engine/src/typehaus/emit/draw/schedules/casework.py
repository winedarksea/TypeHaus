"""A-607 — casework and countertops (I1-106): the build-up a cabinet installer and a slab
yard read, off the same records ``haus countertops`` cuts from.

Tops come from ``takeoff/stone_pieces.fabricated_pieces`` (size, cutouts, holes, support)
and the resolved slab (overhang, cantilever); heights are above the room's FINISHED floor
(``room_finished_floor_elevation``), the datum every "36 AFF" in a casework note means.
Casework is, in each room holding a top, every countertop host, every fixed floor cabinet
(``FurnitureType.work_surface`` stated) and every wall-hung storage box; loose furniture and
closet fit-outs elsewhere are not on this sheet.
"""

from __future__ import annotations

import re
from collections import Counter

from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.component_words import level_order, us_spelling
from typehaus.emit.draw.schedules.opening_facts import counted
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_titles import storey_name
from typehaus.resolve.model import ResolvedModel

_M_TO_IN = 1.0 / 0.0254
_DASH = "—"
_HEIGHTS = "Top, underside and bottom are heights above the finished floor."
#: A storage box whose bottom stands this far over its floor is wall-hung, not loose.
_HUNG_IN = 12.0


def _in(value_m: float | None) -> str:
    from typehaus.takeoff.stone_pieces import inches_text

    return _DASH if value_m is None else inches_text(round(value_m * _M_TO_IN * 16) / 16)


def has_casework_schedule(model: ResolvedModel) -> bool:
    return bool(model.countertops)


def _types(model: ResolvedModel) -> dict:
    lib = model.plan.library
    return {t.tag: t for name in ("furniture_types", "fixture_types", "appliance_types")
            for t in getattr(lib, name)}


def _floors(model: ResolvedModel) -> dict[str, float]:
    """Room tag -> finished-floor elevation (m)."""
    from typehaus.resolve.room_floor import room_finished_floor_elevation

    return {room.tag: room_finished_floor_elevation(model, room) for room in model.rooms}


def countertop_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """Mark, room, material, thickness, L x D, top/underside, overhang, what carries it, holes."""
    from typehaus.resolve.geometry_countertops import countertop_top_z
    from typehaus.takeoff.stone_pieces import fabricated_pieces

    floors = _floors(model)
    # A milled top (ash, poplar) is not a slab-yard piece; it still has a row here.
    pieces = {piece.tag: piece for piece in fabricated_pieces(model) if piece.kind == "top"}
    marks, types, rows = countertop_marks(model), _types(model), []
    for top in sorted(model.countertops, key=lambda item: int(marks[item.tag][2:])):
        piece = pieces.get(top.tag)
        z1 = countertop_top_z(model, top)
        floor = floors.get(top.room or "")
        aff = None if z1 is None or floor is None else z1 - floor
        cantilever = (_support_words(piece.support, types) if piece is not None and piece.support
                      else f"{_in(top.unsupported_overhang_m)}, on {top.support}"
                      if top.unsupported_overhang_m > top.overhang_m + 1e-6 else _DASH)
        labels = Counter([us_spelling(_cutout(c.label)) for c in piece.cutouts]
                         + [f"{_in(h.diameter_in / _M_TO_IN)} {h.purpose}"
                            for h in piece.holes]) if piece is not None else Counter()
        openings = "; ".join(f"({n}) {text}" if n > 1 else text for text, n in labels.items())
        material = model.plan.library.material(top.material_ref)
        rows.append((marks[top.tag], room_name(model, top.room) if top.room
                     else storey_name(top.storey),
                     us_spelling(material.name) if material is not None else _DASH,
                     _in(top.thickness_m), f"{_in(top.length_m)} x {_in(top.depth_m)}",
                     _in(aff), _in(None if aff is None else aff - top.thickness_m),
                     _in(top.overhang_m), cantilever, openings or _DASH))
    return tuple(rows)


def _support_words(note: str, types: dict) -> str:
    """The slab yard's support note, its parts by name and its inches in fractions."""
    for tag in sorted(types, key=len, reverse=True):
        note = note.replace(f" x {tag}", f" x {us_spelling(types[tag].name)}")
    return re.sub(r'(\d+\.\d+)"', lambda m: _in(float(m.group(1)) / _M_TO_IN),
                  note).replace(" cantilever along the first", " along the first").rstrip(".")


def _cutout(label: str) -> str:
    """``CUT TO DELIVERED SINK TEMPLATE (MAKER X)`` in sentence case, the maker's name kept."""
    head, bracket, rest = label.partition("(")
    return (head.capitalize() if head.isupper() else head) + bracket + rest


def countertop_marks(model: ResolvedModel) -> dict[str, str]:
    """Top tag -> ``CT1``..., lowest floor first, a room's tops together."""
    ordered = sorted(model.countertops, key=lambda top: (
        level_order(model, top.storey), top.room or "", top.tag))
    return {top.tag: f"CT{i}" for i, top in enumerate(ordered, 1)}


def casework_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """Like boxes of a room in one row: room, type, how many, W x D x H, heights, the top."""
    from typehaus.resolve.geometry_countertops import vanity_cabinet

    types, floors = _types(model), _floors(model)
    marks = countertop_marks(model)
    under = {host: marks[top.tag] for top in model.countertops for host in top.hosts}
    rooms = {top.room for top in model.countertops}
    rows = []
    for obj in model.canvas_objects:
        kind = types.get(obj.type_ref or "")
        floor = floors.get(obj.room or "")
        if kind is None or floor is None or obj.body_z0_m is None or obj.room not in rooms:
            continue
        hung = (getattr(kind, "storage", False)
                and (obj.body_z0_m - floor) * _M_TO_IN > _HUNG_IN)
        fixed = obj.kind == "Furniture" and getattr(kind, "work_surface", None) is not None
        if obj.tag not in under and not (obj.kind == "Furniture" and (fixed or hung)):
            continue
        width, depth = (d.meters for d in kind.footprint)
        height, z0 = kind.height.meters, obj.body_z0_m - floor
        top = None if obj.body_z1_m is None else obj.body_z1_m - floor
        if (cabinet := vanity_cabinet(kind)) is not None:  # not the envelope to the spout
            depth, low, high = cabinet
            z0, top, height = z0 + low, z0 + high, high - low
        size = f"{_in(width)} x {_in(depth)} x {_in(height)}"
        name = us_spelling(kind.name)
        rows.append(((level_order(model, obj.storey), obj.room), (
            room_name(model, obj.room), name[:1].upper() + name[1:], size, _in(z0), _in(top),
            under.get(obj.tag, _DASH))))
    rows.sort(key=lambda r: (r[0], r[1][5] == _DASH, len(r[1][5]), r[1][5], r[1][1]))
    return tuple((room, name, str(n), *rest)
                 for n, (room, name, *rest) in counted(row for _order, row in rows))


def casework_tables(model: ResolvedModel) -> list[ScheduleTable]:
    return [
        ScheduleTable("COUNTERTOPS",
                      ("MARK", "ROOM", "MATERIAL", "THICK", "LENGTH x DEPTH", "TOP", "UNDERSIDE",
                       "FRONT OVERHANG", "CANTILEVER", "CUTOUTS AND HOLES"),
                      countertop_rows(model), (_HEIGHTS,)),
        ScheduleTable("CABINETS AND PANELS",
                      ("ROOM", "ITEM", "QTY", "WIDTH x DEPTH x HEIGHT", "BOTTOM", "TOP",
                       "COUNTERTOP"), casework_rows(model), (_HEIGHTS,)),
    ]


def write_casework_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                            page: int = 0) -> None:
    write_tables(pdf, model, number, name, casework_tables(model), page)
