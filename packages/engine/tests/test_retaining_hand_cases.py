"""The retaining terms Catlin's court does not use, against hand cases.

Oracle: ``houses/catlin/notes/sunken_garden_retaining_screening.md`` §4A.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _yard_wall import yard_context

from typehaus.engineering import EngineeringResults
from typehaus.engineering.item import Status
from typehaus.engineering.retaining_basis import _Geometry, analyse
from typehaus.engineering.retaining_states import footing_states
from typehaus.engineering.retaining_system_body import Body, Prism
from typehaus.engineering.soil import contact_width_ft, presumptive
from typehaus.model import (
    BarSpec,
    Post,
    ReinforcementSpec,
    Slab,
    SpotElevation,
    ft,
    inch,
    pt,
)

#: #5 at 8" top and bottom, so the footing strip is not what the sliding cases turn on.
MAT = {"reinforcement": ReinforcementSpec(bars=tuple(
    BarSpec(role=role, bar=5, spacing=inch(8)) for role in ("bottom-x", "top-x")))}


def _wall(stem_ft: float, footing_ft: float, depth_ft: float, **fields) -> _Geometry:
    each_side = (footing_ft - 8 / 12) / 2
    return _Geometry(**{
        "tag": "W", "stem_thickness_ft": 8 / 12, "stem_height_ft": stem_ft,
        "footing_width_ft": footing_ft, "footing_depth_ft": depth_ft, "toe_ft": each_side,
        "heel_ft": each_side, "retained_height_ft": stem_ft + depth_ft, **fields})


def _record(*extra, **fields):
    ctx, _ = yard_context(*extra, **fields)
    return EngineeringResults(ctx)["retaining_wall/W-RW"]


def _state(record, name):
    return next(s for s in record.limit_states if s.name == name)


@pytest.mark.parametrize(("geometry", "resistance", "fs"), [
    (_wall(5.0, 10.0, 1.0), 1300.0, 1.605),       # case A: 130 psf x 10'
    (_wall(2.0, 4.0, 8 / 12), 483.3, 3.02),       # case B: half of 966.7 plf
])
def test_silt_slides_on_cohesion_up_to_half_the_dead_load(geometry, resistance, fs) -> None:
    case = analyse(geometry, presumptive("ML"), soil_pcf=110.0)
    assert case.resistance_plf == pytest.approx(resistance, abs=0.1)
    assert case.fs_sliding == pytest.approx(fs, abs=0.005)


def test_only_the_footing_still_in_contact_has_cohesion() -> None:
    assert contact_width_ft(6.0, 1.0) == 6.0
    assert contact_width_ft(6.0, -1.5) == pytest.approx(4.5)
    assert contact_width_ft(6.0, 3.5) == 0.0


@pytest.mark.parametrize(("area_sf", "resistance"), [(500.0, 50_000.0), (300.0, 39_000.0)])
def test_a_whole_body_on_clay_slides_on_the_same_rule(area_sf, resistance) -> None:
    prism = Prism("soil", area_sf, 0.0, 100_000.0 / area_sf / 100.0, 100.0)
    body = Body("deep plane", 0.0, 0.0, (prism,), (), 110.0,
                cohesion_psf=130.0, contact_sf=area_sf)
    assert body.resistance() == pytest.approx(resistance)


def test_a_yard_wall_on_silt_can_pass_sliding() -> None:
    """Case A through the register: FS 0.00 until 2026-12-25, whatever the footing."""
    record = _record(soil_class="ML", width=ft(10), bottom_elevation=ft(-5), footing=MAT)
    assert record.status is Status.OK, record.summary
    assert _state(record, "sliding").capacity == pytest.approx(1.605, abs=0.005)
    assert record.value("cohesion") == 130.0
    sand = _record(soil_class="GM", width=ft(10), bottom_elevation=ft(-5), footing=MAT)
    assert "cohesion" not in {q.name for q in sand.inputs}


def test_only_the_retained_soil_stands_on_the_heel() -> None:
    """§4A.2: a stem 1' taller than its soil adds concrete, not soil."""
    case = analyse(_wall(6.0, 10.0, 1.0, retained_height_ft=6.0), presumptive("ML"),
                   soil_pcf=110.0)
    assert case.terms["heel"] == pytest.approx(2566.7, abs=0.1)


