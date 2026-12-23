"""What each mark prefix means across the whole set, and where its schedule prints.

G-003's table. A row prints only where the house has such a mark and this set lists it. A new
kind of mark takes a row here, on a prefix no row has.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.framing_levels import MEMBER_CATEGORY_TITLES
from typehaus.emit.draw.framing_marks import framing_marks
from typehaus.emit.draw.hardware_marks import FAMILIES, hardware_items
from typehaus.emit.draw.roof_framing_level import ROOF_MEMBER_CATEGORIES, member_kind
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.trade_sheet import marks as trade
from typehaus.emit.draw.view_index import ViewIndex, view_index
from typehaus.resolve.model import ResolvedModel

Marks = Callable[[ResolvedModel], Iterable[str]]


@dataclass(frozen=True)
class MarkFamily:
    prefix: str
    meaning: str
    #: View ids, or families of views (``framing``); or what finds them in a house.
    views: tuple[str, ...] | Callable[[ResolvedModel], tuple[str, ...]]
    marks: Marks


def _opening(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.plan_marks import opening_type_marks

    return opening_type_marks(model).values()


def _wall(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.floor_sheet.wall_types import typed_walls

    return (mark for mark, _type in typed_walls(model).values())


def _concrete_on(model: ResolvedModel) -> tuple[str, ...]:
    """A slab house's plans cut no concrete wall; its sections do."""
    from typehaus.emit.draw.floor_sheet.wall_types import plan_types

    cut = any(kind.letter == "CW" for primary, _here in model.plan.levels()
              for kind in plan_types(model, primary.tag).values())
    return _WALLS if cut else ("section",)


