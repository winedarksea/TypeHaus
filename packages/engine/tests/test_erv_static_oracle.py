"""``mep.erv_static_budget`` against its hand-worked oracle.

``houses/catlin/notes/erv_static_budget.md`` is the independent pass: Darcy-Weisbach with a
Colebrook friction factor, worked term by term from the resolved geometry and from ASHRAE
Fundamentals Ch. 21, before the check was encoded. A calculation that only agrees with
itself is not verified, so the numbers below are read off that note and not off the code.

Three groups:

* the *arithmetic*, on a synthetic model small enough to redo by hand in a line;
* the *schema*, which refuses a mistranscribed fan curve at load time;
* the *live house*, whose worst path and delivered flow are the note's §6.
"""

from __future__ import annotations

import math

import pytest
from _helpers import check_context

from typehaus.checks.mep.erv_static import (
    PA_PER_IN_WG,
    _delivered,
    _friction_factor,
    _interpolate,
    delivered_flows,
    erv_static_budget,
)
from typehaus.findings import Result

# --- the curve the whole note reads ------------------------------------------------------
#: The Broan B210E75RT's published curve, note §Sources. Duplicated here deliberately: a
#: test that read it off the house would agree with the house however wrong the house is.
_BROAN_CURVE = ((0.1, 214.0), (0.2, 210.0), (0.3, 208.0), (0.4, 206.0), (0.5, 201.0),
                (0.6, 199.0), (0.7, 195.0), (0.8, 191.0), (1.0, 184.0), (1.2, 176.0))


# --- 1. the arithmetic, by hand ----------------------------------------------------------

def test_the_friction_factor_matches_the_notes_colebrook_solution() -> None:
    """Note §3's f column: 0.0324 for the 25 cfm PLANT radial, 0.0225 for a 210 cfm trunk."""
    # 4" galvanized at 25 cfm: V = 286.5 fpm, D = 0.3333 ft, nu = 1.63e-4 ft2/s
    reynolds = (286.5 / 60.0) * 0.33333 / 1.63e-4
    assert reynolds == pytest.approx(9764, rel=1e-3)
    assert _friction_factor(reynolds, 0.0003 / 0.33333) == pytest.approx(0.0324, abs=5e-4)
    # 6" galvanized at 210 cfm: V = 1069.5 fpm, D = 0.5 ft
    reynolds = (1069.5 / 60.0) * 0.5 / 1.63e-4
    assert reynolds == pytest.approx(54679, rel=1e-3)
    assert _friction_factor(reynolds, 0.0003 / 0.5) == pytest.approx(0.0225, abs=5e-4)


def test_a_laminar_branch_uses_hagen_poiseuille_and_not_colebrook() -> None:
    """Note §3: the 5 cfm radials (``DU-M-ERV-R-PLANT`` among them) are outright laminar at
    Re ~1,950. f = 64/Re is exact there; Colebrook is not valid at all,
    and reporting the regime as a gap in the MODEL would be reporting the correlation's
    limitation as the building's."""
    assert _friction_factor(1953.0, 0.0009) == pytest.approx(64.0 / 1953.0)
    # And in the transitional band the turbulent value at the band's top is used, so a run
    # at Re 3,000 resolves rather than reporting nothing.
    assert _friction_factor(3000.0, 0.0009) == pytest.approx(
        _friction_factor(4000.0, 0.0009))


def test_the_plant_branch_reproduces_the_notes_worst_radial() -> None:
    """Note §6's first two rows, redone from §2's formula alone.

    25 cfm, 4" bore, 53.00 ft developed, 3 elbows at the 2'-6" equivalent length §2 derives.
    """
    bore = 4.0 / 12.0
    area = math.pi * bore * bore / 4.0
    velocity = 25.0 / area
    velocity_pressure = (velocity / 4005.0) ** 2
    reynolds = (velocity / 60.0) * bore / 1.63e-4
    factor = _friction_factor(reynolds, 0.0003 / bore)
    effective = 53.00 + 3 * 2.5
    assert factor * (effective / bore) * velocity_pressure == pytest.approx(0.0301, abs=5e-4)


