"""A-605's guards, handrails and escape ladders: where each stands, in words, and what it
measures. Rails alike in every respect at one place are one row."""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable
from types import SimpleNamespace

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.elevation import FACE_NAMES
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.opening_facts import NONE, product_name, short_name
from typehaus.emit.draw.typography import and_list, feet_inches_8th, inches_fraction
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence, storey_name, tag_words
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve import compass
from typehaus.resolve.geometry_walls import wall_top_at
from typehaus.resolve.model import ResolvedModel

#: The open items of rails nobody has chosen a product for.
POST_MOUNT, HANDRAIL = "guard.post_mount", "guard.handrail"

_AT_STAIR_M = 0.6    #: a guard this near a stair's outline guards its well
_ON_DECK_M = 0.6
_MOUNTS = {"surface": "Post on the floor", "fascia": "Post on the fascia",
           "wall": "Wall brackets", "post": "Brackets on the guard posts"}
_SIDES = ("north", "east", "south", "west")


def ft_text(length_m: float) -> str:
    return feet_inches_8th(length_m / M_PER_IN)


def in_text(length_m: float) -> str:
    return inches_fraction(round(length_m / M_PER_IN * 16) / 16)


def stair_name(model: ResolvedModel, stair) -> str:
    """``Basement to main floor``; a few steps on one level take their own word."""
    court = next((w for w in getattr(model, "window_wells", ())
                  if w.cast is not None and w.cast.steps_ref == stair.tag), None)
    if court is not None:
        return f"{court.name} steps"
    if stair.storey != stair.to_storey:
        return f"{storey_name(stair.storey)} to {storey_name(stair.to_storey).lower()}"
    around = Polygon(stair.outline).representative_point()
    room = next((r.tag for r in model.rooms if r.storey == stair.storey
                 and len(r.clear_face) >= 3 and Polygon(r.clear_face).covers(around)), None)
    return f"{sentence(room_name(model, room).lower() if room else tag_words(stair.tag))} steps"


# --- guards ---------------------------------------------------------------------------


def _path(railing) -> LineString:
    return LineString([p.xy_m for p in railing.path])


def _floor_z(model, railing) -> float:
    return model.plan.storey(_storey(model, railing)).elevation.meters \
        if railing.fascia_ref else railing.base_elevation.meters


def _storey(model, railing) -> str:
    return next((s.tag for s in model.plan.storeys
                 if any(e.tag == railing.tag for e in model.plan.storey_elements(s.tag))), "")


def rail_place(model: ResolvedModel, railing) -> str:
    """Where a rail stands, in the words of A-605."""
    return _place(model, railing)[0]


def _place(model, railing) -> tuple[str, Polygon | None]:
    """The stair, deck or floor a rail stands at, and the shape its sides are read against."""
    if railing.serves_stair:
        stair = next((s for s in model.stairs if s.tag == railing.serves_stair), None)
        if stair is not None:
            return f"{stair_name(model, stair)}" + (
                "" if stair.storey == stair.to_storey else " stair"), Polygon(stair.outline)
    path, z = _path(railing), _floor_z(model, railing)
    storey = _storey(model, railing)
    decks = sorted(((Polygon(f.deck_outline).distance(path), abs(f.deck_z1_m - z), f.tag,
                     Polygon(f.deck_outline)) for f in model.floors
                    if len(f.deck_outline) >= 3 and f.storey == storey), key=lambda d: d[:3])
    indoors = any(r.storey == storey for r in model.rooms)
    if not indoors:
        if decks and decks[0][0] < _ON_DECK_M:
            return sentence(tag_words(decks[0][2])), decks[0][3]
        return storey_name(storey), None
    for stair in model.stairs:
        well = Polygon(stair.outline)
        if stair.to_storey == storey and well.distance(path) < _AT_STAIR_M:
            return f"{storey_name(storey)}, at the stair well", well
    return f"{storey_name(storey)}, open edge", None


