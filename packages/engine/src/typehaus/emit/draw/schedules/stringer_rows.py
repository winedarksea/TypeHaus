"""A-605's stringers: how many, their size, and what holds them along a wall, at the head and at
the foot, as far as the model says."""

from __future__ import annotations

from collections import Counter

from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.guard_schedule import stair_name
from typehaus.emit.draw.schedules.opening_facts import NONE
from typehaus.joints.stair_ledger import stair_fastenings
from typehaus.model.enums import ConnectorKind
from typehaus.quantities import inch
from typehaus.resolve.model import ResolvedModel, ResolvedStair
from typehaus.resolve.stairs.landing_joists import CLEAT_NAILS, CLEAT_PREFIX, CLEAT_PROFILE
from typehaus.resolve.stairs.straight_ends import CLEAT_SCREWS, FLIGHT, head_seats
from typehaus.resolve.stairs.stringer_ends import FOOT, HEAD, LEDGER_NAILS, is_free
from typehaus.resolve.walking_surface import surfaces_at

ENDS = "stair.stringer_ends"    #: the open item of a stringer no wall and no hanger holds
_COLUMNS = ("STAIR", "STRINGERS", "SIZE", "ALONG A WALL", "HEAD", "FOOT")
_LEDGER, _SPACER, _CONCRETE = ("framed-wall-ledger", "framed-wall-spacer",
                               "concrete-wall-hanger")


_FOOT_TOLERANCE_M = inch(0.125).meters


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


def _hung(model: ResolvedModel) -> dict[str, str]:
    """The stringers a hanger holds at the head, as ``uid:key``, to what it is nailed to."""
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.hung import hung_connections

    return {end.member_key: end.carrier_category for end in hung_connections(
        model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)
        if end.member_category == "stringer"}


#: What a U-stair's stringer hangers are nailed to, by the board's category.
_HEADS = {"landing_framing": "hangers on the LVL landing edge",
          "trimmer": "hangers on the LVL beside the opening",
          "blocking": f"hangers on an LVL block, {LEDGER_NAILS} nails at each stringer into the "
                      "floor truss"}


def _u_ends(stair: ResolvedStair, hung: dict[str, str]) -> tuple[str, str] | None:
    """Each flight's ends in words where ``stairs/stringer_ends.py`` carries them all."""
    heads, feet = [], []
    boards = {m.connection: m for m in stair.members if m.connection}
    for flight, members in _flights(stair).items():
        free = [m for m in members if is_free(m)]
        if not free or not flight.startswith("stringer-"):
            return None
        name = flight.removeprefix("stringer-")
        carriers = {hung.get(f"{stair.uid}:{m.child_key}", "") for m in free}
        if len(carriers) != 1 or not (words := _HEADS.get(carriers.pop())):
            return None
        heads.append(f"{name.capitalize()} flight: {words}")
        ledger = boards.get(FOOT + name)
        feet.append(f"{name.capitalize()} flight: " + (
            f"{ledger.profile} ledger, {LEDGER_NAILS} nails at each stringer" if ledger
            else "stands on the floor"))
    return ". ".join(heads), ". ".join(feet)


def _straight_ends(model: ResolvedModel, stair: ResolvedStair,
                   hung: dict[str, str]) -> tuple[str, str] | None:
    """A straight flight's ends where the house names its boards."""
    boards = {m.connection: m for m in stair.members if m.connection}
    ledger, cleat = boards.get(HEAD + FLIGHT), boards.get(FOOT + FLIGHT)
    if ledger is None and cleat is None:
        return None
    free = [m for ms in _flights(stair).values() for m in ms if is_free(m)]
    head = ""
    if ledger is not None and all(f"{stair.uid}:{m.child_key}" in hung for m in free):
        bolts = Counter(e.size for e in model.plan.all_elements()
                        if getattr(e, "kind", None) is ConnectorKind.ANCHOR_BOLT
                        and stair.tag in getattr(e, "connects", ()))
        parts = ", ".join(f"{n} {size}" for size, n in sorted(bolts.items()))
        head = (f"Stringer connectors on a {ledger.profile} treated ledger"
                + (f", {parts} anchors into the concrete wall" if bolts else ""))
    elif ledger is None and head_seats(model.plan, stair.tag) == len(free):
        head = "On the concrete wall, a stainless shim pack under each"
    foot = "" if cleat is None else (
        f"On the slab, notched over a flat {cleat.profile} treated cleat: {CLEAT_SCREWS}")
    return head, foot


