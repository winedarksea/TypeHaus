"""Shared door product catalog — the pocket-door family (→ CONTRIBUTING.md).

Doors were the conspicuous gap in the library. ``Library.door_types`` has always existed,
but every ``DoorType`` in the repo was authored house-locally, so two houses wanting the
same 30" interior door had to describe it twice. A door type is a product definition with
no house-specific geometry — each ``Door`` instance authors its own host and position — so
nothing about one was ever house-specific.

The pocket family goes first because it is the one door whose *type* carries real
consequences the plan cannot infer. A pocket:

- frames at roughly ``2W + 1"``, not ``W``. The commodity kits size the rough opening
  that way and ``resolve.framing.tables.pocket_run`` is that formula; a kit family named by
  ``DoorType.pocket_frame`` may publish its own (Eclisse: 74 1/2" at 36").
- leaves a run of wall as long as the leaf again with no stud to fasten to, no bay to bore
  and no depth to recess a box into. ``mep.pocket_occupancy`` refuses anything in it.
- is width-limited by the *kit*, not by the opening. The commodity series stop at 36" and
  125 lb; past that is a different, heavier product, which is why 48" is a separate record
  citing a separate source rather than one more row on the same ladder.

Widths follow the published kit ladders exactly. Heights do not vary: 6'-8" is the only
height the standard series is built for, and a taller pocket is a made-to-order frame.
"""

from __future__ import annotations

from typehaus import BypassDoorSpec, DoorType, u_us
from typehaus.quantities import ft, inch

# The slab as sold: 1 3/8" commodity hollow core, 1 3/4" solid core. A house stating its own
# type overrides it (catlin buys solid core at 1 3/8").
_HC = inch(1.375)
_SC = inch(1.75)

# The commodity ladder. One frame kit per door width, all-steel split studs on an extruded
# aluminium track, rated 125 lb per door and 3-1/2" minimum wall structure — an ordinary
# 2x4 partition takes it, which is why a pocket needs no assembly of its own.
_JOHNSON_1500 = (
    "Johnson Hardware 1500PF series pocket door frame kit "
    "(https://johnsonhardware.com/1500-series-pocket-door-frame-kits)"
)
# Past the commodity ladder the frame, the track and the hangers all change. Cavity Sliders'
# timber-framed cavity unit is published to 4'0" x 8'0" and carries the weight a 4'-0"
# solid-core leaf actually is.
_CAVITY_SLIDER = (
    "Cavity Sliders CS For Wood cavity slider pocket frame, 2x4 stud "
    "(https://www.cavitysliders.com/cavislider/cavity-slider-pocket-door-frame/2x4-stud/)"
)

DT_POCKET_INT_24 = DoorType(
    tag="DT-POCKET-INT-24", width=ft(2), height=ft(6, 8), operation="pocket",
    leaf_thickness=_HC, source=_JOHNSON_1500
)
DT_POCKET_INT_28 = DoorType(
    tag="DT-POCKET-INT-28",
    width=ft(2, 4),
    height=ft(6, 8),
    operation="pocket",
    leaf_thickness=_HC,
    source=_JOHNSON_1500,
)
DT_POCKET_INT_30 = DoorType(
    tag="DT-POCKET-INT-30",
    width=ft(2, 6),
    height=ft(6, 8),
    operation="pocket",
    leaf_thickness=_HC,
    source=_JOHNSON_1500,
)
DT_POCKET_INT_32 = DoorType(
    tag="DT-POCKET-INT-32",
    width=ft(2, 8),
    height=ft(6, 8),
    operation="pocket",
    leaf_thickness=_HC,
    source=_JOHNSON_1500,
)
DT_POCKET_INT_36 = DoorType(
    tag="DT-POCKET-INT-36", width=ft(3), height=ft(6, 8), operation="pocket",
    leaf_thickness=_HC,
    source=(_JOHNSON_1500 + "; Johnson 1560 series for 2x6 walls "
            "(https://johnsonhardware.com/1560-series-36-x-80-pocket-door-frame)"),
)
# The heavy-duty end of the family. Not a 1500PF size: that series stops at 36"/125 lb, and
# a 4'-0" solid-core leaf is past both. Keep the source distinct — a takeoff that orders a
# 1500PF kit for this door gets a frame the leaf will pull off the wall.
DT_POCKET_INT_48 = DoorType(
    tag="DT-POCKET-INT-48", width=ft(4), height=ft(6, 8), operation="pocket",
    leaf_thickness=_SC, source=_CAVITY_SLIDER
)

