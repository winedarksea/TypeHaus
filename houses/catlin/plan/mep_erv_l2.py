# haus: editable
# Catlin MEP — the ERV on LEVEL 2: the runs that ride the FS-S-WEST truss field. No plenum
# stands in RM-M-MECH since 2026-12-27: stock tees and one square-to-round join them to the
# feeds (plan/mep_erv_risers.py, notes/erv_static_budget.md §10.35).
#
# The system as a whole — the machine, the home-run argument, the fan curve, the static
# budget — is documented once, in plan/mep_erv_l1.py's header. The routing declarations
# are there too. This file holds only what level 2 owns.
from typehaus import (
    DuctRouting,
    DuctRun,
    DuctSystem,
    ft,
    inch,
    pt,
)

from .erv_balance import (
    DU_M_ERV_EXH_NECK,
    DU_M_ERV_EXH_TRUNK,
    DU_M_ERV_R_BATH1,
    DU_M_ERV_R_BATH2,
    DU_M_ERV_R_BED,
    DU_M_ERV_R_KITCH,
    DU_M_ERV_R_LAUNDRY,
    DU_M_ERV_R_LIVING,
    DU_M_ERV_R_MUD,
    DU_M_ERV_R_RET3,
    DU_M_ERV_R_STUDY,
    DU_M_ERV_R_SUITEBATH,
)

# RM-M-MECH, the shaft closet: 63" x 23" clear, its west end full of risers, vents and conduits
# (table in plan/mep_erv_risers.py). The two feeds stand in its east half.
# ============ LEVEL 2 — TRUNK AND BRANCH ============
#
# **Thirteen home-run lanes will not leave this closet** through FS-S-WEST's open-web trusses,
# so the seven extracts tee off one trunk. The supply is two runs off the feed's head, BED on a
# 6x6x4 tee and STUDY on the reduced top, each with its own in-line damper in the closet.
#
# **The trunk is FLAT and runs in the D pockets at x=27" (owner, 2026-11-07; re-routed
# 2026-11-08).** TrimJoist J12 (decision #117) gives each truss 5" D pockets with a 9x4 R2 and
# one 16x8 R1. R1 does not line up across the deck (x 54-70" north of the stair, 101-117" south
# of it, the BATH1 stack between), but the D pockets do at x=27", from y=0 to the chase. Every
# run that crosses a truss holds the height its pocket admits, and `mep.open_web_panel` keeps
# one run per pocket:
#
#     x (in)   run                     height over the chord   pocket
#     27       DU-M-ERV-EXH-TRUNK 8x4  3 7/8"                   D1/D2 R2
#     83 3/4   DU-M-ERV-R-BED          7 1/2"                   D6
#     106 7/8  DU-M-ERV-R-STUDY        7.9"                     D8 north, R1 south
#
# (DU-M-ERV-R-LIVING had the x=42 1/4" lane, 8" over the chord, until 2026-11-11; it tees off BED now.)
# The supply radials ride the upper tier, so every extract takeoff rides its own bay low and
# crosses them underneath. The neck crosses the chase trimmers in R1 at x=57 1/2".
#
# **Filed on the second storey, not the main one.** These ducts run in FS-S-WEST's cavity;
# `resolve/mep_ducts.py::_containing_floor` matches a segment to a FloorSystem on the duct's own
# storey, so a run filed on `main` would be graded against FS-M-WEST's joists instead.
#: A 4" duct resting on FS-S-WEST's bottom chord (invert 109 5/8", centreline 111 5/8"): the
#: low tier every extract takeoff rides along its bay.
_BAY_Z = inch(-8.375)
#: The flat trunk's centreline in TrimJoist J12's D pockets: an 8x4 passes their 9x4 R2 at
#: x=27" only between 3.85" and 3.9" over the chord (`resolve/open_web.grade_crossing`).
_TRUNK_Z = inch(-8)
#: A 4" radial's upper-tier heights in the D pockets: 7.5" over the chord at x=83 3/4", 7.9"
#: at 106 7/8" (over the BATH1 lav drain), 8.0" at x=42 1/4" (1/8" over the trunk's crown).
_UP_Z = inch(-4.375)
_STUDY_Z = inch(-3.975)
_HI_Z = inch(-3.875)
#: Under PR-B-HW-SUITE by STUDY's valve and PR-M-S-SUITE-WC-DRAIN on STUDY's and LAUNDRY's legs.
_LOW_Z = inch(-9.625)
_LAUNDRY_Z = inch(-9.875)
#: KITCH passes under PR-M-S-SUITE-WC-DRAIN's south leg at x=12'-0".
_KITCH_Z = inch(-9.125)
#: A level end over a ceiling valve: 6" over a 107" ceiling's collar top, a stock 90 down onto
#: it (`resolve/terminal_drops.py`). LIVING and KITCH climb to it past their last crossing.
_DROP_Z = inch(-4)
#: DU-M-ERV-R-LIVING's line in the 12 1/2" truss bay: its north face + 1/2" clears a cheek under
#: W-S-C2B's jack.
_LIVING_Y = inch(148.875)
#: The 6x4 neck's centreline where it crosses joist-0-026-1, the chase trimmers and the
#: 32' truss: 7.9" over the chord, the one height all four pass a 6x4 at x 57 1/8"..58 5/8".
_NECK_Z = inch(-3.975)

