"""The words beside the plan: its openings, its notes, and the key to its marks."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from functools import partial
from typing import TYPE_CHECKING

from shapely.geometry import box

from typehaus.emit.draw.floor_sheet.canvas import NAME, TAG, Canvas, pill
from typehaus.emit.draw.floor_sheet.equipment import pipe_ring
from typehaus.emit.draw.floor_sheet.features import CASEWORK, FURNITURE, OVERHEAD
from typehaus.emit.draw.floor_sheet.garage_board import garage_board_note
from typehaus.emit.draw.floor_sheet.labels import (
    ALARMS,
    PILL_H_IN,
    SYMBOL,
    alarm_glyph,
    hatches_on,
)
from typehaus.emit.draw.floor_sheet.walls import (
    BEARING_FILL,
    CONCRETE_FILL,
    WALL_FILL,
    cut_walls,
    floor_z,
)
from typehaus.emit.draw.garage_separation import separation_note
from typehaus.emit.draw.lineweights import CUT, LIGHT
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.plan_attic_access import hatch_note
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.siteplan_beds import drop_note
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.model.enums import PipeSystem
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.stone_pieces import inches_text

if TYPE_CHECKING:
    from typehaus.emit.draw.floor_sheet.part import Part

_OPERATION = {"double_swing": "Pair, swing", "bypass": "Bypass sliding", "overhead": "Overhead",
              "tilt_turn": "Tilt-turn", "fixed": "Fixed", "pocket": "Pocket sliding",
              "slide": "Sliding"}
_ROW_IN = 0.24


def opening_blocks(model: ResolvedModel, shown: Iterable, escapes: Mapping[str, str],
                   ) -> list[ScheduleBlock]:
    """One row a mark drawn on this sheet, its rough opening as the schedules size it."""
    from typehaus.emit.draw.schedules.openings import mark_key, size_pair

    marks, index = opening_type_marks(model), view_index(model)
    types = {t.tag: t for t in (*model.plan.library.door_types, *model.plan.library.window_types)}
    exits = {e.tag for e in model.plan.elements_of_kind("Door") if getattr(e, "egress", False)}
    rows: dict[str, list] = {}
    for opening in shown:
        rows.setdefault(marks[opening.tag], []).append(opening)
    blocks: list[ScheduleBlock] = []
    for title, door, where in (("DOORS ON THIS SHEET", True, "schedule.doors"),
                               ("WINDOWS ON THIS SHEET", False, "schedule.windows")):
        body = []
        for mark in sorted((m for m, o in rows.items() if o[0].is_door is door), key=mark_key):
            first = rows[mark][0]
            sizing = first.sizing
            size = (sizing.rough_w_m, sizing.rough_h_m) if sizing else (first.width_m,
                                                                        first.height_m)
            kind = getattr(types.get(first.type_ref), "operation", None)
            word = str(getattr(kind, "value", kind or "")).lower()
            tags = {o.tag for o in rows[mark]}
            note = _remarks(tags, exits, escapes)
            body.append((mark, str(len(tags)),
                         _OPERATION.get(word, word.replace("_", " ").capitalize()),
                         size_pair(*size, 16).replace(" ", "\u00a0"), note))
        if body:
            ref = index.cite(where)
            heads = ("Mark", "Qty", "Type", "Rough\u00a0opening", "Remarks")
            if not any(row[-1] for row in body):
                heads, body = heads[:-1], [row[:-1] for row in body]
            blocks.append(ScheduleTable(
                title, heads, tuple(body),
                notes=(f"Width × height. Full schedule: {ref}.",) if ref else ()))
    return blocks


def _remarks(tags: set[str], exits: set[str], escapes: Mapping[str, str]) -> str:
    """``Exit`` or ``Escape``, how many of the mark where not all are; one whose size is not
    shown to pass is an escape window still open, never plainly ``Escape``."""
    if tags & exits:
        said = {"Exit": tags & (exits | set(escapes))}
    else:
        said = {}
        for tag in sorted(tags & set(escapes)):
            said.setdefault(escapes[tag], set()).add(tag)
    count = "" if len(tags) == 1 else " ({} of {})".replace(" ", "\u00a0")
    return "; ".join((word if word in ("Exit", "Escape") else f"Escape: {word.lower()}")
                     + count.format(len(of), len(tags)) for word, of in said.items())


def room_block(part: Part) -> list[ScheduleBlock]:
    """What the plan had no room to letter in its small rooms."""
    heads, rows = ("Room", "Area", "Ceiling", "Enlarged plan"), part.rooms
    if all(row[-1] == "-" for row in rows):
        heads, rows = heads[:-1], tuple(row[:-1] for row in rows)
    return [ScheduleTable("SMALL ROOMS ON THIS SHEET", heads, rows)] if rows else []


def _framed_over(house: ResolvedModel, shown: Iterable, storey: str) -> str:
    """The framing sheets of what the walls of ``storey`` carry: a framing plan draws the walls
    below it, so the ones that schedule the headers over ``shown``, else (concrete walls have
    none) the floors that bear on the storey."""
    index, tags = view_index(house), {opening.tag for opening in shown}
    level = {storey, *house.plan.level_of(storey)}
    drawn = {view_id: memo(house, ("walls_below", view_id), partial(_walls_below, house, view_id))
             for view_id in index.refs if view_id.startswith(("framing.", "roof_framing."))}
    return index.span(v for v, (headed, _on) in drawn.items() if headed & tags) or index.span(
        v for v, (_headed, on) in drawn.items() if on & level)


def _walls_below(house: ResolvedModel, view_id: str) -> tuple[frozenset[str], frozenset]:
    """The openings whose headers a framing plan schedules, and the storeys its floors bear on."""
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.framing_levels import framed_levels
    from typehaus.emit.draw.roof_framing_level import roof_frame

    family, _, name = view_id.partition(".")
    if family == "framing":
        levels = framed_levels(model_at_level(house, name), name)
        headers = [row for level in levels for row in level.headers]
        on = frozenset(level.bearing_storey for level in levels)
    else:
        frame = roof_frame(house, name.split("+"))
        headers, on = frame.headers if frame is not None else (), frozenset()
    return frozenset(tag for _wall, _member, tag in headers), on


def note_block(model: ResolvedModel, part: Part, garage: bool, storey: str,
               house: ResolvedModel, split: bool = False) -> NoteBlock:
    index, alarms, walls = view_index(model), part.alarms, part.walls

    def see(text: str, *ids: str) -> str:
        found = [r for r in (index.cite(i) for i in ids) if r]
        return f"{text}: {', '.join(dict.fromkeys(found))}." if found else ""

    own, over = f"framing.{storey}", _framed_over(house, part.openings, storey)
    notes = [
        "Dimensions round the plan run from the outside face of wall sheathing or concrete to "
        "the centers of openings, and to the south or west face of the studs or concrete of "
        "inside walls. Openings in concrete and overhead doors are dimensioned to both edges."
        + (" Where a wall changes thickness, a figure across the step is from the face of one "
           "run's studs to the other's." if part.steps else "")
        + foundation_note(house, storey, part),
        ("Dimensions at an inside opening run from the nearest face of the studs beside it to "
         "the edge of its rough opening. An inside opening with none starts at those studs. A "
         "wall that stops on its own is dimensioned from the studs of the last wall it meets."
         if part.jambs else ""),
        ("Outdoor floors are dimensioned inside their edges; a deck against the house, from the "
         "sheathing." if part.decks else ""),
        "Room areas are inside finished walls. CLG is finished floor to finished ceiling.",
        f"The plan is cut {feet_inches_8th(PLAN_CUT_HEIGHT_M / M_PER_IN)} above the floor.",
        ("Smoke and carbon monoxide alarms are hard-wired with battery backup, and "
         "interconnected (IRC R314.4, R314.6, R315.5, R315.6)."
         if alarms & {"smoke", "co", "combo"} else ""),
        ("Smoke alarms are photoelectric." if alarms & {"smoke", "combo"}
         and _photoelectric(model) else ""),
        garage_board_note(house, model, storey),
        battery_note(model, storey),
        drop_note(house, storey),
        hatch_note(house, hatches_on(model, storey, part.canvas)),
        separation_note(house, storey, garage or not split),
        see("Concrete walls, footings and slabs", part.foundation) if "masonry" in walls else "",
        see("Passive radon vent", "foundation.plan") if _radon(model) and not garage else "",
        see("Stairs and guards", "schedule.stairs"),
        see("Insulation values and energy data", "general.energy"),
        see("Framing of this floor", own) if own in index.refs and not garage else "",
        f"Framing overhead, and the headers in these walls: {over}." if over else "",
    ]
    return NoteBlock("PLAN NOTES", tuple(n for n in notes if n))


def foundation_note(house: ResolvedModel, storey: str, part: Part) -> str:
    """Why the foundation plan's overall is not this one's, where the sheathing of the walls on
    the concrete stands past it."""
    from typehaus.emit.draw.foundation_geometry import structures

    where, faces = view_index(house).cite(part.foundation), part.faces
    if faces is None or not where or _over_framing(house, storey):
        return ""
    block = box(faces[0], faces[2], faces[1], faces[3])
    boxes = [s.bounds for s in structures(house)
             if s.envelope.intersection(block).area > 0.5 * s.envelope.area]
    if not boxes:
        return ""
    outer = (min(b[0] for b in boxes), max(b[2] for b in boxes),
             min(b[1] for b in boxes), max(b[3] for b in boxes))
    past = [abs(a - b) / M_PER_IN * 16.0 for a, b in zip(faces, outer, strict=True)
            if 0.5 < abs(a - b) / M_PER_IN * 16.0 < 48.0]
    if not past:
        return ""
    each = {round(v) for v in past}
    by = f" {inches_text(each.pop() / 16.0)}" if len(each) == 1 else ""
    return f" The sheathing stands{by} past the concrete, which {where} dimensions."


def _over_framing(house: ResolvedModel, storey: str) -> bool:
    """Whether the floor under ``storey`` has framed outside walls."""
    own = floor_z(house, storey)
    return any(layer.function == "cladding" for primary, _here in house.plan.levels()
               if floor_z(house, primary.tag) < own - 1.0
               for wall in cut_walls(house, primary.tag) for layer in wall.layers)


def battery_note(model: ResolvedModel, storey: str) -> str:
    """Where a storage battery stands and that it is listed, where the model says so."""
    from typehaus.checks.code.mn_residential._common import HABITABLE_OCCUPANCIES
    from typehaus.emit.draw.plan_labels import room_name
    from typehaus.model.enums import EquipmentKind

    types, rooms = model.plan.library.equipment_types, {r.tag: r for r in model.rooms}
    listed = {t.tag for t in types if getattr(t, "ul_9540_listed", False)}
    habitable = {o.value for o in HABITABLE_OCCUPANCIES}
    where = sorted({room_name(model, item.room).lower()
                    for item in model.plan.elements_of_kind("Equipment")
                    if item.kind is EquipmentKind.BATTERY and item.type_ref in listed
                    and (room := rooms.get(item.room or "")) is not None
                    and room.storey == storey and room.occupancy not in habitable})
    return (f"Battery storage is in the {' and '.join(where)}, which is not a habitable room "
            "(IRC R327.3). The unit is listed and labeled to UL 9540 (IRC R327.2)."
            if where else "")


def _photoelectric(model: ResolvedModel) -> bool:
    return all(a.smoke_sensor == "photoelectric" for a in model.plan.elements_of_kind("Alarm")
               if a.kind.value in ("smoke", "combo"))


def _radon(model: ResolvedModel) -> bool:
    return any(PipeSystem.RADON in run.systems for run in model.plan.elements_of_kind("VentRun"))


def sample_marks(model: ResolvedModel, openings: Iterable, walls: Iterable[str]) -> dict[str, str]:
    """The first door, window and wall mark on a plan, for its key."""
    from typehaus.emit.draw.schedules.openings import mark_key

    marks = opening_type_marks(model)
    found: dict[str, list[str]] = {"door": [], "window": []}
    for opening in openings:
        if opening.tag in marks:   # a bare cased opening has none
            found["door" if opening.is_door else "window"].append(marks[opening.tag])
    out = {kind: min(named, key=mark_key) for kind, named in found.items() if named}
    if wall := next(iter(walls), ""):
        out["wall"] = wall
    return out


def draw_key(c: Canvas, at: tuple[float, float], alarms: set[str],
             marks: Mapping[str, str], walls: set[str], chases: bool, pipes: bool = False,
             slopes: bool = False) -> tuple[float, float]:
    """The key to this plan's own marks, top left at ``at``; returns its size, paper inches.
    ``marks`` holds one door, window and wall mark to show, each one the plan has."""
    x, y = at
    p = c.per
    c.text((x, y - 0.1 * p), "PLAN KEY", NAME, align="left")
    y -= 0.42 * p
    middle, words = x + 0.28 * p, x + 0.68 * p
    wide = 0.0

    def row(text: str) -> None:
        nonlocal y, wide
        c.text((words, y), text, TAG, align="left")
        wide = max(wide, c.size(text, TAG)[0])
        y -= _ROW_IN * p

    def swatch(fill: str, pattern: str = "SOLID") -> None:
        shape = box(middle - 0.22 * p, y - 0.06 * p, middle + 0.22 * p, y + 0.06 * p)
        c.fill(shape, fill, pattern)
        c.line(list(shape.exterior.coords), "A-WALL", CUT, fixed=True)

    for kind, fill, pattern, text in (
            ("framed", WALL_FILL, "SOLID", "Framed wall"),
            ("bearing", BEARING_FILL, "SOLID", "Framed wall, dark core where it bears"),
            ("masonry", CONCRETE_FILL, "concrete", "Concrete or masonry")):
        if kind in walls:
            swatch(fill, pattern)
            row(text)
    if pipes:
        swatch(WALL_FILL)
        pipe_ring(c, (middle, y))
        row("Drain or vent pipe in the wall")
    over = "Cabinet or opening above" + (", or ceiling height" if slopes else "")
    for layer, line, text in ((CASEWORK, "CONTINUOUS", "Built-in cabinets, fixtures, equipment"),
                              (OVERHEAD, "DASHED", over),
                              (FURNITURE, "CONTINUOUS", "Furniture, by owner")):
        c.line([(middle - 0.22 * p, y), (middle + 0.22 * p, y)], layer, LIGHT, linetype=line)
        row(text)
    if chases:
        ring = box(middle - 0.11 * p, y - 0.08 * p, middle + 0.11 * p, y + 0.08 * p)
        x0, y0, x1, y1 = ring.bounds
        c.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "A-FLOR-PLAN", LIGHT, closed=True)
        c.line([(x0, y0), (x1, y1)], "A-FLOR-PLAN", LIGHT)
        c.line([(x0, y1), (x1, y0)], "A-FLOR-PLAN", LIGHT)
        row("Floor opening for ducts or pipes")
    for door, text in ((True, "Door mark"), (False, "Window mark")):
        if sample := marks.get("door" if door else "window"):
            c.line(pill((middle, y), 0.34 * p, PILL_H_IN * p, door), SYMBOL, LIGHT, closed=True,
                   fixed=True)
            c.text((middle, y), sample, TAG, hard=False)
            row(text)
    if sample := marks.get("wall"):
        half = max(0.17 * p, c.size(sample, TAG)[0] / 2.0 + 0.04 * p)
        c.line(list(box(middle - half, y - 0.085 * p, middle + half,
                        y + 0.085 * p).exterior.coords), SYMBOL, LIGHT, fixed=True)
        c.text((middle, y), sample, TAG, hard=False)
        row("Wall type mark")
    for kind, (letter, text) in ALARMS.items():
        if kind in alarms:
            alarm_glyph(c, (middle, y), letter)
            row(text)
    y -= 0.12 * p
    c.text((x, y - 0.1 * p), "DIMENSION KEY", NAME, align="left")
    y -= 0.40 * p
    k = 0.045 * p
    for ticks, text in (((-0.22, 0.0, 0.22), "Openings: string nearest the plan"),
                        ((-0.22, -0.06, 0.10, 0.22), "Inside walls: next string out"),
                        ((-0.22, 0.22), "Overall: outermost string")):
        c.line([(middle - 0.22 * p, y), (middle + 0.22 * p, y)], "A-ANNO-DIMS", LIGHT)
        for t in ticks:
            c.line([(middle + t * p - k, y - k), (middle + t * p + k, y + k)], "A-ANNO-DIMS",
                   LIGHT * 1.4, fixed=True)
        row(text)
    return (0.68 + wide / p, (at[1] - y) / p)


