"""Metal-wall penetrations and mounts (decision #142), on ``_metal_wall_house``."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from _box_plan import box_plan
from _helpers import check_context
from _metal_wall_house import STANDARD, metal_wall, metal_wall_plan

from typehaus.checks.integrity.wall_penetration_closure import (
    _FlatCache,
    _mount_findings,
    _pen_findings,
    wall_penetration_closure,
)
from typehaus.resolve.boot_blocks import with_boot_block

_IN = 0.0254


def _pen(run: str):
    return next(p for p in metal_wall()[1].wall_penetrations if p.run_tag == run)


def _mount(device: str):
    return next(m for m in metal_wall()[1].mount_blocks if device in m.holds)


def _back_m(mount, device: str) -> float:
    """How far the device's back stands proud of the crowns."""
    obj = next(o for o in metal_wall()[1].canvas_objects if o.tag == device)
    return min((x - mount.origin[0]) * mount.normal[0] + (y - mount.origin[1]) * mount.normal[1]
               for x, y in obj.footprint)


def _flats() -> _FlatCache:
    return _FlatCache(metal_wall()[1], STANDARD.bridgeable_rib_height.meters)


def _mount_messages(mount) -> list[str]:
    return [f.message for f in _mount_findings(metal_wall()[1], STANDARD, mount, _flats())]


def test_each_crossing_takes_its_sleeve_and_closure_and_the_house_passes():
    plan, model = metal_wall()
    pens = {p.run_tag: (p.kind, p.closure, p.boot_size) for p in model.wall_penetrations}
    assert pens == {"PR-VENT": ("round", "boot", "#3"), "PR-BESIDE": ("round", "boot", "#3"),
                    "PR-RFG": ("lineset", "inlet", None),
                    "PR-SMALL": ("round", "boot", "#1")}
    # The smallest of three rows that fits: 0.84" OD takes 2", 2 3/8" and the bundle 3 1/2".
    assert {p.run_tag: round(p.sleeve_d_m / _IN, 3) for p in model.wall_penetrations} == {
        "PR-VENT": 3.5, "PR-BESIDE": 3.5, "PR-RFG": 3.5, "PR-SMALL": 2.0}
    # The sleeve passes the LAGGED bundle, not the bare tubes.
    run = next(r for r in model.pipe_runs if r.tag == "PR-RFG")
    assert _pen("PR-RFG").outside_d_m == pytest.approx(run.bundle_diameter_m)
    [ok] = wall_penetration_closure(check_context(plan, model, resolve_findings=[]))
    assert ok.result.value == "pass", ok.message


@pytest.mark.parametrize("change,says", [
    ({"station_m": 60 * _IN}, "leaves its flat"),             # a batten's centre
    ({"sleeve_d_m": None}, "no sleeve row"),
    ({"closure": None}, "no closure fits"),
    ({"z_m": 49 * _IN}, "cuts girt"),
])
def test_a_crossing_that_is_not_closed_fails(change, says):
    model = metal_wall()[1]
    assert not _pen_findings(model, _pen("PR-VENT"), _flats())
    found = _pen_findings(model, replace(_pen("PR-VENT"), **change), _flats())
    assert [f.result.value for f in found] == ["fail"] and says in found[0].message


def test_a_boot_that_meets_a_batten_stands_on_a_grooved_block():
    plan, model = metal_wall()
    pen = _pen("PR-BESIDE")
    block = next(m for m in model.mount_blocks if m.tag == pen.block_ref)
    assert block.kind == "boot_block" and len(block.grooves) == 1
    assert block.backing.startswith("strapping")
    # The same boot with no row for a block still fails: the seal rule is not relaxed.
    standard = STANDARD.model_copy(update={"boot_block": None})
    bare = with_boot_block(model, standard, model.wall("W-1"), replace(pen, block_ref=None), None)
    assert "leaves its flat" in _pen_findings(model, bare, _flats())[0].message

    def graded(pen, **update):
        stand_in = SimpleNamespace(
            plan=plan, wall=model.wall, mount_blocks=[replace(block, **update)],
            layout_lines=model.layout_lines, canvas_objects=model.canvas_objects)
        return " ".join(f.message for f in _pen_findings(stand_in, pen, _flats()))

    assert not graded(pen)
    assert "bears on the batten" in graded(pen, grooves=())
    # An inch and a half nearer the batten, the pipe's own hole would cut it.
    assert "cuts the rib" in graded(replace(pen, station_m=pen.station_m + 1.5 * _IN))
    assert "no girt course" in graded(pen, backing=None)