def test_the_ea_trunk_is_the_single_largest_term_in_the_budget() -> None:
    """Note §6: ``DU-ERV-EA`` alone is 0.1666 in. w.g., a third of the whole path, and §6's
    flex comparison is why the material is rigid pipe."""
    bore = 0.5
    area = math.pi * bore * bore / 4.0
    velocity_pressure = ((210.0 / area) / 4005.0) ** 2
    reynolds = ((210.0 / area) / 60.0) * bore / 1.63e-4
    rigid = _friction_factor(reynolds, 0.0003 / bore) * ((29.32 + 5 * 4.5) / bore) \
        * velocity_pressure
    flex = _friction_factor(reynolds, 0.003 / bore) * ((29.32 + 5 * 7.0) / bore) \
        * velocity_pressure
    assert rigid == pytest.approx(0.1666, abs=1e-3)
    assert flex == pytest.approx(0.3082, abs=2e-3)
    # Note §6: flex costs about three times the static of rigid pipe in the same wrap, and
    # on this one run alone it would take the delivered flow under MN's 205 cfm.
    assert flex / rigid > 1.8


def test_a_component_curve_is_read_linearly_between_its_authored_points() -> None:
    """Note §5's addendum: a chord across a Q^2 curve sits above it, which is the
    conservative direction and is why §6's terminal reads 10.55 Pa where Q^2 gives 10.16."""
    terminal = ((10.0, 1.6), (20.0, 6.5), (30.0, 14.6))
    assert _interpolate(terminal, 25.0) == pytest.approx(10.55)
    assert 10.55 > 6.5 * (25.0 / 20.0) ** 2
    plenum = ((60.0, 0.5), (120.0, 1.8), (210.0, 5.5))
    assert _interpolate(plenum, 146.0) == pytest.approx(2.869, abs=1e-3)


def test_the_unit_bridge_is_the_one_the_note_uses() -> None:
    assert pytest.approx(249.089) == PA_PER_IN_WG


# --- 2. the curve, and the refusal to extrapolate -----------------------------------------

def test_the_curve_is_read_by_interpolation_at_the_notes_governing_static() -> None:
    """Note §6: 0.4593 in. w.g. lands between (0.4, 206) and (0.5, 201) at 203.0 cfm."""
    assert _delivered(_BROAN_CURVE, 0.4593) == pytest.approx(203.0, abs=0.1)
    assert _delivered(_BROAN_CURVE, 0.4) == pytest.approx(206.0)
    assert _delivered(_BROAN_CURVE, 0.05) == pytest.approx(214.0), \
        "below the first point the curve is clamped, not extrapolated upward"


def test_past_the_last_point_it_refuses_to_extrapolate() -> None:
    """A curve stops where the manufacturer stopped measuring. A straight-line continuation
    past 1.2 in. w.g. would be the check's invention, not the machine's behaviour."""
    assert _delivered(_BROAN_CURVE, 1.25) is None


def test_the_validator_refuses_a_mistranscribed_fan_curve() -> None:
    """A curve is a table and the two ways it goes wrong are not facts about a building that
    a Finding could report — they are facts about the typing, so they are a load-time error."""
    from typehaus.model.types import EquipmentType
    from typehaus.quantities import inch

    def build(curve):
        return EquipmentType(tag="EQ-T-X", name="x", footprint=(inch(1), inch(1)),
                             height=inch(1), fan_curve=curve)

    build(((0.1, 214.0), (0.2, 210.0)))  # the minimum valid curve
    with pytest.raises(ValueError, match="at least two points"):
        build(((0.4, 206.0),))
    with pytest.raises(ValueError, match="strictly increase"):
        build(((0.2, 210.0), (0.2, 208.0)))
    with pytest.raises(ValueError, match="strictly increase"):
        build(((0.4, 206.0), (0.2, 210.0)))
    with pytest.raises(ValueError, match="must not rise with static"):
        build(((0.2, 206.0), (0.4, 210.0)))


