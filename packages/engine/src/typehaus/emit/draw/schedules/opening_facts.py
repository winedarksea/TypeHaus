"""What the door and window schedules both say about an opening: where it is, what the code
checks read there, and the sheet its details are really on."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from typehaus.emit.draw.elevation import FACE_NAMES
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import item_ref, open_cell
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import storey_name, tag_words
from typehaus.resolve import compass
from typehaus.resolve.geometry import opening_center, wall_frame

if TYPE_CHECKING:
    from typehaus.checks.code.mn_residential.egress_openings import EscapeOpening
    from typehaus.resolve.model import ResolvedModel, ResolvedOpening

NONE = "—"
OUTSIDE = "Outside"
#: The open item of the escape windows not shown to pass, the permit checklist's own line.
CLEAR_SIZE = "Emergency escape and rescue openings"
_SF_PER_M2 = 10.7639
_STACKED_M = 0.1   #: openings closer along the wall than this are one over another
_TAG = re.compile(r"\b[A-Z]{1,4}(?:-[A-Z0-9]+)+\b")


@dataclass(frozen=True)
class CodeFacts:
    """What the checks decided, by opening tag. Nothing here is judged again."""

    #: The openings R310 relies on, each with its clear size and whose figure that is.
    escape: Mapping[str, EscapeOpening] = field(default_factory=dict)
    glazing: Mapping[str, str] = field(default_factory=dict)  #: R308.4 clause it falls under
    garage: Mapping[str, str] = field(default_factory=dict)   #: garage it joins to the house
    exits: frozenset[str] = frozenset()                       #: designated R311 egress door
    has_garage: bool = False
    #: The rule that lets a door stand without a landing on one side, in the schedule's words.
    no_landing: Mapping[str, str] = field(default_factory=dict)
    #: Assembly -> the report that lets its foam face the room.
    exposed_foam: Mapping[str, str] = field(default_factory=dict)


def code_facts(model: ResolvedModel) -> CodeFacts:
    return memo(model, "code facts", lambda: _code_facts(model))


def _code_facts(model: ResolvedModel) -> CodeFacts:
    from typehaus.checks.code.mn_residential.egress_door import designated_egress_doors
    from typehaus.checks.code.mn_residential.egress_openings import escape_openings
    from typehaus.checks.code.mn_residential.fire_separation import garage_dwelling_doors
    from typehaus.checks.code.mn_residential.foam_plastic import exposed_foam_reports
    from typehaus.checks.code.mn_residential.glazing import safety_glazing_clauses
    from typehaus.checks.registry import CheckContext
    from typehaus.model.enums import Occupancy
    from typehaus.preferences import Preferences, load_preferences, resolve_profile
    from typehaus.preferences.print_layout import PrintLayoutError

    root = model.plan.source_root
    try:
        preferences = load_preferences(Path(root)) if root else Preferences()
    except PrintLayoutError:
        preferences = Preferences()
    ctx = CheckContext(model.plan, model, preferences, resolve_profile(preferences))
    return CodeFacts(escape_openings(ctx), safety_glazing_clauses(ctx), garage_dwelling_doors(ctx),
                     frozenset(door.tag for door in designated_egress_doors(ctx)),
                     any(r.occupancy == Occupancy.GARAGE.value for r in model.rooms),
                     _no_landing(ctx), exposed_foam_reports(ctx))


def escape_words(model: ResolvedModel) -> dict[str, str]:
    """What a plan calls each opening R310 relies on: ``Escape`` where it is shown to pass,
    else the open item that settles it."""
    return {tag: "Escape" if found.good else item_ref(CLEAR_SIZE).capitalize()
            for tag, found in code_facts(model).escape.items()}


def _no_landing(ctx) -> dict[str, str]:
    """Read off ``code.R311_3_exterior_landing``'s own passes."""
    from typehaus.checks.code.mn_residential.egress import exterior_door_landing

    said = {}
    for finding in exterior_door_landing(ctx):
        tag = finding.message.split()[0]
        if "needs no exterior landing" in finding.message:
            said[tag] = "No landing needed outside: steps under 30\" high, MN R311.3.2"
        elif "with no top landing" in finding.message:
            said[tag] = ("Swings clear of the inside steps, so no landing is needed: "
                         "R311.7.6 exception")
    return said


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
            name = room_name(model, room.tag)
            names.append(f"Attic above {name}" if _over_ceiling(model, wall, opening, room)
                         else name)
        elif side == outdoors:
            names.append(room_name(model, beyond) if beyond else OUTSIDE)
        else:
            names.append(_stair_beside(model, wall, opening, side))
    return names[0], names[1]


