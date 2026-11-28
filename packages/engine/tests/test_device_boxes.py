"""Device boxes, derived NM sleeves and raceway parts (decision #93).

Box mounting off the host face, the NEC 314.16(B) fill oracle
(``houses/catlin/notes/basement_surface_wiring.md`` §Box fill), the drop's geometry and
its skip rule, and the strap/coupling/conductor counts on known runs.
"""

from __future__ import annotations

import pytest

from typehaus.checks.mep.electrical_boxes import required_volume_in3
from typehaus.model.circuit_neutral import neutral_by_circuit
from typehaus.quantities import M_PER_IN
from typehaus.resolve.conduit_fittings import conduit_parts, couplings_for, straps_for
from typehaus.resolve.pipe_sections import raceway_outside_diameter_m
from typehaus.takeoff.raceways import _named_rows, conductor_takeoff


def _box(model, tag):
    return next(box for box in model.device_boxes if box.device_tag == tag)


def test_mounting_follows_the_host_face(catlin_model_ro):
    gym = _box(catlin_model_ro, "ED-B-GYM-RC5")  # bare basement concrete
    assert (gym.mounting, gym.box_product) == ("surface", "PROD-RACO-232")
    assert gym.projection_m == pytest.approx((2.125 + 0.5) * M_PER_IN)
    stat = _box(catlin_model_ro, "ED-M-BATH2-FH-STAT")  # stud wall a floor-heat lead reaches
    assert stat.mounting == "flush_raceway" and stat.depth_m <= stat.cavity_m
    quad = _box(catlin_model_ro, "ED-B-WORKSHOP-RC2")
    assert (quad.mounting, quad.gangs, quad.cover_product) == ("surface", 2, "PROD-RACO-809C")
    # The device stands on the cover face, and its footprint carries the box to the wall.
    device = next(o for o in catlin_model_ro.canvas_objects if o.tag == "ED-B-GYM-RC5")
    reach = [(x - gym.face_point[0]) * gym.normal[0] + (y - gym.face_point[1]) * gym.normal[1]
             for x, y in device.footprint]
    assert min(reach) == pytest.approx(0.0, abs=1e-6)


def test_pocket_box_sits_on_the_recess_back_and_takes_no_drop(catlin_model_ro):
    fire = _box(catlin_model_ro, "ED-M-FIRE-RC")  # recessed 6" into AO-M-FIRE-NICHE
    assert (fire.mounting, fire.host_layer) == ("surface", "AO-M-FIRE-NICHE")
    back = [(x - fire.face_point[0]) * fire.normal[0] + (y - fire.face_point[1]) * fire.normal[1]
            for x, y in fire.footprint]
    assert (min(back), max(back)) == pytest.approx((0.0, 2.125 * M_PER_IN))
    assert "ED-M-FIRE-RC-DROP" not in {run.tag for run in catlin_model_ro.conduits}


def test_box_fill_oracle():
    # RC2 quad, surface 2-gang, through-fed 12 AWG: 2x2 + 2x2 + 1 = 9 x 2.25 = 20.25 in3.
    assert required_volume_in3(12, 1, False, 2) == pytest.approx(20.25)
    # A 15 A switch in a flush 1-gang, through-fed 14 AWG: 2x2 + 2 + 1 = 7 x 2.0 = 14.0 in3.
    assert required_volume_in3(14, 1, False, 1) == pytest.approx(14.0)
    # RC1, 2-pole with neutral, end-fed: 3 + 2x2 + 1 = 8 x 2.25 = 18.0 in3.
    assert required_volume_in3(12, 2, True, 2, cables=1) == pytest.approx(18.0)


def test_drop_rises_on_the_face_and_skips_authored_feeds(catlin_model_ro):
    runs = {run.tag: run for run in catlin_model_ro.conduits}
    box = _box(catlin_model_ro, "ED-B-GYM-RC5")
    drop = runs["ED-B-GYM-RC5-DROP"]
    half_od = raceway_outside_diameter_m(drop.trade_size_m, "emt") / 2
    (x0, y0), (x1, y1) = drop.path
    assert (x0, y0) == pytest.approx((x1, y1))
    assert (x0 - box.face_point[0]) * box.normal[0] + (y0 - box.face_point[1]) * box.normal[1] \
        == pytest.approx(half_od)
    assert drop.z_m[0] == pytest.approx(box.z1_m) and drop.z_m[1] > drop.z_m[0]
    assert drop.derived == "nm_sleeve" and drop.material == "emt"
    # An authored ConduitRun reaches these, so no sleeve is derived.
    assert "ED-B-WORKSHOP-RC1-DROP" not in runs and "ED-B-PLAY-N-RC1-DROP" not in runs


def test_strap_and_coupling_counts():
    # One strap reaches both ends of a run up to 6 ft (358.30(A)).
    assert [straps_for(ft, "emt") for ft in (2, 6, 7, 16, 17)] == [1, 1, 2, 2, 3]
    assert straps_for(10, "ent") == 3  # 3 ft spacing
    assert [couplings_for(ft, "emt") for ft in (9, 10, 25)] == [0, 0, 2]
    assert couplings_for(40, "ent") == 0  # a coil


