"""What every veneer check says of masonry authored as a wall's cladding layer."""

from __future__ import annotations

from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding, unknown
from typehaus.veneer_ties import masonry_clad_walls


def ungraded_masonry_cladding(ctx: CheckContext, check_id: str, code: str) -> list[Finding]:
    """One UNKNOWN naming the walls whose masonry is a CLADDING layer; empty for none. A layer
    has no base, tie line or lintel of its own to measure."""
    walls = masonry_clad_walls(ctx.model)
    if not walls:
        return []
    return [unknown(
        check_id, f"masonry is the cladding layer of {', '.join(walls)}: its support, ties, "
                  f"lintels and movement joints are not drawn, so none is graded", walls,
        code=code, fix="author the masonry as a wall of its own, a STRUCTURE layer behind an "
                       "AIRGAP, standing on the foundation in front of the framed wall")]
