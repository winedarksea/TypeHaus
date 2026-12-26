"""What a run would do to the framing and the rooms if it were laid somewhere else.

``run_moves`` asks this of every place it would offer, before and after, so a suggested move
says what it runs into next. Each answer is the owning check's own measure of the path, never
a second reading of it.
"""

from __future__ import annotations

from typing import Any

from typehaus.checks.registry import CheckContext, shared

#: What :func:`faults` asks, for the sentence that has to say so.
ASKED = "the other runs, the floor and wall framing and the rooms"


def faults(ctx: CheckContext, kind: str, tag: str, path: Any, z: Any) -> dict[tuple, str]:
    """``{(what, where, leg): words}`` for each FAIL the path would draw off the framing and
    the finished rooms. Two paths of one run are compared by the keys."""
    from typehaus.checks.mep.floor_members import solid_field
    from typehaus.checks.mep.framing_envelope import track_legs
    from typehaus.checks.mep.member_field import floor_fields
    from typehaus.checks.mep.riser_through_deck import deck_field
    from typehaus.checks.mep.routing_air import RoomAir
    from typehaus.checks.mep.wall_field import wall_field

    out: dict[tuple, str] = {}
    for floor in floor_fields(ctx):
        for leg in floor.missed(kind, tag, path, z):
            out["floor", floor.floor.tag, leg] = f"it then fails {floor.floor.tag}'s members"
    walls = wall_field(ctx)
    drawn = track_legs(kind, tag, path, z, walls.sections.get(tag, (0.0, 0.0, None)))
    for floor_tag, leg in solid_field(ctx).faults(drawn):
        out["solid", floor_tag, leg] = f"it then cuts a header, trimmer or beam of {floor_tag}"
    for deck, leg in deck_field(ctx).faults(tag, path, z):
        out["deck", deck, leg] = f"it then goes through {deck} where no hole is drawn for it"
    for wall, part, leg in walls.faults(kind, tag, path, z):
        out[part, wall, leg] = f"it then fails {wall}'s {part}"
    air = shared(ctx, "run_surroundings.air", lambda: RoomAir(ctx))
    for room in air.fails([(kind, tag, path, z)]):
        out["room", room, 0] = f"it then hangs in {room}"
    return out
