# haus: editable
# Main floor — 36'x36' at sheathing, 16" o.c. module, east half open living (WP3.1).
# Exterior walls: EXT_2X6, sheathing exterior face on the 0/36 lines.
# Bearing lines: west wall, center N-S wall (x=18), east wall (18' I-joist spans, E-W).
# Windows follow the RO ladder (preferences.toml [framing]), which is arithmetic on the
# 16" module and a 1.5" stud — each rung is how wide the RO can get before it costs one
# more stud line. WT-1424 (14") fits one bay unbroken, RO on a BAY CENTRE, no header at
# all. Every wider family breaks exactly one stud and centres on a STUD LINE: 30" is the
# nonbearing cap (32" - 1.5" = 30.5" clear, no jacks under a R602.7.4 flat 2x4 header),
# 27" the bearing cap (the same 30.5" less a jack each side = 27.5", R602.7.5). The 3"
# between the two caps IS the pair of jacks. The south 30" units stand in BEARING gable-end
# walls on a jack each side: accepted in preferences.toml.
from library.doors import DT_INT_CLOSET24
from ..ar_gypsum_band import AR_LOWER_BAND, AR_LOWER_BAND_ON_SLAB
from ..doorway_transitions import BEDROOM_ZBAR, D_M_BED2_SADDLE
from typehaus import (
    Alarm,
    AlarmKind,
    Beam,
    BookcaseDoorSpec,
    Connector,
    ConnectorKind,
    Door,
    DoorType,
    FramingSpec,
    FloorHeat,
    FloorOpening,
    FloorOpeningLid,
    FloorOpeningPurpose,
    Layer,
    LayerFunction,
    LayerMaterial,
    Node,
    Occupancy,
    OpeningFrameEndSupports,
    OpeningSize,
    PanelingSpan,
    Post,
    PlyFastening,
    PublishedSpan,
    RadiantSystem,
    Railing,
    RailingKind,
    RoughOpening,
    Room,
    Slab,
    Stair,
    StructuralRole,
    Wall,
    Soffit,
    WallLiningException,
    WallPaneling,
    Window,
    WindowType,
    face,
    from_node,
    ft,
    in_slab,
    inch,
    pt,
    u_us,
)

# --- library-of-the-house types ----------------------------------------------
DOOR_TYPES = [
    # Every glazed door in the house is tempered (2026-08-01, code.R308_4_safety_glazing).
    # R308.4.1 has no location test to fail: glazing *in a door* is a hazardous location by
    # definition, so this is a property of the product wherever it is hung — which is why it
    # is set on the three glazed types below and needs no tempered variant of any of them.
    # Exterior products live in `plan/door_types.py` (updated 2026-10-25).
    # French pairs: Smooth-Star full-lite / Endura ZAI, PanoLock+ / BE365 / passage lever
    # (2026-10-25). Laminated low-E triple and the assembled pair label remain quote items.
    # DT-EXT-SLIDE60 retired 2026-09-12: a 5'-0" glazed exterior slider that never hung.
    # All three exterior glazed openings (D-M-PORCH, D-S-BALCONY, D-B-SUNKEN) are French pairs
    # on DT-EXT-FRENCH60 — a swing pair weathers better at a threshold this house raises
    # above a flood step, and a slider's fixed half buys nothing a window does not.
    # 3'-0" interior leaf, new 2026-09-07: the basement equipment route. An
    # appliance or a machine passes through D-B-SHOP off a 3'-5 1/16" stair flight, so it
    # takes the full 36" rather than the 32" the rest of the interior doors carry.
    # DT-INT-SWING36-GLAZED and DT-INT-SWING32-GLAZED both retired 2026-09-09: D-B-GYM (the
    # only user of either) went from a 32" glazed leaf to a 36" ROUGH OPENING, no leaf at
    # all — the hall and the gym are one circulation space now, so there is nothing to
    # glaze. See D-B-GYM's own note in storeys/basement.py.
    # D-M-BED2's door since 2026-10-05: an IN-swing (into RM-M-BED) set at the LIVING-room
    # face, so the side you push from reads near-flush and the leaf is out of the traffic
    # lane. A full-depth kerfed hardwood flat jamb, tear-away L-bead into both kerfs (no
    # casing either face), a rabbeted stop at the living edge with a kerf-in seal, the leaf
    # ~5/8" back from that face, and a ~5" wood-lined throat on the bedroom side (opens ~90°;
    # hinge-pin stop). Ordinary trades in order: jamb before drywall, slab after paint. It
    # replaced the EzyJamb-type DT-INT-SWING36-TRIMLESS, which is flush only on its PULL side
    # and so only flush in the living room while it swung into it. 32" accepts ~29 1/2" clear
    # (the 36" gave ~33") for the 4" of wall the latch-side switches needed.
    DoorType(tag="DT-INT-SWING32-TRIMLESS-PUSH", width=ft(2, 8), height=ft(6, 8),
             trimless=True, leaf_set="push", core="solid", function="privacy",
             leaf_thickness=inch(1.75), bottom_seal=True, product_ref="PROD-FLUSH-SC-SLAB-134",
             source="Site-built kerfed hardwood flat jamb to the wall's full depth, leaf set behind a rabbeted stop at the push face; 1 3/4in solid-core slab, 3 ball-bearing butts, kerf-in compression seal at stop and head, mortised automatic door bottom on a hardwood saddle; tear-away L-bead both faces. No STC claimed: no tested assembly."),
    # Match D-M-BED2's casing-free jamb, but keep the booth's outward swing and borrowed
    # light. Pull-set puts this leaf at the same living-room finish face. Its undercut
    # relieves the ERV's 17 cfm supply / 5 cfm extract (mep_registers_main.py): no bottom seal.
    DoorType(tag="DT-INT-SWING30-GLAZED-TRIMLESS", width=ft(2, 6), height=ft(6, 8),
             glazed=True, tempered=True, trimless=True, leaf_set="pull", core="solid", function="passage",
             leaf_thickness=inch(1.75), product_ref="PROD-TRIMLITE-1LITE-TEMPERED",
             source="Site-built kerfed hardwood flat jamb to the wall's full depth, matching D-M-BED2 with tear-away L-bead both faces and no applied casing; 1 3/4in wood stile-and-rail slab with tempered glass, pull-set flush at the living-room face, 3 ball-bearing butts, kerf-in perimeter seal. Retain an open undercut above the finished floor for the study's 12 cfm relief; no sweep, automatic door bottom or saddle. Jamb before drywall, slab after paint; no STC claimed. Held open at ~174 deg by an Emtek 2256US15 3in magnetic wall stop/holder on W-M-C2's living face ~29in south of the hinge (the leaf folds back past N-M-E4), deep enough to clear the Halifax lever (D-M-STUDY.maximum_opening_degrees)."),
    # Nominal 30 x 80 leaf, a custom width (owner, 2026-11-01): the 36's RO put W-A-SN's
    # east jack and header into the raked plate. Murphy sells by the inch of RO; 32 x 82 is
    # the widest that clears with the west king on the wall's end. The maker's RO is
    # published, not derived, and measured from the finished floor (Murphy to confirm).
    DoorType(tag="DT-INT-BOOKCASE30", width=inch(30), height=inch(80), core="solid",
             rough_opening=OpeningSize(width=inch(32), height=inch(82), datum="finished_floor"),
             function="passage", bottom_seal=True,
             header_spec="flat 2x4 nonbearing", product_ref="PROD-MURPHY-BOOKCASE-30",
             bookcase_door=BookcaseDoorSpec(
                 body_width=inch(28.75), body_height=inch(78.5), body_depth=inch(8.25),
                 casing_overall_width=inch(36.5), clear_passage_width=inch(24.25),
                 hinge_side_clearance=inch(1.5), casing_lap=inch(0.5),
                 mounting_face="negative_normal",
                 material_ref="oak-shelf-4q",
                 source="Custom width; scaled from the 36 in. chart (-6 in. on body, casing envelope and passage); confirm with Murphy. 36 in. chart: Murphy Door measurement charts and instruction manuals, read 2026-09-19; published installation clearance, not a calculated pivot sweep. Pre-Hung Flush Mount Installation, read 2026-10-14: 4 9/16in jamb tight to the drywall, face frame flush with the shelf-side wall, 3 3/4in protrusion on the swing side, in-swing casing applied with a 1/2in lap on the face frame",
             ),
             source="Murphy Door 30 x 80 nominal flush-mount bookcase door, custom width; 32 x 82 rough opening. West-hinged in-swing at D-A-STUDY. Sealed (owner, 2026-11-12): it passes no air, so gasket the leaf and fit a bottom sweep (confirm with Murphy); the study relieves to the open stair. Threshold anchorage, jamb fastening and final connection design require verification against the delivered unit and supporting floor blocking; exact pivot-axis sweep remains deferred."),
    # 2'-0" x 3'-6" — the attic pocket's ACCESS door, and the house's only
    # door that is not 6'-8" tall. D-A-POCKET hosts on W-A-STU-N, which runs in x under the
    # west rake at y=22'-4"; with the attic at 6:12 the roof underside there is
    # `1 1/2" + x/2` above the deck, so at the wall's far end (x=10'-0") there are 5'-1 1/2"
    # and no full-height leaf fits anywhere on it. A 3'-6" head needs 2 x (42 + 2) = 88" of
    # clearance to its LOW (west) jamb, which arrives at x 7'-4" with the leaf ending at
    # 9'-4" and 8" of wall to spare.
    #
    # This is a code-legal service opening, not a compromise: the pocket is the ERV's access
    # (EQ-A-ERV-MAN-EXH, the outdoor-air hood, VR-M-STACK's head), and IRC M1305.1.3
    # asks a passageway of not less than 30" high and 22" wide — 24 x 42 clears both. No
    # habitable room is reached through it, so R311's door rules have nothing to say.
    # (The type, with its product: plan/interior_door_types.py.)
    # 2'-0" x 6'-0" — the house's second sub-6'-8" leaf, and the under-stair storage's only option.
    # The closet is under ST-B2M's arriving flight and its head rakes: 96.7" at the south
    # end, 0.73" lost per inch north. A door needs its full height plus a ~2" header at its
    # FAR jamb, and the far jamb of a 24" leaf hung 10" off the corner sits at y=28'-4",
    # where 76.5" is all there is. A 6'-8" leaf wants 82" and would be six inches into the
    # stringer; 6'-0" wants 74" and clears by 2 1/2". Same derivation as DT-INT-ACCESS24
    # above, one storey down.
    DT_INT_CLOSET24,
    # DT-INT-BIFOLD60 retired 2026-09-12: never hung. O-S-CLOSET is the house's only bifold
    # and W-S-CLN takes the 56" below; D-M-LAUN was the other candidate and became a pocket
    # (now DT-POCKET-INT-36), which is what retired the second BIFOLD56 as well.
    # RM-M-MUD-CLOSET's bypass pair: no floor for a swing, same reasoning as
    # FURN-WARDROBE-48. 48" is the largest standard bypass whose RO (50") still fits the
    # partition's 63 1/8" framed span with jamb packs to spare — 60" would leave 1 1/8" total.
    # RM-M-PANTRY uses the shared 36-inch Eclisse pocket type in manifest.py.
    # D-B-PLAY's pair. Solid-core, unglazed: the play room wanted the acoustic
    # separation a solid leaf gives more than it wanted borrowed light, so this is a flush
    # double-swing pair rather than a French pair — hence DOUBLE60, not FRENCH60. With no
    # glazing there is no R308.4.1 tempering to state.
]
# One size per width family: every placement shares one height, the tallest that still
# fits the family's most constrained wall in the house. The 42" family (old WT-4242 twin
# for the raked gables) is gone, replaced by WT-1424 there and by WT-3048 for the south
# glazing. WT-2464 (24") is a deliberate fifth family, for the attic's south juliet pair —
# no committed height gives that tall/narrow proportion.
#
# Two deliberate exceptions to "one height per family", both 2026-08-01, each because a
# fresh width family costs more than a second height does: WT-1448 (the 4:12 rake forbids
# any width over 14", which takes a header that hits the rake — see WT-1448's own note) and
# WT-3048 (the 30" family's committed 36" height would drop the south head off the shared
# 6'-8" door-head line).
# ``frame_depth`` — the unit's jamb dimension, front of frame to back. Nothing
# else in the model knows it: these windows are OUTIE (notes/outie_window_truss_detail.md,
# "no window in this house carries a depth dimension"), so the wall fixes where the OUTSIDE
# of the frame lands and says nothing about where the INSIDE does. That difference is the
# interior return, which is what a WindowStool is cut to cover — see plan/millwork.py.
# 3-1/4" is the ordinary double-glazed unit; the two plant-room `-HP` types are 4",
# because a triple pack on a warm-edge spacer in a thermally broken frame is a deeper
# section. Both are product facts, and both are the term the derived stool subtracts.

# Placement files retain only house-specific type records in their executable catalog;
# common door/window presets are composed by the manifest from ``typehaus.library``.
LOCAL_DOOR_TYPES = DOOR_TYPES

NODES = [
    # Perimeter (splits mirror the basement + partition tees)
    Node(uid="CMN001AAAA", tag="N-M-SW", position=pt(ft(0), ft(0))),
    Node(uid="CMN002AAAA", tag="N-M-S1", position=pt(ft(18), ft(0))),
    Node(uid="CMN003AAAA", tag="N-M-SE", position=pt(ft(36), ft(0))),
    Node(uid="CMN005AAAA", tag="N-M-NE", position=pt(ft(36), ft(36))),
    Node(uid="CMN006AAAA", tag="N-M-N1", position=pt(ft(18), ft(36))),
    Node(uid="CMN007AAAA", tag="N-M-N2", position=pt(ft(10), ft(36))),
    Node(uid="CMN008AAAA", tag="N-M-NW", position=pt(ft(0), ft(36))),
    Node(uid="CMN009AAAA", tag="N-M-W1", position=pt(ft(0), ft(26, 7.5))),
    # W-M-HS1..4 pushed 6" north to y=22'-2" for BATH2 shower/tub depth.
    # Both west-wall tees moved again for the residue rule: W-M-W4/W-M-W3 lay
    # studs out from N-M-W3/N-M-W2, and at 13'-4"/22'-2" that grid was 4"/2" out of phase
    # (mod 16") with the second storey's tees at 9'-0"/22'-4". Moving to 13'-0"/22'-4"
    # (both 12" mod 16") lets four windows column between storeys (WIN-M-BED-W1/W2/BATH2
    # below). Every node on each partition line must move together or it kinks — including
    # boxes/risers that hang on them, checked only by
    # integrity.wall_mount_on_face. Cost: RM-M-BED loses 4" depth,
    # RM-M-BATH2 gains 6", hall goes 3'-8" -> 3'-6" (still clear of R311.6).
    Node(uid="CMN010AAAA", tag="N-M-W2", position=pt(ft(0), ft(22, 4))),
    Node(uid="CMN011AAAA", tag="N-M-W3", position=pt(ft(0), ft(13))),
    # Center bearing line ties
    Node(uid="CMN012AAAA", tag="N-M-C1", position=pt(ft(18), ft(13))),
    Node(uid="CMN013AAAA", tag="N-M-C2", position=pt(ft(18), ft(22, 4))),
    # BM-M-HALL runs 1" south of that corner: BM-S-HALL's end stands over this one, and the
    # plate needs 2.8" of lap for both (notes/center_beams.md section 5).
    Node(uid="F1CV39Q6A5", tag="N-M-C2-BM-S", position=pt(ft(18), ft(22, 3))),
    # N-M-C3 moved south to the stair wall's line: with W-M-C4/C4B gone, it's
    # now BM-M-HALL's north bearing and W-M-C5's south end. `open_end` is honest here since
    # BM-M-HALL, not another wall, carries the centre line south of it.
    Node(uid="CMN014AAAA", tag="N-M-C3", position=pt(ft(18), ft(25, 10)), open_end=True),
    # BM-M-HALL runs 3" past this wall-line junction so its north end bears on W-M-C5
    # instead of stopping flush at the wall's south end. Keep N-M-C3 as the wall junction.
    Node(uid="CMN141AAAA", tag="N-M-C3-BM-N", position=pt(ft(18), ft(26, 1))),
    # Interior tees
    # W-M-STRW ends at W-M-STOS2 as an L corner. The former southern stub and its
    # free-end node are retired; FO-S-STAIR's local header stays inside the floor band.
    Node(uid="CMN024AAAA", tag="N-M-STRJ", position=pt(ft(10), ft(26, 7.5))),
    # W-M-WELL's ends: FO-M-STAIR's south edge (the stairhead) and ST-M2S's lower flight's
    # last riser line, 3/4" short of the landing edge (31'-11 1/8"), where the partition's end
    # stud, the landing post's face and both skirts stop (2026-11-20). Both free. x is ST-M2S's generated
    # partition centreline, midway between W-M-STRW's MDO (123 1/8") and W-M-C5's gypsum
    # (212 3/4"), so these faces and the stair's studs are one wall (2026-10-30).
    Node(uid="4YBM7GZBJZ", tag="N-M-WELL-S", position=pt(inch(167.9375), ft(26, 0.375)), open_end=True),
    Node(uid="0RW1TEC7JH", tag="N-M-WELL-N", position=pt(inch(167.9375), ft(31, 10.375)), open_end=True),
    # W-M-BAE shifts 2' east; the mudroom door remains at its existing
    # 6" tee clearance.
    #
    # 2026-10-21: another 1 1/2" north, to 26'-7 1/2", for the verified AP
    # projection. All three junctions and the upper wall line follow together:
    # W-S-BD-N1B carries BM-S-BATH-E and must keep bearing on W-M-STOS2.
    Node(uid="CMN016AAAA", tag="N-M-BA1", position=pt(ft(6), ft(26, 7.5))),
    Node(uid="CMN017AAAA", tag="N-M-BA2", position=pt(ft(6), ft(22, 4))),
    # ** THE BATH'S EAST WALL IS ONE PLANE AT x=8'-2", AND THE JOG IS GONE — 2026-09-09. **
    # It ran x=8'-0" for a year, then briefly jogged: 8 3/8" east at W-M-BA2E2 to buy
    # D-M-BATH2 a stud-module station clear of the vanity, then 4 3/8". Both are retired.
    # The door is positioned flush off the vanity instead (see D-M-BATH2 below), so the only
    # thing the line still has to do is clear the shower pan — and it does that at ONE
    # station, +2" east of where it always sat, with no jog wall, no second assembly and no
    # step in either room's face. What the 2" buys is the tub deck: N-M-TUBDK-E and
    # SL-M-TUBDK still use the former west-face datum; the half-board wall is now 1/8" east.
    # RM-M-BATH2 pays RM-M-LAUNDRY back through W-M-LS (below) rather than taking it all out
    # of the laundry.
    Node(uid="CMN018AAAA", tag="N-M-D1", position=pt(ft(8, 2), ft(22, 4))),
    # The closet/laundry line moved north 8" (y 17'-4" -> 18'-0"), taking
    # W-M-CLN/CLN2 with it. Costs 8" each off RM-M-LAUNDRY and RM-M-STUDY-CLOSET; bounded by
    # FX-M-LAUNDRY (40" deep, room now 48 3/4" clear).
    #
    # N-M-D2 is a THREE-WAY node: W-M-BA2E dies here from the north, W-M-BA2E2 carries the
    # same line on south, and W-M-CLN tees east. The split is the authoring convention for a
    # tee, not a change of wall — both segments are one assembly on one axis.
    # (`N-M-D2B`, uid FA752F2VPX, was the jog's east node and is retired with it. Never
    # reuse the uid.)
    Node(uid="CMN019AAAA", tag="N-M-D2", position=pt(ft(8, 2), ft(18))),
    Node(uid="CMN020AAAA", tag="N-M-D3", position=pt(ft(8, 2), ft(13))),
    # W-M-LS moves east 1": Study loses 1", and Laundry nets -1" once combined with the
    # BA2E move above — not "a few inches" out of Study, which would overshoot and net
    # Laundry a gain instead of the intended small loss.
    Node(uid="CMN021AAAA", tag="N-M-E2", position=pt(ft(13, 5), ft(18))),
    Node(uid="CMN022AAAA", tag="N-M-E3", position=pt(ft(13, 5), ft(22, 4))),
    Node(uid="CMN023AAAA", tag="N-M-E4", position=pt(ft(18), ft(18))),
    # RM-M-MECH: the framed MEP shaft closet in the house's NW corner,
    # replacing FURN-M-MUD-CLOSET-N. 6' wide (west wall to 4 5/8" shy of D-M-ENTRY's far
    # jamb at 6'-4 5/8") x 2'-8" deep — the radon+plumbing chase rides its SW corner, aligned
    # with the matching notch moved into RM-S-BATH1's NW corner directly above it.
    Node(uid="CMN025AAAA", tag="N-M-MECH1", position=pt(ft(0), ft(33, 4))),
    Node(uid="CMN026AAAA", tag="N-M-MECH2", position=pt(ft(6), ft(33, 4))),
    Node(uid="CMN027AAAA", tag="N-M-MECH3", position=pt(ft(6), ft(36))),
    # RM-M-MUD-CLOSET: framed south mudroom closet, replacing
    # FURN-M-MUD-CLOSET-S. Axis y=29'-7 1/2" satisfies two constraints at once: interior
    # depth (see below) and clearing FURN-M-MUD-BENCH's south end by 7/8". East end reuses
    # N-M-BA1's x=6' line to tee into the existing W-M-STOS/STOS2 junction.
    #
    # Closet north boundary stays fixed. The powder-room wall's 1 1/2" north
    # move leaves 31 1/4" here: owner-authorized trade for toilet front clearance.
    Node(uid="N9H36K3W70", tag="N-M-MUDC1", position=pt(ft(0), ft(29, 7.5))),
    Node(uid="T374Q35GT9", tag="N-M-MUDC2", position=pt(ft(6), ft(29, 7.5))),
    # The kitchen's NW reach-in: clear 73 1/4 inches wide by 26 inches deep.
    # Its east axis stays at 24'-7": the east finish face at x=297 3/8 meets
    # the stock B12/DW/sink/B18 run without moving the sink or its window.
    # The north wall keeps N-M-NE as its layout origin across the pantry split.
    # Eighteen-inch shelves leave an 8-inch strip in front; neither changes for
    # the west-parking Eclisse cassette in W-M-PAN-S (2026-10-20).
    Node(uid="BVTKY7EE89", tag="N-M-PAN1", position=pt(ft(18), ft(33, 1))),
    Node(uid="4B6ND7KATA", tag="N-M-PAN2", position=pt(ft(24, 7), ft(33, 1))),
    Node(uid="HTWHAAG4SF", tag="N-M-PAN3", position=pt(ft(24, 7), ft(36))),
    # --- RM-M-BATH2 drop-in tub deck -------------------------------
    # Three nodes, two walls, an L in RM-M-BATH2's north-east corner. They carry the knee
    # walls of the box FX-M-BATH2-TUB drops into; the box's other two sides are the room's
    # own walls (W-M-BA2E east, W-M-HS1/HS2 north), so nothing here closes a loop.
    #
    # ** BOTH FREE ENDS ARE `open_end=True` AND THEY HAVE TO BE. ** `integrity.wall_loop_open`
    # is an ERROR on any node with exactly one wall edge, and these two genuinely die into a
    # finished wall face rather than tee into another wall. The positions ARE those faces —
    # y=22'-0 5/8" is W-M-HS1's room side after its retype; x=7'-10 5/8" was W-M-BA2E's west
    # face after the 2026-09-09 jog realignment. The half-board wall is now 1/8" east of the
    # tub-deck endpoint.
    #
    # The consequence to know about: an unclosed component has no recoverable winding, so
    # `resolve/orientation.py` falls back to `outward_sign = +1` for both of these walls.
    # TUBDECK_INT_2X3 is symmetric (1/2" ply both faces) precisely so that fallback
    # is unobservable — see its note in plan/assemblies/interior_wet.py before making that stack
    # asymmetric.
    #
    # These axes are CENTRELINES of a 3 1/2" symmetric 2x3 wall, so each sits 1 3/4" inboard
    # of the deck's outer face: x=5'-0.865" for the 4'-11.115" west face, y=16'-4" for the
    # 16'-2 1/4" south face. The west face plus the 1/2" Corian apron (as drawn) is x=4'-10.615", the
    # shower pan's west edge. The stock Flex front rail is now inset 1 3/8" on the
    # threshold (2026-10-22, notes/bath2_shower.md §3). That south face is also
    # FX-M-BATH2-SH's north face — one line,
    # one wall, both jobs.
    #
    # ** THE RIM LAPS THE WEST KNEE WALL (K-1130-W1, 2026-10-22). ** Its bay face is 62.615",
    # 1/8" inside the rim's 62.49" west edge and 1/8" outside FO-M-TUBDK's published
    # cutout. The east rim meets W-M-BA2E's face at 1/8". Template 1268438 governs drilling.
    Node(uid="YJ36WFQV9C", tag="N-M-TUBDK-N", position=pt(ft(5, 0.865), ft(22, 0.615)),
         open_end=True),
    Node(uid="JJJGMEWYJD", tag="N-M-TUBDK-C", position=pt(ft(5, 0.865), ft(16, 4))),
    Node(uid="QSFPKZQV7C", tag="N-M-TUBDK-E", position=pt(ft(7, 10.615), ft(16, 4)),
         open_end=True),
    # --- RM-M-LIVING's fireplace surround, W-M-FIRE-* -------------------------------------
    #
    # Two nodes, one wall, no loop: a 45 1/2" panel of face brick standing IN FRONT OF
    # W-M-E1 in the pier between WIN-M-LIV-E1 and WIN-M-LIV-E2. Both ends are `open_end=True`
    # for N-M-TUBDK-N/-E's reason — `integrity.wall_loop_open` is an ERROR on a node with one
    # wall edge, and these two genuinely stop in mid-room with the flanking SEKTION banks hard
    # against them.
    #
    # ** THE PIER, MEASURED. ** W-M-E1's interior finish face is x=35'-5 3/8".
    # The brick is centred on y=88" = 7'-4" (88 mod 16 = 8, a BAY CENTRE on this wall's own
    # grid off N-M-SE). 2026-10-16 the whole group moved one 16" module south, from 8'-8", so
    # it sits on the LVP: WIN-M-LIV-E1's RO is y 34 1/2"..61 1/2" (centre 4'-0"),
    # WIN-M-LIV-E2's y 114 1/2"..141 1/2" (centre 10'-8"), still mirrored about the brick.
    # Both are 27" because W-M-E1 is BEARING (preferences.toml `max_window_ro_bearing_in`),
    # so each carries a 3" jack+king pack; the packs meet the niche kings at 64" and 112".
    # 32" south was rejected: E1's RO would stand 18 1/2" off the SE corner and lose the
    # corner's bracing return.
    #
    # ** WIDTH IS SET BY THE BRICK MODULE AND COMES OUT EXACT. ** The Amantii
    # BI-30-XTRASLIM is trimless (its face is only 3/8" wider than its body), so the brick
    # runs to the glass edge, which is the whole point of a masonry surround: masonry opening
    # 29 1/2", plus one whole brick and one head joint each side (7 5/8" + 3/8" = 8"), gives
    # 45 1/2" with ZERO CUT CLOSERS. Centred on y=88" the panel spans y 65 1/4"..110 3/4",
    # 3 3/4" off each RO and 3/4" off each king pack, symmetric to 0".
    # A 47 1/4" panel (two old BESTA modules) was considered and rejected: it leaves 8 7/8"
    # returns, i.e. a whole brick plus a 7/8" sliver on every course at the firebox edge
    # where the eye goes, recoverable only with a 1 1/8" steel reveal frame that throws away
    # the trimless unit's one advantage.
    #
    # ** THE AXIS IS x=35'-3 11/16" (2026-11-05; 35'-1 11/16" before). ** The brick lies
    # tight on W-M-E1's 1/2" gwb (x 425 1/2"), face at x=35'-1 7/8", so the whole footprint
    # stands over W-B-E1's 10" pour (x 422"..432") bar 1/8", and the firebox pocket is 9 5/8"
    # from the brick face to the sheathing. The 2" tie gap went to the pour; ties screw
    # through the gwb into the studs.
    # ** WATCH `resolve/room_walls.bounding_walls`. ** A one-layer 3 5/8" wythe at the room
    # face could be adopted as RM-M-LIVING's east wall, and `condensation._nearest_along_
    # each_face` would then drop W-M-E1 for the whole 36' elevation (bare brick, no retarder,
    # no insulation). Checked on the move: it is not picked up and no condensation finding
    # moved. Re-check if the panel moves again. See the assembly's note in plan/assemblies/envelope_masonry.py.
    #
    # ** SEVEN WALLS ON ONE AXIS, FOURTEEN NODES (2026-09-19; five and ten from 2026-09-06).
    # ** The panel was one Wall and so it resolved to a plain 4-point rectangle: a solid brick
    # slab with the appliance box stuck on its face, no firebox reveal anywhere in the model.
    # There is no `voids` path on a Wall short of a Window or a Door and this is neither, so
    # the reveal is framed the way a mason frames it — a plinth, two jamb piers, a spandrel
    # over the lintel, and the buried stub through the floor. Every one of them takes its OWN
    # `open_end` node pair even where the position is identical: a stacked run sharing a node
    # collapses every junction polygon it touches. Nothing here moves the 45 1/2" face or its
    # zero cut closers.
    #
    # ** THE STUB IS THREE PIERS SINCE 2026-09-19, AND THE JOIST POCKETS ARE THE GAPS BETWEEN
    # THEM. ** Same idiom as the firebox above: the slot is the gap between two elements, not
    # a subtraction from one. FS-M-EAST's joists now run CONTINUOUS through the panel to their
    # mudsill seat — the brick is 3 5/8" thick and stands 2 1/2" clear of a 5 1/2" mudsill, so
    # a joist passes through it and reaches its bearing intact, and the premise FO-M-FIRE was
    # framed on ("the brick cuts them short of that bearing") was never true. The panel never
    # needed a joist-free strip; it needed two holes.
    #
    # The ten y stations, all on the panel's own centre y=88":
    #   65 1/4" / 110 3/4"   the 45 1/2" panel face (plinth, spandrel)
    #   65 7/8" / 110 1/8"   the 44 1/4" stub line — now the OUTER piers' outer ends
    #   78" / 82"            the south pocket: joist 005's axis is 80", 3/4" clear each side
    #                        of its 2 1/2" flange
    #   94" / 98"            the north pocket: joist 006's axis is 96", same clearance
    #   73 1/4" / 102 3/4"   the 29 1/2" masonry opening, i.e. the jamb piers' inner faces
    #
    # ** WATCH THE TMS 402 PIER/COLUMN LINE IF THESE SLOTS EVER WIDEN. ** A masonry member
    # becomes a COLUMN at a horizontal dimension <= 3t = 10 7/8", where an 8" minimum least
    # dimension and minimum vertical reinforcement both bite and a 3 5/8" wythe fails
    # outright. The middle pier is 12" and has 1 1/8" of room. Do not widen the slots past
    # ~4 1/2" without re-checking that.
    Node(uid="8B5HVCT933", tag="N-M-FIRE-S",
         position=pt(ft(35, 3.6875), ft(5, 5.25)), open_end=True),
    Node(uid="ZBDG33XN7Y", tag="N-M-FIRE-N",
         position=pt(ft(35, 3.6875), ft(9, 2.75)), open_end=True),
    Node(uid="V4P9PHV0W4", tag="N-M-FIRE-STUB-S",
         position=pt(ft(35, 3.6875), ft(5, 5.875)), open_end=True),
    Node(uid="97S4NK2GRX", tag="N-M-FIRE-STUB-N",
         position=pt(ft(35, 3.6875), ft(9, 2.125)), open_end=True),
    # The four pocket jambs. `open_end=True` is NOT optional on any of them: a dry run
    # without it produced six `integrity.wall_loop_open` FAILs.
    Node(uid="54QF6MV7B9", tag="N-M-FIRE-PIER-S2", position=pt(ft(35, 3.6875), ft(6, 6)), open_end=True),
    Node(uid="GPPZEETR30", tag="N-M-FIRE-PIER-M1", position=pt(ft(35, 3.6875), ft(6, 10)), open_end=True),
    Node(uid="7BKATS9ZS7", tag="N-M-FIRE-PIER-M2", position=pt(ft(35, 3.6875), ft(7, 10)), open_end=True),
    Node(uid="0HTZA1YNJW", tag="N-M-FIRE-PIER-N1", position=pt(ft(35, 3.6875), ft(8, 2)), open_end=True),
    Node(uid="D2CYZWEM2K", tag="N-M-FIRE-JS-S",
         position=pt(ft(35, 3.6875), ft(5, 5.25)), open_end=True),
    Node(uid="5FH2RV57A3", tag="N-M-FIRE-JS-N",
         position=pt(ft(35, 3.6875), ft(6, 1.25)), open_end=True),
    Node(uid="EN5H4QWC98", tag="N-M-FIRE-JN-S",
         position=pt(ft(35, 3.6875), ft(8, 6.75)), open_end=True),
    Node(uid="21D53H2EMH", tag="N-M-FIRE-JN-N",
         position=pt(ft(35, 3.6875), ft(9, 2.75)), open_end=True),
    Node(uid="PE5C0SVHZ7", tag="N-M-FIRE-HD-S",
         position=pt(ft(35, 3.6875), ft(5, 5.25)), open_end=True),
    Node(uid="Y77DK1HWPJ", tag="N-M-FIRE-HD-N",
         position=pt(ft(35, 3.6875), ft(9, 2.75)), open_end=True),
]

