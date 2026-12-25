# TODO
Reminder: all items should design around clean export to Revit/Sketchup/IFC (follow industry standards where practical), and also be coded in accessible, "vibe code friendly" library configs.

Sourcing quotes, construction todo doesn't belong in this document, this is just softwared and house design todo. Quotes, supplier confirmations, dry-fits, site measurements and commissioning go in `houses/catlin/notes/construction_holds.md`.

We generally want exact products specified (or standard/commodity sizes) so we can verify everything works together correctly.
Our general goals are decent longevity and quality at a reasonable price, avoiding premium items unless clearly a major improvement for our needs.
Note that many of the pinned decisions in the code base here aren't as fixed as they sometimes claim, the "fixed" decisions were usually fixed in a narrower context, and can be changed for sufficiently good reasons.

+X: project east, +Y: project north, +Z: up. Rotating the house off axis is supported: set
`Site.true_north` (decision #153, `resolve/compass.py`).

## Needs your decision

- **What the permit sheets show as open** (print redesign, #183). Each needs an owner choice or a source:
  - Footing drains are modelled centred on the footing edge and below bearing; the note says beside it.
  - Attic access is 2'-2" clear.
  - Hangers HG2 and HG6 have no size. Beams BM1 on S-101.2 and BM4 on S-101.3 have no published load
    row; BM1 and BM2 on S-101.3 record no bearings. J1's short joists have no blocking.
  - Two vents have no material. The entry steps' washed-rock base is not modelled.
  - A-501's gutter hanger, strip-in width and ridge screw spacing print as PROVISIONAL.
  - Not stated: termite, flood, air-freezing index, mean annual temperature, unbalanced and sliding
    snow, roof wind by zone, water-heater efficiency. No Manual J/S/D.
  - The canopy heel tie passes at three nails (1.11) only if every truss nail lands.

## Remaining Work

- **Concrete spec UNKNOWNs (8) wait on the mix submittal and a soil test:** chloride x4
  (ASTM C1218), ASR x2 (the aggregate's C1293/C1260 result plus a C1778 structure class), SCM
  x1 (cement standard/type), sulfate x1 (soil test, ASTM C1580). They sit on the permit
  checklist's non-blocking "Concrete materials for the exposure class" line, not on an
  inspection. Galvashield XPX anodes for the salt-splash court walls are undecided. Curing,
  cold-weather placement and slab joint layout exist only in prose.

- **Sheet layout (decision #146).** Gypsum is not laid sheet by sheet.


### Left out of decision #142 (metal-wall penetrations)

- **The utility lateral** ends 11'-9" south of the meter-main with no riser modelled.
- **The SER feeders** have no element, so the meter's nipples and their boots are not derived.
- **Through-panel strap fasteners** (strap to block, block-to-device) stay in the field-grid count; only the strap block's two 6" through-screws bill in `[wall_penetrations]`.
- **Dektite #2** has no row: no published US listing for it was found (2026-11-20), so a pipe
  between #1 and #3 takes the #3.

### From the 2026-09-10 notes triage

- **Low-voltage devices still unmodelled:** the doorbell, both cameras, the leak probe and
  the lock exist (`plan/smart_home.py`); an outdoor weather station and any access reader
  do not, if wanted. Place them before drywall, on the AP rollout's pattern (type,
  placement, PoE budget re-check). -- DEFERRED

### Lighting Residuals

- **Lighting confirms left after 2026-11-07** (`houses/catlin/notes/smart_home.md`): the Omvi 3i
  is not on HA's `reolink` list (RTSP works, ONVIF unlisted); the garage GL-C-208M's Wi-Fi/Matter
  VLAN is unplanned. E4 coves
  stay ~102 lm/ft per white channel (no 12 mm RGB+CCT tape reaches 250; owner accepts).
- **Owner: move the indoor cove controllers to the Matter GL-C-208M too?** The coves are the
  only Zigbee devices; doing it retires the second ZBT-2.

### MEP residuals

Live campaign record: `houses/catlin/preferences.toml`; `haus check houses/catlin --no-suppress`
is the unsuppressed score. `mep.run_interference` (2026-11-08) and `mep.riser_through_deck`
(2026-10-26) are closed with no suppressions. Supplier and utility asks for these items are in
`houses/catlin/notes/construction_holds.md`.

**Owner decisions**

**System 1 air handler in the attic** (`RM-A-EAST-UNFIN`, 2026-11-11,
`notes/flexx_ultra_geometry.md`). The room stays conditioned while it holds the unit; only its
finished area drops out.

**Plumbing**

- [ ] **Basement backwater protection, before under-slab rough-in.** Once the upstream
  manhole-cover elevation is known (construction holds), compare it with the basement fixture
  floors under UPC 710.1 and protect only the affected low branches.
  [UPC 710.1 guidance](https://forms.iapmo.org/email_marketing/codespotlight/2019/Oct17.htm)
- [ ] **Water-heater PRV, pending SPRWS pressure.** `PA-B-WH-XTANK` (Amtrol ST-12 class) is
  modelled. After SPRWS's static-pressure answer (construction holds), author a
  `PipeAccessoryKind.PRV` ahead of the meter set if static pressure is over 80 psi (UPC 608.2),
  and re-check the tank row (`notes/water_service.md` §4).

**Autorouter.** `docs/routing.md` Limitations covers the rest (trunk `-END` riser in W-M-E1's bay,
branch overlaps, ERV trunk/flex/ERV-R-BATH refusals, wall-hung port stub, WC arm, search U-turns,
`--lift` on a first-leg tee). Open holds:

- [ ] The scorecard's reference (`tests/data/route_scorecard.json`, blessed 2026-11-14) is behind
  Catlin, so `test_route_scorecard.py --autorouter` fails. Now refused: `run:KITCH-DRAIN`,
  `tree:basement`, all of `tree:CW-TRUNK` and half of `tree:main`; `house:basement-duct` is longer.
  `tree:CW-TRUNK` and `run:KITCH-DRAIN` stop at their time limits. Read each row, then bless.
- [ ] `--tree PR-M-S-SUITE-DRAIN` refuses TUBSH and WC at every rung: real holds (trusses y=224/240
  leave only D13, held by PR-B-CW-SUITE; D14 likewise; the WC's D12 is PR-A-HW-STUBATH's).
- [ ] `--group BATH2` refuses TUB (held to its own vent) and WC (the wye inlets at y 262/271 on
  PR-B-MAIN-DRAIN block y 254-279). The authored three-vent design stands; 908.2 is an AHJ question.

### Performance / energy follow-ups

- **Catlin's rebuild is over its time limit**, so `scripts/verify.sh --full` fails at
  `test_resolve_perf_guard.py`. Alone on a quiet machine (2026-12-24): best rebuild 7.6 s against
  6.5 s, `resolve` 7.1-7.3 s against 5.5 s, all details 6.9-8.3 s against 6.0 s. On 2026-11-04 the
  rebuild was 5.0 s. The library cleanup did not cause it (the commit before it, `10a953840`, times
  the same). Find which stage grew before touching the budgets.
- **PV residue after the R324.6 re-lay** (18 x Aptos DNA-108-BF10-410W bifacial, portrait, one
  row per plane, 18.0" hull ridge setback, 36" north-rake pathway; `code.R324_rooftop_pv_access`
  passes). Published PVKIT grab-capacity lookup is complete (EdgeGrab 353 lbf / MidGrab 861 lbf;
  see `houses/catlin/notes/pvkit_rake_review.md`). Open: actual grab/frame engagement and
  Aptos-approved clamp zones, current evaluation/applicability, site rake-zone uplift reactions
  and complete PV-to-roof load path, the DLI roof load table for 873 lb of modules,
  AHJ acceptance of a rake-end pathway, the PV homerun path (keep it out of the pathway). The
  R324 text is read off [MN DLI's sheet](https://www.dli.mn.gov/sites/default/files/pdf/fs_res_solar.pdf); confirm with St Paul DSI.
  The cost-options study lines 94 and 402 still say 5.28 kW.

### House menu on `haus serve`

- [ ] The PWA's house drop-down takes a plain list (`ui/src/components/shell/HouseMenu.tsx`).
  Preferred local shape: `haus serve A B`, one URL per house, each with its own state.

### Someday (low value)

- **IFC/glTF interop** (found 2026-08-22, not fixed). The spatial structure (`IfcProject`, site,
  building, storeys, property sets) gets a random GlobalId on every build, so a linked-model reopen
  does not recognise the containers; per-element ids are stable. glTF materials are named by colour
  (`color_rrggbbaa`), not by category. Only a real Revit or SketchUp can settle: units and axis on
  Revit's Import 3D, and SketchUp's reading of the flat colours. Revit ignores `IfcMaterial` property
  sets (revit-ifc#172), so add none.
- `params/sunken_garden.py` and `plan/electrical.py` (catlin) are far over 500 lines; split them on a
  quiet tree. The sections of the court file name the seams.

- **Pipe support spacing is ungraded** (UPC Table 313.3 via Minn. R. 4714.0313, plus MN Table
  313.3.1); the profile says so. Needs a `support_spacing_in` on `PipeRun` and a
  `mep.pipe_support` check. Field-inspected, not a permit gap.
- [ ] About 400 connectors with no fastening schedule (LTP4, H8, H2.5A, LS30, LSTA, ...) are not
  graded by `structural.connector_substrate`. Floor-opening trimmer packs landing off a stud are
  graded by `structural.point_load_on_plate` but not derived a stud (they resolve after framing).
- [ ] Deferred checks: M1506.3's 3 ft exception (the ERV exhaust's operable-opening distance is
  graded under IMC 501.3.1; dryer exhaust is not); a damper actuator inside a duct; R403.3
  linesets unread (`mep.pipe_insulation`, #154). A recirculation pump has no model element.

## Questions

- **Pipe insulation text and R (decision #154).** The 2012 IECC R403.4.2 list and Table
  R403.4.2 were read from a secondary quote (codes.iccsafe.org 403s); confirm against the
  printed edition or the AHJ. The 1/2" sleeve's R-3.1 is the spec string's figure; re-read
  Owens Corning 722579 for the 1/2"-PEX size (pipe R falls with bore).

- **Radon fan power: confirm with the AHJ/MDH.** MDH's post-mitigation checklist wants an
  exterior fan hardwired with a disconnect in sight; `ED-A-RADON-RC` is a WR GFCI receptacle
  (cord-and-plug as the disconnect). No design change unless they refuse it.
- **Is a silt fence required at all?** The owner doubts it on a flat, small residential lot.
  It is drawn on the W/E lot lines for now (`houses/catlin/plan/site.py`); ask St Paul DSI at permit.
- **Cavity "canary" RH sensors** wanted in a south and west stud bay (no liner redundancy
  otherwise); no sensor element kind exists. (desired but not as explicitly modeled)
- Porch datum (2026-11-15): the court's north line is `W-B-BRICK`'s south face less a stated 3/8" (`_COURT_SETBACK_IN`), -10" as before; `gap_to_house_in` is gone and the cladding gap is 3.25". Closing the 3/8" (deck to the brick) is an owner decision, not taken.
- Figure out a space for a cat litter box. Options: either a cat door on the current vanity planned (no change) or a wall mounted sink leaving space for a self emptying litter box.
- Wall W-A-GC-S and it's matching south pair should have bookshelves against them, likely custom to fix the short triangle present there. In between them a linen floor mattress on tatami mats.
- Perhaps mount the espalier posts on sonotubes to increase the lifespan of the posts.
- [ ] W-BW-SCREEN lower timber end nails (`houses/catlin/notes/entry_screen_mdo.md`): read the S10ACN's bending yield strength from Simpson (graded 0.51 at an assumed 60 ksi floor; passes down to 16 ksi) and confirm C_eg 0.67 against NDS 2018 §12.5.2 in print.
- Plant-room reservoir (2026-11-11): manual-fill tank, two independently timed shelf-pot circuits, one packaged wired WaterWatcher cutoff and automatic M8000-NO/RIBU1C low-water permission; shared geometry/BOM and 11.75-gal spill budget updated. Itemized provisional hardware $1,026.61 against $1,200 target/$1,500 ceiling. Still open: WaterWatcher revision/humidity/load/recovery qualification, commodity supplier SKUs/quotes and NPT/NPSM sealing interface, plumber-approved removable fill, supply-sizing basis, physical containment, electrical/hydraulic commissioning and ten-day trial. See `houses/catlin/notes/plant_reservoir.md` and its procurement CSV.
- Plant-room reservoir: close WaterWatcher qualification, exact supplier SKUs/quotes and NPT/NPSM adapter seals before purchasing. Itemized estimate $1,026.61; target $1,200 plus $300 contingency under $1,500. Confirm attended removable potable filling and complete commissioning/ten-day trial. [Reservoir note](../houses/catlin/notes/plant_reservoir.md).
- Maybe add a lighting view to the UI (lights generate cast lighting effect, background otherwise goes to full shadow/black)
- Left from the November 2026 geometry review (closed; its files are in git before 2026-12-24):
- The balcony backing's nail schedule back to the joists is undrawn (`houses/catlin/notes/balcony_fascia_mounts.md`).
  - [ ] DWV: `PR-M-BATH2-WC-VENT` runs level under the FS-M-WEST joist 016/017 + FS-M-MECH 000 seam at -13 1/2" (MN 905.3, under the bowl's real rim too; `mep.vent_connection` ADVISORY). A 45-degree climb is 0.21" short (7.69" of flange footprint vs 7.475" of web-zone travel), so no WC position along W-M-HS1 helps. Option 2 (WC to W-M-W3 bay 13-14) FAILS UPC 402.5: re-measured 2026-11-15, the bowl front stands 23.06" off the tub deck's Corian apron against 24" (0.94" short; the engine does not grade it, the deck is walls). No WASHLET+-ready bowl found at <= 27.34" deep ([note](../houses/catlin/notes/bath2_vent_move_options.md) addendum). The vent stays ADVISORY pending an engineered chase.
  - [ ] Header residue (decision #116, `houses/catlin/notes/header_spans_r602_7.md` §5): the `5.25x7 LVL` row in `prices.toml` is an estimate ($13-24/LF material, off the house's own LVL $/bf); replace it with a retail number, ordered as a beam (R/L, probably special order; sold as a column it runs about twice that). The moved FO-A-STAIR trimmer lands on the plate just past WIN-S-STUDY3's north king, ungraded. D-B-GYM's north king stands 1.2" past W-B-CS3's end on W-B-CS2's line.
  - [ ] D-M-LAUN after the 2026-11-07 move (review of 8b1cf155d). (1) **Washer rough-in hold.** Dedicated standpipe, dry vent and collector tie are modeled on W-M-CLN. Resolve LG's 4" rear clearance and service access before authorizing the rough-in. The trap pocket and the existing door leave about 12 1/4" in front at the trial tower station. See the [laundry detail](../houses/catlin/notes/pocket_door_at_laundry.md) for the remaining depth, hose and inspection checks. (2) **Tub access.** Preserve at least 8" of opening beside the tower and a 12" approach strip in front (pinned in `test_mep_plumbing.py`). (3) **W-S-SN3's line**: carried by `P-S-SN3-SQUASH` and the LSL rim sister in FS-S-WEST (`structural.stacked_line_ladder` PASS); the rim must go on TrimJoist's layout. `P-S-SN3-SQUASH` still carries BM-S-BATH-E's point.
  - [ ] Pocket door head: the casing sits 2.04" over the leaf; get Eclisse's head-finish detail. Backing bands, settled: the owner kept BK-M-S1-HP2-BED, BK-M-S2-HP2-LIVING and BK-M-N2-HP3-STAIR.
  - [ ] Fit residue after the 2026-11-06 fit pass: no readable DensShield price (`gwb-glass-mat` unpriced, ~99 SF billed since the review); Sterling drain 8 1/4" (kept by owner, 2026-11-08; `notes/framing_bore_limits.md` §12); FX-S-SUITE-WC tank 1.09" off (flange held); Uponor LF2821050 A 14.95" (submittal) vs 14.675" carried; seat beams: the LUS26-2Z now hangs on an 11/32" filler notched round the CBSTQ strap (end gap 0.1055" vs note m's 1/8"; `notes/canopy_west_band.md` 2026-11-06 (b)). Simpson publishes no filler installation, so ask Simpson to confirm. It does not gate gravity (the beam bears on the pack); the fallback is a cast-in HETA20Z pair.
  - [ ] SCONCE-CANDLE (Livex 4451-04) states no canopy: no published backplate (retail listings say 6" H x 4" W, 7" from centre, which `plan_box`'s mid-height centring would not handle). The Bantam's JB-0501 has no published volume: read it off the delivered box onto the `slim-fixture` row (`box_fill` UNKNOWN x4); its type's 6 W / 400 lm vs the spec sheet's 15.7 W / 393 lm. `plan/lighting_types.py` is over 500 lines.
  - [ ] **Stud bores are graded as if centred.** `resolve/mep_bores.stud_bore` takes the wood left as half of (depth - hole), so a pipe off the stud's centre passes IRC R602.6's 5/8" edge rule unread. The November review counted 57 Catlin crossings with less than 5/8" left at the pipe's real place in the wall. Pass the offset in, then move only the runs that fail.
  - [ ] TB-SG-W1/E1 closure boards 8" vs FT-B-S2/S3 at 10"; FB-B-CS drain-tile ring 1" into FT-B-S2/S3.
- **Max Light sill adaptor is PROVISIONAL** (2026-11-15): all twelve Max Light units carry a modelled 30 mm sill adaptor (Drutex's 54123 figure) that lifts the 1" stool about 6 mm over the 1 1/2" pan back dam; it costs the escape units 30 mm of estimated clear height (smallest 6.00 sf vs 5.7). Replace it with Słowińscy's sill section and back-dam detail (`notes/window_and_door_procurement.md` §2.6 item 11).
- Improve the wainscot of the mudrooms (the wainscot should be tall—typically 54" to 66" high (or roughly two-thirds of the wall height), mid-to-dark tone (e.g., muddy green, slate blue, warm mushroom, or charcoal), Satin or Semi-Gloss finish using a high-end urethane alkyd enamel (like Sherwin-Williams Emerald Urethane or Benjamin Moore Scuff-X) (Scuff-X is held for this item; the house paint systems are decision #113, houses/catlin/notes/paint_selection.md), 1x6 or 1x8 Cellular PVC board for the bottom baseboard, smooth 1/4" MDF panel backers (if walls are textured) with 1x3 Primed Poplar (for impact resistance) or Primed MDF (for lowest cost) for the vertical battens (or shiplap))
- Oksana wants an elm slab sofa table
- See if we can practically use the fleur de lis molds on the top of PT-BW-PE and PT-BW-PNE https://historystones.com/collections/business-industrial-construction-building-materials-supplies-marble-tile-stone/products/fluer-de-lys-tuscany-column-insert
- Workshop receptacles: RC1's 120/240 V circuit and RC2's 120 V quad are modeled, with their boxes, covers and raceway. Resolve the required tamper-resistant listings and the field wiring before installation; see [workshop receptacles](../houses/catlin/notes/workshop_receptacles.md).
- [ ] Exterior doors, after the 2026-11-17 sill-beam pass (`notes/exterior_door_sill_beam.md`):
  - **Supplier:** Wahoo publishes no AridDek plank-to-wall gap; FS-SG-BALCONY's rear edge stands 1 1/8" off the house cladding (2026-11-18).
  - **Billing:** the HLGM10 row in `prices.toml` is an estimate (no retail read); ENTRY's two 1/2" seat fillers bill as an 8' "0.5x11.875 LSL" stock line but are resawn from rim offcut (`JoistReinforcement` has no stock profile).
  - **Supplier holds:** one prehung submittal, ZAI5625FN + XXXXW on the 4 9/16" jamb for the three pairs and the ENTRY single (installed sections, ratings), and Endura's confirmation that the nose bears on the beam; the self-adhered membrane pan under the sill (the prehanger's acceptance); the Endura adjustable cap's travel and factory setting (raising the cap raises the crest one for one); PORCH's cover product, slip rating and seat drawing; Trex's acceptance of the FRP plate under D-B-SUNKEN's tread; installed sweep/hinge sections; assembled-unit label/warranty; the 06-002 submittal (CPD, NFRC/NAFS, astragal, PanoLock+); Proglaze ETA flashing-end application; D-B-SUNKEN's PVC sheet / drainage board / sealant compatibility. Complete preferred/Tru-Defense prices remain unavailable publicly.
- House K2 base flashing and wall-top closures now derive, bill and receive coverage checks; coordinate the garage Sill to Soffit panel break and installation order, which the fit check records UNKNOWN. See the trim note for the selected aluminium section, isolation and quantities.
- [ ] House eave/gutter, remaining after the geometry pass ([note](../houses/catlin/notes/roof_wall_eave_detail.md)); the eave sealant product and its roof/membrane compatibility are also open:
  - Supports: select the gutter bracket, draw a section through a support, seal or move the fixing above the crest (screw now 4.7" below it), rework the eave girt for edge distance.
  - Joints: eave and gutter splices, thermal movement, sealant/fastener schedule.
  - Real outlet fitting and the north tail.
  - Snow protection: gutter front is about 2" above the snow-slide line.
- Pg 288 of the book has a roof eave detail where the roof and drip flashing alone extend out about an inch (no metal or sheathing).
- Fixture connections (stations applied 2026-11-07, `houses/catlin/plan/fixture_types_wc.py`). Still open:
  - The floor-fed WC stops (FX-M-BATH2-WC, FX-S-BATH1-WC) are house setout, APPROXIMATE.
  - The washer's real valves are mid-run tees, which the endpoint grade cannot see.
- Electrical placement residue: `ED-S-NCLOSET-SW` has no clear bay on W-S-CLN-S (west lands in the door opening, east in W-S-BW3), so it stays over a king with the advisory unless the door or switch moves. HLG-100H AC splice boxes (RACO 232) are billed, not drawn. Bench-pair the DAWSC-1BW to the flood's D315S before the board goes up.
- Block load residual (verified against the hand notes 2026-11-08: 30,183 Btu/h heating, 16,522 sensible + 6,076 latent, no engine bug): the wall load uses the card R-43.6 against the R-39.8 to 37.9 oracle, and the ERV SRE is rated at 83 cfm against about 204 delivered. Together about +3 to 4% heating, no equipment change (`houses/catlin/notes/block_load_basis.md` §10).
- Fasteners still unauthored (decision #147 counts every authored schedule): Drutex install instructions -> author `WindowType.install_fastening` on the catlin types (19 types, 40 units listed as unmodelled procurement); a published fastening schedule for the metal fascia coil (`metal-dark-exterior` onto the SPF sub-fascia, Metal Sales trim-to-wood) and the Gibraltar 4PVS16 soffit in its F/J channel -> `Material.trim_fastening`.
- Backup battery, still open (`houses/catlin/notes/backup_power.md` §11-§12): EG4's UL 9540 certificate naming 12kPV + WallMount Indoor; how the 12kPV's load port behaves on its "No Battery" setting (ask EG4); its GEN port rating; declare future storage and V2H on the Xcel application; DSI's position on a UL 9540 3rd-ed. DC ESS battery; a freeze drain-down plan; a small LFP UPS for Home Assistant, the router and the leak valve. After the 2026-11-02 trim the always-on tier passes summer's 48 h and the bridge (0.28 kWh margin) and still fails December's cycle (§6).
- V2H spare raceway (routed 2026-11-07, `backup_power.md` §10): the ICF supplier/engineer details rebar round the three 6" CD-GAR sleeve boxouts in W-B-N2 and W-GF-S2. `CD-B-V2H-GAP`/`CD-B-V2H-SPARE` (2") are missing from the takeoff's conduit rows, and `[conduit]` has no PVC per-foot price (material reads $1.40/LF at 1 1/4", $2.15 at 2"; labour unknown). `CD-B-GAP-EV` now stops at ED-G-PANEL's bottom (16.9" abs); confirm the panel's knockouts.
- `takeoff/cost_facts.py` files an Appliance's `install_parts` (dishwasher hose, disposer trap kit) under electrical, not plumbing.
- **2026 NEC residue (decision #120): moved to `plans/TODO-nec-2026.md`** (owner questions for the Catlin electrical, engine gaps, and the list still to read in print).
- **Rapid-shutdown initiator** (`ED-M-RSD-INIT`, `backup_power.md` §8): confirm the IMO
  ESS-RSD01's UL 508i listing and file number, and its rating (IMO 48 VDC vs the Fronius
  42,0440,0338 listing's 96 VDC) before buying; confirm with EG4 what initiates shutdown on the
  12kPV and whether the RSD loop is normally closed (wiring guide) or open (QSG v1.3.2), then
  wire to the delivered board; route the Class 2 pair from the `CD-M-RSD-INIT` stub to
  `EQ-B-ESS-INV` (fished by the electrician; `haus route` found no lane); label the switch
  with the printed 690.12(D)(2) wording, on or within 3 ft of it. Printed 690.12(C)(1)(b) is
  read and graded (`code.NEC_690_12_initiation`, PASS: outdoors); (C)(1)(a) wants a kind the
  12kPV instructions name, and the 690.12(D) building label at `ED-M-METER` is also owed.
- `ED-B-PLAY-N-RC2`..`RC5` (theater, 2026-11-13) were placed to close the 210.52(A) gaps
  between the sconces and tapestries; confirm against the AV and seating layout.
- Reverse osmosis sink?
- Reduce the number of LED strip controllers, ideally one or two for the soffits, not six (Zigbee vs Matter: see the cove-controller item above).
- Robot training (light switches correspond, doors open)
- Camera in ESS Room and Plant Room (for keeping an eye on them while on vacation). Something cheap, effective, and works well with the rest of the camera system
- [ ] Canopy ColorGard: clamps graded (3,182 lbf drift wedge vs 4 x 863, d/c 0.922, `structural.snow_retention_capacity`, ideal sharing). Open: ColorGard 2.0 rail bending/end reactions and the Image II panel attachment drag (need S-5! rail allowables and Metal Sales clip/fastener values).
- [ ] Roof N Mini wind-clamp design: check applicable product revision/design basis, corner-zone uplift demand and panel/fastener load path using the published Image II 24 ga test data. Test-data lookup is complete; clamp count and omission at the ColorGard corner still need wind justification.
- Interior selections: Remaining checks include the Aquia IV height suffix, SP bowl projection, Delta stainless-stock availability, the neo-angle shower’s door opening, and whether the studio wet bar needs a stainless bowl. Bath 2’s selected surface colors still need physical-chip checks. [Interior selections (line 336)](/Users/colincatlin/Documents-NoCloud/TypeHaus/houses/catlin/notes/interior_selections.md:336)
- Titanium fittings: measure delivered parts against the tube; the fit is per `notes/titanium_handrail_backsplash.md` §2.
- `RL-A-FLIGHT-GUARD`'s newel (x=27'-1 1/2"): its fascia bracket screws into stringer-0 under the study ceiling; the skirt-to-newel fixing is undrawn.
- Attic suite simplified to unfinished space. Done 2026-11-11: the bedroom count (RM-A-STUDIO is `Occupancy.HOBBY`, a craft room, so R403.5 drops 15 cfm) and a finished-area report that already leaves out RM-A-EAST-UNFIN and RM-A-POCKET (4,021 sf finished vs 4,898 CFA). Still open, if wanted: take the suite itself out of the finished area (leaving just the small attic study), although likely still keeping an ERV terminal of some sort in the attic suite, and likely still basic rough in stubs for plumbing so we can realize this design later. We would still want to keep the current products used for it in the library, and a clear set of notes so we could swap these items into the design easily.
- Try to keep most interior doors as 1/2" factory undercut or privacy doors where decided
- Door residue: the steel and sauna slabs are modelled cut down 1/8" (the steel may need ordering to size).
- AD-SG-COURT connection: resolve the bottom-drop adapter/product; the named [NDS 1200](https://www.adspipe.com/nds/products/drainage/catch-basins-and-grates/square-catch-basins/1200-12-in-square-catch-basin-drain-with-2-openings) has lateral outlets. Geometry remains representative, within the authored nominal envelope.
- ED-M-FIRE-RC: measure the delivered RACO 862 handy-box cover. It must be no wider than the pocket's 2 3/8" strip (nominal 2 5/16"; Hubbell's table reads 2.425").
- `PR-B-SUMP-DISCH` runs unlagged outside along the foundation foam face from SP-B-N4-SUMP to the leader riser: freeze protection (lag, heat or drain-back) is undecided.

- If in st paul, and if the north side is the street, then the current garage is not set back far enough. Also if north is the "street" side, then the north street façade has about 6% openings against a 15% requirement.
- ERV intake lot line (2026-11-27): the intake moved to the mud-closet west wall (17.0 ft from the
  garage), but it stands 6.3 ft from the placeholder parcel's west line against IMC 401.4's 10 ft.
  `mep.erv_terminal_lot_lines:DU-ERV-OA` is suppressed; re-grade when the survey lands.
- Court storm reserve (owner, 2026-11-27): not pursued. The 7.4" St Paul 100-yr/24-hr depth only overruns the threshold reserve (273 vs 267 ft³) when a blocked balcony gutter also dumps into the court: two edge cases at once.
- The laundry pocket door omits the openings the selected LG WashTower requires. The schedule specifies a flush hollow-core slab. LG’s closet-installation detail for this ventless model calls for 48 in² of ventilation opening high and 24 in² low. (Note we probably don't need to detail this, the solid core is fine. The ERV system + undercut should maintain airflow)
- The north hall linen closet as possible laundry closet (plumbing routing might be awkward)

- Stair lighting to second story, research handrails with built in channels, or easy ways to put channels in wood hand rails. An alternative is skirt lighting with a standard 45-degree V-channel (e.g., Muzata U103) mounted under a trim lip so it throws light out onto the treads, not just straight down the skirt board.
- Consider using more 'generic' channels like https://www.beeslighting.com/products/diode-led-di-cpchb-scnc-48-48in-sconce-channel-bundle-with-frosted-cover or https://www.wired4signsusa.com/products/up-down-wall-accent-led-light-profile-model-kentucky or possibly a more off the shelf version like https://yedwo.com/products/modern-creative-strip-led-wall-lamp3-colors-yedwo-design?variant=49357065814253 (which hopefully is a generic, replaceable LED strip underneath) for sconces in the theater, and also possibly these vertical strips on the east living room wall (rather than ceiling there). The goal is to try and use relatively commodity/cheap channels that still look good.


# Project Management

**Built 2026-09-11** (decision #69, `docs/site-state-format.md`): visits, inspections,
readiness, milestones, handoff lists, and the `#/site/board` surface. `haus schedule` and
`haus inspections` are the phone-free version.

Still deferred, and each for its own reason:
* **Photos, and voice notes.** Deliberately cut from v1: the two needs this surface exists
  for are answered by derived checklists, and a photo is storage, sync and a privacy
  question before it is a feature. A visit's `note` carries text today.
* **Bids as a GC.** Bidders should see the material estimate for their own scope and not the
  costed total — that is an access-control model, not a page, and there is no auth here yet.
* **A calendar view.** Suggested dates are derived now (`schedule/timing.py`, from the
  house's `[calendar]`, durations, cures and lead times); nothing renders them as a calendar.
* **Show the backside of the house as the main bid image** (so the design reads cheaper).
* **Local-first sync** (drive, S3, or Cloudflare Workers) for anything the phone writes.

Firstly design a house (with permit checks, building science review, floorplan editing in the 2d UI, 3d review, cost reduction and BOM review).
Secondly gather bids, organize the timeline (inspection gates, etc), then track completed progress.
Thirdly use the house design as a reference (ie for agents understanding live data on home assistant in context), potentially with feedback loop of updating the design or later running a remodel
