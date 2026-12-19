# haus: editable
# Drain, waste and vent (P6b). MN 4714 is the 2018 UPC.
#
# One 3" soil stack drops plumb in W-131 (the 2x6 bath | laundry wall) at x=22'-3 1/2",
# in the joist bay that both decks leave open there, to a 4" building drain under the slab.
# That drain leaves south (the street) through a sleeve cast in FT-B-S. The vent stack rises
# in W-212's 2x6 cavity and out through RF-MAIN; every fixture vent ties into it. The
# basement is unfinished, so drains there hang exposed under the joists.

from typehaus import (
    DrainCleanout,
    FloorOpening,
    FloorOpeningPurpose,
    Layer,
    LayerFunction,
    PipeRun,
    PipeSystem,
    Service,
    SleevePenetration,
    VentRun,
    inch,
    pt,
)

# Basement datum (-8'-9 3/8"): the slab top is 0. The drain's crown stays under the slab's
# 4", and every drain falls 5/16"/ft (UPC 708.1's 1/4" plus the house's 1/16" in hand).
DRAINS_BASEMENT = [
    PipeRun(uid="2RGJ3ZE4QP", tag="PR-B-BLDG-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(267.5), inch(54.5)), pt(inch(267.5), inch(-18))),
            diameter=inch(4), material="pvc",
            elevations=(inch(-9), inch(-10.9))),
    # Bath 1's collector, hung exposed under FS-MAIN's joists: south under W-126's plumbing
    # bay, taking the WC, lavatory and tub drops, then west into the stack's side.
    PipeRun(uid="9HZ1HE2RG8", tag="PR-B-BATH1-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(297.875), inch(126.5)), pt(inch(297.875), inch(54.5)),
                  pt(inch(267.5), inch(54.5))),
            diameter=inch(3), material="pvc",
            elevations=(inch(89.875), inch(87.895), inch(87.06))),
]

# UPC 719.1 at the sewer connection, inside the wall: a two-way cleanout capped flush in the
# slab 2'-0" short of FT-B-S. Two-way inside the wall is also 707.4 exception 4, so it
# stands in for an upper-terminal cleanout where the stack lands.
CLEANOUTS_BASEMENT = [
    DrainCleanout(uid="30HWJBZGEN", tag="CO-B-SEWER", pipe_ref="PR-B-BLDG-DRAIN",
                  position=pt(inch(267.5), inch(24)), fitting_elevation=inch(-9.8),
                  cap_position=pt(inch(267.5), inch(24)), cap_elevation=inch(0),
                  direction="two_way", access="floor",
                  clear_width=inch(24), clear_depth=inch(24)),
]

# UPC 707.4: the kitchen drain's upper terminal is its cabinet tee, a cleanout tee.
CLEANOUTS_MAIN = [
    DrainCleanout(uid="X1XVYNSE38", tag="CO-M-KITCHEN", pipe_ref="PR-M-KITCHEN-DRAIN",
                  position=pt(inch(346.5), inch(15)), fitting_elevation=inch(15.4),
                  cap_position=pt(inch(346.5), inch(15)), cap_elevation=inch(18.5),
                  access="cabinet", clear_width=inch(24), clear_depth=inch(24)),
]

# Through FT-B-S, centred on the pipe (invert -10.32" at y=4", project -9'-7 11/16"):
# UPC 314.1 protection where the drain crosses the footing.
SLEEVES_BASEMENT = [
    SleevePenetration(uid="5XY5AGSJ9R", tag="SP-B-SEWER-EXIT", host_ref="FT-B-S",
                      position=pt(inch(267.5), inch(4)), pipe_diameter=inch(4),
                      sleeve_diameter=inch(6), axis="horizontal", purpose=Service.DRAIN,
                      center_elevation=inch(-113.69)),
    # The stack's pass through the slab to the drain's head, set before the pour.
    SleevePenetration(uid="7XB5CYZGQR", tag="SP-B-SLAB-STACK", host_ref="SL-B-FLOOR",
                      position=pt(inch(267.5), inch(54.5)), pipe_diameter=inch(3),
                      sleeve_diameter=inch(4)),
    # The kitchen drain's pass down through the slab, 2'-6" in from the south wall.
    SleevePenetration(uid="J12A0V99GY", tag="SP-B-SLAB-KITCHEN", host_ref="SL-B-FLOOR",
                      position=pt(inch(342), inch(30)), pipe_diameter=inch(2),
                      sleeve_diameter=inch(3)),
]