# --- board & batten on the north and south elevations -----------------------
#
# North/south walls use EXT_2X6_BOARD_BATTEN (and the plant-room variant): the
# BBD75-1212 is 3/4 inch deep, while east/west PBR remains 1-1/4 inch. The
# variants reuse the same support stack and sheathing datum. Millwork scopes,
# transition stars, and assembly-keyed vent-screen prices include both variants.
# LayerMaterial remains an appearance-only substitution, used below for LSL studs.
#
# --- LSL studs on the main storey ---------------------------------------------
# Every exterior wall and the x=18' centreline below also carries `stud` -> `lsl`, by the
# same mechanism and for the same reason: straight studs under the 9' glazing and cabinet
# runs, with the stack unchanged. `resolve/framing/stud_stock.py` stamps it on the stud line
# (studs, kings, jacks, cripples, corner packs); plates and headers stay SPF, and the
# takeoff bills `2x6:lsl` apart. Engineering still reads the assembly's SPF (SG 0.42), the
# conservative side for the girt screws.
WALLS = [
    # --- exterior loop (CCW), sheathing-ext on the line -----------------------
    Wall(uid="CMW101AAAA", tag="W-M-S1", start_node="N-M-SW", end_node="N-M-S1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING),
    Wall(uid="CMW102AAAA", tag="W-M-S2", start_node="N-M-S1", end_node="N-M-SE",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN",
         alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING),
    # W-M-E1/W-M-E2 merged into one wall so WIN-M-EAST-MID could land inside
    # a single host instead of straddling the old N-M-E1 tee at y=18'-0" (the exact
    # midpoint between WIN-S-BED1/BED2 above). The split had mirrored the basement's
    # W-B-E1/E2 boundary and given the second storey's four east segments two distinct
    # stacking partners (W-S-E1/E2 -> here, W-S-E3/E4 -> the old W-M-E2). Both still stack
    # here now (see second.py), but the resolver links only one upper wall per lower wall,
    # so W-S-E3/E4's own stacking/foundation boundary condition is gone — accepted, not
    # fixed; re-splitting the second storey's own east wall to restore it would undo the
    # 2026-08-15 mirror-rhythm tuning that keeps WIN-S-BED1/BED2 on their stud lines.
    Wall(uid="CMW103AAAA", tag="W-M-E1", start_node="N-M-SE", end_node="N-M-NE",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6",
         alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING),
    # Split at N-M-PAN3, where RM-M-PANTRY's east partition tees into the north wall
    # — ``resolve/topology.py`` builds junctions from wall ENDPOINTS only, the
    # same rule that forced the N-M-MECH* and N-M-MUDC* splits.
    #
    # ** THIS SEGMENT KEEPS ITS TAG, ITS UID AND ITS ``start_node="N-M-NE"``. THAT IS THE
    # POINT OF THE SPLIT. ** A segment's stud grid is a property of its start node, so
    # holding N-M-NE holds WIN-M-KITCH (x=29'-4", the north face's three-storey column) and
    # WIN-M-KITCH-N (x=34'-0") exactly where they are. Both ROs are east of 24'-4", so both
    # stay on this segment.
    #
    # ** BOTH SEGMENTS MUST AUTHOR ``stacks_on="W-B-N1"``, WHICH THIS WALL NEVER HAD. **
    # The basement's north wall is unsplit, so after the split it sees two main-storey
    # candidates over it and ``resolve/stacking.py`` calls that ``integrity.stack_ambiguous``
    # — an ERROR, not an advisory. An authored tiebreaker on the upper wall is what it asks
    # for. Second storey: W-S-N1B is re-pointed to W-M-N1B for the same reason (second.py).
    Wall(uid="CMW105AAAA", tag="W-M-N1", start_node="N-M-NE", end_node="N-M-PAN3",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-N1"),
    Wall(uid="R0STSQM95Y", tag="W-M-N1B", start_node="N-M-PAN3", end_node="N-M-N1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-N1"),
    Wall(uid="CMW106AAAA", tag="W-M-N2", start_node="N-M-N1", end_node="N-M-N2",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN", alignment=face("sheathing-ext"), top=ft(9),
         # ST-M2S's landing is ledgered to it (structural.wall_role_load).
         structural_role=StructuralRole.BEARING),
    # Split at N-M-MECH3, where RM-M-MECH's east wall tees into the north wall
    # (2026-07-28, MEP shaft closet). W-M-N3B carries the actual NW building corner —
    # its four-stud pack now comes from the assembly's own ``corner_style``, not a
    # per-wall override (2026-08-25, see guide/shell.md, Corners and sheets).
    Wall(uid="CMW107AAAA", tag="W-M-N3", start_node="N-M-N2", end_node="N-M-MECH3",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN",
         alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-N3"),
    # stacks_on W-B-N4, not W-B-N3: the basement's north wall was split at this same
    # x=6'-0" line on 2026-08-23 (the ESS closet's west partition tees in there), so the
    # two storeys now break in the same place and each main segment has one wall under it.
    Wall(uid="CMW135AAAA", tag="W-M-N3B", start_node="N-M-MECH3", end_node="N-M-NW",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6_BOARD_BATTEN",
         alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-N4"),
    # Split at N-M-MECH1, where RM-M-MECH's south wall tees into the west wall
    # (2026-07-28, MEP shaft closet).
    Wall(uid="CMW136AAAA", tag="W-M-W1B", start_node="N-M-NW", end_node="N-M-MECH1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W1"),
    # Split again at N-M-MUDC1, where RM-M-MUD-CLOSET's north partition tees into the
    # west wall — the same endpoint-only junction rule that forced the
    # N-M-MECH1 split above. WIN-M-MUD (RO y 30'-9"..31'-11") stays on this, the northern
    # segment, and the segment's start node (N-M-MECH1) is unchanged, so its stud grid
    # and the window's bay position do not move.
    Wall(uid="CMW108AAAA", tag="W-M-W1", start_node="N-M-MECH1", end_node="N-M-MUDC1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W1"),
    Wall(uid="WM8EB2TX38", tag="W-M-W1C", start_node="N-M-MUDC1", end_node="N-M-W1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W1"),
    Wall(uid="CMW109AAAA", tag="W-M-W2", start_node="N-M-W1", end_node="N-M-W2",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W1"),
    Wall(uid="CMW110AAAA", tag="W-M-W3", start_node="N-M-W2", end_node="N-M-W3",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6", alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W2"),
    Wall(uid="CMW111AAAA", tag="W-M-W4", start_node="N-M-W3", end_node="N-M-SW",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="EXT_2X6",
         alignment=face("sheathing-ext"), top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-W2"),
    # --- center bearing wall (2x6), stacks on the basement concrete line ------
    # W-M-C1 is the ONE segment of the centreline on INT_2X6_BRG_RC:
    # RM-M-BED west, RM-M-LIVING east, so it gets a resilient channel on the BEDROOM face
    # and fibreglass in the bay. Still 2x6, still BEARING, still on the line's stud module.
    # `interior_room` is what puts the channel on the bedroom side — layer 0 is the
    # channel face, and naming the Room (rather than relying on node order) is what stops a
    # later node swap silently building the channel into the living room. `alignment` holds
    # the studs on x=216.000" against the assembly's new 7.02" asymmetry; without it the
    # axis slides 1/4" and W-S-C1's `stacks_on` is inside `_axis_match`'s tolerance of
    # dropping. Both are explained in full at the assembly (plan/assemblies/interior.py).
    Wall(uid="CMW112AAAA", tag="W-M-C1", start_node="N-M-S1", end_node="N-M-C1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"), LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND),),
         assembly="INT_2X6_BRG_RC_HALF", interior_room="RM-M-BED", top=ft(9),
         alignment=face("stud-ext", offset=inch(-2.75)),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-CS"),
    Wall(uid="CMW113AAAA", tag="W-M-C2", start_node="N-M-C1", end_node="N-M-E4",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"), LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND),),
         assembly="INT_2X6_BRG_HALF", top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-CS2"),
    Wall(uid="CMW114AAAA", tag="W-M-C3", start_node="N-M-E4", end_node="N-M-C2",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"), LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND),),
         assembly="INT_2X6_BRG_HALF", top=ft(9),
         sole_plate_material_ref="df-l-no2",  # notes/center_beams.md §6
         structural_role=StructuralRole.BEARING, stacks_on="W-B-CS2"),
    # y 21'-8" .. 25'-10" IS NOT A WALL — it is the BM-M-HALL flitch of LVL, the main-storey
    # twin of BM-S-HALL directly above it. W-M-C4 / W-M-C4B used to stand here; the whole
    # 4'-2" is now open so the hall and the living room read as one room, the
    # way the second storey already does under its own beam. The bearing stack is unbroken
    # because the beam is *in* it: see BEAMS below.
    # Split at N-M-PAN1 for RM-M-PANTRY's south partition, same endpoint rule
    # as W-M-N1 above. ** THE SOUTHERN HALF KEEPS THE TAG AND THE UID **: BM-M-HALL names
    # W-M-C5 in ``bearing_refs`` and bears at N-M-C3, which is this segment's start node, so
    # moving the tag to the northern half would move the beam's named support. Splitting a
    # bearing line is safe here because stacking is per-segment and W-B-CN beneath it is
    # untouched — both halves are the same assembly, the same role and the same
    # ``stacks_on``, so the load path is unchanged and only the junction framing is new.
    Wall(uid="CMW116AAAA", tag="W-M-C5", start_node="N-M-C3", end_node="N-M-PAN1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="INT_2X6_BRG_HALF", top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-CN"),
    Wall(uid="A5K4RVWPWW", tag="W-M-C5B", start_node="N-M-PAN1", end_node="N-M-N1",
         layer_materials=(LayerMaterial(layer="stud", material="lsl"),),
         assembly="INT_2X6_BRG_HALF", top=ft(9),
         structural_role=StructuralRole.BEARING, stacks_on="W-B-CN"),
    # --- stair / storage block --------------------------------------------------
    # W-M-STRW carries the cut second-floor joists and stacks over the basement
    # stair wall — footings -> W-B-STR -> W-M-STRW -> W-S-BA-E1B -> attic joists, one
    # continuous bearing path (guide/floors.md). It ends at N-M-STRJ as an L with W-M-STOS2;
    # the former W-M-STRW2 stub is removed to clear the hallway. This wall owns the
    # corner (STOS2 is a gapped partition), so its double top plate runs to STOS2's
    # south face and seats FO-S-STAIR's short header without moving the opening.
    #
    # The assembly inherits INT_2X6_BRG_EXPOSED_PLY with `layer_materials` swapping the
    # stud to appearance-grade DF. W-M-STRW's mudroom face stays open below 7'-0" for
    # coat nooks; above it the variant adds 1/2" painted gypsum to the 9'-0" ceiling.
    # Three flat white-oak courses span each bay: the 7'-0" cap (underside at 7'-0",
    # front edge behind the gypsum), a 6'-0" shelf and the support course under
    # FURN-M-STRW-BENCH, a notched oak 2x10 seat at 18". The sole plate is KDAT: boots drip
    # on it, and LVP butts it (R602.3.4 keeps a 2x plate). No switch box on this face —
    # below 7' it is open bays; the mudroom switches are on W-M-MUDC-E. 1/2" MDO, painted
    # white both faces, closes the stair face and backs every nook; painted poplar 1x4 hook
    # rails (BK-M-STRW-HOOK-*) sit on its back at 42"/60" AFF. `interior_room` picks the
    # mudroom side as layer 0.
    # Until 2026-07-30 the mudroom segment was plain INT_2X6_BRG (spf vs. df-select-s4s),
    # which `integrity.junction_fallback` flagged at N-M-STRJ. The species was its own tag
    # (MUDROOM_INT_2X6_EXPOSED) until 2026-09-12; a material is not a wall (#70).
    #
    # ALIGNMENT: pin the stud face, matching the basement wall below at
    # 9'-9 1/8"..10'-2 5/8". The 1/2" MDO ends at x=10'-3 1/8" (5/8" ply ended at
    # 10'-3 1/4" until 2026-10-23); FO-S-STAIR and ST-M2S are struck off that face, so a
    # leaf thickness change moves them too. The bearing band does not move.
    #
    # MEP: keep wiring/plumbing out — a bored stud shows. Two exceptions: CD-M-DATA-DOORBELL
    # (owner: fine), and REG-M-XFER-MUD, a
    # 12" transfer-louver cut centred y=34'-0" in the clear bay between studs at 33'-4" and
    # 34'-8", so no stud is cut and no header is needed.
    Wall(uid="CMW117AAAA", tag="W-M-STRW", start_node="N-M-N2",
         end_node="N-M-STRJ", assembly="INT_2X6_BRG_MUDROOM_UPPER_GWB", top=ft(9),
         layer_materials=(LayerMaterial(layer="stud", material="df-select-s4s"), LayerMaterial(layer="gwb-mudroom-upper", material="gwb-ar"),),
         alignment=face("stud-ext", offset=inch(-2.625)),
         interior_room="RM-M-MUDROOM",
         structural_role=StructuralRole.BEARING, stacks_on="W-B-STR"),
    # The wall at the top of the stairs is gone, and with it D-M-STAIR and node
    # N-M-STR2 — shortened repeatedly until the only thing left of it was a 4'-2"
    # partition that was almost entirely a 32" door leaf. Removing the door meant removing
    # the wall: it was the sole way onto ST-B2M, so a doorless wall there would have sealed
    # the basement flight off. Nothing structural bore on it (non-bearing 2x4, top 9'-0",
    # nothing stacked on it), and no guard replaces it: ST-B2M's top nosing is at main-floor
    # level on the well's south edge, so the west lane is a flight to step onto rather than a
    # drop — the same argument already made for ST-M2S's lane in the STAIRS comment below.
    # Both lanes now read open to RM-M-LIVING.
    # The well partition between ST-B2M's arriving lane (west) and ST-M2S's departing lane
    # (east), brought down to the stairhead: 2x4 + 1/2" gwb each face, from the floor, so
    # the 4 1/2" slot at the head of the stairs is wall rather than a guard
    # (RL-M-STAIRHEAD, retired 2026-09-23). Same device as W-B-WELL: the stair generates
    # the studs (its stud-head stands at this south end, under the trimmer), this wall adds
    # the faces and carries no FramingSpec — see STAIRWELL_PARTITION_4H. Base at the stairs' 1.0255906" walking surface,
    # where ST-M2S's generated bottom plate sits and ST-B2M's partition top plate stops; top
    # at the oak (+121.5"), W-S-WELL-KNEE's base: it stands in FO-S-STAIR's hole, and the
    # lining has stepped that opening's south trimmer clear.
    Wall(uid="SNNBY9M3CE", tag="W-M-WELL", start_node="N-M-WELL-S", end_node="N-M-WELL-N",
         assembly="STAIRWELL_PARTITION_4H",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND_ON_SLAB), LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND_ON_SLAB),), base_elevation=inch(1.0255906), top=inch(120.4744094),
         interior_room="RM-M-LIVING"),
    # A wet wall since 2026-11-01: it carries PR-M-S-BATH1-DRAIN's 3" stack (3.50" OD, ~4.2"
    # hub) and the hall-bath supply risers. `haus route` found no lane into W-M-HS1 or the
    # chase (DU-M-ERV-EXH-TRUNK walls off FS-S-WEST), so this is the owner's last resort. The
    # powder face holds (FX-M-BATH1-WC front clearance); all 2" go into the mud closet.
    Wall(uid="CMW119AAAA", tag="W-M-STOS", start_node="N-M-W1",
         end_node="N-M-BA1", assembly="INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-mr"),),
         alignment=face("staggered-studs-ext", offset=inch(-1.75)), top=ft(9)),
    Wall(uid="CMW120AAAA", tag="W-M-STOS2", start_node="N-M-BA1",
         end_node="N-M-STRJ", assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND),), top=ft(9),
         # BM-S-BATH-E lands on the N-S-BA1 corner over N-M-STRJ: W-M-STRW's (#116).
         structural_role=StructuralRole.NONBEARING),
    # --- powder bath west of hallway -------------------------------------------
    Wall(uid="CMW121AAAA", tag="W-M-BAE", start_node="N-M-BA1",
         end_node="N-M-BA2", assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND), LayerMaterial(layer="gwb-b", material="gwb-mr"),), top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    # --- hallway south wall band ------------------------------------------------
    # W-M-HS1 is a wet wall since 2026-08-29, not the 2x4 partition it was: the RM-M-BATH2
    # drop-in bath pass moved FX-M-BATH2-WC off the middle of the floor and backed it onto
    # this wall, and `advisory.wet_wall_depth` is a house preference for a 5 1/2" cavity
    # behind a served fixture. Nothing here needs the depth for CODE — the WC is floor
    # mounted, its 3" waste drops through the deck to PR-B-WC2-DRAIN and the wall carries
    # only a 1/2" cold stub and the stop — so this is the preference being met, not a
    # requirement.
    #
    # W-M-HS2 (x 6'-0"..8'-0") is the segment the brief named and is deliberately NOT the
    # one retyped. A water closet needs 15" clear each side of its centreline (P2705.1), so
    # a bowl centred anywhere on HS2 lands at most 10" off W-M-BA2E's face — a clearance
    # FAIL at every position on that wall. The bowl's centreline has to come west of
    # x=3'-1" to clear the tub deck as well, which puts the whole fixture on HS1.
    #
    # COST, and it is real: the assembly goes 4 3/4" -> 6 3/4", so the wall thickens 1" onto
    # each side. RM-M-BATH2's north clear face moves 22'-1 5/8" -> 22'-0 5/8" and the hall
    # north of it goes 3'-6" -> 3'-5" (R311.6 wants 36"; still clear by 5"). Every dimension
    # in the BATH2 pass below is struck off the NEW face, and the shower + tub deck together
    # use the room's full remaining depth with nothing spare — moving this wall again means
    # redrawing both.
    Wall(uid="CMW122AAAA", tag="W-M-HS1", start_node="N-M-W2",
         end_node="N-M-BA2", assembly="INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-mr"), LayerMaterial(layer="gwb-b", material="gwb-mr"),), top=ft(9)),
    # W-M-HS2 follows W-M-HS1 to the same wet-wall assembly and the reason is
    # GEOMETRY, not plumbing: retyping HS1 alone put a 1" step in RM-M-BATH2's north face at
    # x=6'-0", and the tub deck straddles that line (x 4'-8.24"..7'-10 5/8"). The deck's head
    # would have had to be a stepped polygon returning 1" behind the bath for no reason
    # anyone could see. One plane at y=22'-0 5/8" costs one assembly swap.
    #
    # It earns the depth on its own terms too: the bath's filler and valve land in this
    # segment, directly behind FX-M-BATH2-TUB's head, and the 5 1/2" staggered cavity is
    # what a tub filler wants. The hall's south face moves 1" north over these 2'-0" with
    # it, matching HS1 — the band reads as one wall, which it always did.
    Wall(uid="CMW123AAAA", tag="W-M-HS2", start_node="N-M-BA2",
         end_node="N-M-D1", assembly="INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND), LayerMaterial(layer="gwb-b", material="gwb-mr"),), top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    # The 2x4 sections are 2" thinner than HS2. Move their whole sections 1" north
    # from the shared node line so the hall-side gypsum stays flush across the change.
    # Keep the nodes on y=22'-4" for the bath/laundry/study tees and pocket travel.
    Wall(uid="CMW124AAAA", tag="W-M-HS3", start_node="N-M-D1",
         end_node="N-M-E3", assembly="INT_2X4_PARTITION_HALF",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND), LayerMaterial(layer="gwb-b", material="gwb-mr"),), top=ft(9),
         alignment=face("center", offset=inch(1)),
         structural_role=StructuralRole.BEARING),
    Wall(uid="CMW125AAAA", tag="W-M-HS4", start_node="N-M-E3",
         end_node="N-M-C2", assembly="INT_2X4_PARTITION_HALF",
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND),), top=ft(9),
         alignment=face("center", offset=inch(1)),
         structural_role=StructuralRole.BEARING),  # FO-A-HALL lands on W-S-SN3 above
    # --- bath2 / laundry / study / closet block ---------------------------------
    Wall(uid="CMW126AAAA", tag="W-M-BA2E", start_node="N-M-D1",
         end_node="N-M-D2", assembly="INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-mr"), LayerMaterial(layer="gwb-b", material="gwb-mr"),), top=ft(9)),
    # ** SAME ASSEMBLY AS W-M-BA2E, SAME AXIS, AND BOTH HALVES OF THAT ARE DELIBERATE. **
    # This segment spent a few hours as an `INT_2X4_PARTITION` 8 3/8" (then 4 3/8") east of
    # the line, which is what a jog costs: two assemblies, a 1" step in both the bath's and
    # the closet's faces, a jog wall to close it, and a 2x4 cavity on the one wall in this
    # room a shower valve, a spout and a shower arm actually land on (BK-M-BA2E2 has always
    # called it a wet wall). It is back on N-M-D2 and back on the plumbing assembly: the two
    # segments are ONE wall on the drawing and one 5 1/2" staggered cavity on the job, split
    # only because W-M-CLN tees in at N-M-D2. Its current 6.52" thickness puts the west
    # face at x=94.74"; FX-M-BATH2-SH's pan east edge remains at x=94.615", leaving 1/8".
    # Bath face gwb-glass-mat: the shower backer, whole face (#27; notes/bath2_shower.md §6).
    Wall(uid="CMW127AAAA", tag="W-M-BA2E2", start_node="N-M-D2",
         end_node="N-M-D3", assembly="INT_2X6_STAGGERED_PLUMBING_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-glass-mat"),), top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    # W-M-LS and W-M-CLN2 (below) are RM-M-STUDY-CLOSET's west and south walls, and the study is
    # now a built-in call booth (FURN-M-STUDY-BENCH / -DESK). STAGGERED, originally
    # STAGGERED_DOUBLE_GWB at STC 52, not INT_2X4_RC_DOUBLE_GWB, which reaches STC 54 in
    # 1 1/2" less room: a resilient wall you fasten millwork to is rigidly bridged back to
    # no better than the bare partition (STC 36 then; that preset is uninsulated and STC 34
    # since 2026-08-31), and FURN-M-STUDY-DESK's cleats are screwed THROUGH
    # W-M-CLN2. Staggered studs take blocking and screws anywhere. Centred
    # (`alignment=None`), so each face moved 1 5/8" off the bare-partition retype.
    #
    # ** RETYPED AGAIN, TO THE SINGLE-GWB INT_2X4_STAGGERED_GWB, 2026-08-30. ** Same
    # staggered framing, same 3.5" fiberglass, one 5/8" gypsum layer per face instead of
    # two: the double layer was the more expensive half of the assembly to cut for the
    # material cost, not the insulation (`library/assemblies/`). No STC is claimed for
    # the single-layer build, but the staggered studs are most of what the double layer's
    # STC 52 bought over the bare partition's 36 in the first place — see the library note.
    # (That bare partition is UNINSULATED and STC 34 since 2026-08-31, so the gap this wall
    # opens over it is wider now, not narrower.)
    # 8.0" -> 6.75", so each face moved back 0.625" toward its own room; RM-M-LAUNDRY and
    # RM-M-CLOSET's numbers quoted below are the double-gwb figures, 0.625" shy of current.
    #
    # ** W-M-LS NO LONGER CARRIES ANY MILLWORK, AND THE RETYPE STILL STANDS. ** The owner
    # turned the booth 90 degrees the same day (plan/furniture_types.py): the bench moved off
    # this wall onto the north one, as a floor-standing plinth. What this wall is worth is
    # the thing it was always worth most for and the millwork argument was merely added to —
    # RM-M-LAUNDRY is on the far side, and a washer and a dryer are the loudest neighbours
    # any room in this house has. STC 36 to a spin cycle is what a call booth cannot have.
    # ** NOTE THE LAUNDRY'S OTHER WALL. ** W-M-HS3, laundry to RM-M-LIVING, is still on the
    # plain preset and has been UNINSULATED since 2026-08-31 (owner, knowingly). This wall
    # protects the STUDY from the spin cycle; nothing protects the living room from it.
    # Since 2026-08-29 it also carries DU-M-ERV-R-STUDY's riser and REG-M-SUP4 in its 5 1/2"
    # cavity, which only a staggered or a 2x6 wall has room for.
    Wall(uid="CMW128AAAA", tag="W-M-LS", start_node="N-M-E2",
         end_node="N-M-E3", assembly="INT_2X4_STAGGERED_X_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-mr"),), top=ft(9)),
    # The closet's north line, y=18'-0" since 2026-08-03 (was 17'-4"). See the NODES note
    # over N-M-D2: the 8" came out of RM-M-LAUNDRY and RM-M-STUDY-CLOSET, and the laundry's 40"
    # stacked pair is what says it could not be more.
    # Neither stacks on anything since W-B-CW2 went (2026-12-21); non-structural either way.
    # ** RETYPED TO MATCH W-M-CLN2, 2026-08-29 (owner), AND TWO REAL THINGS CAME WITH THE
    # CONSISTENCY. ** W-M-CLN and W-M-CLN2 are one wall on the drawing — the y=18'-0" line,
    # — and RM-M-CLOSET is a single room whose north boundary they
    # share. Retyping only CLN2 for the study booth put a 1 5/8" STEP in that boundary at
    # x=13'-4": the closet's north face read 17'-9 5/8" west of the step and 17'-8" east of
    # it. Squaring it up costs the closet nothing usable — 17'-8" was already its narrowest
    # point, so the room only loses the notch it never used.
    #
    # ** AND IT IS WHERE THE LAUNDRY SINK'S WATER RUNS. ** FX-M-LAUNDRY-SINK backs onto this
    # wall (its `wall_ref` names W-M-BA2E, which is the RISER's wall 3'-0" west, not the
    # wall the basin touches), and PR-B-CW-WASH / PR-B-HW-WASH now turn east out of W-M-BA2E
    # and travel 3'-8" along this wall to reach it. Through the 2x4 partition that was here
    # that leg bores every stud on the way and `mep.wet_wall_occupancy` grades it
    # `long_horizontal`; through a STAGGERED wall the pair threads the 5 1/2" cavity between
    # two offset stud rows and bores nothing. The consistency was the ask; this is the part
    # that pays for it.
    #
    # Centred like CLN2, so both faces move 1 5/8" — RM-M-LAUNDRY goes 47 1/4" deep to
    # 45 5/8", and FX-M-LAUNDRY-SINK, ED-M-LAUNDRY-RC1/DR1 and FURN-M-LAUNDRY-RACK all
    # followed it north. Nothing stood on the closet face. (Both figures are the
    # double-gwb retype; the single-gwb retype above gave 5/8" back — RM-M-LAUNDRY reads
    # 46 1/4" deep today, and the closet boundary below reads 17'-8 5/8".)
    # (`W-M-BA2N`, uid 8XB93RXT4G, was the 8 3/8"-then-4 3/8" jog wall that closed the step
    # between W-M-BA2E and W-M-BA2E2. The two are collinear again, so it has no length and is
    # deleted rather than shrunk. Never reuse the uid.)
    Wall(uid="CMW129AAAA", tag="W-M-CLN", start_node="N-M-D2",
         end_node="N-M-E2", assembly="INT_2X4_STAGGERED_X_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-mr"),), top=ft(9)),
    # Staggered per the W-M-LS note. It stacks on nothing (2026-09-07), like W-M-CLN beside
    # it: the basement's y=18' line west of x=18' is gone. The load goes into the deck instead: FS-M-WEST's joists run in x, this partition runs
    # ALONG them at y=216" mid-bay between the 208" and 224" lines, so
    # params/main_deck.py carries two `JoistReinforcement` blocking entries under it.
    Wall(uid="CMW130AAAA", tag="W-M-CLN2", start_node="N-M-E2",
         end_node="N-M-E4", assembly="INT_2X4_STAGGERED_X_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING, top=ft(9)),
    # --- RM-M-BATH2 drop-in tub deck knee walls ---------------------
    # The two framed sides of the box FX-M-BATH2-TUB drops into. 2x3 at 16" o.c. with
    # exterior-grade ply both faces and a mineral wool cavity — and that cavity is the one
    # in this house that must NEVER be swapped to fiberglass; the reasoning is on
    # TUBDECK_INT_2X3 in plan/assemblies/interior_wet.py and is a moisture argument, not a
    # thermal one.
    #
    # ELEVATION ARITHMETIC, which is the whole of the detail:
    #   0"        main storey datum (top of FS-M-WEST's joists)
    #   3/4"      top of subfloor  = `base_elevation`; the box is framed ON the deck, and
    #             the bath's mortar bed sits on this same sheet, not on the box
    #   20"       top of the 2x3 framing  = base + `top` (19 1/4"); the cap's flat 2x4
    #             blocking bears here and on ledgers against W-M-BA2E / W-M-HS1. The ledgers
    #             stop each side of AO-M-TUB-HEAD / -FOOT and the blocking spans the gap
    #   21 1/2"   top of that blocking (1 1/2" laid flat)
    #   22 1/4"   top of SL-M-TUBDK's 3/4" ply
    #   22 3/4"   finished deck: the 12 mm Corian top (drawn 1/2") = the slab's
    #             `top_elevation`, its 2 3/4" stack hanging below
    #   22 3/4"   THE BATH RIM: 21" of bath on a 1" mortar bed on the 3/4" subfloor.
    # The last two lines are the same number on purpose. The Corian U is cut to the rim
    # outline plus 1/8" for the silicone joint and the rim sits on max 1/8" spacers, so the
    # rim is level with the top and carries nothing — the bed does. Both knee walls' Corian
    # faces run up to 22 3/4" (`resolve/paneling.py` clamps a knee wall's band to its deck).
    #
    # NONBEARING and 20 3/4" tall: `integrity.wall_shorter_than_plates` only warns below the
    # 4 1/2" sole+double-top stack, so this frames as an ordinary wall with real studs,
    # plates and corners in the takeoff. Nothing bears on it and nothing checks that it
    # bears on anything.
    #
    # A note on the room: these axes stop at the room's finished faces and so never touch
    # W-M-BA2E's or W-M-HS1's own axes. That is deliberate — `resolve/rooms.py` polygonizes
    # wall AXES, so a box that reached the axes would close a face and carve RM-M-BATH2 in
    # two, taking 19.8 ft2 out of its area. As drawn, these are dangles inside the room's
    # face and the room still reads 72.8 ft2.
    Wall(uid="TD5N23A4SZ", tag="W-M-TUBDK-W", start_node="N-M-TUBDK-N",
         end_node="N-M-TUBDK-C", assembly="TUBDECK_INT_2X3",
         base_elevation=inch(0.75), top=inch(19.25),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="9HX5HSKNWD", tag="W-M-TUBDK-S", start_node="N-M-TUBDK-C",
         end_node="N-M-TUBDK-E", assembly="TUBDECK_INT_2X3",
         base_elevation=inch(0.75), top=inch(19.25),
         structural_role=StructuralRole.NONBEARING),
    # --- bedroom north wall ------------------------------------------------------
    # The ensuite is used by this bedroom's occupants, so acoustic decoupling is not worth
    # the 1/2" face step it creates at W-M-BDN2. Keep this symmetric 2x4 partition aligned
    # naturally on its axis. The bathroom face stays at y=13'-2 3/8", where the shower,
    # vanity, floor-heat stat and switch are fitted. PR-M-BATH2-* still has its 3 1/2"
    # cavity for the 3/4" PEX riser, and D-M-BATH2 remains hosted here.
    # Bath face gwb-glass-mat, as W-M-BA2E2 (#27).
    Wall(uid="CMW131AAAA", tag="W-M-BDN1", start_node="N-M-W3",
         end_node="N-M-D3", assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-glass-mat"),), interior_room="RM-M-BED", top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="CMW132AAAA", tag="W-M-BDN2", start_node="N-M-D3",
         end_node="N-M-C1", assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    # --- RM-M-MECH: framed MEP shaft closet, NW corner -------------
    # Lay out west to east so the shifted D-M-MECH interrupts only one module stud.
    Wall(uid="CMW137AAAA", tag="W-M-MECH-S", start_node="N-M-MECH1",
         end_node="N-M-MECH2", assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND),), top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="CMW138AAAA", tag="W-M-MECH-E", start_node="N-M-MECH2",
         end_node="N-M-MECH3", assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND),), top=ft(9)),
    # --- RM-M-MUD-CLOSET: framed south mudroom closet --------------
    # Replaces FURN-M-MUD-CLOSET-S (plan/furniture_types.py, now empty). The north
    # partition carries the closet's opening — the bypass slider in D-M-MUDC — and the
    # east return dies into the existing N-M-BA1 tee, so the room closes against
    # W-M-W1C (west), W-M-STOS (south) and these two.
    # Lay out from the east end so the shifted bypass cuts only three module studs.
    Wall(uid="KKVYSAJKZF", tag="W-M-MUDC-N", start_node="N-M-MUDC2", end_node="N-M-MUDC1",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE",
         layer_materials=(LayerMaterial(layer="gwb-b", material="gwb-ar", extent=AR_LOWER_BAND),), top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="21GE85HJDT", tag="W-M-MUDC-E", start_node="N-M-MUDC2", end_node="N-M-BA1",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING,
         layer_materials=(LayerMaterial(layer="gwb-a", material="gwb-ar", extent=AR_LOWER_BAND),), top=ft(9)),
    # --- RM-M-PANTRY: framed reach-in pantry, kitchen NW corner ----
    # Clear 73 1/4 x 26 inches. The 74 1/2-inch Eclisse RO spans between
    # the perpendicular stud faces, with its ends supported by those walls.
    Wall(uid="QY8YCE6XV3", tag="W-M-PAN-S", start_node="N-M-PAN1", end_node="N-M-PAN2",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", top=ft(9),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="HGVY43DYQH", tag="W-M-PAN-E", start_node="N-M-PAN2", end_node="N-M-PAN3",
         assembly="INT_2X4_PARTITION_HALF_SINGLE_PLATE", structural_role=StructuralRole.NONBEARING, top=ft(9)),
    # --- the fireplace surround ----------------------------------------------------------
    #
    # See the nodes above for the pier arithmetic and the 3 5/8"-wythe reasoning. This is the
    # elevation, and every datum lands on a whole modular course (2 2/3" per course, three
    # courses to 8"):
    #
    #     firebox opening bottom                      24"          course 9
    #     SEKTION slab top (since 2026-10-02)         36"          —
    #     flame centre                                34 3/16"     —
    #     opening top (20 3/8" unit)                  44 3/8"      —
    #     masonry head / lintel bearing               44 5/8"      cut course
    #     lintel band (BM-M-FIRE-LINTEL, steel)  44 5/8"..48 1/8"  —
    #     mantel shelf underside                      64"          course 24  <- WALL TOP
    #     mantel top (2 1/4", one brick bed)          66 1/4"      —
    #
    # ** 24" WAS 32" FOR ONE DAY AND THE OWNER PUT IT BACK (2026-09-11). ** 32" was the east
    # row's own sill line — WIN-M-LIV-E1/-E2 and WIN-M-EAST-MID all sit at 2'-8" (see the
    # row's note in OPENINGS below; the 2'-6" that comment used to claim was stale) — so one
    # datum served four openings, the BESTA counter died into the brick 2 1/4" below the
    # firebox sill (the identical 2 1/4" the three window sills clear it by), and the flame
    # sat at 42 3/16" against a seated eye of ~46-48", a 14" rise on the retired SE unit's
    # 28" top. ** ALL OF THAT WAS TRUE AND IT LOST ON PREFERENCE. ** The firebox is back at
    # 24" AFF, so the shared sill line with the east window row is GIVEN UP, the BESTA counter
    # at 29 3/4" now crosses the opening rather than dying under it, and the flame centre is
    # 34 3/16" — you look well down at the fire. The argument and the cost both live in
    # plan/electrical.py's EQ-M-FIREPLACE block; 24" is still 9 whole courses, which is the
    # one thing the drop did not spend. (Since 2026-10-02 the counter is the SEKTION line's
    # 36" slab and the east sills are 2'-10"; the BESTA figures above are history.)
    #
    # ** IT STOPS AT THE MANTEL, AND THAT IS THE OWNER'S CALL ABOUT WHAT THE OBJECT IS. ** A
    # breast running to the 9'-0" ceiling would be a chimney breast. One stopping 16" below
    # the 6'-8" door-head line is a low brick surround with a shelf — smaller, lighter, and
    # what "minimalistic" was asked for. The compositional argument for full height is that a
    # breast stopped AT the head line reads as a wainscot band that got cut off; 64" is
    # clearly below that line and reads as its own element, which is why 64" works and 80"
    # would not.
    #
    # ** base_elevation TAKES THE BRICK OFF THE FLOOR AND ONTO THE POUR. ** -1'-1 7/16" is
    # W-B-E1's bearing seat, so `top` is a HEIGHT of 6'-6 3/8" (78 3/8") off that seat and
    # not off the storey datum.
    #
    # ** THAT HEIGHT WAS 77 7/16" UNTIL 2026-09-06 AND IT WAS SHORT BY THE FLOOR FINISH. **
    # Every elevation in this design is quoted AFF and RM-M-LIVING's finished floor is not the
    # storey datum: 3/4" subfloor plus 3/16" lvp puts it at +15/16". A `top` of 77 7/16" landed
    # the mantel at 64" above the DATUM, i.e. 5'-3 1/16" AFF — and with it went all three of
    # the numbers this design is built on. 78 3/8" restores them together, which is the tell
    # that they were always one number:
    #   * mantel underside 5'-4" AFF, as designed;
    #   * 24 modular courses of VISIBLE brick (64" / 2 2/3"), exactly;
    #   * 11 5/8" from the firebox head to the mantel — the clearance quoted on
    #     SB-M-FIRE-MANTEL's `clear_height` and checked against Amantii's 4" rule. It was
    #     really 10 11/16".
    # The odd 14 3/8" between the pour and the floor line is where the fraction goes, and that
    # is the right place for it: it is buried in the floor, the mason never sees it, and the
    # visible coursing gets to start clean off the floor line.
    #
    # The brick rises 14 3/8" through FS-M-EAST's joist zone — as three piers standing in two
    # 4" joist pockets since 2026-09-19, see the stub block below; FO-M-FIRE was the hole
    # until then. 15/16" of it stands BELOW RM-B-GYM's ceiling plane
    # (-12 1/2" = the -11 7/8" joist soffit plus 5/8" of board), so a square of brick does
    # show in the gym — ERRATUM 2026-09-19, this line used to say nothing showed.
    # **Result: zero brick load on the floor**, which is why
    # preferences.toml's 50 plf wood-borne masonry limit does not arise here; a floor-borne
    # full-brick surround this size would have run 193-236 plf, 3.9-4.7x over it.
    # notes/east_breast_bearing.md works the a/L arithmetic and names the I-joist reference.
    #
    # No hearth extension: an electric firebox is outside NFPA 211, a hearth pad would be
    # decoration and it would eat the walk lane. And keeping the appliance ELECTRIC is what
    # keeps IRC R1001.2 — a 12" footing on undisturbed earth below frost, with no wood-floor
    # exception — off the table entirely. Put a real firebox in this and no detail survives.
    #
    # NONBEARING and no FramingSpec: the assembly is one masonry layer, there are no studs to
    # place. `guard` stays False — this is not an edge protection wall, so
    # `structural.masonry_guard_bearing` (which walks `Wall.guard` walls only) does not look
    # at it. NOTHING IN `haus check` GRADES THIS DETAIL: that check is scoped to guards and
    # `jurisdictions/minnesota/coverage.py` explicitly disclaims IRC R1001-R1004. A 0-FAIL
    # report here means nothing looked, which is why the note exists.
    #
    # ** THE PANEL IS FIVE WALLS AND THE FIREBOX IS A REAL HOLE (2026-09-06). ** W-M-FIRE was
    # ONE Wall, so it resolved to a 4-point rectangle and the 3D showed a solid brick slab
    # with EQ-M-FIREPLACE stuck on its face. Split into the courses a mason actually lays, the
    # masonry opening — 29 1/2" wide x 24" high, sill 24" AFF, head 48" AFF — is the
    # gap between the four elements, not a subtraction from one.
    #
    # `base_elevation` is absolute and `top` is a HEIGHT off it, so both columns below are
    # worked from the ABSOLUTE elevations, which is where the +15/16" finished floor lives:
    #
    #     wall               width    base (abs)   top (abs)   height
    #     W-M-FIRE-STUB-S    12 1/8"  -13 7/16"      15/16"    14 3/8"
    #     W-M-FIRE-STUB-M    12"      -13 7/16"      15/16"    14 3/8"
    #     W-M-FIRE-STUB-N    12 1/8"  -13 7/16"      15/16"    14 3/8"
    #     W-M-FIRE-PLINTH  45 1/2"      15/16"    24 15/16"  24"
    #     W-M-FIRE-JAMB-S   8"       24 15/16"    48 15/16"  24"
    #     W-M-FIRE-JAMB-N   8"       24 15/16"    48 15/16"  24"
    #     W-M-FIRE-HEAD    45 1/2"   48 15/16"    64 15/16"  16"
    #
    # The three AFF datums the design is built on: sill 24" (course 9), head 48" (course 18),
    # mantel underside 64" (course 24).
    #
    # ** THE SILL CAME BACK DOWN TO 24" AFF (2026-09-11, OWNER'S REVERSAL OF THE SAME DAY'S
    # DECISION). ** This block argued FOR 32" until this revision, and the argument is kept
    # here rather than deleted because it was not wrong — it was outvoted. It ran: the SE
    # corner unit sat with its top at 28", a foot under the seated eye, the
    # pattern-language review C9 asked for fire AT seated eye level, and 32" AFF bought a
    # 14" rise onto that old top while landing on course 12 exactly. The owner has looked at
    # it at 32" and reversed it: at 32" the firebox reads as a picture hung on the wall rather
    # than a hearth, the 45 1/2" panel is top-heavy with 32" of blank plinth under a 20 5/8"
    # hole, and the seated sightline the rise was bought for is met from the armchairs at
    # 5'-2" anyway. 24" AFF is exactly 9 modular courses, so the sill still lands on a bed
    # joint and no closer is cut below the opening. ** THE DESIGN REASON FOR 32" WAS NEVER
    # FALSIFIED — IT WAS OVERRULED, AND ON PREFERENCE. ** Nothing in `haus check` grades
    # either height (see the R1001-R1004 disclaimer above), so this comment is the whole
    # record of the trade and a future pass must not "restore" 32" on the strength of the
    # paragraph above without asking.
    #
    # ** THE 8" THE PLINTH LOST WENT INTO THE HEAD, NOT INTO THE PANEL. ** W-M-FIRE-HEAD grew
    # 11 3/8" -> 19 3/8" so the panel's top stays at 64 15/16" absolute — and the same rule
    # ran in reverse on 2026-09-20, when the opening took 3 3/8" back off it (19 3/8" -> 16").
    # The panel top has not moved either time, which is what keeps
    # FURN-M-FIRE-MANTEL on the brick, keeps the hand-measured 0" gaps against the two SEKTION
    # banks true (plan/living_east_run.py), and keeps the brick quantity flat — the opening moved,
    # the panel did not.
    #
    # ** THE HEAD IS ON A COURSE LINE SINCE 2026-09-20, AND THE CUT COURSE IS GONE. ** It was
    # 44 5/8" AFF — 16.7 modular courses, a deliberate cut, taken because the 20 5/8" opening
    # it capped was sized to a TRIMLESS appliance's 20 3/8" rough opening and a course line
    # would have left ~1" of daylight over it with no flange to hide it. The pocket behind
    # the panel is 24" high now (see AO-M-FIRE-NICHE in ROUGH_OPENINGS), so the masonry
    # opening is 24" too and the head lands at **48" AFF = exactly 18 courses**. Everything
    # above the plinth is whole courses top to bottom: sill 9, head 18, panel top 24, and the
    # spandrel to the mantel is 16" = 6 courses. Height was the only free variable here —
    # width is pinned at 29 1/2" by the 8" whole-brick piers (notes/east_breast_bearing.md:
    # "zero cut closers on the visible 45 1/2" opening") and depth by the building, so this is
    # the one dimension that could buy anything and it bought the coursing.
    #
    # ** WHY THE OPENING GREW AT ALL. ** Not for the coursing — for SUPPLIERS. The 4 1/2"
    # recess behind the brick was the sole-source constraint on this appliance (see
    # plan/equipment_types.py's EQ-T-FIREPLACE-EL); deepening the pocket to 11 1/2" opens the
    # field from two brands to roughly ten, and the height came along so the appliance and the
    # hole in the brick agree. The head is still closed by a STEEL ANGLE LINTEL, not a rowlock
    # — 29 1/2" of brick over an opening this wide is not a rowlock's job — and since
    # 2026-09-11 it is a modelled element, BM-M-FIRE-LINTEL below, rather than a drawing note.
    #
    # ** THE STUB LINE IS 1 1/4" NARROWER THAN THE PANEL. ** 44 1/4" against 45 1/2", so the
    # plinth corbels 5/8" over the outer piers at each end AT THE FLOOR LINE, buried under the
    # lvp and invisible.
    #
    # ** THE STUB IS THREE PIERS AND TWO 4" POCKETS (2026-09-19). ** FO-M-FIRE is gone with
    # its 2-ply LVL header, its four full-span trimmer plies, two LUS, two HHUS410 and the
    # I-joist web stiffeners; the joists run continuous to their mudsill seat and the mason
    # lays round them. Stations, off y=0 on the joists' own 16" module:
    #
    #     pier S   65 7/8" -> 78"        12 1/8"
    #     pocket   78"     -> 82"        4"      joist 005 on 80", 3/4" clear each side
    #     pier M   82"     -> 94"        12"
    #     pocket   94"     -> 98"        4"      joist 006 on 96", same
    #     pier N   98"     -> 110 1/8"   12 1/8"
    #
    # (Stations since the 2026-10-16 move, 16" south of the 2026-09-19 originals.)
    # Joists 004 (y=64) and 007 (y=112) need no pocket: they clear the stub line by 5/8" each
    # side already, which is the same 5/8" the 44 1/4" width was drawn for in the first place.
    # `structural.through_deck_clearance` grades all four gaps and governs on that 5/8".
    #
    # NO STEEL AND NO CAST LIGATURE over the pockets. W-M-FIRE-PLINTH's own first course
    # spans each 4" gap with a foot of bearing either side: M = 27.6 in-lb on S = 3.06 in^3 =
    # 9 psi against ~40 psi allowable flexural tension normal to bed joints, and it arches
    # before it bends. It does want a BOND BREAK — sill seal or building paper — over each
    # slot before it goes up: without one the plinth's bed joint bridges subfloor over ~29
    # in^2, worth ~43 plf against preferences.toml's 50. Inside the limit, but spending most
    # of the margin on a condition nobody can inspect once the plinth is up.
    #
    # The slots stay OPEN and UNMORTARED — they are clearance, not bearing. Pointing them up
    # is the one way to turn this detail back into brick standing on a joist.
    # FIREPLACE_BRICK_WYTHE is `layers=(brick, wash)`: the wash is LAST because these walls are
    # authored S->N on their own open_end pairs and so take outward sign +1, which lands layer 0
    # EAST against W-M-E1's studs. The wash is a coating (no depth), so the brick sits centred
    # on its node line where notes/east_breast_bearing.md worked it.
    # The middle pier keeps the retired stub's uid so one IFC GlobalId survives the split
    # (decision #16's habit); the two outer piers are minted by `haus fmt`.
    Wall(uid="Q9ZJ24BP84", tag="W-M-FIRE-STUB-S", start_node="N-M-FIRE-STUB-S",
         end_node="N-M-FIRE-PIER-S2", assembly="FIREPLACE_BRICK_WYTHE",
         base_elevation=inch(-13.4375), top=inch(14.375),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="ZG0Q6KGNXB", tag="W-M-FIRE-STUB-M", start_node="N-M-FIRE-PIER-M1",
         end_node="N-M-FIRE-PIER-M2", assembly="FIREPLACE_BRICK_WYTHE",
         base_elevation=inch(-13.4375), top=inch(14.375),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="XZPB2TEJ3P", tag="W-M-FIRE-STUB-N", start_node="N-M-FIRE-PIER-N1",
         end_node="N-M-FIRE-STUB-N", assembly="FIREPLACE_BRICK_WYTHE",
         base_elevation=inch(-13.4375), top=inch(14.375),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="4MHYR1HBC8", tag="W-M-FIRE-PLINTH", start_node="N-M-FIRE-S", end_node="N-M-FIRE-N",
         assembly="FIREPLACE_BRICK_WYTHE", base_elevation=inch(0.9375), top=inch(24),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="BVEVY6KVW8", tag="W-M-FIRE-JAMB-S", start_node="N-M-FIRE-JS-S",
         end_node="N-M-FIRE-JS-N",
         assembly="FIREPLACE_BRICK_WYTHE", base_elevation=inch(24.9375), top=inch(24),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="R8VJRRE4M6", tag="W-M-FIRE-JAMB-N", start_node="N-M-FIRE-JN-S",
         end_node="N-M-FIRE-JN-N",
         assembly="FIREPLACE_BRICK_WYTHE", base_elevation=inch(24.9375), top=inch(24),
         structural_role=StructuralRole.NONBEARING),
    Wall(uid="Z5314GVSNX", tag="W-M-FIRE-HEAD", start_node="N-M-FIRE-HD-S",
         end_node="N-M-FIRE-HD-N",
         assembly="FIREPLACE_BRICK_WYTHE", base_elevation=inch(48.9375), top=inch(16),
         structural_role=StructuralRole.NONBEARING),
]

