# haus: editable
# The finished basement's 3/4 bath (variant `finished-basement`), on the main house's rough-in:
# the shower across the west end, the closet on the stair wall, a compact lav on the 2x6 north
# wall. Water tees off the trunks overhead; stale air leaves by the ERV run crossing the room.
from typehaus import (
    DeviceKind,
    DuctRun,
    DuctSystem,
    ElectricalDevice,
    Fixture,
    Mount,
    MountKind,
    PipeAccessory,
    PipeAccessoryKind,
    PipeRun,
    PipeSystem,
    Register,
    deg,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

FIXTURES = [
    Fixture(uid="5G34XPMBZV", tag="FX-B-Bath-SHOWER", type_ref="FX-SHOWER-60X32-RIGHT", room="RM-B-Bath",
            position=pt(inch(176.4), inch(230.25)), rotation=deg(90), wall_ref="W-BF-BATH-N",
            drain_position=pt(inch(175.6), inch(249))),
    Fixture(uid="2GBQ0QKNHW", tag="FX-B-Bath-WC", type_ref="FX-TOILET-STD", room="RM-B-Bath",
            position=pt(inch(227.5), inch(214.25)), rotation=deg(180), wall_ref="W-B-STR-N"),
    Fixture(uid="0YPS0N65SJ", tag="FX-B-Bath-LAV", type_ref="FX-LAV-COMPACT", room="RM-B-Bath",
            position=pt(inch(203), inch(253.2)), rotation=deg(0), wall_ref="W-BF-BATH-N",
            drain_position=pt(inch(200.5), inch(263.5))),
]

# Basement-relative. The lav's arm meets the 3" stub, carried up the wall (plan/finish.py);
# its vent is the main house's capped one, straight above (UPC 908.2: it vents all three).
PIPES = [
    PipeRun(uid="BMBN3F45WX", tag="PR-B-BATH-LAV-DRAIN", system=PipeSystem.DRAIN, diameter=inch(1.5), material="pvc",
            path=(pt(inch(203), inch(260.2)), pt(inch(203), inch(263.5)), pt(inch(200.5), inch(263.5))),
            elevations=(inch(16.4), inch(16.3), inch(16.2)),
            serves=("FX-B-Bath-LAV",)),
    PipeRun(uid="D7JXW9NBQE", tag="PR-B-BATH-LAV-VENT", system=PipeSystem.VENT, diameter=inch(1.5), material="pvc",
            path=(pt(inch(200.5), inch(263.5)), pt(inch(200.5), inch(263.5)), pt(inch(200.5), inch(262.2)),
                  pt(inch(200.5), inch(262.2))),
            elevations=(inch(16.2), inch(88), inch(89.3), inch(101.575)),
            serves=("FX-B-Bath-LAV", "FX-B-Bath-SHOWER", "FX-B-Bath-WC")),
    PipeRun(uid="Y1C8DVWP5P", tag="PR-B-BATH-CW", system=PipeSystem.WATER_COLD, diameter=inch(0.5), material="pex",
            path=(pt(inch(234), inch(265)), pt(inch(178.4), inch(265)), pt(inch(178.4), inch(265)),
                  pt(inch(178.4), inch(262))),
            elevations=(inch(95.875), inch(95.875), inch(48), inch(48)),
            serves=("FX-B-Bath-SHOWER",)),
    PipeRun(uid="ED0Y7ZBJHG", tag="PR-B-BATH-HW", system=PipeSystem.WATER_HOT, diameter=inch(0.5), material="pex",
            path=(pt(inch(230), inch(264)), pt(inch(180), inch(264)), pt(inch(180), inch(264)),
                  pt(inch(174.4), inch(264)), pt(inch(174.4), inch(264)), pt(inch(174.4), inch(262))),
            elevations=(inch(97.875), inch(97.875), inch(52), inch(52), inch(48), inch(48)),
            serves=("FX-B-Bath-SHOWER",)),
    PipeRun(uid="AGYXXZQ5AK", tag="PR-B-BATH-CW-LAV", system=PipeSystem.WATER_COLD, diameter=inch(0.5), material="pex",
            path=(pt(inch(205.5), inch(265)), pt(inch(205.5), inch(265)), pt(inch(205.5), inch(262))),
            elevations=(inch(95.875), inch(21), inch(21)),
            serves=("FX-B-Bath-LAV",)),
    PipeRun(uid="5JCKA0ZQDK", tag="PR-B-BATH-HW-LAV", system=PipeSystem.WATER_HOT, diameter=inch(0.5), material="pex",
            path=(pt(inch(202.4), inch(264)), pt(inch(202.4), inch(264)), pt(inch(202.4), inch(262))),
            elevations=(inch(97.875), inch(22), inch(22)),
            serves=("FX-B-Bath-LAV",)),
    PipeRun(uid="HC6W6JYFCC", tag="PR-B-BATH-CW-WC", system=PipeSystem.WATER_COLD, diameter=inch(0.5), material="pex",
            path=(pt(inch(232), inch(212)), pt(inch(232), inch(199)), pt(inch(232), inch(199))),
            elevations=(inch(95.875), inch(95.875), inch(5)),
            serves=("FX-B-Bath-WC",)),
]

_STOP = '1/2" quarter-turn stop'
_VALVE = "pressure-balance valve integral stops, behind the trim access panel"
STOPS = [
    PipeAccessory(uid="V7MYJV9HQF", tag="PA-B-BATH-LAV-CW", kind=PipeAccessoryKind.SHUTOFF, pipe_ref="PR-B-BATH-CW-LAV",
                  position=pt(inch(205.5), inch(262)), accessible=True, room="RM-B-Bath", model=_STOP,
                  serves=("FX-B-Bath-LAV",)),
    PipeAccessory(uid="YFXAAXKPKQ", tag="PA-B-BATH-LAV-HW", kind=PipeAccessoryKind.SHUTOFF, pipe_ref="PR-B-BATH-HW-LAV",
                  position=pt(inch(202.4), inch(262)), accessible=True, room="RM-B-Bath", model=_STOP,
                  serves=("FX-B-Bath-LAV",)),
    PipeAccessory(uid="FAZG5PCX2H", tag="PA-B-BATH-WC", kind=PipeAccessoryKind.SHUTOFF, pipe_ref="PR-B-BATH-CW-WC",
                  position=pt(inch(232), inch(199)), accessible=True, room="RM-B-Bath", model=_STOP,
                  serves=("FX-B-Bath-WC",)),
    PipeAccessory(uid="BET0SDRRB6", tag="PA-B-BATH-SHWR-CW", kind=PipeAccessoryKind.SHUTOFF, pipe_ref="PR-B-BATH-CW",
                  position=pt(inch(178.4), inch(262)), accessible=True, room="RM-B-Bath", model=_VALVE,
                  serves=("FX-B-Bath-SHOWER",)),
    PipeAccessory(uid="C8Q860WFBN", tag="PA-B-BATH-SHWR-HW", kind=PipeAccessoryKind.SHUTOFF, pipe_ref="PR-B-BATH-HW",
                  position=pt(inch(174.4), inch(262)), accessible=True, room="RM-B-Bath", model=_VALVE,
                  serves=("FX-B-Bath-SHOWER",)),
]

DUCTS = [
    DuctRun(uid="72C81DZRDV", tag="DU-B-ERV-RET-BATHB", system=DuctSystem.EXHAUST, diameter=inch(4), material="galvanized",
            design_cfm=20.0,
            path=(pt(inch(190), inch(238)), pt(inch(214), inch(238)), pt(inch(214), inch(238))),
            elevations=(inch(84), inch(84), inch(79))),
    Register(uid="9C5FJ6QKTG", tag="REG-B-ERV-BATHB", kind=DuctSystem.EXHAUST, room="RM-B-Bath",
             position=pt(inch(214), inch(238)), rotation=deg(90), duct_ref="DU-B-ERV-RET-BATHB",
             design_cfm=20.0, type_ref="REG-T-ERV-EXH-CEIL-2X10",
             mount=Mount(kind=MountKind.CEILING, elevation=inch(78))),
]

DEVICES = [
    ElectricalDevice(uid="714YFH1T58", tag="ED-B-BATH-LT1", kind=DeviceKind.LIGHT, type_ref="ED-T-LT-KARLIE-2-CM", room="RM-B-Bath",
                     circuit="CKT-LIGHTS", controlled_by=("ED-B-BATH-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(76)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BATH-N", face="left", distance_from_start=inch(43),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="YFCZ2QB08T", tag="ED-B-BATH-SW", kind=DeviceKind.SWITCH, type_ref="ED-T-SWITCH", room="RM-B-Bath", circuit="CKT-LIGHTS",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BATH-N", face="left", distance_from_start=inch(14),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="SDXB25XSKR", tag="ED-B-BATH-RC", kind=DeviceKind.RECEPTACLE, type_ref="ED-T-RECEPTACLE-GFCI-GUIDE", room="RM-B-Bath", circuit="CKT-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-BF-BATH-N", face="left", distance_from_start=inch(27),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
]
