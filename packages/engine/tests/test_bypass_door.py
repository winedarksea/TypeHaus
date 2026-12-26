"""D-M-MUDC on its Johnson 138F set: the RO it publishes and the parts it draws."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.emit.draw.door_symbols import DOOR_SLIDING, door_symbol_geometry
from typehaus.emit.draw.floorplan import build_floorplan
from typehaus.emit.draw.scene import Symbol
from typehaus.findings import Result
from typehaus.resolve.geometry_ir import GPrism
from typehaus.server.model_json_catalog import catalog_json

_IN = 0.0254


def _along_and_normal(model, opening):
    from typehaus.resolve.geometry import opening_center, wall_frame

    wall = model.wall(opening.host_wall)
    _, (ux, uy), (nx, ny), _ = wall_frame(wall)
    cx, cy = opening_center(wall, opening)

    def project(solid):
        pts = solid.ring
        along = [(x - cx) * ux + (y - cy) * uy for x, y in pts]
        across = [(x - cx) * nx + (y - cy) * ny for x, y in pts]
        return (min(along), max(along)), sum(across) / len(across)

    return project


def test_bypass_set_sizes_its_opening_and_draws_two_lanes(catlin_model_ro):
    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == "D-M-MUDC")
    sizing = opening.sizing
    # 2W - 1" finished + 1" jamb a side; leaf + 2 3/8" + 1" head jamb over the floor build-up.
    assert sizing.rough_w_m / _IN == pytest.approx(49.0)
    assert (sizing.rough_h_m - sizing.floor_finish_m) / _IN == pytest.approx(80 + 2.375 + 1)

    parts = {p.key: p for p in model.geometry.by_uid(opening.uid).parts}
    assert {"bypass_track", "bypass_guide", "bypass_pull"} <= parts.keys()
    assert parts["bypass_track"].catalog.name == "PROD-JOHNSON-138F482D"
    project = _along_and_normal(model, opening)
    leaves = sorted(project(s) for s in parts["leaf"].solids if isinstance(s, GPrism))
    assert len(leaves) == 2
    (a0, a1), lane_a = leaves[0]
    (b0, b1), lane_b = leaves[1]
    assert (a1 - b0) / _IN == pytest.approx(1.0)  # they lap 1" at the centre
    assert abs(lane_a - lane_b) / _IN == pytest.approx(1.6875)
    bottom = min(s.z0_m for s in parts["leaf"].solids)
    assert (bottom - opening.bypass_door.finished_floor_z_m) / _IN == pytest.approx(0.375)


def test_interior_door_type_serves_its_product_core_and_undercut(catlin_model_ro):
    types = {t["tag"]: t for t in catalog_json(catlin_model_ro, None, None)["catalog"]
             ["door_types"]}
    bed = types["DT-INT-SWING30-PRIV"]
    assert bed["product_ref"] == "PROD-STEVES-FLUSH-HC-PREHUNG"
    assert bed["core"] == "hollow"
    assert bed["undercut_m"] / _IN == pytest.approx(0.75)
    assert types["DT-INT-BYPASS48"]["bypass_door"]["overlap_m"] / _IN == pytest.approx(1.0)


def test_plan_symbol_leaves_are_the_3d_leaves(catlin_model_ro):
    """Same rectangles, in the same order, on the same side of the wall."""
    model = catlin_model_ro
    opening = next(o for o in model.openings if o.tag == "D-M-MUDC")
    node = next(n for n in build_floorplan(model, "main").nodes
                if isinstance(n, Symbol) and n.uid == opening.uid)
    assert node.name == DOOR_SLIDING
    leaves = next(p for p in model.geometry.by_uid(opening.uid).parts if p.key == "leaf").solids
    strokes = door_symbol_geometry(node).strokes[:2]
    for stroke, leaf in zip(strokes, leaves, strict=True):
        drawn = sorted((round(x, 3), round(y, 3)) for x, y in stroke.points[:4])
        built = sorted((round(x / _IN, 3), round(y / _IN, 3)) for x, y in leaf.ring)
        assert [c for pt in drawn for c in pt] == pytest.approx([c for pt in built for c in pt],
                                                                abs=2e-3)


def test_bypass_door_fit_grades_the_track_against_the_wall(_catlin_resolved):
    from _helpers import check_context

    from typehaus.checks.integrity.bypass_door_fit import bypass_door_fit

    model = _catlin_resolved.copy()  # its own: the openings are replaced
    ctx = check_context(model=model)
    assert [f.result for f in bypass_door_fit(ctx)] == [Result.PASS]
    model.openings = [replace(o, bypass_door=replace(o.bypass_door, track_width_m=5 * _IN))
                      if o.bypass_door is not None else o for o in model.openings]
    finding, = bypass_door_fit(ctx)
    assert finding.result is Result.FAIL and "track" in finding.message
    model.openings = [replace(o, bypass_door=None) for o in model.openings]
    assert [f.result for f in bypass_door_fit(ctx)] == [Result.UNKNOWN]


def test_closet_door_access_names_the_bench_and_passes_clear_closets(catlin_model_ro):
    from _helpers import check_context

    from typehaus.checks.advisory.closet_door_access import closet_door_access

    findings = {f.element_tags[0]: f for f in
                closet_door_access(check_context(model=catlin_model_ro))}
    bench = findings.pop("D-M-MUDC")
    assert bench.result is Result.UNKNOWN and "FURN-M-MUD-BENCH" in bench.element_tags
    assert findings and all(f.result is Result.PASS for f in findings.values())
