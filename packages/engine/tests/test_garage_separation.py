"""R302.5/R302.6 on the starter's attached garage (decision 171): its own ``level`` storey,
the house wall lined by a gypsum skin wall on the garage storey."""

from __future__ import annotations

from typehaus.checks.code.mn_residential.fire_separation import garage_separation
from typehaus.checks.run import build_context
from typehaus.findings import Result
from typehaus.source.loader import load_plan


def test_house_wall_takes_its_garage_face_board_from_the_lining(starter_dir):
    ctx = build_context(load_plan(starter_dir).plan, starter_dir)[0]
    findings = [f for f in garage_separation(ctx) if "W-102" in f.message]
    assert findings and all(f.result is Result.PASS for f in findings)
    assert any("lined by W-1G-W" in f.message for f in findings)

    # Without the lining, the house wall's board is on its dwelling face only: FAIL.
    ctx.model.walls[:] = [w for w in ctx.model.walls if w.tag != "W-1G-W"]
    failed = [f for f in garage_separation(ctx)
              if "W-102" in f.message and f.result is Result.FAIL]
    assert failed and "0.00\" of gypsum on its garage face" in failed[0].message
