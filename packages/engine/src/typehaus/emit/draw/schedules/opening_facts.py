"""What the door and window schedules both say about an opening: where it is, what the code
checks read there, and the sheet its details are really on."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.elevation import FACE_NAMES
from typehaus.emit.draw.plan_labels import room_display_name
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import storey_name, tag_words
from typehaus.resolve import compass
from typehaus.resolve.geometry import opening_center, wall_frame

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel, ResolvedOpening

NONE = "—"
OUTSIDE = "Outside"
_SF_PER_M2 = 10.7639
_TAG = re.compile(r"\b[A-Z]{1,4}(?:-[A-Z0-9]+)+\b")


@dataclass(frozen=True)
class CodeFacts:
    """What the checks decided, by opening tag. Nothing here is judged again."""

    escape: Mapping[str, str] = field(default_factory=dict)   #: R310 escape opening of a place
    glazing: Mapping[str, str] = field(default_factory=dict)  #: R308.4 clause it falls under
    garage: Mapping[str, str] = field(default_factory=dict)   #: garage it joins to the house
    exits: frozenset[str] = frozenset()                       #: designated R311 egress door
    has_garage: bool = False


def code_facts(model: ResolvedModel) -> CodeFacts:
    from typehaus.checks.code.mn_residential._common import (
        _rooms_by_storey,
        _storey_is_below_grade,
        basement_rooms_needing_escape,
    )
    from typehaus.checks.code.mn_residential.egress import egress_window_rooms, storey_escape
    from typehaus.checks.code.mn_residential.egress_door import designated_egress_doors
    from typehaus.checks.code.mn_residential.fire_separation import garage_dwelling_doors
    from typehaus.checks.code.mn_residential.glazing import safety_glazing_clauses
    from typehaus.checks.print_layout import PrintLayoutError
    from typehaus.checks.registry import CheckContext, Preferences
    from typehaus.checks.run import load_preferences, resolve_profile
    from typehaus.model.enums import Occupancy

    root = model.plan.source_root
    try:
        preferences = load_preferences(Path(root)) if root else Preferences()
    except PrintLayoutError:
        preferences = Preferences()
    ctx = CheckContext(model.plan, model, preferences, resolve_profile(preferences))
    escape = dict(egress_window_rooms(ctx))
    rooms = _rooms_by_storey(ctx)
    for storey in ctx.plan.storeys:
        if basement_rooms_needing_escape(ctx, storey) and _storey_is_below_grade(ctx, storey):
            found, _notes = storey_escape(ctx, storey, rooms)
            if found is not None:
                escape[found.tag] = storey.tag
    return CodeFacts(escape, safety_glazing_clauses(ctx), garage_dwelling_doors(ctx),
                     frozenset(door.tag for door in designated_egress_doors(ctx)),
                     any(r.occupancy == Occupancy.GARAGE.value for r in model.rooms))


# --- where ----------------------------------------------------------------------------


def level_name(model: ResolvedModel, opening: ResolvedOpening) -> str:
    wall = model.wall(opening.host_wall)
    return storey_name(wall.storey) if wall is not None else NONE


def side_names(model: ResolvedModel, opening: ResolvedOpening,
               garage: Mapping[str, str] | None = None) -> tuple[str, str]:
    """The place on the wall's left and on its right: a room, a stair, or outdoors."""
    from typehaus.resolve.room_lookup import opening_rooms
    from typehaus.resolve.room_openings import exterior_side

    wall = model.wall(opening.host_wall)
    outdoors = exterior_side(model, wall) if wall is not None else None
    beyond = (garage or {}).get(opening.tag)  # an attached garage is a storey of its own
    names = []
    for side, room in zip(("left", "right"), opening_rooms(model, opening), strict=True):
        if room is not None:
            names.append(room_display_name(room.tag))
        elif side == outdoors:
            names.append(room_display_name(beyond) if beyond else OUTSIDE)
        else:
            names.append(_stair_beside(model, wall, opening, side))
    return names[0], names[1]


def _stair_beside(model, wall, opening, side: str) -> str:
    from shapely.geometry import Point, Polygon

    if wall is None:
        return NONE
    _origin, _tangent, normal, _run = wall_frame(wall)
    reach = (wall.thickness_m / 2.0 + 0.15) * (1.0 if side == "left" else -1.0)
    x, y = opening_center(wall, opening)
    at = Point(x + normal[0] * reach, y + normal[1] * reach)
    floors = {storey.tag: storey.elevation.meters for storey in model.plan.storeys}
    found = [stair for stair in model.stairs if len(stair.outline) >= 3
             and Polygon(stair.outline).buffer(0.05).covers(at)]
    if any(wall.storey in (stair.storey, stair.to_storey) for stair in found):
        return "STAIR"
    if any(floors[stair.to_storey] < floors[wall.storey] for stair in found):
        return "Above STAIR"
    return NONE


