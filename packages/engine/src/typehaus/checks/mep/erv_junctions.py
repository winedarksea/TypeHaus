"""What a path loses at the tees and take-offs it crosses, in total pressure (in. w.g.).

A run that ends on another run (a stock tee, a take-off) has no box curve to pay, so the
joint itself is charged. No tee maker publishes a loss for both air sides, so this is the
one-dimensional momentum balance on a 90 degree branch of a constant main (hand-worked in
``houses/catlin/notes/erv_static_budget.md`` section 10.35). With velocity pressures ``m``
(main, machine side), ``f`` (main, far side) and ``b`` (branch):

=========  ======================  ==========================
air side   path leaves by branch   path runs through the main
=========  ======================  ==========================
extract    m - 2f + b              m - f
supply     m + b/2                 (sqrt m - sqrt f)^2
=========  ======================  ==========================

Never below zero: a gain on one path is not credited. Taps at one station (a cross) are one
junction. An end-to-end joint is a coupling or a reducer and is not charged here.
"""

from __future__ import annotations

import math

from typehaus.checks.mep.erv_landings import _end_host
from typehaus.checks.mep.erv_segments import _ends, _tap_on, run_length, station
from typehaus.checks.mep.erv_static_terms import product_for, velocity_pressure_in_wg
from typehaus.checks.registry import CheckContext
from typehaus.resolve.mep_soffit import DUCT_JOINT_TOLERANCE_M


def _pressure(ctx: CheckContext, duct, cfm: float) -> float:
    """Velocity pressure on the true flow area (a rectangle by its own, not its friction De)."""
    if duct.diameter_m is None:
        bore = math.sqrt(4.0 * duct.width_m * duct.depth_m / math.pi)
    else:
        product = product_for(ctx, duct.material, duct.diameter_m)
        bore = product.bore_diameter.meters if product is not None else duct.diameter_m
    return velocity_pressure_in_wg(cfm, bore)


def branch_loss(main: float, far: float, branch: float, extract: bool) -> float:
    return max(0.0, main - 2.0 * far + branch) if extract else main + 0.5 * branch


def through_loss(main: float, far: float, extract: bool) -> float:
    return max(0.0, main - far) if extract else (math.sqrt(main) - math.sqrt(far)) ** 2


def _meets(run, other) -> float | None:
    """Station (0 or length) of the end of ``run`` that lies on ``other``, else None."""
    for end, at in zip(_ends(run), (0.0, run_length(run)), strict=True):
        if station(other, end)[1] <= DUCT_JOINT_TOLERANCE_M:
            return at
    return None


def _entry(ctx: CheckContext, run, before) -> tuple[float, bool]:
    """``(station the path enters run at, whether that is a side entry)`` from the machine."""
    if before is not None:
        at = _meets(run, before)
        if at is not None:
            return at, False
        tap = _tap_on(run, before)
        if tap is not None:
            return tap, True
    for index, at in ((0, 0.0), (-1, run_length(run))):
        if _end_host(ctx, run, index)[0] is not None:
            return at, False
    return 0.0, False


def _taps(run, members: list, entry: float) -> list[tuple[float, list]]:
    """``[(station, [runs])]`` tapping ``run``, those within one joint tolerance grouped."""
    found = sorted(((at, other) for other in members if other is not run and other.design_cfm
                    and (at := _tap_on(run, other)) is not None and abs(at - entry)
                    > DUCT_JOINT_TOLERANCE_M), key=lambda item: (item[0], item[1].tag))
    out: list[tuple[float, list]] = []
    for at, other in found:
        if out and at - out[-1][0] <= DUCT_JOINT_TOLERANCE_M:
            out[-1][1].append(other)
        else:
            out.append((at, [other]))
    return out


def junction_losses(ctx: CheckContext, path: list, members: list,
                    extract: bool) -> tuple[float, list[str]]:
    """``(in. w.g., terms)`` over ``path``, the runs in order from the machine outward."""
    total, terms = 0.0, []

    def charge(loss: float, label: str) -> None:
        nonlocal total
        if loss > 0.0:
            total += loss
            terms.append(f"{label} {loss:.3f}\"")

    for k, run in enumerate(path):
        if not run.design_cfm:
            continue
        nxt = path[k + 1] if k + 1 < len(path) else None
        entry, side = _entry(ctx, run, path[k - 1] if k else None)
        if side:  # the feed enters by the side: its whole velocity head turns
            feed = path[k - 1]
            charge(_pressure(ctx, feed, feed.design_cfm), f"tee {feed.tag} into {run.tag}")
        length = run_length(run)
        leaves = _tap_on(run, nxt) if nxt is not None else None
        exit_at = leaves if leaves is not None else (
            _meets(run, nxt) if nxt is not None and _meets(run, nxt) is not None
            else length - entry if not side else length)
        outward = exit_at >= entry
        flow, taps = run.design_cfm, _taps(run, members, entry)
        ahead = [t for t in taps if (t[0] > entry) == outward]
        for at, others in ahead if outward else reversed(ahead):
            far = max(0.0, flow - sum(o.design_cfm for o in others))
            main_vp, far_vp = _pressure(ctx, run, flow), _pressure(ctx, run, far)
            if leaves is not None and any(o is nxt for o in others):
                charge(branch_loss(main_vp, far_vp, _pressure(ctx, nxt, nxt.design_cfm),
                                   extract), f"tee {nxt.tag} off {run.tag}")
                break
            if abs(at - entry) > abs(exit_at - entry) + DUCT_JOINT_TOLERANCE_M:
                break
            charge(through_loss(main_vp, far_vp, extract), f"past {others[0].tag}'s tap")
            flow = far
    return total, terms
