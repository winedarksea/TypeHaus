# haus: editable
# Garage — 24'x24' ICF stem + 2x6 wood walls, moved 2'-6" north for the gable connector.
# Wood walls sit on the ICF stem 22" above grade; the storey
# elevation is the top of the stem. Overhead door faces NORTH — the street side, which is
# what plan/site.py has always declared: SetbackSpec edge 2 (north) is "FRONT" and the water
# service enters from the north. It faced east until 2026-09-07, drawn for a south lot with
# a driveway around the east side; see notes/garage_orientation_lot.md for that premise and
# the revert recipe.
from library import (
    TREX_ENHANCE_BASICS,
    TREX_ENHANCE_BASICS_DECK_LAYER,
    TREX_ENHANCE_BASICS_STAIR_SUPPORT_SPACING,
)
from typehaus import (
    ApproachBearing,
    Alarm,
    Annotation,
    AlarmKind,
    DiaphragmDelivery,
    DiaphragmSpec,
    CollectorBlocking,
    Connector,
    ConnectorKind,
    JointNailing,
    PanelEdgeBlocking,
    Door,
    ExteriorDoorInstallation,
    ExteriorDoorSillDesign,
    DischargeExtension,
    Downspout,
    EaveDripEdge,
    EaveGutter,
    EaveTrim,
    FasciaBoard,
    Flashing,
    FormedFlashingSection,
    FoundationWall,
    Node,
    Occupancy,
    Pitch,
    PublishedCapacity,
    PublishedSpan,
    Railing,
    RailingKind,
    ReceivingLine,
    Roof,
    RoofForm,
    Room,
    SpecifiedReaction,
    Stair,
    StructuralRole,
    TrimKind,
    Wall,
    Window,
    face,
    from_node,
    ft,
    inch,
    pt,
)

# The garage's two N-S wall lines, published so the ICF stem (params/foundations.py), the
# slab, and the breezeway (params/breezeway.py) all derive from one number.
#
# The selected study translates both original wall lines north by 30", keeping the
# foundation quantities and wall/stem alignment. South cladding is y=43'-1 3/4", leaving
# 6'-6 1/2" clear to the house. The old four-foot polycarbonate module is retired.
# The south rake is six feet beyond this wall; its 6 1/2" house gap is the envelope joint,
# not a roof bearing. Do not independently move the ICF or recess its wall sheathing:
# their coplanar exterior faces prevent a water-catching shelf at the stem top.
GARAGE_Y_SOUTH = ft(43, 2.625)
GARAGE_Y_NORTH = ft(67, 2.625)

# The garage's two E-W wall lines, published for the same reason as the pair above: the
# stem, the footings, the slab and the service-door landing (params/foundations.py) all
# derive from these two numbers rather than restating 0'/24'.
#
# ** 6'-0"..30'-0" SINCE 2026-09-07: THE GARAGE IS CENTRED ON THE HOUSE RIDGE. ** It was
# x 0'..24' — its west wall aligned with the house's — which put its centre on x=12'-0", six
# feet west of the ridge at x=18'-0". It is x 6'..30' now, centre x=18'-0", dead on it.
#
# ** THE MOVE WAS IN 24" STEPS, AND THAT WAS THE HOUSE'S OWN CONVENTION, NOT A RULE. ** This
# file said until 2026-09-11 that `D-G-SERVICE`'s 36" RO had to sit on one of
# GARAGE_WALL_2X6's 24" stud lines. It does not: `structural.door_framing_module` grades how
# many studs an opening interrupts, and the only hard bound at the west end is the corner
# pack — the sole plate starts 5/8" inboard of the node line and the 3-stud corner takes the
# next 3", so the corner owns x 6'-0"..6'-3 5/8" and the door's king must clear it. A 36" RO
# at 6'-7"..9'-7" puts the king at 6'-4"..6'-5 1/2" (3/8" clear) and interrupts the one stud
# at 8'-0", exactly what the old station at 8'-6"..11'-6" interrupted at 10'-0".
#
# ** THE DOOR REMAINS IN THE CORNER: 32in, CENTRE x=8'-3" (2026-10-25), ** three inches off
# `D-M-ENTRY`'s 8'-0". The earlier 36in opening above is historical. `D-M-ENTRY` still
# cannot move: its east jamb is 6" west of `N-M-N2` at x=10'-0", the tee where `W-M-STRW`'s
# bearing stack lands on the north wall and runs to the footings. The shared landing
# `FS-BW-FLOOR` is 3'-7" wide (x 6'-0"..9'-7") and covers both complete 36" patches; HP3 is
# west of the roofed connector (params/hp3_pad.py).
GARAGE_X_WEST = ft(6)
GARAGE_X_EAST = ft(30)

# ICF stem height above grade == this storey's elevation (wood walls sit on the stem top).
# Published so the storey table, the stem (params/foundations.py) and the overhead door's
# drop to grade all read one value instead of three copies of 1'-10".
GARAGE_STEM_REVEAL = ft(1, 10)

NODES = [
    Node(uid="CGN001AAAA", tag="N-G-SW", position=pt(GARAGE_X_WEST, GARAGE_Y_SOUTH)),
    Node(uid="CGN002AAAA", tag="N-G-SE", position=pt(GARAGE_X_EAST, GARAGE_Y_SOUTH)),
    Node(uid="CGN003AAAA", tag="N-G-NE", position=pt(GARAGE_X_EAST, GARAGE_Y_NORTH)),
    Node(uid="CGN004AAAA", tag="N-G-NW", position=pt(GARAGE_X_WEST, GARAGE_Y_NORTH)),
]

# 8'-4" plates, not 8'-0". The garage sits 4" down from grade while D-G-SERVICE's threshold
# stays pinned to the breezeway deck at 0'-0" — so the door climbs 4" inside its own wall,
# and the plate height is now set by that rough head, its 3 1/2" header (see D-G-SERVICE) and
# the truss heels. The slab sits at the same grade, so the interior clear height is unchanged.
WALLS = [
    # ** THE TRUSS REACTIONS LAND ON E/W SINCE 2026-09-07. ** The ridge turned with the overhead
    # door, so the trusses span east-west onto W-G-E/W-G-W. W-G-S and W-G-N are the gable ends,
    # and BEARING too (owner, 2026-12-26): each gable-end truss stands on its wall and hands it a
    # strip of roof, 97 plf south and 118 north, and IRC R202 sets no lower limit
    # (notes/header_spans_r602_7.md §7). All four keep `top=ft(8, 4)` — the two gable triangles are closed by
    # resolve/roof_edge.py's wall→roof closure, whichever pair they fall on.
    Wall(uid="CGW101AAAA", tag="W-G-S", start_node="N-G-SW", end_node="N-G-SE",
         assembly="GARAGE_WALL_2X6", alignment=face("sheathing-ext"), top=ft(8, 4),
         structural_role=StructuralRole.BEARING),
    # This wall carried Western States "Classic Green" nail-strip for part of 2026-08-26 —
    # it was the overhead-door facade then — and is back to the house white. The revert is
    # one line: drop the `layer_materials=` override and it is `GARAGE_WALL_2X6` like its
    # three neighbours. `standing-seam-nailstrip-26-green` is still in the catalog,
    # referenced by nothing — the same convention `glazed-green-brick` is kept under, so
    # going green again is a one-line change rather than a re-derivation. Note it would now
    # be the wrong wall to paint: the facade is W-G-N.
    Wall(uid="CGW102AAAA", tag="W-G-E", start_node="N-G-SE", end_node="N-G-NE",
         assembly="GARAGE_WALL_2X6", alignment=face("sheathing-ext"), top=ft(8, 4),
         structural_role=StructuralRole.BEARING),
    Wall(uid="CGW103AAAA", tag="W-G-N", start_node="N-G-NE", end_node="N-G-NW",
         assembly="GARAGE_WALL_2X6", alignment=face("sheathing-ext"), top=ft(8, 4),
         structural_role=StructuralRole.BEARING),
    Wall(uid="CGW104AAAA", tag="W-G-W", start_node="N-G-NW", end_node="N-G-SW",
         assembly="GARAGE_WALL_2X6", alignment=face("sheathing-ext"), top=ft(8, 4),
         structural_role=StructuralRole.BEARING),
]

