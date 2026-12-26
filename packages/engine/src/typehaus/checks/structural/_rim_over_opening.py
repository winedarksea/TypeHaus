"""The floor's edge rim over a wall opening, read as the header: Weyerhaeuser TJ-8000 (March
2025) pp.4-6, 1-ply rows, for a wall no joist frames onto (a gable end's lower storeys).

The rim is credited only where the model shows each thing the guide and IRC 2018 R602.7.2 (read
for Minnesota at up.codes, 2026-12-25) ask of a rim header; otherwise ``missing`` says which:

* its section has a p.6 row at the span, centre to centre of the full-height studs;
* one piece over the opening, no joint within 12" of it (p.5) nor 6" past the outer full-height
  stud (Figure R602.7.2);
* no hole over an opening wider than 24" (p.4);
* uniform load only (p.6): no jamb pack, post, seat or hung header inside the span;
* on each side, a full-height stud for every one displaced by half the span (R602.7.2);
* the end load on the least bearing, 4 1/2" (p.6), at p.5's vertical row.

The load is all that stands over the opening: the roof strip, the walls and each floor's edge
bay, as if no opening above sent any of it to its own jambs. p.6 leaves out the header's own
weight. Oracle: ``houses/catlin/notes/header_spans_r602_7.md`` section 6.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import SimpleNamespace

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.structural._gable_strip import FB_PSI, flat_bending_psi
from typehaus.engineering.band_header import seat_loads
from typehaus.findings import Finding, Result
from typehaus.library.rim_boards import MIN_BEARING_IN, header_row, rim_board
from typehaus.loads import FLOOR_DEAD_LOAD_PSF, FLOOR_LIVE_LOAD_PSF
from typehaus.quantities import M_PER_FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.band_headers import _frame
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.header_line_load import HeaderLineLoad, header_line_load
from typehaus.resolve.mep_crossings import leg_crossings
from typehaus.resolve.mep_envelopes import run_polylines, run_radii
from typehaus.resolve.model import EDGE_RIM_PREFIX
from typehaus.resolve.rim_loads import rim_point_loads

CODE = "TJ-8000 pp.4-6; IRC R602.7.2"
_JOINT_IN, _PAST_STUD_IN, _HOLE_SPAN_IN = 12.0, 6.0, 24.0
#: Table R602.3(5)'s closest spacing, so the most studs an opening can displace.
_STUD_OC_IN = 16.0
_ON_LINE_M = 3.0 * _IN
_SEAT_M = 0.5 * _IN


@dataclass(frozen=True)
class RimHeader:
    floor: str
    plf: float | None
    basis: str
    row: tuple[float, float] | None  # (span ft, plf)
    missing: tuple[str, ...]

    @property
    def ratio(self) -> float:
        return self.plf / self.row[1]

    def describe(self) -> str:
        if self.missing:
            return f"{self.floor}'s rim over it is not counted: {'; '.join(self.missing)}"
        return (f"{self.floor}'s rim over it carries {self.plf:.0f} plf ({self.basis}) of the "
                f"{self.row[1]:,.0f} plf at {self.row[0]:g}' ({self.ratio:.2f})")


def rim_over(ctx, index, wall, header, lo: float, hi: float) -> RimHeader | None:
    """The edge rim over the opening ``header`` frames, ``lo``..``hi`` along ``wall``, or None
    where no floor lays one there."""
    _u, along, across = _frame(wall.axis)
    plates = [m.z1_m for m in wall.members if m.category == "plate"]
    found = [(f, m) for f, m in _rims(ctx.model, along, across, lo, hi)
             if plates and m.z0_m >= max(plates) - _SEAT_M]
    seated = [(f, m) for f, m in found if m.z0_m <= max(plates) + _SEAT_M]
    if not seated:
        return None
    # Where two rims meet over the opening, neither spans it: the longer lap is the one read.
    floor, rim = max(seated, key=lambda fm: _lap(fm[1], along, lo, hi))
    missing: list[str] = []
    kings, gaps = _kings(wall, header, along, lo, hi)
    missing += gaps
    a, b = sorted((along(rim.p0), along(rim.p1)))
    reach = min(lo - a, b - hi) / _IN
    outer = max(kings) / _IN + 0.75 if kings else 0.0
    need = max(_JOINT_IN, outer + _PAST_STUD_IN)
    if reach < need - 1e-6:
        missing.append(f"it ends {reach:.2f}\" past the opening, under {need:g}\"" if reach > 0
                       else "it ends over the opening")
    if hi - lo > _HOLE_SPAN_IN * _IN:
        missing += [f"{tag} is bored through it over the opening"
                    for tag in _holes(ctx.model, floor, rim, along, lo, hi)]
    missing += _points(ctx, wall, found, along, across, lo, hi)
    section = cross_section(rim.profile)
    board = rim_board(section.width_m / _IN, section.depth_m / _IN)
    span_ft = (hi - lo + (max(kings) + min(kings) if kings else 0.0)) / M_PER_FT
    row = header_row(board, span_ft) if board else None
    if row is None:
        missing.append(f"TJ-8000 p.6 has no row read here for a {rim.profile} at {span_ft:.2f}'")
    load = _line_load(ctx, index, wall, found, along, across, lo, hi)
    if isinstance(load, str):
        return RimHeader(floor.tag, None, "", row, (*missing, load))
    plf = load.governing_plf
    if row is not None:
        end_lb = plf * ((hi - lo) / 2 / M_PER_FT + outer / 12)
        bearing_lb = board.vertical_plf * MIN_BEARING_IN / 12
        if plf > row[1]:
            missing.append(f"it is asked for {plf:.0f} plf ({load.basis}), and its row is "
                           f"{row[1]:,.0f} at {row[0]:g}'")
        if end_lb > bearing_lb:
            missing.append(f"its end bears {end_lb:,.0f} lb, over {bearing_lb:,.0f} on "
                           f"{MIN_BEARING_IN:g}\"")
    return RimHeader(floor.tag, plf, load.basis, row, tuple(missing))


def flat_findings(cid: str, rims) -> list[Finding]:
    """``rims`` is (opening, flat header, its rim). The headers a rim makes nailers, said once
    with the worst; and each rim that is not counted, with why and what the header is left."""
    out: list[Finding] = []
    held: dict[str, RimHeader] = {}
    for tag, header, rim in rims:
        if not rim.missing:
            held[tag] = rim
            continue
        left = "" if rim.plf is None else (
            f". {rim.plf:.0f} plf stands over it ({rim.basis}); its flat {header.profile} alone "
            f"under that bends to {flat_bending_psi(header, rim.plf):,.0f} psi, against "
            f"{FB_PSI:,.0f}")
        out.append(_advisory(cid, f"{tag}: {rim.describe()}{left}", (tag,), Result.ADVISORY,
                             "clear the rim over the opening of what is named, or size the header "
                             "for all that stands over it", code=CODE))
    if held:
        worst = max(held, key=lambda tag: held[tag].ratio)
        out.append(_advisory(cid, f"{len(held)} flat header(s) are nailers under a floor's rim "
                             f"that carries what is over them. The worst, {worst}: "
                             f"{held[worst].describe()}", tuple(held), Result.PASS, code=CODE))
    return out


def _lap(rim, along, lo, hi) -> float:
    a, b = sorted((along(rim.p0), along(rim.p1)))
    return min(b, hi) - max(a, lo)


def _rims(model, along, across, lo, hi):
    """(floor, rim) of every edge rim on the wall's line over any of the span, lowest first."""
    return sorted(((floor, m) for floor in model.floors for m in floor.members
                   if m.child_key.startswith(EDGE_RIM_PREFIX)
                   and max(abs(across(m.p0)), abs(across(m.p1))) <= _ON_LINE_M
                   and _lap(m, along, lo, hi) > 0), key=lambda fm: fm[1].z0_m)


