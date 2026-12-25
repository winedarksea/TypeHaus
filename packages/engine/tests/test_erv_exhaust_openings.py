"""IMC 501.3.1 item 3: the ERV exhaust outlet stands 3 ft from an operable opening."""

from __future__ import annotations

import dataclasses

from _helpers import check_context

from typehaus.checks.mep import erv_terminals
from typehaus.checks.mep.erv_terminals import erv_outdoor_terminals
from typehaus.findings import Result
from typehaus.model import SpotElevation, ft, m, pt
from typehaus.resolve.geometry import opening_center, wall_frame


def _exhaust_findings(plan, model) -> list:
    return [f for f in erv_outdoor_terminals(check_context(plan, model))
            if "exhaust outlet" in f.message]


def test_catlin_exhaust_clears_every_operable_opening(catlin_plan, catlin_model_ro) -> None:
    found = _exhaust_findings(catlin_plan, catlin_model_ro)
    assert [f.result for f in found] == [Result.PASS], [f.message for f in found]


def test_an_outlet_beside_a_window_that_opens_fails(catlin_plan, catlin_model_ro) -> None:
    """Park DU-ERV-EA's hood 1' off WIN-S-SUITE2 (tilt-turn; a fixed window would not trip).

    Only the outdoor side of the wall counts as a discharge, so the outward sign is the one
    that grades."""
    model = catlin_model_ro
    op = next(o for o in model.openings if o.tag == "WIN-S-SUITE2")
    wall = model.wall(op.host_wall)
    (x, y), (_o, _t, (nx, ny), _n) = opening_center(wall, op), wall_frame(wall)
    z = next(s for s in catlin_plan.storeys if s.tag == wall.storey).elevation.meters
    duct = next(d for d in model.ducts if d.tag == "DU-ERV-EA")
    verdicts = []
    for sign in (1, -1):
        out = (x + sign * nx * 0.6, y + sign * ny * 0.6)
        moved = dataclasses.replace(
            duct, path=(*duct.path[:-1], out),
            z_m=(*duct.z_m[:-1], z + op.sill_m + op.height_m / 2))
        ducts = [moved if d.tag == duct.tag else d for d in model.ducts]
        found = _exhaust_findings(catlin_plan, dataclasses.replace(model, ducts=ducts))
        verdicts += [f for f in found if f.result is Result.FAIL and "WIN-S-SUITE2" in f.message]
    assert len(verdicts) == 1


def test_an_intake_near_a_plumbing_vent_must_stand_three_feet_below_it(
        catlin_plan, catlin_model_ro, monkeypatch) -> None:
    """IMC 401.4: 5' beside a vent fails, 5' under the same vent passes."""
    hood = erv_terminals._first_end(
        next(d for d in catlin_model_ro.ducts if d.tag == "DU-ERV-OA"))
    said = []
    for dx, dz in ((5.0, 0.0), (0.0, 5.0)):
        vent = (hood[0] + dx * 0.3048, hood[1], hood[2] + dz * 0.3048)
        monkeypatch.setattr(erv_terminals, "_plumbing_vent_terminals",
                            lambda _ctx, vent=vent: [("VENT", vent)])
        found = erv_outdoor_terminals(check_context(catlin_plan, catlin_model_ro))
        said.append([f.code_ref for f in found if f.result is Result.FAIL])
    assert said == [["IMC 401.4"], []]


def test_an_intake_stands_over_the_ground_at_its_hood(catlin_plan, catlin_model_ro) -> None:
    """Ground a foot above the site plane at the hood leaves it under 36" of height."""
    hood = erv_terminals._first_end(
        next(d for d in catlin_model_ro.ducts if d.tag == "DU-ERV-OA"))
    site = catlin_plan.project.site
    bank = SpotElevation(position=pt(m(hood[0]), m(hood[1])), elevation=site.grade + ft(1))
    plan = catlin_plan.model_copy(update={"project": catlin_plan.project.model_copy(
        update={"site": site.model_copy(update={"spot_elevations": (bank,)})})})
    found = erv_outdoor_terminals(
        check_context(plan, dataclasses.replace(catlin_model_ro, plan=plan)))
    (height,) = [f for f in found if "above grade" in f.message]
    assert height.result is Result.FAIL and '34"' in height.message
