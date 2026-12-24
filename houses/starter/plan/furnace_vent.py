# haus: editable
# The furnace's two 2" PVC pipes (decision #179), port to terminal, read against Goodman
# IOG-2029A (library/hvac_gas.py's VentPiping; notes/starter_basis.md section 19).
#
# Both stubs stand on the furnace top at the front, clear of the coil set back flush. Each
# rolls off the supply trunk on a pair of 45s (the flue west of it, the intake east), climbs
# over the return ducts, runs west under the ceiling board (the intake 4 3/8" north of the
# flue) and rises into FS-MAIN's 96-112 bay. There they part round the living room's return
# drop (y 32 1/2-46 1/2), cross the webs of joists 96 to 16 and leave by the west rim: the
# flue at y=48, then two 45s in the 64-80 bay to y=41; the intake down the bay to y=28 3/4.
# Outside, both turn up (Fig. 19): the flue to a 90 facing out at 52" over grade, the intake
# to a down-turned U at 30" over grade. Every level leg climbs 1/4"/ft toward the terminal, so
# the flue's condensate drains back to the furnace. The flue's outdoor leg is its own lagged run.
# Filed on basement (datum -8'-9 3/8"): elevations are basement-relative; grade is 81 3/8".

from typehaus import PipeRun, PipeSystem, inch, pt

FOAM = '1/2" closed-cell elastomeric foam'

FURNACE_VENT_BASEMENT = [
    PipeRun(uid="DWXJS26RXZ", tag="PR-B-FURN-FLUE", system=PipeSystem.FLUE, serves=("EQ-B-FURNACE",),
            material="pvc", diameter=inch(2),
            path=(pt(inch(184.875), inch(52.375)), pt(inch(184.875), inch(52.375)),
                  pt(inch(179.875), inch(48)), pt(inch(179.875), inch(48)),
                  pt(inch(100), inch(48)), pt(inch(100), inch(48)),
                  pt(inch(78), inch(48)), pt(inch(71), inch(41)),
                  pt(inch(-1.69), inch(41))),
            elevations=(inch(34.5), inch(60), inch(66.64), inch(89.5), inch(91.18), inch(97.6),
                        inch(98.06), inch(98.27), inch(99.8))),
    PipeRun(uid="RMN2P3QDJ2", tag="PR-B-FURN-FLUE-OUT", system=PipeSystem.FLUE, serves=("EQ-B-FURNACE",),
            material="pvc", diameter=inch(2), insulation=FOAM,
            path=(pt(inch(-1.69), inch(41)), pt(inch(-5), inch(41)), pt(inch(-5), inch(41)),
                  pt(inch(-9), inch(41))),
            elevations=(inch(99.8), inch(99.88), inch(134), inch(134.1))),
    PipeRun(uid="VRRTSFPDPZ", tag="PR-B-FURN-INTAKE", system=PipeSystem.COMBUSTION_AIR, serves=("EQ-B-FURNACE",),
            material="pvc", diameter=inch(2),
            path=(pt(inch(195.375), inch(51.75)), pt(inch(195.375), inch(51.75)),
                  pt(inch(200.25), inch(52.375)), pt(inch(200.25), inch(52.375)),
                  pt(inch(104.5), inch(52.375)), pt(inch(104.5), inch(52.375)),
                  pt(inch(104.5), inch(28.75)), pt(inch(-4.75), inch(28.75)),
                  pt(inch(-4.75), inch(28.75)), pt(inch(-4.75), inch(22.5)),
                  pt(inch(-4.75), inch(22.5))),
            elevations=(inch(34.5), inch(58), inch(62.92), inch(89.5), inch(91.5),
                        inch(97.65), inch(98.15), inch(100.43), inch(119.5), inch(119.5),
                        inch(113.9))),
]
