# haus: editable
# The kitchen runs and their installation pieces. Dimensions are nominal finish datums.
# 
# The 32-inch single bowl and faucet centre on the window, 5/8 inch east within
# the fixed 36-inch base. Stock modules close the corner without a filler. Installation
# and actual rail/front allowances: notes/kitchen_stock_cabinet_details.md.

from typehaus import (Appliance, Furniture, Location, Mount, MountKind, PanelingSpan,
                      WallAttachment, WallPaneling)
from typehaus.model import deg, ft, inch, mm, pt

MAIN_KITCHEN_CASEWORK = [
    # West run — cold storage and pantry against the centre bearing wall, opening east.
    # North to south: RM-M-PANTRY's south partition, freezer, refrigerator, closet pantry.
    # Cabinets 24" deep (centre x=19'-3 3/8"); cold boxes 27" deep (centre 19'-5 3/4").
    #
    # ** THE RUN'S NORTH END IS A WALL, NOT A CABINET. ** RM-M-PANTRY's south partition
    # W-M-PAN-S puts its face at y=32'-10 3/4"; the shared catalog's CASE-TALL-PANTRY-12/-18
    # accordingly have no instance in this house — scattered tall storage became one framed
    # room.
    #
    # The pair shifts SOUTH to meet that face and FURN-M-KIT-COLDSTORE-FILL is deleted with
    # them. ** CLEARANCES (2026-11-01, FPRU19F8WF install guide): 1" rear, 3/16" each outer
    # side. ** The bay is 66 1/4" (PANTRYC 1/2" south), Frigidaire's paired cutout: 3/16 +
    # 32 7/8 + 1/8 pair-kit seam + 32 7/8 + 3/16. Both units stand 1" off the wall face.
    # The over-cabinets need filler: 66 1/4" is not two SEKTION widths. See their note below.
    #
    # Fridge/freezer door zones: fronts at x=20'-7 1/4", so a 3'-0" zone reaches 23'-7 1/4"
    # — clear of W-M-PAN-E by 6 3/8" and south of the north counter run. ** DESIGN NOTE, and
    # no check catches it: ** that zone stands in front of D-M-PANTRY. The pantry
    # now pockets west: the closed refrigerator obstructed ~23 inches of the old west
    # bypass opening. Shelves and cabinet positions stay fixed. The north unit's open door
    # (the freezer since 2026-11-24, the less-used one) blocks the pantry. It is the price of putting both on one aisle, and it is the price
    # the owner is paying knowingly.
    # Product: the Frigidaire Professional single-door pair (plan/appliance_types.py).
    # The bay is y=27'-4 3/8"..32'-10 5/8", 66 1/4", with no appliance filler.
    #
    # These columns are 27" deep against the allowance's 34", backs 1" off the centre
    # bearing wall's face at x=18'-3 1/4". They stand 3 7/8" proud of the 24" frames
    # beside them. Frigidaire does not publish
    # the handle projection, so the *real* proudness is 3 7/8" plus a handle nobody has measured
    # — a tape on a floor sample before the cabinet order, not a number to invent here.
    # FREEZER NORTH, FRIDGE SOUTH, BOTH ON FACTORY HANDING (owner, 2026-11-24): the freezer's
    # left hinge and the fridge's right hinge both land on the pair seam, so neither leaf
    # swings toward W-M-PAN-S and no reversal kit is bought (I1-101 had reversed the fridge
    # at the wall end). Open leaves cross the seam: one door at a time. The freezer's handle
    # edge is 3/16" off the partition; Frigidaire publishes no handle projection, so put a
    # tape on a floor sample for hand room before the order.
    Appliance(uid="A1Y5Q0RDXV", tag="APPL-M-FRIDGE", type_ref="APPL-FRIG-PRO-ALLFRIDGE",
              room="RM-M-LIVING", plugs_into=("ED-M-LIVING-KRF1",),
              position=pt(ft(19, 5.75), ft(28, 9)), rotation=deg(90),
              # TWINSPAIRKIT rides on the refrigerator rather than the freezer arbitrarily —
              # it is one kit for the pair, and billing it twice would be wrong. It is what
              # makes two cabinets legal to stand against each other: the shared side walls
              # would otherwise sweat.
              install_parts=("Frigidaire TWINSPAIRKIT twin pairing kit (anti-condensation heater, power supply, cord, clips)",)),
    Appliance(uid="ZH6G4SNPWT", tag="APPL-M-FREEZER", type_ref="APPL-FRIG-PRO-ALLFREEZER",
              room="RM-M-LIVING", plugs_into=("ED-M-LIVING-KFZ1",),
              position=pt(ft(19, 5.75), ft(31, 6)), rotation=deg(90)),
    # One 90-inch frame on 3 1/2-inch supports aligns with the cold uppers at 93 1/2.
    # Retain the 18-inch width: 1/2" south for the cold bay, its south end 3/8" inside W-M-C5's end.
    # The 30/40/20 fronts put the upper door joint at the cold-upper bottom, 73 1/2.
    Furniture(uid="XTD1N9A693", tag="FURN-M-KIT-PANTRYC", type_ref="SEKT-HIGH18-90",
              room="RM-M-LIVING",
              position=pt(ft(19, 3.375), ft(26, 7.375)), rotation=deg(90)),
    # Its exposed south end: cover above the supports, kick return below, both 1/8" past
    # W-M-C5's framing end (inside its end board).
    Furniture(uid="BSZ4H7A1PX", tag="FURN-M-KIT-PANTRYC-COVER", type_ref="FT-KIT-PANTRY-COVER-90",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(3.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-C5", face="right", distance_from_start=inch(0.125),
                  normal_gap=inch(0.25), rotation_offset=deg(0)))),
    Furniture(uid="M2CM0M6CN2", tag="FURN-M-KIT-PANTRYC-TOE", type_ref="FT-KIT-PANTRY-TOE-RETURN",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(0)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-C5", face="right", distance_from_start=inch(0.0625),
                  normal_gap=inch(0.25), rotation_offset=deg(0)))),
    # Finish both existing end gaps; these are front strips, not full-depth cabinets.
    Furniture(uid="J7C2SCRB6S", tag="FURN-M-KIT-COLD-SCRIBE-S", type_ref="FT-KIT-COLD-SCRIBE-20",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.WALL, elevation=inch(73.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-C5", face="right", distance_from_start=inch(19.9375),
                  normal_gap=inch(24), rotation_offset=deg(0)))),
    Furniture(uid="K7C2SCRB6N", tag="FURN-M-KIT-COLD-SCRIBE-N", type_ref="FT-KIT-COLD-SCRIBE-20",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.WALL, elevation=inch(73.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-C5", face="right", distance_from_start=inch(83.0625),
                  normal_gap=inch(24), rotation_offset=deg(0)))),
    # Over the two cold boxes: 24" deep like the talls, so all four fronts land on
    # x=20'-3 3/8" and the appliances stand 3 7/8" proud — clearing the fridge/freezer door
    # swing.
    #
    # Stock 30x24x20 fridge-top frames replace the custom 30-high boxes (2026-10-05).
    # One per appliance, bottoms unchanged at 73 1/2", tops now 93 1/2". The pantry
    # shares that top (2026-10-23); leave the space above open, no stacker.
    # Frame 402.655.12, paired AXSTAD matte-white 15x20 doors; installation detail K7.
    #
    # ** THE HINGE CONTROLS THE MOUNT. ** The Frigidaire columns top at 72 1/2" at the
    # hinge and want 1" above (plan/appliance_types.py). A 73 1/2" cabinet starts exactly
    # there; confirm the hinge and rail clearance on the appliance/shop drawings.
    #
    # ** THE 6 1/4" OF FILLER, AND WHERE IT GOES. ** Bay 27'-4 3/8"..32'-10 5/8" is
    # 66 1/4"; two 30" boxes are 60". The pair is GANGED, with its joint on the appliance
    # joint at 30'-1 1/2", with a 3 1/8" end scribe against PANTRYC south and the pantry
    # partition north. Box centres are 28'-10 1/2" and 31'-4 1/2", different from
    # the appliance centres below them.
    Furniture(uid="8T3D1P2QRV", tag="FURN-M-KIT-OVER-FRIDGE", type_ref="SEKT-TS30-20",
              room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(73.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-C5", face="right", distance_from_start=inch(36.5),
                  normal_gap=inch(0), rotation_offset=deg(0)))),
    Furniture(uid="Y4KJ6WB0ZC", tag="FURN-M-KIT-OVER-FREEZER", type_ref="SEKT-TS30-20",
              room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(73.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-C5", face="right", distance_from_start=inch(66.5),
                  normal_gap=inch(0), rotation_offset=deg(0)))),

    # Pantry face x=297 3/8; 12 + 24 DW + 36 sink + 18 = 90 inches to the carousel.
    Furniture(uid="49B0RDP4NW", tag="FURN-M-KIT-E1", type_ref="SEKT-B12", room="RM-M-LIVING",
              position=pt(inch(303.375), inch(413.375))),
    # On CT-M-KIT-N above B12, west of the dishwasher/sink, beside KET1 at x=313".
    # Base cabinets' 36" envelope includes the stone; the kettle stands on that top.
    # Owner-confirmed UK line-to-line use. WK 3422 is 3000 W: 12.5 A at 240 V, so the adapter
    # needs >= 13 A. Sold now (read 2026-11-04): World Cord Sets AD-620UNIV (6-20P to BS 1363
    # angled F, 250 V, but only 10 A) and Amazon B0GKB57MPR (15 A 250 V title; ground and UL
    # unconfirmed). Pick a grounded 6-20P unit marked >= 15 A. The receptacle is 6-20R.
    Appliance(uid="TEAKET3422", tag="APPL-M-KETTLE", type_ref="APPL-SEVERIN-WK3422",
              room="RM-M-LIVING", position=pt(inch(303.375), inch(416.375)),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(36)),
              install_parts=("NEMA 6-20P to UK BS 1363 grounded plug adapter, 250 V, 15 A min",)),
    # Beside the kettle over the dishwasher. Owner accepts 2 3/4" under WE1;
    # the manufacturer's overhead recommendation is 5.90" (see appliance type source).
    Appliance(uid="RIVELIA001", tag="APPL-M-COFFEE", type_ref="APPL-DELONGHI-EXAM44055W",
              room="RM-M-LIVING", position=pt(inch(321.375), inch(413.875)),
              rotation=deg(0), mount=Mount(kind=MountKind.FLOOR, elevation=inch(36))),
    Furniture(uid="F8A30SK31X", tag="FURN-M-KIT-SINKBASE", type_ref="SEKT-SINK-B36",
              room="RM-M-LIVING",
              position=pt(inch(351.375), inch(413.375))),
    # The disposer follows the smaller undermount bowl's rear-centre drain and lower rim.
    # The gap plus the Badger's 3.15625" radius puts its axis at the drain's y=416.99".
    Appliance(uid="ADCW7VPPC1", tag="APPL-M-DISP", type_ref="APPL-ISE-BADGER5", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(13.319)),
              install_parts=("Dearborn P9703WBG 1-1/2-inch tubular P-trap with PVC adapter",
                             "Kitchen trap PVC connector kit: reducing sanitary tee, vent reducer, joint consumables",
                             "24V Class-2 control transformer, 40 VA",
                             "double-pole contactor, 30 A, 24V coil",
                             "NEMA 1 enclosure, 6x6x4, hinged",
                             "guarded illuminated toggle switch, 24V",
                             "momentary pushbutton, stainless, counter-top",
                             "2-gang low-voltage mounting ring and plate",
                             "18/6 CL2 control cable, 50 ft"),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N1", face="left", distance_from_start=inch(80),
                  normal_gap=inch(5.35375), rotation_offset=deg(-180)))),
    # Door face flush with the AXSTAD fronts at y=400 5/8: the 24 5/8" body ends 1/4" off the wall.
    Appliance(uid="XPA5ZCQM5Q", tag="APPL-M-DW", type_ref="APPL-LG-DISHWASHER", room="RM-M-LIVING",
              position=pt(inch(321.375), inch(412.9375)), plugs_into=("ED-M-LIVING-KDW1",),
              install_parts=("Dishwasher supply line, 48 in. braided stainless, 3/8 in. compression x 3/8 in. compression",)),
    # Trash + recycling, emptied to the garage carts; compost is a counter caddy.
    Furniture(uid="3QTQ2NFWYD", tag="FURN-M-KIT-E2", type_ref="SEKT-B18-WASTE", room="RM-M-LIVING",
              position=pt(inch(378.375), inch(413.375))),

    # A single W36 over B12/DW avoids inventing a 12x20 stacker IKEA does not list.
    Furniture(uid="AQTQJBTXRR", tag="FURN-M-KIT-WE1", type_ref="SEKT-W36-30", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(53.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N1", face="left", distance_from_start=inch(116.625),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="H3N6SVBPQY", tag="FURN-M-KIT-WE1-ST", type_ref="SEKT-W36-20", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(83.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N1", face="left", distance_from_start=inch(116.625),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Bridge above the sink window; its head is 78 inches.
    Furniture(uid="RSP5MTPXPM", tag="FURN-M-KIT-WE4-ST", type_ref="SEKT-W36-20", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(83.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N1", face="left", distance_from_start=inch(80.625),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="2V68CXXCNR", tag="FURN-M-KIT-WE5", type_ref="SEKT-W30-30", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(53.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N1", face="left", distance_from_start=inch(47.51),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="T0QD4C4KHD", tag="FURN-M-KIT-WE5-ST", type_ref="SEKT-W30-20", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(83.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N1", face="left", distance_from_start=inch(47.51),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),

    # Existing cooking wall: reversible carousel doors fold away from the range.
    Furniture(uid="KB9K9RXY2W", tag="FURN-M-KIT-CORNER-NE", type_ref="SEKT-CORNER-B38",
              room="RM-M-LIVING",
              position=pt(ft(33, 10.375), ft(33, 10.375)), rotation=deg(0)),
    Appliance(uid="417H1EH5C3", tag="APPL-M-RANGE", type_ref="APPL-LG-INDUCTION-RANGE",
              room="RM-M-LIVING", plugs_into=("ED-M-LIVING-KRG1",),
              position=pt(ft(34, 2.375), ft(31, 0.375)), rotation=deg(-90)),
    Furniture(uid="5PZ7SPZYDT", tag="FURN-M-KIT-CORNER-PEN", type_ref="SEKT-CORNER-B38",
              room="RM-M-LIVING",
              position=pt(ft(33, 10.375), ft(28, 2.375)), rotation=deg(-90)),

    # S1 meets the garage: hinged doors over wire baskets, clear of the stools' pull-out zone.
    # S2 keeps the Rev-A-Shelf 5374-24FL: 22 1/4 W x 18 3/4 D x 75 H minimum opening;
    # 22 1/2 W x ~22 1/2 D x 78 1/2 H provided. Its rack pulls west into open floor.
    Furniture(uid="77DB93R0QZ", tag="FURN-M-KIT-PANTRY-S1", type_ref="SEKT-HIGH24-80-BASKETS",
              room="RM-M-LIVING",
              position=pt(inch(413.5), inch(307.375)), rotation=deg(-90)),
    Furniture(uid="K09MANH37J", tag="FURN-M-KIT-PANTRY-S2", type_ref="SEKT-HIGH24-80",
              room="RM-M-LIVING",
              position=pt(inch(413.5), inch(283.375)), rotation=deg(-90)),
    # Stock 80-inch pantry frames on 6-inch levelers align with the garage at 86/101.
    Furniture(uid="4WFET9VXWK", tag="FURN-M-KIT-PANTRY-S1-ST", type_ref="SEKT-TS24-15",
              room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(86)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(307.375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="785R3FDGRK", tag="FURN-M-KIT-PANTRY-S2-ST", type_ref="SEKT-TS24-15",
              room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(86)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(283.375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Exposed pantry ends: S2 south over the ash slab, S1 north inside the microwave nook.
    Furniture(uid="0A737HGZVC", tag="FURN-M-KIT-PANTRY-S2-COVER", type_ref="FT-KIT-PANTRY-S2-COVER",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(36.75)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(271.125),
                  normal_gap=inch(0.125), rotation_offset=deg(-180)))),
    Furniture(uid="7THADY9DDY", tag="FURN-M-KIT-PANTRY-S1-NOOK-COVER", type_ref="FT-KIT-PANTRY-S1-NOOK-COVER",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(36)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(319.625),
                  normal_gap=inch(0.125), rotation_offset=deg(-180)))),

    # Diagonal corner backs are +x/+y, so this glyph stays at rotation 0, unlike straight uppers.
    Furniture(uid="2BF9VM3SFA", tag="FURN-M-KIT-WN1", type_ref="SEKT-CORNER-W26-30",
              room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(73.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(412.375),
                  normal_gap=inch(0), rotation_offset=deg(-90)))),
    Furniture(uid="6V2R6KBT2A", tag="FURN-M-KIT-WN2", type_ref="SEKT-W12-30", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=inch(73.5)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(393.375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Appliance(uid="Q0W3FYXJGX", tag="APPL-M-HOOD", type_ref="APPL-BROAN-BWP1304SS", room="RM-M-LIVING",
              mount=Mount(kind=MountKind.WALL, elevation=ft(5, 6)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(372.375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Titanium backsplash behind the range: two owner-furnished 500 x 1000 mm Gr 2 sheets,
    # landscape, stacked and UNCUT (the factory hems are the edges), centred on the range at
    # 372 3/8". `offset` is from the wall base, so the counter top (36" AFF) is 36 15/16";
    # the top (75 3/8" AFF) hides behind the hood and laps 1 7/8" behind FURN-M-KIT-WN2.
    # Bonded over the painted gypsum. notes/titanium_handrail_backsplash.md §5.
    # Drawn 4 mm, not 0.8: the teardrop hem (2 x 0.8 + 2.0 bend) plus the adhesive bed.
    WallPaneling(uid="6T69T5QZQP", tag="WP-M-KIT-BACKSPLASH", room="RM-M-LIVING",
                 material_ref="titanium-gr2-sheet-brushed", offset=inch(36.9375),
                 height=mm(1000), thickness=mm(4),
                 spans=(PanelingSpan(wall_ref="W-M-E1", start=inch(352.6875),
                                     length=mm(1000)),)),

    # A 4 in. porcelain splash behind the sink run, round the NE corner to the titanium.
    # 3/8 in. build-up clears the faucet base; top 40 AFF, under the window's sill.
    WallPaneling(uid="11ZGKTSGCQ", tag="WP-M-KIT-SINK-SPLASH", room="RM-M-LIVING", material_ref="tile-wall-1224",
                 offset=inch(36.9375), height=inch(4), thickness=inch(0.375),
                 spans=(PanelingSpan(wall_ref="W-M-N1", start=inch(6.625), length=inch(128)),
                        PanelingSpan(wall_ref="W-M-E1", start=inch(392.0625),
                                     length=inch(33.3125)))),

    # Removable strips close the dusty gap over the uppers (tops 103 1/2) and the east pantry
    # run (tops 101). Set back behind the fronts: 1 in. at hinged doors, 1 1/2 at the lift-up
    # tops. Nothing over the fridge, freezer or PANTRYC.
    Furniture(uid="FFHWH95X21", tag="FURN-M-KIT-STRIP-N-W", type_ref="FT-KIT-TOP-STRIP-36", room="RM-M-LIVING",
              position=pt(inch(315.375), inch(411.875)),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(103.5))),
    Furniture(uid="73GJDKQBCX", tag="FURN-M-KIT-STRIP-N-E", type_ref="FT-KIT-TOP-STRIP-66", room="RM-M-LIVING",
              position=pt(inch(366.4375), inch(411.875)),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(103.5))),
    Furniture(uid="ERB5X7PPK0", tag="FURN-M-KIT-STRIP-CORNER", type_ref="FT-KIT-TOP-STRIP-DIAG",
              room="RM-M-LIVING", position=pt(inch(405.9375), inch(405.9375)), rotation=deg(-45),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(103.5))),
    Furniture(uid="FHXD6TSBEA", tag="FURN-M-KIT-STRIP-WN2", type_ref="FT-KIT-TOP-STRIP-12", room="RM-M-LIVING",
              position=pt(inch(411.875), inch(393.375)), rotation=deg(90),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(103.5))),
    Furniture(uid="9EY2C8A4F2", tag="FURN-M-KIT-STRIP-E", type_ref="FT-KIT-TOP-STRIP-E72", room="RM-M-LIVING",
              position=pt(inch(403.375), inch(307.375)), rotation=deg(90),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(101))),
    Furniture(uid="WT7QHTAX5T", tag="FURN-M-KIT-STRIP-E-RETURN", type_ref="FT-KIT-TOP-STRIP-RETURN",
              room="RM-M-LIVING", position=pt(inch(414.625), inch(272)),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(101))),

    # Peninsula carcasses stay put; north aisle 54 3/4" stone to stone (58" at the
    # fronts), west aisle 56 1/2 inches.
    Furniture(uid="PSB290H9BR", tag="FURN-M-KIT-PEN-END", type_ref="FT-KIT-PEN-END-PANEL",
              room="RM-M-LIVING",
              position=pt(ft(25, 3.125), ft(27, 7.375)), rotation=deg(180)),
    Furniture(uid="J79MCTXA1Q", tag="FURN-M-KIT-PEN-B36", type_ref="SEKT-B36", room="RM-M-LIVING",
              position=pt(ft(26, 9.375), ft(27, 7.375)), rotation=deg(180)),
    Furniture(uid="WXDDD2CFGW", tag="FURN-M-KIT-PEN-B24-W", type_ref="SEKT-B24", room="RM-M-LIVING",
              position=pt(ft(29, 3.375), ft(27, 7.375)), rotation=deg(180)),
    Furniture(uid="WZ8XSHVH2G", tag="FURN-M-KIT-PEN-B24-E", type_ref="SEKT-B24", room="RM-M-LIVING",
              position=pt(ft(31, 3.375), ft(27, 7.375)), rotation=deg(180)),
    # Projecting finish stops with the bar. Paint/edge-band the remaining backs in place.
    Furniture(uid="JS6D4MHJPQ", tag="FURN-M-KIT-PEN-BACK", type_ref="FT-KIT-PEN-BACK-PANEL",
              room="RM-M-LIVING",
              position=pt(inch(339.625), inch(319.125)), rotation=deg(180)),
    Furniture(uid="MZNJ9TAN56", tag="FURN-M-KIT-STOOL1", type_ref="FURN-BAR-STOOL",
              room="RM-M-LIVING",
              position=pt(inch(315.125), ft(25, 2)), rotation=deg(180)),
    Furniture(uid="TMR4RNV2E3", tag="FURN-M-KIT-STOOL2", type_ref="FURN-BAR-STOOL",
              room="RM-M-LIVING",
              position=pt(inch(339.625), ft(25, 2)), rotation=deg(180)),
    Furniture(uid="1RME2HHSQT", tag="FURN-M-KIT-STOOL3", type_ref="FURN-BAR-STOOL",
              room="RM-M-LIVING",
              position=pt(inch(364.125), ft(25, 2)), rotation=deg(180)),
    # The bar's hidden bars: 4" in from each end, 16 3/8" o.c., centred on the cabinet backs
    # (12" in, 12" out, 3" short of the 15" edge). Tops 1/16" under the stone's 34.819 AFF.
    Furniture(uid="PVX8XXXE0M", tag="FURN-M-KIT-PEN-BRACKET1", type_ref="FT-KIT-CT-BRACKET-24",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.256)),
              position=pt(inch(306.875), inch(319.375))),
    Furniture(uid="ZX6RGMCD83", tag="FURN-M-KIT-PEN-BRACKET2", type_ref="FT-KIT-CT-BRACKET-24",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.256)),
              position=pt(inch(323.25), inch(319.375))),
    Furniture(uid="T6GWF2E36E", tag="FURN-M-KIT-PEN-BRACKET3", type_ref="FT-KIT-CT-BRACKET-24",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.256)),
              position=pt(inch(339.625), inch(319.375))),
    Furniture(uid="Q9DR1N8XWY", tag="FURN-M-KIT-PEN-BRACKET4", type_ref="FT-KIT-CT-BRACKET-24",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.256)),
              position=pt(inch(356), inch(319.375))),
    Furniture(uid="X0SMAJ9JYN", tag="FURN-M-KIT-PEN-BRACKET5", type_ref="FT-KIT-CT-BRACKET-24",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.FLOOR, elevation=inch(34.256)),
              position=pt(inch(372.375), inch(319.375))),

    # Both fronts face WEST: east-wall tangent 90 degrees + offset -180 = -90.
    # Hung frame on the wall at 56", nothing under it: a 20" countertop-appliance cave
    # (36-56") for the microwave trial. FURN-M-KIT-MIXER-GARAGE (5T1VTCY3EV) retired 2026-10-25.
    Furniture(uid="34W6S0G5EX", tag="FURN-M-KIT-E-HUNG", type_ref="FT-KIT-STOCK24-30-HUNG",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.WALL, elevation=inch(56)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(331.375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    Furniture(uid="WE8N6P0JJK", tag="FURN-M-KIT-E-HUNG-ST", type_ref="SEKT-TS24-15",
              room="RM-M-LIVING", mount=Mount(kind=MountKind.WALL, elevation=inch(86)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(331.375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Microwave trial in the cave, front facing west, 2" off the wall so the plug clears. 20.69"
    # wide: 2.50" off S1's nook cover (face y 319 7/8, the closed side), 5/16" short of the open
    # landing edge (343 3/8). Plugs into ED-M-LIVING-KGF4 (SA2) at 42".
    Appliance(uid="72YP0N77T2", tag="APPL-M-MICROWAVE", type_ref="APPL-MICROWAVE-NN-SN686S", room="RM-M-LIVING",
              position=pt(inch(415.6), inch(332.72)), rotation=deg(-90),
              plugs_into=("ED-M-LIVING-KGF4",),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(36))),

    # One 71 3/4" bay, 18" deep and 1/4" off the north wall (the oak's movement), 8" of floor
    # in front; 1/8" scribe each end. The strut post stands on W-M-N1B's x=21'-4" stud,
    # against the gypsum (y=35'-5 1/2"); the return fills the strip's west end, 1/4" off
    # W-M-PAN-S, its west end the west upright's forward 7 3/4".
    Furniture(uid="J49EW9WWTQ", tag="FURN-M-PANTRY-SHELVES", type_ref="FT-KIT-PANTRY-SHELVES-70",
              room="RM-M-PANTRY", position=pt(inch(256), ft(34, 8.25))),
    Furniture(uid="6FTFKH57A8", tag="FURN-M-PANTRY-STRUT", type_ref="FT-KIT-PANTRY-STRUT",
              room="RM-M-PANTRY", position=pt(inch(256), inch(424.6875))),
    Furniture(uid="E3J2DC6KYY", tag="FURN-M-PANTRY-RETURN", type_ref="FT-KIT-PANTRY-RETURN",
              room="RM-M-PANTRY", position=pt(inch(226.125), inch(403.375))),
]
