"""An opening's references that name nothing: its type, and the node it is measured from."""

from __future__ import annotations

from typing import Any

from typehaus.findings import Finding
from typehaus.model.plan import PlanModel
from typehaus.resolve.unknown_names import unknown_name


def opening_reference_findings(plan: PlanModel, opening: Any, storey: str) -> list[Finding]:
    """An ERROR for a door or window type the library has not, and for a ``from_node`` that is
    neither end of the host wall. Both still resolve, on a placeholder size and the start node."""
    findings: list[Finding] = []
    if opening.element_kind != "RoughOpening":
        door = opening.element_kind == "Door"
        known = [t.tag for t in (plan.library.door_types if door else plan.library.window_types)]
        if opening.type_ref not in known:
            findings.append(unknown_name(
                "integrity.unknown_opening_type", opening, storey,
                f"{opening.element_kind.lower()} type", opening.type_ref, known,
                "a 0.9 m x 2.0 m placeholder is drawn"))
    wall = plan.by_tag(opening.host)
    position = opening.position
    if (position.mode != "centered" and wall is not None
            and position.node not in (wall.start_node, wall.end_node)):
        findings.append(unknown_name(
            "integrity.opening_node", opening, storey, f"end node of wall {wall.tag}",
            position.node, (wall.start_node, wall.end_node),
            f"it is measured from {wall.start_node} instead"))
    return findings
