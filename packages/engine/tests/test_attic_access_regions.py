"""R807.1 on any storey's truss attic, and the hatch's derived geometry (decision #173).

The starter's readily-accessible case is in ``test_attic_access_trussed.py``, on its fixture.
"""

from __future__ import annotations

import pytest
from typehaus.checks.code.mn_residential.attic_trussed import trussed_attic_access
from typehaus.findings import Result
from typehaus.resolve.attic_regions import trussed_roofs


@pytest.mark.catlin
def test_catlin_garage_attic_is_graded_and_the_canopy_is_na(catlin_model_ro) -> None:
    findings = trussed_attic_access(catlin_model_ro, "garage",
                                    trussed_roofs(catlin_model_ro, "garage"))
    assert any(f.result is Result.NOT_APPLICABLE and "RF-BW-CANOPY" in f.message
               for f in findings)
    passes = [f for f in findings if f.result is Result.PASS]
    assert len(passes) == 1 and "AA-GARAGE" in passes[0].message
    assert "RF-GARAGE" in passes[0].message


def test_the_ceiling_carries_the_hatch_void(catlin_model_ro) -> None:
    record = next(r for r in catlin_model_ro.attic_accesses if r.tag == "AA-GARAGE")
    ceiling = next(s for s in catlin_model_ro.solids
                   if s.category == "ceiling" and s.tag == record.ceiling_ref)
    assert tuple(record.ring) in [tuple(v) for v in ceiling.voids]
    assert record.chords == ("truss-002", "truss-003") and len(record.blocks) == 2
