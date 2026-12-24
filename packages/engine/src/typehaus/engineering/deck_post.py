"""A round cast-concrete column carrying a deck — ``deck_post/<Post tag>``.

IRC R507.4 publishes maximum heights for **sawn lumber** deck posts, 4x4 and 6x6. There is
no row for a 12" or 20" round cast column and there never will be, which is why these are
engineered items rather than a gap in the table.

**What this module grades is the CAGE, not the section.** The catlin columns run at about a
twenty-fifth of their axial capacity, and no plausible edit to the concrete changes that.
What decides whether a cast column is legal at all is ACI 318-19 §14.1.5 — a plain concrete
COLUMN is not permitted at any stress — and after that a short list of detailing limits that
are functions of the gross area and the bar sizes rather than of the load: §10.6.1.1's 1%
floor and 8% ceiling, §10.7.3.1's four-bar minimum within circular ties, and §25.7.2's tie
size and spacing. Those are the comparisons below, and on these two piers every one of them
binds harder than the axial check does.

A column whose ``Post.vertical_reinforcement`` is unset is still **INCOMPLETE naming that
field** — #32's rule, and the reason the field was added. A *pedestal* (h/d <= 3) is a
different member: §14.1.3(d) permits it to be plain, so it is graded on §14.5.4 instead.

**Oracle.** ``houses/catlin/notes/sunken_garden_piers.md`` §4, hand-worked in a separate pass;
``tests/test_pier_calcs.py`` reproduces it.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from typehaus.engineering import deck_post_working as W  # noqa: N812
from typehaus.engineering.deck_post_working import PMSection, SwayDetail
from typehaus.engineering.dowel_development import (
    confinement_term,
    development_steps,
    general_development_in,
)
from typehaus.engineering.item import (
    EngineeringRecord,
    LimitState,
    Oracle,
    Quantity,
    Status,
    Step,
    declare_sheet,
    item_id,
    num,
)
from typehaus.engineering.pier_basis import (
    DEAD_LOAD_FACTOR,
    LIVE_LOAD_FACTOR,
    _Pier,
    cast_piers,
)
from typehaus.engineering.registry import (
    EngineeringContext,
    calc,
    keys,
    oracled_by,
)
from typehaus.engineering.retaining_basis import (
    _BAR,
    PRESUMPTIVE_FC_PSI,
    REINFORCEMENT_FY_PSI,
)
from typehaus.resolve.rebar.detailing import development_length_raw_in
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

#: ACI 318-19 §2.3 defines a PEDESTAL as a member with a ratio of height to least lateral
#: dimension not exceeding 3; §14.3.3.1 states the same as a design limit. Plain concrete
#: pedestals are permitted (§14.1.3(d)); **plain concrete COLUMNS are not** — §14.1.5, "plain
#: concrete shall not be permitted for columns and pile caps", and R14.1.5 gives the reason:
#: a column lacks the ductility it should have, and a random crack in an unreinforced one
#: endangers its structural integrity. (§22.2.1 in ACI 318-11, whose closing sentence carries
#: the same prohibition.) So the ratio is not trivia — it decides which chapter applies.
PEDESTAL_HEIGHT_RATIO = 3.0

#: ACI 318-19 §10.6.1.1: "area of longitudinal reinforcement shall be at least 0.01Ag but
#: shall not exceed 0.08Ag" (§10.9.1 in 318-11). The floor is NOT a strength requirement —
#: it covers creep, shrinkage and the accidental moment no analysis names — which is why a
#: column at d/c 0.04 does not get to carry less than it.
COLUMN_MIN_REINFORCEMENT_RATIO = 0.01
COLUMN_MAX_REINFORCEMENT_RATIO = 0.08
#: A moment column claims §10.3.1.2's half-area floor only while its strength rows are here.
_REDUCED_AREA_STRENGTH_CAP = 0.25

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

#: ACI 318-19 Table 21.2.2, compression-controlled with ties (0.75 with spirals).
PHI_COMPRESSION_TIED = 0.65

#: ACI 318-19 §6.2.5. Slenderness may be neglected in a NON-SWAY frame below
#: ``34 + 12(M1/M2)``, capped at 40; 34 is that expression's conservative floor and is what
#: is used here, which sidesteps the sign convention on M1/M2 entirely. The SWAY limit is 22,
#: and it is the one that would apply if the leaning-column assumption below failed.
NONSWAY_SLENDERNESS_FLOOR = 34.0
SWAY_SLENDERNESS_LIMIT = 22.0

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


@dataclass(frozen=True)
class _Cage:
    """A parsed column cage: ``(4) #5 vertical, #3 ties @ 10" o.c.``"""

    count: int
    bar: int
    tie_bar: int
    tie_spacing_in: float

    @property
    def area_in2(self) -> float:
        return self.count * _BAR[self.bar][0]

    @property
    def bar_diameter_in(self) -> float:
        return _BAR[self.bar][1]

    @property
    def tie_diameter_in(self) -> float:
        return _BAR[self.tie_bar][1]


def parse_cage(spec: str | None) -> _Cage | None:
    """``'(4) #5 vertical, #3 ties @ 10" o.c.'`` -> ``_Cage(4, 5, 3, 10.0)``.

    Deliberately strict about the four things that carry meaning — bar count, bar size, tie
    size and tie spacing — and indifferent to everything around them, because the field is
    free text a house authors for a drawing. **A string this cannot read is reported as NO
    steel**, the conservative reading and the same contract
    ``retaining_basis.parse_reinforcement`` keeps for a wall.

    The wall's spec is a SPACING and this one is a COUNT, which is not an inconsistency: ACI
    bounds a column's steel by ``0.01Ag`` and its bar count by four, and neither question can
    be asked of a spacing.
    """
    if not spec:
        return None
    text = spec.strip()
    # Longitudinal: "(4) #5", "4-#5", "4 #5". The tie group is excluded by requiring the
    # count to precede the bar, which "#3 ties" never does.
    longitudinal = re.search(r"\(?\s*(\d+)\s*\)?\s*[-x]?\s*#\s*(\d+)", text)
    ties = re.search(r"#\s*(\d+)\s*(?:ties?|hoops?|stirrups?)\D*?@\s*([0-9]+(?:\.[0-9]+)?)",
                     text, re.IGNORECASE)
    if longitudinal is None or ties is None:
        return None
    count, bar = int(longitudinal.group(1)), int(longitudinal.group(2))
    tie_bar, spacing_in = int(ties.group(1)), float(ties.group(2))
    if bar not in _BAR or tie_bar not in _BAR or count <= 0 or spacing_in <= 0.0:
        return None
    return _Cage(count=count, bar=bar, tie_bar=tie_bar, tie_spacing_in=spacing_in)


def cage_for(pier: _Pier) -> _Cage | None:
    """The cage to grade: the structured ``ReinforcementSpec`` where one is authored, else
    the free-text string.

    **Structured first, free text second, never both.** A house that has authored a spec has
    said what it means, and re-reading the drawing string beside it is exactly how the two
    come to disagree without anybody noticing — which is what
    ``integrity.reinforcement_spec_agrees`` is there to catch when they do. Keeping
    :func:`parse_cage` as the fallback is what let every oracle test pass untouched on the
    day the struct arrived, and what lets a house migrate pour by pour rather than in one
    sweep.

    A cage needs a longitudinal COUNT and a tie SPACING to be gradeable at all — ACI bounds
    a column's steel by ``0.01Ag`` and its bar count by four, and neither question can be
    asked of a spacing. A struct missing either half is read as no cage, which is the same
    conservative contract the parser keeps for an unreadable string.
    """
    spec = getattr(pier, "reinforcement", None)
    if spec is None:
        return parse_cage(pier.vertical_reinforcement)
    longitudinal = ties = None
    for entry in getattr(spec, "bars", ()) or ():
        if entry.role == "vertical" and entry.count and entry.bar in _BAR:
            longitudinal = entry
        elif entry.role == "ties" and entry.spacing is not None and entry.bar in _BAR:
            ties = entry
    if longitudinal is None or ties is None:
        return None
    spacing_in = float(ties.spacing.inches)
    if spacing_in <= 0.0:
        return None
    return _Cage(count=longitudinal.count, bar=longitudinal.bar,
                 tie_bar=ties.bar, tie_spacing_in=spacing_in)


