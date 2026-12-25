"""The parts of ``deck_post`` other calculations read: its basis and version, the detailing rows,
the dowels' anchorage, and the §2.3.1 envelope. The records are ``deck_post``'s."""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.engineering import deck_post_working as W  # noqa: N812
from typehaus.engineering.column_cage import _Cage, _cover_in, _fc_psi, dowel_entry
from typehaus.engineering.dowel_development import (
    confinement_term,
    development_steps,
    general_development_in,
)
from typehaus.engineering.item import LimitState, Quantity, num
from typehaus.engineering.pier_basis import LIVE_LOAD_FACTOR, _Pier
from typehaus.engineering.retaining_basis import _BAR, PRESUMPTIVE_FC_PSI, REINFORCEMENT_FY_PSI
from typehaus.engineering.round_column_flexure import LEANING_EFFECTIVE_LENGTH_FACTOR, column_sway
from typehaus.wind import ASD_WIND_FACTOR

KIND = "deck_post"

#: Bumped whenever the arithmetic below changes — it rides in the fingerprint. Bumped to "2"
#: when ``Post.vertical_reinforcement`` arrived and this module stopped
#: reporting a bare INCOMPLETE and started grading a reinforced column; to "3" when
#: ``_detailing_only`` arrived and a pier whose axial demand the model cannot state stopped
#: publishing a d/c against an under-count and started publishing the six detailing limits
#: with the axial one named as missing; to "4" when ``_moment_column`` arrived and a column
#: that IS a deck's lateral system started being graded in BENDING at its base; to "5" when
#: the two base moments stopped being compared at working stress against a strength
#: capacity and were put on ASCE 7-16 §2.3.1's factored basis; to "6" for two changes made
#: together on 2026-09-18 — the dowels' ANCHORAGE into the concrete below joined the lap
#: that was already graded (the lap alone was half the joint, and the half it left out is
#: the one the fixed base depends on), and the P-M check became an ENVELOPE over §2.3.1's
#: five combinations at their own axial loads rather than one moment at 1.2D + 1.6L's; and
#: to "7" on 2026-09-20, when a WALL bearing along a beam stopped being an unmodelled load
#: and started being a derived LINE load in the dead term (``pier_basis.wall_line_loads``);
#: to "8" when a WALL-borne column's dowels started being graded for straight development
#: against the authored ``BarSpec.embedment``; to "9" on 2026-09-30, when an axially loaded
#: column larger than its load needs, and whose cage misses the gross 1% floor, took ACI 318-19
#: §10.3.1.2's reduced area for it; to "10" on 2026-11-22, when a footing pier (pinned, propped,
#: a pedestal above grade) left the scope for a prescriptive read (decision 16).
#: "11" on 2026-11-23 (review B-03/B-04/B-06/B-07/B-08): each column carries its beam's STATICS
#: reaction and the planter's dead weight, the §2.3.1 envelope runs with the planter on and off
#: and adds the floor-empty guard patterns, wind includes the guard, shafts and plank edge
#: (the porch curtains are stowed: owner basis), the lap
#: is graded against the authored projection, and a wall-borne dowel's development is the
#: general equation, graded once in ``column_support``.
BASIS_VERSION = "11"
BASIS = "IRC R507.4 (no row); ACI 318-19 Ch. 10, 22.4, 25.7 (reinforced) / 14.5 (plain)"

#: ACI 318-19 §10.6.1.1: "area of longitudinal reinforcement shall be at least 0.01Ag but
#: shall not exceed 0.08Ag" (§10.9.1 in 318-11). The floor is NOT a strength requirement —
#: it covers creep, shrinkage and the accidental moment no analysis names — which is why a
#: column at d/c 0.04 does not get to carry less than it.
COLUMN_MIN_REINFORCEMENT_RATIO = 0.01
COLUMN_MAX_REINFORCEMENT_RATIO = 0.08

#: ACI 318-19 §10.7.3.1(b): the minimum number of longitudinal bars is "four within
#: rectangular or circular ties". Six is §10.7.3.1(c)'s SPIRAL case and three is (a)'s
#: triangular-tie case; the three get confused constantly, and neither catlin pier is
#: spirally reinforced.
MIN_BARS_IN_CIRCULAR_TIES = 4

