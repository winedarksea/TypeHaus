"""A freestanding deck on four 12" cast columns beside the box house, built in memory.

``cast_deck(...)`` returns the elements; ``context(*elements)`` resolves them with the box and
gives the engineering context. The deck is 10' x 8' at x 40'..50', y 0'..8', its joist tops at
``top_ft`` over grade 0'. A piece is dropped with ``guard=False`` and the like.
"""

from __future__ import annotations

from _box_plan import WOOD, box_library, box_plan, box_project, resolved

from typehaus.engineering.registry import EngineeringContext
from typehaus.model import (
    Assembly,
    Beam,
    Connector,
    ConnectorKind,
    DeckLayer,
    FloorSystem,
    JoistSpec,
    Layer,
    LayerFunction,
    Material,
    Node,
    Pad,
    Post,
    Railing,
    SpotElevation,
    ft,
    inch,
    pt,
)

CAST = Assembly(tag="CAST", layers=(Layer(
    name="cast", material_ref="concrete", thickness=inch(12), function=LayerFunction.STRUCTURE),))
CAGE = '(4) #5 vertical, #3 ties @ 10" o.c., 2" cover'


def column(name: str, x: float, y: float, height_ft: float = 10.0, **fields) -> tuple:
    """A 12" round cast column on its own 2' pad, its foot 1' into the ground."""
    ring = tuple(pt(ft(x + dx), ft(y + dy)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
    return (Pad(uid=f"PD{name:0>8}", tag=f"PD-{name}", outline=ring, thickness=ft(1),
                bottom_elevation=ft(-5)),
            Post(uid=f"PT{name:0>8}", tag=f"PT-{name}", position=pt(ft(x), ft(y)),
                 size="12 round", height=ft(height_ft), supported_by=f"PD-{name}",
                 assembly="CAST", **{"vertical_reinforcement": CAGE, **fields}))


def guard(tag: str, base_ft: float, height_in: float = 42.0, x0: float = 40.0,
          y0: float = 0.0) -> Railing:
    path = ((x0, y0 + 8), (x0, y0), (x0 + 10, y0), (x0 + 10, y0 + 8))
    return Railing(uid=f"RL{tag[-1]:0>8}", tag=tag, path=tuple(pt(ft(x), ft(y)) for x, y in path),
                   height=inch(height_in), base_elevation=ft(base_ft), post_spacing=ft(5),
                   baluster_spacing=inch(4))


def cast_deck(top_ft: float = 7.0, with_guard: bool = True) -> tuple:
    """Two beams running x at y 0' and 8' on four columns, joists spanning y, a 1 1/2" plank."""
    nodes, beams, columns = [], [], []
    for name, y in (("S", 0.0), ("N", 8.0)):
        for end, x in (("W", 40.0), ("E", 50.0)):
            nodes.append(Node(uid=f"ND{name}{end:0>7}", tag=f"ND-{name}{end}",
                              position=pt(ft(x), ft(y))))
            columns += column(f"{name}{end}", x, y)
        beams.append(Beam(uid=f"BM{name:0>8}", tag=f"BM-{name}", start_node=f"ND-{name}W",
                          end_node=f"ND-{name}E", size="5.5x11.875",
                          bearing_refs=(f"PT-{name}W", f"PT-{name}E")))
    ring = tuple(pt(ft(x), ft(y)) for x, y in ((40, 0), (50, 0), (50, 8), (40, 8)))
    deck = FloorSystem(uid="FS0000DECK", tag="FS-DECK", service="deck", outline=ring,
                       top_elevation=ft(top_ft),
                       subfloor=DeckLayer(material_ref="wood", thickness=inch(1.5)),
                       joists=JoistSpec(member="2x8", direction="y",
                                        bearing_refs=("BM-S", "BM-N")))
    rail = (guard("RL-DECK-1", top_ft + 0.125),) if with_guard else ()
    return (*nodes, *columns, *beams, deck, *rail)


def wall_ties() -> tuple:
    """An HL43HDG angle, heel along the wall, tying each deck beam to the box's east wall."""
    return tuple(Connector(uid=f"CN{name:0>8}", tag=f"CN-{name}", kind=ConnectorKind.HURRICANE_TIE,
                           position=pt(ft(40), ft(y)), size="HL43HDG", axis="y",
                           connects=(f"BM-{name}", "W-2")) for name, y in (("S", 0), ("N", 8)))


def context(*elements, spots: tuple = (), **fields) -> EngineeringContext:
    """``spots``: ``(x ft, y ft, elevation ft)`` grade stations."""
    library = box_library(
        materials=(WOOD, Material(tag="concrete", name="Concrete", r_per_inch=0.08)),
        assemblies=(*box_library().assemblies, CAST))
    project = box_project(grade=ft(0), design_wind_speed_mph=115.0, wind_exposure="B",
                          risk_category="II", spot_elevations=tuple(
                              SpotElevation(position=pt(ft(x), ft(y)), elevation=ft(z))
                              for x, y, z in spots))
    plan = box_plan(*elements, library=library, project=project)
    return EngineeringContext(plan=plan, model=resolved(plan), **{"soil_class": "GM", **fields})
