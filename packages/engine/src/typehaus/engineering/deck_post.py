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

from typehaus.engineering import deck_post_working as W  # noqa: N812
from typehaus.engineering.column_cage import _Cage, _cover_in, _fc_psi, cage_for, dowel_entry
from typehaus.engineering.context import EngineeringContext
from typehaus.engineering.deck_post_basis import (
    BASIS,
    BASIS_VERSION,
    COLUMN_MIN_REINFORCEMENT_RATIO,
    GUARD_LOAD_FACTOR,
    KIND,
    MIN_BARS_IN_CIRCULAR_TIES,
    STRENGTH_FROM_ASD_WIND,
    TIED_AXIAL_CAP,
    _combinations,
    _detailing_states,
    _dowel_anchorage,
    _inputs,
    _slenderness,
)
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
from typehaus.engineering.registry import calc, keys, oracled_by
from typehaus.engineering.retaining_basis import PRESUMPTIVE_FC_PSI, REINFORCEMENT_FY_PSI
from typehaus.engineering.round_column_flexure import (
    CANTILEVER_EFFECTIVE_LENGTH_FACTOR,
    NONSWAY_SLENDERNESS_FLOOR,
    PHI_COMPRESSION_TIED,
    SWAY_SLENDERNESS_LIMIT,
    _beta_1,
    _pm_point_detail,
    column_sway,
)
from typehaus.resolve.rebar.detailing import development_length_raw_in
from typehaus.wind import ASD_WIND_FACTOR

#: ACI 318-19 §2.3 defines a PEDESTAL as a member with a ratio of height to least lateral
#: dimension not exceeding 3; §14.3.3.1 states the same as a design limit. Plain concrete
#: pedestals are permitted (§14.1.3(d)); **plain concrete COLUMNS are not** — §14.1.5, "plain
#: concrete shall not be permitted for columns and pile caps", and R14.1.5 gives the reason:
#: a column lacks the ductility it should have, and a random crack in an unreinforced one
#: endangers its structural integrity. (§22.2.1 in ACI 318-11, whose closing sentence carries
#: the same prohibition.) So the ratio is not trivia — it decides which chapter applies.
PEDESTAL_HEIGHT_RATIO = 3.0

#: A moment column claims §10.3.1.2's half-area floor only while its strength rows are here.
_REDUCED_AREA_STRENGTH_CAP = 0.25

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
    from typehaus.engineering.deck_post_unbraced import unbraced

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
    if pier.lateral_gap or not (pier.head_held_by or is_pedestal):
        return unbraced(pier, area, ratio, shape, minimum_steel, cage, common)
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


# --- flexure, for a column that is somebody's lateral system ------------------------------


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
    sway = column_sway(pier, demand)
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
        case_sway = column_sway(pier, case.axial_lb)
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
        # state for every column on it; it is not printed twice (review B-08).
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
    shear_takers = pier.shear_takers or "fixed"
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
        f"{pier.guard_base_moment_lb_ft:,.0f} -> {guard_mu:,.0f} lb-ft.",
        "LOAD COMBINATIONS: " + "; ".join(
            f"{case.label} -> Pu {case.axial_lb:,.0f} lb, Mu {mu:,.0f} lb-ft, phi*Mn "
            f"{case_phi_mn:,.0f} lb-ft, d/c {mu / case_phi_mn:.2f}"
            for case, mu, case_phi_mn, _phi, _delta, _sec, _sw in envelope) + ". "
        f"{worst_case.label} governs.",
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
        f"epoxy row for a galvanized bar would lengthen every lap by half.",
        (f"LOADS: this column carries its beam's STATICS reaction, not an equal split of the "
         f"strip (`balcony_loads`): deck dead {pier.deck_dead_effective_lb:,.0f} lb and live "
         f"{pier.deck_live_effective_lb:,.0f} lb, plus the planter's {pier.planter_lb:,.0f} lb of "
         f"saturated dead weight where one stands over the beam. Every combination runs with "
         f"the planter on and off (the lower axial is the threat below the balance point), "
         f"and two more run with the floor live load absent and only the guard on (ASCE 7-16 "
         f"§4.3.3)."
         if pier.deck_dead_lb is not None else ""),
        ("DOWEL DEVELOPMENT into the wall is graded once, as `column_support/<wall>`'s "
         "\"dowel development into the stem\", not repeated here."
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
        limit_states=states, notes=notes, element_tags=(pier.tag,))


def _fc_note(pier: _Pier) -> str:
    """``f'c`` for a limit state's prose, saying whether it was specified or presumed."""
    if pier.specified_fc_psi:
        return f"f'c {pier.specified_fc_psi:,.0f} psi (the mix the assembly specifies)"
    return f"f'c {PRESUMPTIVE_FC_PSI:,.0f} psi PRESUMPTIVE (this pour specifies no mix)"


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
        + (f". k is 1.0, a LEANING column's: its head is held by {pier.head_held_by}. If that "
           f"hold fails, k is 2.0 and the threshold is {SWAY_SLENDERNESS_LIMIT:.0f}."
           if pier.head_held_by else ". A pedestal: k is taken as 1.0."),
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
