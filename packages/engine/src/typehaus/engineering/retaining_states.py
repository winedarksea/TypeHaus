"""The graded rows of one retaining wall: stability, the stem and the footing strip.

``retaining_basis`` holds the free body and the section arithmetic; this module turns one of
its cases into :class:`LimitState` rows. Oracles: ``retaining_basis``'s own, plus
``sunken_garden_court_free_body.md`` §7 for the footing (``tests/test_retaining_footing_calc.py``).
"""

from __future__ import annotations

from typehaus.engineering import retaining_working as W
from typehaus.engineering.item import LimitState, Step, num
from typehaus.engineering.one_way_shear import CITATION, phi_vc_lb, shear_steps
from typehaus.engineering.retaining_basis import (
    _BAR,
    EARTH_PRESSURE_LOAD_FACTOR,
    PRESUMPTIVE_FC_PSI,
    REINFORCEMENT_FY_PSI,
    REQUIRED_FS,
    _Case,
    _Geometry,
    _reinforced_section,
    _stem_section,
    bar_for_roles,
    parse_reinforcement,
)
from typehaus.engineering.soil import CONCRETE_UNIT_WEIGHT_PCF, PresumptiveSoil
from typehaus.wind import ASD_WIND_FACTOR

#: ACI 318-19 Table 20.5.1.3.1(a) — concrete cast against and permanently in contact with
#: ground. A strip footing is poured into a trench, so this is its condition and not the
#: "exposed to earth or weather" row a formed stem takes.
_FOOTING_COVER_IN = 3.0

#: What stands on the heel is a weight, not a lateral pressure: 1.2D, and 1.4D with nothing
#: else, the worse graded in shear and in flexure (owner, 2026-12-25). No live or snow load is
#: modelled on the heel; one would join the 1.2 case at its own factor, never the 1.4.
_HEEL_DEAD_FACTORS = (1.2, 1.4)

#: ACI 318-19 §14.5.1.7 — a PLAIN footing cast against soil is computed on its thickness
#: less 2". Capacity goes as h squared, so this is a sixth of a 12" strip given away before
#: any number is computed. It applies to the plain branch only: a reinforced section is
#: graded on ``d``, which already measures from the bar to the compression face.
_PLAIN_SOIL_CAST_DEDUCTION_IN = 2.0


def _limit_states(case: _Case, geometry: _Geometry, soil: PresumptiveSoil,
                  base: PresumptiveSoil | None = None) -> tuple[LimitState, ...]:
    """Stability, stem and footing rows, all in the demand/capacity convention (> 1 is over)."""
    base = base or soil
    flexure_demand, flexure_capacity, flexure_how, flexure_steps = _stem_section(
        geometry, case)
    columns = case.surcharge is not None and case.surcharge.has_columns
    combined = W.SERVICE_COLUMN if columns else W.SERVICE
    strength = W.STRENGTH_COLUMN if columns else W.STRENGTH
    service = dict(combination=combined[0], combination_factors=combined[1])
    return (
        LimitState("sliding", REQUIRED_FS, case.fs_sliding, "", "IRC R404.4",
                   is_safety_factor=True, working=W.sliding(case, geometry, base), **service),
        LimitState("overturning", REQUIRED_FS, case.fs_overturning, "", "IRC R404.4",
                   is_safety_factor=True, working=W.overturning(case, geometry), **service),
        LimitState("bearing", case.bearing_psf, base.allowable_bearing_psf, "psf",
                   f"IBC Table 1806.2 class {base.ibc_class}",
                   working=W.bearing(case, geometry, base.allowable_bearing_psf,
                                     base.ibc_class), **service),
        # Outside the middle third the heel lifts and the trapezoid above stops describing
        # the real pressure distribution, so this is a validity check on the row above it as
        # much as a limit state of its own.
        LimitState("eccentricity", abs(case.eccentricity_ft),
                   geometry.footing_width_ft / 6.0, "ft", "kern of the base (B/6)",
                   working=W.eccentricity(case, geometry), **service),
        # The SECTION, not the base. Everything above it is a stability question about a
        # rigid body; this is the only row that asks whether the concrete can carry the
        # moment the soil puts in it, and it is the row a base restraint does not help.
        LimitState("stem flexure", flexure_demand, flexure_capacity, "ft-lb/ft",
                   f"ACI 318 strength design at 1.6H{' + 1.0W' if columns else ''} — "
                   f"{flexure_how}",
                   combination=strength[0], combination_factors=strength[1],
                   working=flexure_steps),
        # The FOOTING as a section, which is the other half of the same omission the row
        # above closed for the stem: a 4'-0" toe under a thousand-odd psf is a cantilever,
        # and nothing here had ever asked whether it carries.
    ) + footing_states(geometry, case)


