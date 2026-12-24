"""A gable wall drawn as one wall under its ridge: its top is read at its two ends only."""

from __future__ import annotations

from typehaus.findings import Finding, failed
from typehaus.model.refs import ToRoof
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_geometry import (
    ridge_beam_soffits,
    roof_height_at,
    roof_ridge_coordinate,
    roof_slope_coordinate,
)

#: Less peak than this lost is a node a hair off the ridge, not a missing gable.
_MIN_LOST_M = 1.0 * M_PER_IN


def ridge_crossing_findings(model: ResolvedModel) -> list[Finding]:
    """An ERROR for each ``ToRoof`` wall that crosses its roof's ridge between its ends.

    ``apply_to_roof_wall_tops`` and ``apply_partition_tops`` rake a wall from one end's height
    to the other's, so such a wall loses its gable. One stopped at a ridge beam's soffit is
    flat on purpose.
    """
    roofs = {roof.tag: roof for roof in model.roofs}
    soffits = ridge_beam_soffits(model)
    findings: list[Finding] = []
    for wall in model.walls:
        top = getattr(model.plan.by_tag(wall.tag), "top", None)
        roof = roofs.get(top.roof_ref) if isinstance(top, ToRoof) else None
        ridge = None if roof is None else roof_ridge_coordinate(roof)
        if roof is None or ridge is None or (roof.tag, wall.tag) in soffits:
            continue
        start, end = wall.axis
        before = ridge - roof_slope_coordinate(roof, start)
        after = roof_slope_coordinate(roof, end) - ridge
        lost = roof.ridge_z_m - max(roof_height_at(roof, start), roof_height_at(roof, end))
        if before * after <= 0 or lost < _MIN_LOST_M:
            continue
        t = before / (before + after)
        x, y = ((a + (b - a) * t) / M_PER_IN for a, b in zip(start, end, strict=True))
        findings.append(failed(
            "integrity.gable_wall_ridge",
            f"wall {wall.tag} on storey {wall.storey} runs under the ridge of {roof.tag} from "
            f"one end to the other, so its top stops {lost / M_PER_IN:.0f}\" below the "
            "peak and what is above it is not built", (wall.tag, roof.tag),
            fix=f"split it in two at a Node under the ridge, pt(inch({x:.8g}), inch({y:.8g}))"))
    return findings
