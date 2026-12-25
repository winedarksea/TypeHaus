"""Write the ``Library`` rows a plan names onto its elements, once, at load.

After this an element reads as if its layers and catalog facts were authored on it, so no
resolver or check looks a lining or an opening's data up by name.
"""

from __future__ import annotations

from typehaus.findings import Finding, Severity
from typehaus.model.base import Element
from typehaus.model.library_rows import OpeningData
from typehaus.model.plan import PlanModel
from typehaus.model.spatial import Room

_OPENING_FIELDS = tuple(f for f in OpeningData.model_fields if f != "opening_ref")


def apply_library_refs(plan: PlanModel, findings: list[Finding]) -> PlanModel:
    linings = {row.tag: row.layers for row in plan.library.linings}

    def lining(ref: str, tag: str) -> tuple | None:
        if ref not in linings:
            findings.append(_finding(
                "loader.unknown_lining", tag,
                f"{tag} names lining {ref!r}, which library.linings does not define",
                f"add NamedLining(tag={ref!r}, ...) or correct the reference"))
        return linings.get(ref)

    def room(el: Room) -> dict[str, object]:
        update: dict[str, object] = {}
        for field in ("wall_lining", "ceiling_lining"):
            ref = getattr(el, f"{field}_ref")
            if ref is not None and (layers := lining(ref, el.tag)) is not None:
                update |= {field: layers, f"{field}_ref": None}
        if any(x.lining_ref is not None for x in el.wall_lining_exceptions):
            update["wall_lining_exceptions"] = tuple(
                x if x.lining_ref is None or (layers := lining(x.lining_ref, x.tag)) is None
                else x.model_copy(update={"lining": layers, "lining_ref": None})
                for x in el.wall_lining_exceptions)
        return update

    updates: dict[str, dict[str, object]] = {}
    for row in plan.library.opening_data:
        opening = plan.by_tag(row.opening_ref)
        if opening is None:
            # Deleting the opening in the editor leaves this row behind, in a file the editor
            # does not write: warn, and the rest of the house still loads.
            findings.append(_finding(
                "loader.opening_data", row.opening_ref,
                f"library.opening_data names opening {row.opening_ref!r}, which the plan does "
                "not have; the row is unused", "delete the row, or correct its opening_ref",
                Severity.WARN))
            continue
        for field in _OPENING_FIELDS:
            value = getattr(row, field)
            if value is None:
                continue
            why = _refusal(opening, row.opening_ref, field,
                           field in updates.get(row.opening_ref, {}))
            if why is None:
                updates.setdefault(row.opening_ref, {})[field] = value
            else:
                findings.append(_finding("loader.opening_data", row.opening_ref, why,
                                         "correct or delete the library.opening_data row"))

    elements = {}
    for storey, group in plan.elements.items():
        items = []
        for el in group:
            update = {**updates.get(el.tag, {}), **(room(el) if isinstance(el, Room) else {})}
            items.append(el.model_copy(update=update) if update else el)
        elements[storey] = tuple(items)
    return plan.model_copy(update={"elements": elements})


def _refusal(opening: Element, tag: str, field: str, given: bool) -> str | None:
    if field not in type(opening).model_fields:
        return (f"library.opening_data gives {tag} a {field}, which a "
                f"{opening.element_kind} does not have")
    if given or getattr(opening, field) is not None:
        return f"{tag}'s {field} is stated twice, and one is in library.opening_data"
    return None


def _finding(check_id: str, tag: str, message: str, hint: str,
             severity: Severity = Severity.ERROR) -> Finding:
    return Finding(severity=severity, check_id=check_id, message=message,
                   element_tags=(tag,), fix_hint=hint)
