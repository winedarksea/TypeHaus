"""The shared box house: four walls in a rectangle, built in memory, resolved in under a second.

``box_plan(soffit, window)`` is a 20' x 14' box on storey ``main``: walls ``W-1`` (south), ``W-2``,
``W-3``, ``W-4``, nodes ``N-1``.. counter-clockwise from the origin, one 2x6 assembly ``EXT``.
``roof=True`` / ``floor=True`` add a gable or joists; ``**wall_fields`` and ``each`` edit the walls.
``box_shell`` gives bare nodes and walls for a second storey; ``resolved(plan)`` asserts no error.

For another house file on disk rather than a ``PlanModel``, see ``_box_house``.
"""

from __future__ import annotations

import uuid

from typehaus.model import (
    Assembly,
    Building,
    FloorSystem,
    FramingSpec,
    JoistSpec,
    Layer,
    LayerFunction,
    Library,
    Material,
    Node,
    PlanModel,
    Project,
    Roof,
    RoofForm,
    Site,
    Storey,
    Wall,
    degF,
    ft,
    inch,
    pt,
)
from typehaus.quantities import Pitch
from typehaus.resolve import resolve

WOOD = Material(tag="wood", name="Wood", r_per_inch=1.25)
STUD_WALL = Assembly(tag="EXT", layers=(
    Layer(name="stud", material_ref="wood", thickness=inch(5.5),
          function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
))
#: Corner names, counter-clockwise from the origin, and the wall each one starts.
_NUMBERED = (("1", "2", "3", "4"),) * 2
_COMPASS = (("SW", "SE", "NE", "NW"), ("S", "E", "N", "W"))


def box_library(**fields) -> Library:
    """``WOOD`` and ``STUD_WALL`` unless ``materials`` / ``assemblies`` replace them."""
    return Library(**{"materials": (WOOD,), "assemblies": (STUD_WALL,), **fields})


def box_project(**site) -> Project:
    """A Minnesota-climate site; ``site`` adds to or replaces its ``Site`` fields."""
    fields = {"lat": 44.9, "lon": -93.2, "elevation": ft(830), "design_temp_heating": degF(-15),
              "design_temp_cooling": degF(90), **site}
    return Project(name="Box", project_uuid=uuid.UUID("00000000-0000-4000-8000-0000000000b0"),
                   site=Site(**fields), building=Building(name="Box"))


def box_storey(tag: str = "main", elevation=None, ceiling=None) -> Storey:
    return Storey(uid=f"ST{tag:0>8}"[:10], tag=tag,
                  elevation=ft(0) if elevation is None else elevation,
                  default_ceiling_height=ft(9) if ceiling is None else ceiling)


def box_shell(*, width=None, depth=None, x=None, key: str = "0", prefix: str = "",
              compass: bool = False, wall_type: type = Wall, each: dict | None = None,
              **wall_fields) -> tuple[tuple, tuple]:
    """``(nodes, walls)``. ``prefix`` goes into the tags and ``key`` into the uids, so a second
    shell (at ``x``) does not collide; ``each`` maps a wall tag to fields for that wall."""
    x0 = ft(0) if x is None else x
    x1 = x0 + (ft(20) if width is None else width)
    y1 = ft(14) if depth is None else depth
    corners, sides = _COMPASS if compass else _NUMBERED
    nodes = tuple(
        Node(uid=f"N{key}{i:08d}", tag=f"N-{prefix}{name}", position=position)
        for i, (name, position) in enumerate(zip(corners, (
            pt(x0, ft(0)), pt(x1, ft(0)), pt(x1, y1), pt(x0, y1)), strict=True), 1))
    defaults = {"assembly": "EXT", **({"top": ft(9)} if wall_type is Wall else {}), **wall_fields}
    walls = []
    for i, side in enumerate(sides):
        tag = f"W-{prefix}{side}"
        walls.append(wall_type(
            uid=f"W{key}{i + 1:08d}", tag=tag, start_node=nodes[i].tag,
            end_node=nodes[(i + 1) % 4].tag, **{**defaults, **(each or {}).get(tag, {})}))
    return nodes, tuple(walls)


def box_floor(*, compass: bool = False, **fields) -> FloorSystem:
    """Joists spanning south to north."""
    bearing = ("W-S", "W-N") if compass else ("W-1", "W-3")
    joists = JoistSpec(direction="y", bearing_refs=bearing)
    return FloorSystem(**{"uid": "FS00000001", "tag": "FS-1", "joists": joists, **fields})


def box_roof(*, compass: bool = False, **fields) -> Roof:
    """A gable bearing south and north, ridge along x."""
    return Roof(**{"uid": "RF00000001", "tag": "RF", "form": RoofForm.GABLE,
                   "pitch": Pitch(6, 12), "bearing_refs": ("W-S", "W-N") if compass else
                   ("W-1", "W-3"), "assembly": "EXT", "overhang": ft(1),
                   "ridge_direction": "x", **fields})


def box_plan(*elements, library: Library | None = None, project: Project | None = None,
             storey: Storey | None = None, floor: bool = False, roof: bool = False,
             **shell) -> PlanModel:
    """One storey: the shell of :func:`box_shell` (``**shell``) plus ``elements``."""
    storey = storey or box_storey()
    nodes, walls = box_shell(**shell)
    compass = shell.get("compass", False)
    extra = ((box_floor(compass=compass),) if floor else ()) + (
        (box_roof(compass=compass),) if roof else ())
    plan = PlanModel(project=project or box_project(), library=library or box_library(),
                     storeys=(storey,))
    return plan.with_elements(storey.tag, (*nodes, *walls, *extra, *elements))


def resolved(plan: PlanModel):
    """The resolved model, with no ERROR finding."""
    model, findings = resolve(plan)
    errors = [f.message for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return model