# --- stem-top Z-flash (2026-09-03) ------------------------------------------------------
#
# The garage's base skin is now ONE thing: the 24" `coil-ext` band on the ICF stem
# (plan/assemblies/foundation.py's GARAGE_ICF_6), 2" below grade to the stem top, on all four walls.
# The 4'-0" east wainscot that used to stand in front of it — four FoundationWalls on
# GARAGE_METAL_WAINSCOT, six local nodes, and four cap flashings at +4'-0" — was deleted
# on 2026-09-03. NOTHING REPLACES IT: the band already ran behind it, so the piers keep the
# same protection the rest of the garage has, and the east elevation reads as one uniform
# base course instead of a tall panel over a short one.
#
# WHAT DID NOT EXIST AND NOW DOES IS THIS Z. The band's top and the corrugated panel's base
# both land on the stem top, and until now that horizontal junction was modelled by nothing
# at all — it lived in a `source=` string on the material. A rainscreen's cavity water
# arrives at exactly that line, so the piece that catches it and throws it out over the band
# is real scope on all four walls, not a wainscot detail that left with the wainscot.
#
# `DRIP_FLASHING` is the right kind and not a stand-in: it resolves as a bent angle — a flat
# leg with a turn-down at the OUTBOARD end — which is a Z turned down over the band's top
# edge. Its `counter` section (2026-10-16) adds the Z's other bend: a 2" back leg standing up
# the CDX face behind the corrugated panel, so cavity water lands on the Z rather than
# behind it. `WRB_COUNTERFLASHING` is a flat back pan and has no turn-down.
#
# BAND AND Z ARE ONE ALUMINIUM (2026-10-30): Una-Clad PVDF, Matte Black
# (`aluminum-flat-pvdf`), for the plowed, salted splash zone; the Z at 0.040", open hems.
# The corrugated panel above is Metal Sales PVDF Galvalume and oversails the Z's upstand:
# sealant or EPDM between the panel and the Z, never metal-to-metal. The Z's 2" upstand sits
# on the ZIP face with ZIP tape lapped >= 2" down over it (WRB over flashing).
#
# ** IT BREAKS AT THE ONE STEM GAP. ** There is no stem — and so no band and no Z — across
# the 16'-0" overhead door, where params/foundations.py gaps the stem and the slab runs out
# to the door line. Five runs, 80 LF: south one unbroken 24'-0", east 24'-0", north 4'-0" twice,
# west 24'-0". The south wall was two runs (2'-3" + 18'-3") until 2026-09-11, broken at the
# service door's own stem gap; that gap is closed (the door sill is +1'-0", not the slab, so
# nothing needed the stem out of the way — see `W-GF-S-DR` in params/foundations.py) and
# `TR-G-STEMZ-S2` is retired with it (uid 8JZR6X0A4X, never reuse). The north break stations
# are the stem's own gap nodes (N-GF-N-DRE/DRW flush with the overhead door), authored as
# literals because this file is `# haus: editable` and the dialect bans arithmetic.
#
# ** `thickness` IS THE FLAT LEG AND IT IS CENTRED ON THE PATH, so the path is NOT a wall
# face. ** It is the mid-line of what the Z has to cover: from the node line (the ZIP/EPS
# plane the panel's back and the stem's foam face share) out past the band's outer face,
# which stands 0.30" proud — `coil-gap` 1/4" + `coil-ext` 0.05" — plus about 1/2" of throw.
# 0.80" of leg, so the mid-line is 0.40" outboard of each wall's own node line. That is much
# tighter than the deleted caps' 2.55", which had a 1-1/2" wainscot cavity to span. The
# corrugated panel above stands 7/8" proud and therefore OVERSAILS this Z by ~1/2": correct,
# and the reason the piece is concealed flashing rather than a visible cap.
#
# `top_elevation` is PROJECT-FRAME ABSOLUTE (model/trim.py), not storey-relative, so this is
# the stem top spelled out: garage grade -2'-10" plus GARAGE_STEM_REVEAL 1'-10" = -1'-0".
# `depth` is the turn-down's visible face, 1-1/2" of lap down the band.
#
# ** AUTHORED AS ONE COUNTER-CLOCKWISE LOOP — south W->E, east S->N, north E->W, west N->S —
# AND THAT IS WHY EVERY RUN IS `back_side="left"`. ** `back_side` names the side of the path
# that faces the BUILDING, and the left-hand normal is `normal(d) = (-dy, dx)`
# (resolve/geometry.py). Walked this way each wall's left-hand normal points inboard, so the
# turn-down hangs off the outboard end on all five runs and throws water clear of the band
# instead of back behind it. Get one direction wrong and the drip points at the wall — which
# `integrity.drip_flashing_back_side` now grades, by requiring each run's back-side normal to
# aim at the centroid of the loop its siblings form. It caught four inverted rake returns in
# `params/roof_trim.py` the day it was written; these were already right.
STEM_TOP_Z_FLASHING = [
    # South: one unbroken run since the service door's stem gap closed (2026-09-11). It
    # keeps S1's uid and tag; S2 (11'-9"->30'-0") is retired.
    Flashing(uid="4Z104BJ7TV", tag="TR-G-STEMZ-S1", kind=TrimKind.DRIP_FLASHING,
             path=(pt(ft(6), ft(43, 2.225)), pt(ft(30), ft(43, 2.225))),
             top_elevation=inch(-12.0), depth=inch(1.5), thickness=inch(0.8),
             material="aluminum-flat-pvdf", back_side="left",
             section=FormedFlashingSection(profile="counter", upstand=inch(2),
                                           drip=inch(1.5))),
    # East: one unbroken run since the overhead door left this wall (2026-09-07).
    Flashing(uid="7PK70E7009", tag="TR-G-STEMZ-E", kind=TrimKind.DRIP_FLASHING,
             path=(pt(ft(30, 0.4), ft(43, 2.625)), pt(ft(30, 0.4), ft(67, 2.625))),
             top_elevation=inch(-12.0), depth=inch(1.5), thickness=inch(0.8),
             material="aluminum-flat-pvdf", back_side="left",
             section=FormedFlashingSection(profile="counter", upstand=inch(2),
                                           drip=inch(1.5))),
    # North: the two 4'-0" piers flanking the overhead door, walked E->W with the loop, so
    # N1 is the east pier (30'-0"->26'-0") and N2 the west (10'-0"->6'-0"). N2 keeps the uid
    # the retired east pier TR-G-STEMZ-E2 carried.
    Flashing(uid="CZJZNX97MB", tag="TR-G-STEMZ-N1", kind=TrimKind.DRIP_FLASHING,
             path=(pt(ft(30), ft(67, 3.025)), pt(ft(26), ft(67, 3.025))),
             top_elevation=inch(-12.0), depth=inch(1.5), thickness=inch(0.8),
             material="aluminum-flat-pvdf", back_side="left",
             section=FormedFlashingSection(profile="counter", upstand=inch(2),
                                           drip=inch(1.5))),
    Flashing(uid="HQQQFQ576Z", tag="TR-G-STEMZ-N2", kind=TrimKind.DRIP_FLASHING,
             path=(pt(ft(10), ft(67, 3.025)), pt(ft(6), ft(67, 3.025))),
             top_elevation=inch(-12.0), depth=inch(1.5), thickness=inch(0.8),
             material="aluminum-flat-pvdf", back_side="left",
             section=FormedFlashingSection(profile="counter", upstand=inch(2),
                                           drip=inch(1.5))),
    Flashing(uid="DHPT0K1FB2", tag="TR-G-STEMZ-W", kind=TrimKind.DRIP_FLASHING,
             path=(pt(ft(5, 11.6), ft(67, 2.625)), pt(ft(5, 11.6), ft(43, 2.625))),
             top_elevation=inch(-12.0), depth=inch(1.5), thickness=inch(0.8),
             material="aluminum-flat-pvdf", back_side="left",
             section=FormedFlashingSection(profile="counter", upstand=inch(2),
                                           drip=inch(1.5))),
]

# Published so params/foundations.py can gap the ICF stem under the overhead door instead
# of repeating this offset/width: there is no 22"-above-grade stem wall under a vehicle
# door (it would be a curb the car has to climb), so the stem stops at the jambs.
#
# ** MEASURED FROM N-G-NE SINCE 2026-09-07, AND THE NUMBER IS UNCHANGED. ** The door hangs
# off W-G-N, which runs NE->NW from x=30', so 4'-0" puts the 16'-0" opening at x 10'..26' and
# its centre on x=18'-0" — the wall's exact midpoint, the same relationship it had to W-G-E.
#
# ** 4'-0" IS NOT DEFENDED BY A WAINSCOT, AND THAT IS AN OPEN QUESTION. ** The centre, 12'-0"
# along the wall, is 12" off the 24" module and cuts 9 stud lines where 8 would do —
# `structural.door_framing_module` reports it and names 11'-0"/13'-0" as the nearest legal
# centres. The advisory is suppressed in preferences.toml's `[checks] suppress`, keyed on
# the DOOR tag (`structural.door_framing_module:D-G-OVERHEAD`), so the suppression followed
# the door across walls with no edit. Until 2026-09-03 THE REASON WAS THE WAINSCOT: moving
# the door 12" would have made its two flanking veneer piers 5'-0" and 3'-0", a visibly
# asymmetric facade bought with one stud. The wainscot is gone and that argument with it —
# the base band is uniform on all four walls and does not care where the door sits.
#
# WHAT STILL HOLDS THE CONSTANT is the chain below it, which is real but is a cost of
# moving rather than a reason not to: params/foundations.py gaps the ICF stem on this
# offset, so the gap nodes, two stem segments, their footings and the two
# STEM_TOP_Z_FLASHING break stations above all travel with it.
# ** DO NOT quietly re-decide this either way. ** It is an owner question now: one stud
# against a door centred on the framing module. The rotation deliberately carried the
# question across unchanged rather than settling it in passing.
OVERHEAD_DOOR_OFFSET = ft(4)
OVERHEAD_DOOR_WIDTH = ft(16)  # DT-EXT-OVERHEAD192

# Same pair for the service door. Unlike the overhead door it does NOT gap the stem: its
# sill is +1'-0" over the garage storey (0'-0" absolute, the breezeway deck), so the ICF stem
# runs continuous under it and the landing carriers pass 3 3/4" over the stem top.
#
# ** 11in OFFSET / 32in LEAF (2026-10-25). ** Hinge shifts 4in east while the east jamb
# stays x=115in, preserving the deck edge, edge beam and piers. Ordinary hinges and an 87deg
# overhead stop-only clear the full-thickness screen (90deg until 2026-10-31; see below). The 36in stair, seats, rail, backing
# and lighting retain their stations; the longitudinal section alone moves to x=99in.
# The stock 32-inch MMI leaf needs a 34-inch framed opening; east edge stays x=115in.
#
# ** MOVING THIS CONSTANT MOVES MORE THAN A DOOR. ** params/north_entry_frame.py derives the
# east edge beam BM-BW-FE and the exterior landing's east edge from it
# (SERVICE_RO_WEST_FT / SERVICE_RO_EAST_FT); the stair, the handrail, the two backing bands
# in plan/backing.py, the three switch/light stations in plan/lighting_garage.py and the
# SL-D-NORTH-BRIDGE cut in plan/views.py are LITERALS that follow it by hand. The stem under
# it no longer follows at all: the two nodes `N-GF-S-DRW/-DRE` are pinned where the retired
# gap left them (2'-3" and 5'-9" off `N-GF-SW`) as a fossil split, so the water service's
# sleeve `SP-GF-S-HYD` keeps its host `FT-GF-S-DR` — `integrity.sleeve_in_opening` is what
# catches a sleeve whose host moved out from under it.
SERVICE_DOOR_OFFSET = ft(0, 9)
SERVICE_DOOR_WIDTH = inch(34)  # stock MMI 32-inch leaf; framed opening 34 inches

