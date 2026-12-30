# haus: editable
# Catlin MEP — venting — the vent branches, the shared radon/plumbing riser
# (its W-A-N2 straps are plan/mep_vent_clamps.py).
#
# plan/mep.py re-exports the storey lists below (AGENTS.md §1.1), so the manifest is
# unchanged.
#
# `mep.vent_reachability` grades the authored path — nothing here is inferred, so an unvented
# fixture fails loudly rather than quietly. The fixtures these serve drain through
# plan/mep_drainage.py.

from typehaus import (
    PipeRun,
    PipeSystem,
    Service,
    VentIncreaser,
    VentRun,
    ft,
    inch,
    pt,
)

# --- Vent branches: wet wall -> shared chase ----------------------------------------
# BATH1 is served by the vent above W-M-BAE; no riser runs down that wall. W-M-BA2E dies at
# the main-floor top plate, and W-S-BD-N dies under the cathedral attic, so no vent can
# simply rise inside those wet walls. They don't have to: VR-M-STACK is a shared
# chase rising from the basement ceiling at (10", 34'-4.9"), inside
# RM-M-MECH's framed closet and RM-S-BATH1's NW notch, and a vent may run horizontally once
# it is above every served fixture's flood-level rim. These are the runs that get it
# there — authored, because the engine never routes pipe on its own, and validated by
# `mep.vent_reachability` (must touch the wet wall, must land on the chase).
#
# Both runs sit inside the floor system over their storey's 9' top plate, drilled through
# the I-joist webs, and fall ~1/8"/ft back toward the fixtures so condensate returns to the
# drainage system rather than pooling in the horizontal leg.
VENT_BRANCHES_MAIN = [
    # Up its own bay to PR-M-BATH2-LAV-VENT's header, east with it on the south stud row's centre
    # (y=22'-3"), then up at x=58, clear of the study ERV branch, to WC-VENT on its upper tier.
    PipeRun(uid="J79AT1ZHAV", tag="PR-M-BATH1-LAV-VENT", system=PipeSystem.VENT,
            path=(pt(inch(53.5), inch(268)), pt(inch(53.5), inch(268)),
                  pt(inch(53.5), inch(267)), pt(inch(58), inch(267)), pt(inch(58), inch(267)),
                  pt(inch(98.5), inch(268.9))),
            diameter=inch(1.5),
            # Match the 20 in. AFF drain arm across the main floor's 1.0255906 in. datum.
            elevations=(inch(21.0255906), inch(87.046), inch(89.46), inch(89.51), inch(120), inch(120.2)),
            serves=("FX-M-BATH1-LAV",)),
    # BATH1's fixtures are served from the overhead run at x=6' and W-M-BA2E (x=8'-2")
    # rises through W-S-SN2 to the hall-bath vent. 2" for the two water closets' worth of
    # fixtures, plus the kitchen sink tied in below.
    # ** IT RISES THROUGH THE SECOND STOREY SINCE 2026-09-24. ** DU-M-ERV-EXH-TRUNK fills
    # FS-S-WEST's truss window at x=3'-10 1/2", so nothing crosses to the chase in-band. Upper
    # tier east on y=25'-0" to W-M-BA2E's line, south to 22'-4 7/8", up W-S-SN2's cavity, then
    # north in FS-ATTIC's band onto PR-S-BATH1-VENT's first leg, rising all the way.
    PipeRun(uid="CMP906AAAA", tag="PR-M-WC-VENT", system=PipeSystem.VENT,
            # 2026-11-06: crosses the full trusses in their R1 chase (x=8'-7 1/2") west of
            # DU-M-ERV-EXH-TRUNK, then jogs back to the riser foot at 98.5" in the bay.
            # Low across DU-M-ERV-R-BED's x=83 3/4" lane, rising to the R1 chase (2026-11-08).
            path=(pt(inch(75), inch(300)), pt(inch(98), inch(300)), pt(inch(103.5), inch(300)),
                  pt(inch(103.5), inch(268.9)), pt(inch(98.5), inch(268.9)),
                  pt(inch(98.5), inch(268.9)),
                  # 2026-11-06: jog to x=97.8" in the riser's bay: 18.14" off W-S-BA-E1B's plate
                  # face (117.25"), 5.41" clear of the suite vent's hole (framing_bore_limits §11);
                  # then on to BATH1-VENT's x=40" leg along the 352"-368" bay.
                  pt(inch(97.8), inch(268.9)),
                  pt(inch(97.8), inch(354.9)), pt(inch(40), inch(354.9))),
            diameter=inch(2),
            elevations=(inch(112.4), inch(112.5), inch(116), inch(116.05), inch(116.1), inch(231),
                        inch(231.01), inch(231.1), inch(232.64)),
            # FX-M-BATH2-WC is NOT on this run: it backs onto W-M-HS1, and W-S-SN1 stacks
            # directly over that wall on the storey above, so the vent goes up in-wall for
            # two storeys instead of jogging into this chase. `mep.vent_reachability` says
            # so in as many words ("wall W-M-HS1 continues up for the vent").
            serves=("FX-M-BATH1-WC",)),
    # BATH2's shower and tub and the laundry sink: the header their tee risers
    # (plan/mep_vent_tees.py) climb to. It starts at (6'-7", 17'-0") in the upper floor's
    # 16'-8" bay, takes the tub riser at (8'-2", 17'-0"), turns north on W-M-BA2E's line over
    # the laundry riser at y=18'-0", and ends on WC-VENT's riser foot.
    PipeRun(uid="YTKPDYS5YV", tag="PR-M-BATH2-VENT", system=PipeSystem.VENT,
            # 2026-11-06: the north leg crosses in the R1 chase (x=103.5"), the tees on the
            # y=204" and y=216" legs unmoved.
            # Low across DU-M-ERV-R-BED's x=83 3/4" lane, rising to the R1 chase (2026-11-08).
            path=(pt(inch(79), inch(204)), pt(inch(98), inch(204)), pt(inch(103.5), inch(204)),
                  pt(inch(103.5), inch(266.5))),
            diameter=inch(2), elevations=(inch(112.4), inch(112.5), inch(115.93), inch(116)),
            serves=("FX-M-BATH2-SH", "FX-M-BATH2-TUB", "FX-M-LAUNDRY-SINK")),
    # Kitchen sink. The takeoff is on W-M-N1 at x=32'-8", clear of WIN-M-KITCH's RO
    # (28'-2 1/2".."30'-5 1/2") and WIN-M-KITCH-N's (33'-5".."34'-7"); south to y=19'-4",
    # which crosses x=18' over W-M-C3 (24'-8" ran through BM-M-HALL's flush LVL).
    # ** INTO PR-M-BATH2-VENT SINCE 2026-09-24, NOT THE CHASE ** (`haus route --run
    # PR-M-KITCH-VENT --hold-upstream 1`); the old way crossed ten things. West at 19'-4",
    # held low (1/32"/ft) under PR-B-CW-SUITE, south in the 15'-4 1/2" opening, west at
    # 17'-8 3/4" over DU-M-ERV-R-SUITEBATH, and up at x=8'-2 1/2".
    PipeRun(uid="ZTQRPPRATP", tag="PR-M-KITCH-VENT", system=PipeSystem.VENT,
            # 2026-11-06: south through TrimJoist pocket D14 at x=15'-10 1/2" (was 15'-7 5/16");
            # D13 and D15 are the suite cold's and hot's. West onto the header's R1 leg (8'-7 1/2").
            path=(pt(ft(32, 8), ft(35, 9)), pt(ft(32, 8), ft(19, 4)),
                  pt(inch(190.5), ft(19, 4)), pt(inch(190.5), ft(17, 8.75)),
                  pt(inch(103.5), ft(17, 8.75)), pt(inch(103.5), ft(17, 8.75))),
            diameter=inch(1.5),
            elevations=(ft(9, 3), ft(9, 4), inch(112.5), inch(114.45), inch(115.9), inch(116)),
            serves=("FX-M-KITCH-SINK",)),
]

