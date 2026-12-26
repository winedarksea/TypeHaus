"""Which way, and how far: the smallest move of a run that clears one finding.

A finding that says two things overlap leaves the author to guess a direction and re-run.
:func:`clear_by` slides the guilty leg in plan and in elevation, asks the CHECK'S OWN
predicate of each place, and then asks the other runs, the framing and the rooms
(``run_surroundings``). It clears that one finding and never claims to be the fix: what a move
was not tried against, :func:`moves_text` says.

**A leg cannot move alone.** Its neighbours keep their shape: one that only stretches (a leg
along the move, a riser under a lift) stays, and any other is carried with it, so no move here
turns a square route into a slanted one. The path points it names are the authored ones.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace

from typehaus.checks.mep._format import plan_inches
from typehaus.checks.mep.plumbing_common import VERTICAL_PLAN_FT
from typehaus.checks.mep.run_contacts import RunField, run_field
from typehaus.checks.mep.run_surroundings import ASKED
from typehaus.checks.mep.run_surroundings import faults as surroundings
from typehaus.checks.registry import CheckContext, shared
from typehaus.quantities import M_PER_FT, M_PER_IN

#: The grid a move is offered on, and the coarse stride that finds the first clear place.
STEP_M = M_PER_IN / 8
_STRIDE = 4
#: How far a leg is slid before the answer is "no such move": plan, elevation.
REACH_M = (24 * M_PER_IN, 24 * M_PER_IN, 12 * M_PER_IN)
#: Past the first clear place, how much further to look for one that also misses the runs.
_FURTHER_M = 6 * M_PER_IN
#: What a typed number may be off by: a place that clears only exactly there is not offered.
_HAIR_M = 0.005 * M_PER_IN
_EPS = 1e-6
#: Said once after every offer: how to read it, and what it was not tried against.
UNTRIED = ("Path points count from 1; beams, openings, fixtures and equipment were not tried. ")
_WORDS = (("east", "west"), ("north", "south"), ("raise", "lower"))


@dataclass(frozen=True)
class Track:
    """One run as resolved: its plan path and a project-frame centreline z per point."""

    kind: str
    tag: str
    path: tuple[tuple[float, float], ...]
    z: tuple[float, ...]


@dataclass(frozen=True)
class Move:
    """Path points ``first..last`` (from 0) of a run slid ``distance_m`` along one axis."""

    after: Track
    first: int
    last: int
    axis: int  # 0 east, 1 north, 2 up; ``sign`` turns it round
    sign: int
    distance_m: float
    #: What is wrong with the new place: runs it meets (still, or only then), a drain leg
    #: left too flat.
    faults: tuple[str, ...] = ()
    #: What the move pulls away from where it lands: this run's ends, other runs' ends on it.
    carries: tuple[str, ...] = ()

    @property
    def cost(self) -> tuple[int, float]:
        return len(self.faults), self.distance_m + 6 * M_PER_IN * len(self.carries)


# --- saying where ----------------------------------------------------------------------


def _authored(ctx: CheckContext, tag: str):
    by_tag = getattr(getattr(ctx.model, "plan", None), "by_tag", None)
    return by_tag(tag) if by_tag is not None else None


def authored_points(ctx: CheckContext, tag: str, path: Sequence[Sequence[float]]) -> range | None:
    """Which points of a resolved ``path`` a plan file states; None for a run nobody drew.

    The resolver adds points to some runs (the drop from a duct's end to its register), and a
    path point is counted as the plan counts it.
    """
    from typehaus.model.mep import ConduitRun, DuctRun, PipeRun

    element = _authored(ctx, tag)
    if not isinstance(element, (PipeRun, DuctRun, ConduitRun)):
        return None
    drawn = [point.xy_m for point in element.path]
    for first in range(len(path) - len(drawn) + 1):
        if all(math.dist(p, q[:2]) < _EPS
               for p, q in zip(drawn, path[first:first + len(drawn)], strict=True)):
            return range(first, first + len(drawn))
    return None


def movable(ctx: CheckContext, track: Track) -> bool:
    """Whether ``track`` has points a plan file states, to type a new number into."""
    return authored_points(ctx, track.tag, track.path) is not None


def datum(ctx: CheckContext, tag: str) -> tuple[float, str]:
    """``(z that the run's own elevations count from, the words for it)``."""
    from typehaus.model.mep import DuctRun, PipeRun

    if isinstance(_authored(ctx, tag), (PipeRun, DuctRun)):
        run = next((r for r in (*ctx.model.pipe_runs, *ctx.model.ducts) if r.tag == tag), None)
        storey = next((s for s in ctx.model.plan.storeys
                       if run is not None and s.tag == run.storey), None)
        if storey is not None:
            return storey.elevation.meters, f"from {storey.tag}"
    return 0.0, "absolute"


def elevation(ctx: CheckContext, tag: str, z_m: float) -> str:
    """A centreline height as run ``tag`` authors it: from its storey, a raceway's absolute."""
    base, words = datum(ctx, tag)
    return f"elevation {plan_inches(z_m - base)} ({words})"


def height_from(ctx: CheckContext, storey: str | None, z_m: float) -> str:
    """:func:`elevation` for something that is not a run: from the storey it stands on."""
    base = next((s.elevation.meters for s in ctx.model.plan.storeys if s.tag == storey), None)
    return (f"elevation {plan_inches(z_m)} (absolute)" if base is None
            else f"elevation {plan_inches(z_m - base)} (from {storey})")


def leg_name(ctx: CheckContext, tag: str, leg: int) -> str:
    """``leg 3 of PR-X (path points 3 to 4)``, counted as the plan counts them; a leg the
    resolver added has no points to name."""
    drawn = authored_points(ctx, tag, _resolved_path(ctx, tag))
    if drawn is None:
        return f"leg {leg + 1} of {tag}"
    if leg not in drawn or leg + 1 not in drawn:
        return f"the drop at the {'start' if leg < drawn.start else 'end'} of {tag}"
    n = leg - drawn.start + 1
    return f"leg {n} of {tag} (path points {n} to {n + 1})"


def _resolved_path(ctx: CheckContext, tag: str) -> Sequence[Sequence[float]]:
    return next((run.path for kind in ("pipe_runs", "ducts", "conduits")
                 for run in getattr(ctx.model, kind, ()) if run.tag == tag), ())


# --- sliding a leg ---------------------------------------------------------------------


def shifted(track: Track, leg: int, axis: int, by_m: float) -> Move | None:
    """``track`` with ``leg`` slid ``by_m`` along ``axis``; see :func:`slid`."""
    return slid(track, leg, leg + 1, axis, by_m)


def slid(track: Track, first: int, last: int, axis: int, by_m: float) -> Move | None:
    """``track`` with points ``first..last`` slid ``by_m`` along ``axis`` and every neighbour
    that would lose its shape carried along; None where a stretching neighbour would shrink to
    nothing."""
    path, z, count = track.path, track.z, len(track.path)

    def along(i: int, j: int) -> float | None:
        """The signed length of leg ``i -> j`` if it lies along the move, else None."""
        d = (path[j][0] - path[i][0], path[j][1] - path[i][1], z[j] - z[i])
        square = (d[1], d[0], math.hypot(d[0], d[1]))[axis]
        return d[axis] if abs(square) < _EPS < abs(d[axis]) else None

    while first > 0 and along(first - 1, first) is None:
        first -= 1
    while last < count - 1 and along(last, last + 1) is None:
        last += 1
    for i, j, toward in ((first - 1, first, by_m), (last, last + 1, -by_m)):
        if i >= 0 and j < count:
            was = along(i, j) or 0.0
            if (was + toward) * was <= 0 or abs(was + toward) < M_PER_IN / 2:
                return None
    held = range(first, last + 1)
    if axis == 2:
        after = replace(track, z=tuple(v + by_m if i in held else v for i, v in enumerate(z)))
    else:
        after = replace(track, path=tuple(
            (x + by_m * (axis == 0), y + by_m * (axis == 1)) if i in held else (x, y)
            for i, (x, y) in enumerate(path)))
    return Move(after, first, last, axis, 1 if by_m > 0 else -1, abs(by_m))


def clear_by(ctx: CheckContext, track: Track, leg: int, clears: Callable[[Track], bool], *,
             axes: Iterable[int] = (0, 1, 2), field: RunField | None = None) -> list[Move]:
    """The smallest plan move and the smallest vertical move of ``leg`` that satisfy
    ``clears``, best first; one that also misses every other run is preferred to a shorter
    one that does not. Empty where the run's points are not authored or nothing in reach does.
    """
    if not movable(ctx, track):
        return []
    element = _authored(ctx, track.tag)
    drawn = authored_points(ctx, track.tag, track.path) or range(0)
    field = field or run_field(ctx)
    best: dict[bool, Move] = {}
    for axis in axes:
        if axis == 2 and not own_heights(element):
            continue
        for sign in (1, -1):
            move = _first_clear(ctx, field, track, leg, axis, sign, clears)
            upright = axis == 2
            if move is None or move.last < drawn.start or move.first >= drawn.stop:
                continue  # nothing in it a plan states
            if (upright not in best or move.cost < best[upright].cost):
                best[upright] = move
    return sorted(best.values(), key=lambda m: m.cost)


def own_heights(element) -> bool:
    """Whether every path point has an elevation of its own to type a new number into."""
    return element.elevations is not None or (
        len(element.path) == 2 and element.start_elevation is not None
        and element.end_elevation is not None)


def _first_clear(ctx: CheckContext, field: RunField, track: Track, leg: int, axis: int,
                 sign: int, clears: Callable[[Track], bool]) -> Move | None:
    first: Move | None = None
    best: Move | None = None

    def at(steps: int) -> Move | None:
        """The move, where it clears and a hair either side of it does too."""
        by = sign * steps * STEP_M
        near = [shifted(track, leg, axis, by + hair) for hair in (0.0, _HAIR_M, -_HAIR_M)]
        if not all(m is not None and clears(m.after) for m in near):
            return None
        return None if _new_joint(field, track, near[0].after) else near[0]

    for steps in range(_STRIDE, int(REACH_M[axis] / STEP_M) + 1, _STRIDE):
        if shifted(track, leg, axis, sign * steps * STEP_M) is None:
            break
        move = at(steps)
        if move is None:
            continue
        if best is None:  # the first clear place, on the fine grid
            move = next((m for s in range(steps - _STRIDE + 1, steps)
                         if (m := at(s)) is not None), move)
        move = judged(ctx, field, track, move)
        first = first or move
        if best is None or move.cost < best.cost:
            best = move
        if not move.faults:
            return move
        if move.distance_m - first.distance_m > _FURTHER_M:
            break
    return best


def judged(ctx: CheckContext, field: RunField, before: Track, move: Move) -> Move:
    """``move`` with what it runs into and what it pulls away from written on it."""
    from typehaus.resolve.mep_soffit import duct_joint_index

    after = move.after
    met = field.met_by(after.tag, after.path, after.z)
    faults = []
    if met:
        had = field.met_by(before.tag, before.path, before.z)
        faults = [f"it {word} {', '.join(sorted(tags))}"
                  for word, tags in (("then meets", met - had), ("still meets", met & had)) if tags]
    faults += _flattened(field, before, move)
    around = surroundings(ctx, after.kind, after.tag, after.path, after.z)
    if around:
        held = _as_drawn(ctx, before)
        faults += sorted({words.replace("it then ", "it still ", 1) if key in held else words
                          for key, words in around.items()})
    carries = []
    for index, words in ((0, "start"), (len(after.path) - 1, "end")):
        if move.first <= index <= move.last and not _still_joined(field, before, after, index):
            carries.append(f"its {words} moves too")
    for tag, (path, z) in field.tracks.items():
        if tag == after.tag or len(path) < 2 or len(z) != len(path) \
                or not field.may_join((after.tag, tag)):
            continue
        if any(duct_joint_index(path[i], z[i], before.path, before.z) is not None
               and duct_joint_index(path[i], z[i], after.path, after.z) is None
               for i in (0, len(path) - 1)):
            carries.append(f"{tag} ends on it and must follow")
    return replace(move, faults=tuple(faults), carries=tuple(carries))


def _as_drawn(ctx: CheckContext, track: Track) -> dict:
    """What the run does where it is, asked once however many moves are tried."""
    return shared(ctx, f"run_moves.drawn:{track.tag}", lambda: surroundings(
        ctx, track.kind, track.tag, track.path, track.z))


def _new_joint(field: RunField, before: Track, after: Track) -> bool:
    """Whether the place reads as a fitting nobody drew: an end of either run within a
    joint's reach of the other, where that end was not. The contact there would be pardoned."""
    from typehaus.resolve.mep_soffit import duct_joint_index

    def ends_on(end: Track, i: int, path: tuple, z: tuple) -> bool:
        return duct_joint_index(end.path[i], end.z[i], path, z) is not None

    for tag, (path, z) in field.tracks.items():
        if tag == after.tag or len(path) < 2 or len(z) != len(path) \
                or not field.may_join((after.tag, tag)):
            continue
        other = Track("", tag, path, z)
        for i in (0, -1):
            if (ends_on(after, i, path, z) and not ends_on(before, i, path, z)) or (
                    ends_on(other, i, after.path, after.z)
                    and not ends_on(other, i, before.path, before.z)):
                return True
    return False


def _still_joined(field: RunField, before: Track, after: Track, index: int) -> bool:
    """An end that sat on another run and, slid along it, still does."""
    from typehaus.resolve.mep_soffit import duct_joint_index

    return any(tag != after.tag and field.may_join((after.tag, tag))
               and duct_joint_index(before.path[index], before.z[index], path, z) is not None
               and duct_joint_index(after.path[index], after.z[index], path, z) is not None
               for tag, (path, z) in field.tracks.items() if len(path) >= 2)


def _flattened(field: RunField, before: Track, move: Move) -> list[str]:
    """A drain leg the move stretches or tips under the grade it must hold."""
    least = field.drain_grades.get(before.tag)
    if least is None:
        return []
    for i in range(max(move.first - 1, 0), min(move.last + 1, len(before.path) - 1)):
        was, now = _grade(before, i), _grade(move.after, i)
        if was is not None and now is not None and now < least - 1e-6 and now < was - 1e-6:
            return [f"its leg {i + 1} is left at {now:.3f}\"/ft, under {least}\"/ft"]
    return []


def _grade(track: Track, leg: int) -> float | None:
    plan = math.dist(track.path[leg], track.path[leg + 1])
    if plan <= VERTICAL_PLAN_FT * M_PER_FT:
        return None
    return ((track.z[leg] - track.z[leg + 1]) / M_PER_IN) / (plan / M_PER_FT)


# --- saying the move -------------------------------------------------------------------


def move_text(ctx: CheckContext, move: Move) -> str:
    """One move as an instruction, and what the new place meets."""
    return f"{instruction(ctx, move)} ({notes_text(move)})"


def instruction(ctx: CheckContext, move: Move) -> str:
    """Which points, how far, which way, and what to type."""
    after = move.after
    drawn = authored_points(ctx, after.tag, _resolved_path(ctx, after.tag))
    assert drawn is not None  # a run nobody drew is never moved
    a, b = max(move.first, drawn.start), min(move.last, drawn.stop - 1)
    points = (f"point {a - drawn.start + 1} of {after.tag}" if a == b
              else f"points {a - drawn.start + 1} to {b - drawn.start + 1} of {after.tag}")
    word = _WORDS[move.axis][move.sign < 0]
    far = plan_inches(move.distance_m)
    if move.axis == 2:
        base, words = datum(ctx, after.tag)
        said, noun = f"{word} {points} {far}", "elevation"
        values, tail = [v - base for v in after.z[a:b + 1]], f" ({words})"
    else:
        said, noun = f"move {points} {far} {word}", "xy"[move.axis]
        values, tail = [p[move.axis] for p in after.path[a:b + 1]], ""
    typed = list(dict.fromkeys(plan_inches(v) for v in values))
    if len(typed) == 1:
        said += f", to {noun} {typed[0]}{tail}"
    elif len(values) <= 4:
        said += f", to {noun} {', '.join(plan_inches(v) for v in values)}{tail}"
    return said


def notes_text(move: Move) -> str:
    """What the new place meets, and what the move pulls along."""
    met = "but " + "; ".join(move.faults) if move.faults else f"clear of {ASKED}"
    return "; ".join((met, *move.carries))


def moves_text(ctx: CheckContext, moves: list[Move], what: str,
               tracks: Sequence[Track], axes: Iterable[int] = (0, 1, 2)) -> str:
    """``To <what>: <move>; or <move>.`` from the best plan move and the best vertical one of
    ``tracks``. Says so where nothing along the ``axes`` tried does it, and nothing where none
    can be moved."""
    if not any(movable(ctx, track) for track in tracks):
        return ""
    offered = [min(group, key=lambda m: m.cost) for group in (
        [m for m in moves if m.axis != 2], [m for m in moves if m.axis == 2]) if group]
    if not offered:
        rose = 2 in axes and any(own_heights(_authored(ctx, track.tag)) for track in tracks
                                 if movable(ctx, track))
        height = f" or {plan_inches(REACH_M[2])} up or down" if rose else ""
        return (f"Sliding that leg alone does not {what} within {plan_inches(REACH_M[0])} in "
                f"plan{height}: it wants another lane. ")
    offered.sort(key=lambda m: m.cost)
    return (f"To {what}: {'; or '.join(move_text(ctx, m) for m in offered)}. {UNTRIED}")


def with_moves(moves: str, otherwise: str) -> str:
    """The check's own advice after the moves, as one sentence following another."""
    if not moves or not otherwise:
        return (moves or otherwise).strip()
    if otherwise.startswith("none "):  # "none needed beyond …" is not another way out
        return f"{moves}{otherwise[0].upper()}{otherwise[1:]}"
    return f"{moves}Or {otherwise[0].lower()}{otherwise[1:]}"
