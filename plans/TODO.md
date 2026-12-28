# TODO
Reminder: all items should design around clean export to Revit/Sketchup/IFC (follow industry standards where practical), and also be coded in accessible, "vibe code friendly" library configs.

Sourcing quotes, construction todo doesn't belong in this document, this is just softwared and house design todo. Quotes, supplier confirmations, dry-fits, site measurements and commissioning go in `houses/catlin/notes/construction_holds.md`.
The reverse too: `tasks.toml` is for bookings and site instructions. A piece the model does not draw, or a field the
engine lacks, is an item here even while `tasks.toml` tells the crew about it.

**Every open item is in this file or in one of these four:**
- [construction_holds.md](../houses/catlin/notes/construction_holds.md): Catlin's quotes, suppliers, officials, site work.
- [permit-print-questions.md](permit-print-questions.md): what the permit sheets of both houses need from outside.
- [TODO-nec-2026.md](TODO-nec-2026.md): the 2026 electrical code. **Due now:** Class C SPGFCI on `CKT-HP1-3` (the Standards Council met 2026-12-15/16).
- `docs/routing-limits.md`: the autorouter.

We generally want exact products specified (or standard/commodity sizes) so we can verify everything works together correctly.
Our general goals are decent longevity and quality at a reasonable price, avoiding premium items unless clearly a major improvement for our needs.
Note that many of the pinned decisions in the code base here aren't as fixed as they sometimes claim, the "fixed" decisions were usually fixed in a narrower context, and can be changed for sufficiently good reasons.

