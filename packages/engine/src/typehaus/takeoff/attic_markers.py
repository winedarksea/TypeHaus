"""Blown-fill depth markers in a truss attic (IECC R303.1.1.1), derived, never graded.

One marker per 300 sf of each attic region whose trusses carry loose fill, set on the chords
facing the hatch. Billed each in ``[install_parts]``.
"""

from __future__ import annotations

import math

from typehaus.quantities import SF_PER_M2
from typehaus.resolve.attic_regions import attic_regions, truss_fills
from typehaus.resolve.model import ResolvedModel

_SF_PER_MARKER = 300.0
PART = "attic insulation depth marker (IECC R303.1.1.1)"


def depth_marker_rows(model: ResolvedModel) -> list[dict[str, object]]:
    count, tags = 0, []
    for storey in model.plan.storeys:
        for region in attic_regions(model, storey.tag):
            roofs = [r for r in model.roofs if r.tag in region.roofs]
            if not any(truss_fills(model, roof) for roof in roofs):
                continue
            count += math.ceil(region.polygon.area * SF_PER_M2 / _SF_PER_MARKER - 1e-9)
            tags.extend(region.roofs)
    if not count:
        return []
    return [{"part": PART, "count": count, "tags": sorted(set(tags)), "carrier": "attic_fill"}]
