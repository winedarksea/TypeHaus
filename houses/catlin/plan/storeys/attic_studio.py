# haus: editable
# THE WEST ATTIC: an open stair volume and a guest studio.
#
# Two changes at once, and the first one is the one to read first.
#
# ** THE VOID. ** FS-ATTIC used to deck the whole 36'x36' footprint, so the ST-M2S well and the
# hall band south of it were capped by a flat 5/8" gypsum ceiling at 9'-0". FO-A-HALL takes that
# deck away over x 10'-0"..18'-0", y 22'-6 3/8"..35'-5 3/8", and the stair hall runs open to the
# roof underside instead — 9'-0" at the void's west edge, ~20'-4" at the ridge.
#
# ** THE STUDIO. ** The rest of the west loft was 598 sf that nothing used, and
# the cost-options study records why finishing it is worth doing: the attic is the cheapest square
# footage in the building. Re-measured 2026-08-29 against a modelled trussed cold attic, the
# premium is $69,100-133,900 over 1,170.9 conditioned sf = $59-114/sf, against $159-331 per
# conditioned sf and $132-273 per gross sf for the house as a whole (2026-08-31 baseline).
# It becomes a suite —
# craft room (a bedroom later, maybe), bathroom, wet bar — specified as cheaply as the code allows. NOT an apartment: THERE IS
# NO COOKING APPLIANCE, deliberately, and that is the whole IRC R302.3 argument (see the wet bar in
# plan/fixtures.py). The engine has no R302.3 rule at all, so that argument lives in comments and in
# the permit narrative: write it down or it is not made.
#
# WHY ONE FILE FOR TWO STOREYS. The change straddles them — the opening and its partitions are
# attic elements, the beam that lets the opening exist is a second-storey one — and both host files
# are already past AGENTS.md's 500-line rule (attic.py 565, second.py 894). plan/mep_erv_l1.py is the
# precedent for one file feeding two storeys, so this exports two lists and plan/manifest.py splices
# each into the right one. THE SPLIT HALVES (W-A-C2B, W-A-N2B, W-A-W1B) DELIBERATELY STAY IN
# attic.py beside their siblings — nobody reading a line should have to look in two files for a
# segment of it — and RB-HOUSE.bearing_refs sits right there with them.
from typehaus import (
    Alarm,
    AlarmKind,
    Beam,
    Connector,
    ConnectorKind,
    Door,
    FloorOpening,
    FloorOpeningPurpose,
    FollowRoof,
    LayerMaterial,
    Node,
    Occupancy,
    PanelingSpan,
    PublishedSpan,
    Room,
    StructuralRole,
    ToRoof,
    Wall,
    WallPaneling,
    face,
    from_node,
    ft,
    inch,
    pt,
)

from ..doorway_transitions import D_A_POCKET_VINYL_EDGE