def _build_up(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.section_keys import floor_type_marks, roof_type_marks

    return (*roof_type_marks(model).values(), *floor_type_marks(model).values())


def _door_hardware(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.schedules.door_hardware import hardware_set_marks

    return hardware_set_marks(model).values()


def _countertop(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.schedules.casework import countertop_marks

    return countertop_marks(model).values()


def _foundation(model: ResolvedModel) -> Iterable[str]:
    marks = foundation_marks(model)
    return (*marks.concrete.values(), *marks.bed.values(), *marks.column.values())


def _framing(model: ResolvedModel) -> Iterable[str]:
    return framing_marks(model).values()


def _roof(model: ResolvedModel) -> Iterable[str]:
    """One stand-in a kind: the prefix is all this table reads."""
    kinds = {member_kind(member) for roof in model.roofs for member in roof.members}
    return (f"{prefix}1" for kind, prefix, _title in ROOF_MEMBER_CATEGORIES if kind in kinds)


def _hardware(model: ResolvedModel) -> Iterable[str]:
    return (item.mark for item in hardware_items(model))


def _hold_down(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.braced_wall_marks import hold_down_marks

    return hold_down_marks(model).values()


def _shear_wall(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.braced_wall_marks import line_marks

    return (mark for mark in line_marks(model).values() if mark.startswith("SW"))


def _drain(model: ResolvedModel) -> Iterable[str]:
    from typehaus.emit.draw.trade_sheet.drainage import drain_marks

    return drain_marks(model).values()


def _of(marks: Callable[[ResolvedModel], dict]) -> Marks:
    return lambda model: marks(model).values()


_FOUNDATION = ("foundation.plan",)
_FRAMING, _ROOF = ("framing",), ("roof_framing",)
_WALLS = ("plan", "section")
_DUCTS = ("schedule.ducts",)
#: Where one title would read for either prefix.
_BLOCKING = {"BL": "Blocking in a floor", "BK": "Blocking in a roof"}

GROUPS: tuple[tuple[str, tuple[MarkFamily, ...]], ...] = (
    ("Architectural", (
        MarkFamily("D", "Door", ("schedule.doors",), _opening),
        MarkFamily("W", "Window", ("schedule.windows",), _opening),
        MarkFamily("HW", "Door hardware set", ("schedule.doors",), _door_hardware),
        MarkFamily("EW", "Exterior wall type", _WALLS, _wall),
        MarkFamily("IW", "Interior wall type", ("plan",), _wall),
        MarkFamily("CW", "Concrete or masonry wall type", _concrete_on, _wall),
        MarkFamily("RF", "Roof build-up", ("section",), _build_up),
        MarkFamily("FL", "Floor build-up", ("section",), _build_up),
        MarkFamily("CT", "Countertop", ("schedule.casework",), _countertop),
    )),
    ("Foundation", (
        MarkFamily("F", "Strip footing", _FOUNDATION, _foundation),
        MarkFamily("P", "Pad footing", _FOUNDATION, _foundation),
        MarkFamily("B", "Stone footing bed", _FOUNDATION, _foundation),
        MarkFamily("FW", "Foundation wall, by height and reinforcement", _FOUNDATION,
                   _foundation),
        MarkFamily("C", "Cast column", _FOUNDATION, _foundation),
        MarkFamily("GB", "Grade beam", _FOUNDATION, _foundation),
        MarkFamily("S", "Slab", _FOUNDATION, _foundation),
    )),
    ("Framing", (
        *(MarkFamily(prefix, _BLOCKING.get(prefix, title.capitalize()), _FRAMING, _framing)
          for _kind, prefix, title in MEMBER_CATEGORY_TITLES),
        MarkFamily("FO", "Floor opening", _FRAMING, _framing),
        MarkFamily("H", "Header over a door or window", (*_FRAMING, *_ROOF), _framing),
        MarkFamily("BM", "Beam", (*_FRAMING, *_ROOF), _framing),
        MarkFamily("PS", "Post", (*_FRAMING, *_ROOF), _framing),
        *(MarkFamily(prefix, _BLOCKING.get(prefix, title), _ROOF, _roof)
          for _kind, prefix, title in ROOF_MEMBER_CATEGORIES),
        MarkFamily("SW", "Engineered shear wall", ("bracing",), _shear_wall),
        MarkFamily("HD", "Hold-down", ("bracing",), _hold_down),
    )),
    ("Connection hardware", tuple(
        MarkFamily(prefix, title.capitalize(), ("schedule.hardware",), _hardware)
        for prefix, title in FAMILIES)),
    ("Plumbing and drainage", (
        MarkFamily("CO", "Cleanout", ("plumbing",), _of(trade.cleanout_marks)),
        MarkFamily("SL", "Pipe sleeve", ("plumbing",), _of(trade.sleeve_marks)),
        MarkFamily("SD", "Storm drain or gutter", ("drainage",), _drain),
    )),
    ("Heating and ventilation", (
        MarkFamily("M", "Machine", ("schedule.ducts", "hvac"), _of(trade.equipment_marks)),
        MarkFamily("DT", "Duct", _DUCTS, _of(trade.duct_marks)),
        MarkFamily("SA", "Supply air grille", _DUCTS, _of(trade.terminal_marks)),
        MarkFamily("RA", "Return air grille", _DUCTS, _of(trade.terminal_marks)),
        MarkFamily("EA", "Exhaust air grille", _DUCTS, _of(trade.terminal_marks)),
        MarkFamily("OA", "Outdoor air intake", _DUCTS, _of(trade.terminal_marks)),
        MarkFamily("TA", "Transfer air grille", _DUCTS, _of(trade.terminal_marks)),
    )),
    ("Electrical", (
        MarkFamily("E", "Electrical box, disconnect or cabinet", ("electrical",),
                   _of(trade.gear_marks)),
        MarkFamily("CD", "Conduit", ("electrical",), _of(trade.conduit_marks)),
        MarkFamily("G", "Grounding electrode", ("schedule.grounding",),
                   _of(trade.ground_marks)),
        MarkFamily("LV", "Data outlet", ("electrical",), _of(trade.data_marks)),
        MarkFamily("LS", "Light switch", ("schedule.luminaires",), _of(trade.switch_marks)),
        MarkFamily("DR", "LED driver", ("schedule.luminaires",), _of(trade.led_gear_marks)),
        MarkFamily("LC", "LED controller", ("schedule.luminaires",), _of(trade.led_gear_marks)),
    )),
)


def prefix_of(mark: str) -> str:
    """``EW`` of EW12, ``D`` of D13a, ``HW`` of HW-3."""
    return re.match(r"[A-Z]*", mark).group(0)


def mark_rows(model: ResolvedModel) -> list[tuple[str, str, str, str]]:
    """(group, prefix, meaning, where scheduled) of every prefix this set prints."""
    views, rows = view_index(model), []
    have: dict[Marks, set[str]] = {}
    for group, families in GROUPS:
        for family in families:
            listed = family.views(model) if callable(family.views) else family.views
            if not (where := _where(views, listed)):
                continue
            if family.marks not in have:
                have[family.marks] = {prefix_of(mark) for mark in family.marks(model)}
            if family.prefix in have[family.marks]:
                rows.append((group, family.prefix, family.meaning, where))
    return rows


def _where(views: ViewIndex, wanted: tuple[str, ...]) -> str:
    found = (views.cite(v) if "." in v else views.series(v) for v in wanted)
    return ", ".join(dict.fromkeys(filter(None, found)))


def mark_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """A table a group."""
    groups: dict[str, list[tuple[str, str, str]]] = {}
    for group, *row in mark_rows(model):
        groups.setdefault(group, []).append(tuple(row))
    return [ScheduleTable(f"{group.upper()} MARKS", ("MARK", "MEANING", "SHEETS"),
                          tuple(rows)) for group, rows in groups.items()]
