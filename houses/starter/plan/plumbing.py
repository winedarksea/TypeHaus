# haus: editable
# Drain, waste and vent (P6b). MN 4714 is the 2018 UPC.
#
# The wet wall is W-131 (main) under W-255 (upper), 2x6, x=20'-6". Each storey's fixtures
# take their trap arm's vent tee on the wall's centreline (Bath 3's 1 1/4" east of it), then
# turn down into a 3" collector laid IN the 240-256 joist bay under the wall (Baths 1 and 2
# south on a 45, into a wye); the basement ceiling below is full of ductwork. Both
# collectors fall south to one 3" soil stack at y=18'-2", plumb through FS-MAIN and the slab
# to a 4" building drain that leaves south under FT-B-S. The stack's own vent (VR-STACK)
# rises straight from the upper collector's head and is the one plumbing pipe through the
# roof: the fixture vents tie into a 2" header under W-255's top plates that ends on it, and
# the laundry vent (plan/mep.py) joins it in the attic. A future basement bath is roughed in.

from typehaus import (
    DrainCleanout,
    PipeRun,
    PipeSystem,
    PlateTie,
    Service,
    SleevePenetration,
    VentRun,
    inch,
    pt,
)
from typehaus.model.vent_run import VentIncreaser

# Basement datum (-8'-9 3/8"): the slab top is 0; the drain runs in the stone under the
# XPS, falling 0.33"/ft (UPC 708.1's 1/4" plus the house's 1/16" margin). Every drain in
# this house falls 0.33"/ft.
DRAINS_BASEMENT = [
    PipeRun(uid="2RGJ3ZE4QP", tag="PR-B-MAIN-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(252), inch(218)), pt(inch(322), inch(218)), pt(inch(322), inch(-18))),
            diameter=inch(4), material="pvc",
            elevations=(inch(-9.4), inch(-11.33), inch(-17.58))),
]

# UPC 719.1 at the sewer connection, inside the wall: a two-way cleanout capped flush in the
# slab 2'-0" short of FT-B-S, which also stands in for the stack's base cleanout (707.4 ex. 4).
CLEANOUTS_BASEMENT = [
    DrainCleanout(uid="30HWJBZGEN", tag="CO-B-SEWER", pipe_ref="PR-B-MAIN-DRAIN",
                  position=pt(inch(322), inch(24)), fitting_elevation=inch(-16.425),
                  cap_position=pt(inch(322), inch(24)), cap_elevation=inch(0),
                  direction="two_way", access="floor",
                  clear_width=inch(24), clear_depth=inch(24)),
]

# UPC 707.4: the kitchen arm's cleanout tee in the sink base.
CLEANOUTS_MAIN = [
    DrainCleanout(uid="X1XVYNSE38", tag="CO-M-KITCHEN", pipe_ref="PR-M-KITCHEN-DRAIN",
                  position=pt(inch(256), inch(253)), fitting_elevation=inch(15.64),
                  cap_position=pt(inch(256), inch(253)), cap_elevation=inch(18.5),
                  access="cabinet", clear_width=inch(24), clear_depth=inch(24)),
]

# Through FT-B-S, centred on the pipe (project -10'-0 11/32"): UPC 314.1 protection where
# the drain passes under the footing.
SLEEVES_BASEMENT = [
    SleevePenetration(uid="5XY5AGSJ9R", tag="SP-B-SEWER-EXIT", host_ref="FT-B-S",
                      position=pt(inch(322), inch(4)), pipe_diameter=inch(4),
                      sleeve_diameter=inch(6), axis="horizontal", purpose=Service.DRAIN,
                      center_elevation=inch(-120.35)),
    # The stack's pass through the slab, set before the pour.
    SleevePenetration(uid="7XB5CYZGQR", tag="SP-B-SLAB-STACK", host_ref="SL-B-FLOOR",
                      position=pt(inch(246), inch(218)), pipe_diameter=inch(3),
                      sleeve_diameter=inch(4)),
]

