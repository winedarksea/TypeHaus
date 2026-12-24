"""A-605: the stair and guard schedule (S1-103, S3-107), every number off the resolved model.

Risers, goings, nosings, widths and landings are the stair's own members; headroom is the
measure ``code.R311_7_2_stair_headroom`` makes. Guards and ladders: ``guard_schedule``.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable

from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, open_items_table
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.guard_schedule import (  # noqa: F401 — _rail_faces is A-606's
    GUARD_COLUMNS,
    _rail_faces,
    ft_text,
    guard_rows,
    in_text,
    ladder_rows,
    ladder_tables,
    stair_name,
)
from typehaus.emit.draw.schedules.opening_facts import NONE, counted
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.schedules.stringer_rows import stringer_items, stringer_tables
from typehaus.emit.draw.typography import clear_height
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import tag_words
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel


def _flights(stair) -> list[int]:
    """Tread count per straight flight, in key order (``tread-lower-*``, ``tread-upper-*``)."""
    counts: dict[str, int] = defaultdict(int)
    for member in stair.members:
        if member.category == "tread":
            counts[member.child_key.rsplit("-", 1)[0]] += 1
    return [counts[key] for key in sorted(counts)]


def _landings(stair) -> list:
    return sorted((m for m in stair.members if m.category == "landing"),
                  key=lambda m: (m.z1_m, m.child_key))


def _headroom(model: ResolvedModel, stair, overhead) -> tuple[float, str] | None:
    found = least_headroom(model, stair, overhead)
    return found and found[:2]


def least_headroom(model: ResolvedModel, stair, overhead,
                   here: Callable[[float, float], bool] = lambda _x, _y: True,
                   ) -> tuple[float, str, tuple[float, float, float] | None] | None:
    """The worst plumb clearance over the walking line, what sets it and the point it stands on:
    the samples, index and run clearances ``code.R311_7_2_stair_headroom`` grades, ``here``."""
    from typehaus.checks.code.mn_residential.spiral_headroom import measure_headroom
    from typehaus.checks.code.mn_residential.stairs import _walk_samples
    from typehaus.resolve.stair_headroom import run_clearances
    from typehaus.resolve.stairs.walkline import (
        flight_walklines,
        headroom_stations,
        walkline_z_at,
    )

    if stair.spiral is not None:
        low = min(measure_headroom(model, stair).clearances,
                  key=lambda c: c.height_m, default=None)
        return None if low is None else (low.height_m, low.under, None)
    worst: tuple[float, str, tuple[float, float, float]] | None = None
    lines = flight_walklines(stair)
    for stations in headroom_stations(stair).values():
        for x, y, z in _walk_samples(stations):
            if not here(x, y):
                continue
            lowest = overhead.lowest_above(x, y, z)
            if lowest is not None and (worst is None or lowest.z_m - z < worst[0]):
                worst = (lowest.z_m - z, lowest.tag, (x, y, z))
    for tag, (clearance, (x, y)) in memo(
            model, ("run clearances", stair.tag), lambda: run_clearances(model, stair)).items():
        if here(x, y) and (worst is None or clearance < worst[0]):
            foot = walkline_z_at(lines, (x, y), _LATERAL_M)
            worst = (clearance, tag, (x, y, foot) if foot is not None else None)
    return worst


_LATERAL_M = 1.5   #: across a flight from its walking line, at most

STAIR_COLUMNS = ("STAIR", "SHAPE", "RISERS", "RISER", "TOTAL RISE", "FROM EL.", "TO EL.", "TREADS",
                 "GOING", "TREAD", "NOSING", "RUN", "WIDTH", "LANDING LEVELS", "LEAST HEADROOM",
                 "UNDER", "HANDRAILS")
_SHAPES = {"straight": "Straight", "u_split_landing": "U, landing in two levels",
           "u_level_landing": "U, level landing", "spiral": "Spiral, bought kit",
           "right_angle_winder": "L, winders"}


def _overhead_words(model: ResolvedModel, tag: str) -> str:
    """What stands lowest over a stair, in words."""
    from typehaus.emit.draw.plan_labels import room_name
    from typehaus.emit.draw.view_titles import roof_name, sentence, storey_name

    if any(roof.tag == tag for roof in model.roofs):
        return roof_name(model, tag)
    room = tag.removeprefix("CEIL-")
    if room != tag and any(r.tag == room for r in model.rooms):
        return f"Ceiling, {room_name(model, room).lower()}"
    floor = next((f for f in model.floors if f.tag == tag), None)
    if floor is not None:
        if any(r.storey == floor.storey for r in model.rooms):
            return f"{storey_name(floor.storey)} above"
        return sentence(f"{tag_words(tag)} above")
    kind = getattr(model.plan.by_tag(tag), "element_kind", "")
    return {"PipeRun": "Pipe", "DuctRun": "Duct", "Soffit": "Soffit", "Beam": "Beam",
            "ConduitRun": "Conduit", "Stair": "Stair above"}.get(kind, "Structure above")


def _handrails(model: ResolvedModel, stair) -> str:
    rails = sum(r.serves_stair == stair.tag and r.role in ("handrail", "guard_and_handrail")
                for r in model.plan.elements_of_kind("Railing"))
    if rails:
        return "Both sides" if rails > 1 else "One side"
    return "In the kit" if stair.spiral is not None and stair.spiral.rail else NONE


def stair_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    from typehaus.resolve.overhead import OverheadIndex

    overhead = OverheadIndex(model)
    rows = []
    for stair in model.stairs:
        base = (stair.base_elevation_m if stair.base_elevation_m is not None
                else model.plan.storey(stair.storey).elevation.meters)
        top = (stair.arrival_elevation_m if stair.arrival_elevation_m is not None
               else model.plan.storey(stair.to_storey).elevation.meters)
        flights = _flights(stair)
        treads = " + ".join(str(n) for n in flights)
        width = max((m.length_m for m in stair.members if m.category == "tread"), default=0)
        run = " + ".join(ft_text(n * stair.going_depth_m) for n in flights)
        going = in_text(stair.going_depth_m)
        if stair.spiral is not None:
            treads, run = str(stair.spiral.tread_count), NONE
            going += " at the walk line"
            width = stair.spiral.published_width_m
        if stair.winder_count:
            treads += f" + {stair.winder_count} winders"
            run += " + winders"
        levels = len({round(m.z1_m, 4) for m in _landings(stair)})
        headroom = _headroom(model, stair, overhead)
        nosing = stair.nosing_depth_m
        rows.append((
            stair_name(model, stair), _SHAPES.get(stair.layout, stair.layout.replace("_", " ")),
            str(stair.riser_count), in_text(stair.riser_height_m),
            dim_text((top - base) / M_PER_IN),
            ft_text(base), ft_text(top), treads, going, in_text(stair.tread_depth_m),
            in_text(nosing) if nosing > 1e-4 else "None", run, ft_text(width),
            str(levels) if levels else NONE,
            clear_height(headroom[0] / M_PER_IN) if headroom else "Open above",
            _overhead_words(model, headroom[1]) if headroom else NONE,
            _handrails(model, stair)))
    return tuple(rows)


def landing_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    """One row to a level; a level landing framed in like halves is one row of two."""
    rows = []
    for stair in model.stairs:
        found = _landings(stair)
        levels = sorted({round(m.z1_m, 3) for m in found})
        for member in found:
            level = levels.index(round(member.z1_m, 3))
            name = "Landing" if len(levels) == 1 else ("Lower", "Upper")[level] \
                if len(levels) == 2 else str(level + 1)
            rows.append((stair_name(model, stair), name, ft_text(member.z1_m),
                         ft_text(member.length_m), ft_text(cross_section(member.profile).width_m)))
    return tuple((*row[:3], str(count), *row[3:]) for count, row in counted(rows))


def _notes(model: ResolvedModel) -> tuple[str, ...]:
    index = view_index(model)
    guards = any(e.element_kind == "Railing" and e.role != "handrail"
                 for e in model.plan.all_elements())
    found = [f"{text.format(ref)}." for text, ref in (
        ("Guard and handrail hardware: {}", index.cite("schedule.hardware")),
        ("Typical guard bays: {}" if guards else "Handrail sections: {}",
         index.elsewhere("detail.guards", "schedule.stairs"))) if ref]
    spiral = "; spiral stair R311.7.10.1" if any(s.spiral for s in model.stairs) else ""
    return (
        "Elevations are finished surfaces, measured from the main floor level, 0'-0\".",
        "Total rise is finished floor to finished floor. All risers of a stair are equal "
        "(IRC R311.7.5.1): divide the total rise by the number of risers. The riser listed is "
        "that figure to the nearest 1/16 inch.",
        "Going: nosing to nosing. Tread: the depth of the board. Run: the goings of each flight. "
        "Width: the length of the tread.",
        "Headroom: the least height straight up from the line of the nosings or a landing "
        f"(IRC R311.7.2{spiral}).",
        "Top of rail: above the floor, or above the nosings on a stair. "
        + ("Guards: IRC R312.1.2. " if guards else "") + "Handrails: IRC R311.7.8.1.",
        *(("Widest opening: the widest gap in the guard as drawn. A 4\" ball must not pass "
           "(IRC R312.1.3).",) if guards else ()),
        *found)


def _open_items(model: ResolvedModel) -> list[OpenItem]:
    from typehaus.emit.draw.guard_detail import guard_open_items

    items = stringer_items(model)
    if ladder_rows(model):
        items.append(OpenItem(
            "Escape ladder: the maker's data sheet must confirm the rung width, the rung "
            "spacing, the clearance to the wall, the rated load and the wall anchors.",
            "Ladder supplier, before ordering"))
    if any(stair.spiral is not None for stair in model.stairs):
        items.append(OpenItem(
            "Spiral stair: the maker's shop drawing must confirm the rise, the tread at the "
            "walk line, the headroom and the floor anchor.",
            "Stair supplier, before ordering"))
    return [*items, *guard_open_items(model)]


def stair_schedule_tables(model: ResolvedModel) -> list[ScheduleBlock]:
    tables: list[ScheduleBlock] = [ScheduleTable("STAIR SCHEDULE", STAIR_COLUMNS,
                                                 stair_rows(model))]
    tables += stringer_tables(model)
    if landings := landing_rows(model):
        tables.append(ScheduleTable(
            "LANDINGS", ("STAIR", "LANDING", "TOP EL.", "PIECES", "DEPTH ALONG THE STAIR",
                         "WIDTH"), landings))
    if guards := guard_rows(model):
        tables.append(ScheduleTable("GUARD AND HANDRAIL SCHEDULE", GUARD_COLUMNS, guards))
    tables += ladder_tables(model)
    tables.append(NoteBlock("STAIR AND GUARD NOTES", _notes(model)))
    gaps = open_items_table(model, _open_items(model))
    return [*tables, gaps] if gaps is not None else tables


def has_stair_schedule(model: ResolvedModel) -> bool:
    return bool(model.stairs)


def write_stair_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                         page: int = 0) -> None:
    """A-605 (and its continuations)."""
    write_tables(pdf, model, number, name, stair_schedule_tables(model), page)