# ============================== SECOND STOREY =========================================
# THE HALL-STUB BEAM. Between y=22'-4" and y=26'-4" the x=10'-0" line has no wall under it, and it
# can never have one: that 4'-0" gap is the mouth of the hall stub you stand in to open D-S-BATH1
# (hosted on W-S-BD-N1B at y=26'-4"). A partition there seals the hall bath off from the landing.
# So the cut ends of the attic joists land on a beam.
#
# 3-1.75x11.875 LVL, AND THE PLY COUNT IS A BEARING-WIDTH DIMENSION, NOT A BENDING ONE. The demand
# is trivial — a 4'-0" span picking up a 10' half-span of 11 7/8" I-joist field plus the attic
# partition over it, ~600 lb all told, which two plies carry many times over. But two plies is 3.5"
# wide and W-A-BA-E's 4.77" sole plate standing on it would overhang 0.65" each side. Three plies is
# 5.25" and is the same section as BM-S-HALL — one LVL depth on the job. Do not "optimise" it back.
#
# top_elevation=ft(20) is flush with the attic joist datum, exactly as BM-S-HALL: the vanity hall
# stub below keeps an unbroken 9'-0" ceiling and the cut joists land ON the beam rather than beside
# it. That is also what makes them HANG in it — see test_hardware_takeoff.py's flush-beam list.
SECOND_ELEMENTS = [
    # A bare tee on W-S-SN3, NOT a split of it. `resolve/rooms.py` nodes the linework with
    # `unary_union` before `polygonize`, so a node standing on a wall's axis closes the face without
    # the wall being cut — and test_condition_gates.py asserts the SN1 -> SN2 -> SN3 collinear run
    # and its assemblies verbatim. (The ATTIC tees below DO need real splits; a junction solver is a
    # different consumer from a room polygonizer.)
    Node(uid="547NS6BXQJ", tag="N-S-BA-S", position=pt(ft(10), ft(22, 4))),
    # The north end lies on W-S-BA-E1B's end at N-S-BA1 (W-S-BD-N1B, which meets it there, is
    # NONBEARING since 2026-11-06). The south end lies on the north half of W-S-SN3's plate,
    # where FO-A-HALL's trimmer butts it; the reaction (605 lb, notes/center_beams.md) comes
    # down W-M-HS3 onto D-M-LAUN's strike pack (notes/header_spans_r602_7.md §4).
    Beam(uid="P77WQJ1MFM", tag="BM-S-BATH-E", start_node="N-S-BA-S", end_node="N-S-BA1",
         size="3-1.75x11.875 LVL",
         bearing_refs=("W-S-SN3", "W-S-BA-E1B"),
         assembly="BEAM_LVL", top_elevation=ft(20),
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.9, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="5-1/4\" (3-ply) x 11-7/8\", 6' span: Total Load 4,272 plf, which controls (Live Load L/360 starred)",
             member="3-1.75x11.875 LVL", span=ft(6), capacity_plf=4272.0, live_capacity_plf=4272.0,
             shear_lb=11850.0, min_bearing_in=1.5, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; end bearing is p.26's 1-1/2 in at 4,000 lb or less; dry use; plies fastened with two rows of 5 in SDW22 screws at 19.2 in o.c. (p.28: 565 plf either outside member); notes/center_beams.md")),
    # IUS2.37/11.88 at every hung end of FS-ATTIC in this beam: a level I-joist face-mount
    # for the TJI 230's 2-5/16" flange (not the roof's sloped LSSR). One spec, count derived.
    Connector(uid="TBDEHJ6FCE", tag="CN-S-HGR-BATH-E", kind=ConnectorKind.JOIST_HANGER,
              position=pt(ft(10), ft(24, 5)), size="IUS2.37/11.88",
              connects=("BM-S-BATH-E", "FS-ATTIC")),
]

# ================================= THE VOID ===========================================
# One FloorOpening, and every one of its four edges is on a line chosen against the resolver rather
# than the obvious one:
#
#   minx 10'-0"     the wall AXIS. This is a header edge where joists are cut, and every bearing cut
#                   in the house is at an axis (resolve/floors.py). W-A-BA-E is 4.5" wide and
#                   centred on x=10', leaving the cut joist 2.25" of plate against
#                   `_MIN_BEARING_IN` = 1.5".
#   maxx 18'-0"     the centreline axis; W-A-C2B stands on it and BM-S-HALL is under it.
#   miny 22'-6 3/8" the NORTH FACE of W-A-HALL-S, not its 22'-4" axis. A trimmer edge follows the
#                   finished face — FO-S-STAIR's own idiom — and on the axis the partition would
#                   hang 1.15" out over the hole.
#   maxy 35'-5 3/8" W-A-N2's inside gwb face, the same line FO-S-STAIR uses. At 36'-0" the opening
#                   swallows the last joist line and throws the trimmer pair outside the sheathing
#                   plane (structural.member_interference).
#
# purpose=STAIR, EXPLICITLY. `code.R312_1_guard` filters on exactly that, and
# `code.R312_1_guard_height` walks only `deck_outline` and never `deck_voids` — so with CHASE this
# void would get NO fall-protection check at all. STAIR is also honest: it is the ST-M2S well
# continued to the roof.
#
# bearing_refs closes both long edges CONTIGUOUSLY, which is what the edge test demands: x=10' is
# BM-S-BATH-E 22'-4"->26'-4", W-S-BA-E1B 26'-4"->33'-4", W-S-BA-E 33'-4"->36'; x=18' is BM-S-HALL
# 22'-4"->30'-10", W-S-C4B 30'-10"->36'. (`_opening_edge_has_declared_bearing` reads a named
# Beam's own bearing, not `model.wall(tag)` alone — otherwise a 13'-1" header would sit under a
# beam that plainly carries it.) W-S-SN3 IN THIS TUPLE IS THE MINY EDGE, NOT A
# THIRD NAME FOR THE X=10' EDGE — `_opening_edge_has_declared_bearing` is purely geometric (does
# a ref's axis/footprint run along and cover the edge), so it does not care whether W-S-SN3 is
# itself BEARING; the wall's footprint covers y=22'-6 3/8" regardless, closing the miny edge and
# saving a redundant header there. Do not read this as the same claim as BM-S-BATH-E's — they
# cover two different edges of the same opening.
#
# ** DO NOT ADD x=10' TO FS-ATTIC's joists.bearing_refs. ** That field is global to the deck:
# resolve/floors.py builds ONE boundaries list and cuts EVERY joist line on the storey at every one
# of them. Adding x=10' would cut all ~34 lines there, including the 17 over the suite where no wall
# stands below, and `integrity.floor_bearing_grid` would not catch it — it tests a wall's extent
# ALONG the joist axis, never across it. That is why the main deck is three FloorSystems.
#
# The joists run in x, so the resolver clips them at x=10' and x=18' and generates the doubled
# trimmer pair along both parallel edges by itself. THE SOUTH TRIMMER PAIR IS THE DOUBLE JOIST
# W-A-HALL-S NEEDS, and that matters: 22'-4" = 268" is 12" off the 16" module, so nothing else in
# the model would have put a joist under that sole plate. It is the same problem W-A-SN was
# thickened to solve.
FLOOR_OPENINGS = [
    FloorOpening(uid="ASQ865WVJK", tag="FO-A-HALL",
                 outline=(pt(ft(10), ft(22, 6.375)),
                          pt(ft(18), ft(22, 6.375)),
                          pt(ft(18), ft(35, 5.375)),
                          pt(ft(10), ft(35, 5.375))),
                 purpose=FloorOpeningPurpose.STAIR,
                 bearing_refs=("W-S-SN3", "BM-S-BATH-E", "W-S-BA-E1B", "W-S-BA-E",
                               "BM-S-HALL", "W-S-C4B")),
]

# ============================== NODES =================================================
# N-A-C3, N-A-N3 and N-A-PK-W are also the split points for W-A-C2, W-A-N2 and W-A-W1 (attic.py):
# a partition teeing into an existing wall mid-span leaves resolve/topology.py's junction solver
# without the shared endpoint it needs, and the two bands' solids overlap. N-A-N3 mirrors N-S-N2 and
# N-A-PK-W mirrors N-S-W2, so the attic's north and west walls finally segment where the storey
# below already does.
#
# ** THE BATH'S TWO COORDINATES ARE CHOSEN, NOT ROUNDED, AND THEY ARE THE COST ARGUMENT. **
#   x = 9'-7 1/2" is W-S-DC2's axis — the suite bath's INT_2X6_STAGGERED_PLUMBING drain wall one
#       storey down, 5.5" of continuous cavity with NO STUD TO BORE. Every drop out of this
#       bathroom lands in it. Stacking on that wall is the entire reason the bath is at this end of
#       the studio; move this line and you buy a new riser through a finished storey.
#   y = 17'-4" = 208" = 13 x 16 is a JOIST LINE, so W-A-BATH-S gets a joist directly under its sole
#       plate — which nothing else in the attic would have given it (see W-A-STU-N below for the
#       case where there is no such luck).
NODES = [
    Node(uid="PYHBAEGXSH", tag="N-A-H1", position=pt(ft(10), ft(22, 4))),
    Node(uid="7QWR9NMMP8", tag="N-A-C3", position=pt(ft(18), ft(22, 4))),
    Node(uid="TZSDYAK26N", tag="N-A-N3", position=pt(ft(10), ft(36))),
    Node(uid="DA9SJ6F8NQ", tag="N-A-PK-W", position=pt(ft(0), ft(22, 4))),
    # ** `open_end=True`, and it is the sanctioned escape rather than a shortcut. **
    # W-A-STU-W dies into W-A-STU-N's FACE 4 1/2" west of that wall's east end, so this node
    # carries one wall edge and `integrity.wall_loop_open` is an ERROR without the flag (its
    # own fix_hint names it). The alternative is splitting W-A-STU-N here, which would leave
    # a 4 1/2" second segment nobody can build. The room face still closes: `resolve/rooms.py`
    # nodes the linework with `unary_union` before `polygonize`, so an endpoint lying ON
    # another wall's line closes the polygon whether or not that wall is cut. Frame it as
    # W-A-VE/W-A-VN are framed — a free end tied to blocking in the through wall.
    Node(uid="03RVD22JMV", tag="N-A-WW-N", position=pt(ft(9, 7.5), ft(22, 4)),
         open_end=True),
    Node(uid="AM6103KT7M", tag="N-A-WW-S", position=pt(ft(9, 7.5), ft(17, 4))),
    Node(uid="CJ7WYX7XT3", tag="N-A-BW-E", position=pt(ft(18), ft(17, 4))),
]

# ============================== WALLS =================================================
# Five, all ToRoof, all NONBEARING. NONBEARING is a statement about the roof rather than a guess:
# RF-HOUSE is a structural ridge on x=18' bearing on the rafter PLATES at x=0/36 (2026-08-29 —
# they were 5'-0" knee walls), so the rafters span ridge -> plate and nothing needs support at
# x=10' or anywhere else in here. The plates carry no less than the knee walls did; what
# changed is that the load lands on the deck and the second-storey studs directly.
#
# ** THE SLIP/DEFLECTION GAP IS MODELLED NOW (2026-09-19) ** and this is no longer an
# instruction to a framer reading source. `resolve/partition_top.py` tops every one of these
# out 3/4" under the RAFTER SOFFIT — not the deck plane it used to rake to, which ran the
# plate through the full 11-7/8" of the TJI — and a Simpson Strong-Drive SDPW14500 DEFLECTOR
# screw spans the gap at every crossing: braced laterally, released vertically, so no
# partition picks up rafter load as the ridge deflects. See notes/partition_top_deflection.md.
# (W-A-VE/W-A-VN were the precedent cited here until 2026-08-29; the 6:12 rake retired both —
# see plan/storeys/attic.py's WALLS.)
WALLS = [
    # VOID | POCKET. Stands on W-S-BA-E1B / W-S-BA-E and, over the 4'-0" hall stub, on BM-S-BATH-E.
    #
    # ** THE NODES ARE THE OTHER WAY ROUND SINCE 2026-08-30, AND THAT IS THE WHOLE EDIT. **
    # The framing solver lays a segment out from its START node, so which end that is decides
    # the grid. N-A-H1 sits at y=22'-4", a residue of 12" mod 16", and this wall was laying
    # out from there toward N-A-N3, which is on the grid — so every stud on it stood 12" off
    # the studs below. Starting from N-A-N3 instead puts the whole run in phase: **9 orphaned
    # studs down to 3.** No geometry moves, no check changes, and the BOM is identical — a
    # `from_node` offset is direction-independent, this wall hosts no openings, and
    # INT_2X4_PARTITION is symmetric, so reversing it is free in every sense.
    #
    # It is the highest-value edit in the stud-grid workstream and it is one line. The node
    # MOVES that were considered instead were all rejected on evidence (see
    # `haus explain module`): N-S-B1..B5 governs three walls that appear in no stack edge at
    # all, and N-S-D1..D4 is W-S-DC2's drain wall one storey down.
    # ** THIS WALL CARRIES THE WHOLE HOUSE'S SDPW SPACING ROW, and it carries it because it
    # is the LOWEST-TAGGED interior partition, not because anything about it is special. **
    # Every partition top in this house stands 3/4" clear of the structure over it on a
    # Simpson SDPW19600 DEFLECTOR (notes/partition_top_deflection.md), and Simpson publish
    # ONE maximum-spacing table for that screw. One table row, read once, quoted once:
    # `structural.partition_deflection_spacing` is a GROUP item on the `girt_screw/W-A-N1`
    # precedent (`wall_panel/W-A-N1`'s, before it became a published read), and it grades the WORST pitch in the house — 24" o.c., a run
    # under a parallel joist — against the row authored here. Fifty-seven separate findings
    # would be fifty-seven readings of one document.
    #
    # The 10'-0" wall row, not the 8'-0" one: the tallest partition top in the house is
    # W-A-STU-N's raked plate at 9'-2 3/8", and `carried_span` is an increase-only guard, so
    # reading the taller (36" o.c.) row covers every wall here with nothing extrapolated.
    # 5 psf is the row's load basis AND ASCE 7 §4.3.2 / IBC 1607.16's minimum interior
    # partition lateral load, which is the only reason the check can answer that guard at
    # all — a house that ever designs a partition for more drifts this row, by design.
    #
    # ** NO WEYERHAEUSER ROW MAY BE QUOTED HERE. ** TB-206 Table 1's spacings extend to wood
    # screws only within the nails' length and root diameter (fn [1], 16d common, 3 1/2"),
    # which a 5" screw is past, so the joist maker publishes NO row and fn [12] hands the
    # question back to Simpson. The check refuses a source naming them. What the joist maker
    # DOES say — flange >= 1-1/8", edge distance >= 5/8", penetration into the web permitted
    # — is answered off the resolved section, not from this string.
    Wall(uid="9WC345CCP1", tag="W-A-BA-E", start_node="N-A-N3", end_node="N-A-H1",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", top=ToRoof(roof_ref="RF-HOUSE"),
         structural_role=StructuralRole.NONBEARING,
         published_span=PublishedSpan(
             source="Simpson Strong-Tie Fastening Systems Technical Guide C-F-2025TECHSUP, SDPW maximum spacing (read 2026-12-27)",
             table="SDPW14500 maximum spacing, single 2x top plate, 3/4\" offset and gap, 10'-0\" wall at 5 psf: 36\" o.c.",
             member="1.75x11.875 LVL; 11.875 TJI 230; 11.875 floor truss",
             span=inch(36),
             carried_span=ft(10),
             load_psf=5.0,
             edition="C-F-2025TECHSUP",
             page="101",
             condition="a 3/4\" gap inside the part's published 0-1-1/2\" range; 3/8\" predrill through the top plate only and the polymer sleeve never entering the supporting member; the screw driven into the WIDE face of an I-joist flange or a floor-truss chord, centred on the member; lateral only, ASD with C_D 1.6 and a safety factor of 5.0 at SPF G=0.42, and NO uplift or withdrawal claimed - this joint releases vertically on purpose; and the open-web truss deck FS-S-WEST's own fabricator must have been given the partition's out-of-plane reaction on the truss design drawing")),
    # VOID | STUDIO (and, east of x=9'-7 1/2", void | bath).
    #
    # ** THIS DOES LOAD W-S-SN3 AS A LINE (decision 22, 2026-11-22; it read "not a line load" from
    # 2026-08-30 until then, which contradicted main.py's BEARING W-M-HS3/HS4). ** It stands on the
    # opening's doubled south trimmer pair, which spans the 8'-0" from x=10' to x=18' and lies on
    # W-S-SN3's plate; BM-S-BATH-E's end (605 lb) bears beside it at x=10'. SN3 is a BEARING wall of
    # continuous 2x6 studs, and the line (~240 plf, notes/header_spans_r602_7.md §4) goes to
    # W-M-HS3/HS4 through P-S-SN3-SQUASH (the point) and a 1 1/4" LSL strip in FS-S-WEST (the rest).
    #
    # A 42" RAILING-INT-STAIR-GUARD (the RL-A-STAIR product at base_elevation=ft(20)) was priced
    # here instead and rejected: it satisfies R312.1 identically, cuts the trimmer's load, and turns
    # the studio's north end into a mezzanine over the double-height hall — better architecture,
    # worse separation. The studio is a SLEEPING ROOM, so separation wins.
    Wall(uid="RV6PJZ6WWM", tag="W-A-HALL-S", start_node="N-A-H1", end_node="N-A-C3",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-mr"),), top=ToRoof(roof_ref="RF-HOUSE"),
         structural_role=StructuralRole.NONBEARING),
    # POCKET | STUDIO, y=22'-4", x 0..10'. With W-A-BA-E this is what makes the storage pocket a
    # closed face rather than the north end of a bedroom.
    #
    # FRAMING NOTE, and it is W-A-SN's: y=22'-4" is 268", which is 12" off FS-ATTIC's 16" module, so
    # there is no joist under this sole plate. East of x=10' the void's own trimmer pair solves
    # that; west of it nothing does. SOLID BLOCKING BETWEEN JOISTS under the full length of this
    # plate. (Contrast W-A-BATH-S, which was put on a joist line precisely to avoid this.)
    #
    # N-A-WW-N stands on this wall 4 1/2" west of its east end, where W-A-STU-W tees in. It is a
    # bare tee and the wall is NOT split for it: rooms polygonize off noded linework, so the face
    # closes, and a 4 1/2" second segment would be a stick nobody can build.
    Wall(uid="3TKS0Y8EH7", tag="W-A-STU-N", start_node="N-A-PK-W", end_node="N-A-H1",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", top=ToRoof(roof_ref="RF-HOUSE"),
         structural_role=StructuralRole.NONBEARING),
    # ** THE WET WALL — the only 2x6 in this suite, and the reason the bath is where it is. **
    # Its 5.5" cavity is the plumbing chase. It stays NONBEARING.
    #
    # ** RETYPED INT_2X6_STAGGERED_PLUMBING -> INT_2X6_PLUMBING, 2026-09-20; BATT REMOVED
    # 2026-09-30. ** The staggered wall used 2x4 studs, allowing only a 2.10" bore; the two
    # 2" vents need 2 3/8" holes through eleven studs. Continuous 2x6 studs allow 3.30", so
    # the vents pass without the old over-bore suppressions.
    #
    # ** THE FACES DO NOT MOVE. ** Both assemblies are paint/gwb/5.5" stud/gwb/paint — identical
    # overall thickness — so every fixture station, backing band and room face is unchanged.
    # This internal wall separates the conditioned bath and studio; no thermal boundary or
    # rated acoustic assembly calls for a batt. It now uses standard INT_2X6_PLUMBING.
    #
    # ** FURRED 3 1/2" ON THE BATH FACE, 2026-11-02 ** (plan/fixtures.py, the WC's R305.1
    # Exception 2 centre). The -1 3/4" alignment holds the studs and studio face where they
    # were; `stacks_on` keeps it on W-S-DC2's layout line, which the shifted centre broke.
    #
    # Everything that drains in this suite is on this wall — the water closet, the lavatory and the
    # shower on its east face, the wet-bar sink back-to-back on its WEST face — so one stack, one
    # vent and one cavity serve the whole storey addition.
    Wall(uid="ZEF56D047J", tag="W-A-STU-W", start_node="N-A-WW-S", end_node="N-A-WW-N",
         assembly="INT_2X6_PLUMBING_HALF_FURRED", alignment=face("center", inch(-1.75)),
         top=ToRoof(roof_ref="RF-HOUSE"),
         structural_role=StructuralRole.NONBEARING, stacks_on="W-S-DC2"),
    # STUDIO | BATH, y=17'-4" — a joist line (208" = 13 x 16), so this plate has a joist under it
    # and needs no blocking. Hosts D-A-STUBATH.
    #
    # ** RETYPED INT_2X4_PARTITION -> INT_2X6_PLUMBING, 2026-09-20 — IT IS A WET WALL NOW. **
    # PR-A-BAR-VENT leaves the wet-bar sink through this wall and bored two of its 2x4 studs at
    # 2 3/8", over R602.6's 60% of 3 1/2" = 2.10". The same retype W-A-STU-W took closes it:
    # 2x6 studs allow 3.30". It is also the assembly the wall it tees into now carries, which is
    # the simpler answer — one wet-wall type around the whole bar/bath corner.
    #
    # ** THE FACES MOVE 1.01" EACH WAY. ** 4.5" of wall becomes 6.52", and the axis does not
    # move, so both faces come in by 1.01". The bar millwork backs the NORTH face and the studio
    # sconce hangs on it; the bath side is the SOUTH face. Both were re-measured after the
    # retype and neither moved into anything (see the finding delta in the commit).
    Wall(uid="REREWJKFAZ", tag="W-A-BATH-S", start_node="N-A-WW-S", end_node="N-A-BW-E",
         assembly="INT_2X6_PLUMBING_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-mr"),), top=ToRoof(roof_ref="RF-HOUSE"),
         structural_role=StructuralRole.NONBEARING),
]

