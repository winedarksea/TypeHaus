"""All that stands over an opening in a wall no joist bears on (a gable end): the gable's strip of
roof, the walls above, each floor's edge bay, and what comes down at a point.

A narrower opening above sends what stands over it down its own two jambs, so that stretch is taken
off the line and put on at the jambs. One as wide as the span is read as if it were filled.
Oracle: ``houses/catlin/notes/header_spans_r602_7.md`` section 6.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from types import SimpleNamespace

from typehaus.engineering.band_header import seat_loads
from typehaus.loads import FLOOR_DEAD_LOAD_PSF, FLOOR_LIVE_LOAD_PSF
from typehaus.quantities import M_PER_FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.assembly_weight import wall_line_plf
from typehaus.resolve.band_headers import _frame
from typehaus.resolve.beam_takedown import TOTAL_COMBOS, Load
from typehaus.resolve.header_line_load import _WALL_PSF, header_line_load
from typehaus.resolve.model import EDGE_RIM_PREFIX
from typehaus.resolve.rim_loads import rim_point_loads

_ON_LINE_M = 3.0 * _IN
_SEAT_M = 0.5 * _IN
_TOUCH_M = 1.0 * _IN
_PACK_M = 3.0 * _IN  # a king and a jack


@dataclass(frozen=True)
class OpeningLoads:
    """``loads`` are stations along the wall (m); ``unknown`` is what could not be sized."""

    loads: tuple[Load, ...]
    basis: str
    unknown: tuple[str, ...] = ()

    @property
    def points(self) -> tuple[Load, ...]:
        return tuple(x for x in self.loads if x.point)

    @property
    def line_plf(self) -> float:
        """The whole line in its worst combination, as if no opening stood above."""
        return max(self.loads[0].of(f) for f in TOTAL_COMBOS) if self.loads else 0.0

    def describe(self) -> str:
        each = Counter(f"{max(x.of(f) for f in TOTAL_COMBOS):.0f} lb from {x.what}"
                       for x in self.points)
        points = ", ".join(f"{'' if n == 1 else f'{n} x '}{said}" for said, n in each.items())
        return f"{self.line_plf:.0f} plf ({self.basis}){f' and {points}' if points else ''}"


def plate_top_m(wall) -> float | None:
    return max((m.z1_m for m in wall.members if m.category == "plate"), default=None)


def lines_over(model, wall, lo, hi):
    """(floor, its member on the wall's line) of every floor over the span, lowest first."""
    _u, along, across = _frame(wall.axis)
    top = plate_top_m(wall)
    out = []
    for floor in model.floors if top is not None else ():
        on = [m for m in floor.members if _parallel(m, across) and lap(m, along, lo, hi) > 0
              and (m.category == "joist" or m.child_key.startswith(EDGE_RIM_PREFIX))
              and abs(across(m.p0)) <= _ON_LINE_M and m.z0_m >= top - _SEAT_M]
        if on:
            out.append((floor, max(on, key=lambda m: lap(m, along, lo, hi))))
    return sorted(out, key=lambda fm: fm[1].z0_m)


def lap(member, along, lo, hi) -> float:
    a, b = sorted((along(member.p0), along(member.p1)))
    return min(b, hi) - max(a, lo)


def _parallel(member, across) -> bool:
    return abs(across(member.p0) - across(member.p1)) < 1e-6


def opening_loads(ctx, index, wall, lo: float, hi: float) -> OpeningLoads:
    lines = lines_over(ctx.model, wall, lo, hi)
    line = _line(ctx, index, wall, lines, lo, hi)
    if isinstance(line, str):
        return OpeningLoads((), "", (line,))
    whole, basis = line
    loads, unknown = [whole], []
    taken: list[tuple[float, float]] = []  # what an opening nearer the wall already sends down
    for floor, member in lines:
        found, missing, covered = _points(ctx, index, wall, floor, member, lo, hi, taken)
        loads += found
        unknown += missing
        if covered:
            break
    return OpeningLoads(tuple(loads), basis, tuple(dict.fromkeys(unknown)))


def _line(ctx, index, wall, lines, lo, hi) -> tuple[Load, str] | str:
    condition = index.condition(wall, lo, hi)
    if condition.floors or condition.roofs:
        return "joists or rafters bear on the wall"
    load = header_line_load(ctx, index, wall, condition, (lo, hi))
    if isinstance(load, str):
        return load
    dead, live, parts = load.dead_plf, load.live_plf, [load.basis]
    bays: dict[tuple[float, int], tuple[float, str]] = {}
    _u, along, across = _frame(wall.axis)
    for floor, member in lines:
        for side in (-1, 1):  # two fields meeting on the line are one floor, side by side
            feet = _bay_m(floor, member, along, across, side, lo, hi) / M_PER_FT
            key = round(member.z0_m, 2), side
            bays[key] = max(bays.get(key, (0.0, "")), (feet, floor.tag))
    for (level, side), (feet, tag) in bays.items():
        dead += feet * FLOOR_DEAD_LOAD_PSF
        live += feet * FLOOR_LIVE_LOAD_PSF
        if side == 1:
            parts.append(f"{tag} {feet + bays[level, -1][0]:.1f}'")
    return Load(lo, hi, dead, live, load.snow_plf, "line"), ", ".join(parts)


def _bay_m(floor, member, along, across, side, lo, hi) -> float:
    """Half way to the first joist or trimmer that runs past the whole span, else to the deck's
    edge: a piece that stops over the span hands its load to another."""
    at = across(member.p0)
    gaps = [gap for m in floor.members if m.category in ("joist", "trimmer")
            and _parallel(m, across) and lap(m, along, lo, hi) >= hi - lo - 1e-6
            and (gap := (across(m.p0) - at) * side) > 1e-6]
    if gaps:
        return min(gaps) / 2
    return max([0.0, *((across(p) - at) * side for p in floor.deck_outline)])


def _points(ctx, index, wall, floor, member, lo, hi, taken):
    """``(loads, what is not sized, an opening above covers the span)`` at one floor."""
    _u, along, across = _frame(wall.axis)
    k = 0 if floor.direction == "x" else 1

    def station(s):
        at = list(member.p0)
        at[k] = s
        return along(at)

    out: list[Load] = []
    missing = [f"{floor.tag}'s {m.child_key} hangs on it" for m in floor.members
               if m.child_key.startswith("header-") and any(
                   lo < along(p) < hi and abs(across(p) - across(member.p0)) <= _ON_LINE_M
                   for p in (m.p0, m.p1))]
    for i, seat in enumerate(seat_loads(
            ctx, SimpleNamespace(ro_lo=lo, ro_hi=hi, plies=(member,)), wall)):
        at = hi - seat.offset_in * _IN if i % 2 else lo + seat.offset_in * _IN
        out.append(Load(at, at, 0.0, seat.lb, 0.0, f"{seat.door}'s sill beam"))
    above, covered = [], False
    for opening in ctx.model.openings:
        host = ctx.model.wall(opening.host_wall)
        ends = _ends(host, opening, floor, along, across)
        if ends is None or ends[0] - _PACK_M >= hi or ends[1] + _PACK_M <= lo:
            continue
        covered = covered or (ends[0] <= lo + 1e-4 and ends[1] >= hi - 1e-4)
        above.append((opening, host, ends))
    for load in rim_point_loads(ctx.model, floor, member):
        a, b = sorted((station(load.lo_m), station(load.hi_m)))
        if b <= lo + 1e-4 or a >= hi - 1e-4:
            continue
        if not any(load.source.startswith(f"{host.tag}'s") and min(
                abs(a - e[1]), abs(b - e[0])) <= _TOUCH_M for _o, host, e in above):
            missing.append(f"{load.source} stands on it")
    for opening, host, (a, b) in above:
        if a <= lo + 1e-4 and b >= hi - 1e-4 or any(a < d and b > c for c, d in taken):
            continue
        taken.append((a, b))
        if (each := _to_each_jamb(ctx, index, host, opening)) is None:
            missing.append(f"what {opening.tag}'s jambs bring down is not known")
            continue
        line, name = each, f"{opening.tag}'s jamb"
        cut = replace(line, lo=max(a, lo), hi=min(b, hi), dead=-line.dead, live=-line.live,
                      snow=-line.snow, what="cut")
        half = (b - a) / 2 / M_PER_FT
        if cut.hi > cut.lo:
            out.append(cut)
        # On its king and jack: 1 1/2" is the middle of the pair.
        out += [Load(at, at, line.dead * half, line.live * half, line.snow * half, name)
                for at in (a - _PACK_M / 2, b + _PACK_M / 2) if lo < at < hi]
    return out, missing, covered


def _ends(host, opening, floor, along, across) -> tuple[float, float] | None:
    """The opening's own two edges along the wall below, where its wall stands on ``floor``."""
    if (host is None or abs(host.frame_base_z_m - floor.deck_z1_m) > 2 * _IN
            or max(abs(across(p)) for p in host.axis) > _ON_LINE_M):
        return None
    (ux, uy), _along, _across = _frame(host.axis)
    a, b = sorted(along((host.axis[0][0] + ux * s, host.axis[0][1] + uy * s))
                  for s in (opening.center_along_m - opening.width_m / 2,
                            opening.center_along_m + opening.width_m / 2))
    return a, b


def _to_each_jamb(ctx, index, host, opening) -> Load | None:
    """The line over ``opening``, its own wall in it; None where any of it is not sized."""
    a = opening.center_along_m - opening.width_m / 2
    over = opening_loads(ctx, index, host, a, a + opening.width_m)
    if over.unknown or len(over.loads) != 1:
        return None
    plf, _basis = wall_line_plf(ctx, host)
    if plf is None:
        plf = _WALL_PSF * (host.z1_m - host.z0_m) / M_PER_FT
    return replace(over.loads[0], dead=over.loads[0].dead + plf)
