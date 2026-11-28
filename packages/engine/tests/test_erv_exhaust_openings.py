"""IMC 501.3.1 item 3: the ERV exhaust outlet stands 3 ft from an operable opening."""

from __future__ import annotations

import dataclasses

from _helpers import check_context

from typehaus.checks.mep.erv_terminals import erv_outdoor_terminals
from typehaus.findings import Result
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