def _over_ceiling(model, wall, opening, room) -> bool:
    """Whether the opening's sill is above the room's flat ceiling: a dormer in the attic."""
    found = [c.z0_m for c in model.ceilings if c.room_ref == room.tag]
    return bool(found) and None not in found \
        and wall.base_ref_z_m + opening.sill_m >= max(found)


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
    near = f", by {room_name(model, min(rooms)[1])}" if rooms else ""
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
    wall = model.wall(opening.host_wall)
    if opening.hand.hinge is None or wall is None:
        return None
    (sx, sy), (ex, ey) = wall.axis[0], wall.axis[1]
    toward = (sx - ex, sy - ey) if opening.flip_hinge else (ex - sx, ey - sy)
    nx, ny = compass.wall_outward_normal(wall, model)
    right = toward[0] * -ny + toward[1] * nx > 0
    return ("Right" if right else "Left",
            FACE_NAMES[compass.facade_name(toward, model.plan.project.site)])


# --- details --------------------------------------------------------------------------


IN_SECTION = "In section"
FULL_SET = "Full set"


@dataclass(frozen=True)
class DetailRefs:
    """Printed references; ``FULL_SET`` for a detail this set leaves out, ``IN_SECTION`` for a
    head or sill with no enlargement of its own, a dash where nothing draws the opening."""

    section: str = NONE
    head: str = NONE
    sill: str = NONE


def detail_refs(model: ResolvedModel) -> dict[str, DetailRefs]:
    """Opening tag -> where the details of its wall and kind of opening are drawn. A liner
    wall's exterior head and sill are the standard wall's it borrows (``borrowed_detail``)."""
    from typehaus.emit.draw.detail_components.opening_cover import borrowed_detail
    from typehaus.emit.draw.detail_derive import derive_detail_slices
    from typehaus.resolve.detail_keys import detail_keys

    index = view_index(model)
    claimed = {item.condition_key: item.tag for item in model.plan.elements_of_kind("Slice")
               if getattr(item, "condition_key", None)}
    derived = {item.key: item for item in derive_detail_slices(model)}
    printed: dict[str, DetailRefs] = {}

    def cite(view_id: str) -> str:
        if view_id not in index.known:
            return ""
        return index.cite(view_id) or FULL_SET

    def refs(key: str) -> DetailRefs:
        view = f"detail.{claimed.get(key, key)}"
        section = cite(view)
        if not section:
            return DetailRefs()
        borrowed = borrowed_detail(model, derived[key]) if key in derived else None
        parts = [cite(f"{view}.{part}")
                 or (cite(f"detail.{borrowed.key}.{part}") if borrowed is not None else "")
                 or (FULL_SET if section == FULL_SET else IN_SECTION)
                 for part in ("head", "sill")]
        return DetailRefs(section, *parts)

    out: dict[str, DetailRefs] = {}
    for condition, key, _kind in detail_keys(model):
        if condition.kind.value != "opening_perimeter":
            continue
        if key not in printed:
            printed[key] = refs(key)
        out.update(dict.fromkeys(condition.element_tags, printed[key]))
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


