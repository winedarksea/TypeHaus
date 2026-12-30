# haus: editable
# Catlin MEP — drainage — waste and condensate runs, the TPR discharge, the radon sump and
# the court-face beds' leads.
#
# Split out of the old 2,515-line plan/mep.py (AGENTS.md §1.1). Every element below moved
# verbatim; plan/mep.py still re-exports the storey lists, so the manifest is unchanged.
#
# Authored routing only — the user places the runs; the resolver validates them against the
# framing (joist bays, bearing lines, slab hosts) and the sheets draw them. The concrete
# penetrations these runs pass through are in plan/mep_sleeves.py; their vents are in
# plan/mep_venting.py.

from typehaus import (
    DrainTile,
    FrenchDrain,
    PipeAccessory,
    PipeAccessoryKind,
    PipeRun,
    PipeSystem,
    Sump,
    SumpPump,
    ft,
    inch,
    pt,
)
from typehaus.model import m

# Basement-ceiling collector: picks up both WC sleeves and rides y=16'-6" (a foot clear of
# the y=18' cross walls) to its slab drop. Every vertex carries its own invert
# (`elevations`); the first leg falls 1.56"/ft to collect the upper-storey branches.
#
# ** THE SEWER LEAVES NORTH, TO THE STREET (2026-10-01). ** It used to leave south under
# FT-B-S1 into the rear yard, toward no sewer main at all: the street is on the north
# (plan/site.py, edge 2) and the water service already comes from there. The collector stays
# hung at the ceiling, where the upper-floor stacks arrive, and drops through the slab at
# its own corner (3', 16'-6") — SP-B-SLAB-MAIN. From there the building drain runs north
# under the workshop and leaves *beneath* FT-B-N4 in a protection sleeve
# (UPC 314.1). The walls stop at the slab's top, so there is no wall below grade to exit
# through. PR-B-SAUNA-DRAIN ties into it downstream of the base; PR-B-USINK-DRAIN joins
# that branch upstream of PA-B-BACKWATER.
DRAINS = [
    #
    # The collector STARTS at the tie (6'-0", 22'-7"); nothing drops through the deck here.
    # Both BATH1 branches (PR-B-WC1-DRAIN 3", PR-B-LAV1-DRAIN 1 1/2") come into it there: one
    # combination wye at the head of the 4" line.
    # The y=16'-6" collector is 2 1/2" higher for the dry-fire lane: its lowest
    # 4.50" OD underside is 80.8875" AFF. The upstream fall absorbs the lift; the
    # buried base and cast sewer exit remain fixed.
    PipeRun(uid="CMP905AAAA", tag="PR-B-MAIN-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(ft(6), ft(22, 7)), pt(ft(6), ft(16, 6)),
                  pt(ft(3), ft(16, 6)), pt(ft(3), ft(16, 6)),
                  pt(inch(42), inch(204)), pt(inch(42), ft(37))),
            diameter=inch(4), material="pvc",
            # The drop is AT the collector's corner. The old 1'-0" jog south to y=15'-6" kept
            # it clear of FT-B-CW's 45° line, and FT-B-CW is retired. The jog also bent the
            # collector a further 90°, past 707.4's 135° aggregate, which put a cleanout
            # here. A vertical drop ends the horizontal line instead, so the corner needs none.
            #
            # The base was set by PR-B-SAUNA-DRAIN's old 24.6 ft route and holds; the building
            # drain holds 1/4"/ft for 20'-6" to the exit 1'-0" past FT-B-N4. Sized 4": the
            # rolled-up basement load is past the 35 a 3" branch carries (Table 703.2), at 48
            # DFU. It sits 6" east, on x=3'-6", so SM-B-RADON clears the 25" W1/N4 strips.
            # ** THAT 6" JOG IS A 1/8-BEND OFFSET AT THE FOOT OF THE DROP SINCE 2026-11-10 **,
            # under the slab (the dry-fire lane owns x>=40 1/2" to 72" AFF). It was two 1/8
            # bends past the stack's base, and every buried branch carried their 90° into
            # 707.4's aggregate; a 45° offset in a stack is vertical piping (707.4 exception
            # 2). 240" buried at 0.2525"/ft from the base.
            elevations=(ft(7, 9.4375), ft(6, 11.9375), ft(6, 11.1375), inch(-6.7),
                        inch(-15.178), inch(-20.2283)),
            serves=("FX-M-BATH1-WC", "FX-M-BATH2-WC", "FX-M-KITCH-SINK",
                    "FX-M-BATH1-LAV", "FX-M-BATH2-SH", "FX-M-BATH2-TUB",
                    "FX-M-BATH2-SINK", "FX-M-LAUNDRY", "FX-M-LAUNDRY-SINK",
                    "FX-S-BATH1-WC", "FX-S-BATH1-LAV", "FX-S-BATH1-SH",
                    "FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2",
                    "FX-S-SUITEBATH-WC", "FX-S-SUITEBATH-LAV",
                    "FX-S-SUITEBATH-TUBSH")),
    # ** THROUGH THE TRUSS WEBS AND THE BLOCKS (2026-11-02, decision #112). ** It drops at the
    # sink into the 34'-35' bay and runs straight west in it, in the 8 7/8" chord window (a
    # 2" pipe's centre 100.25"..106.75"), clear of RM-B-PLAY-N's ceiling (95 3/8"). The
    # footnote-f blocks (x 21'/27'/33') close that bay, so the pipe BORES the 27' and 21'
    # ones: 2 1/2" at its centre (104.3", 101.7"), `notes/main_floor_truss_basis.md` §4 has
    # the net section. A 45 pair jogs it 6 1/4" north through the truss web opening at x=240"
    # (233.5".."246.5") into bay 35'-36', mid-bay y=35'-3 1/4" (the one bay with no full block
    # on the x=18' line, only the 2x6 box this run frames), and it leaves over the x=18' plate.
    # 0.43"/ft in the field; 100.3" at the plate keeps its invert on the box's plate rail
    # (99 1/16"). It falls 0.5"/ft from there along the stair well's north edge. No
    # cleanout in the field: CO-B-KITCH-HEAD serves it to CO-B-KITCH-TURN in the workshop.
    #
    # ** WEST OF x=18' IT IS EXPOSED, AND THAT IS THE OWNER'S CALL. ** It hugs the stair well's
    # north edge, clamped along its face (below), where a stair is somewhere a pipe may show
    # (`RM-B-STAIR.exposed_services`). It then passes W-B-STR and W-B-ESS-W and crosses
    # RM-B-ESS. ** THAT IS A BATTERY CLOSET BEHIND A TYPE X MEMBRANE ** — the owner accepted
    # the crossing on 2026-09-07 ABOVE the lid, and it stays above. Both penetrations need a listed
    # firestop to keep the membrane's rating. Nothing in this engine grades that; this
    # comment is the record.
    #
    # ** y=34'-7", UNDER BOTH WALLS' PLATES (2026-12-25). ** At 35'-0" it cut 1" into W-B-STR's
    # top plate. Two 22 1/2s on the stair side (x 12'-5" to 10'-6 1/2") drop it 4 3/8" and bring it
    # 8 1/4" south. 22 1/2s, not 45s (2026-12-29): they hold the turns from the sink to the
    # workshop under 707.4's 135 degrees, so no cleanout stands on the stair.
    # The 24" between them hangs free, inside a 4 ft PVC hanger spacing. It passes square
    # through one stud bay of W-B-STR (studs at y 34'-0" and
    # 35'-3 1/4") and through W-B-ESS-W, boring no stud or plate. Its crown is 1/4"
    # under the plate there. RM-B-ESS's lid is hung lower to stay under it, 5/16" at least.
    # ** THE NW CORNER IS THE ERV RISER CHASE, SO THE KITCHEN COMES IN UNDER IT (2026-11-05). **
    # West under the ceiling to x=5'-6 1/2" (east of DU-ERV-EA's leg, west
    # of W-B-ESS-W), south to y=33'-7", then straight down to 6'-3 5/8" and
    # west at 0.25"/ft — under DU-ERV-EA's north leg (1/4" clear; it dropped from 7'-2 1/2"
    # when EA's fall was reversed, 2026-11-21) and DU-ERV-OA, above the dry-fire lane's 6'-0"
    # and EQ-B-ESS-INV — and down at x=3'-2" through SP-B-SLAB-KITCH, 4" east
    # into the buried main. y=33'-7" is outside the 25"
    # FT-B-N4's 45-degree line (10.8" off its face, 10.3" under its bearing plane); x=3'-2"
    # is 1.3" off the dry-fire lane and SM-B-RADON both. Seal the slab sleeve to the radon layer.
    # ** OVER THE STAIR WELL IT HUGS THE NORTH WALL, EXPOSED. ** At y=35'-3 1/4" it stands
    # 11/16" off the trimmer pack's face (35'-4 7/8", FO-M-STAIR's edge, on W-B-N2's sill) and
    # 5/16" off truss 022's chord, the one lane that clears both, so it holds that line
    # to x=12'-5", clamped to the pack: `mep.run_over_void` counts it. West of W-B-STR it hangs
    # clear of FS-M-MECH's joists.
    PipeRun(uid="S0Y00EZNNG", tag="PR-B-KITCH-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(352), inch(416.99)), pt(inch(352), inch(416.99)),
                  pt(inch(349), inch(416.99)), pt(inch(243.13), inch(416.99)),
                  pt(inch(236.87), inch(423.25)),
                  pt(ft(18), inch(423.25)), pt(ft(17, 9.25), inch(423.25)),
                  pt(inch(149), inch(423.25)), pt(inch(126.5), inch(415)),
                  pt(ft(6), inch(415)), pt(inch(66.5), inch(415)), pt(inch(66.5), inch(403)),
                  pt(inch(66.5), inch(403)), pt(inch(38), inch(403)),
                  pt(inch(38), inch(403)), pt(inch(42), inch(403))),
            diameter=inch(2), material="pvc",
            # Starts 5 1/2" AFF at the local sink waste return and drops through the deck
            # into the truss window.
            #
            # The truss field and the level legs west of the 22 1/2s hold 0.26"/ft;
            # 0.3"/ft for the short buried wye leg. Its -19.25" arrival is
            # 3/32" above the main's -19.34375" centreline at y406.5".
            elevations=(ft(9, 7.875), inch(106.25), inch(105.15), inch(101.37),
                        inch(101.05), inch(100.31), inch(100.2),
                        inch(97.54), inch(93.21),
                        inch(92.03), inch(91.91), inch(91.65), inch(75.6), inch(75.0),
                        inch(-19.0), inch(-19.1)),
            serves=("FX-M-KITCH-SINK",)),
    # BATH2's WC, at its flange on the wet wall (→ SP-M-WC2): x 3'-6", y 21'-0 1/4", the
    # Carlyle's 12" rough-in and 1/2" more off W-M-HS1's finish (clear of the joist), starting at the finished floor.
    PipeRun(uid="CBPD01AAAA", tag="PR-B-WC2-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(42), inch(252.24)), pt(inch(42), inch(252.24)),
                  pt(inch(42), inch(204)), pt(ft(3), ft(16, 6))),
            diameter=inch(3), material="pvc",
            # Straight south from the bowl since 2026-12-21: the 1 1/2" offset only threaded the
            # studs of W-B-CW, gone. One 45° west into the stack is under 707.4's 135°, so
            # it needs no turn cleanout; CO-B-WC2-HEAD stays at its upper terminal.
            # The raised collector shortens the south leg's fall to 2 1/2"; the
            # final 8 1/2" leg still falls 2", keeping the shower branch above it.
            elevations=(ft(9, 2.9375), ft(7, 4.4375), ft(7, 1.9375), ft(6, 11.9375)),
            serves=("FX-M-BATH2-WC",)),
    # ** BATH1's WALL-HUNG WC, ON ITS OWN BRANCH, NOT PR-B-MAIN-DRAIN'S FIRST VERTEX. **
    #   * a wall-hung carrier connects at 3" (Geberit Duofix / TOTO DuoFit both call out
    #     Ø90 mm; Minn. R. 4714.0702 Table 702.1 gives a 1.6 gpf WC a 3" minimum trap at
    #     3.0 DFU), so 3" is the branch — see library/placeables/fixtures.py, which now
    #     carries the port that says so;
    #   * the waste left at (6'-0", 22'-7"), aligned with W-M-BAE's axis, 46" from the
    #     china it is bolted to;
    #   * and it started 3 5/16" BELOW the finished floor, which is a closet-flange invert.
    #     A wall-hung bowl's trap is integral and above the deck: there is no flange, the
    #     stub turns down inside the carrier frame, and the pipe crosses the floor plane —
    #     the bath's finished surface, 110.4630906" basement-relative, the AP's waste port —
    #     on its way into the joist bay.
    #
    # Route is the house's standard two-move branch (cf. PR-B-WC2-DRAIN): drop in W-M-HS1's
    # own bay under the bowl, 6" south to clear the wall's plate line, then 3'-9 5/8" east to
    # the collector. The tie is at y=21'-10", 9" below PR-B-LAV1-DRAIN's at the head and 22"
    # above PR-B-WASH-DRAIN's at y=20'-0" — far enough from both to be separate fittings.
    # Falls 0.375"/ft on the short leg and 0.263"/ft on the long one, arriving 1/2" over the
    # main's interpolated 91.96" invert: a side entry into the 4" barrel's upper half.
    PipeRun(uid="5RGKWZZSY0", tag="PR-B-WC1-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(24.5), ft(22, 4)), pt(inch(24.5), ft(22, 4)),
                  pt(inch(24.5), ft(21, 10)), pt(ft(6), ft(21, 10))),
            diameter=inch(3), material="pvc",
            elevations=(inch(110.4630906), ft(7, 9.625), ft(7, 9.4375), ft(7, 8.4375)),
            serves=("FX-M-BATH1-WC",)),
    # South wet-wall basin: drop below the floor, then north and east to the collector head.
    # Tee/vent stays behind the north-face timber block, not through a fixing target.
    PipeRun(uid="CBPD02AAAA", tag="PR-B-LAV1-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(53.5), inch(268)), pt(inch(53.5), inch(268)),
                  pt(inch(53.5), inch(271)), pt(inch(72), inch(271))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(130.4630906), inch(94.6), inch(94.5), inch(94.0),),
            serves=("FX-M-BATH1-LAV",)),
    # 1 1/2": FX-M-BATH2-TUB is the Kohler K-1130-W1 (plan/fixtures.py), whose spec
    # drawing labels a 1 1/2" bath drain and whose required waste-and-overflow — K-7272
    # Clearflo, PROD-KOHLER-7272 — is a 1 1/2" PVC tee.
    # The trap is 1 1/2"; the run is 2" since 2026-11-10, because past the vent tee it is a
    # branch and UPC Table 703.2 gives 1 1/2" horizontal only 1 DFU (a bathtub is 2).
    # The trap hangs 3" under the subfloor and the arm runs 27 1/2" SE at 1/4"/ft, through
    # FS-M-WEST's partition block at x=6'-8" and joist 13's web, to a sanitary tee under
    # W-M-BA2E2 at (8'-2", 16'-4"), south of the closet's service opening (2026-12-26; 17'-0"
    # before) — PR-M-BATH2-TUB-VENT rises from it. The bay-209 station
    # under the wall is shut by the x=8'-1" partition block's flange. From the tee it drops
    # below the joists, runs 27" west to y=17'-0" (1.5" fall), into the main's upper half.
    PipeRun(uid="CBPD03AAAA", tag="PR-B-TUB2-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(78.49), inch(215.1775)), pt(inch(78.49), inch(215.1775)),
                  pt(inch(98), inch(196)), pt(inch(98), inch(196)),
                  pt(ft(6), inch(204)), pt(ft(6), inch(204))),
            diameter=inch(2), material="pvc",
            elevations=(ft(9, 3.1875), inch(106.4375), inch(105.84), inch(95.4375),
                        inch(93.9375), inch(84.9375)),
            serves=("FX-M-BATH2-TUB",)),
    PipeRun(uid="CBPD04AAAA", tag="PR-B-SH2-DRAIN", system=PipeSystem.DRAIN,
            # Centered on the molded SS-3636 outlet (2026-11-09). FS-M-WEST's uncut joists
            # now flank the drain at y=170"/186". The pipe top is 1/4" below the 3/4"
            # subfloor top (Swan form 200-06-10 p.12); the trap weir stays 3" below datum.
            # Its straight 21.80" arm runs east in the bay to a
            # sanitary tee under W-M-BA2E2 at (8'-2", 15'-0 1/2") (PR-M-BATH2-SH-VENT up),
            # and drops there to the old under-joist leg. The x=96" cleanout station is
            # interpolated on this line so recentering the inlet introduces no extra bend.
            # The vent, cleanout cap, wall drop and under-joist main connection stay put.
            path=(pt(ft(6, 4.615), ft(14, 8.25)), pt(ft(6, 4.615), ft(14, 8.25)),
                  pt(inch(96), inch(180.102525)), pt(inch(98), inch(180.5)), pt(inch(98), inch(180.5)),
                  pt(ft(3), ft(14, 11)), pt(ft(3), ft(16, 6))),
            diameter=inch(2), material="pvc",
            elevations=(inch(109.9375), inch(106.4375), inch(105.984262), inch(105.9375), inch(87.4375),
                        inch(85.9375), inch(85.3875)),
            serves=("FX-M-BATH2-SH",)),
    PipeRun(uid="CBPD05AAAA", tag="PR-B-SINK2-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(ft(1), ft(15, 2.375)), pt(ft(1), ft(15, 2.375)),
                  pt(ft(3), ft(16, 6))),
            diameter=inch(2), material="pvc",
            elevations=(ft(9, 1.4375), inch(94.5375), inch(83.2375)),
            serves=("FX-M-BATH2-SINK",)),
    # The utility tub has its own trap, dry vent and branch to the collector.
    PipeRun(uid="ZK49S63X8X", tag="PR-B-LSINK-DRAIN", system=PipeSystem.DRAIN,
            # 18'-10 5/8", clear of joist-0-014's flange at 18'-9 1/4"; at 18'-9" it took 1.44".
            # The drop moved from x=12'-0" with the tub (2026-11-07); it lands on the old
            # line's grade at x=9'-4", so everything west of it is where it was.
            path=(pt(ft(9, 4), ft(18, 10.625)), pt(ft(9, 4), ft(18, 10.625)),
                  pt(ft(6), ft(18, 10.625))),
            diameter=inch(2), material="pvc",
            elevations=(ft(9, 1.4375), inch(91.25), inch(87.75)),
            serves=("FX-M-LAUNDRY-SINK",)),
    # --- the basement slab-fixture branches ------------------------------------------
    #
    # Every fixture on these runs stands *on* the basement floor, too low to reach the
    # ceiling collector, so each drops through its cast stub and runs under the slab to
    # PR-B-MAIN-DRAIN's under-slab leg on x=3'-6".
    #
    # Inverts are basement-relative. Each falls at least 1/4"/ft (`mep.drain_slope`'s
    # minimum), stays deep enough for `mep.under_slab_burial`'s 1" bedding, and ties into the
    # main between its invert and crown (a wye into the upper half, not a bottom entry).
    #
    # No fixture group is re-listed in PR-B-MAIN-DRAIN's `serves` — the convention is a
    # slab branch carries its own fixtures while the main lists the stacks it collects;
    # `mep.pipe_sizing` rolls every drain's load up through the routed geometry regardless
    # (resolve/mep.py::accumulated_serves).
    #
    # ** NO SLAB BRANCH TURNS MORE THAN 135° ON ITS WAY TO THE SEWER (2026-11-10). ** 707.4
    # sums every horizontal change of direction from a branch's upper terminal to the
    # building drain's end, so a branch that flows due south and then joins a main flowing north
    # owes a cleanout however it gets there. Each branch below stays within 135°:
    # no turn cleanouts, and the upper-terminal ones are in mep_cleanouts.py.
    #
    # ** THE BATH GROUP AND THE SAUNA DRAIN, ONE 3" BRANCH (2026-11-25; mirrored 2026-12-21). **
    # PR-B-SAUNA-DRAIN runs under W-B-SA-N's stud line (y=8'-0 3/4") from its upper terminal east of
    # the WC (x=14'-4"; CO-B-SAUNA-HEAD, a floor cap in the open floor) west to x=3'-6" and
    # north to the stack's base at the same -14 3/4" end invert. 90° only. The floor drain and
    # the shower arrive in line at its head on 2" (4 DFU, each under 707.4's 5 ft); the WC
    # comes south on a short arm and the lav drops in. Each takes a vent tee downstream of its
    # own join before the next fixture joins (individual vents, mep_venting.py: the floor
    # drain is no bathroom-group fixture, so no wet vent).
    PipeRun(uid="CBPD08AAAA", tag="PR-B-SAUNA-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(172), inch(96.75)), pt(inch(42), inch(96.75)),
                  pt(inch(42), inch(204))),
            diameter=inch(3), material="pvc",
            # The grade is authored and the corner's invert follows: 237" at 0.25"/ft. The head's
            # crown is flush with the 2" line's.
            elevations=(inch(-9.75), None, inch(-14.75)),
            slope_in_per_ft=0.25,
            serves=("FX-B-BATH-WC", "FX-B-BATH-SH", "FX-B-BATH-LAV", "FX-B-SAUNA-FD")),
    # ** THE BASEMENT'S BACKWATER VALVE. ** On the last leg, downstream of all five basement
    # fixtures and upstream of the stack, so nothing from the floors above passes it (UPC 710.1).
    # 4", the size this normally open valve is made in: an ECCENTRIC 4x3 bushing in its inlet,
    # inverts flush (a concentric one drops 1/2", and there is no fall to spare), then 4" to
    # the stack's wye (the run is drawn at 3" throughout). The body is 15 1/4" (y=177" to 192 1/4"), centred in a 20" x 12 1/2" x 16"
    # floor box (y=174 5/8" to 194 5/8", clear of SP-B-SLAB-MAIN), lid flush. Its built-in 3/4" fall takes
    # up the 0.43" this branch lands above the stack's invert. Label CO-B-SAUNA-HEAD and
    # CO-B-USINK "backwater valve downstream" (710.1).
    PipeAccessory(uid="0DVMKWD5DW", tag="PA-B-BACKWATER", kind=PipeAccessoryKind.BACKWATER_VALVE,
                  pipe_ref="PR-B-SAUNA-DRAIN", position=pt(inch(42), inch(184.625)),
                  elevation=inch(-12.8), accessible=True, room="RM-B-WORKSHOP",
                  model="4 in. PVC normally open backwater valve, 4x3 eccentric bushing at the inlet with inverts flush, clear gasketed cover, with 20 x 12 1/2 x 16 in. floor access box (Mainline ML-4963P and PE-2013)",
                  serves=("FX-B-BATH-WC", "FX-B-BATH-SH", "FX-B-BATH-LAV", "FX-B-SAUNA-FD",
                          "FX-B-UTIL-SINK")),
    # The WC's closet bend and 3" arm south 15 1/4" to the branch; its vent tee is 2 1/4"
    # downstream (PR-B-BATH-WC-VENT).
    PipeRun(uid="0527BZ0N6K", tag="PR-B-BATH-WC-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(160.5), inch(112)), pt(inch(160.5), inch(112)),
                  pt(inch(160.5), inch(96.75))),
            diameter=inch(3), material="pvc",
            elevations=(ft(0), inch(-9.0), inch(-9.4)),
            serves=("FX-B-BATH-WC",)),
    # The pan's drop and trap, south and on a 45 into PR-B-SAUNA-FD-DROP's 2" line past that
    # drain's own vent; its vent tee is 6" downstream (PR-B-SAUNA-VENT), a 42" arm with the
    # drop against Table 1002.2's 60".
    PipeRun(uid="6H1A2KZMZS", tag="PR-B-BATH-SH-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(194.75), inch(118)), pt(inch(194.75), inch(118)),
                  pt(inch(194.75), inch(107.5)), pt(inch(184), inch(96.75))),
            diameter=inch(2), material="pvc",
            elevations=(ft(0, 2), inch(-8.3), inch(-8.55), inch(-8.9)),
            serves=("FX-B-BATH-SH",)),
    # The lavatory's stub into W-B-SA-N's 121 1/4"-133 1/4" bay, the trap swivelled 0.9" west
    # of the bowl's centre to clear stud-001, a sanitary tee there (PR-B-BATH-LAV-VENT rises
    # off it), and the drop through SP-B-BATH-LAV onto the branch.
    PipeRun(uid="CBPD09AAAA", tag="PR-B-BATH-LAV-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(131.6), inch(100)), pt(inch(131.6), inch(96.75)),
                  pt(inch(131.6), inch(96.75))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(20.12), inch(19.99), inch(-10.59)),
            serves=("FX-B-BATH-LAV",)),
    # The floor drain's own drop through the slab (the body *is* the penetration), 12 3/4"
    # north under the partition, then west under it to the 3" branch's head, taking the shower
    # at x=15'-4"; its vent tee is 6" past the turn (PR-B-SAUNA-FD-VENT). Under 5 ft and
    # serving no sink, it needs no cleanout.
    PipeRun(uid="CBPD10AAAA", tag="PR-B-SAUNA-FD-DROP", system=PipeSystem.DRAIN,
            path=(pt(inch(196), inch(84)), pt(inch(196), inch(84)),
                  pt(inch(196), inch(96.75)), pt(inch(172), inch(96.75))),
            diameter=inch(2), material="pvc",
            # The body sits at the bottom of SL-B-FLOOR's dish (#148), 0.657" low; the run starts at its top face.
            elevations=(inch(-0.65), inch(-8.0), inch(-8.65), inch(-9.25)),
            serves=("FX-B-SAUNA-FD", "FX-B-BATH-SH")),
]