VENT_BRANCHES_SECOND = [
    # Hall-bath takeoff on W-S-BD-N (y=26'-4") -> west to the chase line -> north to the
    # chase.
    PipeRun(uid="CSP901AAAA", tag="PR-S-BATH1-VENT", system=PipeSystem.VENT,
            # ** IT TIES INTO THE STACK'S JOG SINCE 2026-09-23, NOT THE CHASE. ** North on
            # x=3'-4" in FS-ATTIC's joist band to the vent riser's 19'-6" jog, east of the
            # chase hole — a run that spanned FO-A-ERV-CHASE had nothing to strap to.
            # 2026-11-06: the old (116.4", 372") -> (60", 320") diagonal bored joists 020-023 at x=112,
            # 94.7, 77.4 and 64.3 (ESR-1153 Table A: 18" off the hanger, 5.25" clear of the water
            # and vent holes). It now starts at the vanity tee, crosses joists 020-023 only at
            # x=40", and runs east along the 368"-384" bay to PR-A-STUBATH-VENT, where it ended
            # before (the shower tee lands on its corner; the lav and WC vents on bay and leg).
            path=(pt(ft(5), ft(26, 8)), pt(ft(3, 4), ft(26, 8)),
                  pt(ft(3, 4), inch(372)), pt(inch(116.4), inch(372))),
            diameter=inch(2),
            elevations=(inch(111.3), inch(111.5), inch(113.2), inch(113.2)),
            serves=("FX-S-BATH1-WC", "FX-S-BATH1-LAV", "FX-S-BATH1-SH",
                    "FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2")),
    # The suite bath's own vent. THE TAKEOFF IS ON W-S-SN3, THE NORTH WALL: all three of
    # this room's fixtures stand against the north wall or the east one; NOT ONE touches
    # W-S-DC2 (`plan/fixtures.py`). So the run is a header ALONG SN3, at y=21'-11" — 1 5/8"
    # inboard of SN3's 264 5/8" face, in the bath's own ceiling, which is where a vent header
    # is actually run — taking off at x=16'-4 1/2" directly over the tub-shower, picking up
    # all three fixtures on its way west, and turning north at N-S-D4:
    #   * every trap arm is short: the header measures 39" to the tub-shower against Table
    #     1002.2's 72" for 3"; the lav's is 0" (the header passes straight over its basin)
    #     and the WC's is 17".
    #   * the x=9'-7 1/2" riser bores no FS-ATTIC joists — the header runs *along* a bay,
    #     y=21'-11" sitting inside the 22'-0" bay.
    #   * it does not run inside W-S-DC2 at all — the riser is entirely NORTH of that wall,
    #     which ends at y=22'-4".
    # THAT DOES NOT FREE W-S-DC2 TO BECOME A THIN WALL. It still carries the attic studio
    # bath's own risers — PR-A-STUBATH-DRAIN drops 10'-0" inside it and PR-A-CW/HW-STUBATH
    # rise through it into W-A-STU-W — so it stays a full-depth 5.5" cavity for their sake,
    # not for this run's. See plan/fixtures.py.
    #
    # THE HEADER IS 1 5/8" OFF THE WALL RATHER THAN ON ITS AXIS: y=22'-4" itself is the axis
    # W-M-HS3/W-M-HS4 share ONE STOREY DOWN, and x 13'-1"..16'-4" of that line is D-M-LAUN's
    # pocket. The vent is a floor above the leaf, so the now-height-aware pocket check
    # sees no conflict. Keeping this offset still takes the tub-shower's arm to 39".
    #
    # It turns north on the x=9'-7 1/2" line rather than joining the hall bath's run at x=1',
    # and at x=9'-7 1/2" that north leg is well clear of the pocket's x 13'-1"..16'-4" band.
    #
    # ** IT IS NOT BECAUSE "THE TWO BRANCHES MAY NEVER SHARE A LEG". ** That argument stood
    # here and it was wrong: two branch vents on a common vent is ordinary IRC P3104 work,
    # and the owner overruled it on 2026-09-18. What replaced it is a MEASUREMENT, and the
    # measurement says the merge costs rather than saves.
    #
    # `haus route --run PR-S-BATH1-VENT` (which can now propose a merge at all — see
    # `route_roots._vent_siblings`) reports that PR-S-BATH1-VENT's FIRST vertex
    # (9'-8.4", 31'-0") already stands 0.9" off this run's north leg. That reads like an
    # 18.5 ft saving and it is not one: that vertex is the hall-bath run's far EAST end and
    # it serves nothing. Its five fixtures are all at x ~ 1'-10" (fixtures.py) and are picked
    # up on its (1', 26'-6") leg. Joining here would take the header 8'-7" EAST to this line,
    # which then carries it 8'-7" back WEST to the chase at (1', 35'-1.3") that both runs
    # already reach — about 17 ft added, four trap arms (WC 94", SH 85", LAV1 108", LAV2 83")
    # pushed past P3105.1, and `mep.vent_reachability` broken on three fixtures, because that
    # check wants the fixture's OWN run to end at the chase and does not follow a merge.
    # Measured 2026-09-18 by making the edit and running `haus check`; reverted.
    #
    # ** THE HALL-BATH RUN'S FIRST VERTEX AND ITS OWN COMMENT DISAGREE. ** That comment says
    # the takeoff is "on W-S-BD-N (y=26'-4")"; the authored path starts at (9'-8.4", 31'-0").
    # Whatever that vertex is for, it is not the takeoff the prose describes, and a merge is
    # the wrong tool for reconciling them. The chase is VR-M-STACK's, at
    # (1', 35'-1.3") — the *same* shaft as the 2'x2' mechanical chase in the hall bath's NW
    # corner (W-S-CH-W/CH-S, moved there 2026-07-28 from the NE corner specifically so it
    # could carry this riser; storeys/second.py).
    # ** IT APPROACHES THE CHASE FROM THE NORTH SINCE 2026-09-19, AND THE RADON RISER IS
    # WHY. ** The run used to turn west at y=34'-6" and travel the last 8'-7 1/2" to the
    # chase on that line. So does `VR-M-STACK`'s own `chase_offset` jog, at 19'-6" —
    # and this run arrived at 19'-5". Two pipes, one line, one inch apart, collinear the
    # whole way: `mep.run_interference` reported it twice, once against the chase's RADON
    # riser and once against its VENT riser, which are the same physical 3" pipe carrying
    # two systems.
    #
    # ** RAISING THE ARRIVAL ELEVATION CANNOT FIX IT, AND THAT IS THE USEFUL PART. ** This
    # run RISES to the chase so condensate drains back to the fixtures; the chase jog is
    # LEVEL. A rising run collinear with a level one always crosses it — moving
    # `end_elevation` to 9'-9", 9'-10" or 9'-11" leaves the pair count unchanged and only
    # moves the station where the two pass through each other. Measured, all three.
    #
    # So the approach moves in PLAN, and it goes round the EAST side through a window
    # FOUR AND A HALF INCHES WIDE. The chase jog occupies y=34'-6" from x=1'-0" to
    # x=9'-7 1/2" with the riser standing at its east end, so a leg crossing y=34'-6"
    # anywhere between those two x is inside it and only x > 9'-7 1/2" is clear. But
    # `FO-A-HALL`, the stair void, starts at x=10'-0" — and a vent hanging over an open
    # well is `mep.run_over_void`, which the first attempt at this (crossing at x=10'-6")
    # duly earned. So the crossing stands at **x=9'-10 1/2"**, which is the only station
    # that satisfies both: 3" clear of the 3" riser, where a 2" pipe beside it needs
    # 2 15/16", and its own outside 3/8" short of the void's edge. ** DO NOT NUDGE THIS
    # EITHER WAY. **
    #
    # The run therefore holds x=9'-7 1/2" to y=34'-0", steps 3" east, crosses the jog at
    # x=9'-10 1/2", runs west north of the jog and drops south into the chase.
    # ** SINCE 2026-09-23 THE CHASE IS AT (1'-0", 35'-1.3") ** (FS-S-WEST's truss moved off
    # it), so the jog's two pipes span y 34'-9.4"..35'-1.2" and the west leg moved from
    # y=35'-0" to 35'-7 1/2", 1" clear of the vent pipe; the stub south is 6.2".
    #
    # The south stub is the only thing on x=1'-0" north of the chase, so it does not
    # touch PR-S-BATH1-VENT, which arrives on that same line from the SOUTH. -2 pairs, and
    # both of this run's remaining clashes are at its terminals, where a re-route cannot
    # reach them. Each suite fixture has its own vent tee (plan/mep_vent_tees.py).
    PipeRun(uid="CSP902AAAA", tag="PR-S-SUITEBATH-VENT", system=PipeSystem.VENT,
            # ** IT MEETS THE STACK AT ITS JOG CORNER SINCE 2026-09-23. ** It ran on to y=35'-7.5"
            # — inside W-S-N3's framing — and back west to the chase. The stack now turns up at
            # (9'-7 1/2", 34'-4.9") at +19'-6", so this rises into that corner from the south.
            # ** IT STARTS INSIDE W-S-SN3 SINCE 2026-11-05 **: the suite's three vents land on
            # a 1 1/2" leg 1" south of the 2x6s' centre (0.8" of stud left at the edge), rising west
            # to x=9'-5" in W-S-SN2, west of FO-A-HALL's trimmers; up there and west onto x=7'-6"
            # at +19'-8", north of DU-S-ERV-HP-FEED.
            path=(pt(inch(185.5), inch(267)), pt(inch(113), inch(267)),
                  # 2026-11-06: the north leg is x=90" (was 108"): ESR-1153 Table A wants the 2.15"
                  # hole 18" off the 117.25" plate face and 5.25" clear of PR-M-WC-VENT's 2.62"
                  # hole at 97.8" (5.41" here). The west leg passes 4" over that vent's riser head.
                  pt(inch(113), inch(267)),
                  pt(inch(90), inch(267)), pt(inch(90), inch(412.9))),
            diameter=inch(1.5),
            elevations=(inch(93.8), inch(96.2), inch(114.0), inch(116.3),
                        inch(116.7)),
            serves=("FX-S-SUITEBATH-WC", "FX-S-SUITEBATH-LAV",
                    "FX-S-SUITEBATH-TUBSH")),
]

