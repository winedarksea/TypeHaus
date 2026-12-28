"""A partition may butt a foundation wall's mid-span without a node splitting the pour."""

from __future__ import annotations

from typehaus.model import (
    Assembly,
    FoundationWall,
    Layer,
    LayerFunction,
    Library,
    Material,
    Node,
    PlanModel,
    Storey,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.resolve.topology import classify_storey_junctions, detect_gaps


def _tee(project, host: type[Wall]) -> PlanModel:
    """A partition from a free end to the middle of an unsplit ``host`` wall."""
    assemblies = tuple(
        Assembly(tag=tag, layers=(Layer(name=tag, material_ref="m", thickness=inch(depth),
                                        function=LayerFunction.STRUCTURE),))
        for tag, depth in (("HOST", 8), ("PARTITION", 3.5)))
    nodes = [Node(uid="JNMID0001", tag="W", position=pt(ft(0), ft(0)), open_end=True),
             Node(uid="JNMID0002", tag="E", position=pt(ft(10), ft(0)), open_end=True),
             Node(uid="JNMID0003", tag="FOOT", position=pt(ft(4), ft(0))),
             Node(uid="JNMID0004", tag="FREE", position=pt(ft(4), ft(6)), open_end=True)]
    walls = [host(uid="JWMID0001", tag="W-HOST", start_node="W", end_node="E",
                  assembly="HOST", top=ft(8)),
             Wall(uid="JWMID0002", tag="W-PART", start_node="FOOT", end_node="FREE",
                  assembly="PARTITION", top=ft(8))]
    storey = Storey(uid="STMIDSPAN", tag="main", elevation=ft(0),
                    default_ceiling_height=ft(8))
    library = Library(materials=(Material(tag="m", name="m"),), assemblies=assemblies)
    return PlanModel(project=project, library=library,
                     storeys=(storey,)).with_elements("main", [*nodes, *walls])


def _foot(plan: PlanModel):
    return next(j for j in classify_storey_junctions(plan, "main") if j.node_tag == "FOOT")


def test_a_partition_butts_an_unsplit_foundation_wall(project) -> None:
    plan = _tee(project, FoundationWall)
    foot = _foot(plan)
    assert (foot.kind, foot.through_walls, foot.branch_walls) == ("butt", ("W-HOST",), ("W-PART",))
    assert not [f for f in detect_gaps(plan, "main") if "FOOT" in f.element_tags]


def test_a_framed_host_is_left_to_open_end(project) -> None:
    plan = _tee(project, Wall)
    assert _foot(plan).kind == "open_end"
    assert [f for f in detect_gaps(plan, "main") if "FOOT" in f.element_tags]