# --- 3. the live house --------------------------------------------------------------------

def _findings(catlin_model_ro):
    return erv_static_budget(check_context(model=catlin_model_ro))


def _machine_finding(catlin_model_ro):
    return next(f for f in _findings(catlin_model_ro) if "worst path" in f.message)


def test_the_broan_carries_the_whole_published_curve(catlin_plan) -> None:
    broan = next(t for t in catlin_plan.library.equipment_types
                 if t.tag == "EQ-T-BROAN-B210E75RT")
    assert broan.fan_curve == _BROAN_CURVE
    assert broan.fan_curve_max_static_in_wg == pytest.approx(1.3)


def test_the_governing_side_is_supply_via_the_sauna(catlin_model_ro) -> None:
    """Note §6, and the governing SIDE swapped THREE times on 2026-09-15.

    The machine's curve is an external static PER SIDE, so what governs is the worse of two
    paths and never their sum. In order:

    * extract governed at 0.4169 after the 265 -> 210 cfm rebalance took the worst radial off
      ``DU-M-ERV-R-PLANT`` (a 5x cut in flow is a 25x cut in friction);
    * ``DU-ERV-EA`` 6" -> 8" took the discharge term from 0.1666 to 0.0490 and the column to
      0.3548, handing the lead to SUPPLY at 0.4064 — of which only the first 0.0086 in. ever
      reached the delivered figure, exactly as §6 had predicted before the change was bought;
    * both hoods then moved to the NORTH face, which let ``DU-ERV-OA`` go 6" -> 8" as well
      (0.1318 -> 0.0315) and handed the lead **back to extract** at 0.3495 against supply's
      0.3061.

    The assertion is written this way round because what matters is the LEVER, not the
    number — and the lever it named has since been spent. D3 (2026-09-19) took the sixth
    elbow off ``DU-ERV-RISER-EXH`` and the third off ``DU-B-ERV-RET-TRUNK``, which IS the
    elbow audit, and grew ``DU-B-ERV-SUP-TRUNK`` by one turn at the same time. Extract still
    leads, but by 0.0051 in. rather than 0.0409: there is no cheap one-sided move left, and
    the next real one has to take both columns down together. §6 says so.

    ** 2026-09-22: supply leads again, by 0.0027 in. ** ``DU-B-ERV-R-PLAY`` came off the
    basement stair (R311.7.2) and went round through SF-B-BATH: 15.50 ft on 2 elbows became
    30.48 on 8, 0.0141 -> 0.0347 (note §3). Delivered flow is 207.2 cfm either way.

    ** 2026-11-05: supply leads, 0.430 against 0.400 (note §10.10). ** The elbows pay a
    published C, the BD8 is off the discharge (-7.9 Pa) and the supply port's 12" flex counts.

    ** 2026-11-11: extract leads, 0.422 against 0.340 (note §10.20). ** A path now pays only
    the trunks on its own route: PLAY sheds the supply riser and HP-FEED (0.430 -> 0.232), and
    the PLAY/STUDY cut and the shared legs leave LIVING as the worst supply.

    ** 2026-11-20: supply via the sauna, 0.579 against SAUNA-EXH 0.567 and SUITEBATH 0.555
    (note §10.30). ** 38 cfm through the hatch (23.72 Pa) and 48 on GYM; the trunk fell to 91.

    ** 2026-11-21: extract via SUITEBATH, 0.567 against SAUNA-EXH 0.549 and supply via the
    sauna 0.475 (note §10.31). ** The ERV moved to the sink: the supply trunk stands straight
    into its plenum (its bent kit flex gone, -0.084") and the extract riser runs 4.4 ft further.

    ** 2026-11-25: unchanged (note §10.32). ** The bath replan lengthens GYM, SAUNA-SUP and
    BATH; supply via the sauna rises to 0.489, still under SUITEBATH's 0.567.
    """
    message = _machine_finding(catlin_model_ro).message
    assert "extract side via DU-M-ERV-R-SUITEBATH" in message
    assert "supply side" not in message