def _slenderness(pier: _Pier) -> tuple[float, float, float, float]:
    """``(k*lu/r, delta_ns, magnified e_min, the e the axial cap already embeds)`` in inches.

    ``k`` = 1.0, because these are **leaning columns**: ``structural.lateral_racking`` reports
    both catlin piers as carrying no knee brace, with every pound of storey shear handed to
    the braced bays. A leaning column is designed non-sway for its own load and sheds its
    P-delta to the bays that brace it — and that hand-off is a diaphragm claim the racking
    check already reports as UNKNOWN, which is where it belongs. **If that claim fails these
    are cantilevers, k is 2.0, and the governing threshold is 22 rather than 34.**
    """
    radius_of_gyration = pier.diameter_in / 4.0          # d/4 for a circular section
    slenderness = pier.height_in / radius_of_gyration    # k = 1.0
    # ACI 318-19 §6.6.4.4.4(a) EI = 0.4 Ec Ig / (1 + beta_dns), §6.6.4.5.2 delta_ns.
    modulus = 57_000.0 * math.sqrt(_fc_psi(pier))
    inertia = math.pi * pier.diameter_in ** 4 / 64.0
    sustained = (1.2 * pier.dead_lb / pier.factored_lb) if pier.factored_lb else 0.0
    stiffness = 0.4 * modulus * inertia / (1.0 + sustained)
    critical = math.pi ** 2 * stiffness / pier.height_in ** 2
    magnifier = max(1.0 / (1.0 - pier.factored_lb / (0.75 * critical)), 1.0)
    # §6.6.4.5.4's minimum moment, as the eccentricity it is: M2,min = Pu (0.6 + 0.03h).
    minimum_eccentricity = 0.6 + 0.03 * pier.diameter_in
    return (slenderness, magnifier, minimum_eccentricity * magnifier,
            TIED_EMBEDDED_ECCENTRICITY_RATIO * pier.diameter_in)


#: The independent hand pass this module is checked against — see ``Oracle``.
#: Three notes, because one kind covers three families of pier: the sunken-garden cast piers,
#: the balcony moment columns, and the north entry's piers and canopy columns.
#:
#: ** THE THIRD ENTRY NAMED A SUPERSEDED NOTE UNTIL 2026-09-11, AND THE LINT PASSED. **
#: It read ``breezeway_piers.md``, which is archived at its own first line — all four piers
#: it works were retired on 2026-09-10 — while ``north_entry_piers.md``, the live oracle for
#: the six piers and two canopy columns that replaced them, was named by nothing. The lint
#: only asserts that a named note EXISTS on disk, so an oracle pointing at an obsolete
#: calculation reads exactly like one pointing at a current one. §8 of the new note is the
#: canopy's lateral hand-working.
declare_sheet(KIND, not_covered=W.NOT_COVERED, labels=W.LABELS, figure=W.figure)

oracled_by(
    KIND,
    Oracle(note="sunken_garden_piers.md", section="§4", test="tests/test_pier_calcs.py"),
    Oracle(note="balcony_moment_columns.md", test="tests/test_pier_section_calcs.py"),
    Oracle(note="north_entry_piers.md", section="§8", test="tests/test_pier_calcs.py"),
)


def _in_scope(ctx: EngineeringContext) -> list[_Pier]:
    """Cast piers that are COLUMNS. A footing pier (pinned, propped, a pedestal above grade)
    is part of its footing and graded prescriptively (``engineering/footing_pier.py``)."""
    from typehaus.engineering.footing_pier import is_footing_pier

    return [pier for pier in cast_piers(ctx) if not is_footing_pier(ctx, pier)]


@keys(KIND)
def enumerate_posts(ctx: EngineeringContext) -> list[str]:
    return [pier.tag for pier in _in_scope(ctx)]


@calc(KIND)
def compute(ctx: EngineeringContext) -> list[EngineeringRecord]:
    return [_one(pier) for pier in _in_scope(ctx)]


def _one(pier: _Pier) -> EngineeringRecord:
    area = pier.gross_area_in2
    ratio = pier.height_in / pier.diameter_in if pier.diameter_in else float("inf")
    is_pedestal = ratio <= PEDESTAL_HEIGHT_RATIO
    cage = cage_for(pier)
    demand = pier.factored_lb
    minimum_steel = COLUMN_MIN_REINFORCEMENT_RATIO * area
    shape = "round" if pier.round_section else "square"

    common = (
        f"IRC R507.4 tabulates maximum heights for SAWN LUMBER deck posts (4x4, 6x6). A "
        f"{pier.diameter_in:.0f}\" {shape} cast concrete column has no row in it, which is "
        f"why this is an engineered item and not a gap in the table.",
        f"Height / least lateral dimension = {ratio:.1f}. ACI 318-19 §2.3 / §14.3.3.1 call a "
        f"member a PEDESTAL at {PEDESTAL_HEIGHT_RATIO:.0f} or less and §14.1.3(d) permits it "
        f"to be plain concrete; past that it is a COLUMN, and §14.1.5 does not permit a plain "
        f"one at any stress.",
        "§14.1.2 excludes cast-in-place piles and piers EMBEDDED IN GROUND from that "
        "chapter, and a reviewer may reach for it here. The exclusion is for a shaft "
        "laterally supported by soil over its WHOLE height; every pier graded in this "
        "module stands free above grade for part of its own, so it is a column and is "
        "graded as one. Check that against the section before citing the exclusion.",
    )
    if pier.base_kind == "wall" and not getattr(dowel_entry(pier), "embedment", None):
        common = common + (
            "NOT GRADED: the dowels' development into the wall below. This column is "
            "doweled into a foundation WALL and its dowel row authors no "
            "`BarSpec.embedment`, so there is no length to compare ld against.",
        )
    if pier.roof_tributary_ft2 > 0.0 and pier.roof_snow_basis:
        common = common + (
            f"Roof snow {pier.roof_snow_psf:.1f} psf over {pier.roof_tributary_ft2:.1f} ft2 "
            f"of roof tributary, from {pier.roof_snow_basis}. The beam this pier stands "
            f"under is designed at the same number — see `engineering/roof_beam.py`.",
        )
    # ** A LOAD THAT IS IN NO TRIBUTARY HAS TO BE NAMED, OR THE AREAS DO NOT ADD UP. ** A
    # wall bearing along a beam this pier carries arrives as POUNDS, not as an area, so a
    # reader reconciling the dead load against the tributaries above would come up short and
    # reasonably conclude the demand was invented. It is also the term that was MISSING until
    # 2026-09-20, which is why the basis names the wall and the beam rather than the number.
    if pier.wall_dead_lb > 0.0 and pier.wall_load_basis:
        common = common + (
            f"WALL LINE LOAD {pier.wall_dead_lb:,.0f} lb, in the dead term and in NO "
            f"tributary area above: {pier.wall_load_basis}. A wall is neither a FloorSystem "
            f"nor a Roof, so it has no plan area to shoelace — and it never needed one, "
            f"because its dead load is a plf times a run (`pier_basis.wall_line_loads`, off "
            f"the wall's own resolved layer stack). Its LIVE load is zero and there is no "
            f"term for one: a wall carries no occupancy.",
        )

    if is_pedestal and cage is None:
        return _plain_pedestal(pier, area, ratio, shape, demand, common)
    if cage is None:
        return _unreinforced_column(pier, area, ratio, shape, demand, minimum_steel, common)
    if pier.lateral_system and cage is not None and not pier.unmodelled_load:
        return _moment_column(pier, area, ratio, shape, demand, minimum_steel, cage, common)
    if pier.unmodelled_load:
        # The demand is an under-count and this module knows by how little it can say.
        # Grading the six LOAD-INDEPENDENT detailing limits is real work and is published;
        # the axial comparison is not, and is left out rather than printed against a number
        # the model cannot make. See ``_detailing_only``.
        return _detailing_only(pier, area, ratio, shape, minimum_steel, cage, common)
    # ** ACI 318-19 §10.3.1.2: A COLUMN LARGER THAN ITS LOAD NEEDS. ** The minimum steel may
    # be based on a reduced effective area, not less than half the gross — and never less than
    # the concrete the factored load actually needs. Claimed only here, where the demand is
    # stated and the column is not anyone's lateral system, and only where the cage misses
    # the gross floor: a permission, never taken by a column that does not need it.
    needed = demand / (PHI_COMPRESSION_TIED * TIED_AXIAL_CAP * 0.85 * PRESUMPTIVE_FC_PSI)
    effective = max(area / 2.0, needed)
    if effective < area and cage.area_in2 < minimum_steel:
        minimum_steel = COLUMN_MIN_REINFORCEMENT_RATIO * effective
        common = common + (
            f"ACI 318-19 §10.3.1.2: the 1% floor is taken on an effective area of "
            f"{effective:.1f} in2 — half the {area:.1f} in2 gross, the least the section may "
            f"claim, and more than the {needed:.1f} in2 the factored {demand:,.0f} lb needs at "
            f"f'c {PRESUMPTIVE_FC_PSI:,.0f} psi. The column is larger than its load requires.",
        )
    return _reinforced_column(pier, area, ratio, shape, demand, minimum_steel, cage, common)


