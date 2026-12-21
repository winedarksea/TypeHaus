"""Burner vent and combustion-air pipes (decision #179).

Oracles: Goodman IOG-2029A Table 4 (p.14) as read into ``library/hvac_gas.py``, and the
starter's hand-worked pipes in ``houses/starter/notes/starter_basis.md`` section 16.
"""

from __future__ import annotations

from types import SimpleNamespace as NS

import pytest

from typehaus.checks.mep import appliance_vents as av
from typehaus.findings import Result
from typehaus.library.hvac_gas import GOODMAN_GM9S96_40, GOODMAN_GM9S96_60, RHEEM_XG40T06PV40UO
from typehaus.model.enums import EquipmentKind
from typehaus.resolve.appliance_vents import (
    ResolvedApplianceVent,
    _legs,
    equivalent_elbows,
    support_count,
)

_FT, _IN = 0.3048, 0.0254


def _vent(system="flue", **over) -> ResolvedApplianceVent:
    base = dict(
        appliance_tag="EQ-F", system=system, runs=(f"PR-{system}",), loose_runs=(),
        materials=("pvc",), diameter_m=2 * _IN, developed_m=20 * _FT,
        points=((0, 0, 0), (0, 0, 1), (3, 0, 1.02)), elbows_90=5, elbows_45=2,
        min_slope_in_per_ft=0.3, low_points=(), outdoor_m=0.0, outdoor_lagging_m=(),
        outdoor_points=(), radius_m=1.1875 * _IN, port_offset_m=0.0, port_exact=True,
        terminal_tag=f"VT-{system}", terminal_offset_m=0.0, level_legs_m=(3.0,),
        shared_with=())
    base.update(over)
    return ResolvedApplianceVent(**base)


def _ctx(kind_type, vents, runs=None):
    furnace = NS(element_kind="Equipment", tag="EQ-F", uid="EQ-F", type_ref=kind_type.tag,
                 kind=EquipmentKind.FURNACE) if kind_type is not None else None
    elements = [furnace] if furnace is not None else []
    if runs is None:
        runs = [NS(system=v.system, tag=v.runs[0]) for v in vents]
    plan = NS(all_elements=lambda: elements,
              library=NS(equipment_types=(kind_type,) if kind_type is not None else ()))
    return NS(plan=plan, model=NS(appliance_vents=list(vents), pipe_runs=runs))


def _results(findings):
    return {f.result for f in findings}, " | ".join(f.message for f in findings)


def test_table_4_rows_read_by_size_and_elbow_count() -> None:
    for kind, two, three in (
            (GOODMAN_GM9S96_40, (75, 70, 65, 60, 55, 50, 45, 40),
             (114, 107, 100, 93, 86, 79, 72, 65)),
            (GOODMAN_GM9S96_60, (45, 40, 35, 30, 25, 20, 15, 10),
             (168, 161, 154, 147, 140, 133, 126, 119))):
        piping = kind.vent_piping
        for size, row in ((2, two), (3, three)):
            got = piping.length_row(size * _IN).max_by_elbows
            assert tuple(round(v.meters / _FT, 3) for v in got) == row, (kind.tag, size)
        assert piping.length_row(4 * _IN) is None


def test_two_45s_count_as_one_90_only_where_the_manual_says() -> None:
    vent = _vent(elbows_90=5, elbows_45=3)
    assert equivalent_elbows(vent, True) == 7  # two 45s = one 90; the odd one rounds up
    assert equivalent_elbows(vent, None) == 8
    # 20 ft at 7 elbows on the 60k's 2" row (15 ft) fails; the 40k's (45 ft) passes.
    long = _vent(elbows_90=6, elbows_45=2)
    assert Result.FAIL in _results(av._length_one(long, GOODMAN_GM9S96_60.vent_piping))[0]
    assert _results(av._length_one(long, GOODMAN_GM9S96_40.vent_piping))[0] == {Result.PASS}


def test_a_back_sloped_flue_fails_and_a_trap_is_a_low_point() -> None:
    # 10 ft level leg dropping 1" toward the terminal.
    slope, legs, low = _legs([(0, 0, 0), (0, 0, 1.0), (10 * _FT, 0, 1.0 - _IN)])
    assert slope == pytest.approx(-0.1) and legs == [pytest.approx(10 * _FT)] and not low
    ctx = _ctx(GOODMAN_GM9S96_40, [_vent(min_slope_in_per_ft=slope)])
    results, text = _results(av.appliance_vent_slope(ctx))
    assert results == {Result.FAIL} and "-0.10\"/ft" in text, text
    # Down and back up: the dip holds water whatever the legs' slope.
    *_, low = _legs([(0, 0, 0), (1, 0, 0.5), (2, 0, 0.3), (3, 0, 0.6)])
    assert low == [(2, 0, 0.3)]


