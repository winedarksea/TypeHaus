"""A duct stays out of a finished room's open air: the rule ``mep.run_in_finished_volume``
grades, as solids the search may not enter.

The zones are ``resolve/riser_cover``'s: a flat-ceilinged room less its walls and soffits.
A mechanical room and a room that says ``exposed_services`` are open to ducts, and an attic
under its rafters is not judged here. An end may stand in a room: a route gets one lattice
step off it, as off anything a terminal stands in."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

#: ``HardPrism.kind`` of a room's air. The tag is the room's.
AIR = "air"
_END_M = 0.3048


def close_rooms(model: ResolvedModel, space: Any) -> None:
    """Add every finished room's open air to ``space`` as hard prisms."""
    from typehaus.resolve.riser_cover import riser_cover
    from typehaus.routing.obstacles import HardPrism

    zones = riser_cover(model, space.bbox)
    space.hard.extend(HardPrism(
        tag=zone.room, kind=AIR, footprint=zone.open_air,
        z0_m=zone.floor - space.z_r + GRID_M,
        z1_m=zone.ceiling_z - zones.tol_m + space.z_r - GRID_M) for zone in zones.zones)
    space._hard_index = space._exact = None


def rooms_met(space: Any, line: Sequence[tuple[float, float, float]]) -> list[str]:
    """The finished rooms whose open air the polyline ``line`` passes through, but for the
    last foot into a register or port standing in one."""
    from shapely.geometry import LineString, Point

    met: list[str] = []
    for prism in space.hard:
        if prism.kind != AIR or prism.tag in met:
            continue
        for i, (a, b) in enumerate(zip(line, line[1:], strict=False)):
            low, high = sorted((a[2], b[2]))
            if high <= prism.z0_m or low >= prism.z1_m:
                continue
            if math.dist(a[:2], b[:2]) <= GRID_M:
                inside = (min(high, prism.z1_m) - max(low, prism.z0_m)
                          if prism.footprint.covers(Point(a[:2])) else 0.0)
            else:
                inside = prism.footprint.intersection(LineString([a[:2], b[:2]])).length
            if inside > (_END_M if i in (0, len(line) - 2) else GRID_M):
                met.append(prism.tag)
                break
    return met


def refusal_cause(space: Any, line: Sequence[tuple[float, float, float]],
                  search: Callable[[Any], Any]) -> str:
    """Why a duct was refused, where the rooms are the reason; "" where they are not.

    ``search`` routes on a space with the rooms open: a route there and none here means
    every lane out is through a room."""
    if not any(p.kind == AIR for p in space.hard):
        return ""
    opened = replace(space, hard=[p for p in space.hard if p.kind != AIR],
                     _hard_index=None, _exact=None)
    found = search(opened)
    if found is None:
        return ""
    rooms = rooms_met(space, found.polyline())
    if not rooms:
        return ""
    drawn = rooms_met(space, line)
    return (f"no lane in cover: the way that is left hangs in the open air of {_and(rooms)}. "
            "A duct goes in a wall, a floor bay, a soffit or a mechanical room; draw a soffit "
            "for it, or say exposed_services on the room"
            + (f". The drawn duct itself stands in the open in {_and(drawn)}" if drawn else ""))


def _and(tags: Sequence[str]) -> str:
    return tags[0] if len(tags) == 1 else ", ".join(tags[:-1]) + " and " + tags[-1]
