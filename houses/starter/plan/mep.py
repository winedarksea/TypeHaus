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
    VentRun,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment, deg

# The collection point (subpart 3/4.E), in the slab at the basement's north-west corner,
# between the first two I-joist lines above. `sealed_cover=True` is what subpart 4.E grades.
SUMP = [
    Sump(uid="Q2CDVAATY2", tag="SM-RADON", position=pt(inch(26), ft(23)),
         diameter=inch(12), depth=inch(18), host_ref="SL-B-FLOOR",
         sealed_cover=True, radon_vent=True, vent_ref="VR-RADON"),
]

# The vent (subpart 5): up the basement corner, out through the west rim 18" above grade (x=-10"),
# then up the siding. The termination is hand-set until RF-MAIN exists (P3 re-routes the
# stack through the house and derives it 12" above the roof); 26'-0" clears the future
# ridge and every window head by more than 2'.
RISER = [
    VentRun(uid="BAMTTS248T", tag="VR-RADON", systems=(PipeSystem.RADON,), diameter=inch(3),
            chase_position=pt(inch(26), ft(23)), start_elevation=inch(-105.375),
            exit_elevation=inch(-6), exit_offset=pt(inch(-36), ft(0)),
            roof_termination_elevation=ft(26), fan_power_ref="ED-RADON-FAN-JB",
            wall_ref="W-104", attachment="standing_seam_clamp"),
]

# The future fan's power (subpart 6): outside, on the siding beside the riser, never in the
# basement or other conditioned space.
FAN_BOX = [
    ElectricalDevice(uid="1S4K85KRDC", tag="ED-RADON-FAN-JB", kind=DeviceKind.JUNCTION_BOX,
                     circuit="CKT-RADON",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-104", face="right", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(90)))),
]
