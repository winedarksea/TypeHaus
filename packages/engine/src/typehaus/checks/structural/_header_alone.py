"""A sawn header by itself under all that stands over its opening: bending, shear and bearing.

Table R602.7's roof row knows a roof, not the walls, floor edges and jamb packs a gable end puts on
a lower header, so a row alone does not pass one. SPF No. 2 (``library/sawn_lumber``), a simple span
between the middles of its jacks. No C_r: two or three plies are nailed, not spaced. C_L is 1.0 only
to a depth of 4 times the breadth with the ends nailed to the kings (NDS 4.4.1); the table's 0.70 is
read beside this. Oracle: ``houses/catlin/notes/header_spans_r602_7.md`` section 6.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from typehaus.engineering.jamb_takedown import WALL_DEAD_PSF, wall_dead_psf
from typehaus.findings import Result
from typehaus.library import sawn_lumber as sawn
from typehaus.quantities import M_PER_FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.beam_bearings import BeamBearing, BeamSpan
from typehaus.resolve.beam_takedown import TOTAL_COMBOS, Load, _end_shears, _moments
from typehaus.resolve.framing.header_choice import plate_underside_at
from typehaus.resolve.framing.profiles import cross_section

_SIZE = re.compile(r"^(?:(\d+)-)?2x(\d+)$")
_DB_MAX = 4.0
CODE = "NDS 2018 3.3, 3.4, 3.10; IRC R301.5"


@dataclass(frozen=True)
class Alone:
    profile: str
    #: (what, stress, allowable, ratio), worst first; empty where it was not graded.
    states: tuple[tuple[str, float, float, float], ...]
    unknown: tuple[str, ...]
    load: str

    @property
    def result(self) -> Result:
        """An overstress stands whatever else is still to add."""
        if self.states and self.states[0][3] > 1.0 + 1e-9:
            return Result.FAIL
        return Result.UNKNOWN if self.unknown or not self.states else Result.PASS

    def describe(self) -> str:
        said = "; ".join(f"{what} {stress:,.0f} of {allowed:,.0f} psi ({ratio:.2f})"
                         for what, stress, allowed, ratio in self.states)
        gaps = f"not sized: {'; '.join(self.unknown)}" if self.unknown else ""
        return (f"The {self.profile} alone under {self.load or 'its load'}: "
                + "; ".join(part for part in (said, gaps) if part))


def header_alone(ctx, wall, header, over, jacks: int, lo: float, hi: float) -> Alone:
    """``over`` is ``_opening_loads.opening_loads`` for the clear span ``lo``..``hi``."""
    match = _SIZE.match(header.profile)
    size = cross_section(header.profile)
    flat = match is not None and match[1] is None
    b, d = size.width_m / _IN, size.depth_m / _IN
    if flat:  # loaded on its wide face
        b, d = max(b, d), min(b, d)
    fb = sawn.fb_psi(int(match[2]), flat) if match else None
    load = over.describe() if over.loads else ""
    unknown = list(over.unknown)
    if fb is None or d / b > _DB_MAX:
        unknown.append(f"no design value is read here for a {header.profile}")
    if not jacks:
        unknown.append("no jack stud is framed under its ends")
    if not over.loads or fb is None or d / b > _DB_MAX or not jacks:
        return Alone(header.profile, (), tuple(unknown), load)
    seat = jacks * 1.5 * _IN
    span = BeamSpan(BeamBearing((), lo - seat, lo, "post"), BeamBearing((), hi, hi + seat, "post"),
                    lo - seat / 2, hi + seat / 2)
    # The line runs on over the bearings, and the short wall over the header is on it too.
    loads = [replace(over.loads[0], lo=span.left.lo, hi=span.right.hi), *over.loads[1:],
             _wall_over(ctx, wall, header, span)]
    worst: dict[str, tuple[float, float, float]] = {}
    for combo in (*TOTAL_COMBOS, (1.0, 0.0, 0.0)):
        cd = sawn.CD_SNOW if combo[2] else sawn.CD_LIVE if combo[1] else sawn.CD_DEAD
        moment = max(_moments(loads, combo, span))
        shear = max(_end_shears(loads, combo, span))
        end = (shear + loads[0].of(combo) * seat / 2 / M_PER_FT
               + max(sum(x.of(combo) for x in over.beside if a <= x.lo <= b)
                     for a, b in ((lo - seat, lo), (hi, hi + seat))))
        for what, stress, allowed in (
                ("bending", 12 * moment / (b * d ** 2 / 6), fb * cd),
                ("shear", 1.5 * shear / (b * d), sawn.FV_PSI * cd),
                ("bearing", end / (b * seat / _IN), sawn.FC_PERP_PSI)):
            if what not in worst or stress / allowed > worst[what][2]:
                worst[what] = (stress, allowed, stress / allowed)
    states = sorted(((what, *row) for what, row in worst.items()), key=lambda s: -s[3])
    return Alone(header.profile, tuple(states), tuple(unknown), load)


def _wall_over(ctx, wall, header, span: BeamSpan) -> Load:
    """The header and the plates and cripples over it, at the wall's own weight."""
    underside = plate_underside_at(ctx.plan, wall)
    at = (span.lo, (span.lo + span.hi) / 2, span.hi)
    top = max(underside(s) for s in at) + 3.0 * _IN if underside else wall.z1_m
    psf = wall_dead_psf(ctx.plan, wall) or WALL_DEAD_PSF
    return Load(span.left.lo, span.right.hi, psf * max(0.0, top - header.z0_m) / M_PER_FT, 0.0, 0.0,
                "the wall over it")