OPENINGS = [
    # 16' opening is past the prescriptive header table, hence the named engineered beam:
    # a 2-ply 14" LVL.
    #
    # Threshold is the slab at grade, not the host wall's own floor: W-G-N starts at the
    # stem top, GARAGE_STEM_REVEAL above the slab, so the door reaches *down* past its host
    # — the plan's one negative sill_height, the exact negation of that reveal (spelled out
    # rather than computed; the dialect bans arithmetic). The tie is held by
    # test_catlin_contract_m3.py::test_garage_overhead_door_opens_from_the_slab_at_grade.
    # Head follows the threshold down to 7'-0" above the slab. params/foundations.py gaps
    # the stem under this opening so there's no curb for the car to climb.
    # The header is a PRESCRIPTIVE read, not an engineered beam (since 2026-09-11). The
    # supplier's own header table answers a 16' rough opening under this roof load, and a
    # reviewer opens the document and closes the question — see notes/garage_door_header.md.
    # The row is read for an eave wall under half the roof and this is a gable end under a strip
    # of it (118 plf); the condition names it, because a conservative read is still a read of a
    # row that assumes something else.
    Door(uid="CGD201AAAA", tag="D-G-OVERHEAD", host="W-G-N",
         type_ref="DT-EXT-OVERHEAD192", position=from_node("N-G-NE", OVERHEAD_DOOR_OFFSET), swing="south",
         sill_height=ft(-1, -10), header_spec='2-ply 14" LVL',
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 Trus Joist Beam, Header and Column Specifier's Guide (Nov 2013) p.9, \"Headers Supporting Roof\"",
             table="snow 115%, 40 psf live + 15 psf dead, 24' house width, 16'-3\" rough opening: 3-1/2\" x 14\" Microllam LVL, two trimmers each end",
             member='2-ply 14" LVL',
             span=ft(16, 3),
             load_psf=55.0,
             condition="the row is for an EAVE wall under half the roof and W-G-N is a GABLE END under a 2.4 ft strip of it, so the real tributary is smaller; Ps 35 psf is read at the table's 40 psf column; three jacks each end are framed against the row's two trimmers; deflection L/240 live and L/180 total; the jamb pack and the door operator's own loads are not in the row")),
    # **This door reaches up to the breezeway, not down to the slab.** The deck is the
    # landing outside this door (code.R311_3_exterior_landing, and the house rule that both
    # breezeway doors open onto it at one level), so the threshold has to stay at 0'-0"
    # absolute: +1'-0" over a garage storey that sits at -1'-0". Inside, ST-G-SERVICE rises
    # the 2'-10" from the slab straight to the threshold.
    #
    # ** IT SWINGS OUT, HINGED ON THE WEST JAMB (owner, 2026-10-13). ** IRC R311.7.6's exception
    # waives the top landing of an interior flight, garage stairs named, provided no door
    # swings over the stairs; MN 1309 adopts the 2018 IRC (notes/garage_service_door_outswing.md).
    # The south swing puts the sweep on the deck and the west jamb carries it, so the
    # open leaf parks along W-BW-SCREEN at x=6'-11" and leaves the tier approach and D-M-ENTRY's
    # sweep (y <= 36'-0") clear. The frame's own sill stands on the deck at 0'-0", so the leaf
    # requires a leaf bottom >=1in above the rough sill; set and check in the standard install.
    # Frame-mounted overhead STOP-ONLY at 87deg: AN-G-SERVICE-DOOR (owner, 2026-11-10). The
    # largest stop the sweep clears at the 1/2" pivot inset with the 1/8" allowance and 1/4"
    # minimum (houses/catlin/scripts/garage_service_door_clearance.py);
    # at 90deg it meets SB-BW-BAND.
    # Its rough sill sits flush with the deck: KDAT under a sloped, back-dammed pan
    # (notes/opening_flashing_spec.md §6).
    #
    # ** THREE 2x4s ON EDGE (owner, 2026-12-26). ** W-G-S carries the gable-end truss's strip of
    # roof (97 plf), so it is BEARING and R602.7.4's flat 2x6, for nonbearing walls, is out. The
    # rough head is 93 1/2" off the wall base (12" sill + the MMI unit's 81 1/2" RO, fixed by the
    # product) under 97" of plates, so 3 1/2" is all that fits: tight to the plates, no cripples
    # (integrity.header_under_plate). Table R602.7(1)'s 2-2x4 row covers it at 3'-5", NJ 1. It
    # sits flush with the ZIP; the 1" left inside is packed for the board and casing.
    Door(uid="CGD202AAAA", tag="D-G-SERVICE", host="W-G-S", type_ref="DT-EXT-SWING32-G",
         position=from_node("N-G-SW", SERVICE_DOOR_OFFSET), hinge="west", swing="south",
         sill_height=ft(1),
         maximum_opening_degrees=87,
         header_spec="3-2x4",
         # The MMI listing's 6-9/16" composite frame, set flush with the sheathing.
         exterior_installation=ExteriorDoorInstallation(interior_material_ref="pine-fj-base",
             # No cantilever (owner, 2026-11-13): the plate rests on its landing over
             # the nearest member, on a slip pad; the garage wall has no girt course.
             approach_bearing=ApproachBearing(landing_ref="FS-BW-FLOOR", landing="slip_pad",
                 slip_pad_material_ref="uhmw-slip-pad", girt_course=False),
             factory_frame_depth=inch(6.5625),
             exterior_wrap_material_ref="metal-dark-exterior",
             # MMI publishes no sill section: this is a coordination envelope (frame depth, a
             # 1" composite sill, inside R311.3.2's 1-1/2" outswing allowance) that closes the
             # pan's ends behind the returns. Interim until MMI's sill drawing: the unit sits
             # on the pan alone (1/4" asked; the plate's fall makes it 0.28"), leaving 0.22"
             # under the 81 1/2" RO head for shims.
             sill_design=ExteriorDoorSillDesign(
                 source_url="https://hdsupplysolutions.com/p/doors-00-145-10/mmi-door-6-panel-32-x-80-rh-out-on-6-9-16-primed-composite-frame-p219385",
                 source_drawing="MMI Z0364688R listing: 6-9/16 inch composite frame, fixed sill; schematic envelope, no published section",
                 threshold_depth=inch(6.5625), threshold_height=inch(1.0), cap_depth=inch(1.5),
                 seat_height=inch(0.25)))),
    # This 8' wall (vs. the house's 10') is why the 27" family is 36" tall: a 60" height at
    # this 42" sill would push the header above the top plate.
    #
    # ** THE GRID SETS THE STATION, NOT THE OTHER WAY ROUND. ** GARAGE_WALL_2X6 is 24" o.c.,
    # so W-G-W's stud lines are at 24n along the wall and its bay centres at 12 + 24n; a 14"
    # RO must land on a bay centre or `structural.window_framing_module` reports it, breaking
    # a stud and pulling in a header a 14" RO exists to avoid. 3'-0" (position 2'-5" + half
    # of the 14" RO) is that bay centre.
    Window(uid="CGX301AAAA", tag="WIN-G-N1", host="W-G-W", type_ref="WT-1424-FIX",
           position=from_node("N-G-NW", ft(2, 5)), sill_height=ft(3, 6)),
    # WIN-G-N1's mirror at the south end: 21'-0" off N-G-NW is the exact mirror of N1's
    # 3'-0" about the wall's 12'-0" midpoint, and also a bay centre (12" + 24"x10 on
    # W-G-W's grid), so the pair stays symmetric and both keep the unbroken stud bay a 14" RO
    # exists to get. Same 3'-6" sill (above a workbench).
    Window(uid="CGX302AAAA", tag="WIN-G-S1", host="W-G-W", type_ref="WT-1424-FIX",
           position=from_node("N-G-NW", ft(20, 5)), sill_height=ft(3, 6)),
]

ROOMS = [
    Room(uid="CGR401AAAA", tag="RM-GARAGE", seed=pt(ft(18), ft(62, 6)),
         occupancy=Occupancy.GARAGE, conditioned=False,
         floor_finish="sealed-concrete"),
]