def _kings(wall, header, along, lo, hi) -> tuple[list[float], list[str]]:
    """How far past the opening its full-height studs stand, and what R602.7.2 finds short."""
    need = math.ceil((hi - lo) / 2 / _IN / _STUD_OC_IN - 1e-6)
    sides: tuple[list[float], list[float]] = ([], [])
    pack = f"king-{header.child_key.split('-', 1)[1]}-"
    for m in wall.members:
        if m.child_key.startswith(pack):
            s = along(m.p0)
            sides[s > hi].append(lo - s if s < lo else s - hi)
    short = min(len(side) for side in sides)
    return [*sides[0], *sides[1]], [] if short >= need else [
        f"{short} full-height stud(s) at an end, under the {need} of R602.7.2"]


def _holes(model, floor, rim, along, lo, hi) -> list[str]:
    radii = run_radii(model)
    k = 0 if floor.direction == "x" else 1
    out = []
    for _kind, tag, path, z in run_polylines(model):
        if len(path) < 2 or len(z) != len(path):
            continue
        for i in range(len(path) - 1):
            for hit in leg_crossings(floor, path[i], path[i + 1], z[i], z[i + 1]):
                at = list(rim.p0)
                at[k] = hit.station_m
                if (hit.member_key == rim.child_key
                        and lo < along(at) + radii.get(tag, 0.0)
                        and along(at) - radii.get(tag, 0.0) < hi):
                    out.append(tag)
    return list(dict.fromkeys(out))