POCKET_DOOR_TYPES = (
    DT_POCKET_INT_24,
    DT_POCKET_INT_28,
    DT_POCKET_INT_30,
    DT_POCKET_INT_32,
    DT_POCKET_INT_36,
    DT_POCKET_INT_48,
)

# ``function`` is stated only where the PRODUCT decides it: an exterior swing is keyed, a
# sectional's only hardware is its operator, a bifold or bypass runs on its own track and
# takes no lockset. The interior swings and the pocket frames below leave it None on purpose
# — the same DT-INT-SWING32 is a passage set at a study and a privacy set at a bath, and a
# planning catalog cannot know which. A house that prices hardware per function states it on
# its own type (or splits the type), which is exactly what the field is for.
_STANDARD_SOURCE = (
    "Commodity door product class; select a listed product meeting the declared dimensions "
    "and performance."
)

# One set for every two-door width: only the track length and the leaves change. Sized on
# IN183834: opening 2W - 1", door + 2 3/8", 3/8" at the floor, 1 3/8" doors.
JOHNSON_138F_BYPASS = BypassDoorSpec(
    track_width=inch(3.459), track_height=inch(2.187), lane_pitch=inch(1.6875),
    floor_clearance=inch(0.375), head_over_leaf=inch(2.375), overlap=inch(1),
    door_thickness=inch(1.375), guide_width=inch(1.25), guide_depth=inch(4.5),
    guide_height=inch(0.75), pull_diameter=inch(2.125), pull_height=inch(36),
    source="Johnson Hardware 138F (page, catalog CA138FSD Rev 03/16, install sheet "
           "IN183834 Rev 9/23): track 3.459 x 2.187in (138F600x600.jpg); lanes "
           "~1 11/16in c-c MEASURED off that drawing; 2135 guide size estimated off "
           "the catalog image; pull centred 36in up.",
)