def _squash(area_in2: float, steel_in2: float, fc_psi: float = PRESUMPTIVE_FC_PSI) -> float:
    """``Po`` — ACI 318-19 Eq. 22.4.2.2."""
    return 0.85 * fc_psi * (area_in2 - steel_in2) + REINFORCEMENT_FY_PSI * steel_in2


def _capacity(area_in2: float, steel_in2: float, fc_psi: float = PRESUMPTIVE_FC_PSI) -> float:
    """``phi * alpha * Po`` — ACI 318-19 §22.4.2.1 with Eq. 22.4.2.2."""
    return PHI_COMPRESSION_TIED * TIED_AXIAL_CAP * _squash(area_in2, steel_in2, fc_psi)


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



# --- flexure, for a column that is somebody's lateral system ------------------------------

#: ACI 318-19 Table 22.2.2.4.3 — the equivalent rectangular stress block depth factor.
#: 0.85 to 4,000 psi, then 0.05 off per 1,000 psi, floored at 0.65.
def _beta_1(fc_psi: float) -> float:
    return min(0.85, max(0.65, 0.85 - 0.05 * (fc_psi - 4000.0) / 1000.0))


#: ACI 318-19 §20.2.2.2 — the modulus of elasticity of non-prestressed bars.
STEEL_MODULUS_PSI = 29_000_000.0
#: ACI 318-19 §22.2.2.1 — the concrete strain at the extreme compression fibre at nominal.
CONCRETE_ULTIMATE_STRAIN = 0.003
#: ACI 318-19 Table 21.2.2 — phi runs 0.65 (compression-controlled) to 0.90
#: (tension-controlled) between the compression-controlled strain limit and
#: ``epsilon_ty + 0.003``. For Grade 60, ``epsilon_ty`` is 60/29,000 = 0.00207.
PHI_TENSION_CONTROLLED = 0.90

#: ACI 318-19 §6.2.5 / §6.6.4.4.4 — the effective length factor for a column FIXED at its
#: base and free at its top. Theoretically 2.0; §R6.2.5's Table R6.2.5 recommends 2.1 for
#: the real, non-ideal fixity a doweled lap into a wall provides, and 2.1 is what is used.
CANTILEVER_EFFECTIVE_LENGTH_FACTOR = 2.1


def _segment(radius_in: float, depth_in: float) -> tuple[float, float]:
    """A circular segment of height ``depth_in`` measured down from the top of the circle.

    Returns ``(area in2, centroid above the circle's centre in inches)``. This is the
    compression block on a round column: ACI's stress block is rectangular in DEPTH, not in
    plan, so on a circle it cuts a segment rather than a rectangle, and using ``b*a`` with
    any single width is the classic way to get a round column's Mn wrong.
    """
    if depth_in <= 0.0:
        return (0.0, 0.0)
    if depth_in >= 2.0 * radius_in:
        return (math.pi * radius_in ** 2, 0.0)
    offset = radius_in - depth_in                       # chord's distance above the centre
    half_chord2 = max(radius_in ** 2 - offset ** 2, 0.0)
    area = radius_in ** 2 * math.acos(offset / radius_in) - offset * math.sqrt(half_chord2)
    if area <= 0.0:
        return (0.0, 0.0)
    centroid = (2.0 / 3.0) * half_chord2 ** 1.5 / area
    return (area, centroid)


def _bar_offsets(pier: _Pier, cage: _Cage, cover_in: float) -> tuple[float, ...]:
    """Each bar's distance ABOVE the section centre, along the bending axis.

    The cage is laid out evenly around a bar circle whose radius is the column radius less
    the cover, the tie and half a bar. The layout is then ROTATED so that no bar sits on the
    extreme compression or tension fibre — for four bars that puts them at +/-45 degrees,
    which is the WEAK orientation of a four-bar cage and about 8% below the strong one. It
    is taken deliberately: a round column is built in a round tube and nothing on site
    orients the cage to the wind.
    """
    radius = pier.diameter_in / 2.0 - cover_in - cage.tie_diameter_in - cage.bar_diameter_in / 2.0
    radius = max(radius, 0.0)
    step = 2.0 * math.pi / cage.count
    start = step / 2.0
    return tuple(radius * math.cos(start + index * step) for index in range(cage.count))


def _phi(strain: float) -> float:
    """ACI 318-19 Table 21.2.2, the transition on the extreme tension bar's strain."""
    yield_strain = REINFORCEMENT_FY_PSI / STEEL_MODULUS_PSI
    if strain <= yield_strain:
        return PHI_COMPRESSION_TIED
    if strain >= yield_strain + 0.003:
        return PHI_TENSION_CONTROLLED
    span = PHI_TENSION_CONTROLLED - PHI_COMPRESSION_TIED
    return PHI_COMPRESSION_TIED + span * (strain - yield_strain) / 0.003


def _pm_section(pier: _Pier, cage: _Cage, cover_in: float, c: float,
                offsets: tuple[float, ...]) -> PMSection:
    """The round section at neutral-axis depth ``c``: force, moment and the pieces they add."""
    radius = pier.diameter_in / 2.0
    fc_psi = _fc_psi(pier)
    beta = _beta_1(fc_psi)
    bar_area = _BAR[cage.bar].area_in2
    depth = min(beta * c, 2.0 * radius)
    area, centroid = _segment(radius, depth)
    concrete = 0.85 * fc_psi * area
    force = concrete
    moment = force * centroid
    worst_tension = 0.0
    bars: list[tuple[float, float]] = []
    for offset in offsets:
        bar_depth = radius - offset                      # from the extreme compression fibre
        strain = CONCRETE_ULTIMATE_STRAIN * (c - bar_depth) / c
        stress = max(-REINFORCEMENT_FY_PSI,
                     min(REINFORCEMENT_FY_PSI, STEEL_MODULUS_PSI * strain))
        # A bar inside the stress block displaces concrete that is already counted.
        if bar_depth <= beta * c:
            stress -= 0.85 * fc_psi
        force += stress * bar_area
        moment += stress * bar_area * offset
        worst_tension = min(worst_tension, strain)
        bars.append((offset, stress))
    return PMSection(force, moment, -worst_tension, area, centroid, tuple(bars), c, depth,
                     fc_psi, bar_area, concrete)