OPENINGS = [
    # Exterior
    # Pushed east to N-M-N2 (2026-07-28, mudroom conversion): near jamb 6" off the tee
    # where W-M-STRW's bearing stack ties into this wall — as tight as the header's jack
    # studs and the stair wall's own king studs both want — so the closet run west of the
    # door reaches the west wall almost whole. See RM-M-MUDROOM below. The derived Therma-Tru
    # 38 3/8" RO (2026-10-29) grew west: 3 5/8" short of the MECH3 tee, its doubled hinge
    # pack backing W-M-MECH-E's end and that casing leg scribed to ~2 1/4".
    Door(uid="CMD201AAAA", tag="D-M-ENTRY", host="W-M-N3", type_ref="DT-EXT-SWING36",
         egress=True,
         # Its sill, pan and landing joint: plan/french_door_installations.py.
         position=from_node("N-M-N2", ft(0, 6)), hinge="west", swing="south",
         # Carries the walls above and the gable's roof strip (notes/header_spans_r602_7.md §6);
         # head cripples back the sheathing.
         header_spec="2-2x6"),
    # Stands directly under D-S-BALCONY, so the south face reads as one column of French
    # pairs. Its published 63 5/16" RO is re-centred at 8 11/32" off N-M-S1, like the pair
    # above (owner, 2026-10-29: the mirrored facade beats the stud module, suppressed).
    # Its sill, pan and joint cover: plan/french_door_installations.py. Swings IN, as the
    # ZAI product does (2026-12-21; it was drawn outswing).
    Door(uid="CMD202AAAA", tag="D-M-PORCH", host="W-M-S2", type_ref="DT-EXT-FRENCH60",
         position=from_node("N-M-S1", inch(8.34375)), swing="north",
         # Carries the walls above and D-S-BALCONY's sill (notes/header_spans_r602_7.md §6).
         header_spec="3-2x8"),
    # Interior
    # D-M-STAIR was here — the 32" swing in the west lane, onto the flight ST-B2M arrives in.
    # Retired 2026-08-24 with its host wall W-M-STRS; see WALLS. The stair head is open.
    # Pushed east to N-M-STRJ (2026-07-28, mudroom conversion): same 6" tee clearance as
    # D-M-ENTRY above it, off the bearing stair wall's jack studs. Renamed with the room.
    # Derived RO since 2026-10-29: PR-B-HW-SBATH's riser moved west into W-M-STOS for it.
    Door(uid="CMD204AAAA", tag="D-M-MUD", host="W-M-STOS2", type_ref="DT-INT-SWING32",
         position=from_node("N-M-STRJ", inch(8)), hinge="west", swing="north"),
    # South-wall basin: INT32 outswing moved north for sink clearance; its derived RO
    # (2026-10-29) leaves no room for full casing, so the powder-room face takes a 1 1/2"
    # casing (plan/millwork.py) and the living-room north leg scribes to 2.55".
    Door(uid="CMD205AAAA", tag="D-M-BATH1", host="W-M-BAE", type_ref="DT-INT-SWING32-PRIV-SOLID",
         position=from_node("N-M-BA1", inch(4)), hinge="south", swing="east"),
    # RM-M-MECH's hinged utility door, not the mudroom closets' bypass style.
    # At 3'-0" (3" further, 2026-12-29) APPL-M-TOWEL-WARMER fits between the corner and the
    # casing; both jamb packs stay inside the existing walls.
    Door(uid="CMD211AAAA", tag="D-M-MECH", host="W-M-MECH-S", type_ref="DT-INT-SWING30",
         position=from_node("N-M-MECH1", ft(3, 0)), hinge="west", swing="south"),
    # Shift the bypass opening 8" east; its 49" RO (Johnson 138F, 2W - 1in) clears the east
    # corner pack. The north swing puts the front lane and the cup pulls on the mudroom face.
    Door(uid="QBTZNWG6AG", tag="D-M-MUDC", host="W-M-MUDC-N", type_ref="DT-INT-BYPASS48",
         position=from_node("N-M-MUDC1", inch(16)), swing="north"),
    # The refrigerator obstructs ~23 inches of the old western bypass opening.
    # A 36-inch Eclisse cassette parks west, with the usable doorway at the east.
    # Frame x=218 3/4..293 1/4; mouth=257 1/4. Perpendicular walls support both
    # ends without separate jamb packs. RO head 83 1/4 above FINISHED floor, the kit's
    # published height (resolve/door_sizing; notes/pocket_frame_eclisse.md).
    Door(uid="MSJJGJTJ42", tag="D-M-PANTRY", host="W-M-PAN-S", type_ref="DT-POCKET-INT-36",
         position=from_node("N-M-PAN1", inch(41.25)), hinge="west",
         frame_end_supports=OpeningFrameEndSupports(
             start_wall_ref="W-M-C5B", end_wall_ref="W-M-PAN-E")),
    # ** AT x 2'-0 5/8"..4'-6 5/8" SINCE 2026-09-09, FLUSH AGAINST THE VANITY. ** The
    # RO's west jamb lands exactly at FX-M-BATH2-SINK's east face — zero gap, no setback for
    # casing, a scribe/filler against the cabinet end panel taking up the difference. That
    # replaces the answer this door carried for a few hours (a full stud-module station a bay
    # east of the vanity, bought by jogging W-M-BA2E2 8 3/8" east and dropping it to a 2x4):
    # the owner wanted a lighter touch, so THE JOG IS GONE ENTIRELY — the bath's east wall is
    # one plane on one assembly again — the vanity stays 48"x18", and the door is positioned
    # directly off the vanity instead of off the stud grid.
    #
    # (Both the cabinet and this station moved 5/16" west later the same day: the vanity's
    # first cut was struck off HALF W-M-W3's 13 7/8" nominal thickness rather than off its
    # finish face at x=6.635", which stood the carcass 5/16" off the wall. The face is the
    # datum; this station follows the cabinet, as it always has.)
    #
    # ** THIS BREAKS `structural.door_framing_module`, AND THAT IS ACCEPTED. ** 24 5/8" is
    # off W-M-BDN1's 16" module by ~8", with no legal station (32"/48") that keeps the door
    # off both the vanity and the shower. W-M-BDN1 is a NONBEARING 2x4 partition, so the
    # cost is one extra cut stud, not a header redesign — suppressed in preferences.toml.
    #
    # ** THE SHOWER PAYS FOR THE WALL, NOT FOR THIS DOOR. ** W-M-BA2E2 was flush (0"
    # clearance) against the shower pan's east edge, so pulling the wall back onto
    # W-M-BA2E's line took the pan with it: FX-M-BATH2-SH's position.x is 7'-0" ->
    # 6'-4 5/8" (plan/fixtures.py). That leaves 3 15/16" of wall between this RO's east
    # jamb and the pan — the casing margin, which the jogged version had spent.
    #
    # ** THE OUT-SWING STAYS.** It swings out because an out-swinging bathroom door cannot be
    # barricaded by a person who falls against it inside. RM-M-BED's side was re-checked at
    # this more-west station: FURN-M-BED's clearance to the swing arc still holds.
    #
    # ** THE HINGE IS STILL THE WEST JAMB.** The leaf opens back against W-M-BDN1 west of the
    # opening, which is what keeps the arc off the bed — hinged east the disc reaches the
    # bed's face at full radius. That argument is unchanged by the station moving west; it
    # gets easier, not harder, since the arc is now further from the bed.
    # ** 2'-8" SINCE 2026-09-15, WAS 2'-6", AND IT GREW EAST. ** The 2026-09-09 note above
    # is the constraint: this RO's WEST jamb is flush against FX-M-BATH2-SINK's east face at
    # 24 5/8", zero gap, and `from_node` anchors exactly that jamb — so widening moves the
    # EAST jamb and the vanity detail survives untouched. Widening west would have put the
    # opening into the vanity.
    #
    # Derived 34 1/4" RO since 2026-10-29 (owner: keep 32"): the east jamb grew 2 1/4", so
    # the bed and nightstands moved 0.6" east and ED-M-BED-RC9 went behind the nightstand
    # (deleted the same day; ED-M-BED-RC8 there is the GFCI now).
    Door(uid="CMD206AAAA", tag="D-M-BATH2", host="W-M-BDN1", type_ref="DT-INT-SWING32-PRIV",
         position=from_node("N-M-W3", inch(24.635)), hinge="west", swing="south",
         doorway=BEDROOM_ZBAR),
    # FX-M-BATH2-TUB is serviced from behind (2026-12-26): a framed hole through each wall, closed
    # by FURN-M-BATH2-TUBDK-AP-N (hall) and -AP (closet), lined and gasketed. Heads stop 1/4"
    # under the deck's 20" soffit. Nonbearing walls: the head nails between the kings, no jacks.
    # AO-M-TUB-HEAD's kings stand inside the end studs of W-M-HS1 and W-M-HS3.
    RoughOpening(uid="AVXKTD5R4Q", tag="AO-M-TUB-HEAD", host="W-M-HS2", position=from_node("N-M-BA2", inch(3)),
                 width=inch(20.25), height=inch(15.25), sill_height=inch(4.625),
                 header_spec="2-2x6", header_jacks=0),
    RoughOpening(uid="CC0F0HBPAX", tag="AO-M-TUB-FOOT", host="W-M-BA2E2", position=from_node("N-M-D2", inch(3.25)),
                 width=inch(14.25), height=inch(14.25), sill_height=inch(5.375),
                 header_spec="2-2x6", header_jacks=0),
    # Pocket, not the 56" bifold it was. The leaf parks east inside W-M-HS4,
    # which hosts nothing and now never may: `mep.pocket_occupancy` refuses a pipe, a
    # register or a wall-mounted device anywhere in the cavity, and nothing hangs on that
    # 4'-8" of hallway wall again. The uid is kept through the retype so the IFC GlobalId
    # survives, the same way the ED-*-LT luminaires were re-typed in place.
    #
    # The cavity crosses N-M-E3, where W-M-LS tees in, and that is legal here rather than
    # in general: a pocket only occupies floor to 6'-8", so this wall's double top plate
    # runs continuously above it and its bottom plate below. W-M-LS ties to both, plate to
    # plate, and only its vertical edge floats against the split jamb — a floating drywall
    # corner. Nothing over the pocket takes a fastener longer than 1"
    # (`tables.POCKET_MAX_FASTENER`) or it reaches the leaf.
    #
    # ** 11 1/2" EAST SINCE 2026-11-07 (owner), SO ITS STRIKE PACK STANDS UNDER A BEAM END. **
    # BM-S-BATH-E's south end (605 lb) bears on W-S-SN3's plate at x=10'-0", over this wall. RO x=10'-1 1/2"..13'-1 1/2": the strike pack
    # (two jacks x 118 1/2..121 1/2", king west of them) stands under it, so the header
    # carries uniform load only and reads Boise's p.9 36' cell on two trimmers (2026-11-28,
    # notes/header_spans_r602_7.md §4). The cavity runs to
    # x=16'-4" (Eclisse RO 196"), still clear of N-M-C2. The east jamb meets W-M-LS's
    # laundry face, which takes that casing leg (`advisory.casing_clipped`), and the tower
    # moved east under the opening with the tub west of it (plan/fixtures.py).
    Door(uid="CMD207AAAA", tag="D-M-LAUN", host="W-M-HS3", type_ref="DT-POCKET-INT-36",
         position=from_node("N-M-D1", inch(23.5)), hinge="east", header_spec='2-ply 9.5" LVL',
         header_jacks=2,
         published_span=PublishedSpan(
             source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.9, 3-1/2\" VERSA-LAM 1.7 2650 Header Sizing Tables, Floor Beams",
             table="Floor Beams, floor load 40 psf live + 12 psf dead, 36'-0\" structure width, 8'-0\" clear span: 3-1/2\" x 9-1/2\" (not bolded: minimum end bearing 2 trimmer studs, 3\"); double 1-3/4\" substituted per the table note",
             member='2-ply 9.5" LVL',
             span=ft(8),
             load_psf=52.0,
             structure_width_ft=36.0,
             page="9",
             min_bearing_in=3.0,
             condition="a literal cell at the house's 36' width (p.4's header columns stop at 32'); the row is a floor beam carrying half the structure width of 40+12 psf floor, ~936 plf; this header carries FO-A-HALL's trimmer strip of FS-ATTIC, W-A-HALL-S on it, W-S-SN3 and FS-S-WEST's subfloor strip, ~240 plf, because neither floor frames onto this line; BM-S-BATH-E's reaction, off W-S-SN3, lands on the strike pack through squash block P-S-SN3-SQUASH, not in the span; clear span 74 1/2\" (36\" RO + 38 1/2\" cavity) against the row's 96\"; two trimmer studs each end (header_jacks=2); roof framing on exterior walls only; lateral support at each support and along the compression edge (plates and head cripples); dry use; uniform load only; see notes/header_spans_r602_7.md §4")),
    # Offset 6 11/16" off N-M-E4, not the 1'-2 11/16" it was: N-M-E4 moved north 8" with the
    # closet line, and this offset moved the same 8" so the door itself did not
    # move. 6 11/16" clears the corner stud pack (the D-M-MECH margin); the wall is only
    # 4'-2" long now, so the door cannot move further south.
    #
    # **Glazed since 2026-08-29, for borrowed light.** RM-M-STUDY-CLOSET is 19.3 sf of `office`
    # occupancy with NO window at all — the only habitable room in the house with none — and
    # it clears R303.1 solely on Exception 1's electric-light substitute (1500 lm over 19 sf
    # = 37 fc). W-M-C3 is the centre bearing wall and its far side is RM-M-LIVING, whose east
    # row is three 27x48 units; a glazed leaf is the one way daylight reaches this room
    # without cutting an opening in a bearing wall or the envelope.
    #
    # Trimless since 2026-10-09 to match D-M-BED2's kerfed hardwood jamb. The 30" RO,
    # bearing header, outward swing and uid stay put. Pull-set is flush toward RM-M-LIVING;
    # copying the bedroom's push-set would recess this outward-swinging leaf on that face.
    # D-S-PLANT keeps the ordinary cased glazed type. Both require tempered door glazing.
    #
    # This buys the ROOM daylight; it does not buy the CHECK anything. `_room_windows` skips
    # doors, so `code.R303_1_light_and_ventilation` still reports 0.0 sf of glazing here and
    # still passes RM-M-STUDY-CLOSET on Exception 1. That is the honest accounting: R303.1's 8% is
    # measured on glazing to the outdoors, and a borrowed-light leaf is not that.
    #
    # `office` is not a sleeping occupancy, so there is no R310 exposure — and since the
    # 2026-08-29 `exterior_only` fix there could not be one anyway.
    # Derived RO since 2026-10-29; ED-M-STUDY-SPOT moved 1" north to clear it.
    # ** OPENS TO 174 DEG (owner, 2026-11-03), out of the walkway. ** A 3" magnetic holder on
    # W-M-C2's living face ~29" south of the hinge: 180 - asin(3/29) = 174.1 deg, deep enough to clear
    # the lever.
    Door(uid="CMD208AAAA", tag="D-M-STUDY", host="W-M-C3", type_ref="DT-INT-SWING30-GLAZED-TRIMLESS",
         position=from_node("N-M-E4", inch(9)), hinge="south", swing="east",
         maximum_opening_degrees=174,
         header_spec='2-ply 9.5" LVL',
         published_span=PublishedSpan(
             source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.6, 3-1/2\" VERSA-LAM 1.7 2650 Header Look Up Tables",
             table="Door and window headers, Roof + 2 Floors (no mid support), roof load 50 psf snow (115%) + 15 psf dead, 32'-0\" structure width, 3'-2\" clear span: 5-1/4\" (not bolded, single trimmers); double 1-3/4\" substituted per the table note, at the smallest 1-3/4\" depth, 9-1/2\"",
             member='2-ply 9.5" LVL',
             span=ft(3, 2),
             load_psf=65.0,
             condition="the row is 65 psf x 18' + 2 x 52 psf x 16' + 160 plf = 2,994 plf; this header carries the ridge line (900 plf), FS-ATTIC (756), FS-S-WEST and -EAST (18' x 52 = 936) and two walls (~150), 2,742 plf; its floors alone are 1,692 plf against the row's 1,664, covered by the roof term (900 against 1,170); deflection L/360 live, L/240 total; dry use; uniform load only; see notes/header_spans_r602_7.md section 5a")),
    # ** 6'-0" OFF N-M-D3 SINCE 2026-09-15. ** `from_node` resolves to the NEAR JAMB, so
    # the RO is x=170"..202". The king is centred between this opening and D-M-BATH2:
    # its east edge is x=153.3175", and the matching 16" east nightstand ends 0.6825"
    # short of this RO, outside the leaf's swing sector. The original 16" move keeps the
    # opening at the same 16" residue off x=98", so it interrupts exactly the two studs any
    # 32" opening must and `structural.door_framing_module` reads the same as before. The
    # remnant to W-M-C1's bedroom face at 212 1/8" is 10 1/8", which is jamb-pack room.
    #
    # The hinge stays at the EAST jamb and the leaf swings into the living room. Three
    # devices moved with the opening in 2026-09-15 — see ED-M-BED-SW (mep_electrical.py),
    # ED-M-BED-RC2 (electrical.py) and ED-M-BED-SW2 (lighting_main.py).
    Door(uid="CMD210AAAA", tag="D-M-BED", host="W-M-BDN2", type_ref="DT-INT-SWING32",
         position=from_node("N-M-D3", ft(6, 0)), hinge="east", swing="south"),
    # Second bedroom <-> living connection, straight through the centre bearing wall.
    # Trimless (kerfed hardwood jamb, no casing) so it reads as a slot in the wall from
    # both rooms. W-M-C1 is BEARING, so the solver's framing tables supply the header.
    # Moved one 16" stud bay NORTH on 2026-10-03 for FURN-M-BED-DESK on the east wall.
    # ** 32", HINGED SOUTH, SWINGS INTO THE BEDROOM SINCE 2026-10-05. ** It swung into the
    # living room's main lane. Push-set (see DT-INT-SWING32-TRIMLESS-PUSH), so the living
    # room still sees a near-flush leaf. The south jamb stays at y=6'-9"; the RO ends at
    # 9'-5". The open leaf parks along the desk's north end (12 3/4" clear), and both switch
    # gangs moved to the north (latch) jamb.
    Door(uid="CMD212AAAA", tag="D-M-BED2", host="W-M-C1", type_ref="DT-INT-SWING32-TRIMLESS-PUSH",
         position=from_node("N-M-S1", ft(6, 9)), hinge="south", swing="west",
         doorway=D_M_BED2_SADDLE,
         header_spec='2-ply 9.5" LVL',
         published_span=PublishedSpan(
             source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.6, 3-1/2\" VERSA-LAM 1.7 2650 Header Look Up Tables",
             table="Door and window headers, Roof + 2 Floors (no mid support), roof load 50 psf snow (115%) + 15 psf dead, 32'-0\" structure width, 3'-2\" clear span: 5-1/4\" (not bolded, single trimmers); double 1-3/4\" substituted per the table note, at the smallest 1-3/4\" depth, 9-1/2\"",
             member='2-ply 9.5" LVL',
             span=ft(3, 2),
             load_psf=65.0,
             condition="the row is 65 psf x 18' + 2 x 52 psf x 16' + 160 plf = 2,994 plf; this header carries the ridge line (900 plf), FS-ATTIC (756), FS-S-WEST and -EAST (18' x 52 = 936) and two walls (~150), 2,742 plf; its floors alone are 1,692 plf against the row's 1,664, covered by the roof term (900 against 1,170); deflection L/360 live, L/240 total; dry use; uniform load only; see notes/header_spans_r602_7.md section 5a")),
    # O-M-HALL (the old cased pass-through) retired 2026-07-28 with its host wall W-M-C4:
    # the full 4'-2" is open now. Sills raised 2'-0" -> 3'-0" (2026-07-30 facade pass) so
    # every main/second head on the west face lands on one shared 6'-0" line (27" units at
    # 3'-0" sill, 14" units at 4'-0"). Both moved 4" south on 2026-08-15 with W-M-W4's stud
    # grid (see NODES); offsets are authored off the wall's far node so they don't move
    # automatically and had to be rewritten by hand.
    #
    # Four exact main/second columns now order the west face: 4'-0", 10'-8", 20'-0" and
    # 24'-8". The 10'-8" suite header replaces the one
    # ladder-backing rung it crosses at W-S-W3's tee; opening framing takes precedence over
    # finish backing there. The 31'-4" service group also columns on the shared facade grid.
    # W1 moved one 16" bay south on 2026-10-04 with WIN-S-PLANT3: the bedroom pair's
    # midpoint is y=88", 7.87" north of the finished room/seat centre instead of 15.87".
    Window(uid="CMX301AAAA", tag="WIN-M-BED-W1", host="W-M-W4",
           type_ref="WT-2736-TT", position=from_node("N-M-SW", ft(2, 10.25)), hinge="north",
           sill_height=ft(3)),                                                # y 4'-0"
    Window(uid="CMX302AAAA", tag="WIN-M-BED-W2", host="W-M-W4",
           type_ref="WT-2736-TT", position=from_node("N-M-SW", ft(9, 6.25)), hinge="south",
           sill_height=ft(3)),                                               # y 10'-8"
    # South face, bedroom: centres 4'-0" and 14'-8", both STUD LINES on W-M-S1's grid.
    # S1 stacks under WIN-S-PLANT1; S2 stacks under WIN-S-PLANT4, which took over this stud
    # line from D-S-DECK-W when that door was deleted on 2026-09-03 — the column survives the
    # swap intact, because the window inherited the door's exact centre (see
    # plan/storeys/second.py). Sill 2'-8" puts heads at 6'-8" with the doors. Moved 8" east
    # off the old 3'-4"/8'-8" bay centres when units narrowed 42" -> 30" (WT-3048,
    # 2026-08-01) — a 30" RO wants a stud line, not a bay centre
    # (structural.window_framing_module, held by test_catlin_contract_m3).
    #
    # S2 was at 9'-4" until 2026-08-24. It moved 5'-4" east (four stud bays, so the grid
    # phase is unchanged) to column with D-S-DECK-W instead of with WIN-S-PLANT2.
    Window(uid="CMX303AAAA", tag="WIN-M-BED-S1", host="W-M-S1",
           type_ref="WT-3048", position=from_node("N-M-SW", ft(2, 9)), hinge="east",
           sill_height=ft(2, 8), header_spec="2-2x6"),
    Window(uid="CMX304AAAA", tag="WIN-M-BED-S2", host="W-M-S1",
           type_ref="WT-3048", position=from_node("N-M-SW", ft(13, 5)), hinge="west",
           sill_height=ft(2, 8), header_spec="2-2x6"),  # CD-M-DATA-PORCH bores the rim over it
    # Offset bumped 4'-5" -> 4'-11" when N-M-W2 pushed 6" north, keeping the
    # window on the same bay. Retyped WT-1424-T -> WT-2736-T and moved to 19'-8" on
    # 2026-08-15 for the west face's third column (WIN-S-SUITE2 above it): a 14" RO
    # centres on a bay centre, a 27" on a stud line — 8" apart, so 14" can never column
    # with 27" (the 8" rule). Sill drops to 3'-0" for the shared 6'-0" head line;
    # `-T` stays since R308.4.5 tempers any bathroom sill under 60". Fixed since
    # 2026-10-21; bathroom ventilation is provided by mechanical exhaust.
    Window(uid="CMX305AAAA", tag="WIN-M-BATH2", host="W-M-W3",
           type_ref="WT-2736-FIX-T", position=from_node("N-M-W3", ft(5, 10.25)),
           sill_height=ft(3)),                                               # y 19'-8"
    # Paired with WIN-S-VANITY-W at the centre of the 4'-0" room band. The 14" RO fits
    # wholly between studs. Tempered because the safety-glazing check treats the wet-room
    # location as hazardous below 60" — and at a 3'-6" sill it still is, so the `-T` stands
    # for the same reason it always did.
    # ** SILL 4'-0" -> 3'-6" ON 2026-09-12, AND IT TRADES THE HEAD LINE FOR THE CENTRE LINE.
    # ** Owner's call, on the facade: the 14" family now reads CENTRED on the 27" family
    # instead of hung from its head. The 27" units span 36"..72" off their 3'-0" sill, midline
    # 54"; a 24"-tall unit at a 3'-6" sill spans 42"..66" — the SAME 4'-6" midline, exactly.
    # At the old 4'-0" sill it shared the 6'-0" head and sat 6" high of that centre, which is
    # what left a deep blank sill under each small unit. So these four 14" leaves are a
    # deliberate exception to the west face's 6'-0" head line (guide/windows-facade.md,
    # head lines): they head at 5'-6" and hold 4'-6" instead. The 27" units did NOT move.
    # 1'-3" off N-M-W1 since 2026-08-29, restoring y=25'-3" after that node moved 2" north
    # with the y=26'-6" line — same compensation, same reason, as the WIN-M-MUD-W note below.
    # Operable since 2026-10-31 (Max Light tilt-turn): a second ventilation path beside
    # the ERV. Still tempered per R308.4.5.
    Window(uid="FGWPV572DB", tag="WIN-M-BATH1-W", host="W-M-W2", type_ref="WT-1424-TT-T",
           position=from_node("N-M-W1", inch(16.5)), hinge="north", sill_height=ft(3, 6)),       # y 24'-4"
    # Picture unit centred y=31'-4", the aisle centreline (FURN-M-MUD-BENCH sits
    # 3/4" north of it, plan/placeables.py). Re-authored off N-M-MECH1: a `from_node` offset is
    # measured from the host's *start* node, so when the 2026-07-28 MECH split made
    # N-M-MECH1 the start, the window silently slid 2'-8" south. 1'-5" off N-M-MECH1 restores
    # y=31'-4" — a bay centre, so the 14" RO stays inside a stud bay.
    # ** SILL 4'-0" -> 3'-6" ON 2026-09-12, AND IT TRADES THE HEAD LINE FOR THE CENTRE LINE.
    # ** Owner's call, on the facade: the 14" family now reads CENTRED on the 27" family
    # instead of hung from its head. The 27" units span 36"..72" off their 3'-0" sill, midline
    # 54"; a 24"-tall unit at a 3'-6" sill spans 42"..66" — the SAME 4'-6" midline, exactly.
    # At the old 4'-0" sill it shared the 6'-0" head and sat 6" high of that centre, which is
    # what left a deep blank sill under each small unit. So these four 14" leaves are a
    # deliberate exception to the west face's 6'-0" head line (guide/windows-facade.md,
    # head lines): they head at 5'-6" and hold 4'-6" instead. The 27" units did NOT move.
    #
    # It stopped columning with WIN-S-BATH-W on 2026-08-21 and stays here anyway: the bench
    # centreline is what fixes this window, and N-M-MECH1 is on 33'-4" where it has always
    # been. It was the second storey's chase that moved.
    Window(uid="CMX306AAAA", tag="WIN-M-MUD", host="W-M-W1",
           type_ref="WT-1424-FIX", position=from_node("N-M-MECH1", ft(1, 5)),
           sill_height=ft(3, 6)),
    # South living pair: centres x=26'-8"/32'-0" stack under WIN-S-STUDY1/2 on the shared
    # 16" stud grid. S2 restores the west column retired in 2026; its RO x=25'-5"..27'-11"
    # is 17 11/32" from D-M-PORCH's east jamb, so it takes the tempered twin WT-3048-T.
    Window(uid="CMX308AAAA", tag="WIN-M-LIV-S2", host="W-M-S2",
           type_ref="WT-3048-TT-T", position=from_node("N-M-S1", ft(7, 5)), hinge="west",
           sill_height=ft(2, 8), header_spec="2-2x6"),
    Window(uid="CMX307AAAA", tag="WIN-M-LIV-S1", host="W-M-S2",
           type_ref="WT-3048-TT", position=from_node("N-M-SE", ft(2, 9)), hinge="east",
           sill_height=ft(2, 8), header_spec="2-2x6"),
    # East row respaced (2026-07-30 facade pass): the facade favors within-storey rhythm
    # over between-storey stacking here, so this row runs as even as its own grid allows.
    # 2026-08-27: retyped WT-2736 -> WT-2748 (36" -> 48"), same 27" bearing width, so the
    # near-jamb offsets and the beat are untouched and the row carries one head line.
    #
    # ** 2026-11-01: the row rose 9/32" again, 2'-10" -> 2'-10 9/32", when the deck's cap gave way
    # to plywood under a 7 mm plank: the counter stands on the plank, the sill stays on the
    # datum, and 9/32" restores the stool-to-slab plane (decision #112). **
    # ** 2026-10-02: E1, E2 AND WIN-M-EAST-MID ROSE 2'-8" -> 2'-10", HEADS 6'-8" -> 6'-10". **
    # The east wall became one SEKTION line under a 36" live-edge slab (plan/living_east_run.py),
    # and the owner wanted each STOOL TOP ON THE COUNTER TOP. The stool sits on the frame's
    # lower rail, historically sill + 2.953", and the slab top is 36 15/16" above the storey
    # datum (the finished floor is 15/16" up), so 34" lands the rail 1/64" proud. The
    # cherry stools meet the ash slab's back edge in one plane. The plan estimated
    # ~36" and a 4" lift; the model said 34". The second storey's row heads at 7'-0", 2" over.
    # Nothing grades stool-to-slab; re-measure if the leg, slab or window type changes.
    # 2026-11-07: Alucover TT stools now follow the measured 38 mm inward sash bottom,
    # 37 mm below the old rail. Dining's fixed stool retains 75 mm and meets the slab.
    # 2026-10-16: E1 and E2 moved one 16" module south with the fireplace, to 4'-0" and
    # 10'-8", still mirrored about the brick's y=88" with each RO 3 3/4" off it. The trio
    # (ROs 2'-10 1/2"..11'-9 1/2") now sits on the LVP. E1 columns with WIN-S-STUDY3 again
    # (2026-11-08):
    # STUDY3 sits at 4'-0" so FO-A-STAIR's trimmer lands outside its header span.
    Window(uid="CMX309AAAA", tag="WIN-M-LIV-E1", host="W-M-E1",
           type_ref="WT-2748-TT", position=from_node("N-M-SE", ft(2, 10.25)), hinge="north",
           sill_height=ft(2, 10.28125)),
    Window(uid="CMX310AAAA", tag="WIN-M-LIV-E2", host="W-M-E1",
           type_ref="WT-2748-TT", position=from_node("N-M-SE", ft(9, 6.25)), hinge="south",
           sill_height=ft(2, 10.28125)),
    # ** A MULLED TRIAD ON THE DINING TABLE (2026-11-16). ** Three equal 27 1/2" lites in one
    # 84 1/2" RO (y 173 3/4"..258 1/4"), centred on y=18'-0", the table and the BED1/BED2 axis.
    # Its outer jambs land on BED1's north and BED2's south jambs above. Same sill as the row;
    # untempered (33" AFF). Replaced the 63" picture (2026-10-16), itself replacing
    # WIN-M-LIV-E3 and WIN-M-EAST-MID. Standing alternatives: DESIGN-LOG.md, "Dining window:
    # standing alternatives".
    #
    # W-M-E1 is BEARING; the house's 27" cap stays and this window keeps its named
    # `structural.window_framing_module` suppression. The header is read off Boise's table
    # (bolded row: double jacks), see notes/dining_window_header.md.
    Window(uid="83YR1VW00D", tag="WIN-M-DINING-E", host="W-M-E1",
           type_ref="WT-8448-FIX", position=from_node("N-M-SE", inch(173.75)),
           sill_height=ft(2, 10.28125), header_spec='2-ply 11.875" LVL', header_jacks=2,
           published_span=PublishedSpan(
               source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.5, 3-1/2\" VERSA-LAM 1.7 2650 Header Look Up Tables",
               table="Door and window headers, Roof Only + 1 Floor (no mid support), roof load 50 psf snow (115%) + 15 psf dead, 32'-0\" structure width, 7'-2\" clear span: 11-1/4\" (bolded: double 2x trimmers each end); double 1-3/4\" substituted per the table note, at the next 1-3/4\" depth, 11-7/8\"",
               member='2-ply 11.875" LVL',
               span=ft(7, 2),
               load_psf=65.0,
               structure_width_ft=36.0,
               min_bearing_in=3.0,
               condition="the row is for trusses over a 32' width with a full-width floor (18' of roof and 16' of floor on the header); W-M-E1 carries a zero-overhang ridge-beam rafter roof (17'-9 3/4\" run, ~8'-11\" to this wall) and FS-S-EAST's 17'-9 1/2\" I-joists (~8'-11\"), so both tributaries are about half the row's; Ps is 35 psf against the row's 50; the row assumes 80 plf of wall above and the second storey's 10' wall is ~100-120 plf, but the total (~1,030 plf) is under half the row's (~2,080 plf); the 11-7/8\" substitute is deeper than the tabulated 11-1/4\" at the same width; the bolded depth needs double trimmers, authored as header_jacks=2; deflection L/360 live and L/240 total; dry use; uniform load only; see notes/dining_window_header.md")),
    # Moved to the north wall 2026-07-30 with the sink (plan/placeables.py's kitchen header).
    # The north three-storey column moved 28'-0" -> 29'-4" so the window could
    # land dead-centre on FURN-M-KIT-SINKBASE: the counter run was exactly full and had no
    # slack to slide the sink, while the window had 16" stations to choose from — see
    # plan/placeables.py's kitchen header for the cabinet re-composition. 42" sill = counter
    # height. Host is W-M-N1.
    Window(uid="CMX313AAAA", tag="WIN-M-KITCH", host="W-M-N1",
           type_ref="WT-2736-TT", position=from_node("N-M-NE", ft(5, 6.25)), hinge="west",
           sill_height=ft(3, 6), header_spec="2-2x6"),
    # Relocated to the NE corner 2026-07-30 with the range/sink wall swap. Kept as a small
    # corner window rather than dropped: centre x=34'-0" is a bay centre off N-M-NE, clear
    # of WIN-M-KITCH by 20 1/2" and of the corner face by 10 3/8". Hinged west, and
    # WIN-M-KIT-E south: two sashes hinged toward the corner meet (window procurement §6).
    Window(uid="82WVR597PA", tag="WIN-M-KITCH-N", host="W-M-N1", type_ref="WT-1424-TT",
           position=from_node("N-M-NE", ft(1, 5)), hinge="west", sill_height=ft(3, 6)),
    # The kitchen's second small window, around the corner from
    # WIN-M-KITCH-N on the east wall, over FURN-M-KIT-N4's counter. Centre y=34'-0": 408"
    # off N-M-SE, 408 mod 16 = 8, so it is a BAY CENTRE on W-M-E1's own grid — a 14" RO
    # falls wholly inside one bay, breaks no stud and takes no header, the framing the four
    # attic WT-1424s already use. ``from_node`` is the NEAR jamb, so 33'-5" + 7" = 34'-0".
    # Sill 3'-6" (counter + 6" backsplash) and head 5'-6", matching both existing kitchen
    # units.
    #
    # ** WT-1424-TT, NOT -FIX **: operable, which is what answers "one of these should
    # open". WIN-M-KITCH-N beside it is the same unit, so the corner pair is two Max Light
    # tilt-turns (2026-10-31). ** Plain glass, not -T **: no door on this wall, no stair, not a
    # wet room — R308.4 names no clause.
    #
    # ** TWO OTHER BAYS WERE CONSIDERED AND SPENT. ** y=32'-8" is also a legal bay centre,
    # and it is behind the induction cooktop under APPL-M-HOOD. y=35'-4" leaves 1 3/8" of
    # wall to the inside corner face. 34'-0" is the only bay over N4's counter — and the
    # 13 7/8" it leaves from the hood's north end (y 387 1/8") to the RO is real clearance.
    #
    # It was 33'-4" while the plan for this work was being written, on W-M-E2's grid off
    # N-M-E1. That wall no longer exists: W-M-E1/E2 were merged for WIN-M-EAST-MID
    # (2026-08-24, see its note above), and on the merged wall's own grid — which starts at
    # N-M-SE — 33'-4" is a STUD LINE. The bay centres moved 8", not the window.
    Window(uid="G0Y75W9ZS1", tag="WIN-M-KIT-E", host="W-M-E1", type_ref="WT-1424-TT",
           position=from_node("N-M-SE", ft(33, 5)), hinge="south", sill_height=ft(3, 6)),
    # --- the firebox pocket, behind the W-M-FIRE-* breast ---------------------------------
    # ** A BLIND RECESS, NOT A HOLE (2026-09-20). ** `depth=inch(6)` is the whole point: the
    # appliance sits in a pocket cut back into W-M-E1 behind the brick, and the sheathing,
    # the 4" of ccSPF, the girt and the cladding run past it unbroken. Authored as a through
    # opening — the only kind that existed before this pass — it would have deleted 4.9 SF of
    # each of those to the east yard, counted as east glazing in `building_science.wwr`,
    # billed as a window at `preferences.window_u` in the block load, and raised an
    # `integrity.reveal_concentric` UNKNOWN against the masonry opening in front of it.
    #
    # ** WHY 6" AND NOT 6 1/8". ** The stack is paint 0.01" + gwb 5/8" + stud 5 1/2", so the
    # sheathing's inner face is at 6.135". Any depth over 0.635" and at or under 6.135" cuts
    # exactly paint, board and stud bay; 6" is that number written the way the design states
    # it, with 0.135" of framing tolerance to the sheathing rather than a literal tuned to
    # the layer table. The pocket is 11 1/2" deep measured from the BRICK face, which is the
    # dimension the appliance is chosen against: 3 5/8" brick + 1 7/8" tie gap + 6". That is
    # the building's hard ceiling — going deeper means moving the panel west, off W-B-E1's
    # pour and onto the joists at 236 plf against a 50 plf limit (notes/east_breast_bearing.md).
    #
    # ** WHAT THE DEPTH BUYS IS SUPPLIERS. ** At 4 1/2" of recess every unit on the market
    # that fits is an Amantii (plan/equipment_types.py); at 11 1/2" it is about ten brands,
    # and infrared-quartz units are among them. Depth is what buys brands and width barely
    # matters, which is why the width did not move.
    #
    # ** GEOMETRY, AND THE WIDTH IS WIDER THAN THE APPLIANCE ON PURPOSE. ** 34" x 25", centred
    # on y=7'-4" like the panel, so `from_node` (the NEAR jamb) is 88" - 17" = 71" and the RO
    # spans y 71"..105". The appliance's own rough opening is 29 1/4" wide, so the pocket
    # leaves a 2 3/8" strip of clear cavity down each side of it — which is where ED-M-FIRE-RC
    # goes (plan/electrical.py). At 30" there was 3/8" a side and nowhere to put a box; the
    # masonry aperture in front is 29 1/2" either way, so the brick reveal laps the framed
    # edge 2 1/4" a side and the extra width is invisible. ** IT COSTS NO EXTRA STUD: ** it
    # breaks the studs at 80" and 96" at 30" and at 34" alike, and leaves the kings at 64" and
    # 112" standing. `needs_jamb_pack` gives it a header and jamb packs automatically, spanning
    # ~37" — still well under the `w_ft <= 4.0` float boundary FO-M-ERV-OA's note records, but
    # the resolved value is worth a look after any width change. `sill_height` is off the WALL BASE (W-M-E1's `base_ref_z` is 0"), NOT the
    # finished floor — the same two-datum trap the wall hydrants carry — so 24 7/16" puts the
    # recess bottom 1/2" under the masonry sill at 24 15/16" absolute, and its top 1/2" over
    # the 48 15/16" head. The brick reveal laps the framed edge all round, which is what a
    # 1/2" of margin per side is for.
    RoughOpening(uid="MGNV9YBS74", tag="AO-M-FIRE-NICHE", host="W-M-E1",
                 position=from_node("N-M-SE", inch(71)),
                 width=inch(34), height=inch(25), sill_height=inch(24.4375),
                 depth=inch(6),
                 header_spec='2-ply 9.5" LVL',
                 published_span=PublishedSpan(
                     source="Boise Cascade EWP, VERSA-LAM 1.7 2650 Header Guide (Eastern), 06/2009 r 07/21/2011, p.6, 3-1/2\" VERSA-LAM 1.7 2650 Header Look Up Tables",
                     table="Door and window headers, Roof + 2 Floors (no mid support), roof load 50 psf snow (115%) + 15 psf dead, 32'-0\" structure width, 3'-2\" clear span: 5-1/4\" (not bolded, single trimmers); double 1-3/4\" substituted per the table note, at the smallest 1-3/4\" depth, 9-1/2\"",
                     member='2-ply 9.5" LVL',
                     span=ft(3, 2),
                     load_psf=65.0,
                     condition="the row is 2,994 plf (65 psf x 18' + 2 x 52 psf x 16' + 160); W-M-E1 carries the roof (445 plf), FS-S-EAST (463), FS-ATTIC (374) and two walls (~190), 1,472 plf, plus BM-M-SPIRAL's end, 1,620 lb on the two full-height kings south of the opening, not on this header; deflection L/360 live, L/240 total; dry use; uniform load only; see notes/header_spans_r602_7.md section 5a")),
]

