"""The makeup-air openings a plan draws: Registers whose type states ``makeup_air``.

One is an outdoor-air run authored from its hood inward, ending at the Register that names it
in ``duct_ref``. The run's diameter is the opening's size. ``code.MN_1346_0501_makeup_air``
grades the size, and counts one only on an outdoor-air run that starts outdoors; the hood is
graded with the other intakes by ``mep.erv_outdoor_terminals``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from typehaus.checks.mep.duct_connectivity import point_outdoors
from typehaus.model.enums import DuctSystem

if TYPE_CHECKING:
    from typehaus.checks.registry import CheckContext


@dataclass(frozen=True)
class MakeupOpening:
    register: Any
    kind: str  # RegisterType.makeup_air
    duct: Any | None  # the resolved run, None where duct_ref names none
    fault: str = ""   # why it brings in no outdoor air; "" where it does

    @property
    def tag(self) -> str:
        return self.register.tag


def makeup_openings(ctx: CheckContext) -> list[MakeupOpening]:
    kinds = {t.tag: t.makeup_air for t in ctx.plan.library.register_types if t.makeup_air}
    if not kinds:
        return []
    ducts = {d.tag: d for d in ctx.model.ducts}
    return [MakeupOpening(el, kinds[el.type_ref], duct := ducts.get(el.duct_ref),
                          _fault(ctx, duct))
            for el in ctx.plan.all_elements()
            if el.element_kind == "Register" and el.type_ref in kinds]


def _fault(ctx: CheckContext, duct: Any | None) -> str:
    if duct is None:
        return "ends no DuctRun"
    if duct.system != DuctSystem.OUTDOOR_AIR.value:
        return f"ends {duct.tag}, a {duct.system.replace('_', ' ')} run and not an outdoor-air one"
    if not duct.path or not point_outdoors(ctx, duct.path[0]):
        return f"ends {duct.tag}, which starts inside the house"
    return ""


def makeup_ducts(ctx: CheckContext) -> dict[str, str]:
    """Each makeup-air run's tag and what its opening is."""
    return {o.duct.tag: o.kind for o in makeup_openings(ctx) if o.duct is not None}
