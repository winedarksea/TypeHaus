# haus: editable
# The passive radon system MN 1303.2402 requires, the laundry's standpipe and its own
# through-roof vent, and the heat-pump water heater's condensate.
#
# Radon is three elements every new Minnesota house needs: a sealed collection point under
# the slab, a pipe carrying the soil gas from it to above the roof, and an attic box so a
# fan can be added later. There is no "small house" exemption.

from typehaus import (
    DeviceKind,
    DrainCleanout,
    ElectricalDevice,
    FloorOpening,
    FloorOpeningPurpose,
    Layer,
    LayerFunction,
    Mount,
    MountKind,
    PipeRun,
    PipeSystem,
    SleevePenetration,
    Sump,
    SumpPump,
    VentRun,
    inch,
    pt,
)
from typehaus.model.vent_run import VentIncreaser

# The collection point (subpart 3/4.E), in the slab on the north wall inside the stair
# opening's trimmers (no LVL to bore), its 18" basin on FB-B-N's stone so the tile drains in. `sealed_cover` is what 4.E grades.
SUMP = [
    Sump(uid="Q2CDVAATY2", tag="SM-RADON", position=pt(inch(184), inch(288.5)),
         diameter=inch(18), depth=inch(18), host_ref="SL-B-FLOOR",
         sealed_cover=True, radon_vent=True, vent_ref="VR-RADON",
         inlet_refs=("FB-B-W", "FB-B-N", "FB-B-E", "FB-B-S"),
         # The tile water leaves under power; a check valve holds the column.
         # No gravity overflow (the pit is below grade): a battery-backup pump shares the line.
         pump=SumpPump(model="1/3 hp submersible sump pump", horsepower=0.33,
                       discharge="daylight", circuit_ref="CKT-BSMT", check_valve=True,
                       discharge_line_ref="PR-B-SUMP-DIS", battery_backup=True)),
]

# 1 1/2" PVC up out of the lid into the 177-191 bay and north out the rim; basement-relative,
# nothing climbs after the high point.
SUMP_DISCHARGE = [
    PipeRun(uid="KAA3VB01VD", tag="PR-B-SUMP-DIS", system=PipeSystem.SUMP_DISCHARGE, diameter=inch(1.5),
            material="pvc",
            path=(pt(inch(180), inch(294)), pt(inch(180), inch(294)), pt(inch(180), inch(324))),
            elevations=(inch(-6), inch(100), inch(99.5))),
]

# The vent (subpart 5): up out of the lid into FS-MAIN's 177-191 bay, diagonally through
# three joist webs (3 1/2" holes, mid-web, over the water lines) to W-131's south bay, then plumb in
# W-131/W-255 (2x6) into the attic and out the north slope; the termination derives 12"
# above it. The fan's 24" circle (subpart 5.D) stands on the bottom chords, ~7' under the roof.
RISER = [
    VentRun(uid="BAMTTS248T", tag="VR-RADON", systems=(PipeSystem.RADON,), diameter=inch(3),
            chase_position=pt(inch(184), inch(290)), start_elevation=inch(-105.375),
            chase_offset=pt(inch(62), inch(-86.5)), chase_offset_elevation=inch(-4.5),
            exit_elevation=inch(213), exit_offset=pt(inch(0), inch(0)),
            fan_power_ref="ED-RADON-FAN-JB"),
]

# The future fan's power (subpart 6): in the attic on the bottom chords, 16" east of the
# riser, never in conditioned space. Elevation is off the upper storey.
FAN_BOX = [
    ElectricalDevice(uid="1S4K85KRDC", tag="ED-RADON-FAN-JB", kind=DeviceKind.JUNCTION_BOX,
                     circuit="CKT-RADON", position=pt(inch(262), inch(203.5)),
                     mount=Mount(kind=MountKind.FLOOR, elevation=inch(102))),
]

# R302.11 item 4: the annular space at each floor is fireblocked, plywood and sealant.
_FIREBLOCK = (Layer(name="fireblock", material_ref="osb-subfloor", thickness=inch(0.75),
                    function=LayerFunction.SHEATHING),)

