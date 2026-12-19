# haus: editable
# The passive radon system MN 1303.2402 requires of every new Minnesota dwelling.
#
# Three elements, and every new house in the state needs all three: a sealed collection
# point under the floor, a pipe that carries the soil gas from it to above the roof, and a
# box beside the pipe so a fan can be added later without opening a wall. There is no
# "small house" exemption — this is the shortest complete version of the system.

from typehaus import (
    DeviceKind,
    ElectricalDevice,
    Mount,
    MountKind,
    PipeSystem,
    Sump,
    SumpPump,
    VentRun,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment, deg

# The collection point (subpart 3/4.E), in the slab at the basement's north-west corner,
# between the first two I-joist lines above. `sealed_cover=True` is what subpart 4.E grades.
# Its 18" basin touches FB-B-W's stone, so the footing tile (decision 164) drains into it.
SUMP = [
    Sump(uid="Q2CDVAATY2", tag="SM-RADON", position=pt(inch(23.5), ft(21)),
         diameter=inch(18), depth=inch(18), host_ref="SL-B-FLOOR",
         sealed_cover=True, radon_vent=True, vent_ref="VR-RADON",
         inlet_refs=("FB-B-W", "FB-B-N", "FB-B-E", "FB-B-S"),
         # The tile water leaves under power; a check valve holds the column.
         pump=SumpPump(model="1/3 hp submersible sump pump", horsepower=0.33,
                       discharge="daylight", circuit_ref="CKT-BSMT", check_valve=True)),
]

# The vent (subpart 5): up the basement corner, out through the west rim 18" above grade (x=-10"),
# then up the siding through the rake; the termination derives 12" above RF-MAIN. At y=21' it
# stands 2'+ above the gable window heads (subpart 5).
RISER = [
    VentRun(uid="BAMTTS248T", tag="VR-RADON", systems=(PipeSystem.RADON,), diameter=inch(3),
            chase_position=pt(inch(26), ft(21)), start_elevation=inch(-105.375),
            exit_elevation=inch(-6), exit_offset=pt(inch(-36), ft(0)),
            fan_power_ref="ED-RADON-FAN-JB",
            wall_ref="W-104", attachment="standing_seam_clamp"),
]

# The future fan's power (subpart 6): outside, on the siding beside the riser, never in the
# basement or other conditioned space.
FAN_BOX = [
    ElectricalDevice(uid="1S4K85KRDC", tag="ED-RADON-FAN-JB", kind=DeviceKind.JUNCTION_BOX,
                     circuit="CKT-RADON",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-104", face="right", distance_from_start=inch(54),
                         normal_gap=inch(0), rotation_offset=deg(90)))),
]