def _pm_point_detail(pier: _Pier, cage: _Cage, cover_in: float,
                     axial_lb: float) -> tuple[float, float, float, PMSection]:
    """``(phi*Mn in lb-ft, phi, the neutral-axis depth c in inches, the section at c)`` at a
    given ``Pu``.

    Straight strain compatibility on the round section: bisect the neutral-axis depth until
    ``phi*Pn`` equals the factored axial load, then report ``phi*Mn`` at that same ``c``.
    That is the point on the P-M interaction diagram the column is actually being asked to
    reach, rather than the pure-flexure intercept — which on a column carrying any axial
    load at all is the conservative answer by a wide margin, since axial compression
    *increases* a lightly loaded column's moment capacity up to the balance point.
    """
    offsets = _bar_offsets(pier, cage, cover_in)
    low, high = 0.05 * pier.diameter_in, 4.0 * pier.diameter_in
    for _ in range(80):
        mid = 0.5 * (low + high)
        section = _pm_section(pier, cage, cover_in, mid, offsets)
        if _phi(section.tension) * section.force < axial_lb:
            low = mid
        else:
            high = mid
    c = 0.5 * (low + high)
    section = _pm_section(pier, cage, cover_in, c, offsets)
    phi = _phi(section.tension)
    return (phi * section.moment / 12.0, phi, c, section)


def _pm_point(pier: _Pier, cage: _Cage, cover_in: float,
              axial_lb: float) -> tuple[float, float, float]:
    """``(phi*Mn in lb-ft, phi, c in inches)`` at a given ``Pu`` — see ``_pm_point_detail``."""
    return _pm_point_detail(pier, cage, cover_in, axial_lb)[:3]


def _sway_detail(pier: _Pier, axial_lb: float) -> SwayDetail:
    """The cantilever column's slenderness and magnifier with every intermediate, ACI 318-19
    §6.6.4.

    ``k`` is ``CANTILEVER_EFFECTIVE_LENGTH_FACTOR``, not ``_slenderness``'s 1.0, and the
    difference is the whole point of this record: ``_slenderness`` designs a LEANING column
    that sheds its P-delta to a braced bay, and this column has no braced bay to shed it to.
    The threshold it is measured against is §6.2.5's SWAY limit of 22, not the non-sway 34.
    """
    radius_of_gyration = pier.diameter_in / 4.0
    slenderness = CANTILEVER_EFFECTIVE_LENGTH_FACTOR * pier.height_in / radius_of_gyration
    modulus = 57_000.0 * math.sqrt(_fc_psi(pier))
    inertia = math.pi * pier.diameter_in ** 4 / 64.0
    sustained = (1.2 * pier.dead_lb / pier.factored_lb) if pier.factored_lb else 0.0
    stiffness = 0.4 * modulus * inertia / (1.0 + sustained)
    effective = CANTILEVER_EFFECTIVE_LENGTH_FACTOR * pier.height_in
    critical = math.pi ** 2 * stiffness / effective ** 2
    magnifier = max(1.0 / (1.0 - axial_lb / (0.75 * critical)), 1.0) if critical > 0 else 1.0
    return SwayDetail(slenderness, modulus, inertia, sustained, stiffness, effective, critical,
                      axial_lb, magnifier, CANTILEVER_EFFECTIVE_LENGTH_FACTOR, pier.height_in,
                      radius_of_gyration, pier.dead_lb, pier.factored_lb, _fc_psi(pier))


def _sway_magnifier(pier: _Pier, axial_lb: float) -> tuple[float, float]:
    """``(k*lu/r, delta)`` for a cantilever column, ACI 318-19 §6.6.4 (see ``_sway_detail``)."""
    detail = _sway_detail(pier, axial_lb)
    return (detail.slenderness, detail.magnifier)


def _class_b_lap_in(cage: _Cage, fc_psi: float = PRESUMPTIVE_FC_PSI,
                    pier: _Pier | None = None) -> float:
    """A class B splice, ACI 318-19 §25.5.2.1: ``1.3 l_d`` for a #6 or smaller bar.

    ``l_d`` is Table 25.4.2.3's simplified ``(fy psi_t psi_e psi_s / (25 lambda sqrt(f'c))) db``
    with every factor 1.0 where no ``pier`` is given. Given the pier, it is §25.4.2.4's general
    equation on the cage's own cover and bar spacing (review B-08), which is shorter. Every bar
    at a column base is spliced at the same section, which is what makes it class B.

    **psi_e is 1.0 even though these bars are galvanized**, and that is not an oversight:
    ACI 318-19's coating factor is written for EPOXY, and §25.4.2.5's zinc-coated (galvanized)
    reinforcement row carries psi_e = 1.0. Zinc does not debond the way epoxy does.
    """
    if pier is None:
        return 1.3 * development_length_raw_in(cage.bar_diameter_in, fc_psi)
    cover_to_centre, half_spacing = _lap_geometry(cage, pier)
    return 1.3 * general_development_in(
        cage.bar_diameter_in, fc_psi, REINFORCEMENT_FY_PSI,
        confinement_term(cover_to_centre, half_spacing, cage.bar_diameter_in))


def _lap_geometry(cage: _Cage, pier: _Pier) -> tuple[float, float]:
    """``(cover to a vertical bar's centre, half the bars' spacing)`` on the cage's ring."""
    cover_to_centre = _cover_in(pier) + cage.tie_diameter_in + cage.bar_diameter_in / 2.0
    ring = pier.diameter_in / 2.0 - cover_to_centre
    return cover_to_centre, ring * math.sin(math.pi / cage.count)


def _lap_steps(cage: _Cage, fc_psi: float, pier: _Pier, lap: float, available: float,
               simplified: float, authored: bool) -> tuple:
    """The class B lap's working: ``l_d`` by the general equation, then 1.3 l_d."""
    cover_to_centre, half_spacing = _lap_geometry(cage, pier)
    confinement = confinement_term(cover_to_centre, half_spacing, cage.bar_diameter_in)
    ld = general_development_in(cage.bar_diameter_in, fc_psi, REINFORCEMENT_FY_PSI,
                                confinement)
    dev = development_steps(
        bar_diameter_in=cage.bar_diameter_in, fc_psi=fc_psi, fy_psi=REINFORCEMENT_FY_PSI,
        cover_to_centre_in=cover_to_centre, half_spacing_in=half_spacing, length_in=ld)
    return W.lap_steps(dev, lap, available, simplified, authored)


def dowel_entry(pier: _Pier):  # noqa: ANN201 — a BarSpec, typed loosely like `reinforcement`
    """The authored ``dowels`` row of this column's structured cage, or ``None``."""
    spec = getattr(pier, "reinforcement", None)
    return next((e for e in getattr(spec, "bars", ()) or () if e.role == "dowels"), None)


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
        hooked_development_length_in,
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
    ldh = hooked_development_length_in(cage.bar, fc_psi, enclosed_by_ties=True,
                                       confined=True)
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


