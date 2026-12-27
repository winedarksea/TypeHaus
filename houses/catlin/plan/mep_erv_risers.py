# haus: editable
# Catlin MEP — the ERV's chase risers and their level-2 feeds: DU-ERV-RISER-SUP/-EXH up the
# chase at (1', 35'-1.3"), and the feeds between them and level 2.
#
# One list, DUCTS_ERV_RISERS, spread whole onto the main storey by plan/mep.py. The two
# outdoor legs, DU-ERV-OA/-EA, are in plan/mep_erv_outdoor_legs.py (split 2026-11-12 for
# size); their hoods and wall penetrations are in plan/mep_erv_outdoor.py. The system as a
# whole is documented once, in plan/mep_erv_l1.py's header.
from typehaus import (
    DuctRouting,
    DuctRun,
    DuctSystem,
    ft,
    inch,
    pt,
)

from .erv_balance import (
    DU_ERV_RISER_EXH,
    DU_ERV_RISER_SUP,
    DU_M_ERV_EXH_FEED,
    DU_M_ERV_SUP_FEED,
)

# ====================================== RISERS =======================================
#
# Three round risers up the radon/plumbing chase at (1', 35'-1.3"), the house's one continuous
# basement-to-attic shaft: RM-M-MECH's floor on main, the 2'-9" x 2'-2 1/8" notch walled by
# W-S-CH-W/W-S-CH-S in RM-S-BATH1's NW corner on second, out onto the attic deck.
#
# ** MEASURED OFF WALL LAYERS, NOT ROOM POLYGONS. ** `resolve/rooms.py` polygonizes from
# wall AXES and insets only by the lining, and these walls are `face("sheathing-ext")`, so
# their axis IS the sheathing exterior: a room-polygon reading counts 6" of exterior-wall
# stud as shaft on each such face. Against the resolved wall LAYERS the notch is
# **x 0'-6 5/8"..2'-6 5/8" by y 33'-3 1/4"..35'-5 3/8" — 24" wide by 26 1/8" deep.**
#
# ** IT WAS FOUR RISERS THIS MORNING AND THE FOURTH IS WHY EVERYTHING ELSE MOVED. ** The
# measured pack, envelope by envelope:
#
#     DU-ERV-RISER-SUP   x  9 5/8"    6 5/8" .. 12 5/8"   y 33'-10 1/4", flush to the west face
#     DU-S-ERV-HP-FEED   x 12"        9"     .. 15"       y 33'-10 1/4", joins SUP's head
#     DU-ERV-RISER-EXH   x 18 5/8"   15 5/8" .. 21 5/8"   y 33'-10 1/4", 5/8" clear of HP-FEED
#     DU-ERV-EA          x  2'-0"    1'-8"  .. 2'-4"      y 35'-0", 8", basement to +17'-0"
#
# ** y=33'-10 1/4" SINCE 2026-09-23, NOT 33'-7 1/2". ** At 33'-7 1/2" both stood 1 1/4" in
# W-M-MECH-S's stud plane, on FS-S-WEST's y=33'-4" truss and on FS-M-MECH's 33'-9 3/8"
# joist. The legal band is 33'-9 3/8" (the partition's face) to 33'-11 1/8" (the radon
# stack), mid-bay in both upper decks; the cut joist is FO-M-ERV-OA's (plan/storeys/main.py).
#
# Three full-height risers on 9" centres fill the 24" exactly on one line, which is why
# a fourth could never join that row: HP-FEED is a short STANDPIPE from FS-ATTIC's
# joist bay up to the deck, not a riser, so it overlaps SUP in plan only across the 3/4" of
# z where the two are joined. That is a joint and not a clash, and it is the whole reason
# four ducts fit where four risers could not.
#
#
# The supply and extract risers run the full height, basement manifolds to attic manifold.
#
# Filed on the MAIN storey so their authored elevations read as project-frame numbers
# directly (the main datum is 0'-0"). -19 7/16" is the basement manifolds' port level;
# +244" is 4" above the attic deck, the centreline of a 6" duct lying on it.
DUCTS_ERV_RISERS = [
    # ** IT STOPS UNDER THE DECK, AND ONLY THIS ONE DOES. ** +244" is the
    # centreline of a 6" duct lying on the attic deck, and it is right for the three risers
    # that surface east of x=11 1/2" — but this column is at x=0'-5", where the 6:12 underside
    # is 4" above that deck. A 6" duct cannot come up there; it would be 1.4" proud of the
    # rafters, which `integrity.element_above_roof` catches. So the riser tops out low in the
    # FS-ATTIC bay instead (231 7/8", 3/8" over DU-S-ERV-HP-FEED's start) and its feed jogs
    # the 7" east in the bay before standing up — the
    # same move VR-M-STACK makes, in the same shaft, at the same rake.
    #
    # Moving the column east instead is not available: the chase's measured clear is 24" (see
    # the note above) and the three-in-a-row at x=5"/14"/23" already over-fills it by an inch.
    # ** BOTH RISERS JOIN THE MACHINE'S OWN TRUNK END TO END (2026-12-27, §10.35). ** The basement
    # plenums are gone: each side's branches leave the trunk on stock tees (plan/mep_erv_l1.py)
    # and the riser carries straight on past them.
    # ** BOTH ROOM-SIDE RISERS ARE BARE SINCE 2026-09-23 (owner decision). ** They carry
    # indoor-temperature air through conditioned space from end to end — basement, mech
    # closet, the second-floor chase, the attic floor — so IECC R403.3 asks nothing of them,
    # and 2" of R-8 wrap each made the NW chase unbuildable. DU-ERV-OA/-EA carry outdoor
    # air and keep theirs, vapour-sealed.
    DuctRun(uid="1BMFGSMKJY", tag="DU-ERV-RISER-SUP", system=DuctSystem.SUPPLY,
            # (2026-12-27, §10.35) It continues DU-B-ERV-SUP-TRUNK west on y=27'-7.9" at 89.2",
            # 0.2" over DU-ERV-OA's wrap, down 1.6" to 87.6" before
            # CD-B-GARAGE, then north up the west band on x=2'-7.9" (stacked over
            # DU-ERV-RISER-EXH, 0.1" off DU-ERV-OA) to the bay between the 32'-5.4" joist and
            # FO-M-ERV-OA's trimmer pack, and west in it to x=1'-5 1/2", down onto the foot.
            # Coming down WEST of DU-ERV-OA's drop is what lets it reach a plenum south of the
            # outdoor rows without crossing either.
            # (2026-10-31) It drops out of the bay at x=1'-5 1/2", not under the riser: at
            # x=1'-3.4" the drop stood 1.6" into ED-B-BACKUP-ENCL's NEC 110.26(E) dedicated
            # space (x <= 14", y 382..398").
            # (2026-11-12) The foot's 12" tail is one SKEWED leg, not a 30 degree jog: the drop stands
            # at x=17.9" and the tail runs 12.2" NNW onto the riser's x=15.4" (two stamped 90s want
            # 12", and the jog's three turns wanted 18"). The skew's edge stays 0.17" off
            # ED-B-BACKUP-ENCL's y=398" space edge (x 14") and 0.1" off CD-B-ATTIC-RISER's x=19.1" face.
            # The corner where it enters the bay is DU-M-ERV-SUP-FEED's tee.
            path=(pt(inch(78), inch(331.9)),
                  pt(inch(62.5), inch(331.9)), pt(inch(57.5), inch(331.9)),
                  pt(inch(31.9), inch(331.9)), pt(inch(31.9), inch(394.8)),
                  pt(inch(31.9), inch(394.8)), pt(inch(17.9), inch(394.8)),
                  pt(inch(17.9), inch(394.8)), pt(inch(15.4), inch(406.8)),
                  pt(inch(15.4), inch(406.8))),
            # (2026-11-12) The head stops at 230 1/4" (FS-ATTIC -9 3/4"), where DU-S-ERV-HP-FEED's
            # 30 degree skew leaves it.
            elevations=(inch(-20.25), inch(-20.25), inch(-21.8375),
                        inch(-21.8375), inch(-21.8375),
                        inch(-6.4), inch(-6.4), inch(-18.4375), inch(-18.4375), inch(230.25)),
            # 142 cfm: the 210 less the basement's 68. Its highest flow anywhere (§10.6).
            diameter=inch(6), routing=DuctRouting.CHASE, material="galvanized",
            design_cfm=DU_ERV_RISER_SUP),
    DuctRun(uid="GFTW5CBARX", tag="DU-ERV-RISER-EXH", system=DuctSystem.EXHAUST,
            # ** IT LEAVES THE PLENUM'S WEST END, NOT ITS CENTRE. ** The leg keeps the
            # box's own y=34'-6" centre line, and the station it starts from is what moved:
            # x=4'-2" instead of 5'-0". The four attic radials leave the SOUTH face at
            # y=34'-2" (D2) on collars from 4'-6" east, and a trunk leg that started at the
            # box's centre ran west THROUGH all four of their stations 4" away — 1" short of
            # the 5" a 6" trunk and a 4" radial need between them, and all three radials
            # that reach a lane reported against it. Starting west of every collar puts the
            # nearest pair 5.66" apart on the diagonal and crosses none of them.
            #
            # The north face was the other candidate and is worse: CD-B-SPARE-CHASE stands
            # up at (2'-6", 34'-10"), so a leg on y=34'-10" grazes it by a tenth of an inch.
            #
            # Re-stationed at (2'-2.9", 33'-10.8") on 2026-09-23 — the east end of the chase's
            # south band, so DU-M-ERV-EXH-FEED arrives from the east with nothing between.
            # (2026-11-21, §10.31) Down the west band at -28.4" (underside 78" AFF: the NEC
            # 110.26(A) working spaces) to y=27'-1.4", 0.7" north of PR-M-S-BATH1-DRAIN's riser,
            # east and up a 45 pair to 90 3/4" over DU-ERV-OA, east to x=5'-10", then south
            # stacked over OA's leg. (2026-12-27, §10.35) It meets DU-B-ERV-RET-TRUNK end to end.
            # (2026-11-12) The attic jog is a 45 pair (7.2" south over 10 1/4" of the y=34'-6" lane):
            # two 90s need 12" between them and have 7.2". The ramp starts 0.5" east for the 90 before it.
            path=(pt(ft(4, 2), ft(34, 6)), pt(inch(42.6), ft(34, 6)),
                  pt(inch(35.4), inch(406.8)), pt(inch(26.9), inch(406.8)),
                  pt(inch(26.9), inch(406.8)),
                  pt(inch(26.9), inch(325.44)), pt(inch(36), inch(325.44)),
                  pt(inch(45.7125), inch(325.44)), pt(inch(70), inch(325.44)),
                  pt(inch(70), inch(302))),
            elevations=(inch(244), inch(244), inch(244), inch(244), inch(-28.4),
                        inch(-28.4), inch(-28.4), inch(-18.6875), inch(-18.6875),
                        inch(-18.6875)),
            # 146 cfm below the level-2 tap (attic 55 + level-2 91), 55 above it: the
            # basement's 46 never enters it (notes/erv_static_budget.md §10.6).
            diameter=inch(6), routing=DuctRouting.CHASE, material="galvanized",
            design_cfm=DU_ERV_RISER_EXH),
    # ================== THE TWO LEVEL-2 FEEDS (2026-09-20; no plenums since 2026-12-27) =====
    #
    # Filed here on MAIN and not in plan/mep_erv_l2.py: they run in RM-M-MECH's own volume, so
    # they carry no `floor_ref` and their elevations are project-frame.
    #
    # ===================== THE CLOSET, MEASURED OFF THE RESOLVED MODEL =====================
    #
    # ** THE ROOM IS 63" x 23" OF CLEAR, NOT THE 70 3/4" x 30 3/4" A ROOM POLYGON REPORTS. **
    # `resolve/rooms.py` polygonizes from wall AXES, and three of the four walls here are
    # `face("sheathing-ext")`. Off the resolved LAYERS the inside faces are
    # **x 6 5/8"..69 5/8" by y 402 3/8"..425 3/8"**. What stands in it, floor to deck:
    #
    #     DU-ERV-RISER-SUP        x  6 5/8".. 12 5/8"   y 403 1/4"..409 1/4"
    #     DU-ERV-RISER-EXH        x 15 5/8".. 21 5/8"   y 403 1/4"..409 1/4"
    #     VR-M-STACK vent    x  8 1/4".. 11 3/4"   y 411 1/8"..414 5/8"
    #     VR-M-RADON         x  9 5/8".. 13 1/8"   y 417 3/8"..420 7/8"
    #     CD-B-ATTIC-RISER        x 17 1/8".. 18 7/8"   y 413 1/8"..414 7/8"
    #     CD-B-DATA-CHASE         x 23 1/4".. 24 3/4"   y 413 1/4"..414 3/4"
    #     CD-B-SPARE-CHASE        x 28 7/8".. 31 1/8"   y 412 7/8"..415 1/8"
    #     DU-ERV-EA               x 20"    .. 28"       y 416"    ..424"
    #
    # The supply riser is sealed into its corner: anything leaving it eastward runs through
    # DU-ERV-RISER-EXH, and round the north the gaps are 3 7/8" and 7/8". So the EXTRACT feed
    # crosses this closet and the SUPPLY feed comes up from the basement.
    DuctRun(uid="8BN9DXZBZS", tag="DU-M-ERV-EXH-FEED", system=DuctSystem.RETURN,
            # (2026-12-27, §10.35) It takes DU-M-ERV-EXH-NECK's 6x4 end on a square-to-round, drops
            # to +93 1/2" on a stock 90, runs west on y=35'-0", takes a 45 down to y=33'-10.8"
            # (clear of the three chase conduits) and west into DU-ERV-RISER-EXH. Everything on it
            # is stock but the square-to-round, which is made on the shop-made neck.
            #
            # The last vertex stops 2 1/2" short of the riser's axis, at its face: that
            # is where a branch tee's spigot ends, and `mep.duct_connectivity` reads it as
            # landing on the riser. Since 2026-09-23 it tees into the riser's EAST face on
            # y=33'-10", clear of the three conduit risers now standing on y=34'-2 3/8".
            path=(pt(inch(57.5), ft(35)), pt(inch(57.5), ft(35)),
                  pt(inch(48.2), ft(35)), pt(inch(35), inch(406.8)),
                  pt(inch(29), inch(406.8))),
            elevations=(inch(105.25), inch(93.5), inch(93.5), inch(93.5), inch(93.5)),
            diameter=inch(6), routing=DuctRouting.CHASE, material="galvanized",
            design_cfm=DU_M_ERV_EXH_FEED),
    # ===== THE SUPPLY FEED (2026-11-12, notes/erv_static_budget.md §10.25) =====
    #
    # No 6" lane leaves the riser in the closet: SUP, the three chase conduits, EXH and EA
    # leave 3.0" at best, and the closet is 23 1/8" deep against the 24" a re-pack needs. So
    # the feed tees off the riser's BASEMENT corner, where the riser turns up into its bay:
    # straight on north at -18 7/16" under the joists, in the lane between PR-B-CW-TRUNK
    # (x 57") and PR-B-KITCH-DRAIN's drop (x 66 1/2") that CD-B-GARAGE vacated, 0.4" over
    # the drain's leg at y=33'-7"; then one stamped 90 up through FO-M-ERV-SUP-FEED (the
    # 405-421" bay east of FO-M-ERV-OA's header) at y=412". In the closet it stands 6 3/4"
    # off W-M-MECH-S, behind the doorway's east end. BED leaves it on a 6x6x4 tee at 83.6"
    # and the tee's top reduces onto STUDY (2026-12-27, §10.35).
    DuctRun(uid="BKT25YWMSR", tag="DU-M-ERV-SUP-FEED", system=DuctSystem.SUPPLY,
            path=(pt(inch(31.9), inch(394.8)), pt(inch(62), inch(394.8)),
                  pt(inch(62), inch(394.8)), pt(inch(62), inch(412)),
                  pt(inch(62), inch(412))),
            elevations=(inch(-6.4), inch(-6.4), inch(-18.4375), inch(-18.4375), inch(87.6)),
            diameter=inch(6), routing=DuctRouting.CHASE, material="galvanized",
            design_cfm=DU_M_ERV_SUP_FEED),
]