# Second-storey waste stacks, filed on ``main`` (datum 0' = the deck they drop through)
# so the elevations read as heights on the storey the pipe is actually visible from:
# +9'-9" is the second floor's underside, the negative inverts are the basement ceiling.
SECOND_DRAINS = [
    # ** STRAIGHT SOUTH ON x=5'-0", EAST OF THE KITCHEN DRAIN (2026-10-08). ** The old
    # diagonal to a tie at x=3'-0" ran within 1/2" of `PR-B-KITCH-DRAIN`'s x=4'-6" fall line
    # for its last nine feet and crossed it in elevation — a drain-on-drain clash no fitting
    # explains. It now drops on the stack's own line and side-enters the main at x=5'-0",
    # 6" east of the kitchen tie and 12" west of the main's corner. The collector lift
    # reduces the 10'-0" tail's fall to 0.325"/ft.
    # ** IN A 2x6 WET WALL SINCE 2026-11-01. ** W-M-STOS was a 2x4 and this 3.50" barrel cut
    # both its plates. `haus route` found no lane into W-M-HS1 or the chase: west of
    # DU-M-ERV-EXH-TRUNK the LAV has "every lane blocked", east of it the WC has no route.
    # So STOS became a staggered 2x6 (2" into the mud closet) and the stack moved 1/2" north
    # to y=26'-8", inside both STOS's and W-S-BD-N's cavities.
    PipeRun(uid="CMPD07AAAA", tag="PR-M-S-BATH1-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(ft(5), ft(26, 8)), pt(ft(5), ft(26, 8)), pt(ft(5), ft(16, 6))),
            diameter=inch(3), material="pvc",
            # ** THE HEAD IS ABOVE THE SECOND FLOOR NOW, NOT UNDER IT. ** It was 9'-9" —
            # inside the truss depth — for as long as this stack had no branch piping at
            # all. PR-M-S-VANITY-DRAIN is a wall arm in W-S-BD-N's cavity at 10'-2 9/16",
            # and a stack tops out at its highest inlet, so the barrel rises 6" further to
            # 10'-3" and every other branch ties onto the vertical below it.
            elevations=(ft(10, 3), ft(-1.8333), inch(-25.25)),
            serves=("FX-M-BATH1-LAV", "FX-S-BATH1-WC", "FX-S-BATH1-LAV", "FX-S-BATH1-SH",
                    "FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2")),
    # ** THE HEAD IS 1 1/2" LOWER THAN ITS BATH1 TWIN, AND DELIBERATELY. ** The attic bath's
    # branch has to fall 1/4"/ft over the 4.161 ft from its drop inside W-S-DC2 to this head,
    # and its 3" crown has to stay under FS-S-WEST's 10'-0" deck underside. At 9'-9" those two
    # cannot both hold. At 9'-7 1/2" the branch drops to 9'-8 3/4", falls 0.30"/ft, and crowns
    # 1 3/4" clear. Nothing else reads this number and the drop below it is vertical, so the
    # cost of the move is 1 1/2" of stack.
    # ** IN W-M-CLN SINCE 2026-09-23, NOT STANDING IN THE MASTER CLOSET. ** The barrel was at
    # (13'-0", 16'-10.8"), 9.8" off the closet's north wall and through FURN-M-CLOSET-SHELF;
    # RM-M-CLOSET is `closed_to_services`. W-M-CLN is staggered 2x4 on 2x6 plates and
    # non-bearing, so a 3.50" barrel stands mid-bay at x=12'-6" with 1 1/2" to the studs
    # either side and bores both plates. It offsets 1'-4" south inside FS-M-WEST's joist
    # band (one web bore at the y=17'-4" I-joist) onto its old y=16'-8" lane west.
    # ** IT CROSSES THE HALL LOBE IN THE JOIST BAY (2026-12-21). ** 100" AFF, its bottom 1/8"
    # over the ceiling board (parallel to the joists, nothing bored), over W-B-HALL-W's plate,
    # DU-B-ERV-R-GYM and PR-B-SAUNA-VENT, and down to 85 5/8" at x=8'-7 1/2" in the workshop
    # (it dropped at x=10'-2", where that wall stands now); 1/4"/ft from there to the main.
    PipeRun(uid="CMPD08AAAA", tag="PR-M-S-SUITE-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(ft(12, 6), ft(18)), pt(ft(12, 6), ft(18)), pt(ft(12, 6), ft(18)),
                  pt(ft(12, 6), ft(18)), pt(ft(12, 6), ft(16, 8)),
                  pt(ft(12, 6), ft(16, 8)), pt(inch(103.5), ft(16, 8)),
                  pt(inch(103.5), ft(16, 8)), pt(ft(6, 2.4), ft(16, 8.4)),
                  pt(ft(6), ft(16, 6))),
            diameter=inch(3), material="pvc",
            elevations=(ft(9, 7.5), ft(8, 11.875), ft(0), inch(-5), inch(-5.5),
                        inch(-9), inch(-10), inch(-23.852), inch(-24.5036),
                        inch(-25.2956)),
            wall_refs=(None, "W-M-CLN", None, None, None, None, None, None, None),
            serves=("FX-S-SUITEBATH-WC", "FX-S-SUITEBATH-LAV",
                    "FX-S-SUITEBATH-TUBSH")),
]