def _sides(model, railing, shape: Polygon | None) -> set[str]:
    """The sides of ``shape`` the rail runs along, by true compass."""
    if shape is None:
        return set()
    x0, y0, x1, y1 = shape.bounds
    found = set()
    points = [p.xy_m for p in railing.path]
    longest = max(math.dist(a, b) for a, b in zip(points, points[1:], strict=False))
    for a, b in zip(points, points[1:], strict=False):
        if math.dist(a, b) < 0.25 * longest:
            continue
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        across = ((1.0, 0.0) if x > (x0 + x1) / 2 else (-1.0, 0.0)) \
            if abs(b[1] - a[1]) > abs(b[0] - a[0]) else \
            ((0.0, 1.0) if y > (y0 + y1) / 2 else (0.0, -1.0))
        found.add(FACE_NAMES[compass.facade_name(across, model.plan.project.site)].lower())
    return found


def _listed(sides: Iterable[str]) -> str:
    names = [s for s in _SIDES if s in sides]
    if not names:
        return NONE
    return sentence(and_list(names))


def _rail_faces(model: ResolvedModel, railing) -> tuple[float, float | None, float]:
    """(top of top rail, underside of bottom rail or None, authored height) above the walking
    surface or the nosings, from the inputs ``resolve_railing`` hands ``rail_rises``."""
    from typehaus.resolve.railings.frame import rail_rises
    from typehaus.resolve.railings.parts import railing_type, resolve_parts

    stair = railing.serves_stair is not None
    rail_h = (railing.top_height if stair and railing.top_height is not None
              else railing.height).meters
    product = railing_type(model.plan.library, railing)
    fascia = product.fascia_mount if product is not None and railing.mount == "fascia" else None
    surface = product.surface_mount if product is not None and railing.has_surface_mounts \
        else None
    detailed = fascia or surface
    bottom = detailed.bottom_clearance.meters if detailed else 0.0
    if surface is not None and stair:
        bottom = surface.stair_bottom_clearance.meters
    parts = resolve_parts(model, railing)
    rises = rail_rises(railing, parts, rail_h, bottom, detailed is not None)
    half = parts.rail_section_m / 2
    return rises[0] + half, (rises[-1] - half if len(rises) > 1 else None), rail_h


def _largest_opening(model: ResolvedModel, railing, guards) -> float | None:
    from typehaus.checks.code.residential.fall_protection import largest_drawn_opening_m

    guard = guards.get(railing.tag)
    if guard is None or railing.infill in (None, "panel") or railing.role == "handrail":
        return None
    return largest_drawn_opening_m(SimpleNamespace(model=model, plan=model.plan), guard)


def guard_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    from typehaus.resolve.guard_lines import guard_lines
    from typehaus.resolve.railings import guard_post_stations

    guards = {g.tag: g for g in guard_lines(model.plan)}
    names = {t.tag: short_name(t.name) for t in model.plan.library.railing_types}
    posts: dict[str, int] = defaultdict(int)
    for solid in model.solids:
        if solid.category == "railing" and solid.host_ref and "-POST" in solid.tag:
            posts[solid.host_ref] += 1
    alike: dict[tuple, dict] = {}
    for railing in model.plan.elements_of_kind("Railing"):
        place, shape = _place(model, railing)
        top, bottom, _authored = _rail_faces(model, railing)
        stations = guard_post_stations(model.plan.library, railing)
        pitch = max((math.dist(a, b) for a, b in zip(stations, stations[1:], strict=False)),
                    default=0.0)
        ends = {sentence(str(getattr(t, "value", t)).replace("_", " "))
                for t in (railing.start_termination, railing.end_termination) if t}
        key = (place, railing.role, names.get(railing.type_ref or "", NONE),
               _MOUNTS.get(railing.mount, sentence(railing.mount.replace("_", " "))),
               in_text(top), in_text(bottom) if bottom is not None else NONE,
               " / ".join(sorted(ends)) or NONE, railing.infill == "panel")
        row = alike.setdefault(key, {"sides": set(), "length": 0.0, "posts": 0, "pitch": 0.0,
                                     "opening": 0.0})
        row["sides"] |= _sides(model, railing, shape)
        row["length"] += _path(railing).length
        row["posts"] += posts.get(railing.tag, 0)
        row["pitch"] = max(row["pitch"], pitch)
        row["opening"] = max(row["opening"], _largest_opening(model, railing, guards) or 0.0)
    rows = []
    for key in sorted(alike, key=lambda k: (k[0], k[1])):
        place, role, name, mount, top_text, bottom_text, ends_text, panel = key
        row = alike[key]
        rows.append((
            place, _listed(row["sides"]), sentence(role.replace("_", " ")), name, mount,
            f"{row['length'] / M_PER_FT:.1f} LF", top_text, bottom_text,
            str(row["posts"]) if row["posts"] else NONE,
            ft_text(row["pitch"]) if row["pitch"] else NONE,
            "Solid panel" if panel else in_text(row["opening"]) if row["opening"] else NONE,
            ends_text))
    return tuple(rows)