+X: project east, +Y: project north, +Z: up. Rotating the house off axis is supported: set
`Site.true_north` (decision #153, `resolve/compass.py`).

## Needs your decision

- **What the permit sheets show as open** (print redesign, #183). Each needs an owner choice or a source:
  - Attic access is 2'-2" clear.
  - BM1 and BM2 on S-101.3 record no bearings.
  - A-501's strip-in width prints as PROVISIONAL (waits on GCP).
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
  is not on HA's `reolink` list (RTSP works, ONVIF unlisted); the GL-C-208Ms' Wi-Fi/Matter
  VLAN is unplanned; bench-test one GL-C-208M on the hall's tunable-white strip before buying the rest. E4 coves
  stay ~102 lm/ft per white channel (no 12 mm RGB+CCT tape reaches 250; owner accepts).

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

- [ ] **Water-heater PRV, pending SPRWS pressure.** `PA-B-WH-XTANK` (Amtrol ST-12 class) is
  modelled. After SPRWS's static-pressure answer (construction holds), author a
  `PipeAccessoryKind.PRV` ahead of the meter set if static pressure is over 80 psi (UPC 608.2),
  and re-check the tank row (`notes/water_service.md` §4).

**Autorouter.** `docs/routing-limits.md` covers the rest (trunk `-END` riser in W-M-E1's bay,
branch overlaps, ERV trunk/flex/ERV-R-BATH refusals, wall-hung port stub, WC arm, search U-turns,
`--lift` on a first-leg tee). Open holds:

- [ ] The whole cold-water system laid at once (`--trunk`, `--tree PR-B-CW-TRUNK`) lays 28 branches but
  brings 15-16 check FAILs, against 3-5 on 2026-11-14. They came before the December routing work (13-17 without it);
  find the change. Until then lay supply branches one at a time.
- [ ] `--tree PR-M-S-SUITE-DRAIN` refuses the WC (6.3" short of head) and lays the tub 22 ft the long way.
- [ ] `--group BATH2` lays 3 routes and refuses 3; `--group SUITEBATH` lays 3 (3 illegal bores) and refuses 2. The authored three-vent design stands; 908.2 is an AHJ question.

Next steps for the routing tools (the first is approved, the rest are ranked):

- [ ] Starter water ports are nominal, so each drawn stub reads UNKNOWN until its product is read.
  The dishwasher's hot port is at the machine's centre, 19.3" from its stub (its hose connects
  it). `APPL-WASHER` states no drain port: draw its standpipe.
- [ ] No water side or ports: `FX-TUB-60` (no maker valve height), `FX-LAUNDRY-SINK-24` and
  `FX-LAV-COMPACT` (no drain port either); `APPL-WASHER-DRYER-STACKED` states hot and cold at
  one point.
- [ ] `--grow` refuses the starter's washer cold (hangs in the room) and tub hot (rail blocking
  in W-131).
- [ ] Repair by nudging: offer the smallest set of leg moves that clears every finding on one run, keeping
  its shape, where one move (`checks/mep/run_moves`) is not enough.
- [ ] Follow the fixture: moving one drags its drain, supply and vent ends (`edit/macros_followers.py`
  does part), also from the command line.
- [ ] Runs in the 2D plan view with their elevations, then a vertex to drag; and "finish this run" from the
  viewer, on a server that keeps the house loaded.
- [ ] A price for pipe hanging in unfinished rooms. A grown hose-bib line dips to 2 ft off the floor for
  want of it, and drains drawn under a floor (`PR-M-S-BATH1-DRAIN`, the starter's `PR-M-WASH-DRAIN`)
  cannot be re-routed until it exists: the search asks for a joist bore at any height.
- [ ] `--grow` tries a vent refused for rising above the roof no lower on its stack.
- [ ] Lanes beside a drawn run of the same trade, offered to `--run` and `--grow` as campaigns get them.
- [ ] Rectangular ducts in `--grow` (round only today), and a hot supply tree.
- [ ] A campaign branch still aims at the authored line of a main that was itself laid elsewhere.
- [ ] Catlin's two rebuilt baths (2026-12-26) cost the router: `tree:main` refuses 2 branches, not 1, and
  the proposed `tree:CW-TRUNK` lays 16 ft in an exterior wall (freeze risk), up from 1 ft. Drawn pipes are unaffected.
- [ ] Trap arms and cleanouts are not tried when a move is suggested; nor are openings, fixtures or equipment.
- [ ] `haus check --watch` resolves the whole house again on each save (7.9 s of 16 on Catlin).
- [ ] Negotiated congestion (runs share lanes at a rising price, then settle) only if order still causes
  refusals: in the basement duct campaign none did.
- [ ] Catlin's `APPL-M-DISP` states a drain port no run reaches (4.16" off).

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
- Maybe add a lighting view to the UI (lights generate cast lighting effect, background otherwise goes to full shadow/black)
- Left from the November 2026 geometry review (closed; its files are in git before 2026-12-24):
  - [ ] DWV: `PR-M-BATH2-WC-VENT` runs level under the FS-M-WEST joist 016/017 + FS-M-MECH 000 seam at -13 1/2" (MN 905.3, under the bowl's real rim too; `mep.vent_connection` ADVISORY). A 45-degree climb is 0.21" short (7.69" of flange footprint vs 7.475" of web-zone travel), so no WC position along W-M-HS1 helps. Option 2 (WC to W-M-W3 bay 13-14) FAILS UPC 402.5: re-measured 2026-11-15, the bowl front stands 23.06" off the tub deck's Corian apron against 24" (0.94" short; the engine does not grade it, the deck is walls). No WASHLET+-ready bowl found at <= 27.34" deep ([note](../houses/catlin/notes/bath2_vent_move_options.md) addendum). The vent stays ADVISORY pending an engineered chase.
  - [ ] Header residue (decision #116, `houses/catlin/notes/header_spans_r602_7.md` §5): the `5.25x7 LVL` row in `prices.toml` is an estimate ($13-24/LF material, off the house's own LVL $/bf); replace it with a retail number, ordered as a beam (R/L, probably special order; sold as a column it runs about twice that). The moved FO-A-STAIR trimmer lands on the plate just past WIN-S-STUDY3's north king, ungraded. D-B-GYM's north king stands 1.2" past W-B-CS3's end on W-B-CS2's line.
  - [ ] D-M-LAUN after the 2026-11-07 move (review of 8b1cf155d). (1) Dry-fit the washer trap and its elbow, and measure the hoses to the moved box, before the wall closes. (2) **Tub access.** Preserve at least 8" of opening beside the tower and about 10 3/4" in front (owner, 2026-12-26) (pinned in `test_mep_plumbing.py`). (3) **W-S-SN3's line**: carried by `P-S-SN3-SQUASH` and the LSL rim sister in FS-S-WEST (`structural.stacked_line_ladder` PASS); the rim must go on TrimJoist's layout. `P-S-SN3-SQUASH` still carries BM-S-BATH-E's point.
  - [ ] Pocket door head: the casing sits 2.04" over the leaf; get Eclisse's head-finish detail. Backing bands, settled: the owner kept BK-M-S1-HP2-BED and BK-M-S2-HP2-LIVING.
  - [ ] Fit residue after the 2026-11-06 fit pass: no readable DensShield price (`gwb-glass-mat` unpriced, ~99 SF billed since the review); Sterling drain 8 1/4" (kept by owner, 2026-11-08; `notes/framing_bore_limits.md` §12); FX-S-SUITE-WC tank 1.09" off (flange held); Uponor LF2821050 A 14.95" (submittal) vs 14.675" carried; seat beams: the LUS26-2Z now hangs on an 11/32" filler notched round the CBSTQ strap (end gap 0.1055" vs note m's 1/8"; `notes/canopy_west_band.md` 2026-11-06 (b)). Simpson publishes no filler installation, so ask Simpson to confirm. It does not gate gravity (the beam bears on the pack); the fallback is a cast-in HETA20Z pair.
  - [ ] SCONCE-CANDLE (Livex 4451-04) states no canopy: no published backplate (retail listings say 6" H x 4" W, 7" from centre, which `plan_box`'s mid-height centring would not handle). The Bantam's JB-0501 has no published volume: read it off the delivered box onto the `slim-fixture` row (`box_fill` UNKNOWN x4); its type's 6 W / 400 lm vs the spec sheet's 15.7 W / 393 lm. `plan/lighting_types.py` is over 500 lines.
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
  - Real outlet fitting and the north tail.
  - Hangers: the maker's load sheet with its test named (none is published), and the 6 in black guard's price.
  - Fall: the gutter is drawn level. Berger asks 1/16 in per ft, or a second leader. Width needed 3.80 in, 3.875 in there.
  - `CN-A-LEADER-*` are round #13 straps standing in for a 3x4 leader band.
- Pg 288 of the book has a roof eave detail where the roof and drip flashing alone extend out about an inch (no metal or sheathing).
- Fixture connections (stations applied 2026-11-07, `houses/catlin/plan/fixture_types_wc.py`). Still open:
  - The floor-fed WC stops (FX-M-BATH2-WC, FX-S-BATH1-WC) are house setout, APPROXIMATE.
  - The washer's real valves are mid-run tees, which the endpoint grade cannot see.
- Electrical placement residue: `ED-S-NCLOSET-SW` has no clear bay on W-S-CLN-S (west lands in the door opening, east in W-S-BW3), so it stays over a king with the advisory unless the door or switch moves. Bench-pair the DAWSC-1BW to the flood's D315S before the board goes up.
- Block load residual (verified against the hand notes 2026-11-08: 30,183 Btu/h heating, 16,522 sensible + 6,076 latent, no engine bug): the wall load uses the card R-43.6 against the R-39.8 to 37.9 oracle, and the ERV SRE is rated at 83 cfm against about 204 delivered. Together about +3 to 4% heating, no equipment change (`houses/catlin/notes/block_load_basis.md` §10).
- Fasteners still unauthored (decision #147 counts every authored schedule): Drutex install instructions -> author `WindowType.install_fastening` on the catlin types (19 types, 40 units listed as unmodelled procurement); a published fastening schedule for the metal fascia coil (`metal-dark-exterior` onto the SPF sub-fascia, Metal Sales trim-to-wood) and the Gibraltar 4PVS16 soffit in its F/J channel -> `Material.trim_fastening`.
- Backup battery, still open (`houses/catlin/notes/backup_power.md` §11-§12): EG4's UL 9540 certificate naming 12kPV + WallMount Indoor; how the 12kPV's load port behaves on its "No Battery" setting (ask EG4); its GEN port rating; declare future storage and V2H on the Xcel application; DSI's position on a UL 9540 3rd-ed. DC ESS battery; a freeze drain-down plan; a small LFP UPS for Home Assistant, the router and the leak valve. After the 2026-11-02 trim the always-on tier passes summer's 48 h and the bridge (0.28 kWh margin) and still fails December's cycle (§6).
- V2H spare raceway (routed 2026-11-07, `backup_power.md` §10): the ICF supplier/engineer details rebar round the three 6" CD-GAR sleeve boxouts in W-B-N2 and W-GF-S2. `[conduit]` has no PVC per-foot price (material reads $1.40/LF at 1 1/4", $2.15 at 2"; labour unknown). `CD-B-GAP-EV` now stops at ED-G-PANEL's bottom (16.9" abs); confirm the panel's knockouts.
- **2026 NEC residue (decision #120): moved to `plans/TODO-nec-2026.md`** (owner questions for the Catlin electrical, engine gaps, and the list still to read in print).
- **Rapid-shutdown initiator** (`ED-M-RSD-INIT`, `backup_power.md` §8): confirm the IMO
  ESS-RSD01's UL 508i listing and file number, and its rating (IMO 48 VDC vs the Fronius
  42,0440,0338 listing's 96 VDC) before buying; confirm with EG4 what initiates shutdown on the
  12kPV and whether the RSD loop is normally closed (wiring guide) or open (QSG v1.3.2), then
  wire to the delivered board; route the Class 2 pair from the `CD-M-RSD-INIT` stub to
  `EQ-B-ESS-INV` (fished by the electrician; `haus route` found no lane); label the switch
  with the printed 690.12(D)(2) wording, on or within 3 ft of it. Printed 690.12(C)(1)(b) is
  read and graded (`code.NEC_690_12_initiation`, PASS: outdoors); (C)(1)(a) wants a kind the
  12kPV instructions name.
- `ED-B-PLAY-N-RC2`..`RC5` (theater, 2026-11-13) were placed to close the 210.52(A) gaps
  between the sconces and tapestries; confirm against the AV and seating layout.
- Reverse osmosis sink?
- Reduce the number of LED strip controllers, ideally one or two for the soffits, not six.
- Robot training (light switches correspond, doors open)
- Camera in ESS Room and Plant Room (for keeping an eye on them while on vacation). Something cheap, effective, and works well with the rest of the camera system
- [ ] Canopy ColorGard: clamps graded (3,182 lbf drift wedge vs 4 x 863, d/c 0.922, `structural.snow_retention_capacity`, ideal sharing). Open: ColorGard 2.0 rail bending/end reactions and the Image II panel attachment drag (need S-5! rail allowables and Metal Sales clip/fastener values).
- [ ] Roof N Mini wind-clamp design: check applicable product revision/design basis, corner-zone uplift demand and panel/fastener load path using the published Image II 24 ga test data. Test-data lookup is complete; clamp count and omission at the ColorGard corner still need wind justification.
- Interior selections: Remaining checks include the Aquia IV height suffix, SP bowl projection, Delta stainless-stock availability, the neo-angle shower’s door opening, and whether the studio wet bar needs a stainless bowl. Bath 2’s selected surface colors still need physical-chip checks. [Interior selections](../houses/catlin/notes/interior_selections.md)
- Titanium fittings: measure delivered parts against the tube; the fit is per `notes/titanium_handrail_backsplash.md` §2.
- Attic suite simplified to unfinished space. Done 2026-11-11: the bedroom count (RM-A-STUDIO is `Occupancy.HOBBY`, a craft room, so R403.5 drops 15 cfm) and a finished-area report that already leaves out RM-A-EAST-UNFIN and RM-A-POCKET (4,021 sf finished vs 4,898 CFA). Still open, if wanted: take the suite itself out of the finished area (leaving just the small attic study), although likely still keeping an ERV terminal of some sort in the attic suite, and likely still basic rough in stubs for plumbing so we can realize this design later. We would still want to keep the current products used for it in the library, and a clear set of notes so we could swap these items into the design easily.
- Try to keep most interior doors as 1/2" factory undercut or privacy doors where decided
- Door residue: the steel and sauna slabs are modelled cut down 1/8" (the steel may need ordering to size).
- ED-M-FIRE-RC: measure the delivered RACO 862 handy-box cover. It must be no wider than the pocket's 2 3/8" strip (nominal 2 5/16"; Hubbell's table reads 2.425").

- If in st paul, and if the north side is the street, then the current garage is not set back far enough. Also if north is the "street" side, then the north street façade has about 6% openings against a 15% requirement.
- ERV intake lot line (2026-11-27): the intake moved to the mud-closet west wall (17.0 ft from the
  garage), but it stands 6.3 ft from the placeholder parcel's west line against IMC 401.4's 10 ft.
  `mep.erv_terminal_lot_lines:DU-ERV-OA` is suppressed; re-grade when the survey lands.
- Court storm reserve (owner, 2026-11-27): not pursued. The 7.4" St Paul 100-yr/24-hr depth only overruns the threshold reserve (273 vs 267 ft³) when a blocked balcony gutter also dumps into the court: two edge cases at once.
- The laundry pocket door omits the openings the selected LG WashTower requires. The schedule specifies a flush hollow-core slab. LG’s closet-installation detail for this ventless model calls for 48 in² of ventilation opening high and 24 in² low. (Note we probably don't need to detail this, the solid core is fine. The ERV system + undercut should maintain airflow)
- The north hall linen closet as possible laundry closet (plumbing routing might be awkward)

- Stair lighting to second story, research handrails with built in channels, or easy ways to put channels in wood hand rails. An alternative is skirt lighting with a standard 45-degree V-channel (e.g., Muzata U103) mounted under a trim lip so it throws light out onto the treads, not just straight down the skirt board.
- Consider using more 'generic' channels like https://www.beeslighting.com/products/diode-led-di-cpchb-scnc-48-48in-sconce-channel-bundle-with-frosted-cover or https://www.wired4signsusa.com/products/up-down-wall-accent-led-light-profile-model-kentucky or possibly a more off the shelf version like https://yedwo.com/products/modern-creative-strip-led-wall-lamp3-colors-yedwo-design?variant=49357065814253 (which hopefully is a generic, replaceable LED strip underneath) for sconces in the theater, and also possibly these vertical strips on the east living room wall (rather than ceiling there). The goal is to try and use relatively commodity/cheap channels that still look good.


## Catlin: found with no list (2026-12-25)

- **Lumber the framer is told about and the model does not draw** (`tasks.toml`, `task/framing/building/frame`). Draw each, then drop its line there:
  - the joist offcut from `BM-S-NOOK-N` back to the y=60" joist at x=265", with that joist's web packed out (`notes/study_void.md` §2);
  - the two solid blocks at the hoist, x=296", from the y=30" rafter to the ones at y=24" and y=48" (`notes/attic_hook.md` §3).
- **Fasteners only `tasks.toml` and the notes carry,** so nothing bills or grades them: the study guard blocks' SDWS22400DB, `BM-S-LAND-N`'s SDWS22800DB.
- **A circuit has no conductor size.** The fireplace's #12 on 20 A is a comment in `tasks.toml` and its description; a sheet and a check should read it.
- **TRADFRI LED driver:** find a UL listing that says Listed Class 2, or swap it; until then `electrical.limited_energy_source` stays UNKNOWN. The 96 W Lotus drivers' sheet states no isolated output (411.7(B)).
- The takeoff files the attic air handler under plumbing, not mechanical.
- About 220 sf of gypsum is billed through the joist band at storey lines (`notes/partition_top_deflection.md` §4).
- The theater ceiling's first reflection (y about 29'-4", bare gypsum) is untreated.
- For the sealing engineer: how `column_support` takes the bearing block. The other reading puts the dowels near 0.93, over the accepted 0.92 (`notes/engineering_review_2026-11-22.md`).
- Three November reviews hold ideas nobody has ruled on: ease of [construction](../houses/catlin/notes/review_ease_of_construction_2026-11.md), [cleaning](../houses/catlin/notes/review_ease_of_cleaning_2026-11.md) and [repair](../houses/catlin/notes/review_ease_of_repair_2026-11.md).

- **Girt screw edge and end distance:** 1,081 of 1,379 screws stand under ESR-1078 Table 6's 4D edge distance (a 2x stud's face gives 0.75", it asks 1.04"), 188 under 10D from an end. Get an engineer's acceptance, FastenMaster's written distances, or the 8-1/2" HeadLOK with acceptance. `notes/catlin_truss_engineering.md`, last section.
- **Girt screws in a rim board:** 180 (150 in 1-1/4" rim, 30 in 1-3/4" LSL) are outside ESR-1078 §3.3. Get an engineer's acceptance or FastenMaster's written withdrawal for the rim bought.
- **`RL-SG-BALCONY`, before framing** (`notes/balcony_fascia_mounts.md`, "Not closed"): a tie of at least 1,113 lb from each bracket's backing to the joists; the two rear end posts' 5" blocks are too short for the screws' end distance; the two front corners have no worked load path.
- **ERV balancing, owner:** KITCH, MUD, GYM, `REG-M-RET-STUDY` and RET3 must close past the valve's published range (`notes/erv_static_budget.md` §10.35). Accept and set with a flow hood, add orifice discs, or add panels and dampers.
- **ERV:** buy the short tees (Spiral T-1 / T-2); Southwark SP54 is too long. `DU-ERV-OA`'s hanger at x 83.7 crosses `DU-B-ERV-R-BATH`: hang it from a strut.
- **TRADFRI 30 W:** no certifier's listing found. IKEA's sheet AA-2056562-5 p.2 forbids concealing the driver or its cord; the two kitchen drivers sit inside `FURN-M-KIT-WE5`.
- `CD-B-GARAGE` stands 1 5/8" off its wall: strut or standoffs. `PR-S-BATH1-SH-CW-STUB`'s last legs are 1.45" and 1.02", tight for PEX elbows.
- Five beams have no published ply-fastening pattern: BM-BW-FE, BM-BW-GARAGE-SEAT, BM-BW-HOUSE-SEAT, BM-S-LAND-N, BM-S-VOID-E.
- The brick court variant prints no floor-fall note (`AN-SG-COVERS` exists only for the LP face).

- Simpson's 2023 THDSS ledger letter expired 12/31/2024: get L-A-THDSSLDGR25 and re-read the rows. The stair boards on concrete and the porch ledgers use it.
- The closed ridge's Z-closure screws and cover rivets are not billed.

## Starter
- Bath 3's WC and lav and the kitchen drain enter their collectors square; re-draw to a 45 wye. Drops of 3 to 5" into the collectors look too short for a quarter bend and a wye: check a maker's table.

- Vinyl siding: lineal depth against the 3 1/2" stick, the coil line and the chip colours (`houses/starter/notes/vinyl_siding.md`).
- ORRSJÖN tops and sink pages are unread, and the lavatory's 20" outlet has no source (`houses/starter/plan/mep_types.py`).
- The court stair's anchors into concrete are unconfirmed (`houses/starter/notes/starter_basis.md`).

## Engine and library

From the December 2026 review of how easy a new house is, plus what its last sweep found. S is an
hour or two, M half a day to a day, L more. A tag such as `[model-2-06]` is the finding's id in that
review's working files. The approved work is done; these are left.

### Wrong or missing answers

#### Loads and structure
- Header and ridge rows run past their span read FAIL even where the row is for a heavier load than the site's; rafter rows read UNKNOWN there. S
- A roof ledger's fasteners have no check, so a porch roof on a ledger leaves "Deck ledgers" open. A rafter's bearing length on a beam is not graded. M
- A cut-in dormer whose front wall stands mid-slope gets no lower header. `resolve/framing/roof_opening.py`. M
- A sloped 2x rafter on a single 2x ledger gets a hanger that the seat check then fails. S
- Thermal-break joint row: friction "mobilised" leaves out the graded snow, wind and retained-water cases. `engineering/retaining_system_cases.py`. S
- A free wall's stone bed sliding on the clay under it is not graded. `engineering/retaining_system*.py`. M, low
- Staged backfill with unequal heights: some allowed stages are never searched. `engineering/retaining_system_staged.py`. M, low
- A column touched by a free-standing wall is treated as shear-walled, so it reads INCOMPLETE. `engineering/pier_basis.py`, `roof_moment.py`. S
- A court column's cantilever row assumes propped soil. `engineering/column_support.py`. S, low
- A crawl wall on the same storey as the wall above makes no stack edge, so the uplift path has no link there. M, low
- Veneer tie rows are fixed at 24", so a windy site fails 16" stud walls that closer rows would pass. `veneer_ties.py`. M
- Lateral racking takes the plan's lowest ground for every braced structure. Conservative. S, low
- Several checks answer N/A on an empty house from absence alone (jamb pack, point load, header, floor beam, footing size, braced wall). M, low

- The uplift of a gable under a rake overhang is not compared with a demand: no overhang suction table. `checks/structural/_gable_joint.py`. S
- A bearing header under a gable-end truss, where a coplanar rafter roof lands on the same frame, is sized as a placeholder. `resolve/framing/truss_gable_load.py`. S
- A stair with a landing or second flight that names a floor beam leaves the beam UNKNOWN: only one straight flight hung on its face is walked. `resolve/beam_stairs.py`. S, low
- `structural.girt_screw_edge` passes with nothing measured: it says nothing where no wall yields a placed screw. It should be UNKNOWN there. S
- Joists and stairs: an end the blocking pass cannot reach stays loose, the landing cleat's nails are not graded, a stair board's anchors into concrete are not checked for uplift, and nothing says what fills the space behind a stair board. `resolve/joist_end_blocks.py`, `structural/stair_wall_fastening.py`. M
- A stair board the engine cannot grade is not named on the drawing's schedule. `emit/draw/schedules/stringer_rows.py`. S
- A plate 3/4" below a trimmer pack counts as seated (1" tolerance), so `W-B-WELL-HEAD` keeps two plates. `structural.point_load_on_plate`. S

- `code.R506_2_1_slab_fill` takes the whole plan of a footing bed near the slab as stone and does not look for fill under that bed (Catlin: slivers of 0.5 sf or less). S, low
- Joist-end blocks do not cut round a post that passes through the deck. `resolve/joist_end_blocks.py`. S, low

- `W-M-S2`'s top girt course and `W-S-S2`'s door sill course are drawn in one place: stop the course at the sill beam. S
- `library/hardware/fasteners.py` cites the January 2026 ESR-1078 table numbers; re-read against December 2026. S

#### Envelope, energy and rooms
- A room that follows a roof from a storey below it gets no ceiling lining, and its flat is measured from two different floors. `resolve/ceiling_over.py`, `attic_regions.py`. M
- The vapor-retarder check gives no credit for the foam in ZIP-R sheathing. S
- A one-storey house on a crawl space has its footings graded against the basement row. Conservative. S, low
- R807.1: a storey with one lined ceiling is graded on that one, whatever the other rooms say. S, low
- Outside corners are drawn only for known trim kits. `resolve/cladding_trim/edges.py`. M
- There is no library crawl-floor assembly, and a block foundation gets no derived corner hold-down. M, low

#### Mechanical, electrical, take-off
- Alarm, leak and freeze devices have no kind, so placing one from the catalog makes a receptacle. `model/enums.py`. M
- The library has no generic heat-pump water heater, ERV, heat-pump dryer or range hood; a new house copies them from the starter. Two heat-pump registers are missing from the list of all registers. S

- A drain branch's real entry angle into its collector is not graded (a 45 wye is assumed), nor two turns closer than their fittings' laying length. M
- Shield plates at holes near a stud's edge are named in the finding, not billed. S
- ERV static: a main that turns at a tee is charged as an elbow plus straight-through, not as the branch (Catlin's HP-FEED about 0.03 in light); a hood type with no loss curve is charged zero with no gap (the starter's two). S
- A junction box that lands a hardwired appliance is not counted as an unstated load. `takeoff/unstated_loads.py`. S
- Treated beams' ply nails, multi-ply headers and joist-reinforcement screws are billed nowhere. The air handler placeable files under plumbing. `takeoff/cost_facts.py`. S
- The court's footing-top strike and the filler strips under its joint covers are notes, not drawn or billed. S

#### Found by the last sweep
- The veneer beam and its joint still use Vc = 2√f'c without stirrups. Neither house has one. `engineering/veneer_beam_joint.py`, `retaining_court/veneer_beam.py`, `resolve/exterior_door_support.py`. S
- The court corner's in-plane shear is a hand sum; ACI 318-19 11.5.4 has not been read. S
- A retaining wall's own sheet puts no snow on the heel, though the court calculation does. By hand 1.4D still governs. S, low
- An I-joist roof's rake overhang gets no ladder and nothing says so. `resolve/framing/roof_rakes.py`. S
- A rafter roof with no framed gable overlaps its last two rafters when its length is under one flange over a multiple of the spacing (30'-2" at 24"). `resolve/framing/roof_lines.py`. S
- Nothing grades a wall's point load where it crosses a floor (squash blocks). Catlin's one case, 6,486 lb under W-M-C3, is worked by hand in `houses/catlin/notes/center_beams.md` §6. M
- FO-A-HALL's trimmers overlap the south ends of BM-S-BATH-E and BM-S-HALL (y 268 to 270.4). S
- A screw anchor whose ledger is a stair's head board (CN-SG-STLDG-1 to -3) is drawn pointing away from the wall. `resolve/connector_geometry/placement.py`. S
- `integrity.sheet_note_legibility` does not read plan annotations. S
- The angles that hold a gable against wind out of plane (LS30) are placed, not graded. S
- A sound batt in a deck's `ceiling_below` is ordered as 4x8 sheets. `takeoff/sheet_goods.py`. S
- The foam-plastic check reads a roof assembly as authored, not with its emptied rafter bays. S, low
- A double header in a truss is sized for 2x4 whatever the band. `resolve/framing/truss_frame.py`. S
- Brick veneer: linesets and the roof outline count the wythe as inside; a framed window behind uncut brick raises nothing. `resolve/linesets.py`, `emit/draw/detail_components/geometry.py`. M
- A floor-opening trimmer that hangs in a beam bills no hanger (Catlin's BM-S-BATH-E, BM-S-HALL, BM-M-HALL). S
- No check reads a stair head on a wall top against what stands on that top. M
- No check grades a handrail support against the stud or block behind it. M
- Stair landings: a partition rim that butts a wall joist end-on (W-B-N2, W-M-N2) has no hanger, and `Stair.carriage='box'` tiers have none either. M
- A stair stud or plate is still excused from the clash check, because stairs are laid out to the wall's axis, not its finished face. `checks/structural/interference.py`. M
- A cast sleeve is a solid, not a hole in the pour. `resolve/mep_sleeves.py`. M
- A wall can end in a stud 1 1/4" tall (Catlin's W-A-STU-N) and nothing says so. `resolve/framing/solver.py`. S
- A turn written beside a wall attachment is ignored in silence (`FURN-S-SUITEBATH-MIRROR`). `resolve/placeables.py`. S
- Base trim follows the bevel where two walls mitre and draws 2" to 5" scraps. `resolve/interior_trim_base.py`. S, low
- Garage and truss roofs have no reference clip setback; a shed rafter's high end has no seat cut; nails of two hangers that meet in one beam are not graded. S, low
- An opening detail hatches everything but wood and glass as dark metal, foam and coatings included. `detail_components/opening_unit.py`. S
- `Material.module_width` is not served, so the editor keeps panel pitches as constants. `ui/src/three/materials.ts`. S
- Sauna membrane, shower backer, tile and recess sizes are drawn constants with no model field. M, low

### Messages and drawings a person reads badly

- An unmet recommendation reads UNKNOWN, "not answered": `checks/advisory/interior_trim.py`, `closet_door_access.py`, and swing conflicts from `resolve/placeables.py`. Others read PASS (vent grade margin, heat-pump turndown, tread span). S
- `mep.fixture_port_connection` prints raw metres. S
- A record names a function by a module it left. `engineering/column_head_joint.py`. S
- Winder messages say "oak" and "plywood" whatever was built. `checks/structural/stair_winders.py`. S, low
- A roofless garden in a sitework building is not on the site plan. `emit/draw/siteplan.py`. S
- An equipment pad whose unit is on another storey is labelled "PAD". `emit/draw/floor_sheet/names.py`. S, low
- Window casing has a fixed dark colour. `resolve/geometry_openings.py`. S
- Opened from a folder in the browser, tapestries are flat and `/asset/` pictures are missing. `model/canvas.py`. M, low
- Moving an item off its wall drops the turn the wall gave it. `edit/macros_placeables.py`. S
- The retaining-court study prints Catlin's wall and decision names. `engineering/retaining_court/`. M
- `library/decking.py` names a colour that Catlin's notes say the library leaves open. S

### Larger work, put off on purpose

#### New framing
The engine refuses these with a message that says what to draw instead.
- Shed dormers; roofs over an L-shaped plan; floors that are not rectangles.

#### Code in the wrong place or copied
None changes output.
- `FurnitureType` is the base of every placeable type, so an appliance accepts a curtain track. L `[model-2-09]`
- The model imports the resolver (bench, canvas, site, plenum). M
- Schedule and take-off import drawing modules; take-off and pricing import each other; the server imports the CLI's scaffold. M
- Roof truss, dormer and uplift facts are worked out in a drawing schedule. `emit/draw/schedules/truss_criteria.py`. M
- About 4,300 lines of route code are still in `cli/`. L
- Tube, sweep, loft and hull code is rewritten per product symbol. L `[model-1-10]`
- Path length and segment clamp are still copied at about 40 places. M
- The shower base module holds Catlin's set-out. `library/symbols/swanstone_flex_config.py`. S

#### Files far over 500 lines
Split one when other work opens it, not as a campaign.
- **Resolve:** `model.py` 2,008; `framing/solver.py` 1,202 (take its shared geometry out first); `topology.py` 1,011; `pipeline.py` 890; `envelope.py` 877; `framing/truss_girts.py` 778.
- **Model:** `types.py` 1,312; `structure.py` 1,202; `enums.py` 712.
- **Checks and engineering:** `structural/deck.py` 1,307; `pier_basis.py` 1,253; `energy_load.py` 809, one function of about 400.
- **Pricing:** `prices.py` 967; `price_file.py` 960.
- **Editor:** `ui/src/model/types.ts` 2,305 is a hand copy of `model.json`, better generated; `Panel3D.tsx` 993; `materials.ts` 893.
- **Catlin:** `params/sunken_garden.py` 3,316. Its order of evaluation is fixed, so move text only.

#### Waiting until something needs them
- A second real state: none yet. A house can extend `model-2018` and state its own values; a state's own rules still need a Python profile. L `[x-jurisdiction-03]`
- Three hand derivations in Catlin's plan: door sill backers (M `[catlin-2-07]`), clamp columns, crown elevations and the PV layout (L `[catlin-2-05]`), wall-top blocking (L `[catlin-2-06]`). Derive each, with an override, when that file is next open.
- The entry screen's 6x6 and nail checks sit outside the check registry. L `[catlin-4-08]`
- A canopy joint passes only with one strap and one nail pattern (LSTA24). `engineering/joint_attachment.py`. M `[engineering-2-10]`
- Truss buck and pack sizes as fields (M `[resolve-4-10]`), IKEA family words out of the order list (S `[takeoff-2-14]`), a flow rate to grade the 1.75 gpm shower standard (M `[catlin-4-10]`).
- Tile, brick and panel looks are recipes in TypeScript; an optional surface spec on `Material` would end that. L `[ui-3-05]`

### Code text nobody has read

The engine leaves these open or cites the section alone.
- **Frost depth by county**, Minn. R. 1303.1600. The profile holds 42" for the whole state; the review understands the north needs 60". A house can state its own. S `[x-jurisdiction-02]`
- Minn. R. 1303.2401 on sand with matting or an engineered radon layer. S
- IRC Table R802.4.1's columns other than 50 psf ground snow. A sawn rafter past 50 psf is UNKNOWN. S
- ASCE 7-16 7.3's least snow on a low roof, and 7.6.1's slope limits. S
- What the code asks of footings on expansive soil. S
- ASHRAE 90.1 heated-slab factors, and rows for R-5 and R-15 edges. S
- IRC R602.10 for detached houses in seismic category C; the starter's note paraphrases it. S
- Model UPC Table 702.1 with note 2, 707.4 exception 3 and 906.1; Table 703.2 was read second-hand. S
- Published values in general were read for logic, not checked against their sources. L
- Bar lap lengths, IRC Table R608.5.4(1): the starter's foundation sheet leaves the lap open. S

### Tests and tools

- Stair and run rules are still tested by editing Catlin: stringer cuts, treads, skirts, landings, risers; runs in finished rooms, through openings and across members. L
- Heat-load and turndown tests pin Catlin's figures and need a hand-worked note. L `[tests-2-03]`
- Two `--autorouter` tests failed before this work: `test_catlin_cold_trunk_lays_inside_the_gate_with_no_refusal`, `test_manifold_proposes_one_route_per_outlet`. M
- `test_failed_async_writeback_fires_the_callback` failed once: two loads in one process. S
- No test fails when these break: the condensate rule's "something stands below" branch; one of the two tests for masonry without a cavity; the girt jamb-end restore. S

### Making a new house easier

Six houses were drawn from the empty template by someone who knew only the docs: a ranch on a slab, a house in another state and a two-storey house, each twice. The faults they hit are fixed or listed above.

**None has reached a clean permit set.** In the second round the shell, roof, rooms, electrical, bracing and take-off worked, and most quantities agreed with hand sums. What stopped each was plumbing and ducts: every position is typed by hand, and one move brings the next clash. That is the next thing to make easier for a new house. L

### Never examined

- Most of Catlin's engineering notes, its placement files, `prices.toml` and `tasks.toml` were searched, not read.
- One-product symbols, UI styles, UI tests and most engine tests were sampled.
- Not exercised: two people editing through the server at once, masonry foundations, track lighting, and the editor on a trial house.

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