DUCTS_ERV_LEVEL2 = [
    # ** THE TRUNK IS FLAT AND RUNS IN THE D POCKETS AT x=27" (owner, 2026-11-07). ** The 8"
    # round fit no published J12 opening. R1 does not line up: x 54-70" north of the stair,
    # 101-117" south of it, and the BATH1 stack stands in the bay between. The D pockets'
    # 9x4 R2 do line up, at x=27" from y=0 to the chase, so an 8x4 runs straight south in
    # them. De 6.1" (Huebscher), 81 cfm (91 in the neck, past MUD's tap): notes/erv_static_budget.md §10.14, §10.30.
    #
    # The 6x4 NECK reaches it from DU-M-ERV-EXH-FEED: up into the 413 3/4"..427 1/8" bay, south
    # across the chase trimmers and the 32' truss (the only lane an R2 shares with their R1),
    # west in the 352"..368" bay, then the 6x4-to-8x4 transition and a 30-degree drop to the
    # D-pocket height. Every takeoff leaves the trunk's side on a 4" spin collar and rides its
    # own bay.
    DuctRun(uid="AJKBQGRJTP", tag="DU-M-ERV-EXH-NECK", system=DuctSystem.EXHAUST,
            path=(pt(inch(57.5), inch(420)), pt(inch(57.5), inch(420)),
                  pt(inch(57.5), inch(360)), pt(inch(51.5), inch(360))),
            # (2026-11-12) The neck ends at x=51.5" (was 54"): the rect 90 at x=57.5" wants 6" of
            # straight before the transition, and the trunk's ramp starts there.
            elevations=(inch(-14.75), _NECK_Z, _NECK_Z, _NECK_Z),
            width=inch(6), depth=inch(4), routing=DuctRouting.JOIST_BAY,
            floor_ref="FS-S-WEST", material="galvanized", design_cfm=DU_M_ERV_EXH_NECK),
    DuctRun(uid="Y3G88SKSRG", tag="DU-M-ERV-EXH-TRUNK", system=DuctSystem.EXHAUST,
            # Capped 6" past BATH2's take-off since BED2's went (2026-11-20).
            path=(pt(inch(51.5), inch(360)), pt(inch(46), inch(360)), pt(inch(27), inch(360)),
                  pt(inch(27), inch(180.25))),
            elevations=(_NECK_Z, _TRUNK_Z, _TRUNK_Z, _TRUNK_Z),
            width=inch(8), depth=inch(4), routing=DuctRouting.JOIST_BAY,
            floor_ref="FS-S-WEST", material="galvanized", design_cfm=DU_M_ERV_EXH_TRUNK),

    # --- THE THREE SUPPLY RUNS ----------------------------------------------------------
    # STUDY and BED leave DU-M-ERV-SUP-FEED's head in the closet and take their own pocket
    # lanes south on the upper tier (header table); LIVING tees off BED. Both in-line dampers
    # stand about 95" off the closet floor, reached from a step stool inside D-M-MECH.
    DuctRun(uid="2ZZ3MF5VAF", tag="DU-M-ERV-R-STUDY", system=DuctSystem.SUPPLY,
            # Under the neck to x 65", up at 25 deg to the upper tier, south in R1's x=106 7/8"
            # lane (the trusses' south chase, east of the vent string), over DU-M-ERV-R-LAUNDRY,
            # then a 45 down to the low tier in its own bay, north of LAUNDRY: the suite's pipes
            # fill the upper tier. Past the suite WC's closet bend (x=164 1/4") it climbs 4.8" (to
            # just under PR-A-HW-STUBATH at x=168.7") and drops 4.76" onto REG-M-SUP4. The
            # stamped 90 needs 6"; the adjustable's 4.75" fits, there and at vertex 8
            # (2026-11-10, owner: "adjustable is fine"; notes/erv_static_budget.md §10.16).
            # (2026-12-27) Its foot is the feed's own axis: a 6-to-4 reducer, 6" of damper
            # pipe, then two adjustables at 60 degrees up to the old riser line at x=58".
            path=(pt(inch(62), inch(412)), pt(inch(62), inch(412)),
                  pt(inch(58), inch(408.5)), pt(inch(58), inch(408.5)),
                  pt(inch(65.125), inch(408.5)), pt(inch(74.5), inch(408.5)),
                  pt(inch(106.875), inch(408.5)), pt(inch(106.875), inch(254.25)),
                  pt(inch(106.875), inch(248.6)), pt(inch(164.7), inch(248.6)),
                  pt(inch(169.625), inch(248.6)), pt(ft(14, 8), inch(248.6))),
            elevations=(inch(-32.4), inch(-18.9537), inch(-15.885), _BAY_Z, _BAY_Z, _STUDY_Z,
                        _STUDY_Z, _STUDY_Z, _LOW_Z, _LOW_Z, inch(-4.8), inch(-4.8)),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_STUDY, adjustable_elbows=(8, 11),
            inline_dampers=(inch(7.25),)),
    DuctRun(uid="MRH0QZT6NN", tag="DU-M-ERV-R-LIVING", system=DuctSystem.SUPPLY,
            # A BRANCH OF BED since 2026-11-11 (owner): a 4x4 tee on BED's x=83 3/4" pocket lane
            # at the 12'-4 7/8" line, east in that bay, down 4" to the low tier under
            # PR-M-CW-HYD-DIST's x=96.5" leg and back up to _DROP_Z for the valve.
            # 3 1/8" south of 12'-8" (2026-11-19, owner): FS-S-WEST/EAST's boxes under W-S-C2B's
            # header jack (152 1/8") would have the duct where the squash block stands.
            path=(pt(inch(83.75), _LIVING_Y), pt(inch(88), _LIVING_Y), pt(inch(94), _LIVING_Y),
                  pt(inch(99.5), _LIVING_Y), pt(inch(103.875), _LIVING_Y),
                  pt(ft(27), _LIVING_Y)),
            elevations=(_UP_Z, _UP_Z, _BAY_Z, _BAY_Z, _DROP_Z, _DROP_Z),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_LIVING),
    # 1/4" south of 34'-1" (2026-10-30): CD-M-DATA-KITCH-TRUNK's 1" EMT needs the 1" between
    # this duct's face and the truss at y=34'-4".
    DuctRun(uid="83MA15Q308", tag="DU-M-ERV-R-BED", system=DuctSystem.SUPPLY,
            # (2026-12-27) Off the feed's 6x6x4 tee, 9" out at 83.6", over D-M-MECH's casing (the tee's 5" laying length
            # and a stamped 90's 4"), so south-east and not square; straight up past the neck's
            # east side to the upper tier, over CD-M-DATA-KITCH, south in the D pockets at
            # x=83 3/4", and down onto the valve in its own bay.
            path=(pt(inch(62), inch(412)), pt(inch(66.9), inch(404.35)),
                  pt(inch(66.9), inch(404.35)),
                  pt(inch(83.75), inch(404.35)), pt(inch(83.75), inch(71.25))),
            elevations=(inch(-36.4), inch(-36.4), _UP_Z, _UP_Z, _UP_Z),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_BED,
            inline_dampers=(inch(18.5),)),

    # --- THE EXTRACT TAKEOFFS -----------------------------------------------------------
    # Every one leaves the trunk (MUD the neck) on a 4x4 side tap at its own bay and rides that
    # bay low to its terminal; only LAUNDRY crosses a truss, in its own D pocket.
    # VANITY, BED1 and BED2 were deleted 2026-11-20 (notes/erv_static_budget.md §10.30).
    # A ceiling valve's run climbs past its last crossing and drops onto the collar (>= 2").
    DuctRun(uid="K04AT15S97", tag="DU-M-ERV-R-BATH1", system=DuctSystem.EXHAUST,
            path=(pt(inch(27), ft(24, 6)), pt(inch(22), ft(24, 6)),
                  pt(inch(17.625), ft(24, 6)), pt(ft(1), ft(24, 6))),
            elevations=(_BAY_Z, _BAY_Z, _DROP_Z, _DROP_Z),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_BATH1),
    DuctRun(uid="0DMX0NM8XS", tag="DU-M-ERV-R-BATH2", system=DuctSystem.EXHAUST,
            # A 45 pair 3" up, 5.7" before the valve's 90 (the stamped 45's 1.66" + the 90's 4").
            path=(pt(inch(27), inch(186.25)), pt(inch(43.3), inch(186.25)),
                  pt(inch(46.3), inch(186.25)), pt(ft(4, 4), inch(186.25))),
            elevations=(_BAY_Z, _BAY_Z, inch(-5.375), inch(-5.375)),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_BATH2),
    DuctRun(uid="P5H0GQ3E8N", tag="DU-M-ERV-R-MUD", system=DuctSystem.RETURN,
            # Off the neck's west face, level 5 1/2" to over the valve, and down onto it.
            path=(pt(inch(57.5), ft(31, 4)), pt(ft(4, 4), ft(31, 4))),
            elevations=(_NECK_Z, _NECK_Z),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_MUD),
    DuctRun(uid="DPAS57TPCG", tag="DU-M-ERV-R-SUITEBATH", system=DuctSystem.EXHAUST,
            # Same lower-tier bay, now ending in W-S-DC2 rather than the wet floor
            # before the sink. The riser stays inside the 5 1/2" staggered cavity.
            # End at the bottom inlet of TH-ERV-SUITEBATH-BOOT-01, not at the
            # valve centre: the boot contains the final turn (notes/suitebath_extract.md).
            path=(pt(inch(27), inch(196)), pt(inch(115.5), inch(196)),
                  pt(inch(115.5), inch(196))),
            elevations=(_BAY_Z, _BAY_Z, inch(95.78125)),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_SUITEBATH),
    DuctRun(uid="ANSKB7EGDH", tag="DU-M-ERV-R-LAUNDRY", system=DuctSystem.RETURN,
            # Low tier the whole way, in the south half of its bay so DU-M-ERV-R-STUDY's 45
            # comes down north of it; south in the x=172 3/8" D pockets to the standpipe boot.
            path=(pt(inch(27), inch(244)), pt(inch(152), inch(244)),
                  pt(inch(172.375), inch(244)),
                  pt(inch(172.375), ft(18)), pt(inch(172.375), ft(18))),
            # The riser stops on TH-ERV-STACK-TOP-BOOT-01's top inlet (box 11 9/16..19 9/16"
            # main-relative, centred on REG-M-RET-STUDY's face), not beside the valve.
            elevations=(_LAUNDRY_Z, _LAUNDRY_Z, _BAY_Z, _BAY_Z, inch(-100.4375)),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_LAUNDRY),
    # REG-M-RET3 off LAUNDRY's crown (2026-11-10): a ceiling collar takes a run end, so the
    # valve moved into the next bay south and this branch reaches it up through R1's
    # x=106 7/8" opening at STUDY's height, where STUDY's lane stops one bay short.
    DuctRun(uid="J3E13FS8VT", tag="DU-M-ERV-R-RET3", system=DuctSystem.RETURN,
            path=(pt(inch(106.875), inch(244)), pt(inch(106.875), inch(244)),
                  pt(inch(106.875), ft(19, 4))),
            elevations=(_LAUNDRY_Z, _STUDY_Z, _STUDY_Z),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_RET3),
    DuctRun(uid="YEXGZK2KW2", tag="DU-M-ERV-R-KITCH", system=DuctSystem.RETURN,
            # Under the suite's pipes, then up to _DROP_Z past PR-B-HW-SUITE (x=201.8").
            path=(pt(inch(27), ft(21, 9.75)), pt(inch(205), ft(21, 9.75)),
                  pt(inch(210.125), ft(21, 9.75)), pt(ft(20, 10.7), ft(21, 9.75))),
            elevations=(_KITCH_Z, _KITCH_Z, _DROP_Z, _DROP_Z),
            diameter=inch(4), routing=DuctRouting.JOIST_BAY, floor_ref="FS-S-WEST",
            material="galvanized", design_cfm=DU_M_ERV_R_KITCH),
]
