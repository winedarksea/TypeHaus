"""All that stands over an opening in a wall no joist bears on (a gable end): the gable's strip of
roof, the walls above, each floor's edge bay, and what comes down at a point.

A narrower opening above sends what stands over its sill down its own two jambs, so that much is
taken off the line and put on at the jambs; the wall below the sill bears where it stands. An
opening as wide as the span is read as if it were filled. What lands just past the span, on the
studs beside it, is kept apart (``beside``).
Oracle: ``houses/catlin/notes/header_spans_r602_7.md`` section 6.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from types import SimpleNamespace

from shapely.geometry import Polygon

from typehaus.engineering.band_header import seat_loads
from typehaus.loads import FLOOR_DEAD_LOAD_PSF, FLOOR_LIVE_LOAD_PSF
from typehaus.quantities import M_PER_FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.assembly_weight import dead_load_plf, wall_line_plf
from typehaus.resolve.band_headers import _frame
from typehaus.resolve.beam_takedown import TOTAL_COMBOS, Load
from typehaus.resolve.framing.solver import _structure_polygon
from typehaus.resolve.header_line_load import _WALL_PSF, assumed_weight, header_line_load
from typehaus.resolve.model import EDGE_RIM_PREFIX
from typehaus.resolve.rim_loads import rim_point_loads
from typehaus.resolve.stairs.landing_joists import MIN_BEARING_IN

_ON_LINE_M = 3.0 * _IN
_SEAT_M = 0.5 * _IN
_TOUCH_M = 1.0 * _IN
_PACK_M = 3.0 * _IN  # a king and a jack
#: Past the widest jamb pack an opening up to 8' takes.
_BESIDE_M = 12.0 * _IN
#: How far a floor's soffit may stand over the plate it comes down on.
_GAP_M = 2.0 * _IN
#: The widest joist bay, for a floor that draws no deck.
_BAY_M = 24.0 * _IN


@dataclass(frozen=True)
class OpeningLoads:
    """``loads`` are stations along the wall (m); ``unknown`` is what could not be sized.
    ``beside`` and ``beside_unknown`` are the point loads within a foot past the span."""

    loads: tuple[Load, ...]
    basis: str
    unknown: tuple[str, ...] = ()
    beside: tuple[Load, ...] = ()
    beside_unknown: tuple[tuple[float, str], ...] = ()  # (station, what)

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


def lines_over(model, wall, lo, hi, via=()):
    """(floor, its member on the wall's line) of every floor over the span, lowest first. Where a
    deck comes down on the wall or on one of ``via`` above it and no joist stands on the line, the
    member is its nearest joist moved there."""
    _u, along, across = _frame(wall.axis)
    top = plate_top_m(wall)
    tops = [t for w in (wall, *map(model.wall, via)) if (t := plate_top_m(w)) is not None]
    out = []
    for floor in model.floors if top is not None else ():
        field = [m for m in floor.members if _parallel(m, across) and m.z0_m >= top - _SEAT_M
                 and (m.category == "joist" or m.child_key.startswith(EDGE_RIM_PREFIX))]
        on = [m for m in field
              if abs(across(m.p0)) <= _ON_LINE_M and lap(m, along, lo, hi) > 0]
        if on:
            out.append((floor, max(on, key=lambda m: lap(m, along, lo, hi))))
        elif field:
            near = min(field, key=lambda m: abs(across(m.p0)))
            laps = (_deck_on(floor, wall, lo, hi) if floor.deck_outline
                    else abs(across(near.p0)) <= _BAY_M)
            if laps and any(-_SEAT_M <= near.z0_m - t <= _GAP_M for t in tops):
                out.append((floor, replace(near, p0=_at(wall, lo), p1=_at(wall, hi),
                                           child_key="")))
    return sorted(out, key=lambda fm: fm[1].z0_m)


def _at(wall, station: float, off: float = 0.0) -> tuple[float, float]:
    (ux, uy), _along, _across = _frame(wall.axis)
    x0, y0 = wall.axis[0]
    return x0 + ux * station - uy * off, y0 + uy * station + ux * off


def _deck_on(floor, wall, lo, hi) -> bool:
    """The deck laps the wall's studs over the span by the 1 1/2" a joist must bear (R502.6)."""
    _u, _along, across = _frame(wall.axis)
    band = [across(p) for p in _structure_polygon(wall)]
    if not band:
        return False
    a, b = min(band), max(band)
    studs = Polygon([_at(wall, lo, a), _at(wall, hi, a), _at(wall, hi, b), _at(wall, lo, b)])
    lap_on = Polygon(floor.deck_outline).intersection(studs)
    if lap_on.is_empty or lap_on.area <= 0:
        return False
    deep = [across(p) for p in lap_on.envelope.exterior.coords]
    return max(deep) - min(deep) >= MIN_BEARING_IN * _IN - 1e-6


def lap(member, along, lo, hi) -> float:
    a, b = sorted((along(member.p0), along(member.p1)))
    return min(b, hi) - max(a, lo)


def _parallel(member, across) -> bool:
    return abs(across(member.p0) - across(member.p1)) < 1e-6


def opening_loads(ctx, index, wall, lo: float, hi: float) -> OpeningLoads:
    condition = index.condition(wall, lo, hi)
    lines = lines_over(ctx.model, wall, lo, hi, condition.via)
    line = _line(ctx, index, wall, condition, lines, lo, hi)
    if isinstance(line, str):
        return OpeningLoads((), "", (line,))
    whole, basis = line
    out = OpeningLoads((whole,), basis)
    taken: list[tuple[float, float]] = []  # what an opening nearer the wall already sends down
    for floor, member in lines:
        found, covered = _points(ctx, index, wall, floor, member, lo, hi, taken)
        out = OpeningLoads(out.loads + found.loads, basis,
                           tuple(dict.fromkeys(out.unknown + found.unknown)),
                           out.beside + found.beside, out.beside_unknown + found.beside_unknown)
        if covered:
            break
    return out


def _line(ctx, index, wall, condition, lines, lo, hi) -> tuple[Load, str] | str:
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


def _points(ctx, index, wall, floor, member, lo, hi, taken) -> tuple[OpeningLoads, bool]:
    """What one floor brings down at a point, and whether an opening on it covers the span."""
    _u, along, across = _frame(wall.axis)
    k = 0 if floor.direction == "x" else 1

    def station(s):
        at = list(member.p0)
        at[k] = s
        return along(at)

    out: list[Load] = []
    beside: list[Load] = []
    unsized: list[tuple[float, str]] = []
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
        if ends is None or ends[0] - _BESIDE_M >= hi or ends[1] + _BESIDE_M <= lo:
            continue
        covered = covered or (ends[0] <= lo + 1e-4 and ends[1] >= hi - 1e-4)
        above.append((opening, host, ends))
    for load in rim_point_loads(ctx.model, floor, member):
        a, b = sorted((station(load.lo_m), station(load.hi_m)))
        if b <= lo - _BESIDE_M or a >= hi + _BESIDE_M or any(
                load.source.startswith(f"{host.tag}'s") and min(
                    abs(a - e[1]), abs(b - e[0])) <= _TOUCH_M for _o, host, e in above):
            continue
        if b <= lo + 1e-4 or a >= hi - 1e-4:
            unsized.append((b if b <= lo + 1e-4 else a, load.source))
        else:
            missing.append(f"{load.source} stands on it")
    for opening, host, (a, b) in above:
        if a <= lo + 1e-4 and b >= hi - 1e-4 or any(a < d and b > c for c, d in taken):
            continue
        taken.append((a, b))
        # On its king and jack: 1 1/2" is the middle of the pair.
        jambs = (a - _PACK_M / 2, b + _PACK_M / 2)
        line, assumed = _to_each_jamb(ctx, index, host, opening)
        name = f"{opening.tag}'s jamb{f' ({assumed})' if assumed else ''}"
        if line is None:
            if a < hi and b > lo or any(lo < at < hi for at in jambs):
                missing.append(f"what {opening.tag}'s jambs bring down is not known")
            else:
                unsized.append((jambs[0] if jambs[0] >= hi else jambs[1], name))
            continue
        cut = replace(line, lo=max(a, lo), hi=min(b, hi), dead=-line.dead, live=-line.live,
                      snow=-line.snow, what="cut")
        half = (b - a) / 2 / M_PER_FT
        if cut.hi > cut.lo:
            out.append(cut)
        for at in jambs:
            (out if lo < at < hi else beside).append(
                Load(at, at, line.dead * half, line.live * half, line.snow * half, name))
    return OpeningLoads(tuple(out), "", tuple(missing), tuple(beside), tuple(unsized)), covered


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


def _to_each_jamb(ctx, index, host, opening) -> tuple[Load | None, str]:
    """The line over ``opening``, its own wall above the sill in it, and the weight assumed for
    that wall; None where any of it is not sized."""
    a = opening.center_along_m - opening.width_m / 2
    over = opening_loads(ctx, index, host, a, a + opening.width_m)
    if over.unknown or len(over.loads) != 1:
        return None, ""
    below = max(0.0, host.base_ref_z_m + opening.sill_m - host.z0_m)
    whole, under = wall_line_plf(ctx, host)[0], dead_load_plf(ctx, host, below)
    known = whole is not None and under is not None
    plf = whole - under if known else _WALL_PSF * (host.z1_m - host.z0_m - below) / M_PER_FT
    return (replace(over.loads[0], dead=over.loads[0].dead + plf),
            "" if known else assumed_weight(host.tag))