#: ACI 318-19 Table 22.4.2.1: ``alpha`` = 0.80 for a tied column, 0.85 for a spiral one, on
#: ``Pn,max = alpha * Po``. **It is not a safety factor, it is an eccentricity.** R22.4.2
#: records that these caps replaced the explicit minimum-eccentricity design ACI 318-71
#: carried, and that they correspond to e = 0.10h (tied) and 0.05h (spiral) — which is what
#: ``_slenderness`` below spends.
TIED_AXIAL_CAP = 0.80
TIED_EMBEDDED_ECCENTRICITY_RATIO = 0.10

#: ** THE MOMENT SIDE IS STRENGTH-LEVEL, AND IT WAS NOT UNTIL 2026-09-11. **
#: ``phi*Mn`` is a strength capacity and ``Pu`` is a factored axial load, so a P-M
#: interaction point comparing them against an ASD moment mixes two bases inside one
#: comparison. ``pier_basis`` publishes both base moments at working stress — wind because
#: ``balcony_wind.storey_shear_lb`` bakes §2.4.1's 0.6 in, the guard because R301.5's 200 lb
#: is a service concentrated load — so both are converted here, once, on the way in.
#:
#: ASCE 7-16 §2.3.1 combination 4 (1.2D + 1.0W + L + 0.5S) pairs wind at **1.0W**, so the
#: strength value is the ASD one divided back out by §2.4.1's 0.6. Combination 2
#: (1.2D + 1.6L) is what the guard load takes, and 1.6 is already ``pier_basis``'s
#: ``LIVE_LOAD_FACTOR`` — imported rather than restated so the axial and the moment side
#: cannot drift apart on the same number.
STRENGTH_FROM_ASD_WIND = 1.0 / ASD_WIND_FACTOR
GUARD_LOAD_FACTOR = LIVE_LOAD_FACTOR

#: ACI 318-19 §25.7.2.1 — ties are #3 for longitudinal bars #10 and smaller, #4 above that.
_TIE_BAR_FOR_SMALL_LONGITUDINAL = 3
_LARGEST_LONGITUDINAL_TAKING_A_NUMBER_3_TIE = 10


def _slenderness(pier: _Pier) -> tuple[float, float, float, float]:
    """``(k*lu/r, delta_ns, magnified e_min, the e the axial cap already embeds)`` in inches.

    ``k`` = 1.0, a LEANING column: designed non-sway for its own load, its P-delta shed to
    what holds its head. A column nothing holds never reaches here (``deck_post_unbraced``).
    """
    braced = column_sway(pier, pier.factored_lb, LEANING_EFFECTIVE_LENGTH_FACTOR)
    # §6.6.4.5.4's minimum moment, as the eccentricity it is: M2,min = Pu (0.6 + 0.03h).
    minimum_eccentricity = 0.6 + 0.03 * pier.diameter_in
    return (braced.slenderness, braced.magnifier, minimum_eccentricity * braced.magnifier,
            TIED_EMBEDDED_ECCENTRICITY_RATIO * pier.diameter_in)


