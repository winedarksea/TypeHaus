"""Beam ends landing inside a wall header's span, sized for a maker's load table.

``header_loads`` names what lands there; this takes each beam's own takedown (``beam_takedown``)
and reads the header's line load and points together as the uniform load of equal moment or
deflection, with the end shear beside it. The line load already counts the deck the beam
relieves, so the sum is on the safe side. Anything but a beam end returns the reason it is not
sized. Oracle: ``houses/catlin/notes/header_spans_r602_7.md`` §5b.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.resolve.beam_bearings import BeamBearing, BeamSpan, beam_lines
from typehaus.resolve.beam_takedown import (
    TOTAL_COMBOS,
    BeamTakedown,
    Load,
    _end_shears,
    _equivalent_plf,
)

_ON_WALL_M = 6.0 * 0.0254  # a beam's bearing centre this near the wall's axis is on it


def points_on_header(ctx: Any, wall: Any, tags: tuple[str, ...], lo: float,
                     hi: float) -> tuple[Load, ...] | str:
    """Each of ``tags`` as a point at its station on ``wall`` within ``lo``..``hi``."""
    if not tags:
        return ()
    lines = {line.beam.tag: line for line in beam_lines(ctx.plan, ctx.model)}
    takedown = BeamTakedown(ctx, lines)
    (x0, y0), (x1, y1) = wall.axis
    run = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / run, (y1 - y0) / run
    out: list[Load] = []
    for tag in tags:
        line, found = lines.get(tag), False
        if line is None:
            return f"{tag} lands in the span and is no beam this sizes"
        for i, span in enumerate(line.spans()):
            for end, centre in enumerate((span.lo, span.hi)):
                x, y = line.point(centre)
                station = (x - x0) * ux + (y - y0) * uy
                if (abs((y - y0) * ux - (x - x0) * uy) > _ON_WALL_M
                        or not lo - 1e-6 <= station <= hi + 1e-6):
                    continue
                parts = takedown.reaction_parts(line, i)
                if isinstance(parts, str):
                    return f"{tag} lands in the span and {parts}"
                found = True
                out.append(Load(station, station, *parts[end], tag))
        if not found:
            return f"{tag} lands in the span and no end of its own is there"
    return tuple(out)


def with_points(line: Load, points: tuple[Load, ...]) -> tuple[float, float]:
    """(equivalent uniform plf, end shear lb) of ``line`` and ``points`` on a simple span from
    ``line.lo`` to ``line.hi``."""
    ends = [BeamBearing((), s, s, "wall") for s in (line.lo, line.hi)]
    span, loads = BeamSpan(ends[0], ends[1], line.lo, line.hi), (line, *points)
    return (max(_equivalent_plf(loads, f, span) for f in TOTAL_COMBOS),
            max(abs(v) for f in TOTAL_COMBOS for v in _end_shears(loads, f, span)))