def test_parts_and_conductors_on_known_runs(catlin_model_ro):
    parts = {(p.run_tag, p.kind): p.count for p in conduit_parts(catlin_model_ro)}
    assert parts[("ED-B-GYM-RC5-DROP", "offset_connector")] == 1
    assert parts[("ED-B-GYM-RC5-DROP", "bushing")] == 1
    assert parts[("CD-B-WORKSHOP", "connector")] == 2
    assert parts[("CD-B-PLAY-SPARE", "pull_box")] == 2
    assert parts[("FH-M-BATH2-SENSOR", "end_cap")] == 1
    # Two runs meeting in a named box are two raceways, not one chained through a coupling.
    assert parts[("CD-B-PLAY-SPARE", "connector")] == 6  # 3 sections, 2 ends each
    # Trunk -> bench box -> RC1 is one pull of CKT-WORKSHOP-240: one 10 ft make-up, not two.
    runs = {r.tag: r for r in catlin_model_ro.conduits}
    pull_ft = (runs["CD-B-WORKSHOP"].length_m + runs["CD-B-WORKSHOP-RC1"].length_m) / 0.3048
    named = _named_rows(catlin_model_ro, [runs["CD-B-WORKSHOP"], runs["CD-B-WORKSHOP-RC1"]],
                        neutral_by_circuit(catlin_model_ro.plan))
    assert named[0]["length_ft"] == pytest.approx((pull_ft + 10.0) * 4, abs=0.1)
    two_pole = next(row for row in conductor_takeoff(catlin_model_ro) if row["poles"] == 2)
    assert "CD-B-WORKSHOP:CKT-WORKSHOP-240" in two_pole["tags"]


def test_a_raceway_fed_box_takes_the_bracketed_twin_and_bills_no_labour(catlin_model_ro):
    """RACO 232 on concrete; its TS-bracket twin RACO 235 in a cavity, labour 0 (#149)."""
    from pathlib import Path

    from typehaus.cli.price_file import load_prices
    from typehaus.cli.prices import rate_for
    from typehaus.takeoff.device_boxes import device_box_takeoff

    prices = load_prices(Path(__file__).parents[3] / "houses" / "catlin")
    rows = {(r["product"], r["mounting"]): r for r in device_box_takeoff(catlin_model_ro)}
    surface = rate_for(prices, "electrical_boxes", "PROD-RACO-232", "surface")
    raceway = rate_for(prices, "electrical_boxes", "PROD-RACO-235", "flush_raceway")
    assert rows["PROD-RACO-235", "flush_raceway"]["count"] == 4
    assert surface[0] == "PROD-RACO-232" and surface[1].labour.high > 0
    assert raceway[1].labour.high == 0


def test_use_rows_luminaire_and_recessed(catlin_model_ro):
    """A light takes the luminaire row; a type's box_use picks its own (C6-E10, C5-E2)."""
    sconce = _box(catlin_model_ro, "ED-B-PLAY-N-SCONCE1")  # WAC Roland, 4 1/2" sq canopy
    assert (sconce.box_product, sconce.cover_product) == ("PROD-RACO-192", "PROD-RACO-753")
    assert sconce.projection_m == pytest.approx((1.563 + 0.0625) * M_PER_IN)
    fridge = _box(catlin_model_ro, "ED-M-LIVING-KRF1")
    assert (fridge.mounting, fridge.box_product) == ("flush", "PROD-ARLINGTON-DVFR1W")
    assert _box(catlin_model_ro, "ED-B-GYM-RC5").box_product == "PROD-RACO-232"
    # M3-107: a flat 2x4 behind each IN BOX, butting the bay's studs (16" o.c. 2x6 wall).
    wall = catlin_model_ro.wall(fridge.wall_tag)
    block = next(m for m in wall.members if m.child_key == fridge.block_key)
    assert (block.category, block.profile) == ("blocking", "2x4")
    assert block.length_m == pytest.approx(14.5 * M_PER_IN)
    back = [(x - fridge.face_point[0]) * fridge.normal[0] + (y - fridge.face_point[1])
            * fridge.normal[1] for x, y in (block.p0, block.p1)]
    assert back == pytest.approx([-(3.875 + 0.75) * M_PER_IN] * 2)


def test_a_nail_on_bank_seats_against_a_stud_face_as_one(catlin_model_ro):
    """#149: a nail-on box sits its ear's thickness off a stud face; a bank moves whole."""
    from typehaus.resolve.geometry_members import member_box

    banks = [b for b in catlin_model_ro.device_boxes if b.support_kind == "stud_side"
             and b.host == "wall" and len(b.device_tags) > 1 and abs(b.stud_shift_m) > 1e-3]
    assert banks
    for box in banks:
        wall = catlin_model_ro.wall(box.wall_tag)
        stud = next(m for m in wall.members if m.child_key == box.support_members[0])
        tangent = (-box.normal[1], box.normal[0])
        along = [x * tangent[0] + y * tangent[1] for x, y, _ in member_box(stud).corners_bottom]
        edges = [x * tangent[0] + y * tangent[1] for x, y in box.footprint]
        gap = min(abs(min(edges) - max(along)), abs(min(along) - max(edges)))
        assert gap == pytest.approx(0.125 * M_PER_IN, abs=1e-4)
    solids = {s.uid for s in catlin_model_ro.solids if s.category == "electrical_box_support"}
    assert f"{banks[0].uid}-support" in solids