STANDARD_DOOR_TYPES = (
    DoorType(
        tag="DT-EXT-SWING36",
        width=ft(3),
        height=ft(6, 8),
        exterior=True,
        function="entry",
        u_factor=u_us(0.20),
        source=_STANDARD_SOURCE,
    ),
    DoorType(
        tag="DT-EXT-FRENCH60",
        width=ft(5),
        height=ft(6, 8),
        exterior=True,
        function="entry",
        operation="double_swing",
        glazed=True,
        tempered=True,
        u_factor=u_us(0.20),
        shgc=0.35,
        vt=0.5,
        source=_STANDARD_SOURCE,
    ),
    DoorType(tag="DT-INT-SWING24", width=ft(2), height=ft(6, 8),
             leaf_thickness=_HC, source=_STANDARD_SOURCE),
    DoorType(tag="DT-INT-SWING28", width=ft(2, 4), height=ft(6, 8),
             leaf_thickness=_HC, source=_STANDARD_SOURCE),
    DoorType(tag="DT-INT-SWING30", width=ft(2, 6), height=ft(6, 8),
             leaf_thickness=_HC, source=_STANDARD_SOURCE),
    DoorType(tag="DT-INT-SWING32", width=ft(2, 8), height=ft(6, 8),
             leaf_thickness=_HC, source=_STANDARD_SOURCE),
    # Solid-core siblings for privacy doors (bedrooms, baths, study): the same leaf sizes.
    DoorType(tag="DT-INT-SWING30-SC", width=ft(2, 6), height=ft(6, 8), core="solid",
             leaf_thickness=_SC, source=_STANDARD_SOURCE),
    DoorType(tag="DT-INT-SWING32-SC", width=ft(2, 8), height=ft(6, 8), core="solid",
             leaf_thickness=_SC, source=_STANDARD_SOURCE),
    DoorType(tag="DT-INT-SWING36", width=ft(3), height=ft(6, 8),
             leaf_thickness=_HC, source=_STANDARD_SOURCE),
    DoorType(
        tag="DT-INT-SWING30-GLAZED",
        width=ft(2, 6),
        height=ft(6, 8),
        glazed=True,
        tempered=True,
        leaf_thickness=_HC,
        source=_STANDARD_SOURCE,
    ),
    DoorType(
        tag="DT-INT-SWING36-TRIMLESS",
        width=ft(3),
        height=ft(6, 8),
        trimless=True,
        leaf_thickness=_HC,
        source=_STANDARD_SOURCE,
    ),
    *(DoorType(tag=f"DT-INT-BIFOLD{width}", width=inch(width), height=ft(6, 8),
               operation="bifold", function="closet", leaf_thickness=_HC,
               bifold_panels=2, source=_STANDARD_SOURCE)
      for width in (24, 30, 36)),
    DoorType(
        tag="DT-INT-BIFOLD56",
        width=ft(4, 8),
        height=ft(6, 8),
        operation="bifold",
        function="closet",
        leaf_thickness=_HC,
        source=_STANDARD_SOURCE,
    ),
    DoorType(
        tag="DT-INT-BYPASS48",
        width=ft(4),
        height=ft(6, 8),
        operation="slide",
        function="closet",
        leaf_thickness=_HC,
        bypass_door=JOHNSON_138F_BYPASS,
        source=_STANDARD_SOURCE + " On a Johnson 138F482D, two 24in leaves.",
    ),
    DoorType(
        tag="DT-INT-BYPASS60",
        width=ft(5),
        height=ft(6, 8),
        operation="slide",
        function="closet",
        leaf_thickness=_HC,
        bypass_door=JOHNSON_138F_BYPASS,
        source=_STANDARD_SOURCE + " On a Johnson 138F602D, two 30in leaves.",
    ),
    DoorType(
        tag="DT-INT-DOUBLE60",
        width=ft(5),
        height=ft(6, 8),
        operation="double_swing",
        core="solid",
        leaf_thickness=_SC,
        source=_STANDARD_SOURCE,
    ),
    DoorType(
        tag="DT-EXT-OVERHEAD192",
        width=ft(16),
        height=ft(7),
        exterior=True,
        operation="overhead",
        function="overhead",
        source=_STANDARD_SOURCE,
    ),
)

ALL_DOOR_TYPES = (*POCKET_DOOR_TYPES, *STANDARD_DOOR_TYPES)

# A single-car sectional (decision #171). Opt-in: not in ALL_DOOR_TYPES. IRC R609.4 asks a
# garage door tested to ANSI/DASMA 108; the ordered model's label states its design pressure.
DT_EXT_OVERHEAD108 = DoorType(
    tag="DT-EXT-OVERHEAD108", width=ft(9), height=ft(7), exterior=True, operation="overhead",
    function="overhead",
    source="9'-0\" x 7'-0\" steel sectional on 2\" track, rough opening = door size, 12\" "
           "headroom for a trolley operator; IRC R609.4 (ANSI/DASMA 108) per the maker's label",
)


# Short leaves for service and under-stair openings, where the head cannot give 6'-8".
# Opt-in: not in ALL_DOOR_TYPES.
DT_INT_ACCESS24 = DoorType(
    tag="DT-INT-ACCESS24", width=ft(2), height=ft(3), function="passage", leaf_thickness=_HC,
    source="2'-0\" x 3'-0\" service door: IRC M1305.1.3 asks a passageway of not less than "
           "30 in. high and 22 in. wide to reach an appliance",
)
DT_INT_CLOSET24 = DoorType(
    tag="DT-INT-CLOSET24", width=ft(2), height=ft(6), function="closet", leaf_thickness=_HC,
    source="2'-0\" x 6'-0\" closet leaf, for a head (under a stair flight) that cannot "
           "give 6'-8\" plus a header",
)