def test_the_static_and_the_delivered_flow_are_the_notes(catlin_model_ro) -> None:
    """Note §6: 0.3251 in. w.g. and 207.5 cfm, on the EXTRACT side.

    Hand-worked in the note before this assertion was changed, which is the order that makes
    it an oracle. Extract column, term by term: ``DU-B-ERV-R-SAUNA-EXH`` 0.0173 + terminal
    6.50/249.089 + plenum 0.50/249.089 + ``DU-ERV-RISER-EXH`` 0.1886 + ``DU-B-ERV-RET-TRUNK``
    0.0477 + ``DU-ERV-EA`` 0.0433 = **0.3251**. Delivered off the curve between (0.3, 208)
    and (0.4, 206): 208 - 0.251 x 2 = 207.5.

    ** D3 MOVED THREE OF THOSE SIX TERMS AND ALL THREE MOVES ARE ELBOW COUNTS. ** An elbow
    on a 6" duct is worth 4.5 ft of equivalent length against a real foot of pipe, which is
    why a turn removed is worth several feet added:

    * ``DU-ERV-RISER-EXH`` 0.2006 -> 0.1886. Its 9-degree basement rake became a level run
      and two 90s into the plenum's underside: 35.37 ft on six elbows (62.37 effective)
      becomes 36.15 on five (58.65).
    * ``DU-B-ERV-RET-TRUNK`` 0.0615 -> 0.0477. It used to detour under a radial lane D3 has
      since moved: 5.62 ft on three elbows becomes 5.83 on two, 19.12 effective -> 14.83.
    * ``DU-B-ERV-R-SAUNA-EXH`` 0.0135 -> 0.0173, the other way. The sauna's extract goes
      west and down a clear corridor instead of straight through the drain field, which is
      35.17 ft on two elbows becoming 39.08 on five. D3 paid 0.0038 in. w.g. for five
      reported interpenetrations and that was the trade.

    ** 2026-09-20: the level-2 extract manifold got its feed, and the column moved again. **
    ``DU-M-ERV-EXH-FEED`` (114 cfm, 3.18 ft on 2 elbows) adds **0.0128**, so extract goes
    0.3251 -> 0.3379. The supply manifold's feed could NOT be drawn: RM-M-MECH's true inside
    faces are 63"x23", not the 39"x31" the prose used to claim, and every gate to the supply
    riser measures 3 7/8" or less against a 6" duct. That refusal is the finding; see
    `notes/erv_static_budget.md` §9.

    Supply, for the comparison that decides which side governs: 0.0141 + 0.0361 + 0.0020 +
    ``DU-ERV-OA`` 0.0312 + ``DU-B-ERV-SUP-TRUNK`` 0.0387 + ``DU-ERV-RISER-SUP`` 0.1348 +
    ``DU-S-ERV-HP-FEED`` 0.0630 = 0.3200. Extract now leads by 0.0179, where it led by 0.0051
    and before that by 0.0409: the supply trunk leaves the machine level and turns up east of
    the kitchen drain rather than standing straight off the port into it, one more elbow.

    ** THE CODE MARGIN IS 2.2 cfm. ** 207.2 against MN 1322 R403.5's 205. It was 203.0 —
    BELOW the rate — at the start of that day, then 205.7, 207.0, 207.1, 207.5. It is still
    thin enough that §8's "measure it at commissioning with a low-flow hood" is the operative
    sentence.

    ** 2026-09-22: SUPPLY now, 0.3406. ** ``DU-B-ERV-R-PLAY`` 0.0141 -> 0.0347 (§3) puts the
    supply column at 0.3200 - 0.0141 + 0.0347 = 0.3406, ahead of extract's 0.3379.
    Delivered: 208 - 0.406 x 2 = 207.2 cfm, and it is the SUPPLY side to hood.

    ** 2026-09-23: 0.3417. ** The chase risers moved 2 3/4" north: ``DU-ERV-RISER-SUP``
    0.1356 and ``DU-S-ERV-HP-FEED`` 0.0634 (note §5's table). Still 207.2 cfm.

    ** 2026-09-23 later: 0.3383. ** ``REG-B-SUP2`` moved 5' south and ``DU-B-ERV-R-PLAY``
    lost 5' of hall leg, 0.0347 -> 0.0313 (§3). Supply still governs, by 0.0006. 207.2 cfm.

    ** 2026-09-24: 0.371. ** ``DU-ERV-RISER-SUP`` humps over the basement crossing, 3 -> 5
    elbows, 0.1338 -> 0.1685 (§6). Delivered 206.6 cfm, which still reads as 207.
    """
    message = _machine_finding(catlin_model_ro).message
    # Note §10.15 (2026-11-10): REG-B-SUP2 on the wall, PLAY 1.36 ft and one 45 shorter,
    # 0.0314 -> 0.0295": supply still governs at 0.428, 204.59 cfm (§10.10's 0.430 / 204.5).
    # 2026-11-10: HP-FEED back on x=12" for W-A-STU-N's new stud; 0.432, 204.4 cfm (note §10.17).
    # 2026-11-11: HP-FEED ends on the attic deck, one elbow fewer; 0.430, 204.5 cfm (§10.19).
    # 2026-11-11 later: per-path trunks, extract governs, the trunk's dead end trimmed:
    # 0.42334 - (0.03679 - 0.03503) = 0.4216, 204.9 cfm (note §10.20).
    # 2026-11-12: the basement box it passes through (+0.06102) and the riser only to its
    # tap (0.12118 -> 0.07127): 0.43269, 204.4 cfm (note §10.21).
    # 2026-11-11: the 90-degree machine, all four ports exact: the return's bent kit flex
    # (+0.08894), EA's transition and straight flex, its longer leg and the riser's longer
    # drop: 0.43269 + 0.11803 = 0.55072, 200.0 cfm (note §10.22).
    # 2026-11-12: the plant extract retired, the trunk capped 54" shorter (note §10.27):
    # 0.550966 - 0.004755 = 0.546211, 200.1 cfm.
    # 2026-11-12, note §10.28: EA pitched (-0.000153) and its 7" GV0772 kit lead bent on its
    # own flex (+0.056368): 0.546211 + 0.056215 = 0.602426, 198.9 cfm.
    # 2026-11-20, note §10.30: the rebalance. Supply via the sauna governs:
    # 0.459790 + 0.007893 + 0.042192 + 17.22 / 249.089 = 0.579007, 199.42 cfm.
    # 2026-11-21, note §10.31: the ERV by the sink. Extract via SUITEBATH governs:
    # 0.554951 - 0.012159 + 0.000007 + 0.024127 = 0.566926, 199.66 cfm.
    # 2026-11-25, note §10.32: the bath replan moves no leg of that path; unchanged.
    # 2026-12-27, note §10.35: stock tees for four plenums, every tee charged, the trunk at its
    # own 81 cfm: 0.522831 of friction, fittings and terminals + 0.089331 of tees = 0.612162, 198.51 cfm.
    assert "extract side" in message
    assert "via DU-M-ERV-R-SUITEBATH at 0.612 in. w.g." in message
    assert "terminal 11.5 Pa" in message
    assert "delivering 199 cfm" in message
    flow, static = delivered_flows(check_context(model=catlin_model_ro))["EQ-B-ERV"]
    assert static == pytest.approx(0.612162, abs=5e-6)
    assert flow == pytest.approx(198.51, abs=0.01)


