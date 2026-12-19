# haus: editable
# The passive radon system MN 1303.2402 requires of every new Minnesota dwelling.
#
# Three elements, and every new house in the state needs all three: a sealed collection
# point under the floor, a pipe that carries the soil gas from it to above the roof, and a
# box in the attic so a fan can be added later without opening a wall. There is no
# "small house" exemption — this is the shortest complete version of the system.

from typehaus import (
    DeviceKind,
    ElectricalDevice,
    FloorOpening,
    FloorOpeningPurpose,
    Layer,
    LayerFunction,
    Mount,
    MountKind,
    PipeRun,
    PipeSystem,
    Sump,
    SumpPump,
    VentRun,
    ft,
    inch,
    pt,
)

# The collection point (subpart 3/4.E), in the slab at the basement's north-west corner,
# between the first two I-joist lines above. `sealed_cover=True` is what subpart 4.E grades.
# Its 18" basin touches FB-B-W's stone, so the footing tile (decision 164) drains into it.
SUMP = [
    Sump(uid="Q2CDVAATY2", tag="SM-RADON", position=pt(inch(23.5), ft(21)),
         diameter=inch(18), depth=inch(18), host_ref="SL-B-FLOOR",
         sealed_cover=True, radon_vent=True, vent_ref="VR-RADON",
         inlet_refs=("FB-B-W", "FB-B-N", "FB-B-E", "FB-B-S"),
         # The tile water leaves under power; a check valve holds the column.
         # No gravity overflow (the pit is below grade): a battery-backup pump shares the line.
         pump=SumpPump(model="1/3 hp submersible sump pump", horsepower=0.33,
                       discharge="daylight", circuit_ref="CKT-BSMT", check_valve=True,
                       discharge_line_ref="PR-B-SUMP-DIS", battery_backup=True)),
]

# 1 1/2" PVC up out of the lid, west under the joists, up into the 0-16 bay and out the
# rim 18" over grade; basement-relative, nothing climbs after the high point.
SUMP_DISCHARGE = [
    PipeRun(uid="KAA3VB01VD", tag="PR-B-SUMP-DIS", system=PipeSystem.SUMP_DISCHARGE, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(19), inch(248)), pt(inch(19), inch(248)), pt(inch(12), inch(248)),
                  pt(inch(12), inch(248)), pt(inch(-12), inch(248))),
            elevations=(inch(-6), inch(90), inch(90), inch(100), inch(99.5))),
]

# The vent (subpart 5): up from the sump, jogged under BM-MAIN to (11'-4", 11'-8"), then
# straight up inside W-120 and W-210 (2x6 for the 3" pipe), between the ceiling joists into
# the attic and out through RF-MAIN; the termination derives 12" above it. At y=11'-8" it
# clears O-103's king and FS-UPPER's partition blocks, and the fan's 24" circle (subpart
# 5.D) clears the ridge post and stands over the ceiling joists, under the rafters.
RISER = [
    VentRun(uid="BAMTTS248T", tag="VR-RADON", systems=(PipeSystem.RADON,), diameter=inch(3),
            chase_position=pt(inch(26), ft(21)), start_elevation=inch(-105.375),
            chase_offset=pt(inch(110), inch(-112)), chase_offset_elevation=inch(-26),
            exit_elevation=inch(217), exit_offset=pt(inch(0), inch(0)),
            fan_power_ref="ED-RADON-FAN-JB"),
]

# The future fan's power (subpart 6): in the attic on a ceiling joist's east face beside the
# riser, never in the basement or other conditioned space. Elevation is off the upper storey.
FAN_BOX = [
    ElectricalDevice(uid="1S4K85KRDC", tag="ED-RADON-FAN-JB", kind=DeviceKind.JUNCTION_BOX,
                     circuit="CKT-RADON", position=pt(inch(148), inch(128)),
                     mount=Mount(kind=MountKind.FLOOR, elevation=inch(102))),
]

# R302.11 item 4: the annular space at each floor is fireblocked, plywood and sealant.
_FIREBLOCK = (Layer(name="fireblock", material_ref="plywood-subfloor", thickness=inch(0.75),
                    function=LayerFunction.SHEATHING),)

# The riser's framed holes (7" square, a 1 3/4" fireblock ring round it, between joists 128" and 144"): through FS-MAIN and
# its basement ceiling, and through FS-UPPER under W-120's top plates (no ceiling there).
DECK_HOLES_MAIN = [
    FloorOpening(uid="0WYGJRS8E0", tag="FO-M-RADON", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(132.5), inch(136.5)), pt(inch(139.5), inch(136.5)),
                          pt(inch(139.5), inch(143.5)), pt(inch(132.5), inch(143.5))),
                 penetration_for=("VR-RADON-radon",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]
DECK_HOLES_UPPER = [
    FloorOpening(uid="9ARFSPMYGJ", tag="FO-UP-RADON", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(132.5), inch(136.5)), pt(inch(139.5), inch(136.5)),
                          pt(inch(139.5), inch(143.5)), pt(inch(132.5), inch(143.5))),
                 penetration_for=("VR-RADON-radon",), cuts_ceiling_below=False,
                 fireblock=_FIREBLOCK, fireblock_sealant="firestop-sealant"),
]