# Gable roof, ridge N-S (parallel to the house's, since 2026-09-07), 16" overhangs. N/S
# walls stay flat 8' rather than `top=ToRoof`: a raked wall top must split at the ridge, but
# the 16' overhead door is centered on the ridge, so W-G-N can't be split. Both gable
# triangles are instead closed by the wall→roof closure in resolve/roof_edge.py, which reads
# its cladding material straight off the host wall's own layers — so a `Wall.layer_materials`
# override on one of these walls would carry into its gable triangle with nothing authored
# for the closure itself. None is authored today; W-G-E's green was reverted.
# Eave + exposed rake trim is two-layer: a 2x6 wood sub-fascia (structural nailer) lapped by
# the weather face — brake-formed PVDF metal in the house's near-black `metal-dark-exterior`.
# Both eaves and the north gable get fascia; the south gable is covered by RF-BW-CANOPY and
# gets none. This is THE SAME COIL AS THE RIDGE CAP. One coil and one order for both: a cap
# in a different colour from the fascia under it reads as a
# mistake rather than as a choice. It wore "Copper Penny" metallic from 2026-08-26 until
# 2026-09-08; the garage now follows the house's ONE exterior dark like every other dark
# metal element on the envelope. The substrate stays METAL and that half is not reverted —
# a dark trim colour on cellular PVC is the classic failure (PVC's thermal movement forces
# a solar-reflective vinyl-safe coating and an LRV cap), and this colour is darker than the
# one that argument was written for. See the `metal-dark-exterior` Material comment in
# plan/assemblies/materials_exterior_darks.py.
# The SOFFIT is white pre-finished aluminium (Gibraltar 4PVS16-WH, owner 2026-11-04): a white
# soffit keeps the overhang from reading as a shadow, and aluminium is cheaper and more durable
# than cellular PVC (no rot, yellowing or thermal movement). Vinyl at ~$18/12' is the fallback.
# One vented SKU on eaves and rakes; only the eaves count as intake (resolve/roof_soffit.py).
# 6.48 in2/LF (Gibraltar support page) x 48 LF of eave = 311 in2, + 562 ridge = 873 in2
# against 553 at 1/150. 0.5" is the modeled envelope (V panel + F/J channel), not the 0.019"
# sheet, which would z-fight. Elevations derive from the resolved roof plane so the truss
# heel lift carries the trim with it.
# BOTH eaves get a 5" gutter in the house's dark exterior coil (params/roof_trim.py
# ::_CHAIN_MATERIAL — mill aluminium read as a pale band under a dark edge). The eaves are
# EAST and WEST since the ridge turned on 2026-09-07: east discharges beside the HP1 pad and
# the walk round to the house, west over the window wall and the hydrant corner, and neither
# is open ground the way the old north eave was. Declared here rather than in params/ for the
# same reason as the fascia — the truss heel lifts the deck plane at the envelope
# stage, so an absolute elevation would drift off the eave.
#
# What binds a leader to its trough is `Downspout.gutter_ref="RF-GARAGE"`, which BOTH carry,
# so each claims the roof half on its own side of the ridge; `downspout_ref` names both.
_GARAGE_EAVE_TRIM = EaveTrim(
    fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),
            FasciaBoard(material="metal-dark-exterior", thickness=inch(1), depth=inch(6))),
    fascia_edges=("east", "west", "north"),
    soffit_material="soffit-alum-vented", soffit_thickness=inch(0.5), soffit_vented=True,
    soffit_nfva_in2_per_ft=6.48,
    gutter=EaveGutter(material="metal-dark-kstyle", depth=inch(5), thickness=inch(5),
                      top_drop=inch(0.5), edges=("east", "west"),
                      slope="1/16 in/ft north on both eaves — east to TR-G-LEADER-E, west to TR-G-LEADER-W",
                      downspout_ref=("TR-G-LEADER-E", "TR-G-LEADER-W")),
    drip_edge=EaveDripEdge(kick=inch(0.75)),
)

# ** THE CANOPY'S OWN EDGE, AND IT IS THE GARAGE'S EDGE CONTINUED, NOT A SECOND DETAIL. **
# RF-BW-CANOPY carried NO eave trim at all until 2026-09-10: bare sheathing edges on both
# eaves, no fascia, no soffit, no gutter — over the one walking surface between the two
# buildings. The two roof planes are ONE plane (same 4:12, same +7'-4" bearing, same 16"
# overhang), so the pieces on exposed edges here are dimensionally identical to the garage's
# and are ordered off the same coil and the same stock. The canopy's north gable faces the
# garage and is covered there, so it gets no fascia.
#
# ** ONE TROUGH, AND THE CANOPY DOES NOT GET A LEADER OF ITS OWN. ** The channel runs
# continuous from the canopy's south end to the garage's north end and falls north into
# `TR-G-LEADER-E` / `-W`, which is why `downspout_ref` names the garage's two leaders rather
# than inventing one here: each takes the canopy half on its own side of the ridge
# (resolve/roof_catchment.py), so both halves reach a rain garden. A leader at the SOUTH end
# would discharge onto the entry landing and the four cast tiers — the exact discharge the
# garage's own leaders were moved north to avoid, and the reason that paragraph above is
# written the way it is.
#
# ** NO SOFFIT, AND THAT IS THE ONE PIECE THAT DOES NOT CONTINUE. ** `soffit_members` closes
# the overhang from the fascia's inner face back to a WALL face (`wall_face_inset` reads the
# resolved cladding polygons), and this canopy has no wall under either eave — it has a
# header on columns, with open air under it. Declaring a soffit thickness here derived a
# 5'-9 5/8" panel, which is the measure running away rather than a piece anyone would cut.
# An open canopy has nothing to close anyway: the underside between the headers is exposed
# framing by design, and the garage's white aluminium soffit is there to feed a VENTED ATTIC this
# roof does not have. So the tails are exposed, and the fascia and trough on exposed edges
# match the garage's.
#
# ** THE CAPACITY IS THE ONE NUMBER TO WATCH, AND IT STILL CLEARS. ** Each garage slope
# sheds ~290 sq ft; the canopy adds ~80 (13'-4" of horizontal projection over a 6'-0" run),
# so each 3" leader takes ~419 sq ft (plan area, overhang included) against the ~425 sq ft it clears at the 8 in/hr
# design intensity (params/roof_trim.py works the number). Under, but no longer by much:
# lengthening the canopy, or widening the overhang, is what would force a 4" leader.
_CANOPY_EAVE_TRIM = EaveTrim(
    fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),
            FasciaBoard(material="metal-dark-exterior", thickness=inch(1), depth=inch(6))),
    fascia_edges=("east", "west", "south"),
    gutter=EaveGutter(material="metal-dark-kstyle", depth=inch(5), thickness=inch(5),
                      top_drop=inch(0.5), edges=("east", "west"),
                      slope="1/16 in/ft north on both eaves — CONTINUOUS with RF-GARAGE's trough, falling to TR-G-LEADER-E / -W at the garage's north end; no leader at the canopy's south end, which would discharge onto the entry landing",
                      downspout_ref=("TR-G-LEADER-E", "TR-G-LEADER-W")),
    drip_edge=EaveDripEdge(kick=inch(0.75)),
)

# One leader per eave. 3" round, not the house's 4": each slope sheds ~290 sq ft against
# each house eave's 648, and 3" clears ~425 sq ft at the 8 in/hr design intensity
# (params/roof_trim.py works the number) — so the pair is two independent 3" runs, not a 3"
# and a spare. test_drainage_elements.py holds these and the EaveGutter together so a roof
# change that moves a trough fails there instead of leaving a leader hanging beside it.
#
# ** BOTH AT THE NORTH END, AND THAT IS THE FALL, NOT A HABIT. ** This paragraph said
# "both at the SOUTH end" until 2026-09-10 and described both leaders discharging into the
# passage between the house and the garage — the exact opposite of the coordinates eight
# lines below, which have put them at y = 68'-5 7/8" (north of GARAGE_Y_NORTH) since the
# north entry took the south end. The geometry is right and the prose was stale; only the
# prose moved.
#
# North is where they belong. South of the garage is the covered passage, its four cast
# tiers and the entry landing — 290 sq ft of roof per slope discharging onto the one
# walking surface between the two buildings, which freezes. North is the open front yard
# beside the driveway, falling away to the street. `TR-G-LEADER-E` keeps the uid and tag of
# the retired south-east leader rather than being retired with it, because the pipe is the
# same pipe on the same eave; the west leader mirrors it about x=18'-0".
#
# The x/y here are the trough CENTRELINE, 3/4" inboard of each eave edge: the eave edge is
# 16" of overhang off each node line (x = 31'-4" east, 4'-8" west), and the y is the
# north trough end, 16" of overhang north of GARAGE_Y_NORTH plus the same 3/4".
#
# ** THE EAST DROP IS ON THE WALL, NOT UNDER THE OUTLET (2026-09-23). ** Straight down from
# the trough it stood in the turn from walk A into walk B. A gooseneck under the soffit
# brings it to the north wall's cladding face (y = 67'-3 1/2"), 2" off it and 4 1/2" west of
# the NE corner, inside walk A's 12" edge band; pocket FO-WK-A01 beside it is gone.
_GARAGE_LEADER_E = Downspout(
    uid="CGDS01AAAA", tag="TR-G-LEADER-E",
    position=pt(ft(29, 7), ft(67, 7)),          # the drop, on the north wall
    outlet=pt(ft(31, 3.25), ft(68, 5.875)),     # the trough's north end
    # Both absolute. The trough they bracket is derived from the roof plane, so it moves on
    # its own if the roof does; these are the two numbers that have to follow it by hand
    # (re-read 2026-10-08 when the standard-heel trusses dropped the trough 5.75", and
    # 2026-10-31 when the heel moved to the outside face of bearing: 3.269" more).
    top_elevation=ft(6, 9.148),             # inside the trough floor
    bottom_elevation=ft(-1, -6),
    diameter=inch(3), material="metal-dark-kstyle", gutter_ref="RF-GARAGE",
    discharge_ref="RG-E-BASIN",
    # East into RG-E-BASIN, straight from the drop to the west run's mirrored outlet. It
    # passes under walk A, so the inlet sits 7" lower than the west's to keep the crown
    # under the Class 5 base.
    extension=DischargeExtension(
        path=(pt(ft(29, 7), ft(67, 7)), pt(ft(39), ft(68, 5.875))),
        diameter=inch(4), material="pvc-sdr35",
        inlet_invert=ft(-4), outlet_invert=ft(-4, -2)),
)
# No `uid=` on purpose: this file is `# haus: editable`, so `haus fmt` visits it and mints
# an ABSENT uid. It skips `uid=""`, which is why the field is omitted rather than blanked.
# Buried 4" solid PVC west into RG-W-BASIN (params/landscape_gardens.py), ending in a
# pop-up emitter on the basin floor; notes/rain_garden_sizing.md works the fall.
_GARAGE_LEADER_W = Downspout(
    uid="WB6YFR9QB2", tag="TR-G-LEADER-W",
    position=pt(ft(4, 8.75), ft(68, 5.875)),    # north end, clear of the west screen
    top_elevation=ft(6, 9.148),
    bottom_elevation=ft(-1, -6),
    diameter=inch(3), material="metal-dark-kstyle", gutter_ref="RF-GARAGE",
    discharge_ref="RG-W-BASIN",
    extension=DischargeExtension(
        path=(pt(ft(4, 8.75), ft(68, 5.875)), pt(ft(-3), ft(68, 5.875))),
        diameter=inch(4), material="pvc-sdr35",
        inlet_invert=ft(-3, -5), outlet_invert=ft(-3, -11)),
)