def footing_states(geometry: _Geometry, case: _Case) -> tuple[LimitState, ...]:
    """Flexure and one-way shear of the toe and the heel of the footing STRIP.

    **These footings have a 4'-0" toe and nothing graded it.** ``_limit_states`` computed the
    bearing pressure under the strip and never asked whether the strip could carry it — which
    is a stability analysis of a rigid body, not a design of the concrete in it. A 4'-0"
    cantilever under 1,275 psf is a real flexural member, and the answer as PLAIN concrete is
    5x over: this is not a formality that passes on inspection.

    Same convention as :func:`stem_flexure` and for the same reason: the safety factors above
    are SERVICE-level per IBC §1807.2.3, and section strength is the separate question
    §1605.2 governs, so only these rows are factored: ``EARTH_PRESSURE_LOAD_FACTOR`` on the
    toe, the worse of ``_HEEL_DEAD_FACTORS`` on the heel.

    **Two deliberate conservatisms, each of which removes a load-factor argument rather than
    winning one.**

    * The **toe** is designed for the upward soil pressure ALONE. The footing's own weight
      (and any soil over the toe) pushes down and relieves it, and is dropped. Keeping it
      would mean factoring a *relieving* dead load, which ASCE 7 takes at 0.9 and this module
      has no combination machinery for; dropping it costs about 8% of the moment and costs no
      argument at all.
    * The **heel** is designed for the downward soil column and concrete ALONE, with the
      upward bearing pressure under it dropped. That is the mirror image and the standard
      one: the heel's job is to hold a column of earth down, and the pressure that would
      help is the pressure that vanishes exactly when the wall starts to rotate.

    The critical section for flexure is the face of the stem (ACI 318-19 §13.2.7.1(a), a
    concrete wall). For one-way shear it is ``d`` from that face for a reinforced section and
    ``h`` from it for a plain one (§14.5.5.2(a)), which is what the two branches differ by.
    """
    toe_ft, heel_ft = geometry.toe_ft, geometry.heel_ft
    width_ft, depth_ft = geometry.footing_width_ft, geometry.footing_depth_ft
    if width_ft <= 0.0 or depth_ft <= 0.0:
        return ()

    fc_psi = geometry.specified_fc_psi or PRESUMPTIVE_FC_PSI
    fc_note = (f"f'c {fc_psi:,.0f} psi" if geometry.specified_fc_psi
               else f"f'c {fc_psi:,.0f} psi PRESUMPTIVE (no mix specified)")
    h_in = depth_ft * 12.0
    cover_in = _footing_cover_in(geometry)

    # The trapezoid, toe end first. ``case.bearing_psf`` is q at the TOE; the heel end
    # follows from the same eccentricity with the sign flipped.
    q_toe = case.bearing_psf
    q_heel = (case.bearing_load_plf / width_ft
              * (1.0 - 6.0 * case.bearing_eccentricity_ft / width_ft))
    slope = (q_toe - q_heel) / width_ft            # psf per foot, falling toward the heel

    # --- toe: cantilever about the front face of the stem, upward pressure only ----------
    q_face = q_toe - slope * toe_ft
    toe_service = (q_face * toe_ft * toe_ft / 2.0
                   + 0.5 * (q_toe - q_face) * toe_ft * (2.0 * toe_ft / 3.0))
    # A column's wind is in this pressure at ASD level: 1.0W is ASD / 0.6, just over 1.6H.
    columns = case.surcharge is not None and case.surcharge.has_columns
    toe_factor = (max(EARTH_PRESSURE_LOAD_FACTOR, 1.0 / ASD_WIND_FACTOR) if columns
                  else EARTH_PRESSURE_LOAD_FACTOR)
    toe_strength = W.STRENGTH_COLUMN if columns else W.STRENGTH
    toe_demand = toe_factor * toe_service

    # --- heel: the soil column and the concrete over it, bearing pressure dropped --------
    stem_height_ft = geometry.retained_height_ft - depth_ft
    soil_on_heel = heel_ft * stem_height_ft * case.soil_pcf
    concrete_on_heel = heel_ft * depth_ft * CONCRETE_UNIT_WEIGHT_PCF
    heel_service = (soil_on_heel + concrete_on_heel) * heel_ft / 2.0
    heel_factor = max(_HEEL_DEAD_FACTORS)
    heel_demand = heel_factor * heel_service

    toe_bars = bar_for_roles(geometry.footing_reinforcement, ("bottom-x", "bottom-y"))
    heel_bars = bar_for_roles(geometry.footing_reinforcement, ("top-x", "top-y"))

    toe_capacity, toe_how, toe_cap_steps = _footing_flexural_capacity(
        h_in, fc_psi, toe_bars, cover_in)
    heel_capacity, heel_how, heel_cap_steps = _footing_flexural_capacity(
        h_in, fc_psi, heel_bars, cover_in)

    # --- one-way shear: the toe at d from the stem face, the heel at the face itself ------
    # The heel hangs its load from the stem: nothing near the face is relieved as the soil
    # under the toe relieves it, so the whole overhang counts.
    shear_capacity, offset_ft, shear_how, shear_cap_steps = _shear_capacity(
        h_in, fc_psi, toe_bars, cover_in, fc_note)
    offset_ft = min(offset_ft, toe_ft)
    heel_shear_capacity, _, heel_shear_how, heel_shear_steps = _shear_capacity(
        h_in, fc_psi, heel_bars, cover_in, fc_note, at_face=True)
    heel_shear = heel_factor * (soil_on_heel + concrete_on_heel)
    cut_ft = toe_ft - offset_ft
    q_cut = q_toe - slope * cut_ft
    shear_demand = toe_factor * 0.5 * (q_toe + q_cut) * cut_ft
    pressure_steps = (
        Step("q_toe", "soil pressure at the toe", q_toe, "psf", source="the bearing row"),
        Step("q_heel", "soil pressure at the heel end", q_heel, "psf",
             "W / B (1 - 6 e / B)", f"{num(case.bearing_load_plf)} / {num(width_ft)} x "
             f"(1 - 6 x {num(case.bearing_eccentricity_ft)} / {num(width_ft)})"),
        Step("slope", "fall of pressure toward the heel", slope, "psf/ft",
             "(q_toe - q_heel) / B", f"({num(q_toe)} - {num(q_heel)}) / {num(width_ft)}"))
    toe_steps = (
        *pressure_steps,
        Step("q_face", "pressure at the stem face", q_face, "psf", "q_toe - slope b_toe",
             f"{num(q_toe)} - {num(slope)} x {num(toe_ft)}"),
        Step("M_toe", "service moment of the upward pressure on the toe", toe_service,
             "ft-lb/ft", "q_face b^2 / 2 + (q_toe - q_face) b^2 / 3",
             f"{num(q_face)} x {num(toe_ft)}^2 / 2 + ({num(q_toe)} - {num(q_face)}) x "
             f"{num(toe_ft)}^2 / 3", "the footing's own weight is dropped (conservative)"),
        Step("M_u", f"factored toe moment, {toe_factor:.3g} on the earth side", toe_demand,
             "ft-lb/ft", f"{toe_factor:.3g} M_toe", f"{toe_factor:.3g} x {num(toe_service)}",
             "IBC 2018 §1605.2 / ASCE 7-16 §2.3.1 on H"),
        *toe_cap_steps)
    heel_load_steps = (
        Step("W_soil", "soil column on the heel, per foot of wall", soil_on_heel, "plf",
             "b_heel h_s gamma", f"{num(heel_ft)} x {num(stem_height_ft)} x {num(case.soil_pcf)}"),
        Step("W_conc", "footing concrete over the heel", concrete_on_heel, "plf",
             "b_heel d 150", f"{num(heel_ft)} x {num(depth_ft)} x 150"))
    heel_steps = (
        *heel_load_steps,
        Step("M_heel", "service moment of the heel's own load about the stem face",
             heel_service, "ft-lb/ft", "(W_soil + W_conc) b_heel / 2",
             f"({num(soil_on_heel)} + {num(concrete_on_heel)}) x {num(heel_ft)} / 2",
             "the upward soil pressure under the heel is dropped (conservative)"),
        *_heel_cases("M_u", "factored heel moment", "M_heel", heel_service, "ft-lb/ft"),
        *heel_cap_steps)
    shear_steps = (
        *pressure_steps,
        Step("x_cut", "distance of the critical section from the stem face", offset_ft * 12.0,
             "in", source="d (reinforced) or h less 2 in (plain), ACI 318-19 §22.5.5.1 / "
                          "§14.5.5.2(a)"),
        Step("q_cut", "pressure at the critical section", q_cut, "psf",
             "q_toe - slope (b_toe - x_cut)", f"{num(q_toe)} - {num(slope)} x {num(cut_ft)}"),
        Step("V_u", "factored shear per foot at the critical section", shear_demand, "lb/ft",
             f"{toe_factor:.3g} (q_toe + q_cut) (b_toe - x_cut) / 2",
             f"{toe_factor:.3g} x ({num(q_toe)} + {num(q_cut)}) x {num(cut_ft)} / 2"),
        *shear_cap_steps)

    return (
        LimitState("toe flexure", toe_demand, toe_capacity, "ft-lb/ft",
                   f"ACI 318-19 §13.2.7.1 at the stem face, strength design at 1.6H over a "
                   f"{toe_ft:.2f}' toe — {toe_how}, {fc_note}",
                   combination=toe_strength[0], combination_factors=toe_strength[1],
                   working=toe_steps),
        LimitState("heel flexure", heel_demand, heel_capacity, "ft-lb/ft",
                   f"ACI 318-19 §13.2.7.1 at the stem face, strength design at "
                   f"{heel_factor:g}D on a {heel_ft:.2f}' heel carrying {stem_height_ft:.2f}' "
                   f"of soil at {case.soil_pcf:.0f} pcf — {heel_how}, {fc_note}",
                   combination=W.STRENGTH_HEEL[0],
                   combination_factors=W.STRENGTH_HEEL[1],
                   working=heel_steps),
        LimitState("footing one-way shear", shear_demand, shear_capacity, "lb/ft",
                   shear_how, combination=toe_strength[0], combination_factors=toe_strength[1],
                   working=shear_steps),
        LimitState("heel one-way shear", heel_shear, heel_shear_capacity, "lb/ft",
                   heel_shear_how, combination=W.STRENGTH_HEEL[0],
                   combination_factors=W.STRENGTH_HEEL[1],
                   working=(*heel_load_steps, *_heel_cases(
                       "V_u", "factored shear per foot at the stem face", "(W_soil + W_conc)",
                       soil_on_heel + concrete_on_heel, "lb/ft"), *heel_shear_steps)),
    )