ROOMS = [
    # RM-M-HALL and RM-M-STAIR were both retired into this claim:
    # opening the centre line and shortening W-M-STRS left one polygonized face spanning
    # living room, old hall band and stair well, so a second seed in the same face would
    # bill the floor twice. Removing W-M-STRS outright only widens that same
    # face — the seed and the claim are unchanged. 768 sf is the honest walkable area, stair included.
    # Main-floor finishes revised 2026-08-02 (plans/TODO.md §Hardwood): solid oak is
    # upstairs (the attic study and the second floor) — living/study here go LVP, bed/closet carpet.
    #
    # Since 2026-11-01 (decision #112) the whole main floor is wood (FS-M-NE replaced the
    # SL-M-DECK concrete band); the hard floors are LVP on the subfloor: one plane, no
    # polished band, no FinishZone. The hall, entry, closets, RM-M-BATH1 and RM-M-LAUNDRY
    # share it without thresholds; D-M-ENTRY keeps its own weather sill. Oak stays
    # upstairs. Doorway heights: notes/floor_heights.md.
    Room(uid="CMR401AAAA", tag="RM-M-LIVING", name="Great room", seed=pt(ft(27), ft(12)),
         occupancy=Occupancy.LIVING, floor_finish="lvp"),
    Room(uid="CMR402AAAA", tag="RM-M-BED", seed=pt(ft(9), ft(6)),
         occupancy=Occupancy.BEDROOM, floor_finish="catlin-carpet-raised"),
    # RM-M-BATH1 and RM-M-LAUNDRY were sheet vinyl and are LVP since 2026-09-05: both open
    # off the hall, which no longer carries a FinishZone of its own, so the plank simply
    # runs through — one floor, one product, no zone, no threshold and no grout to keep.
    # Neither is a wet room: a powder bath and a laundry are splash duty, and 7 mm Cotton Oak SPC is a
    # waterproof core. RM-M-BATH2 upstairs of the plumbing wall keeps its tile — it is a
    # full bath on its own radiant zone (FH-M-BATH2), which is where tile earns the mass.
    Room(uid="CMR403AAAA", tag="RM-M-BATH1", seed=pt(ft(2), ft(24, 6)),
         occupancy=Occupancy.BATHROOM, floor_finish="lvp",
         wall_lining_exceptions=(
             WallLiningException(
                 uid="J0FSF34P94", tag="LX-M-BATH1-W2", wall_ref="W-M-W2",
                 lining_ref="LIN-GWB-MR"),
         ),
         ceiling_lining_ref="LIN-CEIL-MR"),
    Room(uid="CMR404AAAA", tag="RM-M-BATH2", seed=pt(ft(4), ft(18)),
         occupancy=Occupancy.BATHROOM, floor_finish="catlin-tile-limestone",
         wall_lining_exceptions=(
             WallLiningException(
                 uid="0DBYNX5F4F", tag="LX-M-BATH2-W3", wall_ref="W-M-W3",
                 lining_ref="LIN-GWB-MR"),
         ),
         ceiling_lining_ref="LIN-CEIL-MR"),
    Room(uid="CMR405AAAA", tag="RM-M-LAUNDRY", seed=pt(ft(10, 6), ft(20)),
         occupancy=Occupancy.LAUNDRY, floor_finish="lvp"),
    # A 16 sf call booth behind a door: a study closet, not a habitable room, so R304/R305
    # do not reach it. Retagged from RM-M-STUDY 2026-11-02; the uid is unchanged.
    Room(uid="CMR406AAAA", tag="RM-M-STUDY-CLOSET", seed=pt(ft(15, 8), ft(20)),
         occupancy=Occupancy.STUDY_CLOSET, floor_finish="lvp"),
    Room(uid="CMR407AAAA", tag="RM-M-CLOSET", seed=pt(ft(13), ft(15, 4)),
         occupancy=Occupancy.CLOSET, floor_finish="catlin-carpet-raised",
         closed_to_services="the master suite's walk-in closet is dressed in, not a store room: no pipe or duct stands or hangs in it"),
    # Retagged from RM-M-STORAGE with the mudroom conversion: the front-door entry
    # vestibule, Occupancy.FOYER since 2026-11-14 (owner). 210.52(I) grades it only over
    # 60 sq ft, and its clear floor is under that.
    #
    # 2026-08-21, the floor: this and the two closets below read "sealed-concrete" until the
    # basement-ceiling overhaul put I-joists and 3/4" plywood under all three — FS-M-MECH's
    # since the west half was split (params/main_deck.py). A sealer needs a slab to seal,
    # and there is none. ``integrity.concrete_finish_needs_concrete_deck``
    # (checks/integrity/checks.py) is still what fails the build if that ever drifts back,
    # and it is the reason this room cannot simply carry the polish the dining end does.
    #
    # LVP matches the hall and both closets. The exterior sill is a separate
    # weather detail; keep boot water away from plank edges at D-M-ENTRY.
    Room(uid="CMR409AAAA", tag="RM-M-MUDROOM", seed=pt(ft(5), ft(31)),
         occupancy=Occupancy.FOYER, floor_finish="lvp",
         wall_lining_exceptions=(
             WallLiningException(
                 uid="7P4Y8EG912", tag="LX-M-MUDROOM-N3", wall_ref="W-M-N3",
                 lining_ref="LIN-GWB-AR"),
             WallLiningException(
                 uid="Z7Q35P12Q0", tag="LX-M-MUDROOM-W1", wall_ref="W-M-W1",
                 lining_ref="LIN-GWB-AR"),
         )),
    # Framed MEP shaft closet, replacing FURN-M-MUD-CLOSET-N: the
    # radon+plumbing riser rides its SW corner. STORAGE, not CLOSET: a service shaft, not a
    # place anything is hung or dressed in.
    #
    # The utility closet follows the mudroom LVP at D-M-MECH.
    Room(uid="CMR411AAAA", tag="RM-M-MECH", name="Utility closet", seed=pt(ft(3), ft(34, 6)),
         occupancy=Occupancy.STORAGE, floor_finish="lvp", unpainted=True),
    # Framed south mudroom closet, replacing FURN-M-MUD-CLOSET-S: the last
    # furniture closet becomes a real reach-in — 31 1/4" deep clear after the 2026-10-21 wall move
    # north on 2026-08-29 (34 3/4" before), bypass slider in its north partition. Tagged RM-M-MUD-CLOSET because RM-M-CLOSET (CMR407AAAA) already
    # names the dressing corridor. Occupancy.CLOSET — and the same wood deck under it (FS-M-MECH, the same
    # 10'-0" span beneath the mudroom).
    #
    # The boot closet follows the mudroom LVP. Its bypass bottom guide
    # is mounted on one flat plane at D-M-MUDC.
    Room(uid="G01HFSH967", tag="RM-M-MUD-CLOSET", seed=pt(ft(3), ft(28)),
         occupancy=Occupancy.CLOSET, floor_finish="lvp", short_label="MUD CL."),
    # The kitchen's framed reach-in pantry, replacing FURN-M-KIT-PANTRY-E,
    # -TALL-N and -TALL-S: a reach-in closet; 14.6 SF clear, 5'-10 1/4" x 2'-6".
    #
    # LVP like the rest of the wood main floor (SL-M-DECK's cast cap is retired).
    Room(uid="M3YNPA0YPJ", tag="RM-M-PANTRY", seed=pt(ft(21, 3), ft(34, 2)),
         occupancy=Occupancy.CLOSET, floor_finish="lvp"),
]