def test_a_ceiling_bar_spans_joist_faces_and_a_wide_bay_fails():
    """#149: a bar hanger runs face to face; a bay past its range is a fault."""
    from types import SimpleNamespace as NS

    from typehaus.model.electrical import BoxSupport
    from typehaus.quantities import inch
    from typehaus.resolve.box_supports import ceiling_fit

    def joist(key, x):
        return NS(child_key=key, category="joist", profile="2x10", p0=(x, -2.0), p1=(x, 2.0),
                  z0_m=0.05, z0_end_m=None)

    bar = BoxSupport(kind="joist_span", span=(inch(16), inch(24)), offset=inch(2))
    down = (0.0, 0.0, -1.0)
    ok = ceiling_fit(bar, [joist("j0", -8 * M_PER_IN), joist("j1", 8 * M_PER_IN)], "FS",
                     (0.0, 0.0, 0.0), down, 4 * M_PER_IN)
    assert ok.fault is None and ok.span_m == pytest.approx(16 * M_PER_IN)
    assert set(ok.members) == {"FS/j0", "FS/j1"}
    xs = [p[0] for p in ok.mesh.positions]
    assert min(xs) == pytest.approx(-7.25 * M_PER_IN) and max(xs) == pytest.approx(7.25 * M_PER_IN)
    wide = ceiling_fit(bar, [joist("j0", -16 * M_PER_IN), joist("j1", 16 * M_PER_IN)], "FS",
                       (0.0, 0.0, 0.0), down, 4 * M_PER_IN)
    assert wide.fault and "outside" in wide.fault and wide.mesh is None


def test_canopy_spans_a_round_box_diameter_but_a_square_box_diagonal():
    from types import SimpleNamespace as NS

    from typehaus.checks.mep.electrical_canopy import canopy_covers_box
    from typehaus.findings import Result

    def grade(shape):
        four = 4 * M_PER_IN
        box = NS(device_kind="light", device_tag="L", width_m=four, height_m=four,
                 mounting="flush", box_product="P", shape=shape)
        lamp = NS(tag="T", canopy=None, canopy_diameter=NS(meters=4.375 * M_PER_IN))
        ctx = NS(model=NS(device_boxes=[box], canvas_objects=[NS(tag="L", type_ref="T")]),
                 plan=NS(library=NS(electrical_device_types=[lamp])))
        return canopy_covers_box(ctx)[0].result

    assert grade("round") is Result.PASS
    assert grade("rectangular") is Result.FAIL


def test_the_sprig_sconces_take_the_round_box(catlin_model_ro):
    box = _box(catlin_model_ro, "ED-S-STUDY2-SPOT1")
    assert (box.shape, box.box_product) == ("round", "PROD-CARLON-B520A")


def test_a_box_through_the_humid_liners_membrane_is_air_sealed(catlin_model_ro):
    """RM-S-PLANT's Class I membrane is an air control: every box through it takes the
    standard's air-sealed row, reaching past the liner's gypsum into the stud bay."""
    rc = _box(catlin_model_ro, "ED-S-PLANT-RC1")  # exterior liner wall: PVC, furring, membrane, gwb
    assert rc.air_barrier and rc.box_use == "air-sealed"
    assert rc.box_product == "PROD-LESSCO-AIRFOIL-1G" and rc.depth_m <= rc.cavity_m
    spot = _box(catlin_model_ro, "ED-S-PLANT-SPOT")
    assert spot.box_use == "air-sealed-luminaire-round" and spot.shape == "round"
    study = _box(catlin_model_ro, "ED-S-STUDY2-RC1")  # the other face of no liner
    assert not study.air_barrier and study.box_use is None


def test_fixture_supplied_box_is_unbilled_and_its_volume_is_not_guessed(catlin_model_ro):
    from types import SimpleNamespace

    from typehaus.checks.mep.electrical_boxes import box_fill
    from typehaus.takeoff.device_boxes import device_box_takeoff

    bantam = _box(catlin_model_ro, "ED-S-STUDY2-STAIR-SC1")  # Bantam: ships its JB-0501
    assert (bantam.box_product, bantam.box_supplied) == ("PROD-MODERNFORMS-JB-0501", True)
    assert all(row["product"] != bantam.box_product
               for row in device_box_takeoff(catlin_model_ro))
    ctx = SimpleNamespace(model=catlin_model_ro, plan=catlin_model_ro.plan)
    found = {f.element_tags[0]: f for f in box_fill(ctx) if len(f.element_tags) == 1}
    assert found["ED-S-STUDY2-STAIR-SC1"].result.name == "UNKNOWN"  # no marked volume published
    # WAC LINE: 12.00 in3 of conductors + its 2.00 x 1.38 x 1.02 in. transformer = 14.82.
    assert "14.82 in³" in found["ED-S-SUITE-LAMP"].message