def _heel_cases(symbol: str, name: str, of: str, load: float, unit: str) -> tuple[Step, ...]:
    """Both dead-load cases on the heel's ``load`` and the worse, which is the row's demand."""
    cases = [(f"{symbol},{factor:g}D", factor) for factor in _HEEL_DEAD_FACTORS]
    worst = max(cases, key=lambda case: case[1] * load)
    return (*(Step(tag, f"{name}, {factor:g} on the weight", factor * load, unit,
                   f"{factor:g} {of}", f"{factor:g} x {num(load)}",
                   "ACI 318-19 Table 5.3.1 / ASCE 7-16 §2.3.1; a weight, so no 1.6H, and the "
                   "upward pressure is dropped (conservative)") for tag, factor in cases),
            Step(symbol, f"{name}: {worst[1]:g}D governs", worst[1] * load, unit,
                 f"max({', '.join(tag for tag, _f in cases)})",
                 f"max({', '.join(num(factor * load) for _t, factor in cases)})"))


def _shear_capacity(h_in: float, fc_psi: float, bars: tuple[int, float] | None,
                    cover_in: float, fc_note: str, *, at_face: bool = False
                    ) -> tuple[float, float, str, tuple[Step, ...]]:
    """``(phi Vc lb/ft, critical section from the stem face ft, how, steps)`` of the strip."""
    if bars is not None:
        bar, spacing_in = _BAR[bars[0]], bars[1]
        d_b, steel_in2 = bar.diameter_in, bar.area_in2 * 12.0 / spacing_in
        depth_in = h_in - cover_in - d_b / 2.0
        capacity = phi_vc_lb(fc_psi, 12.0, depth_in, steel_in2)
        where = (f"at the stem face, d {depth_in:.2f}\"" if at_face
                 else f"at d {depth_in:.2f}\" from the stem face")
        return capacity, depth_in / 12.0, (
            f"{CITATION}, {where} — {fc_note}"), (
            Step("d", "effective depth of the footing", depth_in, "in",
                 "h - cover - d_b / 2", f"{num(h_in)} - {num(cover_in)} - {num(d_b)} / 2"),
            Step("A_s", f"steel area per foot, #{bars[0]} at {num(spacing_in)} in", steel_in2,
                 "in^2/ft", "A_bar 12 / s", f"{num(bar.area_in2)} x 12 / {num(spacing_in)}"),
            *shear_steps(fc_psi, 12.0, depth_in, steel_in2, "lb/ft",
                         "design one-way shear strength per foot"))
    plain_h_in = max(h_in - _PLAIN_SOIL_CAST_DEDUCTION_IN, 0.0)
    # ACI 318-19 §14.5.5.1(a): Vn = (4/3) lambda sqrt(f'c) b h, phi 0.60.
    capacity = 0.60 * (4.0 / 3.0) * fc_psi ** 0.5 * 12.0 * plain_h_in
    where = (f"at the stem face, h {plain_h_in:.1f}\"" if at_face
             else f"at h {plain_h_in:.1f}\" from the stem face")
    return capacity, plain_h_in / 12.0, (
        f"ACI 318-19 §14.5.5.1(a) PLAIN, Vn = (4/3) lambda sqrt(f'c) b h, phi 0.60, {where} — "
        f"§14.5.1.7 takes 2\" off a footing cast against soil — {fc_note}"), (
        Step("phi Vn", "design one-way shear strength per foot, plain footing",
             capacity, "lb/ft", "0.60 x (4/3) sqrt(f'c) x 12 h",
             f"0.60 x (4/3) x sqrt({num(fc_psi)}) x 12 x {num(plain_h_in)}",
             "ACI 318-19 §14.5.5.1(a); thickness less 2 in per §14.5.1.7"),)