VENT_BRANCHES_ATTIC = [
    # The guest studio's bath and wet bar.
    #
    # ** AN OFFSET VENT IS MANDATORY HERE, NOT A CHOICE. ** `mep.vent_reachability` passes a
    # fixture outright when its `wall_ref` is in `stacked_lower` — and NO ATTIC WALL CAN EVER
    # BE, because nothing stacks on the top storey. Every fixture up here needs an authored run.
    #
    # ** THE SHOWER'S OWN VENT IS PR-A-STUBATH-SH-VENT (2026-10-29). ** This run used to start
    # over the pan and cross the bath at 3'-5" in open air for 6'-4", because starting at the
    # wet wall gives the shower a 6'-7 1/8" arm against Table 1002.2's 5'-0" for 2", and
    # `mep.run_in_finished_volume` now grades the attic against its roof (#94). No 2" pipe
    # can take the bath's walls instead: W-A-HALL-S is a 2x4 (a 2 3/8" hole is 68% of the stud
    # against R602.6's 60%) and D-A-STUBATH leaves W-A-BATH-S no passage at 3'-5". A 1 1/2"
    # PVC (1.9" OD, 54%) in W-A-HALL-S does it; this run keeps the wet-wall vertex.
    #
    # ** THE BAR SINK IS NAMED HERE AND ON PR-A-BAR-VENT, AND BOTH ARE TRUE. ** Its revent
    # tees into this run's vertical and this run carries it the rest of the way to the
    # chase, so both pipes carry its vent air. `mep.trap_arm_length` takes the NEAREST point
    # of any serving run, so the arm is measured to its own riser, not to this line — which
    # is what the revent was built for. Dropping this run from `serves` FAILs
    # `mep.vent_reachability`: `vent_path.py` wants a run landing on a VentRun, and
    # PR-A-BAR-VENT lands on a PipeRun.
    #
    # It climbs the W-A-STU-W axis north through the pocket at ~7'-0" to VR-M-STACK's
    # riser, which carries PipeSystem.VENT to the roof. It mirrors PR-S-SUITEBATH-VENT one
    # storey down — same x=9'-7 1/2" leg, same chase.
    #
    # ** DO NOT INSTEAD ADD THESE FIXTURES TO PR-S-SUITEBATH-VENT.serves. ** `vent_path.py` is
    # purely 2D and would PASS it — but that run sits at 9'-3", BELOW these fixtures' flood-level
    # rims. That is gaming the check. This run is 13'-9" of 2" PVC and it is real.
    # ELEVATIONS ARE STOREY-RELATIVE AND THE ATTIC DATUM IS ft(20): `_resolve_pipe_run` adds
    # the datum silently, so a project elevation authored here would resolve 20'-0" too high
    # and hang over the roof.
    #
    # The run ends on the riser rather than turning east to meet the stack, because the
    # riser stands on THIS RUN'S OWN WET-WALL LINE at x=9'-7 1/2" — the stack is already on
    # the wall this vent climbs. The profile is a 3" rise over 13'-9", which is what a
    # dry vent wants. The underside here is `20'-0" + 1 1/2" + x/2`, 20'-8 1/4" at x=1'-0" —
    # too shallow for any duck, which is why the run stops well east of that station.
    #
    # The vertex at (9'-7 1/2", 20'-8") is what `mep.vent_reachability` reads — it requires a
    # vertex ON the served fixtures' wet wall (W-A-STU-W's axis).
    #
    # Every vertex clears the flood-level rims by MN 905.3's 6": the highest rims served are the
    # lavatory and bar sink at 3'-0" AFF (23'-0 7/8"), so 23'-6 7/8" is the floor for a dry
    # horizontal vent and the lowest vertex here is 23'-7 2/3". It rises monotonically into the stack, so condensate
    # drains back to the fixtures and there is no pocket to hold water. The last vertex at
    # 23'-9 1/4" ties in 3/4" BELOW the riser's 23'-10" exit, on the vertical part of the stack.
    # It passes OVER DU-A-ERV-R-STUBATH's riser, which stops at REG-A-STUBATH-EXH's 3'-0"
    # grille (plan/mep_registers_attic.py) — both stand in W-A-STU-W's one 5 1/2" cavity.
    PipeRun(uid="STFQKR8Q95", tag="PR-A-STUBATH-VENT", system=PipeSystem.VENT,
            # Ends ON the vent riser at 8'-5": it turns west 14 1/2" to the 4" head under the
            # exit, still rising, to tie in.
            path=(pt(ft(9, 7.5), ft(20, 8)), pt(ft(9, 7.5), inch(412.9)),
                  pt(inch(101), inch(412.9))),
            diameter=inch(2),
            elevations=(inch(43.67), ft(3, 9), inch(45.25)),
            serves=("FX-A-STUBATH-WC", "FX-A-STUBATH-LAV", "FX-A-STUBATH-SH",
                    "FX-A-STUDIO-BAR-SINK")),
    # ** THE SHOWER'S TRAP-ARM VENT, IN W-A-HALL-S. ** From the pan's north edge (a 1'-8" arm)
    # 32" west to the top of PR-A-STUBATH-LAV-REVENT's rise (13'-6 5/8", 22'-5", 3'-7 1/2").
    # P3105.1 asks 1 1/4" for a 2" drain. It rises 2 1/2" to drain back to the pan; its low
    # point is 41", 7" over the lav's rim. Named on both runs: `vent_path.py` wants a VentRun.
    PipeRun(uid="NNKECB8F9X", tag="PR-A-STUBATH-SH-VENT", system=PipeSystem.VENT,
            path=(pt(ft(16, 2.625), ft(22, 5)), pt(inch(162.6), ft(22, 5))),
            diameter=inch(1.5), material="pvc",
            elevations=(ft(3, 5), inch(43.5)),
            serves=("FX-A-STUBATH-SH",)),
    # ** THE BAR'S OWN REVENT, AND IT IS WHAT MAKES THE KITCHENETTE ROBUST RATHER THAN
    # MARGINAL. ** FX-A-STUDIO-BAR-SINK used to ride PR-A-STUBATH-VENT above, whose nearest
    # point is over the shower; with the bowl at the SUNNERSTA's east end (plan/fixtures.py)
    # that arm lands within an inch of Table 1002.2's 60" on dimensions nobody has measured,
    # and holding it under 60" without a revent would have forced D-A-STUBATH east; the door
    # did go one module east on 2026-11-01, for the roof (storeys/attic_studio.py), not this.
    #
    # ** IT COSTS NO BORED STUD AND NO BEARING WALL. ** The unit backs onto W-A-BATH-S, a 2x4
    # NONBEARING partition that already carries pipe at its west end. The 2" rises in that
    # cavity behind the bowl at x=12'-8 1/2" and runs WEST inside the same wall to the stack,
    # tying into PR-A-STUBATH-VENT on the vertical at (9'-7 1/2", 20'-8"). It stops at that
    # tee rather than running a duplicate 14' north to the chase, which is why the fixture
    # names both runs (see above) — the pipe billed here is the pipe that gets built.
    #
    # The repeated first vertex is the riser — the idiom PR-A-STUBATH-DRAIN uses. Elevations
    # are STOREY-RELATIVE (the attic datum is ft(20); see the note above on what an absolute
    # would do here) and rise monotonically from -4 1/4", PR-A-BAR-DRAIN's own head in the
    # joist band, to 3'-7 2/3" — which is exactly PR-A-STUBATH-VENT's elevation at the plan point
    # they share, so the two profiles meet rather than pass.
    #
    # ** THE HORIZONTAL MUST STAY 6" ABOVE THE BOWL'S FLOOD RIM, MN 905.3. ** The rim is 36"
    # AFF (the type's `flood_rim_height`); re-measure it if the unit's mount moves. The vertex on x 9'-7 1/2" is what `mep.vent_reachability` reads —
    # it wants a vertex on the served fixture's wet wall (W-A-STU-W's axis) — so keep it.
    PipeRun(uid="VK3C96KFRF", tag="PR-A-BAR-VENT", system=PipeSystem.VENT,
            # ** IT RISES CLEAR OF THE WALL, THEN STEPS IN (2026-09-23). ** W-A-BATH-S sits on
            # joist-0-013 (y=17'-4"), so a riser in its cavity came up through that joist's
            # top flange. Since 2026-11-01 it tees on the arm at the trap outlet (16'-9 3/4"),
            # rises behind the unit's back panel and enters the wall at the horizontal.
            # ** 3'-7" SINCE 2026-11-05: ** 6" over the SUNNERSTA's 36" rim (MN 905.3);
            # PR-A-STUBATH-VENT's low end and PR-A-STUBATH-WC-VENT's tee rose with it. Both
            # now hold ~0.1"/ft, under the house's 1/8": the stack tee at 3'-9" caps it.
            path=(pt(inch(152.5), inch(201.74)), pt(inch(152.5), inch(201.74)),
                  pt(inch(152.5), ft(17, 4)), pt(ft(9, 7.5), ft(17, 4)), pt(ft(9, 7.5), ft(20, 8))),
            diameter=inch(2),
            elevations=(inch(20.87), inch(43.0), inch(43.05), inch(43.35), inch(43.67)),
            serves=("FX-A-STUDIO-BAR-SINK",)),
]