def _moment_column(pier: _Pier, area: float, ratio: float, shape: str, demand: float,
                   minimum_steel: float, cage: _Cage,
                   common: tuple[str, ...]) -> EngineeringRecord:
    """A cast column that IS its deck's lateral system: graded in BENDING as well as axially.

    Every other record in this module grades a leaning column — one whose storey shear goes
    somewhere else, so the section only ever sees axial load and ACI's minimum eccentricity.
    This one has nowhere to send it. ``pier_basis._base_moments`` derives what arrives at the
    base (wind on the deck or the roof, and the R301.5 guard load taken wholly on one
    column), and the section is checked against the P-M interaction point at its own
    factored axial load rather than against the axial cap alone.

    **Both moments arrive at working stress and are FACTORED here**, because ``phi*Mn`` is a
    strength capacity — see ``STRENGTH_FROM_ASD_WIND``.

    The six detailing limits are unchanged and still published: a bending column is subject
    to every one of them and to more besides.

    **Oracle.** ``houses/catlin/notes/balcony_moment_columns.md`` for a column carrying a
    deck, ``houses/catlin/notes/north_entry_piers.md`` §8 for one carrying a roof. Both are
    hand-worked in a separate pass and ``tests/test_pier_calcs.py`` reproduces both.
    """
    steel = cage.area_in2
    fc_psi = _fc_psi(pier)
    capacity = _capacity(area, steel, fc_psi)
    cover_in = _cover_in(pier)
    phi_mn, phi, neutral_axis, section = _pm_point_detail(pier, cage, cover_in, demand)
    sway = _sway_detail(pier, demand)
    slenderness, magnifier = sway.slenderness, sway.magnifier
    # Both arrive at working stress and are graded at strength — see STRENGTH_FROM_ASD_WIND.
    wind_mu = pier.wind_base_moment_lb_ft * STRENGTH_FROM_ASD_WIND
    guard_mu = pier.guard_base_moment_lb_ft * GUARD_LOAD_FACTOR
    governing = max(wind_mu, guard_mu)
    lap = _class_b_lap_in(cage, fc_psi, pier)
    lap_simplified = _class_b_lap_in(cage, fc_psi)
    entry = dowel_entry(pier)
    projection = getattr(entry, "projection", None)
    lap_available = float(projection.inches) if projection is not None else pier.height_in

    # The §2.3.1 envelope, each combination at its own axial load and its own P-M point,
    # and the one with the worst ratio reported. See `_combinations`.
    envelope = []
    for case in _combinations(pier, wind_mu, guard_mu):
        case_phi_mn, case_phi, _c, case_section = _pm_point_detail(pier, cage, cover_in,
                                                                   case.axial_lb)
        case_sway = _sway_detail(pier, case.axial_lb)
        envelope.append((case, case.moment_lb_ft * case_sway.magnifier, case_phi_mn, case_phi,
                         case_sway.magnifier, case_section, case_sway))
    worst = max(envelope, key=lambda row: row[1] / row[2] if row[2] else 0.0)
    worst_case, worst_mu, worst_phi_mn, worst_phi, worst_magnifier, worst_section, \
        worst_sway = worst
    beta, radius = _beta_1(fc_psi), pier.diameter_in / 2.0
    loads = W.load_steps(pier, DEAD_LOAD_FACTOR, LIVE_LOAD_FACTOR, demand)
    p_u = loads[-1:]
    at_pu = W.pm_steps(section, phi, demand, phi_mn, beta, radius)

    states = (
        LimitState("axial, tied column", demand, capacity, "lb",
                   f"ACI 318-19 §22.4.2.1 Pn,max = {TIED_AXIAL_CAP:.2f} Po, phi "
                   f"{PHI_COMPRESSION_TIED:.2f} (Table 21.2.2) — {_fc_note(pier)}, "
                   f"fy {REINFORCEMENT_FY_PSI:,.0f} psi",
                   combination="ASCE 7-16 §2.3.1 1.2D + 1.6L",
                   combination_factors=(("D", 1.2), ("L", 1.6)),
                   working=(*loads, *W.axial_steps(
                       area, steel, fc_psi, REINFORCEMENT_FY_PSI, _squash(area, steel, fc_psi),
                       PHI_COMPRESSION_TIED, TIED_AXIAL_CAP, capacity))),
        LimitState("bending at base, wind", wind_mu, phi_mn, "lb-ft",
                   f"ACI 318-19 §22.4 P-M interaction at Pu {demand:,.0f} lb, phi "
                   f"{phi:.2f}, c {neutral_axis:.2f}\" — storey shear at ASCE 7-16 "
                   f"§2.3.1's 1.0W, the ASD value / {ASD_WIND_FACTOR:.1f}",
                   combination=W.SCREEN_WIND[0], combination_factors=W.SCREEN_WIND[1],
                   working=(*W.moment_steps(
                       "M_w", "wind moment at the column base", pier.wind_base_moment_lb_ft,
                       f"/ {ASD_WIND_FACTOR:g}", wind_mu,
                       "this column's share of the deck wind at each band's own lever "
                       "(the load basis in the assumptions)"), *p_u, *at_pu)),
        LimitState("bending at base, guard", guard_mu, phi_mn, "lb-ft",
                   f"IRC R301.5 — a 200 lb concentrated load in any direction at the top "
                   f"of the guard, taken wholly on this column rather than shared, at "
                   f"ASCE 7-16 §2.3.1's {GUARD_LOAD_FACTOR:.1f}L",
                   combination=W.SCREEN_GUARD[0], combination_factors=W.SCREEN_GUARD[1],
                   working=(*W.moment_steps(
                       "M_g", "guard-load moment at the column base",
                       pier.guard_base_moment_lb_ft, f"x {GUARD_LOAD_FACTOR:g}", guard_mu,
                       "IRC R301.5's 200 lb at the top of the guard, wholly on one column"),
                       *p_u, *at_pu)),
        LimitState("magnified moment (sway)", governing * magnifier, phi_mn, "lb-ft",
                   f"ACI 318-19 §6.6.4.5.2 delta {magnifier:.3f} at k "
                   f"{CANTILEVER_EFFECTIVE_LENGTH_FACTOR:.1f}, k*lu/r {slenderness:.0f} "
                   f"against §6.2.5's SWAY limit of {SWAY_SLENDERNESS_LIMIT:.0f}",
                   combination=W.SCREEN_BOTH[0], combination_factors=W.SCREEN_BOTH[1],
                   working=(
                       Step("M_max", "the larger of the wind and guard moments", governing,
                            "lb-ft", "max(M_w, M_g)", f"max({num(wind_mu)}, {num(guard_mu)})"),
                       *W.sway_steps(sway),
                       Step("M_mag", "moment magnified for sway", governing * magnifier,
                            "lb-ft", "delta M_max", f"{num(magnifier)} x {num(governing)}",
                            "ACI 318-19 §6.6.4.5.2"), *p_u, *at_pu)),
        # ** THE STATE THAT ACTUALLY GRADES THIS COLUMN. ** The three above are one
        # combination's moments against one combination's P-M point; this is the §2.3.1
        # envelope, each case at its own axial load, and on a column below the balance
        # point it is `0.9D + 1.0W` that governs rather than `1.2D + 1.6L`.
        LimitState(f"P-M envelope, {worst_case.label}", worst_mu, worst_phi_mn, "lb-ft",
                   f"ASCE 7-16 §2.3.1 governing combination, magnified {worst_magnifier:.3f} "
                   f"— Pu {worst_case.axial_lb:,.0f} lb, phi {worst_phi:.2f}, phi*Mn "
                   f"{worst_phi_mn:,.0f} lb-ft. Every combination is run at ITS OWN axial: "
                   f"a larger Pu RAISES moment capacity below the balance point, so the "
                   f"lowest-axial lateral case is the threat",
                   combination=f"ASCE 7-16 §2.3.1 {worst_case.label}",
                   combination_factors=worst_case.factors,
                   working=(
                       Step("P_u", f"factored axial load of the governing case, "
                            f"{worst_case.label}", worst_case.axial_lb, "lb",
                            worst_case.axial_eq, worst_case.axial_numbers,
                            "ASCE 7-16 §2.3.1; the table of every case is in the assumptions"),
                       Step("M_0", "its moment before magnification", worst_case.moment_lb_ft,
                            "lb-ft", worst_case.moment_eq, worst_case.moment_numbers,
                            "M_w, M_g as in the wind and guard rows"),
                       *W.sway_steps(worst_sway),
                       Step("M_u", "magnified moment of the governing case", worst_mu,
                            "lb-ft", "delta M_0", f"{num(worst_magnifier)} x "
                            f"{num(worst_case.moment_lb_ft)}", "ACI 318-19 §6.6.4.5.2"),
                       *W.pm_steps(worst_section, worst_phi, worst_case.axial_lb,
                                   worst_phi_mn, beta, radius))),
        LimitState("dowel lap, class B", lap, lap_available, "in",
                   f"ACI 318-19 §25.5.2.1 1.3 l_d with l_d from §25.4.2.4's general equation "
                   f"on the cage's own cover and spacing (Table 25.4.2.3's simplified row reads "
                   f"{lap_simplified:.1f}\"), every bar spliced at one section; against "
                   + (f"the AUTHORED {lap_available:g}\" dowel projection above the joint "
                      f"(the drawn projection of the dowel bars)" if projection is not None else
                      "the column's own height, the only bound this model holds on how much "
                      "lap can exist ABOVE the joint — draw the dowels' projection"),
                   combination=W.NO_LOAD[0],
                   working=_lap_steps(cage, fc_psi, pier, lap, lap_available, lap_simplified,
                                      projection is not None)),
        # A dowel into a WALL develops in the stem, and `column_support/<wall>` grades that one
        # state for all four columns; it is not printed twice (review B-08).
        *((anchorage,) if (pier.base_kind != "wall"
                           and (anchorage := _dowel_anchorage(pier, cage, fc_psi))) else ()),
    )
    # ACI 318-19 §10.3.1.2 with a MOMENT on it: the reduced area has to carry the strength
    # rows too (axial and moment; a development LENGTH is not a section strength), so it is
    # claimed only while every one is at or under a quarter on the gross
    # section — half the area keeps far more than a quarter of both axial and moment — and
    # only where the cage misses the gross floor.
    strength = max((st.ratio for st in states
                    if not st.is_detailing and st.unit in ("lb", "lb-ft")), default=1.0)
    if strength <= _REDUCED_AREA_STRENGTH_CAP and cage.area_in2 < minimum_steel:
        minimum_steel = COLUMN_MIN_REINFORCEMENT_RATIO * area / 2.0
        common = common + (
            f"ACI 318-19 §10.3.1.2: the 1% floor is taken on half the {area:.1f} in2 gross — "
            f"the least the section may claim — because every strength row above is at or "
            f"under {_REDUCED_AREA_STRENGTH_CAP:.2f} (worst {strength:.3f}); the column is "
            f"larger than its loads require.",
        )
    states = states + _detailing_states(pier, area, minimum_steel, cage)
    over = any(not state.ok for state in states)
    which = "the guard load" if guard_mu >= wind_mu else "wind"
    # How many columns the demand was divided among, read back out of the basis sentence
    # rather than recomputed — one number, one place, and a wording change here cannot
    # make the two disagree about the structure.
    takers = re.search(r"(\d+) (?:fixed )?cast column\(s\)", pier.moment_basis)
    shear_takers = takers.group(1) if takers else "fixed"
    notes = common + (
        f"CAGE: {pier.vertical_reinforcement} — As {steel:.2f} in2, rho "
        f"{100.0 * steel / area:.3f}%, against the {minimum_steel:.3f} in2 that "
        f"{COLUMN_MIN_REINFORCEMENT_RATIO:.2f} Ag requires. This is the MINIMUM cage the Code "
        f"permits, not a chosen margin.",
        f"LATERAL: {pier.moment_basis}.",
        f"LOAD BASIS: both base moments are graded at STRENGTH against a strength capacity. "
        f"Wind arrives from ``pier_basis`` at ASD — ``balcony_wind`` bakes §2.4.1's "
        f"{ASD_WIND_FACTOR:.1f} in — and is divided back out to ASCE 7-16 §2.3.1's 1.0W: "
        f"{pier.wind_base_moment_lb_ft:,.0f} -> {wind_mu:,.0f} lb-ft. The guard's 200 lb is "
        f"a SERVICE concentrated load and takes {GUARD_LOAD_FACTOR:.1f}L: "
        f"{pier.guard_base_moment_lb_ft:,.0f} -> {guard_mu:,.0f} lb-ft. Until 2026-09-11 "
        f"both were compared at working stress against phi*Mn, which mixed two bases inside "
        f"one P-M point; no column was re-sized by the correction.",
        "LOAD COMBINATIONS: " + "; ".join(
            f"{case.label} -> Pu {case.axial_lb:,.0f} lb, Mu {mu:,.0f} lb-ft, phi*Mn "
            f"{case_phi_mn:,.0f} lb-ft, d/c {mu / case_phi_mn:.2f}"
            for case, mu, case_phi_mn, _phi, _delta, _sec, _sw in envelope) + ". "
        f"{worst_case.label} governs. Until 2026-09-18 only 1.2D + 1.6L's axial was used, "
        f"which credited this column with compression the governing case does not have.",
        f"BENDING GOVERNS, and {which} governs the bending: {governing:,.0f} lb-ft against "
        f"phi*Mn {phi_mn:,.0f} lb-ft at this column's own axial load, d/c "
        f"{governing / phi_mn:.2f} before magnification and "
        f"{governing * magnifier / phi_mn:.2f} after. The AXIAL comparison — "
        f"{demand:,.0f} lb against {capacity:,.0f} lb, d/c {demand / capacity:.3f} — is not "
        f"what sizes this column and never was.",
        f"SLENDERNESS: k*lu/r = {slenderness:.0f} at k "
        f"{CANTILEVER_EFFECTIVE_LENGTH_FACTOR:.1f}, past §6.2.5's sway limit of "
        f"{SWAY_SLENDERNESS_LIMIT:.0f}, so the moment is magnified above. The magnifier is "
        f"{magnifier:.3f} — near unity, because the axial load is about "
        f"{100.0 * demand / capacity:.0f}% of capacity and P-delta needs P to bite.",
        f"DOWELS: a class B lap of {lap:.0f}\" on #{cage.bar} bars, cast with the "
        f"{'wall' if pier.shared_wall_footing else 'footing'} pour below and lapped into "
        f"the column's own cage. psi_e is 1.0 for GALVANIZED bar "
        f"(ACI 318-19 §25.4.2.5); it is epoxy coating that takes 1.2-1.5, and reading the "
        f"epoxy row for a galvanized bar would lengthen every lap in this house by half.",
        (f"LOADS: this column carries its beam's STATICS reaction, not an equal split of the "
         f"strip (`balcony_loads`): deck dead {pier.deck_dead_effective_lb:,.0f} lb and live "
         f"{pier.deck_live_effective_lb:,.0f} lb, plus the planter's {pier.planter_lb:,.0f} lb of "
         f"saturated dead weight where one stands over the beam. Every combination runs with "
         f"the planter on and off (the lower axial is the threat below the balance point), "
         f"and two more run with the floor live load absent and only the guard on (ASCE 7-16 "
         f"§4.3.3). The owner's deck-snow and curtain bases are in §6 of the sheet."
         if pier.deck_dead_lb is not None else ""),
        ("DOWEL DEVELOPMENT into the wall is graded once, as `column_support/<wall>`'s "
         "\"dowel development into the stem\" for all four columns, not repeated here."
         if pier.base_kind == "wall" else ""),
        (f"f'c IS THE {pier.specified_fc_psi:,.0f} psi THIS POUR SPECIFIES, read from the "
         f"``ConcreteSpec`` on its assembly. Every state above is computed on it, so this "
         f"record and the drawing are quoting one number rather than two."
         if pier.specified_fc_psi else
         f"f'c IS THE PRESUMPTIVE {PRESUMPTIVE_FC_PSI:,.0f} psi, because this pour's "
         f"assembly authors no ``ConcreteSpec``. That is the code floor, so the capacity "
         f"above is understated wherever the real mix is richer — the safe direction, and "
         f"named here so nobody reconciles this record against the drawing and concludes "
         f"one of them is wrong. Authoring the mix is what closes it."),
        (f"SCREENING: the base is taken as FIXED, which the doweled lap into the "
         f"{'wall top' if pier.shared_wall_footing else 'footing'} is detailed to deliver. "
         f"This record does not prove it; its siblings do: the embedment is "
         f"`column_base/{pier.tag}` (IBC 1807.3.2.1), the base's stiffness and the sway it "
         f"adds `base_rotation/{pier.tag}`, the head joint with the column's shear and "
         f"torsion `column_head_joint/{pier.tag}`, and a wall top `column_support/<wall>`."),
        (f"SCREENING: the frame shear stated in LATERAL above is taken on the "
         f"{shear_takers} cast column(s) that reach this calculation. Another lateral "
         f"line shares it only where the structure DECLARES one (a roof diaphragm and a "
         f"shear-panel schedule, split by rigidity); with none declared nothing is "
         f"claimed for it and the whole demand is spent here, the same reasoning the "
         f"guard load is loaded WHOLLY onto one column rather than halved across its bay."
         if pier.moment_basis else ""),
    )
    notes = tuple(note for note in notes if note)
    return EngineeringRecord(
        item_id=item_id(KIND, pier.tag), kind=KIND, key=pier.tag,
        basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if over else Status.OK,
        summary=(f"{pier.tag}: a {pier.diameter_in:.0f}\" {shape} tied COLUMN (h/d "
                 f"{ratio:.1f}) FIXED at its base and carrying its deck's whole lateral "
                 f"system — {pier.vertical_reinforcement}; bending d/c "
                 f"{governing * magnifier / phi_mn:.2f} on {which}"),
        inputs=_inputs(pier, area, steel, cage) + (
            Quantity("wind_base_moment_Mu", wind_mu, "lb-ft", 1.0),
            Quantity("guard_base_moment_Mu", guard_mu, "lb-ft", 1.0),
            Quantity("phi_Mn", phi_mn, "lb-ft", 1.0),
            Quantity("cover", cover_in, "in", 0.125),
            *W.joint_inputs(pier, entry, cage.bar),
        ),
        limit_states=states, notes=notes, element_tags=(pier.tag,),
        bases=_bases() if pier.deck_dead_lb is not None else ())


