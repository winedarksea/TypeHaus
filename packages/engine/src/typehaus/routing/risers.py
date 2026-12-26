"""What a riser cuts of the walls and floors it stands in, for ``members.Penetrations``.

**The cavity is judged as ``mep.run_through_stud`` judges it**: the run's own envelope
between the stud faces. A DWV hub is held to it as a SIZE: a hub wider than the plane has no
place there (a 3" stack in a 2x4), one that fits it may stand off centre by its lip, which
``hub_proud_m`` measures for the proposal to say.

**A tall narrow duct (3 1/4 x 10) is a stack laid in its bay**, its long side along the wall
(``resolve/mep_bore_geometry``): the short side is what the cavity and each plate give up, and
the long side has to clear the studs. Only a duct whose authored WIDTH is the short side, the
way round the check reads.

**A floor hole framed for a run is open to it** (``mep.riser_through_deck``: a ``FloorOpening``
whose ``penetration_for`` names it), as far as it fits between the framing."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING, Any

from typehaus.quantities import M_PER_IN
from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.member_lines import _Floor, _Wall

_HALF_STUD_M = 0.75 * M_PER_IN
_EPS_M = 1e-6
Halves = tuple[float, float]


def wall_cuts(walls: list[_Wall], x: float, y: float, low: float, high: float, r: float,
              hub: float, stack: float | None) -> tuple[dict[str, int], Halves] | None:
    """``({kind: count}, plan half-extents in x and y)`` of a riser at ``(x, y)`` from ``low``
    to ``high``, or None where a wall cannot hold it. ``hub`` is half the fitting's outside,
    ``stack`` half the short side of a duct that may be laid flat in the wall."""
    out: dict[str, int] = {}
    halves = (r, r)
    for wall in walls:
        along, across = (x, y) if wall.axis == "x" else (y, x)
        if not wall.along[0] <= along <= wall.along[1]:
            continue
        flat = stack is not None and wall.perp[0] <= across <= wall.perp[1]
        half = stack if flat else hub if 2 * hub > _depth(wall) + _EPS_M else r
        if not wall.perp[0] - half < across < wall.perp[1] + half:
            continue
        if high > wall.z0 and low < wall.z1:
            if not wall.perp[0] + half - _EPS_M <= across <= wall.perp[1] - half + _EPS_M:
                # Proud of the stud plane, or wider than it: every stud and plate along it
                # is notched (``mep.run_through_stud``).
                return None
            if flat:
                if _stud_beside(wall, along, r, low, high):
                    return None
                halves = (r, half) if wall.axis == "x" else (half, r)
        for z0, z1, _profile, width in wall.plates:
            if high > z0 + _EPS_M and low < z1 - _EPS_M:
                kind = "plate_tie" if 2 * (half if flat else r) > 0.5 * width else "plate"
                out[kind] = out.get(kind, 0) + 1
    return out, halves


def hub_proud_m(walls: list[_Wall], x: float, y: float, low: float, high: float, r: float,
                hub: float) -> tuple[str, float] | None:
    """``(wall, how far)`` a riser's hub passes the stud face its pipe stays inside of."""
    worst = None
    for wall in walls:
        along, across = (x, y) if wall.axis == "x" else (y, x)
        if not (wall.along[0] <= along <= wall.along[1] and high > wall.z0 and low < wall.z1
                and wall.perp[0] + r - _EPS_M <= across <= wall.perp[1] - r + _EPS_M):
            continue
        proud = max(wall.perp[0] + hub - across, across - (wall.perp[1] - hub))
        if proud > M_PER_IN / 32.0 and (worst is None or proud > worst[1]):
            worst = (wall.tag, proud)
    return worst


def hub_notes(members: Any, points: Any) -> list[str]:
    """A line per wall whose stud face a proposal's risers pass with their hubs."""
    said: dict[str, float] = {}
    r, hub = members.radius_m, members.cavity_radius_m
    for (x, y, za), (x1, y1, zb) in zip(points, points[1:], strict=False):
        if hub <= r or abs(x - x1) + abs(y - y1) > _EPS_M:
            continue
        near = members._walls_at("x", y) + members._walls_at("y", x)
        found = hub_proud_m(near, x, y, min(za, zb), max(za, zb), r, hub)
        if found is not None:
            said[found[0]] = max(found[1], said.get(found[0], 0.0))
    return [f'the riser fits {tag}, but its hubs stand {proud / M_PER_IN:.2f}" past the stud '
            "face; centre it in the wall, or keep fittings out of that height"
            for tag, proud in said.items()]


def _depth(wall: _Wall) -> float:
    return wall.perp[1] - wall.perp[0]


def _stud_beside(wall: _Wall, along: float, r: float, low: float, high: float) -> bool:
    """Whether the long side of a flat stack meets a stud either side of its bay."""
    reach = r + _HALF_STUD_M - _EPS_M
    return any(wall.studs[i][5] < high and wall.studs[i][3] > low
               for i in range(bisect_right(wall.stations, along - reach),
                              bisect_left(wall.stations, along + reach)))


def riser_on_member(floor: _Floor, p: tuple[float, float, float], low: float, high: float,
                    r: float | Halves) -> bool:
    """Whether a vertical at ``p`` from ``low`` to ``high`` passes through a member line."""
    rx, ry = r if isinstance(r, tuple) else (r, r)
    for x0, y0, x1, y1, z0, z1 in floor.blocks:
        if (x0 - rx < p[0] < x1 + rx and y0 - ry < p[1] < y1 + ry
                and high > z0 + 1e-6 and low < z1 - 1e-6):
            return True
    across, along, reach = (p[1], p[0], ry) if floor.across == "y" else (p[0], p[1], rx)
    widths = floor.half_widths
    wide = max(widths, default=0.0) + reach
    for i in range(bisect_left(floor.stations, across - wide),
                   bisect_right(floor.stations, across + wide)):
        at, start, end, z0, z1 = floor.joists[i]
        hw = widths[i] if i < len(widths) else 0.0
        if (abs(across - at) < hw + reach - 1e-6 and start - 1e-6 <= along <= end + 1e-6
                and high > z0 + 1e-6 and low < z1 - 1e-6):
            return True
    return False


def stack_half_m(ends: Any) -> float | None:
    """Half the short side (wrap included) of a duct that is laid flat as a wall stack."""
    if ends.kind != "duct" or not ends.width_m or ends.width_m >= ends.depth_m - _EPS_M:
        return None
    return ends.radius_m - (ends.depth_m - ends.width_m) / 2.0


def open_own_holes(model: Any, space: Any, target: str, radius_m: float) -> None:
    """Take the floor holes that name ``target`` out of the deck voids it keeps clear of. A
    hole no wider than the run leaves its centreline, so it stands in the middle."""
    from dataclasses import replace

    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import difference

    for floor in model.floors:
        for _tag, ring, names in floor.penetrations:
            if target not in names or len(ring) < 3:
                continue
            hole = Polygon(ring)
            x0, y0, x1, y1 = hole.bounds
            hole = hole.buffer(-min(radius_m, min(x1 - x0, y1 - y0) / 2.0 - GRID_M))
            space.hard = [replace(p, footprint=difference(p.footprint, hole))
                          if p.kind == "void" and p.tag == floor.tag else p for p in space.hard]
            space._hard_index = space._exact = None