ALARMS = [
    # Off the seed, which sat under ED-M-BED-FAN: 3 ft past its blade tips and REG-M-SUP3.
    Alarm(uid="CMA701AAAA", tag="AL-M-BED", kind=AlarmKind.COMBO,
          type_ref="ED-T-ALARM-COMBO-KIDDE", room="RM-M-BED",
          circuit="CKT-LT-BACKUP", position=pt(ft(13), inch(124))),
    # The R314.3 "outside each separate sleeping area" alarm: in RM-M-LIVING, on D-M-BED2
    # (6 1/2" south of its centre: the box's bar needs a full 16" bay, #140, and the next one
    # north is narrowed by the sisters under W-S-SS2), the suite's only
    # door out (RM-M-CLOSET opens only into the bedroom).
    Alarm(uid="CMA702AAAA", tag="AL-M-HALL", kind=AlarmKind.COMBO,
          type_ref="ED-T-ALARM-COMBO-KIDDE", room="RM-M-LIVING",
          circuit="CKT-LT-BACKUP", position=pt(ft(20), inch(91.5))),
]

# Electric radiant floor — the main-storey comfort zones. Not a heating system (the heat
# pumps carry the house); these just warm barefoot floors. `in_slab(1/2")` is the uncoupling
# membrane and its bed over FS-M-WEST's plywood subfloor, not cast structure. Zones are drawn
# 4" off every clear face since mat can't run to a wall. The dining mat (FH-M-DINING) was
# retired 2026-11-01 with SL-M-DECK (decision #112): nothing left to embed it in. `stat` is
# the sensor point; the line-voltage thermostat is ED-M-BATH2-FH-STAT (plan/electrical.py).
FLOOR_HEAT = [
    # RM-M-BATH2's floor is over FS-M-WEST's I-joists since 2026-08-21, not over concrete:
    # the tile wants an uncoupling membrane over the 3/4" subfloor, and `embed` still reads
    # 1/2" because that membrane plus its bed is the same half inch the thinset was.
    # Deflection is the real difference — L/360 under an 18'-0" joist span against a slab
    # that barely moves — and `advisory.floor_finish_over_radiant` grades what sits on it.
    #
    # ** THIS MAT IS THE ROOM'S ONLY HEAT SOURCE, AND THAT IS WHY IT IS SIZED, NOT TRIMMED.
    # ** RM-M-BATH2 has no supply register — REG-M-EXH2 is an ERV EXHAUST and takes air out
    # — so there is no forced-air branch, no radiator and no baseboard in this room. It was
    # tempting to "correct" the 500 W this zone carried down to the ~80 W its old 6.7 ft2
    # polygon would justify at 12 W/ft2. That would have left the bathroom with 273 BTU/h
    # against a design load it cannot meet, i.e. unheated. The old number was wrong; the
    # answer is a bigger MAT, not a smaller wattage.
    #
    # The load it has to carry, at the -15 F of plan/site.py. The ENVELOPE half of it is
    # small because the envelope is very good: RM-M-BATH2 has one exterior surface, the west
    # wall, and one window in it — 76.4 ft2 of EXT_2X6 at R-40.7 over an 85 F delta is
    # 160 BTU/h, WIN-M-BATH2 is 6.75 ft2 of U-0.25 glass at 143 BTU/h, ceiling and floor are
    # both interior. ** ~303 BTU/h, and that is the number this file quoted for months. **
    #
    # ** THE ENGINE'S ROOM-SCOPED LOAD IS 673 BTU/h, NOT 303, AND THE DIFFERENCE IS AIR
    # (2026-09-12, BLD-08). ** `estimate_block_load(rooms={"RM-M-BATH2"})` adds the two
    # air-side terms the hand pass above simply left out — blower-door infiltration and
    # ventilation air — apportioned by this room's share of conditioned volume. That
    # apportionment is the part worth arguing with, and the note argues with it: a bathroom
    # on continuous ERV extract is where ventilation air LEAVES, not where it enters, so a
    # pro-rata slice of the house's ventilation load is charged to it twice over. The load
    # is somewhere between the two figures and nothing in this model can say where.
    # `mep.room_heat_source` reports the comparison as UNKNOWN for exactly that reason, and
    # notes/room_heat_loss_baths.md carries both passes. ** Do not "fix" this by shrinking
    # the load; the honest answer is an hour of Manual J. **
    #
    # ** THE ZONE IS 17.85 ft2 AND THE PRODUCT IS A REAL SKU. ** Schluter DITRA-HEAT-E-HK
    # **DHEHK12016**: 52.9 ft of twisted-pair cable, 16.0 ft2 at 3-stud spacing, 120 V,
    # **203 W, 1.7 A** (12.7 W/ft2). Cable, not mat, because this floor is an uncoupling
    # membrane already and because a cable is the only electric floor heat that will follow
    # a shape like this one — a mat is a fixed rectangle and cannot be cut. **Heating cable
    # cannot be shortened either**, so Schluter's rule is to buy the largest unit that does
    # NOT exceed the heated area and park the surplus in a "buffer zone": 17.85 authored
    # less 16.0 purchased leaves 1.85 ft2 of exactly that. Do not shrink this polygon below
    # 16.0 ft2 without dropping to DHEHK12011 (10.7 ft2 / 135 W), and do not grow it past
    # 21.3 without going up to DHEHK12021 — the wattage is a PURCHASED QUANTITY here, not
    # `area x 12`, and no supplier sells the number that formula produces.
    #
    # ** THE HONEST NUMBER, CORRECTED 2026-09-12: 17.52 ft2 x 22.8 BTU/h/ft2 = 399 BTU/h. **
    # This block read "16.0 ft2 x Schluter's 18.6 (82 F floor against 72 F operative) is
    # 298 against 303 — 98%, not a margin". Two things in that were wrong. **18.6 is
    # Schluter's 82 F EXAMPLE, not the design point**: their own delivered-output relation is
    # Q = 8.92 x dT^1.1 W/m2, and at the recommended 84 F floor over 72 F operative that is
    # 22.8 BTU/h/ft2 (see the field on the zone below). And the area is the POLYGON's
    # 17.52 ft2, not the purchased cable's 16.0 — the buffer zone is heated floor too, it is
    # simply not cable.
    #
    # ** SO IT IS 399 BTU/h AGAINST A 673 BTU/h ENGINE LOAD — 41% SHORT — AND THE
    # CONSTRAINT IS AREA, NOT WATTAGE. ** The DHEHK12016 draws 203 W = 693 BTU/h, well over
    # the room's load; it cannot deliver that because 17.52 ft2 of floor at 22.8 will not
    # carry it. Covering 673 BTU/h needs 29.5 ft2 of heated floor in a room that has 74.4 ft2
    # total, and the vanity, water closet, shower and tub deck take the rest. **A bigger
    # cable buys nothing here.** What the room has instead is real and is why this is not an
    # emergency: -15 F is the 99% design temperature, a bathroom is occupied in bursts, tile
    # has no surface-temperature cap so the floor can run well over 84 F on the coldest
    # morning, and the 673 figure itself over-charges the room for ventilation air (above).
    # ** But there is no headroom: if the window grows or the envelope worsens, this room
    # needs a SECOND heat source — a small panel or a toe-kick — not a bigger mat. **
    #
    # Keepouts are Schluter's, not invented: 2" off every wall and fixed cabinet, 7" off the
    # water closet's drain centreline (wax-ring heat), and **nothing under the tub deck** —
    # the handbook is explicit that cable may NEVER run under a bathtub platform or a
    # closed-toe vanity, because the trapped air cooks it. The polygon holds exactly 2.00"
    # at every one of those.
    #
    # ** EVERY NUMBER IN THIS POLYGON IS STRUCK OFF A WALL'S FINISH FACE ** — x=6 5/8" and
    # y=13'-2 3/8", which `Room.clear_face` now reports. A first cut used the old
    # axis-derived face (x=5/8") and ran six inches into the studs at 0 FAIL.
    #
    # ** IT IS DRAWN TO THE REAL FIXTURES NOW. ** Until 2026-08-29
    # `advisory.floor_heat_fixture_keepout` rebuilt each fixture's box from its TYPE's
    # (width, depth) and never applied `Fixture.rotation`, so the bath — authored at
    # rotation 90 — was graded as a 59"-wide EAST/WEST box, and this zone had to be drawn
    # around a phantom that was not there. The check reads the resolved, rotated footprint
    # off the canvas object now (checks/advisory/checks.py), which is what lets the polygon
    # follow the room instead of the bug. A zone drawn to the phantom also *passed* while
    # running under the actual tub, which is the more dangerous half of that defect.
    #
    # ** THE WATER-CLOSET BITE MOVED 2" SOUTH ON 2026-09-06 ** (234.615" -> 232.615"), and
    # for the same reason the vanity narrowed: the bowl stopped being a 28"-deep allowance
    # and became a real TOTO Carlyle II at 30". Its south face went from y=236.615" to
    # y=234.615", which left the old bite with ** zero ** of Schluter's 2" keepout instead of
    # two inches of it. Widening the bite is the safe direction -- it shrinks the polygon
    # from 17.85 ft2 to ~17.5 ft2, still comfortably over the DHEHK12016's 16.0 ft2 of
    # coverage. ** Do NOT reclaim the 3" the narrowed vanity freed at y=214.375": ** that
    # would GROW the zone, and this polygon is sized to one purchased cable SKU.
    FloorHeat(uid="CMH801AAAA", tag="FH-M-BATH2", room_ref="RM-M-BATH2",
              # Redrawn for the 60" vanity and the bowl at x=42" (2026-12-26), at the same 17.5 ft2.
              zone=(pt(inch(29.635), inch(160.375)), pt(inch(54.615), inch(160.375)),
                    pt(inch(54.615), inch(192.375)), pt(inch(51.5), inch(192.375)),
                    pt(inch(51.5), inch(232.615)), pt(inch(30), inch(232.615)),
                    pt(inch(30), inch(262.615)), pt(inch(8.635), inch(262.615)),
                    pt(inch(8.635), inch(223)), pt(inch(29.635), inch(223))),
              # ** 3 5/8", NOT THE 3" THE OTHER TWO ZONES CARRY, AND IT IS THE PRODUCT'S
              # OWN NUMBER. ** DHEHK12016 covers 16.0 ft2 with 52.9 ft of cable, which is
              # 3.63" of effective spacing at DITRA-HEAT's "3-stud" setting — 3" was a
              # nominal placeholder from before this zone named a product. It does not move
              # the density claim (203 W / 16.0 ft2 = 12.7 W/ft2 either way), but it is what
              # `takeoff/placeables.py` divides the zone area by to derive billed cable.
              #
              # ** 22.8 Btu/h/ft2 IS WHAT THE FLOOR DELIVERS; `watts` IS WHAT THE CABLE
              # DRAWS. ** The two are not convertible and this field exists because they
              # are not. Schluter publishes delivered output as Q = 8.92 x dT^1.1 W/m2,
              # where dT is floor surface minus room operative temperature. At the
              # recommended 84 F floor over a 72 F room, dT = 12 F = 6.67 C:
              #     8.92 x 6.67^1.1 = 8.92 x 8.06 = 71.9 W/m2
              #     71.9 x 3.412 / 10.764 = 22.8 Btu/h/ft2
              # ** THE 18.6 THIS HOUSE QUOTED WAS THE 82 F EXAMPLE, NOT THE DESIGN POINT **,
              # and BLD-08's own "25 to 30" was a guess at the other end. Neither is the
              # number. `mep.room_heat_source` reads it, caps it at `watts` x 3.412, and
              # grades the result against this room's own design load —
              # notes/room_heat_loss_baths.md is the hand pass.
              # ** THE BILLED LF IS STILL NOT AN ORDER QUANTITY. ** It is the routing length
              # over the WHOLE 17.85 ft2 polygon; the cable only covers 16.0 of that, and
              # the remaining 1.85 ft2 is the buffer zone Schluter wants the surplus parked
              # in. Order the SKU, not the BOM's feet. (Note also that prices.toml's
              # [floor_heat] $/LF is derived as "$/SF / 4" from a 3" o.c. assumption; at
              # 3 5/8" the true figure is 3.3 LF/SF, so this zone's cable is priced very
              # slightly low. Left alone — it is well inside the low/high band.)
              system=RadiantSystem.ELECTRIC, spacing=inch(3.625), embed=in_slab(inch(0.5)),
              # DHEHK12016 as purchased. NOT a computed number — see above.
              watts=203, delivered_btuh_per_ft2=22.8,
              stat=pt(inch(40), inch(175)), thermostat_ref="ED-M-BATH2-FH-STAT"),
]