# --- the second storey's bathroom branches ---------------------------------------------------
#
# ** UNTIL 2026-09-07 THIS STOREY HAD TWO STACKS AND NO BRANCH PIPING AT ALL. ** Six fixtures
# named PR-M-S-BATH1-DRAIN or PR-M-S-SUITE-DRAIN in `serves` and the nearest pipe to any of
# them was 37"-79" away; the suite bath's water closet read as undrained in the 3D view
# because it was. `mep.fixture_drain_reach` is the check that says so out loud.
#
# ** EVERY LEG IS IN FS-S-WEST, AND THAT IS WHY THE WEST HALF IS TRUSSES. ** `params/
# second_deck.py` chose 11 7/8" open-web floor trusses west of x=18' precisely so services
# cross *through* the webs. So a leg running in y (across the trusses) passes freely, and a
# leg running in x has to lie in a bay: chords are 3 1/2" wide on the 16" grid, so the clear
# zone between two lines is 12 1/2" and a 3" pipe on a bay centre has 4 3/4" either side.
# ** The one thing the webs do NOT forgive is depth: ** chord-to-chord is 8 7/8", so a
# crossing leg's OUTSIDE has to stay inside 109 5/8"..118 1/2" absolute. That single number
# sets every starting invert below. A leg riding a bay may use the full 108 1/8"..120".
#
# ** BOTH STACK HEADS MOVED, AND FOR OPPOSITE REASONS. ** PR-M-S-BATH1-DRAIN's head went UP
# to 10'-3", into W-S-BD-N's cavity, because the vanity alcove's arm is a wall arm above the
# floor and a stack has to top out at its highest inlet. PR-M-S-SUITE-DRAIN's stayed at
# 9'-7 1/2" (it took its 1 1/2" drop on 2026-09-07 with PR-A-STUBATH-DRAIN's dog-leg fix) and
# the attic branch now lands 2 1/2" above the collector rather than on top of it, so the
# two are separate inlets on one vertical instead of a double fitting at a point.
#
# ** FILED ON ``main``, like SECOND_DRAINS and STUDIO_DRAINS, ** so every elevation here is
# project-absolute: 10'-0 3/4" is the second storey's finished floor, 10'-0" its deck, and
# 9'-0 1/8" the underside of the trusses.
SECOND_BRANCH_DRAINS = [
    # ** THE HALL BATH'S 3" COLLECTOR. THE CLOSET BEND IS OFFSET AND THAT IS NOT A ROUNDING. **
    # FX-S-BATH1-WC is centred under WIN-S-BATH-W at y=376" (2026-10-02). Its 3.5" pipe
    # envelope clears both faces of the 369.75"..382.25" bay by 4 1/2". The closet bend
    # shifts south to y=372.32", then crosses the 368" and 352" trusses to the existing
    # y=344" vertical drop. The bend's 116.75" invert keeps the pipe crown below the new
    # 368" crossing's 118.5" web ceiling; the next leg falls 3/4" in 28.32" (0.318"/ft),
    # holding UPC 708.0's 1/4"/ft minimum. The closet-ceiling drop and stack inlet stay put.
    # Since the bowl moved to the wall (2026-10-31) the flange is at x=18 1/2" and the bend
    # also offsets 1 3/4" east: the x=1'-6 1/2" leg would sit on the 1'-5 1/2" truss web.
    # ** SINCE 2026-09-24 THE VERTICAL DROP LANDS IN RM-M-MUD-CLOSET. **
    # It used to run east on the 30'-0" bay to x=5'-0", and that line crossed the lane of
    # DU-M-ERV-EXH-TRUNK and DU-M-ERV-R-STUDY: 3 1/2" of drain and an 8" trunk do not share an
    # 8 7/8" web window, and the WC is west of the trunk while the stack is east of it, so no
    # duct move could answer it. Now: south 1'-4" in the x=1'-10" opening, down through its own
    # hole (FO-S-BATH1-WC-DRAIN) into the closet ceiling — STORAGE, where exposed pipe is by
    # design — and east at 8'-4" onto the stack's side. Dropping early only gains head.
    PipeRun(uid="K28BQ29KCW", tag="PR-M-S-BATH1-WC-DRAIN", system=PipeSystem.DRAIN,
            # ** THE ARM RUNS TO THE WALL AND TEES THERE (2026-11-05). ** It continues south on
            # x=1'-8.3" to W-S-BD-N's plumbing cavity (y=26'-8.5"), 56" of developed arm (72"
            # limit), and ends in a sanitary tee: PR-S-BATH1-WC-VENT rises plumb in that cavity
            # from it (905.2/905.3). The drain drops through the truss zone and the plates of
            # nonbearing W-M-STOS below it (no stud bored), leaves 5 3/4" north, clear of those
            # plates, at 8'-7" under the deck, runs east in the mud closet's ceiling at 0.25"/ft
            # and drops onto the stack.
            # The south leg crosses the clipped trusses at x=15.3" (TrimJoist pocket D1) and
            # jogs back to the drop's hole (20.278") in the bay; it falls 0.25"/ft throughout.
            path=(pt(inch(18.5), inch(376)), pt(inch(20.278), inch(372.32)),
                  pt(inch(20.278), inch(344)), pt(inch(15.3), inch(344)),
                  pt(inch(15.3), inch(320.5)), pt(inch(20.278), inch(320.5)),
                  pt(inch(20.278), inch(320.5)), pt(inch(20.278), inch(326.25)),
                  pt(ft(5), inch(326.25)), pt(ft(5), inch(326.25)), pt(ft(5), ft(26, 8))),
            diameter=inch(3), material="pvc",
            elevations=(ft(10, 0.75), inch(116.75), inch(116), inch(115.89), inch(115.38),
                        inch(115.27), inch(103.3), inch(103.1), inch(102.27), inch(98.97),
                        inch(98.83)),
            serves=("FX-S-BATH1-WC",)),
    # The tub-shower's 1 1/2" waste: 3 3/4" down to the weir (117", 3" under the deck), a
    # 10 1/2" arm west in the 400"..412.9" truss bay to a sanitary tee at x=38", inside
    # W-S-CH-W's cavity (moved 4 1/2" east 2026-11-08 for exactly this) and 1 1/2" east of
    # FO-S-ERV-CHASE's LVL header, which nothing bores now. Straight down through
    # FO-S-BATH1-TUB-DRAIN into RM-M-MECH's ceiling, south under it (boxed across the foyer by
    # SF-M-MUD-DRAIN) and the mud closet's, east
    # to x=5'-0" and onto the water closet's last drop at (5'-0", 27'-1 1/2"), a side entry.
    # The tee is the TOP of the drop, so PR-S-BATH1-SH-VENT rises plumb from it (UPC 905.2,
    # MN 905.3), 0.25" under the weir (905.5). 2" past a 1 1/2" trap, for Table 703.2
    # (cf. PR-B-TUB2-DRAIN).
    PipeRun(uid="0W45BR6619", tag="PR-M-S-BATH1-TUB-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(48.5), inch(409.5)), pt(inch(48.5), inch(409.5)),
                  pt(inch(38), inch(409.5)), pt(inch(38), inch(409.5)),
                  pt(inch(38), inch(330)), pt(ft(5), inch(330)), pt(ft(5), inch(325.5))),
            diameter=inch(2), material="pvc",
            elevations=(ft(10, 0.75), inch(117.0), inch(116.75), inch(103.4),
                        inch(101.2), inch(100.7), inch(100.5)),
            serves=("FX-S-BATH1-SH",)),
    # The 36" vanity keeps its 1 1/2" drop at y=372", in the 369.75"..382.25" truss
    # bay. The basin moved to y=374.5"; a 2.5" connection within the sink base reaches
    # this existing drop and PR-S-BATH1-VENT's takeoff without moving either floor hole.
    # West in the drop's bay to x=7'-2 3/4", then south through TrimJoist pocket D6 of the
    # clipped trusses, and west in the 26'-2" bay south of the two supply risers.
    PipeRun(uid="E9TA1G01B8", tag="PR-M-S-BATH1-LAV-DRAIN", system=PipeSystem.DRAIN,
            # 2026-11-08: drops at x=118 1/2" and runs west in the 368"..384" bay under
            # DU-M-ERV-R-STUDY and -BED and over CD-M-DATA-KITCH, then south through R1 at x=64 3/4"
            # beside the ERV neck, to the stack north of PR-B-CW-SBATH's riser
            # along y=314" to the stack, under every ERV radial (the x=86 3/4" leg and the
            # y=372" arm sat in BED's and STUDY's lanes).
            path=(pt(inch(116.745), inch(374.5)), pt(inch(120), inch(374.5)), pt(inch(120), inch(372)), pt(inch(118.5), inch(372)), pt(inch(118.5), inch(372)), pt(inch(64.75), inch(372)), pt(inch(64.75), inch(320.5)), pt(inch(60), inch(320.5)),),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(141.5), inch(141.43), inch(141.375), inch(141.33), inch(113.225), inch(112.09), inch(111.0), inch(110.9),),
            # No `wall_ref`: only the first vertex is in W-S-BA-E1B, and the drop leaves
            # the wall's own z band the moment it passes the deck at 10'-0". `wall_ref`
            # claims EVERY segment is in that wall, which this run cannot honestly say.
            serves=("FX-S-BATH1-LAV",)),
    # ** THE DOUBLE VANITY'S ARM NEVER LEAVES THE WALL. ** W-S-BD-N is
    # INT_2X6_STAGGERED_PLUMBING and both bowls sit on it, so the arm runs east inside it
    # at 2 3/4" above the finished floor and lands on the stack head at 10'-2 9/16" (the
    # stack tops out at this, its highest inlet). LAV1's 1 1/2" leg carries 1 DFU past
    # stud-006 (x=56") to LAV2's inlet at x=58 1/4"; from there both bowls' 2 DFU ride 2"
    # (UPC Table 703.2: 1 1/2" is 1 DFU), 2026-11-10. A 2" bore in a 2x4 breaks R602.6's 60%
    # (2.10"), so LAV2's arm runs east in its cabinet to enter the wall past that stud.
    PipeRun(uid="67KKJ3MBFA", tag="PR-M-S-VANITY-LAV1-DRAIN", system=PipeSystem.DRAIN,
            # y=26'-6 1/2" is the south stud row's centre: three bores with 0.8" of stud each side, and a
            # 0.7" notch in the two north studs (1.4" allowed, nonbearing).
            path=(pt(inch(22.375), inch(318.5)), pt(inch(58.25), inch(318.5)),),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(141.2), inch(140.45),),
            serves=("FX-S-VANITY-LAV1",), wall_ref="W-S-BD-N"),
    PipeRun(uid="WJ1ZY1QTET", tag="PR-M-S-VANITY-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(58.25), inch(318.5)), pt(inch(60), inch(320)), pt(inch(60), inch(320)),),
            diameter=inch(2), material="pvc",
            elevations=(inch(140.45), inch(140.38), inch(122.5625),),
            serves=("FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2"), wall_ref="W-S-BD-N"),
    # ** THE SUITE BATH: THREE INDIVIDUALLY VENTED ARMS (2026-11-05). ** A 908.2 wet vent
    # was tried and does not fit: the lav's 2" wet vent must lie flatter than 45 deg (25" of
    # drop wants 25" of plan) and every lane from the lav to the tub crosses CD-M-DATA-KITCH
    # (x=15'-9", 115.5") under the 118.5" box rail at x=14'-9" and PR-A-HW-STUBATH at
    # x=14'-0 3/4"; the margins left were 0.1". Each fixture has its own vent in W-S-SN3.
    #
    # The 3" collector (2026-12-26). Flange at (164 1/4", 251.906") in the 241.75..254.25 bay;
    # west over DU-M-ERV-R-STUDY's low leg, north through the 256" truss under W-S-SN3, west
    # past PR-S-SUITEBATH-WC-VENT, then south at x=12'-0" across three trusses to the stack at
    # 9'-3". The tub wyes in at y=262 1/4", PR-A-STUBATH-DRAIN at 19'-7", the lav at 19'-0".
    PipeRun(uid="885X4850FE", tag="PR-M-S-SUITE-WC-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(164.25), inch(251.906)), pt(inch(164.25), inch(251.906)), pt(inch(155.75), inch(251.906)),
                  pt(inch(155.75), inch(266.25)), pt(inch(144), inch(266.25)), pt(inch(144), inch(246)),
                  pt(inch(144), inch(216)), pt(inch(150), inch(216))),
            diameter=inch(3), material="pvc",
            elevations=(inch(120.75), inch(115.7), inch(115.5), inch(115.15), inch(114.85), inch(114.4),
                        inch(112.6), inch(111)),
            serves=("FX-S-SUITEBATH-WC",)),
    # The 60" vanity on W-S-C2C (2026-12-26): a 3" arm into C2C to PR-S-SUITEBATH-LAV-VENT's
    # tee, down the cavity on a 2 1/2" offset to y=232", the gap between the squash blocks
    # (y 229.8..234.2), and through the plate into the 225.75..238.25 truss bay. Two runs, so the
    # drop reads as the trap's (`fixture_trim`): PR-M-S-SUITE-LAV-BRANCH carries on west on
    # y=19'-0", over the suite risers, onto the WC collector's x=12'-0" leg.
    PipeRun(uid="CHAPCM68N9", tag="PR-M-S-SUITE-LAV-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(212.75), inch(234.5)), pt(inch(215.75), inch(234.5)), pt(inch(215.75), inch(234.5)),
                  pt(inch(215.75), inch(232)), pt(inch(215.75), inch(232))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(141.5), inch(141.4375), inch(137), inch(134.5), inch(117.6)),
            serves=("FX-S-SUITEBATH-LAV",)),
    PipeRun(uid="W26S8YE3RR", tag="PR-M-S-SUITE-LAV-BRANCH", system=PipeSystem.DRAIN,
            path=(pt(inch(215.75), inch(232)), pt(inch(212), inch(232)), pt(inch(208), inch(228)),
                  pt(inch(144), inch(228))),
            diameter=inch(1.5), material="pvc",
            elevations=(inch(117.6), inch(117.45), inch(117.25), inch(114.4)),
            serves=("FX-S-SUITEBATH-LAV",)),
    # The tub-shower (2026-12-26), from the right-drain w-and-o at (133 1/2", 245 1/8") in the
    # 241.75"..254.25" truss bay: the arm runs north through the y=256" truss under W-S-SN3,
    # where PR-S-SUITEBATH-TUB-VENT takes off, and wyes into the WC collector's south leg.
    # 1/4"/ft or more on every leg. 2" (3 DFU, UPC Table 703.2).
    PipeRun(uid="WVNA8G8ZHX", tag="PR-M-S-SUITE-TUB-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(133.5), inch(245.125)), pt(inch(133.5), inch(245.125)), pt(inch(134.81), inch(246.435)),
                  pt(inch(134.81), inch(266.25)), pt(inch(140), inch(266.25)), pt(inch(144), inch(262.25))),
            diameter=inch(2), material="pvc",
            elevations=(inch(120.75), inch(116.9375), inch(116.89), inch(116.45), inch(116.3), inch(114.8)),
            serves=("FX-S-SUITEBATH-TUBSH",)),
]


