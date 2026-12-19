"""Shared helpers for the plumbing check family.

The plumbing checks are split along their own topic bands into
``plumbing_supply``/``plumbing_dwv``/``plumbing_concrete``. What every band uses lives here
rather than being copied three ways.
"""

from __future__ import annotations

from typehaus.checks._authoring import advisory, not_applicable, unknown
from typehaus.findings import Finding, Result
from typehaus.model.enums import Service

_M_TO_FT = 3.280839895

#: Plan length, in feet, under which a drain segment is a vertical drop rather than a leg
#: with a grade. ``mep.drain_slope`` skips those (a stack holds no slope) and
#: ``mep.drain_offset_geometry`` exempts them (a stack cannot be too steep); the two rules
#: are complements of each other and must agree exactly about which segments exist, so the
#: tolerance is one constant rather than two literals.
VERTICAL_PLAN_FT = 1e-6


def _advisory_fail(cid: str, msg: str, tags: tuple[str, ...],
                   code: str | None = None) -> Finding:
    # Advisory findings never carry ERROR severity — that severity is reserved for
    # hard blockers, and permit.py's integrity gate treats any ERROR as a permit-set
    # blocker regardless of check_id.
    return advisory(cid, msg, tags, Result.FAIL, code=code)



_DRAIN = (frozenset({Service.DRAIN}), frozenset({"drain"}), "drainage")
_WATER = (frozenset({Service.WATER_HOT, Service.WATER_COLD}),
          frozenset({"water_hot", "water_cold"}), "water supply")
_PLUMBING = (_DRAIN[0] | _WATER[0], _DRAIN[1] | _WATER[1], "plumbing")


def no_drainage(ctx, cid: str, code: str | None = None) -> list[Finding]:
    return _unplumbed(ctx, cid, *_DRAIN, code)


def no_water(ctx, cid: str, code: str | None = None) -> list[Finding]:
    return _unplumbed(ctx, cid, *_WATER, code)


def no_plumbing(ctx, cid: str, code: str | None = None) -> list[Finding]:
    return _unplumbed(ctx, cid, *_PLUMBING, code)


def _unplumbed(ctx, cid: str, services: frozenset, systems: frozenset, label: str,
               code: str | None) -> list[Finding]:
    """The verdict of a plumbing rule that found nothing to grade.

    Silent ([]) once a run of ``systems`` exists: the rule's own walk answered. Otherwise
    N/A only from positive absence (nothing placed needs ``services``), else UNKNOWN: the
    plumbing is not drawn yet.
    """
    if any(run.system in systems for run in ctx.model.pipe_runs):
        return []
    code = code or "MN Plumbing Code (ch. 4714)"
    library = ctx.plan.library
    types = {t.tag: t for t in (*library.fixture_types, *library.appliance_types,
                                *library.equipment_types)}
    users = sorted(e.tag for e in ctx.plan.all_elements()
                   if e.element_kind in ("Fixture", "Appliance", "Equipment")
                   and getattr(types.get(getattr(e, "type_ref", None) or ""), "needs",
                               frozenset()) & services)
    if users:
        more = ", ..." if len(users) > 4 else ""
        return [unknown(cid, f"{len(users)} element(s) need {label} "
                             f"({', '.join(users[:4])}{more}) but no {label} run is modelled",
                        tuple(users), code=code)]
    return [not_applicable(cid, f"no {label} run and no fixture, appliance or equipment "
                                f"that needs {label}", code=code)]