# ============================== OPENINGS ==============================================
# Both leaves are DT-INT-SWING30, the house's standard 2'-6" interior door and what all three
# second-storey baths already use. R311.2's 32"-clear rule governs the EGRESS door, not these.
OPENINGS = [
    # Into the storage pocket; HEADROOM sets it. W-A-STU-N is raked under the west half of the
    # gable, the roof underside H(x) = 1 1/2" + x/2 over the deck, so no station takes a 6'-8"
    # leaf (2 x (80 + 2) = 13'-8" of x on a 10'-0" wall). It is a low ACCESS door,
    # DT-INT-ACCESS24 (24 x 36 leaf, derived RO 26.24 x 38.38 since 2026-10-29).
    #
    # The head is a FLAT 2x4 (R602.7.4: W-A-STU-N is nonbearing, the plate above is under 24"
    # off): a 2-2x8 ran 4.6" up through the raked plates, which `member_interference` now
    # grades. Near jamb 6'-11 1/2", not 7'-0": the east king then touches W-A-STU-W's free-end
    # stud at x 9'-4 3/4" instead of overlapping it 1/2", and the west header end clears the
    # rake by 1/2". PR-A-STUBATH-LAV-HW turns at x=111", in the furring, clear of the RO.
    #
    # A DOOR, not a scuttle: the ERV manifold EQ-A-ERV-MAN-EXH, the outdoor-air hood and
    # VR-M-STACK's head are inside, and the appliance-access passage (IMC 306.3 via MN 1346)
    # wants 30" x 22", a light and a receptacle (ED-A-POCKET-LT1, -RC1). `code.R807_1_attic_access`
    # is storey-level and met by ST-S2A, so the leaf size is buildability, not code.
    Door(uid="Y3R3YMXFVJ", tag="D-A-POCKET", host="W-A-STU-N", type_ref="DT-INT-ACCESS24",
         position=from_node("N-A-PK-W", ft(6, 11.5)), hinge="east", swing="north",
         header_spec="flat 2x4 nonbearing",
         doorway=D_A_POCKET_VINYL_EDGE),
    # Into the bath off the studio. The SUNNERSTA kitchenette moved onto W-A-BATH-S at its
    # west end (plan/placeables.py) and blocks the door's old outward arc, so the door slides
    # east — the owner's own proposal — to make room. Hinge stays on the east jamb
    # and the leaf still swings out into the studio.
    #
    # ** IT WAS ALREADY A UI DRAG TO x 13'-10", 10" WEST OF THE RAKE LIMIT, AND THIS OVERWRITES
    # IT. ** That drag is the source of the standing `structural.door_framing_module` FAIL —
    # a stray edit from another session's canvas work, not an authored decision. This is a
    # fresh siting, not a correction of that one.
    #
    # ** THE STUD MODULE PICKED THE STATION, NOT THE EYE. ** W-A-BATH-S lays out from its own
    # start node, so its legal door centres are N-A-WW-S + n x 16" — absolute x ≡ 3 1/2"
    # mod 16". The centre was 14'-11 1/2" and the rough opening 13'-11 1/2"..15'-11 1/2"
    # (one module west of today's). ** `from_node`'s offset is to the NEAR JAMB, not the
    # centre ** (`resolve/pipeline.py`), so 4'-4" was 13'-11 1/2" absolute and the centre fell
    # 12" further east; authoring 5'-4" to "put the centre on the module" moves the centre
    # OFF it and re-arms the FAIL. A first pass put the RO at 14'-4"..16'-4" on an eyeballed
    # 8" clear of the unit; `structural.door_framing_module` reported it 4 1/2" off and
    # cutting two studs where one would do, and the module won — the kitchenette slid 4 1/2"
    # west instead (plan/placeables.py), which is the cheaper of the two moves.
    #
    # ** ONE MODULE EAST, WITH A FLAT HEAD (owner, 2026-11-01). ** The heel-anchored roof
    # (decision #109) put the true rafter underside at `x/2` over the 3/4" subfloor (it was
    # read as `1 1/2" + x/2`), and at the old west jamb (13'-11 1/2") the 6'-10 3/8" RO head
    # stood 2" ABOVE the lower raked plate's underside — the 2-2x8 header had always crossed
    # the rake there, unseen. Near jamb now 5'-8" off N-A-WW-S: RO 15'-3 1/2"..17'-5 3/4",
    # still on the module. At the west header end (x=15'-2") the lower raked plate's underside
    # is 296 1/8 + (182 - 118 1/4)/2 = 328.0" against the flat 2x4's top at 322 3/8 + 1 1/2 =
    # 323 7/8": 4 1/8" clear, and the RO head 5 5/8". R602.7.4: W-A-BATH-S is nonbearing and
    # the plate above the header is under 24" off at both ends (4 1/8".. 19"), so no cripples.
    #
    # ** THE ARC AND THE SHOWER. ** Hinged east and swinging out, the leaf sweeps
    # x 15'-4 3/4"..17'-4 3/4" into the studio, 1'-9" clear of the kitchenette's east end.
    # Inside, the door now faces the pan's flat south side, 18 3/8" off the wall face; the
    # pan's own SW-facing entrance keeps its 38 1/2" (plan/fixture_types_wc.py).
    Door(uid="ENHDGC87MN", tag="D-A-STUBATH", host="W-A-BATH-S", type_ref="DT-INT-SWING24-PRIV",
         position=from_node("N-A-WW-S", ft(5, 8)), hinge="east", swing="south",
         header_spec="flat 2x4 nonbearing"),
]

