# haus: editable
# Water supply (P6b). MN 4714 is the 2018 UPC; 2012 IECC R403.4.2 via Minn. R. 1322.
#
# A 1" PEX service enters through W-B-S, 10' west of the sewer (UPC 609.2), at 5' of cover,
# and rises to the main shutoff by the stair. PEX trunks hang exposed under the joists
# (cold at 92.4", hot at 90.8" basement-relative, clear of the 93.5" flange line), so nothing
# is drilled in the basement. Each fixture takes its own riser and stop. The water heater's
# first 18" is copper (UPC 604.13), bonded to the service (NEC 250.104(A)). Hot trunks wear
# R-3.1 (R403.4.2: 3/4" and larger); the 1/2" risers do not need it.
#
# W-126/W-212 carry the drains and vents on 297 5/8"-297 7/8" over doubled joists, so no
# supply climbs past them: Bath 2's pair rises north of all of it (see PR-B-CW-BATH2).

from typehaus import (
    Fixture,
    Mount,
    MountKind,
    PipeAccessory,
    PipeAccessoryKind,
    PipeInsulationRow,
    PipeInsulationStandard,
    PipeRun,
    PipeSystem,
    Service,
    SleevePenetration,
    WallBacking,
    deg,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

_OC = "Owens Corning fiberglass pipe insulation, ASJ jacket, k 0.16 (ASTM C547); R as the spec names it"
_R3 = '1/2" fiberglass sleeve, ASJ jacket (R-3.1)'

PIPE_INSULATION = [
    PipeInsulationStandard(
        uid="CJBE4TA2KH", tag="PIPE-INSULATION-STANDARD",
        insulations=(
            PipeInsulationRow(spec='1/2" fiberglass sleeve, ASJ jacket (R-3.1)',
                              thickness=inch(0.5), r_value=3.1, source=_OC),
        )),
]

# Every cold-water consumer, for the service and trunk's `serves` (UPC 610 sizing).
SLEEVES_SUPPLY = [
    SleevePenetration(uid="SNCJE4XYDZ", tag="SP-B-WATER-SVC", host_ref="W-B-S",
                      position=pt(inch(120), inch(4)), pipe_diameter=inch(1),
                      sleeve_diameter=inch(2), axis="horizontal", purpose=Service.WATER_COLD,
                      center_elevation=inch(-84)),
]

# Filed on basement (datum -8'-9 3/8"): main-floor stops at +20" read 125.375", upper at
# 235.125".
SUPPLY_BASEMENT = [
    PipeRun(uid="CC3HWXDBGY", tag="PR-B-WATER-SVC", system=PipeSystem.WATER_COLD,
            path=(pt(inch(120), inch(-120)), pt(inch(120), inch(14)), pt(inch(120), inch(14))),
            diameter=inch(1), material="pex",
            elevations=(inch(21.375), inch(21.375), inch(92.4)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath1-WC", "FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Bath2-WC", "FX-Kitchen-SINK", "AP-Mud-WASHER", "FX-HB-WEST", "FX-HB-EAST")),
    PipeRun(uid="57AJ0P44HG", tag="PR-B-CW-TRUNK", system=PipeSystem.WATER_COLD,
            path=(pt(inch(120), inch(14)), pt(inch(120), inch(66)), pt(inch(420), inch(66))),
            diameter=inch(1), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(92.4)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath1-WC", "FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Bath2-WC", "FX-Kitchen-SINK", "AP-Mud-WASHER", "FX-HB-WEST", "FX-HB-EAST")),
    # The heater's cold, copper from the trunk to its top tap; it carries the hot fixtures' load.
    PipeRun(uid="SWD7DC668J", tag="PR-B-CW-WH", system=PipeSystem.WATER_COLD,
            path=(pt(inch(136), inch(66)), pt(inch(136), inch(36)), pt(inch(136), inch(36))),
            diameter=inch(0.75), material="copper",
            elevations=(inch(92.4), inch(92.4), inch(66.25)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Kitchen-SINK", "AP-Mud-WASHER")),
    PipeRun(uid="87RFNR57BS", tag="PR-B-HW-WH", system=PipeSystem.WATER_HOT,
            path=(pt(inch(144), inch(36)), pt(inch(144), inch(36)), pt(inch(144), inch(50))),
            diameter=inch(0.75), material="copper", insulation=_R3,
            elevations=(inch(66.25), inch(90.8), inch(90.8)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Kitchen-SINK", "AP-Mud-WASHER", "AP-Kitchen-DW")),
    # North of the stack and the Bath 1 drain's corner, over the drain's low end.
    PipeRun(uid="XWZJ6GE4E0", tag="PR-B-HW-TRUNK", system=PipeSystem.WATER_HOT,
            path=(pt(inch(144), inch(50)), pt(inch(144), inch(58)), pt(inch(372), inch(58))),
            diameter=inch(0.75), material="pex", insulation=_R3,
            elevations=(inch(90.8), inch(90.8), inch(90.8)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Kitchen-SINK", "AP-Mud-WASHER", "AP-Kitchen-DW")),
    # --- the bath stack: branches west of W-126; Bath 1's risers jog into it at x=24'-8 1/2"
    PipeRun(uid="86C7B3BEVK", tag="PR-B-CW-BATH", system=PipeSystem.WATER_COLD,
            path=(pt(inch(291.5), inch(66)), pt(inch(291.5), inch(142))),
            diameter=inch(0.75), material="pex",
            elevations=(inch(92.4), inch(92.4)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath1-WC", "FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Bath2-WC")),
    PipeRun(uid="AR75DEN5HJ", tag="PR-B-HW-BATH", system=PipeSystem.WATER_HOT,
            path=(pt(inch(289.5), inch(58)), pt(inch(289.5), inch(144.5))),
            diameter=inch(0.75), material="pex", insulation=_R3,
            elevations=(inch(90.8), inch(90.8)),
            serves=("FX-Bath1-TUB", "FX-Bath1-LAV", "FX-Bath2-TUB", "FX-Bath2-LAV")),
    PipeRun(uid="9VNVF2AQVD", tag="PR-B-CW-TUB1", system=PipeSystem.WATER_COLD,
            path=(pt(inch(291.5), inch(80)), pt(inch(296.5), inch(80)), pt(inch(296.5), inch(80))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(135.375)),
            serves=("FX-Bath1-TUB",)),
    PipeRun(uid="FFCE6SB594", tag="PR-B-HW-TUB1", system=PipeSystem.WATER_HOT,
            path=(pt(inch(289.5), inch(82)), pt(inch(296.5), inch(82)), pt(inch(296.5), inch(82))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(90.8), inch(91.5), inch(135.375)),
            serves=("FX-Bath1-TUB",)),
    PipeRun(uid="E2HM4VGAA2", tag="PR-B-HW-LAV1", system=PipeSystem.WATER_HOT,
            path=(pt(inch(289.5), inch(101)), pt(inch(296.5), inch(101)), pt(inch(296.5), inch(101))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(90.8), inch(91.5), inch(125.375)),
            serves=("FX-Bath1-LAV",)),
    PipeRun(uid="FPKWZ8QA25", tag="PR-B-CW-LAV1", system=PipeSystem.WATER_COLD,
            path=(pt(inch(291.5), inch(109)), pt(inch(296.5), inch(109)), pt(inch(296.5), inch(109))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(125.375)),
            serves=("FX-Bath1-LAV",)),
    PipeRun(uid="R9MYR6KQK6", tag="PR-B-CW-WC1", system=PipeSystem.WATER_COLD,
            path=(pt(inch(291.5), inch(141)), pt(inch(296.5), inch(141)), pt(inch(296.5), inch(141))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(113.375)),
            serves=("FX-Bath1-WC",)),
    # Bath 2: both risers climb W-126/W-212 north of every drain and vent (x=24'-11 1/2"), then run south in W-212, bored through its studs: cold 12", hot 14" over the upper floor.
    PipeRun(uid="QD6GRDKZPK", tag="PR-B-CW-BATH2", system=PipeSystem.WATER_COLD,
            path=(pt(inch(291.5), inch(142)), pt(inch(299.5), inch(142)), pt(inch(299.5), inch(142)), pt(inch(299.5), inch(79))),
            diameter=inch(0.75), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(227.125), inch(227.125)),
            serves=("FX-Bath2-TUB", "FX-Bath2-LAV", "FX-Bath2-WC")),
    PipeRun(uid="SASSDHMW15", tag="PR-B-HW-BATH2", system=PipeSystem.WATER_HOT,
            path=(pt(inch(289.5), inch(144.5)), pt(inch(299.5), inch(144.5)), pt(inch(299.5), inch(144.5)), pt(inch(294.75), inch(144.5)), pt(inch(294.75), inch(81))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(90.8), inch(90.8), inch(229.125), inch(229.125), inch(229.125)),
            serves=("FX-Bath2-TUB", "FX-Bath2-LAV")),
    PipeRun(uid="CF72EM6M9P", tag="PR-B-CW-TUB2", system=PipeSystem.WATER_COLD,
            path=(pt(inch(299.5), inch(134)), pt(inch(299.5), inch(134))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(227.125), inch(245.125)),
            serves=("FX-Bath2-TUB",)),
    PipeRun(uid="8MV1GHZZ9T", tag="PR-B-HW-TUB2", system=PipeSystem.WATER_HOT,
            path=(pt(inch(294.75), inch(131)), pt(inch(294.75), inch(131))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(229.125), inch(245.125)),
            serves=("FX-Bath2-TUB",)),
    PipeRun(uid="8Q93KBE3AN", tag="PR-B-CW-WC2", system=PipeSystem.WATER_COLD,
            path=(pt(inch(299.5), inch(110)), pt(inch(299.5), inch(110))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(227.125), inch(223.125)),
            serves=("FX-Bath2-WC",)),
    PipeRun(uid="SQCQ1CNPFK", tag="PR-B-CW-LAV2", system=PipeSystem.WATER_COLD,
            path=(pt(inch(299.5), inch(79)), pt(inch(299.5), inch(79))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(227.125), inch(235.125)),
            serves=("FX-Bath2-LAV",)),
    PipeRun(uid="H0FD14QC6T", tag="PR-B-HW-LAV2", system=PipeSystem.WATER_HOT,
            path=(pt(inch(294.75), inch(81)), pt(inch(294.75), inch(81))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(229.125), inch(235.125)),
            serves=("FX-Bath2-LAV",)),
    # --- kitchen: up through the floor into the sink base
    PipeRun(uid="YCTX5NJARF", tag="PR-B-CW-KSINK", system=PipeSystem.WATER_COLD,
            path=(pt(inch(350), inch(66)), pt(inch(350), inch(22)), pt(inch(350), inch(22))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(123.375)),
            serves=("FX-Kitchen-SINK",)),
    PipeRun(uid="X9JHSECTTV", tag="PR-B-HW-KSINK", system=PipeSystem.WATER_HOT,
            path=(pt(inch(348), inch(58)), pt(inch(348), inch(26)), pt(inch(348), inch(26))),
            diameter=inch(0.5), material="pex", insulation=_R3,
            elevations=(inch(90.8), inch(90.8), inch(123.375)),
            serves=("FX-Kitchen-SINK",)),
    PipeRun(uid="CD9MEKGEX5", tag="PR-B-HW-DW", system=PipeSystem.WATER_HOT,
            path=(pt(inch(372), inch(58)), pt(inch(372), inch(24)), pt(inch(372), inch(24))),
            diameter=inch(0.5), material="pex", insulation=_R3,
            elevations=(inch(90.8), inch(90.8), inch(111.375)),
            serves=("AP-Kitchen-DW",)),
    # --- laundry: up through the floor behind the washer to a recessed box
    PipeRun(uid="5RBYRE96A8", tag="PR-B-CW-WASH", system=PipeSystem.WATER_COLD,
            path=(pt(inch(251), inch(66)), pt(inch(251), inch(9)), pt(inch(251), inch(9))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(92.4), inch(92.4), inch(147.375)),
            serves=("AP-Mud-WASHER",)),
    PipeRun(uid="ZWXMWG1T4P", tag="PR-B-HW-WASH", system=PipeSystem.WATER_HOT,
            path=(pt(inch(246), inch(58)), pt(inch(246), inch(9)), pt(inch(246), inch(9))),
            diameter=inch(0.5), material="pex",
            elevations=(inch(90.8), inch(90.8), inch(147.375)),
            serves=("AP-Mud-WASHER",)),
    # --- hose bibs: frost-free sillcocks through the rim, seats in the warm joist bay
    PipeRun(uid="QPKKAN2S9D", tag="PR-B-CW-HB-WEST", system=PipeSystem.WATER_COLD,
            path=(pt(inch(120), inch(56)), pt(inch(9.06), inch(56)), pt(inch(9.06), inch(56))),
            diameter=inch(0.75), material="pex", insulation=_R3,
            elevations=(inch(92.4), inch(92.4), inch(98.875)),
            serves=("FX-HB-WEST",)),
    PipeRun(uid="BNH35XS23N", tag="PR-B-CW-HB-EAST", system=PipeSystem.WATER_COLD,
            path=(pt(inch(420), inch(66)), pt(inch(420), inch(150)), pt(inch(422.94), inch(150)), pt(inch(422.94), inch(150))),
            diameter=inch(0.75), material="pex", insulation=_R3,
            elevations=(inch(92.4), inch(92.4), inch(92.4), inch(98.245)),
            serves=("FX-HB-EAST",)),
]

_STOP = '1/2" quarter-turn stop'
SUPPLY_DEVICES_BASEMENT = [
    # UPC 606.2 / 606.6: on the service riser, 4' up, beside the stair.
    PipeAccessory(uid="AJ1ZV1A15Q", tag="PA-B-MAIN-SHUTOFF", kind=PipeAccessoryKind.MAIN_SHUTOFF,
                  pipe_ref="PR-B-WATER-SVC", position=pt(inch(120), inch(14)),
                  elevation=inch(48), accessible=True, room="RM-Basement",
                  model='1" full-port ball valve, lever handle', serves=("PR-B-CW-TRUNK",)),
    PipeAccessory(uid="F75FSY1B2F", tag="PA-B-HB-WEST-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-HB-WEST", position=pt(inch(60), inch(56)),
                  accessible=True, room="RM-Basement", model='3/4" quarter-turn ball valve',
                  serves=("FX-HB-WEST",)),
    PipeAccessory(uid="ZCX4BYS6E4", tag="PA-B-HB-EAST-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-HB-EAST", position=pt(inch(420), inch(100)),
                  accessible=True, room="RM-Basement", model='3/4" quarter-turn ball valve',
                  serves=("FX-HB-EAST",)),
    PipeAccessory(uid="2HM29FT0RW", tag="PA-B-WH-CW-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-WH", position=pt(inch(136), inch(50)),
                  accessible=True, room="RM-Basement", model='3/4" full-port ball valve',
                  serves=("EQ-B-WH",)),
]

# Stops at the fixtures (UPC 606.5), each on its own riser at the stub-out.
SUPPLY_DEVICES_MAIN = [
    PipeAccessory(uid="F8PTERP6QA", tag="PA-M-TUB1-STOP-CW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-TUB1", position=pt(inch(296.5), inch(80)),
                  accessible=True, room="RM-Bath1",
                  model="tub/shower valve integral stops, behind the trim access panel",
                  serves=("FX-Bath1-TUB",)),
    PipeAccessory(uid="6XS4PBCTG7", tag="PA-M-TUB1-STOP-HW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-TUB1", position=pt(inch(296.5), inch(82)),
                  accessible=True, room="RM-Bath1",
                  model="tub/shower valve integral stops, behind the trim access panel",
                  serves=("FX-Bath1-TUB",)),
    PipeAccessory(uid="8CERNNFK74", tag="PA-M-LAV1-STOP-CW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-LAV1", position=pt(inch(296.5), inch(109)),
                  accessible=True, room="RM-Bath1", model=_STOP, serves=("FX-Bath1-LAV",)),
    PipeAccessory(uid="BQSK9RBFCS", tag="PA-M-LAV1-STOP-HW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-LAV1", position=pt(inch(296.5), inch(101)),
                  accessible=True, room="RM-Bath1", model=_STOP, serves=("FX-Bath1-LAV",)),
    PipeAccessory(uid="QVJAF1MGFW", tag="PA-M-WC1-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-WC1", position=pt(inch(296.5), inch(141)),
                  accessible=True, room="RM-Bath1", model=_STOP, serves=("FX-Bath1-WC",)),
    PipeAccessory(uid="4YR0V3MFPP", tag="PA-M-KSINK-STOP-CW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-KSINK", position=pt(inch(350), inch(22)),
                  accessible=True, room="RM-Kitchen", model=_STOP, serves=("FX-Kitchen-SINK",)),
    PipeAccessory(uid="PJS1ZHXR86", tag="PA-M-KSINK-STOP-HW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-KSINK", position=pt(inch(348), inch(26)),
                  accessible=True, room="RM-Kitchen", model=_STOP, serves=("FX-Kitchen-SINK",)),
    PipeAccessory(uid="2TBT2BBV5F", tag="PA-M-DW-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-DW", position=pt(inch(372), inch(24)),
                  accessible=True, room="RM-Kitchen", model=_STOP, serves=("AP-Kitchen-DW",)),
    # UPC 609.10: the dishwasher's and washer's solenoids slam shut.
    PipeAccessory(uid="8W1A6HQ27D", tag="PA-M-DW-WHA", kind=PipeAccessoryKind.WATER_HAMMER_ARRESTOR,
                  pipe_ref="PR-B-HW-DW", position=pt(inch(372), inch(24)), elevation=inch(108),
                  room="RM-Kitchen", model="Sioux Chief MiniRester 660-G class, size A",
                  serves=("AP-Kitchen-DW",)),
    PipeAccessory(uid="QR7E0XBSVN", tag="PA-M-WASH-STOP-CW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-WASH", position=pt(inch(251), inch(9)),
                  accessible=True, room="RM-Mud",
                  model="washer outlet box valve (Oatey 38500 class)", serves=("AP-Mud-WASHER",)),
    PipeAccessory(uid="MDFGJA0GTS", tag="PA-M-WASH-STOP-HW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-WASH", position=pt(inch(246), inch(9)),
                  accessible=True, room="RM-Mud",
                  model="washer outlet box valve (Oatey 38500 class)", serves=("AP-Mud-WASHER",)),
    PipeAccessory(uid="8Z32NH5NW9", tag="PA-M-WASH-WHA-CW", kind=PipeAccessoryKind.WATER_HAMMER_ARRESTOR,
                  pipe_ref="PR-B-CW-WASH", position=pt(inch(251), inch(9)),
                  room="RM-Mud", model="Sioux Chief MiniRester 660-G class, size A",
                  serves=("AP-Mud-WASHER",)),
    PipeAccessory(uid="26TB37KYTZ", tag="PA-M-WASH-WHA-HW", kind=PipeAccessoryKind.WATER_HAMMER_ARRESTOR,
                  pipe_ref="PR-B-HW-WASH", position=pt(inch(246), inch(9)),
                  room="RM-Mud", model="Sioux Chief MiniRester 660-G class, size A",
                  serves=("AP-Mud-WASHER",)),
]

SUPPLY_DEVICES_UPPER = [
    PipeAccessory(uid="V18DZ0FP0Z", tag="PA-U-TUB2-STOP-CW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-TUB2", position=pt(inch(299.5), inch(134)),
                  accessible=True, room="RM-Bath2",
                  model="tub/shower valve integral stops, behind the trim access panel",
                  serves=("FX-Bath2-TUB",)),
    PipeAccessory(uid="JZ8FY3EE92", tag="PA-U-TUB2-STOP-HW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-TUB2", position=pt(inch(294.75), inch(131)),
                  accessible=True, room="RM-Bath2",
                  model="tub/shower valve integral stops, behind the trim access panel",
                  serves=("FX-Bath2-TUB",)),
    PipeAccessory(uid="AQK8KK81Q9", tag="PA-U-LAV2-STOP-CW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-LAV2", position=pt(inch(299.5), inch(79)),
                  accessible=True, room="RM-Bath2", model=_STOP, serves=("FX-Bath2-LAV",)),
    PipeAccessory(uid="C66YB673SB", tag="PA-U-LAV2-STOP-HW", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-HW-LAV2", position=pt(inch(294.75), inch(81)),
                  accessible=True, room="RM-Bath2", model=_STOP, serves=("FX-Bath2-LAV",)),
    PipeAccessory(uid="YSQXGMMFPJ", tag="PA-U-WC2-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-CW-WC2", position=pt(inch(299.5), inch(110)),
                  accessible=True, room="RM-Bath2", model=_STOP, serves=("FX-Bath2-WC",)),
]

# Woodford Model 19 (integral vacuum breaker, UPC 603.5.7) through the rim band, 16" over
# grade; the seat is inside the heated joist bay and the barrel drains outward.
HOSE_BIBS_MAIN = [
    Fixture(uid="2YRRMFFQVZ", tag="FX-HB-WEST", type_ref="FX-HYDRANT-SD34", room="RM-Main", wall_ref="W-104S",
            mount=Mount(kind=MountKind.WALL, elevation=inch(-10.25),
                        recessed_into_host_surface=True),
            location=Location(attachment=WallAttachment(
                wall_ref="W-104S", face="right", distance_from_start=inch(100),
                normal_gap=inch(-10.25), rotation_offset=deg(0)))),
    Fixture(uid="D5A4NWPDVS", tag="FX-HB-EAST", type_ref="FX-HYDRANT-SD34", room="RM-Kitchen", wall_ref="W-102",
            mount=Mount(kind=MountKind.WALL, elevation=inch(-10.25),
                        recessed_into_host_surface=True),
            location=Location(attachment=WallAttachment(
                wall_ref="W-102", face="right", distance_from_start=inch(150),
                normal_gap=inch(-10.25), rotation_offset=deg(0)))),
]

# The flange screws land in a 2x6 block across the rim bay behind each escutcheon.
HOSE_BIB_BACKING_MAIN = [
    WallBacking(uid="ZM4XR095RY", tag="BK-M-HB-WEST", wall_ref="W-104S", face="left", start=inch(96.5),
                length=inch(14.75), elevation=inch(-11), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="FX-HB-WEST"),
    WallBacking(uid="R5TC2HXTKB", tag="BK-M-HB-EAST", wall_ref="W-102", face="left", start=inch(144.75),
                length=inch(10.5), elevation=inch(-11), height=inch(5.5), profile="2x6",
                material_ref="spf", purpose="FX-HB-EAST"),
]

HOSE_BIB_SEALS_MAIN = [
    PipeAccessory(uid="Q62CZDY0KZ", tag="PA-M-HB-WEST-SEAL", kind=PipeAccessoryKind.PENETRATION_SEAL,
                  pipe_ref="PR-B-CW-HB-WEST", position=pt(inch(0), inch(56)),
                  model="gasketed escutcheon over a foamed barrel penetration",
                  install_parts=("silicone gasket, hydrant escutcheon",
                                 'closed-cell spray foam, 1/4" annulus around the barrel'),
                  serves=("FX-HB-WEST",)),
    PipeAccessory(uid="CGC0GVZV79", tag="PA-M-HB-EAST-SEAL", kind=PipeAccessoryKind.PENETRATION_SEAL,
                  pipe_ref="PR-B-CW-HB-EAST", position=pt(inch(432), inch(150)),
                  model="gasketed escutcheon over a foamed barrel penetration",
                  install_parts=("silicone gasket, hydrant escutcheon",
                                 'closed-cell spray foam, 1/4" annulus around the barrel'),
                  serves=("FX-HB-EAST",)),
]
