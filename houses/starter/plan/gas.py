# haus: editable
# Natural gas (P6b): the furnace and the water heater; the range and dryer are electric.
#
# The meter stands on the south wall at x=16'-8", 6' clear of the dryer hood and the
# furnace's sidewall pair. Schedule 40 black steel (NFPA 54 5.6.2) enters the rim band
# 18" over grade, drops into the basement, and tees to each appliance through its own
# shutoff and sediment trap (NFPA 54 9.6.4, 9.6.8). 80 CFH at 0.5 in. w.c.: 3/4" to the
# tee, 1/2" drops (NFPA 54 Table 6.2.1(b), under 40 ft). BC-GAS bonds it at the furnace.
# Filed on basement (datum -8'-9 3/8", slab top 0): the rim entry at -6" absolute reads 99.375".

from typehaus import PipeAccessory, PipeAccessoryKind, PipeRun, PipeSystem, inch, pt

GAS_BASEMENT = [
    PipeRun(uid="Z7JMP7ZH1W", tag="PR-B-GAS-MAIN", system=PipeSystem.GAS,
            path=(pt(inch(200), inch(-12)), pt(inch(200), inch(14)), pt(inch(200), inch(14))),
            diameter=inch(0.75), material="steel",
            elevations=(inch(99.375), inch(99.375), inch(89)),
            serves=("EQ-B-FURNACE", "EQ-B-WH")),
    PipeRun(uid="HJ4M3W0GPG", tag="PR-B-GAS-FURN", system=PipeSystem.GAS,
            path=(pt(inch(200), inch(14)), pt(inch(200), inch(40)), pt(inch(200), inch(40)),
                  pt(inch(198.5), inch(40))),
            diameter=inch(0.5), material="steel",
            elevations=(inch(89), inch(89), inch(20), inch(20)),
            serves=("EQ-B-FURNACE",)),
    PipeRun(uid="27KSDK2WQB", tag="PR-B-GAS-WH", system=PipeSystem.GAS,
            path=(pt(inch(200), inch(14)), pt(inch(152), inch(14)), pt(inch(152), inch(36)),
                  pt(inch(152), inch(36)), pt(inch(149.5), inch(36))),
            diameter=inch(0.5), material="steel",
            elevations=(inch(89), inch(89), inch(89), inch(14), inch(14)),
            serves=("EQ-B-WH",)),
]

GAS_DEVICES_BASEMENT = [
    PipeAccessory(uid="0EF5X7W84P", tag="PA-B-GAS-FURN-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-GAS-FURN", position=pt(inch(200), inch(40)), elevation=inch(36),
                  accessible=True, room="RM-Basement",
                  model='1/2" AGA/CSA gas ball valve, then a tee-and-cap sediment trap'),
    PipeAccessory(uid="8V3ZS0VFSJ", tag="PA-B-GAS-WH-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-GAS-WH", position=pt(inch(152), inch(36)), elevation=inch(30),
                  accessible=True, room="RM-Basement",
                  model='1/2" AGA/CSA gas ball valve, then a tee-and-cap sediment trap'),
]
