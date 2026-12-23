"""R310.1 for a basement storey, and the openings the whole house relies on to meet R310.1.

``egress.py`` holds the sleeping rooms' rule and R310.2.1's sizes."""

from __future__ import annotations

from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.checks.code.mn_residential._common import (
    _fail,
    _pass,
    _room_windows,
    _rooms_by_storey,
    _storey_is_below_grade,
    _unknown,
    _wall_is_exterior,
    basement_rooms_needing_escape,
)
from typehaus.checks.code.mn_residential.egress import _meets_r310_2_1, _window_type
from typehaus.checks.code.mn_residential.egress_route import door_well_verdict
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import SLEEPING_OCCUPANCIES


def storey_escape(ctx: CheckContext, storey, rooms_by_storey) -> tuple[Any, list]:
    """The basement ``storey``'s first compliant escape opening, and what its doors read."""
    # Openings anywhere on this storey's LEVEL, not just under its own tag. R310.1 asks
    # for an opening "into a public way, yard or court", and a court is by definition
    # another structure: the sunken garden's archways are the basement's way out and are
    # filed on the court's own storey. Requiring the host wall to carry this storey's tag
    # made the answer depend on which building a wall happened to be filed under, which
    # is the axis the storey key stopped carrying (→ PlanModel.level_of).
    here = set(ctx.plan.level_of(storey.tag))
    door_notes: list[tuple[str, str]] = []
    for opening in ctx.model.openings:
        wall = ctx.model.wall(opening.host_wall)
        if wall is None or wall.storey not in here:
            continue
        if not _wall_is_exterior(ctx, wall, rooms_by_storey):
            continue
        if not opening.is_door:
            if _meets_r310_2_1(opening, grade_floor=True,
                               window_type=_window_type(ctx, opening),
                               floor_offset_m=wall.base_ref_z_m - storey.elevation.meters):
                return opening, []
            continue
        # An exterior door opens onto a floor, and R310.1 asks that floor to reach "a
        # public way, yard or court": a door into a deep walled court needs a route out.
        result, text = door_well_verdict(ctx, opening, wall, rooms_by_storey)
        if result == "pass":
            return opening, [("pass", text)]
        door_notes.append((result, text))
    return None, door_notes