# The main floor's structure — two wood bays and one concrete band — lives in
# ``params/main_deck.py``, not here. It has to: the deck's depth is arithmetic (the EPS
# form plus its cap has to equal the I-joist plus its subfloor), and an editable file may
# hold only literals. Nothing about it is UI-movable, so nothing is lost by the move.
# SL-M-DECK keeps its tag and uid there; FO-M-STAIR below is now an opening in
# FS-M-WEST's joists rather than a hole in a pour.

# Drawn to the *finished* well, not the wall centrelines — the shaft the stair actually
# climbs; the u-split resolver anchors flights to its near corner. East is the basement's
# 12" concrete face (x=17'-6", which stayed 12" through the 2026-08-21
# thinning precisely because things are dimensioned off it; narrower than the 2x6 wall
# above, so it sizes the flights). West came down near x=10'-3 3/8" on 2026-08-24, when
# W-B-STR/W-B-STR3 stopped being 12" pours and became 2x6 bearing studs plumb under
# W-M-STRW's (basement.py): the well's west face is now the plywood face of that framed
# wall, one continuous plane from the basement floor to the main-storey ceiling. The
# 5/8" plywood and under-stair Type X now both finish at x=10'-3 1/4", matching the
# opening's west edge. `_opening_edge_has_declared_bearing` tests this to 1e-9; the
# 2026-09-05 Type X substitution originally required this edge to retreat 1/8" from
# the former 3/4" plywood face to avoid a spurious 9'-0" LVL. North
# is y=35'-4 7/8" (2026-09-23): W-B-N2's concrete face is 35'-4", and the edge sits one half
# trimmer ply past it so the 2-ply LVL pack (35'-4"..35'-7 1/2") bears on the wall's sill,
# flush with the pour. At 35'-0" the pack hung in the basement air, and PR-B-KITCH-DRAIN ran
# inside it for 8 ft; that lane is now open well air, the drain clamped tight to the pack.
# The landing (to 34'-0 3/8") and the flights do not move. South (26'-0 3/8") is fixed by FO-S-STAIR's south edge one storey up — ST-M2S's
# springing point — so both wells share that same south edge. Run here is 8'-11 5/8": IRC
# R311.7.6's 36" landing plus six 11 15/16" treads, well inside R311.7.5.2's 10" minimum.
FLOOR_OPENINGS = [
    # Subfloor clearance for the centered Fit-Flo drain, entirely inside the 170..186"
    # joist bay. This 6x6" bounding cut represents Swan's recommended 6" round site cut;
    # it cuts no joist, generates no header/trimmer and leaves the basement ceiling closed.
    FloorOpening(uid="B2SHDRAIN1", tag="FO-M-BATH2-SH-DRAIN", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(73.615), inch(173.25)), pt(inch(79.615), inch(173.25)),
                          pt(inch(79.615), inch(179.25)), pt(inch(73.615), inch(179.25))),
                 penetration_for=("PR-B-SH2-DRAIN",), cuts_ceiling_below=False),
    FloorOpening(uid="CMF601AAAA", tag="FO-M-STAIR",
                 outline=(pt(ft(10, 3.25), ft(26, 0.375)), pt(inch(212.75), ft(26, 0.375)),
                          pt(inch(212.75), ft(35, 4.25)), pt(ft(10, 3.25), ft(35, 4.25))),
                 # The basement walls *under* the two long edges, not the main-storey walls
                 # that stand on them. W-M-STRW/W-M-STRW2 were named here while this hole
                 # was cut in a concrete pour and nothing framed it, so the wrong tags were
                 # harmless; since 2026-08-21 the hole is in FS-M-WEST's joists and these
                 # refs decide whether the edges are carried or get a 9'-0" LVL header
                 # (structural.floor_opening_header). W-B-STR's east face and W-B-CN's west
                 # face are the shaft's own 7'-0" faces, which is what the well is drawn to.
                 #
                 # W-B-STR3 joined the list on 2026-08-23: the ESS closet's relocation split
                 # W-B-STR at y=31'-0", and this edge runs y 26'-0 3/8"..35'-0", so the north
                 # segment alone stopped covering it. `_opening_edge_has_declared_bearing`
                 # walks the named walls' footprints and wants the WHOLE edge carried with no
                 # gap; one segment short and the resolver quietly emits a 9'-0" LVL header
                 # here instead — which it did, and `structural.floor_opening_header` FAILed
                 # it, exactly as this comment's last sentence predicted. The pour never
                 # changed; only the number of tags describing it did — and on 2026-08-24
                 # the pour became framing, which this list also does not have to notice:
                 # `_opening_edge_has_declared_bearing` reads the named walls' full layer
                 # footprints either way, and the west edge moved with them.
                 bearing_refs=("W-B-STR", "W-B-STR3", "W-B-CN"),
                 # The joist band closed in the ceiling's 5/8" board on all four edges, as
                 # FO-S-STAIR; the framing steps back behind it. North edge 5/8" in so that
                 # framing stays within PR-B-KITCH-DRAIN's strap reach (mep.run_over_void).
                 lining=(
                     Layer(name="gwb-well", material_ref="gwb", thickness=inch(0.625),
                           function=LayerFunction.FINISH),
                 )),
    # The hole FX-M-BATH2-TUB drops through, in SL-M-TUBDK's ply cap. Not a
    # hole in a floor at all — no `bearing_refs`, nothing spans it, and the bath does not
    # hang in it: it passes through and lands on a 1"-2" mortar bed on the subfloor, with
    # its rim on max 1/8" spacers over the cap. `purpose=CHASE` is the closest fit in a
    # closed enum of STAIR|CHASE|HATCH; it is a fixture penetration, and STAIR and HATCH are
    # both further away than "a hole for something to pass through".
    #
    # The outline is the K-1130-W1 sheet's published drop-in cutout, 59 1/2" x 31 1/2".
    # The carton's template still governs the cut. The basin top (55 1/8" x 27 1/8") is NOT
    # the cutout: it is the water, not the shell.
    # FO-M-FIRE was here — the 47 3/4" x 12 5/8" hole W-M-FIRE-STUB's brick rose through,
    # with a 2-ply LVL header, four full-span 17'-11" trimmer plies, two LUS, two HHUS410
    # and I-joist web stiffeners. RETIRED 2026-09-19, because the premise it was framed on
    # was never true: the brick is 3 5/8" thick and stands 2 1/2" clear of a 5 1/2" mudsill,
    # so a joist passes THROUGH the panel and reaches its east bearing intact. The panel
    # never needed a joist-free strip; it needed two holes. W-M-FIRE-STUB is three piers now
    # (see WALLS above) with the pockets as real gaps between them, the joists run
    # continuous, and the subfloor cut around the piers is DERIVED — nobody authors it
    # (`resolve/through_deck.py`, decision #78). The two live engine traps this block
    # carried are salvaged onto FO-M-ERV-OA below, which already cross-referenced them.
    # ** THE EAST EDGE FOLLOWS THE BATH, NOT THE WALL (fixed 2026-09-09). ** It was carried
    # 2" east with W-M-BA2E2's move, which made the hole the rim's full 35 3/4" width and
    # put it 1" off the bath's centre — an open 1" slot through the cap east of the rim,
    # with the rim landing on nothing there. The 2" the wall move bought belongs to the DECK
    # (SL-M-TUBDK below, which does run east to the new face).
    # Since 2026-10-22 it is Kohler's PUBLISHED K-1130-W1 cutout, 59 1/2" x 31 1/2", centred
    # on the 60" x 32" rim: 1/4" of lap a side.
    FloorOpening(uid="KXX3WKN3R7", tag="FO-M-TUBDK", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(ft(5, 2.74), ft(16, 10.865)),
                          pt(ft(7, 10.24), ft(16, 10.865)),
                          pt(ft(7, 10.24), ft(21, 10.365)),
                          pt(ft(5, 2.74), ft(21, 10.365)))),
    # --- the ERV intake riser's hole through FS-M-MECH ------------------------------------
    #
    # ** FS-M-MECH HAS CARRIED FOUR RISERS AND DECLARED NO OPENING AT ALL. ** Until this pass
    # every duct, vent and conduit through the mech closet's floor passed through the deck as
    # if the deck were not there: `FloorSystem.openings` was empty, so the resolver framed a
    # continuous joist field and the risers simply occupied the same air as it. Nothing grades
    # a duct against a floor member — `mep.run_member_crossing` walks runs travelling ALONG a
    # bay, not through one — so it sat at 0 FAIL, the same way DU-ERV-RISER-SUP stood inside
    # W-M-W1B's stud cavity for months before an unrelated upsize made a check look.
    #
    # This and FO-M-ERV-EA below are the first two drawn, because this pass is what moved
    # both ducts. DU-ERV-OA's riser is at (3'-4", 33'-11") and 8": it occupies
    # y 33'-7"..34'-3", and FS-M-MECH's joists run EAST-WEST at y 32'-5 3/8" / 33'-9 3/8" /
    # 35'-1 3/8". The duct straddles the 33'-9 3/8" line, 2 3/8" of it south and 5 5/8" north. That joist is cut and headed; there is no
    # station in this closet that avoids it (the two bays either side are 13 1/2" clear, and
    # the south one is under W-M-MECH-S while the north one is crossed by the y=34'-6" vent
    # bundle — see the run's own note in plan/mep_erv_l2.py).
    #
    # ** THE OUTLINE WAS DRAWN WITH THE FRAMING'S INTRUSION ALLOWED FOR. ** Until 2026-09-25
    # the first trimmer ply and the header were centred on the edges, 1 1/4" and 1 3/4" into
    # the hole. They stand outboard of the outline now (`resolve/floor_openings.py`), so the
    # 8" duct has that much more air than the 1 1/4" these edges were drawn for.
    #
    # ** SALVAGED FROM FO-M-FIRE'S NOTE (retired 2026-09-19). ** Its first trap — a trimmer
    # ply centred on the opening edge, half a ply inside the hole — is gone since 2026-09-25:
    # the outline is the finished hole and the framing stands behind it. The other is live:
    #
    #   2. `header_size` BRANCHES ON `w_ft <= 4.0`, AND 48.0" IS ON THE BOUNDARY. A span
    #      arriving as 4.0000000000000009 after a metre round trip takes the wrong branch
    #      silently. FO-M-FIRE was deliberately 47 3/4" rather than 48" for that reason. Keep
    #      a quarter inch of daylight under any dimension that lands on an engine threshold.
    #
    # ** I-JOISTS, SO THE MANUFACTURER'S HEADER TABLE GOVERNS, NOT R502.10. ** Cutting and
    # heading 11 7/8" I-joists follows the joist maker's literature and needs their hangers
    # and web stiffeners. R502.10.1's short-opening allowance is a sawn-lumber rule and does
    # not reach this deck at any span. These two chases are the LAST cut I-joists in the
    # house: FO-M-FIRE carried the same caveat until 2026-09-19, when its joists went back to
    # running whole (the fireplace piers stand in pockets between them).
    #
    # ** IT ALSO CARRIES THE TWO CHASE RISERS SINCE 2026-09-23. ** DU-ERV-RISER-SUP/-EXH
    # moved to y=33'-10 1/4" (off W-M-MECH-S, mid-bay in FS-S-WEST's trusses) and stand on
    # the same cut joist, 33'-9 3/8". A second opening east-headed at x=2'-0" would leave a
    # 5 1/2" I-joist tail between two headers, so this one grows WEST to W-M-W1B's stud
    # face (x=6"), and that edge bears on W-B-W1: no header, and the south pack keeps 2" of
    # seat on the 8" pour (it would have 1 3/8" at the gwb face). The south edge did
    # not move: its pack face (33'-6 3/8") clears both risers by 7/8", and moving it south
    # would put the hole under D-M-MECH's threshold. The y edges still land mid-bay.
    # ** ONE CHASE HOLE SINCE 2026-09-23. ** FO-M-ERV-EA (the discharge's hole, y 34'-6 1/2"
    # ..35'-6 1/4") merged into this one when the chase was re-packed: the plumbing vent
    # riser now stands at y=33'-11.6", exactly where the two holes' trimmer packs met. It
    # cuts both joists (33'-9 3/8" and 35'-1 3/8"); the header at x=4'-0 1/2" clears
    # DU-ERV-OA's wrapped 12" by 1 1/2", and the span stays 1/2" under the 48" branch.
    # ** 2026-11-27: THE OPENING LOST ITS EAST 7 1/2". ** DU-ERV-OA's riser at x=3'-4" was the
    # only run east of x=2'-9" (FO-S-ERV-CHASE's edge); the intake now comes down through
    # FO-M-ERV-OA-DROP in the mud closet. The east edge is x=3'-5" (41"), 1 3/4" past
    # FO-S-BATH1-TUB-DRAIN's hole (x 36 3/4".."39 1/4"), which has to stay stacked over this chase
    # for R302.11 (`code.fireblock_chase`). The header notes above describe the old 48 1/2" edge.
    FloorOpening(uid="6KE3VP3HY1", tag="FO-M-ERV-OA", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(6), ft(33, 5.5)), pt(inch(41), ft(33, 5.5)),
                          pt(inch(41), ft(35, 6.25)), pt(inch(6), ft(35, 6.25))),
                 bearing_refs=("W-B-W1",),
                 # The shaft closed in the deck plane (R302.11); holes follow the runs. The
                 # spare conduit leaves 0.6" of sheet beside the 6" riser, so wool packs under.
                 fireblock=(
                     Layer(name="sheet", material_ref="plywood-subfloor",
                           thickness=inch(0.75), function=LayerFunction.SHEATHING),
                     Layer(name="wool", material_ref="mineral-wool", thickness=inch(3.5),
                           function=LayerFunction.INSULATION),
                 ),
                 fireblock_sealant="firestop-sealant",
                 # The sheet is the mech room's floor: 2x4 ledgers on the trimmer and header
                 # faces carry it, and the LVP runs across (D-M-MECH's threshold).
                 lid=FloorOpeningLid(
                     ledger_profile="2x4",
                     fastening="ledgers 2-10d per 12 in.; sheet glued, 8d ring shank 6 in. o.c."),
                 ),
    # DU-M-ERV-SUP-FEED's hole (2026-11-12): sized to the 6" duct inside the 405-421" bay east
    # of FO-M-ERV-OA's header and west of the x=70" blocking, so it cuts no member.
    FloorOpening(uid="4HJC87AJHH", tag="FO-M-ERV-SUP-FEED", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(58.5), inch(408.75)), pt(inch(65.5), inch(408.75)),
                          pt(inch(65.5), inch(415.25)), pt(inch(58.5), inch(415.25))),
                 penetration_for=("DU-M-ERV-SUP-FEED",)),
    # DU-ERV-OA's drop into the basement ceiling zone (2026-11-27): a 10 1/4" hole for its 10"
    # wrapped section, centred (19", 347.6") in FS-M-MECH's bay between the 341 3/8" and
    # 357 3/8" joist lines (flange edges 342.5"..356.2"), so it cuts no joist and needs no header
    # or lid. It is the mud closet's floor, where the duct comes down from the west-wall hood.
    FloorOpening(uid="1YHDTHPEFG", tag="FO-M-ERV-OA-DROP", purpose=FloorOpeningPurpose.CHASE,
                 outline=(pt(inch(13.875), inch(342.475)), pt(inch(24.125), inch(342.475)),
                          pt(inch(24.125), inch(352.725)), pt(inch(13.875), inch(352.725))),
                 penetration_for=("DU-ERV-OA",)),
]