def _ends(stair: ResolvedStair, hung: dict[str, str],
          model: ResolvedModel) -> tuple[str, str]:
    """What holds each end; ``""`` where the model does not say."""
    if stair.layout == "straight" and (words := _straight_ends(model, stair, hung)):
        return words
    if stair.layout.startswith("u_") and (words := _u_ends(stair, hung)):
        return words
    loose = [m for ms in _flights(stair).values() for m in ms
             if _held(m) not in (_LEDGER, _CONCRETE)]
    if not loose:
        return "The wall holds it", "The wall holds it"
    return ("Hangers" if all(f"{stair.uid}:{m.child_key}" in hung for m in loose) else "",
            "Stands on the floor" if all(_on_a_deck(model, m) for m in loose) else "")


def _on_a_deck(model: ResolvedModel, stringer) -> bool:
    """Whether a framed floor's walking surface is under the foot, at the foot's height."""
    decks = {floor.tag for floor in model.floors}
    return any(s.deck_tag in decks and s.surface_m is not None
               and abs(s.surface_m - stringer.z0_m) < _FOOT_TOLERANCE_M
               for s in surfaces_at(model, stringer.p0))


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
        head, foot = _ends(stair, hung, model)
        rows.append((stair_name(model, stair),
                     count + (" each flight" if len(flights) > 1 else ""),
                     _size(model, next(iter(flights.values()))[0]), _by_wall(stair),
                     head or open_cell(ENDS), foot or open_cell(ENDS)))
    notes = _wall_lines(model)
    return [ScheduleTable("STAIR STRINGERS", _COLUMNS, rows, notes=notes)] if rows else []


def _wall_lines(model: ResolvedModel) -> tuple[str, ...]:
    """One fastening line a case for the stair boards lying along walls."""
    lines: dict[str, None] = {}
    placed: dict[str, None] = {}
    for record in stair_fastenings(model):
        if record.problem is not None:
            continue
        name = stair_name(model, next(s for s in model.stairs if s.tag == record.stair))
        if record.concrete:
            spacing = record.item.ledger.spacing_in
            lines[f"{name}: landing board on concrete, treated: {record.item.model} at "
                  f'{spacing:g}" max., 4" to 8" from each end, 2" from top and bottom, rows '
                  'staggered 3" to 5".'] = None
        else:
            what = ("stringer ledger" if record.member.category == "stringer"
                    else "landing board")
            lines[f"{name}: {what} on studs: ({record.per_station}) {record.item.model} into "
                  "every stud it crosses."] = None
            if words := record.item.ledger.placement:
                placed[f"{record.item.model}: {words}."] = None
    for stair in model.stairs:
        if any(m.child_key.startswith(CLEAT_PREFIX) for m in stair.members):
            placed[f"{stair_name(model, stair)}: the landing rim over the corner post starts past "
                   f"the edge joist. It bears on the post and on a flat {CLEAT_PROFILE} nailed to "
                   f"the post's face, {CLEAT_NAILS}. Toe-nail the rim to the edge joist, "
                   "(3) 8d common."] = None
    return (*lines, *placed)


def stringer_items(model: ResolvedModel) -> list[OpenItem]:
    hung = _hung(model)
    if all(all(_ends(stair, hung, model)) for stair in _with_stringers(model)):
        return []
    return [OpenItem("Stair stringers: what carries the head of each flight, and what fastens its "
                     "foot, are not stated.", "Designer", "Before framing", key=ENDS)]