# Filed on main (datum 0'-0"), so these elevations are absolute. The stack's head is in
# FS-UPPER's 256-272 bay, where Bath 2's collector lands; its foot is the building drain's.
DRAINS_MAIN = [
    PipeRun(uid="HEC5AE4GVY", tag="PR-M-SOIL-STACK", system=PipeSystem.DRAIN,
            diameter=inch(3), material="pvc",
            path=(pt(inch(267.5), inch(54.5)), pt(inch(267.5), inch(54.5)),
                  pt(inch(267.5), inch(54.5)), pt(inch(267.5), inch(54.5))),
            elevations=(inch(103.136), inch(97), inch(0.75), inch(-114.375)),
            wall_refs=(None, "W-131", None)),
    # Bath 1. Each fixture's arm reaches W-126's x=24'-9 7/8" line (east of the single
    # joist that line keeps north of the cheek's double), takes its vent tee there and drops
    # to the collector. Studs at 86 1/2", 102 1/2" and 134 1/2" set the bays.
    PipeRun(uid="TH9F6TSXS3", tag="PR-M-BATH1-TUB-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2),
            material="pvc",
            path=(pt(inch(290.5), inch(72.5)), pt(inch(290.5), inch(84)),
                  pt(inch(297.875), inch(84)), pt(inch(297.875), inch(84))),
            elevations=(inch(-3), inch(-3.33), inch(-3.55), inch(-16.669)),
            serves=("FX-Bath1-TUB",)),
    PipeRun(uid="TMKDQZCBJN", tag="PR-M-BATH1-LAV-DRAIN", system=PipeSystem.DRAIN, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(297.875), inch(105)), pt(inch(297.875), inch(105)),
                  pt(inch(297.875), inch(105))),
            elevations=(inch(18), inch(-4), inch(-16.091)),
            serves=("FX-Bath1-LAV",)),
    PipeRun(uid="ZBDS1K3BN9", tag="PR-M-BATH1-WC-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3),
            material="pvc",
            path=(pt(inch(279.75), inch(135)), pt(inch(279.75), inch(135)),
                  pt(inch(279.75), inch(126.5)), pt(inch(297.875), inch(126.5)),
                  pt(inch(297.875), inch(126.5))),
            elevations=(inch(0), inch(-5), inch(-5.25), inch(-5.75), inch(-15.5)),
            serves=("FX-Bath1-WC",)),
    # Kitchen sink, on the exterior wall under WIN: the trap arm's tee is in the cabinet,
    # clear of the rim and sill, and the waste drops through the floor, north under the
    # joists clear of FT-B-S, through the slab and west to the building drain.
    PipeRun(uid="EDS2251MDF", tag="PR-M-KITCHEN-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2),
            material="pvc",
            path=(pt(inch(346.5), inch(17)), pt(inch(346.5), inch(12.5)),
                  pt(inch(346.5), inch(12.5)), pt(inch(342), inch(12.5)),
                  pt(inch(342), inch(30)), pt(inch(342), inch(30)), pt(inch(267.5), inch(30))),
            elevations=(inch(16), inch(15.86), inch(-14), inch(-14.15), inch(-14.65),
                        inch(-112.8), inch(-115.02)),
            serves=("FX-Kitchen-SINK",)),
]

# Upper datum (9'-1 3/4"). Bath 2 is a UPC 908.2 bathroom group: the tub's dry vent
# rises from the collector's head in W-212, the WC wet-vents into it downstream, and the
# lavatory (dry-vented on its own) drains straight to the stack, so the WC stays last.
DRAINS_UPPER = [
    PipeRun(uid="2HHNHQJDB7", tag="PR-U-BATH2-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(297.625), inch(137.625)), pt(inch(297.625), inch(90)),
                  pt(inch(267.5), inch(90)), pt(inch(267.5), inch(54.5))),
            diameter=inch(3), material="pvc",
            elevations=(inch(-3.5), inch(-4.81), inch(-5.638), inch(-6.614)),
            serves=("FX-Bath2-TUB", "FX-Bath2-WC")),
    PipeRun(uid="8D6TJZMFTG", tag="PR-U-BATH2-TUB-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2),
            material="pvc",
            path=(pt(inch(290.5), inch(137.625)), pt(inch(297.625), inch(137.625))),
            elevations=(inch(-3), inch(-3.5)),
            serves=("FX-Bath2-TUB",)),
    PipeRun(uid="EXBG6P1SV6", tag="PR-U-BATH2-WC-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3),
            material="pvc",
            path=(pt(inch(279.75), inch(103)), pt(inch(279.75), inch(103)),
                  pt(inch(279.75), inch(90))),
            elevations=(inch(0), inch(-4.6), inch(-5.302)),
            serves=("FX-Bath2-WC",)),
    PipeRun(uid="8BD5N6A9CY", tag="PR-U-BATH2-LAV-DRAIN", system=PipeSystem.DRAIN, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(297.625), inch(82)), pt(inch(297.625), inch(82)),
                  pt(inch(276), inch(82)), pt(inch(276), inch(54.5)),
                  pt(inch(269), inch(54.5))),
            elevations=(inch(18), inch(-4), inch(-4.6), inch(-7), inch(-7.2)),
            serves=("FX-Bath2-LAV",)),
]