def test_the_bench_dampers_fully_open_charge_is_the_notes(catlin_model_ro) -> None:
    """Note §10.24 (re-worked 2026-11-15 for the low valve): the in-line damper at C 0.34 on
    6 cfm through 4" adds 0.00010020 in. to ``DU-B-ERV-R-BENCH``'s 0.00018906 (3.4427 ft of
    friction + one stamped 90)."""
    from typehaus.checks.mep.erv_static import _duct_drop

    ctx = check_context(model=catlin_model_ro)
    duct = next(d for d in catlin_model_ro.ducts if d.tag == "DU-B-ERV-R-BENCH")
    damper = [p for p in catlin_model_ro.duct_parts
              if p.kind == "damper" and p.run_tag == duct.tag]
    assert len(damper) == 1 and damper[0].product_ref == "PROD-AIR-DAMPER-4-MANUAL"
    assert damper[0].point[2] - duct.z_m[1] == pytest.approx(-20.0 * 0.0254, abs=1e-6)
    assert _duct_drop(ctx, duct, 1).drop_in_wg == pytest.approx(0.00028926, abs=2e-8)


def test_the_level2_supply_feed_is_the_notes(catlin_model_ro) -> None:
    """Note §10.25 addendum: 45 cfm through 6", 134.1375" and one stamped 90 is 0.002241
    friction + 0.000720 elbow, teed off the riser's basement corner. §10.30: at 50 cfm,
    0.002699 + 0.000889 = 0.003588. §10.31: teed off the riser's bay corner, 176.275" and
    three stamped 90s, 0.003547 + 0.002668 = 0.006215. §10.35: its head stops 10.9" lower, 165.375"."""
    from typehaus.checks.mep.erv_static import _duct_drop

    ctx = check_context(model=catlin_model_ro)
    feed = next(d for d in catlin_model_ro.ducts if d.tag == "DU-M-ERV-SUP-FEED")
    assert feed.length_m / 0.0254 == pytest.approx(165.375, abs=1e-3)
    assert _duct_drop(ctx, feed, 3).drop_in_wg == pytest.approx(0.005995, abs=2e-6)
    tee = [p for p in catlin_model_ro.duct_parts
           if p.kind == "tee" and p.run_tag == "DU-ERV-RISER-SUP"]
    assert [t.product_ref for t in tee] == ["PROD-DUCT-TEE-6-6"]
    assert tee[0].point[:2] == pytest.approx(feed.path[0], abs=1e-6)