def _footing_cover_in(geometry: _Geometry) -> float:
    """Clear cover to the footing mat: its own schedule, else the mix, else ACI's 3".

    **The stem's cover is deliberately not a fallback here.** It used to be — this read
    ``geometry.specified_cover_in`` second — which was harmless only while that field was the
    mix's figure and so shared by both. Now that it is the WALL's own per-face number, using
    it on the footing would hand a formed stem's 2" to a mat cast against soil and quietly
    lengthen the lever arm on the toe.
    """
    spec = geometry.footing_reinforcement
    authored = getattr(spec, "cover", None) if spec is not None else None
    if authored is not None:
        return float(authored.inches)
    if geometry.footing_mix_cover_in is not None:
        return geometry.footing_mix_cover_in
    return _FOOTING_COVER_IN


def material_inputs(geometry: _Geometry) -> tuple[tuple[str, float, str, float | None], ...]:
    """``(name, value, unit, tolerance)`` for every MATERIAL term the capacities consume.

    ** THIS EXISTS BECAUSE THE FINGERPRINT DID NOT COVER THE DESIGN. ** ``retaining_wall``'s
    ``inputs`` tuple was geometry and soil only, so editing ``W-SG-E2``'s mix from 5,000 psi
    to 4,000 moved four capacities, left ``Status.OK`` standing and left the fingerprint
    hash unchanged at ``22c251adaa8b0ba0`` — a pinned seal surviving a change to the very
    concrete it was a statement about. The governing limit state there is *sliding*, which
    no material term touches, so the two-decimal ratio tripwire could not move either.

    A bar number, a spacing and a cover are the same class of input: each is a term in
    :func:`reinforced_flexure`, and each can be edited in a plan file without any geometry
    moving. ``deck_post_basis._inputs`` is the shape copied here.

    Missing is written as ``-1.0`` rather than omitted, so "no mat authored" and "a #5 mat"
    are different fingerprints — an omitted Quantity would make them the same.
    """
    stem = bar_for_roles(geometry.stem_reinforcement, ("vertical",))
    if stem is None:
        stem = parse_reinforcement(geometry.vertical_reinforcement)
    toe = bar_for_roles(geometry.footing_reinforcement, ("bottom-x", "bottom-y"))
    heel = bar_for_roles(geometry.footing_reinforcement, ("top-x", "top-y"))

    def pair(prefix: str, parsed: tuple[int, float] | None):
        bar, spacing = (float(parsed[0]), parsed[1]) if parsed else (-1.0, -1.0)
        return ((f"{prefix}_bar", bar, "bar no.", None),
                (f"{prefix}_spacing", spacing, "in", 0.25))

    return (
        ("fc", float(geometry.specified_fc_psi or PRESUMPTIVE_FC_PSI), "psi", 1.0),
        ("fy", REINFORCEMENT_FY_PSI, "psi", 1.0),
        ("stem_cover", float(geometry.specified_cover_in if geometry.specified_cover_in
                             is not None else -1.0), "in", 0.01),
        ("footing_cover", _footing_cover_in(geometry), "in", 0.01),
        *pair("stem", stem), *pair("toe", toe), *pair("heel", heel),
    )


