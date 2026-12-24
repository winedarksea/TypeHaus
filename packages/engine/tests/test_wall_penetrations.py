"""Metal-wall penetrations and mounts (decision #142) on catlin, and the boot-on-flat rule."""

from __future__ import annotations

from dataclasses import replace

import pytest

_IN = 0.0254


def _pens(model, wall):
    return [p for p in model.wall_penetrations if p.wall_tag == wall]


def test_north_gable_has_the_vent_exit_and_four_strap_blocks(catlin_model_ro):
    exits = {p.run_tag: p for p in _pens(catlin_model_ro, "W-A-N2")}
    assert set(exits) == {"VR-M-STACK-4in-vent"}
    assert all(p.kind == "round" and p.closure == "boot" for p in exits.values())
    assert exits["VR-M-STACK-4in-vent"].boot_size == "#4"
    assert exits["VR-M-STACK-4in-vent"].sleeve_d_m == pytest.approx(6.625 * _IN)
    straps = [m for m in catlin_model_ro.mount_blocks
              if m.wall_tag == "W-A-N2" and m.kind == "strap_block"]
    assert len(straps) == 4
    assert sum(m.top_z is not None for m in straps) == 2  # the two under the rake


def test_hp2_linesets_cross_one_per_batten_bay(catlin_model_ro):
    pens = [p for p in _pens(catlin_model_ro, "W-M-S2") if p.kind == "lineset"]
    sets = sorted(p.station_m for p in pens)
    assert len(sets) == 3
    # The sleeve passes the LAGGED bundle, not the bare tubes.
    bundles = {r.tag: r.bundle_diameter_m for r in catlin_model_ro.pipe_runs}
    assert all(p.outside_d_m == pytest.approx(bundles[p.run_tag]) for p in pens)
    assert [b - a for a, b in zip(sets, sets[1:], strict=False)] == pytest.approx([12 * _IN] * 2)


def test_a_boot_moved_onto_a_batten_fails(catlin_model_ro):
    from typehaus.checks.integrity.wall_penetration_closure import _FlatCache, _pen_findings

    vent = next(p for p in _pens(catlin_model_ro, "W-A-N2"))
    flats = _FlatCache(catlin_model_ro, 0.3125 * _IN)
    assert not _pen_findings(catlin_model_ro, vent, flats)
    on_batten = replace(vent, station_m=12 * _IN)  # a batten's centre on BBD75
    found = _pen_findings(catlin_model_ro, on_batten, flats)
    assert found and "leaves its flat" in found[0].message


def test_a_boot_that_meets_a_batten_stands_on_a_grooved_block(catlin_model_ro):
    from types import SimpleNamespace

    from typehaus.checks.integrity.wall_penetration_closure import _FlatCache, _pen_findings
    from typehaus.resolve.boot_blocks import with_boot_block
    from typehaus.resolve.mount_blocks import penetration_standard

    model = catlin_model_ro
    pen = next(p for p in _pens(model, "W-S-N3B") if p.run_tag == "VR-M-RADON-radon")
    block = next(m for m in model.mount_blocks if m.tag == pen.block_ref)
    flats = _FlatCache(model, 0.3125 * _IN)
    assert not _pen_findings(model, pen, flats)
    assert len(block.grooves) == 1 and block.backing.startswith("strapping-outer-girt")
    # The same boot with no row for a block still fails: the seal rule is not relaxed.
    standard = penetration_standard(model.plan).model_copy(update={"boot_block": None})
    bare = with_boot_block(model, standard, model.wall("W-S-N3B"),
                           replace(pen, block_ref=None), None)
    assert "leaves its flat" in _pen_findings(model, bare, flats)[0].message

    def graded(pen, **update):
        stand_in = SimpleNamespace(
            plan=model.plan, wall=model.wall, mount_blocks=[replace(block, **update)],
            layout_lines=model.layout_lines, canvas_objects=model.canvas_objects)
        return " ".join(f.message for f in _pen_findings(stand_in, pen, flats))

    assert "bears on the batten" in graded(pen, grooves=())
    # An inch and a half nearer the batten, the pipe's own hole would cut it.
    assert "cuts the rib" in graded(replace(pen, station_m=pen.station_m - 1.5 * _IN))
    assert "no girt course" in graded(pen, backing=None)


def test_the_derived_block_stands_the_device_off(catlin_model_ro):
    block = next(m for m in catlin_model_ro.mount_blocks if "ED-A-PV-JB" in m.holds)
    obj = next(o for o in catlin_model_ro.canvas_objects if o.tag == "ED-A-PV-JB")
    back = min((x - block.origin[0]) * block.normal[0] + (y - block.origin[1]) * block.normal[1]
               for x, y in obj.footprint)
    assert back == pytest.approx(block.depth_m, abs=1e-4)