def test_the_lengthened_straights_move_the_terms_the_notes_say(catlin_model_ro) -> None:
    """Note §10.26: the neck +2.5" (0.032594 -> 0.033018), the trunk -2.5" (0.035072 ->
    0.034852), the feed +0.4" (0.012596 -> 0.012634) and the supply riser's two 30 degree
    bends gone (0.117172 -> 0.103382): the governing extract path 0.550724 -> 0.550966.
    §10.30: neck, trunk and feed at 91 cfm (the trunk 18 1/4" shorter); the supply riser
    re-reads at 142 cfm."""
    from typehaus.checks.mep.erv_static import _delivered, _duct_drop

    ctx = check_context(model=catlin_model_ro)
    ducts = {d.tag: d for d in catlin_model_ro.ducts}
    for tag, elbows, drop in (("DU-M-ERV-EXH-NECK", 2, 0.0202898),  # §10.30: 91 cfm
                              ("DU-M-ERV-EXH-TRUNK", 2, 0.0142556),  # §10.35: 81 cfm
                              ("DU-M-ERV-EXH-FEED", 3, 0.0091562)):
        assert _duct_drop(ctx, ducts[tag], elbows).drop_in_wg == pytest.approx(drop, abs=2e-6)
    assert ducts["DU-M-ERV-EXH-NECK"].length_m / 0.0254 == pytest.approx(76.775, abs=1e-3)
    assert _delivered(_BROAN_CURVE, 0.546211) == pytest.approx(200.0758, abs=1e-3)
    assert _delivered(_BROAN_CURVE, 0.602426) == pytest.approx(198.9030, abs=1e-3)
    assert _delivered(_BROAN_CURVE, 0.579007) == pytest.approx(199.4199, abs=1e-3)
    assert _delivered(_BROAN_CURVE, 0.566926) == pytest.approx(199.6615, abs=1e-3)