# ============================== ROOMS =================================================
# ** RM-A-STUDIO KEEPS uid CAR401AAAA. ** This is RM-A-WEST-UNFIN retagged and re-occupied, not a
# new room, so the IFC GlobalId follows it — the D-A-STUDY/DT-INT-BOOKCASE36 retype-in-place is the
# precedent. It moved out of attic.py and into this file with the rest of the suite, and that is
# safe for the same reason: a uid follows the ELEMENT, not the file it is authored in.
#
# ** Occupancy.HOBBY: THE OWNER'S CRAFT ROOM (2026-11-11). ** A bedroom is a maybe-later use. Retyping
# it BEDROOM re-adds 15 cfm to MN R403.5's rate (the ERV goes from ~12 cfm over to ~3 short, the
# FAIL this retype cleared) and brings back R310 and the R314 alarm pair. WIN-A-S-JUL-W
# (12.0 sf clear vs 5.7) and AL-A-STUDIO are kept so that conversion needs no rework.
#
# ** LEAVE ALL THREE AT THE `NORMAL` HUMIDITY DEFAULT. ** Every other bath in the house is NORMAL;
# only RM-B-SAUNA is WET. Setting WET here would pull ROOF into the humid-room condensation
# walk on a hot roof, and would demand a vapour liner and non-paper board on all five bounding
# surfaces — a new building-science surface bought for nothing, on a shower one storey above three
# identical NORMAL ones. It was authored WET first and taken back out; do not "fix" it again.
#
# The pocket and RM-A-EAST-UNFIN keep `conditioned=True`: inside the hot-roof envelope, behind
# uninsulated partitions, holding ducts — indirectly conditioned by the energy code's definition.
# They leave the FINISHED area instead (resolve/finished_area.py: no floor finish + unpainted).
ROOMS = [
    # Seed moved (9'-0", 20'-0") -> (7'-0", 8'-0"): the old point is now 4" west of the wet bar's
    # back wall. R305 PASSES on the sloped path via Exception 1's *required floor area* (70 sf)
    # scoping, not a whole-room fraction — the STORAGE loft was already in scope
    # for this rule (only UNCONDITIONED and GARAGE are out) and already passed; the studio is a
    # subset of the same x range and grades the same. The roof underside is `1 1/2" + x/2`
    # (6:12, current since 2026-09-01), not the pre-6:12 `5'-0" + x/3` this passage used to quote:
    # 7'-0" now arrives at x=13'-9" and 5'-0" at x=9'-9".
    #
    # ** SHEET VINYL OVER A STANDARD SUBFLOOR, 2026-09-09, AND IT IS THE CHEAPER OF THE TWO
    # ANSWERS THIS ROOM HAS HAD. ** It carried `floor_finish=None` on a
    # `plywood-underlayment-sanded` deck: the room walked on the structural panel, the takeoff
    # correctly ordered no covering, and the room still showed on the schedule as a None row so
    # the area was never silently missing. What that never fixed is that a sanded plugged panel
    # is WALKABLE, not FINISHED — unsealed it greys, stains and telegraphs its joints, which is
    # why it had to carry the `finish-studio-floor-sealer` allowance as scope with no BOM row.
    #
    # Sheet vinyl retires both. FS-ATTIC drops to `plywood-subfloor`, the grade every other deck
    # in the house uses (storeys/attic.py), the panel premium comes off ~40 sheets, the sealer
    # allowance is deleted, and the room gets a covering that is genuinely durable and genuinely
    # cheap. It is also seamless and waterproof, which a room with a wet bar in it wants. ~357 SF.
    # Since 2026-11-03 it is `catlin-vinyl-gatsby` (First Class Windsor Gatsby, ~$2.50/SF) with
    # the plant room's 4" rubber base, shared with RM-A-STUBATH. The carpet alternative that used to be written here is still
    # one word and still ~$1,200; vinyl is the cheaper and harder-wearing of the two.
    # Exposed eave services, owner 2026-10-29 ("it can be a little rustic"). Code: MN 4714 (UPC
    # 2018) 312.4 asks protection only where piping is subject to mechanical damage, and 4714.0312
    # amends 312.7/312.9 alone; MN 1346 (IMC 2018) 603.15 the same for ducts, and 1346.0603 amends
    # 603.8.4/603.18.3 alone. Neither code requires concealment. Inside the insulated roof: no
    # freeze (312.6) or duct-insulation duty (MN 1322 R403.3.1). Moving W-A-STU-N south to box
    # them into RM-A-POCKET was rejected: it needs a 4 1/2" stub at the bath's NW corner and
    # re-routes W-A-STU-N's conduits. DESIGN-LOG, "Studio eave services".
    Room(uid="CAR401AAAA", tag="RM-A-STUDIO", seed=pt(ft(7), ft(8)),
         occupancy=Occupancy.HOBBY, floor_finish="catlin-vinyl-gatsby",
         ceiling=FollowRoof(roof_ref="RF-HOUSE"),
         exposed_services="owner accepts exposed services in the studio's eave, a rustic attic: the lavatory lines along W-A-STU-W and the ERV and heat-pump branches on the west deck run open under less than 5'-0\" of head, where nobody walks into them"),
    # ** THE TAG IS `RM-A-STUBATH`, NOT `RM-A-STUDIO-BATH`, AND THAT IS NOT COSMETIC. **
    # `electrical.room_lighting` matches devices to a room by NAME — `ED-{room.tag[3:]}-*` — so a
    # bath called RM-A-STUDIO-BATH would have its devices prefix-match RM-A-STUDIO as well, and the
    # two rooms' luminaire sets would silently merge. The three prefixes ED-A-STUDIO-,
    # ED-A-STUBATH- and ED-A-POCKET- must stay disjoint.
    #
    # The studio's Gatsby sheet carries on in here: no grout, no backer, no threshold. R305.1 passes on Exception 2, the
    # bathroom rule (6'-8" at each fixture's front-clearance centre): the WC's 6'-8 7/16" is
    # the tight one, bought by W-A-STU-W's furred chase (plan/fixtures.py).
    # Bath ceilings are 5/8" mold-resistant (Wall board policy, 2026-10-23), here too.
    Room(uid="ACQ0FY2BZD", tag="RM-A-STUBATH", name="Studio bath", seed=pt(ft(13), ft(20)),
         occupancy=Occupancy.BATHROOM, floor_finish="catlin-vinyl-gatsby",
         ceiling=FollowRoof(roof_ref="RF-HOUSE"),
         ceiling_lining_ref="LIN-CEIL-MR"),
    # Occupancy.STORAGE keeps this out of `_HABITABLE`, which is what keeps R210.52 receptacle
    # spacing and the R303.1 glazing rule off a room nobody occupies.
    Room(uid="17XB5CH977", tag="RM-A-POCKET", name="Storage", seed=pt(ft(5), ft(30)),
         occupancy=Occupancy.STORAGE, floor_finish=None,
         ceiling=FollowRoof(roof_ref="RF-HOUSE"), unpainted=True),
]

