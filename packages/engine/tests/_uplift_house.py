"""A small house with one of each uplift joint, resolved once.

``base``: a concrete box, a slab with 4x4/6x6 posts and two beams on them. ``main``: framed
walls on the concrete (south wall split), ``FS-1`` over it, a trussed garage box ``RF-G`` and a
deck ``FS-D`` on one dropped and one flush beam. ``upper``: framed walls on ``FS-2``, an I-joist
gable ``RF`` at 6:12 and its ridge beam on the middle wall.
"""

from __future__ import annotations

from functools import cache

from _box_plan import STUD_WALL, WOOD, box_library, box_project, box_shell, box_storey, resolved

from typehaus.model import (
    Assembly,
    Beam,
    Connector,
    ConnectorKind,
    FloorSystem,
    FoundationWall,
    FramingSpec,
    JoistSpec,
    Layer,
    LayerFunction,
    Material,
    Node,
    PlanModel,
    Post,
    Roof,
    RoofForm,
    Slab,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.quantities import Pitch

CONCRETE = Material(tag="concrete", name="Concrete", r_per_inch=0.08)
RAFTER = "11.875 TJI 230"


def _assembly(tag: str, material: str, thickness, framing=None) -> Assembly:
    return Assembly(tag=tag, layers=(Layer(
        name="structure", material_ref=material, thickness=thickness,
        function=LayerFunction.STRUCTURE, framing=framing),))


LIBRARY = box_library(materials=(WOOD, CONCRETE), assemblies=(
    Assembly(tag="EXT", layers=(
        Layer(name="clad", material_ref="wood", thickness=inch(0.5),
              function=LayerFunction.CLADDING), *STUD_WALL.layers)),
    _assembly("CONC", "concrete", inch(8)),
    _assembly("ROOF", "wood", inch(11.875), FramingSpec(member=RAFTER, spacing=inch(24))),
    _assembly("TRUSS", "wood", inch(12), FramingSpec(
        member="2x4", spacing=inch(24), roof_frame="truss", heel_height=inch(9.25),
        chord_member="2x4", web_member="2x4")),
))


def _nodes(key: str, points: dict) -> list:
    return [Node(uid=f"N{key}{i:08d}", tag=tag, position=pt(ft(x), ft(y)))
            for i, (tag, (x, y)) in enumerate(points.items(), 1)]


def _walls(key: str, ends: dict, assembly: str = "EXT") -> list:
    return [Wall(uid=f"W{key}{i:08d}", tag=tag, start_node=a, end_node=b, assembly=assembly,
                 top=ft(9))
            for i, (tag, (a, b)) in enumerate(ends.items(), 1)]


def _floor(uid: str, tag: str, bearing: tuple, x0, x1, y0, y1, **joists) -> FloorSystem:
    return FloorSystem(uid=uid, tag=tag, joists=JoistSpec(
        member="2x10", direction="y", bearing_refs=bearing, **joists),
        outline=(pt(ft(x0), ft(y0)), pt(ft(x1), ft(y0)), pt(ft(x1), ft(y1)), pt(ft(x0), ft(y1))))


def _roof(uid: str, tag: str, assembly: str, bearing: tuple, **fields) -> Roof:
    return Roof(**{"uid": uid, "tag": tag, "form": RoofForm.GABLE, "pitch": Pitch(6, 12),
                   "bearing_refs": bearing, "assembly": assembly, "overhang": ft(1),
                   "ridge_direction": "x", **fields})


def _beam(uid: str, tag: str, start: str, end: str, top, bearing: tuple, size="2-2x8") -> Beam:
    return Beam(uid=uid, tag=tag, start_node=start, end_node=end, size=size, top_elevation=top,
                bearing_refs=bearing)


def _post(uid: str, tag: str, x, y, size="4x4", height=None, on="SL", **fields) -> Post:
    return Post(uid=uid, tag=tag, position=pt(ft(x), ft(y)), size=size, height=height or inch(48),
                supported_by=on, **fields)


def connector(uid: str, tag: str, kind: ConnectorKind, size: str, connects: tuple, x, y,
              **fields) -> Connector:
    return Connector(uid=uid, tag=tag, kind=kind, size=size, connects=connects,
                     position=pt(ft(x), ft(y)), elevation=ft(0), **fields)


def uplift_plan(*, pitch: int = 6, sill_tie: str | None = "A35Z", ridge_seat: str = "bearing",
                base: tuple = (), main: tuple = (), upper: tuple = ()) -> PlanModel:
    """``base``/``main``/``upper`` add elements (authored connectors) to a storey."""
    shell_nodes, shell_walls = box_shell(key="B", prefix="B", assembly="CONC",
                                         wall_type=FoundationWall, top_elevation=ft(0, -11.5),
                                         bottom_elevation=ft(-9))
    slab = Slab(uid="SL00000001", tag="SL", thickness=inch(4), outline=(
        pt(ft(0), ft(20)), pt(ft(20), ft(20)), pt(ft(20), ft(30)), pt(ft(0), ft(30))))
    posts = [
        _post("PT00000001", "P-BARE", 2, 22),
        _post("PT00000002", "P-HELD", 10, 22),
        _post("PT00000003", "P-AUTH", 2, 26, size="6x6"),
        _post("PT00000004", "P-LOOSE", 6, 26, size="6x6"),
        _post("PT00000005", "P-CAST", 10, 26, size="6x6"),
        _post("PT00000006", "P-BLOCK", 14, 26, height=inch(13.4375)),
        _post("PT00000007", "PR-1", 18, 26, size="12 round", on="SL"),
        _post("PT00000008", "P-PIER", 18, 26, size="6x6", on="PR-1"),
        _post("PT00000009", "P-WOOD", 62, 4, on="BM-DROP"),
    ]
    made = ConnectorKind.POST_BASE
    bases = [
        connector("CN00000001", "CN-AUTH", made, "ABU66SS", ("P-AUTH", "SL"), 2, 26),
        connector("CN00000002", "CN-LOOSE", made, "ABU66", ("P-LOOSE", "SL"), 6, 26,
                  anchored=False),
        connector("CN00000003", "CN-CAST", made, "CBSTQ66Z-SDS2", ("P-CAST", "SL"), 10, 26),
        connector("CN00000004", "CN-PIER", made, "ABU66", ("P-PIER", "PR-1"), 18, 26),
        connector("CN00000005", "CN-CAP", ConnectorKind.POST_CAP, "CCQ46SDS2.5",
                  ("BM-P", "P-HELD"), 10, 22),
    ]
    beam_nodes = _nodes("K", {"N-K1": (2, 22), "N-K2": (10, 22)})
    strapped = _beam("BM00000001", "BM-P", "N-K1", "N-K2", ft(-4), ("P-BARE", "P-HELD"))

    main_nodes = _nodes("M", {"N-1": (0, 0), "N-S": (8, 0), "N-2": (20, 0),
                              "N-3": (20, 14), "N-4": (0, 14)})
    main_walls = _walls("M", {"W-1a": ("N-1", "N-S"), "W-1b": ("N-S", "N-2"),
                              "W-2": ("N-2", "N-3"), "W-3": ("N-3", "N-4"),
                              "W-4": ("N-4", "N-1")})
    garage_nodes, garage_walls = box_shell(key="G", prefix="G", x=ft(30))
    deck_nodes = _nodes("D", {"N-D1": (56, 0), "N-D2": (68, 0), "N-D3": (56, 8),
                              "N-D4": (68, 8)})
    deck = [
        _floor("FS00000003", "FS-D", ("BM-DROP", "BM-FLUSH"), 56, 68, 0, 8),
        _beam("BM00000002", "BM-DROP", "N-D1", "N-D2", inch(-9.25), ()),
        _beam("BM00000003", "BM-FLUSH", "N-D3", "N-D4", ft(0), (), size="2-1.75x11.875 LVL"),
    ]

    upper_nodes = _nodes("U", {"N-U1": (0, 0), "N-U2": (20, 0), "N-U3": (20, 14),
                               "N-U4": (0, 14), "N-C1": (0, 7), "N-C2": (20, 7)})
    upper_walls = _walls("U", {"W-U1": ("N-U1", "N-U2"), "W-U2a": ("N-U2", "N-C2"),
                               "W-U2b": ("N-C2", "N-U3"), "W-U3": ("N-U3", "N-U4"),
                               "W-U4a": ("N-U4", "N-C1"), "W-U4b": ("N-C1", "N-U1"),
                               "W-UC": ("N-C1", "N-C2")})
    ridge = _beam("BM00000004", "RB", "N-C1", "N-C2", ft(3), ("W-UC",), size="2-1.75x16 LVL")

    plan = PlanModel(project=box_project(), library=LIBRARY, storeys=(
        box_storey("base", elevation=ft(-9)), box_storey(),
        box_storey("upper", elevation=ft(9, 10))))
    plan = plan.with_elements("base", (*shell_nodes, *shell_walls, slab, *posts, *beam_nodes,
                                       strapped, *bases, *base))
    plan = plan.with_elements("main", (
        *main_nodes, *main_walls,
        _floor("FS00000001", "FS-1", ("W-B1", "W-B3"), 0, 20, 0, 14, sill_tie=sill_tie),
        *garage_nodes, *garage_walls,
        _roof("RF00000002", "RF-G", "TRUSS", ("W-G1", "W-G3")),
        *deck_nodes, *deck, *main))
    return plan.with_elements("upper", (
        *upper_nodes, *upper_walls,
        _floor("FS00000002", "FS-2", ("W-1a", "W-3"), 0, 20, 0, 14),
        _roof("RF00000001", "RF", "ROOF", ("W-U1", "W-U3"), ridge_seat=ridge_seat,
              pitch=Pitch(pitch, 12)), ridge,
        *upper))


@cache
def uplift_house():
    return resolved(uplift_plan())
