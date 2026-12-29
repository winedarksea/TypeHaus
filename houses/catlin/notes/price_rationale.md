# Why the prices are what they are

The numbers, dates and sources are in the price sheets ([this house's](../prices/),
[shared](../../../prices/)); the format is [prices-toml-format.md](../../../docs/prices-toml-format.md).
This note keeps only reasoning that a row's short note cannot carry: what a rate includes,
what bills elsewhere, and what was once counted twice. Row keys follow each point.


## `[envelope_layers]`

- The 4-inch rate assumes one pass. A product that lays less than 4 inches per pass breaks that premise, so the named product must be quoted by name. A substitute also reopens the WRB approval question. (`closed-cell-spray-foam:4.0`)
- The garage and roof foam ride the house's foam mobilization. Sprayed on their own visits, each needs a set-up added. The roof foam is also the air barrier, vapor retarder and condensation control in one layer. (`closed-cell-spray-foam:2.0`, `closed-cell-spray-foam:5.0`)
- A standard R-19 batt squeezed into a 2x6 bay reaches only about R-18, so the 5-1/2 inch row is priced as a high-density R-21 product, not as an upgrade. (`fiberglass:5.5`)
- envelope_layers qualifies on thickness, so any other 2-inch EPS added later would inherit the cavity labour rate. None exists today. (`eps:2.0`, `eps`)
- XPS is keyed by thickness because one blended rate would make a thickness change cost nothing. The three rows derive from the blended per-inch figure. Compressive grade is not priced: 40 psi board runs roughly 20 to 35 percent over 25 psi. The slab-edge board bills nowhere, and no row was added for it. (`xps:1.0`, `xps:2.0`, `xps:3.0` and 1 more)
- The mastic that holds the foundation wall courses is in this row's labour. There is no hardware row for it, since the model has no masonry-anchor concept. (`xps:2.0`)
- Minn. R. 1309.0406 requires below-grade waterproofing, so no dampproofing alternative is priced. The labour band stays wide until metro new-construction quotes arrive. (`waterproofing`)
- A troweled coating bills no waste and the mesh takes 10 percent, so the coating's low was back-solved to land the ordered cost. Coating tags get no [waste] row; the section has no per-row override. (`foundation-coating-acrylic-tinted`, `silicate-wash-white`, `silicate-wash-white-brick` and 1 more)
- Silicate wash is three rows because the substrates differ: block needs a whole-face filler coat and gets worse coverage. Etch and formwork-oil removal are mandatory and unpriced, so they are an open bid line. A block with integral water repellent cannot take a silicate wash. The rate would move to a silica-sol product at a higher material rate, so confirm the units before ordering. (`silicate-wash-white`, `silicate-wash-white-block`)
- The rate assumes 0.040 to 0.050 inch sheet, not trim coil, since standard trim coil dimples under a shovel. Do not read it off the painted steel panel rows; aluminum costs more per square foot. (`aluminum-flat-pvdf`)
- Named as Extrutech P1600, with Trusscore accepted as equal; the material band is struck from those two reads. Trims and stainless screws stay in the labour band. (`pvc-panel`)
- The abuse-resistant and Type C board rates are not quotes: AR is converted from Canadian retail, and Type C is plain board plus an owner premium. If AR is not stocked, half-inch standard board takes its rate. (`gwb-ar`, `gwb-c`)
- icf-eps must stay zero: the garage ICF rate already carries the blocks, so a row here would double-bill. The deck forms bill forms only, with their concrete in the concrete section. (`icf-eps`, `eps-deck-form`)
- The garage walls take plain CDX, not the shear-rated Structural I. Billing a garage box at Structural I's rate would overstate every square foot of it. (`cdx-plywood`)
- Each row prices only its own area, so no surface bills twice. The waterfall faces and splash bill under this tag; the vanity top and stool bill in countertops. (`solid-surface-fabricated`)
- 26-gauge PVDF is probably not orderable from the maker, so the east and west walls moved to 24 gauge. The 26-gauge row is the revert, and its research is kept whole. (`pbr-panel-26`, `pbr-panel-24`)
- Fixings are counted screw parts and trim bills by the stick, so neither belongs in a $/SF rate. Folding them back in would bill them twice. (`standing-seam-linen-white`, `pbr-panel-24`, `board-batten-24` and 1 more)
- The product is named because it is the only board and batten maker that permits open framing and publishes a load figure. A substitute forces a second girt course or sheathing, which costs more than the panel. The screw count is one per panel per girt, two square feet each, the same tributary the structural check uses. Two screws per girt would double the count and halve each screw's demand. (`board-batten-24`)
- Seam profile sets labour, not material. A mechanically seamed roof costs more through seamer rental and a second pass, and its material is no higher, so no material premium is budgeted. (`standing-seam`, `standing-seam-snaplock`)
- The canopy and garage roof rows are separate tags with equal rates, kept in step by hand. A change to one needs the same change to the other. (`standing-seam-image-ii-garage`, `standing-seam-image-ii-garage-vented`)
- The entry screen's skirt rate is derived by name from this row, so changing this rate moves the skirt too. (`corrugated-panel-24`)
- The full-deck membrane replaces the code-minimum ice-barrier band, which is retired for the house, garage and canopy. Keeping both would bill the eaves twice. (`roof-adhered-butyl-ht`)
- All five putting-green layers must have a priced row. A material with no row drops silently from the bill and the total falls. (`rootzone-sand`, `usga-choker-sand`, `usga-bridging-gravel` and 2 more)

## `[framing]`

- A truss is one member per span, so its rate is per foot of span and a per-truss quote divides by span. Keep shop-plated truss lumber out of the anonymous 2x4 row, or it bills as stick framing at the stick rate. (`24 roof truss`, `24 gable roof truss`, `36 roof truss` and 1 more)
- A gable-end truss is not a spanning member, so it buys its own row at a premium over the field truss on the same per-foot basis. Change one of the two and check the other still agrees. (`24 roof truss`, `24 gable roof truss`)
- Rafter web stiffeners are 23/32 plywood, not 2x4: a 1-1/2 inch stick does not fit the joist's web cavity. They bill as sheet goods by the pair, so the stiffener row stays commented out to avoid pricing them twice. (`11.875 TJI 230`)
- The girt is treated because it is a horizontal ledge in free air that wets and dries for the wall's life; the vent alone does not protect it. Its labour is lower than the outrigger it replaced, since it lands flat on blocks already tacked. (`2x4:kdat`, `3-2x4:kdat`)
- Blocks are charged at the full treated rate on purpose, as the conservative case. Material is cut for the offcut share the girt order's stick rounding already supplies, so wood is not charged twice. (`3-2x4:kdat`)
- Wall bands are plywood rips priced off the sheet rate, not lumber. Their labour sits above the flat deck-sheet lay rate because each band is cut to fit between framing and scribed past pipe and wire. (`0.75x48.0`, `0.75x24.0`)
- Without this row the house gets cheaper by upgrading, and that saving is an artifact of the missing price. Confirm the key is not in the unpriced list after any change. Do not rename the key: a renamed key drops the row into unpriced. (`25 ga. resilient channel`)
- Gutter and drip-edge profiles are blank on purpose: the installed gutter in drainage and the drip-edge legs in edge trim bill them, and pricing the coil here too would double-count. (`0.5x5 panel`, `4x0.5 panel`, `0.02x0.02 panel`)
- The main-storey exterior stud line bills as LSL through layer materials, while plates and headers stay on the SPF key. The two must not overlap, or the same stud is priced twice. (`2x6`, `2x6:lsl`)
- Oak treads bill by the piece in stair treads, so deck 11x1.5 now carries only the treated flights and reads high for them. Carpet is billed in allowances, so the substrate rows here exclude it. (`deck 11x1.5`, `deck 11x1`, `deck 44.75x1` and 1 more)
- The hung ridge depth is a hanger dimension, not a bending one: a 14 inch beam misses the plane by a fraction of an inch. It is kept at zero for a swap back to hangers. (`2-1.75x14 LVL`, `2-1.75x16 LVL`)

## `[sheet_goods]`

- Wall and roof sheathing is priced by the SF in envelope_layers; matching sheet rows flagged also_in_envelope_layers are skipped, so only ceiling and rip sheets bill here. (`sheet_goods`)
- Board-bought decking is priced as a 32 SF sheet equivalent; it is a unit conversion, not an orderable product. Cut-in labour for trim the model does not draw is folded into the composite row. (`trex-enhance-basics`, `aluminum-deck`)
- Watertightness over the porch decided it: DuxxBak, NextDeck and under-deck drainage were rejected, and a cheaper Duradek-type membrane has a 15-20 year life. No maker publishes a full price; Versadeck (Twin Cities) or Last-Deck could quote. (`aluminum-deck`)
- Scoped material:scope keys exist where a rip is not a sheet screwed to a wall; deleting them returns to the flat rate and drops the piecework labour. Sheathing rips deliberately stay on the flat rate. (`struct-1-plywood:buck rip`, `struct-1-plywood:bearing stiffener rip`)

## `[timber]`

- Authored beams and columns bill only here, not in [framing]. Lumber $/cy rates are built from a lineal-foot figure off the framing rows divided by modelled volume; check the LF conversion, not the yard. (`beam:BEAM_LVL`, `beam:BEAM_KDAT`, `column:POST_KDAT`)
- Treated Parallam PSL is not sold in an 11-1/4 in depth (9-1/4, 11-7/8, 14, 16 only, no resawing), so treated beams are KDAT built-ups rather than treated LVL. (`beam:BEAM_KDAT`)
- Ask for glulam by combination and treatment, not by '4x12 glulam': untreated is about a third cheaper and the two get quoted against each other. Anthony treated SYP stops at 5-1/4 in wide, hence DF for 5-1/2. (`beam:BEAM_GLULAM_TREATED`, `beam:BEAM_GLULAM_TREATED_DF`)

## `[hardware]`

- Factory hinges, PanoLock+ and the astragal are inside the door hardware allowances. Their own rows stay at zero so they are not billed twice. (`PROD-THERMATRU-HINGE`, `PROD-ENDURA-PANOLOCK-PLUS`, `PROD-ENDURA-FLA`)
- A derived part cannot say buy stainless, so the derived row carries the galvanized price. A joint that needs stainless is authored with its own part number and row. Exposure picks the coating: stainless where wet or salted, galvanized where the post stands dry. (`ABU66`, `ABU66SS`, `ABU44` and 2 more)
- Simpson rates a stainless connector at its carbon twin's values only with the matching ring-shank nail. So the nail is a separate line, SSA8D, not any stainless nail. (`H2.5ASS`, `SSA8D`)
- The beam tie at a cast column seat is a cast-in HETA20Z pair, not an HGAM10. The HGAM's Titen screws would be exposed outdoors, and it is coated only for dry service against treated wood. (`HETA20Z`)
- A cast-in post base's uplift is measured through the concrete, so it takes no separate anchor bolt. A bolt is billed only where a base both bears on concrete and is anchored into it; bearing-only bases on a thin slab take none. (`CBSTQ66Z-SDS2`, `AB-058-10-SS`, `AB-050-10-BP`)
- The centre-pillar base tie is stock strap and angles, not a CCQ cap: the cap did not fit either pillar and carried far more uplift capacity than the demand. The strap pack is the design, and its retired rows stay priced for the deck-borne revert. (`MSTA12Z`, `L50Z`, `CCQ46SDS2.5`)
- Hardware is material only, because setting it sits in the framing labour rate. Concrete-anchored parts carry their own labour, since drilling cured concrete is not framing work. (`HUC212-3`, `THD50600H6SS`, `HUC` and 1 more)
- Beam ends on a six-by-six post take a face-mount HU, not the concealed-flange HUC, because the post has no room to conceal the flange. The HUC is the published concrete-screw family, sized by a band when the derived part cannot say which model; HUCQ was dropped because no published concrete load covers it. (`HU212-3`, `HUC212-3`, `HU28-2Z` and 1 more)
- Gable walls take ties because no rafter bears on them, and the wind load on them is the largest on the house. The garage gable takes one LTP4 per truss instead of LS30 angles, since its gable truss carries the lateral load in its own design. (`LS30`, `H2.5A`, `LTP4`)
- Connectors in contact with preservative-treated wood take at least a heavier galvanizing under IRC R317.3.1. Standard galvanizing is never billed there, even where it would cost less. (`LUS28Z`, `MASAZ`, `H2.5AZ` and 3 more)
- Wind clamps must match the panel profile. The S-5-S will not close on a nail strip, the S-5-N will not close on a snap-lock leg, and the WindClamp fits only commercial profiles, so the clamp is priced for the residential seam. (`S-5-N Mini`, `S-5-S`, `S-5-N`)
- Snow-retention prices are online lows with contingency highs, not quotes. Final drift sizing is still open, so these numbers will move once the snow run is sized. (`ColorGard 2.0 Unpunched`, `VersaClip 2.0`, `SnoClip 2.0 II` and 2 more)
- The washer, not the screw, is the cladding's life limiter. The plan is a painted stainless head, an annual look at the washers and a washer campaign around year 30 to 40. No dollars are carried for that campaign, since dollars are opt-in. (`T09150HWAM`)
- The truss-wall girt screw is a TimberLOK. An eight-inch SDWS leaves only five inches of plain shank and jacks the girt off the block, while the TimberLOK's two-inch thread lets six inches of plain shank span the six-inch stack. Stainless was rejected for thermal, cost and driving reasons. (`TLOK08`)
- Nonbearing partitions have one top plate, so their screw is the five-inch SDPW14500. It saves a plate of lumber and about a third of the screw price. (`SDPW14500`)
- The six-inch SDPW19600 remains only where a gapped wall keeps two plates: the landing-ledger wall and the stub under the stair trimmers. (`SDPW19600`)
- The garage ICF protection band is priced off a girt-screw proxy: its quantity and length are usable, but the SKU is not. An ICF has no stud to screw into, so a stainless masonry anchor is what would actually be bought in the salt zone. (`SDWS22500DB`)
- Balcony knee braces take the rated KBS1Z connector. The decorative APVKB45-6 has no published allowable load, and the braces are the whole lateral system of the freestanding deck, so the cheaper part was the wrong one. (`KBS1Z`, `APVKB45-6`)
- A lapped brace foot needs the eight-inch bolt. The six-inch bolt would not come out the far side of the seven inches of wood it passes through. (`BOLT-12X8-HDG`, `APVB12-6`)

## `[steel_members]`

- Keyed by AISC section since a volume rate cannot tell thicknesses apart. The brick rate no longer includes the lintel, so this row is not a double count. (`L3.5x3.5x0.25`)
- Priced each as one fabricated piece because welds, galvanizing minimum and coating setup dominate at this quantity. (`HSS4x4x0.25`)

## `[concrete]`

- Column rates are re-struck per foot of column, not per yard: form and labour follow the circumference and the number of operations, and ready-mix is a small share of cost at this scale. If re-quoted, ask for the forming line separately. (`column:SUNKEN_GARDEN_COLUMN_12`, `column:PIER_CONCRETE_14`, `column:PIER_CONCRETE_12`)
- The galvanized cages are out of these $/cy rates and bill by weight in [reinforcement]. Quote the 8-inch cage by name as one fabricated unit shared by the court and the north entry, lengths per pour. (`column:SUNKEN_GARDEN_COLUMN_12`, `column:PIER_CONCRETE_14`, `column:PIER_CONCRETE_12`)
- The moment piers' pad dowels bill with the cages under the column row, so the pad carries no steel. Pricing them under the pad too would double-count the bar. (`pad:PIER_BASE_12`, `column:PIER_CONCRETE_12`)
- Bare beam and column keys were removed: the takeoff keys by category:assembly, so a bare key matches nothing and the wood goes to [timber]. An unpriced key drops silently from the BOM, so keep only pours here, each keyed explicitly. (`beam`, `column`)
- Sized pads are priced per cubic yard, not as the lump: one form is built once and struck at a known depth. Labour is wider than a strip's because isolated forms carry setup that a continuous footing spreads along its length. (`pad:PIER_BASE_12`)
- Short-load pads cost more per yard and the extra cost sits in labour. A per-cy rate would price an added separate pour's form at nothing, so the labour band carries each extra pour as a form and trowel visit. (`slab:HP_PAD_ON_GRADE`)
- The retarder and base course bill in [envelope_layers], so the slab rate excludes them; keeping them here too would double-book them. Fibre is an admixture priced by the yard, so it stays in this rate, where the mesh it replaced was. (`slab`)
- unit = SF is load-bearing: a cubic-yard unit would bill the gross prism, including the foam, as concrete. The SF unit reads plan area instead, so the rate is a per-square-foot price. (`slab:DECK_EPS_INT`)
- Pumping is the house-wide concrete-pumping lump sum in [allowances] and the forms are an envelope layer; neither belongs in this rate. A pump line here would double-book the pump. (`slab:DECK_EPS_INT`)
- Billed per cubic foot, not per board: a per-cf rate measures each board's real size, where a per-board ea rate averaged two sizes and would not follow a re-levelled court. (`thermal_break`)
- Marker solids are listed commented out: each bills in its own section or in none, so they take no rate here. (`pipe_sump_discharge`, `insulation_wrap`)

## `[wall_structure]`

- The fireplace wythe carries only marginal labour because the mobilisation is bought once on the court veneer, under the one-call-out assumption. If the two become separate trips, the fireplace row is light by the mobilisation: sequence them together or re-rate it. (`FIREPLACE_BRICK_WYTHE:brown-brick`, `BASEMENT_BRICK_VENEER:brown-brick`)
- Masonry rates are per square foot of face laid, so a smaller net area does not move the rate. Re-rating down for the opening deductions would count the deduction twice; the low rate was set to clear a mason's minimum call-out. (`FIREPLACE_BRICK_WYTHE:brown-brick`, `BASEMENT_BRICK_VENEER:brown-brick`)
- The brown body is washed white by the coating trade, so the saving from a special-order white brick is not in this model. Do not book it by re-rating the material half. (`FIREPLACE_BRICK_WYTHE:brown-brick`)
- These rows are brick, block and panel, not concrete, though they sit in a per-cubic-yard table. Do not escalate them with a ready-mix or concrete index; they are priced per square foot of face. (`BASEMENT_BRICK_VENEER:brown-brick`, `RETAINING_BLOCK_12`, `ENTRY_SCREEN_SKIRT`)
- The wall rates are net of the waterproofing, which bills as its own envelope layer. The national all-in quote includes damp-proofing, so that amount was taken off it; putting the membrane back in the rate would double-bill it. (`BASEMENT_10`, `BASEMENT_8`)
- Forming, bracing, placing and stripping do not change with wall thickness, only the concrete does. Never price a thinner wall off a thicker row's per-cubic-yard rate, or the saving is overstated several times over. (`BASEMENT_8`, `BASEMENT_10`, `FOUNDATION_WALL_12_INT`)
- Steel was taken out of these rates and bills by the pound in reinforcement, so the wall rates are not rebar-inclusive. A re-anchor must keep bar out of the per-cubic-yard figure to avoid double-billing it. (`BASEMENT_8`, `SUNKEN_GARDEN_WALL`, `GARAGE_ICF_6` and 1 more)
- ICF is bought per square foot of wall, not per cubic yard. If the core thickness changes, this rate becomes silently wrong while still looking reasonable, so recheck the cubic yards per square foot first. (`GARAGE_ICF_6`)
- An assembly tag with no row is dropped from the takeoff silently and the total falls. Both block tags must stay priced, since the wash is billed separately and the split is rate-neutral. (`RETAINING_BLOCK_12`, `RETAINING_BLOCK_12_WASHED`, `SUNKEN_GARDEN_WALL_DRAINED`)
- Material is the envelope panel's rate copied by hand, because nothing joins the two rows. When the panel changes gauge or finish, this material band must be re-struck with it. (`ENTRY_SCREEN_SKIRT`)

## `[excavation]`

- Backfill is placement only; the drain column stone is bought once, delivered, in its own row, so nothing is paid twice. (`backfill`, `drain-column-stone`)

## `[footing_bedding]`

- MnDOT bid prices are in place (furnish, haul, place, compact), so a delivered-only rate should sit at or below them. Order the stone as one release across consecutive days to keep full-truckload pricing. (`ASTM C33 #57 washed crushed stone`)
- Priced as a standalone delivery because the model cannot know logistics; folding it into the #57 delivery costs almost nothing extra. The delivery fee cannot honestly be split into material and labour, so the row stays merged. (`MnDOT Class 5 aggregate base`)

## `[site]`

- Priced per SF because the drain solid is a band one pipe diameter wide, so plan area converts exactly to length (SF rate is 3 x LF rate at 4 in). Retrofit French-drain prices do not apply to new open-trench work. (`drain_tile`)
- Priced apart from #57 bedding because R403.5 needs a finer, costlier filter gradation and compaction as its own operation. Order with the #57 so no separate delivery charge; if ordered separately, add delivery to allowances, not this rate. (`footing:FOOTING_STONE_20`)
- Zero rows are deliberate: these solids draw scope already billed in excavation or drainage. (`planting_fill`, `drain_column`, `backfill_native` and 4 more)

## `[allowances]`

- An allowance must be scope no other section prices. A driver that reads a measured layer shows in the takeoff's overlap list, which is a measurement, not a second bill, but pointing it at a priced layer does double-bill. (`framing-subfloor-adhesive`, `roof-ventilated-underlayment-mat`)
- This is the only place the house's concrete pumping is carried. A deck slab row once had its own pump allowance, and it was removed so the pump is billed once. (`concrete-pumping`)
- Modelled excavation bills in its own section, so this residual keeps only what the model does not dig. The sump discharge pipe bills in pipe runs and the trench labour in drain tile, leaving only the fittings, ice guard, wye and lid seal here. (`site-excavation-backfill-grading`, `site-drain-tile-daylight-outlet`)
- The mat and the permeable synthetic under it were one decision: removing one strands the other. The roof's condensation control is bonded air-impermeable insulation, so the mat stays at zero, kept with its driver so a revert is a rate. (`roof-ventilated-underlayment-mat`)
- Opening flashing is split across rows by scope: the membrane on the buck here, metal head flashing inside the panel's $/SF rate, and sealant in its own row. A fourth liquid-flashing row would double-bill the opening. (`envelope-opening-flashing-and-sill-pans`, `envelope-exterior-sealants-and-caulking`)
- Sprayed foam arrives air-sealed and its application labour is priced in the envelope layers. A full per-area air-sealing guide rate would buy that trade twice, so this row keeps only the residual. (`envelope-air-sealing-and-blower-door`)
- The driver is an exact material match, so only glued plywood decks count and no exclusion list is needed. It stops being a proxy if joist spacing changes from the one assumed or a deck is left unglued; a real subfloor adhesive field would replace it. (`framing-subfloor-adhesive`)
- Conditioned=True alone would count the porch stair, which stands in no room and so reads as conditioned. The has_nosing filter excludes stairs with no nosing, which is the physical question this allowance asks. (`finish-transitions-and-stair-nosings`)
- The driver selects terminating runs by the terminal predicate, not by diameter. A diameter filter would select the right runs only by coincidence and would silently drop a terminating run of another size. (`hvac-exhaust-boot-transitions`)
- Stays a lump because the layer takeoff bills only slab, footing and pad solids and measures plan area, which would under-bill a round column badly. Not bid as its own visit; the painter's job minimum is absorbed in the combined scope. (`paint-court-mineral-wash-columns`)
- Split into material and labour on purpose: a merged allowance cannot be taxed on its material half, so the split keeps the tax ladder the same as the fixture row it replaced. Splitting is legal because both halves are known. (`plumbing-wall-hung-wc-carrier`)
- Each opening lands in exactly one set row by its door function. Drivers exclude doors with authored hardware, and pocket doors are excluded from the generic set and have their own rows, so no door is billed twice. (`finish-door-hardware-passage`, `finish-door-hardware-privacy`, `finish-door-hardware-pocket-privacy` and 4 more)
- General conditions is direct job cost and belongs in the subtotal. The contractor's fee is a separate markup stage, left at zero by owner decision, and rebar is measured in its own section, so neither is an allowance here. (`site-general-conditions`)
- The sewer access charge bills once, in the water and sewer row. The fee row is merged on purpose because a fee has no material half, so tax must not reach it. (`permits-design-testing-and-insurance`, `plumbing-municipal-water-sewer-and-sac`)
- This residual is a judgement, not an arithmetic result, and it stays above zero because the remaining tiled floor still needs a backer. Re-argue it rather than trust the figure whenever tile scope changes. (`finish-tile-backer-and-waterproofing`)

## `[cladding_trim]`

- No Metal Sales price list is public, so stick and brake prices are estimates to be re-struck when the RFQ returns. (`58132XX`, `WINDOW_JAMB_CUSTOM`)
- The cartridge carries all material and the rib plug and hem bead are labour only, so nothing bills twice. (`64032XX`, `eave-rib-plug`, `eave-hem-bead`)

## `[conductors]`

- Priced per conductor-foot because the takeoff multiplies pull length by conductors; quoting a cable rate would triple the section. If quantities look short, fix the pull-length basis, never inflate the rate. (`1`, `2`)

## `[conduit_fittings]`

- Small EMT elbows are zero because they are field bent and the bend is labour already in the conduit per-foot rate. (`elbow EMT 0.5`)

## `[construction_returns]`

- Only returns no other table buys are priced here; laps of material already billed are left out on purpose even though takeoff lists them unpriced. (`rim-spray-foam`)
- Only mudsills that framing does not bill; sills framed on a pour bill once in framing. Nuts and washers are absent because these sills take straps. (`pt-sill-plate`)
- Do not value-engineer to hat channel: it costs more per foot and is only acoustic on resilient clips. The quantity is channel length, not wall area. (`resilient-channel`)

## `[countertops]`

- No waste is added: a slab yard's finished-SF price already includes yield loss. Vet the shop for silica exposure control. (`quartz-counter`)
- One Corian lot spans envelope layers (deck top), wood surfaces (faces, splash) and countertops (vanity top, stools); each row prices only its own area. (`solid-surface-fabricated`)

## `[data_raceways]`

- This is the pipe only; data drops (cable, box, jack, termination) stay in allowances. It is disjoint from [conduit] by the run's service. (`data`, `spare`)

## `[drainage]`

- Keys are by product with no bare gutter or downspout fallback, so an unpriced product shows as unpriced. Colour is not a product: black K-style is stock coil, so do not give it the fabricated box-gutter rate. (`gutter:metal-dark-kstyle`, `downspout:metal-dark-kstyle`)
- A zero row, not an absent one: it says the drain is priced elsewhere. A drywell must stay absent because its zero length would price nothing silently. (`french_drain`)

## `[drywall_trims]`

- L-bead was moved out of the trimless door rows into this table, so it must not be added back to those doors. (`dw-l-bead-tearaway`)

## `[duct_insulation]`

- Billed on developed length so risers are measured. An insulated but unsealed cold duct sweats inside the insulation, which is why the spec is vapour-sealed. (`1" closed-cell elastomeric (AP Armaflex), R-4.2, vapour-sealed`)

## `[duct_parts]`

- Material only: the labour is inside the duct per-foot rate, and mastic is removed from the duct insulation and testing allowance to avoid double billing. (`PROD-DUCT-SPIN-4`)

## `[ducts]`

- Lookup walks material and diameter to less specific keys, and an unnamed material falls to the bare sheet-metal row. Spell diameters like :3.0, not :3, or the key silently matches nothing. (`supply`, `return`, `supply:semi_rigid:3.0`)
- Semi-rigid radials were replaced by galvanized snap-lock because the proprietary 75 mm tube has no Minnesota dealer. The semi-rigid rows are kept for the rigid-versus-flex comparison and a future flexible leg. (`exhaust:semi_rigid:3.0`, `supply:semi_rigid:3.0`)
- A rectangular run has zero diameter so its key truncates to the material row, which is therefore the shop-fabricated trunk rate. (`return:galvanized`)

## `[edge_trim]`

- Roof-edge members are priced here and the matching panel profiles in framing are left blank so a foot is not billed twice. A metallic PVDF colour carries a 10-20% upcharge, so re-quote on colour change. (`fascia`)

## `[electrical_boxes]`

- Flush boxes and rings carry no labour because the device's labour already includes setting its box, and devices are priced without the box so none bills twice. (`PROD-RACO-232`)

## `[floor_finishes]`

- Concrete finish rows price only the finish scope because the slab is billed in concrete. Polish and coating are mobilisation-dominated, so small areas behave like lumps; polish is kept as a live fallback to the coating. (`sealed-concrete`, `polished-concrete`, `coated-concrete`)
- The attic study's oak is owner-milled, so material is kiln, moulder and cull waste only. If site-milled flooring is revisited, kiln drying to 6-8% MC is mandatory and 25-30% over net is the real stock order. (`oak-floor-custom`)
- The second floor and stair landings are store-bought strip since 2026-12-29: material is the board at retail, and labour is the owner-milled row's, because the site work is the same. (`oak-floor-bought`)

## `[furnishings]`

- Outside the construction total: loose furniture can move 5x without a drawing change, while fitted pieces stay in placeables. A type must be in exactly one table. (`FURN-ARMCHAIR-35`)
- Unreferenced rows stay priced because an unpriced type is silently dropped from the bill. (`FURN-SOFA-84`, `FT-SOFA-84-SEAT-BAND`)

## `[grounding]`

- The bus bar and surge devices are priced as placed devices and the electrode bar under reinforcement, so this hardware section must not include them. (`GND-ROD-58X8`)

## `[install_parts]`

- Kept as its own row because it is one kit for two cabinets; on an appliance row it would be counted twice. (`Frigidaire TWINSPAIRKIT twin pairing kit (anti-condensation heater, power supply, cord, clips)`)

## `[interior_trim]`

- Casing is keyed apart from base because it has more cuts per foot; base goes in after hard floors so there is no shoe. (`pine-fj-base`, `mdf-casing:door casing`)

## `[light_run_materials]`

- Read by per-type key, so no driven allowance may also price these runs. Piece rows must state unit EA or they print as feet. (`channel`, `tape`)
- Exterior channel labour low is held above the interior cove's because a test requires it. (`channel:ED-T-LT-LINEAR-EXT`)

## `[member_protection]`

- Two tags because width decides the roll: a narrow roll on a multi-ply beam leaves the ply seams uncovered. (`butyl-tape`, `butyl-tape-beam`)

## `[openings]`

- Windows are priced by united-inch band, not area: all sizes from 0-71 UI cost about the same, with a surcharge above. Verify availability of 14 in widths before bidding. (`WT-1424`, `WT-1448`, `WT-2736`)
- Tempered glass is a flat per-unit adder, not a percentage, because that is how it is sold. (`WT-1424-TT-T`, `WT-1424-FIX-T`)
- Material values are pre-tax list prices; do not mark the section tax-included or sales tax would be skipped. (`openings`)
- U-0.14 units are required, not optional: U-0.25 glass fails the dew-point check in cold weather. Fixed sash makes U-0.14 reachable. (`WT-2754-HP`, `WT-3048-HP`)
- A 56 in bifold is a four-panel unit, not two-panel. Trimless-door seals and door bottom live in the door row, not hardware, so they bill once; cased openings are priced as drywall returns, not wood casing. (`DT-INT-BIFOLD56`, `DT-INT-SWING32-TRIMLESS-PUSH`, `None`)

## `[pipe_fittings]`

- Rows are one per size, not per system, so a range spans supply and condensate parts. A bend-<size> row is a fabricated offset priced at two elbows, whatever its angle. (`elbow-90-0.5in`)
- The zero row exists only to stop the connector-kit tee billing twice; another vent tee shares the key and so goes unbilled. (`tee-2x1.5in`)

## `[pipe_runs]`

- Drain and vent are bare pipe because fittings are counted in [pipe_fittings]; restoring a fitting adder here would double bill. (`drain`, `vent`)
- Supply rows keep a fitting adder because supply tees and manifold tees are not counted anywhere. Split it only once supply tees can be counted. (`water_cold`, `water_hot`)

## `[placeables]`

- The rack and wired-leak parents are zero so their separately counted parts are not billed twice. Do not raise a parent to a price while its parts carry their own rows. (`APPL-PLANT-IRRIGATION-RACK`, `APPL-PLANT-WIRED-LEAK`)
- Grab-bar labour is a stud or backer mount with the supplied screws. The Sterling bar goes into the tub-shower insert's factory backer, so it is not a stud mount. (`FT-GRAB-24-V-CH`, `PROD-STERLING-80001018N`)
- Named appliances are priced as one model's street and list price, not a category spread. The generic rows they replaced were deleted, because a priced row for a type no instance references cannot be reconciled against the takeoff. (`APPL-LG-DISHWASHER`, `APPL-LG-INDUCTION-RANGE`, `APPL-LG-WASHTOWER` and 1 more)
- Casework rows sit at zero count on purpose: they are shared catalog products. A deleted row would drop the type silently from the takeoff and hide what a revert would cost. (`CASE-B15`, `CASE-ISLAND-60`)
- Pantry closets are priced as built-in casework at the kitchen-box rate. Wire or melamine closet systems would be several times cheaper, so re-price these once the closet type is chosen. (`CASE-PANTRY-CLOSET-24`, `CASE-PANTRY-CLOSET-48`)
- The stacker course is cheap in material but not in labour. Each box is hung at eight feet off a ladder against a course that must line up with the box below, so labour stays at the full wall-cabinet rate. (`CASE-WS15-12`, `CASE-WS24-12`, `CASE-WS30-12` and 1 more)
- SEKTION material is the frame alone; fronts, drawers and hardware are itemized rows, so the casework is not billed twice. Labour is not reduced for a flat pack, because a frameless box is assembled on site before it is hung. (`SEKT-B12`, `SEKT-W24-30`)
- Built-in items stay in construction because their price is stable. Loose furniture is priced and reported beside the construction total. The line is fixed versus loose, not the FURN tag. (`FURN-S-SEKTION-LINEN-OPEN-24`, `FURN-M-BED-DESK-DRAWERS-15`)
- Each can tier is one Nora housing plus installation. Its trim and lamp are part rows priced by product key, so a tier costs what its trim and lamp add and nothing is billed twice. (`ED-T-LT-CAN4`, `ED-T-LT-CAN4-TASK`)
- Only the wet-rated band is carried. A damp-rated fan under direct weather exposure would be an NEC 410.10 violation, so the cheaper band is not an option at this site. (`ED-T-LT-FAN60`)
- Fibre optic was the only construction found that clears a sauna peak at the ceiling, since LED sconces top out near 60 to 93 C. The kit is CE-marked, not NRTL listed, a likely inspection snag to confirm before any revert. (`ED-T-LT-SAUNA-VT`)
- The manifolds are fabricated sheet-metal shop work, not a proprietary plenum. Start collars and dampers sit inside the box price, since billing them separately would double-count against the per-box fabrication labour. (`EQ-T-ERV-MANIFOLD-6`, `EQ-T-ERV-MANIFOLD-10`)
- The factory heat kit slides into the air handler with no sheet metal and lands on a plug-in harness. Its branch circuit is an existing home run, so no new branch circuit is billed in this line. (`EQ-T-GREE-FLEXX-HEATKIT-46KW`)
- The dining fixture is the owner's own import and is not yet selected. Budget a spare driver: a captive proprietary driver is the part that fails first, and an import has no replacement channel. It dims by its own remote, not a wall dimmer. (`ED-T-LT-PENDANT`)
- Most consumer LED shop lights are rated only to about -4 F or +14 F, and the driver fails in the cold first. A vaportight cold-rated fixture is hardwired, because plug-in cords crack in cold, so its labour is an electrician's. (`ED-T-LT-SHOP4`)
- The rough elm is owner-harvested, so the board-foot rate is a buy-in fallback. The design allowance is kept, and labour covers ripping, dressing, oiling, plates, scribing and ceiling blocking. (`FT-LIV-SLAT-ELM-FULL`)
- The four basement and level-2 ERV boxes became stock tees on 2026-12-27, so their rows read nothing. Tees, reducers and dampers are priced as material; fitting them is an allowance, because the per-foot duct labour does not carry a tee or a damper. (`PROD-DUCT-TEE-6-4`, `hvac-erv-stock-tee-make-up`)
- Gree is dealer-direct with no published component prices. The heads are interpolated and the outdoor units scaled from one public two-head system figure, with outdoor units carrying about 70 percent of a system. These are the softest numbers in the file and a dealer quote should replace them. (`EQ-T-GREE-HEAD-12`, `EQ-T-GREE-HEAD-9`, `EQ-T-GREE-MULTI-U30` and 4 more)
- The FLEXX Ultra is priced above the earlier 24k pair for two separable reasons: it is a cold-climate machine, and it is a heavier hang that needs two people. Its emergency pan and drain line are kept out of this row so they are not billed twice. (`EQ-T-GREE-FLEXX-ULTRA-24-AH`)
- The sauna heater is priced as one package because the heater, the mandatory control, the stone and the guard are one order. The control and power rows are zero so the controller is not counted twice. (`EQ-T-SAUNA-HEATER`, `ED-T-SAUNA-CONTROL`, `ED-T-SAUNA-POWER`)
- The study door infill is owned by its own row. The built-in excludes it, and the hardwood schedule shows the oak unpriced. Pricing it in both places would double-count it. (`FT-A-STUDY-BRIDGE-FRONT`, `FT-A-STUDY-BUILTIN`)
- A 36 in. pan row already buys its surround, so the wood-surface upgrade stays a material-only delta or the same walls are bought twice. The neo-angle kits carry their own walls, so their wood-surface row is zero. A pan on its own would need a full rate on the same day. (`FX-SHOWER-36`, `FX-SHOWER-36-NEO-COMBO`, `FX-SHOWER-36-NEO-B-COMBO`)
- The old wall-hung band was split: the carrier and tank moved to an allowance driven off the bowl's type. Retyping a bowl therefore needs the carrier driver changed too, or the carrier reads as unpriced and the total falls. (`FX-TOILET-WH`, `FX-TOILET-STD`, `FX-TOTO-AP-WH`)
- Three orderings are enforced: the tub-shower above the tub, the wall-hung bowl above the floor bowl, and the 24 in. lavatory above the compact one. Recheck them whenever any of these rows is edited. (`FX-TUBSHOWER-60`, `FX-TUB-60`, `FX-TOILET-WH` and 3 more)
- This is the weakest number in the file: its material came from search snippets, not a supplier quote. The K-7272 waste is a separate purchase in allowances, and the deck box, plywood cap and solid-surface top bill elsewhere, so none of them is in this row. (`FX-KOHLER-UNDERSCORE-6032`)
- The toilets are mixed rather than all one model: an all-skirted set costs more, and the skirt earns nothing in a rarely used guest bath. A bidet seat is a separate purchase and is not inside these bowl rows. (`FX-TOTO-AQUIA-IV`, `FX-TOTO-DRAKE`)
- Track is priced per run with its arithmetic written out, because the takeoff emits a count with no length. The screws are spaced for vinyl panels, not mesh, since a track hung for mesh sags off the soffit. Panels bill in allowances. (`FT-PORCH-TRACK-176`, `FT-PORCH-TRACK-102`)
- Wire or melamine shelving cannot stand in for these oak shelves because they are not standable. The owner's oak and ply bill in millwork at no dollar here. (`FT-KIT-PANTRY-SHELVES-70`)
- The takeoff counts pieces, but three pieces rip from two sheets, so the per-piece rate is two sheets' cost spread over three pieces. Pricing each piece as a sheet would overstate the cost. (`PROD-MAPLE-PLY-PREFIN-34`)
- The anti-overturn blocking and the leaf's blocking sit in these rows, not in framing, because the buyer of the mantel or leaf would never see them. Both must be placed before the brick or rock goes up, or they revert to lags through finish. (`FT-MANTEL-ELM-46`, `FT-STUDY-DESK-LEAF`)
- Shorter sauna benches scale their material by carcass length, but their labour is held level. Setting out and scribing do not shrink with the lumber. (`FURN-SAUNA-BENCH-2T-60`, `FURN-SAUNA-BENCH-48`)
- These valves have a shop box whose price is absent, which the takeoff drops silently. Those boxes are not in the total, so the ERV cost is understated until they are priced. (`REG-T-ERV-STACK-TOP-WALL`, `REG-T-ERV-STUBATH-WALL`)

## `[plumbing_specialties]`

- The one-way cleanout also covers the kitchen arm cleanout, so install parts carry no separate one. (`cleanout_one_way`)

## `[railings]`

- Williams was chosen over Trex Signature because the premium buys sightline, not life; a China import was rejected for lacking an evaluation report. Fascia and surface mounts stay separate rows because they are different orders. (`RAILING-EXT-ALUMINUM-SURFACE`, `RAILING-EXT-ALUMINUM-FASCIA`)
- Takeoff length is plan-projected, so raked guards are under-measured by their slope. (`RAILING-EXT-ALUMINUM-SURFACE`)
- Do not stack the component and shop-welded models: a welded guard has higher material and much lower site labour. (`RAILING-INT-STAIR-GUARD`)

## `[sill_gaskets]`

- Material only because the plate row carries the labour. Peel-and-stick is for envelope walls, where the sill joint carries the air barrier; do not put it on interior partitions. (`sill-seal-foam`, `sill-seal-peel-stick`)

## `[solar_modules]`

- Inverter, battery and PV junction box are billed as placed elements; adding them here double counts. The high end reflects nearly fixed permitting and design costs on a small array. (`Aptos DNA-108-BF10-410W (datasheet 06/2025), 67.7 x 44.6 x 1.3 in`)

## `[solids]`

- Multiwall polycarbonate is not glass; pricing it as aluminium storefront IG would overstate it about 5x. Roof panels only price low if installed in the same visit as the wall panels. (`glazing:GLAZED_WALL_MULTIWALL_16MM`)
- A solid clear 6 in elm timber is effectively unobtainable and checks in drying, so a glued-up blank from 8/4 kiln-dried stock is assumed. (`column:ELM_TIMBER`)
- Douglas fir-larch was chosen because connector report ESR-2604 publishes no value below SG 0.50, leaving SPF posts with unrated caps and bases. (`column:POST_WHITE_PAINT_DF`)
- Painted beams price by qualified key here because the timber material filter does not admit the paint material; a Beam bills in no other table. (`beam:BEAM_WHITE_PAINT`)
- The soffit rate covers board and finish only; lumber bills separately from resolved members, so an all-in rate would double count. (`soffit`)
- Not concrete despite the slab category: it is 2x4 blocking. Its plywood and Corian top bill in envelope_layers and must not be added here. (`slab_platform:TUBDECK_INT_PLY_CAP`)

## `[wall_penetrations]`

- Material only because the siding crew's install is inside its cladding rate. (`PROD-PVC-SLEEVE-2`)

## `[wood_surfaces]`

- This is a bought walnut rate; owner stock would need a kiln-and-moulder ladder. Do not reprice either way without a real quote. (`walnut-shiplap`)
- The sauna splash wall tile is billed nowhere and left unrated because the tile sub's minimum call-out covers it; rate it only if tile moves to true $/SF bidding, or it is bought twice. (`tile`)
- Both rows are upgrade deltas over the kit surround and labour already in the shower fixture row; a full panel rate would pay for the same walls twice. (`marble-look-panel`, `solid-surface-panel`)