def test_the_bath_replan_legs_are_the_notes(catlin_model_ro) -> None:
    """Note §10.32: GYM over the bath ceiling, SAUNA-SUP to the heater, BATH to its ceiling
    valve; and §10.35's legs off the stock tees, each with its in-line damper (C 0.34)."""
    from typehaus.checks.mep.erv_static import _duct_drop

    ctx = check_context(model=catlin_model_ro)
    ducts = {d.tag: d for d in catlin_model_ro.ducts}
    for tag, elbows, length, drop in (("DU-B-ERV-R-GYM", 7, 295.343, 0.064648),
                                      ("DU-B-ERV-R-PLAY", 8, 233.605, 0.012843),
                                      ("DU-B-ERV-RET-TRUNK", 4, 79.806, 0.079150),
                                      ("DU-B-ERV-SUP-TRUNK", 2, 59.019, 0.047194),
                                      ("DU-M-ERV-R-BED", 4, 396.247, 0.037745),
                                      ("DU-B-ERV-R-SAUNA-SUP", 5, 155.875, 0.022432),
                                      ("DU-B-ERV-R-BATH", 7, 269.048, 0.012539)):
        assert ducts[tag].length_m / 0.0254 == pytest.approx(length, abs=1e-3), tag
        assert _duct_drop(ctx, ducts[tag], elbows).drop_in_wg == pytest.approx(
            drop, abs=5e-6), tag


def test_sauna_radials_route_through_clear_stud_bays_without_plate_or_duct_conflicts(
        catlin_model_ro, catlin_model_report) -> None:
    """Both sauna branches stay in the authored wall bays and clear the former header cut."""
    from typehaus.takeoff.runs import run_schedule

    sauna_wall = next(element for element in catlin_model_ro.plan.all_elements()
                      if getattr(element, "tag", None) == "W-B-SA-W")
    assert sauna_wall.assembly == "SAUNA_2X6"

    schedule = {row["tag"]: row for row in run_schedule(catlin_model_ro)}
    exhaust = schedule["DU-B-ERV-R-SAUNA-EXH"]
    # 44.33 since the 2026-10-31 move to x=1'-7" (note §10.7); 43.86 since its collar
    # step became a 30° ramp (2026-11-01); 43.69 without its 2" register-end jog (note §10.9);
    # 43.16 off the box's new collar at x=5'-10", y=26'-10 1/2" on a 45° ramp (note §10.22);
    # 39.44 off the moved box's west end, over the drain (note §10.31);
    # 40.59 off the cross tee (note §10.35).
    assert exhaust["developed_ft"] == pytest.approx(40.59)
    assert exhaust["elbows"] == 6  # the jog took one off

    routed_stud_passes = [finding for finding in catlin_model_report.findings
                          if finding.check_id == "mep.run_through_stud"
                          and finding.element_tags == ("DU-B-ERV-R-SAUNA-EXH", "W-B-SA-W")
                          and finding.result is Result.PASS]
    assert routed_stud_passes
    assert "fits the 5.50\" stud plane" in routed_stud_passes[0].message

    routed_tags = {"DU-B-ERV-R-SAUNA-SUP", "DU-B-ERV-R-SAUNA-EXH"}
    geometry_checks = {"mep.run_through_stud", "mep.run_through_plate", "mep.run_interference"}
    blockers = [finding for finding in catlin_model_report.findings
                if finding.check_id in geometry_checks
                and routed_tags.intersection(finding.element_tags)
                and finding.result in {Result.FAIL, Result.UNKNOWN}]
    assert not blockers, [finding.message for finding in blockers]


def test_the_shortfall_against_the_design_rate_is_unknown_and_never_a_fail(
        catlin_model_ro) -> None:
    """``ventilation_cfm`` is 210, which is the curve's value at 0.2 in. w.g. — a design
    intent no real duct system reaches. Whether 203 is ENOUGH is MN 1322 R403.5's question,
    graded by ``code.N1103_6_whole_house_ventilation`` against 205."""
    finding = _machine_finding(catlin_model_ro)
    assert finding.result is Result.UNKNOWN
    assert "210 cfm design rate" in finding.message