def _bases() -> tuple:
    from typehaus.engineering.owner_bases import CURTAINS, DECK_SNOW

    return (DECK_SNOW, CURTAINS)


#: ACI 318-19 §20.5.1.3(a) — cast against and permanently in contact with ground is 3"; a
#: column exposed to weather takes 1-1/2". Used only when the house authors no cover.
DEFAULT_COVER_IN = 1.5


def _fc_psi(pier: _Pier) -> float:
    """The f'c to grade this pier on: the mix its assembly SPECIFIES, else the code floor.

    Before ``ConcreteSpec`` existed there was nowhere for a house to state a mix, so every
    concrete calc in this engine read one presumptive 3,000 psi and the catlin garden
    columns' real 5,000 psi F3+C2 durability mix was silently unread. Now a specified mix is
    read; the fallback stays, because 3,000 is the code minimum and assuming *more* than the
    floor is the unsafe direction.
    """
    return pier.specified_fc_psi or PRESUMPTIVE_FC_PSI


def _fc_note(pier: _Pier) -> str:
    """``f'c`` for a limit state's prose, saying whether it was specified or presumed."""
    if pier.specified_fc_psi:
        return f"f'c {pier.specified_fc_psi:,.0f} psi (the mix the assembly specifies)"
    return f"f'c {PRESUMPTIVE_FC_PSI:,.0f} psi PRESUMPTIVE (this pour specifies no mix)"