# The riser's framed holes (7" square, a 1 3/4" fireblock ring, in the 240-256 joist bay):
# through FS-MAIN and its basement ceiling, and FS-UPPER under W-131's plates.
DECK_HOLES_MAIN = [
    FloorOpening(uid="0WYGJRS8E0", tag="FO-M-RADON", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(242.5), inch(200)), pt(inch(249.5), inch(200)),
                          pt(inch(249.5), inch(207)), pt(inch(242.5), inch(207))),
                 penetration_for=("VR-RADON-radon",), fireblock=_FIREBLOCK,
                 fireblock_sealant="firestop-sealant"),
]
DECK_HOLES_UPPER = [
    FloorOpening(uid="9ARFSPMYGJ", tag="FO-UP-RADON", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(242.5), inch(200)), pt(inch(249.5), inch(200)),
                          pt(inch(249.5), inch(207)), pt(inch(242.5), inch(207))),
                 penetration_for=("VR-RADON-radon",), cuts_ceiling_below=False,
                 fireblock=_FIREBLOCK, fireblock_sealant="firestop-sealant"),
    # VR-LAUNDRY through FS-UPPER under W-201's plates, in the 176-192 bay: the bearing block
    # is cut there and headed by the opening (a 1 1/2" vent's 1.9" OD does not clear its flange);
    # its west trimmer lands on WIN-110/WIN-203's jacks, so no header carries a point load.
    FloorOpening(uid="BWMHERGC05", tag="FO-UP-LAUNDRY-VENT", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(174), inch(3.6)), pt(inch(190), inch(3.6)),
                          pt(inch(190), inch(5.9)), pt(inch(174), inch(5.9))),
                 bearing_refs=("W-201",),
                 penetration_for=("VR-LAUNDRY-vent",), cuts_ceiling_below=False,
                 fireblock=_FIREBLOCK, fireblock_sealant="firestop-sealant"),
]

# --- Laundry (main-filed, absolute) ------------------------------------------------------
# A recessed washer box in W-101's 176-192 bay behind the washer, between WIN-110 and D-101:
# the 2" standpipe (UPC 804.1: 24" over its trap) and the valves. The arm takes its vent tee in
# the wall, drops into FS-MAIN, north in the 176-192 bay, down through the slab (clear of
# DU-B-RET's legs) and east under it onto the building drain. The washer's 3 DFU are far from
# the stack, so its 1 1/2" vent is its own roof vent (VR-LAUNDRY), increased to 3" in the
# attic (MN 4714.0906).
LAUNDRY_MAIN = [
    PipeRun(uid="23V246SSDM", tag="PR-M-WASH-STANDPIPE", system=PipeSystem.DRAIN,
            path=(pt(inch(187), inch(2.75)), pt(inch(187), inch(2.75))),
            elevations=(inch(42), inch(18)), diameter=inch(2), material="pvc"),
    PipeRun(uid="SJ7FZSZX69", tag="PR-M-WASH-DRAIN", system=PipeSystem.DRAIN, diameter=inch(2), material="pvc",
            path=(pt(inch(185.5), inch(2.75)), pt(inch(182), inch(2.75)),
                  pt(inch(182), inch(2.75)), pt(inch(182), inch(24)), pt(inch(182), inch(24)),
                  pt(inch(182), inch(40)), pt(inch(316), inch(40)), pt(inch(320), inch(40)),
                  pt(inch(322), inch(40))),
            elevations=(inch(17.5), inch(17.4), inch(-4.5), inch(-5.1), inch(-112.875),
                        inch(-113.315), inch(-117.1), inch(-117.21), inch(-121.36)),
            serves=("AP-Entry-WASHER",)),
    PipeRun(uid="WETHX3KJ1Z", tag="PR-M-WASH-VENT", system=PipeSystem.VENT, diameter=inch(1.5), material="pvc",
            path=(pt(inch(182), inch(2.75)), pt(inch(182), inch(4.5)), pt(inch(182), inch(4.5))),
            elevations=(inch(17.4), inch(19.5), inch(50)),
            serves=("AP-Entry-WASHER",)),
]