def test_a_direct_vent_furnace_with_no_intake_fails_reach() -> None:
    ctx = _ctx(GOODMAN_GM9S96_40, [_vent()])
    results, text = _results(av.appliance_vent_reach(ctx))
    assert Result.FAIL in results and "no combustion-air pipe" in text, text
    both = _ctx(GOODMAN_GM9S96_40, [_vent(), _vent("combustion_air")])
    assert _results(av.appliance_vent_reach(both))[0] == {Result.PASS}


def test_a_shared_flue_is_a_common_vent() -> None:
    ctx = _ctx(GOODMAN_GM9S96_40, [_vent(shared_with=("EQ-WH",)),
                                   _vent("combustion_air")])
    results, text = _results(av.appliance_vent_reach(ctx))
    assert Result.FAIL in results and "Never common vent" in text, text


def test_rheem_reads_equivalent_length() -> None:
    piping = RHEEM_XG40T06PV40UO.vent_piping
    row = piping.length_row(2 * _IN)
    assert row.max_by_elbows == () or not row.max_by_elbows
    # 40 ft + 4 elbows x 5 ft = 60 ft, over the 2" 55 ft; 30 ft + 20 = 50 ft passes.
    over = _vent(developed_m=40 * _FT, elbows_90=4, elbows_45=0)
    results, text = _results(av._length_one(over, piping))
    assert results == {Result.FAIL} and "60.0 ft" in text, text
    ok = _vent(developed_m=30 * _FT, elbows_90=4, elbows_45=0)
    assert _results(av._length_one(ok, piping))[0] == {Result.PASS}
    # Its slope and materials are unread: UNKNOWN, never a pass.
    ctx = NS(plan=NS(all_elements=lambda: [NS(element_kind="Equipment", tag="EQ-F",
                                              type_ref=RHEEM_XG40T06PV40UO.tag)],
                     library=NS(equipment_types=(RHEEM_XG40T06PV40UO,))),
             model=NS(appliance_vents=[_vent()], pipe_runs=[NS(system="flue")]))
    assert _results(av.appliance_vent_slope(ctx))[0] == {Result.UNKNOWN}
    assert _results(av.appliance_vent_material(ctx))[0] == {Result.UNKNOWN}


def test_an_all_electric_house_is_not_applicable() -> None:
    ctx = _ctx(None, [], runs=[NS(system="sanitary")])
    for rule in (av.appliance_vent_reach, av.appliance_vent_length, av.appliance_vent_slope,
                 av.appliance_vent_material):
        assert _results(rule(ctx))[0] == {Result.NOT_APPLICABLE}, rule.__name__


#: starter_basis.md section 19: (developed ft, 90s, 45s, equivalent, limit ft, supports,
#: outdoor ft).
STARTER = {
    "flue": (20.08, 5, 2, 6, 50, 3, 3.47),
    "combustion_air": (20.03, 6, 2, 7, 45, 4, 2.97),
}


def test_starter_pipes_match_the_hand_note(starter_dir) -> None:
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    model, _ = resolve(load_plan(starter_dir).plan)
    vents = {v.system: v for v in model.appliance_vents}
    assert set(vents) == set(STARTER)
    piping = GOODMAN_GM9S96_40.vent_piping
    for system, (dev, n90, n45, equiv, limit, hangers, outdoor) in STARTER.items():
        vent = vents[system]
        assert vent.appliance_tag == "EQ-B-FURNACE" and vent.port_exact
        assert vent.port_offset_m < 0.01 and vent.terminal_offset_m < 0.01
        assert vent.developed_m / _FT == pytest.approx(dev, abs=0.02), system
        assert (vent.elbows_90, vent.elbows_45) == (n90, n45), system
        assert equivalent_elbows(vent, piping.pair_of_45s_is_one_90) == equiv
        row = piping.length_row(vent.diameter_m)
        assert row.max_by_elbows[equiv - 1].meters / _FT == pytest.approx(limit)
        assert support_count(vent, piping.support_spacing.meters) == hangers, system
        assert vent.outdoor_m / _FT == pytest.approx(outdoor, abs=0.02), system
        assert not vent.low_points and not vent.shared_with
    flue = vents["flue"]
    assert flue.min_slope_in_per_ft == pytest.approx(0.2508, abs=5e-4)
    assert flue.runs == ("PR-B-FURN-FLUE", "PR-B-FURN-FLUE-OUT")
    assert not flue.outdoor_lagging_m  # the outdoor leg carries its 1/2" foam
