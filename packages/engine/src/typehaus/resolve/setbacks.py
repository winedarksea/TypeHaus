"""What ``code.site_setback`` measures to a lot line, for the check and the drawings that say."""

from __future__ import annotations

from typehaus.resolve.model import ResolvedModel


def setback_points(model: ResolvedModel) -> list[tuple[str, tuple[float, float]]]:
    """``(tag, point)``: every wall's axis ends, and a cast court's outline (its walls are
    structure, decision #191)."""
    points = [(wall.tag, p) for wall in model.walls for p in wall.axis]
    points += [(well.tag, p) for well in model.window_wells if well.cast is not None
               for p in well.outer_ring]
    return points
