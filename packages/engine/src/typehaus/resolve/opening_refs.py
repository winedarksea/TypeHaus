"""An opening's references that name nothing: its type, and the node it is measured from.
Also an arched head in a wall whose framing is not cut to the curve."""

from __future__ import annotations

from typing import Any

from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import LayerFunction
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
    if opening.arch is not None and wall is not None and _framed(plan, wall):
        findings.append(Finding(
            severity=Severity.WARN, check_id="integrity.arch_host", result=Result.UNKNOWN,
            message=(f"{opening.tag} has an arched head in {wall.tag}, a framed wall: its studs, "
                     "header and sheathing are framed square, with nothing under the curve"),
            element_tags=(opening.tag, wall.tag),
            fix_hint="leave out arch and have the curve built down from a square opening, or "
                     "host it on masonry or concrete"))
    return findings


def _framed(plan: PlanModel, wall: Any) -> bool:
    assembly = plan.library.resolve_assembly(wall.assembly)
    return assembly is not None and any(
        layer.function is LayerFunction.STRUCTURE and layer.framing is not None
        for layer in assembly.layers)