# Filed on main (datum 0'-0"), so these elevations are absolute. The stack's head is the
# upper collector's end in FS-UPPER; Bath 1's collector enters its side in FS-MAIN; its foot
# is a long-sweep heel under the slab onto the building drain.
DRAINS_MAIN = [
    PipeRun(uid="HEC5AE4GVY", tag="PR-M-SOIL-STACK", system=PipeSystem.DRAIN,
            diameter=inch(3), material="pvc",
            path=(pt(inch(246), inch(218)), pt(inch(246), inch(218)),
                  pt(inch(246), inch(218)), pt(inch(246), inch(218)), pt(inch(252), inch(218))),
            elevations=(inch(101.24), inch(97.875), inch(0), inch(-114.61), inch(-114.775)),
            wall_refs=(None, "W-131", None, None)),
    PipeRun(uid="9HZ1HE2RG8", tag="PR-M-BATH1-COLLECTOR", system=PipeSystem.DRAIN,
            path=(pt(inch(246), inch(285.326)), pt(inch(246), inch(218))),
            diameter=inch(3), material="pvc",
            elevations=(inch(-6.574), inch(-8.425)),
            serves=("FX-Bath1-SHOWER", "FX-Bath1-WC", "FX-Bath1-LAV")),
    PipeRun(uid="TH9F6TSXS3", tag="PR-M-BATH1-SHOWER-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2),
            material="pvc",
            path=(pt(inch(224.75), inch(288)), pt(inch(246), inch(288)), pt(inch(246), inch(285.326))),
            elevations=(inch(-3.3), inch(-3.9), inch(-6.574)),
            serves=("FX-Bath1-SHOWER",)),
    PipeRun(uid="ZBDS1K3BN9", tag="PR-M-BATH1-WC-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3),
            material="pvc",
            path=(pt(inch(230.625), inch(250)), pt(inch(230.625), inch(250)),
                  pt(inch(246), inch(250)), pt(inch(246), inch(246.303))),
            elevations=(inch(0), inch(-3.5), inch(-3.95), inch(-7.647)),
            serves=("FX-Bath1-WC",)),
    PipeRun(uid="TMKDQZCBJN", tag="PR-M-BATH1-LAV-DRAIN", system=PipeSystem.DRAIN, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(240.5), inch(217)), pt(inch(240.5), inch(226)), pt(inch(246), inch(226)),
                  pt(inch(246), inch(226)), pt(inch(246), inch(223.5))),
            elevations=(inch(20.37), inch(20.12), inch(19.96), inch(-5.774), inch(-8.274)),
            serves=("FX-Bath1-LAV",)),
    # The sink's arm runs in the base to its vent tee at the cabinet back, drops through the
    # cabinet floor into the 240-256 bay and west onto the collector.
    PipeRun(uid="EDS2251MDF", tag="PR-M-KITCHEN-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2),
            material="pvc",
            path=(pt(inch(258.5), inch(243.875)), pt(inch(258.5), inch(253)), pt(inch(252), inch(253)),
                  pt(inch(252), inch(253)), pt(inch(247.25), inch(253)), pt(inch(246), inch(253))),
            elevations=(inch(16), inch(15.72), inch(15.52), inch(-3.5), inch(-3.75),
                        inch(-7.46)),
            serves=("FX-Kitchen-SINK",)),
]