def test_a_narrow_device_sits_on_its_flat_and_the_rest_take_a_block_or_strut():
    kinds = {t: m.kind for m in metal_wall()[1].mount_blocks if m.kind != "boot_block"
             for t in m.holds}
    # Too wide for a flat; on corrugated, which has none; a type hung on strut.
    assert kinds == {"ED-NARROW": "flat", "ED-WIDE": "block", "ED-CORR": "block",
                     "ED-STUD": "block", "ED-METER": "strut"}
    block = _mount("ED-WIDE")
    assert _back_m(block, "ED-WIDE") == pytest.approx(0.75 * _IN, abs=1e-4)
    # On the pan, behind the crowns: the 1 1/4" panel less its 24 ga. sheet.
    pan = -_mount("ED-NARROW").depth_m
    assert pan < 0
    assert _back_m(_mount("ED-NARROW"), "ED-NARROW") == pytest.approx(pan, abs=2e-4)


def test_a_flat_mount_off_its_flat_or_girt_fails():
    mount = _mount("ED-NARROW")
    assert not _mount_messages(mount)
    on_batten = replace(mount, station_lo_m=mount.station_lo_m + 6 * _IN,
                        station_hi_m=mount.station_hi_m + 6 * _IN)
    assert "rigid flat" in _mount_messages(on_batten)[0]
    low = replace(mount, z0_m=mount.z0_m - 10 * _IN, z1_m=mount.z1_m - 10 * _IN)
    assert "girt" in _mount_messages(low)[0]


def test_a_block_is_closed_at_its_head_and_screwed_to_a_girt():
    corrugated, batten = _mount("ED-CORR"), _mount("ED-WIDE")
    # Corrugated: whole 2 2/3" pitches, sides on crowns.
    assert corrugated.width_m == pytest.approx(2 * 8 / 3 * _IN, abs=1e-4)
    assert corrugated.sides_bear and corrugated.head_closure == "corrugated-outside-closure"
    assert not batten.sides_bear and batten.head_closure == "6411499"
    bare = _mount("ED-STUD")  # no girt courses: the screws run up a stud
    assert bare.backing.startswith("stud") and len({x for x, _z in bare.screws}) == 1
    assert corrugated.backing.startswith("strapping")
    assert batten.backing.startswith("strapping")
    for block in (corrugated, batten, bare):
        assert len(block.screws) == 2
        assert not _mount_messages(block)
    messages = _mount_messages(replace(corrugated, backing=None, head_closure=None))
    assert any("closure" in m for m in messages)
    assert any("girt course or stud" in m for m in messages)


def test_a_lineset_cover_is_closed_round_its_corners_and_to_the_wall():
    cover = next(s for s in metal_wall()[1].solids if s.category == "lineset_cover")
    xs, ys, _zs = zip(*cover.body_mesh.positions, strict=True)
    # The mitre reaches the outside of the corner; the last leg runs on to the cladding.
    assert (max(xs), min(ys)) == pytest.approx((92 * _IN, -20 * _IN), abs=1e-3)
    assert max(ys) == pytest.approx(_pen("PR-RFG").origin[1], abs=0.5 * _IN)


def test_a_house_with_no_standard_is_told_what_is_left_open():
    bare = metal_wall_plan(standard=None)
    [open_] = wall_penetration_closure(check_context(bare))
    assert open_.result.value == "unknown"
    assert {"PR-RFG", "ED-WIDE"} <= set(open_.element_tags)
    # Nothing crosses metal and nothing hangs on it.
    [none] = wall_penetration_closure(check_context(box_plan()))
    assert none.result.value == "not_applicable"


@pytest.mark.catlin
def test_catlins_crossings_and_mounts_all_close(catlin_model_ro):
    model = catlin_model_ro
    found = wall_penetration_closure(check_context(model=model, resolve_findings=[]))
    assert [f.result.value for f in found] == ["pass"], [f.message for f in found]
    # The north gable's four strap blocks, two cut under the rake.
    straps = [m for m in model.mount_blocks
              if m.wall_tag == "W-A-N2" and m.kind == "strap_block"]
    assert len(straps) == 4 and sum(m.top_z is not None for m in straps) == 2
