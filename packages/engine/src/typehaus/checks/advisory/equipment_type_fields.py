"""A fact stated on a machine type of the wrong kind: a battery capacity on a plenum.

``EquipmentType`` is one record for every kind, so nothing refuses such a field, and no check
that reads it by kind will ever see it. Advisory: either the field or the kind is a slip.
"""

from __future__ import annotations

from typehaus.checks._authoring import not_applicable, passed, recommendation
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.equipment_fields import FIELD_KINDS

CID = "advisory.equipment_type_fields"


@check(Tier.ADVISORY, CID)
def equipment_type_fields(ctx: CheckContext) -> list[Finding]:
    types = {t.tag: t for t in ctx.plan.library.equipment_types}
    kinds = {tag: {t.kind} if t.kind is not None else set() for tag, t in types.items()}
    for element in ctx.plan.all_elements():
        if element.element_kind == "Equipment" and element.type_ref in kinds:
            kinds[element.type_ref].add(element.kind)
    graded = {tag: found for tag, found in kinds.items() if found}
    if not graded:
        return [not_applicable(CID, "no equipment type is placed or states its kind", ())]
    out: list[Finding] = []
    for tag, found in sorted(graded.items()):
        product = types[tag]
        for field, fits in FIELD_KINDS.items():
            if (getattr(product, field) != type(product).model_fields[field].default
                    and not found & fits):
                is_a = " or ".join(sorted(kind.value.replace("_", " ") for kind in found))
                out.append(recommendation(
                    CID, f"ADVISORY — {tag} states {field}, which says nothing about a {is_a}; "
                         f"no check reads it there", (tag,),
                    fix=f"drop {field}, or correct the kind"))
    return out or [passed(CID, f"{len(graded)} equipment types state only facts that fit "
                               "their kind", ())]