# The tub deck's cap: 3/4" exterior-grade plywood over W-M-TUBDK-W/-S and the two room walls
# they die into, with FO-M-TUBDK cut out of it for the bath. A Slab because Slab is the only
# element in the model that can hold a horizontal sheet OFF the storey datum — a FloorSystem
# is hard-pinned to it (`resolve/floors.py`) and could not be raised 22", and millwork has no
# top element at all. The single STRUCTURE layer IS the sheet, the same pattern
# PORCH_DECK_COMPOSITE uses for a walking surface; the 2x4 flat blocking that carries it
# between the knee walls is framing rather than a layer.
#
# `top_elevation` wins outright over the storey datum and `datum` (model/floors.py), which is
# exactly what is wanted: 22 3/4" absolute is the finished Corian top and puts the cap's
# underside on the knee walls' 21 1/2" framing top with nothing left over. The ply stays at
# 22 1/4", so FX-M-BATH2-FILLER's 22 3/4" mount holds. The full elevation ladder is on
# W-M-TUBDK-W above.
#
# No `floor_finish`. The top is the assembly's `deck-top` FINISH layer and bills by area in
# [envelope_layers]; a floor finish would bill the deck as its own floor area as well.
SLABS = [
    Slab(uid="W92SX7DVJ0", tag="SL-M-TUBDK", kind="platform",
         outline=(pt(ft(4, 11.115), ft(16, 2.25)), pt(ft(7, 10.615), ft(16, 2.25)),
                  pt(ft(7, 10.615), ft(22, 0.615)), pt(ft(4, 11.115), ft(22, 0.615))),
         thickness=inch(2.75), assembly="TUBDECK_INT_PLY_CAP",
         top_elevation=inch(22.75), openings=("FO-M-TUBDK",)),
]

# 7'-5 1/2" well = two 3'-6 1/2" flights + 4 1/2" partition, face to face, each flight clearing
# IRC R311.7.1's 36" minimum above the handrail; landing is R311.7.6's 36" minimum. The
# partition (and W-B-WELL) centres at 14'-0", midway between the faces. West face: W-B-STR,
# x=10'-3 1/4". East face: W-B-CN's 1/2" gypsum, x=17'-8 3/4" since 2026-11-09, the plane
# W-M-C5 and FO-S-STAIR hold one storey up, so both flights share one shaft. It was furred
# 3 1/4" back to the retired pour's x=17'-6" until then.
# `turn_direction="left"`: the basement flight springs in the east lane and
# arrives in the west (D-M-STAIR's lane until 2026-08-24; the lane is open now); ST-M2S is
# mirrored so the east lane carries the flight up to second. The head carries no guard across
# either lane and does not need one: ST-B2M's top nosing is at floor level on the west and
# ST-M2S's first tread is at floor level on the east, so both are a flight to step onto, not
# a drop. The 4 1/2" of well partition between them is W-M-WELL, down to the floor.
# ** THE TWO ENDS ARE WALKING SURFACES, NOT STOREY DATA. ** A storey elevation on a wood
# bay is the TOP OF JOISTS (params/main_deck.py) and the floor underfoot is 1.0255906" above it
# — 3/4" subfloor plus the 7 mm Cotton Oak plank. Left to derive its rise from the storey table this
# flight climbed 9'-1 7/16" from the basement slab to the top of the main joists and stopped
# there, so the last step up onto the living-room floor was 8 1/4" against 7 5/16" for the
# other fourteen: over R311.7.5.1's 7 3/4" maximum AND its 3/8" uniformity tolerance, and
# invisible to every stair check, all of which measure against the same datum the flight was
# built from. It is the one flight in the house whose ends have different build-ups — the
# basement is bare sealed slab, main is subfloor + plank — so it is the one the offset does
# not cancel on.
#
# Both literals below are project-frame absolute, and `base_elevation`/`top_elevation` must
# be authored together (resolve/stairs/dispatch.py). -109.4375" is params/main_deck's
# BASEMENT_DATUM, which is also the slab top and the sealed-concrete surface RM-B-STAIR
# walks on; 1.0255906" is MAIN_FINISHED_FLOOR_LVP, the plank top in RM-M-LIVING where the
# flight heads out. This file is editable-dialect and cannot import them, so if either
# number moves in params, move it here. Rise is 110.4630906" over the same 15 risers — 7.3642"
# each, still clear of 7 3/4" — so the riser count, the run length and the well are
# unchanged; only the flight's elevation is.
#
# ** THE CARPET DOES NOT MOVE ANY OF THAT. ** This is the carpeted flight (prices.toml
# [stair_treads]; MW-STANDARD gives the oak to ST-M2S instead): Refine, a dense
# multi-level loop glued to tread and riser with no cushion, 1/4" (owner 2026-11-01,
# notes/basement_carpet.md). The resolver draws the 1" substrate below a separate 1/4" carpet
# covering, with the finished faces on the theoretical line. Every riser,
# the two end ones included, meets that finished line, which
# `code.R311_7_5_1_stair_end_risers` now measures rather than assumes.
#
# `tread_thickness` states the bought board/substrate depth and every layout honours it. On
# this carpeted flight, the 1" substrate plus 1/4" glued carpet make a 1-1/4" stack.
# The oak ST-M2S landing is 3/4" plywood plus 3/4" oak T&G beside 1" oak treads; its
# framing drops 1/2" and its landing tread lips down to 1" over the riser below (MW-STANDARD). The stair finish resolver lowers the substrate
# and its supports by the covering depth, so no finished riser moves and the end risers
# `code.R311_7_5_1_stair_end_risers` measures are the ones above.
#
# `landing_depth` is DERIVED, not R311.7.6's 36": it runs both half-landings to W-B-N2's
# concrete face (y=35'-4"), less the start (26'-0 3/8"), the 60" lower flight and half the
# far 2x8, which stands flush on the pour and hangs from it (bearing.py). At ft(3) the
# landings stopped 15 5/8" short (until 2026-09-24). CD-B-GARAGE and
# PR-B-KITCH-DRAIN cross that strip 32" over the upper landing; it is depth past the
# required 36", which `code.R311_7_2_stair_headroom` grades as advisory only.
STAIRS = [
    Stair(uid="CST701AAAA", tag="ST-B2M", floor_opening="FO-M-STAIR",
          from_storey="basement", to_storey="main", width=ft(3, 6.5),
          base_elevation=inch(-109.4375), top_elevation=inch(1.0255906),
          tread_thickness=inch(1),
          finish_material="catlin-stair-carpet",
          # A flush LVP stair nose at the main-floor stairhead (R311.7.5.3 counts it).
          head_nosing_material="lvp",
          layout="u_split_landing", run_direction="y", turn_direction="left",
          start=pt(ft(10, 3.25), ft(26, 0.375)), landing_depth=ft(4, 2.875),
          # A centre stringer per flight: two at the lane edges left the treads a 39" clear
          # span (structural.stair_tread_span).
          stringer_spacing=inch(22),
          # Closed 3/4" ply risers under the carpet (notes/stair_riser_basis.md).
          riser_thickness=inch(0.75), riser_material="plywood-subfloor",
          # Type X over the closet, taped, unpainted (notes/stair_underside.md).
          underside_material="gwb-x", underside_unpainted=True),
]

# ST-B2M handrails (R311.7.8): one wall-mounted rail per flight, `serves_stair` rakes each
# to its flight's nosing line and code.R311_7_8_handrail grades `top_height` (34"-38"),
# continuity and graspability. Owner-furnished 42 mm titanium tube on stock 316 stainless
# 42.4 mm fittings (plan/titanium_types.py, notes/titanium_handrail_backsplash.md): centreline
# 2 3/4" (70 mm) off the finish face, so 1.92" clear (R311.7.8.2) and 3.58" projection
# (R311.7.1). Both ends of each rail return square to the wall on stock elbows. The W rail
# stops at y=26'-7 1/4", where W-M-STRW's face begins, 4 5/8" short of the top nosing
# (26'-2 5/8"): its flange centres on the wall's end and corner studs at the L. Re-pinned
# 1 1/2" north on 2026-10-21 to sit on the corner studs as they now stand.
STAIR_HANDRAILS = [
    Railing(
        uid="CMRL01AAAA", tag="RL-M-HANDRAIL-E", type_ref="RAILING-INT-TI-HANDRAIL-42", path=(
            pt(ft(17, 6), ft(26, 0.375)),
            pt(ft(17, 6), ft(31, 0.375)),
        ),
        kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36),
        base_elevation=ft(-9, -4), post_spacing=inch(48), post_size="2x2", rail_count=1,
        mount="wall",
        role="handrail", serves_stair="ST-B2M", top_height=inch(36),
        graspable_profile="42mm round — Type I",
        start_termination="wall_return", end_termination="wall_return",
    ),
    Railing(
        uid="CMRL02AAAA", tag="RL-M-HANDRAIL-W", type_ref="RAILING-INT-TI-HANDRAIL-42", path=(
            pt(ft(10, 6), ft(31, 1.625)),
            # Pins the mid bracket on W-M-STRW stud-005 rather than at the run's midpoint.
            pt(ft(10, 6), ft(28, 8)),
            pt(ft(10, 6), ft(26, 7.25)),
        ),
        kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36),
        base_elevation=ft(0), post_spacing=inch(48), post_size="2x2", rail_count=1,
        mount="wall",
        role="handrail", serves_stair="ST-B2M", top_height=inch(36),
        graspable_profile="42mm round — Type I",
        start_termination="wall_return", end_termination="wall_return",
    ),
]

# The beam that lets the main-storey centre line be open between hall and living room
# — twin of BM-S-HALL one storey up. Per guide/floors.md, x=18' is a bearing line
# footings-to-ridge; this LVL *is* that bearing line for its 4'-2" span, not a break in it.
#
# Load: the second floor's 18' tributary, 900 plf (0.21 of its row). BM-S-HALL's end
# stands over this beam's lap on W-M-C3, not in its span: the plate takes both, 6,486 lb on
# a 3 3/4" lap (notes/center_beams.md section 5).
# Same section and ply count as BM-S-HALL (one LVL depth on the job).
#
# Laps W-M-C3 by 3 3/4" at the south, clear of CD-M-DATA-KITCH, and overlaps W-M-C5 by 3" at the north, each stacking onto
# W-B-CN and the footings. The north bearing overlap is along the beam axis into the wall's
# top plate; N-M-C3 remains the wall junction. Framed FLUSH (`top_elevation` at the joist datum) so FS-S-WEST and
# FS-S-EAST both hang off it and the 9' ceiling stays unbroken — a dropped beam would hang
# its full 11-7/8" into it.
BEAMS = [
    Beam(uid="CMBM01AAAA", tag="BM-M-HALL", start_node="N-M-C2-BM-S", end_node="N-M-C3-BM-N",
         size="3-1.75x11.875 LVL", bearing_refs=("W-M-C3", "W-M-C5"),
         assembly="BEAM_LVL", top_elevation=ft(10),
         published_span=PublishedSpan(
             source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.9, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
             table="5-1/4\" (3-ply) x 11-7/8\", 6' span: Total Load 4,272 plf, which controls (Live Load L/360 starred)",
             member="3-1.75x11.875 LVL", span=ft(6), capacity_plf=4272.0, live_capacity_plf=4272.0,
             shear_lb=11850.0, min_bearing_in=1.5, deflection_limit="L/360",
             condition="span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; end bearing is p.26's 1-1/2 in at 4,000 lb or less; dry use; plies fastened with two rows of 5 in SDW22 screws at 19.2 in o.c. (p.28: 565 plf either outside member); notes/center_beams.md",
             ply_fastening=PlyFastening(fastener="screw", rows=2, spacing=inch(19.2), part="SDW22500"))),
    # IUS2.37/11.88 at every hung end of FS-S-EAST in this beam: a level I-joist face-mount
    # for the TJI 230's 2-5/16" flange (not the roof's sloped LSSR). One spec, count derived.
    Connector(uid="F7KNJ3E7XT", tag="CN-M-HGR-HALL-E", kind=ConnectorKind.JOIST_HANGER,
              position=pt(ft(18, 3.375), ft(24, 1)), size="IUS2.37/11.88",
              connects=("BM-M-HALL", "FS-S-EAST")),
    # FS-S-WEST's open-web floor trusses hang here too, on a different family: THA422, a
    # top-flange hanger for a 4" wide, 2" thick chord — FS-S-WEST's flat 2x4 bottom chord —
    # not IUS, which is cut for an I-joist's thin flange.
    Connector(uid="R8P3N0AY15", tag="CN-M-HGR-HALL-W", kind=ConnectorKind.JOIST_HANGER,
              position=pt(ft(17, 10.125), ft(23, 0)), size="THA422",
              connects=("BM-M-HALL", "FS-S-WEST")),
    # W-M-FIRE-*'s lintel, MODELLED SINCE 2026-09-11 — it was prose in three files and an
    # element in none, so nothing carried it into the BOM, the section or the 3D.
    #
    # ** WHY A BEAM AND NOT A MASONRY FIELD. ** There is no lintel element type in this
    # engine and FIREPLACE_BRICK_WYTHE carries no MasonrySpec, so the choice was a Beam or a
    # priced allowance. A Beam is the honest one: it has two ends, a section, a span and a
    # place in space, which is everything a lintel is. `size="L3.5x3.5x0.25"` is the AISC
    # decimal spelling `profiles.cross_section` parses as an angle (the leading L is the
    # tell; "L3-1/2x..." would fall through to a rectangle). It bills per LF from
    # `prices.toml [steel_members]`. The piece is an L3-1/2 x 3-1/2 x 1/4 A36 HDG angle.
    #
    # ** SPAN AND BEARING. ** N-M-FIRE-JS-S to N-M-FIRE-JN-N is the whole 45 1/2" panel, so
    # the angle runs end to end with 8" of bearing on each jamb pier — the piers ARE the
    # bearing and a shorter stick would have to invent nodes inside them. Clear span is the
    # 29 1/2" masonry opening. A 1/4" angle over 29 1/2" carrying 16" of spandrel brick
    # (~35 psf x 1.3 sf = ~46 lb) is not a calculation anybody needs; it is the minimum stock
    # piece, chosen for stiffness and for the 4" nominal leg the trade lays brick on.
    # ** THE OPENING GREW 3 3/8" TALLER ON 2026-09-20 AND NOTHING ABOUT THE STEEL MOVED **:
    # same part, same 29 1/2" clear span, same 8" of bearing each end, less spandrel over it.
    # Only `top_elevation` followed the head up.
    #
    # ** ELEVATION. ** `top_elevation` 52 7/16" absolute puts the horizontal leg's underside
    # on the jamb tops at 48 15/16" — the opening head — with the 3 1/2" vertical leg rising
    # inside W-M-FIRE-HEAD's bed joints, which is where a veneer lintel's leg lives. The
    # angle and the spandrel brick therefore share air in the model. That is correct about
    # the building and unavoidable in the schema: a lintel is by definition inside masonry,
    # and nothing in `haus check` grades a Beam against a Wall solid anyway.
    #
    # GALVANISED to match the house rebar convention (see notes/, catlin rebar is HDG
    # house-wide); this piece is dry and interior, so the galvanising is consistency, not
    # exposure.
    Beam(uid="YCCXRC0ZP3", tag="BM-M-FIRE-LINTEL", start_node="N-M-FIRE-JS-S", end_node="N-M-FIRE-JN-N",
         size="L3.5x3.5x0.25", bearing_refs=("W-M-FIRE-JAMB-S", "W-M-FIRE-JAMB-N"),
         top_elevation=inch(52.4375),
         coating="galvanized",
         engineering_note="L3-1/2x3-1/2x1/4 A36 hot-dip galvanised steel angle lintel over the 29 1/2 in firebox opening, 8 in bearing each end on the brick jamb piers. Minimum stock section, not a designed one: the spandrel it carries is ~56 lb. SIZE IS THE REAL SECTION SINCE 2026-09-15: it read 3.5x3.5 until then, which parses as a milled 3 1/2 in square and drew, clashed and billed 7.26x the steel (12.25 in2 of box against 1.69 in2 of angle). The AISC fraction spelling is deliberately not accepted by the parser, so this is the decimal form of the same part."),
]

