"""Overframed dormers that stand outside the envelope."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel


def cold_dormer_walls(model: ResolvedModel) -> set[str]:
    """An overframed dormer over a vented-eave host stands in the vented attic (its void opens
    to it through the deck's vent cut): its walls bound the attic, never conditioned space."""
    from typehaus.resolve.roof_intersection import dormers

    out: set[str] = set()
    for dormer in dormers(model.plan):
        host = model.plan.by_tag(dormer.host_roof)
        trim = getattr(host, "eave_trim", None)
        if dormer.framing != "overframed" or not getattr(trim, "soffit_vented", False):
            continue
        for tag in (*dormer.front_wall, *dormer.cheek_walls):
            wall = model.wall(tag)
            if wall is not None:
                out.add(wall.uid)
    return out