# Upper datum (9'-1 3/4"): Bath 2 west of W-255, Bath 3 east, one collector under the wall.
DRAINS_UPPER = [
    PipeRun(uid="2HHNHQJDB7", tag="PR-U-BATHS-COLLECTOR", system=PipeSystem.DRAIN,
            path=(pt(inch(246), inch(288.845)), pt(inch(246), inch(218))),
            diameter=inch(3), material="pvc",
            elevations=(inch(-6.56), inch(-8.51)),
            serves=("FX-Bath2-TUB", "FX-Bath2-WC", "FX-Bath2-LAV", "FX-Bath3-SHOWER",
                    "FX-Bath3-WC", "FX-Bath3-LAV")),
    PipeRun(uid="8D6TJZMFTG", tag="PR-U-BATH2-TUB-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2),
            material="pvc",
            path=(pt(inch(234.25), inch(291.375)), pt(inch(246), inch(291.375)), pt(inch(246), inch(288.845))),
            elevations=(inch(-3.7), inch(-4.03), inch(-6.56)),
            serves=("FX-Bath2-TUB",)),
    PipeRun(uid="EXBG6P1SV6", tag="PR-U-BATH2-WC-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3),
            material="pvc",
            path=(pt(inch(230.625), inch(250)), pt(inch(230.625), inch(250)),
                  pt(inch(246), inch(250)), pt(inch(246), inch(246.217))),
            elevations=(inch(0), inch(-3.5), inch(-3.95), inch(-7.733)),
            serves=("FX-Bath2-WC",)),
    PipeRun(uid="8BD5N6A9CY", tag="PR-U-BATH2-LAV-DRAIN", system=PipeSystem.DRAIN, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(240.5), inch(217)), pt(inch(240.5), inch(226)), pt(inch(246), inch(226)),
                  pt(inch(246), inch(226)), pt(inch(246), inch(223.5))),
            elevations=(inch(20.37), inch(20.12), inch(19.96), inch(-5.859), inch(-8.359)),
            serves=("FX-Bath2-LAV",)),
    PipeRun(uid="BYSAW1Q3GZ", tag="PR-U-BATH3-SHOWER-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2), material="pvc",
            path=(pt(inch(291), inch(290.75)), pt(inch(247.25), inch(285.9)), pt(inch(246), inch(283.8))),
            elevations=(inch(-3.3), inch(-4.6), inch(-6.699)),
            serves=("FX-Bath3-SHOWER",)),
    PipeRun(uid="6G3Q1WYACY", tag="PR-U-BATH3-WC-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3), material="pvc",
            path=(pt(inch(261.375), inch(255)), pt(inch(261.375), inch(255)),
                  pt(inch(247.25), inch(255)), pt(inch(246), inch(255))),
            elevations=(inch(0), inch(-3.5), inch(-3.933), inch(-7.491)),
            serves=("FX-Bath3-WC",)),
    # The vanity's arm runs to its vent tee at the cabinet back and drops through the cabinet
    # floor (the wall below carries the stair-well header), north in the 272-288 bay and west
    # through joists 272 and 256 to the collector (the kitchen sink's pattern).
    PipeRun(uid="PCPCBTXD06", tag="PR-U-BATH3-LAV-DRAIN", system=PipeSystem.DRAIN, diameter=inch(1.5), material="pvc",
            path=(pt(inch(280), inch(208)), pt(inch(280), inch(203)), pt(inch(280), inch(203)),
                  pt(inch(280), inch(230)), pt(inch(247.25), inch(230)), pt(inch(246), inch(230))),
            elevations=(inch(18.15), inch(18), inch(-3.5), inch(-4.24), inch(-5.14), inch(-8.18)),
            serves=("FX-Bath3-LAV",)),
]

# The stack vent: straight up from the upper collector's head in W-255's 214-230 bay and out
# the north slope. It is the only vent terminal, and steps from 3" to 4" in the cellulose
# (MN 4714.0906 subp. 3): a fourth closet makes the required sewer 4", and UPC 904.1 wants
# the vents to total its area.
VENT_STACK = [
    VentRun(uid="7DM939V6XQ", tag="VR-STACK", systems=(PipeSystem.VENT,), diameter=inch(3),
            chase_position=pt(inch(246), inch(218)), start_elevation=inch(101.24),
            exit_elevation=inch(272), exit_offset=pt(inch(0), inch(0)),
            vent_increaser=VentIncreaser(diameter=inch(4), elevation=inch(220))),
]

# Vents rise plumb to 6" over the rim they serve (a shower's body top is 7 ft) before
# running level; level legs climb toward VR-STACK (UPC 905.1-905.3). Main-filed, absolute:
# the shower's vent climbs W-131 to 91 1/2", north into the 294-306 bay (clear of the upper
# collector), up through FS-UPPER and back south under W-255's plates as the header.
VENTS_MAIN = [
    PipeRun(uid="B0MJR6ZC3M", tag="PR-M-MAIN-VENT", system=PipeSystem.VENT, diameter=inch(2), material="pvc",
            # 1/2" off centre in the end bay, clear of the hot riser's sleeve (PR-B-HW-UPPER).
            path=(pt(inch(246), inch(288)), pt(inch(246), inch(288)),
                  pt(inch(245.5), inch(300)), pt(inch(245.5), inch(300)),
                  pt(inch(246), inch(250)), pt(inch(246), inch(218))),
            elevations=(inch(-3.9), inch(91.5), inch(91.7), inch(201.75), inch(202.38),
                        inch(202.78)),
            serves=("FX-Bath1-SHOWER",)),
    PipeRun(uid="4ZBTB1PYEZ", tag="PR-M-BATH1-WC-VENT", system=PipeSystem.VENT, diameter=inch(2),
            material="pvc",
            path=(pt(inch(246), inch(250)), pt(inch(246), inch(250)),
                  pt(inch(246), inch(288))),
            elevations=(inch(-3.95), inch(91), inch(91.5)),
            serves=("FX-Bath1-WC",)),
    PipeRun(uid="NTKFPKRVC3", tag="PR-M-BATH1-LAV-VENT", system=PipeSystem.VENT, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(246), inch(226)), pt(inch(246), inch(226)),
                  pt(inch(246), inch(250))),
            elevations=(inch(19.96), inch(44.5), inch(44.8)),
            serves=("FX-Bath1-LAV",)),
    PipeRun(uid="RFQK4J3MMY", tag="PR-M-KITCHEN-VENT", system=PipeSystem.VENT, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(252), inch(253)), pt(inch(246), inch(253)), pt(inch(246), inch(253))),
            elevations=(inch(15.52), inch(21.52), inch(91.04)),
            serves=("FX-Kitchen-SINK",)),
]

