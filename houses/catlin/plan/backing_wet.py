# haus: editable
# Catlin wall backing — the BATH courses: a grab-bar course where a tub, shower or WC stands,
# plus the bath mirrors, cabinets and vanities that hang on the same walls. Split out of
# plan/backing.py on 2026-09-12; trimmed to designated bodies on 2026-10-10 (DESIGN-LOG.md).
#
# ** AN EDITABLE FILE CANNOT `from plan import ...` ** — the dialect forbids it — so this
# module imports only from `typehaus` and plan/manifest.py composes, exactly as
# plan/lighting_attic.py does.
#
# `# haus: editable` is REQUIRED: a band is UI-movable, and a WallBacking edited in the
# editor against a file without this marker is silently dropped on write-back.
#
# Elevations are above the wall's sill datum (the storey datum here) unless a band says
# `datum="finished-floor"`: the GRAB courses do, so CRC R328.1.1's 32" is 32" AFF over the
# subfloor and tile (2026-11-01; they sat 3/4"-1 1/2" low before). The dialect forbids
# arithmetic, so every one is a literal. The policy is in plan/backing.py's header.
#
# A 2x laid flat and FITTED BETWEEN the studs: nothing stands proud, nothing is dadoed, and
# the framer cuts to the bay. Three standard heights, kept as constants:
#
#   course   profile   bottom   top        what it backs
#   -GRAB    2x8       32"      39 1/4"    CRC R328.1.1 verbatim — 2x8 nominal minimum,
#                                          32" to 39 1/4", flush with the framing
#   -MID     2x10      44"      53 1/4"    mirror bottom cleats, FURN-M-BATH2-CAB-W/-E bottoms
#   -HIGH    2x8       72"      79 1/4"    mirror top cleats, closet wire clips at 80"
#
# ** A GRAB COURSE STANDS ONLY WHERE A TUB, SHOWER OR WC DOES, read off geometry** (the wall
# the body's footprint is against), never off `Fixture.wall_ref`, which names the wet wall a
# fixture plumbs into. Three walls that carried one never had a fixture in front:
# W-M-BAE (both main-floor WCs back onto W-M-HS1), W-S-BA-E1B (a vanity), and W-S-BD-N, whose
# GRAB course now backs the two vanity top rails — FX-S-BATH1-SH stands on W-S-N3 instead.
# Fixtures with NO grab course today, for the record: the two Sterling tub-showers
# (FX-S-BATH1-SH, FX-S-SUITEBATH-TUBSH) have factory backers in the insert and take bars only
# there (notes/wall_backing.md §4a); FX-B-BATH-WC (W-B-SA-N), FX-B-BATH-SH and
# FX-A-STUBATH-SH, declined 2026-12-06.
#
# A per-bay block can be omitted or shifted at the bay a shower valve and its risers occupy;
# valve body, tub spout and shower arm are the plumber's rough-in blocking, not this file's.
#
# `material_ref="spf"` is written on every course on purpose: the field defaults to
# "struct-1-plywood", which is what these used to be.

from typehaus import WallBacking, inch


_GRAB_ELEVATION = inch(32)
_GRAB_HEIGHT = inch(7.25)
_GRAB_PROFILE = "2x8"

_MID_ELEVATION = inch(44)
_MID_HEIGHT = inch(9.25)
_MID_PROFILE = "2x10"

_HIGH_ELEVATION = inch(72)
_HIGH_HEIGHT = inch(7.25)
_HIGH_PROFILE = "2x8"


