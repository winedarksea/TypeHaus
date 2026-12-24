"""A-605's stringers: how many, their size, and what holds them along a wall, at the head and at
the foot, as far as the model says."""

from __future__ import annotations

from collections import Counter

from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.guard_schedule import stair_name
from typehaus.emit.draw.schedules.opening_facts import NONE
from typehaus.resolve.model import ResolvedModel, ResolvedStair

ENDS = "stair.stringer_ends"    #: the open item of a stringer no wall and no hanger holds
_COLUMNS = ("STAIR", "STRINGERS", "SIZE", "ALONG A WALL", "HEAD", "FOOT")
_LEDGER, _SPACER, _CONCRETE = ("framed-wall-ledger", "framed-wall-spacer",
                               "concrete-wall-hanger")


def _held(member) -> str:
    return (member.connection or "").partition(":")[0]


def _flights(stair: ResolvedStair) -> dict[str, list]:
    out: dict[str, list] = {}
    for member in stair.members:
        if member.category == "stringer":
            out.setdefault(member.child_key.rsplit("-", 1)[0], []).append(member)
    return out


def _by_wall(stair: ResolvedStair) -> str:
    """``2 on 2x10 ledgers``, with what the wall gives them."""
    held = Counter(_held(m) for ms in _flights(stair).values() for m in ms)
    board = {_held(m): m.profile for m in stair.members if m.category in ("hanger", "blocking")}
    words = {_LEDGER: f"on {board.get(_LEDGER, '')} ledger".replace("  ", " "),
             _SPACER: f"screwed through {board.get(_SPACER, '')} spacer".replace("  ", " "),
             _CONCRETE: "hung on the concrete wall"}
    return "; ".join(f"{n} {words[how]}{'s' if n > 1 and how != _CONCRETE else ''}"
                     for how, n in held.items() if how in words) or NONE


def _hung(model: ResolvedModel) -> set[str]:
    """The stringers a hanger holds at the head, as ``uid:key``."""
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.hung import hung_connections

    return {end.member_key for end in hung_connections(
        model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)
        if end.member_category == "stringer"}


def _ends(stair: ResolvedStair, hung: set[str]) -> tuple[str, str]:
    """What holds each end; ``""`` where the model does not say."""
    loose = [m for ms in _flights(stair).values() for m in ms
             if _held(m) not in (_LEDGER, _CONCRETE)]
    if not loose:
        return "The wall holds it", "The wall holds it"
    return ("Hangers" if all(f"{stair.uid}:{m.child_key}" in hung for m in loose) else ""), ""


def _with_stringers(model: ResolvedModel) -> list[ResolvedStair]:
    return [s for s in model.stairs if _flights(s)]


def _size(model: ResolvedModel, member) -> str:
    material = model.plan.library.material(member.material or "")
    name = f"{member.material or ''} {material.name if material else ''}".lower()
    return member.profile + (", treated" if "treated" in name or "kdat" in name else "")


def stringer_tables(model: ResolvedModel) -> list[ScheduleTable]:
    rows, hung = [], _hung(model)
    for stair in _with_stringers(model):
        flights = _flights(stair)
        each = {len(ms) for ms in flights.values()}
        count = str(each.pop()) if len(each) == 1 else " + ".join(
            str(len(ms)) for ms in flights.values())
        head, foot = _ends(stair, hung)
        rows.append((stair_name(model, stair),
                     count + (" each flight" if len(flights) > 1 else ""),
                     _size(model, next(iter(flights.values()))[0]), _by_wall(stair),
                     head or open_cell(ENDS), foot or open_cell(ENDS)))
    return [ScheduleTable("STAIR STRINGERS", _COLUMNS, rows)] if rows else []


def stringer_items(model: ResolvedModel) -> list[OpenItem]:
    hung = _hung(model)
    if all(all(_ends(stair, hung)) for stair in _with_stringers(model)):
        return []
    return [OpenItem("Stair stringers: what carries the head of each flight, and what fastens its "
                     "foot, are not stated.", "Designer", "Before framing", key=ENDS)]
