"""Pre-framing ConstructionRule application pass (#45).

``ConstructionRule`` objects are typed, pre-resolve declarations of the physical *returns*
the junction solver leaves for framing/take-off — the membrane / foam / liner / masonry lap
that actually closes a resolved junction (a PT sill where framed walls — or a joisted deck —
land on concrete, the sauna liner wrapping onto the centre concrete wall, the exterior
foundation foam turning a corner for thermal continuity, the masonry guard's corner
return) — or, where a rule names no junction at all, a *field* of material a resolved
element leaves for the trades (the resilient channel one room's ceiling membrane hangs
on). They are *authored* on ``PlanModel.construction_rules``.

This pass runs once, after the envelope is resolved and **before final framing** (so the
returns are construction geometry, not documentation), and for each rule:

* records a :class:`ResolvedConstructionReturn` carrying the return's geometry (outline, z
  range, thickness, length), the take-off quantity and the overlay metadata (element tags,
  lap / sealant / flashing / thermal-continuity) a detail recipe binds to.

The record is documentation + take-off, **not** render geometry: a correctly-placed return
duplicates the mitred ``ResolvedLayer.polygon`` the host wall already draws, so no
``ResolvedSolid`` is emitted (that only ever produced z-fighting prisms in 3D and phantom
concrete rectangles in the sections). The one exception is a sill plate nothing frames —
under a rim band or a wall framed above the pour — which ``resolve/sill_solids`` draws.
``model.construction_returns`` is serialized to ``model.json`` and emitted as an
``IfcCovering`` directly.

It is declarative: a ``ConstructionRule.applies_to`` predicate selects *where* the return
lands via the finders registered in ``_FINDERS``. It never mutates a resolved wall polygon
or a framing member — a Transition documents the return post-resolve (``documents_rules``),
keyed to the ordinary boundary condition the return names in ``condition_key``.

The finders themselves live one module out — ``construction_sills`` (plate returns),
``construction_corners`` (layers turning a corner) and ``construction_ceiling`` (the
channel field), over the shared readings in ``construction_assemblies`` and
``construction_geometry``. What stays here is the registry and the dispatcher: the whole
pass is "look up ``applies_to``, run the finder, record what it yields".
"""

from __future__ import annotations

from typehaus.findings import Finding
from typehaus.model.plan import PlanModel
from typehaus.resolve.construction_ceiling import _find_ceiling_channel
from typehaus.resolve.construction_corners import (
    _find_foundation_foam_return,
    _find_porch_masonry_return,
    _find_sauna_liner_return,
)
from typehaus.resolve.construction_rim import (
    RIM_BATT,
    _find_rim_cavity_batt,
    _find_rim_cavity_foam,
    deck_tags,
)
from typehaus.resolve.construction_sills import (
    _find_framed_on_concrete,
)
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.sill_solids import sill_solids
from typehaus.resolve.unknown_names import unknown_name

# Registry: applies_to predicate -> finder. Adding a rule/finder here is all that a new
# declarative return needs; an unknown predicate is an ERROR.
_FINDERS = {
    "wall:framed_on_concrete": _find_framed_on_concrete,
    "wall:foundation_foam_return": _find_foundation_foam_return,
    "wall:porch_masonry_return": _find_porch_masonry_return,
    "wall:sauna_liner_return": _find_sauna_liner_return,
    "floor:ceiling_channel": _find_ceiling_channel,
    "wall:rim_cavity_foam": _find_rim_cavity_foam,
    RIM_BATT: _find_rim_cavity_batt,
}


def apply_construction_rules(model: ResolvedModel) -> list[Finding]:
    """Apply ``PlanModel.construction_rules`` to the resolved model, pre-framing.

    Appends each matched return's record to ``model.construction_returns``. Records only —
    never mutates a resolved wall or framing member, and emits a ``ResolvedSolid`` only for an
    otherwise undrawn sill (see the module docstring). A rule no finder answers is reported.
    """
    plan: PlanModel = model.plan
    findings: list[Finding] = []
    for rule in plan.library.construction_rules:
        finder = _FINDERS.get(rule.applies_to)
        if finder is None:
            findings.append(unknown_name(
                "integrity.construction_rule", rule, None, "predicate (applies_to)",
                rule.applies_to, _FINDERS, "the rule adds nothing"))
            continue
        if rule.applies_to == RIM_BATT and rule.scope_ref not in deck_tags(model):
            findings.append(unknown_name(
                "integrity.construction_rule", rule, None, "floor deck (scope_ref)",
                rule.scope_ref, deck_tags(model), "the rule adds no batt"))
            continue
        for ret in finder(model, rule):
            model.construction_returns.append(ret)
    model.solids.extend(sill_solids(model))
    return findings


__all__ = [
    "apply_construction_rules",
    # Re-exported so the finder registry and its entries stay addressable from the module
    # every caller and test already imports.
    "_FINDERS",
    "_find_ceiling_channel",
    "_find_foundation_foam_return",
    "_find_framed_on_concrete",
    "_find_porch_masonry_return",
    "_find_rim_cavity_batt",
    "_find_rim_cavity_foam",
    "_find_sauna_liner_return",
]