# THE STACK JOGS EAST INSIDE THE ATTIC. `chase_position` is (10", 34'-8"): the shaft
# runs from the basement ceiling up through RM-M-MECH's framed closet and RM-S-BATH1's NW
# notch, and relocating it would drag a penetration through every storey below to solve a
# problem that only exists in the top one. At x=1'-0" the 6:12 roof underside is 20'-8 1/4"
# — the riser cannot rise there at all, let alone reach the 23'-8" wall exit.
#
# So it jogs, and it jogs BELOW THE DECK: `chase_offset_elevation` 19'-6" is inside
# FS-ATTIC's 11 7/8" I-joist band (19'-0 1/8"..20'-0"), so the 3" pipe crosses through the
# joist WEBS — the ordinary place a stack offsets, and 12'-4" of it in a bay that already
# carries PR-A-STUBATH-VENT's line. It comes up at x=13'-4" and everything above is as it
# was: exit at 23'-8" through the gable, 1'-10.7" out, up the cladding to a derived
# termination. NO ROOF PENETRATION ANYWHERE, which was the point.
#
# THE VENT STANDS ON x=8'-5" ALONE (`chase_offset` 7'-7") since the radon left it (2026-12-24).
# Its last interior leg is 4", from the 3x4 increaser at 20'-6" in the conditioned attic
# (UPC 904.1: one 12.57 in2 terminal for the 4" required sewer; MN 4714.0906 subp. 3 puts the
# step inside, well under the roof). `notes/vent_aggregate_area.md`. The exit wall is W-A-N2;
# its straps are plan/mep_vent_clamps.py.
#
# ** THE RADON VENT GOES OUT AT THE NORTHWEST CORNER (2026-12-24, owner). ** MN 1303.2402
# subp. 5 asks 10'-0" from any window, with no height allowance; beside the vent it ended
# within 10 ft of WIN-A-N1.
#   * CHASE (11.4", 34'-11.1"), straight up to 17'-9", under the attic joists: no jog, no attic
#     floor hole. PR-B-RADON-LEG arrives at its foot.
#   * THE EXIT RUNS 9 DEGREES WEST OF SQUARE (roll both elbows alike). It must pass W-S-N3B's
#     stud (x 6" to 7 1/2") on the east and the siding's batten (x 11" to 13") on the west. Square,
#     its hole would cut 1/2" of that batten.
#   * OUTSIDE it stands on x=7 1/2", on one siding flat, so both straps take standard blocks. The
#     boot's base still laps the batten: the engine sets it on a grooved block (BootBlockRow).
#   * TOP 24'-7", about 2'-9" over the roof's north edge. WIN-S-BATH-W's opening is the
#     nearest, 10'-5 1/4"; lower than about 24'-1" it comes inside 10 ft.
#   * FAN SPACE 17'-9" to 20'-9". ED-A-RADON-RC stays on W-A-N2, inside its 8 ft.
VENT_RISERS = [
    VentRun(uid="CMVR01AAAA", tag="VR-M-STACK", systems=(PipeSystem.VENT,), diameter=inch(3),
            # The chase's west slot side, where the branch vents arrive; the jog runs in the bay
            # south of FS-ATTIC's y=34'-8" I-joist.
            # It starts at PR-B-SAUNA-VENT's end, the lowest tie (95.65" over the basement floor),
            # on a 90: nothing below joins it, and rain in the stack runs back down that vent.
            chase_position=pt(inch(10), inch(412.9)), start_elevation=inch(-13.7875),
            chase_offset=pt(inch(91), ft(0)), chase_offset_elevation=ft(19, 6),
            exit_elevation=ft(23, 8), exit_offset=pt(ft(0), inch(31.8)),
            wall_ref="W-A-N2", attachment="pipe_strap",
            vent_increaser=VentIncreaser(diameter=inch(4), elevation=ft(20, 6))),
    VentRun(uid="82RVBX1DH3", tag="VR-M-RADON", systems=(PipeSystem.RADON,), diameter=inch(3),
            chase_position=pt(inch(11.4), inch(419.1)), start_elevation=ft(-8, -10),
            exit_elevation=inch(213), exit_offset=pt(inch(-3.9), inch(25.6)),
            roof_termination_elevation=inch(295), fan_power_ref="ED-A-RADON-RC",
            wall_ref="W-S-N3B", attachment="pipe_strap"),
]

