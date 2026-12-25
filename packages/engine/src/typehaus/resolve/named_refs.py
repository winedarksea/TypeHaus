"""A deck's openings and a room or wall's roof, named by a tag nothing carries: an ERROR each.

Every reader skips such a tag, so the floor stayed whole and the ceiling or wall top went flat.
"""

from __future__ import annotations

from typehaus.findings import Finding
from typehaus.model.elements import Wall
from typehaus.model.floors import FloorOpening, FloorSystem
from typehaus.model.plan import PlanModel
from typehaus.model.refs import FollowRoof, ToRoof
from typehaus.model.slabs import Slab
from typehaus.model.spatial import Roof, Room
from typehaus.resolve.unknown_names import unknown_name


def named_ref_findings(plan: PlanModel) -> list[Finding]:
    """Every such reference on every storey."""
    holes = {e.tag for e in plan.instances_of(FloorOpening)}
    roofs = {e.tag for e in plan.instances_of(Roof)}
    findings: list[Finding] = []
    for storey in plan.storeys:
        for element in plan.storey_elements(storey.tag):
            if isinstance(element, FloorSystem | Slab):
                findings.extend(
                    unknown_name("integrity.unknown_floor_opening", element, storey.tag,
                                 "floor opening", tag, holes, "no hole is cut for it")
                    for tag in element.openings if tag not in holes)
            elif (isinstance(element, Room) and isinstance(element.ceiling, FollowRoof)
                    and element.ceiling.roof_ref not in roofs):
                findings.append(unknown_name(
                    "integrity.unknown_roof", element, storey.tag, "roof",
                    element.ceiling.roof_ref, roofs, "its ceiling follows no slope"))
            elif (isinstance(element, Wall) and isinstance(element.top, ToRoof)
                    and element.top.roof_ref not in roofs):
                findings.append(unknown_name(
                    "integrity.unknown_roof", element, storey.tag, "roof", element.top.roof_ref,
                    roofs, "it stops flat at the storey's ceiling height"))
    return findings
