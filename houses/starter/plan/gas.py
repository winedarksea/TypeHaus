# haus: editable
# Natural gas (P6b): the furnace only; the water heater is a heat pump and the range and
# dryer are electric.
#
# The meter stands on the south wall at x=24'-9 3/4", between WIN-105 and the electric meter,
# clear of the furnace's vent pair and the range hood. Schedule 40 black steel (NFPA 54
# 5.6.2) enters the rim band 18" over grade, drops into the basement and runs to the furnace
# through its shutoff and sediment trap (NFPA 54 9.6.4, 9.6.8). 40 CFH at 0.5 in. w.c.: 3/4"
# to the drop, 1/2" at the furnace (NFPA 54 Table 6.2.1(b), under 50 ft). BC-GAS bonds it.
# Filed on basement (datum -8'-9 3/8", slab top 0): the rim entry at -6" absolute reads 99.375".

from typehaus import PipeAccessory, PipeAccessoryKind, PipeRun, PipeSystem, inch, pt

GAS_BASEMENT = [
    PipeRun(uid="Z7JMP7ZH1W", tag="PR-B-GAS-MAIN", system=PipeSystem.GAS,
            path=(pt(inch(297.75), inch(-12)), pt(inch(297.75), inch(14)), pt(inch(297.75), inch(14)),
                  pt(inch(200), inch(14))),
            diameter=inch(0.75), material="steel",
            elevations=(inch(99.375), inch(99.375), inch(89), inch(89)),
            serves=("EQ-B-FURNACE",)),
    # Drops south of the lineset's leg into the coil, then north along the slab to the inlet.
    PipeRun(uid="HJ4M3W0GPG", tag="PR-B-GAS-FURN", system=PipeSystem.GAS,
            path=(pt(inch(200), inch(14)), pt(inch(200), inch(34)), pt(inch(200), inch(34)),
                  pt(inch(200), inch(40)), pt(inch(197), inch(40))),
            diameter=inch(0.5), material="steel",
            elevations=(inch(89), inch(89), inch(20), inch(20), inch(20)),
            serves=("EQ-B-FURNACE",)),
]

GAS_DEVICES_BASEMENT = [
    PipeAccessory(uid="0EF5X7W84P", tag="PA-B-GAS-FURN-STOP", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-GAS-FURN", position=pt(inch(200), inch(34)), elevation=inch(36),
                  accessible=True, room="RM-Basement",
                  model='1/2" AGA/CSA gas ball valve, then a tee-and-cap sediment trap'),
]
