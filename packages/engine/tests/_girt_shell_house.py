"""Two storeys of girt wall (``_girt_house.girt_assembly``) with one of everything the
girt solver treats differently.

Main: the south wall is split at x = 10' by a partition (a facade seam), L corners, a window,
a door seated on the floor, a raised door, a 2 1/2" bore and a 12 1/2" sleeve. Upper: extended
down over the floor rim, a gable roof (ridge along x) with a window in the west gable.
"""

from __future__ import annotations

from functools import cache

from _box_plan import STUD_WALL, box_library, box_project, box_shell, box_storey, resolved
from _girt_house import MATERIALS, girt_assembly

from typehaus.model import (
    Assembly,
    Door,
    DoorType,
    FloorSystem,
    JoistSpec,
    Node,
    OpeningPosition,
    PlanModel,
    Roof,
    RoofForm,
    RoughOpening,
    SillCourseFastening,
    ToRoof,
    Wall,
    Window,
    WindowType,
    ft,
    inch,
    pt,
)
from typehaus.quantities import Pitch

#: The raised door's 2x6 sill beam; only its stock and seat shape the frame.
SILL = SillCourseFastening(
    fastener_part="SDWS", fastener_length_in=6, fastener_diameter_in=0.22, course_stock="2x6",
    seat_width=inch(3), seat_stock="2x4", course_modulus_psi=1.4e6, course_bending_psi=1000,
    course_shear_psi=135, lateral_wet_lb=200, withdrawal_lb_per_in=150,
    pull_through_lb=(("head", 200),), source="t", lateral_source="t", axial_source="t")


def _girt() -> Assembly:
    base = girt_assembly(course_datum="framing-base", course_offset=inch(0), sill_course=SILL)
    stud = base.layers[0]
    # Studs on the layout line too, so one block grid runs through a facade seam.
    framing = stud.framing.model_copy(update={"layout_origin": "line"})
    return base.model_copy(update={"tag": "EXT", "layers": (
        stud.model_copy(update={"framing": framing}), *base.layers[1:])})


GIRT = _girt()
INT = STUD_WALL.model_copy(update={"tag": "INT"})


def _at(node: str, along_ft: float) -> OpeningPosition:
    return OpeningPosition(mode="from_node", node=node, offset=ft(along_ft))


def _main(seated_in: float = 40, extra: tuple = ()) -> tuple:
    nodes, (south, east, north, west) = box_shell()
    mid = (Node(uid="N000000P01", tag="N-P1", position=pt(ft(10), ft(0))),
           Node(uid="N000000P02", tag="N-P2", position=pt(ft(10), ft(14))))

    def split(wall: Wall, at: str) -> tuple[Wall, Wall]:
        return (wall.model_copy(update={"tag": f"{wall.tag}a", "end_node": at}),
                wall.model_copy(update={"tag": f"{wall.tag}b", "start_node": at,
                                        "uid": f"{wall.uid[:-1]}b"}))

    partition = Wall(uid="W000000P01", tag="W-P", start_node="N-P1", end_node="N-P2",
                     assembly="INT", top=ft(9))
    openings = (
        Window(uid="WIN0000001", tag="WIN-1", host="W-1a", type_ref="WT", sill_height=ft(3),
               position=_at("N-1", 3)),
        Door(uid="DOOR000001", tag="D-SEATED", host="W-1b", type_ref="DT",
             position=_at("N-P1", seated_in / 12)),
        Door(uid="DOOR000002", tag="D-RAISED", host="W-2", type_ref="DT", position=_at("N-2", 4),
             sill_height=ft(1)),
        RoughOpening(uid="BORE000001", tag="RO-BORE", host="W-4", width=inch(2.5),
                     height=inch(2.5), sill_height=ft(4), position=_at("N-4", 3),
                     penetration_for=("PR-HOSE",)),
        # 12 1/2" centred between two studs, so its jamb posts stand on both.
        RoughOpening(uid="SLEEVE0001", tag="RO-SLEEVE", host="W-4", width=inch(12.5),
                     height=inch(12.5), sill_height=ft(4), position=_at("N-4", 105.75 / 12),
                     penetration_for=("DR-AIR",)),
    )
    return (*nodes, *mid, *split(south, "N-P1"), east, *split(north, "N-P2"), west,
            partition, *openings, *extra)


def _upper() -> tuple:
    nodes, (south, east, north, west) = box_shell(key="1", prefix="U-", top=ToRoof(roof_ref="RF"))
    ridge = (Node(uid="N100000R01", tag="N-U-E", position=pt(ft(20), ft(7))),
             Node(uid="N100000R02", tag="N-U-W", position=pt(ft(0), ft(7))))

    def gable(wall: Wall, at: str, below: str) -> tuple[Wall, Wall]:
        return (wall.model_copy(update={"tag": f"{wall.tag}a", "end_node": at,
                                        "stacks_on": below}),
                wall.model_copy(update={"tag": f"{wall.tag}b", "start_node": at,
                                        "uid": f"{wall.uid[:-1]}b", "stacks_on": below}))

    walls = (south, *gable(east, "N-U-E", "W-2"), north, *gable(west, "N-U-W", "W-4"))
    floor = FloorSystem(uid="FS00000001", tag="FS-1",
                        joists=JoistSpec(direction="x", bearing_refs=("W-4", "W-2")))
    roof = Roof(uid="RF00000001", tag="RF", form=RoofForm.GABLE, pitch=Pitch(6, 12),
                bearing_refs=("W-U-1", "W-U-3"), assembly="INT", overhang=ft(1),
                ridge_direction="x")
    window = Window(uid="WIN0000002", tag="WIN-G", host="W-U-4a", type_ref="WT",
                    sill_height=ft(3), position=_at("N-U-4", 3.5))
    return (*nodes, *ridge, *walls, floor, roof, window)


def girt_shell_plan(*, stud_origin: str = "line", **main) -> PlanModel:
    """``main`` moves ``D-SEATED`` (inches along ``W-1b``) or adds openings."""
    framing = GIRT.layers[0].framing.model_copy(update={"layout_origin": stud_origin})
    girt = GIRT.model_copy(update={"layers": (
        GIRT.layers[0].model_copy(update={"framing": framing}), *GIRT.layers[1:])})
    library = box_library(
        materials=MATERIALS, assemblies=(girt, INT),
        window_types=(WindowType(tag="WT", width=ft(3), height=ft(4)),),
        door_types=(DoorType(tag="DT", width=ft(3), height=ft(6, 8), operation="swing"),))
    project = box_project(design_wind_speed_mph=115, wind_exposure="B", risk_category="II")
    plan = PlanModel(project=project, library=library,
                     storeys=(box_storey("main"), box_storey("upper", elevation=ft(10))))
    return plan.with_elements("main", _main(**main)).with_elements("upper", _upper())


@cache
def girt_shell():
    """``(plan, model)``, resolved once per worker; read only."""
    plan = girt_shell_plan()
    return plan, resolved(plan)