def _points(ctx, wall, rims, along, across, lo, hi) -> list[str]:
    """What stands or hangs on a rim over the span. An opening above as wide as the span takes
    whatever is over it to its own jambs, which are read as standing on the rim under them."""
    out: list[str] = []
    for floor, rim in rims:
        k = 0 if floor.direction == "x" else 1

        def station(s, rim=rim, k=k):
            at = list(rim.p0)
            at[k] = s
            return along(at)
        out += [p.source for p in rim_point_loads(ctx.model, floor, rim)
                if min(station(p.lo_m), station(p.hi_m)) < hi - 1e-4
                and max(station(p.lo_m), station(p.hi_m)) > lo + 1e-4]
        out += [f"{floor.tag}'s {m.child_key}" for m in floor.members
                if m.child_key.startswith("header-") and any(
                    lo < along(p) < hi and abs(across(p) - across(rim.p0)) <= _ON_LINE_M
                    for p in (m.p0, m.p1))]
        out += [f"{seat.door}'s sill beam" for seat in seat_loads(
            ctx, SimpleNamespace(ro_lo=lo, ro_hi=hi, plies=(rim,)), wall)]
        if any(_covers(ctx.model.wall(o.host_wall), o, floor, along, across, lo, hi)
               for o in ctx.model.openings):
            break
    return [f"{what} loads it at a point inside the span" for what in dict.fromkeys(out)]


def _covers(host, opening, floor, along, across, lo, hi) -> bool:
    if (host is None or abs(host.frame_base_z_m - floor.deck_z1_m) > 2 * _IN
            or max(abs(across(p)) for p in host.axis) > _ON_LINE_M):
        return False
    (ux, uy), _along, _across = _frame(host.axis)
    ends = sorted(along((host.axis[0][0] + ux * s, host.axis[0][1] + uy * s))
                  for s in (opening.center_along_m - opening.width_m / 2,
                            opening.center_along_m + opening.width_m / 2))
    return ends[0] <= lo + 1e-4 and ends[1] >= hi - 1e-4


def _line_load(ctx, index, wall, rims, along, across, lo, hi) -> HeaderLineLoad | str:
    condition = index.condition(wall, lo, hi)
    if condition.floors or condition.roofs:
        return "joists or rafters bear on the wall, and a rim's row is not read for them"
    load = header_line_load(ctx, index, wall, condition, (lo, hi))
    if isinstance(load, str):
        return load
    dead, live, parts, done = load.dead_plf, load.live_plf, [load.basis], set()
    for floor, rim in rims:
        level = round(rim.z0_m, 2)
        if level in done:  # two fields meeting on the line are one floor
            continue
        done.add(level)
        feet = _edge_bay_m(floor, rim, along, across, lo, hi) / M_PER_FT
        dead += feet * FLOOR_DEAD_LOAD_PSF
        live += feet * FLOOR_LIVE_LOAD_PSF
        parts.append(f"{floor.tag} {feet:.1f}'")
    return HeaderLineLoad(dead, live, load.snow_plf, ", ".join(parts))


def _edge_bay_m(floor, rim, along, across, lo, hi) -> float:
    """Half the bay to the joist or trimmer beside the rim, and the deck outboard of it."""
    at = across(rim.p0)
    gaps = [gap for m in floor.members if m.category in ("joist", "trimmer")
            and abs(across(m.p0) - across(m.p1)) < 1e-6 and _lap(m, along, lo, hi) > 0
            and (gap := abs(across(m.p0) - at)) > 1e-6]
    deck = [across(p) for p in floor.deck_outline]
    return min(gaps, default=0.0) / 2 + (min(at - min(deck), max(deck) - at) if deck else 0.0)