# Heat-pump condensate (plans/TODO.md §condensate): a collected 3/4" air-gap line, falling
# continuously to a receptor, never tied into the sanitary system. PR-M-COND-HEADS drops
# the two main-storey wall heads (master bed + living room, south centre line) through
# the floor to PR-B-COND. The two north units are in plan/mep_condensate.py, and so is
# EQ-B-HP2-GYM's gravity line (PR-B-COND-HP2-GYM, in the sauna's walls onto PR-B-COND's
# drop at x=13'-6": its drain sits below this service void, 2026-11-14).
#
# ** IT NO LONGER CUTS THE GYM DIAGONALLY (2026-09-09). ** The old leg ran from the drop at
# (17'-6", 1'-0") north-east to a collector at (27'-0", 9'-0"), which put 11'-5" of it in
# RM-B-GYM's air 8" under the finished ceiling — `mep.run_in_finished_volume`. The drop is
# already inside RM-B-SAUNA, whose ceiling is 14" lower than the rest of the basement's, so
# everything above -2'-2 5/8" there is in a service void nobody sees. The run now stays in
# it: straight north on x=17'-6" into W-B-SA-N, tying onto PR-B-COND's y=8'-1 1/2" leg there
# (2026-11-25). 2" clear of PR-B-CW-SAUNA (x=17'-4") and 3" from PR-B-SAUNA-VENT
# (x=17'-3"), and it crosses nothing else — DU-B-ERV-R-GYM is at y=10'-6 5/8", north of the tie.
CONDENSATE_MAIN = [
    PipeRun(uid="CMPC02AAAA", tag="PR-M-COND-HEADS", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(ft(17, 6), ft(1)), pt(ft(17, 6), ft(1)), pt(ft(17, 6), inch(97.5))),
            diameter=inch(0.75), material="pvc",
            # 0.3"/ft over the 7'-1 1/2" north leg, landing in W-B-SA-N on PR-B-COND's y=97.5"
            # leg at its interpolated 85.37" AFF (2026-11-25).
            elevations=(ft(2, 6), inch(-21.92), inch(-24.06))),
]