def _cover_in(pier: _Pier) -> float:
    """The cover to grade this pier on, in inches.

    Four sources in falling order of authority, resolved by ``resolve/concrete.cover_for``
    for the first two: the ``ReinforcementSpec.cover`` authored on the pier itself, the
    ``ConcreteSpec.cover`` on its assembly, the ``N" cover`` fragment scraped out of the
    free-text cage string, and the Code minimum. The schedule outranks the mix because cover
    is a property of a face and a mix is one ticket serving many faces. The regex is kept as
    the third rung so that a house which has not yet migrated a pour to a structured spec is
    graded exactly as it was before — migration is pour by pour, never one sweep.
    """
    if pier.specified_cover_in is not None:
        return pier.specified_cover_in
    return _authored_cover_in(pier.vertical_reinforcement)


def _authored_cover_in(spec: str | None) -> float:
    """The cover the house wrote into ``Post.vertical_reinforcement``, or the Code minimum.

    The field is free text for a drawing, so this reads a ``2" cover`` fragment out of it
    the same way ``parse_cage`` reads the four numbers that carry meaning. Cover changes the
    bar circle and therefore the lever arm, so a house that specifies 2" for durability
    should be graded on 2" and not quietly credited with 1-1/2"'s longer arm.

    Superseded by ``ConcreteSpec.cover`` where a pour authors one — see :func:`_cover_in`.
    """
    if not spec:
        return DEFAULT_COVER_IN
    found = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(?:\"|in\b|inch)\s*cover", spec,
                      re.IGNORECASE)
    return float(found.group(1)) if found else DEFAULT_COVER_IN


def _detailing_only(pier: _Pier, area: float, ratio: float, shape: str, minimum_steel: float,
                    cage: _Cage, common: tuple[str, ...]) -> EngineeringRecord:
    """A cage graded in full against a demand that is knowably incomplete.

    ``_Pier.unmodelled_load`` names beams bearing on this pier whose load is not an area
    anywhere in the model, so ``tributary_ft2`` is an under-count of unknown size. The six
    detailing states above are load-independent and are published; the §22.4.2 axial
    comparison is **omitted, not estimated**. A d/c printed against a demand known to be
    short is worse than no d/c at all — a reader takes a number at face value and has no way
    to see what is missing from it, where an INCOMPLETE with a named cause is actionable.

    The remedy is upstream and is not this module's: give the load a modelled area to divide
    (a ``Roof`` or a ``FloorSystem`` over the beams), or have the engineer state the axial
    demand. Either way the record becomes ``_reinforced_column``'s with nothing here changed.
    """
    steel = cage.area_in2
    states = _detailing_states(pier, area, minimum_steel, cage)
    over = any(not state.ok for state in states)
    beams = ", ".join(pier.unmodelled_load) or "a member"
    reason = (f"the axial DEMAND on {pier.tag}. It carries {beams}, which no "
              f"FloorSystem and no Roof names — so there is no tributary AREA for that load "
              f"and the {pier.tributary_ft2:.1f} ft2 this pier does account for is an "
              f"under-count of unknown size. The cage is graded in full above; the section "
              f"is not, and is not guessed at. TO CLOSE THIS: either give the load a "
              f"modelled plan area to divide (a Roof or a FloorSystem over "
              f"{beams}), or have the engineer of record state the axial demand and author "
              f"it — nothing in this module changes either way")
    return EngineeringRecord(
        item_id=item_id(KIND, pier.tag), kind=KIND, key=pier.tag,
        basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if over else Status.INCOMPLETE,
        summary=(f"{pier.tag}: a {pier.diameter_in:.0f}\" {shape} tied COLUMN (h/d "
                 f"{ratio:.1f}) with {pier.vertical_reinforcement} — rho "
                 f"{100.0 * steel / area:.2f}% against ACI 318-19 §10.6.1.1's 1% floor, and "
                 f"six detailing limits met; the AXIAL state is not computed"),
        inputs=_inputs(pier, area, steel, cage), limit_states=states, missing=(reason,),
        notes=common + (
            "THE OMITTED STATE IS NOT A DOUBT ABOUT THE SECTION. A bounding estimate of "
            "the unaccounted load is hand-worked in the oracle note beside this "
            "calculation, and it lands three orders of magnitude clear of the section's "
            "axial capacity. What is declined here is turning a bound into a d/c a reader "
            "would take at face value — not a judgement that the pier is marginal.",

            f"CAGE: {pier.vertical_reinforcement} — As {steel:.2f} in2, rho "
            f"{100.0 * steel / area:.3f}%, against the {minimum_steel:.3f} in2 that "
            f"{COLUMN_MIN_REINFORCEMENT_RATIO:.2f} Ag requires. This is the MINIMUM cage the "
            f"Code permits, not a chosen margin.",
            # ** THIS NOTE USED TO DESCRIBE ONE PARTICULAR SHELTER ROOF, AND THE HOUSE IT
            # DESCRIBED WAS RETIRED. ** It read "the enclosure is 4'-0\" x 4'-0\" of 16mm
            # multiwall on three 2x6 rafters" — the breezeway, deleted — on every record this
            # branch produced, about whatever beams it was actually handed. A record that
            # states a specific fact about a structure that is not there is worse than one
            # that states a general one, so it names the members it has.
            f"UNMODELLED: {beams}. Carried on beams with no Roof and no FloorSystem over "
            f"them, so there is no plan area to shoelace and the load has no currency this "
            f"module trades in. Whether it is SMALL is a judgement, not a calculation, which "
            f"is exactly why this record declines to turn it into one.",
            "SCREENING: the detailing limits above are complete and the section is not "
            "graded at all. A stamped design states the demand and closes it.",
        ), element_tags=(pier.tag,))


