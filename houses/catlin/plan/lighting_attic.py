# haus: editable
# Catlin lighting — the ATTIC storey, split out of plan/lighting.py on 2026-08-29.
#
# The file was 1,158 lines against AGENTS.md's 500 and the guest studio added to it. Split by
# STOREY rather than by device kind, which is how a reader looks for a fitting and how
# plan/manifest.py already consumes these lists — it takes one `*_LIGHTING` tuple per storey,
# so moving one out is a manifest import change and nothing else.
#
# ** AN EDITABLE FILE CANNOT `from plan import ...` ** — the dialect forbids it — so this module
# imports only from `typehaus` and the manifest composes. Same reason plan/mep.py is an
# aggregator and is not editable.
from typehaus import (
    DeviceKind,
    ElectricalDevice,
    LightRun,
    Mount,
    MountKind,
    deg,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment, m

# ** EVERY CEILING ELEVATION IN THIS FILE ANSWERS TO ONE LINE (2026-08-29). ** The attic
# went 6:12 on a 1 1/2" rafter plate, so the roof underside above the attic finished floor is
#
#     H(x) = 1 1/2" + x/2,   mirrored past x = 18'-0"
#
# A recessed can sits IN that plane, so its mount elevation IS H at its station — there is no
# ceiling to hang below. The old plane was 5'-0" + x/3, which was 8" HIGHER at x=7' and 30"
# LOWER at the ridge, so every fitting here moved, and several had to change station as well.
#
# The rule that decides a station: 7'-0" of ceiling arrives 13'-9" from either eave, so the
# comfortable band for a can is x 13'-9"..22'-3" — 8'-6" wide, centred on the ridge. Cans
# outboard of it are not wrong, they are just low, and a 4" can at 3'-7" is a shin height,
# not a lighting position. Everything below moved INTO that band or became a surface fixture.
#
# ** NOTHING IN THIS FILE MAY BE DELETED. ** RM-A-STUDIO lost the four eave windows on the
# same pass, so its R303.1 Exception 1 lumen count (see the studio block) is doing more work
# than it was, not less. That rule held through the 2026-09-06 rework below: every uid in
# this file is still here, and the lumen count went UP.
#
# ** 2026-09-06 — THE STOREY CAME OFF ITS RECESSED CANS. ** A 6" housing eats the ROOF
# assembly's 6 7/8" batt zone and reaches the 5" of ccSPF R806.5 rests on, so the one can
# kept here is mark C, the 2 1/4" Juno wafer, which stays inside the batt.
#
# The reason the rest went (owner's call) is the AIM: a flat trim in a
# 6:12 plane throws its cone 26.6 deg off plumb and scallops one wall of every room. Wall
# fittings on the CENTRE LINE — W-A-C1/C1B/C2/C2B, the only full-height walls this storey
# has, since both gables rake to a 1 1/2" plate at the eave — light the slope the way the
# slope wants to be lit. ** ONE CAN IS DELIBERATELY KEPT: ** ED-A-STUBATH-CAN1, in the
# bath between the WC and the lav, where its 26.6 deg tilt aims INTO the room. Its own
# note says so.
#
# ** THE LUMEN FLOOR SHAPED THIS LAYOUT AND NO LONGER BINDS IT (2026-09-10). ** It read:
# RM-A-STUDIO is on R303.1 Exception 1 and needs 12.5 lm per square foot of point
# luminaires, which is why the scheme is five sconces plus a real fitting over the bar and
# not eight sconces. That was true of a check dividing by the room's whole 356 sf of deck.
# `code.R303_1_light_and_ventilation` now divides by the area R304.3 lets count — 146 sf,
# the deck less what the 6:12 rake takes below 5'-0" — and at that denominator the room
# passes on GLAZING, 13.6 sf against 11.7 sf required. Exception 1 is not reached, so no
# lumen floor is adjudicated here at all.
#
# ** WHAT THAT MEANS FOR ANYTHING BELOW THAT CITES R303.1: it is history, not a
# constraint. ** The room carries 2,327 rated lm (three H, one J1; the bar Karlie publishes
# none) over 146 sf of floor a person can stand on. Every
# fitting in the studio block is now a DESIGN choice and may be deleted on taste alone — the
# opposite of the rule the rest of this header states. Two things are still real: a LightRun
# would count for nothing if the floor ever came back, and the studio still has exactly one
# mountable wall (the centre wall, ~11 ft of it free of the bar), so a fitting deleted here
# cannot simply be re-sited somewhere better.
#
# ** THE READING IS ARGUABLE. ** R303.1 does not cite R304.3, and a plan reviewer taking the
# literal scope puts this room back on Exception 1 with a 4,457 lm floor — which the
# three sconces no longer clear. Read `_r303_floor_area` in
# checks/code/residential/ventilation.py before deleting a fitting on the strength of it.
ATTIC_LIGHTING = [
    # A 43 ft2 nook with no wall on the way in to put a switch on, so the fixture carries
    # its own (notes: "spotlight sconce with switch on sconce"). No `controlled_by`,
    # deliberately — `integral_switch` on the type exempts it from
    # `electrical.lighting_controls`. x=14'-0" clears the window jamb by 1'-11".
    # Room reassigned through RM-A-DEN -> west loft -> RM-A-STUDIO; position, type, mount,
    # elevation and circuit are all unchanged, and its 287 lm now count toward RM-A-STUDIO's
    # R303.1 Exception 1 (see below).
    ElectricalDevice(uid="QTA0001AAA", tag="ED-A-STUDIO-SCONCE", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SPOT-SW",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(5)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-S2", face="left", distance_from_start=inch(64),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),

    # RM-A-EAST-UNFIN, 475 sf of unfinished storage under the east rake. The three cans that
    # were one line at x=22'-0" became three sconces on the centre wall's EAST face (now the
    # plain candle type, ED-T-LT-SCONCE-CANDLE, since 2026-10-28),
    # x=18'-5 3/8" — that face's finish plane (x=18'-3 3/8") plus a 4"-deep body's own half,
    # which is the offset ED-A-STUDY-SPOT already uses on the same wall. Spacing goes
    # 15'/22'/28' -> 15'/20'-6"/26' so the fourth station (ED-A-EAST-LT, in
    # plan/mep_electrical.py, which sat at the SAME point as CAN3 and lit it twice) has
    # somewhere of its own at 31'-6", clear of ED-A-EAST-SW's plate at y=32'-5 1/2".
    # ** NO LUMEN CONSEQUENCE: ** storage is not a habitable room, so R303.1 never applied
    # here — this room is the one place on the storey where the change is free.
    ElectricalDevice(uid="QTA0002AAA", tag="ED-A-EAST-SCONCE2", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-CANDLE",
                     circuit="CKT-LT-UPPER", room="RM-A-EAST-UNFIN",
                     controlled_by=("ED-A-EAST-SW", "ED-A-EAST-SW2"),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C2B", face="right", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="QTA0003AAA", tag="ED-A-EAST-SCONCE3", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-CANDLE",
                     circuit="CKT-LT-UPPER", room="RM-A-EAST-UNFIN",
                     controlled_by=("ED-A-EAST-SW", "ED-A-EAST-SW2"),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C2", face="right", distance_from_start=inch(72),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="QTA0004AAA", tag="ED-A-EAST-SCONCE4", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-CANDLE",
                     circuit="CKT-LT-UPPER", room="RM-A-EAST-UNFIN",
                     controlled_by=("ED-A-EAST-SW", "ED-A-EAST-SW2"),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C2M", face="right", distance_from_start=inch(38),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Two keyless lampholders (2026-10-31) on the rafters at x=20'-6", 2'-6" off the centre
    # wall, where the 6:12 underside is 7'-10 1/2" and the 5 1/2" holder hangs to 7'-5": light
    # into the storage the wall sconces leave dark. Same switch.
    ElectricalDevice(uid="2S0EP92C13", tag="ED-A-EAST-LT2", kind=DeviceKind.LIGHT,
                     position=pt(ft(20, 6), ft(17)), type_ref="ED-T-LT-KEYLESS",
                     circuit="CKT-LT-UPPER", room="RM-A-EAST-UNFIN",
                     controlled_by=("ED-A-EAST-SW", "ED-A-EAST-SW2"),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(89))),
    ElectricalDevice(uid="S4AY538D7V", tag="ED-A-EAST-LT3", kind=DeviceKind.LIGHT,
                     position=pt(ft(20, 6), ft(27)), type_ref="ED-T-LT-KEYLESS",
                     circuit="CKT-LT-UPPER", room="RM-A-EAST-UNFIN",
                     controlled_by=("ED-A-EAST-SW", "ED-A-EAST-SW2"),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(89))),
    # ** THE ATTIC-APPLIANCE LIGHT (IMC 306.3 / IRC M1305.1.3, 2026-11-12). ** EQ-S-HP1-AH stands
    # in this room, so the lighting at it is switched at the entrance to its passageway: LT3
    # is the lampholder at the cabinet's service front (4" off the platform), and the
    # storage lights are a 3-way pair, ED-A-EAST-SW inside D-A-HALVES and this one on the
    # north face of W-A-SN, 7 1/2" east of D-A-STUDY's casing (hinged west, so this
    # is its latch side), the way in from the study ~20' from the unit.
    ElectricalDevice(uid="9WYCKYE6FK", tag="ED-A-EAST-SW2", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-LEV-SW3", circuit="CKT-LT-UPPER",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-SN", face="left", distance_from_start=inch(46.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),

    # RM-A-STUDY: the gallery and the hoist nook.
    #
    # Three up/down sconces (mark H, 680 lm) on the centre wall's east face at y=2'-5",
    # 3'-4" (ED-A-STUDY-LT, plan/mep_electrical.py) and 4'-6", over the desk; SPOT is below
    # at 2'-3", 4'-0". SCONCE3's box shares the 16"-32" stud bay with ED-A-STUDIO-WALL1's
    # (studio face, 24"), so it sits 5" north of it. W-A-C1 ends at 5'-7"; D-A-HALVES is past it.
    # Two studies, one volume: advisory.room_illuminance grades them together, 349 lx.
    ElectricalDevice(uid="QTA0005AAA", tag="ED-A-STUDY-SCONCE2", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-UD",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY", controlled_by=("ED-A-STUDY-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C1", face="right", distance_from_start=inch(62),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="H26W7D1G7P", tag="ED-A-STUDY-SCONCE3", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-UD",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY", controlled_by=("ED-A-STUDY-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C1", face="right", distance_from_start=inch(29),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # On the CENTRE wall (W-A-C1, x=18'-0"), study side — x 18'-5 3/8" is that wall's
    # study-side finish face plus a sconce body's own reveal — at 2'-3" in y, 4'-0" mount,
    # thrown east across the room. There is no knee wall on this gable: W-A-E1 is a 1 1/2"
    # plate and the roof underside at x=35'-3 3/8" is only 5 3/4", too low to mount at.
    # `electrical.room_lighting` reads `room=`, not position, so this is a station move only.
    ElectricalDevice(uid="QTA0006AAA", tag="ED-A-STUDY-SPOT", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-SPOT",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY", controlled_by=("ED-A-STUDY-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(4)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C1", face="right", distance_from_start=inch(22),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The study void's roof lights, mark C, on the finished ceiling at 216.04" - x/2 AFF. They
    # light RM-S-STUDY2 below as much as the gallery. The slope throws them 26.6 deg west, so
    # each stands east of what it lights. None is in the hoist's lift path (x 282-310, y 4-42);
    # all are mid-bay (the added rafter is at y=30). Two on the stair's
    # 3-way (LT1 the treads, LT2 the landing and its three steps), four general.
    ElectricalDevice(uid="QTA0007AAA", tag="ED-A-STUDY-STAIR-LT1", kind=DeviceKind.LIGHT,
                     position=pt(inch(340), inch(60)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY", serves_stair="ST-S2A",
                     controlled_by=("ED-S-STUDY2-STAIR-SW", "ED-A-STUDY-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(46.04),
                                 recessed_into_host_surface=True)),
    ElectricalDevice(uid="2WJQBGP5YD", tag="ED-A-STUDY-STAIR-LT2", kind=DeviceKind.LIGHT,
                     position=pt(inch(300), inch(84)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY", serves_stair="ST-S2A",
                     controlled_by=("ED-S-STUDY2-STAIR-SW", "ED-A-STUDY-STAIR-SW"),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(66.04),
                                 recessed_into_host_surface=True)),
    ElectricalDevice(uid="QCQ43S824N", tag="ED-A-STUDY-VOID-LT1", kind=DeviceKind.LIGHT,
                     position=pt(inch(366), inch(39)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY",
                     controlled_by=("ED-S-STUDY2-SW",),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(33.04),
                                 recessed_into_host_surface=True)),
    ElectricalDevice(uid="JFE3H06KNH", tag="ED-A-STUDY-VOID-LT2", kind=DeviceKind.LIGHT,
                     position=pt(inch(366), inch(84)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY",
                     controlled_by=("ED-S-STUDY2-SW",),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(33.04),
                                 recessed_into_host_surface=True)),
    ElectricalDevice(uid="E6EPC33276", tag="ED-A-STUDY-VOID-LT3", kind=DeviceKind.LIGHT,
                     position=pt(inch(406), inch(39)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY",
                     controlled_by=("ED-S-STUDY2-SW",),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(13.04),
                                 recessed_into_host_surface=True)),
    ElectricalDevice(uid="001F00NQSB", tag="ED-A-STUDY-VOID-LT4", kind=DeviceKind.LIGHT,
                     position=pt(inch(406), inch(84)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY",
                     controlled_by=("ED-S-STUDY2-SW",),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(13.04),
                                 recessed_into_host_surface=True)),
    # The step light on ST-A-STEPS: one head down (K1), over the oak infill beside the bookcase.
    ElectricalDevice(uid="K4YQNM9EW5", tag="ED-A-STUDY-STEP-SC", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-BANTAM-DOWN",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDY", serves_stair="ST-A-STEPS",
                     controlled_by=("ED-S-STUDY2-STAIR-SW", "ED-A-STUDY-STAIR-SW"),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-SN", face="right", distance_from_start=inch(46.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # ST-S2A's head end of the stair lights' 3-way: own 1-gang box, 6 3/8" from ED-A-STUDY-SW's.
    ElectricalDevice(uid="13MM2P47TQ", tag="ED-A-STUDY-STAIR-SW", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-HBL-SW3", plate="reggio-sungold", circuit="CKT-LT-UPPER",
                     room="RM-A-STUDY",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C1", face="right", distance_from_start=inch(53.625),
                         normal_gap=inch(0), rotation_offset=deg(0)))),

    # Every tag in this block is ED-A-STUDIO-*, not ED-A-WEST-*: `electrical.room_lighting`
    # matches devices to a room by NAME — `ED-{room.tag[3:]}-*` — so a fitting must carry its
    # own room's prefix or it counts toward the wrong room's total. The three prefixes
    # ED-A-STUDIO-, ED-A-STUBATH- and ED-A-POCKET- are disjoint, which is also why the bath is
    # tagged RM-A-STUBATH rather than RM-A-STUDIO-BATH (see storeys/attic_studio.py).
    #
    # ** THE LUMEN COUNT IS R303.1 EXCEPTION 1, AND IT IS WHY THIS ROOM IS LIT THE WAY IT
    # IS. ** The studio's glazing is 21.33 sf against 0.08 x 356.6 = 28.52 sf, and openable
    # is 10.67 against 14.26 — both short, and NO GLAZING IS ADDED because the south gable's
    # six-opening mirror about x=18' is not negotiable (guide/windows-facade.md, Gables). So the
    # room
    # takes Exception 1, and four of `_exception_1`'s gates matter here:
    #   * a luminaire must be ASSIGNED to the room — `room=` is the whole match, position is
    #     never read;
    #   * every one must state `lumens` on its LuminaireType or the verdict is UNKNOWN rather
    #     than PASS;
    #   * ** a LightRun COUNTS FOR NOTHING ** — `_room_lumens` excludes cove and tape runs by
    #     its own docstring. Point luminaires only;
    #   * 6 fc delivered, computed as lumens x 0.60 x 0.80 / area_sf — i.e. LUMENS >= 12.5 x
    #     the room's square feet, which at 356.6 sf is 4,457 lm.
    #
    # ** SIX CANS BECAME FIVE SCONCES AND A PENDANT (2026-09-06), UID FOR UID, AND FIVE
    # BECAME THREE (2026-09-10). ** CAN1..CAN5 kept their uids as WALL1..WALL5 and CAN6's
    # uid carries the bar fitting. WALL2 (QTA000BAAA) and WALL4 (KR49G4VP4A) are now DELETED
    # outright, uids retired — never reuse either.
    #
    # ** WHY IT COULD GO: THE LUMEN FLOOR STOPPED BINDING THIS ROOM. ** Five at 2'-6" was
    # specified to hold 32% clear of a 4,457 lm R303.1 Exception 1 floor computed over the
    # room's whole 356 sf. `code.R303_1_light_and_ventilation` divides by R304.3's 146 sf
    # now, RM-A-STUDIO passes on GLAZING, and Exception 1 is never reached — see this file's
    # header. Nothing in the code book was holding the fourth and fifth fittings up.
    #
    # ** WHY IT SHOULD GO: 2'-6" IS A WALL-WASH RHYTHM, NOT A ROOM-LIGHTING ONE. ** Five
    # up/down sconces at 30" centres over a 10'-0" run is a gallery cadence in a room that
    # is a guest studio, and it was arrived at by dividing a lumen total by a fitting, not by
    # asking what the wall wanted. Three at **5'-0"** centres — y=2'-0", 7'-0", 12'-0" — keep
    # the run's own endpoints, so the composition is unchanged and only the infill goes.
    # 3,400 lm -> 2,040 lm of sconce (H is 680 lm).
    #
    # ** THE ONE THING THIS SPENDS, STATED PLAINLY: the literal-reading fallback is gone. **
    # If a plan reviewer refuses the R304.3 denominator (the finding prints both areas for
    # exactly that argument), this room returns to Exception 1 owing 4,457 lm against 2,327
    # rated, and reads UNKNOWN while the bar Karlie states no lumens. Restoring one fitting
    # no longer clears it.
    #
    # ** THE LAYOUT IS STILL DICTATED BY THERE BEING ONE WALL. ** Both gables rake to a
    # 1 1/2" plate, so the only full-height wall in a 356 sf room is the centre wall,
    # x=18'-0", west face at x=17'-8 5/8" and the device line 2" off it at 17'-6 5/8" (a
    # 4"-deep body's own half — the offset ED-A-STUDY-SPOT uses on the far side of the same
    # wall). All three clear ED-A-STUDIO-SW's plate on W-A-C2 at 46" by height.
    #
    # ** THE WALL'S NORTH END IS BARE AND NO FITTING IS WANTED THERE (2026-09-09). ** The bar
    # used to take y 12'-6"..17'-1" and that is what stopped the run at 12'-0"; the whole
    # 17'-4" is free now that the kitchenette is on W-A-BATH-S. A fitting north of 12'-0"
    # buys light where nobody stands and spends the ALWAYS_ON headroom the backup cycle is
    # graded against, which was true at five and is true at three.
    ElectricalDevice(uid="QTA0008AAA", tag="ED-A-STUDIO-WALL1", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-UD",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO", controlled_by=("ED-A-STUDIO-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C1", face="left", distance_from_start=inch(24),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="QP7K1NEC12", tag="ED-A-STUDIO-WALL3", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-UD",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO", controlled_by=("ED-A-STUDIO-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C2", face="left", distance_from_start=inch(12),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="6M2C9K60B8", tag="ED-A-STUDIO-WALL5", kind=DeviceKind.LIGHT,
                     type_ref="ED-T-LT-SCONCE-UD",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO", controlled_by=("ED-A-STUDIO-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=ft(6, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C2", face="left", distance_from_start=inch(34.125),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # ** THE BAR PENDANT IS GONE AND A WALL TASK BAR IS IN ITS PLACE (2026-09-10). ** The
    # pendant was authored with `drop=inch(4)` and NO `elevation`, and that is the whole bug:
    # `resolve/placeables.py` hangs a bare `drop` off `floor + storey.default_ceiling_height`,
    # which on this storey is the 11'-0" nominal in plan/manifest.py. It resolved to 10'-8"
    # above the attic floor with its 2'-6" body running to 13'-2" — four feet ABOVE the roof,
    # which is what the viewer showed — the same reason SF-S-HP1's air handler carries a
    # `soffit_ref`, and what `electrical.suspension_reach` now reports.
    #
    # ** BUT THE HEIGHT WAS NEVER THE REAL PROBLEM — THERE IS NO ROOM FOR A PENDANT HERE. **
    # FURN-A-STUDIO-BAR-BASE is 54 3/4" tall and the 6:12 underside `1 1/2" + x/2` over its
    # west end is 4'-11 1/4"; BK-A-BATH-S (plan/backing.py) already tops out at 53 1/4" for
    # exactly that reason. Over the bowl at x=12'-8 1/2" the underside is 6'-5 3/4". That
    # leaves 17"-23" of air above the unit, and the person at this bowl stands in it. The
    # 2026-09-09 note claimed the fitting became "a near-flush 4" drop"; only the PLACEMENT
    # changed, and `ED-T-LT-PENDANT-BAR` stayed the 2'-6" hung assembly it always was.
    #
    # ** ED-T-LT-KARLIE-2-BN, MARK P1 — A SECOND INSTANCE OF A ROW ALREADY IN THE SCHEDULE **
    # (the 24" mark-P bar until 2026-10-28): a damp-rated 2-light vanity fixture is the task
    # light over a wet-bar bowl, where a decorative pendant was ambient light in the one
    # place this room wanted task light. Damp rating matters — this is directly over a sink.
    #
    # ** THE STATION IS THE BATH WALL, NOT THE CEILING, ** which is the rule the whole storey
    # went to on 2026-09-06: a flat trim in a 6:12 plane throws its cone 26.6 deg off plumb.
    # An adjustable track head can correct that: PureEdge TS24M's slope adapter supports up
    # to 60 deg and its Radiant Medium head aims 90 deg. Reviewed 2026-10-21; viable, but not
    # selected. The wall bar keeps task light closer to the worktop; the track's nominal
    # 1,320 lm (two 660 lm heads) does not establish equivalent light at the bowl. Keep the
    # bar unless a ceiling-mounted look is preferred and its photometry is confirmed.
    # On W-A-BATH-S's south face (y=17'-1 5/8"), back on the face — a 2"-deep body at
    # y=17'-0 5/8" — on FX-A-STUDIO-BAR-SINK's own x, exactly the idiom the bath bar uses.
    #
    # 4'-10" AFF, and both bounds are real. Below: the unit's own top rail at ~52", which
    # BK-A-BATH-S is blocked for; 58" clears it by 6". Above: a 24" bar spans x 11'-8 1/2"..
    # 13'-8 1/2", where the underside runs 5'-11 3/4"..6'-11 3/4" — the 3" body tops at
    # 5'-1" with 10 3/4" to the roof plane at its worst station. It is 22"-31" over the
    # worktop, which is backsplash task height, not a mirror height: 6'-6" is what the two
    # bars over a BASIN take, and it does not exist at this x.
    #
    # ** THE LUMEN QUESTION IS SETTLED AND IT IS NO LONGER A CODE QUESTION (2026-09-10). **
    # When this fitting was swapped, R303.1 Exception 1 wanted 12.5 lm/sf over the room's
    # whole 356 sf — 4,450 lm against 5,900 installed — so trading 1,800 lm for 1,300 was
    # graded against a real floor. The second look that paragraph asked for happened: the
    # check divides by R304.3's 146 sf now, the room passes on glazing, and Exception 1 is
    # not reached. See this file's header. The 1,300 lm is a task-lighting number today.
    #
    # Keep the uid so the element's GlobalId follows it across the retype, the way
    # FURN-A-STUDIO-BAR-BASE kept 4GVQGBXMS3 through the SUNNERSTA swap. The tag now names
    # this wall task light (2026-10-21).
    ElectricalDevice(uid="7QXE07XJ69", tag="ED-A-STUDIO-BAR-TASK", kind=DeviceKind.LIGHT,
                     # ** MOVED 1" OUT WITH W-A-BATH-S'S RETYPE, 2026-09-20 (H8). ** The wall went
                     # INT_2X4_PARTITION -> INT_2X6_PLUMBING so PR-A-BAR-VENT's 2" vent could bore
                     # its studs legally, and both faces moved 1" off the axis with it. This box is
                     # authored 1.000" off the GYPSUM face (the 0.01" paint film is not in the
                     # offset), so it moves the same 1".
                     type_ref="ED-T-LT-KARLIE-2-BN",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO", controlled_by=("ED-A-STUDIO-SW",),
                     mount=Mount(kind=MountKind.WALL, elevation=inch(58)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-BATH-S", face="right", distance_from_start=inch(37),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # On W-A-C2's west face, 12" from its south end, inside RM-A-STUDIO.
    ElectricalDevice(uid="QTA000CAAA", tag="ED-A-STUDIO-SW", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-LEV-SW1",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(46)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-C2", face="left", distance_from_start=inch(12),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # ** THE ONE RECESSED CAN THIS STOREY KEEPS. ** It lights the bath between the WC and the
    # lav, west of the shower; the 26.6 deg tilt a flat trim takes in a 6:12 plane aims it
    # DOWN-SLOPE into the room, at the person (owner's aim). Mark C, the 2 1/4" Juno wafer
    # (IC, airtight, wet), so it sits inside the ROOF assembly's 6 7/8" batt and never
    # reaches the ccSPF. 900 lm; not part of the studio's count.
    ElectricalDevice(uid="QTA0009AAA", tag="ED-A-STUBATH-CAN1", kind=DeviceKind.LIGHT,
                     position=pt(ft(13, 9), ft(19, 6)), type_ref="ED-T-LT-WAFER4",
                     circuit="CKT-LT-UPPER", room="RM-A-STUBATH",
                     controlled_by=("ED-A-STUBATH-SW",),
                     # The wafer flange on the finished gypsum: at x 13'-9" the 13.98"
                     # roof stack puts the board face 6'-9 11/16" AFF (2026-11-05; 7'-0"
                     # left it 2.3" up in the bay).
                     mount=Mount(kind=MountKind.CEILING, elevation=ft(6, 9.6875),
                                 recessed_into_host_surface=True)),
    # On W-A-BATH-S's north face — the wall you reach for on the way in. It was first put on
    # W-A-STU-W beside the lavatory, and `integrity.wall_mount_on_face`
    # reported it floating 1.6" off that face; the door wall is both the better station and the
    # one whose finish face the house's standard 1" box offset lands on cleanly.
    #
    # ** IT MOVED EAST WITH THE DOOR, 13'-3" -> 14'-7" (2026-11-01). ** D-A-STUBATH went one
    # stud module east to clear the heel-anchored roof (decision #109); its rough opening is
    # 15'-3 1/2"..17'-5 3/4". 14'-7" keeps the box on the LATCH side (the hinge is the east
    # jamb) with 8 1/2" to the jamb, in the bay west of the king pack and east of
    # PR-A-BAR-VENT's riser at x=12'-8 1/2". `electrical.wall_device_opening` grades the RO;
    # nothing grades a pipe in the box's own bay, so that clearance is held here.
    ElectricalDevice(uid="DD20R7F44T", tag="ED-A-STUBATH-SW", kind=DeviceKind.SWITCH,
                     # ** MOVED 1" OUT WITH W-A-BATH-S'S RETYPE, 2026-09-20 (H8). ** The wall went
                     # INT_2X4_PARTITION -> INT_2X6_PLUMBING so PR-A-BAR-VENT's 2" vent could bore
                     # its studs legally, and both faces moved 1" off the axis with it. This box is
                     # authored 1.000" off the GYPSUM face (the 0.01" paint film is not in the
                     # offset), so it moves the same 1".
                     type_ref="ED-T-LEV-SW1",
                     circuit="CKT-LT-UPPER", room="RM-A-STUBATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(46)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-BATH-S", face="left", distance_from_start=inch(59.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The pocket's light: its old station (14'-0", 30'-0") fell inside FO-A-HALL, open to
    # the roof with no ceiling to recess into. The pocket runs x 0..10' under the west rake
    # (ceiling 1 1/2" to 5'-1 1/2"), too shallow for a recessed can, and is entered on hands
    # and knees, so a keyless lampholder with an A19 (Q2, 2026-10-31; the vaportight Q before)
    # at x=8'-9", where the underside is 4'-6": IRC M1305.1.3's light at the appliance
    # passageway. 3 1/2" north since 2026-11-20 so its ceiling box clears rafter 030 (#140).
    ElectricalDevice(uid="QTA000AAAA", tag="ED-A-POCKET-LT1", kind=DeviceKind.LIGHT,
                     position=pt(m(2.66693), m(9.23212)), type_ref="ED-T-LT-KEYLESS",
                     circuit="CKT-LT-UPPER", room="RM-A-POCKET",
                     controlled_by=("ED-A-POCKET-SW",),
                     mount=Mount(kind=MountKind.CEILING, elevation=inch(48.5))),
    # ** IT SWITCHES THE POCKET AND IT LIVES IN THE STUDIO, 2026-09-09 — BOTH HALVES. **
    # `room=` names the room the device is IN, not the room it controls, and this box is
    # 1 1/8" off W-A-STU-N's studio-side gypsum (axis y=268", INT_2X4_PARTITION); RM-A-POCKET
    # does not start until y=268 5/8". `integrity.placeable_room_mismatch` said so. The
    # STUDIO side is also where it belongs: the pocket is entered through a 24x42 access
    # door, and IRC M1305.1.3 wants the light switched at the entrance to the appliance
    # passageway, not reached through the hatch. The `ED-A-POCKET-` tag family is unchanged,
    # which lighting_attic.py's prefix rule above requires.
    #
    # ** AND IT CAME OUT OF THE DOOR'S ROUGH OPENING. ** D-A-POCKET's RO is x 82"..110";
    # a 4" footprint centred at 8'-6" landed at x 100"..104", i.e. a box in the header over
    # a 42" leaf. x=6'-8" puts it at 78"..82", clear of the RO by a hair and still at the
    # door. ** NOTHING GRADES A WALL DEVICE AGAINST A ROUGH OPENING **, so this is held here.
    # It does not collide with ED-A-STUDIO-AP at x=6'-6": that one mounts at 3'-0", this at
    # 3'-10".
    # ** 3'-0" SINCE 2026-09-25. ** At 3'-10" the box stood 6 1/2" above W-A-STU-N's raked
    # top (41 1/2" AFF at this station) and through the roof; ED-A-STUDIO-AP went to 2'-2".
    # ** 6'-6 1/2" SINCE 2026-10-31. ** At 6'-8" the plate sat 0.56" over the 3 1/2" casing leg
    # (80.81"..84.31"); now the plate clears it by 0.94", the 4" footprint by 0.31".
    # ** 2'-8" SINCE 2026-11-21. ** The raked top plate rises 1/2" per inch and sat on the box's
    # top corner (276.8" at x=76.5" vs the box to 278"); at 32" the box clears it, nailing to king-0-l0.
    # ** 2'-2" AT x=5'-6" SINCE 2026-11-22. ** On the king its plate butted the casing leg and
    # ran into ED-A-STUDIO-AP's body; stud-004 (64") is the only other stud tall enough, and
    # only below 2'-6". It nails there, over RC7, 5" west of the AP.
    ElectricalDevice(uid="G5RDBXPZVD", tag="ED-A-POCKET-SW", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-LEV-SW1",
                     circuit="CKT-LT-UPPER", room="RM-A-STUDIO",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(26)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-STU-N", face="right", distance_from_start=inch(66),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]