def wall_place(model: ResolvedModel, opening: ResolvedOpening) -> str:
    """``North wall, by BATH1``: an opening with no room modelled on either side of it."""
    from shapely.geometry import Point, Polygon

    wall = model.wall(opening.host_wall)
    if wall is None:
        return NONE
    at = Point(opening_center(wall, opening))
    rooms = [(Polygon(room.clear_face).distance(at), room.tag) for room in model.rooms
             if room.storey == wall.storey and len(room.clear_face) >= 3]
    near = f", by {room_display_name(min(rooms)[1])}" if rooms else ""
    return f"{facade(model, opening)} wall{near}"


def room_of(model: ResolvedModel, opening: ResolvedOpening) -> str:
    """The room a window lights."""
    names = [n for n in dict.fromkeys(side_names(model, opening)) if n not in (NONE, OUTSIDE)]
    return " / ".join(names) or NONE


def facade(model: ResolvedModel, opening: ResolvedOpening) -> str:
    """The true-compass face a window is in."""
    wall = model.wall(opening.host_wall)
    if wall is None:
        return NONE
    normal = compass.wall_outward_normal(wall, model)
    return FACE_NAMES[compass.facade_name(normal, model.plan.project.site)].capitalize()


def hinge_side(model: ResolvedModel, opening: ResolvedOpening) -> tuple[str, str] | None:
    """``("Left", "south")``: the hinged jamb seen from outdoors, and its compass side."""
    side = getattr(model.plan.by_tag(opening.tag), "hinge", None)
    wall = model.wall(opening.host_wall)
    if side is None or wall is None:
        return None
    (sx, sy), (ex, ey) = wall.axis[0], wall.axis[1]
    toward = (sx - ex, sy - ey) if side == "start" else (ex - sx, ey - sy)
    nx, ny = compass.wall_outward_normal(wall, model)
    right = toward[0] * -ny + toward[1] * nx > 0
    return ("Right" if right else "Left",
            FACE_NAMES[compass.facade_name(toward, model.plan.project.site)])


# --- details --------------------------------------------------------------------------


@dataclass(frozen=True)
class DetailRefs:
    """Printed references, ``""`` where this set draws no such detail."""

    section: str = ""
    head: str = ""
    sill: str = ""


def detail_refs(model: ResolvedModel) -> dict[str, DetailRefs]:
    """Opening tag -> where the details of its wall and kind of opening are drawn."""
    from typehaus.resolve.detail_keys import detail_keys

    index = view_index(model)
    claimed = {item.condition_key: item.tag for item in model.plan.elements_of_kind("Slice")
               if getattr(item, "condition_key", None)}

    def cite(view_id: str) -> str:
        return index.cite(view_id) if view_id in index.known else ""

    out: dict[str, DetailRefs] = {}
    for condition, key, _kind in detail_keys(model):
        if condition.kind.value != "opening_perimeter":
            continue
        view = f"detail.{claimed.get(key, key)}"
        refs = DetailRefs(cite(view), cite(f"{view}.head"), cite(f"{view}.sill"))
        out.update(dict.fromkeys(condition.element_tags, refs))
    return out


# --- words ----------------------------------------------------------------------------


def area_sf(width_m: float, height_m: float) -> str:
    return f"{width_m * height_m * _SF_PER_M2:.1f}"


def join_marks(marks: Iterable[str | None]) -> str:
    from typehaus.emit.draw.schedules.openings import mark_key

    return ", ".join(sorted({m for m in marks if m}, key=mark_key))


def product_name(model: ResolvedModel, ref: str | None) -> str:
    from typehaus.takeoff.product_labels import product_label

    product = model.plan.library.product(ref or "")
    if product is None:
        return NONE
    if product.brand and not product.model:  # a maker alone names no door
        return f"{product.brand} {short_name(product.name)}"
    return product_label(product)


def short_name(text: str) -> str:
    """A catalog name up to its first qualifier."""
    return re.split(r"[,(;:/]| - ", text)[0].strip()


def plain(model: ResolvedModel, text: str) -> str:
    """``text`` with the model's own tags put in words."""
    def word(match: re.Match) -> str:
        tag = match.group(0)
        if model.plan.library.product(tag) is not None:
            return product_name(model, tag)
        return tag_words(tag) if model.plan.by_tag(tag) is not None else tag

    return _TAG.sub(word, text)


def counted(rows: Iterable[tuple]) -> list[tuple[int, tuple]]:
    """Rows alike in every column as one, with how many."""
    seen: dict[tuple, int] = {}
    for row in rows:
        seen[row] = seen.get(row, 0) + 1
    return [(count, row) for row, count in seen.items()]