def unchosen_cells(columns: tuple[str, ...], rows: Iterable[tuple[str, ...]], key: str,
                   ) -> tuple[tuple[str, ...], ...]:
    """The type rows, a dash under PRODUCT as the open item of ``key``."""
    at = columns.index("PRODUCT") if "PRODUCT" in columns else -1
    return tuple(tuple(open_cell(key, NONE) if i == at and cell == NONE else cell
                       for i, cell in enumerate(row)) for row in rows)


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


def located(model: ResolvedModel, pairs: Iterable[tuple], alike: int, column: int,
            noun: str) -> list[tuple]:
    """``(opening, row)`` pairs. Rows with the same first ``alike`` cells that then differ take
    a place in ``column``: ``BED, north wall, east unit``."""
    groups: dict[tuple, list[tuple]] = {}
    for opening, row in pairs:
        groups.setdefault(row[:alike], []).append((opening, row))
    out = []
    for group in groups.values():
        if len({row for _opening, row in group}) == 1:
            out += group
            continue
        pairs_of = {opening.tag: (opening, row) for opening, row in group}
        for tag, place in _ranked(model, [opening for opening, _row in group], noun):
            opening, row = pairs_of[tag]
            out.append((opening, (*row[:column], f"{row[column]}, {place}", *row[column + 1:])))
    return out


def _ranked(model, openings, noun: str) -> list[tuple[str, str]]:
    """``(tag, "north wall, east unit")``, the wall alone where it has one of them; from the
    north or west along the wall, and one over another from the lower."""
    walls: dict[str, list] = {}
    for opening in openings:
        walls.setdefault(facade(model, opening), []).append(opening)
    out = []
    for wall, group in walls.items():
        on = "" if wall == NONE else f"{wall.lower()} wall"
        if len(group) == 1 and on:
            out.append((group[0].tag, on))
        else:
            out += [(tag, ", ".join(filter(None, (on, place))))
                    for tag, place in _along(model, group, noun)]
    return out


def _along(model, openings, noun: str) -> list[tuple[str, str]]:
    at = {o.tag: opening_center(model.wall(o.host_wall), o) for o in openings}
    spread = [max(p[i] for p in at.values()) - min(p[i] for p in at.values()) for i in (0, 1)]
    if max(spread) < _STACKED_M:
        order = sorted(openings, key=lambda o: o.sill_m)
        first, last = "lower", "upper"
    else:
        axis = 0 if spread[0] >= spread[1] else 1
        order = sorted(openings, key=lambda o: at[o.tag][axis])
        first, last = (FACE_NAMES[compass.facade_name(
            (sign, 0.0) if axis == 0 else (0.0, sign), model.plan.project.site)]
            for sign in (-1.0, 1.0))
        if last in ("north", "west"):
            order, first, last = order[::-1], last, first
    if len(order) > 3:
        return [(o.tag, f"{noun} {n} from {first}") for n, o in enumerate(order, 1)]
    names = {1: [first], 2: [first, last]}.get(len(order), [first, "middle", last])
    return [(o.tag, f"{name} {noun}") for o, name in zip(order, names, strict=True)]


def with_content(columns: tuple[str, ...], rows: Iterable[tuple],
                 blank: Mapping[str, tuple] | None = None,
                 ) -> tuple[tuple[str, ...], tuple[tuple, ...]]:
    """The table without its columns of dashes; ``blank`` adds a column's other empty words."""
    rows = tuple(rows)
    kept = [i for i, name in enumerate(columns)
            if any(row[i] not in (NONE, "", *(blank or {}).get(name, ())) for row in rows)]
    return (tuple(columns[i] for i in kept), tuple(tuple(row[i] for i in kept) for row in rows))


def counted(rows: Iterable[tuple]) -> list[tuple[int, tuple]]:
    """Rows alike in every column as one, with how many."""
    seen: dict[tuple, int] = {}
    for row in rows:
        seen[row] = seen.get(row, 0) + 1
    return [(count, row) for row, count in seen.items()]