def _spot(y: float, z: float, kind: str = "grade") -> dict:
    return {"grade": ft(0), "spot_elevations": (
        SpotElevation(position=pt(ft(40), ft(y)), elevation=ft(z), kind=kind),)}


def _floor(y0: float, y1: float, top: float, uid="SLB0000001", tag="SL-YARD") -> Slab:
    ring = tuple(pt(ft(x), ft(y)) for x, y in ((28, y0), (52, y0), (52, y1), (28, y1)))
    return Slab(uid=uid, tag=tag, outline=ring, thickness=inch(4),
                top_elevation=ft(top), assembly="RW")


@pytest.mark.parametrize(("site", "floors", "cover"), [
    (_spot(-6, -4), (), 2.0),                           # the ground in front of the toe
    ({"grade": ft(0)}, (), 0.0),                        # one level for both sides: no reading
    (_spot(6, -2), (), 0.0),                            # the retained side
    (_spot(-20, -4), (), 0.0),                          # too far to be the ground over the toe
    (_spot(-6, -4, "structure"), (), 0.0),
    (_spot(-6, -4), (_floor(-10, -4, -5),), 1.0),       # dug beside the toe
    (_spot(-6, -4), (_floor(-10, 0, -5),), 2 / 3),      # a floor over it: soil to its underside
])
def test_the_soil_over_the_toe_is_what_the_model_shows(site, floors, cover) -> None:
    """§4A.3. The wall's base is at -6', its toe reaches 2' south of the axis."""
    record = _record(*floors, retained_side="north", site=site)
    assert record.value("toe_embedment") == pytest.approx(cover, abs=0.005)


@pytest.mark.parametrize(("site", "extra", "cover"), [
    ({"grade": ft(0)}, (), 2 / 3),                      # a slab on grade is the ground
    (_spot(-20, -25), (), 0.0),                         # the ground falls away under it
    ({"grade": ft(0)}, (Post(uid="PST0000009", tag="PT-9", position=pt(ft(40), ft(-8)),
                             size="6x6", supported_by="FT-RW", height=inch(8)),), 0.0),   # a post
    ({"grade": ft(0)}, (_floor(-10, 0, -5.6, uid="SLB0000002", tag="SL-LOW"),), 1 / 15),
])
def test_a_landing_that_hangs_over_the_toe_buries_nothing(site, extra, cover) -> None:
    """§4A.3: a slab topping out at -5'-0", 4" thick, over the toe of the wall based at -6'."""
    record = _record(_floor(-10, 0, -5), *extra, retained_side="north", site=site)
    assert record.value("toe_embedment") == pytest.approx(cover, abs=0.005)


def test_passive_on_the_toe_adds_to_the_base_friction() -> None:
    """§4A.3: 529 plf of friction and 300 plf of passive on 720 plf."""
    record = _record(retained_side="north", site=_spot(-6, -4))
    sliding = _state(record, "sliding")
    assert sliding.capacity == pytest.approx(829.2 / 720.0, abs=0.002)
    assert {s.symbol: s.value for s in sliding.working}["P_p"] == pytest.approx(300.0)
    assert any("must stay" in note for note in record.notes)


def test_a_long_heel_is_graded_in_shear() -> None:
    """§4A.4: 9,840 lb/ft on 5,258 of plain concrete, which no row read before 2026-12-25."""
    geometry = _wall(9.0, 7.0, 1.0, stem_thickness_ft=1.0, toe_ft=1.0, heel_ft=5.0)
    case = analyse(geometry, presumptive("GM"), soil_pcf=120.0)
    heel = next(s for s in footing_states(geometry, case) if s.name == "heel one-way shear")
    assert heel.demand == pytest.approx(9840.0)
    assert heel.capacity == pytest.approx(5258.0, abs=1.0)
    assert not heel.ok


def _column(monkeypatch, *at_ft: float):
    """Case A's wall with a 12" cast column at each ``at_ft`` along its 20' run."""
    from typehaus.engineering import pier_basis

    posts = [Post(uid=f"PST000000{i}", tag=f"PT-{i}", position=pt(ft(30 + x), ft(0)),
                  size="12 round", supported_by="W-RW", assembly="RW", height=ft(9))
             for i, x in enumerate(at_ft)]
    ctx, _ = yard_context(*posts, soil_class="ML", width=ft(10), bottom_elevation=ft(-5),
                          footing=MAT)
    monkeypatch.setattr(pier_basis, "cast_piers", lambda _ctx: [SimpleNamespace(
        tag=p.tag, diameter_in=12.0, height_in=108.0, dead_unplanted_lb=6000.0,
        service_lb=14_000.0, wind_base_moment_lb_ft=10_000.0, guard_base_moment_lb_ft=2000.0,
        wind_head_shear_lb=1000.0, wind_shaft_shear_lb=0.0, base_shear=None, wind_shears=(),
        deck_live_effective_lb=0.0) for p in posts])
    return ctx