def _detailing_states(pier: _Pier, area: float, minimum_steel: float,
                      cage: _Cage) -> tuple[LimitState, ...]:
    """The six limit states that DO NOT read the load — every one of ACI's detailing rules.

    Separated because they are exactly what stays gradeable when the demand is unknown. A
    1% steel floor, a four-bar minimum, a tie size and a tie pitch are properties of the
    section and the cage; none of them moves when a load the model cannot see is added.
    """
    _slender, magnifier, eccentricity, embedded = _slenderness(pier)
    steel = cage.area_in2
    # §25.7.2.2 — the least of 16 longitudinal diameters, 48 tie diameters, and the column's
    # own least dimension.
    tie_limit = min(16.0 * cage.bar_diameter_in, 48.0 * cage.tie_diameter_in, pier.diameter_in)
    required_tie = (_TIE_BAR_FOR_SMALL_LONGITUDINAL
                    if cage.bar <= _LARGEST_LONGITUDINAL_TAKING_A_NUMBER_3_TIE else 4)
    # Every row here is ``is_detailing``: each reaches exactly 1.000 when the design sits on
    # ACI's minimum, which is compliant and ordinary. Leaving them eligible to "govern" made
    # every pier in the register read "governing: bar count, d/c 1.00" beside a real axial
    # ratio of 0.04 — see ``LimitState.is_detailing``.
    def work(name: str) -> tuple:
        return W.detailing_steps(
            name, area, steel, minimum_steel, cage.count, _BAR[cage.bar][0], cage.tie_bar,
            required_tie, cage.tie_spacing_in, tie_limit, cage.bar_diameter_in,
            cage.tie_diameter_in, pier.diameter_in, eccentricity, magnifier, embedded)

    return (
        LimitState("longitudinal steel", minimum_steel, steel, "in2",
                   f"ACI 318-19 §10.6.1.1 minimum {COLUMN_MIN_REINFORCEMENT_RATIO:.2f} Ag",
                   is_detailing=True, working=work("longitudinal steel")),
        LimitState("steel ratio ceiling", steel, COLUMN_MAX_REINFORCEMENT_RATIO * area, "in2",
                   f"ACI 318-19 §10.6.1.1 maximum {COLUMN_MAX_REINFORCEMENT_RATIO:.2f} Ag",
                   is_detailing=True, working=work("steel ratio ceiling")),
        LimitState("bar count", float(MIN_BARS_IN_CIRCULAR_TIES), float(cage.count), "bars",
                   "ACI 318-19 §10.7.3.1(b), four within rectangular or circular ties",
                   is_detailing=True, working=work("bar count")),
        LimitState("tie size", float(required_tie), float(cage.tie_bar), "bar no.",
                   "ACI 318-19 §25.7.2.1 — #3 for longitudinal bars #10 and smaller",
                   is_detailing=True, working=work("tie size")),
        LimitState("tie spacing", cage.tie_spacing_in, tie_limit, "in",
                   f"ACI 318-19 §25.7.2.2, least of 16db ({16.0 * cage.bar_diameter_in:.1f}\"), "
                   f"48dt ({48.0 * cage.tie_diameter_in:.1f}\"), h ({pier.diameter_in:.1f}\")",
                   is_detailing=True, working=work("tie spacing")),
        LimitState("minimum eccentricity", eccentricity, embedded, "in",
                   f"ACI 318-19 §6.6.4.5.4 e_min magnified by §6.6.4.5.2 delta_ns "
                   f"{magnifier:.3f}, against the {TIED_EMBEDDED_ECCENTRICITY_RATIO:.2f}h "
                   f"R22.4.2 says the {TIED_AXIAL_CAP:.2f} cap already carries",
                   is_detailing=True, working=work("minimum eccentricity")),
    )


