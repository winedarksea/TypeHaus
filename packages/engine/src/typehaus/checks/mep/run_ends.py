"""How far a run's end stands off the thing it should land on, and the move that takes it there.

Shared by the checks that hold an end to a point: a fixture's port, a machine's collar, the
duct a branch should tee into.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from typing import Any

from typehaus.checks.mep._format import plan_inches, plan_point
from typehaus.checks.mep.run_contacts import run_field
from typehaus.checks.mep.run_moves import (
    UNTRIED,
    Move,
    Track,
    authored_points,
    elevation,
    instruction,
    judged,
    notes_text,
    own_heights,
    slid,
)
from typehaus.checks.registry import CheckContext
from typehaus.quantities import M_PER_IN

_WAYS = (("east", "west"), ("north", "south"), ("up", "down"))
#: Closer than this along one axis is there: what a typed dimension can say.
_THERE_M = M_PER_IN / 32


def delta_words(here: Sequence[float], there: Sequence[float]) -> str:
    """``8" east, 1.5" north and 2" up``: from ``here`` to ``there``, an axis at a time."""
    parts = [f"{plan_inches(abs(b - a))} {_WAYS[i][b < a]}"
             for i, (a, b) in enumerate(zip(here, there, strict=False)) if abs(b - a) > _THERE_M]
    return " and ".join(filter(None, (", ".join(parts[:-1]), *parts[-1:]))) or "0\""


def end_name(ctx: CheckContext, run: Any, index: int) -> str:
    """``the end of PR-X (path point 5)``; a point the resolver added has no number."""
    drawn = authored_points(ctx, run.tag, run.path)
    return f"the {'start' if index == 0 else 'end'} of {run.tag}" + (
        "" if drawn is None or index not in drawn else f" (path point {index - drawn.start + 1})")


def end_place(ctx: CheckContext, run: Any, index: int) -> str:
    """The end's point and height, as the plan states them."""
    z = run.z_m[index] if run.z_m and len(run.z_m) > index else None
    return plan_point(run.path[index]) + ("" if z is None
                                          else f", {elevation(ctx, run.tag, z)}")


def reach_moves(ctx: CheckContext, kind: str, run: Any, index: int,
                target: Sequence[float]) -> list[Move]:
    """One end of ``run`` taken to ``target`` an axis at a time; the last move's ``after`` is
    where the run ends up. The legs behind the end are carried or stretched, so none is left
    slanted. ``target`` may leave out its height. Empty where the end is there already, where
    the run has no points to type into, or where the move would turn a leg back on itself.
    """
    if not run.z_m or len(run.z_m) != len(run.path):
        return []
    track = Track(kind, run.tag, tuple(tuple(p[:2]) for p in run.path), tuple(run.z_m))
    drawn = authored_points(ctx, run.tag, run.path)
    if drawn is None:
        return []
    here, out = (*track.path[index], track.z[index]), []
    for axis, want in enumerate(target):
        if abs(want - here[axis]) <= _THERE_M:
            continue
        move = (None if axis == 2 and not own_heights(ctx.model.plan.by_tag(run.tag))
                else slid(track, index, index, axis, want - here[axis]))
        if move is None or move.last < drawn.start or move.first >= drawn.stop:
            return []
        out.append(move)
        track = move.after
    return out


def reach_text(ctx: CheckContext, kind: str, run: Any, index: int,
               target: Sequence[float], what: str) -> str:
    """``To end on <what>: move …; and raise … (…).``, from :func:`reach_moves`."""
    moves = reach_moves(ctx, kind, run, index, target)
    if not moves:
        return ""
    before = Track(kind, run.tag, tuple(tuple(p[:2]) for p in run.path), tuple(run.z_m))
    move = judged(ctx, run_field(ctx), before,
                  Move(moves[-1].after, min(m.first for m in moves),
                       max(m.last for m in moves), 0, 1, 0.0))
    own = "its start moves too" if index == 0 else "its end moves too"
    move = replace(move, carries=tuple(c for c in move.carries if c != own))
    return (f"To end on {what}: {'; and '.join(instruction(ctx, m) for m in moves)} "
            f"({notes_text(move)}). {UNTRIED}")