# ============================== ALARMS ================================================
# ** TWO ALARMS, AND GETTING THE PAIR ROUND THE WRONG WAY IS A FAIL. ** Since the studio became a
# craft room (2026-11-11) AL-A-STUDIO is beyond code: kept, wired and interconnected, so a future
# bedroom needs no retrofit. The rest of this note is what holds once it is a bedroom.
# `code.R314_R315_alarms` needs an alarm IN the bedroom AND a second on the same storey in a
# NON-SLEEPING room; `code.R315_co_every_sleeping_area` FAILs outright if every CO alarm on the
# storey is inside a bedroom. AL-A-COMBO was filed in RM-A-WEST-UNFIN — if it merely followed the
# retag it would satisfy the first half and fail the other two. So it moves to RM-A-STUDY (in
# attic.py, uid kept: the stair head, literally the "immediate vicinity of the bedrooms, outside the
# separate sleeping area" R315.3 describes) and this new one takes the bedroom.
#
# COMBO to match AL-S-BED1/2/3, and CKT-LT-BACKUP because every alarm in the house is on that
# always-on circuit — R314.4 FAILs an alarm naming no circuit.
ALARMS = [
    Alarm(uid="PFWCRKMZJZ", tag="AL-A-STUDIO", kind=AlarmKind.COMBO,
          type_ref="ED-T-ALARM-COMBO-KIDDE", room="RM-A-STUDIO",
          circuit="CKT-LT-BACKUP", position=pt(inch(84), inch(99.75))),  # box clears a rafter (#140)
]