# What the supplier's heel must show for the specified 450 lb to stand on the catalog row.
_HEEL_CONDITION = "all five truss-side nails of the tie land in the truss wood at the heel (not the three-nail 2x4 bottom-chord row, Simpson C-C-2021 p.277 fn. 14, 260 lb), nail pattern shown on the supplier's drawing, truss species stated"

ROOFS = [
    # `edge_trim_material` names the coil the FORMED EDGE TRIM is ordered in, which on this
    # roof is the vented ridge cap and nothing else. The field drives the ridge
    # cap and the corner trim (resolve/roof_trim.py::_edge_trim_material); a 16" overhang
    # frames fascia + soffit and no corner trim, so this recolours exactly one member.
    # The fascia is NOT reached by this field — it names its own material on the FasciaBoard
    # above — so the two must be kept in step BY HAND. They are the same coil;
    # change one and change the other, or the cap and the fascia under it drift
    # apart with nothing to catch it.
    Roof(uid="CGRF01AAAA", tag="RF-GARAGE", form=RoofForm.GABLE,
         pitch=Pitch(4, 12), bearing_refs=("W-G-E", "W-G-W"),
         assembly="GARAGE_ROOF", overhang=ft(1, 4), ridge_direction="y",
         # ** THE 6'-0" SOUTH EXTRUSION IS GONE, AND IT WAS NEVER AN OVERHANG. ** The ridge
         # runs north-south, so "south" is a RAKE: `resolve/framing/roof_gable.py` framed it
         # as ladder rake framing, and the backspan is ONE TRUSS BAY -- 24" at this roof's
         # spacing. That resolved to 2x4 outlookers cantilevering 88" off a 24" backspan on a
         # 2x6 barge rafter, with no truss over the passage at all. Conventional practice caps
         # a cantilevered outlooker near 24"; this was about 4x past anything a supplier will
         # seal, and nothing in `checks/` or `engineering/` graded an outlooker.
         #
         # The passage is now RF-BW-CANOPY below: three real trusses spanning 24' between two
         # headers on two columns. This roof stops at its own gable end.
         edge_overhangs=(("south", ft(0)),),
         edge_trim_material="metal-dark-exterior",
         # ** IT RECEIVES THE CANOPY'S N-S SHEAR SINCE 2026-09-29, SO IT IS A DIAPHRAGM. **
         # RF-BW-CANOPY delivers across the joint into this deck's south gable, and the deck
         # carries it to W-G-E / W-G-W by the lever rule — 22 plf of increment against the
         # UNBLOCKED row (notes/canopy_garage_diaphragm.md §3d). No blocking is required, so
         # the drift trusses truss-000/-001 are untouched. Graded on
         # lateral_system/RF-BW-CANOPY, not on an item of its own.
         diaphragm=DiaphragmSpec(
             sheathing_layer="deck",
             fastening='8d common (0.131" x 2 1/2") at 6" o.c. at the boundary and panel edges, 12" o.c. in the field; UNBLOCKED, Case 1',
             source="AWC SDPWS-2015 Table 4.2C (unblocked), Column B (wind), Structural I, 8d common, 2in nominal framing, 3/8in minimum nominal panel thickness (this 19/32in deck exceeds it), 6in nails at the boundary and supported edges, Case 1: v_w 670 plf nominal; x 0.92 SPF (fn. 2, G 0.42) / 2.0 ASD (4.2.3) = 308.2 plf. Read in the AWC SDPWS-2015 with Commentary, Ch. 4 (2026-11-23); G_a 7 kip/in is the row's plywood value",
             unit_shear_asd_plf=308.2,
             apparent_stiffness_kips_per_in=7.0,
             blocked=False,
             chords="the 2x6 double top plates of W-G-E and W-G-W, lapped per R602.3.2",
             chord_member="2x6", chord_plies=2,
             collector_refs=("W-G-E", "W-G-W"),
         ),
         # ** THE GARAGE'S UPLIFT IS AN IRC R802.11 READ (decision 24, 2026-11-23). ** The
         # table is indexed by exactly what this roof has: Exposure B, 24" o.c., a 24' truss
         # span (23.93' reads the 24' column; the engine rounds UP, never interpolates), 115 mph,
         # pitch under 5:12: **178 lb per connection** (2018 IRC Table R802.11 as adopted in
         # Minnesota, read on UpCodes 2026-11-23 and equal to `wind_tables`). Its footnotes:
         # 33 ft mean roof height (this is ~12 ft), overhang up to 24" (this is 16"), a 15 psf
         # roof+ceiling dead allowance (10 psf top + 6 psf ceiling), full corner-zone value kept.
         # The tie is the H2.5A the derived rule lands on the SPF plates: 615 lb SPF/HF, five
         # 0.131x2-1/2 nails each side (Simpson C-C-2021 p.277 H/TSP, read 2026-11-23; ESR-2613
         # and C-C-2024 p.288 agree). Simpson's fn. 14 row for a 2x4 BOTTOM chord reached by only
         # three nails is 260 lb: still over 178, and the order asks all five into the heel.
         published_uplift=(
             PublishedCapacity(
                 source="IRC 2018 Table R802.11 (Minnesota 2020 code); Simpson Strong-Tie C-C-2021 p.277, H/TSP, H2.5A row",
                 table="the truss heel tie at both bearings; H2.5A, SPF/HF, uplift 615 lbf (160); R802.11 Exposure B, 24in o.c., 24ft span, 115 mph, pitch < 5:12: 178 lb per connection",
                 member="H2.5A",
                 capacity_lb=615.0,
                 demand_lb=178.0,
                 spacing=inch(24),
                 wind_speed_mph=115.0,
                 exposure="B",
                 condition="five 0.131x2-1/2in nails to the truss heel and five to the double top plate; all five truss nails in the heel (fn. 14's 3-nail 2x4 bottom-chord row is 260 lb, also over 178); R802.11 fn. b's 15 psf dead allowance covers 10 psf roof + 6 psf ceiling; mean roof height < 33ft; overhang 16in < 24in"),
         ),
         # The order's reactions (decision 20): 450 lb net uplift per heel on every truss, the
         # criteria S-001 prints; the H2.5A is graded against it in `structural.truss_reactions`.
         specified_reactions=(
             SpecifiedReaction(
                 member="*", bearing="W-G-W", uplift_lb=450.0, connector="H2.5A",
                 truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0,
                 design_uplift_lb=178.0, heel_condition=_HEEL_CONDITION,
                 bottom_chord_dead_psf=6.0,
                 basis="the canopy's 450 lb/heel, one truss for both roofs; design uplift is the R802.11 read, 178 lb",
                 deflection=("L/240 snow", "L/180 total")),
             SpecifiedReaction(
                 member="*", bearing="W-G-E", uplift_lb=450.0, connector="H2.5A",
                 truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0,
                 design_uplift_lb=178.0, heel_condition=_HEEL_CONDITION,
                 bottom_chord_dead_psf=6.0,
                 basis="the canopy's 450 lb/heel, one truss for both roofs; design uplift is the R802.11 read, 178 lb",
                 deflection=("L/240 snow", "L/180 total")),
         ),
         eave_trim=_GARAGE_EAVE_TRIM),
    # The passage canopy is its own `Roof` for a takeoff reason: `roof_ceiling_area_m2` bills off
    # the bearing footprint, so extending RF-GARAGE would order R-38 and a gypsum ceiling over
    # an open bay. CANOPY_ROOF is GARAGE_ROOF's structure with neither.
    #
    # Lateral: the deck is continuous across the garage's south wall line and delivers into
    # RF-GARAGE (six LSTA24, `DiaphragmSpec.delivers_to`); W-BW-SCREEN is also graded at 100%
    # of N-S (the double envelope, notes/canopy_garage_diaphragm.md §4). All four posts are
    # pinned KDAT under `EAST_POST_SYSTEM = "kdat"`; they resist no storey shear.
    #
    # It bears on BEAMS (resolve/roof_bearing.py). BM-BW-RW/RE top out at +7'-4", the same plate elevation as
    # W-G-W/W-G-E, so the two roof planes are one plane.
    # The eave overhang is RF-GARAGE's 1'-4" plus 3 3/16": the headers' axes are their
    # centrelines on the garage's truss bearing lines (2026-10-31), 3 3/16" inboard of the
    # garage walls' sheathing-plane axes behind the 7/16" ZIP (2026-11-18), so both eaves
    # still land on one fascia line.
    Roof(uid="YX2GDZJMBV", tag="RF-BW-CANOPY", form=RoofForm.GABLE,
         pitch=Pitch(4, 12), bearing_refs=("BM-BW-RW", "BM-BW-RE"),
         assembly="CANOPY_ROOF", overhang=ft(1, 7.1875), ridge_direction="y",
         # ** THE DECK IS A DECLARED DIAPHRAGM SINCE 2026-09-19, AND THAT IS A DESIGN
         # DECISION WITH PARTS IN IT. ** Until it was, the paragraph above was true twice
         # over: this roof's sheathing tied two structures together and carried none of the
         # canopy's own shear anywhere, because no chord and no collector had been drawn.
         # `engineering/roof_moment` therefore put the whole frame shear on the two cast
         # columns and credited W-BW-SCREEN with nothing.
         #
         # What this declaration buys is the load path IBC 2018 §1604.4 asks for: the deck
         # carries shear to BOTH lines and the split is computed from their rigidities.
         # What it COSTS is three parts that have to be built and are now graded rather
         # than assumed — blocking at every panel edge (an unblocked deck is held to 3:1
         # and this one is 4:1 across its 24' span), a continuous chord at each end, and a
         # collector at each header. `lateral_system/RF-BW-CANOPY` grades all three, and
         # AN-BW-ROOF has to carry the blocking and the chord splice onto the drawings.
         diaphragm=DiaphragmSpec(
             sheathing_layer="deck",
             fastening='8d common (0.131" x 2 1/2") at 6" o.c. at the boundary and at every panel edge, 12" o.c. in the field; panel edges BLOCKED with bevelled 2x4 on-edge blocking between the trusses',
             # The row is quoted for 15/32" and this deck is 19/32": thicker sheathing at the
             # same schedule is not weaker. G_a is taken at the SOFT end of the band on
             # purpose — a softer deck is the one more likely to read FLEXIBLE, which hands
             # the cast columns the larger share and is the direction that does not flatter
             # the member this whole calculation exists to grade.
             source='AWC SDPWS-2015 Table 4.2A (blocked), Column B (wind), Structural I, 8d common, 2in nominal framing, 3/8in minimum nominal panel thickness (this 19/32in deck exceeds it), nails at 6in on boundaries and continuous edges and 6in at other edges, Case 1: v_w 755 plf nominal; x 0.92 SPF (fn. 2, G 0.42) / 2.0 ASD (4.2.3) = 347.3 plf. Read in the AWC SDPWS-2015 with Commentary, Ch. 4 (2026-11-23); G_a 12 kip/in sits between the row\'s 11 (ply) and 14 (OSB)',
             unit_shear_asd_plf=347.3,
             apparent_stiffness_kips_per_in=12.0,
             blocked=True,
             # N-S wind: the first and last CANOPY truss (y 37.333 and 41.333, 4.0 ft apart),
             # whose 2x4 top chord runs the full 24' between the headers and splices once at
             # the peak. The chord pair is what the drawing builds: the deck bridges on to the
             # garage's gable truss (8d at 6", no break), but naming it as the north chord
             # would make a garage truss carry a canopy force through a nailed deck edge.
             # Force: V L / (8 d) over the screen-to-east-end-strap span (§8b). E-W wind:
             # BM-BW-RW and BM-BW-RE themselves, 5-1/2x11-7/8 glulam each, many times this
             # section; quoting the 2x4 for both axes is the conservative half of that pair.
             chords="N-S: the first and last canopy trusses' 2x4 top chords, 4.0ft apart, continuous 24ft with one plated splice at the peak; the splice carries the chord force in tension, `chord_force_y` on lateral_system/RF-BW-CANOPY, and every canopy truss is ordered for it. E-W: the 5-1/2x11-7/8 glulam headers BM-BW-RW/-RE, whose chord force (the open front's 2,064 lb-ft couple over the headers' 23ft 5-1/4in) is graded on lateral_system/RF-BW-CANOPY. The 2x4 is quoted for both. The splice slip is not a truss-order input: both N-S paths are graded at 100% so the rigid/flexible split never enters a ratio",
             chord_member="2x4", chord_plies=1,
             chord_splice_slip=inch(0.03),  # the `cast` variant's deflection only (C-8)
             collector_refs=("BM-BW-RW", "BM-BW-RE"),
             collector_blocking=(
                 CollectorBlocking(
                     collector="BM-BW-RW",
                     stock="2-2x8",
                     material="spf",
                     flush="inboard",
                     fastening="2-ply SPF 2x8 solid blocking, laminated with 8d common HDG, two near each end and 12in o.c.; bevel top to deck, seat on header, east face flush with the glulam's east face and every LTP4Z. One LS30Z at each truss end, six 0.148x1.5in HDG nails per angle, three per leg, on clear chord or heel wood and never through a truss plate; fully nailed deck restrains rotation. Each LTP4Z: 12 0.131x1.5in HDG nails, six into block and six into glulam, direct to wood. Deck: 8d common HDG at 6in boundary spacing.",
                 ),
                 CollectorBlocking(
                     collector="BM-BW-RE",
                     stock="2-2x8",
                     material="spf",
                     flush="inboard",
                     fastening="2-ply SPF 2x8 solid blocking, laminated with 8d common HDG, two near each end and 12in o.c.; bevel top to deck, seat on header, west face flush with the glulam's west face. One LS30Z at each truss end, six 0.148x1.5in HDG nails per angle, three per leg, on clear chord or heel wood and never through a truss plate; fully nailed deck restrains rotation. In the joint bay one LTP4Z (CN-BW-EAVE-E) joins the block to the glulam, 12 0.131x1.5in HDG nails, six per member: the east chord force reaches CN-BW-JOINT-7 only through it. Deck: 8d common HDG at 6in boundary spacing.",
                 ),
             ),
             # 45in horizontal = 47.434in on the 4:12 slope, within a standard 48in sheet.
             # Set out from the ridge; cut panels to fit with 1/8in gaps.
             panel_edge_blocking=PanelEdgeBlocking(
                 stock="2x4",
                 material="spf",
                 module=ft(3, 9),
                 toenails_each_end=3,
                 fastening="Three 8d common 0.131x2.5in HDG toenails at each block end into the truss top chord, clear of truss plates. The deck's 6in edge nailing carries the shear through the block. Blocks continue into RF-GARAGE's first bay, where the canopy's first sheet course ends.",
             ),
             # ** THE CANOPY BRACES OFF THE GARAGE (owner, 2026-09-29, option A). ** The east
             # posts are pinned in two of the three EAST_POST_SYSTEM variants, so the deck
             # hands its shear across the joint: E-W to W-G-S through RF-GARAGE's gable
             # frame, N-S through RF-GARAGE to W-G-E / W-G-W. Every part below is graded at
             # 100% on lateral_system/RF-BW-CANOPY (notes/canopy_garage_diaphragm.md).
             delivers_to=DiaphragmDelivery(
                 roof="RF-GARAGE",
                 lines=(
                     ReceivingLine(wall="W-G-S", unit_shear_asd_plf=182.5, apparent_stiffness_kips_per_in=11.0, source="AWC SDPWS-2015 Table 4.3A, wood structural panels - sheathing, 7/16in (the taped ZIP) with 8d at 6in edges: v_w 670 plf nominal x 0.92 SPF (fn. 3, G 0.42) / 2.0 = 308 plf ASD; carried at 182.5 plf and G_a 11 (the row reads 15 OSB), unchanged from the 5/8in CDX reading"),
                     ReceivingLine(wall="W-G-E", unit_shear_asd_plf=182.5, apparent_stiffness_kips_per_in=11.0, source="AWC SDPWS-2015 Table 4.3A, wood structural panels - sheathing, 7/16in (the taped ZIP) with 8d at 6in edges: v_w 670 plf nominal x 0.92 SPF (fn. 3, G 0.42) / 2.0 = 308 plf ASD; carried at 182.5 plf and G_a 11 (the row reads 15 OSB), unchanged from the 5/8in CDX reading"),
                     ReceivingLine(wall="W-G-W", unit_shear_asd_plf=182.5, apparent_stiffness_kips_per_in=11.0, source="AWC SDPWS-2015 Table 4.3A, wood structural panels - sheathing, 7/16in (the taped ZIP) with 8d at 6in edges: v_w 670 plf nominal x 0.92 SPF (fn. 3, G 0.42) / 2.0 = 308 plf ASD; carried at 182.5 plf and G_a 11 (the row reads 15 OSB), unchanged from the 5/8in CDX reading"),
                 ),
                 joint_refs=("CN-BW-JOINT-1", "CN-BW-JOINT-2", "CN-BW-JOINT-3", "CN-BW-JOINT-5", "CN-BW-JOINT-6", "CN-BW-JOINT-7"),
                 joint_nailing=JointNailing(
                     stock="2-2x6",
                     material="spf",
                     continuous_deck=True,
                     strap_nails_each_end=6,
                     rated_strap_nails_each_end=9,
                     nail_group_inset=inch(4.5),
                     fastening="2-ply SPF 2x6 longitudinal nailers, laminated with 8d common 0.131x2.5in HDG nails two near each end and 12in o.c. between, staggered; bevelled to the deck, between existing truss faces on each side of the garage gable. The two end stations use the canopy collector blocks on the south side. One LS30Z at each nailer end, six 0.148x1.5in HDG nails, three per leg, side grain, never through a truss plate; fully nailed deck restrains rotation. LSTA24 direct to wood BEFORE deck: six outermost 0.148x2.5in HDG nails per leg, 12 total, one hole line in each ply; omit the middle six holes; >=2-3/8in wood end distance and >=3/4in edge distance. Field-verify that the six outermost holes start >=4-1/2in from the strap centre. Deck to each nailer: two rows 8d common HDG at 3in o.c., one row per ply 1/2in from its outer face and clear of the strap, staggered, 3/8in from the nailer ends. Keep deck panels continuous across the garage gable; no sheathing break at this line, 8d at 6in into gable top chord.",
                     source="canopy_garage_diaphragm.md §3b: Simpson C-C-2021 p.269 LSTA table (LSTA24 1235lb in both DF/SP and SPF/HF, 18 nails; LSTA15 955lb SPF/HF, 12 nails); LSTA24 1235lb x 12/18 = 823.3lb installed; C-C-2026 p.313 (LS30 six 0.148x1.5in nails); AWC NDS 2018 12.3.1 nail yield for the deck-to-nailer transfer, one 3in row credited, 8d common through 19/32in Structural I (G 0.50) into SPF (G 0.42)",
                 ),
                 plate_clip_refs=("CN-BW-GCLIP-1", "CN-BW-GCLIP-2", "CN-BW-GCLIP-3", "CN-BW-GCLIP-4", "CN-BW-GCLIP-5", "CN-BW-GCLIP-6", "CN-BW-GCLIP-7"),
                 open_front=True,
                 differential_movement="the canopy's north line (PT-BW-RNE, PT-BW-GW) bears on the garage's own -7ft 0in plane and its south line on the house-side -9ft 9-7/16in plane; the headers are simple spans between them, so a differential rotates each as a rigid body. Tolerance 3/16in (L/360 of the 5.72ft header), what the H2.5ASS ties and the LSTA24 strap line take without distress. The soil is presumed; a soils report predicting more reopens canopy_garage_diaphragm.md §8",
             ),
         ),
         # ** NEITHER END OF THIS ROOF IS A GABLE END, AND ONE OF THEM LOOKS LIKE ONE. **
         # A gable-end frame is plated with verticals at stud spacing and no engineered web
         # joints, and it is supported continuously by the wall under its bottom chord; it
         # does not span. The SOUTH end has nothing under it at all -- 24' between BM-BW-RW
         # and BM-BW-RE over the open passage -- and the engine derives that on its own.
         # The NORTH end it cannot: that station lands on W-G-S's plate, which is a real
         # wall and the wrong building's. Saying so here is what keeps the canopy carrying
         # its own gravity to its own piers (notes/north_entry_structure.md Sec 1a), and it
         # is also what drops the truss that used to stand 1 1/2" off the garage wall --
         # right where the fire/draft closure and the south cladding want a clear plane.
         # The current deck bridges 1'-11 3/8" from the last canopy truss to RF-GARAGE's
         # gable (resolved geometry, 2026-10-28). That last bay's sheathing lands on the
         # garage's gable truss, so canopy deck load does cross: half that bay over 24 feet,
         # ~1,960 lb under 73.7 psf drift snow plus 10 psf dead load. It lands on a
         # frame bearing continuously on W-G-S, so it spreads to ~82 plf on a 2x6 wall already
         # carrying half a garage bay -- trivial, but real. Sec 1a's "never gravity" is about
         # the STRAP line, not the deck edge; the drawings say so.
         gable_ends=(),
         # ** 450 lb NET UPLIFT PER HEEL IS SPECIFIED, NOT WAITED FOR (decision 20). ** The
         # widest truss (2.0ft x 13.33ft = 26.7 sf) takes the engine's uplift surrogate,
         # 16.832 psf (north_entry_piers.md §8), as 449 lb gross with no dead relief, 289 lb net
         # of 0.6D (6 psf): the design uplift below. The H2.5ASS is graded on the SPF column
         # (the supplier's truss is SPF, weaker than the SP header) at 615 lb, which holds
         # ONLY if all five truss-side SSA8D nails land in the truss: Simpson C-C-2021 p.277
         # fn. 14 gives 260 lb for three nails into a 2x4 bottom chord, and 289 > 260. So the
         # heel is NOT closed until the supplier's drawing shows the five nails
         # (`structural.truss_reactions` says so, UNKNOWN). The canopy is an open structure, so
         # it is NOT an R802.11 read; it keeps its engineered wood_roof_post uplift.
         specified_reactions=(
             SpecifiedReaction(
                 member="*", bearing="BM-BW-RW", uplift_lb=450.0, connector="H2.5ASS",
                 truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0,
                 design_uplift_lb=289.0, heel_condition=_HEEL_CONDITION,
                 basis="the engine's 16.832 psf on the widest truss, 449 lb gross",
                 deflection=("L/240 snow", "L/180 total")),
             SpecifiedReaction(
                 member="*", bearing="BM-BW-RE", uplift_lb=450.0, connector="H2.5ASS",
                 truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0,
                 design_uplift_lb=289.0, heel_condition=_HEEL_CONDITION,
                 basis="the engine's 16.832 psf on the widest truss, 449 lb gross",
                 deflection=("L/240 snow", "L/180 total")),
         ),
         # The bearing run is post face to post face less 3/4" at the south (2026-10-28).
         # The deck edges do not move: north oversails 6 1/8" to meet the garage, south
         # stays 7 3/8" off the house cladding, 5/8" past the flush beam ends. Keep the
         # house gap OPEN: independent movement, no closure.
         edge_overhangs=(("north", ft(0, 6.125)), ("south", ft(0, 1.375))),
         edge_trim_material="metal-dark-exterior",
         eave_trim=_CANOPY_EAVE_TRIM),
]

