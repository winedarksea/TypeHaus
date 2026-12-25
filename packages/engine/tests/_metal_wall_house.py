"""The box house clad in profiled steel: board-and-batten on ``W-1``, corrugated on ``W-3``.

Its ``PenetrationStandard`` has round numbers. ``W-1`` runs west to east from x=0, so a
station is the plan x; its battens stand at every 12". A vent and a lineset cross on flats,
a second vent beside a batten, a small one; three devices hang on ``W-1``, one on ``W-3`` and
one on ``W-2``, whose panel is straight on its studs. Girt courses
are 24" apart, the second at 48".."51 1/2".
"""

from __future__ import annotations

from functools import cache

from _box_plan import box_library, box_plan, box_project, resolved
from _girt_house import MATERIALS, girt_assembly

from typehaus.library.materials import cladding
from typehaus.library.trim.kits import BBD_KIT
from typehaus.model import (
    BootBlockRow,
    BootRow,
    DeviceKind,
    ElectricalDevice,
    ElectricalDeviceType,
    FlatMountRow,
    LinesetInletRow,
    Location,
    Material,
    Mount,
    MountBlockRow,
    MountKind,
    PenetrationSleeveRow,
    PenetrationStandard,
    PipeRun,
    PipeSystem,
    StrutRow,
    Wall,
    WallAttachment,
    deg,
    inch,
    pt,
)

_BATTEN = Material(tag="batten-steel", name="Board-and-batten steel", r_per_inch=0.0,
                   finish="board-and-batten", module_width=inch(12),
                   trim_kit=BBD_KIT)
_CORRUGATED = next(m for m in cladding.MATERIALS if m.tag == "corrugated-panel-24")

STANDARD = PenetrationStandard(
    uid="PENSTD0001", tag="PEN-STD",
    # Three rows each, out of order: a run takes the smallest that fits.
    sleeves=tuple(PenetrationSleeveRow(max_outside=inch(o), sleeve_diameter=inch(d))
                  for o, d in ((6, 6.5), (1.5, 2), (3, 3.5))),
    boots=tuple(BootRow(size=size, min_outside=inch(lo), max_outside=inch(hi), base_width=inch(w),
                        base_height=inch(w), cone_height=inch(4))
                for size, lo, hi, w in (("#6", 4, 8, 12), ("#3", 1.5, 4, 8), ("#1", 0.25, 1.5, 4))),
    boot_block=BootBlockRow(screw_ref="SCREW"),
    lineset_inlet=LinesetInletRow(),
    mount_block=MountBlockRow(screw_ref="SCREW"),
    flat_mount=FlatMountRow(screw_ref="SCREW"),
    strut=StrutRow(),
)

_DEVICE_TYPES = (
    ElectricalDeviceType(tag="ED-T-NARROW", name="Narrow box", footprint=(inch(3), inch(2)),
                         height=inch(4)),
    ElectricalDeviceType(tag="ED-T-WIDE", name="Disconnect", footprint=(inch(8), inch(4)),
                         height=inch(10)),
    ElectricalDeviceType(tag="ED-T-METER", name="Meter", footprint=(inch(12), inch(6)),
                         height=inch(20), exterior_mount="strut"),
)


def _assembly(tag: str, panel: Material, depth_in: float):
    base = girt_assembly()
    layers = (*base.layers[:-1],
              base.layers[-1].model_copy(update={"material_ref": panel.tag,
                                                 "thickness": inch(depth_in)}))
    return base.model_copy(update={"tag": tag, "layers": layers})


def _pipe(uid: str, tag: str, x_in: float, z_in: float, size_in: float = 2) -> PipeRun:
    """A level run out through ``W-1``."""
    return PipeRun(uid=uid, tag=tag, system=PipeSystem.VENT, diameter=inch(size_in), material="pvc",
                   path=(pt(inch(x_in), inch(24)), pt(inch(x_in), inch(-18))),
                   elevations=(inch(z_in), inch(z_in)))


def _device(uid: str, tag: str, type_ref: str, wall: str, along_in: float, z_in: float):
    return ElectricalDevice(
        uid=uid, tag=tag, kind=DeviceKind.RECEPTACLE, type_ref=type_ref,
        mount=Mount(kind=MountKind.WALL, elevation=inch(z_in)),
        location=Location(attachment=WallAttachment(
            wall_ref=wall, face="right", distance_from_start=inch(along_in),
            rotation_offset=deg(0))))


ELEMENTS = (
    _pipe("PR00000001", "PR-VENT", 30, 40),       # mid-bay, between girt courses
    _pipe("PR00000002", "PR-BESIDE", 57, 45),     # 3" short of the batten at 60"
    _pipe("PR00000004", "PR-SMALL", 18, 66, 0.5),
    PipeRun(uid="PR00000003", tag="PR-RFG", system=PipeSystem.REFRIGERANT,  # one outdoor bend
            diameter=inch(1), liquid_diameter=inch(0.375), material="pvc",
            path=(pt(inch(66), inch(-18)), pt(inch(90), inch(-18)), pt(inch(90), inch(24))),
            elevations=(inch(40), inch(40), inch(40))),
    _device("ED00000001", "ED-NARROW", "ED-T-NARROW", "W-1", 114, 48),
    _device("ED00000002", "ED-WIDE", "ED-T-WIDE", "W-1", 150, 42),
    _device("ED00000003", "ED-METER", "ED-T-METER", "W-1", 204, 48),
    _device("ED00000004", "ED-CORR", "ED-T-NARROW", "W-3", 120, 48),
    _device("ED00000005", "ED-STUD", "ED-T-WIDE", "W-2", 48, 48),  # corrugated, no girts
)


def _bare_studs():
    """``CORR`` with its panel straight on the studs."""
    girted = _assembly("CORR-BARE", _CORRUGATED, 0.875)
    return girted.model_copy(update={"layers": (girted.layers[0], girted.layers[-1])})


def metal_wall_plan(*, elements=ELEMENTS, standard=STANDARD):
    library = box_library(
        materials=(*MATERIALS, _BATTEN, _CORRUGATED), electrical_device_types=_DEVICE_TYPES,
        assemblies=(_assembly("BATTEN", _BATTEN, 1.25), _assembly("CORR", _CORRUGATED, 0.875),
                    _bare_studs()))
    extra = () if standard is None else (standard,)
    return box_plan(*elements, *extra, library=library, project=box_project(),
                    assembly="BATTEN", wall_type=Wall,
                    each={"W-2": {"assembly": "CORR-BARE"}, "W-3": {"assembly": "CORR"}})


@cache
def metal_wall():
    """``(plan, model)``, resolved once per worker. Read it; edit copies."""
    plan = metal_wall_plan()
    return plan, resolved(plan)