def _dowel_anchorage(pier: _Pier, cage: _Cage, fc_psi: float) -> LimitState | None:
    """The other half of the dowel joint: does the bar DEVELOP in the concrete below it?

    ** THE LAP STATE ALONE WAS HALF A CHECK. ** ``dowel lap, class B`` grades the splice
    between the dowel and the column bar and bounds it by the column's own height. It says
    nothing about the end the fixed base depends on: whether the dowel develops below.

    **Into a pad or footing: HOOKED.** ACI 318-19 §25.4.3.1 develops a #5 in about 8" hooked
    at 5,000 psi against 21" straight, and a 12" pad has about 8" to give. ψr 1.0 (ties
    continue through the joint, §25.4.3.3) and ψo 1.0 (confined) are conditions a reviewer
    confirms on the drawing; the citation says so.

    **Into a wall: STRAIGHT, against the authored ``BarSpec.embedment``** (since 2026-09-20;
    until then it returned ``None`` because nothing bounded the stem). Table 25.4.2.3 ld at the
    WALL's f'c, ψt 1.0 — ψt's 1.3 is for HORIZONTAL bars with >12" of concrete cast below,
    and a dowel is vertical. The embedment is itself bounded by the stem height less the
    wall's cover; an authored figure past that is refused and the stem governs. Any hook at
    the dowel's foot is not credited. ``None`` comes back where no embedment is authored.
    """
    from typehaus.resolve.rebar.detailing import (
        development_length_in,
        hooked_development_in,
    )

    if pier.base_thickness_in <= 0.0:
        return None
    if pier.base_kind == "wall":
        entry = dowel_entry(pier)
        if entry is None or entry.embedment is None:
            return None
        base_fc = pier.base_fc_psi or PRESUMPTIVE_FC_PSI
        cover_in = pier.base_cover_in if pier.base_cover_in is not None else _cover_in(pier)
        dowel_db = _BAR[entry.bar][1]
        # The dowels sit one bar inside the verticals on the cage's ring (``column_support``).
        ring = (pier.diameter_in / 2.0 - _cover_in(pier) - cage.tie_diameter_in
                - cage.bar_diameter_in / 2.0 - (cage.bar_diameter_in + dowel_db) / 2.0)
        half_spacing = ring * math.sin(math.pi / cage.count)
        confinement = confinement_term(cover_in + dowel_db / 2.0, half_spacing, dowel_db)
        ld = general_development_in(dowel_db, base_fc, REINFORCEMENT_FY_PSI, confinement)
        simplified = development_length_in(entry.bar, base_fc)
        stem = pier.base_thickness_in - cover_in
        authored = float(entry.embedment.inches)
        refused = authored > stem
        dev = development_steps(
            bar_diameter_in=dowel_db, fc_psi=base_fc, fy_psi=REINFORCEMENT_FY_PSI,
            cover_to_centre_in=cover_in + dowel_db / 2.0, half_spacing_in=half_spacing,
            length_in=ld)
        return LimitState(
            "dowel anchorage into the base", ld, min(authored, stem), "in",
            f"ACI 318-19 §25.4.2.4 general equation for a #{entry.bar} dowel in the wall below "
            f"at f'c {base_fc:,.0f} psi: (c_b + K_tr)/d_b {confinement:.2f} (c_b the lesser of "
            f"{cover_in + dowel_db / 2.0:.2f}\" cover to the bar's centre and half the "
            f"{2.0 * half_spacing:.2f}\" bar spacing; capped at 2.5), psi_s 0.8, psi_t 1.0 "
            f"(vertical bar), psi_e 1.0 (zinc, §25.4.2.5), the 12\" floor of §25.4.2.1; "
            f"Table 25.4.2.3's simplified row reads {simplified:.1f}\" and is the bound; "
            f"against the authored {authored:g}\" embedment"
            + (f" — REFUSED: the stem holds only {stem:.1f}\" ({pier.base_thickness_in:.2f}\" "
               f"less {cover_in:g}\" cover), which is graded instead" if refused else
               f", inside the {pier.base_thickness_in:.2f}\" stem less {cover_in:g}\" cover")
            + ". No hook at the foot is credited",
            combination=W.NO_LOAD[0],
            working=W.anchorage_wall_steps(dev, simplified, stem, authored,
                                           min(authored, stem), refused))
    ldh = hooked_development_in(cage.bar, fc_psi, psi_r_one=True, psi_o_one=True)
    # The PAD's cover, not the column's: until 2026-09-23 this read the column cage's 2" and
    # credited the hook 1" of the pad's 3" bottom cover.
    cover_in = pier.base_cover_in if pier.base_cover_in is not None else _cover_in(pier)
    # The hook turns at the bottom mat's level, so what is available is the pour's depth
    # less the cover it is cast on and the bar's own bend. Taking the full thickness would
    # credit concrete outside the bar.
    available = pier.base_thickness_in - cover_in - cage.bar_diameter_in
    return LimitState(
        "dowel anchorage into the base", ldh, max(available, 0.0), "in",
        f"ACI 318-19 §25.4.3.1 standard-hook development in the {pier.base_kind} below, "
        f"psi_e 1.0 (zinc, §25.4.2.5), psi_r 1.0 (hook enclosed by the column's ties "
        f"through the joint, §25.4.3.3), psi_o 1.0 (confined) — against the "
        f"{pier.base_thickness_in:g}\" pour less {cover_in:g}\" cover and one bar "
        f"diameter. CONFIRM the tie continuation and the side cover on the drawing: both "
        f"psi factors are 1.6 and 1.25 without them", combination=W.NO_LOAD[0],
        working=W.anchorage_hook_steps(ldh, pier.base_thickness_in, cover_in,
                                       cage.bar_diameter_in, available))


@dataclass(frozen=True)
class _Combination:
    """One ASCE 7-16 §2.3.1 combination, as the (Pu, Mu) pair it puts on this column."""

    label: str
    axial_lb: float
    moment_lb_ft: float
    #: The standard's own case letters against their factors, for ``LimitState``'s typed
    #: half — so the analysis export carries the combination that actually governed rather
    #: than re-reading it out of ``label``'s prose.
    factors: tuple[tuple[str, float], ...] = ()
    #: The axial load and the moment as the equation and numbers the sheet prints.
    axial_eq: str = ""
    axial_numbers: str = ""
    moment_eq: str = ""
    moment_numbers: str = ""


