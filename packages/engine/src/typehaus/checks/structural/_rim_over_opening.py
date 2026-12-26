"""The floor's edge rim over a wall opening, read as the header on the rim maker's published table:
Weyerhaeuser TJ-8000 (March 2025) pp.4-6, 1-ply rows, for a wall no joist frames onto (a gable
end's lower storeys).

The table is the authority for the rim's size. IRC 2018 R602.7.2 (read for Minnesota at up.codes,
2026-12-25) sizes a rim header off Table R602.7(1), which has no LSL row, so it is cited only for
the full-height studs. The rim is credited only where the model shows each of these; otherwise
``missing`` says which it does not:

* the plan names the board (``JoistSpec.edge_rim_board``) and p.6 has its row at the span, centre
  to centre of the full-height studs;
* one piece over the opening, no joint within 12" of it (p.5) nor 6" past the outer full-height
  stud (Figure R602.7.2);
* no hole over an opening wider than 24" (p.4);
* uniform load only (p.6), all of ``_opening_loads``' line;
* on each side, a full-height stud for every one displaced by half the span (R602.7.2);
* the end load, with what lands beside the opening on the same studs, on the full-height studs at
  their real width, at p.5's vertical row;
* the wall's top plate runs 4 1/2" past the opening under the rim. That is how p.6's least end
  bearing is met: rim on plate, not on stud.

p.6 leaves out the header's own weight. Oracle: ``houses/catlin/notes/header_spans_r602_7.md``
section 6.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.structural._opening_loads import lap, plate_top_m
from typehaus.findings import Finding, Result
from typehaus.library.rim_boards import HEADER_PRODUCTS, MIN_BEARING_IN, header_row, rim_board
from typehaus.quantities import M_PER_FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.band_headers import _frame
from typehaus.resolve.beam_takedown import TOTAL_COMBOS
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.mep_crossings import leg_crossings
from typehaus.resolve.mep_envelopes import run_polylines, run_radii
from typehaus.resolve.model import EDGE_RIM_PREFIX

CODE = "TJ-8000 pp.4-6; full-height studs, IRC R602.7.2"
_JOINT_IN, _PAST_STUD_IN, _HOLE_SPAN_IN = 12.0, 6.0, 24.0
#: Table R602.3(5)'s closest spacing, so the most studs an opening can displace.
_STUD_OC_IN = 16.0
_STUD_IN = 1.5
_ON_LINE_M = 3.0 * _IN
_SEAT_M = 0.5 * _IN


@dataclass(frozen=True)
class RimHeader:
    floor: str
    plf: float
    basis: str
    row: tuple[float, float] | None  # (span ft, plf)
    missing: tuple[str, ...]
    clear_in: float  # no joint this near the opening
    studs: int
    end_lb: float
    bearing_lb: float

    @property
    def ratio(self) -> float:
        return max(self.plf / self.row[1], self.end_lb / self.bearing_lb)

    def describe(self) -> str:
        if self.missing:
            return f"{self.floor}'s rim over it is not counted: {'; '.join(self.missing)}"
        return (f"{self.floor}'s rim over it carries {self.plf:.0f} plf ({self.basis}) of the "
                f"{self.row[1]:,.0f} plf at {self.row[0]:g}' ({self.plf / self.row[1]:.2f}). It "
                "runs on over an unbroken top plate past the opening, and each end puts "
                f"{self.end_lb:,.0f} lb on the {self.studs} full-height stud(s) under that plate, "
                f"good for {self.bearing_lb:,.0f} lb at their real width "
                f"({self.end_lb / self.bearing_lb:.2f}). The maker's 4 1/2\" of end "
                "bearing is met by the rim on the plate, not by the studs")

    def site(self) -> str:
        return site_words(self.clear_in)


def site_words(clear_in: float) -> str:
    """What the finished work must keep for the credit to hold."""
    return (f"On site: no joint in that rim over the opening or within {clear_in:g}\" of either "
            "side of it, no hole through it over the opening, and no post, beam or hanger on it "
            "there")


def rim_over(ctx, wall, header, over, lo: float, hi: float) -> RimHeader | None:
    """The edge rim over the opening ``header`` frames, ``lo``..``hi`` along ``wall``, or None
    where no floor lays one there. ``over`` is ``_opening_loads.opening_loads``."""
    _u, along, across = _frame(wall.axis)
    top = plate_top_m(wall)
    seated = [(floor, m) for floor in ctx.model.floors if top is not None for m in floor.members
              if m.child_key.startswith(EDGE_RIM_PREFIX) and abs(m.z0_m - top) <= _SEAT_M
              and max(abs(across(m.p0)), abs(across(m.p1))) <= _ON_LINE_M
              and lap(m, along, lo, hi) > 0]
    if not seated:
        return None
    # Where two rims meet over the opening, neither spans it: the longer lap is the one read.
    floor, rim = max(seated, key=lambda fm: lap(fm[1], along, lo, hi))
    kings = _kings(wall, header, along, lo, hi)
    past = [s for side in kings for s in side]
    studs = min(len(side) for side in kings)
    need = math.ceil((hi - lo) / 2 / _IN / _STUD_OC_IN - 1e-6)
    missing = [] if studs >= need else [
        f"{studs} full-height stud(s) at an end, under the {need} of R602.7.2"]
    a, b = sorted((along(rim.p0), along(rim.p1)))
    reach = min(lo - a, b - hi) / _IN
    outer = max(past) / _IN + _STUD_IN / 2 if past else 0.0
    clear = max(_JOINT_IN, outer + _PAST_STUD_IN)
    if reach < clear - 1e-6:
        missing.append(f"it ends {reach:.2f}\" past the opening, under {clear:g}\"" if reach > 0
                       else "it ends over the opening")
    if hi - lo > _HOLE_SPAN_IN * _IN:
        missing += [f"{tag} is bored through it over the opening"
                    for tag in _holes(ctx.model, floor, rim, along, lo, hi)]
    missing += [f"{what} loads it at a point inside the span"
                for what in dict.fromkeys(p.what for p in over.points)]
    missing += over.unknown
    section = cross_section(rim.profile)
    board = rim_board(section.width_m / _IN, section.depth_m / _IN)
    if not any(m.child_key.startswith("plate-top") and abs(m.z1_m - top) <= _SEAT_M
               and min(along(m.p0), along(m.p1)) <= lo - MIN_BEARING_IN * _IN + 1e-6
               and max(along(m.p0), along(m.p1)) >= hi + MIN_BEARING_IN * _IN - 1e-6
               for m in wall.members):
        missing.append(f"the top plate under it does not run {MIN_BEARING_IN:g}\" past the "
                       "opening at each end")
    near = outer * _IN
    missing += [f"{what} lands on the studs beside the opening, its load not known"
                for at, what in over.beside_unknown if lo - near <= at <= hi + near]
    named = ctx.plan.by_tag(floor.tag).joists.edge_rim_board
    span_ft = (hi - lo + (max(past) + min(past) if past else 0.0)) / M_PER_FT
    row = header_row(board, span_ft) if board and board.product == named else None
    plf, reads = over.line_plf, f"read here: {', '.join(HEADER_PRODUCTS)}"
    # A pack is centred up to half its own width past the outer stud and still stands on it.
    end_lb = plf * ((hi - lo) / 2 / M_PER_FT + outer / 12) + max(
        sum(max(x.of(f) for f in TOTAL_COMBOS) for x in over.beside if 0 <= side(x.lo) <=
            near + _STUD_IN * _IN) for side in (lambda s: lo - s, lambda s: s - hi))
    bearing_lb = board.vertical_plf * studs * _STUD_IN / 12 if board else 0.0
    if named is None:
        missing.append("the plan does not name the rim board (set JoistSpec.edge_rim_board on "
                       f"{floor.tag}; {reads})")
    elif row is None:
        missing.append(f"no maker's header row is read here for a {rim.profile} of {named} at "
                       f"{span_ft:.2f}' ({reads})")
    elif over.loads:
        if plf > row[1]:
            missing.append(f"it is asked for {plf:.0f} plf ({over.basis}), and its row is "
                           f"{row[1]:,.0f} at {row[0]:g}'")
        if end_lb > bearing_lb:
            missing.append(f"its end bears {end_lb:,.0f} lb, over {bearing_lb:,.0f} on "
                           f"{studs} stud(s)")
    return RimHeader(floor.tag, plf, over.basis, row, tuple(missing), clear, studs, end_lb,
                     bearing_lb)


def held_findings(cid: str, held: dict[str, RimHeader]) -> list[Finding]:
    """The flat headers a counted rim makes nailers, by opening, said once with the worst."""
    if not held:
        return []
    worst = max(held, key=lambda tag: held[tag].ratio)
    return [_advisory(cid, f"{len(held)} flat header(s) are nailers under a floor's rim that "
                      f"carries what is over them ({', '.join(held)}). The worst, {worst}: "
                      f"{held[worst].describe()}. "
                      f"{site_words(max(r.clear_in for r in held.values()))}",
                      tuple(held), Result.PASS, code=CODE)]


def _kings(wall, header, along, lo, hi) -> tuple[list[float], list[float]]:
    """How far past the opening each side's full-height studs stand."""
    sides: tuple[list[float], list[float]] = ([], [])
    pack = f"king-{header.child_key.split('-', 1)[1]}-"
    for m in wall.members:
        if m.child_key.startswith(pack):
            s = along(m.p0)
            sides[s > hi].append(lo - s if s < lo else s - hi)
    return sides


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
