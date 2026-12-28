"""Built-up beam ply fasteners (oracle: catlin ``notes/center_beams.md`` §8)."""

from __future__ import annotations

import pytest

from typehaus.takeoff.ply_fasteners import ply_fastener_rows, unbilled_ply_beams
from typehaus.takeoff.unmodeled import unmodeled_procurement

pytestmark = pytest.mark.catlin


def test_each_beam_bills_its_rows_own_pattern_once(catlin_model_ro):
    counts = {row["part_number"]: row["count"] for row in ply_fastener_rows(catlin_model_ro)}
    assert counts == {"SDW22500": 30, "SDW22634": 24, "10d 0.131x3": 40}
    # No published row, or treated: no quantity, and the bill says so.
    unbilled = unbilled_ply_beams(catlin_model_ro)
    assert {"BM-S-VOID-E", "BM-S-LAND-N", "BM-BW-FE"} <= set(unbilled)
    assert any("BM-S-VOID-E" in row["reason"] for row in unmodeled_procurement(catlin_model_ro))