# The basement's two plumbing vents. Both are offset vents to VR-M-STACK's shared
# radon/plumbing chase at (1', 35'-1.3"), because neither room has a wet wall that continues to
# the storey above: the stair-foot bathroom's four sides are two runs of framed stair wall,
# a dry 2x4 partition and its own east wet wall, none of which is a stack, and the sauna's
# are 2x4 partitions, the centre bearing wall and the foundation.
# `mep.vent_reachability` grades the authored
# path — nothing here is inferred, so an unvented fixture would still fail loudly.
#
# Both share the same vertical band: the tee sits low, the riser goes up inside the room's own
# stud cavity, and the horizontal leg tops out at **7'-10 7/16" basement-relative**. The
# ceiling over both of them is FS-M-WEST's 11 7/8" I-joists, not a pour, so the constraint is
# the joist soffit at 8'-1 9/16", which the band clears by 3 1/8". Each rises a few
# inches over its length to the chase so condensate drains back to the fixtures.
#
# Neither shares a leg with the other — the bathroom's runs north at x=7', the sauna's at
# x=9' — the same rule PR-S-SUITEBATH-VENT follows against the hall bath's branch.
VENT_BRANCHES_BASEMENT = [
    # FX-B-UTIL-SINK's vent (the old stair-foot bath's too, until 2026-11-25): the riser stands
    # in W-B-STR2 at y=19'-1 1/2", in the bay south of stud-001; the sink's trap arm tees in at
    # its base. The short west leg ties into the sauna vent.
    # ** A COMMON VENT INTO PR-B-SAUNA-VENT SINCE 2026-09-23. ** It ran north on x=7'-0"
    # and west on y=34'-6" to the chase; the re-packed chase leaves one lane in at the
    # basement ceiling, which the 2" sauna vent takes, and this 1 1/2" ties into that 2" line
    # at x=9'-0", rising all the way. The notes below describe the retired x=7' leg.
    PipeRun(uid="CBPV01AAAA", tag="PR-B-BATH-VENT", system=PipeSystem.VENT,
            path=(pt(ft(10), inch(229.5)), pt(ft(10), inch(229.5)),
                  pt(ft(9), inch(229.5))),
            diameter=inch(1.5), material="pvc",
            # Follow the sauna vent's raised y=19'-0" station, preserving drainage
            # back to the fixtures and keeping the riser below W-B-STR2's top plate. The riser
            # tops at 92 1/4" and the 12" leg takes the rest (1.52"/ft), so the turn reads as a
            # stock 90 (82.9; was 79.5) and the pipe leaves the wall under the plate.
            elevations=(ft(1, 3.4375), inch(92.25), inch(93.7678)),
            serves=("FX-B-UTIL-SINK",)),
    # ** RM-B-BATH'S VENTS, ONE PER FIXTURE (2026-11-25; mirrored 2026-12-21). ** Each fixture's
    # tee is under W-B-SA-N, downstream of its own join, and rises in its own bay: the
    # shower's here (166 3/4"-181 1/4" bay), the floor drain's below, the WC's in
    # mep_vent_tees.py; the lav's tee is in the wall at its stub. Over the wall's plates (+90")
    # this 2" line runs west as the header the others tee into. A 908.2 wet vent was weighed
    # and not built: the floor drain, upstream, is not a bathroom-group fixture
    # (notes/wet_vent_basis.md).
    #
    # At x=10'-7" it jogs south to y=7'-9" to pass over W-B-SA-W's plates clear of
    # W-B-BT-W's end stud, runs west to x=9'-0" and takes the old north route into the chase:
    # north on x=9'-0" to y=28'-8", west to x=4'-3 1/2", north between the ERV cabinet and
    # DU-ERV-RISER-SUP's port, west on y=33'-4" under FS-M-MECH's joists, north onto the vent
    # riser at x=10". PR-B-BATH-VENT ties into it at (9'-0", 19'-1 1/2").
    PipeRun(uid="CBPV02AAAA", tag="PR-B-SAUNA-VENT", system=PipeSystem.VENT,
            path=(pt(inch(178), inch(96.75)), pt(inch(178), inch(96.75)),
                  pt(inch(127), inch(96.75)), pt(inch(127), inch(93)), pt(ft(9), inch(93)),
                  pt(ft(9), ft(19)), pt(ft(9), ft(28, 8)), pt(inch(51.5), ft(28, 8)),
                  pt(inch(51.5), inch(400)), pt(inch(10), inch(400)),
                  pt(inch(10), inch(412.9))),
            diameter=inch(2), material="pvc",
            # ** THE HEADER HOLDS 1/8"/FT TO y=19'-0" (2026-12-21) **, 0.1" under
            # DU-B-ERV-R-SAUNA-SUP at x=11'-0 1/2". North of that it cannot
            # (notes/vent_grade_basis.md §3): UPC 905.1 asks only that it never fall.
            # ** THE NORTH LEG BREAKS AT y=19'-0" (P1, 2026-09-19). ** A vent has to grade back
            # to the drain (P3104.1), so it takes its rise early, under PR-B-LSINK-DRAIN where
            # that drain falls west across x=9'-0", and coasts the rest. The north profile keeps
            # its half inch over DU-B-ERV-R-PLAY at y=30'-6".
            elevations=(inch(-8.0), inch(91.2), inch(91.74), inch(91.79), inch(92.0),
                        inch(93.75), ft(7, 10.4375), ft(7, 11.14), ft(7, 11.54),
                        ft(7, 11.6), ft(7, 11.65)),
            # The fixtures whose trap this tee vents: the WC and lav vent at their own tees
            # (mep.vent_connection grades every served fixture's weir against this one).
            serves=("FX-B-BATH-SH", "FX-B-SAUNA-FD")),
    # The floor drain's tee, 6" past PR-B-SAUNA-FD-DROP's turn west, up W-B-SA-N's
    # 182 3/4"-197 1/4" bay through SP-B-SLAB-SA-FDV, and west over the plates onto the head of
    # the shower vent's header. Arm ~21".
    PipeRun(uid="D9Z3MBW6KV", tag="PR-B-SAUNA-FD-VENT", system=PipeSystem.VENT,
            path=(pt(inch(190), inch(96.75)), pt(inch(190), inch(96.75)),
                  pt(inch(178), inch(96.75))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(-7.65), inch(91.05), inch(91.2)),
            serves=("FX-B-SAUNA-FD",)),
]