# Up W-101/W-201 in the 176-192 bay (between the windows and the door), over the bottom chords
# west to x=148 and north to where the slope has height, out the south slope clear of the dormer.
VENT_LAUNDRY = [
    VentRun(uid="FEXDVPZSC2", tag="VR-LAUNDRY", systems=(PipeSystem.VENT,), diameter=inch(1.5),
            chase_position=pt(inch(182), inch(4.5)), start_elevation=inch(50),
            chase_offset=pt(inch(-35), inch(55.5)), chase_offset_elevation=inch(214),
            exit_elevation=inch(250), exit_offset=pt(inch(0), inch(0)),
            vent_increaser=VentIncreaser(diameter=inch(3), elevation=inch(230))),
]

# UPC 707.4: the arm's upper-terminal cleanout, opened through the washer box's wall panel.
CLEANOUTS_LAUNDRY = [
    DrainCleanout(uid="4GDB6EPTRB", tag="CO-M-WASH", pipe_ref="PR-M-WASH-DRAIN",
                  position=pt(inch(183.75), inch(2.75)), fitting_elevation=inch(17.45),
                  cap_position=pt(inch(183.75), inch(6)), cap_elevation=inch(17.45),
                  access="wall", wall_ref="W-101", clear_width=inch(18), clear_depth=inch(18)),
]

SLEEVES_LAUNDRY = [
    SleevePenetration(uid="J12A0V99GY", tag="SP-B-SLAB-WASH", host_ref="SL-B-FLOOR",
                      position=pt(inch(182), inch(24)), pipe_diameter=inch(2),
                      sleeve_diameter=inch(3)),
]


# --- HPWH, furnace and coil condensate (basement-relative) ----------------------------------------
# MN 4714.0814 indirect waste, never the radon sump: 3/4" PVC from the heater's port down to
# a condensate pump on the slab (Little Giant VCMA-15ULS class, on the heater's room
# receptacle), whose 1/2" line rises into FS-MAIN, falls 1/4"/ft through the joist webs to
# W-101, steps past the window's king stud and ends 2" over the washer standpipe's rim: an
# air break.
CONDENSATE_BASEMENT = [
    PipeRun(uid="ZVRQXY38PW", tag="PR-B-WH-COND", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(140), inch(48)), pt(inch(140), inch(52)), pt(inch(140), inch(52))),
            diameter=inch(0.75), material="pvc",
            elevations=(inch(49), inch(48.9), inch(14))),
    PipeRun(uid="MYS5VYMA3Z", tag="PR-B-WH-COND-PUMP", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(140), inch(62)), pt(inch(140), inch(62)), pt(inch(178), inch(62)),
                  pt(inch(178), inch(5)), pt(inch(178.9), inch(2)), pt(inch(178.9), inch(2)), pt(inch(186.5), inch(2.25))),
            diameter=inch(0.5), material="pvc",
            elevations=(inch(10), inch(102.875), inch(101.595), inch(100.408), inch(100.34), inch(149.525),
                        inch(149.375))),
    # Furnace: from its own factory trap, out the west panel, past the return box to the pump.
    PipeRun(uid="9377HCBH25", tag="PR-B-FURN-COND", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(183), inch(52)), pt(inch(180.75), inch(52)), pt(inch(180.75), inch(53.5)),
                  pt(inch(143), inch(53.5)), pt(inch(143), inch(57))),
            diameter=inch(0.75), material="pvc",
            elevations=(inch(9.5), inch(9.45), inch(9.4), inch(8.6), inch(8.5))),
    # Coil: over the furnace top, between the coil's face and the flue and intake stubs, and
    # down onto the furnace's line (IOG-2029A p.19 allows a common drain). Its trap and open
    # tee, no higher than the collector box, are field parts.
    PipeRun(uid="F9WB6Q3VP8", tag="PR-B-COIL-COND", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(195), inch(46.625)), pt(inch(195), inch(48.25)),
                  pt(inch(180.75), inch(48.25)), pt(inch(180.75), inch(52)),
                  pt(inch(180.75), inch(52))),
            diameter=inch(0.75), material="pvc",
            elevations=(inch(36.625), inch(36.55), inch(36.2), inch(36.1), inch(9.45))),
]