# Terminates over FX-B-SAUNA-FD, owner's call — a condensate air gap wants a trapped
# receptor that sees water in normal use, which a shower floor drain is and a finished
# lavatory is not.
#
# Route: west through the existing ceiling crossing, then north within the service void.
# Both drops descend inside the north-wall cavity; their low legs clear the removable
# foot deck. Both outlets are 9" AFF over the floor grate. Horizontal legs fall 0.3"/ft.
# --- the ERV's condensate ---------------------------------------------------------------
#
# A cold-climate ERV core makes water, on the order of a gallon or two a day at this flow
# against -15 F outdoor air. `pan_drain_ref` on EQ-B-ERV names this run.
#
# ** GRAVITY TO A RECEPTOR, NOT THE SUMP (owner, 2026-10-17). ** No pump. Since the move to the
# sink (2026-11-21, notes/erv_static_budget.md §10.31) it is a short wall run: off the pan
# (38 1/2", 1 1/2" under the case bottom; front centre, now its east side) east under the case
# between the trapeze struts, south down W-B-STR3B's face and over FX-B-UTIL-SINK's bowl,
# every leg >= 1/4"/ft, ending 2 1/2" over the 34" rim: UPC 801.3 / Minn. R. 4714 want an air
# gap of twice the pipe diameter and >= 1". The sink's own trap seals it, so the line takes
# none. PR-B-ERV-EA-DRAIN (below) empties DU-ERV-EA's drain tee the same way.
ERV_CONDENSATE = [
    PipeRun(uid="3XVTM6HD5T", tag="PR-B-ERV-COND", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(99.375), inch(301.1625)), pt(inch(113.6), inch(301.1625)),
                  pt(inch(113.6), inch(242)), pt(inch(110), inch(242))),
            diameter=inch(0.75), material="pvc",
            elevations=(inch(38.5), inch(38.15), inch(36.6), inch(36.5))),
    # DU-ERV-EA's drain tee (2026-11-21): the riser's condensate and any rain past the hood
    # run back down the reversed leg to the tee by the machine. 3/4" PVC with a P-trap at the
    # tee (the leg is downstream of the fan, under positive pressure), east at 75" (over
    # D-B-CLOSET's head), south past the jamb, down W-B-STR3B's face and south to its own air
    # gap over the sink, 5 1/2" over the rim.
    PipeRun(uid="D5MADB7T2B", tag="PR-B-ERV-EA-DRAIN", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(96.625), inch(315.5)), pt(inch(115), inch(315.5)),
                  pt(inch(115), inch(310)), pt(inch(115), inch(310)),
                  pt(inch(115), inch(243)), pt(inch(112.5), inch(243))),
            diameter=inch(0.75), material="pvc",
            elevations=(inch(75), inch(74.6), inch(74.45), inch(41), inch(39.6), inch(39.5))),
    # EQ-B-WH's primary condensate (3/4" NPT, 59" AFF, Rheem sheet C), 2026-12-21: the port
    # faces W-B-STR2, so an elbow, west along y=20'-0 1/2" through the wall into the workshop,
    # down that wall, then west again over the bowl (2026-12-27; the old drop at x=115.6 was over
    # the faucet deck) to a 6" air gap over FX-B-UTIL-SINK's 34" rim. >= 1/4"/ft. Never into the
    # tank's own pan; no trap to a non-sewer receptor (Rheem). It crosses no doorway or swing.
    PipeRun(uid="V5TVMM2BN9", tag="PR-B-WH-COND", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(130.419), inch(240.525)), pt(inch(115.6), inch(240.525)),
                  pt(inch(115.6), inch(240.525)), pt(inch(109.5), inch(240.525)),
                  pt(inch(109.5), inch(240.525))),
            diameter=inch(0.75), material="pvc",
            elevations=(inch(59), inch(58.55), inch(44), inch(43.8), inch(40))),
]