# R302.11 item 4: the stack's framed hole through FS-MAIN (6" square in the 256-272 bay,
# under W-131's plates), fireblocked with plywood and sealant like the radon riser's.
_FIREBLOCK = (Layer(name="fireblock", material_ref="plywood-subfloor", thickness=inch(0.75),
                    function=LayerFunction.SHEATHING),)
DECK_HOLES_MAIN = [
    FloorOpening(uid="GV9FS5BXEA", tag="FO-M-SOIL-STACK", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(264.5), inch(51.5)), pt(inch(270.5), inch(51.5)),
                          pt(inch(270.5), inch(57.5)), pt(inch(264.5), inch(57.5))),
                 penetration_for=("PR-M-SOIL-STACK",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]

# The through-roof vent (UPC 904.1 counts it). It starts at the upper floor in W-212's
# 108-124" bay and leaves straight up through RF-MAIN's south slope; the termination
# derives 12" over the roof. 3" all the way, so MN 4714.0906's increaser is not needed.
VENT_STACK = [
    VentRun(uid="7DM939V6XQ", tag="VR-STACK", systems=(PipeSystem.VENT,), diameter=inch(3),
            chase_position=pt(inch(297.125), inch(116)), start_elevation=inch(112),
            exit_elevation=inch(235), exit_offset=pt(inch(0), inch(0))),
]

# Vents rise plumb to 6" over the highest rim they serve before running level, and every
# level leg climbs 1/8"/ft toward VR-STACK (UPC 905.1-905.3).
# Main-filed (absolute): Bath 1's three vents climb W-126 into FS-UPPER's 297-303 bay,
# north in it to W-212's 140-152" bay and up onto Bath 2's vent over the tub's rim. The
# kitchen sink's vent (1 1/4") offsets at 45 degrees into W-101E's inner cavity, runs under
# the window sill to the 328-341" bay, rises past the inside of the joists' bearing blocks
# into FS-UPPER and north and west onto the same header.
VENTS_MAIN = [
    PipeRun(uid="B0MJR6ZC3M", tag="PR-M-BATH1-VENT", system=PipeSystem.VENT, diameter=inch(1.5), material="pvc",
            path=(pt(inch(297.875), inch(84)), pt(inch(297.875), inch(84)),
                  pt(inch(297.875), inch(148)), pt(inch(297.875), inch(148)),
                  pt(inch(297.875), inch(138.4))),
            elevations=(inch(-3.55), inch(100), inch(100.67), inch(200.9), inch(201)),
            serves=("FX-Bath1-TUB",)),
    PipeRun(uid="NTKFPKRVC3", tag="PR-M-BATH1-LAV-VENT", system=PipeSystem.VENT, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(297.875), inch(105)), pt(inch(297.875), inch(105))),
            elevations=(inch(18), inch(100.22)),
            serves=("FX-Bath1-LAV",)),
    PipeRun(uid="4ZBTB1PYEZ", tag="PR-M-BATH1-WC-VENT", system=PipeSystem.VENT, diameter=inch(2),
            material="pvc",
            path=(pt(inch(297.875), inch(126.5)), pt(inch(297.875), inch(126.5))),
            elevations=(inch(-5.75), inch(100.44)),
            serves=("FX-Bath1-WC",)),
    PipeRun(uid="RFQK4J3MMY", tag="PR-M-KITCHEN-VENT", system=PipeSystem.VENT, diameter=inch(1.25),
            material="pvc",
            path=(pt(inch(346.5), inch(12.5)), pt(inch(346.5), inch(4.75)),
                  pt(inch(346.5), inch(4.75)), pt(inch(331), inch(4.75)),
                  pt(inch(331), inch(4.75)), pt(inch(331), inch(90)), pt(inch(300), inch(90))),
            elevations=(inch(15.86), inch(23.7), inch(25.2), inch(25.36), inch(99.75),
                        inch(100.66), inch(100.98)),
            serves=("FX-Kitchen-SINK",)),
]

# Upper-filed: the tub's dry vent (which also wet-vents the WC) and the lavatory's, both
# up W-212 and level into VR-STACK's side.
VENTS_UPPER = [
    PipeRun(uid="XBNFPSB83M", tag="PR-U-BATH2-VENT", system=PipeSystem.VENT, diameter=inch(2), material="pvc",
            path=(pt(inch(297.625), inch(137.625)), pt(inch(297.625), inch(137.625)),
                  pt(inch(297.625), inch(117.75))),
            elevations=(inch(-3.5), inch(91.25), inch(91.46)),
            serves=("FX-Bath2-TUB", "FX-Bath2-WC")),
    PipeRun(uid="0N1R3VX0GZ", tag="PR-U-BATH2-LAV-VENT", system=PipeSystem.VENT, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(297.625), inch(82)), pt(inch(297.625), inch(82)),
                  pt(inch(297.625), inch(114.25))),
            elevations=(inch(18), inch(47.25), inch(47.6)),
            serves=("FX-Bath2-LAV",)),
]
