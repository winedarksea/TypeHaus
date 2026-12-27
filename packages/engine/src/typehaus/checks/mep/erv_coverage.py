"""What the static budget could not put on any graded path, by name: a gap, never a silence.

A forgotten register or ``duct_ref`` would otherwise make a long branch free, and the
delivered flow (which a code check reads) would come off the paths that happened to be drawn.
"""

from __future__ import annotations

from typehaus.checks.mep.erv_landings import _end_host
from typehaus.checks.mep.erv_routes import TrunkRoutes
from typehaus.checks.mep.erv_static_terms import type_for
from typehaus.checks.registry import CheckContext


def coverage_gaps(ctx: CheckContext, side: str, runs: list, landings: dict[str, str],
                  ancestors: dict[str, list[str]], routes: TrunkRoutes) -> list[str]:
    """One air side's gaps: no path at all, a run on no path, a register with no loss."""
    registers: dict[str, list] = {}
    for element in ctx.plan.all_elements():
        if element.element_kind == "Register" and element.duct_ref:
            registers.setdefault(element.duct_ref, []).append(element)
    ended = {duct.tag for duct in runs if duct.tag in landings and (
        duct.tag in registers or _ends_in_other_equipment(ctx, duct, landings[duct.tag]))}
    paths = (*routes.to_plenum.values(), *(route for _, route in routes.to_terminal),
             *(route for _, route in routes.to_equipment))
    if not (ended or routes.to_terminal or routes.to_equipment):
        return [f"no {side} duct reaches a register or other equipment, so that air side has "
                "no path to grade"]
    # An outdoor leg and a run the walk never reached already ride on every path of the side.
    covered = {*ended, *routes.outdoor, *routes.unrouted, *(tag for path in paths for tag in path)}
    covered |= {up for tag in ended for up in ancestors.get(tag, ())}
    gaps = [f"{duct.tag} ends at no register, plenum, hood or equipment, so its path is not in "
            "the budget: name it in the register's duct_ref, or end it on what it serves"
            for duct in runs if duct.tag not in covered]
    for duct in runs:
        for register in registers.get(duct.tag, ()):
            product = type_for(ctx, register.type_ref, "register_types")
            if not getattr(product, "static_loss_pa_at_cfm", None):
                gaps.append(f"{register.tag} on {duct.tag}: its type states no "
                            "static_loss_pa_at_cfm, so the terminal's loss is unread")
            elif not (getattr(register, "design_cfm", None) or duct.design_cfm):
                gaps.append(f"{register.tag} on {duct.tag}: no design_cfm to read its loss at")
    return gaps


def _ends_in_other_equipment(ctx: CheckContext, duct, plenum: str) -> bool:
    return any(_end_host(ctx, duct, index)[0] not in (None, plenum) for index in (0, -1))