# Study walnut remains on west/south and the east doorway returns. The north wall
# has a self-supporting upholstered bench below the felt, retaining its gypsum.
PANELING = [
    WallPaneling(uid="CMK901AAAA", tag="WP-M-STUDY-WAINSCOT", room="RM-M-STUDY-CLOSET",
                 material_ref="walnut-shiplap", height=ft(3),
                 walls=("W-M-LS", "W-M-CLN2", "W-M-C3")),
    # The mudroom's closet block, white-painted oak shiplap to 6'-0" — the underside of the
    # coat-nook caps across the room: W-M-W1 between the closets, the closets' east returns
    # and their door walls (W-M-MECH-S, W-M-MUDC-N). The PVC base runs on the gypsum and the
    # band starts on its top (owner, 2026-11-01): 1.0255906" LVP floor + 3 1/2" base. On the
    # door walls the band stops at the casing's outer edge. Wraps WIN-M-MUD; the sconce at
    # 6'-8" is above it. Spans are each wall's whole run (clipped to the room face) except
    # W-M-MECH-E, which stops 11/16" short of W-M-N3's face (owner, 2026-11-06) so
    # CASING-D-M-ENTRY-L's right leg runs past it to W-M-MECH-E's board (scribed ~2.19").
    WallPaneling(uid="G21WZA605X", tag="WP-M-MUDROOM-SHIPLAP", room="RM-M-MUDROOM",
                 material_ref="oak-shiplap-painted", offset=inch(4.5255906), height=inch(67.4744094),
                 walls=("W-M-W1", "W-M-MECH-E", "W-M-MUDC-E", "W-M-MECH-S", "W-M-MUDC-N"),
                 spans=(PanelingSpan(wall_ref="W-M-W1", start=inch(0), length=inch(44.5)),
                        PanelingSpan(wall_ref="W-M-MECH-E", start=inch(0), length=inch(24.8125)),
                        PanelingSpan(wall_ref="W-M-MUDC-E", start=inch(0), length=inch(36)),
                        PanelingSpan(wall_ref="W-M-MECH-S", start=inch(0), length=inch(72)),
                        PanelingSpan(wall_ref="W-M-MUDC-N", start=inch(0), length=inch(72)),)),
    # The call booth's acoustic felt, sitting on top of the wainscot: band
    # 3'-0" to 9'-0", south and north walls only.
    #
    # ** `height` IS A BAND HEIGHT ADDED TO `offset`, NOT A TOP ELEVATION. ** See
    # resolve/paneling.py:100-102 — it is `offset + height`, then clamped to the wall top.
    # ft(9) would happen to resolve correctly here only because the clamp catches it, which
    # is not a thing to rely on. (WP-B-SAUNA-SPLASH reads like a top elevation only because
    # its offset is 0.) 6'-0" of band on a 3'-0" offset is the 9'-0" ceiling.
    #
    # Two walls, not four, and each earns it:
    #   * W-M-CLN2 (south) is the FIRST-REFLECTION surface — your mouth points at it from
    #     20" away over FURN-M-STUDY-DESK, and it is what colours your voice on the call.
    #   * W-M-HS4 (north) is what the camera sees, and what reads through D-M-STUDY's glazing
    #     from the hall.
    #   * together they break the N-S parallel pair, which is the flutter path.
    # The west wall stays walnut; the north bench/back is upholstered below 36 inches.
    #
    # `replaces_wall_finish=False`: INT_2X4_STAGGERED_GWB and INT_2X4_PARTITION both
    # carry their gypsum in `layers`, not in `default_lining`, so there is no lining to
    # replace — and both walls are interior, so there is no envelope or vapour consequence
    # either way. The band's 3D outline lands on the walls' resolved layer polygons
    # (`paneling._room_side_offset`), so it followed W-M-CLN2's retype without help; its
    # billed AREA is axis run x band height, so the retype did not change the square footage.
    WallPaneling(uid="ESE0EDBW2X", tag="WP-M-STUDY-FELT", room="RM-M-STUDY-CLOSET",
                 material_ref="pet-felt-panel", offset=ft(3), height=ft(6),
                 walls=("W-M-CLN2", "W-M-HS4")),
    # RM-M-BATH2's shower surround: the marble-look panel the owner wants,
    # replacing an unmodelled tiled surround. Patterned on WP-B-SAUNA-SPLASH — same job,
    # the two closed sides of a 36" pan, `replaces_wall_finish=True` so the gypsum's paint
    # is netted out of the wood_surfaces area.
    #
    # ** THE TWO WALLS ARE W-M-BA2E2 AND W-M-BDN1, NOT W-M-BA2E. ** FX-M-BATH2-SH's
    # `wall_ref` names W-M-BA2E, which is the RISER's wall — the same trap plan/fixtures.py
    # already calls out for the basin. W-M-BA2E runs y 22'-4" -> 18'-0" and never touches
    # the pan. The spans below are struck off the fixture's authored position.
    # FX-M-BATH2-SH's `position` is the pan's CENTRE, not the corner the
    # "6'-2 5/8"" figure once quoted here — the honest centre was 7'-0" and is now
    # 6'-4 5/8", moved -5 3/8" west 2026-09-09 when W-M-BA2E2 came off its jog and back
    # onto W-M-BA2E's line — so the 36" pan occupies x 4'-10 5/8"..7'-10 5/8" and
    # y 13'-2 1/4"..16'-2 1/4" after the 2026-10-23 jamb correction:
    #   * W-M-BA2E2 runs south from N-M-D2 (y=18'-0"), so the pan's north edge is
    #     18'-0" - 16'-2 1/4" = 1'-9 3/4" along it.
    #   * W-M-BDN1 runs east from N-M-W3 (x=0), so 4'-10 5/8" along it, ending on
    #     x = 7'-10 5/8"; W-M-BA2E2's current west face is x=94.74", leaving 1/8" between
    #     the pan and wall rather than the former flush corner.
    # D-M-BATH2 now sits at 2'-0 5/8"..4'-6 5/8" on W-M-BDN1 — flush against the vanity,
    # clear of this span by 3 15/16" of wall.
    #
    # The stall's north side, W-M-TUBDK-S under the glass, is NOT this panel since
    # 2026-10-22: it is the Corian waterfall WP-M-BATH2-TUBDK-APRON below, bonded to the
    # deck top, so there is no horizontal joint under the glass. Its E end meets this
    # panel's W-M-BA2E2 span in a silicone colour-break corner, the base flange tucked
    # behind it (notes/bath2_tub_deck_finish.md).
    #
    # Behind every span: primed glass-mat or cement backer over the base's flange, then the
    # panel siliconed and taped to it. No liquid membrane (owner 2026-11-05): the panel is
    # nonabsorbent and Swan's guide calls for none. No niche, no penetration but the sealed
    # valve and head (notes/bath2_shower.md §6). Swanstone lists drywall, greenboard, wood,
    # plaster, cement, tile and Masonite, not foam board, so GoBoard was declined (2026-10-22).
    #
    # The 96" MSMK-9636-1 stands on the SS-3636's 5 1/2" top (the pan bears on the 3/4"
    # subfloor: +6 1/4" over datum) to +102 1/4" (owner 2026-11-01, review I2-002; it ran to
    # the ceiling, 10" longer than the panel). 2 x 3'-0" x 8'-0" = 48.0 SF. MSMK-9636-1 is a
    # 1/4" glue-up panel (plan/products_showering.py), not the 1/2" default.
    # Above it: a TK-105 strip caps the top edge (-CAP), then the backer board, painted, to
    # the ceiling at +107 1/2" (1 3/8"; the room paints it, an F reveal stops it on the cap).
    # That board is the glass-mat backer behind the panel (notes/bath2_shower.md §6):
    # both walls' bath face is `gwb-glass-mat` (DensShield 1/2", #27), floor to ceiling and
    # the whole face, since a lining swap is per wall, not per span. Skim and prime it to
    # paint (DensShield guide DS010).
    #
    # `replaces_wall_finish` nets only the paint behind the panel: a glass-mat board is the
    # backer it is glued to, so the whole face bills (`takeoff/envelope.replaced_finish_m2`).
    WallPaneling(uid="AWV1DA0P86", tag="WP-M-BATH2-SURR", room="RM-M-BATH2",
                 material_ref="solid-surface-panel", offset=inch(6.25), height=inch(96),
                 replaces_wall_finish=True, thickness=inch(0.25),
                 spans=(PanelingSpan(wall_ref="W-M-BA2E2", start=ft(1, 9.75),
                                     length=ft(3)),
                        PanelingSpan(wall_ref="W-M-BDN1", start=ft(4, 10.615),
                                     length=ft(3)))),
    WallPaneling(uid="21TRJ4VFMR", tag="WP-M-BATH2-SURR-CAP", room="RM-M-BATH2",
                 material_ref="swanstone-trim-strip", offset=inch(102.25), height=inch(3.875),
                 replaces_wall_finish=True, thickness=inch(0.25),
                 spans=(PanelingSpan(wall_ref="W-M-BA2E2", start=ft(1, 9.75),
                                     length=ft(3)),
                        PanelingSpan(wall_ref="W-M-BDN1", start=ft(4, 10.615),
                                     length=ft(3)))),
    # The tub deck's two Corian waterfall faces, mitred and bonded to the deck top in one
    # shop piece (notes/bath2_tub_deck_finish.md): the W apron on W-M-TUBDK-W's right
    # (room) face, and the stall face on W-M-TUBDK-S's right (south) face over the pan's
    # 3'. `height=None` runs each to the deck's finished 22 3/4": `resolve/paneling.py`
    # clamps a knee wall's band to its tub deck. Neither face is
    # cut: the service panels are in the walls behind the tub.
    # The W apron runs past node C to the stall line (y 194 1/4"), flush with the pan's north
    # edge. WP-M-BATH2-TUBDK-STALL is the stall face: it stands on the SS-3636's rim
    # (+6 1/4", offset over the wall's 3/4" base) and starts 2 1/4" west of node C, wrapping
    # the apron's end in the bonded SW corner, and runs the pan's 36" to the Swanstone E
    # panel's face. Its 1/2" face is the Flex's north jamb below the deck, in plane with the
    # post above (35 1/2" opening).
    WallPaneling(uid="EQGJVGPGEA", tag="WP-M-BATH2-TUBDK-APRON", room="RM-M-BATH2",
                 material_ref="solid-surface-fabricated",
                 spans=(PanelingSpan(wall_ref="W-M-TUBDK-W", start=inch(0),
                                     length=inch(70.365), face="right"),)),
    WallPaneling(uid="94974NRSX0", tag="WP-M-BATH2-TUBDK-STALL", room="RM-M-BATH2",
                 material_ref="solid-surface-fabricated", offset=inch(5.5),
                 spans=(PanelingSpan(wall_ref="W-M-TUBDK-S", start=inch(-2.25),
                                     length=inch(36), face="right"),)),
    # A 6" Corian splash where the deck meets HS1 (N) and BA2E (E), so neither joint is
    # silicone to paint. `offset` is wall-local, up from the wall base at the storey datum:
    # 22 3/4" is the deck top. Spans follow the deck: HS1 from x 59.115" to its end at 72",
    # HS2 to BA2E's face, BA2E from HS1's face south to its end at y=216", BA2E2 on to the
    # stall's north line (y 194 1/4"). The N leg is bonded or coved to the deck; the E leg
    # sits on the rim lip in silicone like an alcove flange. Eased top and end edges.
    WallPaneling(uid="TY8X80XSK5", tag="WP-M-BATH2-TUB-SPLASH", room="RM-M-BATH2",
                 material_ref="solid-surface-fabricated", offset=inch(22.75),
                 height=inch(6),
                 spans=(PanelingSpan(wall_ref="W-M-HS1", start=inch(59.115),
                                     length=inch(12.885)),
                        PanelingSpan(wall_ref="W-M-HS2", start=inch(0),
                                     length=inch(22.625)),
                        PanelingSpan(wall_ref="W-M-BA2E", start=inch(3.385),
                                     length=inch(48.615)),
                        PanelingSpan(wall_ref="W-M-BA2E2", start=inch(0),
                                     length=inch(21.75)))),
]


# --- exterior door-jamb hold-downs -------------------------------------------
# The two exterior doors each punch a hole in what is otherwise the continuous shear line
# from basement concrete to roof; `strap_holdown_rows` only derives STHDs at exterior
# foundation corners, not at mid-run openings, so these fill the gap: embedded strap-tie
# holdowns, one per jamb, cast into the foundation and nailed up onto the framing above.
#
# Geometry: 3" outboard of each RO edge is the king stud's outer face. Each STHD's leaf is
# on the stud band's inside face (W-M-N3 y=35'-6", W-B-S3-FR y=6"), its embedment line on
# the pour top, its spoon across the core toward the outside (ESR-2920 Figure 1;
# structural.strap_hold_down_embedment). The entry pair is the RJ: the strap crosses the
# main floor band, 15 11/16" of clear span. The dialect allows no arithmetic, so each
# value is written as the number it lands on.
#
# D-G-SERVICE is deliberately excluded: it's in the garage's ICF stem, which needs a
# different embedded part, not a foundation-wall strap.
_JAMB_Y_NORTH = ft(35, 6)
_JAMB_Y_SOUTH = inch(3.25)
_CURB_Y = inch(6)
_JAMB_Z = inch(-13.4375)
_BAND_Z = inch(-6.75)
_CURB_Z = inch(-102.1875)
# W-B-N2's wall-top restraint (Minn. R. 1309.0404 Table R404.1(1) fn. f, decision 23): FO-M-STAIR
# fills the first three joist spaces, so its north trimmer pack (3 plies of 1.75x11.875 LVL: the
# two trimmers + one sistered in `STAIR_FLOOR`, x 120".. 215.3") takes 400 plf as a flat beam,
# 7.94' x 400 = 3,177 lb, tied to the sill by these six A35Z (6-SD9112 screws each leg, the F1 695
# lb row; PT-SYP sill, LVL pack: 625 lb each at C_D 0.9), ~16" apart on the pack's south face, and the 1,588 lb end
# reaction into FS-M-MECH / FS-M-NE by three more at each end (notes/main_floor_truss_basis.md §4a).
# `code.MN_1309_0404_wall_top` counts the ties that name the floor and the wall, and the ends'.
_PACK_TIE_Y = inch(424.9)
_PACK_TIE_Z = inch(-6)
CONNECTORS = [
    Connector(uid="F4129D9A2N", tag="CN-M-N2-PACK-1", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(128), _PACK_TIE_Y), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "W-B-N2")),
    Connector(uid="P6V7YHYKFF", tag="CN-M-N2-PACK-2", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(144), _PACK_TIE_Y), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "W-B-N2")),
    Connector(uid="XHA0VRSWMW", tag="CN-M-N2-PACK-3", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(160), _PACK_TIE_Y), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "W-B-N2")),
    Connector(uid="4MRJFJH8C7", tag="CN-M-N2-PACK-4", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(176), _PACK_TIE_Y), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "W-B-N2")),
    Connector(uid="N1CSMHCRDQ", tag="CN-M-N2-PACK-5", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(192), _PACK_TIE_Y), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "W-B-N2")),
    Connector(uid="22EP86JJ4Q", tag="CN-M-N2-PACK-6", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(208), _PACK_TIE_Y), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "W-B-N2")),
    Connector(uid="3YJ57A701F", tag="CN-M-N2-PACK-END-1", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(122.5), inch(426.6)), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "FS-M-MECH")),
    Connector(uid="JT1ZECAEWG", tag="CN-M-N2-PACK-END-2", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(125.5), inch(426.6)), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "FS-M-MECH")),
    Connector(uid="M0A12SREVJ", tag="CN-M-N2-PACK-END-3", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(131.0), inch(426.6)), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "FS-M-MECH")),
    Connector(uid="QSE8YK0EAK", tag="CN-M-N2-PACK-END-4", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(213.0), inch(426.6)), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "FS-M-NE")),
    Connector(uid="6WY7YYP1B2", tag="CN-M-N2-PACK-END-5", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(210.0), inch(426.6)), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "FS-M-NE")),
    Connector(uid="C6PAZ5WY1C", tag="CN-M-N2-PACK-END-6", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(204.5), inch(426.6)), elevation=_PACK_TIE_Z, size="A35Z",
              connects=("FS-M-STAIR", "FS-M-NE")),
    Connector(uid="RYMM0XWNBM", tag="CN-M-HD-ENTRY-E", kind=ConnectorKind.HOLD_DOWN,
              position=pt(ft(9, 9), _JAMB_Y_NORTH), elevation=_JAMB_Z,
              size="STHD14RJ", connects=("W-M-N3", "W-B-N3")),
    # 3" outboard of the 38 3/8" RO's west edge (x=6'-3 5/8"): at 6'-3" it stood 7/8" inside
    # the RO, under the sill (2026-11-18).
    Connector(uid="V5HNZ3S6Q1", tag="CN-M-HD-ENTRY-W", kind=ConnectorKind.HOLD_DOWN,
              position=pt(inch(72.625), _JAMB_Y_NORTH), elevation=_JAMB_Z,
              size="STHD14RJ", connects=("W-M-N3", "W-B-N3")),
    # The porch door stands on W-B-S3-FR, a framed wall, not on concrete: W-B-S3 is a
    # 7 1/4" curb at -102 3/16". So each jamb is two parts — an MSTC52 across the floor
    # band into W-B-S3-FR's jamb studs, and an STHD14 cast in the curb under them.
    # Re-stationed 2026-10-31 onto the French pair's 2-jack + 2-king packs, off the 63 5/16" RO
    # (x 18'-2 11/32" / 24'-4 5/32", the east pair centred on its two kings 2026-12-24; behind
    # the west strap the framer adds a stud, `resolve/framing/strap_studs.py`): they sat at 19'-1"/24'-7" from before
    # the 2026-10-29 re-centring, the west pair inside both openings, where D-B-SUNKEN's
    # band header now has no stud under the strap.
    Connector(uid="5D80PTSEWM", tag="CN-M-HD-PORCH-W", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(218.34375), _JAMB_Y_SOUTH), elevation=_BAND_Z,
              size="MSTC52", connects=("W-M-S2", "W-B-S3-FR")),
    Connector(uid="PJMETCQPK0", tag="CN-M-HD-PORCH-E", kind=ConnectorKind.TENSION_TIE,
              position=pt(inch(292.15625), _JAMB_Y_SOUTH), elevation=_BAND_Z,
              size="MSTC52", connects=("W-M-S2", "W-B-S3-FR")),
    Connector(uid="0NMTQ0A5A4", tag="CN-B-HD-PORCH-W", kind=ConnectorKind.HOLD_DOWN,
              position=pt(inch(218.34375), _CURB_Y), elevation=_CURB_Z,
              size="STHD14", connects=("W-B-S3-FR", "W-B-S3")),
    Connector(uid="V3TS8F7C9A", tag="CN-B-HD-PORCH-E", kind=ConnectorKind.HOLD_DOWN,
              position=pt(inch(292.15625), _CURB_Y), elevation=_CURB_Z,
              size="STHD14", connects=("W-B-S3-FR", "W-B-S3")),
]

# **The two columns under ST-M2S's half-landing.**
#
# ST-M2S's landing is a pair of half-width platforms half a step apart, each ledgered to
# the shaft wall on its outer edge (W-M-STRW at x=10', W-M-C5 at x=18') and closed by a rim
# on the well line (13'-11 15/16"; ST-B2M's is 14'-0"). Those inner rims meet no wall, so the stair resolver
# stands a 4x4 under each of their four ends — and the deck it stands them on, at the head
# of the basement stairwell, is FO-M-STAIR's hole. They were in mid-air.
#
# That was true while the deck was a 9" pour too; nobody saw it because
# `structural.landing_post_bearing` read the slab's *outline*, which does not carry its
# floor openings, as their bearing. Framing the shaft's ceiling in joists took the outline
# away and the finding surfaced.
#
# These carry them properly: 4x4 columns on the well-partition line, top at the main
# floor and standing the basement's full height to the slab, inside the 4 1/2" the shaft's
# 7'-0" has always reserved between the two flights (see plan/storeys/basement.py's header
# note). Since 2026-11-16 W-B-WELL runs to P-M-STRWELL-S's north face, so both are wrapped
# in its gypsum: plain SPF, unpainted (POST_CONCEALED_SPF). They stand on one thickened-slab
# pad, PD-B-WELL (plan/storeys/basement.py, notes/stairwell_post_pad.md).
#
# Each stands under its landing corner with its south face on the flight's last riser line,
# face-to-face with the well partition's end stud (2026-11-20; bearing.py derives ST-M2S's
# post the same way, on top of P-M-STRWELL-S). Moving ST-B2M or ST-M2S moves those lines and
# these have to move with them — `structural.landing_post_bearing` is what will say so.
#
# ** THE NORTH ENDS NEED NO COLUMN SINCE 2026-09-24. ** Both stairs' landings now run to
# the north wall and their far joists bear on it (ST-M2S ledgered to W-M-N2, ST-B2M hung
# on W-B-N2), so the resolver stands no post there. P-M-STRWELL-N, which carried ST-M2S's
# old NE rim end at 34'-8.9", was retired: it had nothing left to carry and stood on
# ST-B2M's extended landing, on the step between its two halves.
POSTS = [
    # ``supported_by`` authored 2026-08-28, and it corrected the CUT LENGTH as well. Both
    # stand the basement's full height to the slab (PD-B-WELL, flush in SL-B-FLOOR, since
    # 2026-11-16), and the field was simply never filled in. With it unset
    # the resolver hung each post's TOP at the 0' datum and let its bottom fall where the
    # height put it, and ft(9, 4) put it at -9'-4" — 2 9/16" INSIDE a 3 1/2" slab whose top
    # is at -9'-1 7/16". Nothing reported that, because nothing had been told the post was
    # supposed to reach the slab. It is 9'-1 7/16" of clear height, so that is the post.
    #
    # Now that the bearing is declared, `takeoff/uplift.py::post_base_rows` derives an ABU44
    # under each — the 4x4 rung of the ABU size ladder, ZMAX rather than stainless because
    # this is a dry interior slab. Its cast-in bolt lands in PD-B-WELL, the pad under both.
    Post(uid="A9J80KK6AE", tag="P-M-STRWELL-S", position=pt(inch(167.9375), ft(32, 0.125)), size="4x4",
         height=ft(9, 1.4375), assembly="POST_CONCEALED_SPF", supported_by="PD-B-WELL"),
    # A THIRD one on the well centreline, 2026-09-15 (notes/u_stair_split_landing.md), under
    # ST-B2M's half-landings, which start at y=31'-1 3/8": its 60" flights plus the head
    # riser board and carpet (1") the landing edge stands past (2026-09-28,
    # notes/stair_nosing_basis.md); its south face is the 31'-0 3/8" riser line. The rims stop
    # at both posts' faces on LUC26Zs (2026-11-20, notes/stair_landing_post_hangers.md). That corner is a rim end no host wall reaches, and it
    # is over FO-M-STAIR's hole, so this full-height column carries it. `bearing.py` sees
    # the post at the corner and derives no 4x4 of its own (2026-11-16).
    Post(uid="H8TV2XS6B2", tag="P-M-STRWELL-SS", position=pt(inch(168), ft(31, 2.125)), size="4x4",
         height=ft(9, 1.4375), assembly="POST_CONCEALED_SPF", supported_by="PD-B-WELL"),
    # The squash block under W-M-C3's end studs (6,486 lb, BM-M-HALL and BM-S-HALL): a 4x8 on
    # end from W-B-CN's top plate up through the subfloor to the sole plate, where the 268"
    # truss line stood (moved to 263 1/2", params/main_deck.py). notes/center_beams.md §6.
    Post(uid="YSWQXV2638", tag="P-M-C3-SQUASH", position=pt(inch(217), inch(269.5)), size="4x8",
         height=inch(12.625), assembly="POST_CONCEALED_SPF", supported_by="W-B-CN"),
    # P-M-STRLAND-SE retired 2026-11-09: landing-rim-lower-1's ledger now runs through the
    # W-M-C5 / W-M-C5B split (`resolve/stairs/bearing.py`), so that rim end needs no post.
]

# PR-M-S-BATH1-TUB-DRAIN crosses the foyer's west arm at x=38", 6.7" under its 107 1/2"
# ceiling, between RM-M-MECH and RM-M-MUD-CLOSET (both exposed-service closets). Boxed
# 2026-11-14 when RM-M-MUDROOM became Occupancy.FOYER: the truss bays over this arm hold the
# ERV radials. Face 8'-2" clears the pipe's 100 3/4" low end by the 2x2 rung and board.
SOFFITS = [
    Soffit(uid="2V9SRQK19X", tag="SF-M-MUD-DRAIN",
           outline=(pt(inch(34), inch(357.75)), pt(inch(42), inch(357.75)),
                    pt(inch(42), inch(397.75)), pt(inch(34), inch(397.75))),
           underside_elevation=inch(98),
           framing=FramingSpec(member="2x2", spacing=inch(16))),
]

ELEMENTS = [*NODES, *WALLS, *OPENINGS, *ROOMS, *ALARMS, *FLOOR_HEAT,
            *FLOOR_OPENINGS, *SLABS, *STAIRS, *STAIR_HANDRAILS, *BEAMS, *PANELING,
            *POSTS, *CONNECTORS, *SOFFITS]