# With all four sides walled, `code.R312_1_guard` grades the void's edges against attic-storey walls
# and returns PASS — "walls close the well". No railing, no `Wall.guard`. THE ONE THING THE MODEL
# CANNOT SAY: until these partitions are stood there is a ~109 sf hole with a 9'-0" drop in the
# middle of the attic deck. That is a job-site guard and a sequencing note, not an element.
# FX-A-STUBATH-SH's two closed sides, on WP-M-BATH2-SURR's pattern (plan/storeys/main.py): the
# neo-angle's base and glass enclosure close the cut corner, not the walls. Stations are the pan's
# 36" legs along each axis: W-A-HALL-S from x=10'-0" (pan x 14'-8 5/8"..17'-8 5/8") and W-A-C2M
# from y=17'-4" (pan y 19'-1 5/8"..22'-1 5/8"); both end on the other wall's finish face.
# Since 2026-11-05 the panels are DreamLine QWALL-2 acrylic/ABS (DL-6040C-01's kit height,
# 75 5/8"), glued to greenboard: no membrane, no glass-mat backer. `spans` keeps the band
# off the bath's other walls.
PANELING = [
    WallPaneling(uid="FV9CBHVTNC", tag="WP-A-STUBATH-SURR", room="RM-A-STUBATH",
                 material_ref="acrylic-shower-panel", height=inch(75.625),
                 replaces_wall_finish=True, thickness=inch(0.125),
                 spans=(PanelingSpan(wall_ref="W-A-HALL-S", start=ft(4, 8.625),
                                     length=ft(3)),
                        PanelingSpan(wall_ref="W-A-C2M", start=ft(1, 9.625),
                                     length=ft(3)))),
]

ATTIC_ELEMENTS = [*NODES, *WALLS, *OPENINGS, *FLOOR_OPENINGS, *ROOMS, *ALARMS, *PANELING]