def _footing_flexural_capacity(h_in: float, fc_psi: float, parsed: tuple[int, float] | None,
                               cover_in: float) -> tuple[float, str, tuple[Step, ...]]:
    """``(phi*Mn ft-lb/ft, how)`` — reinforced where a mat is authored, PLAIN where none is.

    **Plain is what the model actually says, and it is not a formality.** ACI 318-19 §14.1.4
    permits a plain concrete footing, so a mat this engine cannot read is graded as the plain
    section it then is, and reported OVER if the plain section will not carry the moment —
    which on a 4'-0" toe it will not, by a factor of five. That is the honest reading: an
    INCOMPLETE here would say "the model is silent", where the truth is "the model is silent
    AND the section that silence implies does not work".
    """
    if parsed is None:
        plain_h_in = max(h_in - _PLAIN_SOIL_CAST_DEDUCTION_IN, 0.0)
        section = 12.0 * plain_h_in ** 2 / 6.0
        capacity = 0.60 * 5.0 * fc_psi ** 0.5 * section / 12.0
        return capacity, (f"PLAIN — no mat authored on this Footing, so §14.5.2.1(a) "
                          f"Mn = 5 lambda sqrt(f'c) Sm on a 12\" x {plain_h_in:.1f}\" gross "
                          f"section (§14.5.1.7 takes 2\" off a pour cast against soil)"), \
            W.plain_section(plain_h_in, fc_psi, capacity,
                            "ACI 318-19 §14.5.2.1(a), thickness less 2 in per §14.5.1.7")
    return _reinforced_section(h_in, fc_psi, parsed, cover_in,
                               default_cover_in=_FOOTING_COVER_IN)