# ** THE COLLECTOR MOVED ONTO THE SERVICE BAND, AND THE HEAD CAME UP 2 5/8" (2026-09-09). **
# The trunk used to run west on y=9'-0" straight out of the gym at -1'-8 3/4", which is
# 10.6" under that room's finished ceiling for 8'-8" — `mep.run_in_finished_volume`, and not
# fixable by elevation: the deck soffit is the ceiling here, so the whole usable band is
# 1 5/8" deep and 0.3"/ft eats it in five feet.
#
# So the gym leg moved north onto y=10'-11", beside DU-B-ERV-R-GYM's y=10'-6 5/8" lane —
# one service band rather than two, 2 1/2" of clear y between the pipe's surface and the
# duct's, which is all a 3/4" line beside a 3" duct needs.
#
# It leaves that band the only way that stays hidden: SOUTH INSIDE W-B-CS3 AND W-B-CS on
# x=18'-0", dead centre of both stud cores (13'-4"..15'-2 3/4"), which are continuous
# across y=10'-0". At y=9'-0" it is back in RM-B-SAUNA's service void and runs west to the
# drop exactly as before. Head at 7'-8" rather than 7'-5 3/8", which is what keeps the
# pipe's bottom at 89" over the whole gym leg.
#
# ** SF-B-GYM BOXED THE PAIR AND IS RETIRED (2026-09-13). ** RM-B-GYM now declares its
# ceiling open (plan/storeys/basement.py), so this leg and the duct beside it are the room's
# design rather than a finding, and both are graded against the 6'-8" headroom line instead:
# 89" and 88 1/2", 9" and 8 1/2" clear. NOTHING ON THIS RUN MOVES FOR THAT. The 2 5/8" the
# head came up was argued off the deck soffit's own 1 5/8" usable band, not off the box.
CONDENSATE = [
    PipeRun(uid="CBPC01AAAA", tag="PR-B-COND", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(ft(27), ft(10, 11)), pt(ft(18), ft(10, 11)), pt(ft(18), inch(97.5)),
                  pt(ft(18), inch(97.5)), pt(inch(208), inch(97.5)),
                  pt(inch(208), inch(97.5)), pt(inch(196), inch(84))),
            diameter=inch(0.75), material="pvc",
            # 0.26"/ft over the gym leg and down W-B-CS3; under W-B-SA-N's plates (87") before
            # it turns west, then the drop and a 9" air gap over the drain.
            elevations=(ft(7, 8), None, inch(88.9), inch(85.5), inch(85.33),
                        inch(9.58125), ft(0, 9)),
            slope_in_per_ft=0.26),
]

# --- TPR relief discharge (UPC 608.5) ------------------------------------------------
#
# The pipe that stops the tank exploding — `code.MN_4714_0608_water_heater_relief` grades
# EQ-B-WH's `relief_discharge_ref`.
#
# ** INTO THE WORKSHOP'S UTILITY SINK (owner, 2026-12-27). ** Rheem's manual wants it run "directly
# to a suitable open drain" and away from people; it ended 6" over the hall slab, which Minnesota
# also allows. 3/4" full-size copper, no valve, trap or rise (608.5): from the type's `relief`
# port (front-left, ~46" up, SCALED) a stub to a stock 45, west on y=19'-7" through W-B-STR2's
# clear y=232"-248" bay, over the 43" faucet, then down to 2 1/2" over FX-B-UTIL-SINK's 34" rim.
# Never into the condensate line. Whether the inspector takes the sink is an open question
# (notes/construction_holds.md); the fallback is the old ending.
# `test_water_heater_connections` grades both ends.
TPR_DISCHARGE = [
    PipeRun(uid="CBPT01AAAA", tag="PR-B-WH-TPR", system=PipeSystem.DRAIN, sanitary=False,
            path=(pt(inch(129.499), inch(236.495)), pt(inch(128.004), inch(235)),
                  pt(inch(108.5), inch(235)), pt(inch(108.5), inch(235))),
            diameter=inch(0.75), material="copper",
            elevations=(inch(46), inch(45.93), inch(45.4), inch(36.5))),
]

