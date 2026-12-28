"""A partition end that butts a foundation wall's mid-span, with no node splitting the wall.

A framed wall's lone end on a ``FoundationWall``'s axis, its node not ``open_end``: its layers
and studs stop at the concrete's face, and the axis still closes the room faces. Splitting the
foundation wall instead would rewrite footings and hosted openings for a finish partition.
A framed host needs no help here: ``open_end`` already frames that end.
"""

from __future__ import annotations

from collections import Counter

from shapely.geometry import LineString, Point

from typehaus.model.plan import PlanModel

_ON_AXIS_M = 1e-6


def midspan_hosts(plan: PlanModel, storey_tag: str) -> dict[str, str]:
    """Node tag -> the tag of the foundation wall whose mid-span that node's partition butts."""
    elements = plan.storey_elements(storey_tag)
    nodes = {e.tag: e for e in elements if e.element_kind == "Node"}
    walls = [w for w in elements if w.element_kind in ("Wall", "FoundationWall")
             and w.start_node in nodes and w.end_node in nodes]
    ends = Counter(tag for w in walls for tag in (w.start_node, w.end_node))
    concrete = [w for w in walls if w.element_kind == "FoundationWall"]
    framed_ends = {tag for w in walls if w.element_kind == "Wall"
                   for tag in (w.start_node, w.end_node)}
    hosts: dict[str, str] = {}
    for tag, node in nodes.items():
        if node.open_end or ends[tag] != 1 or tag not in framed_ends:
            continue
        point = Point(node.position.xy_m)
        for wall in concrete:
            axis = LineString([nodes[wall.start_node].position.xy_m,
                               nodes[wall.end_node].position.xy_m])
            if (axis.distance(point) <= _ON_AXIS_M
                    and _ON_AXIS_M < axis.project(point) < axis.length - _ON_AXIS_M):
                hosts[tag] = wall.tag
                break
    return hosts
