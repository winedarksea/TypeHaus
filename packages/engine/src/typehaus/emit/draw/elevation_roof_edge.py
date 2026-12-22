"""The trim a roof carries at its edges, as an elevation sees it.

``resolve/roof_edge.py`` hangs the fascia, soffit and gutter as members of the roof, so they
reach the geometry IR as ``framing``, which an elevation skips. The gable's own skin is its
wall's (``wall_skin``, decision #184) and draws in that wall's outline.
"""

from __future__ import annotations

from typehaus.resolve.geometry_ir import ElementGeometry, GPart

#: Member role -> (candidate kind, drawing family).
_SEEN = {role: ("roof_edge", "trim")
         for role in ("fascia", "soffit", "gutter", "drip_edge", "ridge_cap")}


def roof_edge_parts(element: ElementGeometry) -> list[tuple[GPart, str, str]]:
    """``(part, kind, family)`` for each member of a roof's framing seen from outside."""
    return [(part, *_SEEN[part.catalog.role]) for part in element.parts
            if part.catalog is not None and part.catalog.role in _SEEN]
