"""The numbered things of an enlarged plan, and what its table says of each."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field

from shapely.geometry import Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.features import built_in
from typehaus.emit.draw.floor_sheet.walls import cut_walls, wall_shape
from typehaus.emit.draw.plan_joists import joist_words
from typehaus.emit.draw.plan_setout import Drain, drains, stud_setouts
from typehaus.model.enums import DeviceKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.room_floor import room_finished_floor_elevation
from typehaus.takeoff.stone_pieces import inches_text

_THIN_IN = 6.0           #: the floor plan draws nothing thinner
_BAR_IN = 4.0            #: a body this low is given by its center
_LEAST_IN = 1.0          #: thinner is a scribe or a cover, not an accessory
_PADS = ("backing pad", "plywood pad")
_OUTLINED = ("Equipment", "ElectricalDevice")
_SERVICES = {"water_hot": "Supplies", "water_cold": "Supplies"}


@dataclass
class Item:
    row: tuple[str, ...]     #: item, size, height, rough-in, drain to studs, blocking
    shapes: list[Polygon] = field(default_factory=list)
    drawn: bool = False                      #: the floor plan's own ink leaves it out
    panel: bool = False
    number: int = 0


def group_items(model: ResolvedModel, storey: str, faces: Mapping[str, Polygon]) -> list[Item]:
    """Fixtures first, then accessories, equipment and wall panels; like items share a number."""
    library = model.plan.library
    types = {t.tag: t for t in (*library.fixture_types, *library.furniture_types,
                                *library.equipment_types, *library.appliance_types,
                                *library.electrical_device_types)}
    floors = {r.tag: room_finished_floor_elevation(model, r) for r in model.rooms
              if r.tag in faces}
    rank = {"Fixture": 0, "Appliance": 1, "Equipment": 2, "ElectricalDevice": 2, "Furniture": 3}
    drained = {d.item.tag: d for d in drains(model, faces)}
    to_studs = stud_setouts(model, faces)
    found: dict[tuple, Item] = {}
    objects = [o for o in model.canvas_objects if o.room in faces and o.kind in rank
               and len(o.footprint) >= 3 and o.type_ref in types
               and (o.kind != "ElectricalDevice" or _is_panel(model, o))]
    pads = [o for o in objects if any(w in types[o.type_ref].name.lower() for w in _PADS)]
    for obj in sorted(objects, key=lambda o: (list(faces).index(o.room), rank[o.kind], o.tag)):
        kind = types[obj.type_ref]
        shape = Polygon([to_in(p) for p in obj.footprint]).buffer(0)
        w, d = _sides(shape)
        if obj.kind == "Furniture" and not (obj.attachment_wall or min(w, d) < _THIN_IN
                                            or built_in(kind) or kind.storage):
            continue  # loose: the owner's
        if obj in pads or min(w, d) < _LEAST_IN or obj.body_z0_m is None:
            continue
        floor = floors[obj.room]
        name = kind.name if obj.kind != "ElectricalDevice" else (
            "Electrical panel: " + re.sub(r"\s*\([^)]*\)", "", kind.name))
        row = (name, _size(model, obj, kind, w, d), _height(obj, kind, floor),
               _rough_in(model, obj, kind, floor, drained.get(obj.tag)),
               to_studs.get(obj.tag, ""),
               _blocking(model, storey, obj, shape, floor, pads))
        item = found.setdefault((rank[obj.kind], row), Item(row))
        item.shapes.append(shape)
        item.drawn |= min(w, d) < _THIN_IN or obj.kind in _OUTLINED
    out = [item for _key, item in sorted(found.items(), key=lambda kv: kv[0][0])]
    out += _panels(model, faces)
    for number, item in enumerate(out, start=1):
        item.number = number
    return out


def _is_panel(model: ResolvedModel, obj) -> bool:
    return getattr(model.plan.by_tag(obj.tag), "kind", None) is DeviceKind.PANEL


def _panels(model, faces) -> list[Item]:
    out: dict[tuple, Item] = {}
    for panel in getattr(model, "panelings", ()):
        if panel.room not in faces or len(panel.outline) < 3:
            continue
        name = getattr(model.plan.library.material(panel.material_ref), "name", "") or "Wall panel"
        band = f"{_in(panel.band_z0_m)} to {_in(panel.band_z1_m)}"
        item = out.setdefault((name,), Item((f"Wall panel: {name}", "", band, "", "", ""),
                                            drawn=True, panel=True))
        if band not in item.row[2]:
            item.row = (*item.row[:2], f"{item.row[2]}; {band}", "", "", "")
        item.shapes.append(Polygon([to_in(p) for p in panel.outline]).buffer(0.3))
    return list(out.values())


def _in(meters: float) -> str:
    return inches_text(round(meters / M_PER_IN * 8.0) / 8.0)


def _sides(shape: Polygon) -> tuple[float, float]:
    ring = shape.minimum_rotated_rectangle
    if not isinstance(ring, Polygon):
        return 0.0, 0.0
    a, b, d = (Point(p) for p in list(ring.exterior.coords)[:3])
    return a.distance(b), b.distance(d)


def _size(model, obj, kind, w: float, d: float) -> str:
    size = " × ".join(inches_text(round(v * 8.0) / 8.0) for v in sorted((w, d), reverse=True))
    for entry in getattr(model, "shower_enclosures", ()):
        if entry.tag == obj.tag and entry.clear_opening_m:
            word = "door" if entry.leaf_width_m else "opening"
            size += f", {word} {_in(entry.clear_opening_m)} clear"
    return size


def _height(obj, kind, floor: float) -> str:
    rim = getattr(kind, "flood_rim_height", None)
    if rim is not None:
        return f"Rim {_in(obj.z_m - floor + rim.meters)}"
    low, high = obj.body_z0_m - floor, obj.body_z1_m - floor
    if high - low < _BAR_IN * M_PER_IN and low > 3.0 * M_PER_IN:
        return f"{_in((low + high) / 2)} to center"
    if low < 3.0 * M_PER_IN:
        return "At floor" if high < M_PER_IN else (
            f"Overall {_in(high)}" if obj.kind == "Fixture" else f"Top {_in(high)}")
    return f"{_in(low)} to {_in(high)}"


def _rough_in(model, obj, kind, floor: float, drained: Drain | None) -> str:
    shower = getattr(kind, "shower_assembly", None)
    base = obj.z_m - floor
    if shower is not None:
        parts = [f"Valve {_in(base + shower.valve_face[2].meters)}"]
        if shower.head_mount_height is not None:
            parts.append(f"head {_in(base + shower.head_mount_height.meters)}")
        if shower.valve_product_ref is None:  # no valve chosen: the heights are a setout
            parts = [f"{part} (nominal)" for part in parts]
    else:
        parts = []
    drain, supplies = None, []
    for port in getattr(kind, "ports", ()) or ():
        at = base + port.position[2].meters
        if port.service.value == "drain" and drain is None:
            pipe = min((run.diameter_m for run in model.pipe_runs if run.system == "drain"
                        and tuple(run.serves) == (obj.tag,)), default=None)
            bore = pipe or (port.connection_size.meters if port.connection_size else None)
            size = _in(bore) if bore else ""
            if drained is not None and drained.in_floor:
                drain = f"{size} drain {'through' if kind.basin else 'in'} floor"
            else:   # at the floor, a carrier's port is where its waste passes down in the wall
                drain = f"{size} wall outlet" + (f" at {_in(at)}" if at > 4.0 * M_PER_IN else "")
            drain = drain.strip() + (drained.star if drained is not None else "")
        elif port.service.value in _SERVICES and shower is None:
            supplies.append(_in(at))
    parts += [drain] if drain else []
    if supplies:
        parts.append(f"supply at {' and '.join(dict.fromkeys(supplies))}")
    if joists := joist_words(model, drained):
        parts.append(joists)
    text = re.sub(r"(\d) (\d+/\d)", "\\1\u00a0\\2", "; ".join(parts))
    return text[:1].upper() + text[1:]


def _blocking(model, storey: str, obj, shape: Polygon, floor: float, pads) -> str:
    """The backing bands that cross this body, in the wall it stands against."""
    if obj.kind == "Equipment":
        return ""
    from typehaus.resolve.geometry import wall_frame

    low, high = obj.body_z0_m, obj.body_z1_m
    sizes: dict[str, None] = {}
    for wall in cut_walls(model, storey):
        if wall_shape(wall).distance(shape) > 1.5:
            continue
        origin, (tx, ty), _n, length = wall_frame(wall)
        middle = shape.centroid
        left = tx * (middle.y * M_PER_IN - origin[1]) - ty * (middle.x * M_PER_IN - origin[0]) > 0
        along = [((x * M_PER_IN - origin[0]) * tx + (y * M_PER_IN - origin[1]) * ty)
                 for x, y in shape.exterior.coords]
        for band in model.plan.elements_of_kind("WallBacking"):
            if band.wall_ref != wall.tag or band.face == ("right" if left else "left"):
                continue
            start = band.start.meters if band.start else 0.0
            stop = start + band.length.meters if band.length else length
            base = floor if band.datum == "finished-floor" else wall.base_ref_z_m
            z0 = base + band.elevation.meters
            z1 = z0 + band.height.meters
            if stop < min(along) or start > max(along) or z1 < low or z0 > high:
                continue
            sizes[f"{_stock(band.profile)} at {_in(z0 - floor)}"] = None
    if not sizes and any(p.room == obj.room and p.body_z0_m <= low and p.body_z1_m >= high
                         and Polygon([to_in(q) for q in p.footprint]).distance(shape) < 1.5
                         for p in pads):
        return "Plywood pad in cabinet"
    return ", ".join(sizes)


def _stock(profile: str) -> str:
    thick, _x, deep = profile.partition("x")
    if "." not in thick:
        return profile
    return f"{inches_text(float(thick))} × {inches_text(float(deep))}"
