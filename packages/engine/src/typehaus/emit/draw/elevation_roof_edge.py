"""The skin and trim a roof carries at its edges, as an elevation sees them.

``resolve/roof_edge.py`` closes a gable triangle and hangs the fascia, soffit and gutter as
members of the roof, so they reach the geometry IR as ``framing``. An elevation skips
framing; without these a gable reads as open and shows the building behind it.
"""

from __future__ import annotations

from typehaus.resolve.geometry_ir import ElementGeometry, GPart

#: Member role -> (candidate kind, drawing family). A closure's cladding is drawn as the wall
#: it continues, so the two merge with no seam at the plate.
_SEEN = {
    "cladding": ("wall", "body"),
    **{role: ("roof_edge", "trim")
       for role in ("fascia", "soffit", "gutter", "drip_edge", "ridge_cap")},
}


def roof_edge_parts(element: ElementGeometry) -> list[tuple[GPart, str, str]]:
    """``(part, kind, family)`` for each member of a roof's framing seen from outside."""
    return [(part, *_SEEN[part.catalog.role]) for part in element.parts
            if part.catalog is not None and part.catalog.role in _SEEN]