def test_a_narrow_device_on_a_flat_with_its_screws_in_a_girt_takes_no_block(catlin_model_ro):
    kinds = {t: m.kind for m in catlin_model_ro.mount_blocks if m.kind != "strap_block"
             for t in m.holds}
    flat = {"ED-M-FRONT-RC1", "ED-M-REAR-RC1", "ED-A-RADON-RC", "ED-M-ENTRY-LT",
            "ED-M-STAIR-LT", "ED-S-BALCONY-LT", "ED-S-BALCONY-RC1", "ED-M-DOORBELL"}
    assert {t for t, k in kinds.items() if k == "flat"} == flat
    # Too wide, on a PBR pan's narrow flats, or on corrugated: the block stays.
    assert {"ED-M-HP1-DISC", "ED-A-PV-JB", "ED-M-IBT", "ED-G-EXT-LT-E"} <= {
        t for t, k in kinds.items() if k == "block"}
    mount = next(m for m in catlin_model_ro.mount_blocks if "ED-M-FRONT-RC1" in m.holds)
    obj = next(o for o in catlin_model_ro.canvas_objects if o.tag == "ED-M-FRONT-RC1")
    back = min((x - mount.origin[0]) * mount.normal[0] + (y - mount.origin[1]) * mount.normal[1]
               for x, y in obj.footprint)
    assert back == pytest.approx(-(0.75 - 0.0239) * _IN, abs=2e-4)  # on the pan, behind the crowns


def test_a_flat_mount_off_its_flat_or_girt_fails(catlin_model_ro):
    from typehaus.checks.integrity.wall_penetration_closure import _FlatCache, _mount_findings
    from typehaus.resolve.mount_blocks import penetration_standard

    standard = penetration_standard(catlin_model_ro.plan)
    flats = _FlatCache(catlin_model_ro, standard.bridgeable_rib_height.meters)
    mount = next(m for m in catlin_model_ro.mount_blocks if "ED-M-FRONT-RC1" in m.holds)
    assert not _mount_findings(catlin_model_ro, standard, mount, flats)
    on_batten = replace(mount, station_lo_m=mount.station_lo_m + 5 * _IN,
                        station_hi_m=mount.station_hi_m + 5 * _IN)
    assert "rigid flat" in _mount_findings(catlin_model_ro, standard, on_batten, flats)[0].message
    low = replace(mount, z0_m=mount.z0_m - 10 * _IN, z1_m=mount.z1_m - 10 * _IN)
    assert "girt" in _mount_findings(catlin_model_ro, standard, low, flats)[0].message


def test_a_block_is_closed_at_its_head_and_screwed_to_a_girt_or_stud(catlin_model_ro):
    from typehaus.checks.integrity.wall_penetration_closure import _FlatCache, _mount_findings
    from typehaus.resolve.mount_blocks import penetration_standard

    blocks = {t: m for m in catlin_model_ro.mount_blocks if m.kind == "block" for t in m.holds}
    corrugated, batten = blocks["ED-G-EXT-LT-E"], blocks["ED-A-PV-JB"]
    # Corrugated: whole 2 2/3" pitches, sides on crowns, screws down a stud.
    assert corrugated.width_m == pytest.approx(2 * 8 / 3 * _IN, abs=1e-4)
    assert corrugated.sides_bear and corrugated.head_closure == "corrugated-outside-closure"
    assert corrugated.backing.startswith("stud") and len(corrugated.screws) == 2
    # Board-and-batten: the Universal Closure, a girt course across the wall seam.
    assert not batten.sides_bear and batten.head_closure == "6411499"
    assert batten.backing.startswith("strapping-outer-girt")
    standard = penetration_standard(catlin_model_ro.plan)
    flats = _FlatCache(catlin_model_ro, standard.bridgeable_rib_height.meters)
    loose = replace(corrugated, backing=None, head_closure=None)
    messages = [f.message for f in _mount_findings(catlin_model_ro, standard, loose, flats)]
    assert any("closure" in m for m in messages) and any("girt course or stud" in m
                                                         for m in messages)


def test_a_lineset_cover_is_closed_round_its_corners_and_to_the_wall(catlin_model_ro):
    cover = next(s for s in catlin_model_ro.solids if s.tag == "PR-M-RFG-HP3-STAIR-COVER-1")
    run = next(r for r in catlin_model_ro.pipe_runs if r.tag == "PR-M-RFG-HP3-STAIR")
    pen = next(p for p in _pens(catlin_model_ro, "W-M-N3B") if p.run_tag == run.tag)
    half = 2.0 * _IN
    xs, ys, _zs = zip(*cover.body_mesh.positions, strict=True)
    # The mitres reach the outside of the first and last plan corners.
    assert min(xs) == pytest.approx(run.path[1][0] - half, abs=0.4 * _IN)  # the leg is raked
    assert max(xs) == pytest.approx(run.path[4][0] + half, abs=1e-3)
    # The last leg runs on to the cladding, behind the inlet.
    assert min(ys) < pen.origin[1] + 0.5 * _IN


def test_a_house_with_no_standard_is_told_what_is_left_open(catlin_model_ro, monkeypatch):
    from _helpers import BUNGALOW, check_context

    from typehaus.checks.integrity.wall_penetration_closure import wall_penetration_closure
    from typehaus.resolve import mount_blocks
    from typehaus.source import load_plan

    [bare] = wall_penetration_closure(check_context(load_plan(BUNGALOW).plan))
    assert bare.result.value == "not_applicable"      # nothing crosses metal, nothing hangs out
    monkeypatch.setattr(mount_blocks, "penetration_standard", lambda plan: None)
    [open_] = wall_penetration_closure(check_context(model=catlin_model_ro, resolve_findings=[]))
    assert open_.result.value == "unknown"
    assert {"PR-A-RFG-HP1", "ED-M-METER"} <= set(open_.element_tags)
