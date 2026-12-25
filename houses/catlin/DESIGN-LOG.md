## Kitchen pantries: one rack, one basket cabinet (2026-12-05, owner)

A reviewer proposed one Rev-A-Shelf 5374-24FL instead of two; the owner kept it in PANTRY-S2 and gave S1 hinged doors, three UTRUSTA wire baskets and two shelves, saving about $300–975 (the rack cabinet also stops billing five hinges and a knob).

## Basement replan: one bath north of the sauna, sauna re-laid, water heater in an alcove (2026-11-25, owner)

The owner wanted one bathroom instead of a bath plus a sauna rinse, easy to build, costing no
more than the old detail. `RM-B-BATH` moved into a 2' band north of the sauna (one 32" swing
door off the hall, owner: hall door only). The sauna kept its heater, door and floor drain
(owner: one drain with a small dish) and gave up its shower, tile splash, Durock and valve
pocket. All of the bath's fixtures stand on one wet wall, `W-B-SA-N`, and drain to one 3"
branch with individual vents. A bathroom-group wet vent was the plan, but it is rejected:
the WC must join last and the shower is west of it, and a floor drain isn't a bath-group
fixture. The shower was the 36x36 curbed combo, which fit between the west wall and the WC's
15" side clearance; its door could not open, so it went neo-angle on 2026-11-26 (below). The water heater moved into the
old bath's footprint, an alcove with a doorless 34" RO from the workshop.

- **Sauna seating.** Two 80 9/16 x 28 decks replace the 78" bench, the 20" foot platform and
  the reading deck. The recliner moves onto the lower deck. Design capacity drops from four to
  three seated: each upper bather's feet take the lower deck's back 20", so a fourth seat
  overlaps them. Four fit only shoulder-to-shoulder on the upper bench, at ~20" each.
- **Dish.** It now covers only the east aisle, 0.657" low at the drain (0.804" before).
  `floor_fall_at` read a dish at the room centroid, which a dish smaller than its room
  misses, leaving the drain body floating. It now reads the piece under the point.
- **Footing.** `FT-B-CS` runs north to y=171 under `W-B-CS3` and the gym door's packs, and
  `FT-B-CS2` stops short of `D-B-GYM` with a 20" slab bridge. The 3" branch head stays 3"
  west of the footing, inside its 45° line, so its cleanout is a floor cap in front of the lav
  rather than a wall panel (a 3" cap needs 24" clear).
- **Cost (ablation against main, `haus takeoff`).** Net is $1,002-$3,047 lower, and the total
  $1,052-$3,294 lower. The new solid-surface surround (~39 SF plus cap, +$1,200-$1,800) is
  more than paid for by the decks, the pocket door and its EKQ kit, and the HAVBÄCK. The
  largest single saving is a re-read, not a measured change: the sauna splash was the house's
  only wall tile, so `finish-wall-tile-material` goes to $0 and the tile-backer lump halves to
  BATH2's floor. Without those two the branch is ~$900-$1,000 more.
- Open (not graded): the condensate tail in the sauna's NE corner runs ~14" over the floor at
  9" to the drain.
- Engine (review, 2026-11-26): `electrical.equipment_space_lighting` counts a leafless
  floor-level opening as an entry (`room_openings.room_passages`), so the alcove passes on its
  switch inside `AO-B-WH-ALCOVE`; to the workshop that mouth is a dead end, like a closet door.

## Basement shower walls: the kit's QWALL-2 in place of solid surface (2026-11-26, owner)

- **Taken.** Owner question (1) of the neo-angle entry below. `WP-B-BATH-SURR` is now
  `acrylic-shower-panel` (DreamLine QWALL-2, 1/8"), pan top (+2") at the kit's 75 5/8", on the
  same two 36" legs, glued to the glass-mat board already on those faces; `WP-B-BATH-SURR-CAP`
  (the TK-105 strip) is gone. Both neo-angles now use one product, `WP-A-STUBATH-SURR`'s pattern.
- **Cost** (`haus takeoff`, against HEAD). `FX-SHOWER-36-NEO-B-COMBO` bills the attic's full
  kit row (+$500-$720); `solid-surface-panel` drops 43 SF ordered (-$860-$1,376) and the trim
  strip 2 SF (-$300-$420). The panel top now takes a reveal bead (+5 LF) and paint a few SF
  more. Net -$637-$1,034; total with contingency and tax -$767-$1,249.

## Basement shower goes neo-angle: the door has room to open (2026-11-26)

- **Why.** Decision #152's `code.MN_4714_0408_shower_door` (UPC 408.5, 22" unobstructed)
  found the 2026-11-25 shower could not open: the Flex leaf (22 7/8", 23 7/8" with its handle)
  needs 87.8 degrees and stopped at 53.4 against `W-B-BT-N` (17 3/4" off the pan's north edge).
  The east edge was no better: the WC bowl is 6 1/4" away.
- **Taken.** `FX-B-BATH-SH` is `FX-SHOWER-36-NEO-B-COMBO` (the attic's DreamLine DL-6040C-01
  neo-angle, pivot door on the 16" cut), `rotation=deg(180)`: back and valve on `W-B-SA-N`, cut
  corner NE, glass on the north and east legs, door hinged at the north end. The leaf opens the
  full 90 degrees (needs 88.4 for its 22.63"); its sector clears the WC bowl by 0.8" and
  `D-B-BATH`'s swing. The pan's bounding box, centre drain and valve station did not move, so
  no drain, vent, supply, sleeve, backing, device or surround span changed (the surround's two
  wall legs are still 36"). `FX-SHOWER-36-COMBO` (the square pan) is retired.
- **Why the others lost** (free angle by `free_opening_angle`, 87.8 needed). Square 36x36 with
  the door on the north edge: 48 degrees, then the north wall, hinged either end. Square with an
  inline door on the east edge: 15.6 degrees against the WC, 21.3 with the WC at its 2.25" limit
  (UPC 402.5's 15" to the lav), and it would need the WC about 24" east: no room. A 36" bypass
  slider opens about half its width, 17-18" against 22". A 36 x 53 3/4" alcove receptor with the
  door in the east face's north part passes (90 degrees) but is a custom receptor, costs the room
  its west 18", and its leaf overlaps `D-B-BATH`'s swing. The neo-angle moves nothing.
- **UPC 408.6 (1,024 sq in., a 30" circle; no engine check, by hand).** Nominal 1,168 sq in.
  Finished interior inside 1/4" wall panels and 1 1/2" of curb and glass on the open sides:
  1,059 sq in., 31.2" circle. It fails past ~2 1/8" of open-side inset (1" gives 1,089, 2" gives
  1,029), so the ordered base's inside dimensions are the hold point.
- **Front zone, left.** `advisory.shower_door_swing` (the 24" recommended zone) holds the WC's
  NW corner by 1.9"; the 53.4-degree swing finding is gone. Clearing it takes the WC 2.8" east and
  UPC 402.5's 15" to the lav allows 2.25", so it needs an 18" lav and a moved WC, drain, vent and
  supplies: not taken for a recommendation. Count is unchanged (one advisory on this fixture).
- **Cost** (`haus takeoff`). The type row replaces the square pan's: +$1,060 low / +$910 high
  on `placeables`, +$6-$10 of floor field where the cut corner returns 0.9 SF; construction
  +$920-$1,066 and the total with contingency and tax +$1,080-$1,262. The row omits the kit's
  QWALL-2 walls because the room keeps its solid-surface surround.
- **Owner questions.** (1) The kit's QWALL-2 walls in place of the solid-surface surround:
  taken 2026-11-26 (above). (2) The pan's real inside dimensions (408.6 above).
- Pre-existing reds fixed with this: `test_canvas_placeables` (retired `FX-B-SAUNA-SH`, and the
  WC drag now carries `PR-B-BATH-WC-CW`), `test_drain_cleanouts` (12, `CO-B-BATH` left with the
  replan), and `test_bid_packages::test_framing_golden` (stale since the replan's framing).

## Basement stair: the railing tape goes, two landing cans come in (2026-11-25, owner)

`LR-B-STAIR-RAIL` lay level at 34" off the slab, which put it in the under-stair closet and
under the landings, so it lit nothing on the flights. Raking it (one run per flight, as
`LightRun.rise` allows) was offered and declined. The owner chose two recessed cans over the
half-landings, `ED-B-STAIR-LAND-CAN1`/`2`, on `CKT-LT-BSMT` and the existing 3-way. They sit in
ST-M2S's landing underside (+51.89" abs), in the bay between its joists at 399.1"/415.1".
`ED-B-STAIR-LT-PSU` is retired and mark E (24 V tape, DI-CHB-S2) is catalog-only.
`ED-M-STAIR-NIGHT-LT` stays the outage light. Engine: a ceiling mount over an open well now
hangs from the stair board above it, skipping the lid of the stair it serves, and
`ceiling_can_framing` grades it against that stair's framing (it was storey-default height
and UNKNOWN). `ED-G-LT3` now names `serves_stair="ST-G-SERVICE"`.

## Screen ends capped, sheet lengths stated, framing stops at boxes (2026-11-21, owner)

- **Screen.** TR-BW-SCREEN-TOP runs over both posts to their outer faces; TR-BW-SCREEN-END-S/-N
  `cap` the wall top beyond them (`notes/flashing_model.md`). The drip edge stands 3/8" off the
  corrugated so its hem clears. `integrity.drip_flashing_back_side` grades a cap straddling its
  wall's core by the exterior layer. 6.5 LF of `drip_flashing`.
- **Sheet lengths.** Garden framed cdx 4x10, the screen's ZIP 4x9, the tub-deck plies 4x8:
  `structural.sheathing_edge_support` grades all seven. D-B-SUNKEN's band-header nailer now takes
  head cripples (any band header does), which back the joint its 63" width forces over the head.
- **Duct straps.** A near-fitting strap passing through another duct is dropped where the next
  leg's hanger already holds the fitting (`resolve/duct_strap_clear.py`): DU-ERV-EA's strap at
  SUP-FEED's elbow and DU-B-ERV-R-GYM's on its tee. DU-ERV-RISER-EXH's two straps still rise
  through RISER-SUP, which is stacked over its whole leg: the riser can't move west (CDT008 is
  1.15" off it up the chase) and neither leg end is held. Open (plans/TODO.md).
- **Boxes.** `resolve/box_cuts.py` cuts liner furring and resilient channel round a flush box and
  notches a backing band (strips kept over and under it); box seating clears members to 1/64" and
  treats raked plates and tee blocks as obstacles. Box/framing clashes 32 -> 0. Moved:
  ED-S-NCLOSET-SW into the closet on W-S-BW4 (the hall bay was 2 1/4"), ED-A-POCKET-SW to 32"
  under the rake, ED-S-HALL-SW2 2" onto a king. Every other cut box stays cut (routine).

## The ERV moves to the sink; DU-ERV-EA drains back to it (2026-11-21, owner)

- **Why.** The case stood in D-B-CLOSET's swing (the leaf stopped at ~55 deg), its condensate
  line crossed the room, and DU-ERV-EA's riser foot ended on a capped tee emptied by hand.
  Owner, 2026-11-20: the ERV to the east wall by the sink, and EA's fall reversed into the sink.
- **Taken** (`notes/erv_static_budget.md` §10.31). EQ-B-ERV keeps rotation 90, case
  y 24'-0 5/8"..26'-1 3/8" south of the swing, door 13" off W-B-STR3B, bottom 40". That is the
  one rotation whose outdoor pair (north-south on the east half) lets both legs arrive from the
  north-west uncrossed: EA straight down the strip onto the north port, OA south on x=5'-10.8"
  then east onto the south one. MAN-SUP (20") sits over the supply port, so the supply trunk is
  a straight drop (its bent flex, 0.084", gone); MAN-EXH is south of OA's row. Both chase risers
  come down the west band and turn east south of the rows; SUP-FEED tees off RISER-SUP's bay
  corner. GYM/PLAY/BATH/SAUNA-EXH re-leave the plenums; REG-B-EXH1 moved 5" south; HW-SBATH
  climbs over the cluster into the y=26'-7 1/2" bay; HP3's condensate drops between GYM and PLAY;
  ED-B-ERV-RC moved onto W-B-STR3B.
- **EA reversed.** The riser foot is the high point at 82 1/2" AFF (was 74.6"), capped by the
  tee under MAN-SUP, the sump discharge and PR-B-KITCH-DRAIN, which now drops in one step at
  x=5'-6 1/2" so EA clears it. OA's drop moved 3/4" south for EA's foot leg. The tee is 8 1/8"
  north of the kit lead; PR-B-ERV-EA-DRAIN (trapped) runs down W-B-STR3B to the sink.
- **Static.** Extract via SUITEBATH governs at 0.567 in.; delivered 199.7 cfm (was 199.4)
  against 188.0. Legs' heat loss 1,991 Btu/h (was 1,701), effective recovery 55%.
- **Headroom.** OA and EA wraps 75.6-76.4" AFF over the room; risers 78"+.
- **Engine.** A trapeze rod no longer takes a wall's mid-height blocking within its 16" plan
  reach as its host (`resolve/equipment_hangers._floor_index`): the north-east rod picked
  W-B-STR3's tee block.
- **Rejected.** Rotation 180 (OA lands east of EA, so EA's leg crosses OA's row); rotation 270
  (a 10" jog between two 8" elbows); plenums west of OA's lane (no room beside HW-SBATH's riser);
  the plan's EA line north on x~6' (it runs through W-B-ESS-W and OA's drop); fallback L1.
- **Also.** The AM 100 / LVS 125 valve meshes now stand 1" / 0.9" proud at the disc (were 5/8" /
  0.55"); the 1 3/4" fit envelope is unchanged (`notes/air_distribution_products.md`).
- **Review.** D-B-CLOSET's 55-degree stop is gone: the case clears a 90-degree sweep by
  4 3/8" and every ERV line passes above the head. A drain tee on a grade break (no elbow)
  now stands on its vertex (`resolve/duct_drains._tap_point`); it had been set one take-off
  back, inside the lead's 90, and PR-B-ERV-EA-DRAIN now starts there.

## The garage loses its STHDs: corners dropped, panel ends on HTT4 + SSTB16 (2026-11-20, decision #141 amended)

- **Why.** The five garage STHDs graded UNKNOWN (a 2 9/16" jog no figure prints, yielding at
  ~90 lb) and shut the permit gate. Owner: drop the corner straps if code does not ask for them
  and they do not fit; otherwise MASA, anchor bolts or bolted hold-downs.
- **Corners, not required.** R602.10.7: NE/SE/NW have returns (end conditions 1/3/4) and were
  never a `hold_down_ref`. R602.3.5: item 1.1 misses (4:12 roof), item 1.2 holds: R802.11 gives
  178 lb a truss at 24" = 89 plf <= 100, so Table R602.3(1) fastening is the uplift path. The
  house rule now places a corner strap only where it rises plumb from a Figure 1 entry; the
  garage's 6" core has 2.69" of reach for a 5.25" spoon, so none. The house corners keep theirs.
- **Panel ends.** BWHD-SW (800 lb, end condition 2) and BWHD-S-DR (canopy chord, 275 lb) are an
  HTT4 on the end stud over a cast-in SSTB16, rod 1 5/16" off the stud face and 2" off the core's
  outer face: min(2,580, 3,465) = 2,580 lb, 0.310 and 0.107 (`notes/sthd_esr2920.md`).
- **Rejected.** MASA / sill bolts: plate anchorage, not an end-post hold-down, so no end
  condition 2. HDUE3 + SSTB16 (Simpson's own Table 2 pair): needs a 3" post, and SW's end is one
  stud (W-G-S owns the corner pack). DTT2Z: 1/2" rod, no published anchor row in a 6" stem.
  Simpson's written acceptance of the jog: the owner prefers no letters.
- **Graded by** `structural.anchor_rod_hold_down` (new blocking permit line); the #4 bars follow
  (`rebar_backout.md` addendum 2026-11-20b: 297 -> 294 pieces, -9.9 lb); prices `[hardware]`
  HTT4 / SSTB16 estimates, STHD14 7 -> 2.

## Cast-in STHDs graded against ESR-2920; garage straps bent one cycle (2026-11-20, decision #141)

- **Why.** In the 6" ICF core the garage spoons were drawn about 2.7" long against Figure 1's
  4 3/4"-5 1/4", and nothing graded an STHD's embedment, edge, end or bar.
- **Taken.** `structural.strap_hold_down_embedment` grades all 14 against ESR-2920 Table 1.
  It reads the stem, l_e, cold joint, clear span, location, the #4 bar, spacing and f'c
  (`notes/sthd_esr2920.md`). All 14 PASS.
  - Garage straps are cast at the core's inside face and bent 2 9/16" over the pour top to
    the stud face (§4.2), so Figure 1 holds exactly.
  - Five embedment lines were off the pour top: NE-E/N and ENTRY-E/W at +1", above the
    concrete; PORCH-W/E and BWHD-SW 3/4" high. All now sit on it.
  - House and porch leaves moved to the stud band's inside face. ENTRY-E/W became STHD14RJ,
    and derived corners are sized: STHD14 on a sill, STHD14RJ across the main floor band.
  - FT-B-S3 is `cast_with_wall`, so the curb straps' 14" crosses no cold joint.
  - Each strap derives its #4 bar 4" below the top. The S-DR bar is 56", not 40".
- **Open.** ICF is not addressed by ESR-2920; the 6" core is read as the stem. The jog is
  read off §4.2's "one full cycle"; confirm with Simpson if a reviewer reads that clause as
  placement-only.
- **Review, same day: the garage jog is UNKNOWN, not PASS.** ESR-2920 Figure 1 and C-C-2026
  p. 68 show every strap rising plumb from where it is cast; where the framing stands inside
  the wall (brick ledge) Simpson casts the strap plumb under it with the spoon straightened,
  in an 8" wall. §4.2's cycle is "to horizontal and back to vertical" (Simpson SE blog,
  2016-03) to clear wall placement, and the framing-connector guidance caps an over-sheathing
  jog at 5/8". Mechanically a 12 ga, 2 5/8" leaf has M_p ~ 0.23 k-in, so a 2 9/16" jog yields
  at ~90 lb and straightens before it holds: the tested 0.118" deflection does not apply.
  Five garage straps grade UNKNOWN and the permit gate is SHUT on that one line. The
  standard strap's "3 1/2" clear span" was also arithmetic, not print: it is now read only
  over Figure 1's one sill (every standard strap here crosses 1 1/2"). Options for the owner
  are in `notes/sthd_esr2920.md`, "Open: the garage jog".

## Ceiling boxes over every ceiling fixture and alarm head that mounts to one (2026-11-20, decision #140)

- **Why.** Only wall devices took a derived box, so ceiling fixtures and the hardwired Kidde
  heads were never drawn, billed or fill-graded (TODO; `notes/basement_surface_wiring.md`).
- **Taken.** 42 boxes: an Appleton FFS561LDNBH 4" octagon on a bar hanger (lights, heads, the
  chandelier on the roof lining), the RACO 929 fan brace for the gym and bedroom fans, an
  Arlington FBR415F vapor box for the plant fan and Airfoil rounds for its grow bars, a
  B122A for the garage door-opener receptacle. Nora cans, the Juno wafers and the PSU-fed
  laundry track take none. 18 boxes landed on a joist, rafter, soffit rung or duct; each
  fixture moved 1/2"-4" into the clear bay (AL-S-BED3 9" east, off DU-S-HP-RET);
  the bedroom fan sits 2 1/4" south of its old centre. No pancake was needed.
- **Open.** The living room's pendant and AL-M-HALL take a box through resilient channel
  (`electrical.ceiling_box_decoupling`).
- **Closed (owner, same day).** AL-B-COMBO, the basement's one general smoke/CO head, left the
  theater's RC ceiling (it takes no boxes) for the RM-B-STAIR hall ceiling 10" south of
  ST-B2M's foot, (15'-11 1/2", 25'-2"), mid-bay in FS-M-STAIR on its Appleton box; still on
  CKT-LT-BACKUP. The fallback, the theater wall within 12" of the ceiling, was not needed.
  The garden flood mounts on its own knuckle plate: the type says `remote_box`, and its
  junction box derives on the nearest joist beside it (Bell 5361-0 round under a 5374-0
  blank cover, `[electrical_boxes]`), fed to the flood by a liquidtight whip.
- **Closed (owner, same day): the porch fan.** It hung under FS-SG-BALCONY's bare joists
  with no lined face, so no box (UNKNOWN in `box_fill` and `ceiling_box_support`). A fixture
  with no lining over it now takes a `surface` box under the member covering its point. The
  fan moved 3/4" north onto joist 005's centreline and 1 1/2" down, and hangs from a Bell
  PRCF57550BZ weatherproof fan box (NEMA 3R, 16 in3, fan 70 lb against its 20 lb). Both
  checks PASS. Bar hangers do not fit 12" o.c.; the FB415 saddle needs drywall; a pancake
  is too small for through-fed 12/2 (`notes/porch_fan_box.md`).

## DU-M-ERV-R-LIVING moves 3 1/8" south so a squash block stands under W-S-C2B's jack (2026-11-19, owner)

- **Why.** W-S-C2B is BEARING and its header-0 carries RF-HOUSE and FS-ATTIC; the jack at
  y=152 1/8" stood over the 5" pass-through the 4" duct (y=152") used in FS-S-WEST's and
  FS-S-EAST's bearing boxes, on a flat 2x6 rail. A point load needs a cheek or squash block
  (IRC R502.1.2 I-joist maker's rules, R301.1 load path); `structural.bearing_block_seat` now FAILs it.
- **Taken.** The branch runs at y=148 7/8" (12'-4 7/8"), tee on BED's lane and `REG-M-SUP1`
  following. The box's own cheek then lands at 152 1/8", centred under the jack, on both
  decks; the duct clears it by 1/2". 20.7 ft of duct, turns and the drop unchanged.
- **Rejected.** Moving the opening: W-S-C2B has under 1" of wall past its kings.

## The garage stem board runs down to the falling slab (2026-11-19, owner)

- **Why.** `SL-G-FLOOR` falls 1/8"/ft to the door (decision #138), rising up to 2.9" at the
  south stems, while `GARAGE_ICF_6`'s 5/8" `gwb-stem` stopped flat at the low-edge top: the pour
  cut up into the board (`slab|wall` overlap 0.0007 -> 0.0039 m^3).
- **Taken.** The ICF runs full depth, so the slab is poured against the foam; the board goes up
  after the pour and runs down to the slab top, as the R316.4 thermal barrier. Its foot is the
  higher of its band floor and the pour's plane (`ResolvedLayer.bottom_plane`,
  `resolve/layer_seat.py`), drawn by every emitter and billed as the trapezoid: `gwb-stem`
  132.8 -> 121.9 SF over the eight stem walls. Slab edge, gap and slope unchanged.

## BBD75 band drops to +10'-5 1/2"; the balcony's rear edge is the band trim (2026-11-19, owner)

- **Why.** The rear edge was two pieces: a deck-side base flashing and a house-side
  counterflashing screwed over the battens. Pan water ran down behind the counter into the
  gap anyway, and its screws found a girt only by luck.
- **Taken.** `BBD_BAND_JOINT` (`plan/assemblies/board_batten.py`) moves house-wide from 228" to
  125.5", so the north and south bands stay one line. Over the balcony the 55536XX section is
  braked longer (`TR-SG-BAND-W/E`, uids kept from the counter runs): 2" back leg captured under
  the upper panel on the derived band girt, 5 deg shelf out 1" past the capped deck edge, the stock
  2 1/2" face leg as its drip (laps the lower panel 1 3/4", ~1.8" over the plank; a 1 1/2" drip
  lapped it only 3/4", under the band's 1 1/2" rule, review 2026-11-19). The stock trim yields
  to an authored wall flashing at a joint and laps 2" under its ends
  (`resolve/cladding_trim/bands.trim_spans`); the outlet strip and girt run on. The base runs
  (uids `NXN52KSTF7`/`8V0TSMCBW5`) are retired. Still breaks at D-S-BALCONY's casing.
- **The window.** Drip clearance and the 20' panel limit both want the joint at or above ~123.5";
  the band girt (joint -2" to +1.5") must not displace the 120" storey course, so it starts
  exactly on that course's top at 125.5". The panels read 11'-4 15/16" below and 19'-9 3/4"
  above (the gable), against 19'-11 7/16" below before.
- **Not taken.** Keeping the joint at 19'-0" with an extended counter: still two pieces, still
  screwed over battens.

## PR-M-COND-HP3 leaves W-M-STRW (2026-11-18)

- **Why.** The run bored W-M-STRW's studs at ~36" for 67", and that wall's mudroom face is
  open coat bays below 7'-0". The doorbell raceway stays (owner: fine).
- **Route.** Out the head's east end at 37" (inside the body; the head's `pan_drain_ref`
  names the run), through the mounting plate's 2x8 backing into W-M-N2's cavity, east, then
  south down W-M-C5B/C5 at ~26"..22" (4" under PR-M-CW-COLDSTORE-STUB's 30" leg). In C5's
  south bay it drops mid-plate at y=26'-0.9" into FS-M-NE's bearing box, runs east out of it,
  south in the truss bay over CD-B-PLAY-SPARE, west back across the box at y=25'-2 3/4",
  south to y=25'-0" and west along the FS-M-STAIR/MECH bay (1" under PR-B-BATH-WC-CW;
  W-B-BA-N's nailers bored), clear of PR-B-HW-SBATH's y=25'-3" leg. It drops at x=8'-2 1/2"
  and keeps the old tail to the sink. 40 LF against ~25; flattest leg 0.27"/ft (3/4" PVC).
  - **The box under W-M-C5's end stud keeps a cheek.** That stud carries BM-M-HALL's north
    bearing. A leg lying along the box (the first cut, 2026-11-18) opens the whole bay and
    strips both cheeks, leaving the stud on a flat rail between trusses, and no check sees
    it. The riser's hole instead ends the top rail on a cheek right under the stud.
- **Rejected:** west through W-M-N3 (D-M-ENTRY fills it); down W-M-N2 (concrete under the
  trimmer) or W-B-STR (RM-B-ESS's rated walls and lid); the kitchen sink (arrives above its
  base); out with the lineset to grade (no receptor that sees water).
- `haus route` cannot propose it (an air-gap terminal has no root), so it is hand-authored
  and graded by `haus trial`/`haus check`.

## East facade rebalance (2026-11-16, owner)

- **Why.** The upper row ended in a 14x24 slit (WIN-S-BED3 at 34'-0"). The lower row's 63"
  picture (WIN-M-DINING-E) missed BED1/BED2's jambs by 10 3/4", and the right half read weak.
- **Upper row.** WIN-S-BED3 is a WT-2748 at 32'-0" on the row's 3'-0" sill and 7'-0" head.
  The row is an exact mirror on a 9'-4" beat: 4'-0"/13'-4"/22'-8"/32'-0".
  - WIN-S-BED3-N is deleted (uid A4BAA399PA retired). The north upper storey is the pure
    12'/24' mirror. BED3 keeps WIN-S-HALL-N, ~18 sf of glass against ~10.3 sf required.
  - Both upper NE lines run sheathed into the corner (W-S-E4 34 1/4" return, W-S-N1 from 0),
    so the second-floor DTT2Z pair (CN-S-BWHD-NE-E/-N) and its DF-L corner posts are gone.
    The main floor's STHD14RJs stay: the kitchen windows are unchanged.
  - Accepted: BED3's 40" headboard sits ~5" over the sill, the glass over the south half.
- **Lower row.** WIN-M-DINING-E is a mulled triad, WT-8448-FIX: three equal 27 1/2" lites
  in an 84 1/2" RO (173 3/4"..258 1/4"), still centred on 18'-0". Its outer jambs land on
  BED1's north and BED2's south jambs.
  - New engine fields: `WindowType.lites` / `mullion_face_width` (the mullion face is
    PROVISIONAL, two Drutex frame faces, pending the supplier).
  - Header: 2-ply 11 7/8" LVL off Boise's 7'-2" row (11 1/4", bolded: double jacks,
    `header_jacks=2`); notes/dining_window_header.md.
  - Bracing: BWL-W-A-E1 drops 19'-3" -> 14'-9" against 12.56 ft. The 32" pier south of the
    triad is under the 32.2" interpolated minimum and is no longer a panel.
  - RC15 + RC18 are one 2-gang bank at 165", RC16 moves to 267"; Ex 2 still carries the slab.
- **Kitchen left alone.** WIN-M-KIT-E stays 14x24: FURN-M-KIT-WN1 at 73 1/2" blocks its head.
- **Rejected:**
  - Stretching the slits.
  - A pantry swap.
  - A 56" mulled pair at the dining table.
  - Moving BED1/BED2 to 16'/20'.

### Dining window: standing alternatives

Both keep the tag `WIN-M-DINING-E`, its uid and its `window_framing_module` suppression.

- **Two separately framed 27 1/2x48 at 16'-0" / 20'-0"** (stud lines 192"/240"; ROs
  178 1/4"..205 3/4" and 226 1/4"..253 3/4"; a 20 1/2" pier). Add a second tag for the
  north unit.
  - For: standard bearing-cap ROs and headers, so the framing suppression and the LVL read
    both retire. Same unit and blinds as LIV-E1/E2.
  - Fully compliant 210.52 outlets at about 170" / 216" (the pier) / 262"; the Ex 2 note goes.
  - Bracing 18'-2"; glass 18.3 sf.
  - Against: a 4 1/2" jamb miss against BED1/BED2's inner jambs.
- **The single 63"x48 picture** (`WT-6348-FIX`, still priced). Revert to these values:
  - `type_ref="WT-6348-FIX"`, `position=from_node("N-M-SE", ft(15, 4.5))` (RO 184 1/2"..247 1/2").
  - `header_spec='2-ply 9.5" LVL'`, no `header_jacks`, `published_span` on Boise's 5'-8"
    row (8 5/8", not bolded), `span=ft(5, 8)`; git history of notes/dining_window_header.md.
  - RC15 at 179", RC18 at 166", RC16 at 258 1/8" (single-gang).
  - BWP-M-E1-0142 (uid CHBX85XNZF) start 141.75 width 42.75; BWP-M-E1-0248 start 247.5
    width 153.5 (now BWP-M-E1-0258).
  - Blind FT-CELLULAR-BLIND-6348 at 63" wide.

## Handrail fittings named; RL-A-FLIGHT-GUARD's newel moves east (2026-11-15, owner)

- **Newel.** RL-A-FLIGHT-GUARD now starts at x=27'-1 1/2", not 25'-5 1/8". The old newel ran
  through FO-A-STAIR's trimmer pack to 3/4" over the deck, and its foot lapped RL-A-STAIR's
  BASE2. It is now one 51 5/8" bay.
  - What binds is CEIL-RM-S-STUDY2's gypsum at 227 1/2", which sits 5/8" under the pack. The
    post top falls 3/4" per inch, so x >= 325.46" puts it 1/2" under the board.
  - RL-A-FLIGHT-SKIRT runs east to the newel's face and is cut level 1/8" under the gypsum
    (new `Railing.panel_top_elevation`). R312.1.1 credits all three rails.
  - RL-A-STAIR's BACKING1..3 already block the surface bases, which closes TODO's blocking ask.
- **Fittings.** New `RailingType.wall_mount` (`WallMountSpec`) names the bracket, return, plate
  and splice on the solids and S-602. Set a published projection and an arm outside it WARNs
  `geometry.railing_bracket_reach`.
  - EZ rails: EZA200 / EZA575 / EZA400 / EZA650. The EZA400's 2 1/4" flange puts RL-A-HANDRAIL's
    lower plate 7/8" off WIN-S-STUDY3's RO; it was 5/8" at 70 mm.
  - Titanium rail: Stair Warehouse's 316 line for 1.66" tube. The 42.4-on-42.0 fit is per spigot
    (note §2, which had the 2.6-wall spigot loose; it is tight).
  - Neither seller publishes a projection, so nothing is graded yet.
- **Rejected:**
  - Keeping the newel and notching the pack.
  - A custom machined splice bar.
  - Chasing load ratings: retail brackets are accepted at the maker's spacing (owner rule).

## The rotation's residue closed: trapeze, lid, EA fall, HP-FEED skew, GV0772 (2026-11-12, owner)

- EA falls 1/8"/ft to its riser foot onto a capped drain tee (owner chose slope + piped tap; no
  gravity route reaches a receptor past the dry-fire lane, the panel spaces and RM-B-ESS, so the
  pipe is pending: radon sump, pump or pail). §10.9's off-pattern objection was wrong at ~1 deg.
- EQ-B-ERV hangs on a strut trapeze (owner): four 3/8" rods bridged to two TJI flanges each.
  Struts overhang 1 1/2", not 2": more enters CZ-B-DRYFIRE.
- FO-M-ERV-OA is lidded on ledgers, so the mech closet's LVP runs over the chase.
- HP-FEED's 3.4" jog became a 30 degree skew off a lower riser head. Rejected: re-packing the deck
  lanes (the fallback, not needed).
- GV0772 read as 7" (M&M stand-in): both outdoor kit leads now bend (+0.056", 200.1 -> 198.9
  cfm). Rejected: lifting the rows 3.5"/6.2" to keep straight leads, for 1.2 cfm.
- Engine: decisions #130-132 (`FloorOpening.lid`, `Equipment.hangers`, `DuctRun.drains`).

## The ERV turns 90 degrees and all four ports land exact (2026-11-11, owner)

- The hold is over. EQ-B-ERV hangs at 90 (door east), 13" south, case 40.4". EA comes off the east
  half north of OA, which is the order the risers need: OA turns north at x=3'-4", and EA comes
  in from the east along y=34'-10 1/2". So the outdoor legs never cross. SUP and RET duck under
  the rows on bent kit flex. MAN-EXH moved 14 1/2" south to take the return.
- Rejected, with what binds each (note §10.22):
  - 0: EA same y as OA, so it crosses OA or the SUP stem.
  - 180: the door faces W-B-ESS-S.
  - 270: OA north of EA, the §10.18 crossing at the vent and the 92.7" conduits.
  - 90 with straight leads everywhere (the morning plan): the supply stem rises into MAN-SUP
    right in EA's row.
  - West of the lane: NEC 110.26 working spaces.
  - RS side ports: a 90 on every port and the same handedness.
  - RT over the lane: the case meets the 92.7" layer.
  - The south room: about 10 ft more on each outdoor leg.
- The price is the return's bend: 200.0 cfm against 203.0. The owner carries the code FAIL red
  until the attic bedroom drops. The wraps went to 1" (+670 Btu/h, recovery 60% -> 56%).
- Engine: `run_bend` honours `adjustable_elbows`; `run_interference` pardons two kit leads
  touching inside their own lengths off one machine (Broan's 9 3/4" port spacing).

## The joists bear on a beveled ridge plate; ForteWEB is gone (2026-11-10, owner)

- `RF-HOUSE`'s joists hung on 38 LSSRs off a 16" LVL. TJ-4000 July 2025 p.13 wants a support beam or
  wall at the high end; the old note read "ridge beam" where the guide says ridge **board**.
- Now TJ R14W: `RB-HOUSE` is a shop-milled LSL double-bevel plate over the continuous wall. Gravity
  goes through wood, ~1,000 hanger nails drop, and foam runs past the ridge.
- Span, ridge bearing and uplift are all table reads. H8 at both ends (NW-D217 bars the H2.5A above
  3:12), LSTA18 for thrust, closures, plate screws. Unbalanced lateral stays ungraded.
- The eave plate doubled for the H8's row: the whole plane rose 1-1/2", the attic line returned to
  `1 1/2" + x/2`, and `DU-S-ERV-HP-FEED` moved back to x=12" to clear a new stud.
- Swap-back to hangers is a data edit (`notes/ridge_beam_detail.md`).

## Grounding and bonding modelled; the Ufer the old comment claimed did not exist (2026-11-10, owner)

- No footing carried a bar, and the wall steel sits behind XPS, so the comment's "Ufer" was not
  an electrode. Now one #4 HDG bar runs in FT-B-W1 spliced into FT-B-W2: 35'-0" qualifying.
  W1 alone is 17'-6". Two rods 14'-4" apart sit outside the west wall.
- The GECs land at the meter-main (`ED-M-METER`, the service disconnect), not `ED-B-PANEL`.
- The garage gets its own rod pair (250.32: seven crossing circuits). The court has none filed in
  its building.
- Lightning is design hooks only:
  - a counterpoise SW to NE;
  - an aluminium PV down-lead;
  - SPDs at the service, the PV box, the inverter and the garage;
  - power and data entering together with an IBT.
- Rejected, with numbers in `notes/grounding_bonding.md` §6-§7:
  - grounds tied through resistors, diodes or capacitors;
  - the skin as a Faraday cage.

## ST-B2M widened to W-B-CN's framed face; the stair furring is gone (2026-11-09, owner)

- `W-B-CN` went from a pour to 2x6 framing on 2026-11-01, and its stair face was furred 3 1/4"
  (2x3 + 3/4" ply) to hold the pour's x=17'-6". Now it is 1/2" gypsum on the studs, x=17'-8 3/4",
  the plane `W-M-C5` already holds. **Lanes 41 1/8" -> 42 1/2"**, the partition line 13'-10 5/8"
  -> 14'-0" (1/16" off `W-M-WELL`, was 1 5/16"), `W-B-BA-E`/`W-B-HALL-W` with it.
- **`P-M-STRLAND-SE` retired.** Its strip of floor is gone. A landing rim's ledger now runs through
  abutting segments of one wall face (`resolve/stairs/bearing.py`), so `W-M-C5`/`-C5B` carry it.
- `RL-M-HANDRAIL-E` loses screw-anywhere plywood: three 2x8 blocks (`BK-B-CN-HANDRAIL-*`). No stud
  falls inside its mid bracket's window (R301.5, 39.4" product span).
- Bill: -88 LF 2x3, -114 SF cabinet ply, +114 SF abrasion-resistant gypsum.

## Garage infrared heater and bracket blocking (2026-11-06)

- Owner selected the **$110 Dr Infrared Heater DR-238** (Home Depot 303985873).
  Replace the generic 14x9x15in box with its black carbon radiant bar: 1500 W / 120 V,
  34.6x7.69x3.33in body, reflector, guard and 45-degree brackets in a 34.6x14x8in
  installed envelope. The garage remains unconditioned; local output is 5,118 Btu/h.
- Bottom rises from 72 to 96in AFF; 18in remains to the ceiling, clearing the current
  manual's 94.5in floor and 15.8in ceiling limits. One 22.5in SPF 2x6 block at
  97.25..102.75in AFF backs all four mounting holes (10.8in inner gap, 1.1in pairs).
  Equipment now uses the discrete fixing support check; removing this block fails
  all four fixings. Final drilling follows the supplied bracket template.
- Retain the factory cord and plug. Add `ED-G-HEATER-RC` beside the bar on dedicated
  20 A `CKT-GAR-HEAT`, now GFCI protected. Equipment material is $110, mounting labour
  $40–100; outlet and branch circuit bill separately. Basis and layout are documented
  in `notes/garage_infrared_heater.md`.

## Wall sheathing: 15/32" 4/5-ply CDX, not Structural I or OSB (2026-11-04)

- **Owner.** Every house exterior wall (`EXT_2X6`, `EXT_2X6_SWINBURNE`, `PLANT_EXT_2X6_HUMID`,
  the garden framed wall) is `cdx-plywood` at 1/2" nominal, 4x10. Structural I bought nothing:
  CS-WSP credits any rated panel and the TimberLOK's withdrawal is in the stud.
- **Not OSB or AdvanTech.** The sheet must be < 16% MC before the ccSPF and then dries only
  inward; plywood dries faster, recovers from edge swell and opens up in permeance when wet.
  Taped seams would add nothing under a bonded foam air barrier.
- The library `cdx-plywood` name dropped its "5/8"" (the roof deck was already 19/32") and
  now reads "4- or 5-ply, Exposure 1". New price row `cdx-plywood:0.5`, a budget estimate.

## Court brick veneer simplified: bedded beam, W2.8 ties, 1/2" joints, foam-bed sunken-garden tread (2026-11-04)

- **Beam bedded, not spanning (owner).** `W-SG-BRKBM` is cast on stone (`FB-SG-BRKBM`) and
  moved 4" north, its 2" board flush on FT-B-S1..S4's -4" face. A bedded wall is a veneer
  footing: `veneer_beam/W-SG-BRKBM` retired (the ±1/4" torsion tolerance with it), §6j's cage
  kept as nominal. FT-SG-W1/E1 run 0.685" north so TB-SG-W1/E1 (now 2") share the plane.
- **Ties: IRC 2024 W2.8, an R104.11 alternate.** The backup's 2" EPS came off; the brick's
  back is -6.0", 1.94" off the XPS and **6 1/2" off the studs** (W2.8 reaches 6 5/8"; the
  adopted 2018 table stops at 4 1/2"). New check `structural.veneer_cavity_width` grades it
  by edition; `veneer_anchor/W-B-BRICK` is re-keyed to "past the adopted table" and reads as
  the AHJ request, retiring on a 2021/2024 profile. Rejected: a sealed TMS 402 design, 3"
  foam, 5/8" plywood.
- **Joints:** both ends 1/2" Class 50 neutral-cure silicone over 5/8" rod, d/c 0.365 (0.731
  one-sided). The 4" Emseal ($1,000-1,900) is gone; `movement_joint` ~$180-370.
- **Sunken-garden door:** one Trex Tide Pool tread on a 40 psi XPS bed, PVC water sheet, Trex fascia box
  sides to the brick; AridDek, cross bearers, the concrete cantilever and
  `AO-B-SUNKEN-CURB-APPROACH` deleted. Bearing 10.40 / 13.33 psi = 0.78. The engine sets the
  tread at the sill nose (6.6" above the court), ~1/2" under the beam top, not the sketch's
  7 1/4" (which would dam the sill): the drain slot's outlet is open.
- **Engine fixes found on the way:** `integrity.doorway_assembly` tests sections against
  every nearby solid; two thermal-break defects the flush board exposed (a flush board read as
  unfaced; the court beam booked as house dead load) — free body §11o.
- Notes: `sunken_garden_veneer_beam.md` §6k, `french_door_catalog_installation.md` §6.

## Kitchen waste: B18 pull-out, garage carts (2026-11-03)

- **Flow.** Compost: a stainless counter caddy by the sink, emptied to the on-site pile (not
  modelled). Trash + recycling: `FURN-M-KIT-E2`, the B18 east of the sink, is now
  `SEKT-B18-WASTE`: one AXSTAD 18x30 on a Rev-A-Shelf 5149-18DM-217 (double 35 qt,
  bottom-mount, soft-close, door-mount; min opening 14 1/2 W x 22 D vs 16 1/2 inside). The
  peninsula keeps the cutlery drawers. The engine gained a `waste` SEKTION front
  (`pullout`: one door, one pull, no hinges, no shelf).
- **IKEA rejected.** IKEA US sells its MAXIMERA + HÅLLBAR waste drawer only as the 24"/30"
  sink-combo base; its 18" option is a 10 3/8" frame of 3 gal bins behind a hinged door.
- **Garage.** Two Saint Paul 64 gal carts (`FURN-G-CART-64`, 22 x 26.5 x 44, city chart),
  trash and recycling, in the NE corner, backs on `W-G-E`, east of the overhead door's
  jamb. Hauler-supplied: a $0 row in `prices.toml`.

## Court stems `#5 @ 10"`; layer boards bear only on house concrete (2026-11-02)

- **Stems.** `_RET_STEM_STEEL`'s verticals `#5 @ 7"` → `#5 @ 10"` on W2/E2/S (owner). §6 of the
  free body had kept 7" on margin alone; d/c 0.616 → **0.866**, which now governs
  `retaining_wall/*` by 0.001 over the base restraint (0.865). Hook, §11.6.1/§11.6.2 and the 18"
  spacing cap all clear (free body §6c). −25 pieces, −265.9 lb HDG #5, **−$346–572**.
- **Two-way plate: recorded, not adopted.** A PyNite MITC4 screen of the U (W1's braced top in)
  reads base moments 0.50–0.51× the cantilever, enough for `#5 @ 18"` (a further ~295 lb,
  $380–640). No engine calc, needs a PE, corner horizontals borderline (0.148 vs 0.15 in²/ft)
  on a rotating footing (`plans/TODO.md`).
- **Thermal-break layer boards** (`engineering/thermal_break_geometry.py`, free body §11n) are
  clipped station by station to the house concrete they face; today's record is unchanged.
  It is the guard a raised `W-SG-BRKBM` needs: without it the board reads the whole wall and
  the thrust goes ~6×. With it the raised board reads 26.2", not the 18.0" first assumed,
  because its ends stand before `W-B-S1`/`S4`'s full pours.
- **The concrete north wall (brick → poured, monolithic with W1/E1) is weighed, not decided.**
  Brick + joints out $2.8–4.7k; concrete, cage, wash and two openings in $2.7–5.8k (estimate);
  the fireplace losing its shared mason call-out adds $1.3–2.0k. Roughly a wash: a choice of
  look and durability, not cost. The stem and board changes above are independent of it.

## Lower screen centre timber — coordination revision (2026-11-02; acceptance BLOCKED)

Three KDAT SP No.2 2x6 plies replace MDO nailer -3: 4.5 x 5.5 inches, x73.625–78.125,
station 40.625, +0.56–45. Four MDO runs now stop 1/8 inch beside the exposed timber;
two new 2x4 edge nailers support the cuts. Upper post, plates/cap, west shear and braces
retain their geometry and engineering roles. This adds no roof support or shear chord.

The shared finish schedule drives supports, cuts, reserve weight and the local report.
Six 2x4 cuts buy three 8-foot sticks; three 2x6 cuts buy two. Support mass 25.2866 →
54.1855 lb; MDO net area 21.2598 → 19.4824 sf. Budget includes the added timber,
candidate hardware and finish once. Normal wall weight propagates through SCSILL,
its hangers, columns and foundations; concentrated local effects are reported separately.

**Not released:** the unshared single-ply bending and conservative single-screw transfer
screens exceed capacity. Bent A35Z stud-to-plate direction/fit is unresolved; its rating
cannot be borrowed from upper-band F1. Tabs conflict with adjacent nailer envelopes and
the east ply overhangs the plate. No plywood/plate cuts are authorized by this detail.
Local plate/sill/hanger verification and the final installed-end-hardware door sweep
remain open. The report writes evidence and exits nonzero; normal canopy passes do not
close these blockers. See `notes/entry_screen_mdo.md` and its calculation JSON.

## FS-M-NE at 16" o.c., a doubled truss and strongbacks (2026-11-02, decision #112)

- **Why.** The 12" o.c. / 60 psf order had no published row and was a stiffness answer to a
  strength spec. The owner's goal is a floor with no bounce. TRIFORCE OJ418S publishes 16" o.c.,
  40/25 psf, L/480 to 18'-0" (p. 5), so the field is a prescriptive read; L/720 live goes on the order
  (hand estimate ~L/875 under 40 psf, from the p. 6 row).
- **Bounce levers.** Doubled trusses on the 332 line (sister at 328.5", box centre) and the 316 line
  (sister at 319.5", back legs; added the same day) under the peninsula boxes, and
  two 2x6 strongbacks on the bottom chords (x 317.75", 330.25"), cut in four bays where lanes cross
  (180, 196, 292, 414). Lines 408/420/432 kept at 12" so W-B-N1's blocking, the N1 ties and the
  kitchen drain keep their bays. Lanes `PR-B-CW-TRUNK` (186 -> 180) and `CD-B-KITCHEN` (282 -> 276) moved
  off the new chords.
- **Rejected.** 2x8 basement walls at x=18' (studs ~0.55, DF-L plates ~0.66 at 40 psf; margin nobody
  needs); running trusses south of y=13' (costs the fireplace piers' pockets).
- **316 doubled too.** The cantilever couple put ~616 lb on 316 by hand (1.5x the row unshared). Doubled,
  it is 1.10x unshared / 1.02x shared: closer, not clear. Each pack end takes an A35Z on both outer
  faces (nothing fits between plies); `FS-M-WEST`'s bath ply on W-B-W1 too, 59 in all.
- **Open.** The peninsula's point loads (confirm the doubled 316/332 pairs) and the L/720
  request go to the truss supplier; `FS-S-WEST` could take the same row and a strongback.

## Walls stand on the subfloor; the cap comes down to meet it (2026-11-01, C3-E3)

- **The stack closes.** Storey datums stay the top of joists. Every framed main, second and
  attic wall now stands on the 3/4" sheet over them (`resolve/plate_seat.py`, decision #110),
  and a bearing wall's double top plate meets the joist soffit: 3/4 + 1 1/2 + 102 7/8 + 3 =
  108 1/8". Partitions keep their 3/4" SDPW gap and come to 102 1/8" studs. Was 103 1/2" and
  102 7/8", with every plate buried 3/4" in the plywood (15/16" in the cap) and a 1/8" gap
  under the joists. A-301 and S-101 print the precut. Attic walls lose 3/4" of stud; the
  `RAFTER_PLATE` at 240 3/4" already stood on the subfloor and holds.
- **One plate height on the main floor.** `SL-M-DECK`'s cover goes 4 3/8" -> 4 3/16" so the
  cap tops at +3/4" with the plywood (decision #111, amending #61): the C-line walls straddle
  the edge level, `W-M-E1`/`-N1`/`-N1B` take a 3/4" ply strip on the LSL rim, and the 31.5 lf
  L is a low 5 mm reducer, not a flush T. Still inside BuildDeck's 4" row; the 180° rib hooks
  still fit.
- **What stays put.** Windows, backing bands, girt courses (still registered to the sills'
  datum) and every interior door head. An interior door's RO now starts at the subfloor;
  exterior doors keep their coordinated sills (open, `plans/TODO.md`).

## Max Light tilt-turns at the operable 14x24s; true frame faces (2026-10-31)

- **What.** `WIN-M-BATH1-W` opens (`WT-1424-TT-T`), a second ventilation path beside the
  ERV's 20 cfm; R303.3 still passes on the ERV, R308.4.5 tempering stays, the 42" sill keeps
  R312.2 clear. The kitchen pair goes Drutex tilt-only → `WT-1424-TT`. All three are
  Aliplast Max Light Modern (NFRC STO-M-20 / PLX-K-17, U 0.20 / SHGC 0.40 / VT 0.58).
  `WT-1424` and `PROD-DRUTEX-ALUCOVER-TILT` retire; Bedroom 3's two 14s stay fixed.
- **Why Max Light.** At the 12.71" frame a Drutex operable lite (125 mm a side) leaves
  ~0.40 sf of glass; Max Light's 70 mm leaves ~0.86 sf, about Drutex fixed (0.80). Aluprof
  MB-Slimline / MB-79N CSF have no NFRC row; Drutex's own slim lines buy no glass. The
  2026-10-21 "Aluprof/Aliplast considered" gate was NFRC, which fabricators do hold.
- **Engine.** `WindowType.frame_face_width` / `sash_face_width` draw the frame and an inset
  sash ring; unset is the old 75 mm frame, so other houses do not move. Drutex 75/50 mm
  (Phius W-102033), Max Light 35/35. Andersen 400 publishes only frame + sash (unit − 4.40")
  and stays on the schematic frame pending the owner.
- **Cost.** HP2 +17.9 Btu/h (14,292), peak glass +80.9, AED +23.2 (oracle notes amended).
  The egress casements stay Andersen; Max Light is quoted as an alternate with a written net
  clear opening (procurement §2.6 item 12). **Reversed 2026-11-13**: the escape units are Max
  Light (entry below).

## Owner decisions: camera shed, garage receptacles, 1" data trunk (2026-10-30)

- **Cameras shed on battery.** HA turns off the doorbell's and both cameras' PoE ports when the
  house is on battery (`notes/smart_home.md` rule 6). It is structure, not a lower duty:
  `Circuit.backup_shed_poe` names the three devices, and `backup_calc` takes their E-603 draw
  over the switch supply's 88% (36.95 / 0.88 = 42.0 W) off `CKT-HA`'s 132 W. The always-on
  tier goes 369.4 -> 327.4 W, autonomy 34.8 -> 39.3 h, and the 48 h cycle goes -1.89 ->
  **+0.12 kWh**: it rides again, thinly (a 2.98 kWh/kW strong day is break-even).
  Hand-worked in `notes/backup_power.md`.
- **Garage receptacles (NEC 210.52(G)(1)).** The 6-20 "smaller EV charger" is the west bay's
  general-use point, `ED-G-RC-240`: a 5-20R + 6-20R on `CKT-GAR-240` (was `CKT-EV-620`),
  2-pole common-trip GFCI with a neutral, no AFCI. The east bay had no counting outlet, so
  `ED-G-RC-E` (20 A duplex, 48", `CKT-RC-GARAGE`) is added. New
  `code.NEC_210_52_G_garage_receptacles` derives bays from overhead-door width (16' -> 2).
  The 14-50R's GFCI stays open (`plans/TODO.md`). Reasons: `notes/workshop_receptacles.md`.
- **1" data trunk.** `CD-M-DATA-KITCH` is split at its RM-M-MECH pull box. The new 1" EMT
  `CD-M-DATA-KITCH-TRUNK` (riser to box) carries the three standard Cat 6A: 25% fill at 0.30"
  OD, 33% at 0.35". The 3/4" `CD-M-DATA-KITCH` continues with two (27% / 36%). The
  slim-cable requirement is dropped. The 1.16" body needed `DU-M-ERV-R-BED` 1/4" further
  south; a 110.5" dodge hit the exhaust trunk. Bends 270 / 0 / 180 / 360. KITCH now leads
  run efficiency at 2.49 against the 2.50 line.
- **Engine fix it exposed.** `resolve/floor_blocking` placed conduits on the schematic
  end-pair profile and ignored authored `elevations`. KITCH was read flat at 106.5" and
  missed two bearing blocks it crosses at 115.5". It now reads the authored z: those blocks
  (FS-S-WEST 1-015, FS-S-EAST 0-018) become 2x6 boxes. The framing bid shows one truss and
  one I-joist block fewer and six 2x6 more. No other run moved.
- **Also:** the gym acoustic-panel allowance is dropped (research kept), the keyless Sense
  Pro is accepted, and the bed desk's BAGGANÄS pulls are confirmed.

## Plaster-in coves and derived drywall beads (2026-10-30)

Decision #103: `plan/drywall.py` declares `DRYWALL-STANDARD`; the engine derives the beads
and makes the four gypsum-hosted coves plaster-in wall-washers (a 2" slot, 45-degree channel,
mudded wings; slot centre 2-4" off the washed wall, i.e. slot edge 1-3"). The new host check
found three runs that could not be built as drawn:

- `LR-M-LIVING-E` sat at x=35'-6", 1/2" INSIDE the east wall's finish face (425.49"), washing
  west. It moves to x=35'-2 3/4" and washes the east wall (`emission_side="right"`): 2.74" off
  its face, the mirror of `LR-M-LIVING-W` (2.74" off the west wall).
- `LR-M-BATH2-TUB-CLG` was 2 1/8" off W-M-BA2E's face as its comment says, but its path runs
  north with the light to the west: it now washes east (`emission_side="right"`).
- `LR-S-HALL-GAP`'s `soffit_edge_offset` goes 1/4" -> 2 1/2": a 2" slot cannot sit 1/4" off a
  wall, and 2 1/2" lands the slot just inside the soffit's edge rail. The run loses 0.7 LF of
  tape; the PSU line stands.

The tear-away L-bead left the two trimless door-type prices (material -$20/40, labour
-$60/150 each) for `[drywall_trims]`, so it is not billed twice.

**Superseded the same day: the coves are shadow gaps.** `mep.plaster_in_depth` found the
1.44" channel rising 0.81" into the I-joists and SF-S-DUCT's rungs; notching an I-joist
flange is out, and furring the board down costs 7/8" of room. Owner: "a simple shadow gap /
shadow bead Z channel right at the edge of the wall", a standard tape inside it. The ceiling
board stops 5/8" short of the washed wall, a Trim-Tex AS6010 5/8 x 5/8 Z shadow bead lines
the reveal, and the 8 mm RibbonFlex COB tape sticks to its back. The bead is the board's
depth, so nothing reaches the framing. The engine replaced its plaster-in profile with
`ShadowGapProfile` and centres each run on its reveal. LR-S-HALL-GAP washes W-S-C2B,
W-S-BW1 and SF-S-HP1's bulkhead at its soffit's edges, so it takes the same shadow gap. The
rungs did not move. The four suppressions are lifted. A shadow-gap run bills no channel or
end caps.

## Smart home: local-only, Home Assistant first (2026-10-30)

`plans/TODO.md` asked for every connected device to run in Home Assistant with no vendor cloud
after setup. Owner, 2026-10-29: Matter is nice to have, not required. The register, rules
and open checks are in `notes/smart_home.md`. Instances are in `plan/smart_home.py`, types in
`plan/smart_home_types.py`.

- **Entry lock:** Schlage Sense Pro (Matter/Thread) replaces the Encode Plus, which has no
  local HA path. The unplaced Yale Assure 2 Wi-Fi is deleted. The Sense Pro has **no
  keyway**: the fallback is its USB-C jumpstart and the keyed BE365s on the French doors.
- **EVSE:** the Grizzl-E Smart on local OCPP **supersedes "The Emporia charger stays"**
  (below). The Emporia has no local API and no OCPP. Neither charger was ever a PCS, so the
  220.82 position is unchanged.
- **Newly modelled:**
  - the PoE doorbell and two PoE cameras (nine drops now);
  - the LiftMaster Security+ 2.0 opener with a ratgdo32, on the ceiling outlet
    `ED-G-GDO-RC`, which uses the idle `CKT-RC-GARAGE`;
  - the Aqara W200 for HP1;
  - Warmup 7iE stats on all three floor zones;
  - the Kidde SM120X/CO120X relays;
  - the Zooz ZAC36 leak valve, replacing YoLink.
- **Doorbell route:** `W-M-N2` cannot be reached from below (concrete under FO-M-STAIR's
  trimmer) or from above (FO-S-STAIR's trimmer truss). The raceway leaves
  `CD-M-DATA-KITCH`'s pull box and comes down `W-M-STRW`.
- **Backup consequence:** the cameras and doorbell put ~41 W on `CKT-HA` (ALWAYS_ON). One
  strong solar day per 48 h no longer carries the always-on tier (-1.89 kWh; it had a
  +0.22 kWh margin). Autonomy is 34.8 h. Rejected: dropping CKT-HA's duty back to hold the
  verdict. The calc's answer is more array, and the battery itself is deferred
  (`notes/backup_power.md`).

## ST-M2S stair skirts (2026-10-30)

- **Painted poplar 1x12 skirts on all four sides of ST-M2S's flights** (`TRIM-STANDARD.stair_skirt`),
  set before the oak, so treads and risers are 40 15/16" (were 42 7/16"; R311.7.1 clear past the
  rail 38.1"). The landing takes the ordinary base, four pieces with two inside corners: W-M-C5
  runs past the landing edge to y 397, so it is a fourth piece. The well edge backs the west
  board at the stairhead. ST-S2A's winders stay unskirted. Arithmetic: `notes/stair_skirt_basis.md`.
- **Scribed to the wall, not shimmed (owner, same day).** Each board's back is on its wall's
  finish face, not the authored lane edge, and the oak is cut to the board: 41 1/8" upper,
  41" lower (38.30" clear past the rail). A finish carpenter nails a skirt tight to the
  studs and scribes it to the wall (Striegler, Fine Homebuilding). A shimmed board would
  show a caulked gap along its top and bow between shims. The scribe also closed two 3/16"
  misfits against W-M-WELL, which stands 3/16" east of the stair's generated partition.
- **The wall stringers stand on a 2x spacer, not a ledger.** W-M-C5's and W-M-STRW's
  stringers are held a flat 2x4 off the studs along their bottom edge and screwed through
  into each stud with a 6" SDWS22 (9 in all). The drywall and the skirt drop into the
  1 1/2" pocket, with 1/4" to spare. That is the JLC method (Reis, "Building Squeak-Free
  Stairs", 2002: "held off by 2-by blocking") and the FHB one (framers "leave a space ...
  for the skirtboards to drop into"). The old ledger stood beside the stringer and lapped
  the C5 skirt by 1/4". No source describes that, and the interference pardon written for
  it is gone. Basis: `notes/stair_skirt_basis.md` §6.

## IKEA SEKTION order list (2026-10-30)

`plans/TODO.md` asked for a BOM that shows every SEKTION part, soft close included. Each
`SEKT-*` type used to bill as one `[placeables]` row. Its price band silently covered the
fronts, the hinges and the drawers, and the part numbers lived in prose.

- **Itemized, then re-priced.** Every SEKTION frame row is now frame-only at the IKEA US
  list price (read 2026-10-30). Fronts, MAXIMERA drawers, UTRUSTA hinges and shelves, legs,
  toe kick, rail, knobs and pulls are their own `PROD-*` rows. The count comes from
  `sektion_parts` over the glyph's `front_layout`. `finish-cabinet-pulls` and the
  swing-out allowance are deleted, and the Rev-A-Shelf and AXILO feet are parts of
  `SEKT-HIGH24-80`. The low end of the estimate rose about $2.8k and the high end fell
  about $4.2k. The old bands were per-box allowances carried over from the generic
  `CASE-*` rows.
- **IKEA is a retailer, not a trade.** Parts file to millwork (vanity parts to plumbing,
  as their vanity does). `haus order --brand IKEA` is the shopping list.
- **The carousel corner is its parts.** s79582533 is the VALLSTENA configuration, so the
  corner orders frame 705.967.56, the UTRUSTA carousel, the bifold hinges and an AXSTAD
  bifold pair. The pair's article has not been read.
- **Scribes stay shop stock.** The 3/4" cold-upper strips and bath1's 24 7/8"-deep filler
  match no FÖRBÄTTRA size, so they point at no IKEA product.
- **Assumed, not read:** the leg count (4, or 6 from 30" wide) and the hinge ladder
  (2/3/4 at 40"/60"). The installation guide prints neither, so confirm both with the
  planner. Rules, hand counts and the soft-close table: `notes/ikea_sektion_order.md`.

## Studio eave services, the pocket door and a shared corner pack (2026-10-29)

Owner answers to the door-sizing and MEP-batch questions (the door-sizing study).

- **Studio eave services stay exposed.** The lav lines (`PR-A-STUBATH-LAV-ARM/-CW/-HW`) run
  1"-3" proud of `W-A-STU-W` at 19"-32" AFF, and `DU-A-ERV-R-ATTIC/-BED3/-STUBATH` and
  `DU-S-ERV-HP-FEED` lie on the west deck, all under 5'-0" of head. Code read 2026-10-29:
  Minn. R. 1309.0010 subp. 3 sends plumbing to ch. 4714 (2018 UPC) and mechanical to ch. 1346
  (2018 IMC). UPC 312.4: piping "subject to ... mechanical damage shall be protected in an
  approved manner"; 4714.0312 amends only 312.7 (rated penetrations) and 312.9 (nail plates,
  which still apply where these lines enter framing). IMC 603.15 guards ducts "exposed to
  mechanical damage by vehicles or from other causes"; 1346.0603 amends only 603.8.4 and
  603.18.3. Neither code asks for concealment. The attic is inside the insulated roof, so
  UPC 312.6 (freezing) and MN 1322 R403.3.1 (ducts outside conditioned space) do not reach
  them. Under 5'-0" nobody walks into them; the AHJ can still call 312.4 at the pocket door,
  where a 1x cover board is the cheap answer. `RM-A-STUDIO.exposed_services` declares it, and
  `mep.run_in_finished_volume` now names a declared room's eave runs in its PASS.
- **Moving the pocket wall was rejected.** `W-A-STU-N` south to y=17'-4" (in line with
  `W-A-BATH-S`) would box all seven in, but the bath's NW corner then needs a 4 1/2" stub
  between `W-A-STU-W`'s end and `N-A-H1`, the wall's conduits and the pocket light re-route,
  and the studio loses ~46 SF of (sub-5'-0") floor for no code gain.
- **D-A-POCKET released.** Derived RO 26.24 x 38.38. A 2-2x8 head ran 4.6" up through the
  raked plates; `member_interference` cleared it as a floor-opening header on a plate, and
  now grades a wall header against its own raked plate. The head is a flat 2x4 (R602.7.4,
  nonbearing, under 24" to the plate). The near jamb moved 1/2" west to 6'-11 1/2": the
  derived east king overlapped `W-A-STU-W`'s free-end stud by 1/2" and now touches it; the
  west header end clears the rake by 1/2". `PR-A-STUBATH-LAV-HW` turns at x=110 3/4".
- **D-S-BATH1 released: the jamb pack takes the corner.** Its jack reached 1/2" past
  `W-S-BA-E1B`'s near face at N-S-BA1, which topology had given to BA-E1B by tag.
  `resolve/framing/corner_jamb_packs.py` hands such an L to the opening's wall: jack, king,
  corner stud and end stud on `W-S-BD-N1B`, BA-E1B's end stud butting them, five together
  as the owner predicted. A corner stud a pack would overlap is dropped (the king stands in).
  `structural.jamb_corner_pack` grades jack bearing, king continuity and the neighbour's
  backing; it passes D-S-BATH1 and the garage's D-G-SERVICE.
- **D-S-BED3 released.** `mep_bore_geometry` read DU-S-HP-RET (10x18) as 9" each way; it now
  takes a rectangular duct's width across and depth up. The three `DU-S-HP-*`
  `run_through_plate` suppressions went with it: at their real depth they pass over the plates.

## Foundation gravel, the wall drain column and the over-dig (2026-10-28)

The two TODO items "spec sand or gravel backfill" and "check the gravel under the house" are
closed by modelling, not by allowance.

- **Footing bed kept as designed.** 7" of drained #57 is R-1 to R-1.5 against R-0.4 for the
  clay it replaces — slight — and only while drained; its real value is the capillary break,
  frost-heave immunity and a stiff working surface. No `r_per_inch` on stone.
- **Wall column (`FootingBedding.wall_column`).** 16" of #57 against every soil-facing house
  wall from the excavation floor (it drops beside the 7" bed, so the exterior tile lies in
  stone) to 12" under the strip grade, geotextile on the soil side and over the top. The plan
  said 12"; R405.1 wants 12" past the FOOTING edge and the 20" footing projects 2-4" past the
  foam, so 12" read 8.1" and FAILed. 16" reads 12.09". The court's W2/E2/S carry 12" on their
  heels to the same 12" under grade (structural relief, outside R405.1's scope); the 7'-0"
  first authored stood in the cap, and 2 1/2" over grade on S. 49.9 cy against the 32.2 cy
  the two retired allowances priced.
- **Over-dig (`plan/earthwork.py` EX-HOUSE).** One hole for house and court: 2'-0" working
  space, swell 30% / shrink 15% (presumed till), native in ≤8" lifts, 12" clay cap. Billed in
  `prices.toml [excavation]` off MnDOT 2025 average bid floors; the old $24-55k lump is now
  a $5.5-14k residual (garage trench, pier holes, finish grade).
- **Cut face: OSHA Type A, presumed (owner, 2026-10-29).** The first cut, Type B 1:1, ran
  4.05' past both side lot lines; Type A 3/4:1 alone still ran 2.21' past, and 1/2:1 is for
  digs open under 24 hours. Every house side is ≤8' deep, so it stands a 3 1/2' unsupported
  vertical lower portion and lays back 3/4:1 above it (OSHA App. B Fig. B-1.1): lip at
  x = -6.584', **5" inside the lot**. The court (10.5' to 11.6' deep) lays back 3/4:1 from its
  floor, 1.8' inside. `SideSlope.vertical_toe` / `vertical_toe_max_depth` model it, and
  `integrity.excavation` now fails a lip past the parcel. ~1,056 cy cut, ~371 cy placed
  backfill, ~72 cy cap, ~772 loose cy haul-off (was 1,246 / 513 / 114 / 738). If BLD-12 or
  the competent person reads B or C, the answer is shoring or an easement; no flatter slope
  fits. The W/E silt fence drawn 1'/2' inside the lot lines sits inside the lip along the
  house.
- **Court rim** takes 4" #57 (94 SF, 1.2 cy); the frost wings dropped 4" under it.
- **Owner review, 2026-10-29:** the house column stays 16" off the foam; the court columns
  stopping 12" under grade are accepted; `capillary-break-stone` draws in the library's
  `gravel` hatch, so the beds, drain columns and slab base courses read as stone in section.
- Wording unified to "seated, not Proctor-compacted"; proof-roll the subgrade, over-excavate
  soft spots to #57. The tile seats on 2" of stone (R405.1), was 1".

Hand oracle: `notes/foundation_aggregate_and_backfill.md`.

## 2026-10-28 — roof deck and underlayment

House deck is 19/32 inch 40/20 CDX; garage and continuous canopy are 19/32 inch
40/20 Structural I. House butyl is 30 mil installed; garage/canopy now carry 40 mil
HT rubberized asphalt instead of generic air-barrier sheet. Roof membranes use Flashing
visibility and near-black material colour at physical thickness. The garage ice-barrier
allowance is retired to avoid billing full-field coverage twice. Thinner-panel NDS nailer
capacities are recalculated; conservative diaphragm rows remain. AdvanTech is a possible
construction-moisture upgrade. [Research, cost basis and remaining approvals](notes/roof_sheathing_and_membranes.md)
distinguish the selected model from unresolved eave/transition engineering and manufacturer acceptance.

Physical-thickness regression testing also found signed-zero plane-normal keys skewing the
exported ridge miter. Numeric normal deduplication now preserves film thickness and matches
the viewer. Targeted validation: 125 engine tests and four focused UI test groups passed;
17 affected section/detail goldens refreshed. Full verification was intentionally not run.

## Exterior swing hardening and single-point entry (2026-10-25)

Owner confirmed all four house exterior swings receive doubled kings/jacks, full-depth
hardware backing, composite strike/keep shims and jamb-bay ccSPF. Basement walkout batts
are mineral wool and are deducted accordingly. Garage doors are excluded.

D-M-ENTRY keeps the opaque 36-inch Smooth-Star, composite frame and sill. Replace the
multipoint lock with Century / Latitude 622 passage lever at 36 inches and Encode Plus
BE499WB CEN 622 at 41½ inches; caulked DS2000 viewer at 60 inches (owner-approved heights).
Field paint black exterior / white interior, factory-black quote alternate. StrikeMaster
II Pro (Door Armor alternate), requested factory Security Strike Plate and approved
3-inch screws require coordinated prehanger approval. See `notes/exterior_door_hardening.md`.

Both doubled entry packs fit the 6-inch side returns. Full-height kings replace redundant
tee backing rungs; no structural tee studs or doubled members are dropped. Foam/backing
continue into the actual adjoining bays across the W-M-N2 / W-M-N3B authored seams.
Two additional south-wall girt support blocks close the gaps created by the doubled packs.
Hinge/keep heights remain shop-drawing coordination items. The foam sandwich is documented
as a reasoned dry-sheathing exception, with no claim of a Glaser pass. Hardware, local
foam/batt deductions and field-paint areas reach takeoff; A-601 carries the install text.

## French pairs: Therma-Tru Smooth-Star / Endura (2026-10-25)

All three DT-EXT-FRENCH60 pairs replace Cascadia with Smooth-Star full-lite on composite
frames, Endura ZAI sill, Ultimate Flip-Lever Astragal and PanoLock+ / Schlage BE365 / passage
lever. One laminated low-E triple spec throughout; impact full-lite fallback. The FE595
cannot drive PanoLock+'s deadbolt-operated top/bottom bolts. Confirm double bore at 5-1/2
inches, BE365 compatibility and ≥ 4-inch stile; FLA operates both passive-leaf flush bolts.

Provisional CPD THC-M-5-04493-00001, read today: U 0.21 / SHGC 0.12 / VT 0.27, versus
Cascadia U 0.15 / SHGC 0.33 / VT 0.42: more heat loss and dimmer glass, still below modeled
MN U 0.32. This row is not certification of laminated triple or the assembled pair.
The prehanger must supply Therma-Tru system approval and the pair's NFRC/NAFS label.
Cascadia and imported European uPVC (Drutex DRU-K-20, ~U 0.17) remain alternatives to revert
to. Keep price bands pending quotes, including laminated glass and BE365 / passage hardware.
D-M-PORCH now uses a schematic 4-9/16 × 1-3/8-inch ZAI envelope; installed section, support,
drainage and sunken-garden/balcony threshold heights remain supplier questions.

## Kitchen sink: Bolden faucet and Dearborn trap (2026-10-24)

The selected KHU100-32 bowl now has a Kraus Bolden KPF-1610SFS in spot-free
stainless and a Dearborn P9703WBG 1½-inch tubular P-trap on the Badger 5. The
faucet is a single 1⅜-inch hole at (352,423.49), two inches behind the steel
flange, with a forward-moving right-hand lever. This supersedes the older Delta
Essa product and kitchen faucet allowance. PEX remains the supply; compression
fixture stops connect the factory faucet hoses, while PVC receives the trap.

The disposer points west, away from the east-side supply risers. A short 8-inch
rigid arm falls ⅙ inch to a vented sanitary tee at 16 AFF; the waste returns on
two 45s to the existing floor sleeve. The protecting vent rises on 45-degree
offsets into the north wall, below the window, then vertically east of its
framing, and joins the existing high vent. An accessible upper-arm cleanout is
specified as well as the existing floor cleanout. All local pipe elevations use
the resolved concrete-cap finish (+15/16 inch), not the wood-bay datum.

The installation note and dimensioned SVG record clearances and release checks.
**Fit is not certified for fabrication.** The inward-opening tilt-turn window
may obstruct full turn behind the 54¾-inch-AFF faucet top; prove the actual tilt
and handle sweep. The current Badger sheet contradicts itself (12⅝-inch drawing,
11½-inch table), so verify the delivered mount stack/outlet before cutting the
elbow. Sink clips, faucet washer/rail access, hose travel, cleanout access and
fitting take-outs need a physical dry-fit in the assembled SEKTION box.

Pricing now bills one named faucet and one trap, separates their connectors,
and excludes them from the bowl/support material and general faucet allowance.
One narrowly scoped advisory is documented in preferences: the vent deliberately
crosses the 2x6 wall's studs. The existing vertical waste extends to the 5½-inch-AFF
return elbow, keeping the complete local offset a terminal cabinet connection.
Independent bore and interference checks remain active; the focused tests
directly reject cavity/placement errors on the declared wall.

See [kitchen_sink_installation.md](notes/kitchen_sink_installation.md).

## Hallway soffit meets the walls (2026-10-23)

`SF-S-DUCT` now derives its width from the hallway-facing finishes of `W-S-C2B` and
`W-S-BW1`: x=219.26"..260.75", 41.49" overall. Its y extents and 94" underside stay put;
the wider rectangle continues through the study and landing. Exposed sides keep board and
ladders, while wall-backed stretches use bottom ledgers screwed through to studs. The
hallway side grille moves west with the face; the study grille and boot move east.

Dropped soffits now carry physical 5/8" finish panels separately from their service
envelopes: no top board, concealed wall returns or shared internal caps. Hatches and the
recessed LED channel cut the underside. End ties are stock-height underside supports,
leaving the ducts' exits open. glTF, IFC, viewer fallback, sections and quantities read the
same panels; framing remains separately visible and now reaches IFC as members too.
`LR-S-HALL-GAP` follows three underside perimeter edges at 94.5" channel-top elevation,
opening outward toward the walls, with its driver and controls preserved. The rung-span
oracle is updated in `notes/soffit_rung_deflection.md`. Pricing uses actual board volume
rather than service-cavity air and leaves lumber to the separate framing takeoff.

## Bath2 shower south jamb closed (2026-10-23)

Owner chose to move the south tub-deck knee wall and shower 1/8" south, retaining the
Swanstone 36x36 pan. The finished opening was 36 1/8", beyond the selected Flex front's
32–36" range; it is now nominally 36" with the south jamb on the surround face. The deck
edge, west apron and east surround/splash spans follow. The tub stays put and its internal
foot bay grows from 4.740" to 4.865". Field dimensions, threshold bearing and the hybrid
post connection still require the supplier/glazier confirms in `notes/bath2_shower.md` §3.

## Bath2 apron service leaves: matching Corian in 3D (2026-10-23)

The two service panels were described as removable Corian but instantiated as generic
1" metal panels over an unbroken Corian face. They now use house-specific ½"-thick white
solid-surface leaves, flush with the fixed apron, with actual ⅛" perimeter reveal gaps.
Leaf sizes and positions stay 20 × 15" north and 14 × 14" south; these are lift-out sheet
pieces, not hinged doors. The cutouts include the reveals, and the heater must retain
20 × 15" clear service access after removal. Concealed retainers/stops and suction-cup
removal are the fabrication intent; the fabricator must detail hardware and unobstructed
substrate openings before closing the enclosure. Gross apron stock includes the leaves;
separate access allowances cover only fabrication and retention. See
`notes/bath2_tub_deck_finish.md` §3 and `notes/bath2_tub_hardware.md`.

## Wall board policy (2026-10-23)

- **The reviewer case, taken in part.** Walls go to 1/2" regular: it is cheaper, it fits the
  stock 4 9/16" and 6 9/16" prehung jambs (the study bookcase door no longer scribes to a
  4 3/4" wall), and the 1/2" face moved every wall's finish plane 1/8". Ceilings stay 5/8": the
  framing is 24" o.c. and code does not allow plain 1/2" ceiling board at that spacing.
- **Upgrades go where they earn the cost, by material swap only.** `gwb-ar` (paper-faced abuse
  resistant) on hall and stair faces and in the mudroom; `gwb-mr` on bath faces and the laundry;
  `gwb-c` (Type C) only on solid acoustic walls. All are 1/2" and are set with
  `Wall.layer_materials`, never by a new thickness. Prices: `prices.toml`, with the sources and
  their confidence beside each row.
- **STC is spent only on a door-less wall.** `advisory.acoustic_adjacency` (decision #50) grades
  every wall whose two faces bound a sleeping room and a noisy room (or two sleeping rooms) with
  no door or opening in any shared wall. Undercut doors bypass a wall's STC: this house undercuts
  every upstairs bedroom, suite, study and studio door by 1 1/4" to 1 3/4" as the System 1 return
  path (`notes/system1_return_path.md`), so a channel or Type C face on those walls buys little.
  The advisory's target is `[acoustics] min_partition_stc = 45`.
- **Resilient channel is dropped from the door walls.** `W-S-SBS`, `W-S-BW1`, `W-S-BW2`, `W-S-BW3`
  and `W-S-BW4` are plain 1/2" partitions. `W-S-BW4` stays plain against `SF-S-HP1`'s rectangle,
  and `mep.duct_soffit_occupancy` still finds it. `W-S-SS2` keeps its channel on the north face:
  R311.7.1 and the stair handrail need it there.
- **Kept at 5/8":** the ESS closet (advisory owner rule); `W-B-STR`/`W-B-STR3` (Type X, R302.7);
  the garage walls and the `gwb-stem` band (unconditioned shop, impact); `FO-S-STAIR`'s
  `gwb-well` lining (the joist clip is struck behind it, and moving it reopens the 2026-10-23
  FAIL class); and `W-S-BD1`/`W-S-BD2`, which keep the 5/8" `INT_2X4_RC` (cited STC 48). The
  only 1/2" channel preset with a citation (`INT_2X4_RC_HALF`) cites STC 42, below the
  advisory's 45, and the Type C preset has no published STC, so neither would pass.
- **Accepted gaps, kept:** `W-S-C2C` and `W-M-C2` stay on the no-channel `INT_2X6_BRG_HALF`
  with their `gwb-mr`/`gwb-ar` face swaps. A channel would step a face in the open where neither
  has tees at both ends to absorb the 1/2" offset. `W-M-HS3` (laundry to living) remains a
  decision, not an oversight; see "The laundry is not acoustically treated".
- **Sourcing (owner, later 2026-10-23).** Wall board is standard weight, not lightweight: STC
  follows mass, and the cited presets were tested with full-weight board. 1/2" paper-faced AR
  is not stocked at retail (Gold Bond Hi-Abuse XP lists only 5/8" Type X), so `gwb-ar` stays
  specified, but 1/2" standard-weight regular or Type C is an accepted substitute where it is
  not readily stocked at a reasonable price. AR is a durability upgrade, not a code item.
  `gwb-mr` is a stock board everywhere (GP ToughRock Mold-Guard, 1.7 lb/SF, D3273 score 10).
  USG UltraLight Tough is not abuse-resistant: C1396 only, and it is a lightweight board.
- **Wet walls and the humid room:** a paper-faced board (`gypsum_facer="paper"`) still fails the
  humid-room check. Mold-resistant paper board is no answer in a WET or HUMID room; glass-mat is.
- **Viewer colour by board type.** Each board's colour is its authored `Material.color`. Coplanar
  finish faces are ranked by `WALL_FINISH_POLYGON_OFFSET` (`ui/src/three/builders/walls.ts`), not
  by thickening the layer; glTF has no `polygonOffset`, so an exported `.glb` can still shimmer.
- **Amendment, 2026-11-28 (owner answers on TODO "wall and floor thicknesses").**
  - *Kids' rooms take AR board.* The bedroom face of `W-S-BW1`-`BW4` (`gwb-b`) carries `gwb-ar`
    on the lower 48" (`AR_LOWER_BAND`, decision #144). `W-S-SS2`'s channel face and the `gwb-int`
    lining of `W-S-E2`/`E3`/`E4`/`N1` (each runs exactly one bedroom) take it FULL HEIGHT: banded,
    the split lining left `resolve.window_returns` UNKNOWN at every bedroom window (no piece
    covers the reveal) and the split on SS2 tripped `code.R311_7_1_handrail_projection` for
    RL-A-HANDRAIL. Both are engine gaps; revert to the band when they close.
    `W-S-BD1`/`BD2` keep their cited 5/8" board full height.
  - *Type C program: nothing new to swap.* The only doorless sleeping/noisy walls without a cited
    STC are the accepted gaps (`W-S-C2C`, `W-M-C2`, `W-S-PS1`); the suite's bath walls are already
    Type C (`INT_2X4_STAGGERED_X_HALF`), and `W-M-BDN1` has `D-M-BATH2` in it. A Type C face is
    not graded by `advisory.acoustic_adjacency`: it reads the assembly's cited STC only.
  - *BD1/BD2 stay 5/8" `INT_2X4_RC` (STC 48).* The owner asked for 1/2". IR-761's 13 mm Type X
    + 90 mm glass fibre + RC 610 + 406 wood studs (pp.156-160) tests at STC 46 (TL-93-125), 44
    (TL-93-177), 46 (TL-93-178), 46 (TL-93-179, other batt) and 43 (TL-93-148, BX board, p.157).
    The lowest same-build run is under the 45 target, and the house cites the lower run (the
    `INT_2X4_STAGGERED_X_HALF` precedent), so no 1/2" assembly qualifies. Taking it anyway would
    be a 5.00" wall (1/8" thinner a face), an accepted ~44.
  - *Floors:* coverings and reducers kept as they are (TODO 192 closed).
  - *Sheathing:* undecided; `notes/wall_sheathing_advantech.md` recommends keeping CDX.
  - *Not taken:* the reviewer's MDF/MDO/LP SmartSide panels, 1/2" soffit board on bath ceilings
    and polyiso tile backer. Ceilings stay 5/8" (24" o.c.).


## W-M-STRW: 1/2" MDO stair face and poplar hook rails (2026-10-23)

- **A reviewer's suggestion, taken.** The 5/8" paint-grade plywood leaf, which is both the
  stair face and the back of every coat nook, became 1/2" MDO, overlay on both faces and
  painted white on both. MDO paints better than a veneer face, still holds hook screws, and
  1/2" matches the house's coming switch to 1/2" drywall. `mdo-plywood-interior` is
  house-local; `cabinet-plywood` now bills 0 SF and keeps its price row.
- **Two painted poplar 1x4 hook rails** (`BK-M-STRW-HOOK-LOW`/`-HIGH`, bottoms 42"/60" AFF)
  fit between the studs on the MDO's back. The low rail stops at the 34'-0" stud, because
  `REG-M-XFER-MUD`'s louver fills the bay north of it at 42"-52". Nothing grades a register
  against a backing band, so that check was done by hand.
- **The thinner leaf moved the stair well 1/8".** The studs are pinned, so the stair face
  went from x=10'-3 1/4" to 10'-3 1/8". `FO-S-STAIR`'s west edge had been struck on the old
  face: off the wall, `structural.floor_opening_header` read the whole 9.5' edge as
  unsupported and put a phantom LVL in the path of `PR-M-S-BATH1-LAV-DRAIN` (2 FAIL). With
  only the edge moved, a 4" strip at the stair head was left unguarded (`code.R312_1_guard`),
  because `ST-M2S.start` is authored and does not follow its opening. Both moved 1/8" west,
  and each lane widened 1/16" so the east edge holds.

## Kitchen and living casework: AXSTAD and black BAGGANÄS (2026-10-22)

Owner selected AXSTAD matte white rather than BODBYN. This supersedes the kitchen's
VOXTORP/stainless-pull choice; other rooms retain their own selections. BAGGANÄS black
knobs go on doors, 5 5/8-inch BAGGANÄS pulls with washers on drawers. The kitchen keeps
its layout, cabinet heights, counters, custom garage and pantry inserts. The living
north run remains doors and shelves, with the B24 hinge north, away from the slats.

The fridge/freezer tops stay 30x24x20 with paired solid 15x20 fronts: IKEA's AXSTAD
glass-door ladder starts at 30 inches high. Glass is deferred rather than invented as
a stock 20-inch product. The shared geometry library now supplies profiled AXSTAD
faces, frame panels, recessed plinths and round BAGGANÄS hardware. Desk and vanity
reuse the front geometry; the nook shares frame components without changing its
VOXTORP lift-up front. Front/knob/pull projections are separate from nominal frame
footprints. The dimensions are product references; the inner profile is illustrative.

# Catlin house — design record

Why the house is the way it is. Every entry here was once in the agent guide and was moved out
so the guide could stay a constraint index an agent can read in one sitting.

**This file is history, not instruction.** Nothing here is a rule, nothing here is
authoritative about the current model, and an entry may describe a design that has since
been replaced. `CLAUDE.md`, `guide/`, the plan source under `plan/`, and the notes under `notes/` are
the present state. Read this when you want to know *why* a number is what it is, what was
tried before, or which engine bug a rule exists to dodge — and when a decision here
contradicts the model, the model wins.

Sections match the `guide/` section titles, with one exception: **In-wall backing** at the
bottom has no constraint-index section of its own — the constraints live in
`notes/wall_backing.md` and in `plan/backing.py`'s own header.

## Plant room UV review: Corian stools, a named PVC liner (2026-10-22)

A materials review flagged UV in RM-S-PLANT.

- **Stools.** The four were 3 cm quartz remnants and sit at south/west glass in full sun.
  Quartz resin yellows under UV, and Wilsonart and HanStone exclude UV exposure from their
  warranties. They moved to Corian Glacier White, the Bath2 lot (9.55 SF from quartz to
  `solid-surface-fabricated`). Granite remnants and Dekton were offered; the owner took the
  Corian match. The kitchen's three stay quartz: north/east glass, and they match the tops.
- **Walls.** The reviewer suggested 1/4"–5/16" painted architectural fiber cement or
  ASA-capped WPC slats. Both were rejected:
  - fiber cement: weight, sealed joints and repainting in a misted room, and a thinner
    layer that moves room polygons;
  - WPC slats: grooves trap dirt and water, and cut ends expose a wood-flour core.
- **PVC kept, and named.** Sun reaches only patches of the north/east partitions, through
  low-E glass. Extrutech P1600 white (exterior-grade PVC, ESR-4583) is the basis of
  design, with Trusscore Wall&CeilingBoard white as an accepted equal, one brand per room.
  The price row moved to $3.00–4.50/SF, and its stale 445.2 SF read 565.8 SF.
  `notes/plant_room.md`.

## Bath2 tub deck: one bonded Corian piece; SEKTION vanity (2026-10-22)

The tiled deck left a thin U around the rim: 2½" W, 2" N, 8½" S, ⅛" E. Tiled, that U was
grout slivers and tile edges, and the tile was never billed. The knee walls' faces stopped
at the 20" framing top, leaving the 20"→22¾" band under the deck edge bare. The apron was
Swanstone and the stall face had a horizontal joint under the glass. The owner reviewed
quartz, Corian-class acrylic, cultured marble, Swanstone deck stock and tile. Corian Glacier
White won because only bonded acrylic makes the 2" legs and seamless faces. It is one shop
piece: the U, the W apron and the S stall face. A 6" splash on HS1 and BA2E keeps both
deck joints off painted gypsum. Shower walls stay Swanstone, now Carrara (221); a Corian
stall was declined at about $1.5-3k more.

`resolve/paneling.py` now clamps a band on a `TubEnclosureSpec` knee wall to the deck's
finished top, so both faces reach 22¾". The deck top is a ½" FINISH layer on the cap, and
the slab's top moved to 22¾" with the ply held at 22¼". The 1" lap under the rim is a
known overcount. The deck-nosing LED was retired for a ceiling run over the tub: no LEDs
near the floor.

The vanity joined the palette. It is a floating SEKTION (15"-deep wall frames on the rail,
AXSTAD matte white like the bed desk) under a Corian top with a bonded 810P bowl. The
Calacatta quartz and the Caxton left Bath2, and the window stool followed to Corian. Every
IKEA part was confirmed on IKEA US, including a 15"-deep MAXIMERA medium drawer, so the
GODMORGON fallback was not needed. The 48" vanity had been unpriced since 2026-09-09: its
row still said 51". GoBoard was suggested as the shower backer and declined, because
Swanstone's guide lists no foam board. Record: `notes/bath2_tub_deck_finish.md`.

## Bath2 centered Align filler and twin towel bars (2026-10-22)

The filler stood 4.615 in. west of the tub center. It now shares x=76.615 in., retaining
its foot-deck hole line and identity. Moen Align T393 chrome on 4794 replaces Delta
T2759/R2707; the published straight spout replaces the representative Delta arch, with
its outlet 2.67 in. inside the basin edge. Two chrome Align 24 in. bars sit side by side
at 54 in. AFF, centered along the tub. Three bathroom-face 2x6 blocks support four posts,
including the southern post on the continuous wall across the BA2E/BA2E2 authored split.
Bath2's hand bar, hook, paper holder, Arvo faucet and Clearflo trim are chrome too;
other rooms' nickel hardware and the genuine stainless cabinet pulls remain.

The 4794 temperature-limiting-device requirement is documented and allowed for in pricing.
The existing access panel stays; Kohler's guide requires service access but contains no
20x15 in. minimum, correcting the old selection note. Delivered-part service access and
final drilling remain installation checks. Dimensions, sources and a regenerated plan /
elevation are in `notes/bath2_tub_hardware.md`.

## Master bedroom: window seat retired, SEKTION desk (2026-10-21)

The west-wall SEKTION window seat (two seats, two 12" AXSTAD end cabinets, covers, cushion and
two walnut tops) is gone; the STRANDMON reading chair stays. The HEMNES 61" desk is replaced in
the same SE-corner footprint by two 15" SEKTION bases with three AXSTAD drawers each, set on the
floor with no plinth, and a 31" knee between them; a FÖRBÄTTRA cover closes the north base's
room-facing side. One 1" walnut glue-up top, 61 1/2" x 24 7/8", spans all four at 31" finished. A 3/4" poplar ledger on the east wall carries the top's back
edge across the knee and is its middle host, because a countertop does not jump a gap.
`FURN-M-BED-DESK` keeps its uid as that ledger and carries the chair zone. Plan source:
`plan/bed_desk.py`. The walnut window stools are unchanged.

## Selective fixed picture windows (2026-10-21)

Thirteen operable windows become fixed to reduce cost and pursue better thermal
performance: WIN-S-STAIR-N, WIN-A-N1, WIN-M-BATH2, and every 14x24 unit outside the
kitchen and mudroom (including WIN-A-S2/S3). This includes the garage pair, Bedroom 3's
small corner pair and the four tempered wet-room units. Kitchen awnings remain operable;
the mudroom was already fixed. Larger bedroom windows and the attic's other north unit
and juliets retain their operation. Sizes, positions, UIDs and tempered glazing stay.

New fixed twins use the existing conservative performance presets pending actual product
ratings. Prices use the current fixed-sash allowance and flat tempered adder, rather than
assuming a dealer quote. Bathroom ventilation relies on the existing mechanical exhaust.
Bedroom 3 and the attic studio retain their egress windows; their reduced openable area
passes the house's R303.1 Exception 1 check using existing ERV supply and lighting.

## Bath 2 tub deck narrowed, filler placed (2026-10-21)

The vanity aisle at the deck was 27 3/8" to the ply. Two strips of deck sat outside the
rim: 2 3/16" on the east, left from the 2026-09-09 wall move, and the whole 4 1/2" west knee
wall. The bath moved 2.055" east to the shower's centre line, 1/8" off W-M-BA2E. The knee
walls went to 2x3 (`TUBDECK_INT_2X3`), and the west wall now stands under the rim, which
laps it by the cutout's 1". The deck's west face moved 52" → 56.24", so the aisle is 31 5/8"
and the WC envelope clears the deck by 11 1/4". The foot bay grew to ~5 1/16".
`FX-M-BATH2-FILLER` (Delta T2759/R2707) stands on the foot ledge, reachable from the aisle,
with its spout over the basin. `Fixture.host_fixture_ref` is the relation that pardons its
overlap with the rim. The lap and the 1/8" are provisional until template 1268438-7 is
measured.

## Bath 2 tub enclosure geometry (2026-10-20)

The drop-in Kohler now shows fitted mineral-wool batts between the two knee walls' actual
members, plus proposed 3½"-thick lower returns projecting inward up to 3½". The returns
clear the shell, central mortar support and a panel-width service corridor. No spray foam.
The 1" mortar bed begins on the ¾" subfloor; its footprint follows the published basin
bottom as a visualization approximation. The full 21" shell sits
on that bed, correcting the old finished-floor-based placement by ¼"; its rim is at
22¾", level with the intended tile and thinset above the deck cap.
The dedicated symbol uses Kohler's oval basin dimensions and center drain; the downstream
plumbing connection and provisional deck cutout stay put. Only the new returns add
insulation takeoff; wall batts are already billed by the assembly.

## Living east run: dining side only, 24" deep (2026-10-20)

The owner wanted storage only on the dining side. The south bank, END-N's old station,
B36-E2 and the counter half of E3 went, and with them the slat partition's counter piece:
the partition is one floor-to-ceiling piece, moved 1/2" south to centre 12'-11 1/2" so it
still covers the flooring joint. The north run deepened from 15" to stock 24" SEKTION,
flush with PANTRY-S2, and packs without fillers (end panel, B24, B36, B36, B18). The
dining table stayed put; its east chair band now laps the fronts ~5", leaving ~30" of end
clearance, accepted. RC13/RC3 dropped to 16" as wall-space outlets; RC14/RC17 came off the
brick jambs (3/4" of gwb beside each window's jamb pack cannot hold a box). The armchairs
now flank the brick, mirrored about y=88", turned on the coffee table, outside the
insert's 36" front clearance; they stand 15" off the wall (not the 3" first tried) so the
fig fits in the SE corner clear of the chair and RC13.

## White painted suite headboard (2026-10-20)

The suite's cherry shiplap is replaced with 1/4" painted MDF and bought S4S tulip
poplar board-and-batten. W-S-SN1/SN2 retain the single 5/8" gypsum faces, staggered
studs and fiberglass. The finish is decorative; no additional STC rating is claimed.
The existing base builds out over the backing, the top rail finishes at 6'-0", and
one balanced layout crosses the model wall split. Cherry stools and door casing stay.
The former headboard mill order (~65 bf in the old supply allowance) leaves owner
stock demand; MDF and poplar are purchased materials. Details: `notes/suite_headboard.md`.

## Master bedroom and en suite window stools (2026-10-19)

RM-M-BED's four windows use bought black walnut, 5/4 dressed to 1 inch, eased and
finished with clear satin hardwax oil to match the reading corner tops. WIN-M-BATH2
uses 3 cm quartz matching the vanity. Overhangs, horns and derived depths stay as before;
the bedroom boards enter the milling schedule and the bathroom stone bills with quartz.

## Porch lighting and the sunken-garden flood (2026-10-18)

`ED-M-PORCH-FLOOD` moved off the house wall to the underside of the balcony's first
joist bay, centred at x=18'. Its weatherproof box uses the existing centre guard-post
blocking, fastened from below. The framing-derived mount keeps the angled head below
the fascia and gutter and beyond the porch floor and enclosure. The 60° flood is aimed
66° below horizontal into the open court; the 20 W / 1,800 lm, black, wet-rated 3000 K
specification remains a design allowance rather than a selected manufacturer SKU.
**SKU selected 2026-11-02:** Alcon 11414-KN-SM-BK, a black wet-listed knuckle-mount flood
switched to 20 W / 3000 K, 0-10 V (`plan/products_lighting.py`). Its knuckle fastens to the
box on the blocking and the 8.7" body stays below the joists and fascia. The 2026-10-22
Alcon 14119 recessed trim was dropped: a 0-30° downlight cannot aim at the garden and is not
a surface flood. Beam angle and 20 W lumens are unpublished, so the 60° / 1,800 lm allowance
stands.

The garden retains its own switch. `ED-M-STAIR-LT` now shares `ED-M-PORCH-SW` with the
west-bay fan light, so the porch stays lit with the garden flood off. Fixture UIDs and
circuit assignments stayed intact. (2026-11-20: the knuckle mounts on its own plate on the
blocking; the junction box is derived on the next joist.) The shared flood model carries its plate, knuckle,
head, lens and visor through the viewer, GLB and IFC. Instances live in
`plan/porch_lighting.py`; mounting and beam regressions use the shared read-only fixtures.

## Elm screen on 6/4 rough (2026-11-27)

The owner moved the slat stock from 5/4 to 6/4 rough ahead of harvesting a ~24" DBH elm.
Sawn 5/4 (~1 3/8" green) dries to ~1 1/4" and dressing to 1" leaves only ~1/4" to take out
bow over a 103 11/16" stick of interlocked elm; 6/4 sawn ~1 5/8" green leaves ~1/2", matching
the rip margin (2 7/8"-3" to 2 1/2"). Finished sizes are unchanged. `elm-slat-6q` replaces
`elm-slat-5q`; the milling schedule rises from 76.6 to 91.5 rough bf (86.9 slats + 4.6
plates), before ~22 bf of extra slats. Saw through-and-through, take rift/quarter sticks
beside the pith and off the outer boards' edges, and buck logs 10'-0"-10'-6": an 8' log
yields no slat. The same day the height was corrected: 106 5/16" had been set off a
5/8" ceiling at 107 1/2" and a +15/16" floor; the ceiling now resolves at 107" and the LVP at
+1.026", so the piece stood 0.34" into the gypsum with no check to say so. It is 105 11/16"
(slats 103 11/16"), 1/4" under the 105.97" clear. One 21-22" small-end x 10'-6" butt log (~205-225 bf gross Int'l 1/4") covers
the screen and the mantel; the posts need their own 10'+ log.

## Elm screen on 5/4 rough (2026-10-20)

The owner changed the slat stock to 5/4 rough American elm. Slats and the visible top
and bottom plates finish 1" x 2 1/2"; keeping one stock avoids a separate milling run
for the plates. Ceiling backing remains 2x framing. The 60 1/2" floor-to-ceiling screen
has 22 slats on its existing 2 3/4" pitch, now with 1 3/4" clear gaps. Its 106 5/16"
overall height leaves 104 5/16" slats between the two 1" plates. The symbol and cut
list now agree on plate thickness.

`elm-slat-5q` replaces `elm-slat-8q`. The milling schedule calls for 76.6 rough bf
(72.8 slats + 3.8 plates), before ~18.2 bf of extra slats to reject movers. Retain the
kiln-dry/rip/rest/dress sequence and hardwax oil on all faces. The mantel stays 12/4;
the floor plate still fixes only south of the flooring movement joint.

## Elm slats on 8/4, one piece (2026-10-18)

Research flagged that one-piece elm slats ripped from flat-sawn 12/4 may bow: elm's grain
interlocks, a rip releases stress, and the 1 1/4" gap shows any bow. Veneered MDF and
edge-banded ply were weighed and rejected. All four faces of a slat show, 2 1/2" means
stacking three or four sheets, banded edges chip at hip height, and MDF swells at the floor
joint and the counter. Red oak off 8/4 was considered and declined; the slats stay elm. The
stock is now 8/4: its 1 1/2" dressed thickness is the slat face, and the 2 1/2" depth is a rip.
Thinner stock dries faster and holds less stress. The straightness lever is milling:
kiln-dry, take rift sticks off the board edges, leave out the pith, rip oversize, rest, dress,
and mill ~25% extra to reject movers. The cleats are 1 1/2 x 2 1/2 off the same stock, so slats
are 3" shorter than the piece. `elm-slat-12q` became `elm-slat-8q`; the mantel stays 12/4 elm.
Elm is now one log short (`notes/wood_supply.md`).

## The dry-fire lane is required: ERV east, lane 6' high (2026-10-17)

The owner set the lane's minimum at 10 m by 6', and secondary to cost and structure. At
72" only `EQ-B-ERV`, its outdoor pair and its condensate stood in the lane, so the machine
slid east (to x=6'-8 5/8", y=29'-10"; `W-B-ESS-S` pushed it 8" south) and kept its 54"
height. Its two trunks got shorter, `DU-ERV-OA`/`-EA` gained a lane crossing at 78 1/2" AFF,
and `PR-B-CW-WH` and `PR-B-HW-TRUNK` stepped around the case. Static went 0.374 -> 0.369 in.
(207 cfm; `notes/erv_static_budget.md`).

The condensate no longer air-gaps over `FX-B-SAUNA-FD`: the owner wanted a sink, not the
sump or the sauna. It falls ~1.8"/ft to `FX-B-BATH-LAV`'s trap, entering the bath inside
`W-B-STR2`'s cavity. A west slot (x 15–40") was tried at length and abandoned: the NW
chase's riser row (y 403–411") boxed in the exhaust, and the bath sink is east of the
lane, so nothing west of it drains by gravity. Record: the dry-fire lane study.

## Red oak, not white oak: the species reassignment (2026-10-16)

The owner's large pile of "white oak" is red oak. Red oak is effectively unlimited and fine
for dry interior work, but its open pores give it no moisture resistance, and the bath-shelf
wet-room spec had leaned on white oak's closed ones.

- **The `oak-*` tags stayed** and took `species="red-oak"`: a retag would have reached
  prices, tasks and tests for no gain. `white-oak-8-4` was the exception and became `oak-8q`,
  because a tag that says white oak on red oak is a trap.
- **One look everywhere**: two-part A/B bleach, Bona NordicSeal, a waterborne topcoat
  (`#d6c9b3`). It gets close to the white-oak look; it does not buy moisture resistance.
  The painted mudroom shiplap takes a shellac primer and accepts (or grain-fills) the open
  grain under enamel.
- **Stools went to 5/4 (1"), mostly bought white oak.** Bought stock is no thicker than
  5/4. Locust in the wet rooms, ash in the living room (all five, matching the counters),
  cherry in the suite, red oak at two circulation windows, and owner cedar in the sauna,
  where density decides how hot the stool feels at 190 F. `plan/window_stools.py`.
- **Bath shelves are locust**, contingent on the owner's extra locust logs; cherry, then
  bought white oak, are one-line fallbacks.
- **Ash went to 6/4** (table and counters 1 1/4", the east stools 1 1/4" ash in place of 2"
  cherry). The 36" counter line did not move: the slab top derives from the host top, and
  the sub-top grew from 1/2" to 1 1/4". The counters take waterborne urethane to match the
  stools they meet; the table keeps hardwax oil.
- **Ash boards run to ~11"**, so `Material.max_board_width_in` was added: the counters are
  two-board panels, the table five, the stools two (quartered ash at 4-6").
- **The oak stairs were counted twice**: `framing_rows` billed the stair's own tread and
  riser members as 1 1/2" framing. ~136 rough bf of phantom oak; `stair_rows` now owns them.
- **Thickness by arithmetic, not eye.** Pantry shelves 6/4 (5/4 just misses L/360 gabled),
  study shelves 5/4, the walnut desk and leaf 5/4. `notes/pantry_climbable_shelving.md`.
- **The sauna is cut from the owner's basswood, aspen and willow**: basswood deck slats and
  wall liner, aspen bearers, a willow ceiling. About 100 bf short after defects
  (`notes/wood_supply.md`).
- **2026-10-18: the ceiling went to aspen and the bench frame to bought Douglas fir.** Willow
  is weak and warp-prone, and aspen is a classic sauna board. The bearers are exactly a stock
  2x4, and nothing touches the frame, so it is bought KD fir (pitch heat-set) and comes off
  the mill order. Willow is out of the sauna. That leaves ~120 bf short of owner stock.
- **2026-10-18: no liner behind the shower tile, and the inside casing is cedar.** The splash
  already came off the mill order; now the priced liner nets it too (45 SF), by an engine
  rule that also drops the gypsum behind both bath surrounds (95 SF). The casing stays: it
  covers the liner's end at the jamb. It is the stool's cool cedar now, not locust, because
  hands touch it; the base stays locust at the wet floor. +10 bf cedar, -10 bf locust.

## Living room east wall rework (2026-10-16)

The owners asked for four things on the living room's east wall. The fireplace and its two
flanking windows move south so the group sits on the LVP. The two windows north of it become
one picture window on the dining table. Three woods change. And Oksana asked for a
floor-to-ceiling elm slat partition at the north end of the LVP.

- **Fireplace group, 16" south.** The brick centre went 8'-8" -> 7'-4"; E1 4'-0", E2 10'-8".
  A whole module keeps every grid-locked station: the brick stays on a bay centre, the two
  joist pockets stay on joists (005/006 at 80"/96"), and the niche kings stay on the module
  (64"/112"). The trio's ROs span 2'-10 1/2"..11'-9 1/2", about 7" north of the LVP's
  centre. **32" was rejected**: E1's RO would stand 18 1/2" off the SE corner and lose the
  corner's bracing return. The sofa, coffee table, armchairs, floor box, mantel,
  `ED-M-FIRE-RC` and `SL-S-FIRE` moved with it. The fig moved 13" east and 2" south off
  the south armchair. RC4 was retired: E1's new RO took its station, and RC13 plus RC17
  still cover the south slab within 24".
- **`WIN-M-DINING-E`.** A 63"x48" fixed unit (`WT-6348-FIX`) at y=18'-0" replaces E3 and
  EAST-MID. 63" is the width nearest the owner's ~60" that centres on the table at a bay
  centre. Any RO from 62 1/2" to 78 1/2" there breaks 4 studs, and a 59" RO is only legal
  8" off the table. The 27" bearing cap stays house-wide, so this window takes one named
  suppression. The header is a **2-ply 9 1/2" LVL read off Boise's VERSA-LAM 1.7 2650 header
  table** (`notes/dining_window_header.md`). That needed the engine to let a `Window` carry
  `header_spec` + `published_span`, and `structural.header_prescriptive` to grade a <=8'
  opening that authors both. RC15 landed in the new RO, so it and RC3 moved into the 43" pier
  (152"/179") and everything but ~31" of slab under the glass stays within 24" of a
  receptacle. That stretch is open; a listed countertop pop-up is the candidate. `BWL-W-A-E1` is re-measured to three panels, 19'-3" against 12.56'.
- **Woods.** The counters are ash (`ash-counter-12q`, 2" off 12/4, straight eased edge),
  to match the table. The stools on E1, E2 and the dining window are black cherry
  (`cherry-stool-12q`). The mantel is American elm (`FT-MANTEL-ELM-46`, `elm-mantel-12q`).
  `live-edge-white-oak`, `oak-stool-12q` and `walnut-mantel-12q` are deleted.
- **Banks.** The banks were re-composed round the new brick: south is a 4 1/8" filler, a B18
  and the E1 B36; north is the E2 B36, three B36, a B15 and a 1" filler.
- **Slat partition.** At y=13'-0", over the flush LVP/coated-concrete movement joint, 60 1/2"
  out from the gwb. A 16 1/2" piece stands on the counter's full depth and a 44" piece on the
  floor, both whole 2 3/4" pitches so the rhythm runs on. Heights come off the resolved
  ceiling underside, 8'-11 1/2" over the datum, less 1/4" to scribe; the plan's 9'-0 1/8"
  was the top of the board. The resolved counter is 16 1/2" deep, not the 16 1/4" estimated.
  New engine symbol `slat-partition`. The owner may split the cabinet run instead later.

Upstairs is unchanged on the owner's call, and `WIN-S-STUDY3` stays at 5'-4".

## Flashing review: the 3D against the specs (2026-10-16)

Measuring the 2026-10-15 flashing against `notes/opening_flashing_spec.md` and the outie
detail found three kinds of problem. Some of the 3D was wrong, some of the model contradicted
the spec, and some spec gaps only showed once the model drew them. Fixed:

- **Geometry.** Outie membranes were drawn inside the plywood buck; they now lie on its face.
  The pans now slope on a tapered shim and back-dam strip. The head used a course height as
  its plan reach and was 1-1/2" short of WIN-G-N1's casing; it now runs 1" past each casing
  end, with end dams. The stem Z was an L and now has its back leg. D-G-OVERHEAD's membrane
  ran 22" below the wall. The 2D detail and the 3D now read one config.
- **Model against spec.** The 2026-10-15 entry said door pans "discharge outward". The model
  stopped them at the mount plane, behind the cladding, because it applied the window rule to
  doors. Door pans now run past the cladding. The head metal was `aluminum`, which was not
  even a catalog material. It is now `metal-dark-exterior` steel, as spec §4 always said
  (owner). The vent-gap outlet is what's built, so the prose changed and the geometry did
  not (owner). TR-SG-WRB-FLASH "tucked into the house WRB", but there is no WRB; it is now
  two pieces across the movement gap.
- **Spec gaps closed in the notes.** Strip-in over the head upstand, an unsealed sill flange,
  1/4"/ft minimum, tape under TR-BW-SCREEN-CAP (billed), and the garage and court openings
  (spec §7, §8). D-B-SUNKEN and WIN-B-SAUNA stay unmodelled and are named by
  `integrity.opening_flashing_coverage`. The overhead door's membrane got a price row.

Not done: `siding:flashing` still includes wall corners and roof corner trim (owner's call).

## Flashing geometry and the west-screen sill cap (2026-10-15)

The exposed surface selected for capping is SB-BW-BAND's 2×6 sill above W-BW-SCREEN,
rather than the bearing joint at the wall's +4′-0″ top. TR-BW-SCREEN-CAP falls west over
the corrugated face, fitted around existing wood and connectors without moving them.
Exterior windows and doors now show their heads and concealed membrane/pan surfaces in
3D and exports, including the outie sill's discharge behind the cladding. One Flashing
control hides or isolates the pieces across their existing trades. The screen cap bills
once; opening geometry uses the existing allowances and trim-inclusive rates. See
[the modeling basis and limits](notes/flashing_model.md) for dimensions and the distinction
between modeled cutouts and fabrication/penetration details.

**2026-11-20: the cap retired (owner).** A cap pierced round the brace feet, post and KBS1Z
plates can't be put on after framing, and every cut-out is a joint that holds water against
the wood. The sill is now bare KDAT under the house's oil finish (M4 on cut feet), its butyl
dropped; `TR-BW-SCREEN-TOP`, a PVDF aluminium counter section with a 1" upstand on the sill's
west face, covers only the west ZIP + corrugated top, where nothing passes through. The
engine's `fit_to_brace_sill` fitted cap went with it. `integrity.drip_flashing_back_side` now
reads a wall host's axis, so a lone cladding-top drip is graded rather than UNKNOWN.

## Shared Trex Enhance Basics on entry, porch and service stair (2026-10-15)

The main library now names Trex Enhance Basics at actual 0.94 inch thickness. FS-BW-FLOOR
keeps its 0'-0 walking surface and its wood/support stack rises 0.06 inch; FS-SG-PORCH
keeps the framing datum and finishes at +0.94 inch, with guard and porch-stair arrival
following it. ST-G-SERVICE gets four composite tread assemblies on five KDAT stringers,
each on a stainless stem seat, retaining five 6.8 inch rises and its existing footprint.
Both decks and the service treads use 316 stainless face screws; stepped stringer cuts
get quantified butyl tape. The door rough sill and cripple remain KDAT under the drained
pan. See notes/composite_decking.md for cuts, fastening and purchasing scope.

## W-M-STRW becomes storage: oak courses, a bench, a KDAT plate (2026-10-14)

- **The sole plate stays, so the LVP cannot run flush.** A bearing wall needs a nominal 2x
  bottom plate (IRC R602.3.4), and it stands ~1 1/4" above the LVP in every open bay. The
  plate is KDAT southern pine with HDG or stainless fasteners (R317.3), because boots drip
  snowmelt onto it. The engine gained `FramingSpec.sole_plate_material_ref` to say so; it
  bills on the existing `2x6:kdat` row.
- **Gypsum moved up from 6' to 7'.** Three 8/4 white-oak courses fill the bays: the 7' cap,
  a 6' shelf (a 12" cubby under the cap), and a support course for `FURN-M-STRW-BENCH`, a
  notched oak 2x10 with its seat at 18". Custom-milled framing now reaches `haus millwork`
  (`takeoff/hardwood_framing.py`). `advisory.wall_backing_present` reads an in-line blocking
  course at the mount height as backing, which is what carries the bench.
- **The switches left W-M-STRW**: below 7' that face is open bays and has no surface for a
  box. `W-M-MECH-E`'s east face was rejected because the open `D-M-ENTRY` leaf parks 3.6"
  off it. They are a 3-gang plate on `W-M-MECH-S`, latch side of `D-M-MECH`.
- **`D-M-MECH` moved 8" west (2'-9" -> 2'-1"), not the 6" first planned.** At 2'-3" the
  king left the 16" module stud at x=64" standing in the bay, leaving 3 1/4" and 4" bays,
  and no 3-gang box fits either. Reversing `W-M-MECH-S` (east to west) lays its module out
  from the east end. At 2'-1" that is also the module station, so the door cuts one stud,
  not two, and `structural.door_framing_module` passes. The bay is 10 3/4" clear. The
  hinge clears `FURN-M-MUD-BENCH` by 7/8"; any further west and the leaf hits it.

## Study chairs are IKEA LYCKAN cantilever chairs (2026-10-14)

- `FURN-S-STUDY-CHAIR1`/`CHAIR2` (the chess-table pair) retype from `FURN-DINING-CHAIR` to
  `FURN-CANTILEVER-CHAIR`, a generic library type (`library/placeables/cantilever_chair.py`)
  whose envelope is the IKEA LYCKAN, birch veneer (item 005.691.91): 17 3/4 x 20 1/8 x 32 5/8"
  with an 18 1/8" seat, $140 each, `prices.toml` row `2 ea`. The tags and positions are kept.
- The chess table's chair-use zone now accepts `FURN-CANTILEVER-CHAIR` as well as
  `FURN-DINING-CHAIR`; without it the chairs drop out of the table's placement group
  (`test_moved_study_chairs_still_drag_with_the_table`).
- 3D: `model/placeable_symbols/_cantilever_chair.py`. Each side is one bent member (front
  spring to the seat arm, rear leg, back post) on a plywood seat shell, a back panel and a
  steel cross rail. The product page names the cantilever and the materials but not the
  joinery, so the member path is illustrative, not measured.
- `FURN-DINING-CHAIR` drops to 8 placements in the price row (the attic pair stays).

## Living-room hammock chair removed (2026-10-14)

- `FURN-M-HAMMOCK` and its `HA-M-HAMMOCK` suspension anchor are gone from the plan
  (`plan/living_hammock.py` deleted, with its manifest line). The anchor's derived LVL
  upgrade on FS-S-EAST line 003 went with it, so that joist line is as authored again.
- The room's south wall is empty where the chair hung. The media console it replaced
  (`FURN-M-MEDIA`) stays retired; nothing replaces it.
- Kept in the library for a later hung seat: `FURN-HAMMOCK-CHAIR-MEDIUM` and the hanging
  daybed types (`library/placeables/hanging_seats.py`), the suspension model, the derived
  joist-line logic (`resolve/suspension_anchors.py`), the hardware rows, and the
  `structural.suspension_anchor` check. `hanging_seat_impact_factor` stays in
  `preferences.toml` for the check.
- Priced rows for the removed items were dropped from `prices.toml` (`3-S-5`,
  `SADDLE-3.5-2x58`, `FURN-HAMMOCK-CHAIR-MEDIUM`). Re-price them if the chair returns.
- `notes/hanging_seat_anchor.md` stays as the hand basis for the library's math.

## Required dry-fire lane through D-B-FURN (2026-10-14)

Implemented the fallback from the dry-fire lane study: a required finite reservation,
27.5" wide and 80" high, from the target face at y13" to y352". Its usable length is
8.6106 m; the earlier 8.74 m figure included space behind the target. The machine and
outdoor hoods stay at their existing stations. Westward relocation conflicts with panel
working space; the tested eastward layouts did not establish zero route refusals, and
the rotated supply alternative delivered only about 204 cfm against the 205 cfm gate.
`notes/dry_fire_route_comparison.md` records the search limits and candidate geometry.

Lifted the main drain/cleanout and their arriving branch profiles, rerouted condensate
through the clear W-B-CW3 bay, lifted three duct crossings, and moved the hot trunk east
of the lifted ducts. The return trunk also needs its low crossing north of y352"; the
original fallback study overlooked that obstruction. The backflow body is at the
owner-confirmed entry station, 36" AFF. Its hydrant branch order remains unresolved
and must be settled before installation; geometry alone does not prove protection.
The lane check admits only the named door exception; the door must be held open.

## Study bookcase door is a flush mount in its framing (2026-10-14)

Supersedes the four-board bridge below. The engine hung the Murphy cabinet proud of
W-A-SN, back on the wall axis and front 5 7/8" into the study. Its east 3 1/2" stood over
`FO-A-STAIR` with no support. Murphy's pre-hung flush-mount sheet says otherwise: the
4 9/16" jamb sits tight to the drywall, the face frame is flush with the shelf-side wall, the
body protrudes 3 3/4" on the swing side, and in-swing casing is applied wall trim lapping the
face frame 1/2". The 38x82 RO (nominal + 2") and 2x4 jamb packs were already right, so no
framing moved. The cabinet now runs y 105 5/8..113 7/8", between the jambs. The house's oak
casing (TRIM-STANDARD) is derived on the study face, and one 6 1/2 x 60 x 3/4" oak infill in
the casing plane closes the east leg to the filler. The factory casing ships unused. Open:
`ED-A-STUDY-SW` sits under the east leg (`advisory.trim_device_clash`), and there is no free
stud bay beside the door. See `notes/study_bookcase_bridge.md`.

## Study door casing joins the fixed bookcase in oak (2026-10-13)

Added a stationary 60"-high oak cover across the 5 5/8" casing-to-filler gap and the
5 7/8" depth step. A 5 1/2" front leaves a 1/8" reveal beside the factory casing; two
returns and an inset cap close it to the fixed shelves. The door, shelf run and stair-pocket
partitions stay in place. Four individually modeled boards use owner-stock 4/4 oak dressed
to 3/4", matching `oak-trim`. The separate planning allowance is $120-300 labour plus
$0-50 incidentals. `MW-STANDARD.board_furniture_refs` includes all four pieces in the
millwork schedule as 4/4 oak S4S, totaling 8.6 rough board feet. Cut sizes follow the modeled
boards and fabrication prices remain in placeables. See `notes/study_bookcase_bridge.md`
for cuts and field-fitting limits.

## Sill plates on concrete are plain PT, not KDAT (2026-10-13)

Every `CR-CONC-TO-FRAMED-SILL` plate — the garage walls on the ICF stem, the basement's framed
walls on the foundation walls and the partitions on the slab — is `pt-syp`. R317.1 asks for
treated; the wall's load and anchors keep the plate from warping, so KDAT is not needed. KDAT
stays where a stick is exposed or unloaded (girts, deck framing, D-G-SERVICE's rough sill).

## D-G-SERVICE's rough sill: KDAT under a sloped pan (2026-10-13)

The outswing left `W-G-S` `sill-0`, the door's 2x6 rough sill, in untreated SPF with its top
flush with the deck boards and no pan specified. It is now KDAT, along with its cripple
(`FramingSpec.exterior_door_sill_material_ref` on GARAGE_WALL_2X6). Both exterior swing doors
take a sloped, back-dammed pan (`notes/opening_flashing_spec.md` §6), billed as
`envelope-door-sill-pans` and closing the gap that note recorded.

Dropping the deck 1" was weighed and declined: it re-levels the deck under D-M-ENTRY as well.
Raising the door 1" would spend the header's last inch.

## Garage service door swings out; the interior landing goes (2026-10-13)

D-G-SERVICE now swings OUT onto the north-entry deck. It is hinged on the west jamb, so the
open leaf parks along W-BW-SCREEN, and it has a closer with hold-open. Because no door swings
over the stairs, IRC 2018 R311.7.6's exception for an interior flight in an enclosed garage
waives the top landing. MN 1309.0010 adopts that edition, and 1309.0311 leaves R311.7.6
unamended (both read on revisor.mn.gov). MN's R311.7.1.1 brings garage stairs INTO R311.7, so
the exception has to carry the case by itself. Whether R311.3 reaches the garage's own door
(R311.1 scopes R311 to dwellings) is an AHJ confirmation item: see
`notes/garage_service_door_outswing.md` §1.

Removed: FS-BW-GARAGE, BM-BW-FC, BM-BW-LAND-HDR, PT-BW-IC/-IE and their unanchored ABU44s,
CN-BW-HGR-FC/-FE, RL-BW-GARAGE-E, and the stem tie line (4 HL35HDG on tie blocks, with a
Titen HD into the ICF). Their uids are retired.

What replaced them:
- ST-G-SERVICE moved 3'-4 1/4" south and rises five risers to the threshold. Its stringer
  heads seat on the W-G-S stem core on stainless shims (CN-G-STR-SEAT-W/-E).
- BM-BW-FE is a short 3-ply edge beam, seat to seat.
- Deck tie line 1 is two 3 ga HL43HDG from FE's tip into W-G-S. `deck_tie/FS-BW-FLOOR`
  went from 0.966 to 0.778 (`north_entry_piers.md` §10h).
- The rail and its backing were re-stationed, ED-G-SW dropped to 76", and ED-G-LT3 moved over
  the flight.

Engine changes:
- New rule `code.R311_7_6_door_at_stair_head`.
- A raised door threshold now gets a rough sill.
- A BEARING_STANDOFF seat pardons a stringer end in masonry.
- HL43HDG is catalogued with its geometry.
- The deck-tie leg plane follows the member axis (basis 5).

**Cost** (`haus takeoff`, construction total low/high): **+$70 / +$167**, from
$862,326 / $1,736,941 to $862,396 / $1,737,108. The structure alone saves $430 / $833, with
HL43HDG priced at $30–45 each. The new `finish-door-closer-hold-open` allowance
($500–1,000 installed) more than spends that.

## Stair/storage hallway L corner (2026-10-13)

Removed W-M-STRW2 and its free-end node N-M-STR1 to clear the hallway. W-M-STRW now
meets W-M-STOS2 as an L; the slight hallway jog is intentional. Both stairs' widths,
treads, start/finish positions and both opening outlines are unchanged.

W-M-STRW owns the L. STOS2 is a partition whose plates sit 5/8" low for the deflection
gap, so it butts with no top-plate lap; when it owned the corner, the two walls' plates
crossed in the corner square and W-M-STRW's cap stopped short. W-M-STRW's double top plate
now runs to STOS2's south face.

FO-S-STAIR's west edge declares only W-M-STRW. Its southern gap takes one 7 3/4", two-ply
11 7/8" LVL inside FS-S-WEST's floor band, hung from the southern trimmer and seated on
W-M-STRW's top plate, 1 5/8" clear of the next truss, which keeps its full bearing. The
squash block under W-M-STRW's end bay is kept (bearing blocks now follow any overlap of a
wall above, not only a bay's midpoint).

RL-M-HANDRAIL-W stops at y=26'-5 3/4" and returns square on a stock elbow; its flange lands
on W-M-STRW's end and corner studs, so BK-M-STRW2-RAIL-TOP is retired. The owner chose
this over extending into the open hall: the rail ends 3 1/8" short of the top nosing
(notes/titanium_handrail_backsplash.md §3). An offset fitting reaching the old end point
was tried the same day and rejected: no stock part, and the tube met its flange at 22°.

## Sauna lying bench and window-side reading place (2026-10-11)

Owner approved a 78 × 28-inch west upper bench at 42 AFF, an independent 24-inch foot
platform and south reading deck, and a 12-inch step. The old tiered symbol forced lower
height to half the upper; separate open-frame symbols now represent 42/24 correctly.
A removable armless recliner faces east with its back west and daylight alongside. Its
wood and segmented 4-inch linen/wool pad share a bent profile and mounting datum, with
adjustable neck/lumbar cushions. Four-person capacity is three upper plus one on the south
lower deck after removing the recliner/pad, including supported legs, rather than counting
empty bench length alone. The finished ceiling is 82 13/16 AFF, not 90 inches.

Shower/heater stay; low lighting is rehosted on 16-inch framing rails (29.17 W / 36.46 W
sizing load on the existing 60 W driver). The drain retains removable deck access; a flush
cleanout cap moves into the aisle to keep the new foot deck from hiding it. All six seating
types are priced planning allowances. Hot-sauna qualification of the complete mattress
and a one-hour cool/dry full-size fit trial remain fabrication gates. The US heater manual
also requires a softwood fence, included in the joinery fabrication scope. Dimensions,
occupied layouts, listing checks and acceptance details: `notes/sauna_seating.md`.

Review added transverse deck bearers, connected low rail stretchers and inclined recliner
stringers. The heat-pump condensate riser moved into the north-wall cavity to avoid piercing
the foot deck; the ERV outlet extends onto the grate. Both remain at 9 inches AFF. Tests now
check member connectivity, pipe clearance, padded adjustment envelopes and mattress joints.

## Second-storey study supply on the soffit side (2026-10-04)

Owner approved replacing `REG-S-HP-STUDY2`'s ceiling terminal with an east-facing
8x6 double-deflection grille near SF-S-DUCT's south end, at y=3'-7 1/2". A drawn 6"
round boot tees off DU-S-HP-SOUTH-RISE at its 99 1/8" centreline between the
framing rails. Study flow stays 75 cfm; the upper bay now carries 175 cfm.
DU-S-HP-SOUTH ends at the x=19'-6" riser, removing another 3'-2" of 10x6 duct
while adding 2'-0" of 6" round boot. Grille selection, aiming and final
balancing are documented in `notes/system1_study_supply.md`.

## Dining table centred on the 18-foot line (2026-10-05)

Moved `FURN-M-DINING` north so its centre is at y=18'-0". The six side chairs move with
it, keeping their rows 34" either side of the table centre. The pendant and the 58.0 ft2
radiant zone move to the same centreline; the zone remains fully within the concrete deck.

## Attic study supply beneath the desk (2026-10-04)

Moved `REG-A-HP-STUDY` from (25'-0", 3'-4") under the table to
(18'-10", 3'-4") under the desk near the centreline wall, per owner request.
The 12x6 floor grille rotates 90° to clear the desk chair and remains in the
same joist bay with a straight boot. `DU-S-HP-SOUTH` now ends at x=22'-8"
for the second-storey study terminal, saving 2'-4" of duct. Attic supply
remains 100 cfm; the east arm carries 75 cfm and the west arm initially 175 cfm.

## Living east wall: uniform 18-inch doors (2026-10-04)

Owner requested replacing the B30, two B15 and B12 south of PANTRY-S2 with two B36:
30 + 15 + 15 + 12 = 72 = 2 × 36 inches. The north bank is now four consecutive B36
at y=127 1/4–271 1/4; the retained B36-MID shifts south to close the run. The south
bank's two B36 remain. All six specify paired nominal 18x30 VOXTORP doors and shelves
(IKEA 594.631.16), superseding the living MAXIMERA notes and 12-inch wall-frame/plinth.
Keep the fireplace panels, south scribe, 144 5/8-inch north oak slab, window centres,
1/8-inch sealed joint and PANTRY-S2 fixed. The regular door rhythm takes precedence
over centring individual cabinets below E3 and EAST-MID. Quantities and prices follow
six configured door/shelf bases; removed narrow-frame/plinth price rows are retired.

## East wall: BESTA -> SEKTION, carousel corners, SEKTION peninsula (2026-10-02)

The eight BESTA units (16 1/2" deep, 29 3/4" top) did not match the kitchen and left two
defects beside it: `FURN-M-KIT-N4`'s front 80% blocked by `FURN-M-KIT-E2` at 1 3/8", and the
peninsula as one opaque `CASE-PENINSULA-120`. Owner decisions: 36" counters in the living
room, stool top = counter top, 15"-deep bases, carousels at NE and at the peninsula corner,
no SE wrap, knee 15" -> ~10", 2" white oak slabs.

- **Composition by search, not by guess.** 2xB36 / B36-B30-B30-B36 put a joint 3 1/4" off
  E1's centre. The chosen split centres B30s on E1/E2 (1/4" off) and mirrors about the brick.
- **The sill came out 34", not the planned ~36".** The stool sits on the frame's lower rail
  (sill + 2.953"), and the slab top is 36 15/16" above datum. Heads rose 2", not 4", so the
  east row does NOT share the second storey's 7'-0" head line; it is 2" under.
- **Four north-bank receptacles, not three.** Three close only with boxes <= 2 1/2" off the RO
  edges, which is where the king/jack packs stand (and stud-004 is at 192"). In the bays the
  span is 99" against 96". Four boxes in bays keep cased reveals possible.
- **Engine.** `SEKT-CORNER-B38` (L footprint), `SEKT-B*-D15`, `SEKT-W36-30`, a `corner-base`
  symbol; countertops honour an L host and gained `cantilever_side` and an over-long `length`
  (split into `resolve/countertops.py`); `electrical.island_receptacle` now judges RUNS — per
  box, the peninsula's three bases read as islands although the run is wall-attached.
- **Backing.** `BK-M-E1-MIXER` dropped 34" -> 31 1/2" to catch the base suspension rail too.
  `BK-M-E1-ROD` stays at 82": it also carries the 83 1/2" stacker rail, and covers the rods at 86".

## Hall-bath toilet centres under the west window (2026-10-02)

`FX-S-BATH1-WC` moved 12 1/2" north, from y=363 1/2" to y=376", matching
`WIN-S-BATH-W`'s resolved centre. The tub is 18 1/2" from the toilet centreline, the
SEKTION fronts are 29.74" south, and the vanity leaves 59.78" in front of the bowl.
These exceed UPC 402.5's 15" side and 24" front clearances.

The flange's 3.5" drain envelope clears the next truss bay's faces by 4 1/2".
`PR-M-S-BATH1-WC-DRAIN`'s bend follows it to y=372.32", with its invert lowered to
116.75" and the next invert to 116" to hold 1/4"/ft. The existing closet-ceiling
penetration and stack inlet remain. Crossings pass the model's provisional truss layout;
the fabricator's panel drawing remains the authority for the eventual web openings.

`FH-S-BATH1`'s toilet keepout moved with the bowl, retaining 26.82 ft2, the 338 W
DHEHK12027 cable, 2" from the fixture and over 7" from its drain. Targeted regression
tests pass; the full unsuppressed house check introduces no new failures.

## W-M-BDN1 returns to the plain partition (2026-09-30)

`W-M-BDN1` changed from `INT_2X4_RC` back to `INT_2X4_PARTITION`. The ensuite is used by
the occupants of the adjoining bedroom, so the channel's acoustic benefit did not justify
the 1/2" face step where BDN1 meets `W-M-BDN2`. Removing the channel restores a symmetric
section and leaves the bathroom face in place for the shower, vanity, floor-heat stat and
switch. The 3 1/2" cavity still carries the 3/4" PEX riser. The bedroom/bath wall is again
uninsulated, with the plain preset's published STC 34.

## Two 36-inch pocket doors (2026-09-30)

`D-B-BATH` now slides south from `W-B-BA-E` into `W-B-HALL-W`. Their wall assemblies differ
in stud layout but have the same 2x6 layer section. The pocket resolver now carries a leaf
across such a node and replaces the studs along its travel. The bathroom's supply, vent,
fixture wall references, and grab-bar backing were moved or shortened to clear that cavity.
The gym ERV duct rises over the bath pocket's header, then drops before the gym door header.

Both this door and `D-M-LAUN` use 36-inch leaves. The laundry opening moved to
x=9'-1"..12'-1", placing the washer and utility tub center lines within it. The tub keeps
25.05 inches of space in front to the doorway after the HS3/HS4 northward alignment,
so its drain, water, and dryer-condensate
receptor remain. The hardware schedule uses the 2x6 Johnson 1560 frame for the bath and
the 2x4 Johnson 1500PF frame for laundry.

## Site and the four structures

### North-entry canopy and W-BW-SCREEN: record cleanup, 2026-11-14

The oracle notes (`canopy_garage_diaphragm.md`, `canopy_west_band.md`,
`north_entry_canopy_lateral.md`, `north_entry_structure.md`, `north_entry_piers.md` §2a/§10)
now state the current design only. What they used to narrate, in one line each:

- 2026-09-10/11: canopy made freestanding on its own piers; fourth truss dropped; landing cut
  to one tier of beams.
- 2026-09-29: east posts pinned and the canopy delivers into the garage; the fixed cast
  columns survive only as the `cast` variant.
- 2026-09-30: 3-ply 2x12 headers became 5-1/2" x 11-7/8" glulam; ABU66SS / CCQ46 / AB-058
  became ACE6Z + cast-in CBSTQ66Z-SDS2 in 14" piers.
- 2026-10-04 to 10-26, the band: CS16 X-straps, then a 45 degree slat chevron, then a 4x6
  knee, then one corner-to-corner 6x6 per bay (built). Ridge strap JOINT-4 retired 10-06.
- 2026-10-08: standard-heel trusses dropped both roofs 5.75".
- 2026-10-14 to 10-28: header tails and paired AC6Z, then hoods, then flush 65-1/4" headers.
- 2026-10-31 (decision #108): headers on the garage truss lines, one truss, heel at the
  outside face of bearing; wind rebased to q_h 18.149 / p 16.661 psf; delivered 670.77 lb
  E-W, 1,034.49 lb N-S; collector blocks 2-2x10 to 2-2x8.
- 2026-09-21 to 10-13, the landing tie: HGAM10 stem tie, then HL35 with anchors, then the
  wood-to-wood HL33/HL43 pair.
- 2026-09-11 to 11-10, the screen's east face: 5/8" 303 ply, thin brick, metal cassettes
  (one day), white 3/4" MDO; studs moved 1" west flush with the chords.
- 2026-11-14 (owner): east face stays MDO; the double envelope stays (garage path and screen
  each at 100% of N-S), so relaxing the screen's 4" edge nailing is declined. Joint W of the
  landing tie corrected onto the stud face (it still carried the retired 5/8" ply): 0.800 to
  0.794.
- 2026-11-14 (owner), the screen detail: the MDO stops at the north chord post (panel 4 and
  nailer -5 retired; the HL33 garage ties sat under it), and the lower 6x6 timber is framed
  in like a stud, four S10ACN through each plate into its ends. Bent A35Z did not fit the
  1/8" gaps; SDWS screws into end grain are outside ER-192. Wall 39.23 to 37.53 plf.

### North entry, 2026-09-10 record (moved from CLAUDE.md 2026-11-14)

Superseded in detail: ABU66SS bases, cast east columns, seven straps, the 303 MDO east ply and the three bearing planes are all gone. Kept for the reasoning.

- **The north entry is engineered, not schematic** (2026-09-10; its column, header, base and west-screen details are superseded by **Current canopy, 2026-09-30** above — read that bullet first, this one for the history). `RF-BW-CANOPY` spans 24' between `BM-BW-RW`/`-RE`, which top out at +7'-4" — the garage plate — so the two roof planes are ONE plane; change either and they step apart. **The canopy is freestanding and braces itself — for GRAVITY and for the N-S case, which is what that word covers since 2026-09-22.** Its E-W reaction at the NORTH line has no canopy member to land on (the fourth truss was dropped), so it is collected by the seven `LSTA24` straps into `RF-GARAGE`'s own gable truss: 411 lb over 24'-0" = 17.1 plf, 58.7 lb per strap against ESR-2105's 1,235 lb, d/c 0.048, graded on `lateral_system/RF-BW-CANOPY` (`notes/north_entry_canopy_lateral.md` §8e). Nominal, and a real crossing. The WEST header lands on two 6x6 KDAT columns (`PT-BW-CW`/`-CNW`) on `ABU66SS` stainless bases; the EAST header lands on `PT-BW-RE`/`-RNE`, which are **12" cast concrete columns running unbroken from footing to header soffit, fixed at the base** — the east lateral system, and the reason that joint is a shim pack plus a cast-in `HETA20Z` tie pair and never a post cap. The west side is braced by `W-BW-SCREEN`, a sheathed KDAT 2x4 panel deck-to-+4'-0" that is ALSO the guard and the closure over the deck framing. **Its two faces are not the same** (2026-09-11): WEST is 5/8" CDX under 7/8" `corrugated-panel-24` and carries the shear ALONE; EAST is one 5/8" APA Rated Siding 303 MDO panel doing shear and finish together, uncounted, because that face stands under the canopy roof and is a finish problem rather than a weather one. It carries `alignment=face("stud-ext", offset=inch(-1.75))` so the 2x4s stay centred on the `PT-BW-CW`/`-CNW` line at x=6'-0" — without it the stack re-centres and the west corrugated face leaves the plane it shares with the garage panel, **which since 2026-09-12 is the whole of the reason**. The six `structural.member_interference` FAILs recorded here were the offset's stated purpose and were a misreading: 7/16" was just the first value clearing `interference_tolerance_in`, and the real clash was all three plate courses running THROUGH both 6x6s, hidden by `_butt_joint`'s centroid-point reading of a column. Both columns now carry `within_wall="W-BW-SCREEN"` and the solver cuts the plates flush at their faces (3 plates become 9; 7 1/2" / 54 1/4" / 6 1/8"), so no plate/column pair is left to report. **`W-BW-SCREEN-SKIRT`** carries that west sheet 13 1/2" further down over the sill, the seat beams and the two `ABU66SS` bases, stopping 1" ABOVE the pier tops — the bottom edge is OPEN and must stay open, it is how the flutes drain and the column bases dry. It is a second element with its own node pair, not a lower base on the panel, because a wall's layers cannot run below its base and its sole plate would land on the piers in the seat beams. `SB-BW-BAND` is the 2'-4 1/8" knee-braced band above it and `RL-BW-SCREEN` is retired. **The garage joint is a TIE, not the lateral system** — seven `LSTA24` straps at 4'-0" o.c. (`CN-BW-JOINT-*`) make the shared sheathing a drawn connection, and the two roofs move together; the only movement joint is at the HOUSE end. The record said the opposite until this revision, in the same file that required that plane to move. Every truss ties to its header with a stainless `H2.5ASS` at both ends (`CN-BW-TRTIE-*`), authored rather than derived. Both canopy eaves carry the garage's fascia and a CONTINUOUS trough falling north to `TR-G-LEADER-E`/`-W` — no leader at the south end (it would discharge onto the tiers) and no soffit (no wall to die into, and no vented attic to feed). **SIX cast piers on THREE bearing planes and the split matters** (it was two until 2026-09-20): `PT-BW-W`/`-E` bottom at −9'-9 7/16" with the house footing ten inches away, so **cast them in the open basement excavation or they undermine it**; `PT-BW-GW`/`-GE` bottom at −7'-0", coplanar with the garage strip footings, and are cast with the garage foundation; and the two ROOF columns `PT-BW-RE`/`-RNE` left both planes for a common one of their own — pad tops at **−10'-2"**, bottoms at −11'-2" — because that is what IBC 1807.3.2.1 needs and it only works if they move together (`north_entry_frame.ROOF_COLUMN_BASE_FT`, `notes/entry_column_base_fixity.md` §6a). Each of those two carries its own sequencing note: house side the pad goes 1'-4 9/16" below `FT-B-N1`..`-N4` about 7/8" away in plan, garage side 3'-2" below the stone strip it laps. **No member in this house claims IBC §1806.3.4** (2026-09-20, `column_base` basis 4): every north-entry pad is monolithic with its shaft and doweled into it, so embedment runs to the pad BOTTOM, and `PT-BW-GW`/`-GE` pass on Table 1806.2's own S1 at 4.50' against 4.33'/4.39' (d/c 0.96/0.98). The owner's isolated-pole claim they carried that morning bought nothing after that and was withdrawn (`notes/entry_column_base_fixity.md` §6e, §9). **Deepening was never the lever here and the reason is the hydrant**: a deeper `PD-BW-GE` lands inside `PR-G-HYDRANT-CW`'s influence cone. Nothing here names a `W-B-*` or a `W-G-*` tag. **The landing has ONE tier of beams**: two east-west seat beams on the piers with 2x8 joists running north-south straight on them; `BM-BW-FW` is deleted, and `BM-BW-FE` (3-ply, the east edge beam on the RO jamb line) sits in the joist plane between the seat beams; since 2026-10-13 nothing crosses the stem into the garage. `W-BW-SCREEN` is filed on the **garage** storey, with the canopy roof it braces — on `main` it joined the house's braced wall lines and its dimension chain. See notes/north_entry_structure.md and notes/north_entry_piers.md. (→ DESIGN-LOG.md, "Site and the four structures")

### Canopy headers end flush on their posts; tails and hoods reverted (2026-10-28)

The 10-14 west and 10-26 east tails (8⅞″ past both post centres, 77½″ headers on paired
AC6Z) put the south end grain 5½″ past the deck edge in open air, 1⅞″ from the house
cladding. That forced ventilated metal hoods, separate roof aprons, a break in the rake trim
and five open fabrication-release items. The north tails butted the garage sheathing
through a notch in its cladding.

Three options were weighed: (A) shorten both ends, (B) shorten the south and run the beams
into the garage, (C) keep the tails and hoods. **A was chosen.** Both headers now run post
face to post face, 65¼″, on ACE6Z end caps at all four heads. The roof plane does not move;
the bearing run is inset ¾″ at the south so truss 1 bears its full 1½″. From 09-30 to
10-26 the east header ended at the post face with truss 1 centred on that face, so it had
only ¾″ of bearing, and nothing flagged it. A test pins the fix now.

- **Why A.** Every beam end sits under roof cover with open air at both ends: 8″ to the
  house, 5¼″ to the garage cladding. That air drains and ventilates, the ends can be
  inspected, and the end grain can be re-sealed with a brush. No metal sits on horizontal
  timber. The house/canopy joint becomes a real 8″ gap instead of a 1¼″ slot that collected
  leaves and ice. The garage corners clad without a break.
- **Why not B.** The garage path already carries 100% of the canopy's lateral load both
  ways, and `W-BW-SCREEN` is graded at 100% too. Running the beams into the garage adds no
  load path the canopy lacks. It would cost a timber penetration of the garage envelope,
  continuity across the garage corner framing, and engineered status for `W-G-W`/`W-G-E`.
  Relaxing the screen's shear role is a reviewer question (`plans/TODO.md`).
- **Why not C.** The hoods managed a risk that A removes, and put a dark metal box on the
  beam end at the entry.
- **Cost.** The west heads govern at the ACE6Z, 0.552 (was 0.417 on the AC6Z). Header
  bearing 0.326 (was 0.355), bending 0.162. E-W delivery falls to 673.3 lb with the shorter
  header band. The engine's hood feature (`ventilated_hood`, `resolve/beam_hoods.py`,
  `edge_trim/beam_tail_hood`) had no other user and was removed.
- **Two engine follow-ons.** Collector blocks now span truss face to truss face even where
  the collector ends mid-bay: the joint-bay block oversails the beam end by 6⅛″ to carry
  the end strap. The analytical model holds a beam end laterally when it stops short of a
  delivery joint the deck runs on to. Without that hold the post caps reverted to rigid
  knees.
- **Header bands at their own centroid (owner, 2026-10-29).** The E-W header band now
  resolves at the headers' midpoint, y 39.990, and no longer at the footprint's 40.219
  (`RoofWind.member_bands`). Joint couple 2,030.7 → 2,071.9 lb-ft, chord 84.61 → 86.33 lb,
  nailers 258.41 → 260.14 lb; every row still passes with room (`notes/canopy_west_band.md`).

### The canopy's west band was a moment nobody graded, and now it is a braced frame (2026-09-30)

`W-BW-SCREEN` tops out at +4'-0" and the header's soffit was +6'-4 3/4". The lateral note §8c
said the deck's west edge "lands directly on the panel's top plate"; in elevation it landed on
two pinned 6x6s whose CCQ caps publish no lateral row, and the N-S shear bent them ~1,250 lb-ft
to reach the panel. `lateral_lines` picks a panel by plan footprint alone, so nothing saw it.

What was built instead (owner's calls in planning, engineered 2026-09-30):

- **A CS16 X on each face of the band**, flush with the 6x6 and glulam faces, 1" off the slats.
  The geometry is set by the POST END: a strap crosses a 6x6 face in 5 1/2"/cos θ and CS16 holds
  about a nail an inch, so the tops stand 9 1/2" either side of midspan (θ 42.4°) to fit six
  nails. Over the posts (θ ≈ 26°) five fit, and five do not carry it. 707.5 lb per strap
  against 1,134 (0.624).
- **The panel read over its chords.** The 182.5 plf row was right; the 6.573' length was not —
  the run oversails both chords. Over the 5.4375' out-to-out the 6" nailing was OVER (1.05), so
  the panel is nailed at 4" edges (265 plf, 0.725). `ShearPanelSpec.chord_refs` names the posts.
- **The chord hold-down is graded over the full height, deck to base, 8.625'**, not the plan's
  6.48' (which stopped at the header soffit and started at the panel base): 2,243.5 lb against
  the CBSQ's cracked 3,060 (0.733). The plan's 0.586 was optimistic by that lever.
- **The base shear lands on ONE base.** The plates and the sill bear end-on against the chords in
  compression only, so all 1,045 lb reaches one CBSQ (F2 1,270, 0.823). Shared it would read 0.41.
- **5-1/2" glulam headers**, reversing 2026-09-12's refusal, for the joints: AC6 MAX where the
  header runs on (2,815 / 2,075 — the plan's 2,920 / 2,125 is not in ESR-2604), and ACE6 MAX
  where it ENDS on the south post, which is ESR-2604 §3.1.3's own end cap. Extending the header
  past the south post for an AC would have put its end 7/8" outside the rake. `roof_beam`
  learned a glulam section (bearing governs, 0.355).
- **14" piers under every CBSQ.** ESR-3050 fn. 4 wants 3" of side cover; on a 12" round the
  strap corners get 2 3/4". The same 8" cage fits at 3" cover; `deck_post` took ACI 318-19
  §10.3.1.2's reduced effective area for the 1% floor, since each column is far larger than its
  load. This was not in the plan; it is what the plan's "check the embedded strap against the
  cage and top cover" found.
- **The open front's chord force** (M/W' = 87.3 lb, graded in the glulam and the end straps), its
  couple into `W-G-E`/`W-G-W` (0.03), and the drift limit's N/A earned from SDC A through a new
  `EngineeringContext.seismic_design_category`. §3f's "the joint closes the couple" is deleted.

Rejected, and recorded in `notes/canopy_west_band.md` §8: diagonal slats as DWB / SDPWS diagonal
lumber (no studs, gapped boards — the future option), `PLATE-TOP-0-1` as a moment cross-beam (no
published moment rating), horizontal slats, a heavier panel alone, TWB12 (a let-in brace for
studs the band does not have). The truss items stay open on `AN-G-TRUSS-ORDER`.

### The soil is presumed, and now it is a field rather than a paragraph (2026-09-22)

`plan/site.py` has said "IT IS STILL PRESUMPTIVE, NOT A SOILS REPORT" in a comment since the
class was authored, and a comment is not something an engineering record can read. Twenty-two
records were reading IBC Table 1610.1 and Table 1806.2 rows off `soil_class="GM"` — every
retaining wall, the court loop, the five SRW legs, both canopy column bases, the six
base-rotation columns and the thermal-break lateral path — and each printed "SCREENING on
presumptive code values" without saying what, exactly, was presumed, or letting a reviewer
sort on it.

**`Site.soil_basis` is that sentence as data**, the mirror of `SubgradeModulus.provenance`
(2026-09-21) and of the same shape: `provenance="presumed" | "geotechnical"`, with `source`,
`basis`, and `report_date` / `investigated_by` for the day an investigation lands. catlin
authors `presumed`, "Ramsey County / Des Moines-lobe till, read regionally", "no geotechnical
investigation on this parcel". `checks/soil.site_soil_basis` picks it up beside
`site_soil_class` — deliberately with **no profile fallback**, because a jurisdiction
profile's class is regional by construction, so a house leaning on one is graded on a
presumption whatever it says about itself — and `checks/run` threads it onto
`EngineeringContext.soil_basis` for the engineering suite.

**What every consumer gained is one input and one sentence.** `Quantity("soil_presumed", …)`
joins the inputs (`takeoff/calc_package` already reads the `_presumed` suffix into gap
register section D, which went from 6 rows to **22**), and `soil_provenance_note` prints in
`base_rotation._stated_soil`'s voice. The hard-coded "No geotechnical report is on file for
this site." clause came off the four records that carried it, because a sentence that cannot
become false is not a disclosure.

**No arithmetic moved, and that was the requirement.** Provenance is not a term: nothing
branches on it, no `BASIS_VERSION` was bumped, and `test_segmental_wall.py::
test_a_geotechnical_basis_clears_the_flag_and_moves_nothing` pins the point by flipping the
flag and asserting sliding is still 0.975. Fingerprints move (a new input is in them) and no
seal exists to stale. What a report would actually replace — φ and γ behind the SRW's
`notes/raised_garden_srw.md` §3b, where the μ 0.25 fallback would read sliding 0.575 — is
named in that note's new "THE SOIL IS PRESUMED" paragraph.

### Three of the north entry's six piers became pads, and the check had to learn the roof first (2026-09-14)

Six `spread_footing/` items sat in the register for six flat square bases on presumptive
soil. That is a table lookup, not a design — but `Pad`, the type that gets the lookup, is
graded by `structural.deck_footing_size` against an IRC **deck** table that knew nothing
about roof snow, and these carry a canopy. So they were authored `Footing` and the register
carried the consequence.

**The fix is in the check, not in the house.** `checks/structural/deck.py::_roof_borne_posts`
converts a post's roof-footprint share into R507.3.1's own currency —
`(DECK_DEAD_LOAD_PSF + Site.ground_snow_load_psf) / DECK_TOTAL_LOAD_PSF`, 1.2 on this site —
and hands it down the post chain, so the canopy's 40 ft² per column arrives at the table as
48 ft² of equivalent deck. It is a deliberate restatement of
`engineering/pier_basis._roof_fields`, because `engineering` is a leaf and the import that
would help runs the wrong way; **if one moves, move the other**, and
`test_pier_calcs.py` holds them together.

**`PT-BW-RE` and `-RNE` are why that had to come first.** They carry `BM-BW-RE`, a roof
header, and no deck at all — so they were in no deck's post list and this rule never reached
them. Not graded at zero: not graded. Their only coverage was the `spread_footing/` item
their Footing raised, and deleting it without the roof pass would have removed an item and
left nothing behind. Two further bugs fell out of the same pass, both of them the rule
answering one question twice:

* **A post standing on another post hands its load over, and that test now runs BEFORE the
  pad test.** It lived inside `_not_a_pad`, which is only reached when the chain does *not*
  end at a `Pad` — so the day `PT-BW-W` became a Pad, the wood column on it stopped being
  N/A and began reporting a PASS on that same pad, graded a second time against its own
  tributary and ignoring everything the first grading had put there.
* **A share handed down has to leave the post above.** `_handed_down` moves it, so the pier
  is sized with the column's load in it — which is what the N/A on the column promises.

**Three piers converted and three did not, and the split is the garage strip footing.**
`PD-BW-W`/`-E`/`-RE` bear at -9'-9 7/16" and clear everything. `PT-BW-GW`/`-GE`/`-RNE` bear
at -7'-0", on `FT-GF-S1`/`-S3`'s own plane, lapping about 7 1/2" into it — and a `Pad` is an
ISOLATED pour by definition, so calling them Pads asserts a pour standing clear of something
it is cast against. They cannot be pulled clear either: the pier line is 4 1/2" from that
footing's face and the shaft is a 12" round, so the column overhangs any pad stopping there.
One pour is the truth and `Footing.under` is how the model says it. **Three
`spread_footing/` items stay, as an open item rather than an oversight.**

The pads are 2'-6" x 1'-6" x 1'-0" rather than the 2'-0" square their Footings drew, and both
dimensions are forced. 18" north-south is what clears `FT-B-N1`..`-N4` on the same plane — a
24" square reached 2 1/8" into them, a lap that had always been there and had always been
invisible, because `concrete_interference` scopes every `Pad` and only a wall-less `Footing`.
30" east-west takes the area back to 3.75 ft² against `PT-BW-W`'s 2.48 ft² requirement. One
size for all three: three sizes are three rows in S-100's FOUNDATION SCHEDULE and that sheet
is one row from its schedule governing its height again. `prices.toml` gains a qualified
`pad:PIER_BASE_12` row — 0.35 cy, priced per yard rather than on the generic pad lump,
because these are sized and their excavation is open for the basement anyway.

- **Breezeway design (retired), in full.** Before the extruded garage gable superseded it, the fourth structure was an enclosed breezeway on freestanding 6x6 posts spanning the 4' gap door-to-door (`params/breezeway.py`), glazed in polycarbonate. The breezeway followed the doors, and nothing enforced that but one line: it was a 4'-6" enclosure centred on the midpoint of `D-M-ENTRY` (x 8'-0") and `D-G-SERVICE` (x 10'-0") — x 9'-0" as of 2026-09-09, once the two stopped being concentric. When either door moved, `_GLAZING_CENTER_X` and `_EW_FT` moved with it (`code.R311_3_exterior_landing` caught a shelter that drifted off its own door). Both doors opened onto the deck at 0'-0" and reached it from opposite directions: `D-M-ENTRY` from the house floor it shares, `D-G-SERVICE` up +1'-0" from a garage storey that sat at -1'-0". The breezeway deck did not move with grade — it was a bridge between two doors, and only its pads and piers followed the soil down. Only 7/8" of the garage's corrugated cladding panel projects past the sheathing plane, so it drips clear; the breezeway's own uncut 4' panel was measured off the cladding rather than the sheathing plane, and its core was 6" thick — a different alignment convention from the garage's. What survives of this design today is the foundation bridge (FS-BW-FLOOR, FS-BW-GARAGE), beams (BM-BW-*), a stair (ST-BW-ENTRY), a railing (RL-BW-ENTRY), and a slat screen (SC-BW-WEST); the posts, roof, and glazing described above are gone. The current design is recorded separately in notes/north_entry_structure.md.
- **Why grade sits 2'-10" below the main floor.** The basement-ceiling overhaul put a 12 5/8" deck where a 9" slab had been, and the house rose 4" rather than surrender the headroom under it — that 4" rise is folded into the 2'-10" figure.
- **Why the basement is 8'-0" even, not 9'-0".** The flat bearing seat lands the EPS deck's soffit on the same plane as the wood bays' mudsill: the deck is 14 3/8" deep and the FLOOR meets it there, so the house sits exactly where it was and the basement simply reads shallower as a result. `Storey.default_ceiling_height` still authors a fictional 9'-0" because nothing has gone back to correct it — `code.R305_ceiling_height` was changed instead to derive the real number.
- **Garage storey datum history.** The `garage` storey landed at -1'-0" "since the lifts" — i.e. after a revision raised the ICF stem's bearing reveal to `GARAGE_STEM_REVEAL` (1'-10") above grade. Before that revision, `D-G-SERVICE`'s framing and the breezeway deck it opened onto were coordinated differently; today the door's threshold is pinned at 0'-0" with the bridge deck rather than following the storey drop the way `D-G-OVERHEAD` does, which is why it needed its own +1'-0" sill and five 6.8" risers inside the garage instead of a curb-free opening.
- **Why the north entry headers stay 3-ply 2x12 KDAT, and why the exterior glulam was refused (owner asked 2026-09-12).** Capacity was never the question: `BM-BW-RE` and `BM-BW-RW` each carry 80 sf of `RF-BW-CANOPY` at 73.7 psf design snow plus 10 dead over a 5.719 ft node-to-node span, and `engineering/roof_beam.py` publishes bending 0.707 (4,787 against 6,766 lb-ft), shear 0.508 (99.2 against 195.2 psi) and live deflection 0.129 (0.0369" against L/240 = 0.286"). A 3-1/2" x 11-7/8" treated glulam would carry that with room to spare. **What decided it is that the glulam has nowhere to be graded.** `roof_beam.py`'s `_SECTION` is `^(?:(\d+)-)?2x(\d+)$` — a built-up sawn section and nothing else — so a `"3.5x11.875"` falls straight to `_incomplete("published design values for the section as sold")` and BOTH records go INCOMPLETE. These are the only two `roof_beam` items in the house, so that is the whole kind. And nothing downstream catches them: `engineering/glulam_beam.py` stopped being a registered kind on 2026-09-11 (the supplier publishes a deck table, so reading the row is a prescriptive act and `structural.deck_beam_span` grades it), and what remains there is deck arithmetic — 40 psf live at `C_D` 1.0, `DECK_TOTAL_LOAD_PSF` 50 — which cannot carry a 73.7 psf drift case even if it were still registered. Retyping would trade a published d/c of 0.71 for a hole in the register, and the engine is the reason rather than a preference. **The ply seam, the one durability argument that would have overridden that, does not reach these two beams.** Both headers ARE the canopy's eave bearing lines: the trusses land on their tops, so each seam sits inside the roof assembly under the deck, 1'-4" inboard of the drip line — `RF-BW-CANOPY`'s own `overhang=ft(1, 4)`. FPInnovations' mass-timber durability guidance is the standing authority on appressed plies and carves out exactly this case: avoid parallel beams appressed against each other creating a capillary to hold water **unless the beams are preservative treated**, and KDAT is. The same document finds top flashing has "extremely limited efficacy", and the IRC commentary to R317.1.5 says outright that capping an exposed glulam with metal is not sufficient — so the cap is not the strong half of the porch's argument either, and its absence here is not a gap. **Note this is NOT the porch's 2026-09-06 refusal repeated.** That one rested on butyl tape plus a formed aluminium cap over a beam in the open. This one rests on being under the roof. Neither argument transfers, and the record has to say so or the next reader will assume one covers both. **Cost confirms rather than drives**: from the house's own rows, `beam:BEAM_GLULAM_TREATED` is $30-41/LF material plus $12-20/LF to set against `beam:BEAM_KDAT`'s $9.67-15.97 plus $3.38-6.47, which is about $325-450 more over these 11.4 LF. The often-quoted "4x the material rate" is nearer 3x on those two rows.
- **Why every wood-on-concrete beam seat is a drained standoff and not a sill gasket (owner asked 2026-09-12).** The standoff was already there at all twelve such seats, so the answer is no change — but the question was worth answering in three parts. **First, which joint is even in question.** `BM-BW-RW` never touches concrete: it bears on 6x6 KDAT posts through `CCQ46SDS2.5` caps, and those posts stand on `ABU66SS` stainless bases. `BM-BW-RE` bears on the cast columns through `CN-BW-STDF-RE`/`-RNE`, an `SS316-SHIM-35` pack holding a 1/2"-1" gap; the `HGAM10` beside it is the tie, never the bearing. **Second, a gasket would be the wrong part.** A closed-cell sill gasket is a capillary break for a plate bolted tight to a slab, where the compression is what makes it work. At an exposed joint with nothing clamping it, it becomes the water-holding layer — the opposite of what is wanted, and the reverse of FPInnovations' own hierarchy, which prefers a drained gap to a membrane. **Third, wicking is the right mechanism to name and not the one that governs here.** Capillary rise in concrete is bounded by evaporation rather than by suction: published equilibrium heights are 100-480 mm and the building-science rule of thumb draws the line at 150 mm above soil. Nothing this part sits on is within reach of that: the north entry's pier tops stand 18 1/2" (470 mm) above grade, its two full-height canopy columns 9'-2 3/4", and the garden's porch columns rise 10'-0 15/16" out of the court floor. What actually wets a beam seat is rain standing on the column top plus end-grain uptake where a beam END lands there — which `BM-BW-RE`'s south end does — and the wash, the drip lip and the drained gap are aimed at that, correctly. **And no IRC provision requires either a barrier or a standoff at this joint**, which the record should state plainly because `library/hardware/` claimed the opposite until 2026-09-12. R317.1 item (2) needs a foundation wall AND less than 8" to grade. R317.1.2 is embedment, not bearing. R317.1.4 governs wood COLUMNS, and its 1"/6"/8" projections are exceptions that *relieve* the treatment requirement rather than impose a clearance — the `ABU66SS` post base is the one part in this set that citation does fit. A treated beam on a concrete column top satisfies R317 with no barrier and no standoff; the standoff is a durability choice on top of the code, and that is the honest way to write it down. (Minnesota incorporates the 2018 IRC through the 2020 Residential Code; a 2024 MN amendment to R317 could not be sourced and none is asserted.)

## Shell: framing module and envelope

### The rainscreen drains and breathes at its base, heads and band (2026-10-29)

A review of the built model against the Metal Sales guides found that **neither the cavity
base nor the window heads drained or vented**, a detail flaw rather than a simplification.
At the base the steel trim's foot sat flush on the Z pan, damming its edge, with its leg
1/16" off the screen; the starter girt and five blocks per wall sat on the seat, KDAT on
aluminium (AWC DCA6), through the Z and inside the screen, and unbuildable besides (girts go
on before tilt-up, the Z after the foam). Above every window the cavity exited only down the
panel's rib voids into a closure taped into the 58114XX throat, the 1/2" pocket behind the head
course was sealed in on the membrane, the spec's K6 was not modelled on metal walls, and the
model's membrane strip ran level through the KDAT head course. Metal Sales draws PBR's base
and head as closed terminations for open framing (pp. 69-70) and BBD75's as open and drained
with no closure (pp. 22, 28); `metal_trim_kit.md` had read the latter as "C-Closure".
Bookkeeping, too: the screens carried no material and rendered as wood, and they were never
priced (`structural_solids` skips the category, so the `[solids] bug_screen:*` rows were dead).

Owner's decisions, 2026-10-28: a 100-year, low-maintenance target; catalog parts where
possible; gutters unchanged; rakes, eave heads and sills stay closed; heads drain and are not
outlets; the only outlet is a vented band at the existing BBD75 Transition Trim (+17'-4") on
the N/S walls, E/W stay bottom-vented; 3D review of the closures only. The base U is custom
because the catalog 6013981 L gives only 44 cm2/m. The perforated strip replaces 6460800
(polyethylene: chewable, and it holds water against the panel end); EPDM pads keep steel off
aluminium. Approved 2026-10-29; the supplier questions stay open in `metal_trim_kit.md`.

What changed: base screen, raised trim, EPDM lap and raised starter
(`metal_trim_kit.md` "Wall base stack", 83 cm2/m); a K6 cap over every metal-wall window head
(`opening_flashing_spec.md` §3 step 4a); the band outlet (77 cm2/m, every strip 1/32" off the steel and the girt); one grade,
`integrity.rainscreen_cavity`; `[bug_screens]` priced by the foot. The take-off: 149.2 LF of
base U, 306.8 LF of panel-end strip, 61.4 LF of band outlet, 84.3 LF of EPDM pad, 102.8 LF of
K6 cap; 6460800 fell 227.1 to 111.7 LF and 55548XX 168.0 to 46.5 LF (sills, rough openings and
the eave wall tops keep theirs). The panel bottoms are still drawn to the seat, and the band's
1" panel gap is implicit behind the trim.

2026-10-29 (owner, item 34): the EPDM pads are gone. Strips bear bare, painted aluminium on
Galvalume as Metal Sales' PBR vented ridge does; the model draws no pads and the strip sits
on its seat (no 1/16" lift). `EPDM_BASE_ISOLATION` at the steel-trim lap stays.

### The BBD75 band moved to +19'-0", Linen White, upper panel 1/4" off the shelf (2026-10-31)

Owner's review of the +17'-4" band. **It was not integrated with the heads; it clashed with
them.** The trim was swept along the whole wall, so over `WIN-S-HALL-N`/`-STAIR-N` (heads at
208") it sat on top of their own 58114XX heads and K6 caps, and over `AO-S-ERV-EA` on top of its
head; only the strips skipped openings. `D-S-BALCONY` had no head of its own, "the band was its
head", although the band's leg stopped 2 1/2" above the casing. A single band can't serve heads at
200", 202 7/8", 208" and 208 1/2". Moving the band above all of them gives each opening its own
head. `D-S-BALCONY` now takes the kit drip head, like `D-M-PORCH`. The trim now runs over the
strips' own spans (`cladding_trim/bands.band_spans`), so it can't cross an opening again.

**Not at the gutter line.** The owner leaned towards gutter height (bottom 20'-7"), but the lower
panel runs from the base strip (−12.41") to 1" under the joint. At the gutter that is ~21'-7",
past p.13's 20'-0" recommended maximum. +19'-0" is the highest single band within it: 19'-11 7/16".
`integrity.cladding_trim_fit` used to measure each storey's wall on its own and could not see this
run. It now measures up each layout line.

**The upper panel hangs 1/4" over the shelf, on no strip**, as BBD75 p.40 draws it. The
2026-10-28 detail sat it on a perforated strip covering the whole 1" shelf. Between the battens,
and 7/32" past their faces, that strip lay face-up in the rain and held water under the panel's
cut edge. The batten ends are open now; the outlet below (downward, behind the 2 1/2" leg) is
unchanged. The model draws both gaps (1" under, 1/4" over) where it used to draw the panels to
the joint.

**Colour:** the trim went to the exterior dark on 2026-10-30 (`a865ff8b`); it is Linen White
again, the panel's own colour.

### Every interior partition top got a 3/4" deflection gap and an SDPW (2026-09-19)

The attic's seven partitions resolved **11-7/8" too tall** — `apply_to_roof_wall_tops` rakes a
`ToRoof` wall to the roof **deck** plane, so `W-A-STU-N` topped at 255"→315" where the TJI 230
rafter soffit is 243-3/8"→303-3/8", and the studs and the raked double top plate ran through
the whole rafter. `roof_underside_at` — docstring: *"what a wall below must reach"* — had been
in that module the whole time, read by three checks and wired into no wall top. The other 51
partitions carried the same error by the other route: `extend_walls_to_platform` lifts a wall
to the storey datum, which is the **top** of the joists.

Nothing caught it, and the reason is worth keeping: `checks/structural/interference.py`
clears a plate-against-rafter contact unconditionally as a birdsmouth seat, which on a bearing
wall it is.

The fix is not "tight to the structure" but **3/4" clear of it**, because a partition packed
against a deflecting deck is a prop carrying load it was never detailed for. That 3/4" is the
sleeve on a Simpson **SDPW19600 DEFLECTOR** screw, which restrains the wall laterally and
releases it vertically. 58 partitions, 188 screws. Full reasoning, the product table and the
two open documents: `notes/partition_top_deflection.md`.

Two things decided in passing that are easy to get wrong later:

* **Only the FRAMING top moved.** Cutting the body (`z1_m`) at the joist soffit as well was
  simulated and costs four new FAILs — a 12-5/8" slot in `ST-S2A`'s stair enclosure
  (`code.R312_1_1_stair_open_side`) and three basement risers standing outside their own wet
  wall (`mep.wet_wall_occupancy`). ~220 sf of gypsum is still billed through the joist band on
  the storey lines as a result. That is a design pass, not a resolve fix.
* **The part is the 6" screw and not because 6" reaches.** 4.50" is required and the 5"
  SDPW14500 clears it — but Simpson publish that screw for a single 2x or a built-up plate to
  2-1/4" and the SDPW19600 for the DOUBLE 2x this house frames. A different shank, pilot and
  driver (T-40) followed.

### The shortest stud on `W-A-STU-N` is 1-1/4", and that is a separate finding (2026-09-19)

Dropping the attic plates to the rafter soffit made `integrity.wall_shorter_than_plates` fire
UNKNOWN on `W-A-SN` and `W-A-STU-N` — both read **2-3/8"** against a 4.5" plate stack. Both are
false positives and the members prove it: `_wall_top_elevations` reads the rake at station 0,
and the framing on `W-A-STU-N` starts at station **6"** (its end stud is inset by the tee into
`W-A-W1`) and on `W-A-SN` at 3-3/8". Nothing frames to a negative length at an elevation no
member stands at, so the finding's own justifying docstring was false on that geometry. It now
grades `max(_wall_top_elevations(rw))`; a wall short at *both* ends still fires. Suppressing it
was rejected — `[checks] suppress` is for a debt with a number on it, and this was a wrong
finding hiding a real one.

**The real one, recorded here rather than fixed:** the shortest stud on `W-A-STU-N` really is
**1-1/4"**. That is a MEMBER-level finding, not a wall-level one (`short_post_findings` is the
precedent for the shape), and it will light up on walls this change never touched. ~~Not
done.~~ Closed 2026-09-20 — see below.

### The generator stops making the offcut (2026-09-20)

The four members the entry above deferred (`W-A-SN` `cripple-head-0-02` 2-1/8", `W-A-SN-EAST`
`stud-004` 1-1/4", `W-A-GC-S` `stud-005` 1-3/16", `W-A-STU-N` `stud-000` 1-1/4") are gone
because `resolve/framing/solver.frame_wall` no longer emits them. **No catlin geometry moved.**

* **The disagreement was the bug.** `openings._MIN_CRIPPLE_M` was **1.5"** — one plate — while
  `short_members.MIN_STUD_LINE_IN` was **3"**, the two plate thicknesses a cripple is actually
  nailed between. That is exactly how a 2-1/8" cripple got generated and then flagged. One
  minimum now; `openings` imports it.
* **One choke point, not four.** The gate is `frame_wall`'s `return`, where every vertical that
  frames into a wall already is. A guard per emitter is four rules wearing a disguise, and the
  return also makes index stability free: `child_key` is assigned before the filter, so the
  golden shows **8 key deletions and not one modified key**.
* **The wedge gets nothing, not a tapered block.** `FramedMember` can taper, so a filler was
  available. `W-A-GC-S`'s panel "tapers from 3'-6" at its west end to nothing at the eave"
  (`plan/storeys/attic.py`) — the wedge is intended, and `stud-005`'s top is *exactly*
  `plate-raked-1`'s low end. The sliver is the last 1-3/16" of a triangle already bounded by
  the sole plate below and the raked top plate above; gypsum lands on those two faces. A
  sub-3" tapered block is not a piece a framer cuts, and billing one would repeat the defect
  in a different category. The takeoff is ~5.8" of 2x4 lighter (638 → 634 pcs of 2x4; the
  ordered 4,672 LF does not move) and that is the right answer.
* **Refused, not vanished.** The finding stays as the assertion that the gate holds, and its
  message now says the piece *was refused* — an author whose legitimate sub-3" vertical is
  declined has to learn it was wanted and dropped.
* **The ulp trap.** `W-B-CE`'s three head cripples resolve at **exactly 3.0"** and cleared the
  old `<=` bound by 1.1e-16 m of float luck. Raising the minimum without also making the
  comparison `< min - 1e-9` would have deleted the very cripples this codebase cites as the
  legitimate passing case, and the golden would have blessed it silently.
* **Not covered, deliberately:** corner studs (category `corner`, outside
  `STUD_LINE_CATEGORIES` — catlin's shortest is 11-7/8", so a guard would be dead code) and
  cladding verticals from `furring`/`truss_wall`, which are appended *after* that return.
  Both are the coverage the finding already had; gate-set ≡ finding-set is the rule.

### The girt screw went engineered, and the screw itself was replaced (2026-09-12)

The buildability study BLD-01b's first finding was that the crossing screw has thread
engaged in both members with no clamp-up, and that nothing in the house answered it. That
finding was right, and it had been right for eleven days.

**What nobody had written down is the thread length.** `notes/catlin_truss_engineering.md`
§3 hand-worked the withdrawal from NDS §12.2 and stopped there. It never stated how much of
the screw is threaded, never checked whether that thread could clamp anything, never checked
the head, and cited ESR-2236 — which is the report for the SDS, not the SDWS. The real
report is **IAPMO UES ER-192, and its Table 7 gives every SDWS22 a 3" thread whatever the
overall length.** (Corrected 2026-10-04: from 5" up; Table 1 gives the 3" and 4" 1-1/2" and
2-3/8".)

**The audit's 6-1/2" was wrong, and the right number is 6.0".** The clamped stack is the
girt (1-1/2") and the block (4-1/2") — the members being drawn together. The 1/2" plywood is
nailed to the stud, so it is on the stud's side of the joint; counting it as something the
screw has to clamp is counting the anchor as part of the load. At 6.0" the arithmetic is
unambiguous: an 8" SDWS leaves 5" of plain shank and stands **1" of thread inside the
stack**, which jacks the girt off its blocks instead of pulling it down. No amount of driver
fixes that, and it would have been discovered in the field as "the heads will not pull
down".

**So the screw left.** FastenMaster **TimberLOK 8" (TLOK08), ICC-ES ESR-1078** (reissued
2026-01): 2" thread at every length (Table 1A), so 6" of plain shank spans the 6.0" stack
exactly and the thread starts where the stud does — 1-1/2" of it embedded, above the
report's 1.25" minimum. Its coating is rated for ACQ-D at or below 0.40 pcf (§4.1.7 /
Table 6), which the KDAT girt needs. It is also cheaper, which is a coincidence and not the
reason. Rejected: SDWS221000DB (10" restores the engagement; the owner wants an 8" screw),
Rothoblaas HBS/TBS 8 mm (3-1/8" thread at every length, and ESR-4645 is dry service only),
HECO TOPIX-plus (no US report). **HeadLOK 8" (HLGM8) is the recorded alternate** — same 2"
thread, flat head, 600 lb head pull-through against TimberLOK's 200 — and it is not
specified only because ESR-1078 Table 2 wants 2.0" of embedded thread for it, which needs
the 1/2" ply counted and the report is silent on sheathing. A reviewer willing to count it
should take HeadLOK.

**And the calculation became an item.** `girt_screw/W-A-N1` grades three states — thread
engagement, withdrawal from the stud, head pull-through of the girt — plus NDS §12.1.4.6's
6D penetration as an input check, over all 36 `standoff="block"` walls as one design. Head
pull-through governs at d/c 0.487. It is **register-only** (the `wall_panel` precedent, set
before that item itself became a published read on 2026-09-22): no
`engineered()` bridge, no `PermitItemSpec`, no permit ratchet, because the screw is a
component of an assembly no prescriptive table reaches and there is no prescriptive check
for an engineered record to answer.

Two choices inside it are worth knowing. **Capacities are read, not derived**: ESR-1078's
tested 170 lb/in and 200 lb come off the girt band's own `FramingSpec`
(`standoff_fastener_*`), because `engineering/` may not import the hardware catalog, and
NDS's `W = 2850 G² D` (95.0 lb/in at G 0.42) is printed only as a cross-check. **C_D is
1.0**, not NDS Table 2.3.2's 1.6 for wind: that factor belongs to the code equation, and
applying it to a tested allowable whose report nobody has read would inflate the capacity by
60% on an assumption. The reviewer is asked to restore it if ESR-1078 §4 permits.

**BLD-01a is not a change.** The panel was already a named Metal Sales product with a named
`open_framing_source`, the twenty INCOMPLETE items were already one draft group item at
bending d/c 0.31, and the cladding screw was already 2". The audit was reading a house that
had moved. (Two of those three have since moved again — see "The metal skin went one gauge,
one colour and one product number", 2026-09-14: the panel is BBD75-1212, the screw is back
to 1", and withdrawal governs.)

### Three requirements left the engineering register without anybody stamping them (2026-09-11)

`haus engineering` listed a garage-door header, the house roof's I-joist rafters and the
three balcony glulams as ENGINEERED. All three were there on the same reasoning: the IRC's
table stops, so an engineer owns it. That reasoning has a hole in it. The IRC is not the
only body that publishes a table, and for all three the member's own maker publishes one —
Weyerhaeuser's header schedule, TJ-4000's horizontal clear spans, Anthony/Canfor's deck
guide. Reading a published row is a document a reviewer opens, which is the same act as
reading IRC Table R602.7(1) and nothing a professional seal adds to. The PBR cladding had
already set the precedent: it stays out of the register on the strength of three published
wall span tables.

So the read moved into the model. `PublishedSpan` carries the source, the row in the
table's own words, the member it is for, the span, and the conditions the row assumes that
this engine does not check — printed on the finding, because a prescriptive PASS whose
conditions nobody stated is a claim rather than a read. Four of its fields are drift
guards: retype the member, change the spacing, grow the carried span, or push the check's
own demand past the row's load basis, and the finding goes UNKNOWN naming the mismatch
instead of printing a PASS off a quotation that has stopped describing the building.

Two house errors came out in the wash and are corrected rather than carried. The **19'-3"**
rafter allowable quoted in five places was an interpolation to this site's 35 psf between
two published rows — exactly the move `snow.py` refuses for its own table, with the comment
that interpolating between rows is not a lookup but a design. The honest read is **18'-4"**,
and the roof passes by 6-1/4" instead of by an imagined 17-1/4". And the rafter check had
been comparing the **sloped** length against a table indexed by the **horizontal** run,
which at 6:12 is 11.8% pessimistic and gets worse as the pitch steepens.

One thing deliberately did not go away. The deck guide's values are dry-use and every
balcony beam stands in weather, so the NDS wet-service arithmetic still runs beside the
published row as an advisory — `engineering/glulam_beam.py` is now a pure module with no
registered kind. And one thing is left open rather than smoothed: TJ-4000's high-end support
note is transcribed two contradictory ways in this house, and since these joists hang off
the ridge rather than bearing on it, ForteWEB owns the last word either way. It is written
on the element's own `condition` string.

The register went 41 items to 36, unfinished 9 to 7. Both permit lines flipped to
BLOCKING in the same commit, so the staged count did not move — which is why
`MAX_NON_BLOCKING_ITEMS` carries a note saying so.


### Board & batten left the register: a manufacturer read, not a seal (2026-09-22)

Owner's call, on the reviewer's second pass. The BBD75 guide's p.13 row is a document a
reviewer opens — 58 psf outward / 43 psf inward at 2'-0", 24 ga, the maker's own named
"#10-12 x 1" Pancake Head Wood Screw" and its "Lumber - 1x or thicker" support list — and
reading it is the same act as reading a span table. `wall_panel/W-A-N1` is retired; the row
is authored as `Material.published_cladding` on `board-batten-24` and graded by the new
`structural.cladding_wind`, in **both** directions: **0.315 outward, 0.317 inward**. The
inward number is new work — it had never been computed, because the old item graded suction
only — hand-worked first in the note's new §5b, and it GOVERNS, by 0.7%.

Footnote 2's exclusion ("does not address web crippling, fasteners, support material or load
testing") is what had kept the panel engineered. It is now answered rather than argued away:
the fastener is the maker's named screw at the maker's spacing into wood thicker than the
row's own minimum — a CONDITION the read is checked against, with drift guards — and the NDS
§12.2 withdrawal (0.334) and AISI S100 pull-through (0.118) stay as the
`structural.cladding_fastener` ADVISORY, naming no engineering item. The footnote is printed
on every finding.

A retired kind is invisible unless somebody looks: the permit line **"Exterior wall covering
— wind pressure"** (IRC R703.1.2, ASCE 7-16 §30.3) is new and blocking, so the question is on
the checklist rather than nowhere. `girt_screw/W-A-N1` stays engineered and keeps this note in
the handoff bundle — its demand IS §2-§4 of it. The C&C pressure arithmetic moved into
`typehaus/wind.py`, which both the check and the screw now read: one suction, one number.

Fifth published-read exit, after PBR, TJ-9000, TJ-4000 and `lateral_uplift`.

### Board & batten: the product got a name, and the item got a seal (2026-09-11)

*Superseded 2026-09-22 by the entry above: the item is retired and the panel is a published
read. Kept for the product and screw history.*

The north and south elevations were clad in "24 ga board & batten, 20" net coverage" —
a description, not a product. Its 58 psf allowable was borrowed from a Metal Sales table for
a panel nobody had chosen, its open-girt permission rested on a Western States sentence, and
the limit state that actually governs a concealed panel, withdrawal of the hidden leg's
screws, was recorded as published by nobody. Twenty `wall_panel/*` engineering items sat
INCOMPLETE, and they were the only thing in the register that could never be closed by
work — they were waiting on a document.

Two moves closed it. **The product is now Metal Sales BB75-1111**, 11" coverage, whose own
install guide says the panel is designed for open framing over "Lumber – 1x or thicker" —
which is exactly this wall's 1-1/2" KDAT girt — so the substrate is on-label in the maker's
words and the 58 psf is that product's own number. And **the withdrawal allowable is now
computed** from NDS 2018 §12.2 rather than waited for: `W = 2850 G² D` at the girt's own
G of 0.55, adjusted by C_D 1.6 and C_M 0.7, over the thread penetration left after the
flange and the tapered tip. That is a rational design, and IAPMO UES ER-309 states in as
many words that a design professional may do exactly this. The equation reproduces
ER-309's own published DFL row to within a pound, which is the check that it is being
applied correctly to the row that is not published.

Three things followed. The screw went **1-1/2" → 2"**: not for capacity, which all three
lengths have, but because Metal Sales asks for 1/2" past the inside face of the support and
in a 1-1/2" girt nothing shorter can give it. **That reasoning was withdrawn on 2026-09-14
and the screw is back to the guide's stocked 1"** — see the entry below; leaving this
paragraph standing so the history reads as a correction rather than a silent revert. The
twenty items became **one group item**, `wall_panel/W-A-N1` — one panel, one girt spacing,
one demand is one design, and twenty identical sheets were twenty chances for a reviewer to
stamp nineteen. And the panel count roughly doubled, because 11" is real coverage where 20"
was not, so the labour rate moved to the top of its researched band.

The register went from 60 items with 29 unfinished to 41 with 9. Nothing about the wall
moved; what moved is that a reviewer now has two graded limit states to confirm instead of
an absence to be told about.

### The metal skin went one gauge, one colour and one product number (2026-09-14)

Four owner rules drove this and they are worth stating because they settle every trade-off
below: **~100-year service life; cheapest installed that credibly reaches it; a
high-reflectance white, to bounce daylight into the tree-shaded rear gardens; and the "best
look" — concealed fasteners — on the north and south faces only.**

**The house was specifying a panel it could not buy.** The E/W walls and the garage were
authored as "26 ga PVDF". At Metal Sales, PVDF *is* a 24 ga product — the 24 ga colour guide
is the PVDF palette and the 26 ga guides are MS Colorfast45, which is SMP. So both are now
24 ga, under two new house-local tags, `pbr-panel-24` and `corrugated-panel-24`; the 26 ga
rows stay at 0 SF as the documented revert. A tag reads the gauge, which is why those two had
to move and `board-batten-24` did not. Hail is the secondary argument (Twin Cities corridor,
insurers exclude cosmetic denting, 24 ga dents and oil-cans less) and it should be read as
an appearance-and-claims argument: **gauge has zero effect on corrosion.**

**The colour is PVDF Linen White (81), SRI 89** — SR 0.73 / TE 0.86, the highest in the whole
Metal Sales line, ahead of Snowdrift White's 78 and the 26 ga SMP white's 79. One colour on
every face also neutralises St Paul §63.110's advisory that street-facing sides use materials
similar to the principal facades. Two honest caveats: SRI is NIR-weighted and the garden fill
light wants visible LRV, which Metal Sales does not publish (peer whites run ~74-75); and it
is not marked Low Gloss, and there is no matte white in the palette. The "reflected light
scorches plants" cases are all concave low-e glass — a flat wall cannot focus — so that is a
non-issue.

**The batten panel was the wrong member of its own family.** BB75-1111, named on 2026-09-11,
is the CLIP-fastened panel; BBD75-1212 is the direct-fastened one. The two guides' cover
pages say so, and the wall-base details prove it: BB75's asks for a panel clip and two
fasteners per clip, BBD75's for one panel fastener at the nail strip. **The house's own
withdrawal model has always been one screw per panel per girt — BBD75's detail.** So the
correction makes the existing engineering item true rather than adding to it, and it is
cheaper besides: 12" coverage instead of 11" (~9% fewer panels, laps and screw lines) and
~840 screws with no clips against ~2,000 screws and ~1,000 clips. What it gives up is the
Florida approval (scoped over sheathing, so it never reached this wall) and the clip's
thermal-movement slip, immaterial at an 11.1 ft storey band.

**The 2" screw comes out, and this is the reversal of 2026-09-11 above.** That entry gave
the 2" one leg to stand on — Metal Sales asks that fasteners "extend 1/2" or more past the
inside face of the support" — and the leg does not hold. The girt *is* the support, and
behind it is a vent gap and then ccSPF, so a protruding tip buys no withdrawal, no bearing
and no redundancy. The rule cannot be a wood-engagement criterion either: the same stocked 1"
screw yields **0.034"** of thread on the guide's own 7/16" OSB row against **0.596"** in this
girt, ~18x. And the load table footnotes fasteners and support material out by name — which
is exactly why this is an ENGINEERED record — so IRC R703.1.2's design-analysis path governs
the fastener, and on NDS §12.2 every candidate length passes. The spec is the guide's own
stocked **1"**: d/c 0.334 on an allowable that already carries NDS's 5:1, and one fewer
special length on a PO already custom for the 316 SS / A153-D coating. 1-1/2" is recorded as
the no-cost margin. **2" is affirmatively rejected**: its tip stands 0.476" into a 0.500"
vent gap, 0.024" off the ccSPF, so ~840 tips are one thin girt or one overdrive from the
foam.

**Two consequences that had to be handled rather than discovered.** The governing limit
state **flips to withdrawal** — 0.334 against bending's 0.315, where at 11"/2" it was 0.12
against 0.315 — so `test_bending_governs_and_the_item_is_finished` was false by its own
title and is renamed and inverted rather than loosened. The two states are 6% apart, so a
later coverage or wind change can flip them back with no physical meaning; the note says so.
And the seal fingerprint moves, on the ratio as well as the inputs.

**The one real gap the exercise found is a code-coverage gap, not a capacity one.** IRC
R703.1.2 names three failure modes — "bending rupture of siding, fastener withdrawal and
fastener head pull-through" — and this house graded two. **A third limit state,
`pull_through`, is added**, AISI S100's `Pnov = 1.5 t d'w Fu` on the 24 ga flange with a
0.40" pancake head at A792 Grade 50's 65 ksi: 310.7 lb allowable against 36.5 lb, d/c 0.118.
It passes at 8.5x and it is in the record because the code names it. `BASIS_VERSION` went
2 → 3.

**And the substrate question, which prompted the whole sweep, is CLOSED — by the code, not
by a letter.** An earlier draft treated a CTR summary badge as a blocker. That was wrong.
R703.1.2 asks for a wind-load path by ASTM E330 test or by design analysis and says nothing
about a solid substrate; BBD75-1212 lists an ASTM E 330 Load Test on its own design page; and
the allowable table is indexed on FASTENER SPACING from 2'-0" (the narrowest column) out to
6'-0", so a table built that way is a spanning-between-supports table by construction and a
24" girt sits at its strong end. The badge is a copy artifact: the same icon row reads
`10" & 12" COVERAGE` on a sheet showing one panel at 11", because a single 12/2024 sheet was
split in two and the row copied onto both. No Tech Services letter was needed.

**Two drawing bugs fell out of the scoping, both the same class.** `_BATTEN_PITCH_M` was
0.508 m — **20"**, authored against no named panel and never re-struck when one was named —
so every elevation drew battens at nearly twice their pitch; it is 0.3048 m. And
`_CORRUGATED_LAP_M` was 0.8128 m, **32"**, which is the 7/8" corrugated ROOF coverage where
the WALL is 34-2/3"; it is 0.8805 m. Both drew a line where no joint is. The ui's
`ribHalfWidth` is a fraction of the module, so it was re-struck with the pitch to keep the
drawn cap at 2".

**Recorded and not taken: AEP Span Flex Series 1.2FX20-12d**, which supersedes the Flush
Panel entry in the note's §7.9 and is better than it — a genuine batten profile covered by
IAPMO UES ER-309 Table 7.2 "Over solid substrate or over open framing" at **89 psf ASD** over
"Lumber (DFL) 1" min", which would take `wall_panel/W-A-N1` out of the register as a
`PublishedSpan` at no cost to the appearance. Not taken for three reasons that have nothing
to do with load: no Midwest plant against Metal Sales' Rogers MN, the report **expires
2026-09-30**, and AEP's own guide spec says to avoid contact with treated lumber — every girt
here is KDAT.

**Which is the other thing researched and settled: keep the KDAT girts.** The measured
dataset (USDA FPL GTR-227) is unambiguous that moisture content is the whole mechanism —
"when the wood is dry, embedded metals do not corrode" — and the frightening study (U.S.
Steel TBP 2005.19) ran ACQ-D in a continuously damp test simulating near-contact with
standing water, which is not this vented cavity. MCA's 09/2025 bulletin adds that "if panels
are coated on both sides, a moisture barrier may not be needed"; this panel is coated both
sides. The actions are cheap and none is a girt swap: **read the end tag before ordering**
(micronized → change nothing; soluble CA-C or ACQ → change the order, while it is a phone
call), **upgrade the coil's BACKER coat** — the ~0.5 mil unspecified polyester facing the
treated wood is the highest-leverage 100-year item in the assembly — specify painted-head 316
screws, and do NOT cap the girts with a self-adhered strip, which converts a two-sided drying
ledge into a one-sided one punctured at every screw. Honest against it: nobody publishes a
detail showing treated girts in a vented rainscreen, and no study tests a vented cavity
either way. That is a hole in the literature, not evidence of safety.

**The ranked 100-year limiter list, since that was the owner rule.** (1) the exposed
fasteners' EPDM washers, 15-40 yr — annual look, washer campaign ~yr 30-40, painted heads on
the order; (2) the base-of-wall salt and snow zone, where 18-24" grade clearance and a
separately replaceable bottom band are the answer and `haus check` grades neither;
(3) copper-treated wood contact, above; (4) sealants; (5) paint appearance, recoverable by a
~$1-3/SF Kynar Aquatec field recoat at year 40-50. **Painted Galvalume itself is last** — USS
warrants AZ50 painted at 50 yr and the MCA/ZAC field study projects 60-375. The 316 screw
shank is not on the list at all.

Open, and nothing waits on it: a real Rogers MN quote for BBD75-1212 24 ga PVDF Linen White
(lead time, stocked or coil run, $/SF) — Linen White is a standard no-upcharge colour but the
Rogers stock charts are 29/26 ga SMP, so treat it as a made-to-order coil run. Two questions
to ask while quoting: which BBD75 load table is current, the install guide's 58 psf outward
at 2'-0" or the 07/2026 CTR's 75 (the model uses 58 either way, the conservative half of an
irreconcilable pair), and the CRRC 3-year aged SRI for Linen White, which Metal Sales does
not publish.


- The current CATLIN TRUSS WALL is the third wall stack. It replaced the Swinburne
  truss — a chiral block + plywood tab + KDAT outrigger *on edge* at 16" o.c. — which had
  in turn replaced a sheet WRB + 2" polyiso + 2" EPS + 1/2" furring on 537 eight-inch screws.
- The inner girt tier was deleted, and the reason is not economy. Bands B and C used to
  carry a plain SPF 2x4 flat buried in the foam, with the outer tier's blocks bearing on it
  and a second 5" screw into it. It sat directly on the sheathing, so it gave its own screw
  no thermal break at all, and it cost a 10.9% framing fraction in the first 1-1/2" of the
  insulation to hold up nothing but the tier above it. Removing it was worth +2.5 R.
- The screw-as-sole-load-path is defensible specifically because the block bears the
  cladding's gravity in direct compression on the sheathing, making the screw a pure
  withdrawal element rather than a shear/bearing one — that's what keeps utilisation to
  54%/38% rather than something structural failing outright.
- The build order used to be two lifts: framing/screws in one pass, then foam sprayed in
  two separate lifts around the wall's erection sequence. It is now one 4" lift sprayed
  through the 20-1/2" clear between courses and behind them, after all wood and the whole
  screw pass happen on the flat wall pre-tilt.
- Why the course datum had to be the sills, not the wall base: on a main-storey wall the
  two datums are 13-7/16" apart (`platform.py` extends the wall down over the floor rim
  band), and that mismatch used to leave a field course a half inch off an opening's own
  head or sill course before the datum was corrected.
- The girt-course phase sweep: at the old -3-1/2" phase, the opening rule was head/sill
  mirrored from the current one, and that phase is no longer available — at 24" it opens a
  24.75" bay on nine walls and `structural.girt_course_spacing` fails it. Phase zero is the
  swept winner among phases that keep every bay at or under 24.00": 13 opening edges land
  exactly on a course line, 30 sit in the 7" shadow of one. Full sweep in
  `notes/outie_window_truss_detail.md`.
- Why no window moved when the stack changed: the mount plane is the outermost furring
  layer's outer face, and the 6" stack simply comes out a different way now (a 4-1/2" block
  plus a 1-1/2" girt instead of four 1-1/2" layers) — the outer face didn't move even though
  its makeup did.
- The cladding swap was 1/2" of exposed snap-lock standing seam to 1-1/4" of exposed-fastener
  PBR panel — that 3/4" delta is what pushed `_WALL_OUTBOARD_IN` to 7.25" and dragged
  `roof_trim.py`, `breezeway.py`, the garage wall lines, and exterior electrical with it.
  Only the cladding return depth at a jamb changed with the swap; interior geometry did not,
  because walls align on `face("sheathing-ext")`.
- The garage only moved 3/8" of that same delta, because `params/breezeway.py` was also
  carrying a 3/8" rainscreen furring on the garage face that `GARAGE_WALL_2X6` dropped — a
  correction, not a rounding error.
- Mineral wool was swept from most stud bays by an owner cost review: mineral wool costs 2x
  installed versus fibreglass, reads the same 116 perm-in either way, and published STC
  tables separate assemblies by mass and decoupling, not by which wool sits in the bay. The
  batt itself is worth $4,500-6,300 for 0.9 of the 2.7-point `wall_r` shortfall; the other
  1.8 points were never in the bay to begin with.
- A sibling cladding assembly (rather than the per-wall `layer_materials` override) was the
  obvious first move and was rejected: it would have stripped the oak window stools from
  every window on a board-and-batten wall (`plan/millwork.py` scopes them to
  `("EXT_2X6",)`), minted new `opening_perimeter:` / `wall_roof:` / `wall_foundation:` keys
  and goldens, broken the exact-key star overrides in `plan/transitions.py`, and added a key
  to every table keyed by assembly. `W-S-S1` is `PLANT_EXT_2X6_HUMID` while `W-S-W4` on the
  other cladding line is too — the plant room straddles the split, and the per-wall override
  handles that without forking either assembly.
- Delivered cost of the board-and-batten-on-two-elevations switch: +$2,200 to +$5,600,
  measured line-to-line against an all-PBR baseline.
- A `corner_style_end="4-stud"` override authored on only one incident wall used to never
  take effect, and this was a real bug, not a documentation gap: the exterior loop is a CCW
  chain, so every wall's `end` is the *next* wall's `start`, and `resolve/topology.py` gave
  L-corner ownership to whichever wall *starts* there. A style authored on the wall that only
  ever *butts* the corner could never reach the pack. The fix — `resolve/framing/
  solver.py::frame_model` now resolving a corner's style from BOTH incident walls — is what
  makes an override on either wall take effect.
- The APA/BASC objection to a solid 4-stud corner post is that it is an insulable void with
  nothing in it. It doesn't apply on this house specifically because the primary insulation
  is the continuous exterior closed-cell foam, outboard of the post — the post itself never
  needed a cavity to hold batt in the first place, unlike a conventional insulated-cavity
  wall.
- The retired corner detail was the Larsen/Swinburne corner box (FHB, Jan 2024): two 1/2"
  OSB rips per corner per storey (24 total), one along each wall's own outrigger band,
  meeting at the true building corner to close both outboard faces of the ~5"x5" full-height
  void that band's own 45° mitre left standing open. A girt band has no such void — the
  courses are horizontal and butt at the corner, so each course closes its own band as it
  goes and there is nothing full-height left to cap.
- IRC R703.15's through-foam furring table is not the applicable provision for the girt/
  block crossings: every fastener there is wood-to-wood with continuous lateral support and
  nothing bears on foam, which is the condition that table is written for.
- The board-and-batten appearance's ten registrations, name by name: `BOARD_BATTEN_PROFILE`
  + the `metalPanelProfileForFinish` branch (`ui/src/three/materials.ts`), `FINISH_BASE`
  (`ui/src/nordic/palette.ts`), `_FINISH_BASE` and `_METAL_PANEL_FINISHES`
  (`emit/gltf/palette.py`), `DETAIL_FILL` + `DETAIL_HATCH` (`emit/draw/palette.py`), the
  mirrored `DETAIL_FILL` (`ui/src/components/DetailCanvas.tsx`), and `_BATTEN_PITCH_M` with
  a finish-first branch (`emit/draw/elevation_finish.py`).
- The layout-grid-struck-from-the-corner finding was an audit result, not a change: it was
  already correct and the audit did not touch it. It survived the catlin truss because the
  girts are horizontal, so what phase-locks to the 16" module now is their blocks rather
  than the band itself — the promise (the screw lands on the stud) is the same one as before.

## Bearing lines and floor decks

### Doubled joist under W-M-HS3/HS4 (2026-12-19)

W-S-SN3 went BEARING (decision 22), so ~240 plf plus `BM-S-BATH-E`'s 570 lb point comes down
onto HS3/HS4. Those walls stood mid-bay on FS-M-STAIR's TJIs (lines 261 3/8" and 277 3/8",
stud band 267 1/4"-270 3/4"), so R502.4's doubled joists were missing. Fix: `extra_lines=268"`
plus a 2-ply `JoistReinforcement` with `at` y=269", so the sister lands north at 270 5/16" and
both plies stand in the band. Blocking was left off: R502.4 asks only for doubled joists, and the
bays carry bath2 services. Bays are now 6 5/8" and 9 3/8", inside the 6" `floor_lines` minimum.

### The firebox got a pocket, and the pocket got the engine a blind `RoughOpening` (2026-09-20)

Three things were wrong with `EQ-M-FIREPLACE` and one of them caused the other two. It was
**fan-forced**, not infrared — the Amantii BI-30-XTRASLIM's manual names a `MOTOR HEATER 19W`
and warns against covering the *fan outlet*, and the words "infrared" and "quartz" appear
nowhere in it — and the owner wanted radiant warmth. It was **sole-source**, which this
house's own sweep said in as many words: *"EVERY UNIT ON THE MARKET THAT IS 26-32" WIDE AND
≤ 6" DEEP AND HARDWIREABLE IS AN AMANTII."* And its head was a deliberate cut course.

**The 4 1/2" recess was the sole-source constraint and nothing else was.** Depth is what buys
brands in this class — 6"→8" adds one, 8"→10" adds four brands and twelve units, 10"→11 1/2"
adds one more — while brand coverage is FLAT from 29 1/2" to 36" of width. So the change is
almost entirely *behind* the brick, where the material is wood framing: the pocket went to
**11 1/2" off the brick face**, which is the building's hard ceiling (brick + tie gap + gwb +
stud cavity, stopping at the sheathing's inner face). Deeper means moving the panel west off
`W-B-E1`'s pour and onto the joists at 236 plf against a 50 plf limit — refused, and it is
`notes/east_breast_bearing.md`'s lead ⚠. Roughly ten brands accept the pocket now against two
before it, and the infrared tier is among them.

**The premise check, made once and then dropped.** Both fan-forced and infrared units in this
class are capped at 1500 W / ~5,118 Btu/h; every "infrared" unit here still has a blower; and
ordinary glass is opaque above ~3 µm, so the radiant fraction leaves through a louver *below*
the glass at shin height. A quartz tube is 60-75% radiant against 40-60% for a sheathed
element — real, and smaller than the marketing. **The deeper pocket is worth building on
supplier redundancy alone. Infrared is a bonus it happens to unlock.**

Height was then the only free variable, and one value was much better than its neighbours:
**24"**, which puts the head at 48" AFF = **18 courses exactly**, the sill already at 9, the
panel top already at 24, and the spandrel to the mantel at 6. The deliberate cut course
disappears. It was only reachable because of the depth: at 4 1/2" the appliance sat FLUSH and
the brick opening WAS its frame, so ~1" of daylight over a trimless unit had nothing to hide
behind; at 11 1/2" the unit sits BEHIND the aperture and the same difference reads as a shadow
in a four-sided reveal. **An aperture that reveals is more forgiving than one that frames.**

**What it cost the engine: `RoughOpening.depth`.** A blind recess was not authorable — and
`plan/mep_supply.py` records the schema change being considered and declined once already,
for the wall hydrants' 12.5 sq in of over-cut gypsum. A fireplace pocket is a much better
reason: authored as a through hole it would have deleted 4.9 SF of sheathing, ccSPF, girt and
cladding to the east yard, counted as east glazing in `wwr`, billed as a window at
`preferences.window_u` in the block load, and raised an `integrity.reveal_concentric` UNKNOWN.
`depth_from` came with it, because the two real cases open on opposite faces: a firebox pocket
opens into the room, a hydrant bore opens on the yard and stops at its seat inside the cavity.
**The change paid for itself twice** — both hydrants are blind now and the over-cut is closed.

**The one consequence nobody predicted:** a blind bore no longer punches a hole in a wall's
ELEVATION silhouette, because that silhouette is the union of every layer's projection and the
layer behind the recess is whole. That is geometrically right — from the yard the wall really
is solid behind the bore, and what a viewer sees is a recess — but it means the two hydrant
holes reach the south elevation through their own symbols rather than through a void. The
outermost layer is still cut; `test_e11_wall_penetrations` pins both halves.

**The appliance, twice.** The first selection was an Innoflame 28" on one argument — the only
unit in the field with a manual-grade hardwire procedure. The owner looked at it and it is an
ugly appliance. **That argument had already died**: the cavity carries a recessed receptacle
AND a hardwire J-box on the one dedicated circuit (owner's call), so "can it be hardwired"
stops being a selection criterion and looks become one. The unit is a **ClassicFlame
28II042FGL** — infrared quartz, better made, and carrying a GENUINE CSA certification rather
than the word "CSA" in a listing, which closes the biggest plan-review risk in the change. It
is **cord-only and must stay cord-only**: its safety story is the Safer Plug thermal-sensing
plug. Material $1,450-1,650 → $360-460, and the saving is a side effect of no longer being
sole-sourced, not the reason for any of it.

### The fireplace stub became three piers, and `FO-M-FIRE` went with it (2026-09-19)

`W-M-FIRE-STUB` rose from `W-B-E1`'s pour at −13 7/16" through `FS-M-EAST`'s joist zone to the
finished floor. To let it through, `FO-M-FIRE` framed a 47 3/4" × 12 5/8" hole — a 2-ply LVL
header, four full-span 17'-11" trimmer plies, two LUS, two HHUS410 and I-joist web stiffeners.

**The premise all of that rested on was never true.** `notes/east_breast_bearing.md` §4 said
the brick *"cuts them short of that bearing, so no joist can reach its east support"*. The
brick is 3 5/8" thick and stands 2 1/2" clear of a 5 1/2" mudsill: a joist passes *through* it
and reaches its seat intact. The panel never needed a joist-free strip; it needed two holes.

So the stub is three piers — 12 1/8" / 12" / 12 1/8" — and the pockets are real gaps between
them, on joists 006 (y = 96") and 007 (y = 112"), 3/4" clear of each 2 1/2" flange. That is
the same idiom the firebox opening already used one level up: *the gap between elements, not a
subtraction from one*. It is what makes the geometry true — the joists run through open air,
not through a masonry layer no check can see.

Four things were considered and rejected, and the reasons are worth keeping:

- **A `DeckPenetration` element.** Owner: *"not as a DeckPenetration. The items should go
  around joists when possible, and this just leaves a gap in the subfloor."* The engine change
  is a derived cut plus a clearance check, not a new model element.
- **A notch in one wall.** The engine has no `voids` path on a `Wall` short of a `Window` or a
  `Door`, and an invisible notch is exactly the condition that earned a `masonry_slot`
  engineering deferral. Three piers make the deferral unnecessary; the NOTE in
  `engineering/deferred.py` says so, so nobody re-derives it.
- **Steel or a cast ligature over the pockets.** The plinth's own first course spans each 4"
  gap with a foot of bearing either side: 27.6 in-lb on S = 3.06 in³ = **9 psi** against
  ~40 psi allowable flexural tension normal to bed joints, and it arches before it bends.
- **Re-rating the brick $/SF down** to match 19.6 SF. Three piers laid to a framer's as-built
  joist lines is fussier per SF than one 44 1/4" stub, so that would deduct twice.

What it bought, measured off `haus takeoff`: 1.75x11.875 LVL **284 → 204 LF**,
2-1.75x11.875 LVL **16 → 8 LF**, I-joist **2348 → 2388 LF** (the two cut joists run whole
again), LUS **−2**, HHUS410 **−2**, brick **20.4 → 19.6 SF**, plywood-subfloor **3181.8 →
3184.6 SF** — still 100 sheets. And it retired the last Source line in
`notes/east_breast_bearing.md`: *"Joist manufacturer's I-joist framing guide — the document §4
requires and this note does not have."* That deletion is the headline.

The engine side is decision **#78**. `resolve/through_deck.py` derives the sheet cut from the
wall's own footprint plus a 1/2" saw clearance, less every member footprint; nothing enters
`opening_boxes`, so no joist is clipped and no chase is offered to a riser.
`structural.through_deck_clearance` grades the pairs. Two traps cost real time: the predicate
must read FRAMING extents (`base_ref_z_m` / `plate_top_z_m`) — on body extents `W-M-E1`
qualifies and every platform-framed exterior wall subtracts a 6" strip of subfloor along its
run — and the footprint must be *contained* in the deck outline, because a deck outline runs
to the axis of the line it dies into and `W-G-S` overlaps the two breezeway landings by 59 and
285 sq in that way.

Four errata were fixed first, in their own commit, all verified against the model: two joists
were cut and headed, not "three or four"; the opening cut the **subfloor**, not `RM-B-GYM`'s
gypsum (`deck_void_face` reads a mostly-filled chase as no void); `structural.floor_opening_header`
never emitted on it at all; and 15/16" of brick does stand below the gym's ceiling plane.


- `INT_2X6_BRG_PLUMBING` was chosen over bare `INT_2X6_PLUMBING` specifically to keep the
  5 1/2" fiberglass batt the staggered wall's cavity had — the swap doesn't silently strip
  the insulation.
- `BM-S-BATH-E`'s ply count: the demand at this beam is ~600 lb; two plies of
  1.75x11.875 LVL carry it many times over and would satisfy bending alone, but two plies
  is only 3.5" wide, and the 4.77" attic partition standing on the beam would overhang
  0.65" each side. Three plies (5.25") was chosen to match the bearing width, not because
  bending demanded it — it happens to land on the same section as `BM-S-HALL`, one LVL
  depth on the job.
- `SL-M-DECK` is what is left of the old 1,233 SF cast deck. The deck's soffit lands on the
  shared bearing seat, and so does the underside of the gasket under the wood bays' shared
  2x6 mudsill. The seat and depth constants sit in `params/main_deck.py` rather than the
  editable storey file precisely because they are not something a UI edit should be able
  to move.
- The basement's mixed ceiling used to be tuned to one *depth* (12 5/8") rather than one
  *seat*. That depth matched the finished floors but left the I-joists resolving inside the
  top foot of the pour, with nothing between wood and concrete. It was changed to a shared
  flat bearing seat at -13 7/16" instead, giving one plate for studs and joists and no step
  in the forms. `structural.mixed_deck_bearing_seat` was written to hold this.
- The 2 1/16" step between the two gypsum ceiling faces at the `RM-B-GYM` boundary breaks
  down as 1/2" (the EPS deck form's steel rib) + 1 9/16" (the deck being deeper than the
  wood bay). The model states only the 1 9/16" it can derive from geometry — the rib's 1/2"
  belongs to the EPS form, and EPS is never modelled in this engine, so that portion is not
  represented even though the physical step is real.
- The derived finish band (`_BAND_Y`) carried a sheet-vinyl hall band, then briefly a
  solid-oak south bay for part of it. Both were deleted rather than replaced: the hall now
  takes the room's field `lvp`, and `RM-M-BATH1`/`RM-M-LAUNDRY` were retyped onto the same
  plank so `vinyl-sheet` has left this storey entirely; the south bay is that same plank.
- The two mudroom closet doors are `D-M-MECH` (on `W-M-MECH-S`) and `D-M-MUDC` (on
  `W-M-MUDC-N`); both open into the mudroom, which is what settled their tile.
- The mudroom suite (`RM-M-MUDROOM`, `RM-M-MECH`, `RM-M-MUD-CLOSET`) took LVP for a few
  hours on 2026-09-05, before the doorway adjacency to `D-M-MECH`/`D-M-MUDC` was checked
  against the hall. Correcting it to porcelain cost +$298 to +$627 delivered.
- The two flush walking-plane legs run `y=13'` (17.9 lf) and `x=18'` (13.6 lf). The oak bay
  along the `y=13'` leg was tried and withdrawn the same day (2026-09-05). Oak finishes at
  +1 1/2"; against the cap's +15/16" that leg would have needed a 9/16" reducer,
  which could not be designed out because `structural.mixed_deck_bearing_seat` only gives
  the cap 1/16" of lift, not 9/16". The height mismatch was undesirable, so the bay
  reverted to plank: -$1,980 to -$2,751 delivered, and the `oak` price row fell back under
  its sand-and-finish mobilisation minimum. Oak survives only in the two studies, where
  nothing meets a cap.
- Bug (fixed 2026-09-05): the finish zone's outline was deliberately drawn over-extended
  past the room on three sides, on the documented promise that `resolve/rooms.py` clips a
  zone. It clipped the AREA calculation but not the drawn ring, so the living-room floor
  rendered a foot outside the east and south walls at 0 FAIL. The engine fix makes an
  authored zone draw clipped, the way a derived one always did.
- `notes/mixed_deck_movement_joint.md`'s "no fibres" clause for the polished cream mix was
  superseded 2026-09-03: it now runs micro-monofilament PP at ~1.5 lb/cy (`DECK_CAP_MIX`, named
  `POLISHED_MIX` until 2026-09-12).
  Macro fibre and steel remain excluded — the distinction between "no fibres" and "no
  macro/steel fibres" is the whole finding.
- `FS-S-EAST` is unchanged from the old whole-floor `FS-SECOND`; only the west field became
  open-web truss. Both fields were kept at 11 7/8" deliberately, same depth and same
  stiffness class, so the split needs no movement joint and no finish break, unlike the
  basement's concrete/wood boundary.
- The second floor's shared x=18' plate used to be split on the centreline between the
  truss and I-joist fields. That shorted the truss's seat, since an open-web floor truss
  wants 3" of bearing where an I-joist is satisfied with 1¾" — hence the deliberate
  3½"/2" asymmetric split now in `params/second_deck.py`.

## Attic and roof

### One formed drip edge per edge, pitched, and the sheets draw only its cut (2026-09-26)

The eave metal did not follow the pitch. The corner trim, the authored drip `Flashing` and
the rake stubs were all level boxes; on the house the drip and the corner trim were two
pieces of metal doing one job; and A-585 drew a schematic level drip, apron and box gutter
over a garage that has none of them, while its crop cut off the real fascia and K-gutter.

- **`EaveTrim.drip_edge`** (`EaveDripEdge`, opt-in) derives one formed piece per edge in
  `resolve/roof_drip_edge.py` from `trim_bands.formed_drip_legs`: a flange on the deck at the
  pitch, a nose over the deck edge, a face, a 45° kick. Each leg is a `FramedMember` with a
  true `section_ring`, swept by `member_solid` — so the glTF, the viewer, IFC (extruded on
  eaves, faceted on rakes) and every section cut draw the same shape. The 1/2" nominal shell
  stays, deliberately exaggerated.
- **House:** the piece REPLACES the corner trim on all four edges, on the same face plane and
  4" leg, so the gutter and leader numbers did not move. The level `TR-RF-DRIP-W/E` and the
  four `TR-RF-DRIP-S/N*` rake stubs are gone. **Garage and canopy:** it laps the metal
  fascia; on a guttered eave the face stops at the rim and the kick starts past the gutter's
  back sheet.
- **FORTIFIED §4.5** credits the derived piece by side and grades its flange: 2" on the deck
  PASSes, less FAILs. Billing is once per run, along the face, as `drip_flashing`
  (`corner_trim` fell to 0 LF; `drip_flashing` rose to 421 LF with the garage and canopy
  pieces, which carried no drip at all before).
- **A-585** got its own transition (`TR-CATLIN-GARAGE-EAVE`, `overhang-eave`, garage notes),
  and `detail_derive` widens a wall→roof crop to hold the roof's trim. The eave overlays now
  draw no metal: labels are anchored on the sliced members.
- Found on the way: the IFC birdsmouth profile was written with its local Y pointing DOWN
  (a vertically mirrored notch); the generalised sweep now orients Y up, pinned by a bbox
  parity test. The elevation golden also never read a `GSweep`'s profile z.

- **Knee walls to a hot roof.** The attic used to be 5'-0" knee walls at 4:12, from a
  MISREADING of R305 — that every square foot of a sloped-ceiling room needs 5'-0" of
  headroom. Minn. R.1309.0305 R305.1 Exception 1 and IRC R304.1/R304.3 scope both clauses
  to the *required* floor area (70 sf), not the whole room, and R304.3 says floor under
  5'-0" simply doesn't count rather than disqualifying the room.
  `code.R305_ceiling_height` used to grade the whole room; it was fixed in the same pass
  that removed the knee walls. With the knee walls gone the pitch was free to be whatever
  the headroom wanted, and 6:12 is the shallowest standard pitch that carries the rooms.
  - The building got 1'-9 1/2" SHORTER (ridge 32'-0 5/8" → 30'-3"), the envelope lost ~572
    sf of `EXT_2X6` for +89 sf of roof, and six windows came out. Measured, not asserted:
    `haus takeoff --csv` before/after puts the redesign at -$19,400 to -$36,200. The same
    before/after run also moved by three PRICING fixes found in passing and unrelated to
    the attic — an `icf-eps` double-bill removed, and the missing
    `closed-cell-spray-foam:1.0` and `WT-2748`/`WT-2748-T` rows added — netting +$3,100 of
    previously invisible cost. The all-in line-to-line delta between the two CSVs is
    therefore -$17,200 to -$32,300; the attic itself is the bigger number.

- **`RM-A-STUDIO` floor finish history.** The room carried `floor_finish=None` over a
  `plywood-underlayment-sanded` deck until 2026-09-09: a sanded plugged panel is walkable,
  not finished, so it needed a sealer allowance with no BOM row. Sheet vinyl retires both
  — `FS-ATTIC` drops to plain `plywood-subfloor`, the sealer allowance is deleted, and
  ~357 SF joins the house's existing `vinyl-sheet` buy at ~$4-8/SF. Seamless and
  waterproof, which a room with a wet bar wants.

- **R303.1's literal-reading risk, in full.** R303.1 says "the floor area of such rooms"
  and does not cite R304.3; R304.3's own operative words are scoped to R304.1's 70 sf. On
  the literal reading this room owes 8% of its whole 356 sf, is short, and is back on
  Exception 1. The finding prints BOTH areas and the section for exactly that conversation
  — see `_r303_floor_area` in `checks/code/residential/ventilation.py`, which carries
  the argument and its two known limits. `ResolvedRoom.head_limited_area_m2` measures to
  the roof UNDERSIDE (146 sf), which is why it disagrees with `code.R305_ceiling_height`'s
  190 sf off the rafter TOP.

- **Why the ERV hoods left the north gable.** Two passes moved them along the gable trying
  to get the intake off `FO-A-HALL`'s open well, and the gable was never survivable:
  `DU-ERV-EA`'s 18'-0" leg at +23'-0" ran through the rough openings of both north-gable
  windows, 8" above a 22'-0" sill in a 25'-0" head, across 2'-6" of each unit — and
  `CD-A-DATA-NE`, rerouted into the same band, crossed `WIN-A-N2` too. They ended up
  stacked on the west face at the NW chase instead.

- **The 0.4" vs 0.2" misconception on the PLANT run.** `DU-M-ERV-R-PLANT`'s route is
  LONGER, not shorter — 55'-8" against a 47'-5" straight-line estimate (9'-4" of the
  difference is rise, which an eyeballed estimate misses) — and is affordable only because
  the machine's rating point is 0.4" w.g., not the 0.2" several older comments still
  quote. The terminal being HIGH SIDEWALL rather than CEILING never gave up the height
  argument: humid air stratifies, so the extract must sit in the warm wet air at the top
  of the room, and 8'-6" is six inches under the ceiling — the argument was about height,
  not which direction the boot arrives from. Separation from `REG-S-HP-PLANT` improved
  again on 2026-09-04 when that supply moved from x=6'-8" to x=9'-4", giving 9'-2" across
  the 159 sf room.

- **Prior roof stack.** It was a vented batten roof, then a screwed nailbase stack: 1/2"
  taped ZIP → self-adhered deck vapour barrier → 3" + 3" polyiso → 5/8" OSB top deck on
  539 ten-inch SDWH screws → vapour-permeable synthetic underlayment → 1/4" ventilated mat
  → metal. R-55.1 at 19.9" deep, to clear a code minimum of R-49. The flash-and-batt
  replacement is 6.81" (perpendicular) thinner at R-53.2/13.1".
- Cost: -$12,200 to -$24,500 on the construction subtotal, of which $3,400-6,000 is a
  known phantom (roof sheathing is billed twice, in `envelope_layers` and again in
  `sheet_goods`; `also_in_sheet_goods` exists and `cli/prices.py::estimate_costs` never
  reads it). The honest saving is $8,800-18,500.

- **Ridge beam depth history.** The same plumb-cut arithmetic at 4:12 gave 13.10" and put
  the answer at 14" (`2-1.75x14 LVL`); before that the beam reached 11.875"
  (`3-1.75x11.875`), leaving the hanger seat and bottom flange 1.52" past the soffit. A
  ridge sized by bending rather than by the plumb cut would want 5 1/4" wide and the full
  LSSR header nail, rather than the 3 1/2" that takes the short one. **Re-sourced 2026-09-14:
  the short nail needs no ER-280 §3.2.2 penetration reduction** — C-C-2026 p. 178 publishes
  (14) 0.148 x 1-1/2 sloped-only on DF/SP at 1,175 lbf outright, and on a TJI the governing
  number is the joist's end bearing (1,090 lbf, TJ-4000 p. 15) either way.
- The beam is ordered as three 12s rather than one 36' stick: same lineal feet, no offcut
  at 36', and a 106 lb ply instead of a 317 lb one (36' at 8.8 lb/ft/ply — this section's
  own weight, not `notes/ridge_beam_detail.md`'s 7.7 lb/ft/ply, which was struck for the
  retired 14" depth; scale by depth, width is unchanged — a 20' ply at the same rate is
  176 lb). Every piece at any depth this beam has been is a two-framer carry — no ply of
  this beam has ever needed a crane, including the 36' one-piece alternative it avoids.

## Windows and facade

**RO ladder.** 36" is the next rung up from the 27"/30" caps and breaks THREE studs (two on
a bay centre), which is why the 42" `WT-4248` sat on a bay centre until it was retired.

**Width/height family derivations.**

The juliet family (`WIN-A-S-JUL-W`/`-E`) was the house's longest-running off-module
exception. It centred on a stud line at 18" wide; widening to 24" could only go outward —
the 14" bearing pier under the ridge pins the inboard jambs — so each centre landed 3" off
module and `structural.window_framing_module` reported both. What ended the exception was
not a fifth attempt at the width but the grid moving under it: once the exterior assembly
began laying out from the layout line, 16'-0"/20'-0" became stud lines 5" further out, and
the pair fit with no retype. A further widening from 24" to 27" grew each unit 1 1/2" per
side, so the centres did not move at all; the clear bearing pier under `RB-HOUSE`'s south
bearing point closed from 24" to 21" against a 14" requirement — spent slack, not a new
constraint. At 6:12 the rake gives 7'-6 3/4" over the outer jambs, and a 64" unit on the
gable's 2'-8" sill wants 8'-2" — so the pair retyped to the width-identical WT-2754 (WT-2764
stayed catalog-only).

`WT-2748`'s sill/head datums were claimed as 2'-6"/6'-6" in this document until
**2026-09-06**. Commit `c2ed5b9d` ("Close the sunken garden's structural loop") moved all
three east sills 2'-6"→2'-8" in one silent hunk of a retaining-wall change, and every
comment quoting the old pair went stale at once. The corrected 6'-8" head — the house's own
door-head line — is a better fact than the one it replaced, not merely a correction.

**What ONE GRID PER FACADE retired.** Unifying the grid dissolved five separate defects that
had all been the same problem in different costumes: node moves made purely to buy phase
(`N-A-V1` to 22'-8" for the south gable, four more in the E/W pass); the "spent" 31'-4" west
column; the east knee band's 4" miss; the north gable's asymmetry; and the juliet pair's
accepted 3" off-module exception. All five dissolved when the grid was unified, at a cost of
20 windows moving 3"–8". The interior centreline used to run three storeys on three
different phases, each of its twelve segments restarting the module at its own start node,
before it opted into `layout_origin="line"`.

**Columns.**

The west face's four lower stations (5'-4", 10'-8", 20'-0", 24'-8") shifted 4" together
when the face re-hung on the house grid.

The west face's fifth column (31'-4") was recovered after having been spent: the second
storey's mechanical chase took its south corners 3 1/8" south so its face lands on
`FX-S-BATH1-SH`'s apron line; `N-S-CH3` moved with them; and `W-S-W1`'s grid re-phased out
from under `WIN-S-BATH-W`, which rode south to the bay centre that move created. With one
grid per line there is no per-segment phase left for a node move to disturb, so the window
returned to 31'-4" under `WIN-M-MUD` and the chase kept its 3 1/8". The 10'-8" suite header
used to cross the top ladder-backing rung at `W-S-W3`'s tee (the solver had omitted that one
nonstructural rung); the 4" the window moved took the header off it, and the backing is
complete again.

The north face used to carry a column at x=29'-4" (`WIN-M-KITCH`/`WIN-S-HALL-N`, moved there
from x=28'-0" to bring `WIN-M-KITCH` onto `FURN-M-KIT-SINKBASE` below). It was a
three-storey column until the 6:12 rake pulled `WIN-A-N2` off 29'-4" and inboard to the
gable, leaving a two-storey stack. On **2026-09-06** `WIN-S-HALL-N` moved west to 24'-0" and
the stack went with it, trading that column of two for the rectangle of four now described
in keep5.md — a precedent, not a general rule.

The face got a column back the same day, at the other end, for a different reason:
`WIN-S-BED3-N` was built to complete the north-east corner pair with `WIN-M-KITCH-N`/
`WIN-M-KIT-E` below (each unit 2'-0" off the corner). It also took `RM-S-BED3` off R303.1
Exception 1 (12.2 sf glazed/6.1 sf openable against 10.32 sf required) — a shortfall the
withdrawn 23'-4" unit below had also fixed and the moves had given back. Where a shortfall
and a composition want the same window, take both.

**The window built and withdrawn (2026-09-06).** A fourth window, also initially tagged
`WIN-S-BED3-N`, was built as a WT-1436 at x=23'-4" to fill the north gable's lower-east
corner, and withdrawn the same day in favor of the moves above — 23'-4" was the only station
the module and node `N-S-B5` allowed, 8" off the ideal and aligned with no column. Its one
lasting mark: `FURN-S-BED3-WARD` and `FURN-S-DESK3` swapped slots to clear the north wall in
`placeables.py`, and the swap is still needed today, because the wardrobe stood over x
22'-1.5"..24'-1.5" and `WIN-S-HALL-N`'s RO is 22'-10 1/2"..25'-1 1/2". The desk that took
its slot has a 30" top, which the 2026-09-10 sill drop put 2 1/2" UNDER — a desk under a
window, the way the Study 2 table sits under `WIN-S-STUDY1`, and ungraded either way. The
tag was reused within
hours for the WT-1424 at x=34'-0" that stands now — a different wall of the same room, a
different argument entirely.

**Rows.**

The east second storey used to run a perfect 9'-0" beat sitting 10" north of the centreline
(5'-4" of wall south, 3'-8" north). Centring it first took `N-S-E2` to 17'-8" and `N-S-E3`
to 26'-8" to buy phase, and the bedroom bays became 8'-8"/9'-0"/9'-4" to pay for it —
shrinking BED1 (whose R303.1 margin is 0.05 sf) and growing BED3 (which has two windows).
Those node positions are now incidental (the grid no longer depends on them), but the room
sizes they set are real and still govern. The inner pair then moved 4" outward onto the
unified grid, giving the row the even 9'-4" beat, three times over, described in keep5.md.

`WIN-M-LIV-E2` moved 12'-0" → 13'-4" on **2026-08-27** (one stud line north, to stack under
`WIN-S-BED1`); this passage said 12'-0" until **2026-09-06**. `N-M-E1` and `W-M-E2` were
removed when the wall was merged for `WIN-M-EAST-MID`, and `WIN-M-DIN-E2` (the window the
blank stretch was originally measured north of) was retired with them.

**2026-09-06:** the pier between `WIN-M-LIV-E1` and `WIN-M-LIV-E2` became the fireplace — an
eight-unit BESTA relayout (three south, five north of it) with the seating turned onto it.

**2026-09-11, the sill went up and came back down the same day.** The morning's decision
raised the firebox sill 24" → 32" AFF; the owner looked at it and reversed it by evening.
The 32" case was sound and is worth keeping on the record, because it will be made again:
the pattern-language review C9 wanted fire at seated eye level, the retired SE-corner
unit's top sat at 28" (a foot under it, and unraisable there — `WIN-M-LIV-E1`'s rough
opening was directly over it), 32" bought a 14" rise onto that old top, it landed on course
12 exactly, and it put the firebox sill on the east window row's own 2'-8" line so one datum
served four openings. What beat it was not an error in any of that. At 32" the opening reads
as a picture hung on a wall rather than as a hearth; 32" of blank plinth under a 20 5/8" hole
makes the 45 1/2" panel top-heavy; and the seated sightline the rise was bought for is met
from the armchairs at 5'-2" regardless. **A preference overruled a design argument.** The
reversal costs the shared sill line with `WIN-M-LIV-E1`/`-E2` and drops the flame centre from
42 3/16" to 34 3/16" AFF, ~12" below a seated eye instead of ~5".

Two things held it flat. The 8" the plinth lost went into `W-M-FIRE-HEAD` (11 3/8" → 19 3/8"),
not into the panel, so the top stayed at 64 15/16" absolute — mantel still on the brick, the
hand-measured 0" BESTA gaps still true, brick still 20.4 SF. And the opening HEIGHT never
moved, so the head stayed a cut course (19.7 modular courses at the old sill, 16.7 at the
new) and the 24" sill is 9 courses exactly, as 32" was 12.

**The lintel stopped being prose.** It had been named in `plan/storeys/main.py`,
`plan/electrical.py` and `houses/catlin/CLAUDE.md` and modelled in none of them. There is no
lintel element type in the engine and `FIREPLACE_BRICK_WYTHE` carries no `MasonrySpec`, so
the schema choice was a `Beam` or a priced allowance. The `Beam` went in — `BM-M-FIRE-LINTEL`,
`N-M-FIRE-JS-S`→`N-M-FIRE-JN-N` so the two jamb piers' existing `open_end` nodes give it 8"
of bearing each end with nothing invented. Two things about it are compromises rather than
facts: `size="3.5x3.5"` is the L3-1/2 x 3-1/2 x 1/4 angle's BOUNDING BOX, because
`resolve/framing/profiles.cross_section` parses that spelling and silently falls to a 1.5x5.5
rectangle for `"L3-1/2x3-1/2x1/4"` or anything with a trailing word; and a `Beam` bills
through its `assembly` as a cubic-yard `beam · <assembly>` row, which is the wrong shape for
an angle, so this one carries no assembly, bills $0, and wants an `[allowances]` lump instead.
The real steel is named in `engineering_note` (a `Beam` has no `source` field).

**The `Mount.elevation` datum was settled by reading the resolver, not the comments.**
`plan/placeables.py`'s mantel note says the datum is the framing floor and `plan/electrical.py`
described `EQ-M-FIREPLACE`'s `inch(32)` as 32" AFF; both could not be right.
`resolve/placeables.py::_floor_elevation` returns `room_finished_floor_elevation(...)` and
`resolved_mount_elevation` adds the mount to it — **the FINISHED floor** — with the structural
plane kept only for what a ceiling mount hangs from. The resolved model agreed: the fireplace
came out at 32 15/16" absolute for an authored 32". So the equipment was right and the mantel
comment is stale, and the mantel, authored `inch(64.9375)` on the old reading, resolves to
65 7/8" absolute and **would float 15/16" off the brick it is supposed to cap, at 0 FAIL**.
Fixed the same day in a separate pass, since `plan/placeables.py` was not this change's to
edit: it authors `inch(64)` now, and the resolved model puts the mantel base and
`W-M-FIRE-HEAD`'s top at the same 1.6494125 m. The lesson worth keeping is that the bug was
INVISIBLE to every gate — a placeable is graded against clearance zones and doors, never
against the wall it is mounted on, so a stale datum comment is the only thing that was ever
wrong and the only thing that could have caught it.

Before the fireplace was a real modelled void, `SB-M-FIRE-MANTEL` was a `ResolvedShelfBank`
with no position, and no emitter reads `model.shelf_banks` — so it was a cut list and
nothing else, absent from the 3D and from every clearance check. It was replaced by the
wall-mounted placeable (`FURN-M-FIRE-MANTEL`/`FT-MANTEL-WALNUT-46`) described in keep5.md.

The old note claiming `FO-M-FIRE`'s span "crosses IRC R502.10's 4'-0" line" was an erratum
twice over: `haus check` grades floor-opening headers at EIGHT feet, and R502.10.1 is a
sawn-lumber rule the engine now gates on a sawn-joist profile — the I-joist opening was
never on that line to begin with.

The knee band deletion removed ~572 sf of `EXT_2X6`, along with four window units, four
bucks, four flashings, and eight jamb returns.

**Head lines.** `WIN-S-BED3`'s own source note in `second.py` claimed a 3'-0" head until
**2026-09-06**; the authored value was `ft(4)` (4'-0") the whole time. Correcting the prose
moved nothing.

**The west face's 14" family left the 6'-0" head line for the 4'-6" centre line
(2026-09-12, owner's call on the facade).** Four leaves — `WIN-M-BATH1-W`, `WIN-M-MUD`,
`WIN-S-VANITY-W`, `WIN-S-BATH-W`, every WT-1424 on the west face — went from a 4'-0" sill to
**3'-6"**. The arithmetic is exact, which is why it is a rule and not a nudge: a 27" unit
spans 36"..72" off its 3'-0" sill and is centred at **54"**; a 24"-tall unit at a 3'-6" sill
spans 42"..66" and is centred at **54"** as well. At the old 4'-0" sill the small units
shared the 6'-0" head and sat 6" high of the family's centre, so each one carried a deep
blank sill below it and the face read as two unrelated bands.

The trade is a real one and is worth stating: the house gains a composed facade and loses
the single head datum that made every west-face head one dimension. Three tests encoded the
old datum and were re-swept rather than suppressed — the facade-column test now asserts
6'-0" for the 27" units and the 4'-6" centre for the 14" units, so the new rule is pinned as
tightly as the one it replaced. Two tripwire counts moved with the sills and neither is a
design fact: girt-course exact edge hits fell **12 → 8** (a 3'-6" sill and a 5'-6" head land
between courses where 4'-0"/6'-0" landed on them) and the truss-block count rose
**1127 → 1131** (four openings' jamb stations re-packed). `structural.girt_course_spacing`
still passes and no course moved — the offset is still zero.

**It was committed by accident, in `92e7495a` ("concrete column refinement"), with no prose
and no test update**, and surfaced as three failing tests a commit later. The change itself
is kept; only its record was missing. The lesson is the one this log already carries about
silent drift: four windows moved 6" and every comment beside them still argued for the sill
they had left.

**Gables.**

The north gable's history: `WIN-A-N1` moved 7'-4"→8'-0", mirroring `WIN-A-N2` at 28'-0"
about x=18', then to 6'-8"/29'-4" when the three-storey column moved to bring `WIN-M-KITCH`
onto the sink below (`WIN-A-N1` moved with it to hold the mirror). The rake then moved it
again: a 36" unit on the gable's 2'-0" sill puts the head at 5'-0", needing 2×(60+2)=124"
of clearance to the outer jamb, and 6'-8" gives only 65" — landing the pair at
12'-0"/24'-0". It
went one bay further in to 13'-4"/22'-8" on **2026-09-03** and came back out to
12'-0"/24'-0" on **2026-09-06**, where it now sits.

**The return outboard is what squares the facade:** with `WIN-S-STAIR-N` moved to 12'-0" and
`WIN-S-HALL-N` in from 29'-4" to 24'-0", both gable units stack exactly on a second-storey
partner and the north face reads as one rectangle of four.

The 145" clearance once quoted for the rake-binding note was the slack the inboard
13'-4"/22'-8" pair had; at the current 12'-0"/24'-0" station the true figure is 130 1/2"
against 124" needed. `WIN-A-N1` was rehosted from `W-A-N2` to `W-A-N2B` on an earlier move.

**The rectangle narrowed to one width (2026-09-10).** All four north units were WT-3036, and
30x36 is 1:1.2 — square enough to read as a mistake in `elev_north.png`. The gable pair took
**WT-2736** and the second-storey pair **WT-2748** at a **3'-4" sill**, so the facade is
now two stacks of one 27" rough opening, 48" tall below and 36" above. Nothing moved: the
centres stay on 12'-0"/24'-0", but every offset had to grow 1 1/2" to keep them there,
because `from_node` resolves to the opening's near JAMB and not its centre
(`resolve/pipeline.py`'s `_opening_center`). That is the trap to know before any retype on
this facade — a pure type swap silently walks the whole rectangle sideways.

Three things settled the numbers. The attic could not grow taller with the pair below: a 48"
unit there needs 148" of run against 130 1/2" available, and buying the height off the sill
instead puts it under R312.2's 24".

The second-storey sill took two passes and the second one is the interesting half. The
girt rule asks for a head on a 24" multiple or a sill 3-1/2" above one, and the first pass
took the sill half at 2'-3 1/2". It was an exact hit and it sat visibly too low on the
facade. Going back to it turned up the real constraint: **a 48"-tall unit on a 24" module
cannot take either half cleanly.** The head half wants a 24" or 48" sill; the sill half
wants 27-1/2" or 51-1/2"; the two sets never intersect, so whichever edge lands on a
course, the other edge lands within 7" of one and casts a sliver. Both 2'-3 1/2" and 4'-0"
score 14 exact against 33 slivers — one board saved, one board wasted, net nothing.

So the pair was placed clear of every course rather than on one. The clear band is
2'-10 1/2" to 3'-5", and **3'-4"** is its top even inch: head at 88" with 8" to the 96"
course, sill datum at 36-1/2" with 11-1/2" to the 48" course. Four sliver edges became
zero, and the whole-house count went 33 → 31 at 12 exact hits. The lesson worth keeping is
that the NEW-OPENING RULE is a means, not the end — the end is no redundant board, and
when a unit's height puts the rule's two halves out of reach of each other, the gap
between courses is where it belongs. 3'-4" also keeps a full 16" over R312.2's trigger,
which is real margin rather than paper margin: `sill_m` is measured off the SUBFLOOR, so
an authored 24" would be 23 1/16" to an inspector's tape.

The narrowing paid out at the gable as well. Both jambs came inboard 1 1/2", so the rake
margin went 5" → 6 1/2", the radon riser's clearance to `WIN-A-N1` 9 5/8" → 11 1/8", and the
PV junction box's 5" → 6 1/2". None of those three is graded; a later rewidening spends all
of them back at once.

**The north second storey was never on the 6'-0" head line.** `CLAUDE.md` and `second.py`
both said it was until 2026-09-10. Commit `5487fd79` had raised both sills ft(3) → ft(3, 6)
in a silent hunk of another change, putting the head at 6'-6" against `WIN-S-BED3-N`'s
6'-0", and no prose followed. The retype leaves them at 7'-4", the highest heads on the
storey. The face is a row of three on one rectangle with a 14" corner unit outboard, and it
is now documented as one.

This document claimed the stair window sat at 12'-8" and argued an 8" miss, until
**2026-09-06**; that was never true — the authored offset always resolved to 13'-4", and
correcting the prose moved nothing. The move to 12'-0" is the one real change.

The south gable used to carry SIX openings; the corner pair (`WIN-A-S1`/`S4` at
3'-4"/32'-8") has since been deleted — 21 1/2" of roof over the floor there. The flankers
moved inward and shortened (WT-1448→WT-1436); the juliets underwent a width-identical
retype (WT-2764→WT-2754), so their centres, `from_node` offsets, and the 21" clear pier
were all untouched by that move.

Mirroring the east half of the south gable once required moving `N-A-V1` from 22'-4" to
22'-8", because `W-A-S4`'s bay centres were 4" out of phase with a mirror of `W-A-S1`'s;
that node no longer sets any grid, so the move is now only a wall-segmentation choice.

**WT-1424** used to also serve the 5' knee walls, where its 2'-0" height was the only one
that cleared the plate; those walls are 1 1/2" rafter plates now and carry no glazing at
all.

**East bearing wall (BED1/BED2) — the 30" exception and its reversal.**
`WIN-S-BED1`/`BED2` used to carry a 30" RO in a bearing wall, with `max_window_ro_bearing_in`
set to 30 to allow it. The reason given at the time: R303.1 wants 9.95 sf of glazing, a
27x36 gives only 6.75 sf, and "27" cannot reach it at any height that fits under the 9'-0"
plate."

That last clause was never checked, and it was false: R303.1 binds on area (width x
height), so the width cap only binds if height has run out — and it had not. 27x54 gives
10.125 sf / 5.063 sf openable, clearing BED1 (119.66 sf, needing 9.573/4.786) by +0.55/+0.28
and BED2 (124.32 sf, needing 9.945/4.973 — the binding room) by +0.18/+0.09 — wider margins
than the 30x48 it replaced (+0.43/+0.21 and +0.055/+0.027). On the shared 3'-0" sill the head
lands at 7'-6", leaving 18" to the 9'-0" top of wall; the built framing puts a 2-2x8 header
at 7'-6"→8'-1¼" under a plate whose underside is 8'-9", leaving 7¾" of cripple — there was
never a plate conflict to design around.

Both rooms are now `WT-2754`/`WT-2754-T`, and the preference reverted to 27" for the east
bearing wall, matching every other bearing wall in the house.

## Ventilation, ducts and soffits

### Stair supply has a named box and explicit branch (2026-11-01)

REG-S-HP-STAIR keeps its position and westward throw. The old generic damper neck stopped
about 3in short of DU-S-HP-SUP. TH-HP-STAIR-BOX-01 is now a 26ga 12x6x4 register box with
a centred 4in back collar; DU-S-HP-STAIR is its 50 cfm galvanized branch. The round collar
fits within the trunk's 8in height at the existing grille elevation. Both the neck's product
identity and its dimensioned connection are checked. [Detail](notes/stair_supply_connection.md).

### Plant supply has a connected rectangular terminal assembly (2026-11-01)

Moved REG-S-HP-PLANT east to (14′8″, 3′3″). A220V 12X06 without OBD, ZD12X6TZ,
26ga TH-HP-PLANT-BOOT-01 and removable collar replace the generic OBD neck and unmodeled
round-damper transition. DU-S-HP-SOUTH rises west of the bearing line and ends square on
its dimensioned inlet; the inlet elevation follows the resolved ceiling face. The actuator
is west, because the proposed east position conflicts with the feed. A gasketed PVC hatch
west of the grille permits separate actuator removal; geometry includes withdrawal paths.
One terminal allowance includes the complete assembly and hatch. See
[connection detail](notes/plant_supply_connection.md) for dimensions, seals and service.
Envelope fit passes are not a release of fabrication tolerances or hand/tool access;
physical dry fit is required before closing the liner. Window-wash performance is unverified.


### Air-distribution products named; hoods counted; 203 cfm (2026-10-31)

Every terminal, both hoods and the outdoor legs' insulation now name a basis-of-design part,
"or equal" (`notes/air_distribution_products.md`). Decisions and what they cost:

- **100 mm disc valves on the ERV**, one white family with System 1's aluminium. A valve loses
  more than the open diffuser it replaced (7.3 vs 4.0 Pa at 20 cfm, Trox LVS published), and
  on the one 30 cfm terminal (`REG-B-SUP2`) it governed the machine at 202 cfm: that one takes
  a 125 mm valve (8.2 Pa). Five floor extracts are 2 1/4x10 aluminium grilles on boots.
- **The hoods were never in the static budget.** `mep.erv_static_budget` summed only the
  radial terminals. Counted, with RenewAire FA8 curves (23.3 / 22.7 Pa), the governing
  extract column is 0.460 in. w.g. and the machine delivers **203.0 cfm, 2.0 under MN's 205** (203.9 after the review below).
  Accepted under the owner's 2026-10-30 shortfall policy and left to commissioning; the 10"
  hood is costed for the owner (budget §10.4). The same pass found the level-2 extract plenum
  read at 228 cfm (trunk plus its own branches) and fixed it.
- **Review (2026-10-31): two input errors had cancelled** (budget §10.6). Both risers were
  authored at 210 cfm, which neither carries anywhere (extract 164, supply 150), and the two
  basement plenums were read at their radials' 46/60 cfm on an 8" box's curve, where their 6"
  trunk collars pass 210 (15.2 Pa, not 0.5). Corrected, the machine delivers **203.9 cfm, 1.1
  under 205**, still inside the owner's band. The engine's own R403.5 figure is 195 since the
  finish-face areas of decision #82; 205 stays the note's target until the owner or AHJ says
  which floor area the rule means (exterior dimensions give 214).
- **The hoods had been typed 6" behind 8" legs since 2026-09-15**; `mep.duct_connectivity`
  now FAILs a run whose size differs from a one-collar machine's collar.
- **"2" R-8 wrap" named no product** (2" FRK is ~R-6). It is two 1" layers of AP Armaflex
  (R-8.4, 25/50 at each layer, its own vapour retarder), the same 12" OD. The wrap stops in
  the stud bay; the sheathing annulus is low-expansion foam, sealed with the ccSPF
  (`SP-*-ERV-*-SEAL`, billed as `wall-seal-8in`). Rejected: more R (no chase room, ~$10/yr),
  moving the EA hood, moving the machine.
- **The return filter stays 28x12, ordered as a custom 12x28x1.** No stocked size fits the
  29 1/4" plenum under 300 fpm (12x24 is 347 fpm; 12x30 needs a 30" hole).
- **Necks are modelled now and they found real conflicts** (`mep.terminal_neck_fit`):
  `DU-S-HP-SUITE` ran through the cripple over D-S-SUITE and moved 7" north with its grille;
  a SF-S-HP1 ladder rung ran across the return face (now headed off, and soffit headers stand
  outboard of the clear hole engine-wide); eleven other terminals moved 1/2"-5 3/8" off
  joists, studs, plates and other runs (note §13).
- **Trimless is not decided.** The comparison is note §12 (~$400-1,100 for five terminals).

### Nothing crosses the basement stair any more (2026-09-22)

The D3 lanes put four runs over `ST-B2M`: GYM and PLAY on the y=29'-6"/30'-6" belt then the
hall's x=17'-0" lane, and both basement conduits on y=29'/30'. No check saw it. R311.7.2
probed floors, roofs and soffits only, and `mep.run_in_finished_volume` graded
`RM-B-STAIR` against a flat 6'-8" that never reads the sloped nosings. The engine now does:
`resolve/stair_headroom.py` derives the flight's clear volume once. The check grades runs
against it exactly, since a 1" raceway is narrower than the sampling step, and the router
refuses it as a FIXED `stair` prism. Measured clearance over the nosing line, 80" required:

| Run | Before | After |
|---|---|---|
| `DU-B-ERV-R-GYM` | 0.7" | off the flight |
| `CD-B-KITCHEN` | 8.4" | off the flight |
| `DU-B-ERV-R-PLAY` | 15.6" | off the flight |
| `CD-B-DATA-MEDIA` | 17.3" | off the flight |

`DU-B-ERV-R-BATH` was not a headroom problem. It ran through `stringer-upper-0`,
`tread-upper-003` and `W-B-STR3`'s ledger, which the new prism also covers.

The plan was to put all three ducts through a deepened `SF-B-BATH`. That box cannot pass two
4" ducts east: `W-B-BA-E` holds the bath's vent, HW and CW risers at y 19'-3"..19'-10" and
`D-B-BATH` north of them, which leaves one staggered-stud gap of about 6 1/2". The owner's
call was **GYM through the workshop, PLAY through the soffit** (1 1/2" deeper, 86 15/16",
7'-2 7/8" clear), with both conduits beside PLAY. BATH now ends at a sidewall grille in
`W-B-STR3B`. `REG-B-SUP2` and `SP-B-CN-ERV-PLAY` moved 1' south, to y=25'. The router's own
proposals all went up into FS-M joist bays, across the joists, and failed
`mep.duct_joist_bay`, so the lanes were hand-drawn and judged by the checks. Every
framed-wall crossing is in a clear stud bay under the -15 5/8" top plate. With suppression
lifted, `mep.run_interference` and `mep.run_through_stud` report nothing new. The
`mep.erv_static_budget` worst path moved to the supply side through PLAY (0.344" vs the
old extract 0.338"), still delivering 207 cfm.

On 2026-09-23 `REG-B-SUP2` moved again, 5' south to (19', 20'), since the duct now arrives
from the south: it turns east at y=20' through `W-B-CN2` (the sleeve followed, tag kept), 5' less
hall duct. The register sits over the walk between the south bookcases and the sectional. Supply
static 0.342" -> 0.338", still governing by 0.0006"; PLAY is no longer the worst
`mep.run_route_efficiency` ratio (2.48 -> the coldstore stub's 2.41).

### The ERV hoods went to the north wall, and the chase was the wrong question (2026-09-15)

`DU-ERV-OA` had been stuck at 6" for weeks. `notes/erv_static_budget.md` §7 priced the 8"
upsize Broan's manual asks for at ~4.5 cfm delivered against a code margin of 0.7, and the
answer was always "blocked on the chase": at the riser's station an 8" envelope overran the
shaft's east face by an inch, and a four-step proof showed no ordering of four risers packed
out of it. That proof was correct and it answered the wrong question.

`DU-ERV-OA` runs main to basement only. It is the one leg in this system that never needed a
continuous basement-to-attic shaft, and it was in the shaft **solely because its hood was on
the WEST facade with the shaft in between**. Moving the hood to the north wall of `RM-M-MECH`
put the riser in the open closet at x=3'-4", where 8" is not tight. The upsize followed for
nothing, took the term 0.1318 -> 0.0315, and handed the governing side back to extract.
`DU-ERV-EA` went the same way and lost its jog: riser and hood now share one station.

**What the measurement found on the way there is the more useful half.** The original scan
was duct-against-duct and reported four interpenetrations in the chase. Re-run against pipes
as well, the two outdoor legs carried **twelve** — including `DU-ERV-EA`'s basement leg
running *inside* `PR-B-KITCH-DRAIN` for 4'-3", and its riser skewered at five separate
elevations by the six-vent bundle that crosses the chase westward at y=34'-6". None of that
had ever been graded, because nothing in this engine pairs a duct against a pipe. Both runs
are now clear of every duct and pipe in the house and of each other; the NW column's total
fell 45 -> 37, and the 37 that remain are plumbing's, not the ERV's.

**Three things this turned up that outlive it.** `ResolvedConduit` carries no per-vertex
elevations, only a start and an end, so the chase's nine conduits resolve as two-point
schematics — `CD-B-ATTIC-RISER` "rises" 24 ft while travelling 5'-6" horizontally. That, and
not the schematic radial plane, is what actually blocks `mep.duct_interference`. `haus route
--run` refuses every duct, though `routing/trades/duct.py` exists and the repo guide
advertises the flag. And `FS-M-MECH` had carried four risers through its joist field with no
floor opening declared at all; `FO-M-ERV-OA` and `FO-M-ERV-EA` are the first two drawn, and
the vents, the radon riser and the conduits still are not.

**ERV outdoor hoods moved off the north gable.** They used to sit at 8'/28' on the north
gable, and the argument for the gable did not survive measurement. It said "RM-M-MECH is
5'-11" x 2'-7", so no pair of hoods near the shaft can make ten feet" — the room is really
5'-3" x 1'-11" (`resolve/rooms.py` polygonizes from wall AXES and insets only by the lining,
so an exterior-wall room reads 6" past its own interior face), and the conclusion was only
ever true of a HORIZONTAL pair. It also said the main storey was too low at "20"-34" above
grade" — that is the 13 7/16" RIM BAND, not the 10'-0" wall; the interior band is
2'-10"..11'-10" above grade. Moving them to the stacked west-face siting saved 52.6 LF of R-8
wrapped 6" duct (`DU-ERV-OA` 32.3'→8.3', `DU-ERV-EA` 49.6'→21.0'), because both used to climb
24'-6" to the attic; it also empties the chase above the second storey, where four ducts used
to run and now two do. IRC M1506.3 independently waives the ten-foot rule "where the exhaust
opening is located not less than 3 feet above the air intake opening" — the engine does not
implement that exception and does not need to, but it is the second, independent reason the
exhaust must stay the upper hood. The gable mirror about x=18'-0" no longer applies to the
hoods (a facade rule for a gable, and they are not on one); `test_catlin_erv.py` now pins the
stack order instead.

**The soffit-occupancy check found two real errors on its first run, both in
`EQ-S-HP1-AH`.** It was resolving at the 9'-0" storey ceiling — a CEILING mount with no
elevation fell back to `default_ceiling_height`, which is now soffit-aware — and its case
resolved 43" across the hall instead of 21" along it, because `EquipmentType.footprint` wins
over the element's own and `EQ-T-GREE-SLIM24` stated (43, 21). It needed `rotation=deg(90)`.

**And then the case itself turned out to be fiction.** `EQ-T-GREE-SLIM24` was an explicit
"REPRESENTATIVE PLACEHOLDER … TODO verify datasheet"; the only real 43 3/8" cabinet matching
it was Gree's discontinued low-static `DUCT24HP230V1AD`, which tops out at 589 cfm against
the 750 cfm this whole duct system is sized to. So the packing this check so carefully graded
was a fit for a machine that does not exist, and the 4 7/8" slivers it left either side were
what kept `DU-S-HP-SOUTH` riserless for a fortnight. The real `EQ-T-GREE-DUC24`
(44 1/2 x 29 11/16 x 11 13/16, 0.8" ESP) needed a new box, `SF-S-HP1` in `RM-S-STUDY2`'s
ceiling; it needed no `rotation`, because the type now stated the cabinet the way it was
installed.

**And the verified type was itself wrong — `EQ-T-GREE-FLEXX-ULTRA-24-AH`/`-OD` replaced it.**
The DUC24/VIR24 record's own `source=` claimed 577-1030 cfm; the pair's real ceiling is 736 at
0.8" w.c., under the 750 this duct system is sized to. Its 13,500 Btu/h at design was an
interpolation (the read value is 14,606) and either way sat under the zone's 15,365 Btu/h
(15,164 when this entry was written; 15,410 after the 2026-09-18 block-load correction, 15,365
after the 2026-09-23 WIN-A-S2/-S3 retype — neither changed this entry's conclusion)
block load — `mep.heating_capacity` passed only by crediting a strip heater the DUC24 has no
aux-heat terminal to interlock with. Gree's FLEXX Ultra answers all three: 760 cfm at 1.0"
w.c., 21,000 Btu/h read at -15 F (137% of load, unaided), 24 VAC control with a factory heat
kit, HSPF2 9.0 → 10.0, and ENERGY STAR Cold Climate (AHRI 215213329) where the Vireo is not.
**The 21,000 at -15 F is itself unverified to a column** (`# TODO verify datasheet`): the AHRI
certificate number is not a capacity table, no published capacity at 5 F or -13 F was found,
and "reliable heating to -22 F" is an operating range rather than a rating. Given the
paragraph above, that is exactly the error this entry is about — resolve it before the
heat-loss calculation is called closed.
It costs depth — 18 1/8" against 11 13/16" — which is what took `SF-S-HP1` from a 17" drop to
21" and its underside to 7'-3". The generalisation of the generalisation: a verified datasheet
number is only as good as the column it was read from, and three of these were read from the
wrong one.

**`SF-S-HP1` moved to `RM-S-NCLOSET`'s ceiling on 2026-09-04, and the whole system reversed
with it.** The air handler is at the north end of the storey now, the trunk runs SOUTH out of
it, `DU-S-HP-SOUTH-RISE` is a collinear reducer at the trunk's south cap instead of a dogleg
round the machine, and `EQ-M-HP1-OD` crossed to the north face on its own pad
(`params/hp1_north_pad.py`).

The passage this replaces described the box as it stood in `RM-S-STUDY2`'s ceiling, arguing
for a seam that no longer binds anything: the seam is now at y=27'-8" for a different reason
(abutting `SF-S-DUCT`'s north end), and the 35"-wide box, topping out at x=21'-5 1/2", never
reaches the old wall face 14" further north.

**The return, `EQ-S-ERV-MIX`, was a mixing box for a few hours, and the register lapped three
things at once before the plenum fix.** A 30 x 16 ceiling grille split its 336 in² face
three ways: 240 in² into `DU-S-HP-RET`, 120 in² into the box, and 120 in² into bare soffit
cavity. `mep.register_duct_match` grades the pair in PLAN only and a boot is unmodelled by
convention here, so it passed anyway. The three plenum dimensions are each a clearance: 12" is
the east lane less the 2" `HANGER_GAP_M` off `DU-S-HP-SUP`; 29 1/2" stops the plenum clear of
the cabinet's south face (overlap it ALONG by an inch and the pair grades ACROSS, where the
gap is 7/8"); 18" fills the 18 1/4" cavity.

**The wall-grille alternative on `W-S-C4B` was investigated in full before being rejected.**
Its studs resolve at y 369 / 384 / 400 / 416 / 424 5/8 with a double top plate at 225..228, so
the one bay overlapping the plenum band (400 3/4..415 1/4) is blocked by the cabinet below
y=408, leaving 7 1/4" of clear bay. Cutting a stud puts that plate over a ~31" span at
~1,600 plf: f ≈ 1,940 psi against Fb ≈ 1,310. Moving the air handler does not help — the wall
is the problem, not the cabinet.

**The trade behind the 7'-3" ceilings**, made with open eyes: `RM-S-NCLOSET` and about 7'-9"
of the north hall drop to 7'-3", and `RM-S-STUDY2` gets ~29 sf back to full height with the
remainder 7" higher.

**The air-side review that followed (2026-09-04) found three more things, and two of them
nothing grades.** The balance itself was sound — 750 leaves the machine and
80+80+80+50+35+175+250 comes off it, exactly — but:
- Four supply grilles (`REG-S-HP-BED1/2/3`, `REG-S-HP-STAIR`) were authored at 8'-0" on the
  strength of a stale comment reading "9'-0" ceiling less the 12" drop". `SF-S-DUCT` actually
  drops 14" and stops at x=21'-5 1/2"; the grilles sit at 22'-6", past the box, and
  `RM-S-BED1/2/3` carry no soffit at all (0.0 sf) — they finish at 8'-11 1/2".
- `REG-S-HP-STAIR` was a short circuit: 50 cfm blown straight down 6'-2" from a 650 cfm
  return in the same room, with the return the *lower* of the two (7'-3" against 8'-0"). Fixed
  as a sidewall grille throwing west across 12'-7" of landing; its 97 1/8" elevation is
  derived from the trunk centreline at 100 1/8" less half a 6" face, not chosen.
- `REG-A-HP-STUDY`'s 100 cfm floor boot at (26'-0", 3'-4") stood inside
  `FURN-A-STUDY-CHAIR2` (x 25'-8"..27'-4", y 3'-3"..5'-1"). Moved to 25'-0", which clears both
  chairs and shortens `DU-S-HP-SOUTH` by a foot, though it is still under the legged 36" table
  — every station on that bay line from x 21'-0" to 27'-3" is under furniture.
- `DU-S-HP-SOUTH` came in at both ends, 19'-4" to 15'-8", the west by most: 6'-8" → 9'-4".
  The old west station's "centred between the two south windows" argument counted only two of
  the room's three (x 4'-0" / 9'-4" / 14'-8"); 9'-4" is the centroid of all three, so one
  terminal washes the whole south wall.
- The riser cannot shortcut up through the joists, which would have given `RM-S-STUDY2` back
  7 ft of 14" box — the obvious saving that doesn't work. 250 cfm wants ~51 in² for Manual
  D's 700 fpm, and the largest hole entertained that close to a bearing wall is ~6 1/2" round
  = 1,090 fpm.

**The return path arithmetic**, in full: at a conventional 3/4" undercut a 30" leaf passes
42 cfm at the 3 Pa ACCA/ASHRAE ceiling, so `RM-S-BED1/2/3` sit at 11 Pa and `RM-A-STUDY` at
17 Pa without the wider undercuts specified. Full arithmetic and the acoustic/carpet costs of
those undercuts: `notes/system1_return_path.md`.

**`SF-S-HP1` ran under `ST-S2A`'s flight in its old `RM-S-STUDY2` siting, and that was allowed
but bounded.** The stair climbs west along `W-S-SS2`, so over the box's north-east corner its
underside sat at or above the box's own 7'-3" face and the two finished as one plane. The
seam was placed at y=7'-6" rather than at the wall face 14" further north specifically to
avoid lapping the stringer ledger.

**`W-M-HS4` pocket door — why the cavity crossing a node is legal.** Wall segmentation at a
tee is an authoring convention (`resolve/framing/pockets.py`), so `D-M-LAUN`'s pocket can
cross node `N-M-E3` where `W-M-LS` tees in without breaking anything: a pocket occupies floor
to 6'-8" only, so the band's plates run continuously over and under it and only its vertical
edge floats. `W-M-HS4` hosted nothing when this was built, which is the only reason a 4'-0"
pocket was possible there at all.

## Basement

### One room west, the water heater open to the hall, the bath mirrored (2026-12-21, owner)

A reviewer's study (`plans/studies/gable-house/D2-basement.png`) asked for a 54" opening between
the mech room and the workshop, the shop door 3'-9" west, and the water heater behind a removable
panel off the hall. The owner went further on 2026-12-20.
- **One room.** `W-B-CW`, `W-B-CW3`, `D-B-FURN` and `RM-B-FURNACE` are gone; `RM-B-WORKSHOP` runs
  y 0'..36'. Nothing stacked on that wall. Nine strips are one 3-way group, the dry-fire lane
  crosses no door, and the runs that bored the wall cross in free air. The room's 6 cfm of makeup
  air now comes under `D-B-CLOSET`.
- **The hall wall moved to x=10'-0"**, in line with `W-B-STR2`, taking `D-B-SHOP` with it. The hall
  gains a lobe. The hot-water header hangs on the new wall's workshop face.
- **The water heater is not ducted.** `W-B-CW2`, the alcove's opening and room, and
  `plan/mep_hpwh_air.py` are gone: two ducts, two grilles and their insulation. Its chill lands in
  the hall as before. Rheem wants 700 ft3; the hall alone has about 600, so it passes only by
  counting the air connected through `ST-B2M`'s well and `D-B-GYM`. That is our reading: Rheem has
  no rule for a doorless niche. `CKT-WH` is AFCI because its receptacle is in the hall now.
- **The bath is mirrored.** Its door is at the west end, swinging out into the lobe, off the
  stair-to-gym path; open, the leaf crosses `D-B-SHOP` (accepted). The shower is in the SE corner.
  The condensate drops and the sauna's floor drain did not move, so the shower valve shares the
  condensate bay and the shower joins the 3" head on 2".
- **Review pass.** `PA-B-WH-XTANK` is drawn 4" across but is 11": as first placed its real body
  touched the riser cover. `PR-B-CW-WH`'s drop went 14 1/2" south in `W-B-BA-E` to stand it 6" off
  the heater. `PR-B-WC2-DRAIN` lost the 1 1/2" offset that threaded `W-B-CW`'s studs.
- **House weight.** The framed walls removed take 966 lb off the sliding take-down: global FS 7.36
  -> 7.35 against the court (`notes/sunken_garden_court_free_body.md` §11l).

### The radon pit went back to the corner (2026-09-24)

Supersedes the 2026-09-23 entry below. `SM-B-RADON` stands at (1'-9", 34'-3"), tangent to
FT-B-W1's inner edge (11.9") and FT-B-N4's south edge (420.1").
- **A sump is not a trench.** UPC 314.1's 45° line governs a trench left open alongside a
  footing; a lined pit is a basin in a hole its own size. `mep.pit_footing_clearance` now
  FAILs only a pit that cuts footing concrete (plan overlap past a sliver, z ranges
  overlapping), moved to `Tier.INTEGRITY` and off the "Pipe below and beside concrete" permit
  item. `mep.footing_clearance` skips a pipe segment standing inside a pit.
- **The pit is a round hole in `SL-B-FLOOR`** (`resolve/accessories._resolve_sump` voids the
  host; the sub-slab layers inherit it), and `concrete_hosts` reads slabs net of their voids,
  so a pipe out of the lid is not a slab crossing. `SP-B-SLAB-RADON`, `SP-B-SLAB-SUMP-DISCH`,
  `SP-B-W1-SUMP-DISCH` and `FD-B-SUMP-LEAD` are gone: the FB-B-W1/N4 tile meets the pit.
- **The discharge leaves high.** Up out of the lid at (1'-5 1/4", 34'-9.9") to -5 15/16" in
  FS-M-MECH's joist band, 6" north to FO-M-ERV-OA's north trimmer, west along it (the joists
  run in x, so no bore but the rim) and out to the leader riser at -6 11/16". The plan's
  (1'-2 1/2", 34'-0") rise stood inside `DU-ERV-RISER-SUP`, and the y=34'-8" lane between the
  chase risers spanned the open ERV opening with nothing to strap to (`mep.run_over_void`).
  The rise sits 0.43" off `DU-ERV-EA`'s insulated envelope.
- **A horizontal cast sleeve is one solid**, a round `SolidSweep`, not six `-B*` chord bands.

### The radon pit left the corner footings (2026-09-23)

`SM-B-RADON` had just been centred under the radon chase at (1'-0", 35'-1.3"). Its 18" pit
bottoms at -136 15/16", 19 1/2" below FT-B-W1/FT-B-N4's bearing, and it overlapped both
footprints by ~9" — at its earlier (1'-0", 34'-6") it already cut FT-B-W1. Nothing graded a
pit against a footing; `mep.pit_footing_clearance` (the 45° rule `mep.footing_clearance`
applies to pipes) does now.
- **No corner station clears everything.** Clearing both 45° lines needs x >= 3'-4 3/8" and
  y <= 32'-7 5/8"; the four panels and the backup enclosure hold 36" of 110.26 working space
  along the west wall (y 23'-9"..33'-9"), the ERV hangs over x 2.9..5.0' / y 29.6..31.4', and
  the ESS clearance starts at x 4'-1", y 31'-6". Owner chose (5'-9", 28'-0"), over nudging
  the pit and stepping the corner footing down.
- **Both of its lines run under the slab.** The ceiling there is the ERV hub; a first draft
  across it made eight real interpenetrations, all hidden by the campaign's
  `mep.run_interference` suppression (`--no-suppress` shows them). `PR-B-RADON-LEG` (3",
  falling back to the pit) and `PR-B-SUMP-DISCH` run in the capillary course and rise through
  cast sleeves beside the chase. The router takes neither service (no tie-in to derive).
- **The pit no longer abuts the house stone**, so `FD-B-SUMP-LEAD` carries it in from
  FB-B-STR3; `reaches_through_stone` learned that a body's lead counts, and the radon check
  grades MN 1303.2402 subp. 4.E (a sealed sump connected to interior drain tile) on it.
- Open: no radon or sump-discharge elbow is catalogued (`mep.fitting_pattern` UNKNOWN).

### Form-A-Drain was reviewed and not adopted (2026-09-23)

The question was whether a stay-in-place footing form that is also a footing drain could
replace the lumber forms and the bedding tile, and serve as the sub-slab radon collector.
- **Products.** Form-A-Drain (CertainTeed, now Westlake; ICC-ES ESR-3964, IRC R405 only — no
  radon or structural evaluation): PVC lineals 4/6/8/10" x 12', slotted on the outer face at
  the footing's base, 16/20/24" spacer straps. The 8" lineal on a 20" strap forms
  `FOOTING_20` exactly. Prinsco PROFORM HD (Willmar MN, ESR-4078) is the only competitor,
  6.5" only. Menards LN126 (6" x 12') runs ~$33; crossovers through a footing need a design
  professional's statement (ESR-3964 §5.2).
- **Why not.** The product assumes a footing cast on native soil with its inlet at the
  footing base. Here the base is the TOP of the 7" #57 bed, which stays for its dry-stone
  thermal break and its compaction. With the drain up there the bed would stand wet to the
  invert in HSG D clay and conduct like the clay it is meant to break from. Keeping the bed
  dry needs a pipe at its BOTTOM, which is the existing tile; FAD would then be a form plus
  a redundant drain 7" too high, ~$1-1.6k over lumber for ~310 LF of lineal and fittings.
- **Radon adds nothing.** MN 1303.2402 subp. 4.E already accepts "a sump connected to interior
  drain tile" with a sealed cover as the vent's termination, which is `SM-B-RADON` today.
- **XPS under the footing instead of stone is refused too** (owner): long-term creep and
  compression under a permanent bearing load. `FT-B-S1..S4` already bear on 2" of 40 psi XPS
  (`FOOTING_FPSF_20`), which is the open inconsistency, logged in `plans/TODO.md`.
  (Closed 2026-09-24: the XPS is gone, see the entry of that date.)

- **THE SAUNA'S FIBRE-OPTIC LIGHTING IS CUT; TWO 24V UNDER-BENCH RUNS REPLACE IT
  (2026-09-13).** The room's only light was `ED-B-SAUNA-LT`, a single point fixture on
  `ED-T-LT-SAUNA-VT` (mark V) — a Cariitti Premium Glass Fiber 8-spot kit with a remote
  dimmable projector, billing **$1,500-2,250 installed**. That was, by a wide margin, the
  most expensive luminaire in the house, for one 92 SF room, and the owner cut it
  (`plans/TODO.md`).
  - **The replacement is not a new idea; it is what the notes always said.**
    `notes/sauna_basement_wall_detail.md` and `notes/sauna_shower_basement_detail.md` both
    specify "set light strips under the lower bench lip; keep drivers and transformers out
    of the hot zone". The **fibre kit was the departure**, in a 2026-09-06 re-spec that was
    answering a real constraint (see below) and answered it expensively.
  - **The 2026-09-06 reasoning was not wrong, it was aimed at a harder problem.** Nothing
    sold in the US is both IP65 and 125 C — LED sconces top out at 60-93 C — so a fixture in
    the CEILING of a 194 F löyly peak really does have only one construction available, and
    fibre optic is it. Under a bench the problem is different: a sauna is stratified, the
    peak is a ceiling number, and the air at an 18" foot bench runs 40-60 F below it. The
    LEDsupply sauna tape publishes **-30 C to +90 C**, which is enough there and would not be
    enough on a wall. That temperature rating is the whole reason this tape and not the
    Armacost cove tape (`PROD-ARMACOST-RIBBONFLEX-COB`, an ordinary 60 C part).
  - **Mark V stays in the catalog at 0 ea, and its LETTER is not freed.** The
    `glazed-green-brick` / `EXT_2X6_SWINBURNE` / mark N convention: a deleted row is a revert
    nobody can cost. The E-602 schedule is keyed on the mark, so the new type took **X**
    (`W` is `ED-T-LT-LINEAR-EXT`). `PROD-CARIITTI-VPL30-G211` stays too. The one live risk if
    the revert is ever taken is unchanged and is a PERMIT risk: Cariitti and Harvia are
    CE-marked, not NRTL-listed. Mark X has no such exposure — it is 24V Class 2 tape.
  - **uid `AEYMMW1KDG` IS RETIRED and must never be reused** (the `SGS503AAAA` precedent).
  - **TWO runs, because the benches are not a U.** The west foot bench (54") and the south
    foot bench (48") butt at x=10'-9 13/16" and form an L; the two-tier bench stands alone
    across the room with a y 66"..74 3/16" gap of open floor. `LR-B-SAUNA-BENCH-L` is a
    3-point path (west leg → SW corner → south leg, 7'-1/2") and `LR-B-SAUNA-BENCH-N` a
    2-point path (5'-0"). `light_run_materials` derives connectors from `len(path) - 2`, so
    the pair bills 4 end caps and **1 corner connector** — which is the physical truth; one
    run across the floor would have billed none and drawn tape over open floor.
  - **The paths are the bench FRONT FACES, not the liner** — the strip mounts to the fascia,
    20"-42" out from the wall. The west leg starts at y=2'-5 1/2" and not at the bench's own
    south end, because south of that line the west bench's fascia is behind the south bench.
  - **16" AFF is one elevation for the whole path, and a `LightRun` cannot rake.** It works
    only because every bench this tape touches is 18": the two foot benches are stated 18"
    and the 2T-60's LOWER tier derives at half its declared 36" (`library/placeables/
    furniture.py`). It clears `REG-B-EXH2`'s 4" AFF stale pickup behind the west bench.
  - **The PSU size was the binding constraint and it landed with room to spare.** 12'-1/2"
    at 3 W/ft is 36.1 W; x1.25 continuous is 45.2 W, **75.3% of `ED-T-LT-PSU-60`'s
    nameplate** — inside the OMNIDRIVE X's own "load to <=80%" instruction with no run
    shortening needed. `ED-T-LT-PSU-200` was never available: a PSU sums into the backup
    tier at its **RATING**, not the tape's draw, so 200 VA on `CKT-LT-BACKUP` (ALWAYS_ON)
    costs 1.40 kWh over 48 h against a 0.84 kWh solar surplus and flips
    `cycle_48h.sustains_always_on` to False — the identical trap that withdrew the basement
    cove. **Measured before and after**: CKT-LT-BACKUP 791 → 845 VA (−6 for the deleted
    fixture, +60 for the driver), 48-hour always-on surplus +0.84 → **+0.44 kWh**,
    battery-only autonomy 41.2 → 40.1 h, `sustains_always_on` still True.
    `test_backup_calc.py` passes.
  - **The driver is a SURFACE box on the workshop face of `W-B-SA-N`**, at (10'-0",
    10'-6 13/16"), 48" AFF — x=10'-0" keeps the 8" box 6 3/16" clear of `W-B-SA-W`'s corner
    and well west of `PR-B-ERV-COND`'s drop at x=13'; the centre is 3" north of the 10'-3
    13/16" face because a device footprint is a plan rectangle CENTRED on `position`.
    Surface and at reach height rather than buried in the cavity, which is what the
    OMNIDRIVE X's "accessible and ventilated" asks for — a driver is the part that dies and
    a plastered-in one is a demolition job. **It does breach W-B-SA-N's foil-faced polyiso**,
    the very barrier `plan/fixtures.py` routes the sauna's plumbing through `W-B-CS` to
    protect; the trade is taken deliberately, because what crosses is one 24V Class 2 pair
    through a single gasketed grommet sealed both faces, not a 2" drain.
  - **`ED-B-SAUNA-SW` retyped `ED-T-SWITCH` → `ED-T-SWITCH-DIM`** and did not move. The
    fibre kit dimmed at its projector; losing the dimmer in the swap would have been a quiet
    downgrade in the one room read by firelight standards. Pair it with a Lutron DVELV-300P
    reverse-phase control, never the DVCL-153P the cans use.
  - **The tape is priced by an `[allowances]` lump, and that is a DELIBERATE departure from
    the other three 24V strip types.** E / E1 / U bill per lineal foot through
    `light_run_materials`, which `prices.toml` declares an **unpriced view** — so a fourth
    type on that convention would have contributed **$0**, and the takeoff would have
    reported the whole $1,500-2,250 as saved. That is not true: a sauna-rated silicone IP68
    tape plus channel is a real purchase. `electrical-sauna-under-bench-strip` is a driven
    allowance on `light_run_materials.quantity[type=ED-T-LT-STRIP24-SAUNA,item=channel]`,
    the same vehicle and for the same reason as `electrical-garage-exterior-linear`.
  - **What was deliberately given up:** the star-field effect. What replaces it is a
    functional under-bench wash in the coolest part of a stratified room, at roughly a tenth
    of the cost, with no electronics and no line voltage inside the hot room at all. The
    ceiling LED-star option the TODO also floated was not taken — it puts emitters back at
    the hottest point and back through the vapour barrier.
  - **Mark V does NOT print a 0-count E-602 row, and that is correct.**
    `takeoff/lighting.py::luminaire_schedule` iterates `set(counts) | set(run_feet)` — types
    that are *actually installed* — not the whole catalog, so a catalog-only type simply
    leaves the schedule. That is the right behaviour: an electrician's schedule should not
    carry a fixture nobody is buying. The revert lives in `prices.toml` (0 ea, rate intact)
    and in the type catalog, which is where a revert belongs. Mark X shows `count: 0` beside
    E / E1 / U / W for a different reason — a `LightRun` has no unit to count, so those five
    report lineal feet instead.
  - **Verified, not assumed:** `code.R303_1_light_and_ventilation` does not regress, because
    it never graded this room — its population excludes `Occupancy.BATHROOM`, which
    `RM-B-SAUNA` is, and `code.R303_3_local_exhaust` is what covers it. The whole check
    report moved by exactly three lines (`lighting_controls` 140 → 141 luminaires,
    `wet_location` 29 → 30, `light_run_psu` 14 → 16 runs), 0 FAIL before and after.
  - The 2026-09-05 entry below (the room getting its first light at all) is history and
    stays.

- **MINNESOTA DOES NOT PERMIT DAMPPROOFING, AND THE LAYER WAS MODELLED AS
  HOUSEWRAP (2026-09-12).** Two owner questions — "review the basement
  dampproofing, good quality and good value" and "review the protection board"
  — were researched together. The second was already answered and stale; the
  first had a code floor nobody in this repo knew about.
  - **Minn. R. 1309.0406 subp. 1: "Section R406.1 is deleted in its
    entirety."** Subp. 2 replaces it: exterior foundation walls that retain
    earth and enclose below-grade interior spaces, floors **and crawl spaces**
    "shall be waterproofed ... from the top of the footing to the finished
    grade". **There is no high-water-table precondition** — the IRC's
    "dampproof unless R406.2 applies" ladder does not exist here, and its
    bottom rung is not a choice a Minnesota house may take. So "what is a good
    value dampproofing product" has no legal answer, and the `$0-12.50/SF`
    allowance ladder whose first rung read "damp-proofing only, IRC R406.1
    minimum" was offering something the state struck.
  - **The engine was grading the section Minnesota deleted.**
    `code.R406_1_dampproofing` cited IRC R406.1 and PASSed — on PRESENCE of a
    WATER control layer. It is `code.MN_1309_0406_waterproofing` now, it cites
    the Minnesota rule the way `rules.py` already cites 1309.0305, and it grades
    the layer's MATERIAL against subp. 2's eight-item list. Presence was exactly
    what the defect below satisfied.
  - **The modelled membrane was Tyvek HomeWrap at 54 perms.** `damp-proof`
    pointed at `material_ref="air-barrier"`, 400x looser than every document
    that reasoned about it (this log said "~0.13 perm"; the wall detail note
    said "liquid-applied membrane"; `prices.toml` described the XPS mastic as
    bonding to "the liquid-applied damp-proofing"). It also priced under **one
    key shared by three products** — the foundation sheet, the roof underlayment
    and the framed-wall WRB — so the Glaser walk, the money and the drawings all
    read a layer nobody had chosen.
  - **The selection: 60-mil rubberised-asphalt peel-and-stick sheet** —
    Bituthene 3000, with Polyguard 650 and Carlisle MiraDRI 860 as equals. Subp.
    2's item 5, and the strongest published numbers of the eight: **0.05 perm,
    300% elongation, crack-cycled 100x at -25 F unaffected, 200 ft hydrostatic
    head, 50 lb puncture**. GCP states it "is capable of bridging shrinkage
    cracks in the concrete and will accommodate minor differential movement."
    Material is sourceable at $0.80-0.87/sf; the INSTALLED half is the weak one
    and wants three metro quotes (see `prices.toml`).
  - **THE CONDENSATION VERDICT IMPROVED, WHICH IS NOT OBVIOUS AND WAS
    MEASURED.** The membrane is INBOARD of the foam, so tightening it 54 -> 0.05
    perm moves the wall's vapour resistance to the warm side of the control
    plane rather than trapping moisture behind it. `BASEMENT_8`'s monthly gate
    went from **69 Pa below saturation (worst month January, xps-b at 79% RH)**
    to **105 Pa (December, 75% RH)**; `BASEMENT_12` from 73 Pa to 105 Pa. The
    cold-snap screen is the bigger move: both walls read **"dew point reached at
    xps-b"** at -15 F before and read **"no dew-point crossing, 12 Pa below
    saturation"** after. A 0.05-perm layer means the wall dries INWARD only,
    which is the intended cold-climate behaviour — and it is why the interior
    face must stay vapour-open. It is: the check reports "no rated warm-side
    vapour retarder" on both. **No poly, no vinyl wallpaper in this basement.**
  - **The layer order does not change.** GCP's own instruction is "Insulation,
    if used, must be applied over the membrane", which is what
    `FOUNDATION_WALL_XPS4_OUTBOARD` already did. Thickness went 0.05" -> 0.06"
    for the real 60 mil; the face moves 0.01", far inside `resolve/stacking.py`'s
    0.5" `_TOL`, and no junction detail appeared or vanished.
  - **NO DIMPLE MAT, and the reason is buildability rather than money.**
    Delta-MS wants its head mechanically fastened and sealed to the wall, and
    outboard of 4" of XPS bonded with mastic there is nothing in reach to fasten
    into — the one genuinely unsolved detail in this design. Skipping it also
    leaves the layer stack and the outboard face untouched. **Free-draining
    stone against the lower wall** does the drainage instead: 12" of #57 washed
    stone up 4'-0" from the footing bedding, geotextile-lined, 18.6 cy. It was
    already on the drawing and missing only from the model. It is NOT authored
    as a `FrenchDrain` — there is no element kind for a VERTICAL drainage column,
    and a perimeter FrenchDrain over the trench the footing bedding already
    derives would bill the same stone twice.
  - **The "protection board" question was stale.** The 1/2" aluminium-faced
    board became a 1/8" trowel-applied acrylic coating on 2026-09-04, because a
    butted board's installed permeance is its joints and nothing in that class
    publishes an ASTM E96 number. **Do not revert it.** Anchoring was answered
    at the same time: mastic to the membrane, head under the rainscreen
    Z-flashing, foot buried 6", backfill below — and the board it replaced was
    pinned into the FOAM, never through to concrete, so the swap gave up
    nothing. The one clarification it was missing: **that coating is the
    ABOVE-GRADE exposed-XPS band only**, 276.3 SF of ~1,016 SF, a UV and impact
    skin rather than a below-grade protection board. Below grade there is no
    protection course at all, which is why backfill **in controlled lifts** is
    now an `insp/foundation_backfill` item rather than an assumption.
  - **It was filed on the wrong trade and scheduled after the roof was on.**
    `takeoff/envelope.py` scopes a foundation wall's layers as `"foundation
    wall"`, which was not in `emit/trade_rules._POUR_SCOPES`, so the membrane
    fell through to `"siding"` — despite the comment one line above naming
    damp-proofing as what the `concrete` branch is for. Merged with the roof
    underlayment under one `air-barrier` key, `_one_trade_per_row` forced the
    lot into `task/walls/building`, which `depends_on` framing and roof. Meanwhile
    `insp/foundation_backfill` is literally "Waterproofing, drainage and
    backfill". One word fixed it. The **second** inversion was the allowance:
    it sat in `task/concrete/building/flatwork`, which `depends_on
    insp/foundation_backfill`, and deleting the allowance deleted it outright.
  - **The allowance is gone and the layers are priced.** `[envelope_layers]
    "waterproofing"` at **$2.80-5.35/SF installed** over 1,136.9 SF (1,016.4 of
    below-grade face plus the two framed court tails), and
    `foundation-damp-or-waterproofing`'s $0-12,705 is deleted. The double-bill
    `plans/TODO.md` had carried open is closed the same day: `BASEMENT_8` and
    `BASEMENT_12`'s all-in $/cy rates were struck by the $7-18/LF of
    damp-proofing their own derivation note says they absorb. **The estimate's
    low end rises and its high end falls, and that is the point of modelling it
    directly** rather than holding a $0-12.50/SF band open beside a real layer.
  - **NO MEMBRANE ON THE SUNKEN-GARDEN COURT WALLS, and it is not a cost cut.
    DO NOT "CORRECT" THIS.** 1309.0406 subp. 2 scopes to walls that retain earth
    **and** enclose below-grade interior space; no `W-SG-*` wall has a room
    behind it, and `_retaining_walls()` already implements exactly that test —
    its docstring records that screening on fill alone "reported four FAILs
    against walls neither section is addressed to." `SUNKEN_GARDEN_WALL` is
    `EXPOSED_MIX`: w/cm 0.40, f'c 5,000, 6% air, ACI F3/W1/C2 with HDG bar,
    which is a better long-term moisture barrier than an asphalt coat.
    - **What those walls get instead is the drained backfill the free-body note
      says nothing in the model provides.** `notes/sunken_garden_court_free_body.md`:
      "No drainage or hydrostatic case — and NOTHING IN THE MODEL MAKES THE
      DRAINAGE WORK. ... A saturated backfill roughly doubles the thrust and
      would take the system well under 1.0. ... It is the single largest
      unpriced assumption in §9." `engineering/retaining_wall.py` says the same
      in its own voice. So the money on these walls belongs in stone that
      relieves the thrust, not in a coat that relieves nothing: 12" of #57 up
      7'-0" over W-SG-W2 / E2 / S, 52.6 LF, geotextile-lined, discharging to the
      4" socked tile their footing beddings already carry.
    - **THIS DOES NOT FIX THE R404.4 FAILURE.** Sliding FS is ~0.57 against
      1.50 and still needs the consultant
      `notes/sunken_garden_retaining_screening.md` was written for. Drained
      backfill relieves the hydrostatic case the engineering explicitly does not
      run. Nothing here should make the report look better than the building is.
  - **Three conditions carried into the spec**, each answering a known failure
    mode, all in `notes/basement_to_framed_wall_detail.md`: **cold weather**
    (standard Bituthene 3000 needs 40 F; spec `Bituthene Low Temperature`, 25-60
    F, with `Primer B2` or `B2 LVC` — otherwise the membrane gates the whole
    foundation on a warm week); **seams**, which is the failure mode rather than
    the field (BSC BA-1015: walls "ostensibly 'waterproof' ... have been
    documented to fail at poorly connected seams" — 2" laps rolled firmly, 2-ply
    reinforced corners over a 3/4" cant fillet, every penetration detailed); and
    **Primer B2 is solvent-based and attacks polystyrene** (it sits between
    concrete and membrane so the XPS never touches it, but require full flash-off
    or specify B2 LVC). Also into the drawings: cold-joint treatment at the
    footing/wall joint, positive flashing and weeps at `W-SG-BRKBM`'s brick
    ledge, and **backfill within 30 days** — the UV limit on this product class.
  - **Open, and outside the model:** three metro quotes for installed
    peel-and-stick on NEW construction (published installed figures are
    retrofit-weighted), the pour season, and MN DLI's 2024-IRC rulemaking, which
    is mid-cycle with no effective date and may or may not move 1309.0406.

- **THE SLABS WERE THINNED, and the psi grade is stated per use.** The
  basement slab went 3" -> 2" XPS at **>=25 psi** (R-16.1 -> R-11.1 whole-assembly, against
  an owner target of R-10; still PASSes `code.energy_prescriptive`'s R-10 slab row), and the
  detached garage slab 3" -> **1" at 40 psi** — 40 because that is the one slab in the house
  carrying VEHICLE wheel loads, and a loaded wheel is a contact patch, not a distributed
  floor load. `RM-GARAGE` is `conditioned=False`, so nothing grades it and every number
  there is an owner choice. Three things follow:
  - **The psi grade is NOT PRICED.** `library/materials/` has one `xps` tag with no
    compressive field, and `prices.toml` keys XPS on THICKNESS alone — so the 40 psi board
    and the 25 psi board carry one rate here and do not in the yard (40 psi runs ~20-35%
    over). Fixing that properly means a psi-bearing material tag, not another price key.
  - **XPS IS THICKNESS-QUALIFIED IN `prices.toml`, AND IT HAD TO BE.**
    `envelope_layers` qualifies its price key on `thickness_in` (`cli/prices.py`), and the
    file carried only the bare `"xps"` key — so 1", 2" and 3" board all priced at one $/SF
    blend, which made any change of foam THICKNESS cost exactly $0 in the estimate. A cost
    model that cannot see a design decision is not decision-useful. The three qualified rows
    are DERIVED from the researched blend ($0.372-0.744 per inch-SF) with labour held flat
    across thicknesses, which is the conservative reading.
  - The basement's return to 2" retired a `DECLARED_DIVERGENCES` entry in
    `test_catlin_reference_parity.py` — catlin and the reference detail agree again.

- **THE BASEMENT'S WEST HALF WAS REPLANNED ON 2026-09-05, AND WHAT IT BOUGHT IS
  CIRCULATION.** Two doors were formed through 12" interior pours — `D-B-GYM` in `W-B-CS2`
  and `D-B-NE` in `W-B-CN` — and they were the house's only openings through concrete. The
  money was small (a buck-and-blockout allowance, $500-1,200 the pair, and
  `prices.toml`'s `concrete-window-bucks-and-blockouts` row now drives to zero and is kept
  under the `glazed-green-brick` convention). The defect was that from the stair foot the
  only route to the furnace room was **stair → playroom → gym → aisle → workshop →
  furnace**. Both doors are gone. Nothing on the x=18' bearing grid moved and no concrete
  wall moved.
  - **The sauna rotated onto the south (garden) wall**, long axis east-west, and then
    **shrank east to x=8'-10" the same afternoon — see the round-two entry below.** As
    rotated it ran x 4'-8"..18'-0" by y 0'-0"..9'-5", a 12'-2" x 8'-2" clear box against the
    8'-1" x 12'-7" it was, and its south face crossed two substrates with a **2" jog between
    the two liner faces at x=8'-10"** that nothing in the model drew. The `W-B-S1B` segment
    and the `SAUNA_LINER_ON_BASEMENT_8` assembly that carried it both existed for one
    afternoon and are gone. What survives the rotation: the room keeps `WIN-B-SAUNA` and is
    entered **from the gym** through framed `W-B-CS`, a short walk from `D-B-SUNKEN` and the
    sunken garden, which is what the brief asks the room for.
  - **x=4'-8" was a footing's doing, and it went away with the split.**
    `structural.frost_depth` lowers a footing's local grade by any open excavation within a
    frost depth (42") of the footing SOLID, and a footing follows its wall. At the 5'-0"
    split the plan was drawn at, `FT-B-S1` — the west half — sat **exactly 42.0"** from
    `SL-SG-FLOOR`'s rim: inside the reach by floating point, and outside `SL-SG-FROST-W`'s
    own 42" shielding radius. 4'-8" bought 46" of clear. With the split retired, `FT-B-S1`
    is one strip beside the court again and the wings protect it as they always did.
  - **The bathroom rotated** north-south along the framed stair wall
    (`W-B-STR3B`/`W-B-STR2`), **3'-3 15/16" x 7'-1 1/4" clear** (3'-5 1/4" until round two
    slid its east wall 1 5/16" west). Its **wet wall is `W-B-BA-E`**,
    a new `INT_2X6_STAGGERED_PLUMBING` east partition carrying the shared vent riser at
    (13'-10 11/16", 19'-3") — and `W-B-BA-N`, which used to be the room's only stud cavity, dropped to
    a dry `INT_2X4_PARTITION` when the plumbing left it. `D-B-BATH` swings out into the
    hall, and **on this wall that takes `flip_swing=True`**: the leaf's default side follows
    the host's direction and `W-B-BA-E` runs north-to-south where `W-B-BA-N` ran west-to-east.
  - **A hall** runs west of `W-B-CN2` from the stair foot south — 3'-3 15/16" clear, part of
    `RM-B-STAIR`'s own loop, no new `Room`. It stopped at the y=18' line and crossed into the
    workshop through `O-B-HALL`, a cased opening in `W-B-CW2B`; **on 2026-09-07 it runs the
    rest of the way to the sauna's north wall** and both of those are gone (next bullet).
  - **THE HALL REACHED THE SAUNA WALL, 2026-09-07 — and it retired the replan's "accepted
    consequence".** That consequence read: the playroom is reached only via the gym
    (stair → hall → workshop → gym → `D-B-PLAY`), and the workshop is the through-route from
    the stair to the gym. Running the hall south from y=18' to y=10' on the **same
    x=13'-10 11/16" well-partition centreline** `W-B-BA-E` and `W-B-WELL` already stand on
    buys three things for the length of one partition, `W-B-HALL-W`:
    - **`D-B-GYM` lands on the hall**, not on the workshop — same uid, same position, same
      32" leaf, retyped to `DT-INT-SWING32-GLAZED`. Circulation is
      stair → hall → gym → `D-B-PLAY`, one room shorter. The glazing is not decoration: the
      hall has no window and the gym's south daylight is the only light it can borrow.
      **It stays 32"** — `W-B-CS3` offers 42 3/16" of framed run and a 36" RO leaves 3/16"
      for two jamb packs.
    - **The workshop is a room, not a corridor**, with `D-B-SHOP` — 3'-0", in `W-B-HALL-W`,
      `flip_swing=True` so the leaf goes west into the shop, hinged at the north jamb. Its
      RO centres on `D-B-GYM`'s at y=12'-3 7/16" so the equipment path is straight through.
    - **The equipment route is the hall**: 3'-0" at `D-B-FURN` (widened, position unmoved —
      it is still pinned west by `PR-B-ERV-COND`) and at `D-B-SHOP`, off a 3'-5 1/16" flight.
    - **`W-B-CW2B` and `O-B-HALL` are deleted.** The note on that wall said it *had* to exist
      or the workshop and stair loops would merge into one room. True, and now deliberate:
      the merge IS the hall. `RM-B-STAIR` goes 114.8 → 147.7 sf and keeps one seed.
    - **`W-B-SA-N` splits at `N-B-HALL-S`**; `W-B-SA-N2` is the east 4'-1 5/16", and
      `WP-B-SAUNA-SPLASH`'s second span re-datums onto it at 9 5/16".
    - **`W-M-CLN2` now stacks on nothing, and that is authored.** `W-B-CW2B` was the only
      wall under it; what is left below is `W-B-CW2`, which overlaps its x 13'-4"..18'-0" run
      by 6 11/16" — short of the 2'-0" minimum, so there is one candidate count of ZERO and
      no `integrity.stack_ambiguous` to arm (the `W-M-STRW2` precedent). The load goes into
      the deck instead: two `JoistReinforcement` blocking entries in `params/main_deck.py` at
      x=14'-6"/16'-9", `at` y=**217"** rather than 216" because `at` snaps to the nearest
      joist line and 216" is exactly equidistant from 208" and 224". They must stay LAST in
      `_WEST_FLOOR_REINFORCEMENT`.
    - **The hall inherited the workshop's service ceiling, and that is the one thing the
      change actually cost.** `RM-B-WORKSHOP` is UTILITY, which is in
      `EXPOSED_SERVICE_OCCUPANCIES`, so nothing graded a pipe in its air. `RM-B-STAIR` is
      not, and `mep.run_in_finished_volume` (3" tolerance) called three runs the moment the
      hall grew: `DU-B-ERV-R-GYM` at 8.4", `PR-B-SAUNA-VENT` at 10.7" and `PR-B-HW-SAUNA` at
      3.8". The first two are not reroutable — the gym register is east of the x=18' bearing
      line and the ERV is west of the hall, so ANY route between them crosses it — so they
      are boxed out by **`SF-B-HALL`**, a full-width bulkhead at the hall's south dead end
      (x 170.0725"..212.615", y 123.8125"..133.4375", underside 85 15/16" storey-relative,
      7'-1 15/16" clear). **[2026-09-13: that bulkhead is retired. `Room.exposed_services`
      landed on 2026-09-13 and `RM-B-STAIR` now says in words what the box said in board —
      the owner accepts exposed services in the basement, and the hall's south end is
      circulation, not a room anybody sits in. Nothing about the paragraph above was wrong;
      it was the best answer the model could hold at the time. Both runs still clear the
      6'-8" headroom line on their own numbers, so no route was re-solved for the deletion.
      `SF-B-GYM`, built on the same argument six days later, went with it — and so did
      `SF-S-SUITE` upstairs, on `RM-S-SUITE`'s own declaration. Three boxes, one idea: a
      soffit authored to answer a check was the engine's notion of a ceiling standing in for
      the owner's.]** The third was a
      modelling artefact worth fixing rather than boxing:
      `PR-B-HW-SAUNA` was **stacked 1 3/16" under `PR-B-CW-SAUNA`** on the same x=17'-4"
      line, which is not how a supply pair gets hung. They are side by side now — x=17'-4"
      and 17'-3", both at 7'-10 5/8" — and both clear at 2.55". There is no elevation pair
      that fixes a stacked one: two 1/2" lines need 5/8" of separation and the band between
      the ceiling and the 3" limit is 3" deep.
    - **Lighting and outlets.** Three more `ED-T-LT-CAN3` on `CKT-LT-BACKUP` at x=190",
      y=19'-6"/15'-0"/11'-6" — 27 VA against the ~52 VA of ALWAYS_ON headroom the withdrawn
      play-room cove was measured against, so `cycle_48h.sustains_always_on` holds
      (`test_backup_calc.py`). The middle one is at 15'-0" and not the ladder's 15'-6"
      because `PR-B-HW-SAUNA` crosses there 2 9/16" below the ceiling and a recessed trim
      wants that plane. `ED-B-WORKSHOP-SW` moves onto `W-B-HALL-W`'s workshop face 5" north
      of `D-B-SHOP`'s north jamb — **the hinge side, and the only side**: the latch jamb has
      5 5/8" of wall to `W-B-SA-N2` and no box fits in it. `ED-B-HALL-RC1` is new, on
      `CKT-RC-BSMT` at y=16': NEC 210.52(H) wants it and `electrical.receptacle_spacing`
      walks {BEDROOM, LIVING, KITCHEN, DINING, OFFICE} only, so nothing will ever ask.
  - **Two things the replan cost that are worth knowing before the next edit.** S-100's
    ARCH D scale went **3/16" → 1/8"** — one new foundation assembly is one more row in the
    FOUNDATION WALL SCHEDULE, that column already carried all three schedules (the sheet has
    no width left to open a fourth with), and the scene passed the 3/16" height by 0.18".
    **Round two handed the scale back** by deleting that assembly, and the 0.18" of margin
    is still all there is: the next `FoundationWall` assembly tag anywhere in this house
    steps ARCH D down again.
    And `test_upper_storey_studs_stand_over_studs` went 112/247 → 124/255, all of it two
    walls: `W-M-C1` (the x=18' line has three basement segments under it now and `stacks_on`
    names one, so `W-B-CS3`'s studs are invisible to the metric though they share its layout
    line) and `W-M-CLN2` (forced onto `W-B-CW2B`, which restarts its module 8" off because
    `INT_2X4_PARTITION` is deliberately not on the interior grid). **`W-M-CLN2` came back off
    that stack on 2026-09-07 when `W-B-CW2B` was deleted** — it stacks on nothing now, and
    `test_catlin_contract_m3.py` moved with it.
  - **`ED-B-GYM-RC1`/`RC2` were on the wrong side of the x=18' line and nobody noticed.**
    They were authored 1" WEST of `W-B-CS`'s west face — inside the sauna, a 120V
    convenience receptacle in a 190 °F room — and `electrical.receptacle_spacing` accepts a
    device within 0.5 m of a room's clear face **regardless of which side it is drawn on**,
    so the gym counted them and nothing said so. Both are on the gym face now, and there are
    three: the line is broken by two doors, and NEC 210.52(A)(2) measures wall space between
    doorways. `ED-B-GYM-RC8` stands in the 15" of `W-B-CS3` north of `D-B-GYM`, because
    everything past `N-B-C1` is `W-B-CS2`'s pour.

- **ROUND TWO, THE SAME DAY: one substrate under the sauna, one plane beside the stair, and
  a closet in the dead space.** The replan above fixed the circulation and left three things
  that read wrong on a drawing. All three had one answer.
  - **The sauna's west wall moved from x=4'-8" to x=8'-10", onto `N-B-S1`.** ~8'-3 15/16" x
    8'-3 11/16" clear, and its south face is now **one plane on `W-B-S2`'s garden curb** —
    the 2" jog is gone, `W-B-S1B` is deleted, `SAUNA_LINER_ON_BASEMENT_8` is unregistered,
    `FT-B-S1` is one unsplit strip and `structural.frost_depth` still passes. The workshop's
    west bay took the four feet: 3'-8 3/16" → **7'-10 3/16"** clear, and
    `ED-B-WORKSHOP-PANEL1` went back to its centre. The 8'-6" two-tier bench does not fit an
    8'-4" room whose north wall gives up 3'-0" to the shower pan, so
    `FURN-SAUNA-BENCH-2T-60` was minted beside it in `library/`; the heater and its junction
    box crossed to the **south-east corner**, the only stretch of south liner clear of the
    window, the benches and the door. **`EQ-T-SAUNA-HEATER`'s 9 kW was always sized for this
    room** — the "~513 cf" in `electrical.py` matched the pre-rotation box and the shrunk one
    (519 cf), not the 745 cf the rotation grew it to.
  - **`W-B-BA-E` slid 1 5/16" west onto the stair well's partition centreline** at
    `inch(166.6875)`. Two nearly-collinear planes an inch and a third apart became one, and
    everything that references `N-B-BA-NE`/`N-B-BA-SE` rode along. The wet-wall risers did
    NOT — they are absolute coordinates in `mep_venting.py`, `mep_supply.py` and
    `mep_supply_devices.py` — and neither did `ED-B-BATH-SW`, which stood 1 5/16" inside the
    studs until `test_wall_mounted_devices_resolve_against_a_wall_face` caught it. **No
    `haus check` rule grades a wall device's depth.**
  - **`W-B-WELL` gives the well partition faces, not framing.**
    `resolve/stairs/u_split.py` already GENERATES the 2x4 plates and studs between the two
    flights — the plan this was written from said it emitted nothing, and the first build
    answered with twelve `structural.member_interference` FAILs. So
    `STAIRWELL_PARTITION_4H`'s structure layer carries **no `FramingSpec`**, which
    `framing/solver.frames_as_members` reads as monolithic — so the wall lands in
    `[wall_structure]` billing 0.47 cy of "placed spf", and `prices.toml` prices it at
    **zero** and says why. Its thickness must stay locked to
    `resolve/stairs/common._WELL_PARTITION_THICKNESS_M` (4 1/2"): `INT_2X4_PARTITION`'s
    4 3/4" pushes 1/8" into each inner stringer.
  - **`RM-B-UNDERSTAIR`, 17.5 sf that nobody could reach** — *superseded by round three
    below, which deleted `W-B-CL-N` and the room with it.* The volume under the arriving
    flight was inside `RM-B-STAIR`'s polygon, so the model called it floor. `W-B-WELL` closes
    the east side, `W-B-CL-N` the north (**47" tall, not the 52" the stringer allows — the
    upper landing's ledger is the lower obstruction and it starts at 47 5/8"**), and
    `D-B-CLOSET` opens it west into the furnace room. `RM-B-STAIR`'s seed had to move out of
    the new partition's footprint.
    - **Do not author `Room.ceiling` here and do not put a `Soffit` under the flight.** The
      real head rakes 96.7" → 54.8" and no field says that; `_clear_head` reads decks and
      soffits, a stringer is neither, so `clear_height_m` resolves to the main-floor deck and
      passes R305.1.1 honestly. An authored 53" ceiling would be taken verbatim and FAIL.
    - `DT-INT-CLOSET24` is **2'-0" x 6'-0"** and the far jamb is why: at y=28'-4" there is
      76.5" of head, a 6'-8" leaf plus header wants 82", a 6'-0" one wants 74".
    - `W-B-STR3` was retyped to `STAIRWALL_INT_2X6_BRG_UNDERSTAIR` — 5/8" Type X in
      place of the 3/4" stair plywood, per R302.7. **That cost the exposed-plywood stair face
      on this segment** (a `Wall` carries one leaf) and moved `FO-M-STAIR`'s west edge to
      `ft(10, 3.25)`, exactly as that opening's own comment predicted it would have to.
  - **The engine changed twice.** `illumination._gypsum_finishes` matched the literal
    `"gyp"`, which **no layer in this catalog contains** — every gypsum layer is `gwb*` on
    `gwb`/`gwb-x` — so `code.R302_7_under_stair_protection` could never verify protection,
    only fail or find nothing to protect. And `topology._through_pair` chose a four-way
    node's through run **alphabetically**, which at `N-B-ESS-SE` picked the two partitions
    over the bearing wall running through and reported a mixed-assembly junction; it prefers
    a continuous bearing pair now, tag order as the tie-break.
  - **`D-B-FURN` is at `ft(3, 3)` and the condensate line fixed it there.** A UI drag had put
    it at 1'-6 1/16" — `from_node` offsets the NEAR JAMB — across `CD-B-SPA`,
    `CD-B-DATA-SHOP` and `PR-B-ERV-COND`. None of the three can move (a `ConduitRun` has one
    flat elevation and `CD-B-SPA`'s south end is sleeve-pinned at -4'-0"), so the door did.
    The king stud's west face lands 0.475" off the condensate pipe: **any move of that door
    east re-opens the clash.**
  - **Two rooms had no light at all and nothing graded it.** `RM-B-SAUNA` and the new closet
    now have one each (`ED-T-LT-SAUNA-VT`, a 125 °C sauna-listed fixture with its switch
    OUTSIDE the hot room; `ED-T-LT-SPOT-SW`, integral-switch). There is **no NEC 210.70 check
    in this engine** — a missing lighting outlet is invisible to `haus check`.
  - **`EQ-B-HP2-GYM` was 5 1/2" into the ceiling and the UI drag did not do it.** Mounted at
    7'-6" AFF, a 10 53/64" cabinet tops out at 100 13/16" in a room `code.R305_ceiling_height`
    measures at 95 3/8". It is at 6'-6" now. The drag itself was kept: it is on `W-B-S3-FR`
    throwing north across the room's 18' depth, which is the better wall.
  - **`LR-B-STAIR-RAIL` still lies under the flight rather than along it** — one `Mount`
    elevation for a whole `LightRun`, measured off the slab, so it cannot rake. Pre-existing,
    now visible because the volume it runs through is a named closet. `PA-B-BFP-SAUNA`'s
    `room=` said `RM-B-SAUNA` and never was (it is 6'-7" north of the sauna); fixed.
  - **Still unresolved and not this change's:** `CD-B-SPA`'s east leg at y=1'-0", 61" over
    the slab, appears to run **through** the rotated sauna.

- **ROUND THREE, THE SAME DAY: the under-stair closet loses its north wall, and the sauna
  takes 7" off the workshop.** Two owner calls, and between them they say something about
  this model worth keeping: **both changes are bounded by things no check grades.**
  - **`W-B-CL-N` is deleted and `RM-B-UNDERSTAIR` with it.** The storage under the arriving
    flight runs the full length of it now and on under the landing deck, instead of stopping
    at y=31'-0". `W-B-WELL` keeps the east side and its north end is free — `open_end=True`
    on `N-B-CL-NE`, which is what `integrity.wall_loop_open` is for and the only honest way
    to say a partition dies in the middle of a stair well.
    - **The `Room` could not survive it.** With nothing closing the north side both seeds
      land in ONE face, and `RM-B-STAIR` and `RM-B-UNDERSTAIR` each resolved the **same
      114.8 sf polygon** — the whole shaft counted twice in every area, finish and load that
      walks rooms, at 0 FAIL. So the closet gives up its label and keeps its use:
      `D-B-CLOSET` still opens it to the furnace room, `ED-B-CLOSET-LT` still lights it (its
      `room=` is `RM-B-STAIR` now, the fixture did not move), and `EQ-B-HP2-GYM`'s
      `zone_rooms` drops the tag.
    - **`W-B-STR3` is NOT retyped back.** `code.R302_7_under_stair_protection` now passes on
      "no enclosed usable space" — the check keys on a room's occupancy and `STAIR` is not in
      `_UNDER_STAIR_OCCUPANCIES` — but the reason for the Type X did not go away with the
      label. The code hook went quiet; the wall stays as built.
  - **`W-B-SA-N` went north 9'-5" → 10'-0", and `D-B-GYM` is what stops it there.** The room
    is 8'-3 15/16" x **8'-10 11/16"** clear, 555 cf against `EQ-T-SAUNA-HEATER`'s 600 cf
    rating — 45 cf of margin, so a deeper sauna from here is a bigger heater and a bigger
    circuit, not a free change. The workshop's north strip pays for it: 8'-7" → 8'-0".
    - **The binding constraint is an opening, and nothing grades it.** The east end of this
      wall lands on `W-B-CS3`, the 4'-5" of framed x=18' line between the sauna and the
      y=13'-10" pour, and `D-B-GYM`'s rough opening starts at y=10'-11 7/16". At 10'-0" the
      wall's north face leaves 7 5/8" for the jamb pack. At **10'-6" the two overlap
      outright and `haus check` says nothing** — no rule tests a tee wall landing beside an
      opening. The coupling runs both ways: if `D-B-GYM` goes back south, this wall follows.
      **It is also why `D-B-GYM` stayed 32" when the hall reached it on 2026-09-07**: 42 3/16"
      of framed run less two jamb packs is a 32" leaf, and a 36" one would spend the 7 5/8"
      this bullet is about.
    - **Everything dimensioned off the north liner moved 7" with it**, and none of it would
      have been reported: `FURN-B-SAUNA-BENCH-E`, `FX-B-SAUNA-SH` (the pan stays in its
      corner), `FX-B-SAUNA-FD`, both `SP-B-SAUNA-*` sleeves, `PR-B-SAUNA-DRAIN`'s first
      three vertices, `PR-B-SAUNA-FD-DROP`, both condensate air gaps and
      `PR-B-SAUNA-VENT`'s riser. `D-B-SAUNA` is `from_node("N-B-SA-NE", …)` and DID report:
      it rode the node north and `structural.door_framing_module` FAILed on the stud module
      within the same build. Its offset grew 7" to hold the leaf still.
  - **A third bench, on the south liner: `FURN-B-SAUNA-BENCH-SW`, and the heater moved to
    let it grow.** `EQ-B-SAUNA-HTR` stood in the middle of the south liner and left
    3'-7 15/16" of it, which is a 2'-6" bench. On the **east liner** — `rotation=deg(270)`,
    18" face to the wall, 16" depth into the room, 2" off both liners as before — it leaves
    4'-7 15/16" and the bench is **4'-0"**. `ED-B-SAUNA-JB` came east with it and butts its
    west face; `REG-B-SUP3` and `DU-B-ERV-R-SAUNA-SUP`'s east leg followed, because "over
    the stones" is a position, not a label.
    - **What stops the bench is `ED-B-SAUNA-JB`**, not the wall: the box's base is at 18"
      AFF, exactly the bench top, so a 4'-6" carcass would reach under it and put a fixed
      seat in front of a live 9 kW junction box. 4'-0" leaves 7 15/16" to the box and
      1'-1 15/16" to the heater. Raising the box over the bench would buy that back and is
      the wrong trade in a room that stratifies.
    - **The heater is deliberately not pushed north against `D-B-SAUNA`'s jamb**, which
      would free another 1'-6" of bench and put a 30" stove at the doorway. Nothing grades
      any of this: `EquipmentType` carries no `clearances` and no rule tests a placeable
      against a wall device or an equipment footprint against a door approach.
    - `FURN-SAUNA-BENCH-48` was minted in `library/` and priced in `prices.toml` — **an
      unpriced type is silently dropped from the takeoff.**

- **Four basement assemblies, and every split is a condition, not a preference.** Two
  independent axes cross here: what covers the exterior XPS, and how thick the pour is.
  All four compose off `library/`'s `FOUNDATION_WALL_{8,12}_XPS4_CORE` plus a house-local
  skin layer, so the core cannot drift between them.
  - *The skin, and there is only one.* `BASEMENT_12`/`_8` cover the
    XPS with a 1/8" `foundation-coating-acrylic` banded from 6" below grade to the top of
    the wall — a trowel-applied acrylic coat over reinforcing mesh, authored as a
    `Layer.extent` off the `GRADE` datum, so a grade lift grows it without an edit here.
    **It was a 1/2" `foundation-protection-panel` until 2026-09-04, and the swap bought a
    verdict, not a saving.** A butted board's installed permeance is its joints, nothing in
    that product class publishes an ASTM E96 number for it, and
    `building_science.condensation` reported UNKNOWN on both assemblies for as long as it
    was authored; a seamless lamina is gradeable and both walls now PASS. Installed, the
    coating bills slightly *above* the board. The board and its price row survive as the
    named alternate, so the revert is one `material_ref` edit.
    `W-B-S1`/`W-B-S4` are on `BASEMENT_8`, which
    retired the stucco: their exposure genuinely *is* a grade band (6'-4" of fill,
    2'-2 9/16" out of the ground), so they get ~37 SF of coating. The court segments in
    between get **no skin at all** — their XPS is inside `W-B-BRICK`'s ventilated cavity,
    with no UV and no impact on it, and 273.7 SF of parge was buying a plasterer's
    mobilization to finish a surface nobody sees. `BASEMENT_8_GARDEN` and
    `_GARDEN_PARGE` survived unreferenced for a week and were **deleted 2026-09-12** under
    decision #72 — an unreferenced assembly saves no consumer any churn, because every
    consumer in this house derives from *walls*, so all it preserved was reasoning, and
    reasoning is what git is for. `plan/assemblies.py` keeps a short pointer; the revert is
    the two `assembly=` edits plus a `git show`.
  - *The pour.* 12" used to be earned wherever a cast concrete deck landed on the
    wall top beside the sill plate and needed a bearing seat inboard of it. After the
    basement-ceiling overhaul the only cast deck left is `SL-M-DECK`, which bears on the
    east wall and the centre line — so `W-B-E1/E2` stay `BASEMENT_12` and the other
    nine segments are 8" carrying `#5 @ 41" o.c.` vertical steel, which IRC Table
    R404.1.2(8) requires at 8" where 12" reads NR (it was `#6 @ 48"` before the flat
    bearing seat made the pour exactly 8'-0", which is the table's 8'-unsupported row
    rather than the 10' row a 9'-4" wall rounds up to). **The "12" is earned only where a cast
    deck lands beside the sill plate" rule is now obsolete** — with a flat seat nothing
    competes for wall-top width, and the 12" segments that are left are left as built for
    reasons written on the walls themselves, not for bearing. `W-B-STR` and `W-B-STR3` are
    2x6 bearing stud walls — `unbalanced_fill`
    is `ft(0)` on both, and what they carry is joists and a wall stack, which is a
    stud-wall job on a footing. `W-B-CS` is the same — it
    carries wood on both faces — leaving `W-B-CS2`/`W-B-CN`/`W-B-CN2` as the interior pour
    that remains. Drop that string on any of the nine and
    `structural.foundation_unbalanced_fill` FAILs, correctly.
  The banded walls carry 4.175" outboard of the concrete face over the band and 4.05" below
  it; the court walls carry 4.05" throughout. `N-B-BRICK-W`/`-E`'s stand-off is
  `inch(-4.05)`, on the court walls' bare XPS, and the veneer's clear cavity is **1-1/2"**
  (IRC R703.8.4 wants 1" minimum). **It was `inch(-4.55)` until 2026-09-04 and that was a
  bug**: the node was struck on the old parge's finished face and did not follow the parge
  when it was deleted, so a 1/2" void sat between the XPS and the veneer's 1" `air-gap`
  layer with no layer describing it — the model said 1" where the build had 1-1/2". Moving
  the node onto the foam and growing `air-gap` to 1-1/2" cancels at the gap's outboard face,
  so the wythe, the arched reveals and the veneer's footing all stay exactly where they
  were. That is why thinning the *wall* did not move the brick, and why changing a
  *skin* thickness moves the cavity rather than the wythe. Because
  the walls align on `face("concrete-ext")`, the 4" came off the INSIDE face: the furnace
  room and the workshop each gained 4" of clear (the model still reports the old number —
  `clear_face` is inset from the wall axis, which did not move). See
  `notes/basement_to_framed_wall_detail.md`.

## Decks and the garage

- **Deck-plank-as-sheet conversion, and the breezeway's part in it (RETIRED structure).**
  As of 2026-09-03, `FS-SG-PORCH` (composite, 3bf2f48), `FS-SG-BALCONY` (aluminium), and
  `FS-BW-FLOOR` (composite, at the time a deck joist field) all carried their boards as
  `subfloor=DeckLayer(...)`; the `SL-SG-PORCH`, `SL-SG-DECK`, and `SL-BW-DECK` slabs that
  used to stand beside the framing were deleted, and all three planks moved from billing by
  the cubic yard out of `[concrete]` to the square foot in `[sheet_goods]`. The balcony
  converted term for term because its joists cantilever 6" and the deleted slab's outline
  *was* that cantilever.
  - **The breezeway needed an engine change, and it was one field.** At that time its plank
    oversailed the joist rim 2 3/4" at each end onto `D-M-ENTRY`'s and `D-G-SERVICE`'s
    thresholds, and a floor system's sheet used to be exactly its joist field
    (`resolve/floors.py`) — so converting it either FAILED `code.R311_3_exterior_landing` on
    both doors or laid a joist through the (now-retired) roof posts `PT-BW-1..4`.
    `JoistSpec.cantilever*` could not help: a bearing line is a span boundary, so a
    cantilever is a joist-AXIS quantity and this oversail was on the perpendicular one.
    `FloorSystem.subfloor_outline` — an authored sheet polygon that replaces the derived
    corners and touches nothing else (not the joist solver, not `deck_voids`, not the
    elevations) — is the fix, and it survives the rewrite as a general engine capability
    (see keep8.md).
  - **Bound it.** `structural.subfloor_oversail` grades an authored sheet against
    `[framing] bearing_plan_tolerance_in` (8"), because past that the uplift pass finds
    neither a derived tie nor a hanger and FAILs every member under the deck, reported
    nowhere near the deck. The old breezeway's worst edge was 3 5/8".
  - **The take-off had to move with it.** `sheet_goods_takeoff` computed area from the
    bounding box of `floor.members`, so a wider sheet would have drawn wide, passed R311.3,
    and still billed the joist field. The subfloor now reads `deck_outline`; `ceiling_below`
    keeps the framed extent, because a ceiling is nailed to the joists.
  - This entire narrative — `PT-BW-1..4`, `SL-BW-DECK`, and the breezeway-specific numbers
    above — describes the pre-rewrite breezeway structure. It is retired: the north entry is
    now a foundation bridge (`FS-BW-FLOOR`, `FS-BW-GARAGE`), beams `BM-BW-*`, a stair
    `ST-BW-ENTRY`, a railing `RL-BW-ENTRY`, and a slat screen `SC-BW-WEST`. See
    `notes/north_entry_structure.md` for the current structure; a proper rewrite of this log
    section is coming in a separate pass.
- **The garage wall rebuild, 2026-09 — four decisions moved at once.** `GARAGE_WALL_2X6` was
  2x6 @16" o.c. with empty bays and 1.5" Zip-R doing the whole thermal job (owner's choice),
  clad in 26 ga concealed nail-strip. It became 2x6 @24" o.c. / 2" ccSPF in the bays / 5/8"
  CDX / 7/8" corrugated exposed-fastener panel, and the trusses went to 24" o.c. with the
  studs (`GARAGE_ROOF`, framing factor 0.09 -> 0.0625 = 1.5/24; the two must move together or
  the R-38 blow is under-credited). Everything here is an owner choice, not a code minimum:
  `RM-GARAGE` is `conditioned=False`, exempt from `code.energy_prescriptive`,
  `building_science.condensation`, and the MN prescriptive table alike.
  - **The card read R-14.3 and was lying.** With no `CavityFill`, `analysis._layer_rsi`
    billed the 5.5" STRUCTURE layer as SOLID SPF over the full area; the honest whole-wall
    was R-7-8. It reads R-13.2 now — lower on the card, roughly double in the building. The
    shape of the whole change: ccSPF spends about a third of what the cladding and spacing
    save, and buys a real air seal.
  - There is no WRB, and that is a decision (IRC R703.2's exception for an unconditioned
    detached accessory building). **CORRECTED 2026-11-18: the exception never applied here.**
    Minn. R. 1309.0703 subp. 2a rewrites R703.2 with no exceptions; the wall took taped ZIP
    as its WRB (entry of that date, at the end of this log). As written then: the ccSPF is the air/water/vapour plane —
    `TR-CATLIN-GARAGE-OPENING` names `stud-cavity` for all four controls, not the house's
    `sheathing-ext`/`spray-foam-ext` tuple — so bucks before foam, as on the house. The CDX
    carries no `control` set for exactly this reason: bare sheathing claiming those layers
    would be a WRB nobody is buying.
  - There is no furring, and the corrugation IS the rainscreen — 7/8" of continuous open
    flute behind every sheet, more free area than the 3/8" 1x4 the wall carried before. What
    makes that drain rather than pond is the closures, ~192 LF, vented at the base and solid
    at the head. Priced as `[allowances] envelope-garage-corrugated-closure-strips`, not
    through `bug_screen:GARAGE_WALL_2X6` (which reads a rainscreen cavity depth out of the
    layer stack and therefore reads 0 SF). Do not "activate" that row by authoring a 7/8"
    airgap layer — it would add 7/8" on top of the 7/8" cladding and move both wall faces.
  - The whole 24'x24' moved 3/8" north, `GARAGE_GAP_FT` 4.6875 -> 4.71875, always for one
    reason: 3/8" more panel standing proud of the node line is 3/8" less breezeway slot. The
    uncut 4'-0" polycarbonate panel (RETIRED — see the breezeway rewrite note above) kept its
    1/2" reveal at the time. The Zip-R -> CDX swap moved nothing in that chain — the wall's
    `alignment` puts whichever sheathing it carries on the node line — so do not recess the
    sheathing to hold the cladding face still, which re-opens the old rain shelf.
  - No 16" zone at the overhead door, and it was investigated. `W-G-E` is NONBEARING (the
    ridge runs E-W; the trusses bear on `W-G-S`/`W-G-N`) and the 16'-0" opening is carried by
    its own 2-ply 14" LVL on jamb packs the solver sizes from the opening. Field studs beside
    a nonbearing opening carry nothing extra. It would also not be a local override:
    `FramingSpec.spacing` lives on the ASSEMBLY, so a closer-spaced zone is a second assembly
    tag, a second `prices.toml` row, a second `condition_gates` key, and fresh section
    goldens.
  - Three openings re-stationed onto the 24" grid, and one deliberately did not. `WIN-G-N1`
    1'-5" -> 2'-5" and `WIN-G-S1` 21'-5" -> 20'-5" (a 14" RO wants a BAY CENTRE, 12 + 24n
    along `W-G-W`); `SERVICE_DOOR_OFFSET` 5'-10" -> 6'-6", which puts that leaf's centre on
    8'-0" — the same station as `D-M-ENTRY`, so at the time the two doors the breezeway
    spanned were CONCENTRIC and `_GLAZING_CENTER_X` (RETIRED) was simply their shared centre.
    `D-G-OVERHEAD` stays at 4'-0" and its advisory stays suppressed: every legal station
    moves the ICF grade beam and makes the two brick piers 5'-0" and 3'-0".
  - The 16 garage-wall `S-5-N` seam clamps are gone (`plan/wind_clamps.py`), the exact
    precedent of the 48 house-wall `S-5-S` clamps — an N clamp closes on a nail strip's bulb,
    and a corrugated panel has no seam. Corner uplift is carried by the panel's own 640 face
    screws. The `S-5-N` price row stays: the garage ROOF is still nail strip and still
    carries 12.
  - `GARAGE_WALL_WIND_CLAMPS` survives as an empty list, and `standing-seam-nailstrip-26` and
    `zip-r` keep their price rows at 0 — the `glazed-green-brick` convention. The revert is
    layer material refs plus re-authoring sixteen constructors.
- **The overhead door orientation flip, 2026-09-07.** The garage sat with its overhead door
  facing east on `W-G-E` for a lot to the SOUTH with a driveway round the east side — a
  premise that survived in two prose comments and no `Driveway` element, and that had never
  agreed with `plan/site.py`'s own `SetbackSpec(edge=2, "FRONT")` on the NORTH edge or with
  the water service entering from the north. The ridge turned with it (`ridge_direction` "x"
  -> "y", bearing on `W-G-E`/`W-G-W`), the stem gap moved east -> north, both eaves now carry
  gutters and a leader, and the six south-slope snow guards are gone because south is a rake
  and nothing discharges over `GL-BW-ROOF` (RETIRED canopy) any more. The footprint did not
  rotate — the garage is square, the windows stayed on `W-G-W` and `D-G-SERVICE` on `W-G-S`.
  Then it moved 6'-0" east onto the house ridge: garage x 6'-0"..30'-0", centre x=18'-0".
  `GARAGE_X_WEST`/`GARAGE_X_EAST` are published beside the two y lines and the stem, the
  slab, and the landing all derive from them.
  - **The move cost the concentric doors, and the (now-retired) breezeway absorbed it,
    2026-09-09.** `D-G-SERVICE` had to travel with its wall — the move is in 24" steps (a 36"
    RO must land on a stud line measured from the wall's own start) and at x=8'-0" its king
    stud would stand 5/8" inside the corner pack, which owns the first 3 5/8" of wall. Its
    centre became x=10'-0". `D-M-ENTRY` could not follow: its east jamb was already 6" west
    of `N-M-N2` at x=10'-0", the tee where `W-M-STRW`'s bearing stack lands and runs to the
    footings, and a 36" RO cannot straddle it. So the two doors the breezeway spanned were
    2'-0" out of line, so the breezeway straddled them instead of sitting on a shared centre
    that no longer existed: `_EW_FT = 4.5` (RETIRED constant) centred on their midpoint at
    x=9'-0", glazing x 6'-9"..11'-3" (RETIRED glazing). `code.R311_3_exterior_landing` passed
    both doors (entry 90.9%, service 91.7%, bar 85%). 4'-6" was the smallest half-foot module
    clear of the 4'-1 15/32" bare tangent. The instruction not to answer any of this by moving
    the garage back still holds for the current structure.
    - **It cost the brief's E-W term and a heat pump move.** The "8 x 4 x 4" brief was retired
      in E-W and the (now-retired) roof sheet was cut to 4'-6" instead of being an exact half
      sheet (the N-S 4'-0" was still the literal uncut sheet in the 4'-0 1/2" slot). And
      `EQ-M-HP3-OD` moved 2'-4" east, to x 12'-4"..15'-2 3/8": its west face had been at
      x=10'-0", exactly the old east glazing line, and cabinet and glass interpenetrated by
      5/16" at 0 FAIL — nothing grades an Equipment against a deck or a clearance envelope,
      so only hand measurement found it. It now clears the glass by 12 11/16" (Gree's 12"
      lesser-side minimum). `SL-M-HP3PAD` went with it to x 12'-1"..15'-5", which pushed the
      front walk's west edge to x=15'-9" (a zero-clearance cabinet would still have reached
      it, at 14'-4 11/16"). These final positions are current and carry forward past the
      breezeway retirement (see keep8.md).
    - **HP3's y-axis clearances are still short, and that is a deferred owner decision.** Gree
      publishes 12" air inlet and 6'-6" discharge; this position has 8" and 25 11/16". The
      48 1/2" slot can never give more than 33 11/16" front+back to a 14 51/64"-deep cabinet,
      at any position or rotation — the fix is re-siting system 3's outdoor unit out of the
      slot. `params/hp3_pad.py::_BACK_CLEAR_IN` carries the measured numbers and is the only
      record; no check will ever mention it.
  - `EQ-M-HP1-OD` moved 6'-6" east and `ED-M-HP1-DISC` went to the WEST of it. That cabinet's
    whole siting argument is that it stands east of the garage's plan extent; the garage
    moved under it. It now oversails the house's NE corner by 3" to keep its 14" clearance to
    the garage's east gutter face (31'-10" to 36'-0" is 50"; cabinet plus clearance is 53"),
    and its disconnect is a 6 1/2" can in the 14" slot with no NEC 110.26 working space and
    nothing grading it. Both are hard bounds: that machine cannot move further either way on
    this face. `EQ-M-HP3-OD` did not move — it sits south of the garage's roof edge, in the
    48 1/2" slot, which is its documented condition.
  - Aligning `ST-G-SERVICE` under its own landing fixed a standing FAIL. The flight ran
    x 5'..8' under a landing at 6'-6"..9'-6", a stale offset nothing graded;
    `code.R312_1_guard_height`'s unguarded-edge FAIL on `SL-G-STEP-0` went with the fix.
  - `ED-G-SW` / `ED-G-EXT-SW` sit inside `D-G-SERVICE`'s rough opening — a pre-existing defect
    translated faithfully rather than silently re-sited. Nothing grades a wall device against
    an opening; the fix is ~12'-0"/12'-6", east of the real east jamb.
  - `notes/garage_orientation_lot.md` is the whole before/after and the revert recipe,
    including that a genuine south-lot revert must also flip `SetbackSpec` edges 0 and 2,
    which this change deliberately did not touch.
- **The garage wainscot deletion, 2026-09-03.** The garage had no wainscot before this
  entry's date range either — its base skin is the 24" band on the ICF stem, uniform on all
  four walls, and that is a deletion rather than a substitution. A 4'-0" wainscot had stood
  on the two 4'-0" strips of east wall flanking the overhead door, wrapped 4'-0" around each
  of the SE/NE corners — four `W-G-WAIN-*` FoundationWalls on `GARAGE_METAL_WAINSCOT`, six
  local nodes, four cap flashings at a round 4'-0". It was Glen-Gery Columbia Roman Maximus
  soldier brick until 2026-09-02 and PVDF-painted aluminium sheet after. All of it is gone,
  along with `GARAGE_BRICK_WAINSCOT`, `GARAGE_ICF_6_BRICKLEDGE`, `off-white-brick`, and both
  `_BRICKLEDGE` dicts in `params/foundations.py` — deleted outright, not kept unreferenced,
  so git history is the revert path and not a one-line `assembly=` swap.
  - **Nothing replaced it, and the piers lost nothing.** `GARAGE_ICF_6`'s `coil-gap` +
    `coil-ext` band — 2" below grade to the stem top, on a 1/4" vented standoff — always ran
    BEHIND the wainscot, deliberately: that wainscot was a vented, drained rainscreen open at
    its base, so water reached the foam behind it by design. Those two east segments
    therefore keep exactly the protection the other three walls always had. 156.2 SF is
    unchanged by the deletion, which is the check that this was a saving and not a transfer:
    the wainscot's own `[wall_structure]` row (65 SF, $1,430-2,730) and 15.5 LF of cap simply
    left the bill.
  - **The stock sheet stayed 48" x 120" and the gauge stayed 0.040-0.050", and that is the one
    counter-intuitive call here.** With only a ~24" band left, 24" trim coil is the obvious
    buy. It is the wrong one: a 48" sheet rips into exactly two 24" bands with no waste, so
    the heavier architectural sheet costs nothing per SF over coil, and the band is still the
    plow-and-shovel splash zone the gauge was chosen for. There is no backer — the sheet
    spans its fixings and never touches the foam — so dent resistance is gauge and fixing
    spacing, nothing else. Second best, only on a supply failure: 0.024" heavy-gauge 24" trim
    coil, the thickest that product line reaches. Never 0.019", which takes a permanent
    dimple from a shovel corner.
  - **The stem-top Z is new scope, not a leftover of the wainscot.** The band's top and the
    corrugated panel's base both land on the stem top, and until this change that junction
    was modelled by nothing at all — it lived in a `source=` string. `STEM_TOP_Z_FLASHING`
    (`plan/storeys/garage.py`) is six `DRIP_FLASHING` runs, 76.5 LF, broken at both stem gaps
    (the 16'-0" overhead door and the 3'-0" service door, where the stem drops to a grade
    beam and there is no band to flash). `DRIP_FLASHING` is a bent angle — flat leg plus
    outboard turn-down — which is what a Z is; `WRB_COUNTERFLASHING` is a flat pan and would
    not do. The inboard kick-out leg cannot be a second bend on the same run and is carried in
    prose, exactly as the deleted caps carried it.
  - **The Z is authored as one counter-clockwise loop and every run is `back_side="left"`.**
    Walked south W->E, east S->N, north E->W, west N->S, each wall's left-hand normal
    (`normal(d) = (-dy, dx)`) points inboard, so the turn-down hangs outboard on all six.
    Nothing grades `back_side` — get one direction wrong and the drip points at the wall at 0
    FAIL. `test_garage_base_skin_is_the_stem_band_alone_and_its_top_is_flashed` pins it;
    confirm it in the viewer too.
  - **The Z exposed an engine bug and the fix is in `emit/draw/detail_components/eave.py`.**
    `_water_anchor` picked the eave's drip-edge label by plan proximity with no elevation
    filter, so a `flashing` solid 114" below the eave, on the same wall line, was averaged
    into the anchor — the garage's `detail_wall_roof` leader for "drip edge lies ON the top
    deck" pointed at the ground. It now takes only candidates within `_ANCHOR_Z_WINDOW_IN`
    (36") of where the label is expected to land. Generous on purpose: the authored piece and
    the schematic fallback genuinely sit at different elevations, and the window rejects
    another STOREY's flashing, not a few inches of lap order.
  - **Aluminium over aluminium, and no check grades it.** `corrugated-panel-24` above the band
    is 26 ga PVDF-coated steel; the band and the Z are aluminium. They must never lap
    metal-to-metal — sealant or EPDM between, the Z's upper leg behind the corrugated — and
    aluminium must never touch concrete or fresh mortar (alkali strips the oxide film). In a
    salted splash zone that contact line is where the detail fails. Naming
    `aluminum-flat-pvdf` on the Z rather than the envelope's `metal-dark-exterior` steel trim
    coil is the whole enforcement, and it keeps band and Z one colour and one coil order.
  - `OVERHEAD_DOOR_OFFSET`'s 4'-0" lost its defence and is now an open question. The
    `structural.door_framing_module:D-G-OVERHEAD` suppression in `preferences.toml` was
    carried on the wainscot: moving the door 12" would have made its two piers 5'-0" and
    3'-0", a visibly asymmetric facade bought with one stud. That argument is gone — the base
    band is uniform and does not care where the door sits. What remains is a cost of moving,
    not a reason not to: the offset gaps the ICF stem into a grade beam, so the gap nodes,
    two stem segments, their footings, two Z break stations, and a water-service sleeve all
    travel with it. Left suppressed so the report stays clean while it is decided. Do not
    quietly re-decide it either way.
  - `W-GF-S3` / `W-GF-N2` are a kept fossil. Those stem splits exist only because the brick
    returns once needed ledged stem under them. Both halves are plain `GARAGE_ICF_6` and
    nothing stands on them, but un-splitting would churn four wall uids and four footing uids
    to express no geometric change; the census in `test_wall_and_room_counts_by_storey` and
    `test_wall_structure_takeoff` pins the count so a cleanup cannot do it by accident.
- **The garage colour history, and the green machinery kept alive.** `W-G-E` briefly carried
  Western States Metal Roofing "Classic Green"
  (westernstatesmetalroofing.com/classic-green) nail-strip and was reverted; all four garage
  walls are `GARAGE_WALL_2X6` in white today — and that white is `corrugated-panel-24`, not
  the nail strip this paragraph's machinery was built for. The machinery is unchanged and
  still works; the green revert would now be a `corrugated-panel-24`-based colourway, or a
  return to nail strip first. `standing-seam-nailstrip-26-green` is still in the catalog,
  referenced by nothing — the same convention `glazed-green-brick` is kept under, so going
  green again is a one-line `layer_materials=` change rather than a re-derivation. Two things
  were built to make it work, both still live:
  - `Wall.layer_materials` (`model/refs.py::LayerMaterial`) swaps the material of ONE named
    layer on ONE wall. Before it, a colour change *was* a duplicate Assembly restating one
    `material_ref` — and a duplicate assembly tag is also a new `prices.toml` row, a new
    `condition_gates` key, and fresh section goldens, all to say "same wall, different paint".
    It is a TUPLE of constructors, not a mapping, because `Wall` is a movable element and the
    editable dialect has no mapping literal. Appearance only — thickness, function, framing
    and banding all stay the assembly's; a layer that needs a different thickness is a
    different wall and wants its own assembly. A typo in either half is otherwise silent (the
    wall just resolves unchanged), so `integrity.wall_layer_material` FAILs on an unknown
    layer name or material tag.
  - Both renderers hardcoded the coil white and had to stop. Every metal skin authors
    `color="#6b7076"` — that is the drawing hatch tone, not the paint — so the viewer and the
    GLB emitter both painted seam cladding 0xE8E8E2 unconditionally, and no panel could ever
    state its own colour. Both now consult the material's declared `finish` first (the
    mechanism `metal-dark-exterior` already used): `classic-green-seam` -> `#2f5233` in
    `FINISH_BASE` (ui/src/nordic/palette.ts) and `_FINISH_BASE` (emit/gltf/palette.py), kept
    in step BY HAND. The green material keeps "seam" in its tag so it still gets the seam
    normal map, and keeps `skin_family="standing-seam"` so the roof edge still reads the
    garage as one continuous skin.
  - The gable triangle above a wall comes along for free: `resolve/roof_edge.py` builds the
    wall->roof closure from the host wall's own layers, so an override picks up in the
    closure with nothing authored for it.
- **The garage roof edge colour history.** The garage wore "Copper Penny" PVDF metallic here
  from 2026-08-26 to 2026-09-08, and was the one place on the site departing from the house's
  single exterior dark. It no longer is: the garage's own accents are now the Classic Green
  door wall and the Charcoal Gray stem band. `metal-copper-penny` is kept and referenced by
  nothing, the way `metal-fascia-regal-blue` is, so coming back is a one-word swap in the two
  places (fascia + `edge_trim_material`).
  - The fascia's SUBSTRATE changed with the 2026-08-26 colour, and that half must not be
    reverted. The weather face was 5/4 cellular PVC; a dark trim colour on cellular PVC is
    the classic failure — PVC's thermal movement forces a solar-reflective vinyl-safe coating
    and trim makers cap the LRV outright, and `#1c1f24` is further past that cap than the
    metallic was. Formed metal over a wood nailer has neither problem and is the ordinary
    detail on a metal-roofed building.
  - Tag-keyed in the two renderer palettes, not keyed by a declared `finish`: a fascia and a
    ridge cap are framed MEMBERS, and `memberColor` is handed the palette and no catalog, so
    a material's authored `color` is invisible to it and only the tag lookup reaches.
    `_FINISH_BASE` (`emit/gltf/palette.py`) and `FINISH_BASE` (`ui/src/nordic/palette.ts`),
    kept in step by hand. `metal-dark-exterior` already had its rows, so this swap added
    none — and the `metal-copper-penny` rows stay while that material does.
  - Neither tag contains "seam", deliberately: both renderers key the ribbed standing-seam
    finish off that substring and this is flat formed stock. Trim carries no `skin_family`
    either — that field is about the wall/roof continuous-skin reading at a zero-overhang
    edge, and trim is not skin.
- **The garage ICF stem's second face, added 2026-09-02.** `notes/garage_wall_detail_side.md`
  has always asked for protective covering on both sides of the exposed EPS; only the inside
  was built until this date.
  - Inside, `code.R316_4`: a 5/8" gypsum layer banded from the `GRADE` datum up — the 2.5" of
    interior EPS had stood bare from the slab to the stem top, ~176 SF of foam plastic facing
    an occupied space. It continues the board `GARAGE_WALL_2X6` already lines with, so it is
    the same detail, not a new one.
  - Outside, new: `coil-gap` + `coil-ext`, a PVDF-painted aluminium band
    (`aluminum-flat-pvdf`) from 2" below grade to the stem top, on a 1/4" vented standoff,
    fixed with 316 stainless gasketed screws into the ICF webs. 156.2 SF, $781-1,562. Since
    2026-09-03 this is the garage's entire base skin (see the no-wainscot entry above), and
    its top is flashed by `STEM_TOP_Z_FLASHING`.
  - **The standoff is not optional and it is not about drainage.** A painted sheet is 0
    perms. Laid flat on `eps-ext` it is a Class I retarder on the COLD side of the stem, and
    `building_science.condensation` immediately found a January dew point at the concrete —
    a crossing against a monthly MEAN, i.e. a plane that runs wet for weeks. That was a real
    FAIL on the first build of this change, not a modelling artifact. The 1/4" gap restores
    the outward drying path. Delete it and the FAIL comes straight back.
  - It ran BEHIND the east wainscot too, deliberately: that wainscot was a vented, drained
    rainscreen open at its base, so water reached the foam behind it by design and that foam
    needed the same continuous protection as the foam beside it. The wainscot was a wear
    layer over this band, never a substitute for it — which is exactly why deleting it on
    2026-09-03 took nothing away from the two east piers, and why 156.2 SF did not move.
  - Both bands are banded, not full height: below grade there is no interior to separate
    anything from, and the exterior band's 2" of bury seals its own termination rather than
    leaving a lip for water to stand on. The band pushes the stem's exterior face 0.30" east,
    which nicks the "stem and wood wall are coplanar on the outside" promise — inside
    `_axis_match`'s 1/2" and physically true. Do not recess the EPS to hold the face still;
    that re-opens the old rain shelf.
- **`D-G-SERVICE` into the SW corner, and what the move surfaced (2026-09-11).** The door
  sat at x=10'-0" because `garage.py` said a 36" RO "must sit on one of GARAGE_WALL_2X6's 24"
  stud lines" and that 2'-6" was "the MINIMUM this offset can be". Neither was an engine
  rule: `structural.door_framing_module` counts interrupted studs, and the resolved framing
  of `W-G-S` showed the corner pack ending at 6'-3 5/8", a lone stud at 8'-0" and the king at
  8'-3 3/4" — so a RO at 6'-7"..9'-7" interrupts the same single stud and clears the corner by
  3/8". The owner saw the free bay in the 3D view and chose the corner: the flight goes
  against `W-G-W`, the handrail becomes brackets on ordinary blocking, the west guard goes,
  and the exterior landing shrinks to one door jamb (3'-7") instead of covering two offset
  36" patches (5'-6"). Owner calls the same day: 4x4 KDAT posts on 1" ABU44 standoffs, sized
  to reach the beams; handrail on 2x blocking as `WallBacking` bands; no furring band and no
  guard at the stem ledge.
  - **The stem's finished face is 6'-11 5/8", not the 6'-11" the plan assumed.** GARAGE_ICF_6
    carries a 5/8" `gwb-stem` board from grade up, and a stringer authored at the ICF's foam
    face would have stood inside that board along its whole length at 0 FAIL. Everything
    derives from `GARAGE_STEM_INSIDE_X_FT` now.
  - **The gwb board also squeezed the west carrier into the deck's joist grid.** Between
    that board (6'-11 5/8") and `FS-BW-FLOOR`'s second joist (west face 7'-3") there is 3 3/8"
    for a 3" beam; the plan's "2" inside the stem face" put the beam 1/8" into the joist and
    `structural.member_interference` said so. The carrier is sistered to the joist instead,
    3/8" off the board, and a module-level assert keeps its 4x4 post outside the board.
  - **The landing narrowing could not be its own commit.** With the deck still at 11'-6" the
    joist field's 12" o.c. layout puts a joist at 9'-3 3/4", inside the new east carrier at
    9'-4"..9'-7"; only `LANDING_EAST_FT` following the jamb in (so the field ends at 9'-3 1/4"
    with its rim touching the carrier) clears it. The owner's "separate commit" was traded for
    a green tree, deliberately, and recorded here.
  - **The 7 1/4" post gap.** `PT-BW-IC`/`-IE` were authored `height=BEARING_TOP_FT -
    SITE_GRADE` — the PIER top — under carriers whose soffit is `SEAT_TOP_FT`; 6x6 squash
    blocks stopping short of the thing they hold, and nothing in `checks/` grades a post that
    does not reach its beam. `INTERIOR_POST_HEIGHT_FT = SEAT_TOP_FT - SITE_GRADE` (25 3/4").
  - **Their bases take no anchor, and no thickening under them (owner, same day).** The first
    pass gave each a cast-in `AB-058-10-SS` and a "thicken `SL-G-FLOOR` to 10" over a 2'-0"
    square, monolithic" note, and the note's stated reason — punching shear — was not the real
    one. The slab was never close: `deck_post_size` prints 8.1 ft² tributary, which at IRC
    R507.1's 50 psf is ~405 lb per post, ~600 lb with `ST-G-SERVICE`'s top reaction. Under a
    3 1/2" square that is a THIRD the load of one tire of the car that parks on this slab, at
    a LOWER contact pressure, and spread through the 3 1/2" pour it reaches the 1" under-slab
    XPS at roughly 5 psi against a 40 psi board — only ~1 psi of it the sustained dead load
    that creep cares about.

    **What actually wanted the 10" was the bolt.** An `AB-058-10-SS` is 5/8" × 10" and needs
    something like 8" of embedment; the slab is 3 1/2" on foam, so the bolt could not live in
    it and dragged the thickening along to house itself. Dropping the bolt dropped the
    thickening with it. The bases are authored `Connector.anchored=False` — a new field —
    and the joint transfers download by bearing while claiming no uplift and no lateral. Both
    are nil here: the posts stand inside a garage under a landing heavier than any wind on it.
    This is outside ESR-1622's tabulated configuration, which is measured THROUGH the anchor,
    and §5.8 puts the anchor and the concrete support outside the report's own scope, which is
    what makes it the designer's call rather than the report's. Anchor order 6 → 4.

    What is ungraded, and is recorded rather than claimed: with no base anchor these are
    leaning columns, so `RL-BW-GARAGE-E`'s 200 lb guard load reaches ground through the
    landing into the seat beams and down `PT-BW-GW`/`GE`, whose `ABU66SS` bases ARE anchored
    — and no check in this engine follows that path.
  - **Both stainless connectors stopped being "unrated" (2026-09-11).** `ABU66SS` and
    `H2.5ASS` carried `allowable=None`/an empty record on the strength of having read the code
    reports and stopped there: ESR-1622 Table 2 lists no stainless ABU, ESR-2613 no stainless
    H2.5A, and the figures in circulation for the tie were materially LOWER than the carbon
    part's (a 440/75/70 row against 700/110/110). Simpson engineering letter **L-F-SSNAILS**
    resolves both at once, and explains the puzzle rather than overruling it: a stainless
    connector carries the CARBON connector's published allowables, the one mechanism that
    reduces them is that stainless SMOOTH-shank nails withdraw less than carbon ones, and the
    letter's substitution chart recovers full values with Strong-Drive SCNR ring-shank nails.
    **The 440/75/70 row is real — it is the stainless smooth-shank table.** It was the answer
    to a different installation.

    Two conditions ride with it and both are drawing items, because nothing in the model can
    see which fastener was driven. The tie's 700 lbf is conditional on **SSA8D**; every
    fastener at a stainless connector is stainless, the 1/2" through-bolts at the ABU66SS
    included, not only the anchor. And the letter read is `L-F-SSNAILS23`, which states it is
    "valid until 12/31/2024" — 21 months stale, with no later revision retrievable on
    2026-09-11. It is recorded because it is the manufacturer speaking about its own part,
    which is exactly what the old note held out for, but a submittal should re-pull it.
  - **The rail's landing-end bracket landed 1/4" off a stud, in a window bay.** `W-G-W`'s
    studs are 24" o.c. from `N-G-NW`; stud-010 is at y=47'-2 5/8" and the landing edge at
    47'-1 5/8". A backing band there resolved 5 3/4" long — `WIN-G-S1`'s rough-opening
    exclusion clips backing to the far side of that stud — and still missed the station. The
    rail runs 1" past the landing edge onto the stud and needs no blocking there; the foot
    station, 5" from a stud, keeps its 2x12 band (`height` must equal the profile's 11 1/4",
    `integrity.wall_backing_ref`).
  - **`code.R303_8_exterior_stairway_illumination` had been passing on a pantry light.**
    `ED-M-PANTRY-LT`, a wall fixture INSIDE `RM-M-PANTRY`, sat 3'-10" from `ST-BW-ENTRY`'s
    tiers in plan and the rule's 4'-0" ring has no opinion about walls. Moving the tiers 1'-11"
    west dropped it out and produced the first honest reading: no exterior light at the north
    entry at all. `ED-M-ENTRY-LT` (mark R, the garage-door sconce type) on `W-M-N2`'s bay
    centre and `ED-M-ENTRY-SW` on `W-M-STRW`'s mudroom face — inside the dwelling, per
    R303.8.1 — are the fix; the garage's `ED-G-EXT-SW` is the wrong building for it.
  - **Garage switches were 12" above the landing.** `Mount.elevation` on a garage device is
    off `room_floor_elevation` — the slab at -2'-10" — so `inch(46)` resolved to +1'-0"
    absolute against a landing at 0'-0". 80" over the slab is 46" over the landing.
  - **The goldens were 80 scenes stale at HEAD before this change**: `SL-D-NORTH-BRIDGE` had
    been authored without a blessed golden, so every later sheet number was off by one and
    the set-membership assertion masked the content drift. Blessed whole, with that slice's
    cut moved to the door's new centreline (x=8'-1").
  - Pre-existing red tests NOT touched here (all red at HEAD in a detached worktree):
    `test_garage_service_door_opens_onto_the_breezeway_deck_not_the_slab` (looks for the
    retired `SL-G-STEP-0`), `test_stairs_resolve_with_code_risers` (`ST-BW-ENTRY`'s 18"
    going), `test_ifc_emission_when_available` (duplicate GUIDs on `SC-BW-WEST` slats).
- **The overhead door's grade beam is retired (owner, 2026-09-23).** `W-GF-N-DR` was a 16'
  ICF segment under `D-G-OVERHEAD`, top flush with the slab, on its own stone strip
  `FT-GF-N-DR`. Nothing bore on it: the 2-ply 14" LVL header carries the roof to jamb packs
  on the two 4'-0" stem piers, and W-G-N's sole plate already stopped at the jambs. What it
  did was a frost-stable threshold. The garage is unconditioned, so frost gets under the slab
  anyway, and the slab plus the K8 joint (1" XPS + sealant) to the driveway is enough.
  Accepted: the slab edge at the door may heave a little in a hard winter, and the door's
  bottom seal takes it.
  - `SL-G-FLOOR` gained a 16' x 11" tab out to the node line between the piers;
    `params/driveway.py`'s `Y0` follows it (0.3" south, 210.07 -> 210.38 sf), and so does
    walk A's flare notch.
  - The stem is an open U now, so it has no winding: `_STEM` names `interior_room` or all
    eight walls build inside out at +1. Layer polygons were diffed and are unchanged.
  - `code.R401_3_*` polygonized the foundation walls alone and lost the garage the moment the
    U opened (walk B then graded against the house at 1.0%, a false FAIL).
    `_common._bridging_walls` lets a wall standing collinear on a foundation run close its
    gap.
  - Side effects: the east-jamb STHD derived at `CR-CONC-TO-FRAMED-SILL` had been embedded in
    the grade beam, 22" below the pier top the jamb bears on. It now lands on the pier like
    its west twin. Five MASA anchors on the beam's phantom 16 LF of sill went too.

## Exterior colour, balcony and veneer

### BLD-02 answered: the cage became a part, and the bar spec became a goal (2026-09-12)

The buildability study BLD-02 graded the freestanding sunken-garden concrete HIGH · OWNER
CALL on four findings from outside the model. Two were rebutted and two were acted on. The
owner's read: the engineering already checks out — every court column, wall and pier is a
`draft` record with a published d/c, and the only thing a seal really adds is base fixity,
which is already two named **deferred** items (`column_support/W-SG-W1`/`E1`).

- **Findings 1 and 2 got an answer, not a change.** The permit/stamp cost is BLD-01a's line
  item, not a second scope. And the "cantilevered-column system at R = 1.25" argument does
  not reach this site at all: Minnesota's S_S ≈ 0.04 g / S_1 ≈ 0.02 g puts the lot in
  **SDC A** under ASCE 7 §11.4.2, and §11.7 sends an SDC A structure to §1.4 alone —
  F_x = 0.01 W ≈ **50 lb per column** against the **153 lb** wind shear already carried. No
  R, no 15%-axial limit, no overstrength foundation case. *The mapped values are statewide;
  the lot's own coordinates still have to be run through the ASCE Hazard Tool, and both the
  buildability file and `balcony_moment_columns.md` §9 say so.*
- **Finding 3 was right, and it turned into the win: the cage is now a PART.** Out-to-out of
  ties the authored cage is **8.0"** (6.625" bar circle + 0.625" + 2 × 0.375", i.e. 12" less
  2 × 2" cover) — the trade's "8-inch cage", not the 12-inch cage the finding priced (a 12"
  cage in a 12" column is zero cover; wrong part). The catalog **stock** 8" cage was checked
  and **fails twice**: (4) #4 = 0.80 in² against §10.6.1.1's 1.131 in² floor, and #3 ties @
  12" against §25.7.2.1's 16d_b = 8.0" for a #4. The authored #3 @ 10" is *exactly* 16d_b
  for a #5. So it is a **custom 8" cage in a stock format, one cross-section, TWELVE OFF** —
  the six court columns and the six north-entry pours, which were already carrying the
  identical cage. Cost floor $49–77 (the stock row); budget ~$90–140 each galvanized.
  Rebarfab (New Brighton) or a Bolsinger custom.
- **Finding 4 was exaggerated, and the fix was to restate the GOAL.** "HDG is an unpublished
  special order" is wrong on both routes: **ASTM A1094** (CMC GalvaBar) is stocked and
  **bends after coating**, and the **A767** after-fabrication route has two Minnesota plants
  (AZZ Winsted, AZZ NE Minneapolis). ACI 318-19 §20.2.1.7.2 lists both; ψ_e = 1.0 either
  way. The spec now leads with the **goal** — long-term durability of exposed concrete in
  F3 + C2, which the mix meets on its own at w/cm ≤ 0.40 / 5,000 psi / 6% ± 1.5 air / 2"
  cover — and puts the **ladder** under it: *galvanized either standard (fabricator's
  choice, named on the order) → black bar at the stated cover and mix as a documented
  written exception → epoxy and stainless refused.* Galvanizing is the owner's margin, not a
  code requirement, so the spec can flex on schedule without losing what it was for.
- **In the model, one struct replaced two.** `_CAST_COLUMN_CAGE_HDG` existed only because
  `SUNKEN_GARDEN_COLUMN_12` once carried no `ConcreteSpec` for a coating to live on. It
  carries `EXPOSED_MIX` now, `takeoff/reinforcement.py::_pour_coating` reads
  `bar_coating` from it, and `ENTRY_PIER_CAGE`'s per-bar coating went the same way. **The
  model literal stays `hdg-a767`** — the BOM key (`#5:hdg-a767`) and the BAR COATING line on
  the structural notes are unchanged, `[reinforcement]` is empty, and no pound and no dollar
  moved. The "either" lives in prose; the model states the heavier baseline. All six court
  columns also now spell **one** cage string (`SPEC.corner_column_cage`), because one part
  should read as one part on the drawing.
- **Three of BLD-02's own numbers did not survive verification** and are corrected in place:
  **six** cast columns not four (only the four balcony corners are saddle-collar formed;
  `PT-SG-COL`/`PT-SG-FCOL` are tubes in a hole), **10'-4"** of retained height per
  `sunken_garden_court_free_body.md`, and **twelve** identical cage sections not eight — all
  six north-entry pours share `ENTRY_PIER_CAGE`, not only the two roof columns.
- **Still open: BLD-12.** The belling precondition has no soils report behind it, and it
  gates the two augered piers. It is cited, not folded in.

- **Why `#1c1f24` and not the `#3a3d40` it started at.** An authored colour is
  an albedo. The viewer lights with 0.8 hemisphere + 0.9 key + 0.6 IBL, over
  unit irradiance, so a dark surface leaves the shader well above its albedo —
  `#3a3d40` arrived near `#525252` and read as generic grey.
- A gutter/downspout could only say "I am category gutter" until
  `ResolvedSolid.material` was added, which is why the eaves stayed mill grey
  while the rakes went black.
- The balcony's guards used to be `POST_WHITE_PAINT` too, until it was split
  off as `RAILING_DARK_METAL`. It was six pillars and eight knee braces until
  2026-09-03; the four corners are cast concrete now and the braces are gone
  (see the balcony structure passage below).

- **The balcony's structure: four cast columns, two wood posts, three glulam
  beams** (2026-09-03; `houses/catlin/notes/balcony_moment_columns.md` is the
  design, and it supersedes `superseded/balcony_lateral_bracing_design.md`).
  - The eight 2x6 knee braces and two E-W brace rails the corner columns
    replaced are deleted outright. This was the longest-running open item in
    `plans/TODO.md`, and it closed against metal rather than for concrete: no
    catalog metal moment base survived the search. The only stock base with a
    published base moment is Simpson's MPB66Z, for a WOOD post, and its
    wet-service cap (2,610 lb-ft, ESR-3050 Table A) is *below* the 2,502 lb-ft
    R301.5 guard case on one column before any wind.
  - **12", not 10", and cover is the whole reason.** ACI 318-19 §20.5.1.3's
    1-1/2" is a code minimum, not a hundred-year number; MnDOT uses 2.5-3" in
    the same deicing regime. 2" of cover on a #5 cage inside #3 ties needs a
    6-5/8" bar circle, which needs 12". Centred on a 12" wall the round is
    flush with both faces — no ledge to pond on, and BF3's 3" east leader keeps
    1-1/2" clear.
  - Exposure is class F3 + C2, not F2, and the mix must not be reused from the
    retired 20" column: deicing salt below and planter runoff above is external
    chloride on a freeze-thaw member. Bar is hot-dip galvanized — the owner's
    call over epoxy (delaminates) and stainless (4-6x cost, and an austenitic
    thermal coefficient that fights the concrete).
  - **The beam seat is cast to line, with no grout island**, because an exposed
    non-shrink grout island is a 10-20 year element, not air-entrained and
    sitting at the wettest point on the column. The shim pack (`SS316-SHIM-35`,
    priced at `CN-SG-STDF-*`) is a modelled, priced part since 2026-09-03, one
    per wood-on-concrete beam seat. **That follow-up closed on 2026-09-12, and
    not where it was expected to**: retyping `PT-SG-COL` on 2026-09-10 did not
    close it, it rode the island over to `PT-BW-RE`/`-RNE` at the north entry.
    `PIER_CONCRETE_12` says NO GROUT ISLAND now, and twelve seats house-wide
    carry the pack with none.
  - **The two centre pillars stay wood 6x6**, bearing directly on the porch
    framing through a ~9"-square plank cut-out — Trex says plainly that
    composite decking bears nothing, and the cut has to clear a 5-1/2" post
    plus the `L50Z` angle legs beside it — on a 3-ply bearing pack (the
    authored joist plus two full-length sisters) with squash blocks at the beam
    line. `PT-SG-BF2` moved north onto the deck, which is what let `PT-SG-FCOL`
    shrink from a 20" round to a 12" one, and then the last 3" onto the front
    beam axis itself, where it doubles as the `RL-SG-PORCH` south-leg guard
    post at x 18'-0". A `CCQ46SDS2.5` column cap closes the uplift path at each
    — a 3-1/2" beam on a 6x6 is the unequal-width case the PC6Z is not
    published for.
  - The porch joists crossing both beams since 2026-09-03 takes both bearing
    planes at `PT-SG-BF2` out of NDS §3.10.4's END case (d/c 0.76 -> 0.35)
    without moving the pillar. The composite sheet followed the framing, so the
    plank now ends 2-3/4" outboard of `RL-SG-PORCH`'s guard line — a deliberate
    setback, since the guard blocking sits in the bay north of the beam and a
    guard on the new edge would bolt into cantilevered tips.
  - **No standoff post base at either pillar.** The `ABU66SS` went on
    2026-09-03: every published value an ABU has is measured bearing on
    concrete through a 5/8" cast-in anchor (ESR-1622 §5.6 puts even that anchor
    outside its own scope), and the 1" standoff was cited to IRC R317.1.4,
    which governs wood on concrete. Neither pillar has stood on concrete since.
    Five elements for two pillars, ~$25 the lot, 1,408 lbf at BR2 and 1,033 lbf
    at BF2 wet-derated against a hand-worked ~285 lb net uplift. An inverted
    `CCQ4.62-5.50SDS` cap stood here for one day and could not be built: at BF2
    the rim, joist tips, beam axis and post centre are one line, and at BR2 the
    squash blocks occupy the bays its side plates would hang in — and it was
    ~20x the demand. The bearing that replaced the ABU is graded, oracled in
    `notes/centre_pillar_bearing.md` — at `plies=1` and against a DRY Fc-perp
    both pillars were over, at 0 FAIL, until that calculation existed.
  - **DF-L, not SPF, and the species is a connector requirement.** ESR-2604
    §3.2.2, ESR-2330 §3.2.2, ESR-2105 §3.5.2 and ESR-3096 §3.2.2 are the same
    sentence — SG >= 0.50 at MC <= 19%. At SPF 0.42 nothing at either end of
    these two posts had a published value — the `CCQ46SDS2.5` cap on top
    included. DF-L at 0.50 fixes both ends for ~$180-450 of lumber. The clause
    being family-wide is why that call survived four base parts in one day:
    only the citation moves. Both reports' §4.1 send wet service to the NDS
    factor, so C_M 0.70 is already inside the recorded values — do not derate
    again. A `DTT2Z` stood here for part of 2026-09-03 and was superseded
    unbuilt — one-sided, no lateral value, and it did not touch the species
    problem.
  - The three beams are engineered items (`deck_beam/BM-SG-BL*`) because
    R507.5(1) publishes sawn plies only.
  - **The front row did not move when the corners changed.** A 12" column's top
    runs 3-1/4" past the beam end there, and that is a concrete top with a wash
    and a drip lip, not the exposed end grain the 2-3/4" offset was written
    for. Re-solving the row would move the deck edge, the fascia, the drip, the
    gutter and `BALCONY_FRONT_AXIS_Y_FT`.
  - **The fallback, written down:** New Castle Steel's stock HDG 6x6x3/16" post
    with a welded base plate (~$458/10') if forming and caging four tall tubes
    proves too much labour. Its base still needs a fabricated saddle on a 12"
    wall top, which is a shop drawing nobody has made.

- **Guards.** Williams Architectural Products, ICC-ES ESR-3485, 42" black
  (Menards; Eagan MN, the Ultralox factory), with Fortress Al13 Home as the
  alternate — the same alloys and coating as Trex Signature at ~$30-45/LF
  material against $72-98.
  - `RL-SG-PORCH`'s west and east legs run along 12" concrete wall tops, which
    take ESR-3485's four 1/4" x 3" baseplate anchors directly and buy no
    bracket kit. Its south leg has no wall under it, so those posts bolt
    through the plank into blocking in the joist bay north of the beam — never
    through `TR-SG-CAP-FRW/FRE` and its butyl, which is the dielectric between
    an aluminium cap and copper-treated framing.
  - `RL-SG-BALCONY` staying fascia-mounted is a roofing decision:
    `FS-SG-BALCONY`'s aluminium plank is the porch roof and has carried no
    penetrations since the heat pumps went to grade; surface posts would put
    ~36 holes through the only waterproof plane here. Brackets through-bolt the
    PVC fascia and the 2x8 rim per Ultralox's own instructions (four 5/16" x 4"
    bolts, nuts on the rim's inside face), landing in rim blocking authored in
    `FS-SG-BALCONY.reinforcements`.

- **The veneer stands on a grade beam, not on the house footing** (2026-09-05).
  `W-B-BRICK` is 129 SF of masonry exposed on both faces at the bottom of an
  open court, so it runs at outdoor temperature all winter. It used to bear on
  `FT-B-BRICK`, a 10"x5" plinth cast on `FT-B-S2`/`FT-B-S3`'s own projecting
  toe — putting that cold in series with the footings whose underside is level
  with the court floor and whose only frost protection is the R403.3 wings. It
  now bears on `W-SG-BRKBM`, a 12" x 17-3/4" beam spanning the court's 19'-0"
  between `W-SG-W1` and `W-SG-E1`. Basis: `notes/sunken_garden_veneer_beam.md`.
  - **The break was ordered twice and placed never, and that is the lesson.**
    `FT-B-BRICK` carried `assembly="FOOTING_FPSF_20"`, whose 2" `xps-bearing`
    layer *did* bill — 16.0 SF through `takeoff/envelope.py`'s
    `_LAYERED_SOLID_SCOPES` — while `FB-B-BRICK` dug a 2" `undercut` for that
    same 2" of space which billed as 0.1 cy of washed crushed stone, with
    `cast_foam_in_aggregate=True` beside it carrying no thickness, no material
    and no R-value. A `Footing` resolves to ONE extruded blob, so neither claim
    ever had a polygon. One order of foam and one order of stone for one gap
    sat at 0 FAIL for a fortnight.
  - **A better bed was not available — the geometry says so.** The wythe sits
    inside the footings' 10" toe, and any separate pour bearing on soil has to
    stay outside the 45° line off their bearing edge, at y = -12.76". That
    pushes the brick to -15.95" and opens an 11.9" slot to the house: a
    19-ft-long, 11.5-ft-deep snow trap with no way to reach the bottom. A beam
    that spans needs no soil bearing, so that constraint does not apply — which
    is the whole reason this shape was chosen and the reason the gap can be 6".
  - **It reinforces nothing, and do not let anyone say it does.** The tempting
    story is that a beam closing the court's north end props the side walls. It
    does not: `W-SG-W1`/`E1` are already restrained top and bottom (porch beams
    pocketed in HUCQ410-SDS hangers, the deck diaphragm, the garden slab at
    their feet) and PASS `structural.foundation_unbalanced_fill` on the last
    published row of IRC Table R404.1.2(8). This beam earns its ~1.05 cy on the
    thermal argument alone.
  - **The 2" board is a `Layer`, on a wall, and the face is asserted.** A
    wall's layers resolve to real polygons on real faces in a stated order,
    which a Footing's do not — that is the whole reason it moved here. The face
    is not reliable on its own: the beam is its own open wall-graph chain, so
    it takes the fallback outward sign, and sign x layer-order decides whether
    the board builds north or south. Authored the wrong way the concrete lands
    hard against `FT-B-S2/S3` and looks perfect in every view.
  - **`FT-B-S2`/`FT-B-S3` gave up 2" of south toe, by `offset` and not by
    width.** The strips keep all 20" of bearing and simply sit further under
    the house; since they carry a 7-1/4" curb and three storeys of framed wall
    standing at y = 0..+9-1/2", moving toward the load *reduces* the
    eccentricity they already had.
  - **The wythe moved 4-1/2" south and the reveals did not move at all.** On
    2026-09-04 the 6" was taken entirely in `BASEMENT_BRICK_VENEER`'s `air-gap`
    thickness with the nodes held still; on 2026-09-05 the EPS moved the
    backup's face and `N-B-BRICK-W`/`-E` followed it to -8.05" while `air-gap`
    came down to 2", the opposite bookkeeping. Either way the invariant is the
    brick's own y, which the beam fixes. The reveals are safe under both
    because `AO-B-BRICK-WIN`/`-DOOR` are placed `from_node` along the wall axis
    — a y-move leaves them concentric and `integrity.reveal_concentric` still
    passes. `N-B-BRICK-E` did have to come in from 28'-0" to 27'-6": 28'-0" is
    `W-SG-E1`'s axis, and the move walked the wythe's east 6" *inside* that
    retaining wall — 4.25 SF of brick billed into solid concrete, at 0 FAIL,
    because nothing grades masonry against a pour.
  - **2" of EPS went into that cavity 2026-09-05, and it is on the backup wall,
    not in `BASEMENT_BRICK_VENEER`.** The 6" is fixed — the beam's north face
    cannot pass -10" — so the only question was how to split it, and it is now
    2" EPS + 4" of drained air. The foam is a layer of
    `_GARDEN_CURB_CORE`/`_GARDEN_FRAMED_OUTBOARD`, the two outboard tuples the
    four backup walls share and nothing else uses, so the blast radius is
    exactly those four walls. Putting it in the veneer's own stack would have
    been worse than untidy: `code.energy_prescriptive` grades one assembly at a
    time, so foam parked there earns the wall no R and the check keeps reading
    R-37.0. It reads R-45.0 now (R-58.4 sauna, R-29.3/R-43.3 curbs), each
    exactly +8.0.
    - **The energy is a rounding error and is not the reason.** The backup was
      already R-37/R-50 framed, not the R-21.5 a `BASEMENT_8` reading suggests
      — about $2/year at 124.9 SF. The $250-487 buys a *designable anchor*: the
      beam already forced a ~10" brick-to-stud reach, and 6" of that was
      unbraced air. Now 6" is foam and 4" is cavity. The anchor is still
      engineered — see the note, §5.1.
    - **EPS and not more XPS, deliberately.** The stack is already 4" XPS plus
      the 60-mil self-adhered membrane at 0.05 perm and can only dry inward
      (the "~0.13 perm" this entry claimed until 2026-09-12 was a guess about a
      layer that was in fact modelled as 54-perm housewrap); EPS at ~2 perms over
      2" adds R without adding a second vapour shutter and lets the wall dry
      out into the vented cavity. It also beats XPS in long-term ground
      contact, and this run's foot is in a court that can pond.
    - **`IRC R703.15`'s 4" foam limit does not govern here, and the trap is
      real**, because the cost-options study §6 kills a different foam swap in
      this house on exactly that limit — and this wall now carries 6". R703.15
      covers cladding whose dead weight hangs on a fastener in bending, and it
      explicitly excepts anchored masonry veneer to R703.8. This wythe stands
      on the beam; its anchors take wind only.
    - **2" and not 4", and nothing graded either bound.** 4" was built first
      and sat at 0 FAIL. It was wrong twice over. (a) `EXT_2X6` stands on this
      wall's seat with its cladding face at -7.25"; 4" put the basement's face
      at -8.05", 0.8" proud of the wall above, turning the Z-flashing lap that
      the basement skin is supposed to tuck under into an upward-facing ledge.
      2" lands at -6.05", a 1.2" setback. (b) `resolve/stacking.py` fires
      `stack_width_change` on |total thickness| against a 0.5" `_TOL`, so any
      thickness added here reshuffles which junctions get a detail drawn: 4"
      pushed `GARDEN_CURB_6` inside the tolerance and 3" pushed
      `GARDEN_FRAMED_2X6` inside it, each silently deleting a live junction's
      drawing. 2" is the only purely additive value — every HEAD golden
      survives and the two sauna walls gain the detail they now warrant. The
      golden SET drift is what caught this; no check did.
    - **`eps:2.0` is a new price key, for labour not thickness.** 2" is what
      the bare `eps` row was already researched at, so the material rate
      carries across untouched; what does not is open-wall CI labour. This
      board is set in a slot behind a wythe laid after it, held by the veneer
      anchors, its bottom course worked out of an 11-1/2 ft hole: $1.10-2.10.
  - **Do not anchor the wythe to `W-SG-W1`/`W-SG-E1` to cut the anchor count.**
    It cannot carry: unreinforced 3-5/8" brick spanning 18'-8" horizontally
    runs ~400 psi of flexural tension at 20 psf against ~50 psi allowable
    parallel to the bed joints. And it is the wrong detail regardless — brick
    grows, concrete shrinks, and BIA TN 18 puts ~0.15" of movement across that
    run. Those two ends want a soft joint, not an anchor.
  - **Two engine bugs fell out of this and are fixed.**
    `local_grade_elevation_m` sheltered a footing whose CENTROID sat inside the
    heated slab, so trimming a perimeter toe 2" walked it over the line and
    turned 3/4" of frost cover into a reported 83" — whole-polygon containment
    now. And `_exterior_shells_by_storey` filled every interior ring, which was
    invisible only while the court was a *disjoint* polygon; the beam connects
    it to the house, and 610 sf of open sky became basement floor area until
    holes over an open excavation floor were kept.

### The veneer beam's deflection: ℓ/600, and paying for it with fixity (2026-09-22)

The record reached OK on 2026-09-21 governed by deflection at **0.994** — ACI 318-19 Table
24.2.2's ℓ/480 on a simple span. A structural reviewer's second pass made two points about
that number and both were right.

**The limit was the wrong one.** TMS 402-22 **§13.1.2.3** puts ℓ/600 on *any* horizontally
spanning member supporting veneer, not only on a masonry beam. The note had cited the 2016
edition's §5.2.1.4.2, which sits inside a masonry-beam clause, and printed the comparison as
NOT GRADED rather than choose — an honest dodge while the scope was arguable, and the 2022
renumbering ends the argument. At ℓ/600 = 0.390" the simple span reads **1.242, OVER**.

**And a 0.99 is not a design, it is a coincidence.** Even at ℓ/480 the margin was 0.3% of a
number built out of Ec, Icr and a creep multiplier, none of which is known to three figures.

What closes it was already designed and was being thrown away: the beam is cast monolithic
with `W-SG-W1`/`W-SG-E1` in `AN-SG-PLACEMENTS` placement 2 (settled 2026-09-14), and §6c's
torsion argument has always leaned on those fixed ends. §6d credited none of it, because "no
end fixity is credited" is the conservative sentence for a *strength* row and nobody had
asked whether it was the right sentence for a *serviceability* one.

**The model is one scalar.** Equal rotational springs, symmetric UDL, α in `M_end = α wL²/12`;
`Δ = wL⁴(5 − 4α)/(384 E Ie)` and `Ie,avg = 0.70 Ie,mid + 0.30 Ie,end` (ACI §24.2.3.6). The
elastic estimate on the stingiest reading available — wall above the joint only, far end
pinned, b_eff the beam's own 12" rather than the 36" the moment really spreads over, gross
section — is `k_θ = 3EI_w/h = 2.04e8 lb-in/rad`, **α = 0.514**. **0.25 is claimed**, a 2:1
derate, reading **0.464**: 2.7× the fixity the limit needs, and below the α = 0.344 where the
beam would read uncracked at service, so none of the credit rests on staying uncracked.

**The rule that makes an authored stiffness safe to read at all: SERVICEABILITY ONLY.**
Midspan flexure stays graded at α = 0 (0.555), so a joint softer than claimed costs
deflection and nothing else. An `end_restraint` can never make a beam pass in strength, which
is the failure mode of every "assume partial fixity" argument. It is a field on the model
(`EndRestraint`) rather than a constant in the calc for the same reason the seal register is
a file: the claim is a judgement and it has to be visible, derated and revocable. Strip it and
`test_the_fixity_credit_is_never_assumed` shows 1.242 again.

**What the fixity adds is graded, including against the claim's own optimism.** The end moment
has to go somewhere, and where it goes is a wall with no bar crossing that joint in flexure —
so it is graded as structural **plain** concrete over `b_eff = b + 2t` = 36" (ACI Table
14.5.2.1, `Mn = 5λ√f'c·Sm` in inch-pound units, φ 0.60; the 0.42λ√f'c seen in summaries is the
SI form, and the US coefficient was confirmed before the row was printed, because if the text
had read otherwise the wall would have needed reinforcing over that band). 5,621 ft-lb against
15,273: **0.368**. The row also prints the demand at the **full elastic** α — 11,557 ft-lb,
0.757 — which is the point of the derate being conservative in one direction only: the beam is
credited with the soft joint and the wall is checked against the stiff one, so `#6 @ 38"` is
not asked to change and the derate spends nobody else's capacity.

**The governing row moved, and to somewhere more interesting.** With deflection at 0.464 the
record is governed by §6e's hooked development of the top row, **0.790** — 7.11" of hook in
9.00" of wall, and that only because two #4 confining ties per end buy ψr 1.0. The beam's own
section is comfortable everywhere. That is a better thing to be held by than a creep
multiplier, and it is a thing a drawing can protect.

**Three details left prose and became rows** in the same pass: the dowels' `projection` past
the footing joint (30", making the bar a clean 8'-0" stock length with its 66" embedment,
against a 27.58" class B lap — 0.919, and it had been printed against nothing), the hoops'
`tie_hook_degrees` (135 — these hoops ARE the torsion steel, so ACI §25.7.1.3/.6 require it,
and an unstated angle is now a missing input rather than a silent assumption), and the east
**soft joint**: `N-B-BRICK-E` moved 3/8" west off `W-SG-E1`'s clear face. §5.1 has required a
sealant joint over compressible filler at both ends since the wythe was drawn, and the east
end had 0.00" to put one in — the west end had 4". Nothing grades a wythe's end restraint, so
the model is still silent about the filler; what changed is that the geometry no longer
contradicts the note. It costs 0.3 SF of brick.


## Sunken garden court

### Soakaway beds, a court area drain, the sump into the rain garden (2026-09-22)

The court's drainage was awkward to build and bought little: a 5'x6' fabric-wrapped shaft
(`DRW-SG-MAIN`) sunk to -19'-7 7/16", two leads trenched through clay under the field, and a
field lateral diving 28" in 10' to the well's top, drawn as 28 stepped trench pieces. About
47 cf of voids and 20 sf of infiltrating bottom — against ~500 sf of bed stone already in
the hole. Snowmelt onto a frozen field had no way into the stone at all, and the sump's
"daylight" discharge had no pipe behind it. Owner decisions:

1. **Delete** `DRW-SG-MAIN` and `FD-SG-LEAD-W`/`-E` (uids spent, listed in `params/sunken_garden.py`).
2. **A 12" "allowed to flood" soakaway course** of the same #57 below the 42" drained ASCE 32
   section, under `FB-SG-W2`/`E2`/`S`/`ARCH` only, all bottoming at -14'-7 7/16". W1/E1 abut
   the house footings and stay 42" drained-only, which keeps flood water ~10'+ from the
   basement; the dig steps 12" at y = -11'-0". The course is **never frost section**
   (`FootingBedding.soakaway_depth`; `z0_m` keeps meaning the drained bottom).
3. **Snowmelt governs, with 48 h of infiltration credited** because a melt is slow:

   | line | working | cf |
   |---|---|---|
   | course voids | 388 sf (union of the four beds) x 1.0 ft x 0.40 | 155 |
   | infiltration | 388 sf x 0.06 in/hr x 48 h / 12 (MPCA HSG D, presumed) | 93 |
   | **held** | | **249** |
   | design melt | 50 psf / 62.4 pcf x 278 sf of open court (17' x 16'-4") | 222 |

   `drainage.soakaway_storage` PASSES it (`notes/court_soakaway_storage.md`). 18" only if the
   credit turns out unrealistic.
4. **`AD-SG-COURT`**: a 12" grate in the rim slab just north of `W-SG-ARCH`, under the balcony,
   1" clear of the beam, at x=20' since 2026-09-24 (it was 2' off the old x=18' overflow line); a solid 4" riser into
   `FB-SG-ARCH`'s stone (bed widened 24" -> 36" for a 12" strip north of the beam), letting go
   at -163 7/16", 12" below frost. Passive, no heat trace.
5. **`drainage.soakaway_storage`**, advisory, new in the engine.
6. **The sump pumps into `RG-W-BASIN`** through `PR-B-SUMP-DISCH` (1 1/2" PVC Sch 40,
   `PipeSystem.SUMP_DISCHARGE`), sleeved through `W-B-W1`, wyed into `TR-RF-LEADER-W`'s
   extension riser at -1'-10"; check valve and ice guard on the pump. The daylight-outlet
   allowance was re-scoped the same day so the line is not billed twice.

Unchanged: the one-tie, one-invert bridge (decision 6, -127 7/16") — it now spills to
`FB-SG-ARCH` — and the frost claim. #57 bedding +17.9 cy (78.6 -> 96.4); net of the well's
4.4 cy the house buys ~13.5 cy more stone.

**Residual risks, recorded rather than solved:**
- **The drained frost section floods before relief.** The -127 7/16" lip sits 36" inside the
  42" section; it cannot go lower by gravity, and it is pre-existing. `soakaway_storage`'s
  second finding states it as an UNKNOWN.
- **Winter.** The shared leader extension is 6-10" down; it freezes, the ice guard spills at
  the foundation foot, and that water can recirculate to the perimeter tile and the pump.
- **`RG-W-BASIN`**: 2.6 cf of margin on roof water alone, and it now takes pumped groundwater
  (including the court's relief through the bridge). It overflows to daylight.
- **Presumed soil.** The rate is presumed, like the soil class; a soils report closes it, and
  so does the 18" fallback.
- **Flat court.** No fall to the grate is modelled, and the basin can ice.
- **Chlorides** now pool under the reinforced footings rather than in a separate well — the
  F3/C2 argument gets stronger (free-body note, updated).
- **Deeper excavation** to ~-15' under four beds: shoring grows.
- **Pre-existing, verify:** `SM-B-RADON`'s pit laps `W-B-W1`/`W-B-N4`'s footprint in plan,
  which nothing grades.

### The court beds run no pipe (2026-09-23)

The six court beds each carried a derived 4" socked tile ring, 1" above a flat bed floor, in
42" of washed #57 draining into a 12" soakaway course. Owner: a pipe inside open-graded stone
adds nothing the stone does not already do, and the ring never had a fall, so the same head
that drove the pipe drives the stone. All six went `drain_tile=False`; W1/E1, which have no
course, name the bed they abut (`FootingBedding.discharge_ref`, new). About 258 LF of tile left
the takeoff, and the field underdrain `FD-SG-FIELD` stayed.
- **The frost credit had to learn it.** `structural.frost_depth` counted the ASCE 32 section
  only where `drain_tile` was set, and `stone_bodies` only tiled beds; dropping the tiles alone
  read five UNKNOWNs and three `network_fallback` FAILs. The "well-drained" half is now read
  off the model (`drainage_network.drainage_evidence`): a tile, the bed's own course, or
  continuous stone into a named soakaway bed.
- **Rate, by hand**: `notes/court_soakaway_storage.md` §7 — Dupuit through W1 at FHWA's
  1,000 ft/day floor carries ~2x a generous melt bound at a 6" mound.

### The overflow moved to W1's west heel, and it was never one invert (2026-09-23)

`FD-SG-OVERFLOW` ran 13' down the court's centreline from the field, sleeved through
`W-SG-ARCH` (`SP-`/`PR-SG-ARCH-OVERFLOW`, now retired), to FB-B-S2/S3's bedding. With the
court beds pipeless, W1's stone is the court's body and reaches the closure break, so the leg
became a 12" level link on W1's heel (x 7'-0") into FB-B-S1's bedding, and the relief lip moved
from ARCH to W1. Owner's choice over a dedicated pit-to-court pipe.
- **The "one tie, one invert" was false and still is.** No pipe leaves `SM-B-RADON` at
  -127 7/16": both ways run through the house footing tile (bed floor -124 7/16", pit inlet
  -123 7/16"), so the tile surcharges 3-4" before relief. The pit's `overflow_invert` now
  states its inlet, the level it really relieves at. The court's lip stays at the field
  profile's underside, so it never backs into the field's gravel.
- **The trench is also a radon air path** (sub-slab stone → court stone → `AD-SG-COURT`'s
  grate). Accepted for now; both are open in `plans/TODO.md`, and the fix is one solid pipe
  from the pit with a water-sealed dip tube.
- `mep.run_in_slab`'s last suppression (the beam pipe clipping `SL-SG-FIELD`) went with it.

### The court went 17'-0" so both decks span wall to wall, and the centre line went (2026-09-22)

The court was 19'-0" clear only so the balcony's centre pillars could sit on a 10' grid. At
17'-0" the side-wall axes are 18'-0" apart, which is exactly what IRC Table R507.6 lets a
southern pine 2x12 at 12" o.c. span (the engine read only the redwood row, 17'-5", until
this pass; `JoistSpec.species` picks the row). So the whole centre support line is
retired: both cast columns and their pads, the four porch beams, both wood pillars,
`BM-SG-BLC`, the pillar chases and the beam caps. Spent uids are listed in
`params/sunken_garden.py`.

- **Balcony:** joists on top of `BM-SG-BLW`/`-BLE` at 18'-0" axis to axis — 18.00' against
  18.00', at the limit and not past it. 9" overhang each side, 19'-6" of deck = 39 AridDek
  boards. Ties authored (owner): `H10ASS` at every crossing, `H2.5ASS` on each beam's end
  joists. The edge glulams now carry their own strip (half the bay plus the overhang,
  9.75'), d/c 0.57, where the old rule would have loaded them with the full 18'.
- **Porch:** two treated 2x12 ledgers on the side walls' court faces, joists hung on derived
  `LUS210Z` (Simpson publishes no LUS212; the 2x12 rows list the LUS210), 16'-9" face to face.
  On concrete DCA6 leaves ledger anchor spacing to the anchor maker, so `structural.deck_ledger`
  is UNKNOWN until that table is quoted — an open item, not a failure.
- **Snow:** the owner states 35 psf on these decks (MN roof snow). R507.6 is 40 psf live with
  snow not concurrent, so the table governs (`preferences.toml [structural] deck_snow_psf`).
- **What moved with the walls:** the basement's N-B-S1/S3 split nodes 1'-0" in, the sauna
  1'-0" narrower from the west (owner: shrink, not shift — its east wall is the x=18'
  bearing line and D-B-SUNKEN starts at 18'-10"), the brick's ends and soft joints, the
  spa feed and disconnects, the HP2 pad and stand, the stair pad, the two court spots, and
  `W-B-BRICK`'s top (-8" -> -13 1/3", under the 2x12 soffit). The balcony hydrant did NOT
  move: its only free bay on W-S-S1 is 7'-4", 11" outside the new deck edge, because
  WIN-S-PLANT2 starts at 8'-1".
- **Revert:** this pass is one house commit; `git revert` it. The engine commits before it
  (species rows, the snow gate, edge-beam tributary, ledgers, extra joist lines) stay.

**Follow-up (2026-09-22, late) — the ledger is closed and the permit print opens.**

- **Anchors:** 9 Type 316 Titen HD `THD50600H6SS` per ledger (18), graded PASS on Simpson
  letter L-A-THDSSLDGR23 through `Beam.published_span` (19" allowed, widest gap 1.08'). Rows
  alternate 3 1/8" / 8 1/8" down, 5" apart (the letter's fn 2 wants 3"-5"). Each ledger runs
  2" past its end joists.
- **Hangers (owner):** stainless `LUS210SS`, 20, authored as two JOIST_HANGER spec connectors
  (`CN-SG-LUS-LDGW`/`-LDGE`) instead of derived `LUS210Z`.
- **End joists (owner):** both joist fields inset 3/4" at the carrier ends so the end joists sit
  flush with the ledger/beam ends; the plank keeps its outline via `subfloor_outline` (the
  porch's stops at the wall wash faces, 1/8" inside the pour).
- **H10ASS** carries allowables (1,040/565/285 lb with SCNR ring-shank nails, C-C-2026 p.300
  fn 10).
- **Analytical export:** a column top under a continuous beam hinges in the beam's plane.
- **Snow:** the review's ground-snow objection does not apply in MN. MN Rule 1309.0507 rewrites
  R507.6's footnotes to "Live load = 40 psf", dropping the IRC's ground-snow gate, so the
  site's 50 psf ground snow is not the test; the owner's 35 psf is.

### The thermal break, bases 5 → 6 → 7: the board was never the problem (2026-09-22)

Three revisions in two days, and each one moved the question further from the product and
closer to the SEQUENCE. Worth keeping because the first two look like design work and the
third is the one that closed it.

**Basis 5 (2026-09-21)** deleted the 24 GFRP dowels: a pure isolation joint, four
`IsolationBoard`s, nothing crossing. That retired five rows no board product reaches and left
the real one standing — a 2.5" XPS board is stiff enough that the court's summer growth
arrives at the house as a thrust the house was never designed for.

**Basis 6 (same day)** answered the demand properly: a neutral point (the court cannot push
harder than its own base friction and its retained soil), the stems' drying-shrinkage credit,
the house's REAL lateral path through `SL-B-FLOOR` instead of one isolated 20" footing strip,
and — the honest addition — the POUR LOCK-IN: a board that is a form face keeps its
fresh-concrete squeeze for good, 54,105 lb of it. It came out OVER on three rows (slab edge
4.14, global sliding 1.21, beam board 1.24) and the five findings went into `preferences.toml`
as one numbered debt. **That debt was the last thing holding the draft permit print shut** —
a suppression leaves a blocking line UNKNOWN, which blocks exactly as a FAIL does.

**Basis 7 (2026-09-22, owner)** took the two options §11i had costed, together, and neither is
a product change:

1. **Form and strip the court's end faces.** Every board sits in a greased, pull-rodded
   blockout that is stripped before the board goes in, so no board is a form face and nothing
   is locked in. The veneer beam's board was 41,162 lb of that 54,105 — 76% of the prize sits
   in one blockout, pulled up out of the bedding-stone side.
2. **State the slab edge's grade.** `SL-B-FLOOR`'s 1" perimeter break was graded at the
   lowest type ASTM C578 admits (Type X, 15 psi) because the model never said what it was.
   Saying it — FOAMULAR 400, Type VI, 40 psi, modulus 1,800 published — is not a purchase
   change at the garage (already 40 psi for wheel loads) and turns 1.966 into 0.737.

Both are needed: with the boards stripped but the grade unstated the edge reads 1.966; with
the grade stated but the boards cast against it reads 1.553. `haus print houses/catlin` opens
here, and `test_thermal_break.py` ablates each decision so neither can be quietly undone.

**What is NOT decided.** The sheet's sustained-load rule (dead load ≤ 1/3 of rating, 13.3 psi
→ 2.21) is printed on every record and deliberately not graded: it guards a board against
creep under a load it holds forever, and this thrust is an imposed deformation, which creep
relieves rather than grows. ~~Open owner decision: FOAMULAR 1000~~ — **DECIDED 2026-09-22
(basis 8, free body §11k): FOAMULAR NGX 1000**, and the rule is now GRADED at 0.885, the
exemption retired. Two things the entry above did not know: 1000 is not made 1" (1.5" is its
thinnest, so the board thickens and three SL-B-FLOOR detail goldens move 0.5"), and the garage
edge therefore keeps its own 1" FOAMULAR 400. The graded row also goes over earlier in the E
band than bearing did — at ~x1.2 of the closure boards' estimated 525 psi.

**Then designed out (basis 9, §11l, owner 2026-09-22):** "this has been a constant problem that
swapping materials hasn't been able to solve." It couldn't: the thrust is an imposed
displacement through springs, and a stronger foam is a stiffer one. Every board now carries 1/2"
of closed-cell EPDM sponge whose ASTM D1056 sheet publishes a MAXIMUM (3.5 psi at 25%), and the
court's largest closure strains it 10.6%. Graded at that cap: 28,807 lb, floor line 0.786
governing, the 1/3 rule 0.469, and no row moves across E 350-1,050. The owner's own candidate —
deepen W-SG-BRKBM into a soil key — was worked first and set aside: rigid-plastic it needs a key
to 12.65' below grade (14.6' on class 5), and elastically the presumed soil (n_h 8.10 pci) is ~8x
softer than the boards, so the house keeps ~89% of the thrust and E stays in the verdict.

**The residual risk is a field one and it is carried in three places**, because the engine can
state a sequence and cannot enforce it: `AN-SG-BLOCKOUTS` on the drawing, the `boards`
checkpoint on the walls visit in `tasks.toml`, and the owner's `break_blockouts_stripped` hold
in `inspections.toml`. A crew that casts one board against a pour puts the house back over,
and nothing downstream would notice.

### The two centre pillars came back down onto concrete, and a register entry closed (2026-09-14)

`haus engineering houses/catlin` listed `post_bearing/PT-SG-BF2` and `post_bearing/PT-SG-BR2`
— wood-on-wood Fc-perp crushing under a 6x6 carrying a third of a balcony. The question was
real, the calculation was right, and **the question only existed because the pillars stood on
framing**. `engineering/post_bearing.py` enumerates on exactly one predicate — a `Post` whose
`supported_by` names a `FloorSystem` — so both records leave the moment those two name a post
instead. Register 37 → 35, and `structural.deck_post_bearing` now reports NOT_APPLICABLE,
earned: "37 post(s) resolve, all of them on a pad, a footing, a wall, or inside one".

**This reverses the 2026-09-03 decision, and the thing that makes it affordable is the
hangers.** That entry moved `PT-SG-BF2` off `PT-SG-FCOL`'s top because standing on the column
made the pillar 19 1/2" longer than its five neighbours and forced that column to a 20" round
— one pour had to span from the beams' north face to the pillar's south face. It does not have
to any more: **the four porch beams hang off the pillars' east and west faces** on `HU212-3`
face-mount hangers instead of being seated beside them, so each column carries a pillar and
nothing else and both stay 12" round. `HU212-3` rather than `HUC212-3` — the HUC is the
concrete part, its published loads are Titen-into-a-pour loads, and its one advantage is a
concealed flange a 5 1/2" post has nowhere to host.

`PT-SG-BR2` moved 3" north onto the column axis with it. Its `_REAR_PILLAR_SOUTH_OF_COL_IN`
offset bought one thing — keeping a deck-borne pillar out of `cantilever.py::_band`'s epsilon
— and that pillar is not deck-borne any more. What the offset would have COST on concrete is
real: a 5 1/2" post centred 3" off a 12" round puts two corners 3/8" outside the pour.

Three things had to be built for it, and each is a fact the model did not hold before:

* **A framed chase at each pillar.** `FO-SG-BF2`/`-BR2`, 9" square, `CHASE`: the joist line at
  x=17'-10" is cut and headed, and the post passes up through it. (This said "headed off the
  two lines 16" either side" until 2026-09-15. The resolver frames the authored opening's own
  edges, so the trimmers stand at 17'-7 1/2"/18'-4 1/2" and each bears 4 1/2" on the beam
  below — a sleeve on the beam, which is the better detail and the reason the opening was not
  widened to match the sentence.) **No hanger on the post's north or south faces** — four connectors will not fit on a
  5 1/2" face, and the two beams already have the east and west. The porch joists' south
  oversail went 2 3/4" → 4 1/4" so the front rim band clears the pillar it used to run through.
* **A post is the WOOD, not the clear distance between its bearings.** `StructuralHardware`
  gained `bearing_standoff_in` / `seat_thickness_in` and `resolve/envelope.py::_resolve_post`
  insets the member from the parts a plan authors on it: the `ABU66SS`'s 1 3/16" standoff
  (Simpson's published 1" over the stirrup's own 7 ga base plate) off the bottom, the
  `CCQ46SDS2.5`'s 7 ga seat off the top. That is 1 3/8" a mill does not cut, a take-off should
  not bill and IRC Table R507.4 does not cap. It moves every ABU-based post in the house.
* **The drainage fall became the authored number.** `SPEC.rear_pillar_rise_in = 2.0` is retired
  for `SPEC.balcony_fall_in_per_ft = 0.25` — 1/4" per foot, the trade standard for a walking
  deck and twice AridDek's published minimum, where the flat 2" worked out to 0.27 in/ft over
  this run. A slope survives a bearing row moving; a rise does not.

**What the change buys is a PRESCRIPTIVE read, not silence.** Both pillars are now graded by
`structural.deck_post_size` against IRC Table R507.4 — a 6x6 at 48.3 ft² tributary, capped at
10'-0" — and pass at 9.99' and 9.83'. `PT-SG-BR2` has **5/32"**, so raising the fall again
spends it at 1/64" of post per 1/64 in/ft. catlin holds 0 FAIL.

The deck-borne arrangement is kept in place and referenced by nothing, the `EXT_2X6_SWINBURNE`
convention: `_DECK_BORNE_PILLAR_BEARINGS`, `_DECK_BORNE_PILLAR_REINFORCEMENTS` (the two 3-ply
packs) and `_DECK_BORNE_BASE_TIE` (the five-part `MSTA12Z` + `L50Z` tie). The 2026-09-03 block
above them is verbatim. `notes/centre_pillar_bearing.md` stays on disk and un-archived — a
registered kind must name a live note, and the arithmetic is what the check would use the day
a post stands on framing again; `notes/balcony_differential_movement.md` §6 is voided, because
its cross-grain shrinkage argument has no cross-grain path left.

**First pass — the court went back to one flush surface (2026-09-05).** It had been dropped
7 1/4" on 2026-09-03 as a flood step, which put four elevations into a 19' court: the court
itself, a 23.7 sf stoop a riser above it, `W-SG-ARCH` standing 3 3/4" proud as a mow strip,
and the veneer beam. The owner called it back to one flush plane.

- The trade taken: water now climbs 7 1/4" to the threshold instead of 14 1/2" — 298 cf of
  ponding over the court rather than 597, against ~177 cf of direct 100-year/24-hour rain, so
  about 1.7x where it had been 3.4x with the drywell assumed fully failed. (All three volumes
  scale with the court's plan area and fell when it shortened to 26'-0" on 2026-09-10; the
  1.7x and the 3.4x do not move, because both terms of each scale together.) The case to watch
  is not summer rain but snowmelt over a frozen grate, where `DRW-SG-MAIN` contributes
  nothing by definition — the 7 1/4" curb is the entire dam.
- 7 1/4" was not a preference; it was the ceiling. R311.3.2 allows one riser of 7 3/4"
  (`_MAX_NONREQUIRED_STEP_DOWN`) at a non-required, inward-swinging door. A lower court needs
  a landing — which is exactly what `SL-SG-STOOP` had been, for two days, before it was
  retired (uid `SGS503AAAA`, never reuse). `code.R311_3_exterior_landing` now reads
  "D-B-SUNKEN lands on SL-SG-FLOOR, 7.3" below the threshold".
- `W-SG-ARCH` did not move: it carries Pu 62,051 lb and closes the walls' loop before
  backfill, and dropping its top to the rim underside gives phi-Pn 60,712, d/c 1.02. Its top
  and `_rim_underside_in` are now the same expression, so the rim bears on it, and
  `FO-SG-ARCH` retired along with the stoop. `W-SG-BRKBM`, by contrast, carries nothing
  structural — it is the veneer's thermal foundation only.
- Two values had been pinned rather than left to follow the court up; one was un-pinned.
  - `_pier_bell_bottom_ft` was pinned for a day, then made derived again (owner's call, later
    the same day, 2026-09-05): `(_court_top_in - frost_depth_in) / 12`, giving both bells 42"
    of cover rather than the 49 1/4" the pin had left them with. The pin's argument — saving
    0.1 cy of shaft against re-opening every hand-worked term in
    `notes/sunken_garden_piers.md` — was real but was overruled: a pinned literal is exactly
    what silently drifts the next time the court moves, which is how it reached 49 1/4" in the
    first place. The note and both pier test modules were reworked; shafts came back to
    128.1875", what they had been before the flood step.
  - `_veneer_beam_bottom` had been the garden slab's underside — flush, that gives a 10 1/2"
    beam over a 19'-0" span, under ACI 318-19 Table 9.3.1.1's L/16 = 14 1/4" minimum depth.
    It was held instead at -120 3/16" so the graded 17 3/4" section survives; the beam is
    simply buried. This one stays held.
- Frost got quietly better: `FT-B-S2`/`S3`'s cover below `SL-SG-FLOOR` went from 1" to 8". The
  R403.3 wings still do the work, but no longer on a fingernail.
- `plan/site.py`'s two garden spot elevations had to follow, -9'-8 11/16" → -9'-1 7/16". The
  comment beside them claiming "nothing structural reads spot elevations — they are drafting
  annotation" was false: `engineering/balcony_wind.ground_below_ft` takes the lowest spot on
  the site, and these two win it, setting `z` for the balcony columns (h 23.3' → 22.7', q_h
  18.8 → 18.6 psf, wind base moment 1,395 → 1,385 lb-ft). Safe direction, no column resized,
  and the 2,502 lb-ft guard case governs regardless — but `notes/balcony_moment_columns.md`
  and `test_pier_calcs`'s schedule both had to move with it.
- A latent bug in `space_summary` surfaced here: the interior-hole filter added 2026-09-04
  kept a ring only if it `contains(floor.representative_point())` — one point per floor — so
  a floor spanning several rings anchored only one. `W-SG-ARCH` splits the court into two
  bays, both `SL-SG-FLOOR`, and the retired stoop happened to anchor the second bay;
  retiring it dropped 281 sf of open court onto the basement's gross area. Fixed by making it
  an area-overlap test, which asks the question actually meant.

**Second pass — the porch side joins the lift, the run caps at 36" above grade, and the well
ties to the footings that feed it (2026-09-05, after the re-levelling above).** Four separate
defects, all found by looking at the model rather than by any check — none had been a FAIL,
and none could have been.

- `SPEC.retaining_top_ft` is now derived from grade, `(site_grade_in + 36)/12` = +0'-2". It
  had been +0'-6", i.e. 40" out of the -2'-10" yard. One constant does two jobs, because
  `params/raised_garden.py` reads it through `RETAINING_WALL_TOP_FT` as its apron TOP and
  derives BASE as `TOP - drop_ft`: capping the top at 36" lands the SRW base on -34", site
  grade exactly, where it used to float 4" in the air. Nothing grades a freestanding wall's
  base against the ground plane, so five `W-RG-*` legs had stood on nothing at 0 FAIL while
  the comment beside them claimed "their base is grade".
- `W-SG-W1`/`E1` now bottom on `_wall_bottom` like everything else, and
  `_PORCH_FOOTING_THICKNESS_IN` is gone. They had been held back when the three retaining
  strips rose, to keep IRC Table R404.1.2(8)'s last published row (10'-0") and to stop the
  two 13"-thick footings' undersides moving. Both arguments turned out weaker than they
  looked: 10'-0" is a ceiling, not a target — a shorter braced wall over less fill sits
  further inside the same row, and the check still passes at 9'-1 7/16" — and the frost
  answer at this edge was never cover but ASCE 32 soil replacement, the same 42" of stone
  whatever elevation the footing starts at. Holding them had left the whole under-porch dig
  9" deeper than the identical stack ten feet south, for nothing.
  - `FO-SG-TOE-N-W`/`-N-E` void the rim over them, as `W`/`E`/`S` do over the other three.
  - `FO-SG-TOE-W`/`-E` had been cut to the field's north edge while the footings ran 6" past
    it, leaving each a 4'-0" x 0'-6" tongue of footing under 3 1/2" of rim — 2.0 sf of
    concrete billed twice and cast into itself, at 0 FAIL, because
    `structural.concrete_interference` grades only ISOLATED pours and every `FT-SG-*` carries
    `under=`. The toes are now cut to `_y_ax_mid`. The assertion kept: the net rim polygon's
    intersection with every `FT-SG-*` footprint is 0.000 sf.
- `DRW-SG-MAIN` now sits on the wall beds again, with two lead runs making the tie visible.
  The well's top had been pinned to the deepest bed, correct while every bed shared one
  underside; after the lift it left the five tiles that actually feed it discharging 9" above
  the top of the stone, into undisturbed clay. `drainage.discharge_consistency` resolves the
  tag and never asks where the pipe goes, so it passed anyway. `_SG_DRYWELL_TOP` is now
  `_SG_WALL_BED_BOTTOM`, and `FD-SG-LEAD-W`/`-E` carry the ring across the 3'-0" of open
  ground into the well at that invert — two leads, not seven, because the five wall beds abut
  into one connected body of stone (W1 to W2 at y = -11.0', W2 to S through the corner lap,
  mirrored east). `FB-SG-ARCH` takes none: its bed bottoms 9" below the well and stops 2"
  from the shaft in plan, so it feeds the column through its side and a lead there would run
  uphill.
- The dowels had been above the footing they dowel into: `_dowel_z` read
  `-(basement_depth + 0.75) + footing_thickness/24` — mid-height of a garden footing whose
  underside was -118 7/16", two elevation changes prior. The bars resolved at -112 7/16" with
  the garden footing's top at -117 7/16": three #5 GFRP bars sitting 5" of open air above the
  concrete they were meant to develop into, and a 12" foam block straddling a joint that was
  not there. Nothing grades a `Dowel` against the two footings it names. Now derived off the
  joint instead — mid-way through the 8" face the two footings actually share, with the foam
  block that same 8" so it fills the joint instead of standing proud into the slab bed.
- What it was worth: 2.32 cy of concrete (151.10 → 148.78) and 9" off the whole under-porch
  excavation and the well shaft. Every yard of it had been concrete poured on top of
  something. The engineering all moved the safe way: stem 9.62' → 9.2865', system FS 1.71 →
  1.77, stem flexure 0.72 → 0.65, toe flexure 0.61 → 0.56.
  `notes/sunken_garden_court_free_body.md` §4/§6/§7 were reworked term by term rather than
  recomputed from the engine.

**Third pass — the closure's thermal break was 21" long in an 84" joint (2026-09-05).** The
two porch side walls meet the house only through a 2" XPS board on -6 3/16"..-4 3/16", and
the intent written at `DW-SG-*-STEM` (now the `TB-SG-*` isolation boards) was one continuous board from the house footing's
underside to the top of the porch wall. It was not continuous, in two independent ways that
hid each other, and nothing in the engine grades a thermal break for continuity, so it had
read as a designed detail at 0 FAIL.

- The block had been sized against the wall, not the footing. `_resolve_dowel` derives a foam
  block's length along the joint from the bar row — `max(row_span + 8*dia, 12")` — exactly
  right for the stem block (12", flush with a 12" wall's end face) but wrong for the footing
  block, which separates an 84"-wide strip. Three bars at 8" gave 21", leaving 63" of
  footing-to-footing concrete running from a heated basement footing into a wall standing in
  an open court. `Dowel.foam_length` is new for this: unset, it derives as before, so nothing
  else in the repo moved. The two blocks are deliberately not unified — they are sized
  against different pours.
- Where the board was missing there had been no room for it. `FT-SG-W1`'s 84" north end faces
  `FT-B-S1` over its outer 52" and `FT-B-S2` over its inner 32". S1/S4 took a 6" toe trim on
  2026-09-05 and cleared it by 2 3/16"; S2/S3 kept the 2" `offset` bought for `W-SG-BRKBM`'s
  isolation board and lapped it by 1 13/16" of solid concrete — a plan lap until the porch
  footings rose to the court plane, a real 0.406 sf x 8" volume after. Which strip a given
  inch of that joint faces had been an accident of where `W-B-S1` stops at x = 8'-10"; no
  thermal detail should turn on that. All four south strips are now on one face at -4",
  `_TOE_TRIMMED` is empty and `_SOUTH_TOE_TRIM` is superseded.
- The beam's own board was not weakened by the retreat: it still separates the veneer pour
  from the house pour across 4" of bedding stone in series with the same 2" of XPS, and
  `W-SG-BRKBM` bears nothing on that toe — it spans between the side walls. What the 2" was
  genuinely load-bearing for is the beam's north face at -10", a fact about the beam that did
  not move.
- Frost was re-checked after the trim, because moving a footing north is exactly how a false
  pass gets bought: all four still read "8" below SL-SG-FLOOR" on the R403.3 branch, not the
  ~86" `sheltered_by` answer. `test_the_veneer_beam_isolates_the_house_footing` now pins the
  84" board, the full 8" depth, and a zero plan lap against every house strip — both halves,
  because each had passed on its own while the pair was broken.
- `prices.toml`'s `thermal_break` row was rebased with it: it had priced three ~0.3 SF
  structural bearing pads that no longer exist, and now bills the four closure boards
  (27.6 SF of 2" 40 psi XPS) at $90-210 each. The four are not the same size, so check totals
  against SF rather than count.
- Concrete did not move for any of this — worth knowing before reading a takeoff diff across
  this date: the toe trim is an `offset`, so each strip slides north with its full 20" of
  bearing intact. Measured by ablation against HEAD, every assembly row was identical, total
  149.31 cy either way, with the thermal break the only quantity that changed, 3.43 → 4.60 cf.
  Any concrete delta seen across this date belongs to another change, not this one.

**The court, the columns and the garden blocks are washed white (2026-09-13).** The sunken
garden is a light well: a U of 12" as-cast concrete walls enclosing the only thing the basement's
south glazing looks at. Bare grey concrete has a diffuse reflectance of roughly 23-35%, so most of
the daylight that reached the court was absorbed there rather than delivered inside. Every
interior face of the court now carries two coats of an untinted white mineral silicate wash, for
three purposes: **daylight into the basement** (a 3-4x increase in the bounced component reaching
the south glazing, and a softer bounce when the sun is high and off-axis); **light into the south
yard**, where the raised-garden terrace's SRW blocks get the wash on their outboard face to bounce
light down onto a lawn that is only partially sunny; and **appearance** — the court already carries
white-painted wood (`POST_WHITE_PAINT_DF`, `BEAM_WHITE_PAINT`) and the house a white metal skin, so
the wash unifies the concrete with them. `SUNKEN_GARDEN_COLUMN_12.source` had already contemplated
exactly this: "optional mineral paint to match the white centre posts".

- **The brief said "high SRI" and SRI is the wrong metric.** SRI (ASTM E1980) blends solar
  reflectance with thermal emittance to predict how hot a *roof* gets — a heat-island number, not
  this. The two that govern here are **LRV / diffuse visible reflectance** for daylighting and
  **broadband solar/PAR reflectance** for the planting. They track together for an untinted white,
  so the product choice is unaffected; what matters is that the finish stays **matte**, so the
  reflection is diffuse rather than a specular hot spot. Both Beeck products publish "dull matte"
  at 85° (EN ISO 2813) and Romabio publishes <5 gloss, so all three candidates clear that. High
  albedo also keeps the wall itself cooler, which is the right outcome for anything planted
  against it.
- **Product comparison, and why the substrate decided it.**

  | | Beeckosil C-102 White | Romabio Masonry Flat | Beecko-SOL |
  |---|---|---|---|
  | binder | unmodified potassium silicate, VOB/C DIN 18363 2.4.1, pure potassium water glass | D-SILICATE **modified with an organic dispersion** — not 2.4.1 | silica-sol modified silicate emulsion, still 2.4.1, <5% organic |
  | substrate | raw, absorbent, mineral; **no primer** if so | **MicroGrip primer REQUIRED on concrete and concrete block** | tolerates "critical, semi-water repellent and synthetic-resin coated" facades |
  | coverage | 200-275 sf/gal/coat on cast concrete of average texture, 150-200 on split-face/heavy texture | 200-260 | 300-350 |
  | LRV | **90** (C-101 Off-White is 60) | not published | not published |
  | permeance | 75-85 perms ASTM E96; s_d 0.01-0.02 m | — | 75-85 perms; s_d 0.01 m, class V1 |

  The owner's own constraint — an **untreated** substrate — is what chose Beeckosil for the cast
  concrete: Romabio requires MicroGrip on poured concrete and block, which fails that constraint
  outright. Note Beeckosil's TDS publishes a *different* headline coverage (300-350) for smooth,
  normally-absorbent substrate; the 200-275 figure is the substrate-specific one and is what
  as-cast and SRW actually are.
- **The permeance derivation, and the number that was nearly authored instead.** The first pass was
  going to convert EN 1062-1's class threshold: class **V1** ("high") is s_d < 0.14 m, and with
  s_d = δ_air/W, δ_air ≈ 2e-10 kg/(m·s·Pa) and 1 US perm = 5.72e-11 kg/(m²·s·Pa), that threshold is
  W ≈ **25 perms**. That is the class FLOOR, not this product, and it would have understated the
  film by more than 3x. Both TDS in fact publish **75-85 perms by ASTM E96**, and s_d 0.01-0.02 m —
  an order below the class limit. `library/materials/` authors **80.0**, the published range's
  midpoint, per the file's own stated convention. The two published figures do not reconcile with
  each other (s_d 0.01-0.02 m computes to ~175-350 perms); that is different methods and cup
  conditions, it is recorded in `source` rather than averaged away, and the ASTM number wins
  because it is the test this field's unit is defined by. At 80 perms this becomes the most
  vapour-open material in the library (`air-barrier` is 54, `latex-paint` 5.0), which is the right
  ordering for a non-film-forming mineral coating — and it must never carry `ControlLayer.VAPOR`.
- **Reflector ranking, for the record.** A wall bounces light onto the ground in front of it, so of
  the three raised-garden perimeter legs the south leg `W-RG-BLOCK` (28', facing south over the
  yard) does most of the work; the east and west legs each catch half a day. All three are in
  scope, but that is the order if the scope is ever cut.
- **The winding diagnosis, which was the real risk in the whole change.** A layer's side is
  derived, not authored: `resolve/topology.py` places layer 0 on the `-outward_sign * normal(start
  →end)` side. `params/sunken_garden.py` claimed the court component had lost its only closed loop
  when the arched cross-wall was retired and so took `UNRECOVERABLE_WINDING_OUTWARD_SIGN` (+1),
  latent "ONLY because every `SUNKEN_GARDEN_WALL` is one centred concrete layer" — and a wash layer
  is exactly the second layer that would end that. **The claim was stale.** `W-SG-ARCH` is a live
  `FoundationWall` on the N-SG-MW/N-SG-ME pair, so the walk ME→SE→SW→MW→ME closes and
  `resolve_storey_windings(plan, "court-low")` resolves the component to **-1.0** — the value the
  comment said it wanted. (Walks from the other nodes escape up the dangling W1/E1 legs and never
  close, which is presumably how the stale reading arose; and the storey is `court-low`, not
  `basement`, which is the other thing the old note got wrong.) With -1, layer 0 lands on the
  +normal side, and that is the court face for **all five** walls — the consistency
  `params/sunken_garden.py` means by "both side walls wind the same way around the garden". No
  engine change was needed and `resolve/orientation.py` was not touched.
  - The raised garden is the genuine unrecoverable case and it is **not** a bug. Its graph is
    `WB–NW–SW–SE–NE–EB`, an open chain with no cycle (the U is open to the north and there is no
    north wall), so `_closed_walks` returns empty and the sign really is +1. With +1, layer 0 lands
    on the -normal side, which for the three perimeter legs is exactly the yard. The two 3'-6"
    balcony returns are not on that perimeter — they run east-west at y -10'-6" closing the U
    against the court walls, retaining terrace fill to the south with the balcony underside to the
    north — so they have no lawn-facing face at all and layer 0 on them would land in the fill.
    Hence `RETAINING_BLOCK_12_WASHED` as a variant, and hence only three of the five legs. That is
    a faithful reading of "exterior side, to reflect more light into the lawn", not a narrowing,
    and it avoided all model surgery because those three are exactly the walls where layer 0
    already lands right.
- **The wash re-centred the pour, and that was the largest single consequence of the change.**
  A layer stack is centred on the node line, so adding 1/8" of film to a 12" wall slid the
  concrete 1/16" off the structural grid. Three things broke on that 1/16" and **only one was
  caught by a check**: `SP-SG-W1-CD-SPA` fell out of its own host (`integrity.sleeve_in_opening`,
  a FAIL), while the corner columns stopped being flush with the walls they stand on and the
  raised garden stopped closing on the court walls — both at 0 FAIL, found only by test. The fix
  is `Wall.alignment`, whose own docstring names this exact case: `FaceRef.offset` "is what lets a
  layer be added to one side of an existing wall without moving the layer that actually holds the
  datum". `face("center", offset=±_WASH_FILM/2)`, positive where the wash is layer 0 and negative
  where it is last, puts the pour back on 90"–102" and lets the film oversail outward — which is
  what actually gets built: a 12" pour on the grid, painted.
  - The same class of drift reached the levelling pads. `resolve/envelope.py` centred a
    `FootingBedding`'s band on **every** layer's polygon, so the wash pulled the stone 1/16" off
    the block it sits under. It now reads STRUCTURE layers only: a bed is placed by what bears on
    it. That is an engine change, small and general, and it falls back to every layer where an
    assembly declares no structure layer.
  - And the corollary for anyone reading geometry out of this model: **a wall's faces are no
    longer `axis ± thickness_m/2`.** On a washed wall `thickness_m` is 12 1/8" while the pour is
    12". Read the structure layer's polygon.
- **`W-SG-ARCH` was silently washed, and the goldens are what caught it.** It shared
  `SUNKEN_GARDEN_WALL` with the five court walls — right while that assembly was one bare concrete
  layer, wrong the moment layer 0 became paint, because the arch is the BURIED strut: its top is
  the rim slab's underside, the court floor bears on it, and its own note already said "nothing of
  it shows". Painting it billed 3.6 SF on a face under a slab, and no check grades whether a
  FINISH layer is reachable. `test_elevation_goldens.py` reported six `layer:wash` keys where the
  court has five walls, which is the only reason it was found at all. It now carries
  `SUNKEN_GARDEN_GRADE_BEAM_12` — identical pour, identical mix, identical ticket, identical
  `$/cy` row, split on appearance alone. The beam moved rather than the five walls because that is
  the cheap direction: every test, gate and price key already written against `SUNKEN_GARDEN_WALL`
  still names the same five subjects.
- **A conduit was found running tangent to a wall face with zero cover.** `CD-B-SPA`'s southward
  leg was authored at x 8'-6", which is exactly where `W-SG-W1`'s pour used to face, so the leg and
  both its sleeves grazed a polygon boundary and "crossed" two walls by touching them — passing
  only because `integrity.sleeve_in_opening` buffers by 1e-6. The wash's 1/16" is what exposed it.
  The leg moved 1/8" west into the pour; the tangency, not the wash, was the defect.
- **Decided: accept the telegraphing.** As-cast concrete under a thin translucent wash shows form
  seams, tie holes and bugholes rather than hiding them — bugholes read slightly darker because the
  coating thins over the lip and pools in the void, and KEIM describe their own concrete coating as
  one that "retains original concrete appearance". `SUNKEN_GARDEN_WALL` specifies no form finish and
  none is being added. A chalky white wash over visible form texture reads as deliberate rather than
  as a defect and costs nothing extra. **This is a choice, recorded so a later pass does not read
  the telegraphing as a defect and "fix" it** by adding a concrete-finisher or sack-rub line that
  was deliberately not bought. Expect first-coat patchiness generally: both manufacturers warn in
  their own instructions about flash-drying, roller ridges and lapping being visible in glancing
  light. Mottle is characteristic, not a defect, and the SRW style's `jitterHSL` lightness term is
  raised above `WHITE_BRICK_STYLE`'s for exactly that reason.
- **Risks the model cannot express**, all of them on the SRW blocks, which are the weakest
  substrate in the scope:
  1. Dry-cast, integrally coloured units are far less absorbent than cast-in-place and frequently
     carry an **integral water repellent** — the one condition a potassium silicate cannot bond to.
     NCMA/CMHA TEK 19-7 says of such units that "the most important characteristic of the unit may
     be its compatibility with the type of coating used… some coatings may not be able to bridge
     open pores or fill all surface irregularities". Beecko-SOL is the answer, and Beeckosil's own
     TDS additionally asks for Quartz Filler or a Bonding Coat over the whole face as a CMU
     pretreatment. **A test panel on a spare block precedes 245 SF** — that is the manufacturers'
     own instruction ("the only way to precisely predict application rates is with a trial
     application"), not a precaution added here.
  2. Open dry-stacked SRW joints will take the wash unevenly.
  3. Efflorescence driven out of granular backfill through a retaining wall's face can lift or
     stain a mineral coating. Keystone's own manual calls efflorescence on an SRW face expected and
     aesthetic-only; Romabio warns that masonry in constant contact with damp "may absorb excessive
     moisture or salt nitrates which can cause rapid deterioration of masonry substrates and its
     coatings", and that Masonry Flat is not a stain-blocking paint. Drainage and capping behind
     the wall is the real control.
  4. **"SRW manufacturers void warranty on coatings" could NOT be sourced** and is recorded here as
     unverified rather than as a finding: Keystone's maintenance chapter and Versa-Lok's FAQ never
     mention paint or coatings, and the only warranty language found is generic. Ask the specific
     block manufacturer in writing before committing.
  5. Horticultural: a white wall raises leaf temperature, water demand and reflected UV for
     anything planted tight against it. Good for compactness, a scorch risk for tender transplants.
- **The colour is derived, not published, and it is authored under its target.** No measured sRGB
  or spectral value exists for any of these whites; the only anchored number is LRV 90. That is
  Y = 0.90 → **#f3f3f3** as an ideal full-hiding chip, which is too bright for a render: a
  photographed two-coat white silicate over as-cast grey loses 5-15% to mottle, thin-spot substrate
  bleed and matte micro-shadowing, landing near **#ebe8e1** and reading very slightly warm.
  `#e9e6df` is authored under that, per the albedo rule this file already applies to
  `brown-brick` — and it is deliberately the same hex as `WHITE_BRICK_STYLE.base`, because this
  house already tuned that value for a whitewashed masonry face in this renderer. Note the wash is
  a **new visible surface, not a recolour**: the substrate materials cannot be retinted, because
  `material_ref="concrete"` on the STRUCTURE layer is what the `[concrete]` price table's material
  guard admits, so the white has to come from the wash layer's own `Material.color` drawn in front
  of the substrate.
- **The render took three tries, and the first two were the wrong kind of fix.** The wash draws a
  real plane — `Material.coating=True` only stops a room FLOOR finish from drawing — and a plane
  that thin z-fights: Panel3D's 24-bit depth buffer on `PerspectiveCamera(50, 1, 0.05, 500)`
  resolves about `z² × 1.19e-6` m, which is 0.48 mm at 20 m and 3.2 mm at 52 m, so the viewer
  flashed grey concrete through the white. The first response was to thicken the layer: 0.01" →
  1/16" → 1/8", each time computing the distance at which it would clear and each time still
  shimmering in practice. **That was a losing race and the wrong mechanism** — it traded an honest
  number for a renderer's convenience, and the renderer kept winning. `polygonOffset` is what the
  problem actually calls for: it wins the depth test deterministically at any camera distance,
  costs nothing, and hands the thickness back to the builder. 1/8" is kept now on build grounds
  (two coats, plus the whole-face filler coat the TDS requires on block) and because it is what
  `foundation-coating-acrylic` has carried since 2026-09-04 — not because of the depth buffer.
  The one cost: glTF has no `polygonOffset`, so an exported `.glb` in a third-party viewer can
  still shimmer where the live viewer does not.
- **And a flat fill was the wrong picture anyway.** The wash now gets a procedural texture, on the
  same argument the metal skins and the masonry already make in this codebase: one shared 4-ft
  tile of low-frequency mottle plus a matching roughness map, world-scaled so a 10' court wall and
  a 20 SF fireplace panel show the same cloud at the same size. What it draws is exactly what the
  manufacturers warn about and what was accepted rather than paid to avoid — flash-drying, roller
  laps, slight pooling in bugholes. The roughness swing is deliberately tiny: this finish is dead
  matte everywhere (Beeck publish "dull matte" at 85°, Romabio <5 gloss) and a glossy patch would
  be a lie about a non-film-forming coating.
- **Two materials for one product, and the reason is the renderer.** `silicate-wash-white` renders
  as one flat chalky plane, which is right over as-cast concrete. `silicate-wash-white-block` is the
  same pail at the same price on the SRW legs, and exists because a thin non-film-forming silicate
  hides the grey without levelling anything: the 18" x 6" unit module and the open dry-stacked
  joints telegraph straight through. `Material.finish` is the field that declares appearance, so it
  takes two tags; `SILICATE_WASH_BLOCK_STYLE` in `ui/src/three/materials.ts` clones `CMU_STYLE` onto
  the SRW module with the near-white base. The tag carries "block" deliberately, so `family_of`
  reads it as masonry, which is the gate `builders/walls.ts` gives the coursing path. The fireplace
  takes the flat variant and **accepts** losing brick coursing on the washed face; coursing still
  shows on the 3 5/8" reveal returns.
- **The tag avoids three substring matchers.** `mineral` maps to the **batt** family in both
  `emit/draw/palette.py` and `ui/src/nordic/palette.ts`, so "mineral-silicate-wash" would render and
  hatch as mineral wool. `limewash`/`whitewash` are matched by `_is_white_brick` and
  `isWhiteBrickRef` and would hand the material brick **coursing** — wrong on concrete and on SRW
  block. `silicate-wash-white` does contain "white", which those same matchers also catch, but it
  never reaches them: the authored catalog colour is consulted first in both surfaces, and
  `family_of` returns None for this tag. The `_FINISH_BASE` tables were deliberately NOT given
  rows, because they are keyed on the material **ref** rather than the finish, so a row named
  "silicate-wash" would be dead weight that no lookup could ever hit.
- **One brick blend house-wide, washed at the fireplace only.** The court ordered `brown-brick`
  (124.9 SF) and the fireplace `white-brick` (20.4 SF). The fireplace moved to the court's blend and
  takes the wash, so it still reads white — from the coating, not the body. What that removes is a
  **third cube** of special-order brick: modular face brick is 6.75 units/SF and a cube is 480-534
  units ≈ 71-79 SF, so 21.42 SF ordered a cube of which ~53 SF is never laid ≈ **$420-850** at this
  row's own $8-16/SF, plus the 1.5-2x special-order premium and lead time, plus a second colour for
  the mason to lay to a line. Consolidated, 152.57 SF is still two cubes plus a strap. **The
  estimate moves $0 on brick and must** — both rows price $/SF of face laid, so none of that cube
  arithmetic is in this model; re-rating the material half down to book the saving would move the
  total ~$19-29 and misdescribe where the money went. The white was never a designed choice:
  `assemblies.py` sourced it to the retired porch parapet and `brief.md` says only "white metal
  skin", never brick. The whole `white-brick` chain stays live-and-unreferenced on the
  `glazed-green-brick` convention.
- **The 129.2 → 124.9 SF reconciliation, and what it costs.** 124.9 is what the takeoff has always
  reported (18'-8" x 102 7/16" = 159.3 SF gross, less 1.94 and 32.5 for the two reveals). No dollar
  moves — but the LOW rate of $19/SF was chosen *because* $19 x 129.2 = $2,455 cleared this file's
  own "$2,500-4,000 mason mobilisation floor" where the market's $16 did not, and $19 x 124.9 =
  $2,373 does **not** clear it. The honest resolution is the consolidation itself: court + firebox
  on one call-out is $2,842-4,889, which lands on the floor for real. Bumping the rate to rescue a
  documentation error was rejected.
- **Sequencing is a real constraint, not a note.** The wash is a **separate trade and a separate
  arrival** from the mason. On the exterior it wants the court backfilled and the forms long gone;
  on the fireplace it wants the room framed and the heat on. Romabio's own guidance is to leave the
  absorbent substrate **damp**, and Masonry Flat needs 14 days before cleaning — neither of which
  composes with a cold, wet, still-being-poured court. Book it late.
- **No `notes/` entry, deliberately.** `notes/` holds hand-worked **oracles** for calculations. There
  is no calculation here — no check reads reflectance, albedo, LRV or SRI, confirmed by grep over
  `checks/` — so a note would name no oracle and `routing/oracle.py`-style lints would have nothing
  to bind. The wash is a `Material.color` decision with a rendering convention and a BOM row behind
  it; the intent lives in `plan/assemblies.py` and the derivation here.

**The veneer's material history (2026-09-04).** `W-B-BRICK` has worn three faces: first a
flat field of `glazed-green-brick` (`#1b4332`); then the Ishtar Gate — a lapis field with
golden-yellow register bands over an unglazed brown plinth; then, since 2026-09-04, the
plinth's own brick run full height. The glaze was dropped. What is on the wall now is
`brown-brick` `#a07c5c`, ordinary ASTM C216 Grade SW face brick, the cheapest face that had
ever been on it and the only one a Twin Cities yard stocks off the shelf.

- The swap also settled a spec conflict: [BIA Tech Note 13](https://www.gobrick.com/media/file/13-ceramic-glazed-brick-exterior-walls.pdf)
  says glazed brick "should not be used in locations where they are likely to be saturated."
  The Ishtar scheme had complied only because the unglazed plinth kept the glaze above the
  splash line. An all-unglazed SW field is unconditionally right for a Minnesota sunken
  court, which is a rain sump with walls.
- `glazed-green-brick`, `glazed-lapis-brick` and `glazed-gold-brick` remain in the catalog,
  referenced by nothing, in case either scheme is wanted again — a material's appearance is
  a three-place change (`Material`, `MasonryStyle` in `ui/src/three/materials.ts`,
  `_FINISH_BASE` in `emit/gltf/palette.py`) and a revert has to find all three. Their
  `prices.toml` rows are commented out rather than removed for the same reason.
- The jitter had to move with the job, and it was the one thing that did. A material's
  appearance is `Material` + `MasonryStyle` + `_FINISH_BASE`, and `#a07c5c` was unchanged in
  all three — it is already authored a step under its target for the albedo reason above,
  and re-darkening it would be a mistake. `BROWN_BRICK_STYLE.jitterHSL` was not unchanged: it
  had been `[0.004, 0.015, 0.04]`, the glazes' near-zero, because the reason for that setting
  was a 28 SF plinth beside a glaze, where the red brick's full variegation read as mixed
  pallets with near-black units through it. The field is now 129 SF with no glaze to
  contrast against, and one flat brown at near-zero reads as a printed sheet. It became
  `[0.008, 0.035, 0.09]` — deliberately intermediate, roughly double a glaze and half of
  `BRICK_STYLE`'s `[0.02, 0.08, 0.16]`, which is the failure mode in the other direction and
  one this material had already been in once. Mortar stayed `#cfc8ba` (tan), the unglazed
  pairing. `haus render` cannot show this and never could: the CLI emitters carry only the
  flat de-jittered `_FINISH_BASE` hex (`emit/gltf/palette.py` annotates `_BROWN_BRICK_BASE` as
  exactly that), and `--view elevation` emits east/west while this wall faces south. Judge it
  in the headless viewer, or compute the recipe's extremes directly: the per-unit jitter is
  `new THREE.Color(base).offsetHSL(±j[0]/2, ±j[1]/2, ±j[2]/2)`, so a five-line node script
  prints the darkest and lightest unit a setting produces.
- The wythe became one layer — no `slot`, no `extent`. It had been five `slot="wythe"`
  regions sharing a single 3 5/8" depth position (without the slot the assembly resolves to
  an 18 1/8" wythe and shoves the wall into the garden). With one region there is nothing to
  co-locate and nothing to band, so it is the ordinary case: a plain full-height STRUCTURE
  layer taking the wall's own base and top. `Layer.slot` remains a live feature that catlin
  no longer exercises — the machinery, and the emitter regression it exists to catch, are now
  guarded on a synthetic fixture in `packages/engine/tests/test_emitter_band_parity.py`.
  Anything that had been true about band heights on the 2 2/3" course, `applyMasonryWallUv`,
  or the upper register riding `D-B-SUNKEN`'s head line at 88" is history, not a constraint.
- It had to stay a STRUCTURE layer, not CLADDING — the backer is a different wall, so this
  has to be the structure layer or `integrity.assembly_layers` finds none. Same precedent as
  `RETAINING_BLOCK_12`. One BOM row resulted, `BASEMENT_BRICK_VENEER:brown-brick`, 129.2 SF.
- The rate could not carry over, and that is the interesting part of the money. The old
  $15-28/SF was the standard-veneer market taken at its low end because the plinth was 24"
  off the ground — no scaffold. A full 8'-5" field needs scaffold for its upper 6', so it
  became $19-30/SF: $2,455-3,876 against the Ishtar wall's $2,573-5,467. The $19 low sits
  above the $16 the market alone would say, because 129 SF is a minimum-mobilisation masonry
  job and `prices.toml` elsewhere says a mason will not set up scaffold under ~$2,500-4,000.
  The saving is roughly $120-1,590 — real, modest, and never the point.
- Both brick reveals ended up shorter than the openings they front, and the door reveal's
  height became a free variable. `AO-B-BRICK-DOOR` went 88" → 84" → 78" and `AO-B-BRICK-WIN`
  26" → 20", all by eye and all against the gold register at 88" that no longer exists. 78"
  was kept because it still looks right — nothing requires it, and 84" is available if more
  of the door head should be covered. The overlap itself is deliberate: a masonry reveal in
  front of a rectangular hole is meant to overlap it, so the door's head is covered across
  its full width and the sauna window loses its top 6". Neither opening is a daylight or
  egress subject.
- A reveal must stay concentric with the opening it reveals, and for five days one was not.
  `AO-B-BRICK-DOOR` had been authored against `D-B-SUNKEN`'s position; on 2026-08-30 the door
  moved 6" west off a different node on a different wall and the reveal did not follow.
  `haus check` reported 0 FAIL the whole time, because the two are individually correct and
  nothing compared them. `integrity.reveal_concentric` now grades that — every rough opening
  with a wall standing behind it, against the nearest door or window in that wall, at a 1"
  tolerance — and `test_catlin_contract_m3` pins both pairs.
- Both arched reveals turn a voussoir ring, `ui/src/three/builders/archRing.ts`. Masonry here
  is a texture, so the arch heads had been running bond sliced by a curve; the ring is an
  annulus with polar UVs into that same tile, turning its rectangular bricks into wedges. One
  header deep (3 5/8") and 3/16" proud on every face (the proud offset exposes the skewback
  end caps; at 3/8" each had read as a black shard off the springline). The door's extrados
  crowns at 81 5/8", the window's at 52 5/8". Viewer-only; an exported `.glb` still shows the
  plain spandrel.


**Fourth pass — the smallest workable court, and a footing that was a fossil (2026-09-10).**
The owner asked what the smallest workable sunken garden is, against five goals: daylight
into the basement gym and sauna, an outdoor space four people can do yoga in without feeling
trapped, the foundation for the porch and balcony, a private place to lie down and look at
stars, and room for a water lily bowl and plants. Two findings shaped the answer, and only
one of them was about length.

- **Court length is not the lever it looks like.** Daylight is governed by the 8'-8" porch
  overhang, not by the south wall — moving the south wall north does not brighten the gym.
  And the structural cost is one-sided: shortening removes base friction from the capacity
  and **nothing** from the demand, because `W-SG-W2` and `W-SG-E2` cancel identically and
  the resultant is the south wall's thrust alone, over the court's WIDTH. There is a hard
  floor at **23'-11"** clear where the friction under the remaining run stops reaching it —
  and that floor is a function of the strip width, so it MOVED with the narrowing: it was
  23'-3" at 8'-0". Taking the width first raised the floor under the length, which leaves
  about **2'-1"** rather than the 2'-8" the width cut alone would have bought. The two cuts
  are not independent and the floor must be re-derived, never quoted.
  The saving is $700-1,300 per foot. the cost-options study had a row pricing 28' → 16' at
  $9,700-16,600; that row is not available as written — 16' fails sliding in all four soil
  corners.
- **The footing was a fossil.** `notes/sunken_garden_court_free_body.md` §3 records that the
  eccentricity check forced the strip 7'-0" → 8'-0". It did, at a retained height of
  11.3698'. Three height cuts have since brought that wall to 10.1198', and at 7'-0" centred
  the resultant lands 0.800' off centre against a kern of 1.167' — a **31% margin**. The
  note's discipline of adding a table row after each height cut was applied to §6's stem bar
  schedule and never to §3's width. The rejected row had crossed sides, exactly as `#6 @ 16"`
  and `#5 @ 10"` did.
- **The outboard edge does not move, which is the one thing that may not.** At 96" with a 6"
  inboard offset the outboard reach is `96/24 − 6/12 = 3.5'`; at 84" centred it is
  `84/24 = 3.5'`. The raised garden's apron measures its 3'-0" clear off that edge — the
  owner's own figure from the brief — and it does not move. The whole 12" comes off the TOE,
  on the court side, so **the planted field grows from 147 sf to 160 sf while the court gets
  shorter.**
- **Never cut the heel.** A foot of toe is 150 plf out of 5,578 and costs 0.05 of system FS.
  The same yard of concrete off the heel takes the 9'-1 7/16" soil column with it and costs
  **0.21**. The heel is held at 3'-0" and always should be.
- **The mat and the width are one decision.** Narrowing removed 22% of the toe moment, which
  is what lets the mat come down `#6 @ 10"` → `#5 @ 12"` (0.90 at 8'-0", 0.70 at 7'-0").
  `#4 @ 12"` is not available below it: 0.200 in² fails flexure and falls under ACI 318-19
  §7.6.1.1's `0.0018 Ag = 0.259`. The "one bar, one spacing" half of §6's rejection of
  `#6 @ 16"` on the stem dissolves with this — the pour carries two bar sizes now — and that
  rejection survives on its own 3% margin.
- **What it costs, stated rather than discovered.** System sliding FS **1.80 → 1.63**, from
  20% over the code minimum to 8.6% over it; the no-stone sensitivity at μ = 0.25 **1.29 →
  1.16**; overturning 2.94 → 2.41; `e`/kern 0.387/1.333 → 0.800/1.167; q_max 899 → 1,307 psf
  against 3,000 allowable. Both of the first two were already the design's stated exposure.
  The highest-value purchase before pouring is still a geotechnical boring — §5 says it would
  change the answer more than any amount of concrete, and that is true twice over now.
- **Two real problems the change created, and both are fixed here.** `DRW-SG-MAIN` was
  derived from the court's north-south midpoint in two independent places, so shortening
  walked it 1'-0" north and put the north edge of its 5'-0" shaft inside `FB-SG-ARCH`'s bed
  band — which nothing grades (`structural.concrete_interference` sees isolated pours and
  every court footing is `under=`-hosted; `drainage.discharge_consistency` resolves tags and
  never asks where the pipe goes). It is now one expression pinned off `_y_ax_mid` with a
  stated clearance. And two `SpotElevation` stations in `plan/site.py` recorded the top of
  `W-SG-S` at y = −29; that axis moved to −27.3333, leaving both out in the apron. They feed
  `balcony_wind.ground_below_ft`. Moved with the wall.
- **Three factual corrections went in alongside, agreed separately.**
  `engineering/retaining_basis.py`'s docstring said the toe is buried 6 1/2" and contributes
  under 1%; the toe is buried **0"** (the court floor is the footing top and the rim carries
  `FO-SG-TOE-*` voids over it), so `toe_embedment_ft = 0.0` is correct for a different reason
  than the one stated — and the stated one is what a later reader would "fix" in the unsafe
  direction. IBC Table 1610.1's **GM** active row is **40 psf/ft**, not the 45 the notes cite;
  45 is the GC and SM row, the direction is safe, and the frozen screening note is flagged
  rather than edited. And §8 ranked sequencing as the strongest objection to a slab strut: it
  is the weakest, because footnote g is satisfied by ordering. What kills the strut is that
  `SL-SG-FLOOR` is a 3 1/2" rim around a gravel field with seven voids in it — **there is no
  continuous concrete path across the court for a strut to be.**
- **One gap closed while here.** The "net rim polygon intersects every `FT-SG-*` at 0.000 sf"
  invariant existed only as a comment, and this pass moved both of its inputs at once. It is
  asserted now (`test_retaining_court.py::test_the_net_rim_laps_no_footing`), scoped to the
  five wall strips — the two belled pier bases top out 2'-6" lower and a plan lap there is
  not a lap.
- **And the 2026-09-10 flush tops, which had no entry.** All five court walls came flush with
  the porch datum at 0'-0" earlier the same day: one form height, one strip-and-set, one
  continuous top line, no 2" jog at the porch corner. `SPEC.retaining_top_ft` is `porch_top_ft`
  now rather than a figure derived off grade, so the owner's 36"-out-of-the-yard is a RESULT
  (40" against the -3'-4" yard the site authors) and not the constraint. The tops fell 2",
  stem 9.2865' → 9.1198', which took sliding 1.77 → 1.80 for free.


## Electrical service

**2026-09-22 — nameplate correction, 267.4 A -> 265.8 A.** `CKT-RANGE` 50 A / 12,000 VA ->
40 A / 11,900 VA (LG LSIL6336FE: 11.9 kW, 40 A minimum circuit); `CKT-KETTLE` 3,840 -> 3,000 VA
(3,840 was 20 A x 240 V, the breaker). Feeder 1 157.5 -> 155.9 A. Class 320, spa and both EV
circuits kept; the measured route back to 200 A is in the cost-options study.

### BLD-06 answered: the service went Class 320 and load management left the house (2026-09-12)

**The reviewer's premise held, and their arithmetic did not.** BLD-06 said the 191.4 A
220.82 demand only fit the 200 A service because four `LoadManagement` groups credited
18,240 VA, and that the devices behind three of them were not listed for it. Checked against
the 2026 NEC — which Minnesota adopted for electrical permits filed on or after 2026-08-17,
and which `inspections.toml [permit]` already declares as `nec_edition = "2026"` — the
premise is right:

- Article 750 became **Article 130**; 220.70 became **120.7** (a PCS setpoint must be <= 80%
  of the monitored OCPD and set by a qualified person); **130.2** requires an energy
  management system to be listed, and one providing overload control to be listed as a
  **power control system (UL 3141)**. **625.42(A)** now points EV supply equipment at a PCS
  under Article 130 Part II.
- Emporia's certification page lists UL 61010-2-030 and UL 2808 for the Vue; the charger's
  spec sheet lists UL 2594 / 2231 / 991. **No UL 3141, no EVEMS listing.** So `LM-EV`,
  `LM-WELLNESS` and `LM-WH` — Emporia throttling, an Emporia contactor shed and an ESPHome /
  EcoNet automation — were crediting amps none of them could earn.

**Where the reviewer erred, in both directions.** Too optimistic on the EV group: under 2026
625.42(A) the EV controller must itself be a PCS, so all three software credits were exposed,
not two. Too pessimistic on the strip-heat lockout: **220.82(C)(2)/(4) credits a controller
that prevents a compressor and its supplemental heat from operating at the same time**
directly, and that is the FLEXX Ultra's own outdoor-thermostat lockout — no Article 130
device, no listing, nothing to buy. `LM-HP1-AUX` was earnable all along.

**The four options, measured on this model rather than estimated.**

| | demand | what it needs |
|---|---|---|
| unmanaged | **267.4 A** | nothing |
| keep only the code-native HVAC interlock | 248 A | an outdoor thermostat (already specified) |
| + a listed EV PCS | 216 A | SPAN / Lumin / Eaton / Schneider hardware, ~$2.1-3.5k + install |
| + a hardwired spa/sauna interlock under 220.60 | 198 A | contactors, and an AHJ judgement, for **1.9 A** of margin |

The standard method (Part III) is worse still at 344 A. So the choice was a whole-house PCS
or a bigger service.

**Class 320 won, and the cost gap is not what the review said.** Xcel's MN residential
standards carry two socket sizes — 200 A and 320 A continuous — both heavy-duty lever bypass
(Landis+Gyr HQ, Square D, Milbank HD, Eaton MSL), with no CT cabinet required below 320 A
continuous. **There is no 225 A service class and no 400 A one**: the trade says "400 A"
because 320 / 0.8 = 400, and this house's 225 A is `ED-T-PANEL`'s busbar. On a NEW BUILD the
increment is the meter-main delta over a plain 200 A socket, a second 200 A load centre, and
two short 4/0 Al SER feeders on the same wall — **~$2.5-5k**, priced in `prices.toml` as
`ED-T-METER`, `ED-T-PANEL-2` and the `electrical-service-feeders-4-0-al-ser` allowance. The
review's $10-15k is retrofit pricing: a service change on a finished house pays for a mast,
a re-pull and a utility disconnect this project pays for once anyway. Against that, a listed
PCS is $2-3k of hardware plus install **and** a permanent software dependency inside the load
calculation, on a house that already declines that dependency everywhere else.

**So load management left entirely.** `load_managements=()`. None of the four groups was a
backup item — backup shedding lives on `Circuit.backup_tier` plus the Shelly relay and its
contactors — so nothing about the microgrid moved. What survives, demoted to what it always
was: the aux-heat lockout is an HVAC control setting on `CKT-HP1-AH`, and the water heater's
Heat-Pump-Only automation is a **backup reserve** measure beside `backup_tier=SHED`.

**The Emporia charger stays.** It is a listed EVSE (UL 2594 3rd ed., Energy Star). What it
lacks is a PCS listing for PowerSmart throttling, which a 320 A service does not need.
Contingency only: if dynamic EV charging is ever to be credited again, the path is a UL 3141
PCS, not a different charger.

**Two engine consequences, both real bugs the decision exposed.**

1. `code.NEC_705_12_interconnection` borrowed the METER's `service_amps` as its main-breaker
   term. At 320 A that would have graded 320 + 50 = 370 A against a 225 A bus's 270 A
   allowance — a FAIL on a panel whose main is 200 A, or, had the bus been larger, a silently
   **loosened** allowance. The check now reads the panel type's own `service_amps` first and
   falls back to the service size only where a panel states none, so both panels declare
   `service_amps=200` and the finding still reads "200A main + 50A source ... 20A spare".
2. With the load split across two mains the service total proves nothing about either half.
   `electrical.panel_feeder_load` (ADVISORY, on the final-electrical inspection) runs the
   220.82 term structure over one panel's circuits against that panel's main. It is labelled
   an **estimate**: a subpanel feeder is properly NEC 220 Part III, and applying the
   first-10-kVA-at-100% step per panel over-counts. ED-B-PANEL 157.5 A, ED-B-PANEL-2 117.7 A.

**And the engine stopped accepting a credit on trust.** `LoadManagement.strategy` was free
text; it is now `"hvac_interlock" | "noncoincident" | "pcs"` with a `listing` field, and
`takeoff/electrical.py::_credit_refusal` refuses a `pcs` with no listing, a `noncoincident`
with no source, and an `hvac_interlock` reaching anything but heat-pump circuits. A refused
group FAILs `electrical.service_load` and its excess stays in the demand. The old spelling
would have let exactly this house's four groups through again.

## Kitchen: the IKEA SEKTION ladder

**The decision was already made; the model had not heard.** `PROD-IKEA-SEKTION` and
`PROD-IKEA-VOXTORP-WH` were registered 2026-09-06 and `prices.toml` priced the whole kitchen
as SEKTION with VOXTORP fronts, arguing the Section 232 case for it — 25% on wooden cabinets
from 2025-10-14, the scheduled 50% delayed to 2027-01-01, SEKTION's carcasses made in the US
and insulated from it. Meanwhile every box in `plan/placeables.py` was a generic `CASE-*`
type whose four governing constants — 13" upper depth, 42" upper height, 96" tall frame, 12"
stacker — are **all four absent from SEKTION**. The estimate was priced against boxes nobody
sells.

**The leg is the only free variable, and it is what closes a ceiling.** Every SEKTION frame
height is a multiple of five, so a stack totals a multiple of five and 108" is not reachable
from a 4 1/2" leg: `4.5 + 90 + 15 = 109.5` and `4.5 + 80 + 20 = 104.5`. The owner chose to
shorten the legs rather than fill at the ceiling, and one leg height has to serve both runs
or the toe kick steps where the east tall bank meets `N3`. **3" closes both exactly** —
`3 + 90 + 15` tall, `40 + 15` hung at 53 for the uppers — at the cost of 1 13/16" of sub-top
under the 3 cm quartz to keep the counter on 36". That build-up is invisible under the stone
and ordinary fabrication; the legs are screw-adjustable feet behind a cut board.

**Four numbers moved and they moved together.** Uppers 54 → 53, stacker 96 → 93, over-cold
75 → 78, mixer garage top box a new 76. Backing rails followed at their authored 2" below
(`plan/backing.py`), and so did the under-cabinet tape (`plan/lighting.py`) — which also
shifted 2" into the room, because a 15"-deep upper's front face is 2" nearer than a 13" one.

**What 2" of depth cost: `FURN-M-KIT-WE3`.** The 12" box over `WIN-M-KITCH-N` sat in a
12 3/8" slot between `E2`'s east end and `WN1`'s return. At 15" deep that return reaches 2"
further west and the slot is 10 3/8"; IKEA's narrowest wall cabinet is 12". It is a scribed
filler panel now, built in the plane of the upper fronts so `LR-M-KIT-N-WE3` still has
something to fasten to. This restores rather than breaks the corner rule the kitchen header
states — east claims the inside corner, north yields at 33'-4" — which is what the base run
already did; WE3 was the one box that crossed it, and it only fit on 2" it no longer has.

**Four boxes became two over the cold run.** A 30" frame at 78" lands on 108" by itself, so
the `CASE-TS3278-12` stackers went with the 32 7/8" over-cabinets and there is no joint at
8'-0" on that wall at all. 78" also gives the Frigidaire hinge 5 1/2" where the old 75" gave
2 1/2". The bay's 5 3/4" of remainder is split 2 7/8" at each end against a tall cabinet,
with the two boxes ganged on the appliance joint — not left as one gap floating between them
where every eye in the room lands.

**The one filler the ladder forces.** The mixer garage wants 72" from a 36" counter to a
108" ceiling. No sum of 15/20/30/40 reaches 72; the best below is 70. `SEKT-TW24-40` at 36"
under `SEKT-TW24-30` at 76" tops at 106" and the last 2" is a scribed panel. One element,
one wall, written down in `notes/ikea_sektion_ladder.md` so nobody tries to close it.

**MAXIMERA stayed out of the model, on purpose.** The engine has one solid carcass per
cabinet and no drawer vocabulary, so adding drawers would have meant inventing geometry to
carry a purchasing fact. It is `PROD-IKEA-MAXIMERA` instead, and which boxes are drawer
stacks is prose beside the instances and in the SEKTION price block.

## In-wall backing

**The wet walls' plywood band became three 2x courses, 2026-09-12, and money is not why.**
Decision #68 gave this house 17 wet-wall bands: one continuous 3/4" Structural 1 plywood
sheet each, 48" tall, 32"–80" above the floor, 106 LF ordered, about 13 sheets. The
reasoning was sound and is still in `notes/wall_backing.md` §4 — 48" is half a sheet ripped
the long way, it covers every anchor a bathroom will ever want in one piece, and blocking
placed only where today's screws land pins the house to today's model forever.

**What it never answered is how the sheet meets the wall.** Every one of those 17 walls puts
5/8" gypsum straight on the studs. A 3/4" board laid on the stud face stands 3/4" proud of
the finish plane, which is not buildable; the alternative is to let it in, and
`notes/wall_backing.md` §5 claimed exactly that — "built let-in flush with the stud face,
which is how CRC R328.1.1 specifies it". That claim is true of a 2x8 block and false of a
48"-tall band: letting in a 48" sheet means routing a 3/4" × 48" dado across roughly 65
studs. Nothing in the engine draws that dado, nothing in `prices.toml` prices it, and no
check would have said a word either way. The owner read the model in the viewer and asked
the question the record could not answer.

**Three courses instead**, laid flat and fitted *between* the studs, which is what this
house's kitchen rails have always meant by "2x8 flat": 2x8 at 32" (CRC R328.1.1's grab-bar
band, verbatim), 2x10 at 44", 2x8 at 72". Nothing stands proud, nothing is dadoed, and the
framer cuts to the bay.

**The coverage lost is real and is written down rather than glossed.** The band was
continuous 32"–80"; the courses leave 39 1/4"–44", 53 1/4"–72" and everything over 80 1/4"
bare. The policy did not change — those are three standard anchor heights authored where a
screw *might* land, not a fit to today's fixtures. What made the trade affordable is that
**only one modelled body in the whole house sat inside the old band at all**
(`FURN-M-BATH2-CAB` at 48" on `W-M-HS1`), so the band was pure future-proofing and its
height was a policy choice rather than a measurement. The 44" course still covers it.

**Three of the four anchors the old prose named were never this file's business.** Valve
body, tub spout and shower arm are the plumber's rough-in blocking, set with the rough-in.
Only the grab bar is finish backing.

**What the courses gain beyond not being dadoed**: a per-bay 2x can be omitted or shifted at
the one bay a shower valve and its risers occupy. A continuous sheet cannot, and §5 of the
note already flagged that overlap as ungraded — the engine has no member-versus-`PipeRun`
check, so the old band ran through the valve plane at 0 FAIL.

**Cost is a wash and was measured, not assumed**: $674–1,086 for the three courses against
$647–1,128 for the retired band, against price rows that assume no dado. `prices.toml` keeps
`"0.75x48.0"` and `"0.75x24.0"` at 0 LF under the `glazed-green-brick` convention, because
this question will be asked again and a deleted row is a row re-derived from scratch.

**Two authored defects went with it, both at 0 FAIL and both found by eye.**
`BK-G-W-RAIL-FOOT` was a 12" block in a 24" o.c. bay: its north end lapped a stud by 1/4"
and its south end floated 10 1/4" clear of anything, so the block could be nailed at one end
only. It is cut to fill the bay now, 192 3/4"–215 1/4", and the handrail bracket at 197"
sits 4 1/4" inside it. And `W-M-E1`'s four cabinet bands carried no `start`/`length`, which
`backing_panels.py` reads as the wall's whole 36 ft — roughly 59 LF of 2x8 running south
into the living room to back nothing. They start at station 20'-0" now, in the gap between
the last BESTA unit and the first pantry, on `WIN-M-LIV-E2`'s north jamb pack so the run
begins on framing. `BK-M-E1-ROD` keeps its full run: at 82" it backs the two living-room
curtain rods, which are exactly what the other four gave up.

**The engine gained one check, not a model change.** `advisory.wall_backing_bearing`
requires both ends of every resolved band run to land within 1" of a stud face or at the
wall's own end. It found exactly one finding across 62 runs on the model as it stood — the
garage block — and no false positives, which is the whole argument for it: a rule that
reported nothing, or reported everywhere, would have been the wrong rule. The wall's own
ends are exempt, since the plates and corner pack close them and without the exemption every
full-run band reports.

**The file split rather than grew.** 17 elements became 50 and `plan/backing.py` would have
run past `AGENTS.md`'s 500 lines, so the wet courses moved to `plan/backing_wet.py` with the
course constants, following the `plan/lighting_attic.py` precedent — split by SUBJECT here
rather than by storey, because these 50 are one decision and the rest of the file is a dozen
unrelated ones. An editable file cannot `from plan import ...`, so `plan/manifest.py`
composes.

**Left out as scope.** `FURN-M-BATH2-CAB` is 60" tall from 48", so its top rail lands near
104" — above every course, old and new. A fourth course on `W-M-HS1` alone (2x8 flat at 98",
topping at 105 1/4", on a 120" wall) would close it.

## The interior pass: lighting, switching, quiet walls, the suite's north wall

2026-09-15. A reviewer noticed `RM-M-BED` has no room for a bedside table on the side the
doors are. Investigating it turned up a pattern rather than one bad dimension: **the
furniture in this house exists to satisfy clearance checks, not to plan rooms**, and the
lighting was struck against a can grid rather than against where people sleep and read. The
house priorities do not move — noise, air quality, thermal performance — and nothing below
touches a plumbing stack, a bearing line, a window station or an envelope detail.

**The mudroom had no light at all.** `RM-M-MUDROOM` is the front door and carried zero
luminaires; both devices standing in it switched lights somewhere else. Nothing reported it,
because `electrical.room_lighting` walks habitable rooms and this one is
`Occupancy.STORAGE`. Only half its ceiling was available: every `JOIST_BAY` duct on
`FS-S-WEST` — all thirteen `DU-M-ERV-R-*` radials — fans out through the WEST band, over the
bench and the window, and a 5" `ED-T-LT-CAN3` does not go there. So the cans went on the
east walk (on `D-M-ENTRY`'s and `D-M-MUD`'s shared RO centreline, both mid-bay on the truss
module) and the bench got a mark H sconce instead. The switch is a dimmer banked against
`ED-M-ENTRY-SW`, **not** on the north wall: `D-M-ENTRY` fills `W-M-N3` to within 6" of both
ends, which is the same reason that switch is where it is.

**`D-M-BED` moved 16" east and that was the only lever.** `from_node` resolves to the near
jamb, so the RO was x 154"..186" and the king's east face is at 143 7/8" — 10 1/8", against
a 24" nightstand. The bed cannot solve it by moving: west blocks `D-M-BATH2`, south and west
are the glazed walls, and the east wall carries `D-M-BED2`. One stud bay east keeps the
residue mod 16 and opens 26 1/8". The hinge stays at the east jamb so the leaf tucks into
the corner instead of sweeping the new nightstand.

**`ED-M-BED-RC2` stays behind the headboard, and that is the finding.** Relocating it east
with everything else opened an `electrical.receptacle_spacing` FAIL. The north wall's middle
space is 115 3/8" between the two ROs, so the single box that keeps every point within 6'
has to stand between x=98" and x=126 5/8" — and the bed covers all of it. 210.52(A) measures
wall, not furniture. The answer was a second box for the nightstand, not a move.

**Three quiet walls.** `W-M-BDN1`, `W-S-SBS` and `W-S-C2B` all had an empty cavity and no
channel; `INT_2X4_PARTITION` has been uninsulated since 2026-08-31, so there was not even a
batt to fall back on. All three went to a resilient-channel assembly, STC 34 → 48. `W-S-C2B`
is the one the docs never named — the 2026-08-30 pass walked the bedroom *partitions* and
this is a bearing wall. It is also the only one of the three collinear `W-S-C2*` segments
that could move alone: both its ends are tees, so the channel's 1/2" is absorbed at two
inside corners and no face steps in the open. `W-S-C2C` and `W-M-C2` are recorded as
accepted gaps for exactly that reason.

**Door widths, and a correction to the plan that prompted this.** `D-M-BED2` 2'-6" → 3'-0"
(still trimless — `trimless` lives on the DoorType, so `DT-INT-SWING36-TRIMLESS` had to be
minted, and it *replaced* the 30" rather than joining it, which would have left a catalog
entry this house does not hang). `D-M-BATH2` 2'-6" → 2'-8", growing **east**: the plan said
widen west, but this RO's west jamb is flush against `FX-M-BATH2-SINK` — the deliberate
2026-09-09 detail — and widening west would have put the opening into the vanity. 32" and
not 36" because `FURN-M-BED`'s west face is the binding dimension, not the wall run.
`D-M-BATH1` 2'-0" → 2'-6", with a `door_framing_module` suppression beside `D-M-BATH2`'s:
a 30" RO on `W-M-BAE` cuts a fourth stud at *every* station, so it is not a move that
moving can fix, and both legal stations are worse for the room.

### The laundry is not acoustically treated, by decision

`RM-M-LAUNDRY`'s ceiling gets nothing, and this is a decision recorded rather than a gap.
The LG WashTower sits under `RM-S-SUITEBATH` for 71.7% of the laundry footprint and under
`RM-S-SUITE` — the sleeping room — for the other 26.3%. `FS-S-WEST` has **no cavity
insulation** (`FloorSystem` has no field for it; it cannot even be expressed), **no
resilient channel**, and one 5/8" gypsum layer screwed direct to **open-web** trusses.

The house bought 522.2 LF of ceiling channel under exactly this argument —
`CR-LIVING-CEIL-RC` (`plan/assemblies.py`), scoped to `RM-M-LIVING` because bedrooms sit
over it. The laundry did not get it, and the structure is no excuse: it stands on
`FS-M-WEST`, a joisted deck, exactly like the living room does. The argument for leaving it
is scheduling and use, not construction — the machine runs when people are awake, and the
room is a dead-end off the hall behind a shut door, where the living room is the space the
household sits in of an evening under a bedroom. **Left as is, 2026-09-15**, and it is the
weaker half of the pair on its own merits.

The fix, if it is ever wanted, is one more `ConstructionRule` with
`applies_to="floor:ceiling_channel"` and `scope_ref="RM-M-LAUNDRY"` — the same shape as
`CR-LIVING-CEIL-RC`, and nothing else has to move for it.

`RM-B-ESS`, the 20 sf battery closet, also has no luminaire. Not in this pass's scope —
recorded so it reads as a choice rather than an oversight. **Closed 2026-10-31**: a keyless
lampholder (Q2) and an inside switch; see "Lighting review" below.

## 2026-09-16 — BM-SG-BLC goes flush; R507.4 is a flat 14' for a 6x6

The balcony is the porch roof, and flat roofs hang their joists. **Only the centre glulam went
flush.** The joists hang either side of it on LUS28Z hangers and still bear on top of BLW/BLE,
so the 9" drip cantilever and the four cast corner columns (and the moment arm in
`notes/balcony_moment_columns.md`) do not move. PT-SG-BR2/BF2 grow the joist depth to
10.59'/10.44'.

That was only possible because the "10'-0" at 48.3 ft², 5/32" of room" recorded on 2026-09-14
(above) was an **engine table bug**. `deck_tables.DECK_POST_HEIGHT_FT` stepped by tributary
area, and the 2018 IRC Table R507.4 that MN adopts is one height per size: 4x4 6'-9", 4x6 8',
6x6 14', 8x8 14', measured to the underside of the beam. Two engine gaps closed with it:
- A joist that crosses its bearing and cantilevers more than 8" past it was never tied. That
  left 0 ties on BLW/BLE and on the porch back beams, at 0 FAIL, and
  `uplift_path_coverage` now grades every declared bearing line.
- A derived face-mount hanger into a treated carrier is ZMAX and sized (LUS28Z).

## 2026-09-23 — TR-SG-LEADER-SE goes east: a runnel and a basin, not the terrace

The open item was a cast elbow and a 1'-0" shoe turning the leader south onto the terrace bed.
That keeps water off the SRW crest but puts it in the court: the bed is `W-SG-E2`'s retained,
drained fill, and its surface is the court rim at 0'-0", so a frozen bed sheds straight over the
wall. The court soakaway holds 249 cf against 222 cf of the court's own melt; the balcony's
200 sf at 50 psf ground snow is ~160 cf. The yard east of the apron is 3'-4" lower than any
surface that reaches the court, so the water goes there.

- **Runnel, not pipe:** the owner's call — an open dark U-channel on the return's top, 4"x3",
  1/4 in/ft. ~17 gpm off 200 sf at 8 in/hr against ~35 gpm at half depth. It sits under the
  balcony gutter's line, which shelters it; winter icing is accepted (heat trace was refused).
- **Why the spout bends:** straight east it would land 1'-6" from `SL-SG-STAIRPAD`. St Paul
  DSI's roof-drain handout allows lawn discharge "without creating an icy hazard on a walkway",
  so the channel turns 1'-6" south along `W-RG-EAST`'s top before its 12" scupper, and the
  basin sits 2'-6" off the pad. Square legs, because the open-channel resolver bands each leg
  on its own axis.
- **Legal basis:** MN 4714.1101.2 lets a one- or two-family dwelling discharge onto lawn that
  drains away from the building and the neighbour. IRC R801.3's 5 ft applies only on expansive
  or collapsible soils.
- **Rejected:** a buried 4" PVC run to `RG-E-BASIN` (~60 ft under the stair pad and walk D; the
  basin has 7.7 cf of margin against the 16.7 cf this adds); a small SE rain garden (inside
  every lot-line setback and near the court's excavation backfill).
- **Deferred:** a 50-55 gal rain barrel on the terrace with a diverter (fills in ~0.4" of rain
  off 200 sf). Water the soil, not the leaves (UMN/Rutgers); screen and lock the lid; off
  mid-October to mid-April.

## 2026-09-24 — Footing XPS out, the court grate to x=20', BATH2's heat accepted, sauna foam listed

- **`FT-B-S1..S4` bear on plain concrete.** `FOOTING_FPSF_20` (8" pour on 2" of 40 psi XPS)
  is replaced by `FOOTING_EXPOSED_20`, one 8" `EXPOSED_MIX` layer, so the F3 class stays. The
  owner refuses foam under a permanent bearing load (creep). Frost protection never rested on
  the board: `SL-SG-FROST-W/E/N` over the drained `FB-B-S*` stone hold it, and
  `structural.frost_depth` reads the same on all four. 60 SF of `xps:2.0` leaves the bill.
- **`AD-SG-COURT` moves to x=20'** (`FIELD_X_MID_FT + 2.0`): 2' east of `FD-SG-FIELD`, 13' off
  `FD-SG-OVERFLOW` on W1's west heel. Its basin now VOIDS `SL-SG-FLOOR`, which it never did,
  so the grate and the slab z-fought in 3D and the slab billed the basin's concrete
  (`resolve/drainage.py`; a basin outside its host is `integrity.area_drain_host`).
- **The overflow's air path is accepted.** `FD-SG-OVERFLOW`'s stone joins the sub-slab radon
  stone to the court's, which opens at the grate, and relief surcharges the house tile 3-4"
  before the pit's -123 7/16" inlet. The court's own lip is -127 7/16". The owner accepts
  both; the fix, if it is ever wanted, is a solid pipe from the pit to the court stone with a
  dip-tube water seal at the pit.
- **`RM-M-BATH2`'s floor cable is its only heat, and that is accepted** (owner): the room
  block load is approximate by design and the door opens to heated rooms.
  `mep.room_heat_source:RM-M-BATH2` is suppressed in `preferences.toml`.
- **The sauna's foil polyiso passes R316.4 on its own listing (R316.6).** The IRC has no sauna
  exemption. The board is now named, `polyiso-foil-thermax` (DuPont Thermax Sheathing), and
  `Material.thermal_barrier_listing` carries Intertek CCRR-0435 §5.5 (no thermal barrier
  required, max 4", any wall or ceiling). All five sauna assemblies and the ceiling use it.
  The plant room was left UNKNOWN here: Heatlok HFO High Lift's ESR-4073 drops the barrier
  only under a DC 315 intumescent coat (§4.3.2), which that wall does not have. Closed the
  same day with gypsum behind the membrane (next entry). R316.4's wood-panel alternative is 23/32" (IRC 2018, MN 2020),
  not 5/8"; the check says so now.

## 2026-09-24 — Service-stair landing header, plant-room gypsum, ESS closet zoned

- **`ST-G-SERVICE` hangs on a full-width header.** The flight is 36" wide (stem face to
  9'-11 5/8"), but `BM-BW-FC`/`-FE` only bracket 7'-0"..9'-7", so its east stringer landed on
  nothing. `FE` could not follow it east: it crosses `W-G-S` inside the door RO, and 9'-7" is
  the jack. `BM-BW-LAND-HDR` (3-2x12 KDAT, flush with the joists) now spans the flight's full
  width at the landing's north edge on `PT-BW-IC`/`-IE`. `IE` moved 4 3/8" east to its end,
  and both posts are now 21 3/4". The carriers hang in it on `HU28-2Z`, and the stringers hang on its north face
  on **LSCZ** (C-C-2024 p. 308: 755 lbf DF/SP, standard install). That is a new engine
  role, `stair_stringer_connector`. LSSR drops 40 → 38. `FS-BW-GARAGE` stops at its third 12"
  line, so there is no north-edge 2x8 beside the header. `structural.subfloor_oversail`
  now counts a flush beam under the sheet as framing.
- **The plant room's ccSPF wall gets 5/8" gypsum behind the membrane** (owner), closing
  `code.R316_4`. The board is the house's own `gwb`, not a new 1/2" SKU. It sits on the
  studs, dry side of the Class I membrane, so no moisture-sensitive material sees room air;
  `building_science.humid_room_finish` now stops at that membrane. The wall-bracing
  non-gypsum x1.40 lifts on both lines, which is correct. **Declined:**
  - Durock has no NFPA 275 listing, is limited to tile, brick and stucco finishes, and has no
    published E96 value.
  - DensArmor costs more and is harder to source.
  - 23/32" plywood would also meet R316.4, but it would not match the 1/2" sheathing used
    everywhere else, and the check would read it UNKNOWN until a wood-structural-panel
    marker exists.
- **`RM-B-ESS` joins `EQ-B-HP2-GYM`'s zone** for its load only. It gets no register, and a
  supply boot into the sealed Type X closet is still wrong. Every conditioned room is now in a
  zone (`notes/heat_pump_turndown.md` addendum).

## 2026-09-25 — Sheet vinyl is a Calacatta luxury sheet

- **`vinyl-sheet` is re-specified in place** to Tarkett First Class, Monaco Calacatta
  (TK1387071) or equal: 120 mil, 16 mil wear layer, 12' rolls, glue-down. It replaces the 2.0 mm
  heat-welded commercial sheet. All four rooms keep the tag: RM-S-PLANT, RM-B-BATH,
  RM-A-STUDIO and RM-A-STUBATH. The finished floor is now 0.12" above the deck, not 0.0787".
  **Declined:** Mannington Platinum Carrara. It is a 12" hexagon look, not a continuous slab.
- **The viewer draws it** as a warm white (`#f0ede7`) with a procedural `veined-marble`
  print. The print is one world-fixed 12' tile, so the pattern runs unbroken from room to room.
- **Plant room:** at 17'-0" x 8'-1" clear, one sheet covers it with no seam, so heat-welding
  is no longer needed. The 6" flash cove stays the waterproofing, pending confirmation that
  First Class may be coved (`plans/TODO.md`). The `prices.toml` row was set for the old
  product and needs re-pricing.

## 2026-09-29 — East canopy posts: 6x6 KDAT with PVC wraps

- The owner selected `EAST_POST_SYSTEM = "kdat"` after the garage-braced design in
  `a11eb5f2`. `PT-BW-RE`/`-RNE` are pinned 6x6 treated Southern Pine posts over the
  existing 3'-0" pier tops. `CCQ46SDS2.5` caps, `ABU66SS` stainless standoff bases and
  stainless cast-in anchors replace the steel variant's saddle, plate and galvanized
  anchors. The garage diaphragm remains the canopy's lateral path.
- `notes/canopy_garage_diaphragm.md` §5a hand-checks the wood at wet-service NDS Table 4D
  values. `wood_roof_post` grades each post, cap, base and pier anchor; the governing east
  ratio is about 0.23 for axial plus its own drag. The former steel and cast variants
  remain selectable and are still exercised by `test_catlin_east_post_variants.py`.
- The PVC column wrap is a nonstructural finish. Detail it as an accessible, screw-fastened
  jacket with an open drained bottom above the pier top and a vented, outward-shedding top
  below the cap. Verify KDAT moisture at or below ESR-2604 §3.2.2's 19% limit before the
  cap is fastened or the wrap is closed. This detail responds to the moisture-trap objection
  in `notes/beam_water_protection.md` for the different, open balcony posts; it does not
  claim PVC itself keeps the wood dry.

## 2026-09-30 — North-entry snow retention is east-side only

- The owner removed `CN-BW-SNOW-W-1` and `CN-BW-SNOW-W-2`: there is no entrance or walking
  route under the west eave. Keep `CN-BW-SNOW-E-1` and `CN-BW-SNOW-E-2` over the east-side
  entrance and tier approach. The supplier sizes the remaining rails and clamps for drift;
  see `notes/north_entry_structure.md` §5.

## 2026-10-01 — RM-M-CLOSET fitted out: two PAX frames, BESTA drawers, pegs, a lit mirror

- The 96" shelf-and-rod (`FURN-M-CLOSET-SHELF`) and `BK-M-CLN-ROD` are gone. Everything in
  the closet now lives in `plan/closet.py`, with its types in `plan/closet_types.py`.
- North wall: a 32" custom bay (rods at 80"/40", valance and shoe deck on the PAX lines),
  then two open 39 3/8" x 92 7/8" **wall-mounted** PAX frames. Three 39" frames do not fit
  the 111 1/4" wall. They are open frames because the aisle is ~31" and an east door would
  swing over the mirror.
- The frames hang on IKEA's rail, but they are authored `MountKind.FLOOR`.
  `advisory.wall_backing_present` grades a WALL mount at the body's bottom, and a 93" frame
  fastens at its top. `BK-M-CLN-PAX`/`-CLN2-PAX` at 86" are the real rail backing.
- West wall: two BESTA drawer units, south-justified. The north unit sits under the lower
  rod's west ~16"; the owner accepted that.
- South wall: a 42" peg rail. The switch moved there from the west wall, where it would
  have been behind the hanging clothes. East wall: a 24" x 60" hardwired lit mirror with
  its own switch.
- Both cans moved from y 15'-8" to 15'-0" for NEC 410.16(C)(3)'s 6" clearance to closet
  storage space. Nothing grades that rule.
- The PAX strips (IKEA OVERSIDAN, mark E2) run off a TRADFRI driver plugged into
  `ED-M-CLOSET-RC1`, which is switched with the cans.

## 2026-10-01 — RM-M-CLOSET west wall changes to two SEKTION drawer cabinets

- `FURN-M-CLOSET-BESTA-N` and `-S` are replaced by two IKEA SEKTION / MAXIMERA
  24x15x30 three-drawer cabinets, SKU 296.240.12. Each is 24" wide, for a 48" run;
  the 15" system-depth boxes measure 15 1/2" overall. Four 4 1/2" legs support each
  cabinet, and a single low-silica quartz slab spans both with a 1" front oversail.
- The nominal finished height is 36". At the 39" lower rod, the 15 1/2" directly over the
  north cabinet is not usable for hanging clothes; the remaining clear rod section beyond
  the cabinet face remains available for short hangs.
- `CT-M-CLOSET` adds 5.50 SF to the quartz countertop takeoff. The furniture allowance
  reflects the IKEA set plus legs, with rail and handles included in its high range.

## 2026-10-02 — RM-M-CLOSET east PAX split into two 19 5/8" frames

- `FURN-M-CLOSET-PAX-HANG` (one 39 3/8" frame: low drawer, dress rail, two shelves) is now
  two 19 5/8" wall-mounted PAX frames in the same slot, 5/8" off the east wall.
  `FURN-M-CLOSET-PAX-DRESS` keeps its uid: a dress rail at 61 1/2" in the frame (~61" clear
  below) and three shelves above, no drawer. `FURN-M-CLOSET-PAX-DOUBLE` has two rails on the
  custom bay's 79"/39" lines and one shelf at 81 1/2", leaving a ~10" top cubby.
- Each frame gets an 18" OVERSIDAN (`LR-M-CLOSET-PAX-DRESS`/`-DOUBLE`) on the same TRADFRI
  driver: 74" of strip, 11.6 W of 30 W.
- New plan symbols `wardrobe-dress` and `wardrobe-double-hang` replace `wardrobe-hang`.

## 2026-10-02 — closet peg rail promoted to the shared furniture catalog

- `FURN-M-CLOSET-PEGS` is now a `STARTER_FURNITURE_TYPES` entry in the engine library. Its
  42" wall-mounted type is available to every house; Catlin still authors its room-specific
  location in `plan/closet.py`.
- The Catlin allowance stays keyed to `FURN-M-CLOSET-PEGS` in `prices.toml`.

## 2026-10-02 — clearance variants and porch lounge promoted to shared furniture catalog

- `FT-DINING-8-OPEN-CORNERS` and `FT-SOFA-84-SEAT-BAND` now live in the engine's
  `STARTER_FURNITURE_TYPES`. They preserve the full chair and walk-band reach while excluding
  floor that chairs do not occupy: the dining table omits its corner squares, and the sofa's
  30" walk band matches its approximately 60 1/2" seat span.
- `FT-PORCH-LOUNGE-27` is also shared, with the Loll Lollygagger's manufacturer-cut dimensions
  and all-weather construction in its source. The Catlin placements still identify the
  selected product and its existing tag; no pricing change was made.
- Catlin chose the 37 lb recycled-HDPE chair for the curtained, unheated porch: it needs no
  cushion, fabric or rust-prone fastener, and its arms serve as the side tables.
- Existing type tags and Catlin price rows remain unchanged; `manifest.py` gets all three
  through the starter catalog tuple.

## 2026-10-02 — BED1-3 wardrobes: IKEA PAX, as the master closet

- The three free-standing 48" sliding wardrobes (`FURN-WARDROBE-48`) are PAX now, placed in
  `plan/bedroom_wardrobes.py` with types in `plan/bedroom_wardrobe_types.py`. Every frame
  hangs on its rail, authored FLOOR at 1/4" for the reason `plan/closet.py` gives, and
  `BK-S-BW1/BW2/BD2-PAX` (2x8 at 86") are the rail backing, landing stud to stud.
- **BED1 and BED2**: a PAX/GRIMO corner set (s89560818, 43 3/8" L both ways, two 19 1/2"
  doors) in the SW corner, frame on the west wall, plus a doorless 19 5/8" six-shelf frame
  up to the door. The frame's listing says to leave 7.6" from the corner wall to the rail
  when a corner unit is fitted, and to set the corner unit first. `FURN-S-BED1/2-WARD` keep
  their uids as the corner sets.
- **The doors moved 2 1/2" north to make the 19 5/8" frame fit** (D-S-BED1 15'-10 1/2",
  D-S-BED2 24'-6 1/2"). The south casing is omitted and the side panel scribed to the jamb.
  Each now cuts one stud more than its module station, and
  `structural.door_framing_module:D-S-BED1/2` are suppressed as accepted. Hinges stay north.
  The switches moved to the north walls (x 24'-8"). `ED-S-BED1-RC4`/`ED-S-BED2-RC4` moved
  east of the L (x 26'-7").
- **Two receptacles are deleted, not moved.** `ED-S-BED1-RC5` stood behind the corner set,
  and the cabinet run now breaks that wall space. `ED-S-BED2-RC5` landed inside D-S-BED2's
  shifted rough opening, and nothing graded that. From today's north jamb, the run to
  `ED-S-BED2-RC1` is ~4'-4". `electrical.receptacle_spacing` passes all three bedrooms.
- **BED3**: two 39 3/8" frames on the south wall from 5/8" off the east wall (two rods at
  the east end, six shelves at the west). In front of them is an AULI/MEHAMN pair (095.603.08,
  78 3/4" x 92 7/8", 3 1/8" deep), mirror panel west. The wall-mounted 92 7/8" frame's own
  listing says it takes a sliding door at a 94 1/2" ceiling, and BED3 has 8'-10 1/4".
  West of the pair stands a doorless 19 5/8" six-shelf frame, as in BED1/2
  (`FURN-S-BED3-PAX-OPEN`, x 27'-2 3/8"..28'-10").
  `FURN-S-BED3-WARD` keeps its uid as the pair. `ED-S-BED3-RC4` moved to x 25'-6", and
  `ED-S-BED3-RC3` to y 29'-9".
- **BED3's bed is a FULL now (owner).** The queen's 18" side-access zone ran 5 3/8" into the
  sliders, and neither the bed (3/8" off the north wall) nor the wardrobe could move. That was
  four UNKNOWNs for one compromise. The full's south side is at 30'-8", and the zone stops
  1 3/4" short of the doors: ~20" of floor in front of them.
- **`ED-S-BED3-RC5` is new**, on W-S-BW4 at y 34'-0" behind the desk. ED-S-BED3-RC1 moved
  from the NW corner to x 35'-0" (48", at the window sill), which left D-S-BED3's north
  jamb more than 12' of wall from a receptacle: a `receptacle_spacing` FAIL on HEAD.
- New plan symbols are `wardrobe-shelves`, `wardrobe-corner` (an L ring shared with the
  type's `footprint_shape`) and `wardrobe-sliding-pair`. The corner symbol's frame first
  drew at 20 1/2" (clamped to the L's notch); it is the full 39 3/8" along the wall, its
  corner-end half behind the corner unit's end.

## 2026-10-02 — HP1 under the open-ended north-entry canopy

- Owner assumes Gree accepts the open-ended canopy configuration and selected the
  studied north-facing position west of PT-BW-PE. EQ-M-HP1-OD moved 7'-10" west to
  centre (26'-9 1/2", 37'-8 17/32"). The 6" rear gap, base at -14" and 18" stand remain;
  its service end is 12" west of the pier and the fan is 57 15/16" from the garage wall.
- SL-M-HP1PAD, its four stand legs and four anchors moved with the cabinet. The site
  drainage rectangle follows the pad. Walk C recesses round it with a 3" gravel strip
  for defrost, retaining 39 3/4" of passage, and extends through the vacated east pocket
  to walk D. Net sidewalk quantity still rounds to 577.8 sf / 7.13 cy.
- ED-M-HP1-DISC stays at x 32'-5". Its 30" × 36" working rectangle is now paved and
  clear of the cabinet, pad and both canopy piers; it remains within sight of the unit.
  The north-wall refrigerant penetration/riser follows the new cabinet; developed
  length and field charge are installation measurements, not modelled geometry.
- The assumption is recorded in the HP1 canopy siting study. Regression checks
  verify physical access and matching geometry without claiming manufacturer approval.

## 2026-10-02 — HP1 pad joins the entry walk pour

- At the owner's direction, SL-M-HP1PAD and SL-WK-C meet on the pad's west, north and east
  edges as one continuous concrete pour. The heat pump is bolted down afterward; its
  northward defrost drainage runs onto the walk. Walk C now leaves 42 3/4" of paving beyond
  the pad, and the sidewalk takeoff is 580.1 sf / 7.16 cy.

## 2026-10-02 — BED1-3 PAX frames changed to white

- The second-story bedroom PAX frames and shelves use `pax-frame-white` through their
  furniture types' `wood_material_ref`, shared by the viewer and glTF export. The GRIMO
  doors and AULI/MEHAMN sliding panels retain their existing colors.

## 2026-10-02 — Hall-bath linen closet becomes three SEKTION high cabinets

- `FURN-S-BATH1-CLOSET` retains its uid as the west 24x24x90 frame; `-C` and `-E` complete
  the 72" run. All use matte white VOXTORP upper doors (30+20") on 4 1/2" legs: 94 1/2"
  installed, with 24" frame/rail depth and 24 7/8" including fronts.
- Owner keeps the toilet and plumbing exactly where they are. Its body overlaps the west
  and centre lower drawer sweeps, so both lower 15" modules become OPEN shelf bays, without
  a door or drawer. One 10" drawer remains above each, at 34 1/2" AFF, above the WC's
  29 1/8" top. East keeps all three drawers; five visible drawers across the run.
- Hollow symbol geometry models the shelves and drawer boxes. A 3D sweep regression checks
  access because the model's individual clearance zones have no height. Upper doors also
  clear the WC vertically. Required clearances pass; the east cabinet/end cover enter the
  vanity's recommended rectangle by 0.38", left visible as two UNKNOWN advisories.
- FÖRBÄTTRA matte white 005.678.37 closes the east end: actual 1/2" thickness, 24 5/8" depth,
  front flush, rear 1/4" sealed gap. A 3/8" site scribe closes the west end. Two 2x8 backing
  bands at storey elevations 90..97 1/4" carry the high rail across W-S-BD-N / -N1B.
- The old heat polygon ran under the generic closet. Its replacement uses the clear floor
  around and north of the toilet, holding 2" from fixed storage/fixtures/walls and over 7"
  from the drain. 26.821 sf preserves DHEHK12027 (26.7 sf, 338 W) and 612 Btu/h against the
  room's 606 Btu/h loss. The electric heat keepout check now recognizes fixed floor storage.
- Configured price rows count two open units and one drawer unit, including shelves,
  hinges, legs, rail and plinth. Trim is separate; material $3,312..3,900 and installation
  $490..1,160. The retired generic row has no instance. Plan/order: the bath1 SEKTION closet plan.

## 2026-10-02 — BED3 heat-pump supply becomes a straight side collar

- `DU-S-HP-BED3` retains its uid and runs straight east from the supply trunk at
  y=27'-6", centreline 100 1/8" above the second-storey datum, matching BED1/2.
  `DU-S-HP-BED3-RISE` is removed; `REG-S-HP-BED3` retains its uid as a 12x6 high
  sidewall grille on W-S-BW3 above D-S-BED3's header. Diameter and flow stay 6" / 80 cfm.
- The collar's south edge is 1/2" north of the door's south king; W-S-BD2's stud face
  is farther south. EQ-S-ERV-MIX is trimmed 1/2" at its south end (29 1/2" to 29"
  long, north end fixed), providing 2" to the supply branch. The unchanged 28" return
  grille remains wholly inside the plenum, with 1/4" at its south edge; the ERV drop
  and return-duct connection remain inside it.
- The same field details as BED1/2 apply: close the shadow gap between the soffit and
  wall, and cut the hall-face resilient channel locally around the collar. A regression
  measures actual framing and plenum clearance, including the corner outside the
  soffit check's clipped extent, and verifies full return-grille coverage.

## 2026-10-02 — Study 2 window seat under ST-S2A

- `plan/study_nook.py`: on W-S-SS2's south face (y=8'-9 5/8"), west to east, x 22'-0"..29'-7":
  a 1/2" FÖRBÄTTRA cover, an open 18x24x80 SEKTION shelf frame (83 1/2" top, 13" under the
  stringers at its east face) that screens the seat from D-S-STUDY2, three 24x24x15 SEKTION
  seat units (72" long, long enough to lie down on; 19 1/2" top), and a 1/2" end. Everything
  stands on a 3 1/2" 2x4 base like the living-room BESTA run. One continuous 1" top runs over
  the seats. The partition clears the door casing by about 2 1/2".
- **No drawers.** IKEA sells the 24x24x15 frame only as the fridge-top cabinet (904.997.35,
  vented top and bottom) and configures it with a 24x15 front on UTRUSTA horizontal hinges.
  It offers no MAXIMERA for this frame. Each seat therefore has a lift-up VOXTORP 602.733.42
  front. The cushion must not overhang the fronts, or they cannot lift.
- Two new symbols, `sektion-seat-base` and `sektion-open-high`
  (`library/symbols/sektion_seat.py`). `sektion-drawer-base` draws three drawers
  on legs under quartz, and `bookcase` draws in stained wood; neither matched these units.
- ED-S-STUDY2-RC3 rose from 16" to 26" AFF: at 16" it stood behind the centre seat. It is now
  the nook's lamp and charging outlet. The receptacle_spacing check still passes.
- Reading light: `ED-S-STUDY2-NOOK-SC`, a mark-K sconce (Bantam, <=4" projection, 400 lm,
  3000K), sits at 48" AFF over the west seat, the head end, where the stringers are 87" up.
  `ED-S-STUDY2-NOOK-SW`, a dimmer on CKT-LT-UPPER, sits 34" AFF in the corner by the shelves,
  so it can be reached from the seat. Both live in `plan/study_nook.py` with the casework.
- Priced from IKEA US listings read today: seat $276 core, shelf $152 frame, covers $127/$53.
- Cushion: `FURN-S-STUDY-NOOK-CUSHION`, one 72" x 24 3/8" x 3" HR-foam piece (the
  FT-STUDY-BENCH spec) on the 19 1/2" top. It settles to a ~21" seat and lies at 22 1/2",
  20" under the stringers at the foot cubby. Its front is held 1/2" behind the VOXTORP faces so
  the lift-up fronts clear it. New `seat-cushion` symbol. A custom-cushion allowance of $350..750.
- Follow-up, not modelled: a finish on the raked stair underside over the seat (there is no
  raked-soffit schema).

## 2026-10-03 — BED1 and BED2 PAX shelf frames at the east ends of the L

- Each SW corner wardrobe gains a second white, doorless 19 5/8" PAX six-shelf frame,
  duplicating the existing north-end frame. `FURN-S-BED1/2-PAX-SHELF-EAST` sit on the
  south walls, x 25'-8 3/4"..27'-4 3/8", with their fronts flush with the corner returns.
  `BK-S-SS2/BD1-PAX-EAST` provide 2x8 rail backing at 86", spanning studs at 32"..80"
  from the wall starts. The BED1 rail reaches the backing through the resilient channel.
- `ED-S-BED1/2-RC4` move 17" east to x 28'-0": the old stations were inside the added
  frames. Each outlet plate's west edge clears the cabinet by 5 5/8". Receptacle spacing
  still passes in both rooms; circuits, mounting heights and uids are retained.
- `REG-S-RET-BED1/2` move 4" east to x 28'-1", leaving 5 1/8" from the cabinet end to
  each grille's west edge. Each remains in its south-wall I-joist bay at y 9'-9" / 18'-4";
  `DU-M-ERV-R-BED1/2` extend to match. The direct ERV interference and deck-hole checks pass.
  Heat-pump supply grilles and branches stay in place, per the owner's clarification.
- BED1's twin bed moves 1/64" east, per the owner's follow-up, bringing its foot gap
  from 17.9899606" to 18.0055856". The strict clearance regression is retained without
  an exception; no required/recommended clearance or door swing conflicts are introduced.
  The narrow PAX takeoff grows 3 → 5.

## 2026-10-03 — Main bedroom bed and nightstand exchange sides

- `FURN-M-BED` moves 18" east, from a 103 7/8" to a 121 7/8" x centre. Its north-south
  position is unchanged. The bed now spans x=81 7/8"..161 7/8".
- `FURN-M-BED-NIGHTSTAND-E` becomes `FURN-M-BED-NIGHTSTAND-W`, retaining its uid and
  north-south position. It sits flush against the bed's west face, centred at x=69 7/8".
  That is an 86" west move between object centres: a 60" move would put the 24" table
  inside the shifted bed's 80" footprint. The table spans x=57 7/8"..81 7/8", with 1 1/4"
  to D-M-BATH2's east jamb.
- `ED-M-BED-RC8`, the table's dedicated outlet, moves onto W-M-BDN1 at the table centre.
  `ED-M-BED-RC9` remains on that wall near the table's west edge; both 4" boxes have 7"
  between their edges. The elevation fixture key follows the `-W` tag.

## 2026-10-03 — Main bedroom desk moves to the east wall

- `D-M-BED2` moves north one 16" stud bay on W-M-C1, preserving its uid, 36" width,
  trimless type and swing into the living room. Its opening now runs y=6'-9"..9'-9",
  leaving 3'-3" of wall north of it. A second bay is unnecessary.
- `FURN-M-BED-DESK` retains its uid and HEMNES 61" type, moves to x=16'-6 3/4" and
  rotates to -90 degrees, with its back toward the east wall. Its y centre stays
  3'-1 3/4", so the 36" chair/drawer zone remains south of the king's foot. The desk
  ends at y=5'-8 1/4", 12 3/4" south of the doorway, with about 1/2" at the wall.
- `ED-M-BED-SW2` and `ED-M-BED-FAN-SW` follow the doorway 16" north to y=6'-3" and
  5'-11". The fan-switch box clears the desk's north end by 3/4"; both remain above
  the desktop at 48" AFF.
- Resolved bedroom geometry and clearances pass; the full house check introduces no
  bedroom failures or advisories from this move.

## 2026-10-03 — Fourth counter-height east window

- Added `WIN-M-LIV-E3`, matching E2/EAST-MID's WT-2748 (27x48"), sill 2'-10",
  head 6'-10", with its own 2" live-edge oak stool flush with the existing slab.
- Owner chose E2 one 16" bay south and EAST-MID one bay north: centres 12'/16'/20'.
  Each 21" RO pier leaves 15" between independent jack/king packs. E2 gives up its
  BED1 column; its curtain rod follows. The pantry, cabinets and counter stay put.
- E2's south king clears the fireplace brick by 3/4". RC14 moves onto the brick's
  north jamb at y=124 1/8"; RC3/15 use the piers at 168"/216". RC16 at 258 1/8"
  has a standard 2 3/4" single-gang plate, clearing the king and pantry by 1/4".
  The four outlets cover the north slab within 24"; no countertop pop-ups are needed.
  The dining thermostat moves to y=168", 54" AFF above RC3. Device uids/circuits persist.
- Retired `BWP-M-E1-0174`: the new 21" piers cannot count as braced panels.
  `BWP-M-E1-0238` becomes `BWP-M-E1-0254`, retaining its uid/NE hold-down, from
  y=253 1/2" to 401". East bracing totals 15'-2" against 12.56' required (1.21x).
  Geometry regressions measure actual jambs, device clearance, counter coverage and stool tops.

## 2026-10-03 — Main bedroom bed centred between doors, matching narrow nightstands

- Centre `FURN-M-BED` between D-M-BATH2's east rough-opening jamb at x=56.635" and
  D-M-BED's west jamb at x=170": x=113.3175", an 8.5575" west move. Its north-south
  position, king type and uid stay the same.
- Each side has 16.6825" between bed and opening. Replace the 24" west table with a
  generic 16" x 16" x 26" nightstand, preserving its uid, and add a matching east table.
  This is the largest whole-inch width that fits, leaving 0.6825" to each opening when
  flush with the bed. A retail product remains unselected.
- Table centres are x=65.3175" and 161.3175", both y=145.625", backed onto the bedroom
  wall face. Resolved footprints clear both door swing sectors and the other furniture;
  both tables join the bed's placement group and count as two in the takeoff.

## 2026-10-03 — Second-storey suite gets matching narrow nightstands

- Add `FURN-S-SUITE-NIGHTSTAND-W/E` beside `FURN-S-SUITE-BED`, using the existing
  generic 16" x 16" x 26" `FURN-NIGHTSTAND-16`. Each is flush with its bed side and
  backs onto the walnut paneling at y=263.875", leaving 5.28" west and 4.20" east
  to the side-wall finish faces. The bed keeps its position.
- Both tables fit inside the room, clear the other furniture and join the bed's
  placement group. The takeoff adds two second-storey tables; bed access stays clear.
  The house check has zero failures and no new nonpassing findings; 23 existing
  second-storey furniture and elevation tests pass. Rebuilt the JSON model.

## 2026-10-03 — East wall, take two: symmetric fireplace, fillers, peninsula 2" north

- **Fireplace.** E3 had left the brick off-centre between its windows (E1 19 3/4" south of
  it, E2 3 3/4" north). `WIN-M-LIV-E1` moved 16" north to 5'-4", the mirror of E2 about
  y=104"; both ROs are 3 3/4" off the brick, and E1 no longer columns with `WIN-S-STUDY3`.
  Its rod followed, `BWP-M-E1-0000` grew 34 1/2" -> 50 1/2" (east line 16'-6" provided),
  RC4 moved 68" -> 44" in the south pier and RC17 mirrors RC14 on the south brick jamb.
- **Living run.** Re-composed about the brick: B36 under each of E1/E2 centred 1 1/4" off
  its window away from the brick; the north bank B15/B30/B15 symmetric about E3. Uids
  follow the elements in order; one surplus south unit is deleted.
- **Fillers are elements.** Three FÖRBÄTTRA filler types (2 3/8", 2 1/8", 1/2"), priced,
  and countertop hosts, so no void shows in 3D between cabinets.
- **North run.** `W-M-PAN-E` moved 5/8" east rather than scribe `FURN-M-KIT-E1`; the pantry
  is 70 7/8" clear and its climbable shelving widened with it (gabled ~35 1/16", 0.028").
  `BWP-M-N1-0094`/`BWP-M-N1B-0000` re-split at the moved tee, same total.
- **Peninsula 2" north**, so the range sits flush between the two carousels. The mixer
  garage now stands wholly on the peninsula carousel's corner square; the support box is
  deleted. The bar top is 11 5/8" x 122 1/2" to the tall bank (34%, so quartz is no longer an
  alternative). `FURN-M-KIT-WN3`/`-WN3-ST`, `LR-M-KIT-E-WN3` and `BK-M-E1-LOW` are deleted:
  only a 14" slot was left between the garage and the hood. CAN4 re-centred on the landing.
- **Deviation from the plan, measured:** the stools did NOT re-centre on the 122 1/2" bar.
  `FURN-M-KIT-STOOL3` at +12" would have stood inside `FURN-M-KIT-PANTRY-S1`; they keep
  their x on the west 98 1/2" and moved only the 2" north.
- **Receptacles.** KGF4/KMX1 moved with the garage (326"/338 3/4"), KGF3 into the landing
  (349 1/4"). KMX1 and KGF3 were nudged off the plan's 337"/350 3/8" because both
  stations put the box on the 28'-0"/29'-4" studs; each is now beside its stud.
- **Engine: countertops are drawn** (`resolve/geometry_countertops.py`). The slab draws in
  its own material in the viewer and the GLB, and a hosted cabinet skips its symbol's grey
  `counter` parts. A `sink-base` or `vanity` host keeps its own cut-out counter and the slab
  is cut back to its footprint. `oak-counter`/`live-edge-white-oak` name the `oak-board` 3D
  recipe, so the slabs and stools draw with grain. Known residue: the sink base's own
  counter bands stay in the symbol's grey.

## 2026-10-03 — Close kitchen runs with stock frames and detailed support

- Extend the pantry partition 2 3/8 east and recompose the north bases as B12/DW24/
  sinkB36/B18; delete the E2 filler. Move sink, dishwasher, disposer and aligned drain,
  sleeve and cleanout 5/8 west, leaving the sink window on its grid. Widen the pantry
  shelves to73 1/4, with two36 1/4 clear bays and a3/4 middle gable. Redistribute the
  adjacent braced-wall segments at the moved tee without changing their total length.
- Merge the west north uppers intoW36 plus20 stacker, shift bridge/flank, and replace
  WN1 with the26x26x30 diagonal wall corner at73 1/2. Add eastW12-30; lights mount to
  actual undersides. One polygon supplies corner symbol, collision footprint and GLB geometry.
- Garage doors now face west. Replace the upper custom carcass with stock902.653.88 at76;
  its installed type has no legs or counter. Custom lower supports it through aligned
  sidewalls and each box has independent wall restraint. Add top bracket backing and
  corner restraint on both walls, with blocking ends on framing.
- Shift S1/S2 and their tops11 5/8 north, meeting the garage. Replace deep custom tops
  with shallow stock202.654.57 on supported rear bays, including closure decks, restraint
  bridges and exposed end cover. Detail actual9 1/4 setback separately from nominal9.
  Add a12-inch living door/shelf wall-frame cabinet on an anchored plinth; reuse the old
  north filler's UID and leave only a1/8 sealed installation joint.
- Shorten oak bar and projecting back panel to73 1/2; reserve25 to the pantry front
  and space stools24 1/2 apart. Finish remaining backs flush with paint/edge banding.
  Preserve pantry swing-out hardware; regression tests cover full door/rack deployment,
  stool fit and the garage's supported pull-out. Correct countertop trimming for runs
  travelling against cabinet local+x so shortened north-facing slabs remain continuous.
- Update stock-frame/support/finish price rows, countertop hosts and living slab extent;
  remove custom upper/top and filler rows. Preserve surviving cabinet UIDs. The dimensioned
  specification is notes/kitchen_stock_cabinet_details.md; nominal module depths are not
  shop cuts. Normal tops remain103 1/2; verify the garage's narrow106-inch ceiling reveal.
- **Validation:** final house checks: 1,841 pass, zero failures, 43 existing unknowns.
  `scripts/verify.sh --fast` passed (8,159 engine tests; both houses and lint passed).
  Affected geometry, millwork, plumbing, takeoff, floor-finish and elevation tests passed;
  JSON/IFC and GLB built, and UI typecheck/tests/build passed. Reviewed the kitchen plan,
  north/east interior elevations and geometry read from the emitted GLB.
- The refreshed elevation snapshot also records already-present bedroom furnishings
  missing from the prior snapshot. Kitchen top backing is tested as emitted framing,
  not merely authored bands; the new 2x6 bands add 28 LF of ordered lumber.

## 2026-10-03 — RM-M-CLOSET west end: 29 1/2" PAX and a SuperSlide wire corner

- The 32" custom bay (two rods, valance, shoe deck), both SEKTION drawer units and their
  quartz slab `CT-M-CLOSET` are gone. Quartz drops 5.50 SF (78.47 → 72.97 SF). The retired
  `prices.toml` rows stay priced at 0 ea and are listed under `[retired]`.
- West wall: `FURN-M-CLOSET-PAX-WEST`, a 29 1/2" wall-mounted PAX (SKU 605.890.06, $180)
  against the south wall, double-hung on the 79"/39" rails, with a 28" OVERSIDAN. It leaves
  24 3/4" of corner on the west wall. The north wall keeps its 32".
- North wall, east slot: the two 19 5/8" frames (DRESS, DOUBLE) are one 39 3/8" frame
  again, `FURN-M-CLOSET-PAX-HANG` (keeps DRESS's uid). It has PAX-SHOW's drawers, two of
  them glass-front, under one long rail at 86" (~40" of hang), with no upper shelves. New
  plan symbol `wardrobe-show-hang`. One 38" OVERSIDAN replaces the two 18" strips, so the
  driver runs 104" of strip, 16.3 W of 30 W, three of nine sources.
- The corner: `FURN-M-CLOSET-CORNER-HI`/`-LO`, two tiers of ClosetMaid SuperSlide nickel
  wire with rods on the PAX rail lines. Each tier is an L of 12" shelf, 32" north and
  24 3/4" west, with its ends screwed to the PAX side panels and a 56333 corner bar
  joining the rods. New engine plan symbol `closet-corner-wire`: the type's L ring, a wire
  hatch, and the rod rounding the inner corner.
- **Confirm before buying:** the west leg leaves only ~2 1/2" of straight rod past the
  corner bar. If the bar's clip needs more, cut the shelf on site so the bar lands at the
  panel.
- Pegs moved 4 3/8" east to x 10'-4 3/8"..13'-10 3/8" to clear PAX-WEST. Casing isn't
  modelled: a 2 1/2" casing on D-M-BED clears the rail end by ~3/4"; a 3 1/2" one would not.
- Backing: `BK-M-BA2E2-PAX` (86") for the new rail, and `BK-M-CLN-WIRE-HI`/`-LO` (72"/32")
  for the north-leg clips. The west leg lands in BA2E2's HIGH and GRAB courses. Every new
  band end sits on a stud face.
- NEC 410.16(C)(3), re-measured: CAN1 is ~7 3/4" from PAX-WEST's face and ~6 5/8" from the
  corner's 24" rod zone, so both cans stay.
- Engine fix: `electrical.receptacle_spacing` let a counterless cabinet behind a partition
  break the neighbouring room's wall space (PAX-WEST failed RM-M-BED). A cabinet now breaks
  only the ring its centroid stands in. The living-room test had been passing because of
  that bug, through `FURN-M-PANTRY-SHELVES`; it now measures the merged tall bank.


## 2026-10-03 — East pantry tops restored to 24-inch depth

- `FURN-M-KIT-PANTRY-S1-ST` and `-S2-ST` use custom `FT-KIT-DEEP24-20`
  carcasses, flush to the east wall and matching the tall frames and garage upper.
  Their UIDs, 24-inch widths, 20-inch heights and 83 1/2-inch bottoms remain.
- Remove the two rear decks and south rear-bay end cover, their types and price rows;
  restore the custom-top estimate. Installation details K4 now describe full-depth
  bearing and wall restraint, with no rear bay.
- Validation: nine kitchen tests passed; house checks reported 1,839 pass, zero fail,
  43 unknown; JSON build passed. Remove only the nine snapshot entries for the deleted
  supports. The remaining elevation snapshot differences concern concurrent sink,
  disposer and drain edits, rather than the pantry tops.


## 2026-10-03 — East pantry tops changed to stock 15-inch frames

- Supersedes the custom-top selection above. Both pantry stackers use `SEKT-TS24-15`,
  stock IKEA 904.997.35 frames, 24 wide by 24 deep by 15 high, flush to the tall units.
  Bottoms remain 83 1/2 AFF; tops are now 98 1/2. A 30-high frame would top at 113 1/2,
  above the approximately 106 9/16 finished ceiling.
- Remove the unused custom 24x24x20 type and estimate, activate the stock top price row,
  record the stock SKU, and revise installation detail K4. Add `BK-M-E1-PANTRY-TOP`
  at 95 1/2–99 framing datum to catch the lower factory rail; its ends sit on stud faces.
- Validation: eight kitchen tests pass, including pantry footprints/heights, pricing and
  emitted backing. House checks: 1,840 pass, zero fail, 43 unknown. Two concurrent sink
  tests and seven sink/disposer/drain elevation snapshot differences remain unrelated.
  Update only the pantry-top and added-backing entries in the elevation snapshot.


## 2026-10-03 — Centre a standard 32-inch single bowl beneath the kitchen window

- Replace the generic 33-inch double bowl with `FX-KITCHEN-SINK-32-SINGLE`:
  32x19 exterior, 30x17 uninterrupted bowl, 10 deep. Kraus KHU100-32 supplies the
  dimensional reference; no brand is committed. The 32x22 placement envelope includes
  a three-inch rear zone for the quartz-mounted faucet.
- Sink and faucet centre x=352 on the fixed window, 5/8 east inside the unchanged
  36-inch base centred x=351 3/8. Countertop fixture references resolve local opening
  polygons into world coordinates; the north quartz slab replaces the base's centred
  schematic counter, so its 30x17 opening follows the sink in the viewer and GLB.
- Rim meets the 3 cm quartz underside at 34.819 AFF; bowl bottom 24.819. Disposer
  follows that lower bottom and the rear-centre drain at x=352, y=416 7/8. Sleeve,
  cleanout and first two basement drain points move together; subsequent points stay put.
  Kitchen DFU/WSFU remain 2.0 / 1.5. Activate one new sink estimate row and retire the old.
- Correct the earlier flange-clearance estimate: with 3/4 cabinet sides, the tight east
  clearance is 5/8, west 1 7/8. Actual template, clip access, support, corner radii and
  faucet drilling remain fabrication checks; the rectangular model is not a cut template.
- Validation: targeted kitchen/countertop/symbol/plumbing tests, reviewed seven intended
  sink/disposer/drain elevation snapshot changes, plan/3D geometry preview, priced takeoff,
  JSON and framed IFC builds. House validation has zero failures and no added unknowns.
- Broader verification: 8,199 fast engine tests passed, 26 skipped; the sole failure
  was the framing bid snapshot missing the concurrent pantry-top blocking board. Review
  and refresh that snapshot, then its regression passes. Starter and Catlin check suites
  each pass all 295 checks; source Ruff passes. Final Catlin report: 1,840 pass,
  zero fail, 43 unknown (unchanged unknown count).

## 2026-10-04 — Centre the RM-M-BED window seat on the west wall

- Move both seat units, paired 12-inch end cabinets, covers and cushion 1.62 inches north;
  hosted walnut tops follow. The 73-inch run spans y=43.63–116.63, centred at y=80.13
  between the finished south/north faces (6.635/153.625), with equal 36.995-inch margins.
- The SW HEMNES stays in its corner, leaving a 1.62-inch gap to the run. The open
  D-M-BATH2 leaf retains 7.37 inches of clearance; RC7 stays clear of the north end.
- Validation: reading-corner and fixture-discipline tests passed (987 passed, 12 skipped),
  JSON build passed; house checks reported 1,840 pass, zero fail, 43 unknown.

## 2026-10-04 — Peninsula top: one quartz slab, 15" knee on hidden steel bars

- **Oak bar top retired.** Its premise, that the 11 5/8" knee was 34% of depth and past
  quartz's 1/3 rule, was an arithmetic slip: on a one-piece 36 5/8" top it is 32%. The
  owner chose quartz throughout and a deeper 15" knee instead. `CT-M-KIT-PENINSULA-BAR` and
  the `oak-counter` material are deleted.
- **One notched slab**, 84 1/2 x 40, the knee 73 1/2" long from the west end panel so the
  25" pantry door/rack reserve is unchanged. No seam on the knee line. Fits a standard
  57 x 120 slab. Quartz is 80.62 SF.
- **Support.** 15" is past the 14" unsupported cap, so five 1/2 x 2 1/2 x 24 hidden flat
  bars at 16 3/8" o.c., routed flush into a 3/4 ply sub-top; SEKTION legs down 1/2" to 4"
  keep the stone at 36" and flush with the carousel slab. A 1/4" bar was rejected: it yields
  near 95 lb at a 12" tip. The bars are drawn (`FURN-M-KIT-PEN-BRACKET1..5`, steel) and
  bill per piece; the sub-top is the `cabinet-peninsula-bar-subtop` allowance (K6).
- **Stools** moved 3 3/8" south with the edge, x unchanged.
- **Engine:** `Countertop.cantilever_length` hangs a cantilever along part of a run, so a
  notched slab is one element; `countertop-bracket` is a steel symbol.


## 2026-10-04 — Master closet west PAX replaced with two wire shelf-and-rod extensions

- Replace `FURN-M-CLOSET-PAX-WEST` with `FURN-M-CLOSET-WEST-HI` and `-LO`, each
  a 29 1/2-inch by 12-inch nickel SuperSlide shelf with a separate hanging rod below.
  Keep the former PAX UID on the upper section; retain both corner placements.
- Match the corner tiers' body bottoms/tops and rod endpoints exactly. A 0.01-inch
  wall-face datum correction aligns the west-hosted rectangles with the north-hosted L.
  The installed west line is 54 1/4 inches per tier, including the corner return.
- ClosetMaid permits cutting shelves and fixed rods. `notes/closet_wire.md` records
  field-fit allowances, caps, supported shelf/rod joints and intermediate supports.
  A continuous west shelf and rod can eliminate the seam and old short corner-bar stub.
  Correct the product description: SuperSlide has a separate rod beneath the shelf.
- Remove the west PAX rail backing and 28-inch OVERSIDAN strip; keep the two north strips
  on the existing driver (9.5 W, 11.9 W with the 25% allowance). Add the extension price
  row and retire the PAX type's estimate; update only closet elevation snapshot entries.
- Validation: exact shelf/rod continuity tests, wardrobe symbols, electrical regressions,
  fixture discipline, symbol/catalog and pricing tests passed; house checks returned
  1,841 pass, zero fail, 43 unknown. JSON, framed IFC and GLB builds succeeded; symbol
  lint passed. The whole-house elevation snapshot still reports concurrent kitchen and
  breezeway changes outside this closet edit.

## 2026-10-04 — Move the bedroom/plant-room west window column south

- Move `WIN-M-BED-W1` and `WIN-S-PLANT3` one 16-inch stud bay south, from y=64 to
  y=48 inches, preserving their exact vertical column, window sizes and sill heights.
  The bedroom W1 curtain rod follows; window stools and opening framing derive the move.
- With W2 unchanged at y=128, the bedroom pair's midpoint moves from y=96 to y=88,
  halving its offset from the finished room/window-seat centre at y=80.13 (15.87 to
  7.87 inches). The plant-room centre is y=56.44: its window ends 8.44 inches south of
  centre, versus 7.56 inches north before. This favours bedroom symmetry while keeping
  the upper window close to centred; a second bay would put it 24.44 inches off centre.
- Refit the full-height bracing panels beside both openings. Each south corner panel
  narrows from 50.5 to 34.5 inches; the neighbouring north panel gains the same 16 inches,
  preserving the total braced length. Both corners retain their 33-inch south-wall return.
- Validation: 34 bracing, window-column/module and reading-corner tests passed; JSON
  build passed. House checks returned 1,841 pass, zero fail and 43 unknown.

## 2026-10-04 — Shorten the second-storey suite supply branch

- `DU-S-HP-SUITE` now runs straight 40 inches west from its takeoff on `DU-S-HP-SUP` to
  x=16'-0", where the rotated 12x6 floor boot `REG-A-HP-WEST` serves the west loft.
- Move the loft boot 6 inches west from x=16'-6" and rotate it 90 degrees. Its 75 cfm and
  the branch total of 175 cfm stay the same.
- Replace the suite's downward ceiling diffuser with a 100 cfm high sidewall grille on the
  suite face of `W-S-C2B`, centred above `D-S-SUITE` and aimed west into the bedroom. It uses
  the same 12x6 double-deflection type and mount elevation as the bedroom side grilles.
- Keep the branch exposed at its authored 100 1/8-inch centreline; it still crosses
  `W-S-C2B` above the door header.

## 2026-10-05 — D-M-BED2: 32" in-swing, push-set in a kerfed wood jamb

- The bedroom's living-room door swung into the living room's main lane. It now swings
  into `RM-M-BED`, hinged on the SOUTH jamb (`flip_hinge=True`), and is 32" (~29 1/2"
  clear, down from ~33"; the owner accepted that step back from the 2026-09-15 widening).
- New house type `DT-INT-SWING32-TRIMLESS-PUSH`. An EzyJamb-type concealed frame is flush
  only on its PULL side, so an in-swing one reads flush in the bedroom and shows a ~5 1/2"
  recess in the living room. EzyJamb's in-swing ISD solves that but is hard to install.
  Instead: a full-depth kerfed hardwood flat jamb, tear-away L-bead in both kerfs (no
  casing), a rabbeted stop at the LIVING edge with a kerf-in seal, the leaf ~5/8" behind
  that face, a ~5" wood throat on the bedroom side (opens ~90°, hinge-pin stop), a
  solid-core slab and a mortised automatic door bottom on a hardwood saddle. Standard
  sequence: jamb before drywall, slab after paint. No STC is claimed.
- Engine: `DoorType.leaf_set` ("pull" | "push", push requires `trimless`) places a
  concealed-frame leaf in the jamb depth; `geometry_door_products.concealed_leaf` and its
  UI mirror read it.
- The RO keeps its south jamb at y=6'-9" and ends at 9'-5". The open leaf parks 12 3/4"
  north of the desk. `ED-M-BED-SW2` / `ED-M-BED-FAN-SW` moved to the north (latch) side,
  at 119" / 123" along `W-M-C1`.
- `notes/floor_heights.md`: the LVP-to-carpet step becomes a hardwood saddle at +1.5000 that
  the door bottom seals on. The price row is a parts build-up estimate, not a quote.
- Validation: `haus check` 1,856 pass, 0 fail, 44 unknown (none touch this door). Goldens
  re-blessed for the narrower RO (one W-M-C1 cripple, framing bid LF, the INT_2X6_BRG_RC
  opening-perimeter detail); the elevation golden also picked up the unblessed
  FURN-M-LIVING-FIDDLE-LEAF-FIG from the "ficus" commit.


### 2026-10-05 — Living-room lift-top puzzle coffee table

- Added `FURN-M-PUZZLE-COFFEE-TABLE` in `RM-M-LIVING`, centred on the sofa/fire axis
  at (27'-3.9", 8'-8"), with its 44.5" long edge parallel to the sofa. The closed
  footprint is 44.5" x 23.8", height 18.3"; the owner specifies 23.6" when lifted.
  The removable felt-lined puzzle tray stows below the lift top above concealed storage.
- Reference: Breakwater Bay Wayfair W120117949, also sold as GOUUN Amazon B0HFJ5VTC3.
  Product links and the closed-state geometry limitation live in
  `library/placeables/furniture.py`; horizontal lift travel is unspecified.
  The furnishings allowance is Wayfair's $217.99 unit price read today, excluding
  tax, delivery and assembly.
- Moved `FURN-M-SOFA` 12" west to x=23'-4.5", retaining its east-facing rotation.
  Its local clearance type reserves 18" of seated access to the table, replacing the
  previous 30" front walk lane. Both armchairs stay put: nearest-edge table gaps are
  15.1" north and 19.6" south. Circulation goes around the group.
- Validation: closed table clears physical furniture and existing required/recommended
  access zones; takeoff counts one table. House checks: 1,856 pass, 0 fail, 44 unknown,
  with no findings involving the table or sitting group. JSON and framed IFC rebuilt.
  Elevation golden adds only the new table's base/top, with no existing heights moved.

- Shared-library promotion: the table, its product identity and the generic sofa seating
  clearance variant now live in `typehaus.library.placeables.furniture`. Stable tags retain
  the placements and price joins. Starter and empty templates include the shared product
  catalog alongside the furniture types so product references resolve in new houses.


### 2026-10-05 — Living-room hammock chair on a derived LVL line

- `FURN-M-MEDIA` is retired (no TV in this room; the pattern-language review
  C9/C10 had left it as an owner call). `FURN-M-HAMMOCK` hangs in its place, centred on
  the south wall at (26'-10", 4'-0"), back to the wall, seat 12" off the floor.
- The hang point is `HA-M-HAMMOCK`, a `SuspensionAnchor` hosted on the chair. It upgrades
  FS-S-EAST's joist line 003 (y = 4'-0", mid-span of the 18'-0" field) to a
  `2-1.75x11.875 LVL` under a fabricated two-bolt saddle and a Crosby 3-S-5 swivel.
  The line is derived, so nothing in `params/second_deck.py` changed: delete
  `plan/living_hammock.py` and its manifest line, and the floor is as authored.
- Design basis (owner): 360 lb rated, two people; impact factor 2.0 in
  `preferences.toml [structural]`. `structural.suspension_anchor` PASSes with deflection
  governing at 0.37 of L/480; `notes/hanging_seat_anchor.md` is the hand pass. Not on the
  engineering register.
- The chair type is generic (`FURN-HAMMOCK-CHAIR-MEDIUM`, sized off the La Siesta Habana
  Comfort). That product is rated 285 lb and does not meet the basis, so no product is
  recorded yet: the chair bought must state 360 lb or more.
- The elevation golden also picked up the unblessed `ED-M-LIVING-FLOOR-RC1` from the
  "floor outlet" commit.

### 2026-10-05 — Stock 20-inch uppers above the cold-storage pair

- Owner chose one 20-inch-high stock cabinet per appliance, accepting tops 10 inches
  below the previous alignment. `FURN-M-KIT-OVER-FRIDGE` and `-OVER-FREEZER` now use
  `SEKT-TS30-20`: IKEA ventilated frame 402.655.12, 30 x 24 x 20 nominal, paired
  VOXTORP matte-white 15 x 20 doors and UTRUSTA hinges (configuration 494.549.71).
- Bottoms stay 73 1/2 AFF, one inch above the Frigidaire hinge envelope; tops are
  93 1/2. Widths, depth, ganged joint on the appliance joint and two 2 7/8 end scribes
  remain. Leave the space above open, without stackers or a top filler. Detail K7 in
  `notes/kitchen_stock_cabinet_details.md` records the stock parts and installation.
- Added `BK-M-C5-COLD-TOP` at 89 1/2–96 3/4 above framing datum for the factory
  suspension rail; retained the lower restraint band. Removed the unused custom
  `FT-KIT-DEEP30-30` type and price. New cabinet allowance is $880–1,480 for the pair,
  including fronts, hinges, rail, end scribes and installation, versus $1,180–2,940
  for the custom pair; backing bills separately through framing takeoff.
- Validation: cabinet geometry/pricing, elevation golden and fixture discipline:
  1,030 passed, 12 skipped. Changed source/test lint and diff whitespace checks pass.
  House checks: 1,859 pass, zero fail. JSON and framed IFC rebuilt; elevation golden
  changes only the two cabinet tops and the added backing course.

### 2026-10-09 — Study door matches the bedroom's kerfed jamb

- `D-M-STUDY` uses `DT-INT-SWING30-GLAZED-TRIMLESS`: the same full-depth kerfed hardwood
  jamb and tear-away L-bead at both drywall faces as `D-M-BED2`, with no applied casing.
  Keep the tempered-glass wood leaf for borrowed light. Set the jamb before drywall and
  hang the slab after paint, using ordinary butt hinges and a perimeter kerf-in seal.
- The booth keeps its outward swing into `RM-M-LIVING`, so this leaf is **pull-set** at
  the living-room finish face. The bedroom's inward swing needs **push-set** at that same
  face. Matching those settings would recess the study leaf; matching the visible jamb
  treatment is the useful part. The 30" x 80" opening, uid, host, position, header and
  swing clearances stay unchanged, as do every framing member on both host walls.
- Preserve the study's open undercut above the finished floor: 15 cfm supply minus
  10 cfm extract needs 5 cfm of relief under the leaf (`plan/mep_registers.py`). Do not
  copy the bedroom's automatic door bottom or hardwood saddle. No acoustic rating claimed.
- The engine and viewer now support a glazed trimless leaf as wood stiles/rails around
  a separate transparent pane, with the same jamb, stop and shadow reveal as solid leaves.
  The displayed 4" stiles/rails and glass thickness are schematic, not supplier cut sizes.
- Door/jamb allowance is a parts estimate of $980–2,270 including installation, excluding
  the separately counted lockset, against $515–1,250 for the previous cased glazed type.
  `D-S-PLANT` keeps that ordinary cased type and its price; neither is a supplier quote.
- Validation: 1,194 relevant engine tests passed, 26 skipped; UI typecheck and geometry
  tests passed. House checks: 1,861 pass, zero fail, 52 unknown. JSON, framed IFC and GLB
  rebuilt; takeoff counts and prices one study door on its new type.

### 2026-10-09 — Wire shelves and rods in the suite and mudroom closets

- `FURN-M-MUDC-SHELF` and `FURN-S-CLOSET-SHELF` now use the established
  `closet-wire` representation through their existing 60-inch and 84-inch catalog
  types: wire-pattern plan strokes and a thin metal shelf with a separate rod below
  in 3D. Retain 16-inch depth and the 1-inch representative body on all three tiers.
- The suite has two 84-inch tiers with shelf tops at 80 and 40 inches AFF. Keep the
  original UID/tag on the upper tier and add `FURN-S-CLOSET-SHELF-LO` beneath it,
  sharing the original wall attachment and footprint. Move `BK-S-PS2-SHELF` to the
  upper clip band and add `BK-S-PS2-SHELF-LO` for the lower tier.
- The mudroom keeps one 60-inch run on its existing 66-inch mount, shelf top 67 inches.
  Purchase SKUs remain unspecified; shelf-and-rod rates still include installation
  hardware, now counting two suite units. The additional backing bills as framing.
- `notes/closet_wire.md` records cut-to-fit stock, caps, intermediate supports and
  screw attachment into the tier-specific backing courses, studs or prescribed anchors.
  Hardware dimensions come from the purchased system, rather than the model envelope.
- Validation: 1,111 focused tests passed, 14 skipped; the only failure is the
  unrelated study-door elevation snapshot. House checks: 1,863 pass, zero fail,
  52 unknown. JSON, framed IFC and GLB rebuilt and both closets reviewed in plan
  and 3D; UI typecheck, geometry tests and build pass. The full verification run
  was interrupted when the owner changed the suite to two tiers; its two framing
  takeoff failures now pass after the concurrent takeoff correction.

### 2026-10-09 — ST-S2A: a 48 1/4" notched turn, and the opening on the flight edge

- The 2026-10-08 balanced turn was compliant, but it needed a 13 1/4" curved inside well:
  49 1/4" square, with the opening dropped to the y=4'-0" joist line. That left a 21 5/8"
  strip between flight and deck, and two guard lines with a return between them.
- Now the three winders square-notch around a 12 1/4" corner notch. The turn is 48 1/4"
  square; walkline 12.594/12.469/12.595", narrow ends 6.266/6.270/6.518". The 6" narrow-end
  rule needs about 19" of inside edge at 36" clear, so a 12" notch reaches only 6.15".
- Engine: only the straight flight must be inside a winder stair's opening
  (`_stair_fits_opening`, `winder_members_fit_opening`). A turn may sit under intact deck,
  and `code.R311_7_2_stair_headroom` already probes deck framing outside the voids. Three
  new tests in `test_winder_integration.py` pin it: the turn under deck passes, a straight
  tread under deck is still refused, and a turn under a deck dropped 12" fails R311.7.2.
- FO-A-STAIR is x 21'-4 3/8"..35'-5 3/8", y 5'-9 5/8"..8'-9 5/8": the deck edge is the
  flight's south face. RL-A-STAIR is one line on it, RL-A-FLIGHT-GUARD stops at the
  25'-5 1/8" newel and RL-A-FLIGHT-SKIRT (uid restored) closes the band beneath. The y=5'-4"
  joist line moves to 5'-6", into the trimmer pack band, and the pack absorbs it. The newel's
  sister moved 1" east. Headroom over the turn reads 7.05' under FS-ATTIC.
- Validation: house checks 1,864 pass, zero fail, 52 unknown. `scripts/verify.sh` at the
  committed tree: 8,970 passed; the two `test_handoff` fingerprint failures came from that
  run's worktree setup and pass in the shared tree. Moved goldens, read before blessing:
  catlin_elevations (ST-S2A, FS-ATTIC, RL-A-*), bid framing.md (less trimmer/header LVL,
  one fewer LUS, about 26 SF more subfloor), and six section details that cut the y=5'-6"
  attic joist.

### 2026-10-10 — Wall backing follows a designated body

- Policy reversed (owner): backing is no longer authored "where a screw *might* land". A band
  stands behind a modelled body — cabinet, wardrobe, mirror, rod, shelf, peg, access panel,
  hydrant, plant stand, handrail. A grab-bar course stands only where a tub, shower or WC
  does. Each run covers whole stud bays around its body, ends on stud faces, and runs full
  length only at about 2/3 cover. Before: 106 bands, ~725 LF authored, ~280 LF with nothing
  in front. After: 74 bands, 380 LF authored.
- Deleted: every course on the seven fixture-less wet walls plus `W-S-BD-N1B` (24), the
  MID/HIGH courses backing nothing, `BK-M-BAE-GRAB`, `BK-S-BA-E1B-GRAB`, `BK-M-N1-MID`
  (a future hang), and `BK-M-BA2E-AP`. No access panel stands in front of the last one; the
  tub-deck panel is on `BK-M-TUBDK-AP`.
- Fixture walls are read off geometry, not `wall_ref`. Two of the plan's premises were
  wrong. Both main-floor WCs back onto `W-M-HS1`, so `W-M-BAE` had no grab-bar use.
  `FX-S-BATH1-SH` stands on `W-S-N3`/`W-S-CH-W`, not `W-S-BD-N`, so `BK-S-BD-N-GRAB` now backs
  the two vanity top rails. The fixtures left with no grab course are listed in
  `notes/wall_backing.md` §4.
- Re-purposed and renamed: `BK-M-BA2E2-HIGH`/`-GRAB` (closet wire clips; the GRAB also takes
  the shower), `BK-M-HS1-MID`/`-HIGH` (FURN-M-BATH2-CAB), `BK-S-SN3-MID`/`-HIGH` and
  `BK-S-BA-E1B-MID` (mirrors), `BK-S-BD-N-MID`/`-HIGH` (vanity mirrors).
- Trimmed to bays: the W-M-E1 uppers start at 272 3/4" (the pantry), not 20'-0". The 82"
  and 64" courses split into `BK-M-E1-ROD` + `BK-M-E1-STACKER` and `BK-M-E1-MID` (hood) +
  `BK-M-E1-MANTEL`. `BK-M-S1-ROD` splits into one band per rod (`-ROD-S2`). Also trimmed:
  `BK-M-C1-ROD`, `BK-M-N1-LOW`/`-DISP`, `BK-M-CLN-RACK`/`-PAX`, all four access panels, both
  attic kitchenette bands and the grab course on `W-A-STU-W`. `BK-M-S1-HYD` drops to its one bay
  now that the hydrant sits at 152", clear of stud-006.
- Bands only 1-3" over their bays were left alone (PAX rails, pegs, closet mirror, SEKTION).
- Every `advisory.wall_backing_present` PASS still passes (50 of 50, same walls).
  `wall_backing_bearing` has no floating end. Take-off: 2x8 blocking 624 -> 356 LF ordered,
  2x10 106 -> 24, 2x6 28 -> 26, 2x4 cut 58.8 -> 56.0. Framing range down $876-$1,425.
- Validation: `haus check` 0 FAIL, 69 not evaluable (unchanged). `scripts/verify.sh --fast`:
  8,799 passed, 27 skipped; the three golden failures were blocking only and re-blessed after
  reading the diffs. Those are the framing bid's four SPF blocking rows, removed `backing-*`
  members in catlin_elevations, and SL-D-STAIRVOID/-WALLTYP's backing members with their
  lumber hatches. Checks-as-tests (starter, catlin) and ruff pass.

### 2026-10-10 — Court rebar: the veneer beam on the toes, ARCH in the footing plane, FT-SG-S owns the corners

- **W-SG-BRKBM, 251 → 87 lb.** The engine graded it as a 17'-0" span between W-SG-W1/E1. The
  resolved solids show its lower 10 3/4" sitting inside FT-SG-W1/E1's 3'-0" toes, so the
  clear span is the **11'-0"** between the toe faces. `engineering/veneer_beam` now takes the
  innermost concrete the pour overlaps, footing or wall, as each support. At 11'-0", Tu is 0.935
  of §22.7.4.1's threshold, so torsion is neglected and the cage is a simple span's:
  - 2 #5 bottom, 2 #4 straight hangers, #3 cage ties @ 12";
  - 2 #5 dowels per end, cast straight in the toe (§9.7.3.8.1);
  - `end_restraint` removed.

  The steel this replaces: 3 #5 bottom, 3 #5 top hooked at fy into the walls with confining
  ties, closed #3 hoops @ 5" (135°), and #4 side bars. Flexure 0.333, deflection 0.103 on
  ℓ/600. Note §6j. The engine also gained §9.6.1.3 (4/3 As,req), and the torsion-neglected
  branch grades stirrups by §9.6.3.1.
- **W-SG-ARCH is a 12" x 12" plain strut flush with the court floor and footing tops,
  poured with the footings (owner).** It was 12" x 17 1/2", 9" below the footing plane on its
  own dig floor. SL-SG-FLOOR could not simply replace it: a 3 1/2" rim with voids is no
  strut, and a slab poured after the walls does not close the loop before backfill. The strut
  in the footing plane is the version of that idea that works:
  - strut d/c 0.40 → **0.512**; sliding FS 1.735 unchanged;
  - `FB-SG-ARCH` undercut 33" → 42", so the court has one dig plane;
  - `FO-SG-STRUT` (new uid) cuts the rim off it;
  - placement 1 is now "footings and strut".

  Free body §8b.
- **FT-SG-S runs out to out (25'-0") and W2/E2 stop at its toe line.** Before this, each south
  corner square (3'-6" x 3'-6", heel under heel) had no footing, so the outer 6" x 6" of each
  wall corner stood on stone, and the toe overlap was billed twice. Its E-W steel went from
  #4 @ 18" distribution to the side strips' #5 @ 12" transverse mat carried round the
  corners: toe 0.78, heel 0.76. The engine's sliding credit ignores the corners (FS 1.89 if
  counted, 1.735 graded). Free body §12b.
- Soakaway re-based to the new beds: 413 sf, 165 + 99 = 264 cf against 222 cf of melt, PASS
  at 1.19 (`court_soakaway_storage.md`).

### 2026-10-11 — Court rebar review: value-engineered, and 3" on the beam

- **FT-SG-S's top E-W layer covers the heels only** (`BarSpec.zone` 6'-6" each end — the side
  strips' own heel bar). The day before it ran wall to wall, called "the south tie". But
  nothing puts top tension in the court's middle 11': the footing bears up under the field,
  and the court's E-W tension (winter contraction, §11m.2) crosses at W-SG-S's horizontals.
  The bottom layer stays out to out, one bar line tying the corners into one footing, and
  went straight (45" develops it). 976.6 → 842.2 lb.
  - Engine: `zone` is now legal on a footing/pad/slab mat role and lays each bar line's two end
    pieces. `retaining_basis.bar_for_roles` never reads a zoned bar as per-foot steel.
  - Superseded: #5 @ 12" top-y wall to wall, hooked both ends (1 day).
- **W-SG-BRKBM cover 2" → 3".** Between the toes its soffit is cast on the bed, which is ACI
  Table 20.5.1.3.1's "cast against ground", and every other court pour is at 3". The 2" was
  inherited and never justified. The cost is nothing:
  - d 15.06" → 14.06";
  - flexure 0.315 → 0.333;
  - 2 #5 now meets §9.6.1.2's minimum outright instead of through the §9.6.1.3 waiver;
  - the closed ties shrink (−4.8 lb).
- Net steel since before 2026-10-10: **+148 lb**, 6,379.7 → 6,527.9 lb. The beam lost 164 lb;
  the south corners gained 313 lb where there had been no footing at all.
- Validation (first full-suite run over both days): `haus check` 0 FAIL, 69 not evaluable
  (unchanged); every court record is draft OK. Six suite failures came from these changes and
  were fixed at the cause, none by loosening a pin:
  - the rebar layout oracle was re-worked by hand at FT-SG-S's 300" length. W-SG-S's
    verticals rise 0.125" on the #5 mat; embedment is 7.75" against ldh 7.115";
  - the area/spacing band now takes a mat's area inside its cover;
  - `veneer_beam` fingerprints its bar sizes. Torsion governs now, so a smaller bar had
    stopped staling a seal;
  - FT-SG-W2/E2's trim is declared in the reference equivalence test;
  - the elevation golden is blessed for W-SG-ARCH's move only (bottom 9" up, top 3 1/2" up,
    FB-SG-ARCH with it).

### 2026-10-11 — Court rebar, after review: splices, staged backfill, the cage as placed

A reviewer's five points and two follow-ups; owner decisions marked.

- **Joint splices (owner: lap them).** FT-SG-W2/E2's 6 #4 each get a 50.1" splice bar across
  both of their joints, into W1/E1 and FT-SG-S. The engine gained
  `BarSpec.continues_into` to lay them. The W1|W2 / E1|E2 joints were graded as plain
  concrete in tension at 0.208, an uncracked reading. They now grade cracked at 0.571, like
  the runs. +67 lb.
- **Staged backfill (owner: must survive "half one side, then the other").** The three-wall
  loop alone reads FS 1.31 at a half-height difference, and 1.08 with one side empty. W1/E1
  must stay empty until the porch braces them (IRC R404.1.7), and their concrete slides with
  the U. Crediting it, the half rule holds at **1.64**. `AN-SG-BACKFILL` states the rule; no
  bracing is needed. Free body §13, with a test.
- **ARCH (owner: plain on fibre unless fibre is not enough).** It is enough: ACI §14.1.3(a)
  (soil-supported), cracks close under the loop's compression, and winter tension rides the
  S wall. Free body §8c names the three changes that would need bar.
- **Brick tolerance (owner: ±1/4").** The torsion record now grades at e + 1/4" and reads
  **0.992**. The drawing states the tolerance. It is now the whole margin.
- **Heel bars (owner: keep full width).** The reviewer's ~128 lb of shorter top bars is
  declined, for a two-way top mat and one bar mark per strip.
- **Fixed without a decision.**
  - W2/E2's south verticals now foot on FT-SG-S's mat (`_wall_base` bands each stretch of
    a wall by the footing under it).
  - BRKBM's ties no longer enter the toes (19 → 12).
  - Its dowels lap beside the bottom bars instead of on their centreline, and are laid at
    the authored 30", not the 27.58" minimum.
  - The winter check grades a spliced joint as steel rather than skipping it.
  - The beam's fingerprint now carries its bar sizes.
- Steel 6,527.9 → **6,586.0 lb**.

### 2026-10-12 — ST-S2A: remove the redundant winder newel

- Owner: remove `newel-000`. ST-S2A now states `newel_profile=None`; other stairs can
  still specify newel stock. The complete stacked boxes carry the winders, and the three
  straight stringers attach to the doubled departing rim. No member bears on the post's
  top, and removing it preserves the remaining framing and walking geometry.
- Retain FS-S-EAST's sistered joist and solid bay blocking for departing-rim reactions;
  its source and the winder basis no longer attribute a reaction to the removed post.
- The support report mentions a newel load path only when a post is present. Regression
  coverage pins ST-S2A's omission and unchanged framing/dimensions when a newel is omitted.
  The first box's floor seat requires floor framing, so removing the floor still fails
  directly rather than relying on the former newel's reinforcement check.
  Remove only the post's two member/geometry entries from the elevation golden.

### 2026-10-13 — Court hanging daybed on two derived 3-ply porch lines

- `FURN-SG-DAYBED` (`plan/court_daybed.py`) hangs under `FS-SG-PORCH` in the court's west
  bay, outside `WIN-B-SAUNA`: a twin, 4-rope `HANGING_DAYBED_TWIN` sized off the Atlantic
  Swing Co. Simon (80 x 43 x 29 in), centred at (15'-5", -4'-11 1/4"), seat 18" off the court.
  Owner basis: 500 lb rated, half of it per rope (one occupant on a long edge).
- Four `SuspensionAnchor`s at the type's `hang_points` (76 x 36 in) land exactly on lines 003
  and 006, which become `3-2x12:kdat` graded on a new wet southern-pine No. 2 row. Two plies
  read 1.19 in bending; three read 0.79. The LUS210-3Z hanger at `BM-SG-LDGW` governs at 0.88
  (C_M 0.70). `notes/court_daybed_anchor.md` is the hand pass.
- **48" on lines 003/007 was rejected.** Moving a line 4" to a rope put its 3-ply end 2" from a
  ledger Titen HD, behind the hanger's flange. On unmoved lines every anchor is 6" off.
- **The saddle bolts sit 2 1/2" below the top, not at mid-depth.** The west ropes are 32" off
  the ledger, inside NDS 3.4.3.3's 5d, where mid-depth bolts read 1.18.
- Engine: deck hosts frame (open-web trusses still refuse); a line's member states take every
  anchor on it; a hanger bearing is graded against the hanger's published download; a seat
  outside any Room is graded against the nearest wall face; one cable is drawn per hang point.
  An authored hanger spec now gives way on a built-up line to the part catalogued for its ply
  count (LUS210SS → LUS210-3Z).
- **Open, owner and engineer:** ZMAX rather than stainless on the two 3-ply hangers (no
  LUS210-3SS is listed), and the ledger's THDs under the concentrated reaction (~1.13 of the
  letter's implied per-anchor basis; note §5). The proposed fix, one added THD each side of
  each 3-ply hanger, is not taken.

## 2026-10-14 — Study 2 nook shelf back to a stock 18" SEKTION

- `FURN-S-STUDY-NOOK-SHELF` is the SEKTION 18x24x80 high frame again (002.654.44, open,
  83 1/2" on the base); type `FURN-S-STUDY-NOOK-SHELF-18` replaces the custom 6" plywood one.
  The west end stays at x=264" (3 3/8" off D-S-STUDY2's bumper); seats, end panel, cushion,
  reading sconce and dimmer move 12" east. The run is now x=264"..355".
- Headroom under ST-S2A drops, by the owner's choice: shelf top ~5" under the stringers at
  its east face, seat top 14 1/2" and cushion top 11 1/2" at the east foot cubby. The study
  nook test's floors fall to 4 1/2" / 14" / 11".

## 2026-10-14 — Study chess group west; compact southeast corner bookcase

- Chess table and both chairs move 30" west as one group; their other coordinates,
  rotations and identities stay fixed. The table's south edge stays on the painted wall.
- Add the rustic-brown/black Tribesigns Frailey JW0510: 23.62" square, 78.74" tall,
  seven paired shelf tiers with open backs. The 1/2" finish-face gaps leave 2.245" beside
  WIN-S-STUDY2 and 17.426" beside the east chair. Both south windows and the nook stay put.
  The linked BILLY combinations would cover the south window, including the 37 3/8" set.
  `plan/study_bookcase_types.py` carries the chosen product; frame details are illustrative.
- WIN-S-STUDY3 moves one 16" bay north to y=5'-4", directly over WIN-M-LIV-E1; same
  tempered 27x48 unit and 3'-0" sill. Its braced-wall designations transfer 16" from the
  north pier to the southeast return; total full-height bracing stays 26'-8". The move
  adds four packed girt-fastening stations, taking that hardware quantity 1134 -> 1138.
- RC5 keeps its uid, circuit and 16" elevation, moving from behind the bookcase to
  W-S-E1's study face at y=3'-4", between the shelf and east window.

## 2026-10-14 — REG-A-HP-WEST one foot east

- The west loft boot `REG-A-HP-WEST` moves from x=16'-0" to x=17'-0", still rotated 90 degrees
  and 5 5/8" clear of the centre wall W-A-C2's west gypsum face (axis x=18'-0").
- `DU-S-HP-SUITE` ends at the boot's new station, so the branch shortens from 40" to 28" west
  of its takeoff. Its authored 100 1/8" centreline, 175 cfm and the boot's 75 cfm are unchanged.

## 2026-10-14 — Cellular blinds on the east living-room window row

- Replace the two east living-room curtain rods with four matching cellular blinds at
  `WIN-M-LIV-E1`, `-E2`, `-E3` and `WIN-M-EAST-MID`. Each nominal 27x48 blind spans the 34" sill
  to the 82" head; the generated `cellular-blind` model shows its headrail, lowered pleated
  shade and bottom rail. The other living-room rods remain.
- The shared type is generic geometry, not a product selection. Fabric, opacity, color, exact
  inside-mount deduction and pricing remain open pending product choice and field measurement.

## 2026-10-16 — Show the cellular blinds raised

- The shared `cellular-blind` symbol now gathers the fabric and bottom rail under the
  headrail in a 4" stack. The four east living-room blinds leave the glass below 78" clear,
  with their headrails still at the 82" window heads.
- The nominal 27x48 opening size and mounting elevations still describe the full window drop.
  The stack is illustrative geometry pending product selection.

## 2026-10-19 — Bought, painted trim; hardwood kept as accents

- `TRIM-STANDARD` switches from milled cherry base and red oak casing to bought stock painted
  the walls' white: finger-jointed pine base (`pine-fj-base`) and MDF casing (`mdf-casing`).
  The milled trim was a lot of the owner's stock and sawyer time for boards that read as one
  line against the wall anyway.
- The seven baths and RM-S-PLANT take cellular PVC casing (`pvc-trim`), and a PVC base where
  the floor is a board kind (RM-M-BATH1's LVP); MDF swells at a cut edge. Tile and vinyl rooms
  keep the floor's own base. The plant room leaves `excluded_rooms`: its sheet vinyl now
  declares a flash cove (`base_detail="integral_cove"`), the waterproofing the room already
  relied on.
- RM-B-STAIR keeps a base, now pine. The sauna is unchanged (locust base, cedar casing).
- Two accents stay hardwood through the new per-door `DoorTrim`: cherry on D-S-SUITE's bedroom
  face (its hall, bath and closet faces are MDF), and red oak on D-A-STUDY, matching the study
  bridge infill.
- The viewer now draws the tile bases and flash coves, so the baths no longer read
  baseboard-less. Paint for the trim stays in `allowances:paint-trim-and-doors`; the interior
  paint visit gains a `trim` checkpoint after the trim visit.


## 2026-10-20 — Pantry pocket door

Replace D-M-PANTRY's 60-inch bypass with a west-parking 36 x 80 Eclisse EKC3680. The
closed refrigerator obstructed about 23 inches of the western bypass approach. The
74 1/2-inch RO spans the existing perpendicular stud faces; explicit frame-end supports
add full-height west backing and reuse the east corner studs without separate jamb packs.
Keep the pantry footprint, SEKTION kitchen, shelves and structural center gable. The
western shelf bay remains a sideways reach. Move the vertical light onto the actual west
wall ahead of the shelves, and group manual pantry/undercabinet controls on the east
return at 46 inches. Set the cassette at finished-floor level, RO head 83 1/4 inches
above it; the engine's existing leaf-height framing-head limitation remains documented.


## 2026-10-21 — Imported tilt-turn windows

The owner is pricing imported European windows (Oknoplast, Aluplast via Debesto,
Aluprof/Aliplast, Chinese suppliers). The 20 operable casements became tilt-turn twins
(`WT-*-TT`), with the catalog's U-0.25 / SHGC 0.35 / VT 0.5 / 3.25" presets unchanged until a
label is in hand. The two 14" kitchen awnings stay outward: a Euro sightline of ~4 5/16" a side
leaves too little glass at 14". The `-TT` price rows mirror the casement bands as placeholders
pending an import quote with freight and duty.

`notes/window_and_door_procurement.md` holds the rest. The code gates (NFRC CPD listing, a NAFS label at
DP ≥ 20 psf, 16 CFR 1201 marks) are the import risk, more than the U-value. The preferred
material is aluminium-clad uPVC; the fallback is aluminium south, uPVC elsewhere. Outie flange
stays the baseline over a Euro strap mount, which would need a visible sill extension.

The finding that matters: `code.R310_egress` credits nominal size. At PAVA's published
sightline a 27" tilt-turn nets 18 3/8" clear, so BED1, BED2, BED3, the suite and the attic
studio have no compliant escape opening on a hand check, while the engine reports PASS. Only
RM-M-BED passes, through its 30x48 south pair. The mitigations (the product's own net clear,
30" units by R602.7.5's framing-anchor alternative, US egress casements at five windows) are an
open owner decision, and so are two engine follow-ups: the tilt-turn elevation glyph hinges at
the head, and R310 has no net-clear field.

Same day, the egress fix. No tilt-turn on the schedule passes a hand check: with RO − 1/2"
units at PAVA's sightline, even the 30x48 nets 5.64 sf, and Oknoplast publishes no clear
opening. The 9 escape windows went back to US outward casements; Andersen's published
formulas net 6.13 sf at 27x48 and 7.09 at 30x48. Both windows of each pair went, so the pairs
read alike. The suite failed even as a casement (27x36 nets 4.40 sf). Its pair and
`WIN-S-PLANT3` grew to 27x54 on a 2'-3 1/2" sill, holding the bearing wall's 27" width:

- 6.99 sf.
- The sill course lands exactly on the girt module; a 2'-6" sill cost three exact hits and
  failed `test_truss_girt_courses`.
- The centre is 1/2" over the 4'-6" line.
- `WIN-S-PLANT3` takes a new `WT-2754-HP` to keep U-0.14.
- The suite desk moved 1/2" east to clear the lower stool.

The engine measures R312.2 sills from the storey datum, not the finished floor, which is a
third follow-up.


## 2026-10-21 — Window and door products named

Phase 1 read the NFRC CPD directly (search.nfrc.org) rather than brochures. The decisive
findings: (1) of the Polish makers only Drutex lists every operation, and only Drutex lists
an aluminium-capped line (IGLO Energy Alucover), which is note §3's preferred dark-frame
material; Oknoplast lists no casement or awning, Eko-Okna's Ideal 4000 rates U 0.27-0.28,
Doorwin's casement U 0.37. (2) No Euro or fiberglass section nets R310's 20" at a 27" RO
(~4 1/2" a side lost; Cascadia 4.1"; Marvin Elevate egresses only from 29"), so the egress
set is Andersen 400, whose published opening is 20.69". (3) No outward awning is made at
14", so the kitchen pair is a Drutex tilt-only. The owner took every recommended option.

In the model: `plan/opening_products.py`, `plan/window_types.py`, `plan/door_types.py` (the
first two absorb and retire `plan/living_window_types.py`), merged over the library presets
by tag. Engine: `WindowType.net_clear_width/height`, graded by `_meets_r310_2_1`. Window UA
68.3 -> 48.7, doors 24 -> 18: heating 31,649 -> 29,472 Btu/h; the 10:30 glass rises 13,076 ->
13,829 (SHGC by product, entry glazed). Oracles re-derived in `block_load_basis.md`,
`solar_gain_basis.md`, `heat_pump_turndown.md`, `room_heat_loss_baths.md`. Drutex stools lose
0.41" of depth to the 93 mm frame. No price published by any window line; bands kept, the
overhead re-based on Clopay GDU011's $2,845.

**Later the same day the owner rejected the glazed front door**: `D-M-ENTRY` is an opaque
Therma-Tru Smooth-Star (flush, foam core, multipoint, U 0.15), since Cascadia makes no opaque
leaf. `D-G-SERVICE` dropped to a commodity Masonite insulated steel outswing, because the
garage is unconditioned. Heating is unmoved; the 10:30 glass peak is 13,829 → 13,528 and
sensible cooling 22,020 → 21,705 (`solar_gain_basis.md`).

## 2026-10-21 — Hall-bath entry opens beside a shorter vanity

Owner selected a 36x21 sink base, an 18-inch eastern SEKTION (two western units stay
24 inches), and an east-hinged inswing. The vanity moves toward the tub, leaving a
2-inch separation there and 8.5 inches beyond the fully open door tip. Closest cabinet/
countertop corner spacing grows from 15 to 23.36 inches. A 22-inch circular planning
envelope can pass with the door open; this remains a compact turn, not a 30-inch route.

The top stays fabricated quartz with a Caxton undermount, resized to 36x22 with flush
ends. The full-width included shelf grows to 34.5x18.5. The mirror follows the basin;
the GFCI moves south of the glass, stacked above the existing switch. Existing toilet,
tub, doorway, drain/vent anchors and radiant cable stay. Matching 18-inch IKEA components
and configured pricing replace the 24-inch eastern stack. Full house check results are
unchanged at 1,877 pass / 0 fail / 73 unknown / 61 not applicable. See
[the measured review](notes/bath1_clearance_review.md) and its reproducible drawing.

The narrower cabinet also exposes a 6 3/16-inch tile-base piece between the run and door
casing. Reviewed the single new geometry entry in the elevation golden; the snapshot and
bathroom tests pass, as do the remaining standard verification stages.

## 2026-10-21 — Exterior ccSPF selected: Enverge OnePass HFO

A reviewer asked that the wall's WRB approval be resolved before the foam is bought, and
cited Heatlok's IAPMO ER-0565 and ICC-ES ESR-4073 as WRB listings. Neither report
contains R703.2, IBC 1403.2 or ASTM E331 (current editions and ER-565's 2020 edition were
read); the citation was Huntsman's "tested WRB" literature. A survey of every ccSPF report
then found one product meeting the whole of `notes/ccspf_spec.md` §1 that also lists WRB in
its own report: **Enverge OnePass HFO, IAPMO ER-859 §3.5** (≥ 1.5" continuous). WALLTITE LWP
lists WRB too but fails the one-visit lift. The owner selected OnePass for every ccSPF line.

R at 4" is 28 against Heatlok High Lift's 30, about 1-2% of whole-wall R; the model's
generic `closed-cell-spray-foam` (R-6.5/in) is unchanged and remains conservative of both.
ER-859 also supplies what the design took from ESR-4073: 7-1/2" unbacked on a vertical
surface (§3.3.4.2.2), and any thickness behind a gypsum thermal barrier (§3.3.2), which
closes the roof flash's 5"-beyond-E84 question for this product. Heatlok High Lift and
SealTite PRO HFO stay qualifying substitutes, each reopening a Minn. R. 1300.0110 request.
`notes/outie_window_truss_detail.md` still cites ESR-4073 §4.4.2 for the no-backing point:
it is byte-pinned drawing content, still true of that product, and left for a drawing pass.

**2026-12-19, rim foam.** `CR-PLANT-RIM-FOAM` now names `enverge-onepass-hfo`
(`plan/spray_foam_materials.py`, figures from ER-859 rev. 2026-01-21). 3" at 2.0 pcf, FSI <=25 /
SDI <=450 at up to 4" (§3.2.3), so `code.R316_5_11_rim_foam` went from UNKNOWN to PASS. The
wall and roof ccSPF layers still read the generic `closed-cell-spray-foam`.


### Main powder-room entry and verified TOTO projection — 2026-10-21

RM-M-BATH1 now uses a north-wall Duravit Vero 0703500008 basin, 19 5/8 × 9 7/8 in.,
with a 35.865 in. aisle and the full existing door opening aligned with it. Mirror light,
GFCI, backing, drain, dry vent and supply stops follow; the former vanity shelf is retired.

The SP was wall hung, but its TOTO SS-01776 drawing gives 22 7/8 in. overall projection,
not the unconfirmed 19.3 in. library allowance. Swap to the AP CT426CFGT40: SS-02352
verifies 21 1/4 in. projection, 14 15/16 in. width and compatibility with WT173M/S5.
The existing tankless wall-hung symbol now uses those dimensions, with a 16 1/8 in. rim.

W-M-STOS/STOS2 and their upper counterparts move 1 1/2 in. north, preserving bearing
alignment and leaving 24.49 in. in front of the bowl. The mudroom closet becomes
31 1/4 in. deep. Coordinate bracing stations, stack/cleanout, upper vanity and cabinet
positions, floor heat and the two affected floor-member stations; do not suppress clashes.
The upstairs 22 in. circular entry test remains a required check.

Measured layout, primary drawings and consequences: `notes/main_bath1_clearance_review.md`.


## 2026-10-21 — roomier powder-room basin and buildable fixing targets

Owner prioritized usable washing space over the shallow Vero's maximum aisle. D-Code
07054500002 gives a 15⅜ × 8½″ bowl in a 17¾ × 13⅜″ wall basin, with 34″ AFF rim
and compact B.2 S mixer. Basin center x=48⅞″, AP toilet 1¾″ west, outswing 2″ south:
32.365″ basin aisle and unchanged 24.49″ toilet front clearance. STOS stays put.

The old full-wall 2×8 backing crossed the stack bay. An 8″ stud module on STOS now
supports two full-depth 4×10 blocks at the actual 240 mm-spaced fixing holes. The
right block has a separate vent bore; supplies terminate below it. The WC has an
above-floor offset to its established drain drop, preserving the conduit crossing.
See `notes/main_bath1_basin_spec.md` for mounting/connection details and primary drawings.


### 2026-10-21 — Powder basin returns to shared south wet wall

Owner preferred the shared plumbing wall and toilet screening to the north-wall
basin. D-Code 070545 stays, centered x=54⅝″ on HS1; AP WC centers x=24½″ so
fixture centers stay over 30″ and basin center stays 15″ off the east finish.
INT32 outswing moves north: RO y=283½..315½″. Basin aisle 32.365″, WC front
24.49″, no further STOS/STOS2 shift. INT32 is framed width, about 28″ finished
clear with current jamb/leaf assumptions; no wheelchair compliance claim.

Replace the north-wall blocks and special stud assembly with one north-face 2×10
between HS1's x=48/64″ stud row. Through-bolt plates land on timber; waste, vent
and hot remain behind it. Drain returns to the basement collector, cold taps the
existing HS1 riser, vent offsets above flood rim then joins WC-VENT in the upper
service band. WC drain is straight under the carrier; a 4″ west shift of the data conduit’s north–south leg avoids it
without extra bends. Mirror, GFCI, mirror backing and switch follow the revised layout.
Independent paper-holder bracket remains to be selected; no china drilling.
See notes/main_bath1_basin_spec.md and assets/main_bath1_basin_spec.svg.

## 2026-10-21 — ccSPF WRB: reviewer's three listings checked

A reviewer said OnePass is not the only WRB-listed foam, citing WALLTITE LWP (ESR-2642 §4.5),
Heatlok HFO Pro (ER-565) and EcoBay CC (ESR-3076 §4.5). Read against the reports:
- **LWP: true.** Current report, §4.5, ≥ 1" continuous, HFO. Not selected because BASF caps it
  at 2"/pass with a 10 min/inch wait (item 2). Recorded as the WRB-listed fallback,
  `notes/ccspf_spec.md` §2b.
- **Heatlok HFO Pro: false.** ER-565 mentions a WRB only as a separate component in its
  NFPA 285 tables.
- **EcoBay: lapsed.** The 2016 report had §4.5. ICC-ES's directory no longer serves ESR-3076
  or ESR-2072.
The selection stands. The spec's claim was always "only product meeting §1 and listing
WRB", which still holds. Its wording now says so explicitly.

## 2026-10-22 — Toilet-paper holder support

Six Moen Align YB0408BN holders at 26″ AFF: four wall mounts with five SPF 2×6
blocks, two vanity mounts with internal plywood pads. Toilets and plumbing stay put.
Hall-bath shaft panel and its backing rise 12″, putting the panel base at 36″ AFF
clear of the holder's pivot. Locations and installation details live in the plan configs;
tests cover post support, clearances, routed services and source/IFC handoff.

## 2026-10-22 — Towel hardware and support

Eight Moen Align YB0486BN hand-towel bars serve all bathroom basins; three fasten to
vanity sides with internal plywood pads and through-bolts. YB0424BN 24″ bars serve the
suite, attic and sauna (dry gym side beside the door). Main bath 2 and the upstairs hall
bath use YB0403BN hooks where windows and cabinets prevent a useful bar. Nine targeted
SPF 2×6 blocks supplement existing framing; the attic bar sits at 51″ AFF below the rake.
Placements and hanging-space allowances live in `plan/towel_accessories.py` and its types.

## Dining clearance restored (2026-10-22)

Owner requested moving the dining table 5 1/8" west to clear the east cabinet run,
superseding the accepted October 20 clearance compromise. The table centre is now
x=26'-5 3/8", y=18'-0"; this also removes ~0.019" of metric coordinate rounding.
Its east edge is exactly 36" from the cabinet fronts. All six chairs move 5 1/8" west;
the pendant and 58.0 ft2 heated-floor zone are centred on the table. The counter's
1" overhang leaves 35" to its edge; the cabinet-footprint advisory checks clear.

## 2026-10-22 — Four bathroom floor tile selections and visible 3D patterns

Owner selected Calacatta Gold hex for RM-M-BATH2, Kaleo Brick terracotta for
RM-S-SUITEBATH (half-offset running bond), Sunwings Flower Blue on white for
RM-S-VANITY, and economical Carrara for RM-S-BATH1. All four use epoxy grout:
white, warm cream/slightly yellow, light gray, and white, respectively. Vinyl and
all other floor assignments remain as before. Owner subsequently authorized
substitutions when selections fail installation criteria.

Two substitutions are now the design selections:

- RM-M-BATH2: Jeffrey Court 13343, 3-inch textured matte Calacatta Gold/White hex,
  replacing MSI CALGLD-2HEXM. Schluter requires at least 2 x 2-inch tiles over
  DITRA-HEAT; the requested nominal 2-inch hex does not establish actual minimum
  chip dimensions. The larger chip removes that ambiguity without changing the
  existing heating system. JC describes residential floor use and textured matte;
  DCOF is untested, so no numeric slip rating is claimed.
- RM-S-BATH1: TileBar TLMELTHCG24X24M, DreamStone Carrara Giola 24x24 matte,
  replacing polished HDC NHDCAR2424P. The requested HDC listing reports DCOF <0.42;
  TileBar publishes >0.42. This retains the square Carrara look at a higher tile-only
  price ($6.40/SF observed, versus $1.97/SF), still below the feature mosaics.

Product identity, source URLs and dimensions live in plan/products_floor_tiles.py;
assembly and grout descriptions live in plan/assemblies/materials_flooring.py.
The source records preserve the originally requested products and reasons for changes.

Floor planes still target 3/4 inch above the framed subfloor. DITRA-HEAT remains in
both heated bathrooms; Kaleo retains DITRA-XL. Small glass petals at the vanity now
use a continuous 1/4-inch cement backer instead of DITRA-XL's unsupported small-chip
application. Stack arithmetic (inches): hex 0.250 + 9.5/25.4 + 0.144 = ~0.750;
Carrara 0.250 + 8.3/25.4 + 0.173 = ~0.750; Kaleo 0.3125 + provisional 0.3125 +
0.125 = 0.750; glass 0.250 + 6/25.4 + 0.264 = ~0.750. These are coordinated height
allowances, not validated setting-bed prescriptions. Confirm Kaleo supplied thickness,
backer-compatible leveling (not excess thinset), and glass-compatible white mortar.
Test the chosen epoxy's cleanup on the glossy glass and textured hex samples.

Prices are separate per finish and explicitly estimated. Each finish rate includes tile,
setting supplies and epoxy material/application; no extra grout row. Membrane/backer
companions bill separately, and the existing floor-heating cable scope remains intact.
The existing finish takeoff already groups by material and bills declared companions;
no house-specific takeoff branching was needed.

The interactive viewer now renders cached procedural color, normal and roughness maps
at product scale with recessed grout. Hex and marble veining, terracotta variation and
blue/white marquise glass chips are deterministic approximations, not photographed
product scans. Rectangles follow project axes; Carrara uses the manufacturer's 3/16-inch
joint. Other visual joints are provisional (hex/Kaleo 1/8 inch, glass 1/16 inch); mesh
spacing and setter requirements govern installation. Room clipping, penetrations,
selection, elevations and schematic colors retain the existing floor builder behavior.
IFC/GLB geometry is unchanged; catalog identities and authored floor colors follow the
new materials. Procedural maps are an interactive-viewer feature.

Validation: focused engine floor-finish, BOM, floor-datum and fixture-discipline tests;
UI geometry suite and TypeScript checks; actual resolved-room screenshots through
`npm --prefix ui run tile-review` (out/tile-review/rooms.png and detail.png). The browser
review also checks map caching/disposal, all three texture maps, UVs and room picking.

Sources read 2026-10-22:
- https://www.schluter.com/schluter-us/en_US/faq/ditraheat-mosaic-tile
- https://www.homedepot.com/p/333539281
- https://www.homedepot.com/p/318462525
- https://www.homedepot.com/p/341936080
- https://www.homedepot.com/p/305849487
- https://www.tilebar.com/product/paradox-carrara-giola-24x24-matte-porcelain-tile.html

### 2026-10-22 follow-up — restore the bathroom tile budget

The owner clarified that substitutions must stay close to original prices, especially
RM-S-BATH1's approximately $2/SF tile. The preceding Jeffrey Court ($14.90/SF) and
TileBar ($6.40/SF) selections are superseded. Current choices:

- RM-M-BATH2: Qube Bode Calacatta Gold nominal 3-inch matte hex, actual 2.86-inch
  chips and 0.26-inch thickness; $9.49 per 0.84-SF sheet, approximately $11.30/SF.
  White epoxy grout; existing DITRA-HEAT retained. Coordinated build-up is now
  0.25 + 0.26 + 0.24-inch bedding/approved leveling allowance = 0.75 inch;
  verify leveling compatibility with the heating system and do not use excess thinset.
- RM-S-BATH1: Florida Tile CHDEAJ0212X24 matte Carrara at $2.38/SF. Budget takes
  precedence over the former 24-inch square: use 12x24 rectangles, straight grid,
  white epoxy grout with 1/8-inch joints, wet DCOF >=0.42. Nominal 9 mm tile +
  0.25-inch DITRA-HEAT + 0.146-inch combined mortar = approximately 0.75 inch;
  verify supplied thickness because retailer thickness fields conflict.

Product records, material sources, procedural dimensions, tests and finish price
allowances reflect these selections. Other floor selections and epoxy grout remain.
The takeoff is 75 SF / 83 SF ordered, including 15% waste. Tile-only rate comparison
is about $147 above the originals; comparing whole case/sheet purchases is $14.71
above original whole-case purchases, before tax/delivery. Original single-sheet MSI
pricing was unavailable; do not assume the whole-case comparison is guaranteed.
Qube project freight needs a delivered quote. Full arithmetic and sources:
notes/bathroom_tile_budget.md. The earlier product and build-up paragraphs are historical.

### 2026-10-22 — BATH2 stock shower front and modeled Carrara

Keep the Swanstone Carrara SS-3636 and wall panels, Corian deck and custom north glass.
Select the chrome DreamLine Flex SHDR-22327200-01 front (72 inches above threshold), with
its rails and a separately supported north post. This replaces the custom 90-inch front
and trackless preference. The return/post sits on the deck; the manufacturer/glazier must
approve the hybrid jamb, flat threshold bearing and supports before ordering. The molded
center drain remains centered in the model; its offset pipe connection remains open.
Record: `notes/bath2_shower.md` §3.

## Porch stair composite and Tide Pool appearance (2026-10-23)

ST-SG-PORCH now shares ST-G-SERVICE's 0.94-inch Trex Enhance Basics treads,
9-inch maximum stringer spacing (five KDAT stringers), and butyl top protection.
Closed KDAT risers remain. The shared decking product now selects Tide Pool,
with an approximate misty-grey render color and restrained embossed grain / board
joints in the viewer, so the matching decks and both stairs use the same finish.

## 2026-10-23 — Storage-height mixer garage with stock uppers

Retain the west-facing 24-inch footprint and 14-inch range landing. Replace the custom
40-inch enclosure with a bottomless 20-inch enclosure from 36 to 56 AFF, a stock
24x24x30 base frame above from 56 to 86, and a stock 24x24x15 top to 101. Pantry heights
remain 53 1/2 / 83 1/2 / 98 1/2 at their front divisions; the garage divisions sit
2 1/2 inches higher. The 30-inch-wide alternative was rejected because it consumes six
inches of range landing and its full-width deployment crosses the corner-counter notch.

The counter is the garage floor. Remove the symbol's former bottom panel and middle shelf.
A maximum 1/4-inch appliance slider replaces the raised full-extension shelf; the stock
AXSTAD 24x20 front uses lift-up hardware, with an 18-inch minimum clear opening to be
verified on the hardware shop detail. No internal tambour coil. Add cap and upper-rail
backing, retain the two outlets, and update the custom-carcase and stock-frame quantities.
Installation, support and clearance dimensions are in kitchen_stock_cabinet_details.md K3.

## 2026-10-23 — Align pantry and garage using standard cabinet supports

Supersedes the 2 1/2-inch step in the preceding mixer entry. Keep the garage's 20/30/15
stack and raise both stock 80-inch pantry frames from 3 1/2-inch supports to standard
6-inch Häfele AXILO 637.76.355 levelers. Their stock 15-inch tops now start at 86 and
finish at 101; the 50/30-inch pantry door joint at 56 also matches the garage. No
shortened SEKTION frames or custom-height fronts. Include screw-mount plates and
cut-to-fit cover-panel toe kicks in the pantry installation allowance; move the top
rail backing to the revised height.

The living north-run cabinets were modeled by raising the entire symbol 9/16 inch,
which also floated their toe kicks off the floor. Instead model standard SEKTION legs
at 4 1/16 inches and a 36 9/16-inch installed envelope, with floor mounts at zero.
The actual 30-inch frames, ash countertop and window alignment retain their heights.
Both support configurations now emit four feet and a separate recessed toe panel.
The end cover reaches the floor while retaining its former top elevation. See K4–K5.

## 2026-10-23 — Provisional bedroom carpet and cushion

Select STAINMASTER PetProtect Sweet Spot I Romano, model 7L89100101, for RM-M-BED,
RM-M-CLOSET and RM-S-BED1/2/3: textured nylon, 48.8 oz/yd² face weight and 0.56-inch
pile height; twist unverified. Warm ivory/cream is the provisional color direction,
with light warm greige as the alternative. Pair provisionally with Future Foam
150553488-33, 8 lb/ft³ rebond cushion at 7/16 inch. A manufacturer-approved 3/8-inch,
8 lb/ft³ cushion remains an alternative for height coordination.

Prioritize decent comfort, durability and cost effectiveness. Face weight of roughly
35–60 oz/yd², preferably 0.4–0.6-inch pile and roughly 5–6+ turns/in remain shopping
guidelines, not automated pass/fail requirements. Carry $3–4/SF carpet material and
$0.35–1/SF pad allowances; the displayed expired $2.84/SF promotion is not a current
quote. Carpet labor includes cushion installation once. The bedroom cushion has its
own material/product, estimate row and carpet installation visit; theater/stair carpet
and pad remain on their existing specification. Bedroom presentation is approximate
warm ivory (#e5dccb) with the existing carpet-pile recipe.

Retain the modeled 3/4-inch bedroom assembly depth as a provisional coordination
allowance. Its previous 1/4-inch plywood + 1/4-inch pad + 1/4-inch carpet assumption
does not establish the new product's installed height. Plywood is still an allowance,
not an approved buildup. Before construction, measure carpet including backing,
cushion and compressed doorway edges, then reconcile plywood, transitions, door
clearances and affected elevations together. The doorway schedule and its numerical
tests remain design targets pending that measurement.

Open procurement work: Romano sample beside adjacent finishes, current local quote,
cushion acceptance and warranty documentation, and roll/seam layout before ordering.
Product provenance and the full specification are in notes/bedroom_carpet.md; the
floor-height note and TODO carry the pending reconciliation. Regression coverage checks
the product join, bedroom-only cushion quantities, priced layers and installation visit.

## Garage service door: normal 90° swing (2026-10-25)

D-G-SERVICE keeps the Masonite Premium Flush insulated steel family, now nominal 32in,
11in offset (west hinge x=83in), with the east jamb fixed at x=115in. DT-EXT-SWING32-G
replaces its 36in type. Ordinary hinges and a frame-mounted overhead stop-only at 90°
replace the 85° LCN positive-stop/hold-open closer and its separate allowance. No brick
attachments. Screen thickness, deck/beam/piers, header, sill and the 36in service stair,
seats, handrail, backing and lighting retain their datums. Longitudinal cut x=99in.
The continuous 0..91° thick-leaf/lever clearance regression includes installation allowance.
Supplier must confirm actual prehung/RO, hinge, lever, sill and stop reinforcement/template;
nominal 32in is neither a 32in prehung RO nor 32in clear passage. The detached-garage
stair-head plan-review question remains in notes/garage_service_door_outswing.md, which
also replaces the missing screen/door coordination note.

Full-envelope verification also found the exterior entry guard's top post in the early
swing. Owner approved moving RL-BW-ENTRY's top termination 1.5in east, onto the top tier
(x=116.5in); garage stair/handrail and all deck structural datums stay fixed.


## Mudroom closet doors shift east (2026-10-25)

D-M-MECH moves 8" east, from a 25" to a 33" west-node offset; the owner chose
this within-wall move because a full 16" bay would overrun the east return.
D-M-MUDC also moves 8" east, from an 8" to a 16" west-node offset.
Their host walls lay out west-to-east and east-to-west respectively to avoid
cutting extra module studs. The mechanical door retains its west hinge and south
swing; its abrasion-resistant gypsum and ERV supply manifold keep their physical faces.

The closet, mudroom and exterior-entry switches now form a 3-gang bank on the east
face of W-M-MUDC-E, at 13", 9" and 5" from its north end, still 46" above the datum.
This clears the first stud bay and avoids the open entry leaf at W-M-MECH-E.

## Countertop tea maker selected (2026-10-25)

SEVERIN WK 3422, UK plug, is APPL-M-KETTLE on CT-M-KIT-N above the B12 west of
the dishwasher. Manufacturer envelope is 240 W × 220 D × 275 H mm; the glass jug,
steel bands, automatic-lift basket, side handle and control base have a shared
plan/3D symbol with approximate internal proportions. Base elevation is 36" AFF,
matching the stone top; the upper cabinet starts at 53 1/2" AFF.

The owner confirmed that this unit does not require a true neutral. Planned supply
is the existing ED-M-LIVING-KET1 6-20R on CKT-KETTLE, 240 V line-to-line plus
protective earth, through a grounded NEMA 6-20P to international/UK Type G adapter.
The adapter is counted once in the appliance's installation parts. The owner's
example listing has multiple plug variants; the specified variant is 6-20P.
Compatibility is recorded as owner confirmed, not independently certified by the
model. The existing 3,000 VA circuit allowance now names the selected 3,000 W kettle.

Manufacturer: https://severin.com/en-en/nutrition-preparation/coffee-breakfast/kettles-tea-makers/wk-3422-professional-tea-maker-with-automatic-lift-function/
Adapter example: https://www.amazon.com/Universal-110-250V-American-Electrical-converter/dp/B07FKLRLRT


## Rivelia coffee machine beside the kettle (2026-10-25)

Arctic White De’Longhi Rivelia EXAM44055W is APPL-M-COFFEE on CT-M-KIT-N,
above the dishwasher, centred at x=321.375", y=413.875" and facing south into
the kitchen aisle. The 9.75 W × 17 D × 14.75 H inch assembled envelope stands
on the 36" AFF stone top, approximately 8.4" from the kettle, 9.75" from the
sink footprint and 3" from the rear wall. Shared plan/3D geometry approximates
the housing, hopper, screen, dispensing head, tray, side tank and attached carafe;
spare hoppers and cups are omitted. The dated appliance price is $1,299.95.

The owner accepts retaining the upper cabinets with 2.75" above the machine.
The manufacturer manual §2.2 requires 15 cm / 5.90" above and 3 cm / 1.18"
at side/rear walls, and advises against placement near taps or sinks. This is
an owner-accepted placement shortfall, not manufacturer-compliant overhead
clearance. Cabinet finishes stay unchanged. Check moisture exposure, airflow
and hopper-removal access before permanent use; the model establishes neither
adequate ventilation nor cabinet moisture resistance.

The machine requires 120 V / 1450 W and has a refillable tank, with no plumbed
water or drain. Intended supply is the existing ED-M-LIVING-KET1 combination
outlet's 120 V receptacle. Its 240 V CKT-KETTLE supply is for the tea maker;
the coffee machine is not assigned to that circuit. The existing single-circuit
device record does not separately document the combination outlet's 120 V branch;
this addition leaves the circuit schedule unchanged.

Manufacturer: https://www.delonghi.com/en-us/p/rivelia-rivelia-fully-automatic-espresso-machine--arctic-white/EXAM44055W.html?pid=0132250087
Manual: https://library.delonghigroup.com/assetbank-delonghi/action/directLinkImage?assetId=325611&download=true

## 2026-10-25 — Microwave: retire mixer box, two trial outlets

Four options were on the table: a peninsula microwave drawer, a countertop unit in the
mixer-garage spot, a built-in drop-door unit there (Frigidaire GMBD3068AF), or the pantry
by the door. The built-in needs ventilated custom millwork around it; the drawer is the
expensive one. The owner chose not to buy a built-in yet and to trial a countertop unit
in place at two spots before choosing.

- FURN-M-KIT-MIXER-GARAGE and FT-KIT-MIXER24-20 are deleted. The stock 30" base frame now
  hangs on the wall at 56" (suspension rail + BK-M-E1-MIXER-CAP), leaving a 20" × 24" × 24"
  cave over the counter, closed by PANTRY-S1 to the north and open to the range landing.
  The pair is retagged FURN-M-KIT-E-HUNG / -ST; geometry and uids unchanged.
- **A, east counter:** ED-M-LIVING-KGF4 (SA2) at 42" is the microwave outlet; KMX1 (SA1)
  stays for the stand mixer.
- **B, pantry east bay:** ED-M-PANTRY-RC1 moves SA1 → SA2, so the microwave is on SA2 at
  either spot and never shares with the coffee machine. A shelf at ~35" with ≥18" clear
  above; unit ≤15½" deep; run with the pocket door open. The stand mixer moves to the west
  bay's 20" bottom shelf.
- The pull-out/door allowance becomes `cabinet-hung-frame-underside-and-fixing`.

No microwave is modelled. Supersedes the two 2026-10-23 garage entries.


## Sunken-garden door sill interference: retain XMN5 and formed approach recess (2026-10-26)

> Superseded 2026-11-01: XMN5 dropped after the sheathing frame anchor moved the sill 1/2" out;
> the recess alone now clears the seat.

Reviewer follow-up confirms the FAIL → PASS change is a deliberate design revision.
The approach originally intersected the remaining W-B-S3 curb assembly. Retain both
catalog Endura XMN5 and AO-B-SUNKEN-CURB-APPROACH: the extender moves the approach start
beyond the concrete face; the blind recess clears insulation/membrane down to that face.
This adds a purchased accessory and formed clearance; it does not remove a part to hide
the clash. It does not further cut the structural concrete or lower the seat/flood edge.
Regression checks remove each provision independently and require interference to return.

Only geometric clearance passes. Reinforcement/development, support root connections,
water-control bonds and supplier installed sections/assembly evidence remain open, so
fit stays UNKNOWN. See [the current coordination note](notes/french_door_catalog_installation.md).
Height values are regenerated from installation_report, not maintained in prose.


## Main-floor sills: retain explicit schematic selections pending coordinated replacement (2026-10-26)

Owner permits replacement if real-world quality is maintained, and retaining the current
choices if that yields the better house. Retain D-M-ENTRY and D-M-PORCH for this pass.
The available digitized catalog installation is not a drop-in replacement: the entry
specifies a 7-3/4-inch Therma-Tru sill, while the digitized Endura profile is 4-9/16 inches;
the balcony's existing 60-inch modeled opening is narrower than the catalog pair's
62-9/16-inch unit envelope, before RO clearances. These dimensions describe distinct
contracts, not equivalent part numbers. Do not copy the study installation onto either.

Retirement requires selecting the actual sill/frame/unit dimensions, coordinating the
rough opening, header/jamb packs, floor/landing levels, continuous bearing, approach
support and water-control transitions, and rerunning clearance/house checks. The entry's
local deck cutback and the balcony's independently supported porch must remain coordinated.
Neither a renamed schematic outline nor a copied support envelope establishes quality.
Keep SCHEMATIC as an explicit early-coordination option until those selections can be
replaced; a catalog error never falls back to it automatically. Both fits remain UNKNOWN.

## Exterior door sill follow-up (2026-10-25 status, superseded)

The sunken-garden brick arch crown is 80 inches above the veneer base, below the door head; the
78-inch project headroom criterion is measured at its centreline. Brick provides the trim,
with returns ending at the host wall. The garage service door has a schematic outswing sill;
its supplier section and support remain to be confirmed.

The schematic garage leaf and the existing `CN-G-BWHD-S-DR` hold-down overlap in the
continuous swing-clearance test. The factory hinge datum and the hold-down/jamb detail need
coordination before the service door installation can be released.

## Garage service door coordination resolved (2026-10-27)

Select the off-the-shelf MMI Z0364688R six-panel insulated steel outswing unit. Its published
34 × 81.5 in rough opening is framed at x=81..115 in; the modeled purchase leaf remains
32 × 80 in. The normal prehung installation sets the unit plumb and square, supports the
included fixed sill continuously on KDAT under the specified pan, and establishes the stair
risers from the installed threshold. No custom prehanger section is required.

The door type uses two full-height kings and one jack with no horizontal bay blocking, so
integrity no longer reports `DT-EXT-SWING32-G: blocking requires hardware anchor heights`.
The separate leaf sweep tests the 32 in leaf at a minimum 1/2 in pivot inset through 91°;
minimum clearance is 0.440 in at the brick base flashing and 2.873 in at `CN-G-BWHD-S-DR`,
including the 1/8 in installation allowance and 1/4 in required clearance. 1/2 in is the
lower bound, not a margin: a flush pivot fails at the brick base, and 1/2..2 in passes. R311.2
now grades the 32 in catalog leaf rather than the 34 in RO width. The stock STHD14
stays at x=118 in on the east king pack; delivered tension is 290.372 lb against 3,065 lb.
The stair-to-threshold code interpretation remains a separate plan-review item per the
owner's direction.

## Metal trim kit design basis (2026-10-27)

The selected metal trim schedule is recorded in [notes/metal_trim_kit.md](notes/metal_trim_kit.md),
with the manufacturer manuals and procurement boundaries. The BBD75 north and south
faces need a horizontal transition at +17 ft 4 in to keep both panel runs within the
20 ft limit. The stock wide outside corner accommodates the PBR/BBD75 junction;
window-first outies need custom jamb and sill profiles. The schedule is a design basis,
not a statement that every detail has already been modeled, checked or priced. Verify
box-gutter capacity and supplier part numbers before procurement.

## Exposed-fastener screws: a reviewer's service-life pass (2026-10-27)

A reviewer proposed capped-head field screws, stainless or Fab-Lok sidelap stitching, and
crest fastening on the corrugated. Owner's decisions, and why:

- **Field screw stays T09150HWAM (316).** Cost was never the issue: switching the E/W PBR to
  BBD75 to lose the screws nets about +$1,900-4,000. The capped heads offered (ST ZXL's cast
  zinc-alloy head, Dynamic Fastener's stainless cap) both sit on CARBON shanks, which would put
  carbon steel in copper-treated KDAT under road salt. The real domed-stainless-washer screws
  (Rothoblaas WBAZ, DIN 7995 + EPDM) are 304 only, and WBAZ starts at 2-3/8", past the girt.
  What goes on the order instead: confirm the washer is stainless bonded to EPDM, confirm the
  point is rated through 24 ga steel (Simpson markets it for aluminium), painted heads, and a
  depth-setting nosepiece with no impact driver. The washer campaign at ~year 30-40 stands.
- **Sidelaps are a separate part: SFS SL2 #14 Bi-Met 300, 1/4-14 x 7/8", 304.** The 374
  stitches had been billed as the 1-1/2" wood screw, which has no wood to bite at a lap.
  Metal Sales' PBR wall approval (FL9482) asks for a 1/4-14 x 7/8" self-drilling screw at 24"
  o.c. 304 over 316 for availability. Fab-Lok (~$1.49 ea) was more than a 24 ga lap needs. The
  "thermal shearing" argument does not apply at a lap: both sheets are one metal at one
  temperature. Priced as an estimate ($0.45-0.90), no quote.
- **Corrugated is valley-fastened.** Crest fastening is a roof practice; on a wall it hangs the
  washer over a 7/8" void and needs a ~2-1/2" screw. The material record said "through the
  crowns" and was corrected.

## Metal trim kit: walls, doors, roof edges, bill and checks (2026-10-27)

The derived kit now covers the wall base, door jambs and heads, three small rough openings,
the screen ends and the Image II eave, rake and closed ridge (`notes/metal_trim_kit.md`,
"Implementation status"). Choices worth keeping: the base breaks only for an opening that
reaches its upstand, so a door sill above the panel bottom leaves it unbroken; `TR-G-STEMZ-*`
stays because the stem band is aluminium; the 2.5 in hydrant bores are closed by their
fixture and take no trim; the house keeps its 4 in rake face as a custom extension of the
stock rake because the stock leg covers 2-5/8 in; the box gutter stays custom until a capacity
review. Billing moved to `[cladding_trim]` (estimates) and ~12% came out of the three wall
panels' material rates, replacing two closure allowances and the derived drip, ridge and rake
LF in `[edge_trim]`: the estimate moved $880k-1,738k to $895k-1,762k. D-G-SERVICE gained a
`sill_design` at a 1 in threshold, because 1-1/2 in put its landing drop at 2.0 in against
R311.3.2's 1-1/2 in outswing limit.

## Rainscreen base and wall-top closures (2026-10-27)

Select 0.040 in aluminium for the house K2 Z: a 2 in upstand, cavity-width pan falling
1/4 in per foot, 3/4 in drip and 1/4 in hem. Use 120 in stock with 2 in sealed laps,
and 1/16 in EPDM between aluminium and steel. The model derives the 14 runs from the
base-screen cavities and measures the wall-top closures from the resolved roof and walls.
Counts, measurements and estimated prices are in [the trim basis](notes/metal_trim_kit.md).

## Trim is catalog or site-brake bend; supplier list minimal (2026-10-27)

A trim piece is the published catalog section where one clears the reveal and the frame. Otherwise
it is a site brake from 24 ga PVDF flat, graded against a 10'-6" hand brake (24 in girth, four bends).
The catalog pieces are the PBR jamb 58208XX, the Image II eave, rake and ridge, and the PBR 5 x 4 box
gutter. The site brakes are the BBD75 and corrugated jambs, every sill and the door heads. The
general information manual publishes no brake limits, so the gate is ours.

- **Stock where a section fits.** A catalog piece carries the maker's section; a site bend carries a
  gate and a fit we must prove, so the stock piece wins where it clears.
- **Frame lap is a sealant joint.** The 3/4 in lap was Catlin's own rule and the manuals detail a
  sealant joint with the frame set last (BBD75 pp. 24–26). The fit check now requires no lap.
- **House rake is the stock 52126XX**, bottom 1.0 in under the wall head. The custom 4 in rake is
  deleted. The 1.0 in lap is a Catlin rule, since no manual publishes one.
- **Garage ridge is the vented step cover**, Image II PIM p. 20 with the Cobra closure. The 2024
  manual shows only a non-vented detail. Its R806.2 check stays UNKNOWN until the net free area is known.
- **Box gutter is the PBR 5 x 4.** SMACNA 10-yr 5-min capacity passes (`notes/box_gutter_sizing.md`).
- **Printed anomalies all drop.** None is on an ordered part.
- **Supplier list is two items and one option**: the 13 in step cover part number, the Cobra
  closure's net free area, and optionally the corrugated stock numbers. Nothing else waits on Metal Sales.
- **The garage roof was unpriced.** Its vented covering tag had no `[roofing]` rate, so 714 SF sat
  outside the estimate. The rate copies the canopy's, and the ice-barrier driver counts both roofs
  by excluding the house's linen-white. The estimate moves by $8.4k-15.1k.
- **The 12% panel-rate cut has no source.** The three rows cut 11.6-13.0%, about $1.0-1.7k of
  pre-tax material, kept as an assumption and re-struck at quote.


## Door holds released: the owner's answers (2026-10-29)

Every held door now frames its derived or published RO. The per-door resolutions are in
the door-sizing study. Three of the owner's directions needed a choice:

- **D-M-BATH2's receptacle went east, not west.** The nightstand the owner named stands east
  of the door, and the measured option put RC9 at 64". The GFCI the owner asked for landed on
  RC7, the box the wider opening brings within 6' of the sink. RC9 was already one.
- **D-M-MUD's riser takes W-M-STOS's narrow last bay**, not "a foot west": the bays west of it
  hold the BATH1 stack and the cold riser, and a jog in FS-S-WEST past the stack has no room.
  The 2 3/4" bay fits only the 1/2" (R-3.1) sleeve already used on two other runs. The cold
  feed to the heater moved 2 1/2" east to let it rise.
- **D-M-BATH1 has a 1 1/2" bath-face casing and its switch moved 5/8".** A trimless leg was the
  alternative; one narrow casing all round reads as deliberate. Leaving the switch where it
  was would have meant a 1" casing, under the house's 1 1/2" minimum leg.

D-S-NCLOSET's flat head would not fit under SF-S-HP1 with a double plate, so W-S-CLN-S takes
a single top plate (R602.5, nonbearing). D-B-CLOSET's derived leaf clipped EQ-B-WH at 90
degrees. The equipment outranks the door, so the door takes a 75-degree stop.


## Tile-bath base: painted PVC, silicone at the toe (2026-10-29)

The four tile baths drop the cut-tile base for the painted 3/4" x 3 1/2" `pvc-trim` RM-M-BATH1
already used. The cut-tile base was never ordered, had no top-edge finish and no named joint, and
the mosaics are impractical to cut. The floor tile stops 1/4" off the wall, and the base sits on
the tile over that gap. The toe takes a white silicone bead, never grout. The bead is
`catlin-base-toe-silicone` (GE 2812565), named by each floor's `base_joint_ref` and billed by the
LF of base. The plant room's rubber cove base takes the same bead.

Two base-run bugs were fixed in the engine with this change. Every base used to stop about 2"
short of the fixture or casework it dies into, because the break was buffered along the wall as
well as off it. Now each break is the box's own width. And about 35" of RM-M-BATH2 base was
drawn inside the enclosed tub deck. A raised platform is now a base obstacle.

## Window coverings: ceiling tracks and cellular shades (2026-10-29)

The seven main-floor rods became four VIDGA runs (`notes/window_coverings.md`): the living
south wall and the bedroom west wall on ceiling tracks, `D-M-PORCH` on a lower wall track
under `EQ-M-HP2-LIVING`, and Study 2's deck door on a ceiling track. A rod leaks at the top
and ends, so the curtain drives a convective loop. Every closed edge now ends against a
wall. The upstairs studies take motorized SmartWings cellular shades (Matter over Thread,
solar); the main bedroom's south pair and `WIN-A-S3` take the cordless version.

Alternatives not taken:
- **Moving `EQ-M-HP2-LIVING` / `EQ-M-HP2-BED` to free a ceiling run over `D-M-PORCH` and
  `WIN-M-BED-S2`.** The heads stay. BALC takes a wall track under its head, and the bedroom
  south pair takes inside-mount shades.
- **An extra floor truss for a ceiling run over `WIN-M-BED-S1`.** The 64" run did not
  justify a fabricated truss line in `FS-S-WEST`'s layout; a shade covers it.
- **Rollers.** More durable, wipeable, and screen fabrics keep the view, but about R-1.5
  against cellular's R-2 to R-3. Insulation won. The same SmartWings motor takes rollers.
- **IKEA TREDANSEN/PRAKTLYSING** (Zigbee via DIRIGERA, fixed widths that miss the reveals,
  no solar) and **Lutron Serena** (Clear Connect, not Matter, ~2× the price).

Engine: `FurnitureType.curtain_track` (`model/curtain_track.py`) draws the track with the
curtains open in folded stacks, in the viewer, GLB and IFC; the type's envelope is the closed
curtain. `advisory.wall_backing_present` reads a body wholly inside a rough opening as fixed
into the opening, and `advisory.trim_device_clash` and the trim scope ignore curtains.

## RM-M-BATH2 white subway stall; onyx-look floors in BATH2 and VANITY (2026-10-29)

The Swanstone SS-3636 base and `WP-M-BATH2-SURR` go from Carrara (221) to White (.010), the
closest Swanstone match to the Corian Glacier White deck (Tahiti White .011 is the warmer
alternative), and the panels from smooth to Modern Subway relief: 2 x MSMK-9636-1. The pan is
its own smooth `solid-surface-base`, so the relief stays on the walls. The engine's symbol
colour key is now `solid-surface`, not a house colour name.

RM-M-BATH2's floor goes from the Qube Calacatta Gold hex to Ivy Hill Selene Opera Blue 24x48
polished (`catlin-tile-opera-blue`, DCOF >=0.42 per the owner's reading of the listing;
TileBar lists the same print at <.42, so verify the box). RM-S-VANITY goes from the Sunwings
glass mosaic to MSI Agua Linda 24x48 polished (`catlin-tile-agua-linda`). Its listing says
DCOF <0.42, dry areas; accepted because the room has sinks only. The mosaic's cement backer
gives way to the library 1/8" uncoupling membrane, since DITRA-XL would leave under 1/16" of
mortar in the 3/4" tray. Both floors use platinum epoxy grout and 20% large-format waste.
The floor is now the room's one pattern; every solid surface is plain white.

Alternatives not taken: Carrara kept on the stall (two veined imitations beside an onyx
floor); Agua Linda in BATH2 (fails wet DCOF).

Viewer: `tile-swanstone-modern-subway` draws the panels as a running-bond relief, and the two
onyx floors are a procedural print rendered in a Web Worker (`ui/src/three/onyx*.ts`).

## Window perimeter: raccoon before the posts, not a lap onto the foam (2026-10-30)

A review of the girt-wall window flashing found the jamb and head "lap onto shaved ccSPF"
drawn inside the 1/2" slot behind each KDAT jamb post and head course and through the 3/8"
buck. Posts go on at build step 6, foam at 8, flashing at 9, so that lap could not be made;
the post faces and the buck's front edge carried nothing; and the sill pan's 3/4" drop covered
only 3/8" of the sill course face it discharges onto. No test or drawing showed it.

Three options were weighed. **A** (bury the girts: membrane over the posts and buck, foam out
round them) was rejected: KDAT encased in polyurethane cannot dry (Huntsman's flood case), the
membrane would stop 2" proud of the real water plane, and the slot cannot be filled reliably
behind a set post. **B** keeps the slot and flashes the post's outer face only. **C**, taken
by the owner, is B plus BSI-048's pre-foam "raccoon": FastFlash on the buck's wall side, its
front edge and a 4" band of sheathing, laid after the bucks and before any block, which the
foam then laps — the right shingle order, contrary to what spec §3 argued. The post takes a
2" band where the flange and J-receiver bear; the pan's drip coat runs the sill course face
and underside (the §7.10 splash-zone exception); the head course stays bedded under K6.

The open supplier item moves from the membrane maker to the foam maker: Amrize's written
approval for OnePass HFO over cured FastFlash, plus a mock-up. The K6/K2 strip-ins stay the
only membrane laps onto foam. Koppers' "encased, sealed, or wrapped" line, quoted in
`board_batten_girt_span.md` §7.10 as the general rule, is about aluminium contact; the general
caution is "trapped moisture or water". Decision #102; `resolve/opening_raccoon.py`;
`notes/opening_flashing_spec.md` §3.

## Countertops ready for the slab yard (2026-10-30)

`haus countertops` writes one package per material: a DXF per piece with true arcs, a PDF
shop drawing set and a piece list (`docs/countertop-fabrication-format.md`). Owner's calls
(2026-10-29): 1" on exposed outside corners of the tops, 1/2" on stool horn fronts, a
fits-a-slab check and no nesting, and the 3D model filleted to match.

Each slab edge is classified from the model (wall, seam, abutment, finished) and split where
that changes, so CT-M-KIT-E's south edge is eased to the pantry's face and butts it from
there. Inside corners take 3/8" in quartz and Corian's bulletin 1/2" in solid surface
(`inside_corner_radius_in`). The kitchen faucet hole is a `CountertopHole` on the sink type,
so it moves with the sink; it lands at (352, 423.49) as `notes/kitchen_sink_installation.md`
sets it out.

**CT-M-KIT-N was one 128" L and fit no quartz slab.** MSI quotes no Frost White slab size;
~120 x 55 is the published MSI norm (authored, confirm at order), and even a 126" jumbo is
short. It now seams at the NE carousel's west face, x=32'-3 3/8", into the 90" run and
`CT-M-KIT-NE` over the corner L — the same seam the peninsula corner already takes. The
engine also stopped jogging the run's edges 5/16" over the deeper dishwasher: a straight run
is cut straight.

## Pantry shelves: a ply ladder, lit from the jambs (2026-10-30)

The review asked for something easy to build beside the oak glue-ups, strong enough to
stand on, and well lit. The old design scribed oak shelves between the walls on cleats on
three sides. That needed flat 2x4 blocking at every cleat height before drywall, so shelf
heights were fixed at framing. It put back cleats into the exterior north wall, notched the
centre gable round them, and left the gable's own support unstated. None of the blocking
was modeled. The one light, a wall slot at the west end, grazed the noses, and the gable
shaded the east bay, which is the one the doorway shows.

Owner's calls: a **3-panel ply ladder**, **vertical jamb light channels**, and the west
bay kept at 18" with **pull-out bins**. Three 3/4" maple-ply uprights stand on the floor;
the walls only hold them plumb. The ends screw to the corner framing and the centre is
tied by the shelves and one top angle to a north-wall stud, the case's only fastener in
the exterior wall. There is no blocking. Cleats are glued and screwed to the ply on the bench from a story stick. The back
cleats are gone (the calc was always one-way), and each shelf screws up through its
cleats, round hole front and slot rear, standing 1/4" off the north wall for its movement.

**Bays are 35 1/2", not the plan's 35 3/8".** The modeled room is 73 1/2" between finish
faces. The note had carried 73 1/4" from before the pocket rework, so a 73" carcass would
have left 1/4" a side. 73 1/4" keeps the 1/8" scribe.

The calc was generous: it spread a 250 lb foot over all 18" of depth. On a front-edge strip
the deflection about doubles, to ≈0.10", right at L/360. That is the reason not to go
below 6/4.

Four channels (Diode LED S45, VALENT X at 1.9 W/ft) on one 60 W OMNIDRIVE X at 90" on
`W-M-N1B`, all on the inside PIR. The 2.8 W/ft step would need 84 W, past one driver. The centre
pair are FLOOR mounts at a stated height, because a WALL mount must bear on a wall face.
The engine gained `BuiltInBookcaseBay.board_tops`, a zero `back_thickness`, and
`board_material_ref` (oak boards in a ply carcass) for this. `notes/pantry_climbable_shelving.md`.

## Lighting review (2026-10-31)

Owner goals: excellent task light in the kitchen and the (cheap) workshop, makeup light at
three mirrors, a bath night light, a many-scene living room, replaceable lamps and generic
tape, day/night layers only where they matter, few dimmers. Owner's calls: bed sconces
replace the headboard bar; the engine gets type fields and an advisory lux check only;
kitchen tape stays fixed white, preferably MITTLED; the sweep is the whole house.

- **Scenes need groups.** One relay ran most of the lounge. It is four D215S groups (accents,
  downlights, day, coves) plus a ZEN32 keypad on the existing Z-Wave stick; the scene table
  is `notes/smart_home.md`. Coves went RGB+CCT (E4), split at the slat partition so the
  dining end scenes alone. Each half has its own Gledopto 5-in-1 controller on its own
  driver, the pairs grouped in HA; the controllers are Zigbee, so the second dongle the
  smart-home rules already allow is now wanted.
- **MITTLED kept although it is ~208 lm/ft at 2700 K**, against the ~300 lm/ft rule: A/A4
  task cans now stand over every counter run. Mark U (~400 lm/ft) is the revert.
- **The day layer is 5000 K** (A1 relamped; it was 4000 K) over the puzzle table.
- **Makeup light is from the front.** RM-S-VANITY's two over-mirror Karlies became three
  flanking opal sconces at 64" (P6, 95 CRI / R9 90+ lamps); the suite bath takes the 3-light
  Karlie; every 3000 K Karlie takes the CentricHOME lamp. The bath2 halo's CRI is
  unpublished: kept, recorded unconfirmed, swap if it reads under 90.
- **Night lights**: one E5 2200 K strip per bath (seven), each on a 20 W driver and its own
  Matter relay. The first pass used 60 W OMNIDRIVEs and put `CKT-LT-MAIN` over 80%: a
  driver counts at nameplate.
- **The workshop was ~290 lx against 500.** Six Q1 T8 strips (replaceable 95-CRI tubes) on a
  new non-backup `CKT-LT-BSMT`; four more in the gym, two in the furnace room. The 2x4
  panels (mark D) are the revert. Backup lighting fell 765 -> 579 VA (`notes/backup_power.md`).
- **Over-spec trimmed**: the pantry jambs use mark E's tape, the attic pocket a keyless
  lampholder. The second-floor hall cove is tunable (E6); the garage linear RGBW (W).
- **Engine**: `LuminaireType` gained `color_mode`, `cct_range_k`, `replaceable_lamp`,
  `lamp_base`; `advisory.room_illuminance` grades average lux (preference, never FAIL);
  `electrical.room_lighting` now covers equipment spaces; LightRun products reach
  `haus order`.
- **Class 2 or nothing (owner, follow-up).** The tape carries no listing, so the certified
  part is the supply, and that only holds on Class 2 wiring (<= 100 VA). The first pass put
  the coves, the hall cove and the garage runs on 150/240 W HLGs; every coloured or tunable
  segment is now on its own 96 W HLG-100H-24A with its own controller (runs split where one
  driver would exceed 80%), and the pantry jambs too. The garage's lighting moved to its own
  `CKT-LT-GARAGE`, which kept `CKT-LT-MAIN` under 80%.
- **Owner's other calls in the follow-up:** the basement stair "night" sconces were dropped
  (the rail tape and guide receptacles light the stair); the remaining integrated fixtures
  stay as accepted exceptions — halo mirror, dining pendant, stair chandelier, fans, grow
  bars, the suite's headboard light (G) and the garage's cold-rated shop lights (Q); the
  studies keep the 300 lx target and its advisory as a reminder (desk lamps are the plan).
- **Left fixed white, on purpose:** the stair-rail tape (E), BATH2's evening glow (E3) and the
  pantry jambs (T) each sit on one relay doing one job; tunable would add a controller and
  buy nothing. **Known gaps:** the kitchen counter is not graded (the lumen method averages
  RM-M-LIVING's 701 sf); the gym reads 297 lx against 300, accepted as at target.


## Headers into the plates (2026-10-31, geometry review C3-E1/E2)

Neither header fit under its plates, and `structural.member_interference` excuses every
header/plate contact, so nothing said so. `integrity.header_under_plate` is the grader now
(ERROR, so it gates the print through the integrity line); it found exactly these two.
- **D-G-SERVICE: a flat 2x6 nonbearing header (owner).** The 3-ply 5 1/2" LVL ran 2" into
  W-G-S's double top plate. A 1/2" RO trim is impossible (the MMI unit is 81" in an 81 1/2"
  RO), and W-G-S is a nonbearing gable, so R602.7.4 applies: 1 1/2" nailer, 2" under the
  plates. RO, sill, plates and ST-G-SERVICE unchanged. O3-010 closes with it: K7's "2-ply
  14" LVL" is D-G-OVERHEAD and was right; CLAUDE.md's "3-ply" was this door.
- **D-B-SUNKEN: a flush rim header in FS-M-EAST's band (owner).** The 2-2x10 stood 4 5/8"
  into the plates. W-B-S3-FR bears the band but runs parallel to its joists, so the beam is a
  2-ply 1 3/4" x 11 7/8" Microllam beside the edge joist (`JoistReinforcement.extent`), not a
  bearing ref (that would cut every joist). `Door.header_in_band` frames no wall header, runs
  the jacks to the plates and lays a flat nailer at the head. Graded as
  `band_header/D-B-SUNKEN`, d/c 0.017 on shear (TJ-9000 July 2026;
  `notes/sunken_door_band_header.md`): no table publishes a flush beam with jamb stacks on its
  seats. The review's "point load at 19'-1"" was the stale CN-*-HD-PORCH-W strap station;
  D-M-PORCH's packs stand on the seats. All four porch-jamb straps moved onto the packs.


## Panels under the handle limit (2026-10-31, geometry review C6-E8 / M3-002, M3-006)

The four W-B-W1 enclosures hung at 5' bottoms, putting top handles ~80–96" AFF against NEC
240.24(A) / 404.8(A)'s 6'-7". `electrical.panel_handle_height` (CODE, permit-blocking) grades
the body top now; it read 4 FAIL, now 4 PASS.
- **One top line at 6'-6" AFF.** ED-B-PANEL 38 5/8"–78" (a 54-space 200 A can is 39.37",
  QO154M200P; the library's 36" corrected), PANEL-2 48"–78", BACKUP-PANEL/ENCL 58"–78".
- **Raceways leave inside the panel footprint**, out of the top or bottom, never 12" off the
  face across the working space. Spa and EV feeders re-homed to ED-B-PANEL-2, their circuits'
  panel.
- **The working and dedicated spaces are ClearZones** (`plan/panel_working_space.py`), all
  `required`: 110.26(A) 30" x 36" x 6'-6", and 110.26(E) the footprint to the 96 15/16"
  ceiling. DU-ERV-OA now rides 84 1/2" AFF over the working spaces; both sauna radials moved
  to W-B-CW's x=1'-7" bay; DU-ERV-RISER-SUP leaves its bay east of ED-B-BACKUP-ENCL (+2
  elbows, +0.016" on supply). Extract still governs at 0.441"; 203.9 cfm delivered.

## Fit and product data (2026-11-01, geometry review REPORT items 14-24)

The ten escalations, worked in parallel lanes. What was decided and why, where it isn't obvious:

- **58720XX stays in the library.** It is a trim-first head: the 4" return lies on the frame
  head, needing ~0.38" over it (the outie buck leaves 0.27"), and its back leg tops out 5.20" up,
  1.05" over the K6 head course, so the cap cannot lap it. The owner kept 58114XX.
- **W-M-STOS was retyped, not re-routed.** `haus route` found no lane for PR-M-S-BATH1-DRAIN into
  W-M-HS1 (DU-M-ERV-EXH-TRUNK fills FS-S-WEST's 8 7/8" web window at x=3'-9.8") or the NW chase
  (ERV risers, OA duct, PR-B-KITCH-DRAIN, W-B-W1's footing). The owner's stated last resort,
  accepted: the powder face holds and the mud closet gives up 2".
- **The ERV's real port grid does not fit under the plenums.** 21.3" from case top to ceiling;
  an 8" duct in 2" wrap is 12" OD and its gored elbow 12", so crossing another needs ~24"; OA/EA's
  wraps overlap 2 1/4" at 9 3/4" centres. Broan's guide puts a 6->8 transition and 12" of flex on
  each port (R >= 3"). Held by the owner; only the supply trunk lands on its collar.
- **Trap arms:** 8 fixtures gained 3D vents; no wet vent was used because none of the open cases
  clearly meets UPC 908. The 13 left need arm re-routes as well as vents: plumber pass.
- **Carpet 3/8", not 7/16":** with the cushion cut back at a Z-bar both tuck onto the hard floor;
  the field stands 0.250" proud with 3/8" (inside A117.1 303.2's untreated 1/4") and 0.3125" with
  7/16" (wants a reducer).
- **Peninsula 40 5/8":** 1 5/8 + 24 + 15. The decision's 40 3/4 came from an earlier 1 3/4"
  overhang option; the owner kept 40 5/8.
- **FT-B-S2/S3 deepened to 10"**, not narrowed: narrowing changed the court free body and added a
  schedule row anyway. TB-SG-W1/E1 are still 8" (open in TODO).
- **Murphy door narrowed to a custom 32" RO.** At the finished-floor datum the 38" RO's east jamb
  stood under 80.4" of raked plate. With the west king on the wall's end, 32" is the widest whole
  inch that clears (1/8" under the plate).
- **Sauna R305:** a dropped-ceiling `clear_height_m` exposed 6'-11 1/16" against R305.1's 7'-0".
  IRC R202 defines a bathroom by "a bathtub or shower", so the sauna is one (the basin rule is
  NEC 100's, for receptacles). The ceiling was raised after re-routing PR-B-COND, PR-B-SAUNA-VENT
  and DU-B-ERV-R-SAUNA-SUP, two of which already sat in the liner.
- **Receptacle spacing** now measures along the floor line: a wall standing inside a room's ring is
  traced as a notch (`floor_line_ring`), and a stair well breaks a face only where the floor strip
  in front of it reaches the well (`facing_well_intervals`).


## Main deck goes wood: BuildDeck retired (2026-11-01)

`SL-M-DECK` (414 SF, x 18'-36', y 13'-36') is replaced by `FS-M-NE`, 11 7/8" open-web floor
trusses at 12" o.c. designed for 60 psf live at L/480 (decision #112). Same depth as the TJI
fields and `FS-S-WEST`, so the -13 7/16" seat, the subfloor and the basement ceiling stay one
flat plane; the y=13' movement joint and `RM-B-GYM`'s two-ceiling step are gone. The x=18'
centreline pours `W-B-CS2`/`W-B-CN2`/`W-B-CN` are framed 2x6 bearing walls on their existing
footings, the `W-B-CS` precedent. Main floor is Karndean Cotton Oak LVP over the subfloor
throughout; the coated cap is gone.

Why: the cap dried upward only (F2170 gate), its 6" end bearing could not develop the rib bars
(ldh 14.77" vs 5.25", ACI 318-19 §9.8.1.6 unmet), the boundary needed a movement joint and a
finish break, and every service crossing the band was a cast sleeve. A truss field takes all
of it through the webs.

BuildDeck stays a named revert: `DECK_EPS_INT` (`plan/assemblies/foundation.py`), `eps-deck-form`
in the engine library, and `DECK_CAP_MIX`. Nothing references them. The basis the deck was
designed on, as `params/main_deck.py` carried it:

**BuildDeck is the basis of design (2026-09-12), and the model half-said so already.** This
file named LiteDeck as the product while sourcing both its span basis and its R-value from
BuildDeck. Making BuildDeck the product makes the model self-consistent and picks up two
things LiteDeck's free literature does not publish: a sealed shoring design and a rebar
schedule. LiteDeck (LiteForm) and Insul-Deck stay named ALTERNATES — the depth-matching
argument above is product-neutral and that is exactly the point — but a substitution has to
bring its own span table, its own shoring design and its own R per section with it.

Quantities, from the manufacturers' published tables:

* The section is modular either way: a base panel plus a top hat gives a 10"/12"/14" beam
  and the cast cover over it is specified separately. This deck is the **10" section under a
  4 3/16" cover**. BuildDeck publishes R as installed per section — R-23 at 8", **R-29 at
  10"**, R-36 at 12" — so ``eps-deck-form`` carries R-2.9/inch, not the 8" section's 3.125.
* **The published row, quoted onto ``DECK.published_span`` below.** BuildDeck's
  allowable-live-load table takes the 10" deck with a 4" cap and 2-#5 beam bars to a 20'-0"
  span at 62 psf live load: f'c 4,000 psi, fy 60 ksi, +15 psf additional dead load,
  deflection < L/480, #3 stirrups 4'-0" each end at 5" o.c. and slab reinforcement a 12"x12"
  grid of #4. This span is 18'-0" at a cap 3/16" deeper than the row.
  ``structural.slab_published_span`` grades that read and refuses the row if the section,
  the product or the demand drifts away from what it was read at. The manual states its
  tables are for estimation and that the Engineer of Record reviews and approves — which is
  a review of a table read, not a design nobody has done.
* The LiteDeck WRS manual's consumption table reads 58 SF/cy for the 10" beam at a 4" cover
  and 52 SF/cy at 4 1/2", so 4 3/16" interpolates to 58 - 6 x 0.1875/0.5 = 55.75 SF/cy
  = 0.01794 cy/SF. The 414 SF band is 7.43 cy (7.74 at the old 4 3/8") — against 34.26 cy for
  the whole 9" slab it replaced. (Kept as the
  consumption basis: it is a geometric figure for the same 10" section, and BuildDeck
  publishes no equivalent table.)
* **The shoring design is PE-SEALED, not the installer's.** BuildDeck publishes one by
  McLaren Engineering Group (File 150609.00, 2016): wood stud walls at 6'-0" o.c. with
  2x8/2x10 joists at 24" o.c., 97 psf dead + 25 psf construction live, in place no more than
  6 weeks, struck after the 28-day cure. That is a rental-and-carpentry line, not the 9"
  slab's commercial plywood-and-mobilisation package — the line is in ``prices.toml``, which
  said this on 2026-08-23 before this docstring caught up.
* **One open question for the EOR, and it is not a defect.** McLaren's design uses 25 psf
  construction live load where ACI 347 §2.2.1 asks for >=50 psf live and >=100 psf combined.
  97 + 25 = 122 psf clears the combined floor and not the live-load floor. Ask; do not
  assume either way.

Sources: BuildDeck Design, Engineering and Installation Manual (BuildBlock, 2022) and its
McLaren shoring design; LiteDeck WRS installation manual, Sept 2020 (liteform.com);
Insul-Deck technical summary; ICF Builder's foam-decking comparison. No ICC-ES report was
found for any of the four EPS deck systems examined — see the buildability study BLD-03.

## Wall-top restraint, DF-L plates, and the straight kitchen drain (2026-11-02)

Closes decision #112's three open items.

**Minn. R. 1309.0404 wall-top restraint.** Table R404.1(1) gives 400 plf at the top of every
8' backfilled wall here (GM soil, 6.3' of fill). Subpart 1 wants joists and blocking tied to
the sill "with listed capacity meeting the top of wall reaction", and the derived H2.5A carried
110 lbf lateral. Now:
* `JoistSpec.seat_ties` became `sill_tie` (a catalog part) plus `sill_ties_per_end`, applied
  only to ends on a concrete wall's sill. `FS-M-NE`/`-EAST`/`-WEST`/`-MECH` name `"A35Z"`: 61
  ends, one each. The x=18' plates are toe-nailed again (no net uplift), so 24 H2.5A and 24
  H2.5AZ are gone.
* A35Z capacity: ESR-3096 Table 5 (6+6 SD9112, F1 695 / F2 845, the same at C_D 1.0-1.6, not
  adjustable) x 0.9 for a permanent soil load x 0.86 for an SPF chord (C-C-2026 p. 310) =
  538 lb, or x 0.90 onto a TJI's LSL rim (fn. 6) = 563 lb. A truss end needs 400 lb (d/c 0.74)
  and a TJI end 533 lb (d/c 0.95).
* Parallel walls take footnote f blocking stations (first three spaces, <= 72") with five
  A35Z each, `plan/wall_top_ties.py`: `W-B-N1` (2,400 lb, d/c 0.89), `-S1`, `-S4`, `-N3`, `-N4`.
  A MASA is added at each station with none within 8" (eight, 69 -> 77; moving one
  stranded the plate ends). W-B-N4's station sits at its east end (x=5'-10"), clear of the OA chase and DU-ERV-RISER-SUP.
* New check `code.MN_1309_0404_wall_top` grades all of it; the oracle is
  `notes/main_floor_truss_basis.md` §4.
* **Open:** `W-B-N2`. `FO-M-STAIR` fills its first three joist spaces, so the check reads
  UNKNOWN and the restraint there is an EOR detail (`plans/TODO.md`).

**x=18' plate bearing.** SPF top plates read d/c 1.03 under the stud. They are DF-L No. 2 now
(Fc-perp 625, d/c 0.70), through a new `FramingSpec.top_plate_material_ref`. Same stud grid; 12"
o.c. would have broken the line. `INT_2X6_BRG_HALF_DFL` is the new catlin variant.

**Kitchen drain.** `PR-B-KITCH-DRAIN` runs straight west in the 34'-35' bay through bored holes
in the 27' and 21' blocking (net-section check in the basis note, d/c 0.19), 11.5 ft instead of
the 18.9 ft dogleg. `CO-B-KITCH-FIELD`, the access panel in the theater's RC ceiling, is gone.
The bore is the fabricator's call (`mep.run_through_floor_member` UNKNOWN); the dogleg is the
fallback.

## BATH2 stall-drying loop removed (2026-11-02)

Owner removed the shower dryer and all associated installation components: the inline
fan and filtered intake in RM-M-BED, shower nozzle/backdraft damper, transfer duct, and
countdown timer. Removed the fan's ~30 VA annotation from the shared CKT-LT-MAIN.
Fan/register/timer types, products and catalog prices remain available for reuse.
The ERV exhaust, shower lighting and enclosure, and radiant floor remain as specified.
`notes/bath2_shower.md` §7 preserves the former design calculations as history.

## Study closets, R305.1 Exception 2, and the attic WC chase (2026-11-02)

R305 went red on RM-A-STUDY and RM-A-STUBATH once it measured to the gypsum. Three changes:

- **Both studies are `Occupancy.STUDY_CLOSET`**: finished and occupied, but not habitable
  space (R202's "similar areas"), so R304/R305/R303 do not reach them. They are deliberately
  small (RM-A-STUDY has 49 sf at 5'-0" once FO-A-STAIR and the bookcase pocket are taken out).
  RM-M-STUDY is retagged **RM-M-STUDY-CLOSET** (same uid), so the plan prints it as one.
  Wiring, receptacle, lighting and ERV-supply rules treat them as they treated OFFICE.
- **Bathrooms grade on Exception 2** (6'-8" at each fixture's front-clearance centre, and over
  30"x30" in a shower) when Exception 1's 70 sf does not apply. The sloped path also measures
  from the finished floor now, and does not count floor openings as floor. A new
  `code.R304_1_floor_area` grades the 70 sf habitable-room minimum, which nothing graded before.
- **W-A-STU-W's bath face is furred 3 1/2"** (`INT_2X6_PLUMBING_HALF_FURRED`, aligned so the
  studs and the studio face stay put). FX-A-STUBATH-WC, its flange and its stop moved 3 1/2"
  east: the clearance centre went from 6'-6 11/16" to 6'-8 7/16". The lavatory has 6'-9 1/2".

## Backup trim, a solar-surplus tier, the element-free HPWH (2026-11-02)

The battery plan's verdict was a ~32 h countdown that missed the December bridge. Three reviews
found why: `CKT-LT-BACKUP` carried ~40 lighting devices across both floors. The owners'
intent is narrower (Wi-Fi, fridge and freezer, a couple of lights, a charging outlet, the
sump; heat and hot water only on spare sun). `notes/backup_power.md` §5-§6 is the record.

- **Lighting.** `CKT-LT-BACKUP` keeps the two furnace-room cans, the ESS closet light, the
  kitchen tape and all 13 alarms (one unswitched Kidde branch); 579 -> 65 VA. The basement's
  cans, sconces and PSUs went to `CKT-LT-BSMT`, with the stair-head can its 3-way shares
  (NEC 210.7 caught it as a cross-circuit switch leg); the kitchen cans and pantry PSU to
  `CKT-LT-MAIN`. Alarm standby is counted in the duty (~0.75 W each, an estimate).
- **`BackupTier.SHED` -> `SURPLUS`.** HP3 and the water heater run on battery only on PV
  surplus with SOC near full (HA, `smart_home.md` rule 7), never against autonomy. The EG4 GEN
  port stays free for a generator or car. `backup_calc` grades autonomy, the 48 h cycle and the
  bridge on ALWAYS_ON only, and reports the surplus a strong day leaves (8.14 kWh / 9.4 h
  summer, 0.22 kWh December).
- **HPWH: Rheem PROPH80 T0 RH120-M** (owner, 2026-10-31): 120 V, 395 W, no element, on a
  retagged `CKT-WH` (15 A, 1-pole, a Pro 4PM channel; slot 11 freed). **Its geometry is still
  the 240 V tank's**: the plug-in has side connections Rheem's sheet does not name; held in
  `plans/TODO.md`.
- **Surge**: `Circuit.start_va` (new). Two Zoeller M53s share `CKT-SUMP` (2,328 VA, a 1/2 hp
  start with the other running = 4,664). The worst start with everything else running is
  9,663 VA (`CKT-WH` at 3x) of 16 kW.
- **Result**: always-on 250.0 W AC / 321.0 W battery-side, 40.1 h unaided; summer 48 h +0.43
  kWh, December -7.49; the bridge holds by 0.28 kWh. 220.82 demand 272.2 A of 320.
- **V2H** is a record now, not a rough-in list (§10): one empty 2" Sch 80 PVC to the garage,
  not yet routed.

## SM-B-SOUTH retired: the court-face beds drain by gravity (2026-11-02, C3-E10)

C3-E10 deepened FB-B-S1..S4 to 34" of drained #57 for their ASCE 32 frost credit, and their
floor (-151 7/16") landed under SM-B-RADON's. So they got a second pumped pit: 50" deep, its
own M53, a discharge out the west wall, a second load on `CKT-SUMP`. The frost protection then
depended on a pump. If it stopped, the beds flooded 27" before they relieved at -123 7/16".

The court's stone is lower. FB-SG-W1/E1 bottom at -163 7/16", and W2/E2's soakaway course
runs on down to -175 7/16". So two short `FrenchDrain`s, `FD-B-S-LEAD-W`/`-E` (x 11'-0" /
25'-0", the mirror of FD-SG-OVERFLOW 4' apart), run from inside FB-B-S2/S3 at the tile line
(-150 7/16") south through W1/E1 and end 6" into W2/E2 at -152 7/16". The house stone stops
2.68" short of W1/E1, so a lead is what `drainage.tile_lead` asks for; the receiver must be a
soakaway bed, so it is W2/E2, not W1/E1. The pit, its discharge line and its circuit share
are gone: `CKT-SUMP` is one M53 again (1,164 VA, start 3,500). Always-on is 290.0 W at the
battery and 44.4 h unaided, and the bridge holds by 1.49 kWh (`notes/backup_power.md` §6).
The service load falls to 270.3 A.

- **Trade-off.** The house frost beds now share the court body's flood risk. But a flood has
  to fill the 12" course and then 12" of drained section before it reaches the S-bed floor.
  That beats a single pump failure. The S-beds' seepage now reaches the soakaway uncounted by
  `soakaway_storage` (`notes/court_soakaway_storage.md` §6). The old pump was never rated
  against that inflow either.
- **Not taken:** an engine "stone continuity" field letting the beds claim W1's body across
  the 2.68" gap. The owner was fine with either. The leads are house source only, and they
  are real pipe in a real trench.

## Owner placeholders named: vanity, bed, camera, motion, TV (2026-11-02)

Five "owner selection" and "class of" records became orderable products (owner picks,
facts read 2026-11-02 and cited in each `Product.source`):

- **P6 vanity → Hinkley Soren 50910BK**, black, three at the same 64" centres. One E26 under
  a 6 W cap, so the lamp is a Waveform ModernVintage A19 filament (5 W, 450 lm, 95 CRI):
  1,350 source lm for the three against the 2 x E26 allowance's 4,800, taken for the look.
  The arches went **matte black** with it (Kohler K-30638-BLL, same envelope; a new
  `plain-arch-mirror-black` symbol). Open: the UL damp label and the box offset.
- **J2 bed sconces → retired.** No US-listed hardwired GU10 swing arm turned up below
  ~$400 (Hudson Valley Clark, aged brass only), so RM-M-BED's pair are J1, the WAC Sprig
  already in the house: one product, switch on the canopy, no replaceable lamp.
- **Porch camera → Reolink Omvi 3i PoE** (RLC-833A discontinued): `ED-T-CAM-PANTILT`,
  202 x 151 x 125 mm, hung 13/16" lower, **PoE+ at 20 W** — the switch's only 802.3at port.
  PoE total 82 → 90 W; the outage shed grows to 85.2 W, always-on falls to 211.8 W, the
  battery alone runs 45.9 h and the bridge holds by 1.87 kWh (`notes/backup_power.md` §6).
- **Night-light motion → IKEA MYGGSPRAY**, eight placed (`plan/motion_sensors.py`), Matter
  over Thread on the ZBT-2, not Zigbee. The basement stair one has no night run to drive yet.
- **Theatre TV → TCL 98QM8L** on a **Monoprice 12994** tilt mount: 5 1/8" off the wall is the
  only listed mount found that clears the 3 1/2" over RC1/DATA1 without spacers (fixed and
  low-tilt mounts sit 1-2 5/8"). VESA 600 x 500 is the 98QM8K sibling's: confirm.
- **Garden flood:** the Alcon stays; its 60 deg / 1,800 lm is now written as an allowance
  until the IES file is read at order.

## Drain fixtures vented in 3D; wet vents graded under 908 (2026-11-02, C6-E7)

`mep.trap_arm_developed` now grades a wet vent against MN 4714 / UPC 908 before it may end
a trap arm (`checks/mep/wet_vent.py`, oracle `notes/wet_vent_basis.md`); a failing one is
walked past. The basement WC's "wet vent" through the utility sink fails four ways (not a
bathroom group, Ø1.5" for 6 DFU, two drains upstream, WC first), so it got a dry tee.

Ten of the thirteen open fixtures now meet a vent in 3D, all individual tees (no AAVs):

- **Basement:** BATH-WC 69" of 72" (tee under the slab, up W-B-STR2 onto the lav vent;
  the footing and towel-bar backing hold it there); SAUNA-SH 10", SAUNA-FD 8". Three new
  cast slab sleeves in `mep_sleeves.py`.
- **BATH2/laundry:** WC 22" (up W-M-HS1), SH 22" (up W-M-BA2E2), laundry sink 15" (up W-M-CLN).
- **Hall bath:** WC 18" (up W-S-W1), SH 26" (west of the ERV chase header, 0.75" off
  CD-M-DATA-PORCH).
- **Suite WC** 9", up at x=112" west of DU-S-ERV-HP-FEED. **Attic SH** 5", east via W-A-C2M
  because the FO-A-HALL trimmer blocks the straight riser.

Three stay open, each boxed in by another trade, so `mep.trap_arm_length` keeps its plan
`hypot` and the 3D walk stays ADVISORY (plans/TODO.md). The suite lav and tub-shower cannot
wet-vent: the WC joins upstream of both, against 908.2.1.4.

## Plant room: rubber base kept, sheet re-patterned, valve and spigot (2026-11-03)

- **Flash cove re-examined, rubber base kept.** Tarkett publishes no coving detail for First
  Class; Mannington (6" cove, MLG-33 seams) and AHF/Armstrong (S-761 at the cove seams) do.
  The owner kept First Class and the 4" Johnsonite base with a silicone toe, re-patterned to
  **Windsor Gatsby 87061** (~$2.50/SF) in RM-S-PLANT, and the attic studio and studio bath
  take the same sheet and base as `catlin-vinyl-gatsby`. Named alternatives: Beauflor Blacktex
  HD Canvas 109M, Mannington Platinum Tapestry 130451. The print is a 9" white-marble tile
  with black diamonds and a gold pinstripe; the viewer draws it as `tile-gatsby-grid`
  (`ui/src/three/tileMaterial.ts`). The renderer now includes the alternating black-marble
  corner diamonds and paired gold diagonals, matched to the product swatch; the printed
  joints stay flat on the sheet-vinyl surface. Browser review covers all four Gatsby rooms.
- **Leak valve dropped.** `APPL-S-PLANT-VALVE` and its ZAC36 type are deleted; the stub's
  stop and the main are the shutoffs.
- **Spigot onto the balcony.** `FX-S-BALCONY-HYD` moved 7'-4" -> 12'-8", directly over
  `FX-M-PORCH-HYD` in the stud-003 / WIN-S-PLANT4 king bay; its riser tees off the porch leg
  in the wall plane, and `PR-M-CW-HYD-DIST` now reaches that tee (it used to stop 8" short).
  The watering stub, sleeve, bore and backing moved with it.
- **Basement bath follows (owner, same day).** `RM-B-BATH` leaves the library `vinyl-sheet`
  and its flash cove for `catlin-vinyl-gatsby` and the rubber base, so all four sheet rooms
  are one sheet and one base; `flash-cove` and `vinyl-sheet` bill nothing and stay priced.

## Smart-switch reduction (2026-11-03)

- **Why.** 24 D215S relays, 2 wired companions and a Matter ELV dimmer cost about
  $1,200-1,900 over plain devices, and the D215S is discontinued. Smart control stays only
  where it pays: exterior lights, the plant photoperiod, gym routines and the lounge scenes.
- **11 relays, now the D315S-1BW** (`ED-T-LEV-MATTER`, Matter out of the box): entry, garage
  door pair, porch, garden flood, plant timer, gym cans and strips, lounge accent / downlight /
  day, kitchen peninsula. The largest load is the plant room's 185 W against the D315S's
  3 A LED (about 360 W). No companions, no Matter dimmer.
- **Plain:** the cove, soffit and hall paddles become hard offs left on (HA drives those runs
  through their Zigbee controllers); dining, kitchen perimeter, under-cabinet, closet, laundry
  and BATH2 evening are `E5601-W`; the hall and stair 3-way pairs are `E5603-W`. The IKEA
  drivers need no relay: the TRÅDFRI stays unpaired, DUBBELKISEL is the drop-in once stocked
  in the US. The sauna dimmer is the Lutron Diva `DVELV-300P` (on the OMNIDRIVE X list).
- **Bath night lights retired** (owner): seven E5 runs, their PSU-20s and relays, the eight
  MYGGSPRAY sensors (`plan/motion_sensors.py`) and `LR-M-BATH2-CAB` are deleted. Each bath's
  vanity receptacle carries a dusk guide light instead: GFNL2-W (`ED-T-LEV-GFCI-GUIDE`) on the
  five device-GFCI baths, the plain T6525-W on the two whose breaker is the GFCI (`RM-B-BATH`,
  `RM-A-STUBATH`), so no outlet sits behind two GFCIs.
- **Premium now** about $300-600. Notes: `notes/smart_home.md`, `notes/workshop_receptacles.md`.

## Interior doors and hardware finalized (2026-11-03)

- **Hardware.** Kwikset Halifax Square in satin nickel 15 (US15 / 619), house-wide, hinges in
  the same finish; Schlage Latitude is the fallback. Privacy on every bath and bedroom,
  passage elsewhere. Pockets use retail parts: a privacy lock plus edge pull at `D-B-BATH`,
  flush and edge pulls at the pantry and laundry. The 28-set lump became six rows driven by
  `DoorType.function`; it could not split while `DT-INT-SWING32` hung at baths and studies.
- **Core.** Hollow on every commodity leaf. The exceptions: `D-M-BED2` stays solid and sealed
  (its 15 cfm leaves under `D-M-BATH2`); `D-S-BATH1` goes solid and sealed, making up through
  an offset 6x6 grille pair in `W-S-BD-N`'s west bay; `D-M-BATH1` goes solid with its
  undercut; `D-B-SAUNA` is a stock insulated wood sauna door; `D-B-PLAY` keeps its solid pair
  with gaskets and an astragal, but no automatic bottom (its 30 cfm supply leaves under it);
  `D-B-SHOP` is a cheap keyed 36" steel prehung, sealed, made up through `D-B-FURN`.
- **Sauna balance.** The sealed door needed the room balanced. The 20 cfm extract is
  R303.3's graded continuous rate, so the supply rose from 12 to 20 cfm and the gym gave up
  the 8 cfm on the same plenum. Static and delivered flow are unchanged (0.441", 203.9 cfm).
- **`D-M-STUDY`** keeps its glazed swing door and opens to 174 deg on a 3" magnetic holder,
  out of the living-room walkway. A bifold or a tracked panel was the alternative.
- Record: `notes/interior_door_schedule.md`.

## Porch guard on its columns; QO depth; roof and rake drawings (2026-11-04)

- **Porch guard** (owner): the cast columns PT-SG-BR1/BF1/BR3/BF3 are its posts. One
  `RL-SG-PORCH-*` per span (`params/porch_guards.py`), each end on a column face by
  `start_post_ref`/`end_post_ref`: the engine draws a rail bracket per rail there
  (`COLBRK`, billed as a count) and no post. Side legs on the W-SG-W1/E1 tops, a post at each
  house end; only the south leg is on the plank (8 blocks). The PTHRESH cheeks are gone; the
  stair guards' head posts belong to `-SE`/`-NE`. Every base sits wholly on one substrate
  (test-graded). 36.8 LF, 12 posts, 12 column brackets. Record: `notes/porch_stair.md`.
- **ED-B-PANEL** depth 4.79": the QO154M200P box is 3.75" (data sheet p.4) plus the separately
  ordered QOCMF54UC surface cover (1.04"). Its working-space zones re-datum off that front.
- **Drawings:** the roof plan keeps the 7/8" garage/canopy edge offset (first merge gap 1/2");
  layer-ladder labels wrap to the room left inside the viewport, so the rake detail's roof
  labels stay on the sheet.

## House strips to IRC Table R403.1(1); NW corner re-fitted (2026-11-05, geometry review C2 E1)

- **The finding was true, and wider than reported.** Table R403.1(1), 50 psf snow, 3 story
  plus basement (the habitable attic read as a storey, conservative), footnote b at 36': 32x11
  at 1,500 psf, **25x8 at 2,000**. Every FT-B-* strip was 20" — the perimeter too, since the
  table covers a light-frame house on a concrete basement.
- **Soil is one value now:** `checks/soil.site_soil_bearing_psf` reads GM's IBC 1806.2 row
  (2,000) before the profile's 1,500, so S-001, S-100's notes and the deck check print the
  number the engine grades with, with its basis.
- **Prescriptive widening, outboard faces held:** 25" everywhere, grown 5" inboard;
  `_STRIP_DEPTH` 10" because the inboard toe passes 8" and R403.1.1 wants P <= T; 15" under
  S1..S4 (13-15" toes). Assemblies renamed `FOOTING_25`/`FOOTING_EXPOSED_25`. +5.45 cy of strip,
  -0.76 cy of slab. `structural.footing_size` grades it (21 PASS), and is a permit item.
- **NW corner:** the pit moved 5 1/2" east and 5 1/2" south (owner: a few inches at most);
  the cleanout moved instead of the pit (owner). The sump discharge could no longer reach the
  old rim route between the ERV risers and leaves through W-B-N4 above grade in a new sleeve;
  the kitchen drain and main drain re-jogged round the new cleanout. Thermal-break oracle
  re-run (`sunken_garden_court_free_body.md` §11p).


## 905 vents and the 3D trap arm under the CODE id (2026-11-05, C4 E11-E13)

Every fixture vent now leaves its drain at a sanitary tee at the top of its drop, within one
arm diameter of the trap weir, its first leg rising at 45 degrees or steeper, and plumb to 6"
over the flood rim before it offsets (`mep.vent_connection`, UPC 905.2 / MN 905.3 / 905.5 /
MN 1002.2; oracle `notes/vent_grade_basis.md` §6). `mep.trap_arm_length` is the 3D walk
(`checks/mep/trap_arm.py`) since then; the plan-`hypot` version is deleted. One vent is open.

- **The weir under a framed floor is 3" below the datum** (owner): a tub, shower or floor
  drain whose outlet is within 6" of the floor traps in the joist bay; on a slab the trap is
  at the foot of the authored drop. WCs and sinks keep their port. `trap_weir_m`.
- **A flood rim is declared, never the body top.** `FixtureType.flood_rim_height` (over the
  body's base): the tub-shower types carry their 7' surround and the vanities a backsplash, so
  the body top asked the attic vents for 289". Declared only where the type's own source
  states it (SEKTION/Chulton 36", ÄNGSJÖN 36" AFF, SUNNERSTA 36" AFF, D-Code 34" AFF,
  Swanstone threshold 4 1/2", the liner pans P2709.1's 9"); the rest keep the conservative top.
- **Basement:** a vent cannot rise through the 3 1/2" slab except in a cavity, so each tee sits
  where its drain passes under the riser's wall. The lav leaves its stub at 45 degrees into
  W-B-CW2. The sauna branch runs north to W-B-SA-N2 and west under W-B-SA-N (shower arm 34",
  FD 38"), with CO-B-SAUNA-TURN for the 180 degrees. The WC's x=12' leg met a wall only at
  84", so the 3" branch runs south, 45 degrees SW to W-B-STR2 (arm 70" of 72") and down that
  line; CO-B-BATH moved onto the diagonal and CO-B-STACK-BASE 7" north between the bath tie
  and the main's two 1/8 bends. 0.250"/ft on two segments has no spare.
- **Main floor:** the BATH2 tub's router take-off (100.64", 216") is inside the BA2E/CLN
  corner studs and x=98" is shut by partition-block-W-B-CW3-001, so its arm crosses joist
  13's web to a tee under W-M-BA2E2 at (8'-2", 17'-0") (27" of 42") and the laundry supplies
  stay put. The shower tees under the same wall; its level leg runs at 115.4" to clear
  DU-M-ERV-R-SUITEBATH. The laundry sink tees where its waste crosses the floor (arm 0") and
  leaves at 46 degrees into W-M-CLN. CO-B-WC2-HEAD's cap leaves on a 45 wye, clear of the WC
  vent; SH2's longer arm took it past 707.4's 5', so CO-M-SH2-HEAD is new.
- **Open, BATH2-WC:** no 45-degree path from the closet bend crosses TJI 16/17 and the
  CMFS01/03 seam joist to W-M-HS1 (a 5.4" climb against a 3.9" window per joist), so its
  level leg runs under them at -13 1/2", under the bowl's real rim. A headered chase or a
  moved fixture/wall closes it; until then `mep.vent_connection` stays ADVISORY.
- **Suite: individual vents; a 908.2 wet vent was rejected.** The grader reads the lav's 2"
  drain as the wet vent and wants it flatter than 45 degrees, and every lane toward the tub
  crosses CD-M-DATA-KITCH at 115.5" (a 2" needs 117.15"), under the 118.5" box rail and
  PR-A-HW-STUBATH (best margin ~0.1"). Each fixture takes a 1 1/2" dry vent in W-S-SN3 onto a
  1 1/2" header inside the wall at +17'-10" (8 DFU per Table 703.2 against 6): no vent rises
  through FS-ATTIC east of x=10' (FO-A-HALL's trimmers and DU-S-ERV-HP-FEED leave 0.4"). The
  WC collector loops north under the wall so its vent rises plumb.
- **Second floor:** the hall tub's arm runs 11" west under W-S-CH-W to a tee in the chase,
  crossing FO-S-ERV-CHASE's LVL header (UNKNOWN, TODO). The BATH1 WC's arm runs on to
  W-S-BD-N's plumbing cavity (58" of 72"); the vent rises there, not in exterior W-S-W1, and
  FO-S-BATH1-WC-DRAIN moved with the drop. The vanity arms are re-profiled to a 1.1" fall.
- **Attic:** the shower's arm runs 20" east to a tee in W-A-C2M; the lav tees at the top of a
  1.5" drop. The bar's header rose to 3'-7" (6" over its 36" rim) and PR-A-STUBATH-VENT's low
  end with it; both hold ~0.1"/ft, under the house's 1/8", because the stack tee at 3'-9"
  caps them. A split into a graded riser plus an ungraded branch was tried and refused.

## Balcony fascia guard on screws and backing (2026-11-05, geometry review C1 E9 + C2 E2)

RL-SG-BALCONY's Ultralox fascia mount is now buildable as drawn. The 06/24 install sheet's
5/16" x 4" through-bolts could not reach a block (bracket + fascia + rim + block ≥ 3.75"). The
2025 Product Guide p.37 governs instead: four SD04964 5/16" x 6" structural screws per bracket
into SG ≥ 0.50 backing. The engine walks each screw through the deck
(`resolve/railings/fascia_backing.py`) and refuses one that misses its backing or, on a
straight bracket, holds under 4D to the band's end. Basis and hand check:
`notes/balcony_fascia_mounts.md`.

- **Rim:** `2x12:kdat`, painted, replacing the non-stock 1.25x11.25. The joist now stops at
  the rim's inner face at cantilevered and beam-borne ends (F3-108, `resolve/floor_ends.py`),
  so the stick is 1 1/2" shorter. That rule is house-wide: FS-BW-FLOOR's four beam-borne
  joists lose 3/4" a side too. Post spacing is 60 1/4", which keeps four front bays.
- **Backing:**
  - Flanks: two blocks tight to the rim at each straight station.
  - Front: two 20" sisters inboard of each interior post. `JoistReinforcement` packs now share
    plies only within one `extent`.
  - North edge joist: doubled into the 1 1/2" rim oversail, which is lengthened from 1/2" so
    the end posts' rear screws hold 1 3/8" to the cut end. The movement gap to the cladding is
    1 3/4" (was 2 3/4"). The doubling breaks with the rear flashing at D-S-BALCONY, clear of
    the door's threshold outriggers. The balcony note's §18 re-works the columns for the
    40 1/8" guard, and the span readers take the field to the rim axis (`FloorEnds.extension`).
- **Corners** (owner): FM244390 is the maker's own corner detail. It is drawn to the product
  drawing, with the outboard walls full, the inboard walls jogging 45° to the flanges, and the
  post corner open. Its screws are graded for reaching wood, not for end distance. The flank
  rims now lap the edge joist's end.
- **Height:** the stock 48" tube gives 40 1/8" over the plank, derived from
  `post_tube_length` (≥ R312.1.2's 36"). The owner had no height preference. The resolver
  refuses a post longer than the tube.
- **Drip:** TR-SG-DRIP is four pieces, notched at each bracket's front leaf (uid SGFF01AAAA is
  spent).
- **Rejected:**
  - A house-wide railing swap. Avant saves ≈$0.6–1.3k of ≈$10k on a shorter warranty, and
    36" panels save ≈$200–400.
  - Through-bolts with relieved fascia.
- **Kept:** the aluminium dry-deck. Its price research is noted in `prices.toml`.

## Interior guards at 36"; a knee wall on ST-M2S's partition (2026-11-05, geometry review C1 E2)

- **Height:** the owner chose 36" panels indoors (R312.1.2), the same Williams Colonial
  system, now on `RAILING-INT-STAIR-GUARD` with the BP04450 surface base. The 36" level
  panel's model number (CP252306B) is inferred from the 42" and stair panels and is
  confirmed at order. RL-A-FLIGHT-GUARD was already 36".
- **Datum:** RL-S-STAIR, RL-S-STAIRHEAD and RL-A-STAIR stood on the joist tops, 1 1/2" under
  the oak. Their `base_elevation` is the oak now. At 42" RL-A-STAIR's east post would have
  run 1" into the roof; at 36" it clears by about 5".
- **Blocking:** each RL-A-STAIR base sets its north screws in the trimmer pack's LVL and its
  south pair in a 2x12 block nailed to the pack's south face.
- **Knee wall:** the owner chose `W-S-WELL-KNEE`, a framed 2x4 wall on the generated well
  partition's top plate, 36" over the oak, from the well head to nosing 5 (to the landing end
  since 2026-11-17). It replaces the metal leg RL-S-STAIRHEAD-N (uid FR1DYXJJH7 spent). The cap (`SL-S-KNEE-CAP`) is a 5/4
  oak tread ripped to 5 1/4", 3/8" over each face. RL-S-STAIRHEAD's end post stands on the
  cap's edge, 1 7/8" off the gypsum. The platform rule lifts W-M-WELL's body to meet the knee
  wall; its gypsum still stops at the plate. Guard run 26.1 -> 21.5 LF; the framer installs it.
- **Kept metal:** the hall's east and head edges (fascia on BM-S-HALL and the header) and the
  attic study edge. A wall there costs floor and light over the stair for no saving.


## Vanity floor: Jume Onyx Blue (2026-11-06, owner)

RM-S-VANITY replaces MSI Agua Linda with Ivy Hill Tile Jume Onyx Blue,
EXT3RD107036 / Home Depot 318355007. Actual faces are 23.62 x 47.24 inches,
polished rectified porcelain, two pieces / 15.49 SF per case; platinum epoxy
at 1/16-inch grid joints. The listing advertises 16 print faces; no independent
claim about print resolution is verified. DCOF remains <0.42, in the sinks-only
room. Thickness fields conflict at 10/10.5 mm: allow 10.5 mm until measured,
with 1/8-inch membrane and ~0.212-inch combined mortar to preserve the 3/4-inch
finished height and doorway plane.

The owner's tile-only allowance is $8/SF; Home Depot currently displays $9.19/SF
($142.29/case). The 19.8-SF net / 24-SF order takeoff needs two whole cases:
$247.84 at budget or $284.58 at the displayed case price, before freight/tax.
The installed material rate includes setting supplies and epoxy, $9.50–12/SF;
large-format labour and the separate membrane scope stay as before.

The browser viewer now uses bundled product photographs at 512 x 1024 pixels
per tile, true face dimensions, narrow metric joints, recessed grout normals
and a polished glaze mask. Three photographed faces plus one rotated repeat
represent the available imagery; they do not purport to reproduce all 16 faces.
See `notes/bathroom_tile_budget.md` and `ui/src/assets/tiles/jume-onyx-blue.md`.


## Opera Blue: preserve the photographed onyx depth (2026-11-06, owner)

The owner supplied installed and face photographs showing cloudy blue layers,
irregular cream bands and fine crystalline veining missing from the procedural
Opera Blue rendering. RM-M-BATH2 keeps Selene Opera Blue EXT3RD101601, its floor
assembly, budget and 1/16-inch platinum joints. The browser finish now samples
matching product photography, using three actual faces plus their 180-degree
rotations in a six-cell repeat. The source images preserve the visual depth;
the glaze remains smooth polished porcelain, with recessed grout and a separate
roughness/glaze mask. The images are bundled for offline rendering. The obsolete
procedural onyx pipeline is removed now that both onyx selections use photography.
See `ui/src/assets/tiles/opera-blue.md` for sources and the represented face range.

## Water heater to the under-stair closet; gym head on the studs (2026-11-09, owner)

`RM-B-FURNACE` and `RM-B-WORKSHOP` have no heat and the HPWH's chill was their largest load
(`notes/basement_winter_heat.md`). `EQ-B-WH` moved to the closet's SE corner with both air
connections ducted through `W-B-WELL` into the stair. The planned orientation (exhaust east,
controls at the door) proved impossible on Rheem's drawing: the exhaust is right of the display,
over the riser, and the top inlet is opposite. Rotation 180 was the owner's pick, with the
exhaust wrapping the tank's north side at about 63"; it is the one quarter where the 91" elbow
clears the stair soffit and the T&P stays off `W-B-WELL`. `D-B-CLOSET` went to a 32" leaf, 6 3/4"
off the corner so its jamb clears `FO-M-STAIR`'s point load. R302.7 gypsum under the flight is an
allowance, because no `Stair` field holds it. `EQ-B-HP2-GYM` moved to `W-B-S3-FR`, straddling the
jog, with its plate on the framed run (`BK-B-S3FR-HP2-GYM`); the ESS-lid transfer grilles were
dropped. EQ-M-HP2-OD's comments now say four-port, per Gree's submittal.

**Amended the same day (owner): the inlet duct is dropped.** A review found no buildable inlet
assembly: Rheem's elbow leaves 1-3" of the 12" flex section it requires, the north turn hits the
soffit by about 4", and the bay east is 5 5/8" clear. The exhaust stays ducted with stock parts;
the inlet is open, fed by a 12x10 grille and sleeve in `W-B-WELL`, with the 3/4" undercut Rheem's
one-duct listing asks for. Moving the tank was not pursued: the closet has about 13" of spare
width and it would need about 17". Numbers: `notes/basement_winter_heat.md`.

## 2026-11-09 — BATH2 molded drain centered by adjusting the full joist layout

The SS-3636 drain was 1/4" off FS-M-WEST joist 011's centre, so the 2 3/4" plumbing offset
could not connect to the pan. Move the entire joist from y=176" to 170" and add one uncut
TJI 230 at y=186": bays 10/16/6", all <= the existing 16" rating, same span and bearing.
The centered 6" subfloor clearance leaves the basement ceiling closed. The service port
and 2" pipe now meet at the molded centre, pipe top 1/4" below subfloor per Swan's guide.
Hot turns move to y=188", the sauna hot lane to x=195", and the shower hot riser to y=189.5"
to clear the new joist and its neighbouring routes. One TJI and one A35Z are added by the
existing takeoff. The trap arm is straight, with its cleanout takeoff shifted 1/4" south;
the vent tee, cleanout cap and main-drain tie remain. Detail and drawing:
`notes/bath2_shower.md` §5.

## Water heater to the workshop's NE corner, both air connections ducted to the hall (2026-11-09, owner)

A review of the closet layout found three problems: `PR-B-WH-COND` ran through `D-B-CLOSET`'s
doorway and sat where the leaf lies at 90 deg (only the 55 deg stop hid it), the exhaust looped
because the 41 3/4" closet gave the tank no room to turn, and the hot side was long
(`PR-B-HW-TRUNK` 19.3 ft for 4.4 ft of straight line; `PR-B-HW-KITCH` 57 ft).

`EQ-B-WH` now stands open in `RM-B-WORKSHOP`'s NE corner, back on `W-B-CW2`. Rheem (AP22654
Rev 01, read in full) lists ducting both connections for any size room and names no
workshop exclusion. Both air connections are ducted through `W-B-HALL-W` into the stair hall,
so the chill and the evaporator's air are the hall's and shop dust stays off the filter. The
header moved beside the tank: trunk 7.2 ft, every branch but the powder lav's shorter, every
fixture's wait lower (kitchen 1.35 -> 0.70 gal). `D-B-CLOSET` is plain storage again, 32" leaf
kept, standard undercut. `RM-B-ESS` was not shrunk.

What the review's plan assumed and the model refused:
- **Two bays, one boot each.** `W-B-HALL-W` has one 12"-clear bay north of `D-B-SHOP`; the next
  is 9.8" (stud to `D-B-BATH`'s pocket king). Both boots stack in it.
- **Straight ducts.** A boot's collar takes its duct square, so each run is a straight leg and
  one 60 deg bend; the tank turned -40 deg (not -20) so the side port and the elbow's outlet
  share that leg's line.
- **`DU-B-ERV-R-GYM` south of the tank at y=15'-3".** The intake crosses that line; the radial
  instead runs on x=9'-4" to y=13'-4" and east over `D-B-SHOP`'s head, about the same length.
- **The corner was clear overhead.** `PR-M-S-SUITE-DRAIN` dropped onto an 86" lane straight
  through the elbow (91"). It now holds 98" in the joist bay past the tank and drops 3" west
  of it.
- **The header's branches re-laid by `haus route`.** Per-branch proposals ran through
  `W-B-HALL-W`'s cavity and around the furnace room; the lanes were drawn by hand, fixture-end
  legs kept, and graded by `haus check`.

Rejected: the closet in place (above); the bath sliding north under the flight; a hall alcove
with a louvered door (dropped once the tank could stand in the workshop with ducted air: no
new walls or door, and the evaporator stays off shop dust); the HPWH in the ESS closet; moving
the header alone (the trunk stays long); shrinking the ESS closet (no door needs the space, and
it costs hydrogen containment margin).


## Plant-room reservoir geometry and vacation reserve (2026-11-10)

Owner requires approximately ten gallons, 24 small/medium pots in two independently timed
groups, ten days with manual fill CLOSED and up to $1,000 hardware. Floor leaks stop fill
and irrigation locally with manual reset; the earlier no-shutoff preference is superseded.

The reservoir is now a tapered lidded BRUTE with its full 18-inch handle envelope, a
separate float bracket/discharge and top-entry suction. A removable 36 x 12 x 24 equipment
rack and co-located wired floor detectors are separate placed objects. Two SHURflo bypass
pumps avoid the prior SEAFLO pressure-switch cycling problem. A normally-open DPDT
seal-in relay requires manual ARM after a leak, low water or mains loss, independent of HA.
No auxiliary FloodStop output behavior was invented.

Shared water budget: 9 gal fill minus 1 unusable minus 1 reserve = 7 gal / ten days; each
12-emitter zone starts at 210 seconds/day. Tank + lines + bounded fill delay releases
11.875 gal, approximately 0.144 inches after conservative tank/rack displacement.

Actual product parts replace text-only install parts, with no rebilling of kit contents.
Hardware estimate $930.42 includes dated allowances, not a complete supplier quote.
`notes/plant_reservoir.md` keeps qualification holds visible: potable float/air-gap review,
delivered bracket travel/dimensions, procurement, both-sensor spill coverage, electrical/
hydraulic commissioning and the physical ten-day closed-tap trial. No invented fixture-unit
row was added to make supply sizing appear graded.


## 2026-11-10 — Dimensioned canopy ColorGard run

Replaced the two east-entry snow-retention point markers with one ColorGard 2.0
unpunched run hosted by RF-BW-CANOPY. Four full S-5-N seam clamps, four VersaClips,
three SnoClip II feet and the roof-matching ColorStrip now resolve from the same
layout as their purchase quantities. A 7-5/8-inch south setback keeps the shared
panel register's first-clamp cantilever below S-5!'s eight-inch limit; the north
setback stays two inches. One 7-foot-8-inch crossmember is cut to about 5.2 feet.

Geometry, component quantities and budget pricing are corrected; supplier drift-load
sizing, adjoining-garage tributary snowpack and SnoClip pan support remain open.
See notes/north_entry_structure.md §5.

## Bath floors: Lifeproof Limestone (2026-11-10, owner)

Opera Blue did not work in RM-M-BATH2. RM-M-BATH2 and RM-S-BATH1 both take Lifeproof Limestone
LP521224HD1P6 (`catlin-tile-limestone`), one material replacing Opera Blue and Carrara;
RM-S-VANITY keeps Jume Onyx Blue. Straight grid, long axis along plan Y: the product photos show
a half offset, which a 12x24 should avoid. 3/16-inch joints. Both floors stay 3/4 inch total
(1/4-inch DITRA-HEAT + 8 mm tile + ~0.185-inch mortar), so no door or transition height moves.

Grout leaves epoxy on these two floors for MAPEI Ultracolor Plus FA #5014 Biscuit, the owner's
Haystack warm tan in MAPEI's line; no published cross-reference exists, so confirm on a cured
sample (#5015 Bone is the paler fallback). A large-format setting note applies: a 12x24 has a
side over 15 inches. The listing was read from third-party copies, so DCOF, thickness and
rectification are to be verified on the delivered box. Tile-only falls to 8 cases at $298.16
from $682.14. The viewer samples the supplied swatch; see
`ui/src/assets/tiles/lifeproof-limestone.md`.

## BED3 returns to System 1; its attic ERV radial is retired (2026-11-11, owner)

`DU-A-ERV-R-BED3` carried a 5 cfm stale-air pickup about 55 LF on six elbows (ratio 2.30
against 2.50): west to the deck chase, south, east in the 18'-0" FS-ATTIC bay, then diagonally
across `RM-A-EAST-UNFIN`, through three attic floor holes. BED3's 80 cfm supply meanwhile
returned only under a 3/4" undercut (9.7 Pa). The HP1 return plenum is on the other side of
`W-S-BW3`, so the pickup is deleted and BED3 returns directly: `REG-S-HP-BED3-RET`, a 12x12
filter-back sidewall grille over `D-S-BED3`'s flat header (no cripples, so the bay is clear
king to king), and `DU-S-HP-BED3-RET`, a 6 wide x 12 tall stub into `EQ-S-ERV-MIX`'s east
face. Inside the box, DU-S-HP-RET's inlet and DU-S-ERV-HP-FEED's drop leave only the south
half of the neck for the stub, and it stops 1/2" short of the face. Hall return 570 -> 490.

Owner's choices: the freed 5 cfm of extract goes to the kitchen (6 -> 11; supply cannot drop,
N1103.6 has 1.6 cfm of margin); `D-S-BED3` goes to the factory 1/2" (`DT-INT-SWING30-PRIV-STOCK`);
BED3 keeps its fixed windows plus the ERV air System 1 delivers. `DU-A-ERV-R-ATTIC` was retyped
EXHAUST -> RETURN to match every other stale-air pickup; it is now the run serving
`EQ-A-ERV-MAN-EXH`'s declared return port, which BED3's run used to serve. Open: line the stub (the
blower is a few feet away); the hall's 490 cfm would now take a stocked 12x24x1 filter (~245 fpm).

**Moved north the same day (owner).** Over the door the return was 15" from `REG-S-HP-BED3` on
the same wall at the same height, drawing on the supply's own air. `W-S-BW3` has only 6 3/4"
north of the door's king, so the grille went round the corner onto `W-S-BW4` (centre y=34'-2",
above the desk, 6'-5" from the supply), where `DU-S-HP-RET`'s east lane runs 8 1/4" behind the
bedroom face. The 6x12 stub is now a shop take-off on the trunk's side, ending on its
centreline. Its slot is set by two out-of-step 16" grids: BW4's studs (402"/418") and
`SF-S-HP1`'s east 2x2s (396 5/8"/412 5/8") leave a 9" overlap, and the trunk turns west at
y=411". A slot at y 32'-3"..32'-11" also fits, 5'-0" out; the north one was taken.

## Tee branches frame to the through wall's studs; the board goes on after (2026-11-11)

At every T/X the branch's framing stopped at the through wall's gypsum face: 57 of 69 catlin
tee branches were 1/2" short (one 5/8" at a Type X wall), with plates short and the end stud
floating off the tee backing. The stud module never moved — layout phases off nodes, not faces.
Now the branch's core runs to the through wall's framing and a late resolve stage
(`resolve/tee_interrupt.py`) cuts the through wall's room-face layers — gypsum, furring, liner,
paint — over the branch's stud band, stopping at the first weather/sheathing layer, so a
vapour retarder, WRB or sheathing stays continuous behind the branch. Every tee now measures
0.000". 55 walls' members change (plates +1/2" a tee end, end studs move, +3 studs); 0 FAIL delta.

Finish layers now bill off their polygons rather than node-to-node axis runs
(`takeoff/envelope.py`): a branch board stops at the through wall, the through board loses the
branch's band, and L-corner boards are polygon-true. Gypsum -730 sf (12,328 -> 11,597; about
-327 from the tee cuts, -350 from branch ends, -65 from L corners), paint -663 sf, PVC liner -31,
sauna shiplap -11.

## System 1 moves to the attic; SF-S-HP1 retired (2026-11-11, owner)

The FLEXX Ultra's front panel needs 24" of clear space (submittal p.6). In `SF-S-HP1` over
`RM-S-NCLOSET` it faced east with 13 3/8" to the cavity wall, and the underside hatch gave no
access perpendicular to the panel (`mep.air_handler_coordination` FAIL). The owner accepted
either the linen closet or the attic and asked for the cleanest design. The attic won on
every count: open service space, no closet lost, the shortest return runs, and the fresh-air
feed no longer drops through a ceiling.

`EQ-S-HP1-AH` is on `RM-A-EAST-UNFIN`'s deck at rotation 0: discharge west, return east, front
south onto open deck. The 24" zone was checked clear by hand, with 70 1/2-91 1/2" of headroom.
Supply: an 11 5/8 x 16 3/4 neck to `EQ-A-HP1-SUP-BOX` (shop box, 22 1/2 x 14 x 21; its solid
floor meets the IOM's solid-bottom rule), then a 12x12 drop through `FO-A-HP1-SUP` as a top
take-off into the 18x8 trunk in `SF-S-DUCT`, which was extended north to `W-S-CLN-S`. Return: `EQ-S-ERV-MIX` (27 1/2 x 39 x 21) sits 4" off the east end with a 20x16
neck. The return opening is unpublished, so 20x16 is inferred and flagged. The hall,
suite and BED3 returns and the ERV feed all end in it. The hall grille is a ceiling grille in
`SF-S-DUCT` (`AO-S-DUCT-RET`); BED3's is a ceiling grille rising 12x6 onto the deck. The heat kit
sits inside the cabinet with its power port only. Retired: `SF-S-HP1`, `FURN-S-NCLOSET-AP`, the
-SIDE grille type, the BW4 take-off and `FO-A-ERV-MIX`. `RM-S-NCLOSET` and the north hall get
their full ceiling back.

Engine: the interlock walk from an un-interlocked AH now crosses passive boxes the ERV side
did not reach, so System 1's rooms still go UNKNOWN through the supply box. `needs_hangers` lets
a run with no level leg >= 12" be carried by its fittings. A rectangular saddle row holds
deck-bearing runs, and the "supply box" token infers `MIXING_BOX`. ERV supply column 0.432 ->
0.430 in., 204.5 cfm against 203.0 (`notes/erv_static_budget.md` §10.19). `haus check`: 0
FAIL. The coordination FAIL is now an honest UNKNOWN, and five rectangular shop elbows read
UNKNOWN like the rest of the house's.

Open (`plans/TODO.md`): the secondary pan (lifts the cabinet about 2"), the condensate route,
the lineset to `EQ-M-HP1-OD`, attic service provisions (passageway, a light switched at the
entry, a receptacle), and measuring the delivered return aperture.

## Heat-pump condensate to the utility sink; the attic AH on a platform (2026-11-11, owner)

The two north units had no condensate line. Both now run to `FX-B-UTIL-SINK` in the furnace
room (`plan/mep_condensate.py`), the receptor the ERV and water-heater lines already use. The
laundry sink was the nearer one, but its rim sits level with `EQ-M-HP3-STAIR`'s drain, and
one receptor in the room where exposed pipe is accepted is simpler than a spout over the
laundry sink.

- **`PR-M-COND-HP3`** drops from the head's west end into `W-M-STRW`'s cavity. It runs south
  in the cavity past `RM-B-ESS`'s rated corner, enters the furnace ceiling between the two
  conduits, and follows the room's only free lane, x=8'-2". It passes under
  `DU-B-ERV-R-BATH` and `PR-B-HW-SBATH` at about 6'-10" AFF.
- **`PR-A-COND-HP1`** runs from the AH's front port, east past the service zone and south on
  the deck. It then goes west in FS-ATTIC's free y 208-224 bay, over the x=18' bearing (the
  engine derives the block). From there it drops down `W-S-DC2` beside `PR-A-STUBATH-DRAIN`,
  then down `W-M-CLN`, and comes out past the laundry sink's drop and `PR-B-CW-WASH`.
- **Both lines** fall at least 1/4"/ft and end 13" over the sink bowl. `haus check` stays at 0
  FAIL.

The AH's primary port is 1" up the case. With the cabinet flat on the deck there was no room
for Gree's trap or for any fall, so the cabinet stands on `SL-A-HP1-PLATFORM`: 3/4" plywood
on 2x4s on edge, 4 1/4". Its necks rose with it, and both shop boxes grew 21 -> 23" so the
taller necks still land inside them.

The emergency pan stays (IMC 307.2.3). The attic is conditioned, but an overflow still wets the
second-storey ceiling, and Gree's IOM requires the pan over a finished ceiling. The owner
asked for a pan plus a leak sensor. A sensor that only alerts does not meet 307.2.3, so the
pan gets a float switch in the cooling call (item 3) and no second drain line.

`EQ-B-HP2-GYM` stays undrawn (owner). Its drain (~79" AFF; ~80 1/2" with the most ceiling
clearance Gree allows) is below `D-B-SUNKEN`'s 83" head, 4" west of the head. So no gravity
lane reaches the sauna floor drain, and `PR-B-COND`'s overhead head still marks the old
station. A gravity route through the gym-sauna partition was tried and crossed both doors.
Re-siting the head onto `W-B-CS3` or adding a mini pump are the options left
(plans/TODO.md).

## ERV runs share legs; the static budget walks each path (2026-11-11, owner)

The owner asked for the small ERV moves in `plans/TODO.md`: shorter duct, less cost, and a few
cfm of static back. The research found the governing supply path (PLAY, 0.430") paying for
trunks its air never crosses. The check summed every trunk on a side into every path, so the
supply riser (25.9 Pa) and `DU-S-ERV-HP-FEED` (15.5 Pa) rode on a basement radial. It also
found extract only 2.2 Pa behind. Cutting supply alone would buy ~0.4 cfm before extract
governed.

- **Engine first.** `mep.erv_static_budget` now charges a path only the trunks on its route
  from the machine (`checks/mep/erv_routes.py`). HP-FEED into `EQ-S-ERV-MIX` is graded as its
  own path. A same-size tee is a branch when its first vertex lies on the parent: the old
  rule hopped only a smaller run, so `DU-M-ERV-R-RET3`'s terminal had never been graded, and
  every sharing move below would have hidden the same way. A terminal reads its loss at the
  register's own flow, not the shared leg's.
- **Flows.** PLAY 30 -> 20 and STUDY 15 -> 10, with the 15 to HP-FEED (100 -> 115; System 1
  reaches every second-floor room). A shared leg carries its branch's flow over its whole
  length, as LAUNDRY already did.
- **Moves.** Sauna supply tees off GYM to a north hatch over the upper bench. The owner
  accepts this against Harvia's "inlet near heater". The bench hood tees off SAUNA-EXH from
  the side, so sauna condensate cannot drain into it. LIVING tees off BED and frees the
  42 1/4" lane. BED1 tees off BED2 to a grille at (28'-1", 16'-8"). PLANT is a 3 1/4x8 stack
  up W-S-PS1 to a NW high sidewall. Together that is ~124 ft less duct and three plenum
  collars not cut.
- **Result.** Extract via SUITEBATH governs at 0.4216" -> **204.9 cfm** against 203.0
  (+1.9, was +1.5). Supply fell to 0.340" (LIVING), and PLAY to 0.232". Note §10.20 has the
  hand work.
- **Not closed.**
  - The bench branch's balancing damper: no in-line damper part exists, so it is a comment.
  - PLANT's grille is at 8'-3" to centre, not 8'-6". A higher stack end reads as a bore
    through PS1's top plates.
  - The basement plenums' pass-through loss on riser paths is uncounted (note §9). Charged,
    it would put delivery near 201.8 cfm; that question is the owner's.

## The ERV budget pays the box it passes through; the extract riser only to its tap (2026-11-12, owner)

A review of the shared-runs change left four items. The owner chose to count the basement
plenum pass-through and look for a fix.

- **Pass-through counted.** Riser air enters and leaves `EQ-B-ERV-MAN-SUP`/`-EXH` through
  collars on different faces, so it takes the box's full expansion. There is no
  straight-through term. Every path now pays each plenum its walk passes through
  (`checks/mep/erv_routes.py`). Charged alone it read 0.483", 201.9 cfm, under 203.0.
- **Riser segmented.** SUITEBATH's air joins `DU-ERV-RISER-EXH` at the `DU-M-ERV-EXH-FEED`
  tap and never travels the 15 ft above it. A path now pays a tapped trunk only to its tap.
  An attic path pays the stretch above at the trunk's flow less the tap's
  (`checks/mep/erv_segments.py`). This closes §9's 2026-09 IOU in the engine, not just in
  the note.
- **Result:** extract via SUITEBATH, **0.433" -> 204.4 cfm** (+1.4); supply 0.401". Note
  §10.21 has the hand work. Junction losses and extract's riser-collar term (~1 cfm) are
  still ungraded, so the commissioning reading settles the margin.
- **Bench damper:** a 4" manual volume damper in the hood's collar, billed as
  `REG-T-ERV-BENCH-HOOD`'s part. The hood's K goes 6 -> 6.3.
- **PLANT reducer:** the engine now draws a reducer at a turned joint as the small run's
  stub, in that run's frame (`resolve/duct_part_solids.py`). The trunk-end reducer no
  longer reaches back across the y=9'-4" truss (1.9 L -> 0).
- **Not changed:** PS1's notched bottom plate and cut furring. R602.6.1 governs top plates
  only and PS1 is non-bearing. The fabricated rectangular elbows stay `fitting_pattern`
  UNKNOWN (owner): their throat radius comes from a shop drawing.


## ERV and System 1 duct cleanup (2026-11-12, owner)

The plan in `plans/01-decisions.md` #124–#129 fixed the engine gaps first, then the house
lane by lane. Catlin stays at 0 FAIL; delivered ventilation stays 200.0 cfm against 188.0.

- **Elbows (#124).** The Linx stamped E90/E45 is bought at 1.0 D (was a 1.5 D stand-in) and
  shop rectangular elbows are specified at r/W 1.0, Co 0.25 (the same reading as the budget's
  59" bend). `mep.fitting_pattern` UNKNOWNs 21 → 4: `DU-S-ERV-HP-FEED` (no lane gives its
  3.4" straight 6") and three non-duct runs. The other ERV short straights were lengthened by
  moving vertices, not by buying shop parts: the neck/trunk junction 2.5" west, the EXH-FEED
  tee 0.4", PLAY's flat 7/8" lower, BED's ramp 1.4" east, BATH2's pair 2.7" west, an E45 pair
  on the EXH riser's attic jog, and one skewed leg at the SUP riser's foot (5 fittings, not 7;
  it clears ED-B-BACKUP-ENCL's dedicated space by 0.17"). Static note §10.26.
- **Attic boots.** The three attic floor boots stood 5–15" above their trunks, which the new
  `mep.register_reach` (#126) caught. Each now has a drawn 6" rise (`DU-S-HP-STUDY-BOOT`,
  `-EAST-BOOT`, `-WEST-BOOT`), a stock spin-collar take-off into the stock 12x6x6 end boot.
  WEST leaves `DU-S-HP-SUITE`'s side (that duct is under a joist); SUITE ends at x=16'-6".
  `DU-S-HP-SUP`'s north cap is earned by `DU-S-HP-SUP-DROP`'s take-off (#129).
- **AH pan (#127).** `EQ-S-HP1-AH` declares its emergency pan and a UL 508 float switch that
  stops `EQ-M-HP1-OD` (IMC 307.2.3 item 3); the permit item gates. The pan's +1" stays
  undrawn: both connections are canvas into shop boxes and nothing needs to move. The attic
  storage lights went 3-way with a switch at D-A-STUDY's latch side; `ED-A-EAST-LT3` lights the
  unit and `ED-A-HP1-RC1` is its receptacle.
- **Hall return.** `REG-S-HP-RET` is 490 cfm (750 − ERV 100 − suite 80 − BED3 80; the 570 was
  stale). Its filter box is its 15 1/8" neck up to `DU-S-HP-RET`, not a drawn drop: a 28x12
  run does not fit the 14 1/4" bay. A stock 12x24x1 MERV 13 runs 245 fpm, but System 1 books no
  static budget, so the custom 12x28 stays (`notes/air_distribution_products.md` §5).
- **ERV supply manifold.** `EQ-M-ERV-MAN-SUP` is fed from below: `DU-M-ERV-SUP-FEED` tees off
  `DU-ERV-RISER-SUP`'s basement corner (its lane 3" west, `EQ-B-ERV-MAN-SUP` 38") and rises
  through `FO-M-ERV-SUP-FEED` into an 11 1/2"-deep MAN-SUP. `CD-B-GARAGE`'s north leg moved to
  x=4'-6 1/2" to open the lane; the closet itself has no 6" lane (§10.25). Supply via LIVING
  0.540" → 0.430".
- **Bench damper (#128).** `DU-B-ERV-R-BENCH`'s 4" balancing damper is the run's in-line part,
  drawn and billed; the hood's K is 6 again (§10.24).
- **Plant room.** `REG-S-HP-PLANT` is a 12x6 high sidewall in W-S-C1's cripple bay above
  D-S-PLANT, fed by `DU-S-HP-PLANT` (6" take-off off the riser), its RH damper behind the
  grille. The ceiling boot, service hatch, ZD damper and dampered-ceiling assembly are
  retired; `DU-S-HP-SOUTH` is a 100 cfm stub and no longer crosses the x=18' bearing line.
- **Gym condensate.** `EQ-B-HP2-GYM`'s drain (~79") is below D-B-SUNKEN's 83" head and the
  only lower pipe is unreachable under the 6'-8" line, so a mini pump in the lineset cover
  lifts it: `PR-B-COND-HP2-GYM` rises to 95" and falls 0.26"/ft onto `PR-B-COND` at 91.7".
- **Kinds (#125).** `EQ-A-HP1-SUP-BOX` is a `PLENUM`; `EQ-S-ERV-MIX` keeps `MIXING_BOX` (it
  has a backdraft damper). `DU-S-HP-SUITE-RET`'s blocking slot is 7" clear, not 1".

## Radon fan: a powered box, a graded space, fixings in wood (2026-11-12, owner)

MN 1303.2402 subp. 6 wants a circuit ending in a box at the fan; subp. 5.D wants a 24" x 3 ft
clear space on the pipe. `code.MN_1303_2402_radon` passed subp. 6 on any nearby box (the
unfed `ED-A-NEMA-JB` and the PV backfeed box), and 5.D was not graded.

- **The fan goes outside.** The attic is inside the hot-roof envelope, so the fan location
  is `VR-M-STACK`'s exterior leg on the north gable (`W-A-N2`).
- **Power.** `ED-A-NEMA-JB` (a blank box) became `ED-A-RADON-RC`: a 15 A WR GFCI receptacle
  (GFWT1-W, new type `ED-T-LEV-GFCI-WR-15`) under an in-use cover on `CKT-RC-ATTIC` (15 A AFCI,
  slot 47). A radon fan comes with a cord, so the outlet is its GFCI (NEC 210.8(F)) and its
  disconnect. It is fed by NM from the pocket's receptacle run through a sealed nipple behind
  it, and `VentRun.fan_power_ref` names it. Subp. 6 now wants a named outlet on a panel load
  branch, and GFCI protection when it is outdoors.
- **Space.** At 6.2" c-c the vent leg stood inside the fan's circle. The plan was to move the
  radon west, but the rake drops it: its own exhaust would have been 20" over WIN-A-N1's head,
  3.6' away (at 9'-1.3" it was already 23.99"). So the exit pair swaps and spreads
  (`exit_bundle_spacing` −14"): radon on 9'-7 1/2" (top 27'-3", 2'-3" over the head), vent on
  8'-5 1/2". Fan space 23'-10"..26'-10". Separation is now measured at the radon pipe's top.
  `PR-A-STUBATH-VENT` turns 14" west under the exit to reach the vent; `CD-A-PV-EAST` runs
  between the rises at 9'-0 1/2".
- **Girts.** On W-A-N2 the courses are 20', 22', 24' and the rake nailer. The old straps
  (24'-4"/24'-10"/25'-4") and boxes were in panel alone, so the "into the girt behind" notes
  were false. Now each pipe has a strap on the 24' course and one on the rake nailer.
  `ED-A-RADON-RC`, `ED-A-PV-SPD` and `ED-A-PV-JB` sit 2" apart on the 22' course, below the
  elbow and out of the fan space. Each screws to a 3/4" PVC block, and the block screws into
  the course with one row of two, so no enclosure's hole pattern has to fit 3 1/2".
- **Standoff and the fan.** The radon pipe's surface stands 4 1/4" off the siding, on 4" PVC
  blocks with ~6" 316 screws; the generic strap record states no depth, so the house orders
  it. A fan would sit just above the elbow, its bracket on the 24' course in place of the
  strap, below the ~26'-1" wall top. It is a tall-ladder or lift job at ~24', which is
  accepted for a fan that may never be fitted.

**Amendment, 2026-11-15: the four straps made buildable.** Checked against the model, the
2026-11-12 straps could not be built:

- **The top straps hit the rake trim.** Centred on the rake nailer, a level two-hole strap's
  west screw and its block passed through the 52126XX trim leg; its hem (254.70" + x/2) was
  0.95" over each strap centre. Now each sits on a **raked-top block**: 5" wide, top cut 6:12
  and held 1/4" under the hem, two through-screws on a line parallel to the rake 1" over the
  nailer bottom. Straps move down 2" (302.5" / 309.5").
- **The lower straps sat on the elbow hub.** 289.75" was 3.75" over the elbow centre; a 3"
  quarter bend's hub reaches ~4". The exit drops 23'-10" -> **23'-8"**, so the hub top is
  ~288" and the strap band clears it by ~1.4" (centre-to-hub to confirm on the fitting
  delivered). Fan space is now 23'-8"..26'-8".
- **Spec.** W-A-N2 is BBD75 board-and-batten, not PBR: blocks go on a panel flat and are
  **5"** (laminated cellular PVC) to hold the 4 1/4" off the batten crowns, through-fixed
  with **6" 316** screws, not T09150HWAM. Strap markers moved to the pipe centre (y 444.7").
  The library strap record no longer names fixings; the house sizes them.
- **Paint.** Both exterior PVC legs take exterior water-based latex (IAPMO IS 9 / Charlotte
  Pipe UV guidance), never oil-based.

## Foundation coating: darkest stock colour (2026-11-12, owner)

Use Styro Industries Tuff II **Concrete Grey**, the darker of Styro's two stock colours
(Concrete Grey and White). This replaces the custom black match to Metal Sales 106 and
resolves the foundation-colour TODO and custom dark-tint confirmation. Keep Sticky Mesh HD,
two 1/16" coats, and the existing band extent. The coating no longer follows `METAL`.
The legacy `foundation-coating-acrylic-tinted` tag stays as the assembly/price/task join key;
its name and source now specify stock Concrete Grey. Display grey uses the library's
`#8e8f8c` approximation; a physical sample governs. Pricing retains the conservative range
pending a stock-colour quote, with no specified tint surcharge or third coat.

Basis: [Styro Industries colour sheet](https://images.thdstatic.com/catalog/pdfImages/9e/9ecc5d27-5094-4503-b1f4-d88cefa6b450.pdf),
read 2026-11-12; other swatches are labelled special order.

## Plant room sealed: watered, not ventilated (2026-11-12, owner)

**Why sealed.** The room was held at 75 F / 70% by working against itself: 75 cfm of System 1
supply behind an RH damper, a 5 cfm ERV extract, and a humidifier that the old note called
"required regardless". It also ran ~70 cfm positive through a 1/2" undercut (19 Pa). Its real
moisture source is the watering: ~0.2 lb/h evapotranspired from a 0.7 gal/day cap. Holding 70%
against Study 2 then affords only 5-7 cfm in winter (`notes/plant_room_moisture_budget.md` §2).
Every supply cfm past that dries the room, and the humidifier was there to put back what the
ventilation took out. So: no ERV, no System 1, no humidifier. A hand-set high/low transfer pair
to Study 2 is the humidity control, a room T/RH sensor tells the owner when to move it, the
door is a sealed steel prehung, and the boxes are air-sealed. R303.1 holds on Exception 1 as the
2018 IRC actually reads: the engine had been asking for a supply register in the room, which
the code text does not.

**Why no mini-split.** ~400 W of design loss (§5) does not justify a head and line set, and a
head's coil would wring out the water the room is trying to keep. A 1500 W fan heater on its own
circuit covers it 3.7x.

**Why no radiant floor.** The floor is the spill pan: a sheet vinyl with a raised dam and no
drain. A heated mat under it adds a failure mode to the one surface that must stay simple, for
heat a $50 heater supplies.

The 75 cfm went to Study 2's second grille on SF-S-DUCT's south face, a glass wash whose jet runs
past `D-S-PLANT`. Held open on its closer, the door is the summer fallback when the shades
(closed only above 63 F outdoors) are not enough (§6, §7).

## Orientation-tuned south glass: closed, nothing taken (2026-11-13, owner)

The owner scoped it to the main-floor and second-floor south glass, with one rule: if no
NFRC-listed high-gain row exists in the chosen lines, keep the glass. A read of the CPD
(every DRU-K-24, DRU-K-23 and AND-N-1 row) found that the selected Drutex rows are already
the highest-SHGC glass in their lines (TT 0.33; fixed 0.39, max 0.42 at U 0.20; the plant
room's U-0.14 is held at 0.39). Andersen's only qualifying row is the HeatLock double with
the 180 (PassiveSun) coating, U 0.25 / SHGC 0.48. On the summer-shaded BED-S pair it needs a
53% heating-season sunlit fraction to break even, and the pair gets less than that. No
geometry, type, price or energy figure moved. Record:
`notes/window_and_door_procurement.md` §2.2.

## Andersen retired: the nine escape windows go Max Light (2026-11-13, owner)

Goal: as few window brands as possible, Polish wherever practical. WT-2748/-T, WT-2754 and
WT-3048 (tags kept, no uid moved) are now Aliplast Max Light tilt-turns, NFRC STO-M-20
(Słowińscy), 0.20/0.40/0.58 against Andersen's 0.20/0.40/0.51. Brands: Drutex 29 + Max Light
12, both Polish. That leaves 23 tilt-turns and no casements, and the Juliets open inward. The swap also clears
three Andersen holds: the triple sold in the Northeast only, the face split was unpublished,
and the frame was vinyl.

- **R310 rests on an estimate.** No clear opening is published. Turn sash: unit less two
  35 mm frames and the 84 mm sash at 90° on the hinge side (154 mm); height less 70 mm.
  26.21" units net 20.15" × 44.05" (6.16 sf), 0.15" over 20". R310 passes in every graded
  sleeping room. Słowińscy's written figure, the hinge angle, DP 20, the fin, the 16 CFR 1201
  mark, RAL match and an exterior tool-free screen (R310.4) are a hold
  (`notes/egress_window_review.md`).
- **Short at 27½"?** HALL-N and the Juliets can go to 30" (nonbearing; Juliets recheck the
  rake). BED1/2 and SUITE1/2 cannot, and Andersen 400 is the revert there.
- **Rejected:** Max Light for all 41 units (fixed best U 0.17, the plant room needs 0.14);
  Drutex DRU-K-25 casement for egress (~17" clear).
- Energy unchanged (30,212 / 16,296 Btu/h). The four price rows sit on the size-matched
  operable band, with no quote implied. `ANDERSEN_400_CASEMENT`, `andersen-400-exterior` and the
  palette's `ANDERSEN` are deleted.


## Exterior door approaches rest at both ends (2026-11-13)

Owner: nothing cantilevers. D-S-BALCONY's seven 2x6 outriggers would have run 24" back
into FS-S-EAST across its edge TJI and the next joist line (the joists run parallel to the
wall), so they could not be built. Endura's extenders for the ZAI 4-9/16" sill stop at XWN
(+2"), 2 1/2" short of the girt sill course; the only part that reaches is the resizable XXXXW,
published for the 5-5/8" ZAI5625FN, so the study takes that sill on its 4-9/16" jamb (owner).
The main doors keep their schematic sills, with strips to the girt course and plates resting
on a slip pad over the landing's member. A door's buck sill and girt sill course were 3/8"
above its rough sill, which would have dammed the pan; they now sit flush. Rejected: carrying
the study approach off the court balcony on new framing (that framing itself cantilevers off
the balcony beams).

D-B-SUNKEN's tread slot drains down W-SG-BRKBM's isolation joint onto FB-SG-BRKBM's stone
(owner; the doorway is under the porch roof, so this is a weep). The water sheet now stops at
the tread's face instead of turning onto the beam, where it made a trough with no outlet.

Left open: the girt course's block screws carry these approaches in shear with no published
value (ESR-1078 Table 4 needs 5" of penetration). This is an engineered connection, and a
first NDS pass is short of the notes' 300 lb point load.

## RL-BW-ENTRY and RL-A-FLIGHT-SKIRT lose their posts (2026-11-15, owner)

- RL-BW-ENTRY was a 36" baluster guard on ST-BW-ENTRY's north edge. The flight needs no
  guard: it has walls 3" off both sides and the top tier is 26.4" over the walk, under
  R312.1.1's 30" (`code.R312_1_1_stair_open_side` already passed it). Its 2x2 posts stood
  centred on the tier edge, so a real base would have hung half off the concrete. Five risers
  still need R311.7.8's rail. It is now a postless wall rail on W-G-S, the same EZ Handrail kit
  as RL-G-SERVICE (`RAILING-EXT-ALUM-HANDRAIL`; the listing covers outdoor use). The centre is
  2 1/2" off the corrugated face (1.55" clear). The foot return lands on `BK-G-S-RAIL-FOOT`, the
  bracket on the x=12' stud, and the head return on `BK-G-S-RAIL-HEAD` at 10'-0 1/4". That is
  past the leaf's swing (x >= 116.5"), and the end plate clears D-G-SERVICE's exterior casing
  (to 9'-10 9/16"). On the east king at 9'-9 1/4" the plate cut into the casing. Widest span
  45.8" against the type's 54".
- RL-A-FLIGHT-SKIRT was a 2x2-post "guard" for a 20 3/8" raked filler. It is a painted 3/4"
  poplar board (`RAILING-INT-SKIRT-PANEL`, `mount="panel"`, `rail_count=0`), screwed to
  stringer-0 and the guard's newel. It names no `start_post_ref`: that field means the other
  guard's post stands on this end's station, and the newel's fascia post is outboard of the
  stringer face, so the ref only drew a false shared-post warning.
- Engine: `mount="panel"` draws no posts or brackets, and no rail when `rail_count=0`. Its infill
  runs end to end and full height. The takeoff bills a panel once per bay, not once per rake band.

## HP1 attic plenum opening review (2026-11-15)

The supply and return boxes now render sheet-metal shells cut by their declared ports,
replacing generic ERV massing. The supply bottom port moved 2 1/4 inches west onto the
actual 12x12 drop. The return box has six openings, including the horizontal ERV feed
through its south face (previous notes incorrectly said floor). It grew south one inch,
39 -> 40 inches deep, to leave 1 3/16 inches of connection land beside the provisional
20x16 cabinet neck, previously only 3/16 inch. North face and duct stations stay fixed.
`mep.plenum_openings` verifies all eight duct crossings, sections and services; matches
stay UNKNOWN pending shop dimensions. Viewer, GLB and IFC share the cut sheets.

Visual inspection of the manufacturer's merged dimension table withdraws the alleged
FXU24 cabinet conflict: the manual and submittal agree. This review also withdraws the
claim that the existing platform verifies trap clearance. The pan, rails, float and
primary trap are still absent from geometry; the ERV backdraft damper and lineset lack
verified envelopes/routes. The supply fabric connector's first-six-inches metal condition
and heat-kit duct clearances remain manufacturer holds. Full findings and opening table:
`notes/flexx_ultra_geometry.md`. This is an improved coordination model, not an installation
release.

## Workshop bench extract: a stock valve plus a benchtop extractor (2026-11-15, owner)

`REG-T-ERV-BENCH-HOOD` was a fabricated 30x12 canopy with no product, and it captured almost
nothing: 6 cfm over a 2.5 sf face is ~2.4 fpm, and it hung 24" above the work. Ducted capture
off the ERV was researched and rejected. The B210E75RT already runs near its top (~199 of 210
cfm), so a boost control adds nothing. Bench arms want 30-65+ cfm at several hundred Pa (Nederman
FX2 50, Plymovent MiniMan-75). Concentrated flux fume through an enthalpy core can partly cross
to supply (Drexel 2026, formaldehyde). A separate inline fan and arm with its own wall cap was
the one ducted option that works; the owner chose the simpler one.

- `REG-B-RET1` is the stock `REG-T-ERV-VALVE-EXH`, face down at 46" AFF (12" over the bench
  tops), at (11", 7'-9"), 3" off W-B-W2's concrete. It is 9" south of the bench seam because
  `ED-B-WORKSHOP-DATA1` and `CD-B-DATA-SHOP` come down at y=8'-6".
- `DU-B-ERV-R-BENCH` side-taps SAUNA-EXH at y=7'-9" and runs 8" west. The resolver derives the
  exposed drop to the collar. The 4" damper sits on the drop at ~62". Still 6 cfm; budget unchanged.
- `APPL-B-WORKSHOP-FUME` is a Hakko FA-400 (`plan/workshop_fume*.py`). It is a recirculating
  carbon unit, effective within ~6-8" of its nozzle, cord to `ED-B-WORKSHOP-RC2`.

## Study duct south end (2026-11-15, owner)

The south end of System 1's hall trunk read clunky in 3D, and that came from the model, not the
viewer. An 18x8 to 10x6 reducer ran south, then a vertical 10x6 leg rose into FS-ATTIC's y 32-48
bay, then a separate 10x6 stub ran 12" west to a cap, with a 6" rise off it. The turn between the
two runs was never drawn (no elbow exists for a turn *between* runs). The reducer was concentric,
so it hung 1" below the flat trunk. No boot was drawn under any necked grille. The two east-face
collars stood 6 1/4" apart, and the south one hung past the end of its leg.

- `DU-S-HP-SOUTH` (uid `27B8FKNDPB`, retagged from `-SOUTH-RISE`) is one straight 10x6 in
  SF-S-DUCT, x=18'-10 1/2", 99 1/8" storey, y=8'-4" south to 2'-11 1/2", ending in a cap. An 18"
  flat-bottomed offset transition (centre 7 1/2" west) fills y=8'-4"..9'-10" from the trunk's cap.
  The old attic stub (`NYRX7TBEGH`), its take-off, the vertical leg and the shop 10x6 elbows are
  gone.
- Three collars, each on a straight face. `DU-S-HP-STUDY2` (east) is at y=4'-10 5/8", the
  ladder bay between the 50 5/8" and 66 5/8" studs. `REG-S-HP-STUDY2` moved there, one bay north.
  `DU-S-HP-STUDY2-S` (east) is at y=3'-3 1/2" and turns onto the end face on its 6"-to-8x6 boot.
  `DU-S-HP-STUDY-BOOT` (top) rises straight to `REG-A-HP-STUDY` at (18'-10", 3'-4"). That
  register and the desk do not move.
- Why it stays in the soffit instead of rising at the trunk's cap: FS-ATTIC's I-joists run in
  x, so a north-south run above them crosses ~5 joists 15" off the x=18' bearing. That is inside
  every published no-hole zone, and 250 cfm needs ~8" round, more than any hole the chart allows
  there (the 2026-11-12 argument, unchanged).
- The trunk's north cap moved 1/2" to y=29'-2 1/2": the new collar check found
  `DU-S-HP-SUP-DROP`'s 12x12 collar flange 1/2" past the old cap.
- Engine: an offset reducer is a joint (`mep_soffit.eccentric_end_joint`, end faces overlapping,
  a gap up to the larger section that the reducer fills), and each reducer ring is centred on its
  own run. A `separate_boot` neck draws its boot between the run and the neck's back (straight,
  or turned where the run arrives across the neck). The OBD and floor-damper necks carry it. A run
  stopped past its last branch takes a `cap` part (`DuctPartRow(kind="cap")`). The new
  `mep.takeoff_collar_fit` fails a collar past a run end, into a turn, or over a sibling. A
  corner tee (a branch carrying straight on at a vertex, as at `DU-M-ERV-SUP-FEED`) is one
  fitting and is exempt.

## Suite branch ends at its grille; the loft gets its own run (2026-11-16, owner)

In the viewer `DU-S-HP-SUITE` (10x8) ran straight through `REG-S-HP-SUITE`, the high sidewall
grille on W-S-C2B's suite face, and on 14" into the suite to the loft take-off. No crew builds
a duct through its own grille. Owner: the wall grille ENDS its duct, and the loft is fed
separately.

- `DU-S-HP-SUITE` (uid `CSDH03AAAA`) is a 6" round, the bedroom side-collar idiom: a 6" spin-in
  on the trunk's west face at 100 1/8" storey, west at y=14'-8 7/8" to 1/8" proud of the suite
  face, on the stock 6x12x6 end boot (GV0671) behind the grille. 100 cfm, 509 fpm. Through
  W-S-C2B it sits in the clear bay between the head cripples (y 169 5/8"-184 1/8": 4 1/4" each
  side of the duct, 1 1/4" each side of the 12" register box), z 97 1/8"-103 1/8" between
  header-0's top (92 1/2") and the plates (105 1/8").
- `DU-S-HP-WEST-BOOT` (uid `PV9K8DR0T3`) leaves the trunk's crown at (19'-6", 14'-0"), rises
  13" through the soffit's open top into FS-ATTIC's y 160-176 bay, turns west on a stamped 90 and
  runs level at 115" storey over W-S-C2B's plates (underside 3 7/8" above them), through the 2x6
  pass-through box the x=216 bearing block becomes (1/2" under its top rail, 2 3/8" over its
  bottom rail, 1/2" to each cheek), into the end boot's east end at x=17'-6". 75 cfm, 382 fpm.
  Imperial publishes no boot height (retailers list 6"); the drawn boot is 6 7/8" deep below the
  damper, the most the top rail allows.
- `REG-A-HP-WEST` turns to rotation 0. An end boot is fed on its end; at 90 the run met its long
  side and the 12" box left 7/8" to each joist flange. At 0 its 6" width leaves 3 7/8". The cost
  is the 13 3/8" face 2" off W-A-C2's gypsum (was 5"); sliding the register west 3" would buy it
  back if the base trim reads crowded.
- `RM-S-SUITE` drops `exposed_services`: nothing hangs in it now. The DuctStandard rows
  `takeoff 18x8->10x8`, `takeoff 10x8->6in` and `boot 10x8->12x6` went with the 10x8.

## Boots match how their run arrives; two wall extracts become stack heads (2026-11-16)

Decision #136's boots are now matched on (duct, neck, entry), the entry derived from the joint
(straight / end / side / trunk). Every DuctStandard boot row names the entry its product
physically takes; shop boxes stay wildcards (made to suit).
- **Straight register box.** The four 12x6 sidewalls (`REG-S-HP-BED1/2/3`, `-SUITE`) and the
  two attic floor rises (`REG-A-HP-EAST`, `-STUDY`) arrive along the neck normal, but sat on the
  GV0671 end boot, which takes its run on the short end. They take a **Master Flow RB12X6X6**
  universal register box (straight, 30 ga, Home Depot 100114412; Zoro $15.95). GV0671 stays on
  `REG-A-HP-WEST` only. The 8x6 study boxes stay shop-made: no 8x6x6 box is stocked.
- **Floor extract end boots.** The Snappy P13-204 is a 90 with its collar on the long side.
  `REG-A-RET1` and `REG-S-RET-BED1/2` are fed along the long side's axis, so they take a
  **Snappy P17C-204** center end boot (2-1/4x10x4). `REG-S-EXH4` keeps the P13-204.
- **Stack heads, after TH-ERV-SUITEBATH-BOOT-01.** A wall valve's integral collar cannot take a
  riser arriving across it, and a 4" elbow cannot turn in the cavity.
  - `REG-M-RET-STUDY` takes the suite-bath box turned over (`REG-T-ERV-STACK-TOP-WALL`,
    TH-ERV-STACK-TOP-BOOT-01, 4x8x5 1/4"). `DU-M-ERV-R-LAUNDRY`'s riser already sits on the
    inlet axis and now stops 7 9/16" higher, on the box top (-100 7/16" second-relative).
  - `REG-A-STUBATH-EXH`'s riser stands in W-A-STU-W's 2x6 leaf, 6 3/4" behind the valve plane
    and behind the 2x4 furring leaf. Its box is 9" deep across both leaves' bay and 7" tall
    (`REG-T-ERV-STUBATH-WALL`, TH-ERV-STUBATH-BOOT-01). That leaves ~5/8" under
    PR-A-STUBATH-VENT, where 8" would leave 3/16". The riser stops 1 3/32" lower, at 34 29/32".
  - Both carry the suite-bath box's K=5 allowance; balance on commissioning.


## Porch track hardware replaces the solid bars (2026-11-16)

`FURN-M-PORCH-TRACK-F/-W/-E` use Mosquito Curtains Outdoor Curtain Tracking in white,
3/4-inch square, direct-mounted to the balcony soffit. The current manufacturer's
[product page](https://www.mosquitocurtains.com/plan-screen-porch/outdoor-curtain-tracking)
lists 7-foot stock, replacing the notes' historic 8-foot anodized allowance.

The generated channel has an open carrier slot, retaining lips, internal splice keys,
recessed cross-head mounting screws and removable stops. Viewer, GLB and IFC share the
parts; no curtain/screen or carriers are drawn. Rail bases rise from 104.75 to 105 inches
so the smaller section keeps the existing 105.75-inch mounting face. Hardware detail
sizes are illustrative; the published overall section is exact. The three straight runs
remain separate: the historic corner curves have no resolved tangent layout or published
bend dimensions. See `notes/porch_enclosure.md` for that remaining connection detail.

## W-B-WELL: flush hall face, posts wrapped, one pad (2026-11-16, owner)

- **South end.** `W-B-BA-E`/`W-B-HALL-W` (6 1/2") were centred on the x=14' node line with
  the 4 1/2" partition, a 1" step each face at y=25'-6". Both now align 1" west, so the hall
  face runs flush; the step is on the bath side, hidden in `W-B-BA-N`'s tee. Bath clear width
  is down 1" (40 1/2"). The shared vent stays in the 2x6 cavity. The HPWH boots' duct ends
  moved 1" west with the face.
- **North end.** `N-B-CL-NE` moved from y=31'-0" to 32'-0 7/8", so `W-B-WELL` wraps
  `P-M-STRWELL-SS`/`-S` and the 6" slot between them. The posts were exposed white 4x4s;
  they are concealed SPF now (`POST_CONCEALED_SPF`). ST-B2M also derived its own 4x4 1/4"
  off SS; `resolve/stairs/bearing.py` now skips a corner an authored post rises through.
- **Footing.** Owner asked for as few footings as possible, and for no engineered item. A
  sonotube buys depth that a heated basement floor doesn't need. The bare slab has no
  prescriptive read for a column. One 16"x24"x8" pad cast with the slab
  (`PD-B-WELL`, `cast_with`) carries both posts: 3,172 lb, 1,189 psf against 2,000
  (`notes/stairwell_post_pad.md`). The slab and its sub-slab layers are clipped round a
  flush pad as they are round a flush footing (`resolve/slab_clip.py`).

## ERV feed: no backdraft damper, a locking balancing damper (2026-11-17, owner)

- **No backdraft damper in `DU-S-ERV-HP-FEED`.** `EQ-S-ERV-MIX` is always below room
  pressure, so the air handler pulls the feed's own way; a gravity damper would swing open and
  stop nothing. A motorized NC damper was rejected to avoid extra wiring. ERV off is rare, and
  the air handler then draws a little house air back out of the ERV's other supply grilles;
  the hall return is the easiest path for the rest. Accepted.
- **A 6" locking volume damper** (`PROD-AIR-DAMPER-6-MANUAL`) on the feed's north deck leg,
  east of the AH service zone: set 115 cfm at commissioning with the AH running, then lock.
  C 0.34 adds ~0.007" (`notes/erv_static_budget.md` §10.29); the extract still governs.
- **Collar lands.** The box's fresh and attic openings rose 3/4" (box z 4" and 14"): a 1" land
  under the 6" collar and 1" between the openings. The feed's north deck leg rides +4 3/4",
  the attic stub and `REG-A-HP-EAST-RET` 3/4" higher.

## W-S-WELL-KNEE runs the well's full length (2026-11-17, owner)

- The knee wall and `SL-S-KNEE-CAP` now run from the well head to the landing end
  (`N-S-KNEE-N` = `N-M-WELL-N`, y=31'-10 3/8"), not to nosing 5. The last 20" of `W-M-WELL`
  had topped out at the deck with a bare gypsum top, a step and a free end mid-well.
  One wall, one top line, one cap, one free end stacked through both storeys.
- Cost: ~20" more 2x4/gypsum; the cap is 71", one 72" tread. The wall end now stands ~96"
  over the landing, closing the 20" sight line between the flights there.
- **Rejected:** a second cap on `W-M-WELL`'s top (two tops, two free ends, an extra oak piece).

## Exterior door sills: an end-seated beam, a joint cover, a seated tread (2026-11-17/18, owner)

Review: the door sill and approach study; design and hand oracle:
`notes/exterior_door_sill_beam.md`.

- **The girt sill course is retired.** Its end screws sat at 3/4" pitch 1" from the end
  (ESR-1078 Table 5 asks 2 5/8"), 41 TLOK10s through blocks that broke the foam over ~61% of
  each doorway. D-M-PORCH, D-M-ENTRY and D-S-BALCONY now share one prehung package, ZAI5625FN
  + full XXXXW, whose nose bears on a KDAT 2x6 sill beam outboard of the girt band, seated at
  its ends on 4-ply stacks: 24 TLOK10s in all, rows laid out to Table 5 (exactly at its minima),
  foam continuous between the seats.
- **The 10" TimberLOK stays (owner).** The beam face at the nose makes a 7.5" clamped stack;
  the 2" thread starts at the edge TJI's face and stays inside it, 1.625" of it in backer wood
  (ESR's 1 1/4" floor), 2" penetration. The old geometric rules (cross the backer pair, thread
  past the outer backer) were written for the retired detail and are replaced by those ESR and
  house-basis rows. The edge member is a TJI 230, not an LSL rim: the joists run parallel to
  these walls.
- **Joint.** PORCH's 2 1/8" joint takes a removable gritted FRP cover fixed on the porch joist
  and sliding on a beam-face ledge below the drip (1/2" bearing at the widest, 1/16" clear at
  the narrowest, over 1/4" movement + 1/4" tolerance). BALCONY's 1" joint cannot take one (a
  cover needs ~2"), so it stays open: an owner question. ENTRY's rim moved 1/8" out so the deck
  edge stands 3/8" off the beam. The edge blocking the plan asked for past the rim's ends was
  not modelled: it would be a rim stub cantilevered past the end joist. (Superseded 2026-11-18:
  the west edge plies, below.)
- **Pan and crests (2026-11-18).** The Endura outlines had been digitized 7.3% tall (vertical
  scale fitted to the 1 3/8" tick, not the drawing's uniform scale; the 5° deck checks at it):
  ZAI5625FN 1.517" → 1.414", ZAI4565FN 1.522" → 1.419". The three framed doors' sills sit on a
  1/16" self-adhered membrane pan on the subfloor (the owner's detail) instead of SureSill's
  3/8" worst case. ENTRY's crest is 1.20" over the LVP, 1.45" with 1/4": inside R311.3.1.
- **D-B-SUNKEN** keeps its Trex tread (nicer barefoot than FRP grating, the fallback) on a 1/4"
  FRP plate over 60 psi XPS thinned by the plate: d/c 0.52, and the scallop question is moot.
- **Rejected:** the porch-supported tread (FS-SG-PORCH's last joist is at the court edge; a
  nearer bearing enters the house's foam and cladding zone); seating the beam on the girt jamb
  posts (a 3 1/2" post block cannot hold one screw to Table 5); a longer TimberLOK.
- **Review (2026-11-18).** The seat rows sit at Table 5's minima only under a 1 1/4" TJI flange,
  the thin end of TJ-4000 p.6's band; a 1 3/8" flange drops the backers 1/8" and leaves the top
  row 1 1/4" from the backer top. That is UNKNOWN until the flange is known; a 2x8 beam on 7 1/4"
  seats is the fix if it is thick. The retired blocked layout was deleted from the engine. The
  cover now clears the pan's drip leg at the narrowest joint (seat bearing 0.5425").
- **ENTRY casing (owner, 2026-11-18).** W-BW-SCREEN's south end moved 1/2" north (1" off the house
  cladding), 1/4" clear of D-M-ENTRY's west casing; both casing legs stay full width. Screen
  stations dropped 1/2" with it; the deck tie's E-W row is now 0.786 (`north_entry_piers.md` §10).
- **Receiver (owner, 2026-11-18).** The passive leaf's receiver is graded on Endura's instruction
  (a cup in a 5/8" hole at least 1 3/8" deep in the cap): from the cap top at the hole it leaves
  0.038" of sill body, inside the outline's 0.1" accuracy, a pass; no clearance rule, no hold.
- **BALCONY joint (owner, 2026-11-18).** The rear rim oversail went 1 1/2" → 2 1/8" along the whole
  edge, the north sister packed to 2 1/8" flush with it: the planks stop 3/8" off D-S-BALCONY's
  sill beam like ENTRY's, open, no cover; the rear cladding gap is 1 1/8".
- **PORCH cover fit (review, 2026-11-18).** The porch planks stop on the north joist's outer 3/4"
  across D-M-PORCH's RO, so the cover's fixed end has the inner 3/4"; TR-SG-SLOT drops 3/4" under
  the cover's ledge, which had been drawn inside it. The balcony wind rose 0.2% with the longer
  rear oversail (`balcony_moment_columns.md` §19); nothing governing moved.

## Gable-end edge lines are LSL rim boards; the sill seats re-based on them (2026-11-18, owner)

- **Rim.** Every TJI field's outermost line on a gable end (FS-M-WEST/-EAST south, FS-M-MECH/-STAIR
  north, FS-S-EAST and FS-ATTIC both) is the house's stock 1 1/4" x 11 7/8" TimberStrand LSL rim
  (`JoistSpec.edge_rims`, emitted as `edge-rim-*` rim members). The open-web trusses' edge lines
  (FS-M-NE north, FS-S-WEST south) stay trusses: the owner named I-joists (reversed the same
  day, below). Nothing needed 1 1/2" or
  1 3/4". The three edge lines that lost an A35Z sill tie bear on their parallel walls' blocking
  stations; `code.MN_1309_0404_wall_top` still passes.
- **What went.** D-S-BALCONY's squash plies (the rim is rated for vertical load: the pack is 0.310
  of TJ-8000's concentrated row, 0.431 of its plf row, now `band_header`'s governing state),
  D-B-SUNKEN's TJ-4000 p.28 filler (the plies nail to the solid rim), the SPF web backers behind
  the sill seats and their flange UNKNOWN.
- **Sill seats: no all-table joint.** ESR-1078's only LSL row (LedgerLOK LL358, note 7) is a 1 1/2"
  side member with no interlayer; the seat is 7 1/2" over 1/2" sheathing. Laminating ply by ply on
  LL358s needs a sheathing cut-out and packer per seat, five fastened interfaces, and still leaves
  the eccentric couple to NDS §12.4.1. Rejected for parts and labour; the TLOK10 NDS 12.3 calc is
  re-run on the rim (Z' 133 lb, worst share 124.33), a draft check. Table 5 is read by each
  member's SG: KDAT is SP, so the >0.50 column, and the seats grew 9 1/4" → 10" for its 3" end
  distance. The seat's rotation under the 7 1/4" eccentric reaction is UNKNOWN (an owner question).
- **One head drip at all three framed-floor doors (owner, 2026-11-18).** D-S-BALCONY drops its stock
  SureSill HeadFlash and keeps only the door trim kit's head drip, as PORCH and ENTRY have since
  abab0d087; `framed_floor_installation` sets it once. BALCONY keeps its flashing ends (the rear
  runs they close are its own).
- **The sill beam's ripped top is modelled (2026-11-18).** Its `section_ring` falls 1/32" across
  the 1 1/2" toward the outside; the bridge reads the pan's fall off that ring (it had used the
  authored rate) and grades it against the flashing spec's 1/4"/ft minimum: exactly at it.
- **Review fixes (2026-11-18).** The edge rims had been laid on the wall's datum line, centred on
  the sheathing's OUTER face (half in the foam, 1/8" under the plates); they now sit flush with the
  stud face like an end rim (`floor_ends.edge_rim_line`), never absorbed into an opening's trimmer
  pack. FO-A-RADON-STACK stops at FS-ATTIC's north rim (y 430 1/4"), which runs through. The
  band and jamb strips gain the 1 1/8" of deck outboard of the rim line, and TJ-8000 p.6's header
  row is read c-c of bearing (6'-0", 792 plf): `band_header/D-B-SUNKEN` governs at 0.434
  (`sunken_door_band_header.md` §2-§5). The seat-rotation UNKNOWN's head pull-through reads 110 lb
  (G 0.42) or 200 lb (SP 0.55), × C_M 0.70; ~260 lb per top screw is over both.

## FS-BW-FLOOR's west edge strip (2026-11-18, owner)

- **Plies, not blocking.** The joist field stops 3 3/4" short of the deck's west edge to clear
  PT-BW-CW/-CNW, so the board ends overhung the westmost joist by 3" and W-BW-SCREEN's plate south of
  PT-BW-CW stood on nothing (BM-BW-SCSILL stands 1/4" west of the deck edge and only between the
  columns). A 2-ply KDAT 2x8 is face-nailed to the joist's west face, top flush, in three pieces cut
  1/8" off the columns (`params/entry_landing_edge.py`, a `JoistReinforcement` with an `extent`);
  both rims run 3 3/4" west and end-nail into the ply ends, so the corners are framed and no rim stub
  cantilevers. The owner chose the plies for the SW corner; the middle and NW pieces are the same
  member on the same joist, which is what the original "blocked strip" intent asked for without a
  joist-to-beam mechanism to SCSILL.
- **Grade.** Uniform deck load into the joist is 41 lb on the south piece, 7 lb a nail against Z' 90
  (10d into SP, NDS 12.3 mode IV, C_M 0.70), 30 psi of torsion (`north_entry_structure.md` §2a;
  first written 19 psi, with the screen's load at the ply centroid rather than the deck edge).
  Bid: +3 8' 2x8, butyl tape +0.6 LF. Review: the landing's joists, rims and plies are `2x8:kdat`
  (they billed as SPF, outside the S10ACN allowance: +72 nails). The screen plate stubs past both
  west columns bear 0.75" of 3 1/2" with their centroid off the deck edge: open, an owner item.

## The truss fields' gable edges are LSL rims too (2026-11-18, owner)

- **"Swap them too", for consistency.** FS-M-NE's north line (y 36') and FS-S-WEST's south line
  (y 0) are the stock 1 1/4" x 11 7/8" TimberStrand rim (`edge_rims`), laid flush with the stud face
  like every other edge rim; the 3 1/2" edge trusses had been centred on the sheathing's outer face,
  half in the foam. Same 11 7/8" depth, so nothing above or below moved. FS-S-WEST's north line was
  already opening trimmer packs (FO-S-STAIR, FO-S-ERV-CHASE) and stays so.
- **What the edge truss carried.** Nothing beyond its own strip and the gable wall over it: no point
  load, no sister. FS-M-NE's two strongbacks now butt the rim's inner face (`floor_strongbacks`) and
  its N1 blocking still cuts to 430 1/4". One run crossed an edge truss's web: CD-M-DATA-PORCH leaves
  through FS-S-WEST's south edge. It now bores the rim centred (TJ-8000 p.4: round, up to 2/3 depth,
  centred vertically, 2D from the end, not under a concentrated load): the leg moved 20" west to
  cross under WIN-S-PLANT4's RO, clear of its jamb pack, and its drop starts at +9'-6 1/16".
  `mep.run_member_crossing` reads an edge rim on that rule now, not as the field's truss web.
- **Ties.** FS-M-NE's edge line lost its east-end A35Z on W-B-E2 (17 -> 16 in the bid); W-B-N1 is
  restrained by its blocking stations, unchanged. Bid: 2 fewer 18' trusses, 2 more 20' rims.
- **The screen plate stubs bear (owner, 2026-11-18, option (a)).** W-BW-SCREEN's `plate-bottom-0`
  (south of PT-BW-CW) and `plate-bottom-2` (north of PT-BW-CNW) stood 3/4" of their 3 1/2" on the
  deck edge. The two short end pieces take a third 2x8 ply (x 73 7/8"..78 3/8"), cut 1/8" off the
  column faces as before: each plate bears 2 1/4", its centre over the pack. Joist torsion 37.8 psi
  (0.29); bid S10ACN +12, no new stick (`north_entry_structure.md` §2a).

## Sill seat rotation designed out: HeadLOK, 2x8 seats, a backer (2026-11-18, owner)

- **Why.** Graded as ESR-1078 §4.1.6 asks (NDS 12.4.1, lateral and withdrawal together), the
  TLOK10 seats were 2.2 (SP pull-through) to 3.8 (G 0.42) over: the beam's reaction stands 7 1/4"
  off the rim face and the near seat takes up to 348.7 lb (ENTRY, load at the end), not the 300
  the earlier rough couple assumed, while each screw already sat at 0.94 of its lateral value.
- **Chosen (option 3).** FastenMaster HeadLOK HLGM10 (same 10", 2" thread; Table 3 pull-through
  600 / 400 lb at SG 0.55 / 0.42) on 4-ply 2x8 seats (7 1/4", 13/16" over the main-floor starter
  girt course), with a backer behind the rim so its 2.0" Table 2 thread embeds: PORCH's LVL
  plies, BALCONY a 10" rim-stock ply (TJ-8000 p.7, 3 rows of 10d), ENTRY a 1/2" LSL filler to
  FO-M-ERV-OA's trimmer pack (IRC R602.3(1) item 10, 16d at 16" each edge). Lateral Z' 145.5 lb
  (mode IV 207.9 × 0.70). Worst §12.4.1 0.965 (wide) / 0.946 (entry) at G 0.42, 0.828 / 0.783 at
  SP; lateral 0.861. 8 a door, 24 in all, unchanged; the UNKNOWN is gone. Oracle:
  `exterior_door_sill_beam.md` §3 (an independent PyNite model).
- **Rejected.** Taller seats alone (2x12 still 1.07 at SP, and the main-floor girt course stops a
  seat at 2x8); a 2x8 beam with 18-24 TLOK10s a door (fails at G 0.42); through-bolts or ThruLOK
  (ThruLOK is out of scope in treated wood, ESR-1078 §5.6; bolts need inside access that PORCH's
  plies and ENTRY's trimmer pack block, and ~14" of bolt).
- Bid: HLGM10 24 replaces TLOK10 24 (`prices.toml` estimate), 4-2x8:kdat seats for 4-2x6, +1 8'
  rim board (backers), one 1/2" LSL filler line. Review, same day: the HDG 10d allowance had read
  the two fillers as joist ends on W-B-N3's mudsill (+12); a member lying along a sill (both ends
  on it) is now the rim row's, not a joist end, which also drops FO-M-STAIR's trimmer pair on
  W-B-N2 (927 -> 915). ESR-1078 §3.2 leaves LSL/LVL outside the report, so the thread's
  withdrawal is read at ESR-1387's SG 0.50; on the rim alone the SP column is still 0.953 and the
  G 0.42 column does not move (`exterior_door_sill_beam.md` §3, "Scope").

## ENTRY's seat thread: the summed reading accepted (2026-11-18, owner)

- **Accepted.** D-M-ENTRY's HLGM10s meet ESR-1078 Table 2's 2.0" embedded thread by summing the
  rim 1 1/4" + the 1/2" LSL filler + 1/4" of FO-M-ERV-OA's LVL trimmer, the three nailed tight
  (IRC R602.3(1) item 10), and withdrawal into LSL/LVL is read at ESR-1387's SG 0.50, since
  ESR-1078 §3.2 puts EWP outside the report. Not load-bearing for the grade: on the rim alone the
  SP column is 0.933 (`exterior_door_sill_beam.md` §3).
- **Not taken.** Changing the detail: the grade does not lean on the reading.

## Garage WRB: 7/16" taped ZIP, and the canopy moves 3/16" with it (2026-11-18, owner)

- **Code basis.** Minn. R. 1309.0703 subp. 2a rewrites IRC R703.2 with no exceptions: "all
  exterior walls", continuous to the underside of the truss top chord. DLI's garage guide shows
  a WRB over the sheathing, and the 2024-IRC TAG worksheet deletes the narrowed shed exception.
  The detached-accessory exception the wall cited since 2026-08-31 was never adopted here
  (the construction design review §1).
- **Taken.** 7/16" ZIP System, every seam taped, as sheathing + WRB + air barrier (ESR-1474);
  GP ForceField 7/16" (APA PR-N136, its own tapes) as the framer's alternate; 2" ccSPF kept.
  The ZIP layer claims `{AIR, WATER}`, the cavity foam `{AIR, VAPOR, THERMAL}`; the garage
  opening transitions name `sheathing-ext` for air and water. Garage ROs take ZIP liquid
  flash: ESR-4363 lists OSB, not a WRB facer.
- **Why ZIP over housewrap.** One trade and one layer: the panel the framer hangs is the WRB, the
  corrugated is face-fastened through it with no furring, and taped seams make it the air
  barrier too. Housewrap + CDX would add a wrap crew and a second lap sequence at every opening.
- **Why 7/16".** It is the ZIP thickness sold in long lengths (4x8/9/10/12; 1/2" and 5/8" are 4x8
  only), so the 100" wall keeps one 4x9 sheet and no horizontal joint (bracing item 8 still reads).
  W-BW-SCREEN's west panel went to the same product so its corrugated stays in the garage's plane;
  its shear row is now SDPWS-2015 Table 4.3A's own 7/16" OSB row, 8d at 4": 980 plf / 2 = 490 plf,
  G_a 22 (0.388). The 15/32" figures carried before (365/530 "nominal") were half the table's.
- **The ripple.** The sheathing face holds the node line, so studs, plates, foam and drywall moved
  3/16" outward on all four walls: the sill bears 5 3/16" of 7 1/4" (72%), the bolt band reads
  3 9/16"-4 13/16". `GARAGE_PLATE_INSET_FT` now reads the assemblies, so the canopy columns
  followed (decision #108): x 6'-3 3/16" / 29'-8 13/16", ONE truss 23'-11 1/8" out to out, ridge
  139.79"; the canopy overhang went 1'-7 3/8" -> 1'-7 3/16" to keep one fascia line (the garage's
  eave is set off the node line and did not move). The canopy oracles were re-worked by hand
  (`canopy_west_band.md` §10, `canopy_garage_diaphragm.md` §11, `north_entry_piers.md` §10o):
  V 1,034.57 lb, deck boundary 0.908 governs, the landing tie 0.784.
- **Drying.** Unconditioned (intermittent radiant heater only), low vapour drive; the taped facer
  (12-16 perm) keeps wetting off the OSB and it dries outward into the corrugated's vented flutes.
  A deliberate garage-only exception to the house's "not OSB behind ccSPF" rule
  (`wall_bracing_layout.md`), justified by the WRB now limiting wetting. The facer also keeps the
  panel under 16% MC before spraying (`ccspf_spec.md`).
- **Not taken.** Housewrap + full-depth R-21 batts (the review's value option): it frees ~$550 but
  needs a warm-side retarder and air-sealing transitions in a garage that sees wet vehicles.

## Garage stem band stays two pieces: band + Z (2026-11-18, owner)

- **Considered.** One brake-formed piece: the 24" Una-Clad stem band with its top folded back
  onto the ZIP and taped, in place of the band plus `STEM_TOP_Z_FLASHING`. ZIP makes the fold easy.
- **Kept two pieces.** The band stands on a 1/4" vented standoff (`coil-gap`) that keeps the
  stem's dew point off the concrete, and it breathes out only at the top, under the Z's drip; its
  foot is buried 2" below grade. A taped fold seals that only vent. A vented one-piece would need
  hand-punched slots, which nothing off the shelf does.
- **Nothing grades it.** `building_science.condensation` reads only the layer function
  (`checks/building_science/glaser.py`), so a sealed fold would pass the Glaser walk too.

## The sanitary vent goes 4", and keeps its side exit (2026-11-19, owner)

- **The finding.** `PR-B-MAIN-DRAIN` carries 50 DFU, so Table 703.2 requires a 4" building sewer
  (12.57 in²). UPC 904.1, which MN 4714.0050 adopts unamended, wants the vents open to the air to
  total that area. `VR-M-STACK`'s one 3" sanitary terminal gives 7.07 in², or 56%. The radon leg
  is a separate system and does not count.
- **Chosen: one 4" terminal.** `VentRun.vent_increaser` puts a 3x4 at 20'-6" in the conditioned
  attic, and the chase stays 3" (84 DFU / 212 ft against 50 DFU / 36.9 ft). Rejected: two
  independent 3" paths (a second chase and a second terminal), and a roof terminal (a seam and
  PV-pathway penetration the house was laid out to avoid).
- **The side exit stays.** 4714.0906 subp. 1 wants a flashed penetration and a vertical
  termination 12" above the roof. Subp. 3 wants the change of diameter inside, >= 12" below the
  roof, insulated. The UPC 906.4 "outdoor installations" clause covers vents serving outdoor
  fixtures. Oracle: `notes/vent_aggregate_area.md`.
- **Geometry.** `exit_bundle_spacing` -14" -> -14 1/2" (the fan's 12" plus the 4" pipe's 2 1/4"),
  with `chase_offset` 8'-2 1/2" -> 8'-2 1/4", so radon holds 9'-7 1/2" and the vent moves to
  8'-5". The vent still sits on the x 97-107 flat. The 4" elbow's hub tops about 289 1/2", so
  option (a) was taken: the exit stays 23'-8", and the lower vent strap goes up to 292 1/2" on a
  taller block whose through-screws stay at 289 3/4" in the 24' course. (b), dropping the exit,
  would have re-tied `PR-A-STUBATH-VENT`. Every horizontal vent still clears MN 905.3's
  23'-6 7/8".
- **Billing.** `VentRun` risers billed nowhere until now. They bill in [pipe_runs] per one-size
  piece, and their quarter bends and the increaser in [pipe_fittings]
  (`takeoff/mep.vent_riser_pieces`, `takeoff/plumbing.vent_riser_fittings`).

## Linesets modelled: five refrigerant PipeRuns, 180 ft of kit (2026-11-20, owner plan)

- **What moved.** The five sets were prose in `notes/heat_pump_ground_pad.md` and a ~198 LF
  lump. They are `plan/mep_linesets.py` now (decision #139), graded against Gree's tables and
  billed by kit: 50 + 25 + 35 + 35 + 35 ft. The allowance drives off `linesets.kit_length_ft`.
- **HP1** keeps the north-wall route, in `W-M-N1`'s 304-320 bay (no window on either floor),
  entering above the cabinet at 2'-6" and rising past the kitchen backing on the cavity's outer
  half. In the attic it comes up through the deck 4" off the wall and crosses OVER the AH to drop
  onto its front ports. The router (`haus route --run PR-A-RFG-HP1 --hold-upstream 8`) found a
  36.2 ft lane, but it ran at port height through the cabinet body to reach the front face, so
  the hand route (40.6 ft) stands. 3.1 oz field charge past the 31 ft precharge.
- **HP2**: the plan's "up the cavity" could not hold for two heads. `D-M-PORCH` fills the wall
  under the living head, and `WIN-M-BED-S2` fills the wall under the bed head's right end. So
  BED rises in the clear bay east of the window, and the head ports are read LEFT-rear. LIVING
  rises in `W-M-S2`'s 352-367 bay, runs west in `FS-S-EAST`'s south bay and drops onto the door
  header. GYM drops beside the head in the 4" gap to the south wall. The x=18' bearing line has
  no vertical gap between its two blocking rows. The three sets cross the LSL rim in separate
  holes, which is a floor penetration and not a wall RO: a RoughOpening in the band framed a
  header into the plates.
- **HP3** goes back into `W-M-N2`'s 128-144 bay and up the cavity. It exits at 8'-6 1/2",
  between the girt and the plates, because an exit at the head put the cover over
  `ST-BW-ENTRY`'s headroom. From there it runs west above the entry and down the NW corner.
  23 ft of the 30 ft is cover. Sapphire's piping table is unread, so its limits are UNKNOWN.
- **`EQ-B-HP2-GYM` turned to `rotation_offset=deg(-180)`** like the other heads, so its back
  (the lineset side) is on the wall. It had been authored facing the wall, which the symmetric
  symbol never showed.

## Pantry shelves: open middle on a strut post (2026-11-20, owner)

- **Why.** Review item 9: the west bins (~15" deep) had no way out. The full-depth centre
  gable blocked them and the 8" floor strip is narrower than a bin. The reviewer proposed
  smaller, reoriented bins; the owner opened the middle instead.
- **What.** `FT-KIT-PANTRY-SHELVES-70` is one 71 3/4" bay. Each level is one continuous 6/4
  oak board at east's old tops, so a 16 5/8" lane in front of the post runs at every height.
  Mid-length each board bears on a B-Line B409-18 cut to 15 5/8" (catalog 640 lb uniform,
  5,760 in-lb root moment) off a P1000 post (`FURN-M-PANTRY-STRUT`) on stud-002 at
  x=21'-4", one 3/8" x 5" lag above each bracket. The post replaces the top angle.
- **West return.** `FURN-M-PANTRY-RETURN`, 12" x 7 3/4", fills the strip's dead west end.
  Its west end is the west upright's forward part: the upright is 25 3/4" deep and billed once.
- **Lighting.** `ED-M-PANTRY-LT2`/`-LT3` are retired with the gable. The driver stays at
  96 W (45 W needed). `ED-M-PANTRY-RC1` moved 3/4" east to clear the post.
- **Arithmetic.** Worst cases: the bracket at 0.81 (300 lb at the tip) and the 3/8" x 5" lag
  at 0.81 (a 4" lag was 0.99 once its tip and the post's depth were counted).
  The board is 0.089" on a front-edge strip, against L/360 = 0.100" (`notes/pantry_climbable_shelving.md`).
- **Open.** Does the pile have clear 6'+ boards? If not, two boards meet over a pair of
  brackets. The takeoff's crosscut-only nesting reads the three ply pieces as three sheets; a
  shop rips them from two, and the per-piece price row says so.

## Wall-top A35Zs derived, and every A35Z drawn where it is nailed (2026-11-20)

- **Why.** The 45 authored `CN-WT-*` ties stood at the old edge member's face (y=2", -11"):
  since the LSL edge rims (2026-11-18) they floated 1/4" off the rim and 7/8" above the sill,
  and each station's middle tie sat in its block. They were also drawn as post-to-beam angles,
  and the 56 joist-end sill ties were never drawn at all.
- **What.** `JoistSpec.station_ties=5` on `FS-M-WEST`/`-EAST`/`-MECH`/`-NE` derives the five
  per footnote f station beside the block, 1/8" clear, 6" o.c., inside the check's 18"
  (`joints/wall_top.station_tie_points`); `plan/wall_top_ties.py` is gone. Both kinds draw as an
  L: upright on the rim (I-joist) or member side (truss) face, flat on the sill top.
- **W-B-N4.** Its station is at the run's end, so the five fall west at 3 7/8" o.c. The
  N3/N4 station is tied once, from N4; N3's sill butts N4's there, so each run grades only the
  stations its span holds (N4 0.83, N3 0.57). A35Z stays 111, MASAZ 77 (basis note §4).
- **Open.** `FO-M-ERV-OA`'s trimmer pair fills W-B-N3/N4's first joist space (1/2" to the rim),
  so ten ties lie under it and the check grades both walls UNKNOWN; FS-M-WEST's seam joist on W-B-W1 has no clear side for its tie. (Both closed 2026-11-20, below.)

## Sill ties: closely spaced ends are one pack (2026-11-20, owner)

- **Measured.** At W-B-W1's seam FS-M-WEST's 256"/259 1/16" ends and FS-M-MECH's 261 3/8" sit
  3/4" and 0" apart; the 6" coincident-bearing grid merged the first two (one tie for two ends)
  and the middle one's tie fell back onto framing, unchecked. W-B-E1's TJI/truss seam
  (153 3/32"/156") was merged the same way.
- **What.** Each sill-tied end is its own joint. Members closer than a tie's slot (1 11/16")
  are one pack, tied on its two outer faces by its outermost ends
  (`resolve/connector_geometry/sill_tie_pack.py`, `joints/sill_packs.py`), graded as one pack
  over its own tributary: W-B-W1 712.5 / 1,126 = 0.63, W-B-E1 515 / 1,076 = 0.48. A tie whose
  leaf lies on framing grades UNKNOWN. A35Z 111 -> 112 (57 joist ends + 45 + 10 others).
  Basis note §4.

## FO-M-ERV-OA's north pack stops at its header; W-B-N3/N4 tied (2026-11-20, owner)

- **Why.** The pack ran x 1 3/4"..10' on the N3/N4 sill, 1/2" off the rim, under every
  station tie's leaf. Bearing to bearing is for a pack that spans; this one stands on the wall
  top its whole length.
- **What.** `resolve/floor_opening_packs.py`: a pack on a wall top that seats its deck stops
  3" past its last header's far face (HHUS410's 2" flange + 1"), here x=55". `joints/wall_top`
  lays no tie on framing. N4's five ties close to 3" o.c. (x 56..68), N3's to 3 3/4" round
  D-M-ENTRY's backers: N4 0.83, N3 0.57, both PASS. No station is owed under the pack: N4's
  x=5'-10" station is 70" from W-B-W1's corner (footnote f's 72").
- **D-M-ENTRY.** Its 1/2" fillers backed onto that pack; each is now BALCONY's 10" rim-stock ply
  (2.0" of HLGM10 thread, TJ-8000 p.7 nailing, 0.75). Notes: `main_floor_truss_basis.md` §4,
  `exterior_door_sill_beam.md` §1-§3.

## ERV rebalance: sauna at Harvia's rate, tokens out, a stair-top pickup (2026-11-20, owner)

- **Why.** Harvia's 5 ACH on the sauna's 456 ft3 is 38 cfm; it had 20. RM-S-VANITY holds two
  lavatories and nothing else, so IRC R202 makes it no bathroom and R303.3 asks it for nothing.
  The BED1/BED2 5 cfm pickups cost ~42 ft of duct, two boots and a tee to buy 1.3 Pa under
  their doors.
- **What.** Still 210/210 on the same Broan. Sauna 38/38. BED 20, matching its sealed
  ensuite's extract. HP-FEED 115 -> 92 pays for both. `REG-S-EXH4`, `REG-S-RET-BED1/2` and
  their three runs are deleted; the vanity keeps its transfer pair for BATH1's makeup.
  `REG-A-RET-STAIR` takes 10 at the stair top: a sidewall valve on `W-A-BA-E`'s void face at
  +50", fed through the wall from the attic plenum (`DU-A-ERV-R-STAIR`, `AO-A-ERV-STAIR`).
  The kitchen takes 13. The level-2 trunk is capped 18 1/4" shorter, past BATH2.
- **Engine.** `resolve/bath_scope.py`: a BATHROOM room whose fixtures are all declared basins is
  N/A in `code.R303_3_local_exhaust` and `mep.ventilation_distribution`. With no fixtures, it
  stays in scope.
- **Arithmetic.** The sauna supply governs at 0.579 in. and delivers 199.4 cfm against 188.0;
  the sauna hatch curve runs square-law to 26.0 Pa at 40 cfm. Tempering at the core is
  40.3 F at -15 F, so it closes thinly. The bath extracts were surveyed against their bathing
  fixtures and none moves (`notes/erv_static_budget.md` §10.30).
- **Open.** `integrity.placeable_room_mismatch` reads REG-A-RET-STAIR UNKNOWN: no attic room owns
  the stair void, and the register names RM-S-HALL.
  Bedrooms now net 80 cfm under their doors (11.0 Pa, accepted).

## Well partitions framed to the wall ends (2026-11-20, owner)

- **Measured.** The generated framing stopped short of the authored faces: `W-B-WELL`'s
  plates ended at y=30'-10 7/8", 14" short of its north end, `W-M-WELL`'s at 31'-8 5/8",
  1 3/4" short, and `W-B-WELL-HEAD` had no sticks at all. Heights were full.
- **Why.** `u_split` frames only between the flights, to the end stud against the landing
  corner post, and ended both plates at that stud's centre. Past it `W-B-WELL` wraps
  `P-M-STRWELL-SS`, a 6" slot and `P-M-STRWELL-S`; the slot was empty. `W-B-WELL-HEAD`
  is outside the stair.
- **Fix.** Plates run to the end stud's far face. `resolve/stairs/well_wall.py` frames the
  rest of a face-only wall on the partition line: plates where the base and top lines are
  free, studs cut round posts, rims and decks. The slot takes a plate pair and two studs
  each side of the landing rims. `W-B-WELL-HEAD` is `INT_2X4_PARTITION_HALF` now; a framed
  wall meeting a collinear wall that frames nothing keeps its end stud inside its own length.
  `ED-B-STAIR-SW` moved 1/4" to clear that stud.
- **Takeoff.** Stair `partition:2x4` 16 pc / 133.6 LF -> 22 pc / 150.3 LF; the stub adds two
  studs and three plates. [wall_structure] no longer bills the three walls as 1.28 cy of
  $0 "spf"; the framing bid listed that 415 bf on top of the sticks.
- **Open.** `W-M-WELL`'s last 1" stands over ST-M2S's derived landing post. The post backs
  the board below the landing; above it only the top plate reaches the end (no stud fits in 1").

## Well posts stand on the riser line (2026-11-20, owner)

- **Question.** Close `W-M-WELL`'s last inch: move the wall 1" south onto the end stud and
  post face, or move the post.
- **Moving the wall was tried and rejected.** At 31'-9 3/8" the wall ends 1" short of the
  lower flight's last riser line (31'-10 3/8"), where both flights' head riser boards and
  both skirts meet the partition. The skirts follow the wall's face and shortened to match,
  leaving the riser and landing-nosing ends open for 1" on each lane; the knee wall and its
  oak cap would have moved with it.
- **The post moved.** It was centred on the landing rim's end, 1 3/4" proud of the landing
  edge and 1" past the riser plane. Now `u_split` ends the partition's end stud on the riser
  line and `bearing.py` stands the derived post against it, under the landing (rim end
  bearing 2 3/4" on its top). The end stud runs full height, so the wall end lands on framing
  from floor to top plate, and stud, post face, wall end, skirts and risers share one plane.
  The wall, knee wall and cap did not move.
- **Ripple.** `P-M-STRWELL-S` +1" to 32'-0 1/8" (under the derived post), `P-M-STRWELL-SS`
  +1/2" to 31'-2 1/8" (ST-B2M's riser line), `N-B-CL-NE` +1" to 32'-1 7/8"; the slot between
  the posts is 6 1/2". `PD-B-WELL` holds (projection 6" / 4 1/2" against 8"; 1,193 psf,
  `notes/stairwell_post_pad.md`). `W-B-WELL`'s end board now runs to the main floor. One more
  2x4 in the framing bid.

## Trimmer ends on a tied sill take ties (2026-11-20, owner)

- **Gap.** Sill ties went to joists only, so `FO-M-ERV-OA`'s south trimmer pack, landing on
  W-B-W1's sill at y 398 7/8"/400 5/8", was toe-nailed: W1's top from the 389 3/8" joist to
  the corner had no footnote f restraint.
- **Rule.** A floor that names a `sill_tie` ties every member ending square on that sill, a
  trimmer like a joist (`UpliftTieRules.sill_tied_floor_categories`), packed by
  `sill_tie_pack`. A member borne along a wall top (`member_on_wall_top`, the N3/N4 pack) is
  held by it, and its end is a corner, so it takes none. The wall-top check bounds a pack's
  tributary at a return wall's face.
- **Result.** Two A35Z on the south pack's outer faces, 606 lb over 18.2" (half way to
  W-B-N4's face) against 1,251 (LVL takes the DF/SP column: C-C-2026 p. 20 note f, SG 0.50;
  first read as sawn x 0.86, 1,076, 0.56), d/c 0.48; A35Z 57 -> 59, SD9112 +24. No other wall changes
  (`notes/main_floor_truss_basis.md` §4).

## A block is bounded only by framing that reaches it (2026-11-20)

- **Bug.** `blocking_parts.bay_edges_at` took every bay edge within ~7" of a block's line, so
  `bearing-block-1-012` (FS-M-MECH, x 9'-10 27/32") stopped at y 429" on D-M-ENTRY's
  sill-seat backer, which ends at x 9'-6", 1 1/4" short of the LSL edge rim's face (430 1/4").
- **Fix.** Only a member whose run reaches the block itself (its thickness, 1/16" slack)
  bounds it. That block now runs to the rim; no other block in the house changes length.


## Suite supply centred over D-S-SUITE (2026-11-21, owner)

- **Was.** `REG-S-HP-SUITE` and `DU-S-HP-SUITE` sat 7" north of the door centre: head cripples
  are laid from the RO's south edge, and `cripple-head-0-01` (168 7/8") stood where the
  centred 12" box goes.
- **Rule.** A wall-hosted register's box over a head or under a sill moves the cripple it lands
  on to the nearer side, 1/2" off the box (`resolve/framing/terminal_bays.py`); no room on
  either side leaves it for `mep.terminal_neck_fit`. A house-wide symmetric cripple layout was
  tried and refused: it unbacked W-M-E1's sheathing joints.
- **Result.** Register and branch at y 14'-2"; the cripple steps 6 1/8" south to 162 3/4" (bays
  9 1/8" and 20 5/8", box in the second). Spin-in 6 7/8" south on the trunk, beside
  `DU-S-HP-WEST-BOOT`'s crown collar. The two starts now touch, and `branch_parts` stopped at
  the first run an end met even when that joint billed nothing, so the crown take-off
  vanished; it now looks on to the trunk. The Chevron now draws Sun Gold
  (`RegisterType.face_material_ref`).

## Switch plates clear of casings (2026-11-22, owner)

- **ED-S-PLANT-SW-TIMER** moves round the SE corner onto W-S-S1 (205 3/4", stud-004, 46"): on
  W-S-C1 the only seat was the king, 1/8" off D-S-PLANT's casing, and air-sealed boxes never
  gang with the light switch. Its box sits in the exterior wall's membrane, insulation packed
  round it.
- **ED-A-POCKET-SW** drops to 26" on stud-004 (66"), 13 1/4" off D-A-POCKET's casing. At 32" on
  the king it butted the casing and overlapped ED-A-STUDIO-AP's body; the raked plate leaves no
  stud taller than 2'-6" for a box.
- **ED-B-PLAY-N-SW** stays: FURN-B-PLAY-BOOK-W2 covers about 1 1/4" of its plate, and narrowing
  that bookcase to a 15 3/4" BILLY was declined. D-B-PLAY's passive leaf is the WEST one, so no
  open leaf hides the dimmer.
- Unchecked: no check sees a wall device behind free-standing furniture or overlapping another
  device's body.

## The 2026-11-22 engineering review, closed (2026-11-23)

Every finding is mapped to a commit or a decision in `notes/engineering_review_2026-11-22.md` §6.
The register went from 51 items to 32. What left it:
- `tiered_retaining` x5: Allan Block Table 1.3.
- the entry piers x8: pinned, with an IBC 1807.3 check.
- `girt_screw`: an ESR-1078 read.
- `band_header`: the continuous LSL rim on TJ-8000.
- the five court loop items: now one.

The owner's calls:
- **The court soil:** closed on specified soil parameters, with a soil report to confirm them and a printed lean-wall fallback. No geotechnical design and no key.
- **Court steel:** 3 #5 per footing edge.
- **The thermal break:** its boards are set after backfill. The veneer gets a bond break, adjustable slotted ties and stainless flashing.
- **The landing:** the landing tie went to MSTA49Z, DTT2Z and HL43. The HL43 is read east-west, an owner-accepted reading.
- **Accepted readings:** the HETA 1-ply printed row, and the dowels at 0.92 as is.
- **The porch curtains:** not wind-rated; stowed in high wind.
- **The SRW:** the runnel was shortened onto a river-rock pad.
- **Snow:** snow and perched water are not combined on the court.

Every calc family now shows its working step by step. Each sheet carries its stated bases and a "not covered — who owns it" table, and a lint requires both.

## Cold pair swapped: freezer north, fridge south (2026-11-24, owner)

A review proposed putting PANTRYC between the columns to drop the reversal and pairing kits
($550–730). Rejected: the pair stays together. Swapping the two columns instead puts both
factory hinges on the seam (freezer left = south, fridge right = north), so TTDRRVFRKIT
($460–580, bought in I1-101 to move the fridge hinge off W-M-PAN-S) is gone. TWINSPAIRKIT
stays: it serves any side-by-side pair. One door at a time, as before. The open north door
that blocks D-M-PANTRY is now the freezer's. KRF1/KFZ1 and the over-cabinets swapped
positions with their units, in the same stud bays. Open: the freezer handle's hand room
3/16" off the partition (no published projection; floor sample).

## Lighting layout review (2026-11-23, owner)

The 2026-10-31 pass chose the fixtures; this one moved them. Cans had been set one at a time
over furniture, kitchen cans hugged the uppers, and utility tubes sat over equipment. Rules:
`notes/lighting_layout_rules.md`; the body, service and door rules are graded by the new
`advisory.luminaire_placement` (decision #151). Sonnet lanes proposed, Opus reviewers revised.

- **Kitchen:** one 3'-0" x pitch (22'-10" .. 31'-10"). Counter row at 32'-8", 7.7" roomward of
  the counter edge and 18.5" off the uppers (was 2 1/2"); peninsula row 27'-4"; CAN9 ahead of
  the range, not over it (the hood lights the cooktop); CAN10 21.6" off the pantry columns;
  CAN4 retired (no legal bay over the 14" landing). The MITTLED tape on its own switch is the
  night layer. Counter 498 lx, unchanged.
- **Lounge/dining:** a lattice symmetric about the fire axis (x 25'-6"/29'-2"/32'-10", rows
  3'-4" and 11'-4"). The 5000 K day cans form the north row (CAND1-3); the south row washes the
  curtains (new CAN7). Group B (`ED-M-LIVING-LT`, CAN5/6) and its relay retired: 10 D315S.
  Reading is four HEKTAR floor lamps; the puzzle table's day light a 5000 K TERTIAL; dining night
  a FADO on the east counter. Rejected: R1b (warm north row, day from coves + a lamp: no ceiling
  day layer) and R1c (gimbals only: the lounge reads 82 lx with the lamps off).
- **Rest of main:** `ED-M-BED-LT` (over the armchair) retired for a floor lamp; the study can is
  the 5000 K day layer, its desk lamp the night layer; the mud-closet can moved off the exposed
  tub drain. Closet PAX-face and mech-room plenum cans are knowing exceptions (NEC 410.16 band,
  only bay that clears).
- **Second floor:** no can over a bed or a freestanding desk. Bedrooms keep two cans on one
  row in the open floor (~47 lx general); NYMÅNE plug-in wall lamps at the bed heads and TERTIAL
  desk lamps take the task light; the three bed reading switches retired. Suite and study cans
  re-rowed; BATH1's can off the linen faces. STUDY2 reads 119 lx of 300 (a desk lamp, by plan).
- **Basement:** workshop strips over the bench and aisle, clear of the hung ducts, plus a
  5000 K can at the water heater (526 lx of 500); furnace strips in front of the panels on a 9"
  chain under the EMT lane; furnace cans off the ERV and its plenums; two gym strips (421 lx).
- **Garage:** tubes in two N-S rows at x 9'/27' beside the bays on truss mid-bays, plus one
  between the bays south of the opener head; none on the rail, in the open panel or over a car
  roof. 260 lx.
- **Count and cost:** ceiling cans 73 -> 62, shop tubes 5 -> 6, T8 strips 12 -> 13, 20 lamps.
  Net about +$185 / -$590 (lamps +$1.1k; fixtures, trims and relays -$0.9k to -$1.7k).

### Follow-up after the owner's review (2026-11-24)

The owner kept the review and changed seven rooms. Rules updated in
`notes/lighting_layout_rules.md`.
- **Lamps:** floor lamps read as clutter. The lounge's four HEKTARs and its puzzle TERTIAL, the
  main-bed armchair HEKTAR, the main study TERTIAL (too cramped) and the four NYMÅNE bed-head
  lamps left (their backing too). Kept: the dining FADO, six desk TERTIALs, two attic-studio
  HEKTARs (its sloped ceiling takes no can).
- **Lounge:** two 5000 K cans over the puzzle table on the room's E-W centre line (x
  26'-10 3/8", 13 1/2" either side of the fire axis) on SW-DAY; the north row turns warm A2 on
  SW-ACCENT (CAND3 -> CAN8, CAN5/6 added). 161 -> 169 lx without lamps.
- **Main floor:** RM-M-BED CAN6 over the armchair mirrors CAN2 about the bed axis, an even
  south row (108 lx); the mud closet a symmetric pair either side of the tub drain; the study
  a hardwired Sprig swing-arm over the desk, switched at its canopy toggle (J1; night layer;
  3000 K integrated, over the 2700 K night rule).
- **BED1-3:** beds will move, so a generic 2x2 grid on the open floor, ~90 lx (was ~45).
- **Utility:** one fixture kind, one circuit, one switch group. Furnace room strips only, on
  `CKT-LT-BSMT`. Workshop
  strips only on one 3-way pair. Garage: the stair and centre tubes became Q2a porcelain
  lampholders (1600 lm cold-start A21); 205 lx.
- **Cost:** fixtures +$0.8k-1.5k net, lamps -$0.74k-0.78k: about +$60 / +$760.
- **Off backup:** every basement light left `CKT-LT-BACKUP` (furnace strips, ESS closet light;
  owner: a flashlight, or a lamp on `ED-B-UTIL-RC1`). Its one outage light is
  `ED-M-STAIR-NIGHT-LT`, a GRÖNSPRÖT (R2) with a 2 W SOLHETTA GU10 on W-M-N2 over ST-B2M's
  landings, switched only at the stair top (`ED-M-STAIR-SW3`). Duty 0.49 of 75 VA; always-on
  216.7 W, autonomy 45.1 h, bridge spare 1.67 kWh, peak 5,629 VA. The study's desk paddle
  went too (the Sprig's toggle serves).

## Court face: LP SmartSide panel; brick one switch away; the court's structure fixes (2026-11-24, owner)

- **Why.** The brick court face (W-B-BRICK on W-SG-BRKBM) was the court's only approval (the
  2024-IRC tie row or an R104.11 request), its ties graded 0.91 on an unverified friction bound,
  and its cavity sat 1/8" inside the 2024 table. The cladding study
  (`notes/court_face_cladding_study.md`) found a light rainscreen on the house's own girts
  removes all of it for less money. The owner took that option in LP SmartSide 38 Series 3/8"
  smooth panel, 4x8 vertical, painted Benjamin Moore Potters Clay, with colour-matched 440 battens
  on the vertical joints.
- **Taken** (`notes/court_face_lp_panel.md`). W-B-S2-FR/S3-FR are `SAUNA_LINER_ON_EXT_2X6_LP` /
  `EXT_2X6_LP_PANEL`: EXT_2X6's girt stack with the panel and its coat; the curb's foam takes the
  tinted acrylic skin. The panel is laid sheet by sheet from the run's centre (5 sheets, 26" end
  columns, joints at s 26/74/122/170, a KDAT nailer between girts where the framing does not
  back one), battened either side of the window (the door's joints fall under its trim), and its base Z, EPDM strip
  and bug screen stop at D-B-SUNKEN. D-B-SUNKEN takes D-M-PORCH's Captivate casing, dark wrap and
  custom head; its tread drains off the nose onto the rim slab, which now runs to the curb.
  WIN-B-SAUNA takes the generic Z drip head: a Potters Clay picture-frame was not simple (the
  window casing has no material path), so the window stays dark by the owner's rule.
- **On the ESR row, off LP's warranty.** The court face's girts close to 16" and the panel takes
  ESR-1301 Table 3B's 0.092" nail (1-1/2" into the girt, 6"/6", 87 psf): `structural.cladding_wind`
  PASSes at 0.38 and `haus print` admits the set. At 24" girts on Table 3A it was UNKNOWN and
  blocked the print. LP's "not over furring" note is a warranty exclusion the owner waives; the
  panel foot's 1.22" overhang below the starter stays an UNKNOWN on `sheathing_edge_support`.
- **Brick stays live.** Variant `court-face-brick` (one parameter, two swaps) rebuilds the wythe
  set from `params/court_face.py` and the beam side gated in `params/sunken_garden.py`; it reads
  0 FAIL and main's fingerprints except the 7 court records re-derived below. The brick notes are
  dormant oracles; the brick tests run on the brick fixture. tasks.toml's switch-back lines are in
  the note's §6.
- **Court structure** (free body §15n). W1/E1 carry W2's stem steel (#5 @ 10" hooked, #4 @ 16"
  each face): `column_support` now credits only bars that cross the stem-to-footing joint (an
  engine fix), stem row 0.578 -> 0.218. The staged backfill rule is 3'-0" and FT-SG-S's heel grows
  6" with a #5 @ 9" top bar: `retaining_system` 0.981 -> 0.912 (perched governs; staged 1.787).
  The new horizontals take winter tension to 0.264 (LP) / 0.272 (brick); `thermal_break_transfer`
  is governed by joint closure, 0.665. Retiring the porch prop was graded, not taken: +2 items,
  all four `base_rotation` go INCOMPLETE; the owner kept the prop (2026-11-25).
- **Register** 32 -> 31. **Cost** LP against brick -$2,792 to -$4,954 (takeoff), plus ~$200-425
  of slab-to-curb sealant by hand; the structure fixes add $1,225-2,096.
- **Engine fixes the face exposed.** A wall continues the rainscreen cavity below only where
  rainscreen walls cover its whole length (W-M-S1/S2 had lost their base Z, EPDM and screen). An
  outie window is mounted on its plane under any skin (WIN-B-SAUNA's frame drew 6.56" deep and
  met its stool). A girt door seated on its wall's base takes no sill beam (D-B-SUNKEN's seats
  reached into FT-B-S3) and no sill buck (it sat in the door's sill package). S-001 lists a trim
  fastener only where a counted run bills it. `SheetLayoutStandard.centre_cladding` centres an
  exposed panel run; sheathing still walks from its through end.
- **Finishing pass (owner, 2026-11-25).** Centred joints; 16" girts (phased -3 1/4") and Table 3B
  nails at 6" edge and field (+$47-72); no sill buck on a
  curb-seated door; porch prop kept; `bed_friction_max` kept at 1.00; the BBD75 base screens'
  5.6 in3 graze on the LP top girt accepted; the LP/KDAT yard quote is a construction hold.

## Suite tub rotated, no furring; grounding trimmed; main panel shifted (2026-11-28, owner)

- **Suite tub (option R, `notes/suite_tub_placement_options.md`).** The tub's back is on W-S-SN3
  and its plumbing end is east on W-S-C2C (right-drain Sterling 71370126). W-S-SBF's furring, the
  access panel and the 7 1/2" shelf are gone; a 2.5" stub closes the west end. The lav moves to
  C2C and drains down inside its vanity base into the 209.75-222.25 truss bay. The tub trap is
  reached from RM-M-STUDY-CLOSET's ceiling. Rejected: sliding the tub south (its drain or vent
  lands on a truss), option 0 (keeps the "tiny shower + tiny furring").
- **Grounding.** No lightning terminals or counterpoise; one garage rod, its 25 ohm reading
  owed (`measured_resistance_ohms`, construction holds).
- **Main panel.** Square D's door is fixed right-hinged, so 110.26's open-door access moved
  ED-B-PANEL 2" north and the Ufer stub to y=30'-0 1/2" (before the pour).

## Grab bars (2026-12-06, owner)

- **Scope.** A young family: buy what is cheap now and costly later. Not an aging-in-place fit-out.
- **Sterling tub-showers.** Both inserts are wall set 71374106 with factory Aging in Place
  backerboards, so the spec text's "nothing penetrates the one-piece insert" was wrong twice: the
  wall set is 4-piece tongue-and-groove, and Sterling's own note says bars go at the backers. Fixed in
  both types' `source`. Each tub takes a Sterling 80001018-N entry bar, billed as a `grab_bar` part
  of `FX-TUBSHOWER-60-DIVERTED` (the RH twin inherits it). No framing; zones and the end each bar
  takes in `notes/wall_backing.md` §4a.
- **BATH2.** `FURN-M-BATH2-GRAB`, a vertical Moen Align 24" on W-M-HS1's south face at x 51",
  flanges 33"/57" AFF on `BK-M-HS1-GRAB-S` and the new `BK-M-HS1-GRAB-S-V`. It is a pull off the WC
  and a steady at the tub head, not ADA side-wall geometry, which BATH2 cannot have: the tub side is
  open deck and the west wall holds WIN-M-BATH2. The planned `PR-B-HW-BATH1` jog move was not needed:
  its stub tops at 25" above the main datum, 7 1/2" under GRAB-S (the clash came from a wrong storey offset).
- **S-BATH1 WC.** `BK-S-W1-GRAB` behind the bowl on W-S-W1, three bays (the north bay ends at the
  wall end with no stud), 31 3/4" AFF so the window bay's 2x8 sits tight under WIN-S-BATH-W's rough
  sill. It displaces 1 1/2" of batt in an exterior bay, as the other exterior courses do.
- **Declined:** blocking at the basement and attic showers, the basement WC and the suite WC's side wall.


## Court escape: ladder through a porch hatch (2026-12-06, owner)

- **What failed.** The 2026-11-27 ladder (Tri-Arc WLA6SS, south of the porch) met R310.3.2.1's
  rung text. Its route did not. The climber side-stepped through `RL-SG-PORCH-GATE`, a gate in the
  porch's required south guard 110" over the court floor. The curtain enclosure crossed that exit
  in both seasons. The rails stopped 12" above the plank, and the 7" stand-off was never
  confirmed.
- **Owner goals.** The bare egress minimum, durable aluminium, a ladder (it discourages casual
  use), no gate, access from east or west, the curtain kept whole (a slight shift is fine), and
  the sheltered east spot kept.
- **Chosen.** Acudor LAD-AL (published 7" stand-off) on W-SG-E1 under the porch, climbing
  through a Bilco J-AL special-size floor hatch in FS-SG-PORCH just west of ST-SG-PORCH's head.
  The climber steps forward off the hatch's east frame through the walk-through. Oracle:
  `notes/court_escape_ladder.md`.
- **The plan's 30" x 30" hatch did not fit.** North-south the hole is boxed by the SE guard post's
  base (south) and daybed line 003 (north), which leaves a 27 3/4" rough opening and 23 1/2"
  clear. The front curtain run, which the plan had not counted, lands on the south channel. The
  east flank moved 3" east (26'-0" to 26'-3") so its hem lands on the east channel. Rough
  opening east edge on the ledger face (a cut short of it would leave plank boards unsupported).
- **Rejected:**
  - **Keep the gate.** It breaks a required guard over a 110" drop, and the curtain crosses the
    exit.
  - **East exit onto the raised terrace** (south of BF3). The terrace rule is "NOBODY WALKS ON
    THIS" (`params/raised_garden.py`); it would need 40" of new steps and guards.
  - **East step-off at the old spot.** BF3 (x 26.5-27.5, y -10.33..-9.33) blocks it.
  - **Ship's stair along E1, rising north.** The fallback, not built: it is not a ladder and it
    invites casual use. Use it only if the hatch cannot be framed or the curtain cannot clear it.
  - **Full R311.7 stair.** About 12' of run in a 17' court.
  - **Spiral.** Cost and footprint, for a route meant to be rare.
  - **Sprinkler the basement** (Minn. R. 1309.0310 exceptions 2/3). The owner chose the ladder.
- **Engine gap recorded.** A floor-opening trimmer that hangs in a beam bills no hanger
  (`trimmer` is not in `HangerDetectionRules.hangable_member_categories`). Widening it re-bills
  `BM-S-BATH-E`, `BM-S-HALL` and `BM-M-HALL`, with an I-joist part on LVL plies, so it was left;
  the porch's four trimmer-end LUS210SS are a hand line in the note.

## Court escape: back to a plain ladder (2026-12-13, owner)

- **Reverted** the 2026-12-06 porch hatch: no Bilco J-AL, no `FO-SG-HATCH` framing, no LU-4 post,
  no Acudor LAD-AL. The east flank track is back at 26'-0", and the porch joists run ledger to
  ledger again. The gate stays gone, so `RL-SG-PORCH` is one whole leg.
- **Chosen.** The Tri-Arc WLA6SS again, now on W-SG-E2's court face at y -12'-6", south of the
  porch, `exit="top"`. The climber goes over E2's top onto PB-TER-E. The owner reads the
  terrace as yard ("they can go over the top of the raised terrace garden there without
  issue"), so the route ends there. No steps down the apron, and no guard: the terrace is
  crossed only to escape. This amends the 2026-09-14 "nobody walks on this" rule.
- **Why not the old spot.** At y -10'-5" on E1, `PT-SG-BF3` stands on the wall top behind the
  ladder and blocks the climb-over. E2 at y -12'-6" is the first clear station south of it.
- **Engine, kept and added.** The hatch support stays in the engine for future designs (attic
  access): `HatchSpec`, the hatch-exit branch, the `floor-hatch`/`fixed-ladder-flush` symbols,
  a HATCH as a walkable lid, and R807.1 counting only top-storey hatches. No house uses it now,
  and its catlin test went with the hatch. New: a `top` exit onto a `PlantingBed`'s ground
  ends the route as a yard (decision #158), and `integrity.wall_mount_below_ceiling` allows a
  top-exit ladder its `rail_extension` past its host's top.
- **Open:** the WLA6SS stand-off is still assumed at 7", so confirm it before ordering. The AHJ
  asks are in `notes/court_escape_ladder.md`.

## HP3 lineset through the rim, HP2's outdoor lines on the wall (2026-12-14, owner)

- **Why.** In the 3D model HP3's cover climbed the NW corner and crossed above the entry, and
  HP2's three lines fanned out over the yard.
- **HP3.** It enters through `FS-M-MECH`'s rim at x 5'-6", runs in the main floor, and comes up
  under the head at the stair well's north edge. 29.9 ft became 20.0 ft, the kit 35 ft became
  25 ft, the cover 23 ft became about 8.5 ft, and the added charge is gone. `AO-M-RFG-HP3` is
  retired. The cost is about a foot of lineset showing above `PR-B-KITCH-DRAIN`, on a strip
  where the owner already accepts exposed pipe.
- **Not possible: fully hidden.** The well's north edge is solid LVL from the lining to the rim,
  so nothing passes from the floor into `W-M-N2` inside it. `W-M-STRW` is open to the mudroom.
  Over the entry door, a 3" hole is too big for the single studs.
- **HP2.** The same three holes (one per batten bay, and TJ-8000 hole spacing, so they cannot
  close up). BED and GYM now run stacked and level on the wall instead of out in the yard.
- **Engine.** `mep.run_over_void` measures its strap reach from the lagging, not the bare pipe.

## Study 2 opened to the roof: a spiral, a gallery and a hoist (2026-12-21, owner)

- **Chosen.** The closed winder flight, its walls, soffit and window-seat nook are gone. `FO-A-STAIR`
  now runs x 246"-425.5" and wall to wall in y, and `ST-S2A` is a bought Mylen Condor 60 kit: 12 treads,
  13 risers at 9.23", 26" clear (R311.7.10.1). `notes/spiral_stair_basis.md`.
- **Thirteen risers, not fourteen (owner).** At fourteen the tread under the platform's edge has 75.1"
  of headroom against 78"; at thirteen, 81.1".
- **Centre (277, 74).** The sloped ceiling holds it west, the 27 3/4" way in holds it east. The platform's
  last 2" is under 78", so a fixed curb box closes it.
- **The southwest corner of floor is laid back in** (`FS-A-NOOK`, on a beam and a post in Study 2) so
  hoisted loads land on something. A cantilever was rejected.
- **The hoist** hangs from one added rafter's web, 200 lb posted, one line only. The study's mini-split
  air handler (136 lb, 43.5" long) does not go on it: `notes/attic_appliance_access.md` §7.
- **One room for air and light.** The duct serving both studies dropped into a low box over the way in;
  no airflow changed. `lighting` pools the two studies: 349 lx, where they read 86 and 94 apart.
- **Winder and spiral both stay in the engine library** (owner). The winder's oracle is its own test
  house, `docs/winder-stair-geometry.md`.
- **Retired.** `RL-A-STAIR`, `RL-A-FLIGHT-*`, `FURN-S-STUDY-NOOK-*`, the K sconces, the balcony curtain
  track (now a cordless shade), `WIN-A-S3`'s shade. A 30" rocker replaces the STRANDMON.
- **Cost:** about $1,000-2,400 less than the winder and nook, with the kit still an allowance.
- **Open:** read the 12-tread kit's price and measure the finished ceiling at x=275" before ordering.
  `WIN-S-BED1` is no longer near a stair and could drop its tempered glass.

## Porch door swings in; BED1 drops its tempered glass (2026-12-21, owner)

- **`D-M-PORCH` swings IN**, as its ZAI inswing unit does; it was drawn outswing. An outswing pair
  would need another unit and sill, leaving the three-door package and the 2026-11-17 sill detail.
  R311.3 passes either way (1.5" below the threshold).
- **Its curtain track is retired** (`FURN-M-LIV-TRACK-PORCH`, `BK-M-S2-ROD`): the stacks stood in the
  leaves' sweep. It takes `D-S-BALCONY`'s raised cordless shade, 84 3/4"-89 3/4" AFF, between the
  leaf tops and `EQ-M-HP2-LIVING`. The header nailer field item moves to the shade.
- **`WIN-S-BED1` is WT-2748**, as BED2: no R308.4 location reaches it since the spiral.

## Gym head 10" north; D-B-SUNKEN's west leaf stops at 84 degrees (2026-12-23, owner)

- **`EQ-B-HP2-GYM` moved 10" north** (y 20 1/2"-53 3/8"). The secondary leaf of `D-B-SUNKEN` met it
  at 75 degrees; it now opens to about 84 and takes a stop. The lineset is 22.91 ft, still the 25 ft
  kit; the exposed drain hose is 10" shorter.
- **Higher does not work:** the head is 10 7/8" tall and 8 1/2" lies between the opening's head and
  the gypsum. **A shorter door** would have to lose about 5 3/4". **Outswing** loses R311.3.2's 7 1/4" step.
- **Full 90 degrees** needs about 24" north: a 35 ft kit, and most of the head over `D-B-SAUNA`. Not taken.
- **NEC 440.8's shower zone stops at the shower's own room**, as 410.10(D)'s does (owner). The text
  does not say; an inspector could read it otherwise. The head is 3.9 ft away in any case.

## Permit print questions closed (2026-12-24, owner plan)

- **Hold-down straps (#195).** Seven studs added behind HD1, HD4 to HD7 and HD10. HD4 and HD10 moved
  1 3/4", and HD2 with its MSTC52 1 1/2", onto their studs. The three corner straps stay.
- **Radon (#198).** `VR-M-RADON` left the plumbing vent's bundle: the pair ended 2.8 ft from WIN-A-N1 and
  Minnesota asks for 10 ft, with no allowance for height. The new outlet is at the northwest corner.
- **Toilets.** `FX-M-BATH2-WC` and `FX-S-SUITEBATH-WC` moved 1/2" south with their drains and stops, so
  the flange centers stand 2.60" and 2.34" off the joists. At 3/4" the suite drain would fall under 1/4"/ft;
  it has 0.251"/ft now, so set it with a level. Tanks stand 1 1/4" off the wall.
- **Main stair (#201).** The free stringer ends had nothing to hang on or stand on. The landing edges are now
  LVLs, a block goes on the doubled truss at the top, and 2x4 ledgers take the feet.
- **Sill plates (#194).** Three short pieces run through as one board with their neighbors.
- **Sauna.** The liner's furring is 1/2" x 3 1/2" plywood strips; the 1x4 in the framing spec was an error.
- **D-G-SERVICE** takes a Schlage BE365 keypad deadbolt, a Latitude F10 passage lever and a StrikeMaster
  II Pro, in place of the F51A and B60N.
- **Site.** The water line runs unbroken from the street. The apple espaliers draw flat; no canopy ever
  crossed the lot line.

## Outside steps, garage baffle, Plymouth trim (2026-12-24, owner)

- **Outside steps (#206).** The porch steps' heads hang on a 2x8 ledger anchored to `W-SG-E1`; both flights'
  feet are notched over a 2x4 cleat. The starter's steel stringer was tried first: its fixed 7 1/2" steps
  leave one riser about 4" short here. `notes/outside_stair_ends.md`.
- **Garage eave baffle:** AccuVent ACBP11739, one a bay, 24. Its channel leaves about 2 3/8" of the blown fill
  over the wall plate, since the truss heel is 3.94".
- **BE365** takes Plymouth trim at all four doors. The French doors' passage adapter is still to confirm.

## Change-log entries moved from CLAUDE.md (2026-12-25)

The dated blocks that stood above the guide. What still holds is in `guide/`.

> **Court naming (2026-11-04).** The freestanding structure south of the house is the **court**
> (building `court`, tag prefix `SG` for every element of it). Its three levels are the **sunken
> garden** (`court-low`), the **porch** (`court-main`) and the **balcony** (`court-upper`); a tag
> naming a space uses `SUNKEN` / `PORCH` / `BALCONY`, spelled out: doors `D-B-SUNKEN`,
> `D-M-PORCH`, `D-S-BALCONY`; floors `FS-SG-PORCH`, `FS-SG-BALCONY`; guards `RL-SG-PORCH`,
> `RL-SG-BALCONY`. "Deck" is a floor build-up or decking product, never a space; "patio" is
> only the retired east side patio. Old tags: `D-B-PATIO`, `D-M-BALC`, `D-S-DECK-E`,
> `FS-SG-DECK`, `*-BALC-HYD`, `CN-[MB]-HD-BALC-*` (now `-PORCH-`), `*-LIV-BALC`, `*-STUDY-DECK`.

> **Main deck is wood, 2026-11-01 (decision #112):** `SL-M-DECK` is `FS-M-NE`, 11 7/8" open-web
> trusses at 16" o.c. (TRIFORCE OJ418S published row, 40/25 psf L/480, the 316/332 lines doubled under the peninsula, two strongbacks; amended 2026-11-02), and `W-B-CS2`/`-CN2`/`-CN`
> are framed 2x6 bearing walls; one flat basement ceiling, no movement joint, no cast sleeves.
> Every joist/truss (or trimmer) end on a concrete wall takes an A35Z (`JoistSpec.sill_tie`; ends closer than a tie's slot, a sistered pack or a seam, are one pack, one on each outer face; a tie on framing is UNKNOWN) and the parallel
> walls take blocking stations with five derived A35Z each (`JoistSpec.station_ties`), graded by `code.MN_1309_0404_wall_top`; the
> x=18' line has DF-L top plates (`notes/main_floor_truss_basis.md` §4-§5). The main floor is Cotton Oak
> LVP (7 mm, floating) on the subfloor throughout, cabinets on the subfloor; the theater ceiling
> is on resilient channel. No tile medallions (review in `plans/TODO.md`).

> **Fit and product-data pass, 2026-11-01 (REPORT items 14-24):**
> - **Band girt is DERIVED from the BBD75 joint** (123.5-127" at the 125.5" joint: joint - 1" slot - 1" backing);
>   lap graded 1.59" vs 1.50"; `cladding_trim_fit` requires a girt behind every metal panel top.
>   B&B heads keep 58114XX (58720XX does not fit the window-first outie).
> - **Outie reveal:** gypsum returns run on the buck's lining to the frame; the stud zone is furred
>   with 3/8" ply rips (`buck-fur-*`, billed as buck rips) and the field board laps the 0.395" step.
> - **Trim stock:** `TrimStandard.stocks` — MDF casing 11/16", FJ pine base 23/32" (stands 1/32"
>   proud of the casing), poplar skirt on 10' stock. Jamb depth is derived and billed as a rip or
>   extension on 4 9/16 / 6 9/16 stock; D-B-SAUNA hangs on a full-depth 3/4 x 9 1/4 cedar flat jamb
>   (`DoorTrim.jamb_material_ref`). Bypass/bifold ROs have their own branch; documented exterior
>   frames anchor at the sheathing (D-G-SERVICE 6-9/16"); D-B-SUNKEN has no XMN5 extender.
> - **TJI 230 house-wide** (floors on TJ-4000 p.7, IUS2.37/11.88). Backing bands are cut at the
>   studs; `WallBacking.datum="finished-floor"` puts grab courses at true AFF; `furred=True` is an
>   out-of-plane nailer; a band goes on its body's face.
> - **Concrete:** GARAGE_ICF_6 is BuildBlock BB600. Mudsill and gasket are drawn
>   (`resolve/sill_solids.py`), billed on the return; a wall framed on a pour bills its sill
>   once, as its `pt-syp` sole plate in [framing] (2026-11-18). The 8 band-centred house strips sit 1/16"
>   inboard so 2" <= P <= T holds (live in `bearing_wall_footing`); every FT-B-* is 25" (IRC Table
>   R403.1(1), `structural.footing_size`, 2026-11-05): 25x10, 25x15 under S1..S4 (tops held). PT-BW-W/-GW/-PE/-PNE are `PIER_CONCRETE_14` (`east_posts.pier_assembly`) on a (6) #5 cage (`PIER_CAGES`, 1.21%).
> - **W-M-STOS is a staggered 2x6 wet wall** carrying the hall-bath 3" stack at y=26'-8" (powder
>   face held, mud closet 29 1/2"); `haus route` found no lane into HS1 or the chase.
>   `mep.trap_arm_length` (CODE) is the 3D trap-arm walk; `mep.vent_connection` (ADVISORY) grades each tee; BATH2-WC is the one open vent.
> - **Radon fan (MN 1303.2402 subp. 5.D/6):** `ED-A-RADON-RC` (WR GFCI outlet) on `CKT-RC-ATTIC`, on W-A-N2's 22'
>   girt course with the PV box (its SPD hangs from the box's bottom knockout). The radon pipe is
>   `VR-M-RADON` since 2026-12-24 (#198), apart from the plumbing vent: it leaves through `W-S-N3B` at the
>   northwest corner, 17'-9", stands on the north gable at x=7 1/2" and ends at 24'-7", 10'-2.9" straight from
>   WIN-A-N1. Its strap block lands on the 20' girt course; `BC-A-PV-DOWN` clears that block at 252 1/2".
>   `VR-M-STACK`'s vent leg is 4" above its 3x4 increaser at 20'-6" (UPC 904.1, `mep.vent_aggregate_area`),
>   exit 23'-8". Gable fixings land on girt courses or the rake nailer, below the rake trim's hem.
> - **ERV:** EQ-B-ERV stands by the sink since 2026-11-21 (`notes/erv_static_budget.md` §10.31):
>   `rotation=deg(90)` (box south, door east, 13" off W-B-STR3B), case y 24'-0 5/8"..26'-1 3/8",
>   south of D-B-CLOSET's swing, bottom 40". All four Broan ports are EXACT. The outdoor pair
>   stands north-south on the east half: DU-ERV-EA drops straight down the strip onto the north
>   port, DU-ERV-OA comes in from the west (south on x=5'-10.8") onto the south one, so the legs
>   never cross. MAN-SUP sits straight over the supply port (no trunk bend); MAN-EXH is south of
>   OA's row. Both chase risers come down the west band. **DU-ERV-EA falls BACK from its riser
>   foot (82 1/2" AFF, the high point) to a drain tee by the machine** and `PR-B-ERV-EA-DRAIN`
>   (trapped) runs to FX-B-UTIL-SINK; the foot is capped by MAN-SUP, the sump discharge and
>   `PR-B-KITCH-DRAIN` (dropped to one step for it). OA's drop moved 3/4" south for EA's foot leg.
>   OA/EA wear 1" AP Armaflex (10" OD). Delivered 199.7 cfm against 188.0, extract via SUITEBATH
>   governing (sauna 38/38, BED 20, HP-FEED 92). The case hangs on a strut trapeze
>   (`EQ-B-ERV.hangers`, 4 rods from FS-M-MECH joists; a wall's blocking is no host). Read §10.31
>   before moving any of it. `FO-M-ERV-OA` is lidded (ledgers), so RM-M-MECH's LVP runs across
>   it. HP-FEED (92 cfm, damper locked) leaves the riser head on a 30 degree skew to x=12"; the
>   head is 230 1/4".
> - **Roof:** RF-GARAGE is the RDM vented peak under the same 7" 52131XX as the canopy (one cap
>   ring, no step); R806.2 passes 873/553 in2: 562 ridge on Profile Vent's 23.4 in2/ft + 311 eave intake
  (48 LF x 6.48). Rake soffits are not intake. Coplanar abutting roofs
>   share the longest roof's seam datum. Open ridge ends take field-formed closures. House leaders
>   are Metal Sales 4 x 3 1/2 with a rect-to-round adapter into the 4" PVC.
> - **Electrical:** `BoxRow.use` rows — wall lights on concrete take RACO 192 + flat 753;
>   KRF1/KFZ1 are recessed DVFR1W behind the fridge pair; FURN-B-PLAY-TV stands 3 1/2" off its wall.
>   `electrical.canopy_covers_box` grades `LuminaireType.canopy`.
> - **Floors and interiors:** bedroom carpet is 1.000" (3/8" rebond, no plywood), +1/4" over the
>   oak and tile, Z-bar at each carpet door. ST-B2M is Refine, glued, 1/4"; the theater is Emphatic
>   II 30 over the bedroom rebond, 0.735", flush with the gym mats at a Z-bar
>   (`notes/basement_carpet.md`, stretch-in pending dealer). Every interior flooring change names its product in
>   `plan/doorway_transitions.py`. Swanstone: 96" panel on its base, TK-105 cap, painted band.
>   J-bead by board thickness (1/2" M401-10). `clear_height_m` includes a dropped ceiling.

> **Canopy on the garage truss lines, 2026-10-31 (decision #108):** `BM-BW-RW`/`-RE` centre on
> the garage's 2x6 plates (x 6'-3 3/16" / 29'-8 13/16" behind the 7/16" ZIP, 2026-11-18;
> `GARAGE_PLATE_INSET_FT` reads the assemblies) with their posts, bases, piers, screen, band and
> HP1 (12 3/16" off `PT-BW-PE`). ONE truss on both roofs: 23'-11 1/8" out to out, bottom chord across the full 5 1/2", SBCA standard heel 3.939" (plumb 3.689" +
> 1/4" butt cut) at the OUTSIDE face of bearing; ridge 139.79", eave 86.46". Canopy
> overhang 1'-7 3/16" keeps one fascia line. Collector blocks 2-2x8. `roof_beam` grades the
> trusses' chord bearing (0.877, governs). `D-G-SERVICE` stops at **87°** (SB-BW-BAND;
> owner, 2026-11-10). The sill is oiled KDAT; metal only on the west cladding top
> (`TR-BW-SCREEN-TOP`; the pierced cap retired 2026-11-20). Notes: `canopy_west_band.md` / `canopy_garage_diaphragm.md`
> 2026-10-31.

> **Canopy headers, 2026-10-28:** `BM-BW-RW`/`-RE` end flush on the outer faces of their
> end posts (65¼″, no tails) on ACE6Z end caps at all four heads; one A35Z per post, on its
> inboard face. The bearing run starts ¾″ in (`TRUSS_DATUM_Y_FT`) so truss 1 bears fully;
> the deck edges did not move (north oversails 6⅛″, south 1⅜″). Open air at both beam ends:
> 8″ to the house, 5¼″ to the garage cladding. The 10-14/10-26 tails, paired AC6Z and the
> beam-tail hoods are retired. West heads govern at 0.552; header bearing 0.326. Running the
> beams into the garage was rejected (DESIGN-LOG). Calcs: `notes/canopy_west_band.md`
> 2026-10-28 amendment.

> **Battery closet, 2026-10-30 (`notes/backup_power.md`):** EG4 12kPV kept. `RM-B-ESS` is
> UL U305 wood studs + 5/8" Type X both faces (library partitions, `gwb-x` swap; W-B-ESS-W
> 2x6 for the kitchen drain bore) under a furred two-layer Type X lid, behind an unrated
> 24" steel door with a tempered lite. `FX-B-UTIL-SINK` (SE of the ERV, hose behind an
> ASSE 1011 vacuum breaker) is the receptor for the ERV pan, DU-ERV-EA's drain tee
> (`PR-B-ERV-EA-DRAIN`), the WH and HP1/HP3 condensate. `CKT-SUMP` rides ALWAYS_ON.
> The 2018 IRC R327 has no kWh caps or detection rule: those grade as advisories (2021 R328).
> **Backup lighting (2026-11-24):** `CKT-LT-BACKUP` is the kitchen tape, the 2 W basement
> stair night light and every alarm; every other basement light is `CKT-LT-BSMT`, the kitchen
> cans `CKT-LT-MAIN`. `BackupTier.SHED` is now **`SURPLUS`** (`CKT-HP3`, `CKT-WH`): on battery only
> on solar surplus, never counted against autonomy. The HPWH is the 120 V, element-free
> PROPH80 T0 RH120-MSO, side taps on its HydroBoost riser, cord to `ED-B-WH-RC` (`notes/water_service.md` §1).
> `Circuit.start_va` sets a surge start (else 3x). Oracle: `backup_power.md` §6.

> **Door sizing, 2026-10-29 (the door-sizing study, decisions #96-#98):** `DoorType.width`
> is the nominal leaf; the RO is published (`rough_opening`) or derived from `TRIM-STANDARD`.
> No door holds its framing since the owner's answers (2026-10-29; per-door resolutions in
> the plan): `DoorTrim.casing_width` gives one-off casing widths (D-M-BATH1, D-S-BED1) and
> `TrimStandard.uncased_doors` drops casing (D-B-CLOSET). `D-M-ENTRY` is the designated
> egress door (`egress=True`): R311.2 grades only it, on Therma-Tru's published 33-5/16" x
> 79-1/4" clear (`notes/egress_door_clear_width.md`).

> **Interior doors, 2026-11-03:** function, core, seal, relief path and hardware per door are
> in `notes/interior_door_schedule.md` (types in `plan/interior_door_types.py`). Halifax Square
> US15 house-wide; hardware bills by `DoorType.function` in `[allowances]`. Every leaf is flush
> and smooth and every type names its product (`plan/interior_door_products.py`, owner 2026-11-20);
> `D-M-MUDC` is a Johnson 138F482D bypass set (the library's `JOHNSON_138F_BYPASS`: RO 2W - 1",
> leaf + 2 3/8"). `FURN-M-MUD-BENCH` covers 7" of its opening: accepted (owner, 2026-12-22), so
> `advisory.closet_door_access` stays visible. The bench and `FURN-M-BED-NIGHTSTAND-W/-E` stand
> 3/4" off their old spots to clear door casings; keep them there.

> **Exterior door approaches rest; nothing cantilevers (owner, 2026-11-13; sill beam 2026-11-17):**
> every exterior door's `ExteriorDoorInstallation.approach_bearing` rests its approach on house
> structure and on the landing (`resolve/exterior_door_bridge.py`). D-M-PORCH, D-M-ENTRY and
> D-S-BALCONY share one package (`plan/french_door_installations.py`): ZAI5625FN + full XXXXW on a
> 1/16" self-adhered membrane pan on the subfloor, the nose on a KDAT 2x6 sill beam outboard of the
> girt band (face at the nose, 3/4" proud of the cladding, the pan wrapped to a drip), seated at its
> ends on 10" 4-ply 2x8 stacks, four HeadLOK HLGM10s a seat into the floor's 1 1/4" LSL edge rim
> and a backer behind it (`params/sill_seat_backers.py`: PORCH's LVL plies, BALCONY a rim-stock
> ply, ENTRY a rim-stock ply too since 2026-11-20; owner 2026-11-18) (`SillCourseFastening`,
> `resolve/girt_sill_connection.py`; house NDS 12.3 draft calc, no table covers an 8" side
> member): worst lateral 125.34 lb vs 145.5, Table 5 by each member's SG; the seat's rotation is
> NDS 12.4.1 combined, 0.965 at the G 0.42 pull-through (0.828 at SP). **Every TJI gable-end edge line is an LSL rim board** (`JoistSpec.edge_rims`,
> owner 2026-11-18; the truss fields' FS-M-NE north and FS-S-WEST south too). PORCH's 2 1/8" joint takes a
> removable FRP cover on a beam-face ledge (`landing="cover"`); ENTRY's landing stands 3/8" off the
> beam; BALCONY's planks stand 3/8" off it too (rear rim oversail 2 1/8", the north sister packed
> flush; owner, 2026-11-18), open, no cover. ENTRY's crest is 1.20" over the
> LVP (1.45" with 1/4"). D-B-SUNKEN's Trex tread lies on a 1/4" FRP plate over 60 psi XPS, its slot
> draining down W-SG-BRKBM's isolation joint. D-G-SERVICE keeps its UHMW pad. Oracle:
> `notes/exterior_door_sill_beam.md`. Over D-B-SUNKEN the floor's LSL rim runs CONTINUOUS as a 2-ply
> rim header (no band header since 2026-11-23), its splice 20.34" from the jamb; prescriptive on
> TJ-8000's rows, `structural.rim_header` (seat screws 0.965; `sunken_door_band_header.md`).

> **Exterior door hardening, 2026-10-25:** `plan/door_types.py` owns hardware, doubled
> jamb packs, local ccSPF and entry field finish. `notes/exterior_door_hardening.md`
> records installation, the W-M-N3 fit and open dealer items. A-601 prints the HW sets.

> **Mirrors, 2026-10-22:** `plan/mirrors.py` + `mirror_types.py` specify all nine mirrors.
> Hall bath: plain Kohler round with socketed Karlie; suite Estero unchanged; closet plain
> Hubba Pill. Only bath2 keeps an illuminated mirror, Fleurco **MHAP4236** (42 x 36, 116 W,
> centred on the vanity), own touch dimmer on unswitched GFCI-protected plug power
> (`CKT-BATH-RC`, the one 20 A circuit for every bath receptacle since 2026-11-07). See
> `notes/mirror_selections.md` and its dimensioned elevations; earlier Robern and
> wall-dimmed-halo descriptions are superseded.

> **Main powder room, 2026-10-21:** Duravit D-Code 07054500002 basin on the shared
> south wet wall HS1, 17¾ × 13⅜", 34" AFF rim, B.2 mixer, north-face 2×10 fixing block.
> INT32 outswing shifted north, basin aisle 32.365", toilet front 24.49". INT32 is
> a framed opening, not 32" clear. Existing 1½" STOS shift retained; no further move.
> Current layout and installation: `notes/main_bath1_basin_spec.md` and its SVG.
> Earlier north-wall basin descriptions are superseded.

> **Canopy band, 2026-10-26:** SB-BW-BAND is one 6x6 per bay, exactly corner to corner,
> chord → top plate, two standard open-knee KBS1Z each end on flush faces (8 total, type 1,
> interpolated to 45.868°). Connector 0.751; west column 0.536; ACE6Z head 0.552 (2026-10-28). The
> c = −6½″ 4x6 and the chevron are backups: note §8.

> **Current north entry, 2026-09-30:** `RF-BW-CANOPY` spans between two **5-1/2" x 11-7/8"
> glulam** headers on four independent 6x6 KDAT gravity posts (`EAST_POST_SYSTEM = "kdat"`;
> `"steel"`/`"cast"` remain graded alternatives). Every post has an `ACE6Z` end cap (both
> headers end flush on their posts since 2026-10-28), one `A35Z` across the beam, and a cast-in `CBSTQ66Z-SDS2` base in
> a **14"** pier (3" strap cover). The canopy braces through the tied roof diaphragm into the
> garage and through `W-BW-SCREEN`, whose 2'-4 1/8" band up to the header is braced by one corner-to-corner 6x6 knee per bay, two KBS1Z per end
> on both faces (`params/entry_band_brace.py`). Hand oracle: `notes/canopy_west_band.md`.
>
> **2026-09-11: `D-G-SERVICE` is hard in the garage's SW corner** (model opening now 6'-11"..9'-7", centre
> x=8'-3", three inches off `D-M-ENTRY`), the landing narrowed to its east jamb (3'-7" wide, piers
> at x=6'-0"/9'-7"), `ST-G-SERVICE` stands against `W-G-W` with a
> wall-mounted handrail, the stem gap under the door is closed, and
> `ED-M-ENTRY-LT` lights the entry landing. Garage +30in north; bridge composite finish 0; SL-G-STEP-0,
> pads, glazing and the six invented seat connectors retired; HP3 west in open yard.
> **2026-10-13: `D-G-SERVICE` swings OUT, hinged west, now 32in with a frame-mounted overhead stop-only (90° then, 87° since 2026-11-10), and the
> interior garage landing is gone** (R311.7.6 exception, AHJ to confirm:
> `notes/garage_service_door_outswing.md`). `ST-G-SERVICE` rises straight to the threshold and
> its stringers seat on the `W-G-S` stem; deck tie line 1 is two HL43HDG from `BM-BW-FE`. See
> notes/north_entry_structure.md (the bearing map), notes/north_entry_piers.md (the
> arithmetic) and notes/hp3_north_relocation.md.

## Guide text pruned 2026-12-25: guide/court.md

As it stood before the guide was cut to live rules. History, not instruction.

### Sunken garden court

- **The court's way out is a ladder over W-SG-E2 onto the terrace (2026-12-13, `plan/court_ladder.py`,
  `notes/court_escape_ladder.md`).** D-B-SUNKEN opens 75" below grade into a walled court, so
  `code.R310_1_storey_egress` follows the door to a route (`checks/.../egress_route.py`):
  `LAD-SG-ESCAPE` (Tri-Arc WLA6SS, 9 rungs at 12", 18" wide, `exit="top"`) on E2's court face at
  y -12'-6", over the wall top onto `PB-TER-E`'s ground, which ends the route as a yard
  (decision #158). The terrace is crossed only to escape and takes no guard
  (`params/raised_garden.py`). No gate, no hatch: `RL-SG-PORCH` is whole (uids 31R1ETB0WV, the
  gate's, and the hatch's 3K6XQFVY2T/6C1Y6393XW/X035EWSVB9 are spent). Move the ladder out of the
  terrace's 0.6 m reach and the check FAILs; north of the E1/E2 joint, BF3 blocks the climb-over
  though no check sees it. Climbing holds alone do not meet R310.3.2.1's 12" rung rule.

- **Every interior face of the court is washed white, and that is a daylighting device.** An
  untinted white mineral silicate wash (`silicate-wash-white` in `library/materials/`, LRV 90)
  on: the five court walls' **court face**, full height (`SUNKEN_GARDEN_WALL` layer 0); all six
  12" cast columns, full round; and — as `silicate-wash-white-block` — the **outboard (yard)
  face** of the three raised-garden perimeter legs, banded to the exposed 3'-4". Bare grey
  concrete reflects ~23-35%, so the court absorbed most of the daylight it was supposed to
  deliver to the basement's south glazing. **Nothing in the engine grades any of this** — no check
  reads reflectance, albedo, LRV or SRI — so a 0-FAIL report says nothing about whether it works
  (→ DESIGN-LOG.md, "Sunken garden court").

- **Deliberately NOT washed**, and each for a reason: `W-B-BRICK` (a colour accent wall, see
  below), `SL-SG-FLOOR` and the porch stair treads (a mineral coating on a walked surface wears,
  and it is a slip question), the court wall **tops** (`W-SG-E1`'s is a walked threshold, same
  reason), and the two raised-garden **balcony returns** (they face no lawn — layer 0 on them
  lands in the terrace fill).

- **The silane is GONE on every washed surface and must not come back.** `SUNKEN_GARDEN_COLUMN_12`
  used to specify "silane/siloxane repellent at 28 days, re-applied ~10-yearly". A silane makes
  concrete hydrophobic and non-absorbent — the one condition a potassium silicate cannot bond to.
  They are alternatives, never a stack; the wash is itself vapour-open weather protection, and the
  10-year recoat obligation went with the silane.

- **The wash layer's side is held by ONE thing: the closed walk through `W-SG-ARCH`.** The
  `N-SG-*` component resolves to outward sign **-1.0** only because `W-SG-ARCH` supplies the
  N-SG-MW/N-SG-ME leg. It is a concrete `Beam`, not a wall, since 2026-09-16:
  `resolve/orientation` counts a cast beam between two wall nodes as a loop edge
  (`assembly_material.is_cast_beam`). Delete it, retype it to wood, or rename either node, and the
  sign falls to +1 and the wash moves to the outboard, buried face of all five walls — **silently,
  at 0 FAIL**. `test_masonry_finish.py::test_court_wash_faces_the_court` is the guard.

- **The POUR DOES NOT MOVE, and `alignment` is what holds it.** The wash is a coating and takes
  no depth (`resolve/coatings.py`), so only the five court walls carry an offset:
  `_COURT_AXIS_SHIFT`, half the 5/16" dimpleboard outboard. Without it the concrete slides off the
  grid, which broke `SP-SG-W1-CD-SPA` (a FAIL) and, at 0 FAIL, the corner columns' flush faces and
  the raised garden's closure. **If the board thickness changes, the offset changes with it.**

- **The court walls' outboard face is DIMPLEBOARD, not membrane + composite (2026-09-16).** A
  plain 5/16" DELTA-MS-class sheet (`dimple-board`, library material): full height on
  W-SG-W2/E2/S (`SUNKEN_GARDEN_WALL_DRAINED`), below grade only on W-SG-W1/E1
  (`SUNKEN_GARDEN_WALL`, `extent` top at GRADE in `slot="retained-face"`, so the exposed face
  above the yard is bare concrete and ED-M-HP2-DISC / ED-M-STAIR-LT stay on it). Both walls are
  exterior on both faces, the steel is galvanized, and `engineering/retaining_wall` reads only
  the DRAINAGE layer, so the 60-mil membrane was dropped. Keep the slot: an unslotted band still
  occupies its row full height.

- **`W-SG-ARCH` is a concrete `Beam` (`GRADE_BEAMS`), not a `FoundationWall`, so plans and the UI
  draw it as a hidden grade beam instead of a cut wall.** Uid, tag and the item id
  `retaining_system/W-SG-ARCH` are unchanged; `retaining_system` reads its section from `size` and
  its axis from the resolved solid. It keeps `SUNKEN_GARDEN_GRADE_BEAM_12` (no wash: nothing of it
  shows) and bills in `prices.toml` `[concrete] "beam:SUNKEN_GARDEN_GRADE_BEAM_12"` at the court
  walls' rate. `size` keeps a decimal point (`12.0x12`) so `cross_section` reads actual
  dimensions. `W-SG-BRKBM` stays a wall because a `Beam` has no layers for its XPS break.

- **FT-SG-W2/E2's #4 longitudinals are spliced across both of their joints** (into W1/E1 and
  FT-SG-S; `BarSpec.continues_into`, 2026-10-11). The joint is graded cracked at 0.571, like
  the run, not as plain concrete at 0.208. Do not take the splices out on the strength of
  "one pour": restraint cracking is exactly the case they are for.

- **W-SG-W1/W2 and E1/E2 are one pour each but stay two elements.** The halves differ in
  `lateral_support`, `unbalanced_fill`, reinforcement, `base_restraint_ref` and how far the
  dimpleboard runs, and nothing in the schema varies those along one wall. Merging would
  mis-state the engineering (a false fill on the braced half, an inflated court FS). The layout
  lines already chain each side as one run on the drawings. **Nor can the court go prescriptive
  by treating it as a basement:** with W2/E2/S relabelled `top_and_bottom`, Table R404.1.2(8)
  passes them easily (#5 @ 10" vs #6 @ 38" required), but nothing braces their TOPS — the porch
  beams brace W1/E1 only, and ARCH, BRKBM and the corners act at the base and ends — so R404.4
  governs. Prescriptive would need new top struts across the open court.

- **A wall's faces are NOT `axis ± thickness_m/2` any more.** That shorthand is only right while
  every layer bears and the stack straddles the node line. On a washed wall `thickness_m` is
  12 1/8" while the pour is 12" exactly where it always was. Read the STRUCTURE layer's polygon
  (`_pour_faces` in `test_catlin_outdoor_structures.py`). For the same reason a `FootingBedding`'s
  band is now centred on STRUCTURE layers only (`resolve/envelope.py`): a levelling pad is placed
  by what bears on it, and the wash had been dragging it 1/16" off the block.

- **Band the raised-garden wash off `LayerDatum.WALL_BASE`, NEVER `GRADE`.** `GRADE` resolves to
  `plan.project.site.grade` — the single global site grade at **-2'-10"** — and the yard this wall
  actually stands in is **-3'-4"**, so a GRADE band sits 6" too high. `WALL_BASE + 8"` is exact.
  This is the "grade cannot see a terrace" problem; a later reader will want to "simplify" it.

- **The SRW block is the weakest substrate in the scope and wants a test panel before 245 SF.**
  Dry-cast integrally-coloured units are far less absorbent than cast-in-place and frequently
  carry an **integral water repellent**. Beecko-SOL (silica-sol modified) is the answer, the open
  dry-stacked joints will take it unevenly, and efflorescence out of the backfill can lift or
  stain it. The manufacturers' own instructions require the trial.

- **The wash takes no depth; the viewer draws it as a skin.** A coating's resolved ring sits on
  its host face, served as a ~0.5 mm skin (`COATING_SKIN_M`), and `WALL_COATING_POLYGON_OFFSET` in
  `ui/src/three/materials.ts` wins the depth test. `_WASH_FILM` (1/8") is the authored film the
  legend quotes; changing it moves nothing.

- **The wash has a procedural texture, like the metal skins and the masonry do.**
  `createMineralWashMaterial` builds one shared 4-ft-module tile of low-frequency mottle with a
  matching roughness map, world-scaled by `applyMineralWashUv` so a 10' court wall and a 20 SF
  fireplace panel show the same cloud at the same size. It is declared by `Material.finish ==
  "silicate-wash"`, checked BEFORE the masonry branch (the fireplace's wash sits on a brick wall
  and is not masonry). The SRW legs take the other path: `silicate-wash-block` →
  `SILICATE_WASH_BLOCK_STYLE`, a `CMU_STYLE` clone on the 18"×6" SRW module, because there the
  dry-stacked unit really does telegraph. Both carry the depth offset; no other masonry style
  does, and none should — pushing a real wythe toward the camera would let it win against things
  legitimately in front of it.

- **No new `notes/` entry, deliberately.** `notes/` holds hand-worked **oracles** for
  calculations, and there is no calculation here — no check reads reflectance — so a note would
  name no oracle and the lint would have nothing to bind. Do not add one.

- **The court is one surface, one riser.** `SPEC.court_step_down_in = 0`; `SL-SG-FLOOR` is
  flush with the basement floor plane and the 442 sf court reads as one floor. The only step
  is the 7 1/4" riser at `D-B-SUNKEN`. `SL-SG-STOOP` is retired — never reuse uid `SGS503AAAA`.
  `code.R311_3_exterior_landing` reads "D-B-SUNKEN lands on SL-SG-FLOOR, 7.3" below threshold".

- **Do not lower the court below the flush plane** — 7 1/4" is the legal ceiling, not a
  preference: R311.3.2 caps a non-required, inward-swinging door's riser at 7 3/4"
  (`_MAX_NONREQUIRED_STEP_DOWN`), and any lower step needs its own landing (→ DESIGN-LOG.md,
  "Sunken garden court").

- Ponding over the court is ~267 cf (7 1/4" over 442 sf) against ~158 cf of 100-yr/24-hr
  rain (~1.7x); the volumes scale with the court's area, **the 1.7x ratio does not**. Cite the
  ratio, not the volumes, unless the volumes are what is being asked for. The governing case
  is **snowmelt over a frozen field**, and `drainage.soakaway_storage` grades it: 170 cf of
  course voids (425 sf) + 102 cf of 48 h infiltration (presumed HSG D) = 272 cf against 222 cf of melt
  off 278 sf (`notes/court_soakaway_storage.md`). Go to an 18" course only if the credit fails.

- **`W-SG-ARCH` is a 12" x 12" plain strut in the FOOTING plane (2026-10-10, owner;
  free body §8b).** Its top is the court top and footing top (-109 7/16"), and its depth IS the
  footing thickness, so it is no longer a residue of some other surface. It is cast in
  **placement 1 with the footings**, which closes the loop before a wall is even formed. Strut
  d/c is **0.512** (φPn 79,734 vs Pu 40,804, λ 0.684); sliding FS 1.735 is unchanged, because
  the loop edge did not move. The rim is cut off it by `FO-SG-STRUT` (net rim ∩ strut = 0 sf).
  **Never reuse `FO-SG-ARCH`'s uid** — that void retired with the stoop. It has no steel and
  needs none (D9: pure compression). It was 12" x 17 1/2" and hung 9" below the footings
  until 2026-10-10; §8's three-reason block records why that section was held then.
  `W-SG-BRKBM` carries no court load — it is the veneer's thermal foundation only.
  **It stays plain on `EXPOSED_MIX`'s macro fibre** (owner, free body §8c): ACI 318-19
  §14.1.3(a) (continuously soil-supported), a crack closes under the loop's compression,
  and the winter E-W tension rides W-SG-S's horizontals (0.304) with nothing from the strut.
  It needs bar only if it becomes a tie, loses its bed, or is asked to bend.

- **Backfill is a stage of the structure (`AN-SG-BACKFILL`, free body §13, §15e).** W2, S and
  E2 go up together in 8" lifts in turn, no one more than four lifts (2'-8") above another; the
  engine grades 3'-0" (`preferences.toml` `retaining_backfill_step_ft`, 2026-11-24): worst FS **1.787**,
  crediting W1/E1's concrete (H/2 read 1.584; one lift past the rule 1.683). W1/E1 stand empty
  until the porch braces them (IRC R404.1.7). One side empty with two full is 1.32, the loop
  alone at the rule 1.53. `test_retaining_court` holds the numbers.

- **FT-SG-S's heel is 6" longer, with a `#5 @ 9"` top-x (2026-11-24, free body §15n,
  `sunken_garden.south_heel_extension_in`):** it is what keeps the backfill rule comfortable when
  the crew slips, and lifts every sliding row (dry 2.026, perched 1.644 governs, flooded 1.791).
  At `#5 @ 12"` the 130 pcf heel goes OVER (1.10). The heel runs under the apron pad's inner
  half, which halves the pad's surcharge on W-SG-S (27.52 plf).

- **`W-SG-W1`+`W2` are ONE pour, and so are `E1`+`E2`** — one 12" section, one form height,
  placement 2. They are two elements because the restraint condition changes at `N-SG-MW` /
  `N-SG-ME`: braced top-and-bottom north, R404.4 base-restrained south. **The steel does not
  change (2026-11-24, free body §15n):** W1/E1 take `_RET_STEM_STEEL`, #5 @ 10" hooked into the
  footing mat and #4 @ 16" each face. The old `#6 @ 38"` started 3" above the base, so nothing
  crossed the joint `column_support`'s cantilever row credited (now 0.218); the stem
  horizontals also took the winter side-run row 0.998 → 0.272.

- **One footing type in the court, `COURT_FOOTING_12`** (was `RETAINING_FOOTING_96` +
  `PORCH_FOOTING_84`). Identical stacks — 12" of EXPOSED_MIX — split on a width an Assembly
  does not carry, and the porch card declared **13"** where every strip is built at 12". The
  merge removed the lie and a row off the S-100 FOUNDATION SCHEDULE.

- **The court's four 12" cast rounds (the balcony corners) are `SUNKEN_GARDEN_COLUMN_12`**,
  which names `concrete=EXPOSED_MIX` (corner φM_n 24,700 lb-ft, notes/balcony_moment_columns.md
  §4). The two porch centre columns that also used it retired on 2026-09-22.

- **One excavation plane, strut included**: `FB-SG-ARCH`'s undercut derives to 42", the
  footings' own, so all six beds bottom on `_SG_WALL_BED_BOTTOM` with the drywell's top and
  the strut bottoms with the footings.

- **Three placements, not four**, and the order is on the drawing (`AN-SG-PLACEMENTS`):
  footings + the `W-SG-ARCH` strut in one placement (the loop closes here); then all five
  walls + `W-SG-BRKBM` at one form height (house basement wall poured, cured and surveyed
  FIRST — every break blockout is set against it); then the rim slab with the four corner columns. `AN-SG-MIX` permits EXPOSED_MIX for the
  whole court so it comes off one ticket — **do not retype PIER_BASE_12**, it is shared with
  the north entry. `AN-SG-COLDWEATHER` puts a hard 1 November milestone on placement 3.

- **`_veneer_beam_bottom` stays held** at -120 3/16", not flush with the slab underside.
  Since 2026-10-10 the reason is **bearing**: that bottom is what puts the beam's ends inside
  `FT-SG-W1`/`E1`'s toes and makes it an 11'-0" span (veneer note §6j). Raise it to the slab
  underside and the beam sits on a 7" lip, the span is 17'-0" again, and the torsion cage
  comes back. (Until 2026-09-22 the reason was Table 9.3.1.1's L/16; until 2026-10-10 it was
  the ℓ/600 row at 17'-0".)

- `FT-B-S2`/`S3` cover below `SL-SG-FLOOR` is 8".

- `plan/site.py`'s two garden spot elevations are -9'-1 7/16"; they are a structural input,
  not drafting annotation — `engineering/ground.wind_ground_ft` takes the lowest
  ground within 30 ft and these two set it (h 22.7', q_h 18.6 psf, wind base moment 1,385 lb-ft; the
  2,502 lb-ft guard case still governs). Move them only alongside
  `notes/balcony_moment_columns.md` and `test_pier_calcs`'s schedule.

- `space_summary`'s interior-hole filter is an area-overlap test, not a single
  representative-point containment check — a floor spanning two bays (as `W-SG-ARCH` splits
  this court) needs both bays counted.

- **All five court walls top out on the porch datum. One form height.** `SPEC.
  retaining_top_ft` is `porch_top_ft` since 2026-09-10, not `(site_grade_in + 36)/12` — the
  36" was recorded as a MAXIMUM when the owner's call was a band (around 36" out of the
  yard, up to about 48", because the wall may be read as a guard). The exposure is a RESULT
  now: `RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN` is 40" against the -3'-4" yard
  `plan/site.py` authors, pinned by `test_retaining_court`. Keep the terrace name separate
  from the porch-floor name so a future divergence is a one-line change.
  - It doubles as `params/raised_garden.py`'s `RETAINING_WALL_TOP_FT` apron TOP, with
    BASE = TOP - drop_ft — moving one moves both. **`drop_ft` is 4'-0" now, six whole 8"
    Allan Block AB courses**, which buries the apron's base course 8" in the authored yard; at 3'-0" off
    the new top it would have stood 4" in the air, the same negative embedment as before
    arrived at the other way. Nothing grades a freestanding wall's base against the ground
    plane, so a wrong constant here goes to 0 FAIL (→ DESIGN-LOG.md, "Sunken garden court").
  - **The apron's `unbalanced_fill` is the DIFFERENTIAL (3'-4"), never `drop_ft`.** It
    tracks `RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN`: the terrace stands that far above the
    yard and below the yard both faces are in the same ground. Writing the 4'-0" run there
    hits IRC R404.1.1's 48" threshold exactly and sends five segmental landscape walls into
    an R404.4 cantilever analysis they have no footing for — five UNKNOWNs, and the wrong
    model of the wall. It is the differential at THAT leg: the two balcony returns face the
    north bench (−3'-0"/−3'-1"), so they author 36"/37", not 40". Fill that overtops the wall
    makes the record INCOMPLETE (`notes/raised_garden_srw.md` §4).
  - **The unit is Allan Block AB Stones, 12° setback, on 12" of AB wall rock (owner,
    2026-09-21), and all five `tiered_retaining/W-RG-*` pass**: sliding 1.54 / 1.81,
    overturning 2.02 at both ends of the soil band (`notes/raised_garden_srw.md` §3b). AB
    Classic (6°) was OVER at 1.38 / 1.44. Same 8×12×18, 75 lb unit — only the setback moved.
    **Loose-end sliding is 2.5% clear and rests on the rock at AB's 36°** (1.47 at 34°, 1.30
    with none): specify AB's clean wall rock, not generic crushed stone. The 12° lean puts
    the top course 10" back toward the court; the model draws it plumb.

- `W-SG-W1`/`E1` bottom on `_wall_bottom` like every other wall. IRC Table R404.1.2(8)'s 10'-0" row still passes at 9'-1 7/16".

- `FO-SG-TOE-N-W`/`-N-E` void the rim over them, as `W`/`E`/`S` do over the other three toes.
  `FO-SG-TOE-W`/`-E` are cut to `_y_ax_mid`. **The invariant to hold**: the net rim polygon's
  intersection with every `FT-SG-*` footprint must be 0.000 sf — `structural.concrete_
  interference` only grades ISOLATED pours and will not catch a re-lap.

- **No drywell (2026-09-22).** `DRW-SG-MAIN` and `FD-SG-LEAD-W`/`-E` are retired (uids
  SGDR01AAAA, SGFD03AAAA, SGFD04AAAA spent). The court's soakaway is a 12" flood course of
  the same #57 under the drained 42" of `FB-SG-W2`/`E2`/`S`/`ARCH`
  (`FootingBedding.soakaway_depth`); `z0_m` stays the drained bottom frost reads and the
  course is never frost section. W1/E1 stay 42"-only and hand their water to W2/E2 through
  the stone (`FootingBedding.discharge_ref`) — one body of six beds, flood water ~10' off the
  basement. **No court bed runs a pipe (2026-09-23)**: the open-graded stone is the drain, and
  `structural.frost_depth` reads the ASCE 32 "well-drained" half off that continuity
  (`drainage_evidence`), so a bed that loses it loses its frost credit.

- **The dig has two planes:** drained sections all bottom at `_SG_WALL_BED_BOTTOM`
  (-13'-7 7/16" = `SOAKAWAY_TOP`), the four soakaway beds at `_SG_SOAKAWAY_BOTTOM`
  (-14'-7 7/16"); the step is at y = -11'-0". `FB-SG-ARCH` is 36" wide so `AD-SG-COURT`'s
  riser drops into the 12" strip north of the beam.

- **Relief is at `FB-SG-W1`, -127 7/16" (2026-09-23).** `FD-SG-OVERFLOW` is a short level
  trench on W1's west heel (x 7'-0") across the closure joint into FB-B-S1's bedding; the
  centre-line trench and its grade-beam sleeve are retired. **It is NOT one invert**: court and
  pit share overflow through the house footing tile (bed floor -124 7/16", pit inlet -123
  7/16"), so `SM-B-RADON` relieves at its inlet and the tile surcharges 3-4" first. That lip is
  36" inside the drained section — the frost section floods before relief;
  `drainage.soakaway_storage` says so as an UNKNOWN, **accepted by the owner (2026-09-26)**:
  storage passes on volume, and a dedicated pit-to-court pipe is the one-invert fix if it is
  ever wanted.

- **`SM-B-RADON` is in the NW corner at (2'-2 1/2", 33'-9 1/2") (2026-11-05)**, ~1/2" off the
  25" FT-B-W1 and FT-B-N4 and outside both pours. `mep.pit_footing_clearance` is an INTEGRITY clash (the pit
  may not cut footing concrete), not UPC 314.1's trench line. The pit voids `SL-B-FLOOR` and
  the W1/N4 tile runs into it (subp. 4.E). Both lines rise out of its lid:
  `PR-B-RADON-LEG` to the radon riser's foot, and `PR-B-SUMP-DISCH` at x=2'-8 5/16" (between
  DU-ERV-EA's and DU-ERV-OA's risers), north through W-B-N4 in `SP-B-N4-SUMP` 1'-2" above
  grade, west along the foundation face into `TR-RF-LEADER-W`'s extension riser.
  `CO-B-SEWER` moved to (3'-6", 34'-0") with the main drain's jog, out of the pit's way.
  `RG-W-BASIN` also takes pumped water (a `rain_garden_capacity` UNKNOWN); the pump's
  `check_valve`/`freeze_relief` are graded by `drainage.pump_discharge`.

- `Dowel` z is derived off the shared 8" footing-to-footing joint face (mid-way through it);
  the foam block matches that 8". **Nothing in the engine grades a `Dowel` against the two
  footings it names** — check both footing tops/bottoms by hand after any elevation change.

- **The court is 26'-0" x 17'-0" clear (19'-0" until 2026-09-22) and there is a structural floor at 22'-6 3/8".**
  Shortening it removes base friction from the capacity and **nothing** from the demand: the
  E-W thrusts cancel identically, so the resultant is the south wall's alone and the south
  wall is the court's WIDTH. Court length is not the cheap lever it looks like — about $700
  to $1,300 a foot, against ~0.07 of system FS per foot, and **3'-5"** of it is left.
  **Re-derive that floor, never quote it**: it is `run = 56,210 x 1.50 / F` with
  `run = 2(L - 9.6667) + 18` (free body §12), so it moves with the strip width, the apron's
  surcharge and the court's width. It was 22'-10" before FT-SG-S's toe grew (§12a), 24'-6"
  at the 19'-0" court, 23'-3" at 8'-0", and 23'-11" before the surcharge (2026-09-20).

- Current stem/toe state: system FS **1.735** (d/c 0.865), stem flexure **0.866** (governs, by 0.001), toe
  flexure **0.72** on W2/E2 and **0.74** on S (§12a), heel flexure **0.81** / **0.83** and heel
  shear **0.58** / **0.68** (W2, E2 / S, at 130 pcf soil), stem length **9.1198'**. **The raised-garden
  apron's bearing is in every one of those** (2026-09-20, `engineering/tier_surcharge.py`,
  free body §4c): +69 plf of thrust per wall, NET of the soil the block displaces — taken
  gross the loop read **1.46 and did not clear** at the 19'-0" court, so netting is a
  load-bearing argument.
  **The stem is `#5 @ 10"` since 2026-11-02** (owner took §6's margin; free body §6c, −266 lb
  HDG #5). Two-way plate action would allow `#5 @ 18"` and is NOT adopted (`plans/TODO.md`).
  **It is `#5`, not `#6 @ 10"` (2026-09-17)**:
  the vertical runs continuous on a 90° foot on the footing mat, 7.875" is available, and
  ACI 318-19 §25.4.3.1(a) ldh is 9.35" for a #6, 7.11" for a #5 (free body §6b).

- **FT-SG-S is 8'-10": a 4'-4" toe with a `#5 @ 9"` bottom-x mat (2026-09-22,
  `SPEC.south_toe_extension_in`, free body §12a) and a 3'-6" heel with a `#5 @ 9"` top-x
  (2026-11-24, §15n)**: the toe squares the planted field to 11'-0" (121 sf) and paves the
  strip W-SG-S shades; at `#5 @ 12"` the toe read 0.98. Its closure board needs none of this: `TB-SG-*` sit on W1/E1 only.

- **FT-SG-S owns the two south corners (2026-10-10, free body §12b).** It runs out to out of
  the side strips, 25'-0", and `FT-SG-W2`/`E2` stop on its toe line (`_EXTENSIONS`, derived
  from the strips' reach). Before that, each corner square had no footing, and the toe overlap
  was billed twice. Its E-W steel is the side strips' transverse mat carried round the corner:
  **`bottom-y` #5 @ 12" straight, out to out, and `top-y` #5 @ 12" with `zone` 6'-6" at each
  end, over the heels only** (`BarSpec.zone` on a mat role, 2026-10-11). There is no top
  layer across the middle: nothing puts top tension there, and the court's E-W tension rides
  W-SG-S's horizontals (§11m.2). Do not "complete" it to wall to wall; that was 134 lb of
  nothing.

- **The other four court strips are 7'-0" x 1'-0" CENTRED on the wall axis, zero offset, with a
  `#5 @ 12"` mat (2026-09-10).** They were 96" with a 6" court-side offset for one revision
  and the 96" was a fossil: §3 widened the strip because the resultant fell outside the
  kern, which was true at `H` 11.3698' and is not at 10.1198' (e 0.800' against a kern of
  1.167', a 31% margin). **The outboard edge does not move either way** — 96/24 − 6/12 and
  84/24 are both 3.5' — which is what `params/raised_garden.py`'s 3'-0" apron clear needs.
  The whole 12" comes off the TOE, so the planted field GREW 147 → 160 sf as the court got
  shorter. **Never cut the heel**: a foot of toe costs 0.05 of system FS, a foot of heel
  0.21, for the same yard of concrete.

- **The mat and the width are one decision.** Narrowing removed 22% of the toe moment, which
  is what lets `#5 @ 12"` read 0.70 where it read 0.90 at 8'-0". `#4 @ 12"` is NOT the next
  step down: it fails flexure and falls under ACI 318-19 §7.6.1.1's `0.0018 Ag = 0.259`.
  FT-SG-W1/E1 keep the mat they gained — their 3'-0" plain HEEL is Mu 8,303 against a plain
  12" strip's 3,536, **d/c 2.35**, and nothing in the engine grades a footing's own flexure
  except on the retaining set. Rebar 4,828 → 3,515 lb; the ratio 31.6 → 23.8 lb/cy, and
  **that sag is a bar-size cut, not a hidden row** (a bar size removes steel and no
  concrete). `SPEC.footing_width_in` is the one width and `_RETAINING_FOOTING_WIDTH_IN`
  reads it — there is no second 84 meaning something else.

- **THE CLOSURE BOARD IS THE JOINT, AND THE JOINT IS THE FOOTING.** `foam_length` reads
  `_RETAINING_FOOTING_WIDTH_IN` and the block is centred on the FOOTING, not the wall axis.
  The two coincide at a zero offset; they did not while the strips carried a 6" inboard
  offset, when a board on the axis hung 6" past one end and left 6" of bare
  footing-to-footing concrete at the other. Keep the expression, not the coincidence.

- **TWO thermal-break products and THREE thicknesses, and every one is stated in the model
  (basis 7, 2026-09-22; free body §11j).** The COURT's boards are ASTM C578 Type X XPS at
  15 psi (`THERMAL_BREAK_PSI`): `THERMAL_BREAK_IN` 2.5" on the four closure boards,
  `VENEER_BEAM_BREAK_IN` 2" on the beam's. The HOUSE SLAB's perimeter break is a second
  product — **FOAMULAR NGX 1000, Type V, 100 psi, E 3,700 published, 1.5"** (basis 8, §11k;
  1000 is not made 1") — carried on `SlabThermalBreak` itself
  (`params/foundations.SLAB_EDGE_BREAK`, spelled out again in `plan/storeys/basement.py`
  because an editable file cannot import `params/`). The garage slab's edge carries no court
  thrust and keeps its 1" FOAMULAR 400 (`GARAGE_SLAB_EDGE_BREAK`). No Type X sheet publishes E: the
  court boards' 525 psi is an ESTIMATE (`modulus_estimated`) and every record carries a
  sensitivity note on it.

- **NO BOARD IS A FORM FACE (`IsolationBoard.formed_and_stripped`), and that is what opened
  the draft permit print.** Each court face is cast against a greased, pull-rodded blockout
  of the board's thickness, stripped, and the board set into the slot afterwards. What that
  removes is the pour lock-in — 54,105 lb, of which the veneer beam's board alone was
  **41,162 (76%)**; the beam's board is a `Layer` and names no product or sequence of its
  own, so it INHERITS both from the authored boards on its loop. `thermal_break_transfer`
  grades all five items OK through the house's lateral path in `SL-B-FLOOR`. Since basis 9
  (§11l) every board carries 1/2" of closed-cell EPDM sponge (`CompliantLayer`, D1056, 3.5 psi
  MAX at 25%; the beam's layer inherits it) and is graded AT that cap: T 28,807 lb, stems'
  floor line 0.786 governing, slab-edge 1/3 rule 0.469, global sliding 0.348 — and no row moves
  across the estimated E band. The spec must stay <= 3.5 psi (a 5 psi 2A1 puts the floor line
  at 1.12). Deepening W-SG-BRKBM into a soil key was weighed and rejected (§11l: soil ~8x softer
  than the boards at 0.05", its wedge is the house's own bearing soil).
  The five `preferences.toml` suppressions are deleted.
  **§11m (2026-09-23) grades what basis 9 took rigid or left out**, on every item: `FT-B-S1..S4`
  as a PLAIN beam in plan on the slab break's bed (flexure 0.547, shear 0.207, the break's PEAK
  stress on the 1/3 rule 0.680 — governing on the footing and beam items; no strut bears, and the x = 18'
  line is no strut while `D-B-GYM` gaps it), and the court's WINTER contraction (0.571 on the
  6 #4 of `FT-SG-W1`/`E1`). **No bar crosses the W1|W2 or E1|E2 element joint** (each element's
  bars stop at its own end cover): it holds as one pour, 0.208 plain; a construction joint
  there needs bars lapped through. Uncapped, the peak row reads 1.384 — the cap carries it too.
  - The statement is a FIELD SEQUENCE the model cannot enforce: `AN-SG-BLOCKOUTS` is the
    drawing's copy, `tasks.toml` sets the boards on the WALLS visit's `boards` checkpoint
    (not the footings' forms), and `inspections.toml`'s owner hold
    `break_blockouts_stripped` is the walk. Drop the flag and the edge goes 1.553 even on
    FOAMULAR 400; leave the flag and drop the slab edge's stated grade and it reads
    **1.966** at the C578 Type X floor. Neither decision closes the item alone.
  - The slab-edge board's own sheet holds a DEAD load to 1/3 of its rating, and since basis 8
    that rule is a **graded row** (FOAMULAR 400 read 2.21; 1000 reads 0.885). The old
    creep-relieves-an-imposed-deformation exemption is retired. Uncapped it went over at ~x1.2
    of the ESTIMATED E; capped (basis 9) it is 0.469 flat, and FOAMULAR 400 would read 1.173.
  - The unstated-grade fallback is a conservative FLOOR, never an open input: an ungraded row
    can never read OVER, which is how the 4.14 stayed visible through basis 6.

- **The break cannot go on one purchase order today** — the two closure blocks bill by VOLUME
  into concrete, the beam's board by AREA into insulation, and the slab edge bills NOTHING at
  all (`perimeter_thermal_break` never reaches `takeoff/`) — so `test_catlin_contract_m3`
  pins every site against the constants. A comment is not a guard; the retaining top's spot
  elevations proved that.

- **Nothing crosses the break (2026-09-21, basis 5).** The 24 GFRP dowels are deleted; the
  closure boards are four `IsolationBoard`s (`TB-SG-*`), so a board no longer needs bars to
  exist. Nothing holds a board and nothing needs to: since basis 7 no board is in a pour at
  all (sequencing trap 2 in `params/sunken_garden.py`).

- **Do not merge the two closure blocks.** Per end it is already one continuous board on
  one plane; two objects only because the joint is T-shaped in elevation. Widening the
  upper one buys foam standing in backfill, and destroys the property that makes it work —
  the narrow block lands flush with both faces of the 12" pour, which is what makes its slot
  a blockout the form can hold and strip.

- **`SG_VENEER_BEAM_14`'s layer order is load-bearing for a fire check.** `code.R316_4`
  reads the innermost layer as facing a room; reversed, a bare 2" of XPS fails it. The
  tuple order is now pinned as well as the faces, so a sign flip and a tuple flip cannot
  cancel into a drawing that looks right.

- **Every wall-to-house joint here needs one continuous 2.5" XPS board, house-footing-underside
  to porch-wall-top, and nothing checks that continuity** — verify by hand after any footing
  or wall-top move. Three sequencing traps are written into `params/sunken_garden.py` above
  the boards: the butt joint lands on the court floor plane (lap the upper board); no board
  has a positive tie any more (adhere/pin and brace every one); and the beam's board depends
  on the FT-B-S2/S3 toe trim, which is a HOLD POINT before the house footing pour.

- **The brick is a switch, and five other things ride on it** (variant `court-face-brick`). With
  `W-B-BRICK` come `W-SG-BRKBM`, that beam's isolation board, an engineered masonry-anchor item
  no prescriptive table reaches, the weeps, two soft joints and a slab void; on the LP default
  none of them exists. Keep both sides live: anything edited on one side of
  `OPTION.has_brick_face` gets a look on the other, and `tasks.toml` cannot branch, so the
  note's switch-back recipe lists its lines.
  - Stem blocks and footing blocks are sized by different rules and must stay that way: a
    stem block derives as `max(row_span + 8*dia, 12")` off the bar row (right for a 12" wall
    end); a footing block is `Dowel.foam_length` (default derives the old way) because it
    must span the full width of the footing-to-footing joint, not the bar row.
  - All four south strips (S1-S4) sit on one face at -4"; `_TOE_TRIMMED` is empty and
    `_SOUTH_TOE_TRIM` is superseded.
  - The beam's own isolation board (2" XPS across 4" bedding stone, at `W-SG-BRKBM`'s north
    face, -10") is a separate detail from the wall-joint boards above and is unaffected by
    them — it isolates the veneer pour from the house pour, not the wall.
  - All four footings read "8" below SL-SG-FLOOR" on the R403.3 frost branch (not the ~86"
    `sheltered_by` answer) — re-check this after any footing move, since moving a footing
    north is exactly how a frost check buys a false pass.
  - `test_the_veneer_beam_isolates_the_house_footing` pins the 84" board, full 8" depth, and
    zero plan lap against every house strip.
  - `prices.toml`'s `thermal_break` row bills the four closure boards (2.5" Type X XPS) — the
    four boards are not the same size, so check totals against SF, never against
    count. (The two footing boards went 84" → 96" → 84" on 2026-09-10, with the strips.)
  - **FLAGGED FOR THE ENGINEER, NOT TAKEN: trimming the wall beddings' surplus stone.**
    Worth $835-1,250 and the only four-figure item in the simplification pass, and the one
    that touches a load-bearing claim. It collides with the drywell top, with a 5"
    clearance the model already flags as the one to watch, and with the μ = 0.35 friction
    argument that carries the ENTIRE sliding margin (`notes/sunken_garden_court_free_body.md`
    §5 — at μ = 0.25 the court is at FS 1.16 against 1.50). Do not take it on a takeoff
    reading.

- **`W-B-BRICK` (variant `court-face-brick`) is one flat field of unglazed `brown-brick` (`#a07c5c`)**, ASTM C216 Grade SW,
  full height (plinth to top), **112.5 SF** (18'-8" x 94 7/16" = 146.9 SF gross, less
  `AO-B-BRICK-WIN` 1.94 and `AO-B-BRICK-DOOR` 32.5), one BOM row
  `BASEMENT_BRICK_VENEER:brown-brick`. The 129.2 SF this line and `prices.toml` used to claim was
  stale and is reconciled (2026-09-13); no dollar moved.
  - **It stays BARE brown ON PURPOSE, and it is the one court surface that does.** Every other
    interior face of this court is washed white; this wall is the deliberate colour accent
    against them. Do not "finish the job" by washing it.
  - **`brown-brick` is the only brick blend in the house since 2026-09-13** and carries a live
    per-material row under **two** assembly keys — this one and
    `FIREPLACE_BRICK_WYTHE:brown-brick`. The fireplace surround was `white-brick` and is now this
    blend, washed white. `[basis_notes] wall_structure`'s old "one live per-material row"
    phrasing is amended accordingly.
  Glazed brick is unsuitable here: [BIA Tech Note 13](https://www.gobrick.com/media/file/13-ceramic-glazed-brick-exterior-walls.pdf)
  says not to use it where it can saturate, and this court is a rain sump with walls.
  - **Do not delete** `glazed-green-brick`, `glazed-lapis-brick`, `glazed-gold-brick` from the
    catalog, or their `MasonryStyle`s in `ui/src/three/materials.ts` — none is referenced now, but a
    scheme revert needs both intact (the colour itself is authored on the `Material`). Their `prices.toml` rows are commented
    out, not removed, for the same reason.
  - `BROWN_BRICK_STYLE.jitterHSL = [0.008, 0.035, 0.09]` — deliberately between a glaze's
    near-zero and `BRICK_STYLE`'s `[0.02, 0.08, 0.16]`; either extreme misreads on a 129 SF
    unglazed field (→ DESIGN-LOG.md, "Sunken garden court"). Mortar is `#cfc8ba` (tan).
  - **`haus render` cannot judge this material** — its CLI emitters carry only the flat
    de-jittered `_FINISH_BASE` hex, and `--view elevation` emits east/west while this wall
    faces south. Judge jitter/albedo in the headless viewer, or compute the extremes directly:
    `new THREE.Color(base).offsetHSL(±j[0]/2, ±j[1]/2, ±j[2]/2)`.
  - The wythe is one plain full-height STRUCTURE layer — no `slot`, no `extent`. It must stay
    a STRUCTURE layer, not CLADDING, or `integrity.assembly_layers` finds none (same
    precedent as `RETAINING_BLOCK_12`). `Layer.slot` itself is still live and is exercised by
    the synthetic fixture in `packages/engine/tests/test_emitter_band_parity.py`, not by
    catlin.
  - Rate is `$19-30/SF` (scaffold-inclusive, for the full 8'-5" field) — do not reuse the old
    `$15-28/SF` no-scaffold rate.
  - `AO-B-BRICK-DOOR` reveal height is 80" (headroom is measured at the crown); `AO-B-BRICK-WIN` reveal height is 20". Neither opening is a daylight or egress
    subject; reveal overlap onto the opening is deliberate.
  - **A reveal must stay concentric with the opening it reveals** — width and position are
    not free, only height is. Edit a reveal and its opening together.
    `integrity.reveal_concentric` grades every rough opening with a wall behind it against the
    nearest door/window in that wall, at 1" tolerance; `test_catlin_contract_m3` pins both
    pairs.
  - Both arched reveals are a voussoir ring (`ui/src/three/builders/archRing.ts`), one header
    deep (3 5/8"), 3/16" proud each face. Door extrados crowns at 81 5/8", window's at
    52 5/8". **Viewer-only** — an exported `.glb` still shows a plain spandrel.

## Guide text pruned 2026-12-25: guide/ventilation.md

As it stood before the guide was cut to live rules. History, not instruction.

### Ventilation, ducts and soffits

- **Holes through floor members are graded (decision #117).** Every TJI 230 crossing reads ESR-1153
  Table A (`typehaus/library/joists.py`): drilled hole = OD + 1/4", edge to support face >= 6"/12"/18"/24"
  by size, 2 x the larger hole clear between holes. The attic vents are one lane set (suite x=7'-6",
  WC 8'-1.8", BATH1 on x=3'-4"; a cut end's face is its plate or beam edge, 117.25"); move one and re-grade all three (`notes/framing_bore_limits.md` §11).

- **ERV: Broan B210E75RT, home-run distribution in STANDARD PARTS** (`plan/mep_erv_l1.py`).
  Redesigned 2026-09-12 (BLD-08): the topology did not change, what it is built from did.
  - **A ceiling valve takes its run's end on a derived stock elbow; a run ends level >= 2" over
    the collar** (`resolve/terminal_drops.py`, 2026-11-10). Under the stamped elbow's 6" it is
    `mep.fitting_pattern` UNKNOWN unless the run names that vertex in `adjustable_elbows`
    (the 4.75" adjustable; STUDY, notes §10.16); a collar mid-run or under the run FAILs `mep.duct_connectivity`.
  - **No proprietary tube anywhere.** The 160 mm/75 mm radial manifold and its semi-rigid
    tube had three US sellers and no Minnesota dealer, and the owner's decision is not to
    buy one. Every radial is **4" galvanized snap-lock** (`material="galvanized"`), every
    trunk and riser **6"/8" galvanized**, every terminal a **100 mm steel disc valve** on a 4"
    collar (125 mm on `REG-B-SUP2`; both basement supplies are sidewall valves since
    2026-11-10; 2 1/4x10 aluminium grilles in the five floors; one white
    family with System 1's aluminium since 2026-10-31, `notes/air_distribution_products.md`,
    types in `plan/air_terminal_types.py`), and every manifold a **fabricated galvanized plenum** — 8" inlet
    collar, N x 4" start collars each with a butterfly damper, mastic-sealed — from any
    sheet-metal shop, exactly as `EQ-T-ERV-MIXING-BOX` already is. Tags did not change
    (`EQ-T-ERV-MANIFOLD-6/-6-EXH/-10`); five `type_ref`s, the price rows and the goldens key
    on them. **4" and not 3" is a CATALOGUE decision, not a pressure one**: 3" pipe and
    collars are stocked but 3" dampers and grilles are a thin Amazon-grade catalogue.
  - **The fan curve is typed data now, and it closes the buildability study open question
    3.** `EQ-T-BROAN-B210E75RT.fan_curve` carries all ten published points (214 cfm @ 0.1"
    w.g. down to 176 @ 1.2") plus `fan_curve_max_static_in_wg=1.3` — a HARD CEILING above
    which the core deforms, a different statement from the curve's last point. The old
    "0.2" vs 0.4"" argument was never a disagreement: they are two stations on one curve.
    **`ventilation_cfm` stays 210** and it is a design INTENT, not a promise the curve can
    keep — no real duct system lands under 0.2" w.g. The number that governs is MN 1322
    R403.5's **203.0** (4,900 sf CFA).
  - **Three new checks.** `mep.erv_static_budget` (ADVISORY) computes Darcy-Weisbach/Colebrook
    over the whole system and reads the curve at it: **0.428" w.g. worst path, 204.6 cfm
    delivered** (2026-11-10, §10.15; §10.10: die-stamped elbows at C 0.22, the BD8 dropped,
    the `DuctStandard` port kits counted), on the SUPPLY side; extract 0.417. It
    counts the two 8" hoods now (RenewAire FA8, 23.3 / 22.7 Pa), which it never did, and the
    valves' published curves; the risers carry their real flows (164/150 cfm) and the basement
    plenums read their 6" trunk collar at 210. **204.6 clears R403.5's 203.0 by 1.6 cfm**,
    inside the chart-reading error, so commissioning still closes it; the 10" hood is the
    margin option (`notes/erv_static_budget.md` §10). It reports the 6 cfm against the 210
    design rate as UNKNOWN, never a FAIL — whether 204.6 is ENOUGH is
    `code.N1103_6_whole_house_ventilation`'s question, and it grades this figure.
    **The extract side was authored at 265 cfm against a 210 cfm machine
    until 2026-09-15** — summed per plenum and never per side, which is why nothing caught it.
    The governing side swapped three times that day: rebalancing took the worst path off
    DU-M-ERV-R-PLANT and the static 0.459 -> 0.417; `DU-ERV-EA` at 8" took extract to 0.355
    and handed the lead to supply at 0.406; moving both hoods to the NORTH face let
    `DU-ERV-OA` go to 8" as well (0.132 -> 0.032) and handed it back to extract at 0.350.
    `mep.erv_manifold_ports` (INTEGRITY, **blocks**) grades the "10 of 10" prose.
    `mep.room_heat_source` (ADVISORY) is the radiant arithmetic. Oracles:
    `notes/erv_static_budget.md`, `notes/room_heat_loss_baths.md`.
  - **`DuctProductType` is keyed exactly like `prices.toml`'s `[ducts]`** — the
    (material, nominal diameter) pair — so a run that prices as 4" galvanized cannot resist
    as something else. The engine owns the physics; the house owns the ASHRAE roughness and
    bend coefficients, on the row. A run whose pair names no row is UNKNOWN by that pair,
    never given a default epsilon.
  - **Broan's manual asks for an 8" trunk above 200 cfm with long runs, and this house now
    obeys it in full.** Both outdoor legs went to 8" on 2026-09-15. `DU-ERV-EA` first
    (0.167 -> 0.044), which bought almost nothing because supply took over as the governing
    side within a hundredth of an inch; then `DU-ERV-OA` (0.132 -> 0.032), which had been
    blocked on GEOMETRY rather than money — at its old chase station an 8" envelope overran
    the shaft's east face by an inch — until its hood moved to the north wall and its riser
    left the chase. **`notes/erv_static_budget.md` §7 is now spent.** The only large term
    left anywhere is `DU-ERV-RISER-EXH` at 0.189, 58% of the governing column on its own.
    The extract elbow audit that gap used to fund is SPENT (D3); at 0.005 in. between the
    two columns, the next real move has to take both down together.
    §8 is the commissioning spec, and its real point is that an ordinary flow hood reads
    25-30% low below 150 cfm: a **TSI Alnor LoFlo-class** instrument is required equipment.
  - **THE BASEMENT IS FOUR CORRIDORS AND TWO 36" PLENUMS (D3, 2026-09-19).** The six
    basement radials used to leave their plenums' centre points at one flat 7'-6" and run
    straight through the drain field: 23 reported interpenetrations and three stud bores,
    two of them in a BEARING wall. What replaces it:
    - **The plenums are house-local** (`EQ-T-ERV-PLENUM-B-SUP/-EXH`), each a 6" trunk, a 6"
      riser and two 4" collars on stations that are its shop drawing. Since the ERV moved to
      the sink (2026-11-21, §10.31) MAN-SUP is 20" and straight over the supply port (the trunk
      is a vertical drop); MAN-EXH is 36", south of DU-ERV-OA's row, the riser into its north
      face, its collars on the two ends.
    - **FS-M-WEST's bays are not available and never were.** Its I-joists span x, so its
      bays run east-west while every basement radial travels north-south. The band between
      the joists' underside and the top of the drain zone is 2 3/4".
    - **The corridors that ARE clear**, measured: SAUNA-EXH on x=1'-7" at
      82 1/4"; and the workshop's east strip south of the plenums — GYM on x=9'-0" at
      84" and PLAY on x=9'-6" at 83 1/8", BATH straight east over both at 89" (2026-11-21).
      Both chase risers come down the west band (x 2'-3"/2'-8") and turn east south of the
      outdoor rows, so nothing crosses OA or EA.
    - **Nothing crosses `ST-B2M` (2026-09-22).** The old "east chase" (belt at y=29'-6",
      then x=17'-0") was continuous only by passing over the flight, 1"-17" into R311.7.2's
      6'-8". `code.R311_7_2_stair_headroom` counts runs now and the router refuses the
      flight (`resolve/stair_headroom.py`). GYM goes through the workshop (y=17'-4
      3/4", W-B-HALL-W) to the hall's x=17'-0" lane; PLAY crosses the lobe (`routing=CHASE`,
      `SF-B-BATH` retired 2026-11-25), out of `W-B-BA-E`, north up the hall at x=16'-9" to y=20'-6",
      then east into `W-B-CN2`'s 240"-256" stud bay to `REG-B-SUP2`, a sidewall valve on the
      theater face (2026-11-10); GYM runs over the bath's ceiling cavity
      to `REG-B-SUP1` in `W-B-CS3`; BATH ends at a ceiling valve in the new bath (§10.32).
      Framed-wall crossings are clear stud bays or over a plate: nothing is bored or headed.
    - **East of x=18' everything rides `FS-M-NE`'s webs** (decision #112, no cast sleeves). The
      `W-B-N1` restraint blocking closes the four north bays (y 32'-36') at x=21'/27'/33', so
      `PR-B-KITCH-DRAIN` runs straight west in its own 34'-35' bay and **bores the 27' and 21'
      blocks** (2 1/2" at mid-depth, net section in the basis note §4; the engine grades it
      UNKNOWN, the fabricator's chart), then jogs 6 1/4" north on a 45 pair through the web
      opening at x=240" to cross the plate in the 35'-36' bay. No field cleanout and no
      theater ceiling panel (`CO-B-KITCH-FIELD` is gone). If the fabricator refuses the bores,
      the old route (south into the unblocked 31'-32' bay, west, back north at x=240", plus a
      ceiling access cleanout) is the fallback. The kitchen supply risers stand in the
      35'-36' bay and jog back to the old stops.
    - **PR-B-SAUNA-VENT shapes all of it.** It runs x=9'-0" from y=7'-9" (2026-11-25) to 34'-6", rising
      -20" to -15 1/2", so every east-west lane in the west half crosses it and the crossing
      elevation depends on where. That is why both sauna radials come east along y=1'-8 1/2"
      and y=3'-2", south of the vent's corner.
    - **The gym radial no longer crosses the gym** and `RM-B-GYM.exposed_services` says so.
  - **Sauna and gym radials.** `DU-B-ERV-R-SAUNA-EXH` is at **x=1'-7"** since
    2026-10-31 (`-SAUNA-SUP` left it 2026-11-11, a tee off GYM; `-BENCH` tees off `-EXH`) (out of the panels' NEC 110.26(E) dedicated space) and
    `DU-B-ERV-R-GYM` passes through `W-B-BT-W`'s stud bay into the bath's ceiling cavity;
    neither cuts anything. `stud_bore` reads a member shorter than two depths as UNKNOWN (§6a), so a hole
    in a short cripple no longer reads legal — passing BETWEEN cripples is still the thing to do.
  - **THE PLUMBING MOVED TOO (P1-P3, 2026-09-19), AND THREE NUMBERS ARE WORTH KEEPING.**
    The two basement vents stopped sharing the y=34'-6" line into the chase —
    `PR-B-BATH-VENT` drops 2 1/2" under and `PR-B-SAUNA-VENT` takes its rise EARLY, because
    **a vent must be graded to drain back (P3104.1) and no check in this engine reads that**,
    so a vent is one decision end to end and never a tier per crossing. The cold trunk's
    north-south lane moved x=5'-0" -> 4'-9", off `PR-M-S-BATH1-DRAIN`'s riser. And the
    same-band supply crossings step **UP, not down**: the cold band rides inside FS-M-WEST's
    I-joist web, whose window is -10 1/2"..-1 3/8", so two inches down puts a 1" copper's
    invert 7/8" into the bottom flange — the hot band hangs below the joists and has no such
    limit. **Every run-vs-run clash is closed since 2026-10-08** and `mep.run_interference` is
    unsuppressed, ratcheted at zero by `test_catlin_erv_clearance.py`. Three hot runs
    (`PR-A-HW-STUBATH`, `PR-B-HW-SUITE`, `PR-B-HW-KITCH`) wear a **1/2" fiberglass sleeve,
    R-3.1** (Owens Corning 722579; IECC R403.5.3 asks R-3), because a 1" jacket's 2.88" did not
    fit where they cross drains; do not "upgrade" them back to 1" without re-running the check.
  - **Three manifolds map to CAVITIES, not storeys.** Level 1 = basement ceiling, machine in
    RM-B-WORKSHOP. Level 2 = RM-M-MECH, feeding both main-storey CEILING grilles and
    second-storey FLOOR boots because both open into the one FS-S-WEST/EAST cavity. Level 3 =
    FS-ATTIC deck at the chase head. Moving a terminal between storeys is free; moving it
    between cavities is a new radial off a different manifold.
  - **Machine at (6'-8 7/16", 29'-10"), east of the dry-fire lane (2026-10-17; 3/16" west
    2026-10-29).** The case (x 68.04–92.84", y 347.5–368.5") sits east of the lane (x <= 68")
    and the workshop's open floor, 1 1/8" short of `W-B-ESS-S`; north of that is
    `EQ-B-ESS-BATT`'s 36" zone (y >= 378"), graded as a rectangle by `advisory.ess_clearance`.
    Moving it any further west puts it back in the lane. `DU-ERV-OA`/`-EA` cross the lane at
    78 1/2" AFF, wrapped bottoms over 72".
  - **The NW chase is the only riser and is full** (re-packed 2026-09-23): `DU-ERV-RISER-SUP`
    and `DU-ERV-RISER-EXH` (6", bare — house air, IECC R403.3) at y=33'-10.8", `DU-ERV-EA`
    (8", 1" vapour-sealed wrap) at (2'-0.6", 34'-9.5"), `VR-M-STACK` (3" vent, exits the
    north gable at 23'-8") and `VR-M-RADON` (3", at (11.4", 34'-11.1"), leaves at the second floor
    through `W-S-N3B`) and three conduits. The supply manifold's missing feed is blocked by
    the 2.7" gap between the EXH riser crown and EA's wrap, not by the radon. **No branch vent
    enters the chase any more** (2026-09-24): the main-floor vents rise up `W-S-SN2` into
    `PR-S-BATH1-VENT`, and every other vent ties onto the stack's attic jog or its riser.
    Nothing else goes in that chase.
  - **Every ERV riser through a deck stands in a drawn hole**: `FO-M-ERV-OA` (FS-M-MECH, the
    two ERV holes merged 2026-09-23), `FO-S-ERV-CHASE` and `FO-S-ERV-LAUNDRY` (FS-S-WEST),
    and `FO-A-ERV-CHASE`, `-HPFEED`, `-HPFEED-E`, `-BED3`, `-BED3-E`, `-BATH1` (FS-ATTIC);
    System 1's attic risers likewise (`FO-A-HP1-SUP`, `-RET`, `-SUITE-RET`, `-BED3-RET`). Each
    must also be listed in `FS-ATTIC.openings`. A hole inside one joist bay takes no framing; one that cuts a joist gets a
    header and trimmers bearing to bearing, and the joist maker's header table governs.
    `tests/test_catlin_erv_clearance.py` pins it.
  - **The two outdoor hoods are STACKED on the NORTH face** (moved off the west facade
    2026-09-15): `EQ-M-ERV-HOOD-OA` intake (3'-4", 37'-1 1/4") +5'-0" on `W-M-N3B`;
    `EQ-S-ERV-HOOD-EA` discharge (2'-0", 37'-1 1/4") +17'-0" on `W-S-N3B`, 12'-0" apart,
    exhaust over intake. The y is the CLADDING face (36'-7 1/4") plus half a 12" box — both
    hoods hang ON the panel and are entirely outdoors, which is why both carry `room=None`.
    - **They left the west face because each run had to sweep the chase to reach its hood**,
      and the two sweeps carried twelve measured interpenetrations between them — including
      `DU-ERV-EA`'s basement leg running INSIDE `PR-B-KITCH-DRAIN` for 4'-3". Both runs are
      now clear of every duct and pipe in the house and of each other.
    - **The intake is at +5'-0" and the extra foot is NEC 110.26, not snow.** `ED-M-HP3-DISC`
      is on this wall at (4'-4", +3'-6"); its working space is x 3'-1"..5'-7" and runs to the
      greater of 6'-6" above grade or the top of the equipment — the can is 9 1/2" tall, so
      +4'-3 1/2" governs and a 12" box centred on +4'-0" sat inside it.
    - The north face is crowded and the intake's station is what is LEFT: `EQ-M-HP3-OD`'s
      cabinet holds x 0'-0"..2'-10 3/8" with a 12" rear coil clearance, and `D-M-ENTRY`'s RO
      holds x 6'-4 5/8"..9'-6" (its derived Therma-Tru RO since 2026-10-29). x=3'-4" is also the only one of `W-M-N3B`'s four legal stud-module
      stations the duct can stand on — the other three are each inside a pipe.
    - Exhaust must stay the UPPER hood: `mep.erv_outdoor_terminals` measures 3-D distance and
      13' of rise alone clears its 10' rule (→ DESIGN-LOG.md, "Ventilation, ducts and
      soffits"). Neither hood may turn and travel inside the wall: an 8" duct in 2" of
      elastomeric is 12" OD against a 5 1/2" stud cavity, so each must be a straight
      through-wall penetration. `test_catlin_erv.py` pins this stack order.
    - **BOTH HOLES ARE MODELLED, AND THE DISCHARGE MOVED 8" TO GET ONE (2026-09-11).**
      `AO-M-ERV-OA` and `AO-S-ERV-EA` are 9" `RoughOpening`s — the bare 8" duct plus a foam
      annulus, the hood plate over it — each naming its duct in `penetration_for`, which keeps
      `mep.run_through_opening` from reporting the hole and makes `mep.duct_penetration_fit`
      grade the fit (bare OD + 1/4" annulus) instead. Before them an
      `Equipment` placeable resolved NO solid and the wall carried no void, so the hoods
      drew in no elevation, section or GLB and the cladding read unbroken across both ducts.
      A 9" RO lands wholly inside a bay, so it takes no header, jack or king; it does pack
      girt blocks at its jambs (+9 house-wide, `test_hardware_takeoff.py`).
    - **The discharge is at y=34'-0" because 34'-8" was `stud-001`.** W-S-W1B frames studs at
      400"/416"/430 3/4" and the duct sat dead on the middle one, boring a bearing 2x6 that
      R602.6 allows 2 1/5" of. y=34'-0" is the bay centre, 3 15/16" to each stud. **Only the
      HEAD moved**: carrying the whole leg south would have stood its riser 4 1/2" from
      `DU-ERV-OA`'s, two 6" ducts overlapping, so the run turns south 8" at +17'-0" inside
      the shaft and leaves the wall square.
    - **The intake cuts girt course 003 and that is accepted.** `AO-M-ERV-OA` clears both
      studs but z 44 11/16"..51 5/16" crosses the course at z 48"..51 1/2". A girt is a KDAT
      2x4 laid flat in free air carrying the panel's wind load into the blocks either side,
      not gravity — broken in one 14 1/2" bay with the curb screwed to the cut ends. The
      discharge cuts nothing, clearing every course by 5 3/16".
    - **The wall line has no bare metal (2026-10-31).** Both legs wear one 1" layer of AP
      Armaflex (R-4.2) end to end; the wrap stops in the stud bay, the sheathing annulus is
      low-expansion foam and the ccSPF wraps the duct outboard. `SP-M-ERV-OA-SEAL` /
      `SP-S-ERV-EA-SEAL` (`SleevePenetration.serves_duct`) model the seal and bill it as
      `wall-seal-8in`; the wrap solid stops at the sheathing (`resolve/duct_wrap.py`).
      Sequence and owner: `notes/air_distribution_products.md` §9.

- **A duct or machine inside a `Soffit` NAMES IT via `soffit_ref`, and the clear section is
  DERIVED — never author a clear width.** `mep.duct_soffit_occupancy` derives the cavity from
  the soffit's own drop, `FramingSpec` member, 5/8" lining, and a 2" hanger gap; an authored
  width is a second source of truth that drifts the first time framing changes. Current
  derived boxes: `SF-S-DUCT` 41 1/2" wide, drop 14 1/8" (clear section 37 1/4" x 12"), its
  north end on `W-S-CLN-S`'s hall face. `SF-S-HP1` (the air-handler box) retired 2026-11-11.
  **Three soffits were retired on 2026-09-13** — `SF-B-HALL`, `SF-B-GYM` and `SF-S-SUITE` —
  each one built only to satisfy `mep.run_in_finished_volume`, each replaced by a
  `Room.exposed_services` sentence on `RM-B-STAIR`, `RM-B-GYM` and `RM-S-SUITE` (the suite's
  dropped 2026-11-16: nothing hangs there any more). `SF-B-BATH` went with the old bath
  (2026-11-25): `DU-B-ERV-R-PLAY` crosses the heater niche as `routing=CHASE`.
  `DU-S-HP-SUITE` is `DuctRouting.EXPOSED` with an AUTHORED centreline (100 1/8"
  storey-relative), the bedroom side-collar idiom: without it `_derived_base_z` falls back to
  the storey datum. Since 2026-11-16 it is a 6" round that ENDS on the straight register box behind
  `REG-S-HP-SUITE` in W-S-C2B's cripple bay; the loft boot `REG-A-HP-WEST` (rotation 0) has its
  own run, `DU-S-HP-WEST-BOOT`, off the trunk's crown west along FS-ATTIC's y 160-176 bay.
  A run never passes through its own terminal.
  - **A box's LONG plan dimension is its axis; every occupant is measured ACROSS the other
    one.** Near-square soffits need this ordering chosen deliberately, or
    the check grades the trunk's travel as "width" and never compares lane to machine.
  - **A hatch through a soffit must be AUTHORED as `Soffit.openings` (`SoffitOpening`,
    `model/floors.py`)**, or `resolve/framing/soffit.py` never cuts the rungs it crosses —
    an unauthored `Furniture` access panel is invisible to `structural.member_interference`
    (placeables vs. members is untested), and the model asserts an unopenable panel at 0 FAIL.
    - A cut rung becomes **stubs** carrying the header, keyed `-004a`/`-004b`; an edge landing
      on a rail takes no header. `structural.soffit_opening` grades the header on deflection,
      oracled by `notes/soffit_rung_deflection.md`. Not a duct penetration — a duct leaves
      through a soffit's END (`along` clip); a hatch through a ladder rail is a different
      check.
  - **`CHASE` routing (a framed shaft not modeled as a `Soffit`) is a declared unchecked
    case** — do not rely on it for clearance.
  - **EVERY HEAT PUMP NOW CARRIES ITS PUBLISHED RATINGS TABLE, NOT TWO SCALARS** —
    `EquipmentType.heating_ratings` in `plan/equipment_types.py`, one `HeatPumpRating` row
    per outdoor temperature with a `basis` and a required `citation`, read at the site's
    design temperature by `takeoff/hvac.capacity_at` (decision #76). Rows are NEEP's ccASHP
    listing except the two at −15 °F, where this site designs and NEEP publishes nothing.
    **NEEP is the only public source with a MINIMUM column**, and the minimum is what
    `mep.heat_pump_turndown` grades: **System 1 modulates down to its load only below
    −6.1 °F and cycles above it**, which `mep.heating_capacity`'s +6,789 Btu/h margin cannot
    see. All of it is ADVISORY, not FAIL (decision #77). The whole case, the three tables and
    the owner's 2026-09-18 decisions are in `notes/heat_pump_turndown.md`.
  - **`EQ-T-GREE-FLEXX-ULTRA-24-AH`/`-OD` is the live heat-pump type for
    `EQ-S-HP1-AH`/`EQ-M-HP1-OD`, and its provenance is CLOSED (2026-09-12, BLD-08).** The
    `# TODO verify datasheet` that stood here is gone because the figure was verified, not
    because it was waived: **21,000 Btu/h at -15 F, COP 1.57**, read verbatim from Gree's
    `GREE_FLEXX_ULTRA_EXTENDED RATINGS_08272024`, model FXU24, 70 F return, **"MAX OUTPUT"
    band** (137% of the zone's 15,365 Btu/h block load, unaided — **the load figure was
    15,164 until the block-load correction of 2026-09-18, then 15,410 (136%) until WIN-A-S2/-S3
    went WT-1424 on 2026-09-23; neither the unit nor the argument moved, and `notes/block_load_basis.md` says what did**). NEEP ccASHP **id 504980**
    lists the unit as ENERGY STAR Cold Climate with a -22 F maximum of 18,000 Btu/h at
    **COP 1.36** — same capacity as Gree's own -22 F row, lower COP; quote NEEP's when a
    figure must be conservative.
    **AHRI 215213329 certifies SEER2/EER2/HSPF2 and the 47 F and 17 F points ONLY**, so the
    -15 F number is a manufacturer rating with no certificate behind it. Say so at plan
    review rather than pointing at the AHRI number.
    **Two misreads corrected in the same pass, neither changing the decision:** airflow is
    **760 cfm at 0.5" ESP (speed 3)** — 850 cfm is the only speed that reaches 1.0", and the
    "760 at 1.0"" this file carried was the wrong column; and the heat kit is a
    **field-installed accessory** (5/6/10 kW) the cabinet accepts, not factory-fitted — the
    interlock argument that drove the retype is untouched, because what the DUC24 lacked was
    the aux-heat TERMINAL and this cabinet has it.
    HSPF2 10.0. Depth is 18 1/8" (→ DESIGN-LOG.md, "Ventilation, ducts and soffits" for the
    two retypes this replaced).
    **Warranty stays an owner call**: 5 parts / 7 compressor standard, 10/10 only through a
    Gree Select Dealer with 60-day registration. Owner-supplied is NOT void, just not Select.
  - **A `# TODO verify datasheet` marker on any equipment type is not documentation debt —
    every clearance, lane, and velocity downstream of it is provisional** until the type is
    replaced with a verified one; re-check all of them when it is.
  - **System 1's air handler is on `RM-A-EAST-UNFIN`'s deck (2026-11-11)**; `SF-S-HP1` and
    the closet hatch retired, because no closet soffit gave the front-panel service zone
    (→ DESIGN-LOG.md, "System 1 moves to the attic"; `notes/flexx_ultra_geometry.md`).
    Horizontal, length east-west: return in at the east end, discharge west, front panel
    south onto open deck (its 24" zone checked clear by hand; `mep.air_handler_coordination`
    stays UNKNOWN with no enclosure to test). Consequences that must stay true:
    - **`EQ-S-ERV-MIX` is the return plenum on the cabinet's east face**, 4" off the case:
      any closer and the return neck's end is credited to the box, not the cabinet, and
      `mep.erv_blower_interlock` goes N/A. `DU-S-HP-RET`, `DU-S-HP-SUITE-RET-UP`,
      `DU-S-HP-BED3-RET` and `DU-S-ERV-HP-FEED` all end in it, so fresh air mixes upstream
      of coil and heat kit. `DU-A-HP1-RET-NECK` is 20x16 and that return opening is
      INFERRED; measure the delivered cabinet before the neck is built.
    - **The ERV interlock stays; no dedicated upper ERV supplies (2026-11-12).** Ventilation-only
      blower energy is roughly $25–70/yr, against thousands for a second duct network.
      Commissioning: set the AH's fan-only speed to the lowest that still meets room airflows.
    - **`EQ-A-HP1-SUP-BOX`** (22 1/2 x 14 x 23 shop box; `PLENUM`, a passive box walks pass through)
      takes the published 11 5/8 x 16 3/4 supply aperture and drops a 12x12
      (`DU-S-HP-SUP-DROP`) as a top take-off into the 18x8 trunk in `SF-S-DUCT`, 6" from the
      trunk's north cap, which that take-off earns (decision #129). Its solid
      floor is Gree's "solid bottom first 6 in" below the outlet.
    - **The heat kit sits inside the cabinet's discharge half**, power port only;
      `blower_interlock_ref` to the AH is the relation that pardons the overlap.
    - **The cabinet stands on `SL-A-HP1-PLATFORM`, 4 1/4" up** (3/4" ply on 2x4s on edge),
      which is what lets the primary condensate port carry Gree's trap above the deck. Its
      emergency pan (IMC 307.2.3, over finished ceilings; required although the attic is
      conditioned) is declared (`secondary_drain_pan`, `float_switch_ref="EQ-M-HP1-OD"`) but
      not drawn; its rails add about 1", which the canvas connectors absorb.
    - **The attic floor boots stand on 6" rises** (`DU-S-HP-STUDY-BOOT`, `-EAST-BOOT`,
      `-WEST-BOOT`, `plan/mep_hvac_branches.py`): `mep.register_reach` wants each neck within
      4" of its run's section. WEST leaves `DU-S-HP-SUITE`'s side because that duct is under a
      joist.
    - **Condensate goes to `FX-B-UTIL-SINK`** (`plan/mep_condensate.py`): `PR-A-COND-HP1` down
      `W-S-DC2`/`W-M-CLN` beside the attic bath stack, and `PR-M-COND-HP3` east in `W-M-N2`,
      down `W-M-C5B`/`W-M-C5`, and west in the FS-M-STAIR bay south of the stairhead (never
      `W-M-STRW`: its mudroom bays are open), both south of `RM-B-ESS` and in the furnace
      room's one free lane at x 8'-2".
      `EQ-B-HP2-GYM`'s is `PR-B-COND-HP2-GYM`, by gravity (owner, 2026-11-14): 28" exposed on the
      gym face over `D-B-SAUNA`, then in `W-B-CS`'s and the sauna north walls' stud cores onto
      `PR-B-COND`'s drop at x=17'-4" (2026-11-25). The sauna ceiling void is above any head's drain.
    - **`REG-S-HP-RET` is a ceiling filter grille in `SF-S-DUCT`'s underside**: `AO-S-DUCT-RET`
      is exactly its 24x12 neck, and the return duct (not the soffit cavity) is behind it
      (IMC 601.5; no check catches a cavity return). The neck is the rack plus the shop filter
      box, 25 1/8" up to `DU-S-HP-RET`'s top; the run enters its east face top-aligned (a side
      `TerminalNeckInlet`, 2026-11-21), so the box draws as itself, not as a drop. 455 cfm on a stock 12x24x1 (14x25x1
      does not fit: 12.5" clear in y); static budget and change-out drop in
      `notes/air_distribution_products.md` §5. `RM-A-EAST-UNFIN` returns through
      `REG-A-HP-EAST-RET` on `EQ-S-ERV-MIX`'s south face, damper-locked at 35 cfm.
    - **RM-S-PLANT is SEALED and takes no System 1 or ERV air** (owner, 2026-11-12;
      `notes/plant_room.md`, oracle `notes/plant_room_moisture_budget.md`). Its humidity is the
      watering; a hand-set high/low transfer pair through W-S-C1 (`REG-S-XFER-PLANT-HI`/`-LO`) to
      Study 2 is the humidity control, the door `D-S-PLANT` a sealed steel prehung on a hold-open
      closer, heat a 1500 W fan heater on `CKT-PLANT-HEAT`, four motorized rollers. Every box
      through its membrane is air-sealed (derived). `mep.ventilation_distribution` is
      suppressed for it with that reason. Study 2 takes the 75 cfm: `REG-S-HP-STUDY2-S` on
      SF-S-STUDY-DUCT's south end, a glass wash past D-S-PLANT. `DU-S-HP-SOUTH`'s 250 = STUDY2 75 +
      75 + the attic desk 100.
    - **BED1-3 use straight 6" side collars.** BED3 is at y=27'-6", centreline 100 1/8"
      above the second-storey datum, through W-S-BW3 above D-S-BED3's header; its collar
      clears the south king by 1/2". Close the shadow gap and cut the local resilient
      channel as for BED1/2 (plan/mep_hvac_branches.py).
    - **A wall grille on `W-S-C4B` is NOT buildable — do not re-propose it.** It is the
      x=18' bearing line (`RB-HOUSE`'s load path); cutting a stud puts the plate at
      f≈1,940 psi against Fb≈1,310.
    - **`Mount.elevation` is above the finished floor.** Registers resolve a body and
      wall mounts are checked against their host face and overhead surface. Duct elevations
      are storey-relative: subtract the floor build-up when aligning a wall grille to a duct.
      Author every ceiling terminal off its own room's ceiling, never a borrowed comment.
    - `REG-S-HP-STAIR` is a SIDEWALL grille (`REG-T-HP-SIDE-1206`) in `SF-S-DUCT`'s west
      lining at 96 1/4", y=23'-6 5/8" (between the ladder studs) — do not revert it to a
      ceiling grille above the room's own return. **Every terminal's in-cavity part is a
      `TerminalNeck` now and `mep.terminal_neck_fit` grades it** — move a register and that
      check says whether its boot or collar still fits.
      `REG-A-HP-STUDY` floor boot sits at (18'-10", 3'-4"), rotated 90° beneath the
      desk near the centreline wall, clear of its chair. **The study branch is one straight
      10x6, `DU-S-HP-SOUTH`, in SF-S-STUDY-DUCT, a low box over the way in (2026-12-21)**: an 18"
      flat-bottomed offset transition off the trunk's cap, two collars (east to `REG-S-HP-STUDY2`,
      top straight up to `REG-A-HP-STUDY`), then its own south end necked onto `REG-S-HP-STUDY2-S`. `mep.takeoff_collar_fit` holds the spacing. See
      `notes/system1_study_supply.md` for selection and aiming.
      **Nothing grades a placeable against a register** — check by hand when moving one.
    - **The study branch cannot travel in `FS-ATTIC`** (its joists run in x); near x=19'-6"
      every hole lands inside `W-S-C1`'s no-hole zone, and no duct small enough to dodge it
      still moves 250 cfm. It stays in the soffit.
    - **The return path is door undercuts, held to 1/2"-3/4" (owner, 2026-11-06, #21):**
      interior doors are stock prehungs cut on site; `DoorType.undercut` /
      `TRIM-STANDARD.door_undercut` (1/2" default, 3/4" on the relief doors) feed the leaf,
      A-601's Undercut column and `advisory.door_undercut`. The old 1 1/4"-1 3/4" undercuts are
      withdrawn. At 3/4" the bedrooms, suite, studio, plant and east loft miss 3 Pa
      (`mep.door_transfer_air` ADVISORY; grilles or jump ducts are open in `plans/TODO.md`).
      `D-S-PLANT` stays 1/2" (interlocked damper). Arithmetic: `notes/system1_return_path.md`.
      Sealed doors (2026-11-03): `D-S-BATH1` (makes up through `REG-S-XFER-BATH1`/`-VANITY`),
      `D-B-SHOP` (6 cfm through `D-B-CLOSET`, which must keep its 1/2" undercut), `D-M-BED2` (RM-M-BED
      exhausts through `D-M-BATH2`, which must keep its undercut) and `D-B-SAUNA` (balanced
      38/38). `D-B-PLAY` and `D-M-BATH1` keep 3/4".

- **`REG-M-EXH2` stays OUTSIDE BATH2's shower, by design** (2026-10-12): at (4'-4", 15'-4") since 2026-10-31 (its valve collar
  cleared the 8" exhaust trunk at 4'-2" by nothing), 6 5/8" west of the front glass, on `DU-M-ERV-R-BATH2`'s 15'-4" bay leg. The front glass stops
  at 90" under the 106" ceiling, and that open top is the steam path. The ERV has no headroom
  to boost (204.6 vs 203.0 cfm), so position is the only lever. **Do not glass the front to the
  ceiling, add a transom, or move the grille back by the tub** without re-reading
  `notes/bath2_shower.md`.
  - **The stall-drying loop was removed** (owner, 2026-11-02): fan, bedroom filtered
    intake, shower nozzle/damper, transfer duct and countdown timer. Its types, products
    and prices remain available in the library; `notes/bath2_shower.md` §7 is historical.

- **Every shower is a wet wall, and nothing goes through an integral insert** (2026-10-12).
  Behind any panel or tile a shower wets: glass-mat or cement backer, then a bonded liquid
  membrane lapped OVER the base flange, then the finish — never paper-faced gypsum. Factory
  panels are the exception (owner, 2026-11-05), each per its maker's guide with no membrane:
  BATH2's Swanstone on primed glass-mat backer, STUBATH's DreamLine QWALL-2 acrylic on
  greenboard. A
  one-piece tub-shower insert takes no niche, screw or accessory: only the valve and spout
  knockouts. Both lit niches are gone. The spec lives on the fixture types' `source` and
  their price rows (`notes/bath2_shower.md` §6); RM-B-BATH's surround is STUBATH's QWALL-2 (2026-11-26), glued to glass-mat board.

- **CCT rule (owner, 2026-10-31): one schedule mark per working CCT.** A selectable (5CCT)
  module is allowed, set once to its mark's `cct_k`; a tunable fixture records its working
  CCT in `cct_k` and its range in `cct_range_k`. BATH2 is 5000 K day / 2700 K evening
  (`notes/bath2_lighting.md`); a bath's night light is its vanity receptacle's guide light.

- **Recessed cans are one replaceable-lamp housing** (2026-10-31): Nora NSIC-401QAT, 6" tall,
  with the tier set by its trim and lamp `parts`: A cheap PAR20, A1 5000 K (the lounge day
  layer), A2/A3 95-CRI in RM-M-LIVING and RM-M-BED, A4 95-CRI 25 deg kitchen task, B wet. Mark C (Juno wafer) only where 6" cannot fit. Every can sits in a
  clear joist bay off the furniture, graded by `electrical.ceiling_can_framing`.

- **`W-M-HS4` is a pocket wall and nothing may ever go in it again** — no outlet, switch,
  pipe, register, blocking, or towel bar between 13'-1 1/2" and 16'-4" on the y=22'-4" datum
  (the built cavity is 1" north of it; no stud to fasten to, no depth to recess into).
  `D-M-LAUN`'s 3'-0" pocket leaf parks there, crossing
  node `N-M-E3`. Enforced by `mep.pocket_occupancy`.
  - **Moved 11 1/2" east (owner, 2026-11-07)** so the strike king and jack (x 118 1/2..121 1/2")
    stand under `BM-S-BATH-E`'s hung south end (down through `P-S-SN3-SQUASH`, a 4x4 block
    between `FS-S-WEST`'s parallel trusses): the 2-ply 7 1/4" LVL header carries uniform load
    only and reads Boise's Floor - 1 Story row (`notes/header_spans_r602_7.md` §4). The tower
    stands under the opening with the tub west of it. The washer supply box and dedicated
    standpipe are on `W-M-CLN`. The switch sits inside the strike jamb. `W-S-SN3` above is BEARING since
    2026-11-22: its ~240 plf reaches `W-M-HS3`/`HS4` through one 1 1/4" LSL rim on edge
    sistered to the y=272 truss (`params/second_deck.py`; header note §4b).
  - **A split stud that ever reaches the top plate destroys the `W-M-LS` plate tie** — a
    pocket occupies floor to 6'-8" only, so the tie's plates run continuous over/under it and
    only its vertical edge floats.
  - **Both pockets are Eclisse steel cassettes (pantry added 2026-10-20)**, `pocket_frame="eclisse"` on the
    type: RO 74 1/2" against the commodity 73", so each cavity is 1 1/2" longer. EKC3680 here;
    `D-B-BATH` became a swing door 2026-11-25, so its 2x6 EKQ kit is gone. `notes/pocket_frame_eclisse.md`.
  - The closing pack must clear `N-M-C2`, where bearing `W-M-C3` corners in and
    `BM-M-HALL` starts. Full detail, including the 1" fastener limit:
    `notes/pocket_door_at_laundry.md`.

- **Pantry door (2026-10-20):** `D-M-PANTRY` is a 36 x 80 Eclisse EKC3680,
  pocketing west. The refrigerator obstructed ~23 inches of the old western bypass
  approach. RO x=218 3/4..293 1/4 inches; nominal doorway 257 1/4..293 1/4.
  Explicit `frame_end_supports` use `W-M-C5B` and `W-M-PAN-E`, with full-height
  west backing and the existing east corner studs. Western storage remains a sideways reach.
  See `notes/pocket_frame_eclisse.md`.

- **Pantry shelves (2026-11-20):** one open 71 3/4" bay between floor-standing maple-ply end
  uprights, no back, no blocking; six continuous 6/4 oak boards (17/35/54 1/4/64/74/84) on end
  cleats and one cut-down B409 bracket each off `FURN-M-PANTRY-STRUT`, a P1000 lagged to
  `W-M-N1B`'s x=21'-4" stud (its only fastener in the exterior wall). The 16 5/8" lane in
  front of the post lets bins slide to the door; `FURN-M-PANTRY-RETURN` fills the strip's west
  end on the 25 3/4" west upright. Two 24V jamb channels (`ED-M-PANTRY-LT`, `-LT4`) on the
  96 W driver at 90", on the inside PIR `ED-M-PANTRY-SW` at 56". Types in
  `plan/pantry_shelf_types.py`; safe to climb: `notes/pantry_climbable_shelving.md`.

## Guide text pruned 2026-12-25: guide/windows-facade.md

As it stood before the guide was cut to live rules. History, not instruction.

### Windows and facade

- **Window RO ladder.** Three caps, arithmetic on the 16" module and 1.5" stud, enforced by
  `structural.window_framing_module` (`preferences.toml [framing]`):

  | RO | studs broken | clear-width math | head framing |
  |----|--------------|-------------------|--------------|
  | **14"** | 0 | one bay: `16 - 1.5 = 14.5"` clear | none — the bay's own two studs carry sill/head nailer |
  | **30"** | 1 | `32 - 1.5 = 30.5"` clear | R602.7.4 NONBEARING: single flat 2x4 header, no jack |
  | **27½"** | 1 | 30.5" less a jack each side (jack to jack) | R602.7.5 BEARING: header on a jack each end, packed against kings |

  - **Every "27"" unit in this guide is a 27½" RO since 2026-10-23** (one buck pattern, and
    R310 clear width; tags keep their 27xx names). Each centre held; adjoining braced panels
    gave up ¼" a jamb.
  - The 3" between the 30" and 27½" caps IS the pair of jacks — the cap is purely a function
    of the wall's bearing status, same module/stud/broken line both ways. R602.7.5's
    approved-framing-anchor alternative would buy the 3" back but is declined deliberately
    (per-opening hardware/detail costs more than it saves); raise `max_window_ro_bearing_in`
    deliberately if ever needed.
  - **Modelling gap:** `needs_jamb_pack` keys off whether the RO breaks a stud, not
    `structural_role`, so it frames a full king/jack/header pack on nonbearing 30" windows
    too — the 30" cap is correct about what's buildable, conservative about what the model
    draws; widening the gap is not fixing it.
  - RO position is a property of the RO **width**, not the wall — resize windows to the grid,
    never move the grid to fit a window
    (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`).

- **Width/height families.** Five widths carry the house: WT-1424, WT-2736, WT-3036 (north
  gables/hall), WT-3048 (south glazing, head 6'-8"). The 27" family carries FOUR heights
  (36/48/54/64"); the 14" family THREE (24/36/48"). **WT-2764, WT-1448 and WT-1436
  are CATALOG-ONLY** (superseded by WT-2754, then WT-1436, then WT-1424 on 2026-09-22 when
  the flankers moved out a bay); WT-2464 is also
  catalog-only. Retired sizes stay priced (same convention as `glazed-green-brick`,
  `EXT_2X6_SWINBURNE`). The bearing cap bounds width, so when an opening needs more
  area/head-line/composition, **height** is the only dimension left to spend — hence the
  exceptions below, not drift from "one type per width family."
  - **Every window is on its ideal station; the exception list is empty**
    (`test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`).
    Keep it empty — see **ONE GRID PER FACADE** before concluding a window can't reach its
    station.
  - **Six height exceptions** (an extra height on an existing family, cheaper than a new one):
    - **WT-1448** (south flankers, catalog-only): 14" takes no header, so only the glass
      answers to the rake; any wider unit's header is what the rake won't take.
    - **WT-1436** (south flankers, catalog-only since the 2026-09-22 move out to
      11'-4"/24'-8", where only WT-1424's 4'-8" head clears the rake): third height on the 14" family — 5'-8" head fits the
      6:12 rake's clearance (`2 x (head+2")`) at 12'-8"/23'-4" with 4" to spare, where
      WT-1448's 6'-8" head does not fit anywhere a mirrored pair could use. Also keeps
      `RM-A-STUDY` daylit (13.625 sf of glass), though as a `STUDY_CLOSET` R303.1 no longer
      grades it.
    - **WT-3048** (south glazing): the 30" family's committed 36" height would drop the
      south head off the house's 6'-8" door-head line.
    - **WT-2748** (`WIN-M-LIV-E1`/`-E2`; `WIN-M-EAST-MID` until 2026-10-16; the second
      storey's east row, `WIN-S-BED3` since 2026-11-16): bearing cap forced 30"→27"; 48" is
      a pure retype — the cheapest of the six. **WT-8448-FIX** (`WIN-M-DINING-E`) is three
      of these lites mulled into one RO (`WindowType.lites`), not a new width family.
    - **WT-2754** (`WIN-S-SUITE1`/`2`; `WIN-S-PLANT3` as `-HP`): 27" cap, 54" for the suite's
      R310 escape. `WIN-S-BED1`/`BED2` went back to WT-2748 on 2026-08-27, by decision:
      27x48 is short of R303.1's glazing and both rooms lean on Exception 1 (second.py).
    - **WT-2764→WT-2754** (`WIN-A-S-JUL-W`/`-E`, catalog-only, NONBEARING walls W-A-S2/S3):
      the only composition-choice exception and the only nonbearing one. Growing the pair
      closes the gap between the units to a 21" clear bearing pier (14" required) without
      moving either centre off its stud line.

- **Fixed picture selection (2026-10-21).** `WIN-S-STAIR-N`, `WIN-A-N1`, `WIN-A-S2`,
  `WIN-A-S3` and `WIN-M-BATH2` are fixed. All 14x24 units outside the kitchen and mudroom
  are fixed too, including the garage pair
  and the tempered wet-room units, except `WIN-M-BATH1-W`, which opens since 2026-10-31 (the
  powder room's second ventilation path, `WT-1424-TT-T`). The kitchen pair opens
  (`WT-1424-TT`); the mudroom stays fixed. Larger bedroom windows, `WIN-S-HALL-N` and
  `WIN-A-N2` remain operable. Bedroom 3's two fixed 14x24s are gone (2026-11-16): one
  operable 27 1/2x48 (`WIN-S-BED3`) replaces them; `WIN-M-DINING-E` is a fixed triad.

- **Named products; window and door types are HOUSE-LOCAL (2026-10-21).** Drutex IGLO
  Energy Alucover (aluminium-capped uPVC) for the 11 tilt-turn and 16 fixed units; Aliplast
  Max Light Modern tilt-turns (NFRC STO-M-20, U 0.20, 35 + 35 mm faces) for the three operable
  14x24s since 2026-10-31, the 9 R310 escape windows since 2026-11-13 (`WIN-M-BED-S1`/`S2`,
  `WIN-S-BED1`/`BED2`, `WIN-S-HALL-N`, `WIN-S-SUITE1`/`2`, `WIN-A-S-JUL-W`/`E`; Andersen 400
  retired, the documented revert) and `WIN-S-BED3` (WT-2748, 2026-11-16); Therma-Tru Smooth-Star full-lite / Endura
  for the French pairs (2026-10-25; laminated triple and pair label pending); an OPAQUE Therma-Tru Smooth-Star for
  `D-M-ENTRY` (owner: a solid, insulated front door, at most a tiny lite); MMI Z0364688R
  six-panel insulated steel for `D-G-SERVICE` (`DT-EXT-SWING32-G`); Clopay for the overhead. Charcoal outside until the dealer confirms Black at R-12.9 (open, `notes/exterior_darks.md`), white inside.
  `plan/window_types.py`/`plan/door_types.py` redefine every tag the house hangs, each with
  its NFRC CPD row, and `plan/manifest.py` drops the library preset of that tag; catalog-only
  sizes stay presets. **Edit the house file, never `library/windows.py`.** The escape types
  author a turn-sash `net_clear_width_deduction` (154 mm: two 35 mm frames + the 84 mm sash at
  90°) and `net_clear_height_deduction` (100 mm: two frames + the PROVISIONAL 30 mm sill
  adaptor that lifts the stool over the pan's back dam, 2026-11-15) on the resolved unit: at 27½" a 26.21" unit
  nets **20.15" clear, an ESTIMATE** (0.15" margin) until Słowińscy's written figure replaces
  it. Before retyping an escape window, read `notes/egress_window_review.md` and
  `notes/window_and_door_procurement.md` §2; open quote items are §2.6.
  Each product type authors its visible faces (`frame_face_width`/`sash_face_width`: Drutex
  75/50 mm off Phius W-102033, Max Light 35/35).

- **Facade alignment — ONE GRID PER FACADE.** `EXT_2X6`/`PLANT_EXT_2X6_HUMID` set
  `layout_origin="line"`, so a wall segment lays out from its **layout line** (the derived
  chain of collinear, stacked walls, `resolve/layout_lines.py`), not its own start node.
  Every facade segment, every storey, sits on one 16" grid off the house origin: a stud line
  at `x ≡ 0 mod 16"`, a bay centre at `x ≡ 8" mod 16"`. A window's legal stations are a
  property of the facade, not any one node — moving a node no longer re-phases anything.
  `test_catlin_contract_m3.py::test_catlin_window_openings_follow_their_walls_framing_module`
  asserts an EMPTY exception list. Keep it empty.
  - **The 8" rule is the only phase rule left.** A 14" RO sits on a bay centre, a 27"/30" RO
    on a stud line — 8" apart — so a 14" unit can never column with a 27"/30" unit anywhere
    in the house (e.g. `WIN-M-BATH2`); retyping the narrow unit is the only fix.
  - **A node move is cheap; a window move is global.** A node may move freely, but a window
    off the grid stays off it, and a facade whose windows disagree with the grid can't be
    blamed on authoring order.
  - **A tee is not a wall end.** Where two collinear segments provably share one grid,
    `framing/solver.py::continuation_roles` drops both segments' end studs so the module
    runs through, one `"owner"` claiming the seam. The **stand-off band**
    (`framing/furring.py`, where cladding lands) reads the same way — a HORIZONTAL band
    (the catlin truss girt courses) also continues through a seam via
    `_furring_module_signature`'s `direction`, or every tee would notch every course. The
    girts' **blocks**, one under every course on every OTHER stud, phase-lock to the layout
    line on a 32" grid instead. Pinned per facade by
    `test_catlin_contract_m3.py::test_each_facade_block_grid_is_one_grid_on_every_storey` and
    `::test_no_facade_stud_stands_off_the_module_except_at_a_corner`. Only corner packs and
    jamb packs (which sit where their ROs put them) are off this grid.
  - **Interior bearing walls opt in too**, STRUCTURE layer only (no liner-band phase-lock,
    unlike the exterior pair): `INT_2X6_BRG`/`PLANT_INT_2X6_BRG_HUMID` (the x=18'-0"
    **centreline**, `W-M-C1..C5B`/`W-S-C1..C4B`/`W-A-C1..C2`) and
    `INT_2X6_BRG_EXPOSED_PLY` and its two variants `STAIRWALL_INT_2X6_BRG_TYPEX`/
    `_UNDERSTAIR` (the **stair line**, `W-B-STR/STR2/STR3` under `W-M-STRW`). **No code compels this**
    (R602.3.3 is the bearing-stud rule; R602.3.2's single-top-plate exception is about
    rafters/joists centred over studs within 1"; in-line framing is an APA technique) — done
    because the centreline carries `RB-HOUSE` continuously to the footings. Pinned by
    `test_catlin_contract_m3.py::test_the_centreline_bearing_wall_is_one_stud_grid_on_every_storey`
    and `::test_upper_storey_studs_stand_over_studs` — 94 of 237 stacked upper-storey studs
    still stand over nothing (down from 113), a **ceiling, not a target** (correct framing
    never reaches zero). Caveat: a line's grid phase is set by `layout_lines._orient` off its
    own extreme member end, not the house origin — the centreline matches the house's 16"
    grid by luck (it ends at y=0); `LL-W-B-STR` starts at y=216" and sits 8" off.
    **Not opted in, deliberately:** `INT_2X4_PARTITION`/~46 other non-bearing partitions, and
    the *staggered* assemblies — never widen into the latter without reading `plans/TODO.md`
    first (`framing/solver.py`'s face-parity rounding at a 4"/12" phase would collapse runs
    onto one face and destroy the acoustic decoupling; it can't fire at the staggered walls'
    universal phase 0.0, and a non-zero phase is exactly what opting in would hand it).

- **Minting a wall tag** (decision #72). A tag is ONE geometry stack: same detail drawing,
  same IFC wall type, same takeoff row, same condition keys. Before adding one, check
  whether the difference is already sayable. A **material** is `Wall.layer_materials` (the
  mudroom's DF studs on `INT_2X6_BRG_EXPOSED_PLY`). What the wall **lands on, or its
  height**, is `Wall.base_elevation`/`top`/`FoundationWall.top_elevation`. A **room-side
  finish** over a base with a `default_lining` is `Room.wall_lining`. A stack that **shares
  most of a base** is `variant_of` + `substitute` — the card prints "variant of X" and the
  shared layers track the base forever. A tag **nothing references** is deleted unless it is
  a named revert with a note (`EXT_2X6_SWINBURNE` is one). Stars curate the *permit* set and
  are not a reason to keep a tag. `advisory.assembly_variety` flags a material-only twin and
  prints the inventory; catlin must stay clean.
  - The UI's assembly inspector **refuses to edit a variant's layers**
    (`source/assembly_ops.py`): duplicate first, and the duplicate is flat.
  - `PLANT_EXT_2X6_HUMID` is deliberately NOT a variant — see its own note in
    `plan/assemblies.py`.

- **Columns.** South face stacks columns at x 4'-0"/32'-0" (main+second); second adds
  9'-4"/26'-8" (none on main); both mirror about x=18'-0" (main: 4'-0"/14'-8"/21'-4"(door)/
  32'-0"; second: 4'-0"/9'-4"/14'-8"(door)/21'-4"(door)/26'-8"/32'-0" — every pair sums to
  36'-0"). Attic gables do not join these (see **Gables**).
  West face stacks FIVE (y 4'-0", 10'-8", 20'-0", 24'-8", 31'-4"): first three 27" family on
  a 3'-0" sill on main, and on the second storey 27x54 on a 2'-3 1/2" sill (`WIN-S-PLANT3`,
  `WIN-S-SUITE1`/`2`, grown for the suite's R310 escape, 2026-10-21); fourth pairs tempered 14" picture units (`RM-M-BATH1`/`RM-S-VANITY`) on a 3'-6"
  sill; fifth pairs `WIN-M-MUD`/`WIN-S-BATH-W`, also 3'-6". The 27" units share one 6'-0"
  head line; the two 14" pairs share the 4'-6" centre line instead (see **Head lines**).
  `WIN-M-BATH2` is WT-2736-FIX-T (formerly WT-2736-T) at a 3'-0" sill to reach the third
  column (the 8" rule); mechanical exhaust provides bathroom ventilation. West attic pair:
  4'-8"/31'-4", symmetric about y=18'-0" (→ DESIGN-LOG.md for the chase/backing history).
  **The north face has no column, a deliberate trade** (→ DESIGN-LOG.md): the upper facade
  reads as one rectangle instead — `WIN-A-N1`/`WIN-S-STAIR-N` at **12'-0"**,
  `WIN-A-N2`/`WIN-S-HALL-N` at **24'-0"**, each attic unit over its second-storey partner,
  mirrored about the ridge. Since 2026-09-10 **all four are 27" wide** (attic WT-2736,
  second WT-2748), so the two stacks are columns of one width and one rough opening rather
  than four squarish 30x36s. `from_node` resolves to the near JAMB, so every one of those
  four offsets grew 1 1/2" to hold its centre — do the same on any future retype here. `WIN-M-KITCH` stands alone below, dead-centred on the sink run.
  The NE corner pair (`WIN-S-BED3-N` over `WIN-M-KITCH-N`) is gone (2026-11-16): the north
  upper storey is the pure 12'/24' mirror, and `RM-S-BED3` is lit by `WIN-S-HALL-N` and its
  east `WIN-S-BED3` (~18 sf against ~10.3 sf required).
  The current kitchen counter run is B12 + DW24 +
  SINK-36 + B18, without a filler. The 32-inch single bowl sits 5/8 inch east inside its
  base to centre under the fixed window (`notes/kitchen_stock_cabinet_details.md`).
  Its quartz is `CT-M-KIT-N` (90") seamed to `CT-M-KIT-NE` at the NE carousel's west face:
  do not merge them, the 128" L fits no quartz slab (`advisory.countertop_fabrication`).

- **Rows.** Where a column is impossible, the storey's rhythm must be centred, not merely
  even. East second storey (2026-11-16): 4'-0"/13'-4"/22'-8"/32'-0", an exact mirror about
  y=18'-0" on a 9'-4" beat, all four 27" wide on a 3'-0" sill with 7'-0" heads. STUDY3
  columns with WIN-M-LIV-E1 (→ DESIGN-LOG.md, "East facade rebalance").
  East main row (2026-10-16): E1/E2 at 4'-0"/10'-8", `WIN-M-DINING-E` at 18'-0", `WIN-M-KIT-E`
  at 34'-0". All but KIT-E sit on one **2'-10" sill, 6'-10" head** (the stool top sits on the
  ash slab top: RO sill 34 9/32" + 0.55" pan rise + 2.953" frame rail = 37.78" above datum,
  36.76" over the LVP). `WIN-M-KIT-E` is a 14"
  unit at a 3'-6" sill (bay centre, 408" off `N-M-SE`) — a service window closing the row.
  The fireplace and its flanking E1/E2 moved **16" south** onto the LVP, a whole module, so
  every grid-locked station survives: brick centre on a bay centre, joist pockets on joists,
  niche kings on the module. **32" was rejected**: E1's RO would stand 18 1/2" off the SE
  corner and lose the corner's bracing return. E1 columns with `WIN-S-STUDY3` again (4'-0",
  moved back 2026-11-08 so FO-A-STAIR's trimmer lands outside its header span). The study chess table/chairs moved 30" west; the 23.62" Frailey corner
  shelf keeps both south windows. Its catalog is `plan/study_bookcase_types.py`; RC5 moved to
  the east-wall pier at y=3'-4". **Check `out/render/elev_east.png` before touching this
  row.**
  `WIN-M-DINING-E` (`WT-8448-FIX`, plan/window_types.py, 2026-11-16) is a mulled triad of
  three fixed 27 1/2" lites in an 84 1/2" RO (173 3/4"..258 1/4"), centred on the dining
  table at 18'-0"; its outer jambs land on BED1's north and BED2's south jambs. Untempered
  (33" AFF sill). It carries the house's one named `structural.window_framing_module`
  suppression (the 27" bearing cap stays house-wide) and a **2-ply 11 7/8" LVL header on
  double jacks read off Boise's VERSA-LAM table** as `header_spec` + `published_span`
  (`notes/dining_window_header.md`). Standing alternatives (two 27 1/2x48s at 16'/20', or the
  priced 63" picture): DESIGN-LOG.md, "Dining window: standing alternatives". RC4 is retired
  (E1's RO took it). RC15 + RC18 (one 2-gang at 165") and RC16 (267") cover the ash counter.
  The glass leaves 84 1/2" of slab with no wall for a box, so that space is graded under NEC
  210.52(C)(1) Ex 2, "as close as practicable" (count met; an outlet beside each glass edge). The exception does not name windows, so the AHJ
  must agree; if it refuses, add a listed countertop pop-up. RC13/RC3 (22"/152", 16" AFF) cover the open
  wall south of the slat partition. The dining thermostat is at 14', 54" AFF.
  The fireplace pier sits between `WIN-M-LIV-E1`/`E2`: a 45 1/2" facebrick surround
  centred y=7'-4", elm mantel at 5'-4". The brick centre is a bay centre on `W-M-E1`'s
  grid, and E1/E2 are mirrored about it at 4'-0"/10'-8", each RO 3 1/2" off the brick.
  No device sits on the brick (RC14/RC17 retired 2026-10-20). **The firebox sill NO LONGER shares the east row's 2'-8" line**
  (2026-09-11): the owner reversed that morning's decision to raise it and it is back at
  **24" AFF**, so the one-datum-four-openings argument is retired and the fire does not
  column with `WIN-M-LIV-E1`/`-E2`. That is a preference call overruling a design argument,
  not a correction of one — the record and the cost are in `plan/electrical.py`'s
  `EQ-M-FIREPLACE` block and `plan/storeys/main.py`'s `W-M-FIRE-*` block; do not restore 32"
  without asking. `notes/east_breast_bearing.md` carries the bearing and the joist pockets —
  **`haus check` grades ONE thing about this panel and only one**,
  `structural.through_deck_clearance` (the pier/joist gaps and the bearing under the piers).
  Nothing grades the ties, the lintel, the mantel hold-down or the heights
  (`jurisdictions/minnesota/coverage.py` disclaims R1001-R1004).
  - The firebox is **seven walls, not one**: `W-M-FIRE-STUB-S`/`-M`/`-N`/`-PLINTH`/`-JAMB-S`/
    `-JAMB-N`/`-HEAD`, all `FIREPLACE_BRICK_WYTHE`, NONBEARING, stacked on x=35'-1 11/16" with
    **its own `open_end` node pair each**. Masonry opening **29 1/2" x 24"** (sill 24" AFF, head 48" AFF) is the
    gap between elements, not a subtraction from one; elevations off the +15/16" finished
    floor: STUB -13 7/16"→+15/16", PLINTH →24 15/16", jamb piers →48 15/16", HEAD →64 15/16".
    - **2026-11-05: THE POCKET IS 9 5/8" NOW.** `W-B-E1/E2` are a 10" pour (`BASEMENT_10`) and
      the wythe lies tight on W-M-E1's 1/2" gwb (axis x=35'-3 11/16", face 35'-1 7/8"), still
      on the pour bar 1/8". The tie gap is gone; ties screw through the gwb. The insert must be
      INFRARED (owner) and no deeper than 9 5/8": the ClassicFlame 042 family (28"/26"/23")
      and TURBRO INF23/26 fit; none found is fanless. Read the bullet below with that in mind.
    - **THE OPENING IS 24" HIGH AND THE POCKET BEHIND IT IS 11 1/2" DEEP, BOTH SINCE
      2026-09-20, AND THE DEPTH IS THE REASON FOR THE HEIGHT.** `AO-M-FIRE-NICHE` is a BLIND
      `RoughOpening` (the schema's first — `RoughOpening.depth` + `depth_from`) 34" x 25"
      x 6" into `W-M-E1`, centred on y=7'-4"; 6" past the gwb face is 11 1/2" off the brick
      face, which is the building's hard ceiling (3 5/8" brick + 1 7/8" tie gap + 1/2" gwb +
      5 1/2" cavity, stopping at the sheathing's inner face). **Deeper means moving the panel
      west off `W-B-E1`'s pour and onto the joists at 236 plf against a 50 plf limit —
      REFUSED.** What the depth buys is SUPPLIERS: at 4 1/2" of recess every unit on the
      market that fits was an Amantii, at 11 1/2" it is roughly ten brands and the infrared
      tier is among them. **Depth buys brands; width buys nothing** (brand coverage is flat
      from 29 1/2" to 36"), which is why the width did not move and the 8" whole-brick piers
      survive. Height followed so the hole and the appliance agree, and 24" is the value that
      lands the head on a course line — **18 courses exactly**, retiring the deliberate cut
      course, with the spandrel to the 64" mantel exactly 6 more.
    - The pocket is 34" wide against the appliance's 29 1/4" RO **on purpose**: the 2 3/8"
      strip each side is where `ED-M-FIRE-RC` goes, and the 29 1/2" masonry aperture laps the
      framed edge 2 1/4" a side so none of it shows. It costs no extra stud — 30" and 34"
      both break the studs at 96" and 112" and leave the kings at 80"/128" —
      and `structural.door_framing_module` is suppressed for it in `preferences.toml`
      because the station is the PANEL's, which sits on a bay centre by design.
    - **A blind RO is invisible to four checks by design** (`wwr`, `energy_load`,
      `reveal_alignment`, `truss_wall_opening_support`) and takes no sheathing or cladding
      deduction. It still REMOVES STUDS, so the stud solver frames it normally.
      `integrity.blind_opening_depth` is a load-time ERROR on a depth that reaches through.
    - **The ELEVATION no longer punches a hole for a blind bore, and that is correct but not
      obvious.** A wall's elevation silhouette is the union of every layer's projection, so a
      recess whose back layer is whole closes up: what a viewer sees is a recess, not
      daylight. The two hydrant bores reach the south elevation through their own symbols
      now rather than through a void. The outermost layer IS still cut — `test_e11_wall_
      penetrations` pins both halves.
    - **The buried stub is THREE PIERS since 2026-09-19 and the joist pockets are the gaps
      between them** — the same idiom one level down. `FO-M-FIRE` is RETIRED: the premise it
      was framed on ("the brick cuts the joists short of their bearing") was never true, the
      brick is 3 5/8" thick and stands 2 1/2" clear of a 5 1/2" mudsill, and `FS-M-EAST`'s
      joists run CONTINUOUS through the panel. Piers at y 65 7/8"–78" / 82"–94" /
      98"–110 1/8" (since the 2026-10-16 move), two 4" pockets on joists 005 (y=80") and 006 (y=96"). Clearances
      5/8" / 3/4" / 3/4" / 5/8", graded by `structural.through_deck_clearance` against a 1/2"
      threshold; the 5/8" pair is residue of a 44 1/4" panel on a 16" module, not a chosen
      margin. Gone with the opening: a 2-ply LVL header, four full-span 17'-11" trimmer plies,
      two LUS, two HHUS410 and the I-joist web stiffeners — and with them the joist maker's
      header table, the one outstanding document in the detail. **The subfloor cut round the
      piers is DERIVED** (`resolve/through_deck.py`, decision #78); nobody authors it. The
      pockets stay **open and un-mortared** and the plinth wants a **bond break** over each.
      **Do not widen them past ~4 1/2"**: TMS 402's pier/column line is 3t = 10 7/8" and the
      12" middle pier has 1 1/8" of room.
    **The 8" the plinth lost went into the HEAD, not into the panel** — `W-M-FIRE-HEAD` went
    11 3/8" -> 19 3/8", and **back to 16" on 2026-09-20** when the opening took 3 3/8" of it.
    The rule is the same both times and it is the one to hold: the panel TOP never moves. It
    is 64 15/16" absolute, so the mantel stays on the brick. Brick 20.4 -> 19.6 SF (the pier split, 8" of width out of the buried
    course) -> **18.9 SF** (the taller opening). Sill is 9 modular courses exactly; zero cut
    closers on the visible 45 1/2" opening; the head is **18 courses exactly** at 48" AFF.
    Steel angle lintel, not a rowlock, and since 2026-09-20 it bills by the foot of its
    section out of `prices.toml`'s `[steel_members]` instead of $0. **The $/SF brick rate
    deliberately does not drop** — a mason bills the panel on a job this small; re-rating down
    would deduct twice. It no longer claims to contain the lintel, which with a real steel row
    would have been a double-count.
    - It was a deliberate CUT COURSE at 16.7 courses until then, and the reason is worth
      keeping: the opening was 20 5/8" and sized to a TRIMLESS appliance set FLUSH in a 4 1/2"
      recess, so the brick opening WAS the appliance's frame and a course line would have left
      ~1" of daylight over it with nothing to hide it. In an 11 1/2" pocket the unit sits
      BEHIND the aperture, so the same difference reads as a shadow inside a four-sided brick
      reveal. **An aperture that reveals is more forgiving than an aperture that frames** —
      that is what the depth bought, and it is why the coursing became reachable.
  - **The surround is laid in the court's BROWN blend and WASHED WHITE, since 2026-09-13.** It
    ordered `white-brick` until then, which was never a designed choice — the Material was
    sourced to the retired porch parapet and `brief.md` says only "white metal skin". One blend
    house-wide removes a third cube of special-order brick against ~21 SF of need (~53 SF never
    laid), its 1.5-2x premium and lead time, and a second colour for the mason to lay to a line.
    **The estimate moves $0 on brick** — both rows price $/SF of face laid, so the cube arithmetic
    is off-model; do NOT re-rate the material half down to "book the saving".
    - **The wash is the LAST layer, and this is the trap.** These five walls are their own
      `open_end` node pairs, find no closed walk, take outward sign +1, and are authored S->N — so
      layer 0 lands EAST, against `W-M-E1`'s studs. `layers=(brick, wash)`. Nothing grades it:
      `advisory.cladding_side_mismatch` inspects CLADDING layers and this assembly deliberately
      has none. `test_masonry_finish.py::test_fireplace_wash_faces_the_room` is the only guard.
    - `LayerFunction.FINISH`, **not** CLADDING — CLADDING would drag a brick panel standing inside
      a conditioned room into the Glaser scope. Both are in `_BILLABLE`, so billing is identical.
      **No `ControlLayer.VAPOR`**: a silicate wash is ~80 perms, the opposite of a retarder.
    - Accepted render loss: the washed face reads as a flat near-white plane, not coursed brick
      (the wash is not in the masonry family). Coursing still shows on the 3 5/8" reveal returns.
      Do **not** reach for `Wall.layer_materials` to fix it — `resolve/topology.py` substitutes on
      the *resolved* layer, so the BOM row would follow it back to `white-brick`.
    - Sequencing, and it is real — and it got EASIER on 2026-09-20 rather than harder. The
      wash stops at the reveal returns and goes on **before the appliance is set**, or is
      masked. That used to be tight because the Amantii BI-30-XTRASLIM was **trimless** and the
      brick ran to its glass edge; the appliance now sits 1 7/8" BEHIND the aperture in an
      11 1/2" pocket, so the wash line and the appliance no longer meet at all. The mantel goes on **after the wash cures**; its hold-down
      blocking is still pre-brick. Mineral silicate on brick is non-combustible, so no clearance
      number moves.
    - Geometry: the wash is a coating and takes no depth, so the panel is the 3 5/8" brick,
      centred where `notes/east_breast_bearing.md` worked it.
  - **The appliance is a ClassicFlame 28II042FGL infrared insert since 2026-09-20, and it is
    CORD-ONLY on purpose.** It replaced the Amantii BI-30-XTRASLIM, which was fan-forced and
    sole-source at the old 4 1/2" recess. The pocket carries **both** a hardwire J-box and
    `ED-M-FIRE-RC`, a recessed receptacle, on the one dedicated 20 A `CKT-FIREPLACE` — owner's
    call, and the thing that makes "can it be hardwired" stop being a selection criterion.
    **Never convert this unit**: its safety story IS the Safer Plug thermal-sensing plug, so
    hardwiring it removes the listed device. Its genuine CSA certification is the other half
    of why it was picked over the cheaper Innoflame 28" (kept as the named alternate, and the
    route back if a hardwire connection is ever required) — that one says "CSA" with no file
    number, which is the one thing in this selection that could fail at plan review.
    **Confirm the published cutout against the delivered body before the mason lays the jamb
    piers.** `ED-M-FIRE-RC` is **not** a 210.52 wall-space outlet and must never be credited as
    one — `electrical.receptacle_spacing` cannot tell, because it accepts a device within 0.5 m
    of a room's clear face regardless of side, and this one is inside a firebox.
  - **The lintel is `BM-M-FIRE-LINTEL`, a `Beam`, since 2026-09-11** — it was prose in three
    files and an element in none. There is no lintel type in the engine and
    `FIREPLACE_BRICK_WYTHE` carries no `MasonrySpec`, so a `Beam` (free-string `size`, two
    ends, a span) is the closest honest schema. It runs `N-M-FIRE-JS-S`→`N-M-FIRE-JN-N`, the
    whole 45 1/2" panel, so 8" of bearing lands on each jamb pier and no node had to be
    invented; `top_elevation` puts the horizontal leg on the jamb tops at the opening head,
    with the vertical leg in `W-M-FIRE-HEAD`'s bed joints. Piece is an
    **L3-1/2 x 3-1/2 x 1/4 A36 HDG angle**, `size="L3.5x3.5x0.25"`: the AISC decimal spelling
    `cross_section` parses as an angle (`"L3-1/2x..."` falls through to a rectangle). It bills
    by the LINEAL FOOT from `prices.toml`'s `[steel_members]`, keyed on that section string;
    `takeoff/steel.py` takes it OUT of `structural_solids` so nothing bills twice.
  - `FO-M-FIRE` is **RETIRED (2026-09-19)** — see the pier split above. Its two live engine
    traps are salvaged onto `FO-M-ERV-OA`'s note. The first (a trimmer ply centred on the
    opening edge, half inside the hole) is fixed since 2026-09-25 — framing stands outboard
    of the outline, and a `FloorOpening.lining` steps it back further. **`header_size` branches
    on `w_ft <= 4.0`**, so 48.0" arriving as `4.0000000000000009` after a metre round trip
    takes the wrong branch silently. (`haus check` grades floor-opening headers at EIGHT feet,
    gated on a sawn-joist profile, so an I-joist opening draws the same header at any span.)
  - The mantel is `FURN-M-FIRE-MANTEL`/`FT-MANTEL-ELM-46` (American elm, `elm-mantel-12q`,
    since 2026-10-16; walnut before), a wall-mounted placeable
    (`FURN-B-PLAY-TV` idiom), 45 1/2"x11 1/2"x2 1/4", meant to sit 64"–66 1/4" AFF on
    `W-M-FIRE-HEAD`'s top (`depth` DELETED so `_carcass_depth_m` inherits from the type).
    **`Mount.elevation` IS OFF THE ROOM'S FINISHED FLOOR, and the guide said the opposite
    until 2026-09-11.** `resolve/placeables.py::_floor_elevation` returns
    `room_finished_floor_elevation(...)` and `resolved_mount_elevation` adds the mount to it;
    the subfloor plane it also resolves is only what a CEILING mount hangs from. So the
    authored `inch(64.9375)`, written for the old subfloor reading, resolves to **65 7/8"
    absolute — the mantel would float 15/16" OFF the brick, at 0 FAIL**. **Fixed the same day:
    `plan/placeables.py` now authors `elevation=inch(64)`**, and the comment block there that
    argued for the subfloor reading is rewritten rather than deleted. `EQ-M-FIREPLACE`
    was always authored on the correct reading (`inch(24)` = 24" AFF, landing exactly on the
    plinth top), which is how the two were told apart. `work_surface` is UNSET, not False, to stay out of NEC 210.52(A)'s
    wall-space rule. `[allowances] finish-fireplace-mantel-walnut` is **deleted** (not
    zeroed) and `[placeables] "FT-MANTEL-ELM-46"` carries the scope instead — an unpriced
    type is silently dropped from the bill.

- **Knee band — GONE.** East/west knee walls are 1 1/2" rafter plates now with no glazing,
  so `WIN-A-W-S`/`-N` and `WIN-A-E-S`/`-N` are deleted; those facades stop at the second
  storey (two storeys there, three on the gables, per
  `test_each_facade_block_grid_is_one_grid_on_every_storey`). The stair well's east edge
  lost its guard with the wall, so `RL-A-STAIR` gained a 3'-0" east leg (`code.R312_1_guard`).

- **Head lines.** West face: the main storey's 27" units head on one 6'-0" line off a 3'-0"
  sill; the second storey's three head at 6'-9 1/2" (27x54 on 2'-3 1/2", centre 1/2" over
  4'-6", the nearest a 24" girt module allows).
  **The 14" family does NOT — it holds the 4'-6" CENTRE line instead (owner, 2026-09-12).**
  Four leaves (`WIN-M-BATH1-W`, `WIN-M-MUD`, `WIN-S-VANITY-W`, `WIN-S-BATH-W`) came off a
  4'-0" sill onto **3'-6"**, so they head at 5'-6". The arithmetic is exact and is the whole
  reason: a 27" unit spans 36"..72" and is centred at 54"; a 24"-tall unit at a 3'-6" sill
  spans 42"..66" and is centred at 54" too. At 4'-0" they shared the head and stood 6" high
  of that centre, leaving a deep blank sill under each small unit. **A 14" unit on this face
  is dimensioned from the centre line, never from the head line** — and the 27" units did not
  move. Pinned by `test_the_west_facade_stacks_five_two_storey_window_columns`.
  South face shares a 2'-8" sill.
  **The north second storey is a ROW, not a head line**, and this entry claimed otherwise
  until 2026-09-10. `WIN-S-HALL-N`/`WIN-S-STAIR-N` are **WT-2748 at a 3'-4" sill**, heading
  at 7'-4" — the highest heads on the storey, 4" over the east row. (They were never on the 6'-0" line: commit `5487fd79` had put them at a
  3'-6" sill and a 6'-6" head with no note.) **A 48" unit cannot satisfy either half of the
  NEW-OPENING RULE on a 24" module** — the head half wants a 24" or 48" sill, the sill half
  wants 27 1/2" or 51 1/2", and they never meet, so every exact hit on offer drags a sliver
  with it for no net board saving. The rule's real intent is no redundant board, so this
  pair sits CLEAR of the courses instead, in the 2'-10 1/2"..3'-5" band; 3'-4" is its top
  even inch and it took `test_truss_girt_courses.py` from 33 slivers to 31.

- **Gables** read symmetric about the ridge before answering to anything below. The north
  gable is symmetric at **12'-0" / 24'-0"** (144"/288", both stud lines, mirrored about the
  18'-0" ridge — see **Columns** for why those stations also stack the second storey).
  **The rake is binding here and holds by 6 1/4"**: outer jambs land 130 1/4" from their
  eaves against the 124" a 5'-0" head needs; `structural.truss_wall_opening_support`
  confirms both jamb pairs bear on an outrigger within 1", and there is no third bay
  outboard — **this pair cannot move out again without a shorter unit.** The pair is
  **WT-2736** since 2026-09-10 (30x36 read too square), matching the second storey's new
  27" width so the stack is a column of one width, the attic unit simply 12" shorter under
  the rake. It could not grow taller with the pair below: a 48" unit here needs 148" of run,
  and buying the height off the sill instead lands under R312.2's 24".
  Recheck before any further move: the vent riser is 11 1/8" clear of `WIN-A-N1`'s west
  jamb (`mep_venting.py`), the PV junction box 6 1/2" clear of its framing bumper
  (`electrical.py`) — both widened by the narrowing, and a rewidening spends them back.
  `WIN-A-N1` (hosted on `W-A-N2B`) has RO 10'-10 1/4"..13'-1 3/4", clearing the x=10'-0"
  split by 10 1/4";
  at x=12'-0" it fronts `FO-A-HALL`, daylighting the stair void rather than a room — an
  amenity, not a code problem.
  **The south gable carries FOUR openings**, mirrored about x=18', reading west→east S2,
  JUL-W, JUL-E, S3. Tags gap at S1/S4 rather than renumber (would break the surviving units'
  GlobalIds):

  | station | tag | type | head | outer jamb | allowed | margin |
  |---|---|---|---|---|---|---|
  | 11'-4" / 24'-8" | `WIN-A-S2` / `WIN-A-S3` | **WT-1424-FIX** (14x24) | 4'-8" | 129" / 128" | 116" | ✓ 12" |
  | 16'-0" / 20'-0" | `WIN-A-S-JUL-W` / `-E` | **WT-2754** (27½x54) | 7'-2" | 178 1/4" | 176" | ✓ 2 1/4" |

  One 2'-8" sill under all four, heads stepping with the rake. Juliets hold a 20½" clear
  bearing pier under `RB-HOUSE`'s south bearing point (14" required).
  **The corner pair (`WIN-A-S1`/`S4` at 3'-4"/32'-8") is deleted, and its 8" column miss**
  (against the 4'-0"/32'-0" column below) **is permanent** — at 6:12 there's 21 1/2" of roof
  over the floor there, a 14" RO must sit on a bay centre, and every south column below is
  on a stud line. **Do not "fix" that 8" by moving these two** — it trades a clean framing
  module for a header the rake will not take.
  The mirror about x=18' is the rule that actually governs a gable, and the one thing that
  has survived every position tried here.

- WT-1424 is still used wherever a bigger unit won't fit — chiefly the mudroom. Under the
  south rake it handed off to WT-1448, then WT-1436, and is back on WT-1424 (→ DESIGN-LOG.md).

- **Tempered twins.** `WT-1424-FIX-T`, `WT-2736-FIX-T`, `WT-2748-FIX-T`, `WT-2748-T`,
  `WT-3036-T`, `WT-3048-T` match their parents
  in every dimension, differing only in glass, for the ten R308.4 units (wet room, within
  24" of a door, within 60" of a stair). Not width families — no facade/framing rule sees
  them; adding a tempered unit is a retype, never a move. All three glazed *door* types are
  tempered outright (R308.4.1 has no location test).

- The east bearing wall (`WIN-S-BED1`/`BED2`) takes the standard bearing cap — 27½"
  (`WT-2754`/`WT-2754-T`), same rule as every other bearing wall. An earlier 30" exception
  here was tried and reversed (→ DESIGN-LOG.md). Lesson: when a width cap looks like it
  forces an R303.1 area failure, check height before moving the cap — area is width x
  height.

## Guide text pruned 2026-12-25: guide/shell.md

As it stood before the guide was cut to live rules. History, not instruction.

### Shell: framing module and envelope

- **Wall bracing is prescriptive IRC R602.10, Method CS-WSP on every line** (2026-09-22,
  decision #79; `plan/braced_walls.py`, `notes/wall_bracing_layout.md`). 67 panels — 26
  main, 32 second, 9 garage — each one a full-height run between openings, measured off the
  resolved model. **The dwelling is TWO STORIES and the count is derived**: the basement is
  an R404 concrete box and the attic is an R325.6 habitable attic whose east and west sides
  are rafter plates, so neither carries a braced wall line. **The attic still costs
  something** — the eave-to-ridge factor is measured from the second storey's top plate to
  the ridge (11'-3", the 15-foot row at x1.15 / x1.30), not from the roof's own 9'-4" eave.
  Since the dining triad (2026-11-16), main E1 has 14'-9" provided against 12'-7" required
  (the smallest margin); every line clears.
  - **Two factors are the ones to watch.** Table R602.10.3(2) item 6's **x1.40** is off
    every line only because `W-S-S1`/`W-S-W4` carry gypsum behind the plant room's PVC liner —
    take that board out and the second storey's south and west lines go from 7.41' to 10.37'.
    Item 8's **x2.00** (horizontal blocking omitted) turns on the sheathing layer's
    `sheet_length` against the plates: **unstated is UNKNOWN**, and at 8-foot sheets TWO
    lines FAIL (main E1 0.59, main S1 0.77). **The house
    is 4x10 15/32" 4- or 5-ply CDX (not OSB: it dries only inward once foamed), the garage 4x9 7/16" taped ZIP**
    (owner, 2026-09-22; `notes/wall_bracing_layout.md` §4). Item 5's x0.80 hold-down credit cannot be taken at all — it is published for the
    intermittent methods, so the NE corner's devices buy an end condition, never length.
  - **The main NE corner carries two 800-lb devices** (owner, 2026-09-22; R602.10.7 end
    condition 5): `CN-M-BWHD-NE-N`/`-E`, STHD14RJ cast into the basement wall top, because
    WIN-M-KIT-E and WIN-M-KITCH-N sit 2'-7" off the corner and leave a 17" sliver instead of
    a 24" return. **The standing alternative is to move those two windows 16" INBOARD.**
    **Never move them toward the corner** — that is the one direction with no answer. The
    second floor's DTT2Z pair (and its DF-L posts) went with WIN-S-BED3-N on 2026-11-16:
    both upper lines now run sheathed into the corner.
  - A `RoughOpening` no larger than **24" x 24"** is a service penetration and does not
    split a panel. No code section states that threshold; AO-M-ERV-OA, AO-S-ERV-EA and
    AO-M-PORCH-HYD depend on it.

- 36'x36' at sheathing; everything on the 16" o.c. module; exterior walls carry
  `alignment=face("sheathing-ext")` as the vertical datum (#43). Side-wall stack is 2x6
  throughout — one `EXT_2X6` on main, second and attic. Main-storey exterior and x=18'
  centreline studs are LSL via `layer_materials` `stud` -> `lsl` (stud line only, bills
  `2x6:lsl`); upper storeys dimensional 2x6 SPF.

- It is a CATLIN TRUSS WALL outboard of the sheathing, ONE girt tier: 4" ccSPF crossed only
  by the blocks, then the block's proud 1/2" as a continuous vent gap, then one tier of flat
  horizontal KDAT 2x4 girts at 24" o.c. in free air, then the panel. Each crossing: three
  loose 3-1/2"x3-1/2"x1-1/2" KDAT offcuts stacked to 4-1/2" over every OTHER stud, clamped
  by one 8" FASTENMASTER TIMBERLOK (TLOK08) through girt + block + sheathing, 1-1/2" into
  the stud (a door's sill beam seats: HeadLOK HLGM10 into the floor's LSL edge rim and its backer). There is only ONE tier — do not add a second inner one; the foam needs no
  backing (ER-859 §3.3.4.2.2, 7-1/2" vertical) (→ DESIGN-LOG.md, "Shell: framing module and envelope").

- **AN INTERIOR PARTITION'S FRAMING STOPS 3/4" CLEAR OF WHATEVER IS OVER IT** (2026-09-19) —
  the rafter soffit in the attic, the joist or SIP soffit everywhere else — and a Simpson
  **SDPW19600 DEFLECTOR** screw spans that gap: braced laterally, RELEASED VERTICALLY, so the
  deck deflects onto nothing and no partition becomes a prop. 58 walls, 188 screws, one per
  crossing (24" o.c. under a parallel member; one blocked bay per module between them — and
  **that blocking is billed nowhere**). The part is the 6"/0.195" one and NOT because 6"
  reaches: Simpson publish the 5" SDPW14500 for a single 2x or a built-up plate to 2-1/4"
  and the SDPW19600 for the DOUBLE 2x this house frames. T-40, not T-25; 3/8" predrill
  through the plate only.

- **TWO TOPS, AND ONLY THE FRAMING ONE MOVED.** `plate_top_z_m`/`top_z*_m` are the framing
  and belong to `resolve/partition_top.py`; `z1_m` is the BODY — the gypsum bill, the stair
  enclosure, the wet wall a riser climbs — and stays with `resolve/platform.py`. Cutting the
  body at the joist soffit too costs FAILs (`code.R312_1_1_stair_open_side`,
  `mep.wet_wall_occupancy` x3). Do not re-collapse them; `tests/test_partition_top.py` says
  so out loud.

- THE SCREW IS CHOSEN ON THREAD, NOT LENGTH (2026-09-12). The CLAMPED STACK is 6.0" — girt
  1-1/2" + block 4-1/2"; the 1/2" ply is nailed to the stud and is NOT a member being drawn
  together — and plain shank has to span it. TimberLOK threads 2" (ESR-1078 Table 1A) and
  clears it exactly. The SDWS22800DB this wall carried until 2026-09-12 does NOT: every
  SDWS22 of 5" and longer threads 3" (IAPMO UES ER-192 Table 1), so 1" of thread stood
  inside the stack and jacked the girt off its blocks. **Never substitute a screw here
  without reading its thread length.** The part is authored on the girt band's `FramingSpec`
  (`standoff_fastener_*`), and the takeoff bills exactly it.

- THE SCREW IS THE ONLY LOAD PATH per crossing, no second tier, no nail. Since 2026-11-23 a
  PRESCRIPTIVE read of ESR-1078 (`structural.girt_fastening`, every girt wall; no engineered
  item left on these walls): D + 0.6W with prying, girt wet (C_M 0.70) at C_D 1.6, head
  pull-through governing at 0.842; LSL walls read withdrawal by NDS 12.2-2 at ESR-1387's SG. Mark the stud line across
  the girt face as it's laid: the screw is blind through 6" of wood into a 1-1/2" target,
  invisible once the foam is on — inspect the pattern before the sprayer arrives. Head seats
  FLUSH; a head that will not pull down means the wrong screw.

- There is no WRB — the foam is air/water/vapour/thermal; `plan/transitions.py` names
  `spray-foam-ext` as the water/thermal plane. **THE FOAM IS ENVERGE ONEPASS HFO, IAPMO
  ER-859** (owner, 2026-10-21), selected because its report lists WRB (§3.5, ≥ 1.5"), which
  closes the water-plane approval. It stays a PERFORMANCE SPEC (owner, 2026-09-16):
  `notes/ccspf_spec.md` §1 is the requirement, §2 the qualifiers (also Heatlok HFO High
  Lift, SealTite PRO HFO; OPTIMAXX unread), §2a everything rejected. The one that cannot
  slip: **≥ 4" per pass by the evaluation report**, or the wall needs a cooling wait or a
  second visit. Heatlok HFO *Pro* (2"/pass) and Corbond IV (ER-146 lapsed 2026-07) do not
  qualify. Spray only at
  60-80 F on dry (< 16% MC) sheathing, as two back-to-back passes in one visit (1" picture-
  frame pass, then 3"); one 4" pass is acceptable. **Never a sub-1" flash coat** — Huntsman
  and JM both say it under-cures and loses adhesion. **A substitute reopens the WRB item**:
  no other qualifier lists WRB in its report (ESR-4073 and ER-565 do not, whatever Huntsman's
  literature says), so its water plane is a Minn. R. 1300.0110 alternate-approval request
  (notes/catlin_truss_engineering.md §9). WALLTITE LWP (ESR-2642 §4.5) IS WRB-listed but
  2"/pass: the fallback if OnePass is unavailable (ccspf_spec.md §2b).
  Wood and the screw pass happen on the FLAT wall before tilt; fillet the foam against the
  block sides (BSI-048), never butt square.

- Everything outboard of sheathing is KDAT — one BOM row, plus `3-2x4:kdat` for the block.

- **Treated-wood fasteners are counted** (decision #105): KDAT and treated glulam take 304 SS
  `S10ACN` (`Project.treated_framing_fasteners`, an allowance off R602.3(1)), `pt-syp` sills the
  HDG A153 default; every ZMAX/HDG/stainless connector bills its schedule's nails (SSA8D,
  SSNA10D, SSA10D, HDG 8d/10d/16d, SD9112); RF-HOUSE's deck is RSRS-01 ring-shank at 4" o.c.,
  the garage/canopy decks 8d HDG 6"/12" (the canopy's blocked edges too, off its `DiaphragmSpec`)
  and W-BW-SCREEN's 7/16" ZIP 304 `S8ACN` at 4" edges.
  **Every authored schedule is counted (decision #147):** walls bright 8d at 6"/12" off
  `plan/framing_standards.WALL_SHEATHING_NAILING`, subfloors glued + WSV212S off `SUBFLOOR_FASTENING`,
  PVC trim and the Trex box sides off `Material.trim_fastening`, the HL angles' bolts and lags
  derived from the grip (`notes/hl_site_bolts.md`). S-001 lists only the special ones.
  Blocks are on the STUD module, every OTHER stud, at 32" from the wall's LAYOUT LINE (girts
  run their own 24" module) — 32"x24"=5.33 ft2 is the crossing tributary in
  `notes/catlin_truss_engineering.md`. Block phase is solved for 32", not 16" — reusing the
  stud phase puts half a facade's segments on the wrong parity.

- **The 2" cavity breathes in at the base, out at the N/S band, and drains at every head**
  (2026-10-29, decision #99; `notes/metal_trim_kit.md` "Wall base stack", "Band outlet",
  "Closure inventory"). Base: K2 Z → a 2"x2" perforated aluminium inverted U on the pan →
  steel base trim with its foot raised 1" (S+1", EPDM where its leg laps the U) → the panel
  end on a perforated strip (no pads); the starter girt and blocks start at S+2-1/4", so no
  KDAT touches aluminium. Net free area 83 cm2/m (DIN 18516-1: 50). Heads: a steel K6 cap
  floors the cavity over every metal-wall window and laps the 58114XX by 1"; the panel end sits
  on a strip; heads are NOT outlets. Band: a 1" outlet strip under the Transition Trim at
  +10'-5 1/2" (77 cm2/m); the upper panel hangs 1/4" over the trim's shelf on no strip (BBD75 p.40). At the four mixed corners the band ends 1/16" short of the BBD75 side's C-Closure, under the corner leg that rides the C (`resolve/cladding_trim/corner_closures.py`). All DERIVED (`resolve/rainscreen_closures.py`, `rainscreen_strips.py`,
  `opening_head_cap.py`), graded by `integrity.rainscreen_cavity`, billed in `[bug_screens]`.
  Sills, eaves, rakes and corners stay closed; jamb buck returns are a hold point. **The top
  stays closed: the roof deck oversails to the girt face**, pinned by
  `test_rainscreen_closures.py`. Clip it back to the sheathing and the whole cavity opens into
  the eave.

- Girt course module counts from the SILLS' datum (the storey datum), phase ZERO
  (`course_datum="framing-base"` + `course_offset=inch(0)`), not the wall base and not the
  plate, which stands 3/4" higher on the subfloor (decision #110): the story pole reads
  23-1/4" + 24k off the plate. One module
  runs unbroken from wall base through the gable rake, breaking only at a starter (band
  bottom), a top course (level wall), and a rake nailer (gable's raked top, field one board
  clear).

- NEW-OPENING RULE: head on a 24" multiple above the storey datum (24/48/72/96"; 3/4" less
  above the sole plate), or sill 3-1/2" above one — this phase is the only one keeping every bay ≤24.00"
  (`structural.girt_course_spacing` FAILs otherwise) (→ DESIGN-LOG.md, "Shell: framing
  module and envelope").

- Windows are OUTIE, mount plane 6" out from sheathing on the outermost furring layer's
  outer face (derived, never authored, so unaffected by cladding-depth changes).
  `structural.truss_wall_opening_support` keeps every RO jamb within a flange's bearing of
  wood.

- **No membrane laps onto the foam at an opening** (2026-10-30, decision #102): the foam face
  there is the back of the 1/2" slot behind the KDAT posts. A pre-foam "raccoon" on the buck's
  wall side, front edge and a 4" sheathing band goes on before the posts, and the foam laps it;
  posts take a 2" band on the outer face only; the pan's drip coat runs the sill course face and
  underside (`resolve/opening_raccoon.py`, `notes/opening_flashing_spec.md` §3). Never wrap a girt.
  Metal stands on the membrane, never behind it: the trim sweeps off its bearing face, the sill
  upstand rises to the unit, and every window pan (garage too) tucks behind the sill trim (2026-11-16).

- Cladding faces are derived off sheathing in `params/cladding.py`: E-W (PBR) 7.25"
  (`_WALL_OUTBOARD_IN`), N-S (board-and-batten) 6.75" (`HOUSE_NS_OUTBOARD_IN`, read by
  `HOUSE_CLADDING_Y_FT` and `sunken_garden`'s `house_ext_layers_in`). The court's north line
  is the brick face less 3/8" (-10"), not a gap off the cladding. Exterior devices in
  `plan/electrical.py` still need checking by hand.

- The Swinburne truss (vertical `laid="edge"` framing) is one swap away:
  `resolve/framing/truss_frame.py` sits behind its own predicate, the girt frame is a
  sibling on `standoff="block"`, and the old layer tuple survives verbatim as
  `EXT_2X6_SWINBURNE` (referenced by nothing) — revert steps in
  `notes/outie_window_truss_detail.md`.

- R-value card reads R-43.5; honest is ≈R-39.8 wood-only / ≈R-37.9 with girt screws counted
  (blocks are framed, not a `CavityFill`; girt credited its own R though outboard of the
  vent gap). `wall_r=40` is met wood-only (39.85) and 2.1 short with fasteners in — don't
  read either number as the other. See engineering note §7, §7.1.

- Stud bay is FIBREGLASS, not mineral wool, EXCEPT tub deck, saunas, plant rooms, and
  `_GARDEN_FRAMED_STUD` — do not sweep those next time (list in `plan/assemblies.py` above
  `EXT_2X6_SWINBURNE`).

- **Wall board policy (2026-10-23).** Walls are 1/2" regular (`INT_2X4_PARTITION_HALF` and its
  siblings, `*_HALF` in `library/assemblies/partitions_half.py`). Ceilings stay 5/8" (rafters
  and trusses at 24" o.c.). The walls that keep 5/8" are the ESS closet (advisory owner rule),
  `W-B-STR`/`W-B-STR3` (Type X, R302.7, "do not retype it back"), the garage walls and the
  `gwb-stem` band, and `FO-S-STAIR`/`FO-M-STAIR`'s `gwb-well` linings (the joist clip is struck behind them).
  "Regular" means standard weight, never lightweight (UltraLight) board.
  Upgrade boards are all 1/2" and are swapped by material only: `gwb-ar` on hall and stair faces
  and in the mudroom, plus RM-S-BED1/2/3 faces (2026-11-28: lower 48" on BW1-BW4, full height on SS2 and the exterior linings, where a band breaks window returns; not BD1/BD2) (a supply-yard item: 1/2" standard-weight regular or Type C is an accepted
  substitute where it is not readily stocked at a reasonable price); `gwb-mr` on bath faces and the laundry (BATH2's two closed shower walls are DensShield glass-mat, `gwb-glass-mat`, 2026-11-06); `gwb-c` (Firecode C) on solid acoustic walls and the staggered `_X_HALF` partitions.
  STC upgrades go only where `advisory.acoustic_adjacency` finds a sleeping room sharing a wall
  with a noisy room and no door between them. Resilient channel is dropped on the door walls
  (undercut doors leak more than a channel saves). Bath ceilings are 5/8" mold-resistant via
  `Room.ceiling_lining`. Owner's rule and the reasons: DESIGN-LOG.md, "Wall board policy (2026-10-23)".
  W-S-BD1/BD2 stay 5/8": IR-761's 1/2" Type X + channel build tests 43-46, under 45 at its lowest run (2026-11-28 amendment).

- `INT_2X4_PARTITION` has NO insulation. Exception: `W-S-SS2` uses `INT_2X4_RC_HALF` (resilient
  channel, STC 42 cited) instead of a batt.
  - Rated STC 34 (USG SA924/UL U305/U314) at 16" o.c. — do not difference against the old
    insulated 36; different test series. Card over-reports it too: no `CavityFill` means
    `analysis._layer_rsi` bills the stud layer as solid SPF (R-6.4 vs honest ~R-2.5-3),
    harmless only because `INT` excludes it from `mn_energy` — never quote the card here.
  - Knowingly left uninsulated (fix, if wanted, is a retype to `INT_2X4_RC`, not a batt):
    `W-A-BATH-S`, `W-M-HS3`. `W-M-HS3` (laundry ↔ living) is a decision, not an oversight
    — see DESIGN-LOG.md, "The laundry is not acoustically treated".
  - **`W-S-SBS`, `W-S-BW1`, `W-S-BW2`, `W-S-BW3` and `W-S-BW4` are plain 1/2" partitions
    (2026-10-23).** Each has an undercut door into the hall, so the channel's STC does not
    reach the room. `W-S-BD1`/`W-S-BD2` keep the 5/8" `INT_2X4_RC` (cited STC 48), the only
    cited channel wall that clears 45; the 1/2" channel cites 42.
  - **`W-M-BDN1` returned to `INT_2X4_PARTITION` on 2026-09-30.** The ensuite serves this
    bedroom's occupants; removing the channel avoids a 1/2" face step where it meets
    `W-M-BDN2`. Its bathroom face and the 3 1/2" plumbing cavity remain in place.

- `INT_2X6_BRG` (now `INT_2X6_BRG_HALF`) has an EMPTY cavity and no channel. Two segments of
  it stand between a sleeping room and something noisy: **`W-S-C2C`** (RM-S-SUITE ↔ the second
  storey's east rooms) and **`W-M-C2`** (RM-M-BED's line continued north past N-M-C1). Both are
  accepted gaps (2026-10-23): their faces carry `gwb-mr`/`gwb-ar` swaps, not a channel, because a
  channel would step a face in the open where neither has tees at both ends (see DESIGN-LOG,
  "Wall board policy (2026-10-23)").
  - On `W-S-SS2` the channel is on the NORTH face, BATH1's; the south face is the study void's
    north edge and the spiral rail's 1 3/4" clearance is measured to it.

- Cladding split by orientation: `board-batten-24` (1,678.3 SF, Metal Sales **BBD75-1212**,
  24 ga concealed DIRECT-fastened PVDF, **12" net coverage**) on the 20 east-west-facing
  walls; **`pbr-panel-24`** (1,416.6 SF) on the rest. The north and south walls select
  BBD75 assembly variants in `plan/assemblies/board_batten.py` (→ DESIGN-LOG.md,
  "Shell: framing module and envelope").
  - **Every metal face on the property is 24 ga PVDF Linen White (81) since 2026-09-14**, and
    the gauge is not a preference: at Metal Sales PVDF *is* a 24 ga product (the 24 ga colour
    guide is the PVDF palette; the 26 ga guides are MS Colorfast45, which is SMP), so the
    authored "26 ga PVDF" on the E/W walls and the garage was probably not a purchasable
    combination. Secondary reasons: hail (Twin Cities corridor, insurers exclude cosmetic
    denting, 24 ga dents and oil-cans less — gauge has ZERO corrosion effect) and one colour
    on every face, which also neutralises St Paul §63.110's advisory on street-facing
    materials. Linen White is the highest SRI in the Metal Sales line — SR 0.73 / TE 0.86 /
    **SRI 89** — which is the point: bounce daylight into the tree-shaded rear gardens.
    Caveat: SRI is NIR-weighted, no visible LRV is published, and it is NOT a low-gloss
    colour. **Two new house-local tags, `pbr-panel-24` and `corrugated-panel-24`**; the 26 ga
    rows stay at 0 SF as documented reverts. Tags read the GAUGE, which is why they had to
    move and `board-batten-24` did not.
  - Thickness stays 1-1/4" — LOAD BEARING for the same four consumers listed above
    (`_WALL_OUTBOARD_IN`, `HOUSE_CLADDING_Y_FT`, `house_ext_layers_in`, `plan/electrical.py`).
    `skin_family="standing-seam"` must stay on BOTH panels or the flush zero-overhang edge
    reverts to fascia-and-drip-edge on all four edges. `exposed_fastener` is deliberately
    ABSENT (`T09150HWAM` is 1,634 field: 1,009 E/W PBR, 604 garage, 21 entry screen, plus 427 sidelap
    stitches as `SL2 #14 Bi-Met 300`; skin above the plate included).
  - Ten separate registrations render the appearance across `ui/src/three/materials.ts`,
    `ui/src/nordic/palette.ts`, `emit/gltf/palette.py`, `emit/draw/palette.py`,
    `ui/src/components/DetailCanvas.tsx`, and `emit/draw/elevation_finish.py`'s
    `_BATTEN_PITCH_M` — each silent if missed; full list (→ DESIGN-LOG.md, "Shell: framing
    module and envelope"). The `elevation_finish.py` one is the trap: without its
    finish-first branch it draws 16" seam pitch, not 12" battens. Both `_BATTEN_PITCH_M`
    and `ui`'s `BATTEN_PITCH_M` carried **20"** until 2026-09-14 — authored against no named
    panel and never re-struck when one was named — and `_CORRUGATED_LAP_M` carried 32", which
    is the ROOF coverage where the wall is 34-2/3". Both drew a line where no joint is. The
    ui's `ribHalfWidth` is a FRACTION of the module, so it had to be re-struck with the pitch
    (0.05 -> 0.0833) to keep the drawn cap at 2".
  - **Metal trim is a derived kit, not authored runs** (2026-10-27; basis and counts in
    `notes/metal_trim_kit.md`). A material's `trim_kit` (`model/cladding_trim.py`: `PBR_KIT`,
    `BBD_KIT`, `CORRUGATED_KIT`) names a `TrimProfile` per condition, and `resolve/cladding_trim/`
    sweeps it from the published section: base, wide/corrugated outside corners, the BBD75 band
    (one run per N/S wall segment, at +10'-5 1/2", Linen White like the panel, cut at
    D-S-BALCONY; over the balcony the authored `TR-SG-BAND-W/E` stands in for it), window/door/small-RO opening trim (every door takes the kit head), and the
    W-BW-SCREEN ends. The `TR-H-CORNER-*` runs are gone; `TR-G-STEMZ-*` stays (Metal Sales PVDF
    flat on the stem band). Every exterior dark is coloured from `plan/exterior_palette.py`
    (`METAL`, `WINDOW`; `notes/exterior_darks.md`). `takeoff/cladding_trim.py` bills it by part and stock length with closures,
    sealant and fasteners, and the roof's eave/rake/closed ridge as Image II pieces; prices are
    `prices.toml [cladding_trim]` (estimates) and the panel $/SF rates were cut 12% (an assumption, no source).
    A window frame box stops at the mount plane (`test_cladding_trim_frame_box.py`); a hydrant
    bore under 6 in takes no trim. The garage ridge is the vented peak (52131XX over Profile Vent 6441899
    on 6540000 clips, 2026-11-01); Profile Vent's NFA under the clip is the open Metal Sales question. The house rake is stock 52126XX; the jamb, sill and head
    brakes are site bends from 24 ga flat (`notes/metal_trim_kit.md`).
  - The panel is **Metal Sales BBD75-1212**, 12" coverage, 24 ga (re-named 2026-09-14; the
    tag `board-batten-24` reads as the GAUGE and does not change). **BB75-1111, named
    2026-09-11, is the CLIP-fastened sibling** — its wall-base detail wants a clip and two
    screws where BBD75's wants one screw at the nail strip, which is the model §6 of the note
    has always used. Structurally identical (both guides publish 43/58 psf at 2'-0"); BBD75
    is cheaper to install (~9% fewer panels, ~840 screws and no clips against ~2,000 and
    ~1,000). 12" is 3.0x PBR's panel count, which is why `prices.toml` labour sits near the
    top of its band. **Panel length maxes at 20'** (recommended, p.13), so the 31.4' gables
    joint with Transition Trim 55536XX at +10'-5 1/2" (`BBD_BAND_JOINT`; +19'-0" until
    2026-11-19): the lower panel is 11'-4 15/16", the upper 19'-9 3/4" to the gable peak, so the
    joint cannot drop below ~123.5". It sits just over the balcony, where the trim, braked
    longer (`TR-SG-BAND-W/E`, `params/sunken_garden.py`), oversails the deck edge as its rear
    flashing; the band girt lands on the 120" course. Never move it without both limits.
    `integrity.cladding_trim_fit` measures that run up the whole facade. PBR and corrugated run
    to 45'.
  - A MANUFACTURER READ, not an engineered item, since 2026-09-22 — `wall_panel/W-A-N1` is
    RETIRED (DESIGN-LOG; note §8). The guide's p.13 row is authored as
    `Material.published_cladding` on `board-batten-24` and `structural.cladding_wind` grades
    it BOTH ways: bending d/c **0.315** outward (18.27 psf ASD vs 58) and **0.317** inward
    (13.64 psf ASD vs 43 — **inward governs**, by 0.7%; note §5b). Footnote 2's exclusion
    ("does not address web crippling, fasteners, support material or load testing") is
    printed on every finding and answered by the guards: the maker's NAMED screw at the
    maker's spacing into wood thicker than "1x". The NDS §12.2 withdrawal (**0.182**, 1-1/2" screw) and
    AISI S100 pull-through (**0.118**) are the `structural.cladding_fastener` ADVISORY — no
    item, no seal. Permit line: "Exterior wall covering — wind pressure" (blocking). The
    drift guards refuse the row if the girts widen past 2'-0", the coverage, screw, member or
    gauge change, or the wind basis rises — the screw's LENGTH is increase-only. PBR stays prescriptive on Metal Sales' own PBR CTR
    (1/2026): **318 psf** at 2'-0" in 24 ga, 236 in 26.
  - **The substrate question is closed by the CODE, not by a letter.** IRC R703.1.2 asks for
    a wind-load path by ASTM E330 test or by design analysis and says nothing about a solid
    substrate; BBD75-1212 lists an ASTM E 330 Load Test; and the allowable table is indexed
    on FASTENER SPACING from 2'-0" (narrowest) to 6'-0", so a 24" girt is at its strong end.
    The 07/2026 CTR's sheathing-only summary badge is a copy artifact — the same row says
    `10" & 12" COVERAGE` on a sheet showing ONE panel at 11". No Tech Services letter needed.
  - **58 psf is kept although a newer sheet publishes 75.** The 07/2026 CTR re-publishes this
    panel at 42/75 off a LOWER section, which is not reconcilable in either limit state
    (scaling 58 by the section ratio gives ~25-29, not 75). Recorded, not adopted; a question
    for the Rogers branch when quoting, not a gate. **BBD75-1212 also carries no product
    approval at all** — the CTR scopes FL47647.1 to "BBD75-1010 only", and BB75's is "over
    Sheathing". Florida approval is not a Minnesota requirement.
  - ESR-4729 DOES NOT COVER THIS WALL — Western States' ROOF-panel report, 24 ga min over
    16 ga steel. Do not reintroduce it. Of eight surveyed, only Western States and Metal
    Sales permit open girts, and Western States publishes no load data at all (doc 4209-22,
    read in full) — substituting another forces a second girt course or a continuous deck.
  - **The B&B screw is 304 SS and a counted part** (owner, 2026-10-31; decision #105): 842 ea,
    `panel_fastener_part` on `board-batten-24` with no pitch, so one per panel per GIRT at the
    girt band's own 24" (the tributary `cladding_wind` grades), `[hardware]` "10A150TQPSSN"
    (ST Fastening, stocked; no stocked 316 was found). The A153-D option is dropped.
  - Cladding screw is **#10-12 x 1-1/2"** since 2026-09-22 (owner, D3): withdrawal 0.334 →
    **0.182**, tip still inside the girt. Metal Sales stocks only the 1" (8243100, plated).
    Before that the stocked **1"**, wood-point (Type 17), 316 stainless or
    ASTM A153 Class D HDG — **REVERSED from the 2" specified 2026-09-11 to 2026-09-14.** That
    2" rested on one clause, "fasteners should extend 1/2" or more past the inside face of
    the support", and the clause does not carry it: the GIRT is the support and the tip
    emerges into a vent gap and then ccSPF, buying nothing; the same rule yields 0.034" of
    thread on the guide's own 7/16" OSB row against 0.596" here; and the load table footnotes
    fasteners out by name, so NDS §12.2 governs the fastener and every length passes it.
    **2" is affirmatively rejected** — its tip stands 0.476" into a 0.500" vent gap, 0.024"
    off the ccSPF, so ~840 tips are one thin girt or one overdrive from the foam. Nothing
    longer than 1-1/2", ever. A drill point would ream its
    own thread out of the nailer. PBR's face screw stays 1-1/2".
  - **The EPDM washer is the 100-year limiter, not the screw** — 15-40 yr against 300-series
    stainless in painted Galvalume "matching the expected life" of the cladding (MCA 09/2025)
    and painted AZ50 at 50-375 yr. Annual look, washer campaign ~yr 30-40, painted heads on
    the order. **Capped-head screws were reviewed and rejected (2026-10-27)**: the ones
    offered have carbon shanks (into treated KDAT) and the domed-washer ones are 304 and too
    long. Instead the order confirms a stainless bonded washer and a 24 ga steel rating, and
    the crew drives with a depth-setting nosepiece, never an impact. Sidelaps are a 304
    bi-metal 1/4-14 x 7/8" lap screw (no wood behind a lap); corrugated is screwed in the
    VALLEYS. Record: `library/hardware/fasteners.py`, `prices.toml` [hardware].
    Ranked after it: base-of-wall salt zone (ungraded here), treated-wood contact
    (KEEP THE GIRTS — `notes/board_batten_girt_span.md` §7.10; read the end tag before
    ordering and upgrade the BACKER coat), sealants, then paint.
  - Revert = select the corresponding PBR assemblies on the twenty walls; `pbr-panel-24` and its
    `prices.toml` row stay live on the other elevations. The `pbr-panel-26` /
    `corrugated-panel-26` rows sit at 0 SF as the gauge revert.

- Every exterior corner is construction-correct, 4-stud. Layout grid is struck from the
  building's outside sheathing corner: all four facade lines origin `+0.0000"`; 217 of 241
  exterior module studs land on exact 16" multiples (24 exceptions are the corner posts);
  all 31 exterior windows centre on that grid.
  - `EXT_2X6` and `PLANT_EXT_2X6_HUMID` carry `corner_style="4-stud"` (`preferences.toml`'s
    `[framing] corner` states it once) — valid because the continuous exterior foam, not the
    post cavity, is the primary insulation. `resolve/framing/solver.py::frame_model`
    resolves a corner's style from BOTH incident walls (→ DESIGN-LOG.md, "Shell: framing
    module and envelope"). `GARAGE_WALL_2X6` stays 3-stud (no continuous exterior foam);
    `structural.corner_style_matches_preference` is scoped accordingly.
  - The corner box is RETIRED for the girt band (courses butt at the corner, nothing
    full-height to cap); `FramingSpec.corner_cap`/`TrussFrame.corner_box` still fire for any
    band that asks (`EXT_2X6_SWINBURNE` still does).
  - Sheathing meets edge to face at an L, never overlapping: the `framing_owner` wall's panel
    runs through the corner and the other's edge butts its back
    (`ResolvedJunction.sheathing_through`); every other layer mitres 45°.
  - **Sheathing is laid sheet by sheet** (decision #146, `SHEET-LAYOUT-STANDARD` in
    `plan/framing_standards.py`): every vertical joint lands on a member centre with 7/16"
    of face under each edge (`structural.sheathing_edge_support`); collinear walls are one
    run. Moving a stud, king or opening moves the joints and the sheet count
    (`notes/sheet_layout_oracle.md`, W-G-S by hand).

## Guide text pruned 2026-12-25: guide/basement.md

As it stood before the guide was cut to live rules. History, not instruction.

### Basement

- **Slabs.** Basement slab: 2" XPS at **>=25 psi** (R-11.1 whole-assembly against an owner
  target of R-10; PASSes `code.energy_prescriptive`'s R-10 slab row). Detached garage slab:
  1" at **40 psi** — a loaded wheel is a contact patch, not a distributed floor load.
  `RM-GARAGE` is `conditioned=False`, so nothing grades the garage number.
  - Do not assume a psi change is priced: `library/materials/`'s `xps` tag has no
    compressive field and `prices.toml` keys XPS on **thickness only**, so 25 psi and 40 psi
    board bill identically here though 40 psi runs ~20-35% over in the yard. XPS price rows
    ARE qualified by `thickness_in` (`cli/prices.py`'s `envelope_layers`), or any
    foam-thickness change would price at $0. `test_catlin_reference_parity.py` carries no
    `DECLARED_DIVERGENCES` entry for the basement slab; catlin matches the reference detail.

- **Foundation wall assemblies** compose `library/FOUNDATION_WALL_{8,12}_XPS4_CORE` plus a
  house-local skin — the core must not drift between the variants.
  - **Minnesota requires WATERPROOFING, not dampproofing, and there is no rung below it.**
    Minn. R. 1309.0406 subp. 1 deletes IRC R406.1 in its entirety; subp. 2 names eight
    acceptable materials, with no high-water-table precondition. The `waterproofing` layer
    is a **60-mil self-adhered rubberised-asphalt sheet at 0.05 perm** (Bituthene 3000;
    Polyguard 650 / MiraDRI 860 as equals) — subp. 2's item 5.
    `code.MN_1309_0406_waterproofing` grades the layer's MATERIAL against that list, so
    repointing it at anything
    else is a FAIL, not a silent downgrade; it was `air-barrier` (Tyvek, 54 perm) until
    2026-09-12 and PASSed on presence alone. Insulation goes OVER the membrane.
  - **The wall dries INWARD only, so the interior face must stay vapour-open.** No poly, no
    vinyl wallpaper in the basement. Both walls PASS the cold-snap screen only since the
    membrane tightened (→ DESIGN-LOG.md, "Basement").
  - **No dimple mat and no below-grade protection course, by decision.** Nothing outboard of
    4" of mastic-bonded XPS can take a mechanical fastener. Free-draining stone against the
    wall does the drainage: since 2026-10-28 it is MODELLED, `FootingBedding.wall_column`
    (`DrainColumn`, 16" of #57 on the house from the excavation floor to 12" under the strip
    grade; 12" on the court's W2/E2/S heels, to the same line), and the over-dig around it is
    `plan/earthwork.py` `EX-HOUSE`. Both bill in `prices.toml [excavation]` (cut, haul-off,
    backfill, cap, drain-column stone and fabric); the two old allowances are retired.
    **16", not 12"**: the width is off the foam face and R405.1 wants 12" past the FOOTING
    edge, which projects 2-4" — `code.R405_1_foundation_drainage` grades it. **Backfill in
    ≤8" lifts, light plates within 3' of the foam, and only once the deck braces the wall
    tops (R404.1.7)** — an `insp/foundation_backfill` item. Do **not** author a perimeter
    `FrenchDrain` for it: it would bill the stone twice. **The cut is a presumed OSHA Type A**
    (2026-10-29): a 3 1/2' plumb toe and 3/4:1 on the ≤8'-deep house sides, 3/4:1 on the
    court, so the lip stays 5" inside the 50' lot; `integrity.excavation` fails a lip past the
    parcel, and a B or C soils report means shoring, not a flatter slope. Hand oracle:
    `notes/foundation_aggregate_and_backfill.md`.
  - **No Form-A-Drain (2026-09-23).** Its inlet sits at the footing base, which here is the
    TOP of the 7" stone bed; the bed-bottom tile is what keeps that bed dry, and a dry bed is
    the point of it. No XPS under a footing either (creep). (→ DESIGN-LOG.md, "Basement")
  - **No membrane on the sunken-garden court walls (`W-SG-*`), and that is deliberate** —
    subp. 2 reaches only walls that also enclose below-grade interior space, and none of
    them does. They get drained backfill instead, which relieves the thrust that a coat
    would not. It does not change their R404.4 case either way — sliding is graded on the
    closed court loop at FS 1.73 (`retaining_system/W-SG-ARCH`), not on these walls
    individually (→ "Sunken garden court").
  - Skin: `BASEMENT_12`/`_8` cover the XPS with a 1/8" `foundation-coating-acrylic-tinted`
    (Styro Industries Tuff II, stock Concrete Grey over Sticky Mesh HD; darkest stock
    colour, owner 2026-11-12, independent of `METAL`; legacy tag retained) banded from 6"
    below grade to the wall top, `Layer.extent` off the `GRADE`
    datum so a grade lift grows it with no edit. Do not revert to the old
    `foundation-protection-panel` alternate (kept, priced, as a named alternate only) — its
    joint permeance is unpublished and makes `building_science.condensation` report UNKNOWN,
    where the coating PASSes (→ DESIGN-LOG.md, "Basement"). **That coating is the
    above-grade exposed-XPS band only**, ~276 SF of a ~1,016 SF face: a UV and impact skin,
    not a below-grade protection board. There is no below-grade protection course.
  - `W-B-S1`/`W-B-S4` use `BASEMENT_8` (no stucco) for ~37 SF of coating. Court segments
    carry **no skin at all** (XPS sits inside `W-B-BRICK`'s ventilated cavity).
    `BASEMENT_8_GARDEN`/`_GARDEN_PARGE` were **deleted 2026-09-12** (#72: a tag nothing
    references is deleted); the revert is in git, pointed at from `plan/assemblies.py`.
  - Pour thickness: only `W-B-E1`/`E2` are `BASEMENT_12`. **`W-B-E1` cannot thin**: the
    fireplace brick bears on its pour's inside face (`notes/east_breast_bearing.md`); E2
    matches it. 10" was weighed and declined 2026-10-11. The other nine segments are 8" with `#5 @ 41" o.c.` vertical steel
    per IRC Table R404.1.2(8). `W-B-STR`/`W-B-STR3` and the whole x=18' line (`W-B-CS`/`-CS3`/
    `-CS2`/`-CN2`/`-CN`, decision #112) are 2x6 bearing **stud** walls: no interior pour is
    left. Do not retype any of the nine to 12" without
    cause — `structural.foundation_unbalanced_fill` FAILs correctly otherwise.
  - Cladding: `N-B-BRICK-W`/`-E` sit on the backup's bare XPS face, `inch(-4.06)`; the
    veneer's clear cavity is **1.94"** (IRC R703.8.4 min 1"), brick to studs 6 1/2" (2026-11-04,
    no EPS). Never re-strike this node off a parge finish face — it must sit on the foam
    itself (→ DESIGN-LOG.md, "Basement"). Walls align on
    `face("concrete-ext")`: the workshop gained 4" of clear on the inside
    face, and `clear_face` (the finish face) shows it (`notes/basement_to_framed_wall_detail.md`).

- **Sauna (`RM-B-SAUNA`), re-laid 2026-11-25** when it gave its north 2' to the bath:
  clear box x 122 1/2"..210", y 9 1/4"..90 3/4" (7'-4 3/8" x 6'-9 1/2"), ceiling underside
  **84 1/16" AFF**. Seating in `plan/sauna.py`, sizes in `plan/sauna_types.py`; construction:
  `notes/sauna_seating.md`.
  - Two full-depth decks against the west wall, both **80 9/16 x 28**: upper lying bench at
    **42"**, lower deck at **24"** carrying the armless recliner and its 26 x 80 x 4" mattress
    at its south end (feet to the window). Access step **14 x 10, 12"** at x 179 1/4"..193 1/4",
    y 68"..78". The reading platform is catalog-only. The east aisle holds the step, the
    floor drain and the heater (US Harvia HPCS11U1H/PC110E, 10.5 kW, SE corner, x 192..207",
    y 12 1/2..28 1/2"). No shower: the rinse is the bath's (`FX-B-BATH-SH`).
  - `D-B-SAUNA` is on `W-B-CS` (y 51"..75"), swinging out to the gym. `W-B-SA-N` (2x6 sauna
    liner wall, y=95 3/8") is the bath's wet wall: its bath face carries glass-mat board, the
    shower, WC and lav, and every drain, vent and the condensate drop rise in its bays.
  - Condensate (`PR-B-COND`, `PR-B-COND-HP2-GYM`) drops in `W-B-SA-N`'s 198 3/4"-211 3/4" bay
    and ends in a 9" air gap over the floor drain, which keeps its trap wet.
  - Vents: `REG-B-SUP3` is a ceiling hatch over the heater (199 3/4", 20 1/2"), fed by
    `DU-B-ERV-R-SAUNA-SUP`; `REG-B-EXH2` low on the west wall (38/38 cfm, sealed door). Both are
    house-local `REG-T-SAUNA-VENT-SUP`/`-EXH` (ProSaunas aspen sliding hatch on a 4" boot).
  - Lighting: `LR-B-SAUNA-WEST`/`-SOUTH` along the lower deck's exposed edge at 16" AFF, split
    at the recliner's head, one switch; PSU on `W-B-SA-W`.

- **Bathroom (`RM-B-BATH`), north of the sauna since 2026-11-25, mirrored 2026-12-21.** Clear x 120 1/4"..212 3/4",
  y 100"..153 3/4" (34.5 sf), ceiling 84 3/16" under a 12 3/4" service cavity (R305 7'-0").
  One door, `D-B-BATH` (32" privacy swing at `W-B-BT-N`'s west end, RO x 127 1/4"..161 1/2"), hinged
  on its west jamb and swinging OUT into the hall's lobe, off the stair-to-gym path. **Open, the leaf
  crosses `D-B-SHOP`'s RO: owner accepts.** Its king stands 1/4" west of `DU-B-ERV-R-BATH`: move
  neither alone. On the south wet wall, west to east: a SEKTION 24 lav (centre 132 1/2"), the Drake WC
  (160 1/2"; 16" to the lav, 16 1/4" to the pan), and a 36x36 neo-angle pan in the SE corner
  (`FX-SHOWER-36-NEO-B-COMBO`, rotation 270: 16" cut NW, pivot door hinged LEFT at the north end,
  opens 90 degrees; 408.6 by hand 1,059 sq in.). The WC corner stands 1.1" in the door's 24" front
  zone (advisory). The valve (x=201 3/4") shares the 198 3/4"-211 3/4" bay with the condensate drops:
  hot drops at 206 1/4" (lagged, 0.4" clear of `PR-B-COND`'s pipe); cold drops one bay west and bores `stud-005`.
  Drains: one 3" `PR-B-SAUNA-DRAIN` under the wall from x=172" west; the floor drain and shower reach its
  head on 2" (`PR-B-SAUNA-FD-DROP`). Individual vents onto `PR-B-SAUNA-VENT`'s 2" header over the plates.
  `CO-B-SAUNA-HEAD` is a floor cap at (172", 141 1/2"); keep 24" clear round it. QWALL-2 acrylic
  surround `WP-B-BATH-SURR` (36" on `W-B-SA-N` and on `W-B-CS3`, both glass-mat). Mirror and VALLMORA over the
  lav, GFCI and hand towel on `W-B-BT-W`, TP on the vanity's east side, shower towel bar on
  `W-B-BT-N` east, switch at the door's latch side, can `ED-B-BATH-CAN1` over the open floor. Exhaust
  `REG-B-EXH1` is a ceiling valve on its own radial at (184", 145"), by the shower door and across the
  room from the door's undercut.

- **Water heater niche (2026-12-21).** `EQ-B-WH` stands at (143 1/2", 243") in the old bath's
  footprint, part of `RM-B-STAIR` and open to its lobe on the whole south side: not ducted.
  **Never put a door on the niche, the stairhead or `D-B-GYM`** without re-reading
  `notes/basement_winter_heat.md`: Rheem's 700 ft3 is met only by counting
  connected air (`ST-B2M`'s well, the leafless `D-B-GYM`), our reading; Rheem has no doorless-niche rule. `ED-B-WH-RC` behind
  the tank at 78"; a keyless light and switch (`ED-B-WH-ALCOVE-*`, tags kept) on `W-B-STR2`. Both risers
  are in `W-B-BA-E`; `PA-B-WH-XTANK` (11" across, drawn 4") stands in the SE corner 6" off the heater, so
  the cold drop stays at y=18'-2 1/2".

- **Hall and circulation.** The hall runs from the stair foot south, west of `W-B-CN2`, the
  full way to the bath's door (`D-B-BATH`) at y=13'-0", and widens west into a lobe since
  2026-12-21: `W-B-HALL-W` stands on x=10'-0", collinear with `W-B-STR2` and flush with its hall
  face (x=10'-3 1/4"). Its `vertical_datum` keeps it OUT of the stair line's stud module, whose
  phase the `W-B-STR*` ducts and `W-M-STRW`'s backing are set to. `W-B-BT-NW` is the 2" stub to the
  bath's west-wall line. `W-B-BA-E` (niche east side, free end at y=18'-0", holds the heater's two
  risers) is aligned 1" west of the x=14'-0" node line, so its hall face (x=14'-2 1/4") is flush
  with `W-B-WELL`'s 4 1/2" (2026-11-16). All part of `RM-B-STAIR`'s loop. Circulation is stair -> hall -> gym (`D-B-GYM`) -> `D-B-PLAY`, and
  stair -> hall -> `D-B-SHOP` -> workshop, which is also the equipment route (3'-0" leaf). There are now **no doors through a
  concrete pour** — `prices.toml`'s `concrete-window-bucks-and-blockouts` row drives to zero
  and is kept there under the `glazed-green-brick` convention.
  - `D-B-GYM` is on the hall (not the workshop), same uid. Since 2026-11-25 it is a 36"
    doorless RO (no leaf) with a mat reducer on `W-B-CS2`, 7" north of `N-B-C1`; `FT-B-CS2` stops short of it
    with a 20" slab bridge (`params/foundations._START_EXTENSION`).
  - The workshop is a room (not a corridor) with `D-B-SHOP` (3'-0", in `W-B-HALL-W`, RO
    y 13'-7".."16'-9", leaf swings west). **Furnace room and workshop are one room since 2026-12-21**
    (`RM-B-WORKSHOP`, UTILITY, painted, 500 lx): `W-B-CW`, `W-B-CW3`, `D-B-FURN` and
    `RM-B-FURNACE` are gone, their crossings run in free air, and its nine Q1 strips are one
    3-way group (`ED-B-WORKSHOP-SW` / `ED-B-FURNACE-SW2`).
  - `W-M-CLN2` (upper storey) and `W-M-CLN` stack on nothing (`W-B-CW2` went 2026-12-21; both
    nonbearing). `W-M-CLN2`'s load routes into the deck instead via two `JoistReinforcement` blocking entries
    in `params/main_deck.py` at x=14'-6"/16'-9", `at` y=**217"** (not 216" — equidistant
    between the 208"/224" joist lines). These two entries must stay **LAST** in
    `_WEST_FLOOR_REINFORCEMENT`.
  - `RM-B-STAIR` (not a `EXPOSED_SERVICE_OCCUPANCIES` room, unlike the workshop) covers the
    hall's ceiling, so `mep.run_in_finished_volume` (3" tolerance) grades pipes there.
    Any route between the sauna and the ERV crosses this space (`DU-B-ERV-R-GYM` does so at
    its south end, on x=17'-0"; `PR-B-SAUNA-VENT` at y=10'-6"). **They were boxed out by `SF-B-HALL` until
    2026-09-13; that bulkhead is RETIRED and `RM-B-STAIR.exposed_services` carries the room
    instead** — the owner accepts exposed services down here, the same call `RM-B-GYM` makes.
    Both runs are still held to the 6'-8" headroom line (duct bottom 87 1/8", vent 85 1/4"),
    and the declaration also takes `DU-B-ERV-R-BATH` and `PR-B-HW-SUITE` — two shallow
    crossings the 3" allowance had been tolerating silently — out of the ceiling comparison.
    Do not re-box either run without re-reading the declaration. `PR-B-HW-SAUNA`
    crosses the hall at x=14'-8", `PR-B-CW-SAUNA` at x=17'-2 1/2".
  - Lighting/outlets: three `ED-T-LT-CAN4` on `CKT-LT-BSMT` (off backup) at x=190",
    y=19'-6"/15'-0" and, in the lobe, `ED-B-STAIR-CAN4` (`ED-B-BATH-CAN1` in the bath, at x=160", y=10'-4"). Keep
    the middle one at **15'-0"**, clear of the supply lanes.
    `ED-B-WORKSHOP-SW` (workshop face) and `ED-B-HALL-RC1` (hall face, `CKT-RC-BSMT`, NEC
    210.52(H)) share `W-B-HALL-W`'s bay north of `D-B-SHOP`; note `electrical.receptacle_spacing` only walks
    {BEDROOM, LIVING, KITCHEN, DINING, OFFICE}, so nothing enforces it if it moves.
    `ED-B-GYM-RC1`/`RC2`/`RC8` are on the gym face of `W-B-CS`/`W-B-CS3` — verify a device's
    side by eye: `electrical.receptacle_spacing` accepts one within 0.5 m of a room's clear
    face regardless of which side it's drawn on. `EQ-B-HP2-GYM` mounts at **6'-10" AFF** on
    `W-B-CS`'s gym face (y 20 1/2"..53 3/8", owner 2026-12-23), its plate on
    `BK-B-CS-HP2-GYM` and the door's LVL header, top 3 3/8" under the gypsum (Gree's top/side
    clearances are a field hold).

- **ST-B2M's handrails are the owner's titanium** (`RAILING-INT-TI-HANDRAIL-42`,
  `plan/titanium_types.py`): 42 mm tube on stock 316 fittings for 42.4 mm tube, 70 mm
  wall-to-centre, both ends of both rails returned to the wall (R311.7.8.2: an end cap alone
  does not pass). The 5 tubes cover this stair only; ST-M2S needs ~4.5 m more. **Every wall
  handrail stands 2 3/8"+ off its finish face** — `code.R311_7_8_2_handrail_wall_clearance`
  grades the drawn rail, and the old 2" stand-off FAILed it everywhere. The W rail stops at
  26'-7 1/4", 4 5/8" short of the upper flight's top nosing, so its square return lands on
  W-M-STRW's end and corner studs at the W-M-STOS2 L (owner, 2026-10-13). Cut
  plan, fitting fit and the R301.5 span: `notes/titanium_handrail_backsplash.md`.

- **Under-stair space.** No `RM-B-UNDERSTAIR` room exists; the storage under the arriving
  stair flight (and on under the landing deck) is part of `RM-B-STAIR`'s single polygon.
  `D-B-CLOSET` (32" leaf, 6'-0" head, opens 90 since the ERV moved, standard 1/2" undercut) is its only way in,
  from the workshop, and the full-height way to `PA-B-MAIN-SHUTOFF`. Two Q3 lampholders
  (Leviton 9726-C, with a receptacle) light it, one per bay (2026-11-15): `ED-B-CLOSET-LT` on
  `W-B-STR3` (west), `ED-B-CLOSET-LT2` on `W-B-CN` under the lower landing (east). Both are on
  `ED-B-CLOSET-SW` outside the door and the blank-face `ED-B-CLOSET-GFCI` beside it, whose load
  side covers the receptacles (210.8(A)(5)); no check sees a lampholder's receptacle. Plain storage. Its gypsum underside is derived from `ST-B2M.underside_*` (5/8"
  Type X, taped, unpainted; `notes/stair_underside.md`).
  The flight's lights are two recessed cans over the half-landings in ST-M2S's landing
  underside (`ED-B-STAIR-LAND-CAN1`/`2`, owner 2026-11-25); the railing tape is retired.
  - `W-B-WELL` gives the well partition its faces only — `resolve/stairs/u_split.py`
    generates the 2x4 plates and studs between the two flights, and
    `resolve/stairs/well_wall.py` frames the rest of the wall past the landing corner (the
    6" slot between the two posts, above and below the landing rims). Never add a
    `FramingSpec` to `STAIRWELL_PARTITION_4H`'s structure layer or
    `structural.member_interference` FAILs (it did, twelve times). The sticks bill once,
    in [framing] as `partition:2x4`; [wall_structure] skips a stair-framed wall.
    `W-B-WELL-HEAD`, the stub under the deck south of the opening, is outside the stair and
    frames itself (`INT_2X4_PARTITION_HALF`). Its thickness must stay locked to
    `StairFramingStandard`'s `partition_stud` plus two `partition_face` (4 1/2"). Its north end is open
    (`open_end=True` on `N-B-CL-NE`) — the only honest way to model a partition dying
    mid-well; `integrity.wall_loop_open` reads it. Since 2026-11-20 that end is at y=32'-1 7/8",
    `P-M-STRWELL-S`'s north face: the stud layer wraps both well posts, the free end takes its
    board and beads (`resolve/wall_ends.py`), and the landing decks die into its faces.
  - `W-B-STR3` is `STAIRWALL_INT_2X6_BRG_UNDERSTAIR` (5/8" Type X in place of 5/8" painted stair
    plywood, per R302.7) — costs the exposed-plywood stair face on this segment. **Do not
    retype it back**: `code.R302_7_under_stair_protection` now passes on "no enclosed usable
    space" (`STAIR` is not in `_UNDER_STAIR_OCCUPANCIES`), but the Type X's reason didn't go
    away with the room label. `FO-M-STAIR`'s west edge is at `ft(10, 3.25)`.
  - Do not author `Room.ceiling` or a `Soffit` under the arriving flight — the real head
    rakes 96.7" -> 54.8" and no field represents that; `_clear_head` reads only decks/soffits
    (a stringer is neither), so `clear_height_m` resolves to the main-floor deck and passes
    R305.1.1 honestly. An authored ~53" ceiling would be taken verbatim and FAIL.
  - `DT-INT-CLOSET24` is **2'-0" x 6'-0"**: at y=28'-4" there is 76.5" of head, a 6'-8" leaf
    plus header wants 82", a 6'-0" leaf wants 74".
  - **Dry-fire lane (required):** `CZ-B-DRYFIRE` reserves x=40.5–68", y=8 1/16–411 5/8",
    slab to **72" AFF**: 10.25 m usable, over the owner's 10 m x 6' minimum. The target
    hangs on the south concrete face; the lane crosses one open room, no door in it; keep fixed
    furniture out of the inverter working space. Anything crossing the lane keeps its
    envelope (with wrap) above 72". `PR-B-ERV-COND` falls by gravity to `FX-B-UTIL-SINK`.

- **Engine behaviour to rely on.** `illumination._gypsum_finishes` matches `gwb*`/`gwb`/
  `gwb-x` (every gypsum layer in this catalog), not the literal string `"gyp"`.
  `topology._through_pair` prefers a continuous bearing pair at a four-way node, tag order as
  tie-break. `test_upper_storey_studs_stand_over_studs` sits at 112/247; `W-M-C1`'s studs are
  invisible to it because `W-B-CS3` shares the x=18' layout line but `stacks_on` names a
  different basement segment. S-100's ARCH D scale is **3/16"**, with only **0.18"** of
  vertical margin left in the FOUNDATION WALL SCHEDULE column (already carrying all three
  schedules, no width for a fourth) — the next new `FoundationWall` assembly tag anywhere in
  this house steps it down to 1/8" again.

## Guide text pruned 2026-12-25: guide/services.md

As it stood before the guide was cut to live rules. History, not instruction.

### Battery closet

The `advisory.ess_*` rules run because `preferences.toml` states `[standards] energy_storage`.

### Washlet circuits and water closets

- `plan/circuits.py` — the panel schedule (NOT editable: Circuits are schedule data, not
  geometry). Devices point at circuits via `circuit=`; `electrical.circuit_refs` reconciles.
  **BOTH MAIN-FLOOR WATER CLOSETS ARE BIDET TOILETS, AND THE ELECTRICAL FOR THEM IS TWO
  CIRCUITS THAT MUST NEVER BE GANGED.** `FX-M-BATH1-WC` is a TOTO AP wall-hung on a DuoFit
  carrier — **the carrier brand IS the bidet decision**, because only TOTO's frame carries
  the concealed WASHLET+ supply — and `FX-M-BATH2-WC` is a Carlyle II whose `AT40` suffix is
  that same readiness. Two WASHLET S5 seats ride on them (`plumbing-bidet-seats`, the seats
  only). `CKT-WASHLET-BATH1`/`-BATH2` at slots 25 and 28 feed `ED-M-BATH1-WC-RC` /
  `ED-M-BATH2-WC-RC`, one outlet each, GFCI at the DEVICE (a washlet trips a Class A GFCI
  now and then and a reset in the basement for a toilet seat is the failure mode the
  convention avoids), no AFCI (2026 210.12(B) does not list bathrooms), `load_va=1271`.
  - **Both boxes are in ONE stud bay and there is no second candidate.** `W-M-HS1` is the
    wet wall between the two baths and carries both bowls; the resolved framing leaves
    exactly one clear 2x6 cavity beside them, x 8 1/8"..15" between `stud-000` and the
    carrier's west king. Everything east is the 19 3/4" carrier bay, then the vanity at
    x=41 1/2" on the north face and the tub deck on the south. The two boxes are back to
    back on opposite faces of that one bay — a 4" device cannot be offset inside 6 7/8" —
    with ~1 1/2" of air between them. **Confirm the bay is still free of MEP before putting
    anything else in it**: today no pipe, conduit, duct, sleeve or accessory has a vertex in
    x 4"..22", y 258"..278", and the west end of a wet wall is exactly where a plumber
    reaches for a spare bay.
  - **`load_va=1271` is the published nameplate** (TOTO SS-02276 v.02, S5: 1,271 W, 1,425 W
    max), not continuous (2026-11-14; it was 0, the owner's 120.82(B)(1) coincidence reading).
    **Revisit it if anything with a real duty cycle joins these circuits.**
  - **THE WARM WATER IS THE ELECTRICITY.** An S5 heats from the COLD supply instantaneously.
    No WC in this house takes a hot run and none should — `needs` is `WATER_COLD` on all six
    and every `PR-*-HW-*` deliberately omits the WC. The heated SEAT is switched off by
    owner's choice (heated floors); it is a setting on the same appliance, so it is worth no
    line in the order either way.

### Water supply

- **Supply is PEX-A, except copper at `EQ-B-WH`'s taps** (owner, 2026-09-26): `PR-B-HW-TRUNK`,
  `PR-B-CW-WH` and `PR-B-CW-BATH`. `PR-B-HW-SBATH` went PEX-A on 2026-11-19 (design review §10),
  teeing off the copper trunk.
  UPC 604.13 keeps PEX out of the first 18" of piping on any water heater, graded by
  `mep.pex_water_heater_clearance` along the developed piping; the header's PEX branches
  start 11 ft of trunk out.
  A PEX turn off a stock elbow is a BEND graded against Uponor's 6 x OD
  (`library/fittings.TUBE_BEND_RULES`); a short jog wants a plumb step, not a diagonal.

- **Hot side is a header since 2026-11-04** (owner, 2026-11-03; `plan/mep_supply_header.py`,
  `notes/water_service.md` §6). `PR-B-HW-TRUNK` (1" copper) ends at `EQ-B-HW-HEADER`, an Uponor
  LF2821050 (1" copper, eight 1/2" ProPEX outlets) hung on `W-B-HALL-W`'s workshop
  face at x=9'-5" since 2026-12-21 (trunk 11.8 ft; outlet order and lanes in its file); eight
  1/2" PEX branches leave one outlet each, uninsulated (N1103.4.2 starts at 3/4").
  `PR-B-HW-SBATH` and `PR-B-HW-SUITE` stay 3/4" (5.25 / 6.75 WSFU; SUITE carries the studio)
  and tee off the trunk ahead of the header. A branch whose first vertex is on an outlet
  derives that port as its source; `mep.water_manifold_ports` holds one run per outlet, and
  `haus route --manifold EQ-B-HW-HEADER` re-lays the eight together. Cold side unchanged.

- **Control valves are UPC 606.5** (`mep.fixture_control_valve`, `notes/supply_isolation_basis.md`,
  2026-11-10): a stop with no tee before it at every lav, sink and appliance supply. The header's
  outlets tee, so it is a branch header, not a parallel system, and the shower/filler home runs
  owe no stop; WC stops are the owner's. A manifold port stands in for a stop only on a valved
  (`EquipmentType.valved_outlets`) home-run manifold, one fixture per port.

- **The heater is the 120 V PROPH80 T0 RH120-MSO since 2026-11-02** (Rheem RH-PIHP-SC-SO
  Rev. 7 p.2; `notes/water_service.md` §1). Modelled 24 1/4" round x 74 3/16" (A; not 91",
  ducted), with the HydroBoost riser as a lobe on the 16-gon (40-75 deg right of front, r 15",
  scaled). **In the hall niche, un-ducted, rotation -45, since 2026-12-21** (owner): the side exhaust blows
  south-south-east into the lobe, never at `W-B-BA-E`; nothing below 80 3/16" over the tank. SIDE
  taps on the riser: hot E 42 3/8" and cold K 5 1/16", x/y scaled. Both risers stand inside
  `W-B-BA-E`; `PA-B-WH-STOP-CW` and the expansion tank are on the cold's low leg. `PR-B-WH-COND`
  runs to its own air gap at `FX-B-UTIL-SINK`; `PR-B-WH-TPR` falls beside `W-B-STR2` to an
  air gap 6" over the slab. The cord plugs into `ED-B-WH-RC` (`CKT-WH`, AFCI + GFCI) behind
  the tank. On the slab, no plinth or pan (`notes/water_service.md` §1, §5).

- **`PR-G-SERVICE-CW` is the service lateral** (1 1/4" PEX, 6' bury, x=11'-4"), drawn street
  to house so `PR-B-CW-TRUNK` derives it as parent at the entry (11'-4", 35'-6"). **The hydrant
  is a branch of the trunk** (owner, 2026-10-29): `PR-G-HYDRANT-CW` (3/4") tees off the riser
  at 4'-0", above `PA-B-MAIN-SHUTOFF`, carries `PA-G-HYD-BFP` and runs 4" west of the lateral
  to the yard hydrant, so the house trunk stays open. `mep.hydrant_freeze_depth` grades only
  vertices outside conditioned rooms. The street main, curb stop and meter are SPRWS's and are
  not runs. Thermal expansion is unresolved and nothing is modelled for it
  (`notes/water_service.md` §4).

### Electrical service

- **Class 320 service, decided 2026-09-12.** One Class 320 HDLB (heavy-duty lever-bypass)
  combination meter-main at `ED-M-METER` on the west wall, 320 A continuous, carrying **two
  200 A mains outdoors** — which is also how the house meets 2026 NEC 230.70(A). The trade
  calls the same enclosure "400 A" because 320 / 0.8 = 400; there is no separate 400 A
  service class, and **there is no 225 A service class either** — 225 A is `ED-T-PANEL`'s
  BUS. (→ DESIGN-LOG.md, "Electrical service")

- **Two feeder panels.** `ED-B-PANEL` (225 A bus, 200 A main, 54 spaces) is feeder 1;
  `ED-B-PANEL-2` (200 A bus, 200 A main, 20 spaces) is feeder 2, on the same W-B-W1/W2 face
  at y=25'-0" — **south** of `ED-B-BACKUP-PANEL`, because the bays north of `ED-B-PANEL` are
  full (`ED-B-NET-PATCH`, the ERV duct crossing at 31'-4", `ED-B-BACKUP-ENCL`) and the one
  gap between them is 6 1/2" wide. **Nothing grades a device-on-device overlap or NEC 110.26
  working space**; both are held by the measurements in `plan/mep_electrical.py`. Feeder 2 carries `CKT-SPA`, `CKT-SAUNA`, `CKT-WORKSHOP-240` and `CKT-GAR-FEEDER`, the
  garage's one feeder (2026-11-14: 90 A, #2 Cu, to the subpanel `ED-G-PANEL`, which holds the EV,
  6-20R, heater, bay-receptacle and lighting circuits; plan/circuits_garage.py; a subpanel's
  circuits roll up into its feeding panel's estimate). `electrical.panel_feeder_load` grades each panel's own 120.82 demand against its own
  main (135.7 A and 120.7 A of 200 A, 2026-11-07); `electrical.service_load` grades the house against the
  meter (250.4 A of 320 A, **69.6 A of margin**, 2026-11-07: 2026 NEC 2 VA/ft2, first 8 kVA, heat kit at 65%). `CKT-RANGE` is 40 A / 11,900 VA (the LG
  nameplate) and `CKT-KETTLE` 3,000 VA (a typical nameplate, not the breaker) — replace the
  kettle's with the purchased unit's. The ways back to 200 A are in the cost-options study.

- **Both panels state `service_amps=200` on their types, and must keep doing so.**
  `code.NEC_705_12_interconnection` reads the panel's own main first and falls back to the
  service size — drop the field and the ESS backfeed gets graded against 320 A on a 225 A
  bus, which silently loosens the 120% allowance at 0 FAIL.

- **No `LoadManagement` anywhere in this house, and none may be re-added without a
  listing.** The four retired groups (`LM-EV`, `LM-WELLNESS`, `LM-WH`, `LM-HP1-AUX`) were
  the only reason the demand ever fit 200 A. Under the 2026 NEC a controller that limits
  load in a service calculation must be a **power control system** — 130.2 requires the
  listing (UL 3141), 120.7 sets the setpoint at <= 80% of the monitored OCPD, 625.42(A)
  points EV supply equipment at the same Part II — and the engine now refuses a credit whose
  basis does not hold. The `hvac_interlock` credit is gone from the engine (owner, 2026-11-07,
  decision #120).

- **Backup shedding is NOT load management** and was never touched: it lives on
  `Circuit.backup_tier` plus the Shelly Pro 4PM relay and its contactors
  (`backup_component_rows`). The water heater needs no governor any more: the 120 V plug-in
  on `CKT-WH` has no element (1,440 VA), so `backup_va` is unused in this house.

- **The EVSE is the Grizzl-E Smart (2026-10-30)**, `APPL-G-EVSE`, local OCPP to Home
  Assistant; the Emporia (no local API) is superseded. No charger here is a PCS; if dynamic
  EV charging is ever to be credited the path is a UL 3141 PCS, not a different charger.

- The aux-heat **outdoor-thermostat lockout is still set** (elements enabled only below the
  -22 F compressor cut-out, so defrost runs unheated) — it is an HVAC control setting
  recorded on `CKT-HP1-AH`, no longer a credit.

### Kitchen: the IKEA SEKTION ladder

- **Fronts (owner, 2026-10-22):** AXSTAD matte white with BAGGANÄS black knobs on doors
  and 5 5/8-inch black pulls with washers on drawers. Configurations live in
  `plan/kitchen_front_types.py`; the shared dimensional catalog remains finish-neutral.
  Living bases are doors/shelves, the peninsula bases are three-drawer stacks, and
  the kitchen B18 is the trash/recycling pull-out (`SEKT-B18-WASTE`). Cold
  tops retain paired solid 15x20 doors; glass is deferred. Actual 3/4-inch fronts and
  hardware project beyond nominal frame/rail footprints. The custom garage retains
  its roll-up front. Other rooms keep their own fronts and hardware.

- **Current run specification:** `plan/kitchen_casework.py` and
  `notes/kitchen_stock_cabinet_details.md`. Stock frames govern the revised north/east
  runs, except the custom 24x24x40 garage lower. West deep custom uppers retain their scope.

- **North partition face x=297 3/8:** B12 + DW24 + sink B36 + B18, then existing NE
  carousel at x=387 3/8. No kitchen filler. Base centre x=351 3/8; the 32-inch single-bowl
  undermount sink/faucet centre on the fixed window at x=352. Reference exterior 32x19,
  bowl 30x17x10, placement envelope 32x22 including rear faucet space. Quartz opening
  follows the fixture; flange clips/template remain a fabrication check. Drain, disposer,
  sleeve and cleanout share x=352, y=416 7/8; downstream drain route stays fixed.
  Pantry shelves are 73 1/4: one 71 3/4 bay between two 3/4 ply uprights, a strut post mid-length.

- **North uppers:** W36 + 20 stacker, W36 bridge, W30 + 20 stacker. WN1 is the true
  26x26x30 diagonal corner at 73 1/2 AFF; WN2 is W12-30 between it and the hood.
  Shared polygon geometry keeps plan, collisions, viewer and GLB aligned. Light strips
  attach to actual undersides. Top brackets have backing on both corner walls.

- **Garage faces west**, offsets -180 resolve to -90. Custom lower at36 supports stock
  base frame 902.653.88 at76, top106, with independent wall restraint and no upper legs
  or counter. Its pull-out deploys over supported quartz. Verify the narrow ceiling lift space.

- **Pantry S2/S1:** y=271 3/8–295 3/8–319 3/8, meeting the garage. Stock deep
  24x24x15 tops at83 1/2 finish at98 1/2, with independent rail restraint and no rear bays.

- **Living east run (2026-10-20):** storage on the dining side only; south of the slat
  partition is open wall. North y=156 3/4–271 1/4, 24" stock SEKTION flush with S2, no
  fillers: 1/2 end panel, B24 (door hinged north), B36, B36, B18, then the 1/8 sealed joint
  to S2. One 25"-deep 1 1/4 white ash slab (`ash-counter-6q`, three-board glue-up), 1" proud
  of S2's front. Stools are 1 1/4 ash (`ash-stool-6q`): DINING-E flush with the slab, E1/E2
  the house standard 3/4 overhang and 1 horn. Total installed height 36 3/4. The dining table's
  east chair band laps the fronts ~5" (an expected advisory; owner's call).

- **The owner's oak is RED oak (2026-10-16):** the `oak-*` tags keep their names, with
  `species="red-oak"` and one finish (A/B bleach, Bona NordicSeal, waterborne topcoat).
  Nothing wet gets it: stools are 5/4 at 1", bought white oak by default, with
  `plan/window_stools.py` naming walnut (RM-M-BED), Corian (RM-M-BATH2; RM-S-PLANT's four in
  `plan/countertops.py`, off quartz for UV), locust
  (other wet rooms), ash (the living room), cherry (the suite), white oak (two circulation
  windows) and cedar (the sauna); the tub-end shelves are
  locust. A `Material.max_board_width_in` caps one species' boards (ash 11", locust 7").
  Supply against demand: `notes/wood_supply.md`.

- **Suite headboard finish (2026-10-20):** `WP-S-SUITE-HEADBOARD` is white painted
  1/4" MDF with bought S4S tulip poplar 1x3 battens and 1x4 top rail, 6'-0" overall,
  only on W-S-SN1/SN2. Gypsum and the staggered sound wall remain continuous beneath it;
  no extra STC credit. Existing base builds out over the MDF; no separate bottom rail.
  Purchased stock stays out of the owner mill order. See `notes/suite_headboard.md`.

- **Elm slat partition (2026-10-20):** `FURN-M-LIV-SLAT-FULL` is one floor-to-ceiling
  piece, 60 1/2" west from the gwb, centred y=12'-11 1/2" over the old
  deck line (now one LVP field). 22 American elm slats finish 1 x 2 1/2" from **6/4 rough** (2026-11-27), on a 2 3/4" pitch
  (1 3/4" clear gaps); top and bottom plates also finish 1 x 2 1/2". Slats are 103 11/16"
  long within the 105 11/16" overall height (1/4" under the 105.97" clear). Kiln-dried, rift sticks off the board edges,
  rip-rest-dress, ~25% overage to reject movers (`elm-slat-6q`); logs bucked 10'-0"–10'-6". Ceiling plate needs
  blocking between FS-S-EAST joists 144/160; floor plate fixes to the subfloor (the old
  movement joint is retired, #112). The LVP remains floating with its expansion gap around the plate.

- **Bar and projecting back panel:**73 1/2 long, end x=376 3/8, leaving25 to the
  pantry nominal front. The remaining25 of cabinet backs are painted and edge-banded.
  Stools x=315 1/8,339 5/8,364 1/8 at their previous y. Preserve Rev-A-Shelf 5374-24FL in PANTRY-S2.

- **Support height:** kitchen bases on 4" legs: 30 frame + 3/4 ply sub-top + 1/16 setting under
  3 cm quartz = 36 (K1, 2026-11-01). Quartz stands 1 5/8 past the frames (7/8 past the fronts);
  peninsula 40 5/8 deep. Frigidaire pair: 1" rear, 3/16" sides, 66 1/4" bay (PANTRYC 1/2" south); living ash is a 1 1/4 slab over a 1 1/4 subtop. Follow
  published frame/rail/front measurements for shop cuts, not nominal module depths.

- **Finish pieces and supports are detailed and priced.** Deleted custom east pantry tops,
  custom garage upper and kitchen filler must not re-enter quantities, nor the living
  room's 15"-deep bases and fillers (retired 2026-10-20).
  MAXIMERA is the kitchen drawer product; kitchen B12 and the living bases use doors and shelves.

- **East-wall receptacles:** living RC13/RC3 at 22/152, 16 AFF (wall space either side of
  the fireplace); counter RC15/RC16 at 179/258 1/8, 42 AFF. RC14/RC17 retired (2026-10-20):
  nothing goes on the brick. Garage KGF4/KMX1 at326/338 3/4;
  landing KGF3 at349 1/4. Recheck framing and coverage if those locations change.

- **The range backsplash is two uncut titanium sheets** (`WP-M-KIT-BACKSPLASH`,
  `plan/kitchen_casework.py`), 1000 x 1000 mm centred on the range, 36"-75 3/8" AFF, top
  behind the hood. Its `offset` is wall-local (36 15/16" = the 36" counter). Keep the hood's
  power box at >= 77" AFF, above the sheet. 3 sheets spare.

### Gardens

- **Plants are illustrative and never priced**; they count in the takeoff's `planting` table
  and every row lands in `unpriced` on purpose. Catalog: `plan/plant_types.py` (NOT editable,
  with the foliage colours). Only concrete, Class 5, basin media/stone and the leader
  extensions price.

- **3D models are procedural per `form`** (`resolve/plant_models.py`), three seeded variants
  per type, coloured by the type's foliage/bloom/stem/fruit materials: a form or type swap
  changes the model. Basin beds stand on the basin's own slope (`rain_garden.surface_z_m`).

- **Two rain gardens, `RG-W-BASIN` and `RG-E-BASIN`, mirrored about the lot's centre line
  x=18'** (owner, 2026-09-23: keep them symmetric, near the side lot lines). One factory,
  `_basin` in `params/landscape_gardens.py`: x -6'..-1' and 37'..42', y 47'..82', 12"
  ponding at 2:1, 12" media over 6" stone, each fed by its side's garage and house leader
  through buried 4" PVC (`Downspout.discharge_ref` + `extension`, one `_discharge` in
  `params/roof_trim.py`), overflowing north to daylight. Each carries 1,111 sf and holds
  100.3 cf against 92.6 cf — **any roof added to a leader grows its basin first**.
  `RF-BW-CANOPY`'s trough names BOTH garage leaders (`EaveGutter.downspout_ref` takes a
  tuple), so neither canopy half is uncounted. The sump's pumped water into the west basin is
  an owner-accepted UNKNOWN, not in the design volume. The floor is 1' wide at 12" and carries
  one planted row. The lot-line (1') and garage (6.5') setbacks are owner-accepted advisory
  UNKNOWNs on both; drawdown (0.25 in/hr needed) is UNKNOWN until a soil test authors
  `infiltration_in_per_hr`. `notes/rain_garden_sizing.md`.

- **`TR-SG-LEADER-SE` discharges EAST, never onto the terrace** (owner, 2026-09-23). The
  terrace bed is `W-SG-E2`'s drained fill and its surface is the court's rim, so balcony
  water there reaches the court soakaway (27 cf of margin against ~160 cf of balcony melt).
  The leader drops 1" over `TR-SG-RUNNEL`, a dark 4"x3" U-channel seated on the AB capstones
  of `W-RG-EAST-BALCONY`, turning 1'-6" south on `W-RG-EAST` to a 12" scupper (its last support)
  that lands ~1.8' off the toe on `FURN-SG-SPLASH-PAD`, a river-rock pad that spreads it onto
  lawn (AB Table 2.1's "extra precautions"; `structural.srw_gravity_chart` grades the landing,
  note `raised_garden_srw.md` §10): `discharge_ref="daylight"`.
  The pad stays 2'-6" off `SL-SG-STAIRPAD` (St Paul DSI: no icy walkway). Nothing grades
  the runnel itself — `test_drainage_elements.py` pins it and the pad. A rain barrel was
  deferred; a diverter can go on the leader later.

- **Sidewalk** (`params/landscape_walk.py`): four `SIDEWALK_FRC_CLASS5` slabs, 92" full
  section in front of the garage (leg A), 64" one-sided down the garage's east side (leg B,
  since 2026-09-23 — its outer 28" is where `RG-E-BASIN` mirrors the west basin) and the
  house's (leg D; the side patio is retired into it), 18 sonotube pockets as `FloorOpening(purpose=PLANTING)` — 4'-0" o.c. **centred in each
  leg**, on the section's own pocket line, always 12" clear of a slab edge. **Leg A is
  anchored to the L instead: its first station IS leg B's pocket column** and the next is
  the section's 52" row pitch west, tangent to B's 36" walk, so leg B's walk arrives under
  36.0" of open concrete. Centred at 4'-0" it dropped a void in that turn. **No pocket
  sits at a leader's foot and neither east leader can have one**: `TR-RF-LEADER-E` stands
  over leg D's 36" walking band, where a 16" void leaves 1.6" of concrete at the edge.
  **`TR-G-LEADER-E` goosenecks to the garage north wall** (`Downspout.outlet`, 2026-09-23):
  its drop is 2" off the cladding by the NE corner, out of the A-to-B turn, and `FO-WK-A01`
  beside it is struck (`landscape_walk.DROPPED`; the species cycle is rotated so no other
  pocket changes). Both east leaders' risers pass through the walk (D and A) to their extensions — a cast-in
  sleeve each, which no element models. Slabs are FLAT at -2'-9"; the
  fall is on the `walk *` impervious surfaces, merged into the site by `plan/manifest.py`
  — never hand-copy them into `plan/site.py`. Leg C runs under the canopy to
  `ST-BW-ENTRY`'s foot (the pavers are retired), notched round `PT-BW-RE`/`-RNE`, and the
  flight springs from its -2'-9" top: 6.6" risers, not 6.8".
  `notes/sidewalk_layout.md`.

- **Driveway `SL-DW-DRIVE`** (`params/driveway.py`, 2026-09-23): `DRIVEWAY_FRC_CLASS5`, 4"
  fibre-only concrete on 8" Class 5, no foam. 16' at the door (x 10'..26'), a 1:3 taper to the
  12' ordinance width 6' out, to the lot line: 218 SF, 2.70 cy. It starts 1" off `SL-G-FLOOR`'s door
  edge; that gap IS the K8 joint (1" 40 psi XPS + PU sealant), deliberately not an
  `IsolationBoard`, which would open a `thermal_break_transfer` item. Flat at -2'-11"; the 2.18%
  fall is on its impervious surface. Walk A is notched 1/2" off the taper and stands
  1"-1 3/4" proud of it, accepted (`notes/sidewalk_layout.md` §2a). Its uid was minted by
  `typehaus.model.ids.new_uid()`, because fmt never visits `params/`. **Flatwork draws on
  C-101 only**: floor plans skip `role="flatwork"` slabs and their pockets, or the drive would
  drop A-101 to 3/16". The on-lot drive is priced as a slab; the
  `concrete-driveway-apron-and-walks` allowance is the off-lot ROW apron alone.

- **Bluestem grid `PB-S-GRID`** south of `W-RG-BLOCK`, 1' inside the W/E/rear lot lines,
  has 256 cells at 18" with 29 accents on the `(i + 3j) mod 9` lattice. The basin slope
  and floor beds use 15" spacing. See `notes/grid_garden.md` for the landscape choice.

- **The raised-garden terrace is filled and planted** (owner, 2026-09-23): `PB-TER-S`/`-W`/`-E`
  in `params/raised_garden.py`, three strips tiling the U from the apron's inner block face to
  the court walls' dimpleboard face. `PlantingBed.soil_depth`/`fill_depth` build it: 12" of
  topsoil (6.47 cy, `planting_soil`, priced) over fill to the -3'-4" yard (15.09 cy,
  `planting_fill`, $0 — in the earthwork allowance), flush with the 0'-0" wall top. One row of
  staked 'Celebrity' tomatoes, 3'-0" apart (18 plants; `form="vegetable"`, fruit on the outside
  of the foliage so it reads). **Nothing woody, ever**: roots off the
  dimpleboard and block, and no free body carries a tree's surcharge. A bed is not a walking
  surface, so the no-guard argument stands.

- **Espaliers**: four dwarf apples in `plan/landscape.py` (editable), two on each of
  `TRL-W-S`/`-N` (13' runs) at x=-5', mirrored round the power service at y=18'. `site.utility_clearance` grades every post,
  tree hole and basin against the 24" locate tolerance. The silt fence's side legs run on
  the lot lines (x=-7'/43'), clear of the trellis and the Type A cut's lip. `notes/espalier_trellis.md`.

## Guide text pruned 2026-12-25: guide/site-north-entry.md

As it stood before the guide was cut to live rules. History, not instruction.

### Site and the four structures

- **Current canopy, 2026-09-30:** `EAST_POST_SYSTEM = "kdat"` selects two 6x6 KDAT east
  posts; the west pair `PT-BW-CW`/`-CNW` are 6x6 KDAT in every variant and are the chords of
  `W-BW-SCREEN` (`ShearPanelSpec.chord_refs`), whose 2x4s stand flush with their west faces so the ZIP laps them and its west planes are the garage's (`SCREEN_AXIS_X_FT`, 2026-11-10). All four: `ACE6Z` end caps on the glulam,
  `A35Z` across the beam, cast-in `CBSTQ66Z-SDS2` bases (no `AB-058-10-SS`, no ACI Ch. 17 row) in
  14" piers; `axis="y"` puts their straps on the E/W faces, so the seat beams start
  `SEAT_END_GAP_IN` (0.4495") off the west columns' faces, 1/8" past the SDS heads (C2 E9); the LUS26-2Z hangs on an 11/32" filler notched round the strap (owner, 2026-11-06), 0.1055" off the beam end against note m's 1/8" (a longer beam cannot: the strap is as wide as the beam); gravity bears on the pack. `wood_roof_post` grades all four both ways; `lateral_system/RF-BW-CANOPY` grades the
  band braces, the plates' end bearing, the eave collector (6 `LTP4`), the chord hold-down over
  the FULL height (deck to base, 0.729) and the base shear on ONE base (0.815), plus the open
  front's chord force and couple and the drift N/A earned from SDC A. **The panel is read over
  its chords, 5.4375' out to out, not its 6.573' run: at the old 8d @ 6" it was OVER (1.05); it
  is nailed at 4" edges: 7/16" ZIP, SDPWS Table 4.3A's own row, 490 plf ASD, 0.388 (2026-11-18; the old
  265 plf was half the 15/32" row).** A panel whose top stops short of its collector with
  nothing authored across the band is INCOMPLETE (`engineering/lateral_band.py`). The entry's
  governing item is the landing tie, `deck_tie/FS-BW-FLOOR` 0.876 (N-S wind); the canopy's own
  is its LSTA24 end straps, `lateral_system/RF-BW-CANOPY` 0.798 (2026-11-23). Oracles: `notes/canopy_west_band.md` (band, heads,
  bases, open front, glulam) and `notes/canopy_garage_diaphragm.md` (the garage delivery).

- **North-entry snow retention, 2026-11-10:** `CN-BW-SNOW-E-1` is one continuous,
  dimensioned ColorGard 2.0 run on `RF-BW-CANOPY`'s east eave, replacing two point markers.
  Four seam-aligned S-5-N clamps, four VersaClips, three SnoClips; the clamps pass the drift
  wedge at 0.922 (`structural.snow_retention_capacity`, `notes/s5_snow_retention_review.md`
  final section); rail reactions and panel attachment remain open. South setback 7-5/8 inches satisfies the 8-inch end-cantilever limit;
  north setback 2 inches. No west-side run (`notes/north_entry_structure.md` §5).

- Four structures: house, garage (7'-2 5/8" north gap, foundation to foundation), sunken-garden/porch/balcony concrete structure (3 1/4" south gap to the cladding), and the north-entry bridge (4' gap).

- **North entry as it stands (2026-11-14; the 2026-09-10 text is in DESIGN-LOG.md, "North entry, 2026-09-10 record").** `RF-BW-CANOPY` spans 24' between `BM-BW-RW`/`-RE`, which top out at +7'-4", the garage plate, so the two roofs are ONE plane; change either and they step apart. The canopy carries its own gravity and braces two ways, each graded at 100% of the N-S shear on purpose (owner kept the double envelope, 2026-11-14): across the joint into `RF-GARAGE` (six `LSTA24`, `CN-BW-JOINT-*`; seven `LTP4` gable clips into `W-G-S`) and, on the west line, by one `MSTA49Z` collector strap from `SB-BW-BAND` straight into `W-G-W` (G5, 2026-11-23), so the screen's chords, bases and piers carry no N-S. The garage joint is a TIE and the roofs move together; the only movement joint is at the HOUSE end. `W-BW-SCREEN` is the guard, the closure over the deck framing and a declared shear panel: WEST 7/16" taped ZIP (the garage's panel) under `corrugated-panel-24` carries the shear alone, EAST is white 3/4" MDO, finish only (`notes/entry_screen_mdo.md`). Its `alignment=face("stud-ext", offset=inch(-1.75))` keeps the west corrugated in the garage panel's plane, and both chord columns carry `within_wall` so the plates cut flush at their faces. `W-BW-SCREEN-SKIRT` carries the west sheet down over the sill and seat beams as its own element and stops 1" ABOVE the pier tops: that edge stays open, it is how the flutes drain and the bases dry. Every truss ties to its header with an `H2.5ASS` at both ends (authored). Both eaves carry the garage's fascia and a continuous trough falling north to `TR-G-LEADER-E`/`-W`; no leader at the south end, no soffit. **Six cast piers on TWO pad planes:** house side (`PD-BW-W`/`-E`/`-RE`) bottoms at -9'-11 7/16" beside the house footings, so cast them in the open basement excavation; garage side (`PD-BW-GW`/`-GE`/`-RNE`) bottoms at -7'-4", cast with the garage foundation. **The landing has ONE tier of beams**: two east-west seat beams on the piers, 2x8 joists north-south on them, `BM-BW-FE` (3-ply) in the joist plane on the RO jamb line; nothing crosses the stem into the garage. The west board ends bear on a 2-ply 2x8 nailed to the westmost joist, the rims run onto it (`params/entry_landing_edge.py`). `W-BW-SCREEN` is filed on the **garage** storey with the roof it braces. See notes/north_entry_structure.md and notes/north_entry_piers.md.

- **All six north-entry pier bases are `Pad`s** (2026-09-14, and the second half of this line was stale until 2026-09-20). `PD-BW-W`/`-E`/`-RE` are 2'-6" x 1'-6" rectangles, graded prescriptively against IRC Table R507.3.1 — their `spread_footing/` items have left the register. **The rectangle is not a preference**: `FT-B-N1`..`-N4` sit on the same plane and a 24" square reached 2 1/8" into them, a lap that was invisible while these were Footings because `structural.concrete_interference` scopes every `Pad` and only a wall-less `Footing`. **One size for all three** — three pad sizes are three rows in S-100's FOUNDATION SCHEDULE, and that sheet is one row from its schedule governing its height. `PD-BW-GW`/`-GE`/`-RNE` are `Pad`s too and have been since the garage strip footings were retyped to consolidated crushed stone (IRC R403.5): nothing is cast monolithically with stone, so the `Footing.under` argument that kept them Footings is gone along with their `cast_with`, and `concrete_interference` drops a non-concrete footing before it picks its bodies. **`_MOMENT_PIERS` is what sets a pad's THICKNESS and bottom**, not the plane: a moment pier takes `ENTRY_MOMENT_CAGE`'s base dowels and a 12" pad to develop them (ACI 318-19 §25.4.3.1, ℓ_dh 7.115" for a #5 against thickness less 3" of cover), and only the bottom drops — every pad TOP is held, which is what keeps `column_base`'s embedment and the hydrant clearances where they were. All six are moment piers as of 2026-09-20; `PT-BW-W`/`-GW` were the last two in, and the reason nobody noticed they were missing is `BM-BW-SCSILL`. (→ notes/north_entry_piers.md §6)

- **A post that carries only a ROOF is now reached by `structural.deck_footing_size`** (2026-09-14). `_roof_borne_posts` converts a post's roof-footprint share into R507.3.1's deck currency — `(10 + design snow) / 50`, **1.674** here — and hands it down the post chain, so `PT-BW-CW`/`-CNW`'s canopy share lands on the piers under them. **`PT-BW-RE`/`-RNE` were invisible before this, not light**: they carry `BM-BW-RE` and no deck, so no deck's post list held them. It is **not** a restatement any more (2026-09-18): the rule is `engineering/pier_basis.landed_roof_tributaries`'s and the check reads it through `checks/structural/_engineering.py`. Checks may import engineering; the copy was unnecessary, not forced, and it had drifted twice over — it knew nothing of `_rafter_fields`, and it scaled at the 50 psf **ground** snow while `BM-BW-RE` overhead was designed at the authored 73.7 psf drift.

- **A pad carries its own weight and the shaft on it, net of displaced soil** (2026-09-18). `deck_footing_size` adds both as equivalent R507.3.1 tributary; `engineering/soil.displaced_soil_credit_lb` credits back the soil the pad replaced at the low end of the 110–130 pcf band, because a presumptive allowable is a **net** pressure. Gross was what put `PD-BW-RE` 1.5% over an allowable it is not over. Every house-side pad passes at one size, so S-100's FOUNDATION SCHEDULE stays one row.

- **The soil class is PRESUMED and every record now says so** (2026-09-22). `Site.soil_basis=SoilBasis(provenance="presumed", …)` in `plan/site.py` is the provenance of `soil_class="GM"` as a field, the mirror of `SubgradeModulus.provenance`; `checks/soil.site_soil_basis` reads it (**no profile fallback** — a profile's class is regional by construction) and `checks/run` threads it to `EngineeringContext.soil_basis`. Every calc that reads an IBC 1610.1/1806.2 row off the class carries `Quantity("soil_presumed", 1.0)` and prints "THE SOIL IS PRESUMED, NOT MEASURED", so the calc package's gap register section D lists all 22 (was 6, the `n_h` rows alone). **Provenance is never arithmetic**: no `BASIS_VERSION` moved and no graded ratio moves when the flag flips (pinned in `test_segmental_wall.py`). A geotechnical investigation on this parcel is the only thing that clears it. (→ DESIGN-LOG.md, "Site and the four structures")

- **`BM-BW-RW`/`-RE` are 5-1/2" x 11-7/8" treated glulam since 2026-09-30** (the 2026-09-12
  refusal is reversed). The reason is the joints, not bending: an AC/ACE cap is published for a
  5-1/2" beam on a 6x6 with a lateral row along the beam (ESR-2604 Table 3), and the flush faces
  carry the band's paired KBS1Z. They are treated DF, 24F-V4 (Rosboro Treated X-Beam,
  `BEAM_GLULAM_TREATED_DF`, 2026-11-20; the treated SYP line stops at 5-1/4"), and `roof_beam`
  grades them so, wet (`engineering/roof_beam_glulam.py`), bearing on the post governing at 0.326;
  `steel_post` reads the header's G off its material. The balcony beams stay SYP 24F-V5M1. Since 2026-10-28
  each header runs post face to post face (the ACE6 end cap wants the whole post at both ends);
  the bearing run is inset 3/4" at the south so truss 1 sits wholly on the beam, and the
  canopy's `edge_overhangs` are 1 3/8" south and 6 1/8" north. The rake did not move. (→ DESIGN-LOG.md, "Site and the four structures")

- **Every wood-on-concrete beam seat is a drained STANDOFF, never a sill gasket** (owner, 2026-09-12) — ten of them, six at the north entry (`CN-BW-STDF-*`) and four in the garden (`CN-SG-STDF-*`, the balcony corners), all `SS316-SHIM-35` packs holding a 1/2"-1" gap — **cast 3/4" low since 2026-10-31, so the pack is a modelled solid** (`params/column_heads.STANDOFF_PACK_IN`; its HETA20Z straps are field-trimmed at the beam top, `AN-BW-HETA-TRIM`/`AN-SG-HETA-TRIM`) — and **not one grout island** (`PIER_CONCRETE_12` carried one until 2026-09-12; retyping `PT-SG-COL` on 2026-09-10 rode it over to `PT-BW-RE`/`-RNE` rather than closing it). The cast-in `HETA20Z` pair beside the pack is the **TIE**, never the bearing — two parts, two jobs. **Every column-head tie is a cast-in `HETA20Z` pair since 2026-09-21, never an `HGAM10`**: Simpson requires the HGAM's Titen Turbo screws kept out of the exterior environment, and all eight joints are exterior. Backups, ranked, with the open pour-day items: `notes/column_head_connector_options.md`. `BM-BW-RW` never touches concrete at all: 6x6 KDAT posts through `ACE6Z` caps on cast-in `CBSTQ66Z-SDS2` bases. **No IRC provision requires a barrier or a standoff at this joint** — R317.1 item (2) needs a foundation wall AND under 8" to grade, R317.1.2 is embedment, and R317.1.4 governs wood COLUMNS with 1"/6"/8" projections that *relieve* the treatment requirement rather than impose a clearance; a treated beam on a concrete column top satisfies R317 with nothing added. A closed-cell gasket would be the wrong part: it is a capillary break for a plate bolted tight to a slab, and at an exposed joint it becomes the water-holding layer. Wicking is not the mechanism that governs either — capillary rise is bounded by evaporation at 100-480 mm, and nothing here is within reach of it: the north entry's pier tops stand 18 1/2" above grade, its canopy columns 9'-2 3/4", and the garden's four corner columns stand on the court walls' tops, a storey above the court floor. What wets a seat is rain standing on the pour and end-grain uptake where a beam END lands there, which is `BM-BW-RE`'s south end; the wash, the drip lip and the gap are aimed at that. (→ DESIGN-LOG.md, "Site and the four structures")

- **Grade is 2'-10" below the main floor.** **Datum is the TOP OF JOISTS, not the finished floor** — main-floor FFE is +3/4", so a slab landing there needs an explicit `top_elevation` (`params/main_deck.py`).

- Basement storey is at -9'-1 7/16", independent of grade. Pour is exactly 8'-0"; clear height 8'-0 15/16" under the joists and trusses, one plane (decision #112). `code.R305_ceiling_height` DERIVES this, not `Storey.default_ceiling_height` (still a fictional 9'-0") (→ DESIGN-LOG.md, "Site and the four structures").

- Grade-dependent: garage + foundation, bridge's frost pads/piers, hydrant bury, sunken garden floor, nine perimeter spot elevations, both impervious surfaces. `SITE_GRADE` lives in `params/foundations.py`, repeated as a literal in `plan/site.py`; `plan/manifest.py` asserts the two agree.

- **Garage storey datum is not the garage floor.** Walls bear on the ICF stem at `GARAGE_STEM_REVEAL` (1'-10") above grade → `garage` storey at -1'-0"; the slab pours at grade (1'-10" lower), absolute `Slab.top_elevation`.

- **`SL-G-FLOOR` falls 1/8"/ft north to the overhead door** (decision #138, design review §8): a constant 3 1/2" pour, `top_elevation` (-2'-10") at the door line, ~2 7/8" higher at the south stem. Garage placeables seat on the floor where they stand; ceiling mounts stay on the door-line datum.

- **RM-B-SAUNA's floor dishes 1/8"/ft to `FX-B-SAUNA-FD`** (decision #148, `SL-B-FLOOR.drain_dishes`): a level rim flush with the gym, the dish only over the east aisle (x 179 1/4"..203 1/2", y 21"..90 3/4"), 0.657" low at the drain (196", 84"). The rim is the pour's edge, so `FT-B-S2`'s south 11 3/4" and `FT-B-CS`'s east 6 1/2" stay level; the decks stand on the rim. `PR-B-SAUNA-FD-DROP` starts at the dish face. See `notes/sauna_shower_basement_detail.md`.

- Sitting on the garage floor must be explicit: `D-G-OVERHEAD` carries the plan's only negative `sill_height`; the ICF stem gaps there (open-ended `N-GF-N-DRE`/`-DRW`) and `SL-G-FLOOR` runs out to the door line. **No grade beam since 2026-09-23** — nothing bears on the opening, the header carries the roof to the piers. The open U is why every `W-GF-*` names `interior_room="RM-GARAGE"`: without a closed loop the winding falls to +1 and the stem builds inside out.

- `D-G-SERVICE` threshold stays 0'-0" with the bridge deck (`+1'-0"` sill); the drop is five equal 6.564" risers inside (the foot derived off the falling `SL-G-FLOOR`, `foot_on`, 2.46" over the door line; decision #138), topping at the +1.2835" threshold crest (unit seated on the pan, 1/2" head gap after the 3/4" seat, 2026-11-06; MMI crest still a supplier hold) (`ST-G-SERVICE` KDAT, flush to the stem's finished face at x=6'-11 5/8"; `RL-G-SERVICE` wall-mounted on `W-G-W` on `BK-G-W-RAIL-TOP`/`-MID`/`-FOOT`). The flight rises straight to the threshold with no top landing (the door swings OUT; R311.7.6 exception, `code.R311_7_6_door_at_stair_head`), its stringer heads seated on the `W-G-S` stem (`STAIR_SEATS`); `SL-G-STEP-0` and `FS-BW-GARAGE` are both retired. **The stem does NOT gap under this door** (since 2026-09-11): `W-GF-S-DR` is full stem with its nodes pinned at x 8'-3"/11'-9" as a fossil, so `SP-GF-S-HYD` keeps its host.

- **No guard on ST-BW-ENTRY (2026-11-15).** The tiers are walled and under 30", so `RL-BW-ENTRY` is only R311.7.8's rail: a postless EZ Handrail wall rail on `W-G-S` (`RAILING-EXT-ALUM-HANDRAIL`, returns on `BK-G-S-RAIL-FOOT`/`-HEAD`, the head clear of D-G-SERVICE's casing and leaf). DESIGN-LOG, same date.

- `Stair.floor_opening` is optional (a rise states directly via `base_elevation`/`top_elevation`) — but `structural.stair_riser_uniformity` and `code.R311_7_8_handrail` iterate `model.stairs`, so slabs instead of a `Stair` draw NO riser/handrail finding.

- Garage plates are 8'-4", not 8'-0" — the door climbed 4" when the storey dropped, and the plate height is set by `D-G-SERVICE`'s rough head and the truss heels alone: its head is an R602.7.4 flat 2x6 nonbearing nailer since 2026-10-31 (the old 3-ply LVL ran 2" into the plates; `integrity.header_under_plate`). `D-G-OVERHEAD` is the garage's one beam, a 2-ply 14" LVL (K7).

- Emitters/placeable resolver read `resolve/room_floor.py::room_floor_elevation` for garage heights, not storey elevation — enforced by `test_catlin_contract_m3.py::test_garage_overhead_door_opens_from_the_slab_at_grade`.

- **ICF stem and wood wall are coplanar outside.** `GARAGE_Y_SOUTH`/`NORTH` (`plan/storeys/garage.py`) is both the sheathing plane and the stem's EPS face (walls `sheathing-ext`, stem `concrete-ext`+`GARAGE_ICF_EPS` offset) — layer NAME is the alignment key, so a sheathing swap is also an alignment edit or the wall silently misplaces. Only 7/8" of the corrugated panel projects past. **The garage sill is a 2x8 PT set flush with the studs' outside face** (`FramingSpec.sill_member`; 2026-10-31): 5 3/16" of its 7 1/4" (72%, behind the 7/16" ZIP) bears on the 6" core, where a 5 1/2" sill bore 3 5/8" (66%) and `structural.sill_bearing_on_core` FAILs it; a 1 3/4" ledge stands inside under a PVC (never aluminium) curb-cap flashing, and the stud length is unchanged (still 1 1/2" thick). A 2x8 is outside ESR-2555's MASAZ, so the garage takes 1/2" cast-in bolts with 3"x3" washers 3 9/16"-4 13/16" in from the sill's outside edge (middle third and core, R403.1.6; printed on S-103). **The garage has no STHD** (owner, 2026-11-20): its stud face stands 2 9/16" inside the core's inside face, so a strap would need a jog no figure prints. No code asks for the three corner straps (R602.10.7 returns; R602.3.5 item 1.2, 89 plf), and the house rule places one only where it rises plumb. BWHD-SW and BWHD-S-DR are an **HTT4** on the end stud over a cast-in **SSTB16**, rod 1 5/16" off the stud face and 2" off the core's outer face (1 3/4" min): 2,580 lb, `structural.anchor_rod_hold_down` (`notes/sthd_esr2920.md`, "The garage, 2026-11-20"). Move a garage panel end and its rod moves with the stud face.

- Do not fix alignment by moving stem nodes — `resolve/stacking.py::_axis_match`'s 1/2" tolerance would silently drop the whole foundation-to-framed stack.

- `FT-GF-*` follow the stem via `Footing.center_on="wall"`, not the node line.

## Guide text pruned 2026-12-25: guide/attic-roof.md

As it stood before the guide was cut to live rules. History, not instruction.

### The eave water chain (`params/roof_trim.py`)

- `params/roof_trim.py` — the eave water chain on RF-HOUSE's west/east eaves, stacked bottom
  to top on the deck: field membrane → PBR 5 x 4 box gutter 58079XX (level, back behind the
  eave face, 3-1/2" flange up under the eave leg) → Image II Extended Eave 52124XX (catalog
  legs-and-bends section, `resolve/roof_image_ii.py`, gated by `Material.roof_edge_trim_kit`)
  → membrane strip-in (GCP IWSDET-102 opt. 2, TL-15; 9" is provisional) → Image II pan hemmed
  round the eave lip → downspout. The gutter's place is derived, none typed: `EaveStack`
  (`resolve/roof_image_ii_eave.py`) gives its origin from the roof layers, and the engine
  sweeps it as one piece with end caps (`resolve/gutter_formed.py`). Rakes are stock
  Residential Rake 52126XX, its foot on the eave leg. The catalog lips are FORTIFIED §4.5's
  drip, graded on the **resolved** deck bearing (2.036" vs 2", thin and provisional); a fascia
  edge (canopy, garage eaves) keeps the derived formed drip (`resolve/roof_drip_edge.py`).
  RF-HOUSE has **no fascia**, so every offset is measured off the eave face. "Continuous" is
  `Material.skin_family`, not tag equality — the walls are exposed-fastener PBR and the roof
  is mechanically seamed, and they read as one skin because both declare
  `skin_family="standing-seam"`. Drop that on either and the flush edge silently reverts to
  a fascia-and-drip-edge detail nobody has drawn. The lap order is enforced by
  `packages/engine/tests/test_catlin_eave_water.py` — read it before moving any of these
  numbers. Hanger, splices, outlet fitting and snow protection are open (`plans/TODO.md`).
  Every exposed eave rib end is filled with 64032XX, the hem beaded and the leg taped per the
  2026 guide (`notes/roof_eave_rib_end_sealing.md`, `resolve/roof_eave_rib_ends.py`); the eave
  is sealed with **no secondary outlet, by decision**; the membrane holds that water, mock-up
  pending. Do not cut weeps.
  The chain is ordered in `_CHAIN_MATERIAL`, the house's one exterior dark. See
  `notes/roof_wall_eave_detail.md`.

### Attic and roof

- Attic is a hot-roofed cathedral space: rafter plates E/W (not knee walls), gables N/S,
  ridge N-S, 6:12, zero overhang.

- **Eave blocking is a 2x6 on edge on the plate, tight to the sheathing** (`eave_blocking="2x6"`
  on RF-HOUSE; 36 blocks, one per bay). Lower bay only, so ccSPF fills over it, the heel
  foamed solid to the plate's inside face; the air barrier is the sheathing band plus that
  foam, not the block. It is also what the gutter girt screws into. See `notes/roof_wall_eave_detail.md` K3.

- **The line every attic station answers to**: roof underside is `1 1/2" + x/2` above the 3/4"
  attic subfloor top (240.75"; decision #109, amended 2026-11-10 by the double eave plate),
  mirrored past x=18'-0" — 9'-1 1/2" at the ridge line, 7'-0" at x=13'-9", 5'-0" at x=9'-9",
  3'-0" at x=5'-9". Every height quoted in `plan/` (window
  head, can light, receptacle, door, duct, furniture, vent riser) is measured from this
  line — **and since 2026-09-19 the seven attic partitions answer to it too**: their raked
  top plates stop 3/4" under it, where they used to rake to the roof DECK plane and run
  11-7/8" of plate through the rafter above (`notes/partition_top_deflection.md`). Corollary for an opening: a head at `h` needs `h + 2"` of rake: `x_outer_jamb >= 2
  x (head + 2")`. (→ log4.md, "Attic and roof" — the 6:12/knee-wall history and cost
  delta)

- `FS-ATTIC` is also the 2nd storey's ceiling: authors `ceiling_below` (5/8" gypsum)
  inline, since `plan/storeys/attic.py` is `# haus: editable` and can't import `params/`.
  Exception: `RM-S-PLANT` uses `Room.ceiling_lining` instead.

- `RM-A-WEST-UNFIN` is now four rooms (was 598 sf unused loft):
  - `FO-A-HALL` (x 10'-0"..18'-0", y 22'-6 3/8"..35'-5 3/8"): stair well + hall run open
    to the roof underside. `purpose=STAIR` must be explicit — `code.R312_1_guard` filters
    on it and `code.R312_1_guard_height` never walks a void, so `CHASE` would drop
    fall-protection checking entirely. Never add x=10' to `FS-ATTIC.joists.bearing_refs`
    for this void — the field is global to the deck and would cut all ~34 joist lines
    including the 17 over the suite.
  - `RM-A-STUDIO`: `Occupancy.HOBBY` (the owner's craft room, 2026-11-11; a bedroom only
    maybe later), `floor_finish="catlin-vinyl-gatsby"` over `plywood-subfloor`, uid
    `CAR401AAAA` (retagged in place). `RM-A-STUDY` next door is oak. HOBBY is habitable
    (R303/R304/R305, receptacle spacing) but not sleeping. **Retyping it BEDROOM adds 15 cfm
    to R403.5** (199.4 delivered vs 203.0, a FAIL) and brings back R310 and the R314 pair;
    `WIN-A-S-JUL-W` and `AL-A-STUDIO` are kept so that conversion needs no rework.
    - 13.6 sf glazing, none addable (south gable mirror about x=18' is fixed; dormer/roof
      penetration excluded). R303.1 has passed on daylight since 2026-09-10 via
      `ResolvedRoom.head_limited_area_m2` (146 sf, area under the roof UNDERSIDE per
      R304.3) rather than the whole 356 sf — needs 11.7 sf glazing (has 13.6).
      `code.R305_ceiling_height` now reads to the gypsum too (`roof_underside_depth_m`,
      2026-11-02): 125 sf at 5'-0", 85% at 7'. RM-A-STUDY is a `STUDY_CLOSET` (not habitable,
      out of R304/R305); RM-A-STUBATH passes on Exception 2. Revert lives in `_r303_floor_area`
      (`checks/code/residential/ventilation.py`). (→ log4.md, literal-reading risk)
    - Exception 1's lumen floor no longer binds this room while it passes on daylight —
      `plan/lighting_attic.py` claims of R303.1-required fittings are stale (room carries
      2,327 rated lm over 146 sf). `REG-A-HP-WEST` stays regardless (heat, and
      `mep.ventilation_distribution`'s fresh-air supply).
  - **The studio eave's services are exposed by choice** (owner, 2026-10-29: "a little
    rustic"): the three lav lines along `W-A-STU-W` and the four west-deck ducts, declared by
    `RM-A-STUDIO.exposed_services`. UPC 312.4 / IMC 603.15 ask protection only where damage is
    likely, never concealment (code basis at the Room). Boxing them into the pocket by moving
    `W-A-STU-N` was rejected (DESIGN-LOG, "Studio eave services").
  - `RM-A-STUBATH` (x 9'-10 7/8"..17'-8 5/8", y 17'-6 3/8"..22'-1 5/8", catlin-vinyl-gatsby). Tag
    must stay `RM-A-STUBATH`, never `RM-A-STUDIO-BATH` — `electrical.room_lighting`
    matches `ED-{room.tag[3:]}-*` and the longer tag would prefix-match the studio,
    merging luminaire sets. x=9'-7 1/2" is `W-S-DC2`'s axis (no stud to bore); y=17'-4" is
    a joist line under `W-A-BATH-S`'s sole plate. The shower's own vent is
    `PR-A-STUBATH-SH-VENT`, 1 1/2" in the 2x4 `W-A-HALL-S` (a 2" bores 68%) into the lav
    revent; `PR-A-STUBATH-VENT` is the 2" wet-wall riser from (9'-7 1/2", 20'-8"). The bar's
    supplies run inside `W-A-BATH-S` and stub out: the SUNNERSTA is open-frame, and
    `mep.run_in_finished_volume` grades the attic against its roof (#94). No `humidity_class` set (NORMAL like every other bath) —
    WET would pull ROOF into the humid-room condensation walk for nothing.
  - `RM-A-POCKET` (x 0..9'-7 1/2", y 22'-4"..36', STORAGE). Door `D-A-POCKET` is in the
    SOUTH wall of `W-A-STU-N`, not the x=10' wall (far side is the void/shaft). A 24x36
    access leaf under the rake (H = 1 1/2" + x/2), flat 2x4 head (R602.7.4): a built-up
    header runs into the raked plates, which `structural.member_interference` grades since
    2026-10-29. Door not scuttle: ERV manifold, OA hood, `VR-M-STACK` head
    sit inside, so IRC M1305.1.3 wants the passageway plus its light and receptacle
    (`ED-A-POCKET-LT1`, `ED-A-POCKET-RC1`). `ResolvedRoom.head_limited_area_m2` is what the plan label
    and `haus build` report beside `area_m2` (whole attic: 496 of 1,171 sf built); every
    takeoff still reads `area_m2`.
  - Walls split for this void: `W-A-C2` (×2), `W-A-N2`, `W-A-W1` — a mid-span tee leaves
    `resolve/topology.py`'s junction solver without a shared endpoint; TAG/UID stay on the
    piece keeping a hosted opening. Exception: `W-A-STU-W`'s north end dies short into
    `W-A-STU-N`'s face, so `N-A-WW-N` carries `open_end=True`. `RB-HOUSE.bearing_refs`
    names all five segments; `test_ridge_beam_depth.py` pins the tuple.
  - ERV hoods: the DISCHARGE is on the NORTH face, +17'-0" at x=2'-0" (second). **The INTAKE is
    on the WEST wall of the mud closet since 2026-11-27** (`W-M-W1C`, y=27'-6", +1'-0"; IMC 401.4
    wants 10 ft from the garage, 17 ft here; the duct drops through `FO-M-ERV-OA-DROP`, one bay,
    no joist cut; `mep.erv_terminal_lot_lines:DU-ERV-OA` is suppressed on the placeholder
    parcel, re-grade when the survey lands). The rest of this bullet is the north-wall history —
    off the attic GABLE (where the leg crossed both gable windows' ROs) and, since
    2026-09-15, off the WEST facade too (`plan/mep_erv_outdoor.py`). The gable objection is about
    W-A-N* at +23'-0" and never applied to W-M-N3B/W-S-N3B. (→ log4.md, why the gable failed)
  - `CD-A-DATA-NE` routes SOUTH — the only option, since
    `FO-A-HALL`'s maxy is `W-A-N2`'s gwb face, severing every west→east route north of the
    studio. `DU-S-ERV-HP-FEED` (92 cfm) sets the chase section, turning east at y=21'-10 5/8"
    in the bay and up through `FO-A-ERV-HPFEED-E` onto the deck into `EQ-S-ERV-MIX`.
  - **The west chase is lanes, not one line** (D2, 2026-09-19). At x=1'-0" the 6:12
    underside is 7 1/2" over the deck and there is no second tier, so five runs drawn on that
    one station were fourteen `mep.run_interference` pairs. It widens to x 9"..38" and each
    radial takes its own lane — HP-FEED 1'-0", STUBATH 2'-0", ATTIC 2'-4 1/2"; 3'-0" is free
    since BED3's radial was retired (2026-11-11); BATH1 drops where it stands. Lane order is fixed: the collar turning west FURTHEST NORTH
    takes the WESTMOST lane, or west legs cross their neighbours' south legs.
  - **FS-ATTIC is I-joist with NO web opening**, so a duct rides ALONG a bay or on the deck —
    there is no crossing bays as there is on `FS-S-WEST`. That is why all north-south attic
    travel is on the deck, and why each radial's east leg is a bay assignment: STUBATH
    21'-8 1/2" (stacked over HP-FEED, the only free tier there), ATTIC 20'-8"; the 18'-0" bay
    is free. STUBATH came down 34.1 -> 27.8 LF.
  - **`RM-S-BED3` has no ERV pickup; it returns to System 1** (owner, 2026-11-11). The 55 LF
    attic radial `DU-A-ERV-R-BED3` is gone; `REG-S-HP-BED3-RET` (12x12 filter-back ceiling
    grille at (26'-5 1/2", 32'-8"), 6'-7" north of the supply) rises a 12x6 through
    `FO-A-HP1-BED3-RET` and runs south on the deck into `EQ-S-ERV-MIX`;
    `D-S-BED3` is back at the stock 1/2", and BED3's 5 cfm went to the kitchen (11).
    `DU-A-ERV-R-ATTIC` is RETURN, like every stale-air pickup, and it is what serves
    `EQ-A-ERV-MAN-EXH`'s return port. `notes/system1_return_path.md`.
  - `DU-A-ERV-R-STUBATH`'s riser is at y=21'-8 1/2" in `W-A-STU-W` — the bath's ONLY 5 1/2"
    cavity, and the suite's wet wall. Both drains hold the axis south of 21'-4 5/8", so that
    station is the first one north of them; it lands between the 21'-4" and 22'-0" studs and
    bores nothing. The two VENTS run that axis end to end at 3'-5"..3'-9" above the attic
    floor, so the grille (`REG-A-STUBATH-EXH`) sits at 3'-0" and the riser stops under them
    (2026-09-26). Raising it again re-opens the crossing.
  - **Level-2 extract is a FLAT trunk in J12's D pockets** (owner 2026-11-07, routed 2026-11-08):
    an 8x4 at x=27" (the one x where every truss's 9x4 R2 lines up) off a 6x4 neck from
    `EQ-M-ERV-MAN-EXH`'s top collar, capped 6" past BATH2's take-off (2026-11-20); five 4" takeoffs
    on shop-made side taps, each in its own bay, plus MUD's on the neck. **Shared legs:** LIVING off BED's 83 3/4" lane at y=12'-8"; the parent
    carries the branch's flow (`plan/erv_balance.py`). Supply lanes on the upper tier: BED
    83 3/4", STUDY 106 7/8"; the 42 1/4" lane is free. One run per D pocket
    (`mep.open_web_panel`). Pressure: §10.14, §10.20.
  - **The static budget charges a path only the trunks on its own route** (2026-11-11,
    `checks/mep/erv_routes.py`), every plenum it passes THROUGH (riser air expands into
    the basement boxes too), and a trunk it leaves at a tap only to that tap
    (`erv_segments.py`, 2026-11-12, note §10.21): supply via `DU-B-ERV-R-SAUNA-SUP` governs
    at 0.579" -> 199.4 cfm (note §10.30). A same-size tee is a branch when its FIRST vertex lies on the
    parent. Junction losses are still ungraded.
  - `AL-A-COMBO` is in `RM-A-STUDY`, `AL-A-STUDIO` in the studio. `AL-A-STUDIO` is beyond
    code while the studio is a craft room. If it becomes a bedroom again, swapping the two is a hard FAIL:
    `code.R315_co_every_sleeping_area` fails if every CO alarm on a storey is inside a bedroom.
  - `code.N1103_6_whole_house_ventilation` grades the DELIVERED 199.7 cfm against **186.5**
    required (five bedrooms since 2026-11-11): MN 1322 R403.5 on 4,824 sf of conditioned floor area,
    measured to the outer face of the structure (sheathing / foundation concrete, not the
    ccSPF, girts or cladding), each stair well deducted once on the storey above
    (`resolve/conditioned_area.py`, `notes/conditioned_floor_area.md`). +13.2 cfm (§10.30). With the
    studio as a bedroom it was −3.0 (a FAIL, with R303.1 Exception 1 in four rooms); 2 cfm or
    less short would be UNKNOWN. RM-A-POCKET and RM-A-EAST-UNFIN stay conditioned (inside the
    hot roof, holding ducts) and leave only the FINISHED area (`resolve/finished_area.py`).

- **`FO-A-STAIR` is the study's opening to the roof (2026-12-21)**, x 246"-425.5", y 5.25"-105.75", less
  the nook (x to 282", y to 42", `FS-A-NOOK`). `ST-S2A` is a Mylen Condor 60 spiral centred on
  (277", 74"), 12 treads, 13 risers at 9.23", platform in the nw quadrant. **Do not move the centre**:
  the sloped ceiling holds it west (78" at x=276.08"), the 27 3/4" way in holds it east, the kit rail's
  1 3/4" to `W-S-SS2` holds it south. `FURN-A-STUDY-CURB` keeps feet off the platform's last strip.
  The two trimmer packs are one length, wall to wall: the south one spans the wall for wind, the
  north one spans clear over `W-S-SS1`/`-SS2` (deflection gap, nothing bears). `notes/study_void.md`,
  `spiral_stair_basis.md`, `spiral_column_load.md`; the hoist is `attic_hook.md`.
  The study and attic study light, heat and ventilate as one volume.

- **`P-M-STRWELL-SS` is the third well post** (`y=31'-2 1/8"`), under ST-B2M's
  half-landings, whose corner is a rim end no host wall reaches. **Every well post stands
  under its landing with its face on the flight's last riser line**, against the partition's
  end stud (2026-11-20): the partition, `W-M-WELL`'s end, both skirts and the head riser
  boards stop on that one plane (`bearing._against_partition_end`). Since 2026-11-16 both well
  posts are concealed SPF 4x4s (`POST_CONCEALED_SPF`) inside `W-B-WELL`, standing on
  `PD-B-WELL`, one 16x24x8" thickened-slab pad cast with `SL-B-FLOOR`
  (`notes/stairwell_post_pad.md`; nothing in the engine grades it). `bearing.py` derives no
  landing post where an authored post rises through the corner, so ST-B2M has none. **Every landing edge and
  stairhead header stands one head riser board past the last riser line** (plus the carpet
  on ST-B2M), so the last tread is a full going; the posts and upper-flight rails follow
  (2026-09-28, `notes/stair_nosing_basis.md`). Over `FO-M-STAIR`'s hole, so
  full-height to `SL-B-FLOOR` like `P-M-STRWELL-S`. See `notes/u_stair_split_landing.md`; move
  ST-M2S and both move. ST-M2S's lower landing rim needs no third post: its ledger runs through
  the `W-M-C5`/`-C5B` split (2026-11-09).

- **The study edge is a stepped conventional partition plus separate casework.** `W-A-SN`
  retains the purchased door on the front y=9'-0" segment; west/rear/east returns enclose
  the explicit `PC-A-STAIR-BOOKCASE` pocket. Only its validated wall geometry can satisfy
  the named north-edge interval of `FO-A-STAIR`; furniture never supplies guard coverage.

- `FURN-A-STUDY-BUILTIN` is one wall-attached fixed run, x=22'-8"..30'-8 3/4", front at
  y=8'-9 3/4", with its back on `W-A-SN-REAR`'s south finish. `SB-A-STUDY` is rehosted to
  it and keeps the 9 7/8" owner-stock oak shelf depth. A 2 5/8" filler closes the west end.

- **`D-A-STUDY` is a Murphy flush mount sitting in its framing** (2026-10-14): face frame on
  W-A-SN's study finish (y=8'-9 3/4"), body through the 32x82 RO, back 3 3/4" proud on the
  loft (swing) side, nothing over `FO-A-STAIR`. Red oak casing (TRIM-STANDARD's `DoorTrim`, derived) on
  the study face only, lapping the face frame 1/2" (`BookcaseDoorSpec.casing_lap`); the
  factory casing ships unused. The 4 9/16" jamb stands 1/16" proud of the 4 1/2" wall: flush it to
  the study face, ease the loft side.

- `FURN-A-STUDY-BRIDGE-FRONT` is one 13 3/4 x 60 x 3/4" owner-stock oak infill in the casing
  plane, x=255 5/8"..269 3/8", from the east leg to the bookcase filler; one 4/4 oak row in
  `haus millwork`. `ED-A-STUDY-SW` is on W-A-C1, clear of the door.
  Cut list and allowance: `notes/study_bookcase_bridge.md`.

- `D-A-STUDY` keeps its uid and wall-hosted semantics but uses `DT-INT-BOOKCASE30`: a
  custom-width Murphy (owner 2026-11-01; sold by the inch of RO), 30x80 nominal, 32x82 RO from
  the finished floor, 28 3/4 x 78 1/2 x 8 1/4 body, 36 1/2 casing, 24 1/4 passage (scaled from
  the 36" chart; Murphy to confirm), 1 1/2 hinge-side clearance. RO x=18'-6 1/4"..21'-2 1/4",
  as far west as framing allows (west king on the wall's end): W-A-SN's raked plate falls
  1/2"/" east and clears the header by 1/8" — don't widen it or move it east. It is west-hinged in-swing and uses the explicit flat 2x4
  nonbearing header. Published clearance envelopes are not a calculated pivot sweep; verify
  threshold anchorage, jamb fastening and floor blocking against the delivered unit.

- **Roof is flash-and-batt in the joist bay**: 11-7/8" TJI 230 @ 24" o.c., 5" ccSPF
  against the deck underside + R-30C batt in the remaining 6-7/8", 5/8" CDX plywood,
  self-adhered butyl membrane, standing seam. R-53.2 at 13.1" deep; interior is paint on
  gypsum only. Oracle: `notes/roof_flash_and_batt.md`. (→ log4.md, prior nailbase stack +
  cost delta)
  - Legal with ZERO above-deck foam under IRC/MSRC R806.5 item 5.1.3 (air-impermeable
    insulation at the sheathing meets Table R806.5, air-permeable insulation directly
    under it): 5" ccSPF = R-32.5 against R-25 (zone 6)/R-30 (zone 7). Graded by
    `code.R806_5_unvented_roof`. NO interior Class I vapour retarder, ever — item 2 makes
    a ceiling poly or vapour-barrier primer a code-FAIL, not just a preference.
  - Condensation check reports NOT_APPLICABLE on this roof by design — a steady-state
    Glaser walk can't grade a stack sealed cold-side by a 0-perm metal panel.
    `condensation._r806_5_deferral` defers ONLY where `code.R806_5_unvented_roof` passes.
  - Do not restore a permeable underlayment/vent mat — the impermeable panel above now
    leaves no gap to dry into. The butyl membrane replacing both self-seals ~1,160
    standing-seam nail-flange screws, this roof's real water risk (counted since
    2026-10-31: Metal Sales 8243100 at 16" x 12" o.c., 1,159 here, 1,822 on all three roofs).
  - 24" o.c. closes as a table read: TJ-4000 p.13 18'-4" against the 17'-11 1/2" run, with the
    joists bearing at the high end (`notes/roof_rafter_span_read.md`). Eave and ridge both take
    H8s on SPF: NW-D217 bars the H2.5A above 3:12.
  - The roof deck oversails the last rafter and spans the wall girts, clipping at the
    cladding's back face — that cantilever is graded by nothing in the engine. Stack depth
    reaches the gutter through `params/roof_panel` (`EAVE_DECK_IN`, `ROOFING_BASE_IN`,
    `PITCH`) and `EaveStack`, so moving a layer moves the gutter; nothing is transcribed.

- **Supported ridge, not a rafter-tie roof**: `RB-HOUSE` is a 5-1/2" x 3-1/2" LSL plate milled to a
  6:12 double bevel (TJ-4000 R14W), bearing continuously on the `W-A-C*` wall (`Roof.ridge_seat=
  "bearing"`). The joists run to the centreline and bear 2-3/4" a side against 1-3/4".
  `structural.ridge_bearing` grades it. The centre walls stop at its soffit, 16.78" under the
  peak (derived, never authored).
  - Hardware: 76 H8s through 7/8" beveled web stiffeners ripped 6-1/2" (NW-D217: 1" past the
    plate), 19 LSTA18 with twelve 10d, primary for ~490 lb of thrust per joist (687 lb, d/c 0.71),
    18 closures of 1-1/2" LSL, 36 SDWS22600DB plate screws, two per bay.
  - The eave is a double 2x6 for the H8's row, so the deck plane rose 1-1/2" (ridge 363.53").
  - Bought as three 12s: `FramedMember.continuously_supported` sends it to the stock ladder.
  - **Revert to hangers** is a data edit: `notes/ridge_beam_detail.md`, "Swap-back".

## Guide text pruned 2026-12-25: guide/exterior-veneer.md

As it stood before the guide was cut to live rules. History, not instruction.

### Exterior colour, balcony and veneer

- One exterior dark, `METAL` (`plan/exterior_palette.py`; Metal Sales Matte Black 106 `#2c2829`
  since 2026-11-07, windows `WINDOW` = RAL 9017), on every dark metal element on the envelope:
  opening casings, roof rake/eave/ridge trim coil, eave water chain (drip edge,
  box gutter, downspouts), guards, and since 2026-09-23 the four wall corners
  (`TR-H-CORNER-*`) and the basement's coated XPS band (`foundation-coating-acrylic-tinted`).
  The garage stem band + Z are the exception: a fixed Una-Clad Matte Black
  (`aluminum-flat-pvdf`, aluminium, never retag it) that `METAL` does not recolour.

- Windows/doors in a clad wall draw casing (resolve/geometry_openings.py
  `exterior_trim`) in this tone. Recolor only via `window_trim` in
  emit/gltf/palette.py + ui/src/three/members.ts `CATEGORY_COLOR.window_trim`.

- Roof edge/water chain/guards get the colour by *material*
  (`metal-dark-exterior`), named by `RF-HOUSE.edge_trim_material`,
  `params/roof_trim.py::_CHAIN_MATERIAL`, and `RAILING_DARK_METAL`. Both
  renderers read the colour authored on that `Material`.

- A gutter/downspout is a solid: `ResolvedSolid.material` wins over category
  palette only when it *states* a colour; a generic ref like `"aluminum"` still
  falls to category.

- Author colours under the tone wanted on screen, not the tone typed: the
  viewer's lighting (0.8 hemisphere + 0.9 key + 0.6 IBL) lifts a dark albedo
  well above itself (→ DESIGN-LOG.md, "Exterior colour, balcony and veneer").

- Guards are `RAILING_DARK_METAL`, split off `POST_WHITE_PAINT`. The stairwell
  posts are concealed `POST_CONCEALED_SPF` since 2026-11-16; `POST_WHITE_PAINT` is gone.

- **The court is 17'-0" clear and has no centre support line** (2026-09-22). Both decks
  span wall to wall on 2x12 KDAT southern pine at 12" o.c. (IRC Table R507.6, 18'-0"; the
  house states 35 psf deck snow, under the table's 40 live — `preferences.toml [structural]
  deck_snow_psf`). **Balcony:** four cast corners, two glulams `BM-SG-BLW`/`-BLE` 18'-0"
  apart, joists on top with the 9" drip cantilever (39 AridDek boards), ties authored —
  `H10ASS` at every crossing, `H2.5ASS` on each beam's two end joists — plus one spare joist
  at -9'-0" (`JoistSpec.extra_lines`) for the enclosure's front track. **Porch:** two treated
  2x12 LEDGERS `BM-SG-LDGW`/`-LDGE` (`Beam.ledger_on`) on the side walls' court faces, joists
  hung on stainless `LUS210SS` (20, two JOIST_HANGER spec connectors), 16'-9" face to face. Each
  ledger runs 2" past its end joists and takes 9 Type 316 Titen HD `THD50600H6SS` (18), rows 5"
  apart mid-bay; `structural.deck_ledger` PASSes on Simpson letter L-A-THDSSLDGR23 via
  `Beam.published_span` (widest gap 1.08' vs 19"). Both joist fields are inset 3/4" at the
  carrier ends so the end joists sit flush; the plank keeps its outline (`subfloor_outline`,
  porch to the wash faces). The permit print opens (2026-09-22). The
  centre columns, their pads, the four porch beams, both centre pillars, `BM-SG-BLC`, the
  pillar chases and the beam caps are retired (spent uids in `params/sunken_garden.py`).

- Four CORNER pillars: 12" round reinforced concrete, FIXED at the base,
  doweled into the 12" wall tops of `W-SG-W1`/`E1` — the balcony's entire
  lateral system in both plan directions.

- **Durability intent (2026-09-12, BLD-02).** The goal is long-term durability of
  exposed concrete in ACI 318-19 exposure **F3 + C2**, not any one coating. The
  code baseline meets it on its own: w/cm <= 0.40, f'c >= 5,000 psi, 6% ±1.5 air,
  2" cover. Galvanized bar is the owner's margin on top of that, not a code
  requirement — which is what lets the spec flex without losing the goal.

- **Bar ladder.** Galvanized, **either** ASTM **A767** (galvanize AFTER
  fabrication — A767's classes are COATING WEIGHTS, not a bend-order distinction,
  so naming cl. 1 never settled the sequence; A780 repair at any field cut or
  bend; a WELDED cage leaves A767 for ASTM **A123**) **or** ASTM **A1094**
  (coated stock, bends and fabricates after coating without repair). ACI 318-19
  §20.2.1.7.2 lists both and ψ_e = 1.0 either way. **Fabricator's choice, named
  on the order.** Black bar at the stated cover and mix is accepted only as a
  **written exception**, when neither route can be supplied on schedule. Epoxy
  (ψ_e 1.2–1.5 lengthens every lap ~50%; delaminates) and stainless (4–6×,
  austenitic thermal mismatch) stay **refused**. Sources: AZZ Galvanizing,
  Winsted MN and NE Minneapolis (the A767 after-fab route); CMC GalvaBar,
  Catoosa OK (A1094, stocked). (→ the buildability study BLD-02.)

- **The cage is a part, not a field-bent detail.** 8" out-to-out of ties — a
  6-5/8" bar circle + 0.625" (one #5 dia.) + 2 × 0.375" (a #3 ring each side) =
  8.0", which is also 12" less 2 × 2" cover — (4) #5 verticals, #3 rings @ 10"
  o.c., 2" cover, in a 12" round. **TEN identical sections house-wide**: the four
  court columns and the six north-entry pours (`params/north_entry_frame.py`
  `ENTRY_PIER_CAGE`), lengths per pour, **tied not welded**. It is NOT the
  catalog stock 8" cage (4 #4, #3 @ 12"): 0.80 in² is under §10.6.1.1's 1.131 in²
  floor, and 12" ties exceed §25.7.2.1's 16d_b = 8" for #4. The authored #3 @ 10"
  is exactly 16d_b for #5. Quote it by name, ten off — Rebarfab (720 First St
  SW, New Brighton MN, 651-633-3337) or a Bolsinger custom against their PASC
  stock format.

- 12", not 10": 2" cover on a #5 cage inside #3 ties needs a 6-5/8" bar circle,
  flush with both wall faces. `SUNKEN_GARDEN_COLUMN_12` serves the court's four
  cast columns; `_COLUMN_20` is retired.

- Beam seat is CAST TO LINE, no grout island: screed the wash/drip lip, take
  tolerance in the `SS316-SHIM-35` shim pack (`CN-SG-STDF-*`), a cast-in HETA20Z
  pair as the tie. `PIER_CONCRETE_12` says NO GROUT ISLAND too
  since 2026-09-12; retyping `PT-SG-COL` did not close that follow-up, it rode
  the island over to the north entry's own seats.

- **Field fit at each rear column (y = -2'-6")**: the joist's `H10ASS` sits beside the
  `HETA20Z` seat straps on the beam face (straps ±5/8" of the joist centre, tie leg from
  ±3/4") — they clear by ~1/8". Install the straps first.

- **A post is the WOOD, not the clear span between its bearings** (2026-09-14).
  `resolve/envelope.py::_post_connector_insets` takes the `ABU66SS`'s 1-3/16"
  standoff (Simpson's 1" over the stirrup's own 7 ga plate) off the bottom and
  the `CCQ46SDS2.5`'s 7 ga seat off the top, from the catalog record. Without it the
  retired `PT-SG-BR2` read 121-3/8" against IRC Table R507.4's 120".

- **`SPEC.balcony_fall_in_per_ft` = 1/4 in/ft** — authored; the rise is derived.

- **The balcony is at 9'-9", 3" under `second`** (owner, 2026-09-23): `SPEC.balcony_level_ft`
  is the `court-upper` datum (`level="second"`), so beams, columns, trim and guard follow; the
  porch fan (7'-3 1/2", its box under a joist) and the three enclosure tracks (104.75") are
  hand-transcribed. Lands
  `D-S-BALCONY` (R311.3, 0.58" under the study floor). `notes/balcony_moment_columns.md` §15.

- `structural.deck_post_bearing` is now NOT_APPLICABLE house-wide and
  `post_bearing/*` has left the engineering register — no post in catlin stands
  on a floor system. `notes/centre_pillar_bearing.md` is KEPT (registered kinds
  must name a live note) and carries a dated section saying so.

- Two beams: treated SYP glulam, `"3.5x11.875"` (24F-V5M1/SP), clear-finished. Author
  DECIMALLY — `_RE_NOMINAL` silently resolves a nominal-looking string 1-1/4" short.
  Engineered items `glulam_beam/BM-SG-BLW`/`-BLE`, each loaded with its own strip (half the
  18' bay plus the overhang, `glulam_beam` basis 3). No supplier row is authored.

- Front-row beam/column line did NOT move with the corner change; its 12"
  column top runs 3-1/4" past the beam end. Re-solving it moves the deck edge,
  fascia, drip, gutter and `BALCONY_FRONT_AXIS_Y_FT` together.

- Fallback: New Castle Steel HDG 6x6x3/16" post w/ welded base plate
  (~$458/10'), still needs a fabricated saddle with no shop drawing made.

- Every guard (porch, balcony, interior stairs): Williams Architectural Products Colonial
  black, ICC-ES ESR-3485 (Ultralox; Menards; Eagan MN); alternate Fortress Al13 Home. 42"
  outdoors (CP262406B); **36" indoors** (R312.1.2; model CP252306B unconfirmed), measured
  off the finished oak (+1 1/2" over the joists). Library types carry the real sections: 3"
  posts, 0.5" pickets. RL-A-STAIR's bases screw to the trimmer pack's LVL and a 2x12 block
  on its south face. ST-M2S's partition side is `W-S-WELL-KNEE`, a 36" framed knee wall
  with a ripped oak-tread cap (`SL-S-KNEE-CAP`), not a guard.

- The porch guard is surface-mounted (`RAILING-EXT-ALUMINUM-SURFACE`,
  `params/porch_guards.py`): **the cast columns BR1/BF1/BR3/BF3 are its posts** (owner
  2026-11-04), so it is one `RL-SG-PORCH-*` per span, ending on a column face by
  `start_post_ref`/`end_post_ref` (a rail bracket per rail, no post). Side legs on the
  W-SG-W1/E1 tops (ESR-3485 anchors through the cast 4.99" base, rows >= 3" off a face),
  a post at each house end, not a wall bracket. Every base sits wholly on one substrate.

- `ST-SG-PORCH` is 45" wide (y -9'-0"..-5'-3", widened north 2026-10-30) so the cast bases
  fit, 2 3/4" in (`code.R311_7_1_stair_width`). Each raked guard is ONE bay (2026-11-04):
  foot base on `SL-SG-STAIRPAD`, head base on W-SG-E1, no tread post (Williams planner's
  55.68" is horizontal, ~59.3" at 31.7 deg against 52 3/4");
  each head post IS `RL-SG-PORCH-SE`/`-NE`'s (`end_post_ref`, one post per junction;
  `notes/porch_stair.md`). Its two raked guards are
  guards only (the Colonial top rail is no handrail, ESR §5.7); `RL-SG-PSTAIR-HR` is the
  Williams ADA pipe rail, `mount="post"` on the south guard's posts
  (`notes/porch_stair.md`). Do not widen further north: HP2's disconnect working space. The south leg
  (`RL-SG-PORCH`, the only one on the plank) runs 2 5/8" inside the plank edge; each base's
  outer screw row lands on the edge joist, the inner on a block (8 in `FS-SG-PORCH`).

- `RL-SG-BALCONY` stays fascia-mounted (SD04964 5/16" x 6" screws through the PVC fascia
  and the 2x12 KDAT rim into 4 1/2" of SYP backing, Ultralox Guide p.37) because
  `FS-SG-BALCONY`'s aluminium plank is the porch roof and carries no other
  penetrations — do not switch to surface mounting. The backing is
  `FS-SG-BALCONY.reinforcements` (flank block pairs, front sisters, the doubled north edge
  joist); the resolver refuses a screw that misses it. The rear edge's flashing is the
  house's BBD75 band trim braked over the deck (`TR-SG-BAND-W/E`), nothing fastened across
  the movement gap. Height is what the stock 48" tube
  gives, 40 1/8" (`notes/balcony_fascia_mounts.md`). Its posts stand in the brackets 1.518" outboard of the fascia
  face (`RailingType.fascia_post_offset`, ESR-3485 Fig. 10). `TR-SG-GUTTER` hangs 1" under
  the bracket bottoms (derived from them, 2026-10-31) and `TR-SG-APRON` laps from behind the
  drip's face into the trough; `test_catlin_balcony_guard_gutter.py` holds the clearance.

- **The court's house face is LP SmartSide 38 Series smooth panel since 2026-11-24**, on
  `W-B-S2-FR`/`W-B-S3-FR` (`EXT_2X6_LP_PANEL`, `SAUNA_LINER_ON_EXT_2X6_LP`: the house's girt
  stack, field-painted Benjamin Moore Potters Clay; `notes/court_face_lp_panel.md`). The girts
  stay at 24", off LP's 16" table, by the owner's call (sheltered, small, cheap to replace), so
  `structural.cladding_wind` is an UNKNOWN carrying the scaled estimate, not a PASS. **Brick is one
  switch away**: variant `court-face-brick` (`sunken_garden.cladding = "brick"` plus the two
  assembly swaps back to `GARDEN_FRAMED_2X6`/`SAUNA_LINER_ON_GARDEN_FRAMED`). `params/court_face.py`
  builds the wythe set and `OPTION.has_brick_face` gates the beam side in place. The brick
  bullets below describe that variant. Its fingerprints are pinned to main's pre-switch house
  except the 7 court records the structure lane re-derived (`test_court_face_variants.py`).

- Veneer `W-B-BRICK` (variant `court-face-brick`; both faces exposed; top at -13 1/3" since 2026-09-22 so
  `FS-SG-PORCH`'s 2x12s pass over it with 2 1/12" of air — nothing grades that gap) stands on
  `W-SG-BRKBM`, a 12" x 17-3/4" grade beam **bedded on stone** (`FB-SG-BRKBM`, drained NFS
  on the wall-bed plane): a soil-supported veneer footing, not a span (owner, 2026-11-04;
  `notes/sunken_garden_veneer_beam.md` §6k). `engineering/veneer_beam` skips a wall a
  bedding hosts, so `veneer_beam/W-SG-BRKBM` is retired; §6j's cage is kept as nominal and
  `bearing_tolerance` is no longer authored. Nothing grades its ~0.5 ksf bearing.

- **Flush on the house strips:** board -4..-6" on FT-B-S1..S4's face, concrete -6..-18",
  brick -6.0..-9.625". FT-SG-W1/E1 run 0.685" north to -6" so TB-SG-W1/E1 (now 2") share
  the beam board's plane; the stem boards stay at -6.685..-4.185" and stand on the extension.
  **The brick is 6 1/2" off the studs** — IRC 2024 Table R703.8.4(1)'s W2.8 row stops at
  6 5/8", so the margin is 1/8". Anything that moves the strip face, the board, the beam or
  the stud line spends it; `structural.veneer_cavity_width` measures it.

- **The ties are W2.8 adjustable wire, an R104.11 alternate.** MN 2020 is the 2018 IRC,
  whose table stops at 4 1/2", so the check reports `veneer_anchor/W-B-BRICK` (the AHJ
  request, no seal). It retires with no house edit when the profile adopts the 2021/2024 IRC.

- Nothing in the engine grades a thermal break for continuity — a `Footing`
  resolves to one blob with no polygon, so verify an adjacent gap directly (→
  DESIGN-LOG.md, "Exterior colour, balcony and veneer").

- `SG_VENEER_BEAM_14` = 12" pour + 2" of 40 psi XPS `Layer`. The beam is its
  own open wall-graph chain and takes the FALLBACK outward sign — do not trust
  it; verify against
  `test_catlin_contract_m3.test_the_veneer_beam_isolates_the_house_footing`.

- `FT-B-S1`..`S4`'s south face is **-4"** (`_GARDEN_END_TOE_TRIM`, via `offset`, keeping all
  25" of bearing); the beam's board and the footing boards sit flush on it. Anything
  re-centring these footings must keep that face (`_HOUSE_STRIP_FACE_IN` transcribes it).

- Brick's y is fixed at -6.0"..-9.625" by the beam; `N-B-BRICK-W`/`-E` sit at -4.06" with
  a 1.94" `air-gap`. x: **9'-6 1/2" / 26'-5 1/2"**, 1/2" off W-SG-W1/E1's clear faces — the
  two soft joints, both 1/2" Class 50 neutral-cure silicone over 5/8" rod (`params/court_face.py`,
  d/c 0.365, 0.731 if one takes the whole run; a Class 25 sealant FAILs that case). The 4"
  Emseal is gone. The reveals are `from_node("N-B-BRICK-W", ...)`, so moving that node means
  moving both offsets with it; `integrity.reveal_concentric` is the guard.

- **No EPS on the backup since 2026-11-04.** `_GARDEN_CURB_CORE`/`_GARDEN_FRAMED_OUTBOARD` are
  membrane + 4" XPS again; the 2" EPS would leave no cavity at all.

- **D-B-SUNKEN's approach is one Trex Tide Pool tread on a 40 psi foam bed** (owner,
  2026-11-03; `support_kind="foam_bed"`, `notes/french_door_catalog_installation.md` §6): no
  AridDek, no cross bearers, no concrete cantilever, nothing fastened to W-SG-BRKBM. Two blind
  recesses (`AO-B-SUNKEN-TREAD-BED` in the curb's tail, `AO-SG-BRKBM-TREAD-BED` in the beam's
  board) make room; Trex fascia box sides close the cavity at the reveal. The tread's back
  sits at the sill nose (6.6" above the court), ~1/2" under the beam top: its slot's outlet
  is an open UNKNOWN. (LP court face, the default: no beam; the nose drips onto SL-SG-FLOOR
  0.77" in from its edge, `drain_slab_ref`, graded in `resolve/exterior_door_foam_bed.py`; brick keeps
  the joint drain.) `integrity.doorway_assembly` tests the sections against every nearby
  solid, so a tread that grows into the beam is a FAIL.

- Do not anchor the wythe to `W-SG-W1`/`W-SG-E1` to cut anchor count:
  unreinforced brick can't span 18'-8" horizontally, and both ends want a soft
  joint — authored and graded since 2026-09-22, both 1/2" since 2026-11-04 (→
  DESIGN-LOG.md, "Exterior colour, balcony and veneer").

- Do not describe this beam as reinforcing `W-SG-W1`/`E1` — those walls already
  PASS `structural.foundation_unbalanced_fill` independently; the beam is the
  brick's footing and its thermal break, nothing more.

- Two engine bugs fixed here: `local_grade_elevation_m` now uses whole-polygon
  containment, not centroid, for footing shelter; `_exterior_shells_by_storey`
  now keeps holes over an open excavation floor rather than filling every
  interior ring once the court connects to the house.
