"""The elevations a drain needs to hold its grade: whole numbers to type back, both ways.

A flat leg is mended by lowering what is downstream of it or by raising what is upstream, and
either pushes on the next leg. So the whole run is walked, not the one leg: downstream from its
start, or upstream from its end, each point moved only as far as the grade forces it. A
vertical leg takes up what it can. The result clears ``mep.drain_slope`` for the run; what else
it meets is asked the way every other move's is (``run_moves.judged``).
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import Any

from typehaus.checks.mep._format import plan_inches
from typehaus.checks.mep.plumbing_common import VERTICAL_PLAN_FT
from typehaus.checks.mep.run_contacts import run_field
from typehaus.checks.mep.run_moves import (
    UNTRIED,
    Move,
    Track,
    datum,
    judged,
    leg_name,
    movable,
    notes_text,
    own_heights,
)
from typehaus.checks.registry import CheckContext
from typehaus.quantities import M_PER_FT, M_PER_IN

#: Elevations are offered on the grid plans are authored on.
_GRID_M = M_PER_IN / 16


def slope_place(ctx: CheckContext, run: Any, leg: int) -> str:
    """The flat leg, and the two heights that make it so."""
    base, words = datum(ctx, run.tag)
    return (f"{leg_name(ctx, run.tag, leg)}, from elevation {plan_inches(run.z_m[leg] - base)} "
            f"to {plan_inches(run.z_m[leg + 1] - base)} ({words})")


def slope_moves(ctx: CheckContext, run: Any, minimum: float) -> str:
    """``To hold …: lower …; or raise …``; empty where the run has no points to type into."""
    track = Track("pipe", run.tag, tuple(tuple(p) for p in run.path), tuple(run.z_m))
    if not movable(ctx, track):
        return ""
    element = ctx.model.plan.by_tag(run.tag)
    if not own_heights(element):
        if element.slope_in_per_ft is not None:
            return f"Set slope_in_per_ft on {run.tag} to {minimum:g} or more. "
        return ""
    base, words = datum(ctx, run.tag)
    field = run_field(ctx)
    offered = []
    for down in (True, False):
        z = _held(track, minimum, down, base)
        moved = [i for i, (was, now) in enumerate(zip(track.z, z, strict=True))
                 if abs(was - now) > 1e-9]
        if not moved:
            continue
        far = max(abs(track.z[i] - z[i]) for i in moved)
        move = judged(ctx, field, track, Move(
            replace(track, z=z), moved[0], moved[-1], 2, -1 if down else 1, far))
        said = ", ".join(f"point {i + 1} to {plan_inches(z[i] - base)}" for i in moved)
        offered.append((move.cost, f"{'lower' if down else 'raise'} {said} ({words}; "
                                   f"{notes_text(move)})"))
    if not offered:
        return ""
    offered.sort()
    return (f"To hold {minimum:g}\"/ft on {run.tag}: {'; or '.join(t for _c, t in offered)}. "
            + UNTRIED)


def _held(track: Track, minimum: float, down: bool, base: float) -> tuple[float, ...]:
    """``track``'s heights with every leg at ``minimum`` or steeper, moved one way only."""
    z = list(track.z)
    order = range(len(z) - 1) if down else range(len(z) - 2, -1, -1)
    for i in order:
        plan_ft = math.dist(track.path[i], track.path[i + 1]) / M_PER_FT
        fall = 0.0 if plan_ft <= VERTICAL_PLAN_FT else minimum * plan_ft * M_PER_IN
        if fall == 0.0 and track.z[i] < track.z[i + 1]:
            continue  # a leg drawn to rise straight up is not this rule's to turn over
        if z[i] - z[i + 1] >= fall - 1e-9:
            continue
        if down:
            z[i + 1] = _on_grid(z[i] - fall - base, math.floor) + base
        else:
            z[i] = _on_grid(z[i + 1] + fall - base, math.ceil) + base
    return tuple(z)


def _on_grid(value: float, rounding: Any) -> float:
    steps = value / _GRID_M
    near = round(steps)
    return (near if abs(steps - near) < 1e-6 else rounding(steps)) * _GRID_M