# --- NO SOUTH-SLOPE SNOW RETENTION, AND THAT IS EARNED (2026-09-07) ----------------------
#
# The former six-rail south-slope system was removed because south is a rake. The separate
# east-eave entrance pair is authored by params/breezeway.py, with supplier-sized rail/clamp
# layout; north leaders keep meltwater off the east tiers.

ALARMS = [
    # A garage gets a *heat* detector, not smoke: exhaust, dust and outdoor-swing temps would
    # nuisance-trip a smoke head, which is why R315 asks for CO coverage adjacent to the
    # garage rather than a smoke alarm inside it. On CKT-LT-GARAGE's unswitched hot (the garage
    # subpanel, 2026-11-14; CKT-LT-BACKUP before, which would have been a second supply under
    # 225.30): R314.4 wants an unswitched circuit and the GFCI CKT-RC-GARAGE is wrong for it.
    # In an outage it rides its own battery; a wired interconnect to the house would cross
    # buildings, so it stands alone unless a wireless interconnect is chosen.
    Alarm(uid="CGA701AAAA", tag="AL-G-HEAT", kind=AlarmKind.HEAT,
          type_ref="ED-T-ALARM-HEAT-KIDDE", room="RM-GARAGE",
          circuit="CKT-LT-GARAGE"),
]

