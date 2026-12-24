"""A wall's references that name nothing, reported where the wall is dropped."""

from __future__ import annotations

from typing import Any

from typehaus.findings import Finding
from typehaus.model.plan import PlanModel
from typehaus.resolve.unknown_names import unknown_name


def wall_reference_findings(plan: PlanModel, wall: Any, storey: str, nodes: dict[str, object],
                            ) -> list[Finding]:
    """An ERROR for each node and assembly ``wall`` names that is not there."""
    dropped = "the wall is not built, nor anything it hosts"
    findings = [unknown_name("integrity.unknown_node", wall, storey, "node", tag, nodes, dropped)
                for tag in dict.fromkeys((wall.start_node, wall.end_node)) if tag not in nodes]
    assembly = plan.library.resolve_assembly(wall.assembly)
    if assembly is None:
        known = (entry.tag for entry in plan.library.assemblies)
        return [*findings, unknown_name("integrity.wall_assembly", wall, storey, "assembly",
                                        wall.assembly, known, dropped)]
    return findings