# Upper-filed: each vent rises to the header (PR-M-MAIN-VENT's level leg, 92"-93" here).
VENTS_UPPER = [
    PipeRun(uid="XBNFPSB83M", tag="PR-U-BATH2-VENT", system=PipeSystem.VENT, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(246), inch(291.375)), pt(inch(245.59), inch(291.375))),
            elevations=(inch(-4.03), inch(92.112)),
            serves=("FX-Bath2-TUB",)),
    PipeRun(uid="Y9D0VJ9CCG", tag="PR-U-BATH2-WC-VENT", system=PipeSystem.VENT, diameter=inch(2), material="pvc",
            path=(pt(inch(246), inch(250)), pt(inch(246), inch(250))),
            elevations=(inch(-3.95), inch(92.625)),
            serves=("FX-Bath2-WC",)),
    PipeRun(uid="0N1R3VX0GZ", tag="PR-U-BATH2-LAV-VENT", system=PipeSystem.VENT, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(246), inch(226)), pt(inch(246), inch(226)),
                  pt(inch(246), inch(238)), pt(inch(246), inch(238))),
            elevations=(inch(19.96), inch(44.5), inch(44.65), inch(92.79)),
            serves=("FX-Bath2-LAV",)),
    PipeRun(uid="WY4BTD7CW3", tag="PR-U-BATH3-SHOWER-VENT", system=PipeSystem.VENT, diameter=inch(1.5), material="pvc",
            path=(pt(inch(247.25), inch(285.9)), pt(inch(247.25), inch(285.9)),
                  pt(inch(245.66), inch(284.5))),
            elevations=(inch(-4.6), inch(90.07), inch(92.19)),
            serves=("FX-Bath3-SHOWER",)),
    # The vanity's vent: up W-224E to 42" (7 3/4" over the rim), west under the mirror's
    # backing to x=254, west of the glass, up through the plates and onto VR-STACK just over
    # the ceiling (VR-RADON fills W-255's south end).
    PipeRun(uid="MS2XPTR275", tag="PR-U-BATH3-LAV-VENT", system=PipeSystem.VENT, diameter=inch(1.5), material="pvc",
            path=(pt(inch(280), inch(203)), pt(inch(280), inch(198)), pt(inch(280), inch(198)),
                  pt(inch(254), inch(198)), pt(inch(254), inch(198)), pt(inch(246), inch(218))),
            elevations=(inch(18), inch(23), inch(42), inch(42.55), inch(99), inch(100)),
            serves=("FX-Bath3-LAV",)),
    PipeRun(uid="SY4A38AKVH", tag="PR-U-BATH3-WC-VENT", system=PipeSystem.VENT, diameter=inch(2), material="pvc",
            path=(pt(inch(247.25), inch(255)), pt(inch(247.25), inch(255)),
                  pt(inch(246), inch(257.2))),
            elevations=(inch(-3.933), inch(90.01), inch(92.54)),
            serves=("FX-Bath3-WC",)),
]