# --- service-door stair (ST-G-SERVICE) --------------------------------------------------
#
# Five risers from the garage slab at -2'-10" up to D-G-SERVICE's threshold crest at +1.28"
# (its schematic sill envelope; MMI publishes no section), 5 x 7.06" on 11" treads at 3'-0"
# wide. Five concrete `Slab`s were the flight once (SL-G-STEP-0..4 in params/foundations.py).
# Cut the risers from the INSTALLED threshold. ** NO TOP LANDING SINCE 2026-10-13. ** The door
# swings out, so R311.7.6's exception applies (code.R311_7_6_door_at_stair_head grades it) and
# the head riser stands against W-G-S's gyp face under the threshold.
#
# PRESSURE-TREATED WOOD, not concrete (owner choice): KDAT southern yellow pine, kiln-
# dried after treatment so it is stable enough to cut and fit like framing. The garden's
# beams and the breezeway already use it (BEAM_KDAT / POST_KDAT), so it is the house's
# established exterior-wood answer. Where the stringers land on the garage slab they need a
# capillary break — a strip of the same 10-mil under-slab retarder, which is on site anyway.
# PT stops the fungus that follows wicked water; it does not stop the wicking.
#
# `Stair` used to take its rise from a pair of storey elevations through a FloorOpening in
# the storey above, and this is a step-down *within* one
# storey with no floor to open. `floor_opening` is optional now and `base_elevation` /
# `top_elevation` state the rise directly. That is what puts the flight in front of
# `structural.stair_riser_uniformity` and `code.R311_7_8_handrail`, neither of which could
# see a stack of slabs, and what RL-G-SERVICE below is the answer to.
#
# The elevations are literals because this file is `# haus: editable` and may hold only
# literals; -2'-10" is `params/foundations.SITE_GRADE`, which `plan/site.py` repeats as
# `Site.grade` and `plan/manifest.py` asserts the two agree. `start` is the foot of the
# flight — W-G-S's gyp face at 43'-9 3/8", plus the 3/4" head riser board that stands
# against it, plus 4 x 11" of tread = 47'-6 1/8" (50'-10 3/8" under the retired landing) —
# and it climbs south (`run_reversed`) to the threshold. The y literals below move with
# GARAGE_Y_SOUTH.
#
# ** THE STRINGER HEADS SEAT ON THE STEM, NOT A HEADER. ** The stem's finished face stands
# 4 7/8" proud of W-G-S's gyp at -1'-0", 6.4" under the top tread, and the inner 1 3/4" of
# that ledge is the ICF core (the rest is interior EPS and board, trimmed back under each
# head). Each stringer bears on the core through a stainless shim pack (STAIR_SEATS); the hand
# check and the field kick-out anchor are in notes/garage_service_door_outswing.md §3.
#
# ** x=6'-11 5/8" IS THE STEM'S FINISHED FACE, AND THE FLIGHT IS FLUSH TO IT (2026-09-11). **
# The ICF stem `W-GF-W` is 11" thick off the node line at x=6'-0" and carries a 5/8" board on
# its inside face from grade up (GARAGE_ICF_6's `gwb-stem`), so the finished face is
# 6'-11 5/8". The framed wall above the stem
# is thinner — its gyp face is at 6'-6 3/4" — which leaves a 4 7/8" ledge on the stem top at
# -1'-0", accepted as-is (owner). The same ledge runs along W-G-S under the head.
#
# 11" treads with NO nosing, which keeps the run at the 3'-8" the four slabs occupied and
# leaves an 11" going against R311.7.5.2's 10" minimum. A nose would shorten the run and buy
# nothing here.
STAIRS = [
    Stair(uid="X99TD38ZS3", tag="ST-G-SERVICE",
          from_storey="garage", to_storey="garage",
          # D-G-SERVICE's interim crest: 1" sill on its 0.2835" seat (pan + plate fall). The
          # foot stands on the falling SL-G-FLOOR, read where the first riser lands.
          foot_on="SL-G-FLOOR", top_elevation=inch(1.2835),
          width=ft(3), start=pt(ft(6, 11.625), ft(47, 6.125)),
          run_direction="y", run_reversed=True,
          tread_depth=inch(11), nosing_depth=inch(0),
          tread_material=TREX_ENHANCE_BASICS.tag,
          tread_thickness=TREX_ENHANCE_BASICS_DECK_LAYER.thickness,
          stringer_spacing=TREX_ENHANCE_BASICS_STAIR_SUPPORT_SPACING,
          top_protection="butyl-tape",
          # Closed KDAT risers stay independent of the thinner composite wear boards.
          riser_thickness=inch(0.75),
          foot_cleat="2x4",
          material="kdat"),
]

