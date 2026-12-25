"""Devices on the box house (``_box_plan``) for the NEC rule tests.

Walls run counter-clockwise, so ``face="left"`` is indoors and ``"right"`` outdoors.
"""

from __future__ import annotations

from _box_plan import box_library, box_project, box_shell, box_storey

from typehaus.model import (
    DeviceKind,
    ElectricalDevice,
    ElectricalDeviceType,
    Location,
    Mount,
    MountKind,
    Node,
    Occupancy,
    PlanModel,
    Room,
    Wall,
    WallAttachment,
    ft,
    inch,
    pt,
)


def dtype(tag: str, *, height=None, **fields) -> ElectricalDeviceType:
    return ElectricalDeviceType(tag=tag, name=tag, footprint=(inch(3), inch(2)),
                                height=height or inch(4.5), **fields)


def wall_device(tag: str, wall: str, along_ft: float, *, face: str = "left",
                kind: DeviceKind = DeviceKind.RECEPTACLE, elevation=None,
                **fields) -> ElectricalDevice:
    return ElectricalDevice(
        uid=f"{tag:0>10}"[-10:], tag=tag, kind=kind,
        location=Location(attachment=WallAttachment(wall_ref=wall, face=face,
                                                    distance_from_start=ft(along_ft))),
        mount=Mount(kind=MountKind.WALL, elevation=elevation or inch(16)), **fields)


def room(tag: str, x_ft: float, y_ft: float, occupancy=Occupancy.LIVING) -> Room:
    return Room(uid=f"{tag:0>10}"[-10:], tag=tag, seed=pt(ft(x_ft), ft(y_ft)),
                occupancy=occupancy)


def two_room_plan(*elements, **library) -> PlanModel:
    """The box split at x = 10' by ``W-P`` (drawn south to north), so ``face="left"`` of it is
    the west room. South is ``W-1a``/``W-1b`` west to east, north ``W-3a``/``W-3b`` east to west."""
    nodes, (south, east, north, west) = box_shell()
    mid = (Node(uid="N000000P01", tag="N-P1", position=pt(ft(10), ft(0))),
           Node(uid="N000000P02", tag="N-P2", position=pt(ft(10), ft(14))))

    def split(wall: Wall, at: str) -> tuple[Wall, Wall]:
        return (wall.model_copy(update={"tag": f"{wall.tag}a", "end_node": at}),
                wall.model_copy(update={"tag": f"{wall.tag}b", "start_node": at,
                                        "uid": f"{wall.uid[:-1]}b"}))

    partition = Wall(uid="W000000P01", tag="W-P", start_node="N-P1", end_node="N-P2",
                     assembly="EXT", top=ft(9))
    plan = PlanModel(project=box_project(), library=box_library(**library),
                     storeys=(box_storey(),))
    return plan.with_elements("main", (*nodes, *mid, *split(south, "N-P1"), east,
                                       *split(north, "N-P2"), west, partition, *elements))