@check(Tier.CODE, "code.R310_1_storey_egress")
def basement_storey_egress(ctx: CheckContext) -> list[Finding]:
    """R310.1 — a basement needs its own escape opening (MN: every basement but a
    mechanical-only one of 200 sf or less; ``basement_rooms_needing_escape``).

    The sibling rule ``code.R310_egress`` walks sleeping rooms; this walks *storeys*. A
    finished basement rec room with no bedroom in it is the case both an inspector and the
    old checklist missed: nobody sleeps there, so no room-level rule fires, and the only way
    out in a fire is back up the stair the fire is in.

    Openings are counted broadly and deliberately: an exterior door satisfies R310.1 outright
    (a walkout basement is the ordinary way to comply), and an opening is *not* filtered on
    having a resolved window type. This house's sunken-garden archways are ``RoughOpening``
    elements with ``type_ref=None`` — 64 sf of unobstructed opening each — and a
    type-ref filter would have reported a false FAIL against them.
    """
    from typehaus.checks.code.mn_residential.egress_openings import shortfall_words, too_small

    cid, code = "code.R310_1_storey_egress", "R310.1"
    out: list[Finding] = []
    rooms_by_storey = _rooms_by_storey(ctx)
    for storey in ctx.plan.storeys:
        rooms = basement_rooms_needing_escape(ctx, storey)
        if rooms is None:
            out.append(_unknown(cid, f"storey {storey.tag} is all mechanical rooms but one did "
                                "not resolve, so the 200 sf exemption cannot be measured",
                                (storey.tag,), code))
            continue
        if not rooms:
            continue
        below = _storey_is_below_grade(ctx, storey)
        if below is None:
            out.append(_unknown(cid, f"storey {storey.tag} holds rooms but the "
                                "site states no average-grade datum, so it cannot be "
                                "classified as a basement", (storey.tag,), code))
            continue
        if not below:
            continue
        room_tags = {room.tag for room in rooms}
        found, door_notes = storey_escape(ctx, storey, rooms_by_storey)
        small = too_small(ctx, [found.tag]) if found is not None else []
        if small:
            out.append(_unknown(cid, f"basement storey {storey.tag}: {shortfall_words(small[0])}",
                                (storey.tag, found.tag), "R310.2.1"))
        elif found is not None:
            kind = "door" if found.is_door else "opening"
            extra = f"; {door_notes[0][1]}" if door_notes and found.is_door else ""
            out.append(_pass(cid, f"basement storey {storey.tag} escapes through exterior "
                             f"{kind} {found.tag}{extra}", code))
        elif door_notes:
            joined = "; ".join(text for _result, text in door_notes)
            if any(result == "fail" for result, _text in door_notes):
                out.append(_fail(cid, f"basement storey {storey.tag}: no exterior door reaches "
                                 f"grade: {joined}", (storey.tag, *sorted(room_tags)),
                                 "R310.3.2.1"))
            else:
                out.append(_unknown(cid, f"basement storey {storey.tag}: {joined}",
                                    (storey.tag,), "R310.3.2.1"))
        else:
            out.append(_fail(cid, f"basement storey {storey.tag} "
                             f"({', '.join(sorted(room_tags))}) has no exterior escape "
                             "opening meeting R310.2.1", (storey.tag, *sorted(room_tags)),
                             code))
    return out


def _required_escape_openings(ctx: CheckContext) -> list:
    """The openings this house *relies on* to satisfy R310.1 — nothing wider.

    R310.2.3's subject is "the escape opening", and R310.1 says which openings those are:
    the one serving each sleeping room, and the one serving a basement holding habitable
    space. Screening every opening in the model on the R310.2.1 dimensions instead reads the
    rule backwards — a 5'-wide arch in a freestanding garden wall and a segmental arch in a
    brick veneer both clear 5.7 sf, and neither is anybody's way out of a bedroom.
    """
    credited: list = []
    seen: set[str] = set()
    for room in ctx.plan.all_elements():
        if room.element_kind != "Room" or room.occupancy not in SLEEPING_OCCUPANCIES:
            continue
        resolved_room = next((item for item in ctx.model.rooms if item.tag == room.tag), None)
        # Same `exterior_only=True` as `egress_windows` above, and it has to be: this list is
        # "the openings R310.1 makes this house depend on", so a window the escape rule cannot
        # credit is not one R310.2.3 should be sizing a well for either.
        for opening in _room_windows(ctx, resolved_room, Point, Polygon, exterior_only=True):
            meets = _meets_r310_2_1(opening, grade_floor=False,
                                    window_type=_window_type(ctx, opening))
            if meets and opening.tag not in seen:
                seen.add(opening.tag)
                credited.append(opening)
                break
    rooms_by_storey = _rooms_by_storey(ctx)
    for storey in ctx.plan.storeys:
        if _storey_is_below_grade(ctx, storey) is not True:
            continue
        if basement_rooms_needing_escape(ctx, storey) == []:
            continue
        for opening in ctx.model.openings:
            wall = ctx.model.wall(opening.host_wall)
            if wall is None or wall.storey != storey.tag:
                continue
            if not _wall_is_exterior(ctx, wall, rooms_by_storey):
                continue
            if opening.is_door or _meets_r310_2_1(
                    opening, grade_floor=True, window_type=_window_type(ctx, opening),
                    floor_offset_m=wall.base_ref_z_m - storey.elevation.meters):
                if opening.tag not in seen:
                    seen.add(opening.tag)
                    credited.append(opening)
                break
    return credited