MAIN_WET_BACKING = [
    # The drop-in bath's long side is on W-M-BA2E; the shower's back is on W-M-BA2E2, which
    # also carries the closet's SuperSlide west leg on its other face.
    # A course is let in on its fixture's face, and its datum is THAT room's floor.
    WallBacking(uid="63Q2NFMTRY", tag="BK-M-BA2E-GRAB", wall_ref="W-M-BA2E", face="right",
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-M-BATH2-TUB grab bar (CRC R328.1.1)"),
    WallBacking(uid="NGSM5DJCT1", tag="BK-M-BA2E2-GRAB", wall_ref="W-M-BA2E2", face="right",
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-M-BATH2-SH grab bar (CRC R328.1.1)"),
    WallBacking(uid="K72NASWFBS", tag="BK-M-BA2E2-CLIPS", wall_ref="W-M-BA2E2",
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="closet wire west-leg lower clips (40 in.)"),
    WallBacking(uid="QMZNJ07GJR", tag="BK-M-BA2E2-HIGH", wall_ref="W-M-BA2E2",
                elevation=inch(70.5), datum="finished-floor", height=_HIGH_HEIGHT,
                profile=_HIGH_PROFILE, material_ref="spf",
                purpose="closet wire west-leg upper clips (80 in.)"),
    # Both WCs and the bath's tub end back onto W-M-HS1; the basin shares its north face.
    # North-face courses stop at stud-002: the basin/mirror bay has its own blocks.
    WallBacking(uid="QN93C99PCJ", tag="BK-M-HS1-GRAB", wall_ref="W-M-HS1", length=inch(47.25),
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-M-BATH1-WC grab bar (CRC R328.1.1)"),
    WallBacking(uid="1EF6BNF7X9", tag="BK-M-HS1-GRAB-S", wall_ref="W-M-HS1", face="right",
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-M-BATH2-WC grab bar (CRC R328.1.1), FX-M-BATH2-TUB end; FURN-M-BATH2-GRAB lower flange"),
    # FURN-M-BATH2-GRAB's upper flange (57" AFF), bay B only (studs x 40/56), clear above
    # MID-S's 51 3/4" AFF top.
    WallBacking(uid="H2QCQ3SM1Z", tag="BK-M-HS1-GRAB-S-V", wall_ref="W-M-HS1", face="right",
                start=inch(40.75), length=inch(14.5),
                elevation=inch(53.5), datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FURN-M-BATH2-GRAB upper flange"),
    # Above the carrier head, fitted from the x=32 cripple to the x=48 stud.
    WallBacking(uid="RNKWND9P9B", tag="BK-M-HS1-MID", wall_ref="W-M-HS1", face="left",
                start=inch(32.75), length=inch(14.5),
                elevation=inch(47.125), height=inch(5.5),
                profile="2x6", material_ref="spf",
                purpose="FURN-M-BATH1-HAND-TOWEL posts above the WT173M carrier head"),
    WallBacking(uid="5B5EGGQ245", tag="BK-M-HS1-MID-S", wall_ref="W-M-HS1", face="right",
                start=inch(8), length=inch(47.25),
                elevation=_MID_ELEVATION, height=_MID_HEIGHT,
                profile=_MID_PROFILE, material_ref="spf",
                purpose="FURN-M-BATH2-CAB-W/-E bottom fastening (48 in.)"),
    # Raised from the 72" course: the TÄNNFORSEN suspension rail sits just under the 85" tops.
    WallBacking(uid="82SRRT7F5Z", tag="BK-M-HS1-HIGH", wall_ref="W-M-HS1", face="right",
                elevation=inch(78), height=_HIGH_HEIGHT,
                profile=_HIGH_PROFILE, material_ref="spf",
                purpose="FURN-M-BATH2-CAB-W/-E suspension rail (~83 in.)"),
    # North-face 2x10 fits between the north-row studs at x=48/64, clear of
    # the opposing staggered stud at x=56. Fixings x=49.901/59.349, 31.835 AFF.
    WallBacking(uid="XVMRGW2TW9", tag="BK-M-HS1-BASIN", wall_ref="W-M-HS1", face="left",
                start=inch(48.75), length=inch(14.5),
                elevation=inch(28.5), height=inch(9.25), profile="2x10",
                material_ref="spf", purpose="D-Code basin fixings; north-face solid 2x10, wet-wall services behind"),
    WallBacking(uid="V6XB1CWBFD", tag="BK-M-HS1-BASIN-MIRROR", wall_ref="W-M-HS1", face="left",
                elevation=inch(72), height=inch(7.25), profile="2x8",
                material_ref="spf", purpose="ED-M-BATH1-MIRROR fastening"),
    # The halo mirror on W-M-W3 (2026-10-22): 42" wide, centred y=15'-3 3/4" (wall distance
    # 84 1/4"), 42"-78" AFF. Studs at 60"/76"/92"/108" along the wall; the cleats run from the
    # outer face of stud-000 to the outer face of stud-003, so each end bears on a whole stud.
    WallBacking(uid="WKTYSGFTJZ", tag="BK-M-W3-MID", wall_ref="W-M-W3",
                start=inch(59.25), length=inch(49.5),
                elevation=_MID_ELEVATION, height=_MID_HEIGHT,
                profile=_MID_PROFILE, material_ref="spf",
                purpose="ED-M-BATH2-MIRROR-HALO bottom cleats"),
    WallBacking(uid="QCFR9MSFJR", tag="BK-M-W3-HIGH", wall_ref="W-M-W3",
                start=inch(59.25), length=inch(49.5),
                elevation=_HIGH_ELEVATION, height=_HIGH_HEIGHT,
                profile=_HIGH_PROFILE, material_ref="spf",
                purpose="ED-M-BATH2-MIRROR-HALO top cleats; ED-M-BATH2-MIRROR"),
    # The floating SEKTION vanity (2026-10-22): its 51" run stands 58 3/4"..109 3/4"
    # along W-M-W3; the courses start on the stud at 60". Elevations are off the storey datum (1 1/2" floor
    # build-up): frame tops at 37", so the suspension rail lands on the 30"..37 1/4" course;
    # the 2 1/4" ledger chase's foot screws to the low course behind the frames' 7" bottoms.
    WallBacking(uid="92JXG2K65B", tag="BK-M-W3-VANITY-RAIL", wall_ref="W-M-W3",
                start=inch(59.25), length=inch(50.375),
                elevation=inch(30), height=inch(7.25), profile="2x8", material_ref="spf",
                purpose="FX-M-BATH2-SINK SEKTION suspension rail and ledger chase head"),
    WallBacking(uid="HXWGPTAPRF", tag="BK-M-W3-VANITY-FOOT", wall_ref="W-M-W3",
                start=inch(59.25), length=inch(50.375),
                elevation=inch(5), height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="FX-M-BATH2-SINK ledger chase foot"),
]


SECOND_WET_BACKING = [
    WallBacking(uid="5BYDW5KHPC", tag="BK-S-BA-E1B-VANITY-RAIL", wall_ref="W-S-BA-E1B", face="right",
                start=inch(0.75), length=inch(46.5), elevation=inch(30), height=inch(7.25),
                profile="2x8", material_ref="spf", purpose="HAVBÄCK suspension rail"),
    WallBacking(uid="WNR3T3DGRA", tag="BK-S-BA-E1B-VANITY-FOOT", wall_ref="W-S-BA-E1B", face="right",
                start=inch(0.75), length=inch(46.5), elevation=inch(7), height=inch(5.5),
                profile="2x6", material_ref="spf", purpose="HAVBÄCK cabinet base blocking"),
    WallBacking(uid="932YVPEJFQ", tag="BK-S-BD-N-VANITY-FOOT", wall_ref="W-S-BD-N", face="right",
                start=inch(7.375), length=inch(63.125), elevation=inch(5), height=inch(5.5),
                profile="2x6", material_ref="spf", purpose="SEKTION 30 pair ledger feet"),

    WallBacking(uid="V4E88WNW8H", tag="BK-S-BA-E1B-MID", wall_ref="W-S-BA-E1B", face="right",
                start=inch(0), length=inch(47.25),
                elevation=_MID_ELEVATION, height=_MID_HEIGHT,
                profile=_MID_PROFILE, material_ref="spf",
                purpose="FURN-S-BATH1-MIRROR, plain Kohler round bottom (44 in.)"),
    WallBacking(uid="NJJYT7QAMA", tag="BK-S-BD-N-VANITY-RAIL", wall_ref="W-S-BD-N", face="right",
                start=inch(7.375), length=inch(63.125),
                elevation=inch(30), height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-S-VANITY-LAV1/LAV2 cabinet top rails"),
    WallBacking(uid="0BHT64WFKQ", tag="BK-S-BD-N-MID", wall_ref="W-S-BD-N", face="right",
                elevation=inch(40), height=_MID_HEIGHT,
                profile=_MID_PROFILE, material_ref="spf",
                purpose="FURN-S-VANITY-MIRROR1/2 body bottom (42 in.)"),
    WallBacking(uid="HZ7NZAV31W", tag="BK-S-BD-N-HIGH", wall_ref="W-S-BD-N", face="right",
                elevation=_HIGH_ELEVATION, height=_HIGH_HEIGHT,
                profile=_HIGH_PROFILE, material_ref="spf",
                purpose="FURN-S-VANITY-MIRROR1/2 arch heads; sconce tops"),
    # FX-S-BATH1-WC's back-wall course (2026-12-06, owner): the WC bay (studs y 368/384) and the
    # two south of it; the north bay ends at the wall end with no stud. 1/4" under the
    # standard 32" so the window bay's 2x8 fits tight under WIN-S-BATH-W's rough sill.
    WallBacking(uid="G0T1WC5ZNA", tag="BK-S-W1-GRAB", wall_ref="W-S-W1", face="left",
                start=inch(13.625), length=inch(46.5),
                elevation=inch(31.75), datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-S-BATH1-WC grab bar (CRC R328.1.1)"),
    # The WC's grab course; the tub's back runs over its east part (2026-11-28).
    WallBacking(uid="YQESA1JG5K", tag="BK-S-SN3-GRAB", wall_ref="W-S-SN3", face="right",
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-S-SUITEBATH-WC grab bar (CRC R328.1.1)"),
    # The suite lav's mirror and light bar, on W-S-C2C south of the tub (2026-11-28).
    WallBacking(uid="KHQD8PAMQT", tag="BK-S-C2C-MID", wall_ref="W-S-C2C", face="left",
                start=inch(17.75), length=inch(30.5),
                elevation=_MID_ELEVATION, height=_MID_HEIGHT,
                profile=_MID_PROFILE, material_ref="spf",
                purpose="FURN-S-SUITEBATH-MIRROR bottom (46 in.)"),
    WallBacking(uid="8Y7R1WNS1Q", tag="BK-S-C2C-HIGH", wall_ref="W-S-C2C", face="left",
                start=inch(17.75), length=inch(30.5),
                elevation=_HIGH_ELEVATION, height=_HIGH_HEIGHT,
                profile=_HIGH_PROFILE, material_ref="spf",
                purpose="FURN-S-SUITEBATH-MIRROR top hang (74 in.); light box; tub flange south bay"),
    # FX-S-BATH1-SH's flange stands 1 1/2" off W-S-N3's studs and 1" off the chase's (C6 E9),
    # so its top flange nails to furred nailers, not to air. Top at subfloor + 74 3/4", over
    # the Sterling 71370116's flange top at 74 1/4" (1214192-4-A p.2). The N3 nailer runs
    # from the stud face at 7 1/4" along the wall to its end at the chase wall (2026-11-08,
    # the tub 4 1/2" east), past the flange's 19 3/4"..79 3/4".
    WallBacking(uid="HQKEW8EHR7", tag="BK-S-N3-TUB-NAILER", wall_ref="W-S-N3", face="left",
                start=inch(7.25), length=inch(75.25), elevation=inch(72), height=inch(3.5),
                profile="2x4", material_ref="spf", furred=True,
                purpose="FX-S-BATH1-SH top flange, furred 1 1/2 in. to the insert back"),
    # FX-S-SUITEBATH-TUBSH (Sterling 71370126, flange top 74 1/4") lands exactly on W-S-SN3's
    # finish face (back), W-S-C2C's (valve end) and W-S-STE's (west end), so its flanges lie
    # on the board: plain fitted blocks (not furred) give the top flange wood between the
    # studs. Same 72"-75 1/2" course on all three (C2C's south bay is BK-S-C2C-HIGH); the
    # shower riser bores C2C's at the valve.
    WallBacking(uid="PF63H9NWRP", tag="BK-S-C2C-TUB-NAILER", wall_ref="W-S-C2C", face="left",
                start=inch(49.75), length=inch(27), elevation=inch(72), height=inch(3.5),
                profile="2x4", material_ref="spf",
                purpose="FX-S-SUITEBATH-TUBSH top flange, valve end (W-S-C2C)"),
    WallBacking(uid="7YN3J1Q3PN", tag="BK-S-SN3-TUB-NAILER", wall_ref="W-S-SN3", face="right",
                start=inch(29.25), length=inch(67), elevation=inch(72), height=inch(3.5),
                profile="2x4", material_ref="spf",
                purpose="FX-S-SUITEBATH-TUBSH top flange, back (W-S-SN3)"),
    WallBacking(uid="QBM3JPMQ1P", tag="BK-S-STE-TUB-NAILER", wall_ref="W-S-STE", face="left",
                elevation=inch(72), height=inch(3.5),
                profile="2x4", material_ref="spf",
                purpose="FX-S-SUITEBATH-TUBSH top flange, west end (W-S-STE)"),
    WallBacking(uid="HFF2YZC7BB", tag="BK-S-CH-W-TUB-NAILER", wall_ref="W-S-CH-W", face="right",
                start=inch(0), length=inch(27.625), elevation=inch(72), height=inch(3.5),
                profile="1.0x3.5", material_ref="spf", furred=True,
                purpose="FX-S-BATH1-SH end flange, furred 1 in. to the insert end"),
]


ATTIC_WET_BACKING = [
    WallBacking(uid="C2K7J70A4N", tag="BK-A-HALL-S-VANITY-RAIL", wall_ref="W-A-HALL-S", face="right",
                start=inch(32.625), length=inch(32.125), elevation=inch(30), height=inch(7.25),
                profile="2x8", material_ref="spf", purpose="SEKTION 24 suspension rail and ledger head"),
    WallBacking(uid="NC7DEA0992", tag="BK-A-HALL-S-VANITY-FOOT", wall_ref="W-A-HALL-S", face="right",
                start=inch(32.625), length=inch(32.125), elevation=inch(5), height=inch(5.5),
                profile="2x6", material_ref="spf", purpose="SEKTION 24 ledger foot"),
    # W-A-STU-W's flat plate stops 56 7/8" over the subfloor, 3/4" under the rafters at its
    # low face, so a course here stays low; the WC's own bay is all it needs.
    WallBacking(uid="GCV1Y8MJ5J", tag="BK-A-STU-W-GRAB", wall_ref="W-A-STU-W", face="right",
                start=inch(16.75), length=inch(14.5),
                elevation=_GRAB_ELEVATION, datum="finished-floor", height=_GRAB_HEIGHT,
                profile=_GRAB_PROFILE, material_ref="spf",
                purpose="FX-A-STUBATH-WC grab bar (CRC R328.1.1)"),
]


# Suspension rails and ledger feet for the selected floating boxes (2026-10-24).
BASEMENT_WET_BACKING = [
    # FX-B-BATH-LAV's SEKTION 24 on W-B-SA-N's bath face (2026-12-21), stud-000 to stud-002.
    WallBacking(uid="D9Q5V8QJ9N", tag="BK-B-SAN-VANITY-RAIL", wall_ref="W-B-SA-N", face="left",
                start=inch(3.25), length=inch(28), elevation=inch(30), height=inch(7.25),
                profile="2x8", material_ref="spf", purpose="SEKTION 24 suspension rail and ledger head"),
    WallBacking(uid="V6VG5D1HF1", tag="BK-B-SAN-VANITY-FOOT", wall_ref="W-B-SA-N", face="left",
                start=inch(3.25), length=inch(28), elevation=inch(5), height=inch(5.5),
                profile="2x6", material_ref="spf", purpose="SEKTION 24 ledger foot"),
]
