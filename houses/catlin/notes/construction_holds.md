# Construction holds

Quotes, supplier confirmations, order-time choices, dry-fits, site measurements and
commissioning: work done off the model, by a person, with a supplier or on site. Moved out
of `plans/TODO.md` (2026-11-07), which is design and software only. An answer that changes
the model goes back to `plans/TODO.md` as a design item.

## Quotes and prices

- **Cotton Oak LVP (Karndean AKP-RL38):** get a local quote (the `lvp` row in `prices.toml` is
  still Quincy's placeholder) and check a sample in the house light against the model's
  `#d6cebb` (`notes/lvp_flooring.md`).
- Versadeck / Last-Deck / LockDry quotes for FS-SG-BALCONY.
- RL-SG-BALCONY backing: not designed for the tie from each pack back to the joists, the rear
  end posts' short blocks, or the two corners (`notes/balcony_fascia_mounts.md`, "Not closed").
- PV: incremental installed pricing and site-specific production estimates for the second-row
  study (`params/solar.py`).
- A Metal Sales price for 8243100 (upgrade fasteners, decision #105).
- A Twin Cities yard quote for the court face: LP SmartSide 38 Series smooth panel 4x8 (5
  sheets), LP 440 3.50" smooth trim (2 sticks) and the KDAT 2x4 girts and nailers. The
  `prices.toml` rows are ESTIMATEs (`notes/court_face_lp_panel.md` §5).

- **Bathroom privacy glass (owner, 2026-12-26).** Ask the window supplier for a factory obscure or
  satin price on `WIN-M-BATH2`, `WIN-M-BATH1-W`, `WIN-S-BATH-W` and `WIN-S-VANITY-W` (the tempered
  ones stay tempered). Buy factory glass or stick-on film, whichever the price favours. Upstairs
  bedroom shades are decided after move-in and need no blocking: each of those windows has 3 to
  4 1/2 in of solid studs per side and a header above.

## Supplier and manufacturer confirmations

- **DreamLine Flex, 32-36 in. (`PROD-DREAMLINE-FLEX-3272`):** confirm in its own manual that the door flips to
  pivot at the tub side, and get DreamLine's approval of the pivot side fastened to the aluminium post and
  Corian face (`notes/bath2_shower.md` §3).
- **Lotus LED drivers:** the 120 V chamber is 8.75 cu in. End each feed at its driver; if one must be fed
  through to the next, check the box fill and the listing first.
- **Gree FXU24HP230V1R32AH:** obtain the dimensioned drawing for the ordered cabinet
  revision. The submittal and indoor manual §2.3 agree (merged table visually checked
  2026-11-15). Need the return aperture, supply setback, refrigerant
  and condensate fitting stations/projections, electrical/control knockouts, and the
  internal heat-kit envelope. `notes/flexx_ultra_geometry.md` records the model basis;
  do not fabricate transitions or drain rough-ins from its schematic port stations.
  Confirm the first-six-inches metal requirement against the supply canvas connector,
  and the heat-kit duct clearance wording in indoor manual §4.6 against the floor drop.
  The pan/rails/trap and pitched cabinet are modeled (2026-11-17); confirm shop-pan gauge,
  seams and rail point loads/bearing, that the primary port takes a 3/4 MPT adapter (thread
  unpublished; the secondary keeps its factory plug), and the selected RectorSeal
  SS3 Gen3 97089's delivered body/bracket and wet-tested trip level. Its current drawing
  is undimensioned; the drawn switch envelope is provisional. Preserve Gree's blower
  delay and R32 mitigation in the cooling-shutdown wiring. Confirm the 1-inch fresh-collar land
  on the plenum shop drawing and the locking quadrant on the feed's 6-inch damper; confirm pitched neck transitions
  before releasing the two fabricated plenums (now 27 inches high).

- **Sconce J/J1 (WAC Sprig BL-23210-BK):** confirm it can be hardwired. Output drops from
  623 lm to 287 lm compared with the Stretch it replaced.
- The GL-C-208M's (all twelve tape controllers) electrical and temperature figures come from a manual mirror
  (unconfirmed) (`notes/smart_home.md`).
- WIN-B-SAUNA: the 93 mm Alucover fixed unit stands 0.16" proud of the garden wall's 4.06" foam
  buck (0.56" back dam); A-602 flags it. DAKAM/installer: confirm the proud set or a 3/8" dam
  strip.
- Confirm the Williams 36" Colonial level panel's model/SKU (CP252306B is inferred,
  `library/railings.py`) and its 36" surface post kit at order.
- **FS-M-NE truss order (decision #112).** 16" o.c. is a published TRIFORCE OJ418S read (p. 5,
  40/25 psf L/480, 18'-0"), so this is a stock order plus confirmation. Send the supplier
  `notes/main_floor_truss_basis.md` §2-§3: L/720 live on the order, the web layout (p.4's 24"
  o.c. diagonals and which end takes the 34 1/8" OSB panel; the modelled pocket stations are
  assumed, `notes/open_web_truss_geometry.md` §4), the doubled trusses on the 316 and 332 lines,
  the peninsula point loads (confirm both pairs: doubled, the hand bound is still 1.02-1.10x the
  row's moment) and the fridge/freezer and partition loads; also the blocking panel for the
  `W-B-N1` bays and the two strongbacks (cuts at y 180/196/292/414).
- **Ridge plate, before foam (TJ-4000 R14W):** inspect every LSTA18 and its twelve 10d, the plate's
  straightness along the wall, and full foam contact on the closures and bevel faces. The strap
  is primary structure and is invisible once sprayed.
- Rainscreen closures (2026-10-29): close the supplier questions in `notes/metal_trim_kit.md`
  "Open with suppliers" (Metal Sales x4, the membrane maker, the screen supplier).
- Exterior darks (`notes/exterior_darks.md`): Clopay Black at R-12.9 (dealer),
  order chips, Metal Sales Rogers stock of Matte Black 106, Drutex's RAL 9017 warranty.
- House eave/gutter: confirm strip-in width (provisional 9") with GCP, and Image II + deck +
  membrane acceptance with Metal Sales; deck bearing is 2.036" vs 2" min, provisional.
- Air-distribution products (`notes/air_distribution_products.md`): Vents-US AM 100/125 loss
  curves; FA8 plate and projection; floor-boot and Snappy P13-204 heights; motorised damper
  body and actuator sizes; H&C 531SA 6x12 face; a 125 mm retail valve; prices marked "not read"
  in `prices.toml`.
- Supplier holds from the 2026-11-05 geometry review:
  - Metal Sales / SFS: Profile Vent NFA under the 1" Image II clip, and per foot or per strip
    (R806 passes 562 vs 553 in2); a lower BBD75 panel stopped 1" short of the Transition Trim
    seat; a stock gable end closure for the 7" cover; Profile Vent width; a 4x3 1/2-to-4" round
    adapter.
  - Windows (`notes/window_profile_measurements.md`): DAKAM confirms the ordered adaptor
    (54123/54113 add 30 mm; 50114 adds 50 mm), unit-height datum and stool-bearing rail; fixed
    stools keep the provisional 75 mm rail. Max Light fabricator (Słowińscy): §2.6 item 11 of
    `notes/window_and_door_procurement.md` (with the sill section and adaptor lifting the
    stool over the back dam; 30 mm assumed), and, BEFORE THE FRAMING ORDER, the nine escape
    units' turn-sash net clear opening and hinge angle (the maker's letter, a dimensioned drawing
    or a measured sample sash) and tool-free exterior screen (`notes/egress_window_review.md`;
    R310 rests on an estimate until then). MMI: Z0364688R sill crest
    (ST-G-SERVICE tops at the +1.5" envelope).
  - Murphy Door: confirm the custom 32 x 82 RO flush-mount as modelled (FF datum, legs 78.0",
    body 28 3/4 x 78 1/2 x 8 1/4, casing 36 1/2, passage 24 1/4), price/lead time.
  - Broan: the derived 9 3/4" port 3-4 spacing; 8" flex on those centres. Weyerhaeuser: TJI 230
    row assumes a glue-nailed subfloor. BuildBlock: BB600 course height vs the 64" stem.
  - Frigidaire TWINSPAIRKIT 1/8" seam; freezer handle hand room 3/16" off W-M-PAN-S (floor sample); LG LDTS5552S side-mount with no sub-top. Carpet backing
    thickness (Z-bar answer holds to 0.10"); the carpet on the 3/8" rebond pad. WAC Roland on a flat 753
    cover; DVFR1W trim stand-off. Bypass/bifold 1/2" head allowance.
  - Plumber: the attic WC's 1 1/2" vent (UPC 904.1); basement WC re-route under the slab to
    W-B-BA-E.
- Duct and air-distribution submittals (`houses/catlin/plan/ducts.py`, decisions #114/#121/#124):
  Imperial laying lengths and boot heights (the 12.25" GV0821+GV0811 reducer is a stand-in);
  GV0772's length (drawn at M&M's 7" stand-in; confirm the SKU too, since listings name the 6x8
  increaser GV1360, §10.28); Linx's dimensioned ER90/ER45 submittal (centre-to-face and which ends are crimped, which `radius_m()`
  reads first; 1.0 D assumed). Broan: insulated ducts "same diameter as the ports" vs its own
  6-to-8 transition advice, and top-port drainage (draft at
  `notes/air_distribution_products.md` :331).
  The ERV trapeze: a published hanging rating for a strut-bridge lag into a TJI 230 flange
  (245 lb is TB-808's design example) and the 3/8" rod's 730 lb (B-Line, not MSS SP-58).
  ICC's own IMC 2018 Table 603.4 text (proofread on UpCodes; codes.iccsafe.org refused the fetch).
  `DU-ERV-EA`'s drain tap (`PROD-DUCT-DRAIN-TAP-8`): no SKU read; it feeds `PR-B-ERV-EA-DRAIN`
  through a 3/4" trap deeper than the leg's static (§10.31).
  AAF PerfectPleat HC M8 (nominal 10x10x1) actual size vs the bath-2 stall-dryer's grille holder.
- ERV level 2 flat trunk (`notes/erv_static_budget.md` §10.14): a shop drawing confirming the
  rectangular elbows at r/W 1.0; TrimJoist's and TRIFORCE's shop layouts for the deck pocket
  stations, which assume a 24" pitch.
- Product/cost review holds (2026-11-04):
  - 03-004 Simpson: HHUS410 fastener option and coating.
  - 05-001 Metal Sales: PBR jamb sticks, gutter end caps and straps (unpriced joins).
  - 13-002 Installer/AHJ: confirm the APsmart transmitter/receiver pairing for NEC 690.12.

- **EG4 (NEC 2026 residue; the nine questions in `notes/backup_power.md` §12):** grid-port
  maximum OCPD (63 A authored, or 80 A); GRID/LOAD/GEN terminal rating (`CKT-ESS-GRID` is #6 Cu
  on the 60 °C column); GRID terminals live with the breaker open (705.20(F), the conditional
  404.8(C) label); island-mode N-G bond and open-phase protection (`ED-B-BACKUP-PANEL` is
  authored isolated); a load-port OCPD or a 50 A backup-panel main (705.60); restart after an
  overload shutdown (702.4(A)(3)); RSD switch NO or NC; WallMount breaker opens + and −
  (706.15(D)(1)); the UL 9540 certificate; the 702.6 signal means.
- **ED-B-BACKUP-ENCL (custom enclosure):** order the door hinged right, facing it (110.26 access at
  `W-B-W1`); ask the supplier to confirm.
- **Square D / Schneider:** HOM290 terminal temperature (75 °C allows #3 on `CKT-GAR-FEEDER`)
  and a 90 A plug-on in the HOM2040M200PC; HOM1224M100PRB at the unheated garage (rated
  23-104 °F); HOM2175SB label wording ("type 1" vs "type II", 10 kA taken as In); QO1PAF
  lock-off fit on the QO GFCI/AFCI breakers of `CKT-FH-BATH1/2` (424.19).
- **Unpublished datasheet facts** (the fields stay unset): `internal_clamps` on RACO 232/192
  and Carlon B122A/BH235A/B520A; `rear_projection` on the GFCI and smart-switch types;
  Schluter floor-heat lead ODs;
  a Class 2 marking and listing on the IKEA TRADFRI 30 W driver (the Diode 200 W is "Class 2: No"
  on its sheet), an isolated-output statement for the Lotus SMT-024-096VTHV2, Diode OMNIDRIVE X and
  TRADFRI (411.7(B)), any LED-driver output-cable listing
  (722.140(A)(3)); the Gree units' nameplate SCCR on delivery (440.10, none published); the
  Square D enclosure doors' hinge sides and leaf widths (110.26 access, `door_hinge`).
- **Electrician review:** every proposed conductor size in `plan/circuits*.py` ("engine's
  proposal"), with voltage drop on long runs (it would trigger 250.122(D)); `CD-B-INV-BACKUP`'s
  conductors; the PV wire and EGC (10 AWG PV 2000 V proposed); the short stub-up into
  `ED-G-PANEL`.

### Orders and choices found in the notes (2026-12-25)

Each note has the detail.

- **D-B-SUNKEN's rim header:** run the ForteWEB report and keep it (`engineering_review_2026-11-22.md`).
- **FORTIFIED roof:** two PE letters (ridge beam, PV load path), the UL 580, UL 2218 and UL 1703 reports, then the evaluator's visit (`fortified_roof_cert.md`).
- **GRACE ULTRA:** written coverage for the unvented house roof (`roof_sheathing_and_membranes.md`).
- **KDAT lumber:** which preservative, before ordering; the fasteners' coating follows it (`beam_water_protection.md`).
- **Windows and doors:** Alucover nail fin and NAFS/DP, the garage door's rating at 16 ft, 1201 marks, a quote with sizes merged, one for security glass on the main floor (`window_and_door_procurement.md`); strike plates, DS2000 bore and warranty, factory black (`exterior_door_hardening.md`).
- **Court ladder:** the WLA6SS's stand-off (7" assumed), before ordering (`plan/court_ladder_types.py`).
- **Basement carpet:** the dealer's word on stretch-in, a slab moisture test, samples, seam layout (`basement_carpet.md`).
- **Backup power:** the Rheem's element and ports, the Sapphire's HA support, V2H with Xcel, DSI on the 2026 NEC and ESS listing (`backup_power.md`).
- **Floor heat:** buy a second Warmup 10k sensor per floor with the cable, and read Schluter's
  current warranty text (`smart_home.md`).
- **Smart home:** the RS-485 adapter for the inverter; the 87504 opener's button colour on arrival (`smart_home.md`).
- **Lutron MA-T51:** the neutral or the no-neutral one (`wiring_device_geometry.md`).
- **IKEA:** four unread AXSTAD and combination articles, basket clearance, METOD fit (`ikea_sektion_order.md`, `kitchen_stock_cabinet_details.md`).
- **Sauna cushions:** suitability for a hot sauna, in writing (`sauna_seating.md`).
- **Lights:** the items marked CONFIRM (SKU, wet and UL listing, W/ft) in `plan/products_lighting*.py`, `plan/lighting_types*.py` and `plan/ikea_lighting_types.py`.
- **Finishes not chosen:** the primer sheet for PR-1, PT-5's colour code, the Trex deck colour, which prints on a sheet (`paint_selection.md`).
- **Grounding** clamp and aluminium-to-copper connector brands (`plan/grounding_types.py`).
- **Porch fan box:** its marked capacity and colour code (`porch_fan_box.md`).
- **Plant room:** the chosen membrane's and KERDI-BOARD's published perms in place of the specified ones (`plant_room.md`).

## Owner holds before work proceeds

- **Soil report read against the design before any excavation** (`inspections.toml`
  `soils_report`; `tasks.toml` `site/soils-report`). OSHA type B or C soil means shoring or an
  easement; under 2,000 psf at the house footings means wider strips; clay at the court bed means the `AN-SG-SOIL` lean wall; poor infiltration means the
  18 in. stone course.
- **Blower-door and hose test on the foamed shell, before siding, batts and drywall**
  (`inspections.toml` `foam_air_water_test`). Compare the result with 1.0 ACH50 and write the final
  result into `preferences.toml`.
- **Court wall pre-pour:** `CD-B-SPA` tied at mid-wall, its three sleeves set, and an
  expansion-deflection fitting chosen for the foam gap between house and court. The fitting must
  sit free of both pours. The pipe crosses the thermal-break slot: split that blockout round it,
  then notch the board round the fitting and foam the notch, still full height each side.

## Image II eave sealing

See [roof_eave_rib_end_sealing.md](roof_eave_rib_end_sealing.md). The software records and bills
the treatment; none of these has been done.

- **Metal Sales 64032XX:** confirm chemistry, package, color and technical data, including
  compatibility with PVDF/galvanized panel and the butyl membrane and tape.
- **Rib fill depth:** the 1-1/2" is an allowance; the guide gives none.
- **Mock-up before installation:** two adjacent panels, one joined seam, real plug, hem bead,
  tape, strip-in and gutter apron, at 6:12; add a 4:12 garage sample if its attachment differs.
  The eave is sealed with no secondary outlet by decision; this confirms it. Show pan runoff to
  the gutter. Put dyed water on the strip-in under the pan, upslope of the tape and beside a
  plugged seam, hold a day or two, then take it apart. **Pass:** deck edge, wall head and behind
  the eave face dry; no dye under the membrane or strip-in laps; tape and hem bead intact and
  bonded; the plug bonds nothing that must move. **Fail:** revise the strip-in detail; do not
  cut weeps or reopen ribs. Photograph finished rib ends and record product and batch. This is
  an installation check, not a certified wind-driven rain, ice-dam or durability test.

## AHJ readings

Questions for the inspector (2026 NEC residue). An answer that changes the model goes back to
`plans/TODO-nec-2026.md`.

- 406.9(C)(1): the Bask outlet `ED-M-BATH2-TUB-RC` sealed in the tub deck box as a fixed barrier;
  the studio shower glass as a barrier for `ED-A-STUBATH-GFCI` (2.2 ft).
- Owner readings to confirm: 210.52(A)(2), a rafter plate under 5'-0" of head is not wall space
  (R304.3); 210.70(C)(1), a door into a room with no other door is not an entry (D-B-ESS);
  410.10(D), the tub zone is the tub's own room (`ED-M-LAUNDRY-TRACK`).
- 210.63(A): does the ERV count as HVAC equipment?
- 480.7(B) below 60 V (the EMERGENCY DISCONNECT label is conditional); `RM-B-ESS` as a battery
  room (480.10(E)).
- `CD-B-SPA`, 1 in. PVC cast into `W-SG-W1`: does any Table 300.7(A) cover row reach it; a
  fire-rated assembly for 300.23.
- 690.31(D)(2) label count on concealed PV dc lengths.
- The laundry receptor and its cleanout behind the pulled-out tower (`pocket_door_at_laundry.md`).
- **BATH2 toilet vent, before the joist order** (2026-12-26). Ask, with this sketch:

  ```
  section at FX-M-BATH2-WC, looking east (not to scale)

          WC                          | W-M-HS1 |
       __[   ]________ floor _________|    ^    |_____
          |      FS-M-WEST / FS-M-MECH joist seam  |
          |        1 1/2" vent, LEVEL, 16" north -13 1/2"
          +----------------------------------------+
          |
          3" WC drain, south to the stack
  ```

  (a) Will you accept `PR-M-BATH2-WC-VENT`'s level leg at -13 1/2", laid with drainage fittings and
  pitched back to the drain? The joist seam leaves no room for a 45-degree rise.
  (b) If not, will you accept the shower and WC as a 3" horizontal wet vent under UPC 908.2, the WC
  connected last? That deletes the WC's own vent.
  Only if both are refused, have the joist supplier detail an opening at the seam.
  Background: `bath2_vent_move_options.md`.
- **Water heater relief pipe** (at permit): will the inspector accept `PR-B-WH-TPR` ending 2 1/2" over
  the rim of the workshop's utility sink as the "safe place of disposal" in Minn. R. 4714.0608 (3)?
  If not, go back to the old ending: down beside `W-B-STR2` to 6" over the niche's slab.
- **ERV bath pickups** (at permit): may the six bathroom extracts meet 20 cfm on boost only? They
  draw about 10 cfm each at the everyday speed (`erv_static_budget.md` §10.34). If refused, the ERV
  stays at full speed.
- Permit lead days, appointment window, reinspection fee and inspectors' numbers (`inspections.toml`).
- **Stone bed under the house footings** (`inspections.toml` `footing_bed`): will the official accept
  7 in. of #57 on geotextile under R403.1 / R401.4, on the geotechnical engineer's letter? The bare
  soil is seen before stone goes in.
- Ufer earth contact: footings on 7 in. washed stone over geotextile (`code.NEC_250_52_ufer`), at
  the footing inspection.

## Utilities

- **SPRWS** (Engineering 651-266-6270): does the meter set carry a check valve, and what is the
  static pressure at the main? This decides the expansion tank and PRV
  (`notes/water_service.md` §4).
- **Sewer:** the next upstream manhole-cover elevation on the survey datum (Public Works
  651-266-6234; the `site/sewer-permit` task asks only for invert). The backwater valve
  `PA-B-BACKWATER` is drawn on the basement drain. Leave it out only if this cover proves lower
  than the basement floor (UPC 710.1).
- **Xcel:** available fault current at the meter (`available_fault_current_a`; grades
  `electrical.panel_sccr` on five panels and 440.10), and the lateral size (past 500 kcmil Al /
  350 Cu the water bond goes from #2 to 1/0 Cu).

## Delivered parts, dry-fits and site measurements

- **Backwater valve `PA-B-BACKWATER`:** check its length, its built-in drop and the floor box
  against the 29 in. of pipe before under-slab rough-in. The 4x3 bushing at its inlet must be
  eccentric with the inverts flush: the pipe has no fall to spare.
- **Tub filler stops:** reach both by hand through the closet panel before the walls close (the
  cold one is 30 in. in, a long arm through a 14 1/4 in. opening). If it cannot be reached, leave the pair out.
- **Garage heater `EQ-G-HEATER`:** measure floor to ceiling at the south wall before drilling. The
  bottom must be at least 94.5 in. up and the top at least 15.8 in. below the ceiling; the drawn
  height leaves about 1/4 in.
- **Confirm the delivered parts:** on the PROPH80 T0 RH120-MSO, the scaled T&P outlet (~46",
  front-left; the relief pipe must fall from it and still pass over the sink's 43" faucet), the HydroBoost riser's projection (r ~15", 2 1/4"
  off `D-B-CLOSET`'s 75-degree sweep) and the cord's length (`notes/water_service.md` §1); and the
  ProSaunas vent hatch's cutout and free area (unpublished; (844) 565-1113).
- **Water heater, child safety, on delivery:** try the button lock (UP+DOWN, 5 s); look at the exhaust
  grille and fan guard for finger gaps; confirm the 132 F tank and 120 F mixing-valve settings; cap
  the drain valve (3/4" hose cap, about $3); turn the cold stop's lever away from the hall. Then check
  that every drain over the utility sink ends over its bowl, not the faucet deck.
- Test-fit one A19 in the Soren 50910BK (P6) before ordering the set (`notes/smart_home.md`).
- Before fabricating RM-M-STUDY-CLOSET: complete the 60-minute seating mock-up, verify occupied
  cushion height, lumbar fit and bracket/blocking connections, and record any dimensional
  changes in the bench spec.
- Kitchen sink fabrication hold: dry-fit KHU100-32 / Bolden KPF-1610SFS / Badger 5 / Dearborn
  P9703WBG in the 36-inch SEKTION. Verify delivered Badger revision, clip/washer and rail
  access, full hose stroke, cleanout clearance, vent fitting/bore envelopes and the inward
  tilt-turn window sweep (full turn likely obstructed). See `notes/kitchen_sink_installation.md`;
  product/connection specification is complete, physical fit is not released.
- Measure Glacier Bay QL033Y and SUNNERSTA on site; confirm the Chulton as one-hole.
- **Read off the labels on delivery:** the FS140's In (230.67(E)) and where a Type 2 lands at the
  meter-main (load side of a main); the DU222RB date code (Schneider PRB-207512 lists 1401-1803).
- **Main panel `ED-T-PANEL` (QO154L225PG):** electrician confirms the lugs for the 4/0 Al feeder
  (sheet: 6 AWG-300 kcmil) and that the QOCMF54UC cover fits.

- **Garage ground rod resistance (owner, 2026-11-27: one rod, `GE-G-ROD-1`).** NEC 250.53(A)(2): a
  lone rod needs a measured 25 ohm or less, or a supplemental electrode bonded to it. After
  driving it, have the electrician fall-of-potential test it, keep the test record, and author
  the reading as `measured_resistance_ohms` on `GE-G-ROD-1` (`plan/electrical_grounding.py`).
  `code.NEC_250_53_lone_rod_resistance` is UNKNOWN until then, PASS at 25 ohm or under, FAIL
  over (drive a second rod 6 ft off or add a plate). It is staged (non-blocking) at the permit
  print but holds the rough electrical inspection.

- **Porch and porch stair ledger anchors, at the pour and before drilling (owner, 2026-12-26).** At the pour, the
  walls' top court-side bar is tied 6" below the wall top and kept 1" clear of the anchor spots marked
  on the form (`AN-SG-TOP-BAR`, basement plan). Before drilling, scan every hole; if a bar is in the
  way, stop and ask, never cut it or move the anchor (`AN-SG-LEDGER-DOWELS`, main floor plan). As
  drawn every hole is clear: 1.6" to the top bar, 1.9" to a column dowel, 1.4" with the cage turned to
  its worst (`rebar_layout_basis.md`, 2026-12-26). The daybed's `CN-SG-DAYLDG-4` and `CN-SG-LDGW-7` carry its
  hanger, so an answer there rechecks `court_daybed_anchor.md` §5. Both notes cover
  the porch stair's ledger on W-SG-E1's outside face too: `CN-SG-STLDG-3` is drawn 0.9" from a
  vertical, so its mark on the form is what buys the 1".

## Commissioning

- **Radon, after move-in:** closed-house test in the basement, repeated in the first heating season
  and every 2-5 years. At 4 pCi/L or more, fit the fan at `VR-M-RADON` on `ED-A-RADON-RC`.
- **ERV at two speeds:** balance at full speed, then measure every terminal at both; booth use must
  call boost (`erv_static_budget.md` §10.34).
- **Floor-heat cable, both heated floors:** Schluter's four tests, a photo before thinset, then the
  log and registration within 14 days; second floor sensor embedded, lead coiled in the stat box.
- **Gym echo:** clap-test after move-in, before buying absorbers (`gym_acoustics.md`).
- **Mechanical niche slab:** pour it to fall toward SM-B-RADON, for a leak and for the T&P discharge if
  the inspector refuses the sink (AHJ readings).
- **Meter the EG4's real overhead.** `takeoff/backup_calc.py` counts the 12kPV's datasheet idle
  (<55 W standby) and 94% maximum efficiency; both flatter a ~250 W outage load. Measure
  islanded idle and low-load efficiency at commissioning, with the backup duty cycles and the 13
  alarms' standby, and re-author them. See `notes/backup_power.md` §6.
- **Plant heater on the Eve Energy plug:** 12.5 A continuous is 83% of its 15 A; set the heater
  to its 900/1200 W step (design loss about 510 W) or confirm continuous duty with Eve.
- **Leak sensors:** after move-in, test each of the 16 where it lies; buy mains Zigbee plugs only where the signal is weak (`leak_detectors.md`).