def _combinations(pier: _Pier, wind_mu: float, guard_mu: float) -> tuple[_Combination, ...]:
    """ASCE 7-16 §2.3.1, each at ITS OWN axial load, and each with the planter on and off.

    ** A LARGER AXIAL IS NOT AUTOMATICALLY CONSERVATIVE ON AN INTERACTION CURVE, AND THAT IS
    THE WHOLE REASON THIS EXISTS. ** Until 2026-09-18 this module took one axial — ``1.2D +
    1.6L``, ``_Pier.factored_lb`` — found the P-M point there, and compared the LARGER of the
    two moments against it. Below the balance point, which is where every column in this
    house sits, moment capacity *rises* with axial compression. So the combination that
    actually threatens a wind-loaded column is **§2.3.1 combination 5, ``0.9D + 1.0W``**: the
    full lateral moment at the smallest axial load the Code will let you count on. Grading
    the full wind moment at ``1.2D + 1.6L``'s axial credited compression that the governing
    case does not have.

    The planter is dead load that may not be there (a planter over this beam, or none), so
    every combination with a moment runs at both dead loads, and the lower one is the threat
    below the balance point. The two **floor-empty** guard patterns put the 200 lb guard load
    on the column with the deck's live load absent (ASCE 7-16 §4.3.3's partial loading):
    ``1.2D + 1.6L_g`` and ``1.2D + 1.0W + L_g``, the lowest axial a guard load can meet.

    The guard's 200 lb (IRC R301.5) is an occupancy live load, so it rides the L term: full
    in combinations 2 and 4, absent where L is. Wind and guard are taken CONCURRENTLY in
    combination 4, which is conservative — nobody leans on a rail in a design windstorm —
    and cheap, because it is not the case that governs. The deck's live load is the beam's
    STATICS reaction (``balcony_loads``), not an equal split.
    """
    live = pier.deck_live_effective_lb
    snow = pier.roof_tributary_ft2 * pier.roof_snow_psf
    cases = [("", pier.dead_lb)]
    if pier.planter_lb > 0.0:
        cases = [(", planter on", pier.dead_lb), (", planter off", pier.dead_unplanted_lb)]

    def combo(label: str, dead: float, d_f: float, l_f: float, s_f: float, moment: float,
              m_eq: str, m_num: str, factors: tuple[tuple[str, float], ...]) -> _Combination:
        eq, nums = [f"{d_f:g} D"], [f"{d_f:g} x {num(dead)}"]
        for symbol, f, value in (("L_deck", l_f, live), ("S", s_f, snow)):
            if f and value:
                eq.append(f"{f:g} {symbol}")
                nums.append(f"{f:g} x {num(value)}")
        axial = d_f * dead + l_f * live + s_f * snow
        return _Combination(label, axial, moment, factors, " + ".join(eq), " + ".join(nums),
                            m_eq, m_num)

    gm, wm = num(guard_mu), num(wind_mu)
    out: list[_Combination] = [_Combination("1.4D", 1.4 * pier.dead_lb, 0.0, (("D", 1.4),),
                                            "1.4 D", f"1.4 x {num(pier.dead_lb)}", "0", "0")]
    for suffix, dead in cases:
        out += [
            combo(f"1.2D + 1.6L + 0.5S{suffix}", dead, 1.2, 1.6, 0.5, guard_mu, "M_g", gm,
                  (("D", 1.2), ("L", 1.6), ("S", 0.5))),
            combo(f"1.2D + 1.6S + 0.5W{suffix}", dead, 1.2, 0.0, 1.6, 0.5 * wind_mu,
                  "0.5 M_w", f"0.5 x {wm}", (("D", 1.2), ("S", 1.6), ("W", 0.5))),
            combo(f"1.2D + 1.0W + L + 0.5S{suffix}", dead, 1.2, 1.0, 0.5,
                  wind_mu + guard_mu / GUARD_LOAD_FACTOR, "M_w + M_g / 1.6",
                  f"{wm} + {gm} / 1.6", (("D", 1.2), ("W", 1.0), ("L", 1.0), ("S", 0.5))),
            # Floor empty, someone leaning on the guard: the guard is the only live load.
            combo(f"1.2D + 1.6L_guard, floor live absent{suffix}", dead, 1.2, 0.0, 0.0,
                  guard_mu, "M_g", gm, (("D", 1.2), ("L", 1.6))),
            combo(f"1.2D + 1.0W + L_guard, floor live absent{suffix}", dead, 1.2, 0.0, 0.0,
                  wind_mu + guard_mu / GUARD_LOAD_FACTOR, "M_w + M_g / 1.6",
                  f"{wm} + {gm} / 1.6", (("D", 1.2), ("W", 1.0), ("L", 1.0))),
            # The one that governs a lightly loaded lateral column, and the one a single-axial
            # check could not see: full wind at the smallest axial the Code permits.
            combo(f"0.9D + 1.0W{suffix}", dead, 0.9, 0.0, 0.0, wind_mu, "M_w", wm,
                  (("D", 0.9), ("W", 1.0))),
        ]
    return tuple(out)


