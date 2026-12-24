"""A wall's references that name nothing, reported where the wall is dropped or centred."""

from __future__ import annotations

from typing import Any

from typehaus.findings import Finding
from typehaus.model.plan import PlanModel
from typehaus.resolve.coatings import coating_tags
from typehaus.resolve.unknown_names import unknown_name
from typehaus.resolve.wall_alignment import face_roles, is_centred, named_face


def wall_reference_findings(plan: PlanModel, wall: Any, storey: str, nodes: dict[str, object],
                            lining: tuple | None) -> list[Finding]:
    """An ERROR for each node, assembly and alignment face ``wall`` names that is not there."""
    dropped = "the wall is not built, nor anything it hosts"
    findings = [unknown_name("integrity.unknown_node", wall, storey, "node", tag, nodes, dropped)
                for tag in dict.fromkeys((wall.start_node, wall.end_node)) if tag not in nodes]
    assembly = plan.library.resolve_assembly(wall.assembly)
    if assembly is None:
        known = (entry.tag for entry in plan.library.assemblies)
        return [*findings, unknown_name("integrity.wall_assembly", wall, storey, "assembly",
                                        wall.assembly, known, dropped)]
    if is_centred(wall.alignment):
        return findings
    from typehaus.resolve.topology import _added_thicknesses

    stack = [*(assembly.default_lining if lining is None else lining), *assembly.layers]
    added = _added_thicknesses(stack, coating_tags(plan.library))
    if named_face(added, wall.alignment.role, assembly.interfaces) is None:
        findings.append(unknown_name(
            "integrity.wall_alignment", wall, storey, "face", wall.alignment.role,
            face_roles(added, assembly.interfaces), "the wall is centred on its nodes instead"))
    return findings