def test_every_branch_clears_the_products_own_flow_limit(catlin_model_ro) -> None:
    """20 round radials all inside ``DUCT-T-GALV-4``'s 50 cfm — a 600 fpm QUIET limit for a
    branch running continuously beside a bed, not the pipe's capacity. The highest is
    ``DU-B-ERV-R-GYM`` at 48 cfm (2026-11-20), which carries the sauna supply.

    ``DU-M-ERV-R-RET3`` is graded since 2026-11-11: a 4" branch off a 4" never hopped the old
    size rule. ``DU-M-ERV-R-PLANT`` is a rectangular wall stack and has no ``max_cfm``.

    The level-2 takeoffs are here because ``radial_landings`` follows one hop through
    the trunk; ten runs left this budget silently until it did. The trunk itself is flat
    sheet metal since 2026-11-08, and a rectangular row publishes no ``max_cfm`` to grade
    it against (its friction is still in the path)."""
    rows = [f for f in _findings(catlin_model_ro) if " carries " in f.message]
    assert len(rows) == 20
    assert all(f.result is Result.PASS for f in rows)
    for tag in ("DU-M-ERV-R-RET3", "DU-B-ERV-R-SAUNA-SUP", "DU-M-ERV-R-BATH1",
                "DU-M-ERV-R-KITCH"):
        assert any(f.message.startswith(f"{tag} carries ") for f in rows), tag


def test_the_system_1_trunks_are_not_pulled_into_the_ventilators_budget(
        catlin_model_ro) -> None:
    """Catlin's ducted heat pump shares ``EQ-S-ERV-MIX`` with this machine and its trunks are
    fabricated rectangular sheet metal — not a typed round product, with no roughness anybody
    read. Grading them here would report a gap in a system this check has no business
    grading. A run that DOES state a material and matches no product row stays in."""
    messages = " ".join(f.message for f in _findings(catlin_model_ro))
    for tag in ("DU-S-HP-SUP", "DU-S-HP-RET", "DU-S-HP-SOUTH", "DU-S-HP-SUITE",
                "DU-S-HP-STUDY2-S"):
        assert tag not in messages


@pytest.mark.slow
def test_an_unauthored_duct_product_is_named_by_its_pair_not_defaulted(
        catlin_plan) -> None:
    """A run whose (material, nominal diameter) pair names no ``DuctProductType`` is UNKNOWN
    by that pair. A plausible drop computed from an invented roughness is worse than none,
    because nobody can tell it was invented."""
    stripped = catlin_plan.library.model_copy(update={"duct_product_types": ()})
    plan = catlin_plan.model_copy(update={"library": stripped})
    findings = erv_static_budget(check_context(plan=plan))
    gaps = [f for f in findings if "no DuctProductType for" in f.message]
    assert gaps, "with the catalog emptied every run must report its pair"
    assert all(f.result is Result.UNKNOWN for f in gaps)
    assert any("galvanized, 4.0\"" in f.message for f in gaps)


@pytest.mark.slow
def test_a_plan_with_no_ventilator_earns_not_applicable(catlin_plan) -> None:
    """N/A is earned from positive evidence of absence — every canvas object inspected and
    none a balanced ventilator — never returned as an empty list."""
    from typehaus.model.enums import EquipmentKind

    elements = [e for e in catlin_plan.all_elements()
                if getattr(e, "kind", None) is EquipmentKind.ERV]
    assert elements, "catlin must have an ERV for this test to mean anything"
    findings = erv_static_budget(check_context(model=_without(catlin_plan, elements)))
    assert [f.result for f in findings] == [Result.NOT_APPLICABLE]


def _without(plan, drop):
    """``plan`` with the named elements removed from every storey."""
    from typehaus.resolve import resolve

    dropped = {e.uid for e in drop}
    elements = {tag: tuple(e for e in group if e.uid not in dropped)
                for tag, group in plan.elements.items()}
    model, _findings = resolve(plan.model_copy(update={"elements": elements}))
    return model