def _reinforced_column(pier: _Pier, area: float, ratio: float, shape: str, demand: float,
                       minimum_steel: float, cage: _Cage,
                       common: tuple[str, ...]) -> EngineeringRecord:
    """The cage is stated: grade it, and grade the four detailing limits around it."""
    steel = cage.area_in2
    capacity = _capacity(area, steel, _fc_psi(pier))
    slenderness, magnifier, _eccentricity, _embedded = _slenderness(pier)

    states = (
        LimitState("axial, tied column", demand, capacity, "lb",
                   f"ACI 318-19 §22.4.2.1 Pn,max = {TIED_AXIAL_CAP:.2f} Po, phi "
                   f"{PHI_COMPRESSION_TIED:.2f} (Table 21.2.2) — {_fc_note(pier)}, "
                   f"fy {REINFORCEMENT_FY_PSI:,.0f} psi"),
        *_detailing_states(pier, area, minimum_steel, cage),
    )
    over = any(not state.ok for state in states)
    notes = common + (
        f"CAGE: {pier.vertical_reinforcement} — As {steel:.2f} in2, rho "
        f"{100.0 * steel / area:.3f}%, against the {minimum_steel:.3f} in2 that "
        f"{COLUMN_MIN_REINFORCEMENT_RATIO:.2f} Ag requires. This is the MINIMUM cage the Code "
        f"permits, not a chosen margin.",
        f"Demand {demand:,.0f} lb factored (1.2D + 1.6L) against {capacity:,.0f} lb: d/c "
        f"{demand / capacity:.3f}. **The section is not what governs here** — every detailing "
        f"limit above binds harder than this comparison does, and the 1% steel floor is not a "
        f"strength requirement but a creep, shrinkage and accidental-moment one.",
        f"SLENDERNESS: k*lu/r = {slenderness:.1f} against §6.2.5's non-sway floor of "
        f"{NONSWAY_SLENDERNESS_FLOOR:.0f} — "
        + ("NOT neglectable, so delta_ns is computed above"
           if slenderness > NONSWAY_SLENDERNESS_FLOOR else "neglectable outright")
        + f". k is 1.0 on the LEANING-COLUMN assumption: `structural.lateral_racking` gives "
          f"this post's storey shear to the braced bays on a diaphragm claim it reports as "
          f"UNKNOWN. If that claim fails, k is 2.0 and the threshold is "
          f"{SWAY_SLENDERNESS_LIMIT:.0f}.",
        "SCREENING: no bending from the beams' eccentric landing beyond the Code minimum "
        "above, no wind or seismic moment in the shaft, and no development, splice or cover "
        "detail. A stamped design is what turns this into a finished column.",
    )
    return EngineeringRecord(
        item_id=item_id(KIND, pier.tag), kind=KIND, key=pier.tag,
        basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if over else Status.OK,
        summary=(f"{pier.tag}: a {pier.diameter_in:.0f}\" {shape} tied COLUMN (h/d "
                 f"{ratio:.1f}) with {pier.vertical_reinforcement} — rho "
                 f"{100.0 * steel / area:.2f}% against ACI 318-19 §10.6.1.1's 1% floor, at "
                 f"d/c {demand / capacity:.2f} on the §22.4.2 axial cap"),
        inputs=_inputs(pier, area, steel, cage), limit_states=states, notes=notes,
        element_tags=(pier.tag,))


def _unreinforced_column(pier: _Pier, area: float, ratio: float, shape: str, demand: float,
                         minimum_steel: float, common: tuple[str, ...]) -> EngineeringRecord:
    """No cage on a member ACI will not let be plain. #32's rule: say so, never guess."""
    plain = _plain_capacity(pier, area)
    states = (
        LimitState("axial, gross section", demand, plain, "lb",
                   f"ACI 318-19 §14.5.4 at 0.45 f'c, phi 0.60 — reported to show the section "
                   f"is not what is missing; {_fc_note(pier)}"),
    )
    reason = (f"the vertical reinforcement in {pier.tag} — ACI 318-19 §14.1.5 does not permit "
              f"a plain concrete COLUMN at any stress. Author `Post.vertical_reinforcement`, "
              f"e.g. '(4) #5 vertical, #3 ties @ 10\" o.c.'; at least {minimum_steel:.2f} in2 "
              f"(1% of gross) over at least {MIN_BARS_IN_CIRCULAR_TIES} bars, sized by the "
              f"engineer")
    return EngineeringRecord(
        item_id=item_id(KIND, pier.tag), kind=KIND, key=pier.tag,
        basis_version=BASIS_VERSION, basis=BASIS, status=Status.INCOMPLETE,
        summary=(f"{pier.tag}: a {pier.diameter_in:.0f}\" {shape} cast COLUMN (h/d "
                 f"{ratio:.1f}, past a pedestal's {PEDESTAL_HEIGHT_RATIO:.0f}) carrying "
                 f"{demand:,.0f} lb — the plain section is at d/c {demand / plain:.2f} and "
                 f"the reinforcement is unstated"),
        inputs=_inputs(pier, area, 0.0, None), limit_states=states, missing=(reason,),
        notes=common + (
            f"A column of this size takes at least {minimum_steel:.2f} in2 of longitudinal "
            f"steel (ACI 318-19 §10.6.1.1, 0.01Ag, and not more than 0.08Ag), plus ties.",
            "The plain-section number above is reported so nobody reads this INCOMPLETE as "
            "'the column might be too small'. It is not; it has no bars.",
        ), element_tags=(pier.tag,))


def _plain_pedestal(pier: _Pier, area: float, ratio: float, shape: str, demand: float,
                    common: tuple[str, ...]) -> EngineeringRecord:
    """h/d <= 3, so §14.1.3(d) permits plain concrete and §14.5.4 is the capacity."""
    plain = _plain_capacity(pier, area)
    states = (
        LimitState("axial, gross section", demand, plain, "lb",
                   f"ACI 318-19 §14.5.4 at 0.45 f'c, phi 0.60 — f'c "
                   f"{_fc_note(pier)}"),
    )
    over = any(not state.ok for state in states)
    return EngineeringRecord(
        item_id=item_id(KIND, pier.tag), kind=KIND, key=pier.tag,
        basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if over else Status.OK,
        summary=(f"{pier.tag}: a {pier.diameter_in:.0f}\" {shape} PEDESTAL (h/d {ratio:.1f}) "
                 f"at d/c {demand / plain:.2f} on the plain section, which ACI 318-19 "
                 f"§14.1.3(d) permits at this proportion"),
        inputs=_inputs(pier, area, 0.0, None), limit_states=states,
        notes=common + ("SCREENING: axial only, no moment and no lateral case.",),
        element_tags=(pier.tag,))


def _plain_capacity(pier: _Pier, area: float) -> float:
    """ACI 318-19 §14.5.4 (§22.6.5.2 in 318-11), the expression ``retaining_system`` uses on
    the court's strut and with the same phi."""
    slenderness = max(1.0 - (pier.height_in / (32.0 * pier.diameter_in)) ** 2, 0.0)
    return 0.60 * 0.45 * _fc_psi(pier) * area * slenderness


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