# --- Radon sump + shared radon/plumbing vent riser ---------------------------------
# A sealed radon sump in RM-B-WORKSHOP. ** IN THE NW CORNER, at (2'-2 1/2",
# 33'-9 1/2") since 2026-11-05, ** 1/2" off the 25" FT-B-W1's inner edge (17.03") and
# FT-B-N4's south edge (414.97"), outside both pours; it moved 5 1/2" each way with them, and
# the main jogs east to make the room. It left on 2026-09-23 because `mep.pit_footing_clearance`
# read UPC 314.1's 45° trench line onto the pit; a lined pit is not a trench alongside a
# footing, so that check now fails only a pit that cuts footing concrete. The pit is a round
# hole in SL-B-FLOOR, and the W1/N4 tile runs into it. Both lines rise out of its lid, so
# neither crosses the slab: the 3" radon leg (PR-B-RADON-LEG) to the riser's foot, and the
# pump discharge (below) north through W-B-N4 above grade. The riser (VR-M-RADON,
# mep_venting.py) stands in the plumbing vent's chase and leaves at the northwest corner.
RADON_SUMP = [
    Sump(uid="CMSP01AAAA", tag="SM-B-RADON", position=pt(inch(26.5), inch(405.5)),
         diameter=inch(18), depth=inch(24), host_ref="SL-B-FLOOR",
         sealed_cover=True, radon_vent=True, vent_ref="VR-M-RADON",
         # CKT-SUMP was already on the panel schedule but the pit only implied a pump;
         # declaring it here puts an IfcPump/SUMPPUMP in the export and gives the
         # discharge something to check against.
         # ** IT PUMPS INTO THE WEST LEADER'S EXTENSION (2026-09-22). ** "daylight" had no
         # pipe behind it. PR-B-SUMP-DISCH (below) wyes into TR-RF-LEADER-W's extension
         # riser, so pumped water shares the buried line to RG-W-BASIN. That line is 6-10"
         # down and freezes; the ice guard spills at the foundation foot when it does.
         # Basis of design Zoeller M53 (Ferguson 53-0029): 0.3 hp, 9.7 A running, 25.9 A
         # starting — what CKT-SUMP's load_va and start_va read (plan/circuits.py).
         pump=SumpPump(model="Zoeller M53, 0.3 hp cast-iron submersible", horsepower=0.3,
                       discharge="TR-RF-LEADER-W", circuit_ref="CKT-SUMP",
                       discharge_line_ref="PR-B-SUMP-DISCH", check_valve=True,
                       freeze_relief=True),
         # ** WHAT FEEDS IT, NAMED FROM THE PIT'S SIDE (2026-09-14). ** Nineteen perimeter
         # rings and the court's overflow leg all named this pit and nothing on the pit
         # named them back, so there was no way to tell an authored connection from an
         # aspiration — and the pit's capacity was being reasoned about with no list of what
         # arrives in it. `Drywell.inlet_refs` has always carried the mirror of this;
         # `Sump` did not.
         #
         # The perimeter rings are ONE connected body of washed stone, and the pit sits in
         # it at the corner: FB-B-W1 and FB-B-N4's tile run into its wall.
         inlet_refs=("FB-B-S1W", "FB-B-S4E", "FB-B-E1", "FB-B-E2",
                     "FB-B-N1", "FB-B-N2", "FB-B-N3", "FB-B-N4",
                     "FB-B-W1", "FB-B-W2",
                     "FB-B-CS", "FB-B-CS2", "FB-B-CN", "FB-B-CN2",
                     "FB-B-STR", "FB-B-STR3", "FB-B-STR3B",
                     "FD-SG-OVERFLOW", "FD-B-CS-LINK"),
         # The level water ARRIVES at, which is not the pit floor (-11'-4 15/16") and not
         # the slab. The perimeter beds bottom at -10'-6 7/16" and the derived tile floats
         # 2" of bedding above that, so -10'-4 7/16" is the invert every ring
         # presents. A literal because this file is `# haus: editable` and may hold only
         # literals; the derivation is here so the next reader can re-shoot it.
         inlet_invert=inch(-124.4375),
         # ** THE BRIDGE (owner decision 6, 2026-09-14): the pit and the court share overflow. **
         # This pit is a SEALED RADON sump with a 1/3 hp pump on the backup panel, and it is
         # the storm collector for the whole house perimeter. When the pump stops or is
         # outrun, the water goes to the court's soakaway course, downhill with no pump.
         #
         # ** IT GOES BACK THROUGH THE HOUSE TILE, AT THIS PIT'S INLET INVERT (2026-09-23). **
         # This said "one tie at -10'-7 7/16", 4" below the inlet, so the pit relieves before it
         # backs up into the footing tile". No pipe leaves the pit at that level: the path is
         # the house beds' own tile and stone to FB-B-S1's stone, then FD-SG-OVERFLOW on the
         # court's west heel into FB-SG-W1: stone to stone, accepted (owner, 2026-12-27). So it
         # relieves at -10'-4 7/16" and the house tile IS the path. The court relieves back the same way. A dedicated pit-to-court pipe would make
         # it one invert (plans/TODO.md).
         overflow_ref="FB-SG-W1",
         overflow_invert=inch(-124.4375)),
    # The pit to the riser: solid 3" PVC up out of the lid at (1'-2", 34'-3"), 3 7/16" over the
    # slab, north on x=1'-2" and west onto the radon riser's foot at (10", 34'-11.1") — a
    # soil-gas pipe on its own riser, never the plumbing vent beside it. It falls 1/4" back
    # to the pit so condensate drains there.
    PipeRun(uid="90RG08DW5Y", tag="PR-B-RADON-LEG", system=PipeSystem.RADON,
            path=(pt(inch(21), inch(410)), pt(inch(21), inch(410)), pt(inch(21), inch(419.1)),
                  pt(inch(11.4), inch(419.1))),
            diameter=inch(3), material="pvc",
            elevations=(inch(-4), inch(3.1875), inch(3.3125), inch(3.4375))),
]

# --- the court-face beds' leads (C3-E10; pit retired 2026-11-02) ---------------------------
# FB-B-S1..S4 are 34" of #57 NFS stone, floor -151 7/16" (params/foundations.py `_DEEP_STONE`):
# their frost protection, which only counts drained. That is under SM-B-RADON's floor but
# 12" over the court soakaway course (FB-SG-W2/E2, -163 7/16" to -175 7/16"), so each half
# drains downhill with nothing to fail. The house stone stops 2.68" short of FB-SG-W1/E1, so
# a lead carries it: from inside FB-B-S2/S3 at the tile line, south through W1/E1's stone,
# 6" into W2/E2 (W2 spans y -132".."-270"). x = W1 axis + 2'-0" (FD-SG-OVERFLOW's mirror,
# 4' apart); east mirrors about x = 18'. The trench floor is the S bed's own, -151 7/16", so
# the tiles meet at -149 7/16"; 2" of fall over ~11.5' to -153 7/16", inside W1/W2's drained band. 4" perforated, no sock: it
# lies in open-graded stone.
S_BED_LEADS = [
    FrenchDrain(uid="863GX9DGNX", tag="FD-B-S-LEAD-W",
                path=(pt(inch(132), inch(0)), pt(inch(132), inch(-138))),
                invert=inch(-151.4375), end_invert=inch(-153.4375),
                trench_width=inch(6), trench_depth=inch(8),
                tile=DrainTile(diameter=inch(4), sock=False, discharge="FB-SG-W2"),
                discharge_ref="FB-SG-W2"),
    FrenchDrain(uid="ZMPTPHATRC", tag="FD-B-S-LEAD-E",
                path=(pt(inch(300), inch(0)), pt(inch(300), inch(-138))),
                invert=inch(-151.4375), end_invert=inch(-153.4375),
                trench_width=inch(6), trench_depth=inch(8),
                tile=DrainTile(diameter=inch(4), sock=False, discharge="FB-SG-E2"),
                discharge_ref="FB-SG-E2"),
    # FT-B-CS and FT-B-CS2 stop 20" apart, leaving 10" between their beds' tile rings: one level
    # stub on the west leg joins FB-B-CS to the ring that reaches SM-B-RADON.
    FrenchDrain(uid="Y7PFCY1CH9", tag="FD-B-CS-LINK",
                path=(pt(inch(200.5), inch(174)), pt(inch(200.5), inch(188))),
                invert=inch(-126.4375),
                trench_width=inch(6), trench_depth=inch(7),
                tile=DrainTile(diameter=inch(4), sock=True, discharge="SM-B-RADON"),
                discharge_ref="SM-B-RADON"),
]

# --- the sump's pumped discharge (2026-09-22; re-routed 2026-11-05) ----------------------
# 1 1/2" PVC Sch 40 up out of the pit's lid, north through W-B-N4 in SP-B-N4-SUMP (the one
# concrete it crosses), and out to a wye on TR-RF-LEADER-W-EXT-RISER (-40" to +12").
# Elevations are basement-relative (datum -109 7/16"). Check valve and ice guard are on the
# pump (SM-B-RADON). Above the lid, a union then a ball valve: close, undo, lift the pump.
# Left bare (owner, 2026-12-26): outside it runs ~5' about 14" over grade and only falls to the
# leader riser, so it drains after each cycle; the pump's ice relief covers a frozen buried line.
SUMP_DISCHARGE = [
    PipeRun(uid="23NF4WJS89", tag="PR-B-SUMP-DISCH", system=PipeSystem.SUMP_DISCHARGE,
            # ** IT LEAVES NORTH THROUGH W-B-N4, ABOVE GRADE (2026-11-05). ** The pit moved with
            # the 25" strips and the riser with it: x=2'-8 5/16", between DU-ERV-EA's riser
            # (x <= 30.6") and DU-ERV-OA's (x >= 34"), rising to 7'-6" AFF — over EA's leg and
            # under FO-M-ERV-OA's joist line, so it never spans the opening. Through
            # SP-B-N4-SUMP 1'-2" above grade, west along the foundation's foam face, and into
            # the leader extension riser from the north.
            path=(pt(inch(32.3), inch(410)), pt(inch(32.3), inch(410)),
                  pt(inch(32.3), inch(437.5)), pt(inch(-10.5), inch(437.5)),
                  pt(inch(-10.5), inch(424.2))),
            diameter=inch(1.5), material="pvc",
            # From the pump in the pit; 1/4"/ft after the rise, nothing climbs again.
            elevations=(inch(-18), inch(90.0), inch(89.43), inch(88.54), inch(88.26))),
    PipeAccessory(uid="ZWNZH0BNNQ", tag="PA-B-SUMP-UNION", kind=PipeAccessoryKind.UNION,
                  pipe_ref="PR-B-SUMP-DISCH", position=pt(inch(32.3), inch(410)),
                  elevation=inch(12), accessible=True, room="RM-B-WORKSHOP",
                  model="1 1/2 in. PVC Sch 40 union"),
    PipeAccessory(uid="9R378SM71X", tag="PA-B-SUMP-VALVE", kind=PipeAccessoryKind.SHUTOFF,
                  pipe_ref="PR-B-SUMP-DISCH", position=pt(inch(32.3), inch(410)),
                  elevation=inch(20), accessible=True, room="RM-B-WORKSHOP",
                  model="1 1/2 in. PVC ball valve"),
]