# Each stringer head seats on the stem core, 1 3/4" of concrete inside W-G-S's gyp face, on a
# stainless shim pack: the house's wood-on-concrete seat (a drained standoff, never a gasket)
# and the capillary break. It is also what tells structural.member_in_masonry the stringer's
# end in the core is a seat cut, not a burial. x is each stringer's centreline.
STAIR_SEATS = [
    Connector(uid="1P13EB3SE6", tag="CN-G-STR-SEAT-W", kind=ConnectorKind.BEARING_STANDOFF,
              position=pt(ft(7, 0.375), ft(43, 10.25)), elevation=ft(-1),
              size="SS316-SHIM-35", connects=("ST-G-SERVICE", "W-GF-S1")),
    Connector(uid="GSTRSEAT01", tag="CN-G-STR-SEAT-1", kind=ConnectorKind.BEARING_STANDOFF,
              position=pt(ft(7, 8.625), ft(43, 10.25)), elevation=ft(-1),
              size="SS316-SHIM-35", connects=("ST-G-SERVICE", "W-GF-S1")),
    Connector(uid="GSTRSEAT02", tag="CN-G-STR-SEAT-2", kind=ConnectorKind.BEARING_STANDOFF,
              position=pt(ft(8, 5.625), ft(43, 10.25)), elevation=ft(-1),
              size="SS316-SHIM-35", connects=("ST-G-SERVICE", "W-GF-S-DR")),
    Connector(uid="GSTRSEAT03", tag="CN-G-STR-SEAT-3", kind=ConnectorKind.BEARING_STANDOFF,
              position=pt(ft(9, 2.625), ft(43, 10.25)), elevation=ft(-1),
              size="SS316-SHIM-35", connects=("ST-G-SERVICE", "W-GF-S-DR")),
    Connector(uid="SPB72B0ZDN", tag="CN-G-STR-SEAT-E", kind=ConnectorKind.BEARING_STANDOFF,
              position=pt(ft(9, 10.875), ft(43, 10.25)), elevation=ft(-1),
              size="SS316-SHIM-35", connects=("ST-G-SERVICE", "W-GF-S-DR")),
]

# R311.7.8 wants a handrail on any flight of four or more risers, and this one has five.
# Nothing was asking for it while the flight was five slabs, because both handrail rules
# iterate `model.stairs`.
#
# ** WALL-MOUNTED ON W-G-W SINCE 2026-09-11. ** The flight is flush to the west stem, so the
# rail is brackets into the framed wall above it, the way `RL-M-HANDRAIL-W` in
# plan/storeys/main.py is. `mount="wall"` makes the resolver emit wall hardware instead of a
# 36" post on each tread: an end-plate return at each end and, at `post_spacing=38.5"`, one
# bracket between. None lands on a stud, so each takes a band, BK-G-W-RAIL-TOP / -MID / -FOOT
# (plan/backing.py) — move this path and move all three.
# The rail centreline at x=6'-9 1/8" is 2 3/8" off the wall's gyp face at 6'-6 3/4": the
# 1 1/2" clearance R311.7.8.2 wants plus the bar's own 3/4" radius, with 1/8" to spare. It
# hangs over the stem ledge, 2 1/2" clear of the flight's west edge at 6'-11 5/8". Both ends
# return to the wall.
#
# It was post-mounted on the west side of a flight standing in the open at x 8'-6"..11'-6"
# (2026-09-07 to 2026-09-11), and before that ran x 5'..8' under a landing at 6'-6"..9'-6",
# a stale offset nothing graded. `serves_stair` rakes the rail along the nosing line and the
# rail tops out 36" above it, inside R311.7.8.1's 34"-38". The door swings out, so no leaf
# reaches this rail.

RAILINGS = [
    Railing(uid="CX7KN0MZE0", tag="RL-G-SERVICE", type_ref="RAILING-INT-ALUM-HANDRAIL",
            # 3/16" east of 9 1/8": the 1.9" aluminum rail sits 0.2" closer to W-G-W than the
            # old 1.5" rail, and R311.7.8.2 needs 1 1/2" clear (1.42" at 9 1/8").
            path=(pt(ft(6, 9.3125), ft(47, 6.125)), pt(ft(6, 9.3125), ft(43, 10.875))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36),
            base_elevation=ft(-2, -10), post_spacing=inch(38.5), post_size="2x2",
            rail_count=1, mount="wall", assembly="RAILING_DARK_METAL",
            role="handrail", serves_stair="ST-G-SERVICE", top_height=inch(36),
            graspable_profile="1.9in round — Type I",
            start_termination="wall_return", end_termination="wall_return"),
]

# ** THE TRUSS ORDER, FOR BOTH ROOFS (2026-09-30; one truss since 2026-10-31). ** `rafter/RF-BW-CANOPY`, `rafter/RF-GARAGE`,
# `structural.truss_reactions` and `uplift_capacity` stay UNKNOWN until the fabricator's SEALED
# drawings exist; this is what the order has to ask for so they can close. When they arrive:
# author `Roof.published_reactions` on both roofs and record the component seal in
# engineering.toml (notes/canopy_west_band.md §9, canopy_garage_diaphragm.md §10).
TRUSS_ORDER = [
    Annotation(uid="7FTJXBJ6NP", tag="AN-G-TRUSS-ORDER", position=pt(ft(18), ft(55)),
               text="TRUSS ORDER — RF-GARAGE and RF-BW-CANOPY, one fabricator, SEALED component design and reaction schedule. ONE truss for both roofs: 4:12 2x4 fink at 24in o.c., span 23ft 11-1/8in out to out of bearing with the bottom chord across the full 5-1/2in bearing at both ends (garage 2x6 plates; canopy glulam headers on the same lines), 1ft 4-5/8in tails both ends, STANDARD HEEL 3-15/16in measured at the OUTSIDE FACE OF BEARING (top-chord plumb depth 3-11/16in + 1/4in butt cut), no raised or energy heel. (1) A reaction at EVERY bearing, gravity and uplift, stating its basis: ground snow 50 psf, flat 42 psf balanced, the roof-step DRIFT surcharge of 50 psf peak over 9.8ft off the house gable (ASCE 7-16 §7.7), wind V_ult 115 mph Exposure B Risk Category II, 10 psf dead. (2) DRIFT TRUSSES: all three canopy trusses and RF-GARAGE's two southernmost (truss-000/-001) carry the drift case, not ground snow. (3) The canopy's SOUTH-END truss stands at the open south edge with no wall under it: design it for the out-of-plane wind on the gable-end triangle (2.22ft x 26.67ft, 16.8 psf ASD) braced at the deck, and say how it is braced. (4) The N-S diaphragm CHORD: the first and last canopy truss (4.0ft apart) are the deck's chords; order EVERY canopy truss for 764 lb of top-chord axial force (V L / 8 d, lateral_system/RF-BW-CANOPY `chord_force_y`) in tension in one and compression in the other, in addition to gravity, with the peak splice carrying it in tension. No splice-slip value is asked for. (5) MAX NET UPLIFT 450 lb at EVERY heel, both roofs (specified; state yours at or under it), and STATE THE TRUSS SPECIES. Heel ties are H2.5ASS stainless on the canopy, nailed with SSA8D stainless RING-SHANK nails, five to the truss and five to the header (smooth-shank stainless is a 440 lb tie), and H2.5A on the garage; ALL FIVE truss-side nails must land in the truss wood at the heel and the drawing must show the pattern (three nails into a 2x4 bottom chord is a 260 lb tie, under the canopy's 289 lb design uplift). The truss chord's own bearing on the glulam headers and garage plates is yours to check. The supplier's reaction schedule is checked against the TRUSS CRITERIA SCHEDULE on S-001. (6) PERMANENT BRACING per BCSI-B3: show every web continuous lateral restraint and its diagonal brace, and the gable-end bracing at RF-GARAGE's north gable (W-G-N, over the 16ft overhead door) and south gable; state whether the 5/8in gypsum ceiling is relied on as bottom-chord restraint"),
]

# `Door` and `DoorType` carry no hardware field, so the stop is a drawing note (2026-10-13).
SERVICE_DOOR_HARDWARE = [
    Annotation(uid="GTREXSPEC1", tag="AN-G-COMPOSITE-DECKING", position=pt(ft(8), ft(44)),
               text="FS-BW-FLOOR, FS-SG-PORCH and ST-G-SERVICE: TREX ENHANCE BASICS, actual 0.94 x 5.5in square-edge, color TBD. Service treads: four 36 x 11in assemblies, each front 5.5in + 1/4in gap + rear rip 5.25in; five KDAT stringers <=9in o.c., EACH on a 316 stainless stem seat. BUTYL TAPE all deck framing tops and stepped stringer cuts; field-treat wood cuts. Both decks and treads: 316 stainless Cap-Tor xd #10 x 2-3/4in, TWO per board at EVERY support, flush; support all board ends. Retain KDAT rough sill under sloped pan, 1/2in open drainage gap, no board through doorway. See notes/composite_decking.md"),
    Annotation(uid="VJDMQAGNCA", tag="AN-G-SERVICE-DOOR", position=pt(ft(8, 1), ft(42, 6)),
               text="D-G-SERVICE: MMI Z0364688R stock 32x80 six-panel insulated steel RH OUTSWING, 6-9/16 composite frame, factory fixed sill/seals/NRP hinges. West hinges; black exterior/white interior. Frame published RO 34x81.5, x=81..115in. Header (3) 2x4 on edge, tight under the top plates, flush outside, 1in packing inside. Plumb/square the prehung unit in the RO; hinge pivot must sit 1/2..2in from the west RO edge (flush hits the brick base). Schlage BE365 622 keypad deadbolt, F10 LAT 622 passage lever, StrikeMaster II Pro strike reinforcement (A-601 hardware). Mechanical overhead stop-only SET AT 87deg (clears the slat band); no attachment to brick. HTT4 on the EAST face of the double full-height east kings (x=119.5in, in the stud bay, never the reveal), (18) 0.148x1.5in nails, seat on the sill over a cast-in SSTB16 at x=120 13/16in, y=523 1/8in, embedment line z=-12in; one #4x50.5in bar 4in below pour top (Simpson C-C-2026 pp. 43, 63). Support factory sill continuously on KDAT under the sloped pan; leaf/sweep >=1in above deck. Set stair risers from installed threshold. Keep stair-to-threshold arrangement; AHJ approval remains required. See notes/garage_service_door_outswing.md"),
]

ELEMENTS = [*NODES, *WALLS, *OPENINGS, *ROOMS, *ROOFS,
            _GARAGE_LEADER_E, _GARAGE_LEADER_W, *ALARMS, *STAIRS, *RAILINGS,
            *STEM_TOP_Z_FLASHING, *TRUSS_ORDER, *SERVICE_DOOR_HARDWARE, *STAIR_SEATS]