GUARD_COLUMNS = ("WHERE", "SIDE", "USE", "RAIL", "MOUNTED BY", "LENGTH IN PLAN", "TOP OF RAIL",
                 "GAP UNDER RAIL", "POSTS", "SUPPORTS, MAX C/C", "WIDEST OPENING", "ENDS")


# --- escape ladders -------------------------------------------------------------------

LADDER_COLUMNS = ("WHERE", "SERVES", "PRODUCT", "OVERALL HEIGHT", "RUNGS", "FIRST RUNG",
                  "CLEAR WIDTH", "RUNG TO WALL", "WAY OFF", "HAND HOLD ABOVE EXIT", "RATED LOAD")
_EXITS = {"top": "Over the top", "side_step": "To the side", "hatch": "Through a floor hatch"}


def _ladders(model: ResolvedModel) -> list:
    types = {t.tag: t for t in model.plan.library.furniture_types if t.ladder is not None}
    return [(s.tag, e, types[e.type_ref]) for s in model.plan.storeys
            for e in model.plan.storey_elements(s.tag)
            if e.element_kind == "Furniture" and e.type_ref in types]


def ladder_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    from typehaus.emit.draw.foundation_marks import foundation_marks

    rows = []
    for storey, item, kind in _ladders(model):
        spec = kind.ladder
        hung = item.location.attachment if item.location is not None else None
        mark = foundation_marks(model).wall.get(getattr(hung, "wall_ref", ""), "")
        sheet = view_index(model).cite("foundation.plan")
        where = (f"On wall {mark}" + (f", {sheet}" if sheet else "")) if mark else \
            room_name(model, item.room) if item.room else storey_name(storey)
        rows.append((
            where, _serves(model, storey), product_name(model, kind.product_ref),
            ft_text(kind.height.meters),
            f"{spec.rung_count} at {in_text(spec.rung_spacing.meters)}",
            in_text(spec.first_rung_height.meters), in_text(spec.rung_inside_width.meters),
            in_text(spec.rung_projection.meters), _EXITS[spec.exit],
            in_text(_hand_hold_m(model, item, kind)),
            f"{spec.rated_load_lb:,.0f} lb"))
    return tuple(rows)


def _hand_hold_m(model: ResolvedModel, item, kind) -> float:
    """What stands above the exit: over the host wall's top, else (a ladder that ends below
    it, or has no wall) over the top rung."""
    spec = kind.ladder
    hung = item.location.attachment if item.location is not None else None
    wall = model.wall(hung.wall_ref) if hung is not None and spec.exit != "hatch" else None
    body = next((o for o in model.canvas_objects if o.uid == item.uid), None)
    if wall is not None and body is not None and body.body_z1_m is not None:
        above = body.body_z1_m - wall_top_at(wall, *body.position)
        if above > 0:
            return above
    return kind.height.meters - spec.top_rung_height.meters


def _serves(model: ResolvedModel, storey: str) -> str:
    """The escape opening at the ladder's foot level, where there is only one."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.opening_facts import code_facts

    levels = {s.tag: s.elevation.meters for s in model.plan.storeys}
    marks = opening_type_marks(model)
    found = {(o.place, tag) for tag, o in code_facts(model).escape.items()
             if o.place in levels and abs(levels[o.place] - levels[storey]) < 0.3}
    if len(found) != 1:
        return NONE
    level, tag = found.pop()
    opening = next(o for o in model.openings if o.tag == tag)
    kind = "door" if opening.is_door else "window"
    return f"{storey_name(level)} escape {kind} {marks.get(tag, '')}".strip()


def ladder_tables(model: ResolvedModel) -> list[ScheduleTable]:
    rows = ladder_rows(model)
    if not rows:
        return []
    return [ScheduleTable("ESCAPE LADDER", LADDER_COLUMNS, rows, notes=(
        "Permanently fixed to the wall and usable with the escape door or window fully open "
        "(IRC R310.2.3.1): rungs at least 12\" wide, at least 3\" clear of the wall, no more "
        "than 18\" on center.",))]