# --- the guest studio ---------------------------------------------------------------------
# ** THIS RUN IS WHY THE BATHROOM IS WHERE IT IS, NOT THE OTHER WAY ROUND. ** The attic bath was
# sited on the x=9'-7 1/2" line precisely so its stack could drop inside W-S-DC2 — the suite
# bath's own INT_2X6_STAGGERED_PLUMBING wet wall, 5 1/2" of continuous cavity with NO STUD TO
# BORE — and land on PR-M-S-SUITE-DRAIN's existing head at (13'-0", 16'-10.8"). Nothing new is
# cut through a finished storey and no new riser is bought.
#
# The route, and every leg of it is chosen: WC flange -> down into the FS-ATTIC bay -> west
# along y=20'-8" (248" = 8 + 15 x 16, a BAY CENTRE, so it runs between joists rather than
# through them) -> down 10'-0" inside W-S-DC2 -> east in the FS-S-WEST truss field to the stack
# head. The truss leg passes freely: open-web chord-to-chord is 8 7/8".
#
# ** DO NOT HAND-EDIT PR-M-S-SUITE-DRAIN.serves OR PR-B-MAIN-DRAIN.serves TO MATCH. **
# `mep.pipe_sizing` grades a drain on the geometric upstream subtree, not on authored `serves`,
# so connecting the endpoint IS the connection. What it does change is the load those two
# carry: PR-B-MAIN-DRAIN goes ~42 -> ~51 DFU on its 4" barrel, and the table is the arbiter of
# whether that still fits, not this comment. `elevations` is authored explicitly so
# `mep.drain_slope` has something to grade; 1/4"/ft is trivially available on both legs.
# ** FILED ON ``main`` (datum 0'-0"), like SECOND_DRAINS above and for the same reason: **
# these are project elevations, so +19'-4" is the attic floor's underside and +9'-9" is the
# second floor's, where PR-M-S-SUITE-DRAIN's head is waiting.
STUDIO_DRAINS = [
    # ** THE RUN IS FLANGE -> WEST -> DOWN -> EAST, NO DOG-LEG. ** The water closet is
    # on the wet wall (plan/fixtures.py), c/l on y=19'-4", 232" = 8 + 14 x 16, a bay centre:
    # the flange drops straight between joists. The drop, at (9'-7 1/2", 19'-4"), is deep
    # inside W-S-DC2 (y 15'-11"..22'-4") and clears the two supply risers at y 20'-6"/21'-0".
    # The lavatory's 1 1/2" arm comes south off the north wall into the same west leg.
    #
    # ** THE DROP IS ITS OWN LEG — A REPEATED PLAN VERTEX WITH TWO ELEVATIONS. ** It used to
    # be one diagonal from the attic bay straight to the stack head, falling 114.5" over
    # 4.16 ft of plan. That is 27.5"/ft and there is no fitting for it; `mep.drain_slope` was
    # blind to it (it grades the FLATTEST segment) and `mep.drain_offset_geometry` now is not.
    # The drop bottoms at 9'-8" so the east leg still holds 1.5" over its 4.161 ft —
    # 0.36"/ft, clear of 708.0's 1/4" — and its 3" crown sits at 9'-9 1/2", inside the
    # 8 7/8" chord-to-chord window a leg crossing FS-S-WEST's trusses has to stay in. That
    # window is what took PR-M-S-SUITE-DRAIN's head down 1 1/2" (below); the two profiles
    # move together or neither moves.
    # ** IT ENDS ON PR-M-S-SUITE-WC-DRAIN, NOT ON THE STACK (2026-10-08). ** The old diagonal
    # to the stack crossed that branch's north-south leg (then x=11'-2.81") 1.8" too close, and on a truss web.
    # Now it steps 4" north and runs east on y=19'-8", inside the 18'-8"..20'-0" truss bay (no
    # web to cross), side-entering the branch from the west 8" north of the tub arm's
    # east-side tie — room for two wyes, which 4" was not. Two WCs on one 3" horizontal is
    # what UPC Table 703.2 allows. `drain_inlet_spacing` grades barrels only, so this
    # spacing is this comment's claim, not a check's.
    # ** THE DROP IS AT y=19'-7", MID-BAY, SINCE 2026-11-01. ** At 19'-4" the barrel stood on
    # W-S-DC2's stud-005 (19'-3" c/l). 19'-7" centres it between stud-005 and stud-006
    # (1 1/2" each side). The WC arm takes a 1/8 bend west of the LAV tie, and the east leg
    # rides y=19'-7" in the same truss bay, so the 4" step at the drop's foot is gone.
    PipeRun(uid="HTZ1RGAGXP", tag="PR-A-STUBATH-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(134.19), ft(19, 4)), pt(inch(134.19), ft(19, 4)),
                  pt(inch(118.5), ft(19, 4)), pt(ft(9, 7.5), ft(19, 7)),
                  pt(ft(9, 7.5), ft(19, 7)), pt(ft(12), ft(19, 7))),
            diameter=inch(3), material="pvc",
            elevations=(inch(240.87), ft(19, 4), inch(231.61), ft(19, 3.5), ft(9, 8),
                        inch(114.5)),
            serves=("FX-A-STUBATH-WC", "FX-A-STUBATH-LAV", "FX-A-STUBATH-SH")),
    # ** THE HEAD FOLLOWED THE BOWL ONTO W-A-BATH-S AND THE RUN GOT SHORTER, 2026-09-09. **
    # The bar was three pieces on W-A-C2's west face and is now one SUNNERSTA kitchenette on
    # the bath wall (plan/placeables.py), so this branch no longer crosses the studio floor
    # from the centre wall: it drops under the bowl at (12'-8 1/2", 16'-2 5/8"), runs 3'-1"
    # WEST inside the single joist bay between y 16'-0" and 17'-4" — parallel to the joists,
    # no web to cut — and turns north to the stack on the x 9'-7 1/2" wet-wall line. The old
    # 4" tailpiece dog-leg onto a bay centre is gone with it.
    PipeRun(uid="ZY2V3KWMVK", tag="PR-A-BAR-DRAIN", system=PipeSystem.DRAIN,
            path=(pt(inch(152.5), inch(201.74)), pt(inch(152.5), inch(194.625)), pt(inch(152.5), inch(194.625)), pt(inch(115.5), inch(194.625)), pt(inch(115.5), inch(235)),),
            diameter=inch(2), material="pvc",
            # 1" over the 3'-1" west leg and 1" over the 3'-1 3/8" north one — both clear
            # 708.0's 1/4"/ft, which `mep.drain_slope` grades segment by segment. The whole
            # profile sits inside FS-ATTIC's 11 7/8" joist band (19'-0 1/8"..20'-0"), and it
            # lands at 19'-5 3/4" — above PR-A-STUBATH-DRAIN's own 19'-3 1/2" entry on the
            # same vertical, so the two inlets do not collide.
            elevations=(inch(260.87), inch(260.72), inch(235.75), inch(234.75), inch(233.75),),
            serves=("FX-A-STUDIO-BAR-SINK",)),

    # ** THE LAVATORY AND THE SHOWER, COLLECTED IN THE WET WALL. ** Both were 15"-27" from any
    # pipe naming them until 2026-09-07. This 2" leg runs south inside W-A-STU-W's 5 1/2"
    # staggered cavity — under the bottom plate, through two FS-ATTIC I-joist webs at y=256"
    # and y=240" — from the lavatory's drop, which followed its basin 2" north to y 21'-4 5/8"
# when the bare bowl became a 24" vanity (plan/fixtures.py), to the west leg's drop at (9'-7 1/2",
    # 19'-4"), where it lands exactly on that vertex at 19'-3 1/2".
    PipeRun(uid="FY6M0PTE7C", tag="PR-A-STUBATH-LAV-DRAIN", system=PipeSystem.DRAIN,
            # The drop is 3 1/4" south of the basin, at 21'-1 3/8": on 21'-4 5/8" it stood
            # 1.81" in joist-0-016's top flange, and north of it is DU-A-ERV-R-STUBATH's riser.
            # ** THE LEG RUNS 3 1/2" EAST OF THE WALL AXIS, ON x=9'-11" (2026-10-08). ** On the
            # axis it ran through PR-A-HW-STUBATH's riser. In the joist band x is free, so it
            # jogs east at the drop's foot, runs south on x=9'-11", and side-enters
            # PR-A-STUBATH-DRAIN's WC arm 3 1/2" east of the stack drop. The hot riser, now at
            # 20'-10", is 3 3/8" off the drop and 3 1/2" off this lane.
            path=(pt(ft(9, 7.5), ft(21, 1.375)), pt(ft(9, 7.5), ft(21, 1.375)),
                  pt(ft(9, 11), ft(21, 1.375)), pt(ft(9, 11), ft(19, 4))),
            diameter=inch(2), material="pvc",
            # The drop bottom is 19'-4 3/8" so PR-A-STUBATH-SH-DRAIN still enters the upper
            # half at 20'-8 5/8" on the shorter leg.
            elevations=(ft(20, 0.75), ft(19, 4.375), ft(19, 4.25), ft(19, 3.625)),
            # No `wall_ref`, for the same reason as PR-M-S-BATH1-LAV-DRAIN: the leg runs
            # under W-A-STU-W's plan footprint but below its base, in the joist band, so a
            # claim that every segment is inside that wall's cavity would be false.
            serves=("FX-A-STUBATH-LAV",)),
    # The 36" pan's 2" waste. FS-ATTIC is I-joists, not the second floor's trusses, so this
    # leg buys its freedom by running WEST — parallel to the joists, in the 241 1/4"..254 3/4"
    # bay the pan's grate already sits in — and crosses nothing at all for 6'-7". It ties into
    # the leg above at (9'-11", 20'-8 5/8"), just over that pipe's CENTRELINE there.
    PipeRun(uid="BVZG9VAP7M", tag="PR-A-STUBATH-SH-DRAIN", system=PipeSystem.DRAIN,
            # ** THE TEE IS AT THE TOP OF A DROP IN W-A-C2M'S CAVITY (2026-11-05). ** The trap
            # drops 3 3/4" to the weir (237"), a 20 3/8" arm runs east at 1/4"/ft to a sanitary
            # tee at (17'-11", 20'-8 5/8") — the shower's vent rises plumb from it (905.2) — and
            # the drain drops 2 3/8" (a 2" OD is 2 3/8") and returns west under the arm. The tee
            # stands 0.45" under the weir (905.5); the return falls 0.253"/ft.
            path=(pt(ft(16, 2.625), ft(20, 8.625)), pt(ft(16, 2.625), ft(20, 8.625)),
                  pt(inch(215), ft(20, 8.625)), pt(inch(215), ft(20, 8.625)),
                  pt(ft(9, 11), ft(20, 8.625))),
            diameter=inch(2), material="pvc",
            elevations=(ft(20, 0.75), inch(237.0), inch(236.55), inch(234.15), ft(19, 4.125)),
            serves=("FX-A-STUBATH-SH",)),
]