def _inputs(pier: _Pier, area: float, steel: float, cage: _Cage | None) -> tuple[Quantity, ...]:
    # A column on its beam's STATICS reaction carries no roof and no tributary-area demand: the
    # three unused areas are not inputs (fingerprint hygiene), while the loads are.
    statics = pier.deck_dead_lb is not None and pier.roof_tributary_ft2 == 0.0
    base = (
        Quantity("column_diameter", pier.diameter_in, "in", 0.5),
        Quantity("column_height", pier.height_in, "in", 0.01),
        Quantity("gross_area", area, "in2", 0.1),
        *(() if statics else (Quantity("tributary_area", pier.tributary_ft2, "ft2", 0.01),)),
        # ** PUBLISHED SEPARATELY, AND NOT SUMMED INTO THE LINE ABOVE. ** A deck carries IRC
        # Table R301.5's 40 psf; a roof carries SNOW, which on this site is 50 and therefore
        # the LARGER. Folding them together would grade the roof's share at 40. It is printed
        # because a reader seeing "tributary_area 0 ft2" beside a four-figure demand would
        # reasonably conclude the demand was invented -- which is the failure this pair of
        # terms exists to make visible.
        *(() if statics else (
            Quantity("roof_tributary_area", pier.roof_tributary_ft2, "ft2", 0.01),)),
        # The DESIGN snow, which on a house authoring `roof_beam_snow_psf` is the drifted
        # case the beam overhead was designed for and not the ground snow. It is a
        # fingerprint input, so raising the design snow stales a seal — correctly: the
        # demand this record published moved with it.
        *(() if statics else (Quantity("roof_snow", pier.roof_snow_psf, "psf", 0.1),)),
        Quantity("carried_dead", pier.carried_dead_lb, "lb", 1.0),
        # ** PUBLISHED SEPARATELY FOR THE REASON THE ROOF TRIBUTARY IS. ** A wall bearing
        # along a beam this pier carries is POUNDS, not an area, so it appears in no
        # tributary above and a reader summing the areas against the dead load would come up
        # short and reasonably conclude the demand was invented. It is also inside the
        # fingerprint, which is the point: retype that wall's cladding and the seal stales,
        # because the demand this record published moved with it.
        Quantity("wall_dead", pier.wall_dead_lb, "lb", 1.0),
        # Dead load WITHOUT the planter: a reader reconciling it against the beam's own statics
        # (and the analytical graph's dead case) finds the planter on the next line, a case.
        Quantity("dead_load", pier.dead_unplanted_lb, "lb", 1.0),
        Quantity("live_load", pier.live_lb, "lb", 1.0),
        Quantity("planter_dead", pier.planter_lb, "lb", 1.0),
        Quantity("fc", _fc_psi(pier), "psi", 1.0),
    )
    if cage is None:
        return base
    return base + (
        Quantity("longitudinal_steel", steel, "in2", 0.01),
        Quantity("bar_count", float(cage.count), "bars", None),
        Quantity("bar_number", float(cage.bar), "bar no.", None),
        Quantity("tie_number", float(cage.tie_bar), "bar no.", None),
        Quantity("tie_spacing", cage.tie_spacing_in, "in", 0.25),
        Quantity("fy", REINFORCEMENT_FY_PSI, "psi", 1.0),
    )