def test_a_column_on_the_wall_brings_its_shear_and_its_live_load(monkeypatch) -> None:
    """§4A.5."""
    record = EngineeringResults(_column(monkeypatch, 10.0))["retaining_wall/W-RW"]
    assert _state(record, "sliding").capacity == pytest.approx(1300 / 860, abs=0.005)
    assert _state(record, "overturning").capacity == pytest.approx(12.88, abs=0.02)
    assert _state(record, "bearing").demand == pytest.approx(261.2, abs=0.5)
    assert _state(record, "stem flexure").demand == pytest.approx(3772.7, abs=1.0)


@pytest.mark.parametrize(("at_ft", "spread"), [
    ((10.0,), 11.0), ((18.0,), 7.5), ((8.0, 12.0), 15.0), ((3.0, 17.0), 17.0)])
def test_a_column_bends_only_the_stem_under_its_spread(monkeypatch, at_ft, spread) -> None:
    record = EngineeringResults(_column(monkeypatch, *at_ft))["retaining_wall/W-RW"]
    assert _state(record, "stem flexure").demand == pytest.approx(
        1500.0 + 25_000.0 * len(at_ft) / spread, abs=1.0)


def test_a_plastic_silt_or_clay_bears_but_is_no_backfill() -> None:
    """IBC Table 1806.2 puts MH and CH in class 5; Table 1610.1 gives them no pressure."""
    for group in ("MH", "CH"):
        assert presumptive(group) is None
        ground = presumptive(group, retained=False)
        assert (ground.allowable_bearing_psf, ground.cohesion_psf) == (1500.0, 130.0)
        assert ground.at_rest_efp_psf_per_ft != ground.at_rest_efp_psf_per_ft  # NaN


def test_a_retaining_wall_on_plastic_clay_asks_for_its_backfill() -> None:
    (said,) = [m for m in _record(soil_class="CH").missing if "Table 1610.1" in m]
    assert "CH unsuitable as backfill" in said and "Site.backfill_class" in said
    assert "a declared soil class (Site/profile soil_class)" in _record(soil_class=None).missing


def test_a_stated_backfill_pushes_and_the_sites_clay_still_bears() -> None:
    """Sand behind the wall on a CH site: Table 1610.1's SW row, 30 active and 60 at rest, on
    Table 1806.2's class 5. The statement joins the fingerprint, by group: GW and SW have the
    same row and are not the same fill."""
    from typehaus.engineering.fingerprint import fingerprint

    sand, gravel, silt = (_record(soil_class="CH", site={"backfill_class": fill})
                          for fill in ("SW", "GW", "ML"))
    given = {q.name: q.value for q in sand.inputs}
    assert not sand.missing and given["active_efp"] == 30.0
    assert given["cohesion"] == 130.0 and given["backfill_SW"] == 1.0
    assert {q.name: q.value for q in silt.inputs}["active_efp"] == 45.0
    assert sand.ratio == gravel.ratio and fingerprint(sand) != fingerprint(gravel)
    assert any("Retained soil: SW" in note for note in sand.notes)


def test_a_wall_is_graded_at_the_lowest_station_standing_in_its_strip() -> None:
    from shapely.geometry import box

    from typehaus.resolve.site_earth import strip_grade_elevation_m

    stations = tuple(SpotElevation(position=pt(ft(x), ft(0)), elevation=ft(z), kind="grade")
                     for x, z in ((2, -1), (8, -3), (30, -6)))
    model = SimpleNamespace(plan=SimpleNamespace(project=SimpleNamespace(
        site=SimpleNamespace(grade=ft(0), spot_elevations=stations))))
    low, source = strip_grade_elevation_m(model, box(0, -0.3, 3.0, 0.3), [])
    assert low == pytest.approx(ft(-3).meters) and "8.0'" in source
