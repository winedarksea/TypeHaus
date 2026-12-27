"""One run's pressure drop: friction, turns and in-line dampers, whole or by the stretch.

Split out of ``erv_static.py`` for size. Joints with other runs are ``erv_junctions.py``.
"""

from __future__ import annotations

from typehaus.checks.mep.erv_static_terms import (
    damper_drop_in_wg,
    elbow_loss_sum,
    product_for,
    turn_points,
    velocity_pressure_in_wg,
)
from typehaus.checks.registry import CheckContext
from typehaus.quantities import M_PER_IN
from typehaus.resolve import duct_sizing


class _Leg:
    """One run's contribution: its pressure drop, or the reason there isn't one."""

    __slots__ = ("tag", "drop_in_wg", "gap")

    def __init__(self, tag: str, drop_in_wg: float | None, gap: str | None) -> None:
        self.tag, self.drop_in_wg, self.gap = tag, drop_in_wg, gap


def _rect_drop(ctx: CheckContext, duct, elbows: int) -> _Leg:
    """A rectangular run at its Huebscher equivalent diameter and its gauge row's ε.

    The row is ``duct_sizing.rectangular_row`` (material, smallest ``max_side`` covering the
    larger side). A row with no ``roughness_m`` is a gap by the (material, W x D) pair. No
    rectangular elbow C table exists, so turns take the row's ``bend_equivalent_length``, and
    a turn with none authored is a gap, not a free bend.
    """
    width, depth = duct.width_m, duct.depth_m
    pair = (f"{duct.material or 'no material'}, "
            f"{(width or 0.0) / M_PER_IN:.1f}x{(depth or 0.0) / M_PER_IN:.1f}\"")
    row = (duct_sizing.rectangular_row(ctx.plan.library, duct.material, width, depth)
           if width and depth else None)
    if row is None or row.roughness_m is None:
        return _Leg(duct.tag, None, f"no rectangular DuctProductType with a roughness_m for "
                                    f"({pair})")
    if duct.design_cfm is None:
        return _Leg(duct.tag, None, "the run states no design_cfm")
    if elbows and row.bend_equivalent_length is None:
        return _Leg(duct.tag, None, f"{elbows} turn(s) on a rectangular run: no rectangular "
                    f"elbow C table exists and {row.tag} states no bend_equivalent_length")
    bend_m = row.bend_equivalent_length.meters if row.bend_equivalent_length else 0.0
    return _Leg(duct.tag, duct_sizing.leg_drop_in_wg(
        duct.design_cfm, duct_sizing.equivalent_diameter_m(width, depth), row.roughness_m,
        duct.length_m + elbows * bend_m), None)


def _duct_drop(ctx: CheckContext, duct, elbows: int) -> _Leg:
    """The run's friction and turns, plus its in-line dampers fully open."""
    leg = _run_drop(ctx, duct, elbows)
    if leg.drop_in_wg is None:
        return leg
    damper, gaps = damper_drop_in_wg(ctx, duct, duct.design_cfm)
    if gaps:
        return _Leg(duct.tag, None, "; ".join(gaps))
    return _Leg(duct.tag, leg.drop_in_wg + damper, None)


def _run_drop(ctx: CheckContext, duct, elbows: int) -> _Leg:
    """Darcy-Weisbach over developed length plus the elbows' equivalent length."""
    if duct.lining:  # no sourced liner roughness, and the bore is not the section
        return _Leg(duct.tag, None, "lined run: friction is not graded")
    diameter_m = getattr(duct, "diameter_m", None)
    if diameter_m is None and duct.material is not None:
        return _rect_drop(ctx, duct, elbows)
    product = product_for(ctx, duct.material, diameter_m)
    if product is None:
        return _Leg(duct.tag, None,
                    f"no DuctProductType for ({duct.material or 'no material'}, "
                    f"{(diameter_m or 0.0) / M_PER_IN:.1f}\")")
    if duct.design_cfm is None:
        return _Leg(duct.tag, None, "the run states no design_cfm")
    bend_m = (product.bend_equivalent_length.meters
              if product.bend_equivalent_length is not None else 0.0)
    # The house's bought elbows' C x K (#114) replaces the row's equivalent length.
    c = elbow_loss_sum(ctx, duct)
    effective_m = duct.length_m + (0.0 if c is not None else elbows * bend_m)
    bore = product.bore_diameter.meters
    return _Leg(duct.tag, duct_sizing.leg_drop_in_wg(
        duct.design_cfm, bore, product.roughness_m, effective_m) + (c or 0.0)
        * velocity_pressure_in_wg(duct.design_cfm, bore), None)


def _stretch_drop(ctx: CheckContext, duct, nodes: list, trunks: list
                  ) -> tuple[float, float, str] | None:
    """``(drop over the stretches walked, drop of the whole run, label)``, or None.

    The whole-run figure is recomputed by the same per-turn sum, so the swap is like for
    like; None (charge it whole) wherever a number is missing (``erv_segments``).
    """
    from typehaus.checks.mep.erv_segments import run_length, station, stretches

    spans = stretches(ctx, duct, nodes, nodes.index(("T", duct.tag)), trunks)
    if not spans or duct.lining:
        return None
    diameter_m = getattr(duct, "diameter_m", None)
    if diameter_m is not None:
        product = product_for(ctx, duct.material, diameter_m)
        if product is None or product.roughness_m is None:
            return None
        bore, rough, bend = (product.bore_diameter.meters, product.roughness_m,
                             product.bend_equivalent_length)
    else:
        row = (duct_sizing.rectangular_row(ctx.plan.library, duct.material, duct.width_m,
                                           duct.depth_m) if duct.width_m else None)
        if row is None or row.roughness_m is None:
            return None
        bore = duct_sizing.equivalent_diameter_m(duct.width_m, duct.depth_m)
        rough, bend = row.roughness_m, row.bend_equivalent_length
    turns = [station(duct, p)[0] for p in turn_points(ctx, duct)]
    length = run_length(duct)

    def drop(lo: float, hi: float, cfm: float) -> float | None:
        def keep(point, lo=lo, hi=hi) -> bool:
            return lo <= station(duct, point)[0] < hi
        inside = sum(1 for at in turns if lo <= at < hi)
        c = elbow_loss_sum(ctx, duct, keep) if diameter_m is not None else None
        if c is None and inside and bend is None:
            return None
        bends = 0.0 if c is not None or not inside else inside * bend.meters
        effective = min(hi, length) - max(lo, 0.0) + bends
        damper, gaps = damper_drop_in_wg(ctx, duct, cfm, keep)
        if gaps:
            return None
        return duct_sizing.leg_drop_in_wg(cfm, bore, rough, effective) + (c or 0.0) \
            * velocity_pressure_in_wg(cfm, bore) + damper

    walked = [drop(lo, hi, q) for lo, hi, q in spans]
    whole = drop(-1.0, length + 1.0, duct.design_cfm)  # every turn, ends included
    if whole is None or any(d is None for d in walked):
        return None
    label = ", ".join(f"{(hi - lo) / M_PER_IN / 12:.1f} ft at {q:.0f} cfm"
                      for lo, hi, q in spans)
    return sum(walked), whole, label