# --- Basement bathroom rough-in: a future 3/4 bath under Bath 1 -----------------------------
# The room will be x 160-243, y 200-260 (plan/storeys/basement_finish.py): its east wall, under
# W-131, swallows the soil stack. Lav stub in the 2x6 north wall at (200.5, 263.5), a 60 x 32
# shower across the west end, the closet on the stair wall at (227.5, 212.25). Capped at the slab.
# UPC 908.2: the lav's dry vent wet-vents the shower and the closet joins last, 3" the whole
# vented branch (MN PB0225). The branch runs straight at 22.5 deg into the 4" drain (turns to the
# sewer stay under 135 deg, 707.4), past the stack's 3" heel: a 4th closet may not share 3"
# horizontal pipe (Table 703.2).
# Basement-relative.
ROUGH_DRAINS_BASEMENT = [
    PipeRun(uid="5JFDF4PQG1", tag="PR-B-RI-BATH-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3), material="pvc",
            path=(pt(inch(200.5), inch(263.5)), pt(inch(200.5), inch(263.5)), pt(inch(224.5), inch(253.56)),
                  pt(inch(259.27), inch(239.16)), pt(inch(310.3), inch(218))),
            elevations=(inch(0), inch(-7.85), inch(-8.54), inch(-9.54), inch(-11))),
    PipeRun(uid="94A4ZPYWCF", tag="PR-B-RI-SHOWER-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2), material="pvc",
            path=(pt(inch(175.6), inch(249)), pt(inch(175.6), inch(249)),
                  pt(inch(213.5), inch(249)), pt(inch(224.5), inch(253.56))),
            elevations=(inch(0), inch(-7.22), inch(-8.22), inch(-8.54))),
    PipeRun(uid="K050GTWBCD", tag="PR-B-RI-WC-DRAIN", system=PipeSystem.DRAIN, diameter=inch(3), material="pvc",
            path=(pt(inch(227.5), inch(212.25)), pt(inch(227.5), inch(212.25)),
                  pt(inch(227.5), inch(226)), pt(inch(259.27), inch(239.16))),
            elevations=(inch(0), inch(-8.28), inch(-8.64), inch(-9.54))),
]

# UPC 707.4: the rough-in's upper terminal. Today the lav stub's floor cap; with the wall up,
# the wall cleanout.
CLEANOUTS_ROUGH = [
    DrainCleanout(uid="8MABN06500", tag="CO-B-RI-BATH", pipe_ref="PR-B-RI-BATH-DRAIN",
                  position=pt(inch(200.5), inch(263.5)), fitting_elevation=inch(-7.85),
                  cap_position=pt(inch(200.5), inch(263.5)), cap_elevation=inch(0),
                  access="floor", clear_width=inch(24), clear_depth=inch(24)),
]

SLEEVES_ROUGH = [
    SleevePenetration(uid="PZGFNCEV64", tag="SP-B-SLAB-RI-LAV", host_ref="SL-B-FLOOR",
                      position=pt(inch(200.5), inch(263.5)), pipe_diameter=inch(3),
                      sleeve_diameter=inch(4)),
    SleevePenetration(uid="91TT2P0P6R", tag="SP-B-SLAB-RI-SHOWER", host_ref="SL-B-FLOOR",
                      position=pt(inch(175.6), inch(249)), pipe_diameter=inch(2),
                      sleeve_diameter=inch(3)),
    SleevePenetration(uid="VM138NC2WV", tag="SP-B-SLAB-RI-WC", host_ref="SL-B-FLOOR",
                      position=pt(inch(227.5), inch(212.25)), pipe_diameter=inch(3),
                      sleeve_diameter=inch(4)),
]

# The vent's holes through W-140M's top plates (R602.6.1).
PLATE_TIES_ROUGH = [
    PlateTie(uid="RTCK9Q5QJF", tag="PTIE-W-140M", wall="W-140M", product="Simpson PSPN516Z"),
]

# Its dry vent, roughed now (main-filed, absolute): capped in FS-MAIN by the wet wall, south
# in that joist bay, up the stair's north wall (y=198) on both floors and onto the laundry
# vent in the attic. It stays out of W-255's header, which a 6 DFU load would take past a 2"
# vent's 24 (Table 703.2). 1 1/2" carries its 6 DFU; W-140M bears, so its plates take a tie.
ROUGH_VENTS_MAIN = [
    PipeRun(uid="6HS167A9ZZ", tag="PR-B-RI-BATH-VENT", system=PipeSystem.VENT, diameter=inch(1.5), material="pvc",
            path=(pt(inch(200.5), inch(262.2)), pt(inch(195), inch(256.7)), pt(inch(195), inch(242)), pt(inch(200), inch(237.5)),
                  pt(inch(200), inch(198)), pt(inch(200), inch(198)), pt(inch(200), inch(218))),
            elevations=(inch(-3.8), inch(-3.7), inch(-3.42), inch(-3.33), inch(-2.75), inch(214.6), inch(215.14))),
]
