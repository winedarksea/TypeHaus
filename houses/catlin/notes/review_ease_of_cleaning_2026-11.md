# Ease-of-cleaning review — 2026-11-28

Scope: day-to-day housekeeping and periodic deep cleaning of the design as modelled in
`houses/catlin/plan/` on 2026-11-28 (working tree, owner's uncommitted edits included).
Lane: cleaning only. Construction and repair have their own reviews.
Paths are relative to `houses/catlin/` unless they start `packages/`.

Model state: `haus check --only all` gives 4558 PASS, 0 FAIL, 16 ADVISORY. No rule grades
cleanability, so everything below is judgement against the owner's own criteria: **easy to
clean first**, then value, then simple/consistent (`notes/interior_selections.md` §"The
owner's criteria", and its four cleanability rules at §"Cleanability, stated as the rules").

Correction to the brief: **"Bask" is the Kohler Bask heated surface on BATH2's drop-in tub**
(`FX-M-BATH2-TUB`, `plan/fixture_types.py`, `plan/circuits.py`), not the sauna. The
BATH2 tub and its Corian deck are treated as fixed here. The sauna (`RM-B-SAUNA`) is open.

Grout per square foot, used throughout: 144 × (1/a + 1/b) **inches** for an a × b tile
(÷12 for lineal ft). Floor tiles in the house:

| Room | Tile | Joint | Grout | Grout LF/sf |
|---|---|---|---|---:|
| RM-M-BATH2, RM-S-BATH1 | Lifeproof Limestone 12x24 matte | 3/16" | MAPEI Ultracolor Plus FA #5014 (cementitious) | 1.50 |
| RM-S-SUITEBATH | Kaleo Brick 7.08x14.17 | — | cream **epoxy** | 2.54 |
| RM-S-VANITY | Jume Onyx Blue 23.62x47.24 polished | 1/16" | platinum **epoxy** | 0.76 |

---

## 1. What already works (keep it)

Recorded so a later pass does not undo it.

- **Main floor: one continuous LVP plane with no thresholds** through living, kitchen, hall,
  RM-M-BATH1, RM-M-LAUNDRY, the mudroom suite (`plan/storeys/main.py` ~1536-1550). A robot
  vacuum runs the whole storey. Carpet doorways tuck into flush Z-bars, +1/4" at most
  (`plan/doorway_transitions.py` `BEDROOM_ZBAR`). Tile meets oak on a flush Schluter SCHIENE.
- **Wall-hung rimless WC in RM-M-BATH1** (`FX-M-BATH1-WC`, DuoFit carrier) and **skirted
  one-piece WCs** in BATH2, S-BATH1, SUITEBATH (`plan/fixture_types_wc.py`).
- **Wall-hung lavs** in BATH1 (Duravit D-Code), B-BATH and S-BATH1 (HAVBÄCK). The floor
  under them mops through.
- **No-grout wet walls**: BATH2 shower is Swanstone base + solid-surface walls; both 60"
  tub-showers are one-piece Sterling inserts; no niches (`notes/superseded/shower_niche.md`).
- **Seam-bonded solid-surface undermount bowls** on the SEKTION vanities
  (`plan/bath2_vanity_types.py`): no rim, no caulk line at the bowl.
- **PVC base with a silicone toe on tile and wet floors**, never grout
  (`plan/assemblies/materials_flooring.py` `_TOE`; `plan/millwork.py` `room_trims`). Sheet
  vinyl rooms take a 4" coved rubber base (`resilient_base`), the best mop edge there is.
- **Kitchen base toe kicks are closed plinths** (FÖRBÄTTRA, 4 1/2"; pantry 6" recessed toe
  panels), so nothing collects under the cases.
- **Ceiling disc valves on the main storey** (`plan/mep_registers_main.py`): smooth, wipe in
  place. **No bath fans** to de-fluff; extract is ERV ceiling valves.
- **White regressed reflector cans** instead of ribbed black baffles
  (`notes/interior_selections.md` lighting section).
- **Ductless heat-pump dryer** in the WashTower (`plan/appliance_types.py`): no vent run to
  clean, no lint in a wall.
- **Inward tilt-turn windows** (11 Drutex + Aliplast escape units): both faces wash from
  inside.
- **Every interior door leaf is flush and smooth** (`notes/interior_door_schedule.md`):
  no panel mouldings to dust.
- **Semi-gloss urethane alkyd on trim and doors** (PT-4, `plan/products_paint.py`).
- **Countertops have 1" corner radii** and eased edges (`plan/countertops.py`).
- **Plant room**: sheet vinyl, coved base, reducer + water stop at the door
  (`notes/plant_room.md`). Correctly *not* hoseable; it does not pretend to be.
- **Sauna benches lift out** for cleaning (`plan/sauna_types.py`, `notes/sauna_seating.md`).

---

## 2. Do now (cheap, low-risk, inside current decisions)

### 2.1 Kitchen and living casework

**K-1. Close the dust shelves above the uppers.** Every upper and tall top stops short of the
ceiling: north/east uppers at 103 1/2 leave ~3" (`notes/kitchen_stock_cabinet_details.md`
K2); K3 hung upper and both K4 pantry tops leave ~5 9/16" (K3, K4); K7 fridge uppers leave
~13 1/16", "keep the space above open" (K7). A 3-6" gap is the worst case: too tight to wipe,
visible from the room, a grease-plus-dust felt over an induction range.
*Change:* a 3/4" white cover-panel strip on the face of each top run, scribed to the ceiling,
fixed to the cabinet front only so IKEA's 1/2" lift space above the rail stays free (same
detail as the K7 end scribes, already priced as "3/4-inch front strips"). Leave the top
behind it open for the lift; that cavity is sealed off from the room.
*K7 (13"):* close it the same way or accept it as reach-in storage and put a liner on top.
*Cost:* a few cover panels per run; no module change. *Aesthetic:* reads as built-in.

**K-2. Specify the sink reveal.** `FX-M-KITCH-SINK` (Kraus KHU100-32, undermount under 3 cm
quartz). `notes/kitchen_sink_installation.md` leaves "radii/reveal" to the template. A
negative reveal (stone over the bowl) hides a lip of gunk underneath.
*Change:* write "zero to 1/8 in. positive reveal, polished edge" into the install note's
fabricator hold points. *Cost:* none.

**K-3. A splash behind the sink run.** Only the range has a backsplash
(`WP-M-KIT-BACKSPLASH`, titanium, `plan/kitchen_casework.py`). `CT-M-KIT-N` (sink and
dishwasher) meets painted eggshell gypsum.
*Change:* a 4" quartz splash off the same slab, or full height to the uppers, on
`CT-M-KIT-N` and `CT-M-KIT-NE`; model it as a `WallPaneling` like the titanium. Full height
beats 4" for cleaning (no ledge, no paint line behind a faucet). *Cost:* offcuts if the slab
layout allows; otherwise a remnant. *Code:* none.

### 2.2 Bathrooms

**B-1. Epoxy grout in BATH2 and S-BATH1 too.** These are the only cementitious grouted floors
in the house; SUITEBATH and VANITY already take epoxy (table above). A light Biscuit
cementitious joint around a floor-standing WC is the classic stain line.
*Change:* swap `catlin-tile-limestone`'s grout to the epoxy line in the nearest warm shade
(`plan/assemblies/materials_flooring.py`), keep Mapesil at changes of plane. Consistent with
the other two baths. *Cost:* material + slower setting labour on ~2 small floors.
*Tradeoff:* epoxy is less forgiving on a 3/16" joint; ask the setter.

**B-2. Name a low-threshold base for the two neo-angle showers.** `FX-A-STUBATH-SH` and
`FX-B-BATH-SH` have "no base SKU" and carry the code maximum 9" threshold as a placeholder
(`plan/fixture_types_wc.py` `SHOWER_36_COMBO`, `flood_rim_height=inch(9)`); B-BATH is a curbed
liner pan. A site-built curb and a tiled pan are the hardest shower to keep clean.
*Change:* pick a moulded neo-angle base (solid-surface or acrylic) with a low threshold, the
same family as BATH2's Swanstone SS-3636, and set the flood rim from its sheet. One base
material in every stall shower. *Cost:* similar to a liner pan + tile; less labour.

**B-3. Hydrophobic glass coating.** BATH2's 3/8" clear panel and Flex door, and both
neo-angle doors. Minnesota hard water scales glass faster than anything else in a bath.
*Change:* order the glass with the maker's factory protective coating if offered, else a
retail after-market coating at install, and hang a squeegee hook in each stall (the
drying calc in `notes/bath2_shower.md` §7 already assumes a squeegeed stall). *Cost:* small.

### 2.3 Entry and mud zone

**E-1. Mudroom walk-off and boot tray.** `RM-M-MUDROOM` is bevelled-edge LVP at the front
door (`plan/storeys/main.py` ~1598-1610, "keep boot water away from plank edges"). There is
no mat, tray or drain. Snowmelt, salt and grit sit in the micro-bevels and on the plank
joints.
*Change:* a washable rubber-backed walk-off mat at `D-M-ENTRY` (at least one full stride,
~3x5 ft) and a lipped boot tray under `FT-MUD-STRW-BENCH`. Record them as furniture so the
door swing and bench clearances are checked. *Cost:* retail. Keeps the one-plane floor.

**E-2. Enamel on the mudroom shiplap.** `WP-M-MUDROOM-SHIPLAP` is painted red oak
(`oak-shiplap-painted`, `plan/assemblies/materials.py`); DESIGN-LOG notes it "accepts (or
grain-fills) the open grain under enamel". In a boot and coat zone, open grain and V-joints
hold grime.
*Change:* make grain-fill mandatory (not "or") and put it on the trim system (PT-4
semi-gloss), not wall eggshell. *Cost:* one more step for the painter.

### 2.4 Notes and records (owner's manual)

**M-1. One cleaning page in the owner's manual.** The specific don'ts already exist, scattered:
no high-pH cleaners on the light quartz (`plan/products_interior.py` MSI Q note); mirror
cleaner on the cloth, never at the edges; acid for scale only where no stone is
(`notes/interior_selections.md` rule 4); NordicSeal oak wants a pH-neutral wood cleaner;
LVP and carpet makers' warranties name their own cleaners. Collect them in one table:
surface → cleaner → never. Also list the periodic items the model already names:
ERV MERV 8 filters quarterly (`notes/erv_service_access.md`), Gree head filters quarterly,
hood charcoal filters, `REG-S-HP-RET` drop-down filter, silicone toe beads, hydrant
sealant (`notes/garage_hydrant.md`).

---

## 3. Consider (real tradeoffs; owner's call)

### 3.1 Kitchen

**C-1. A ducted range hood.** `APPL-M-HOOD` is a Broan BWP1304SS on the non-duct kit
(`plan/products.py`: "traps grease and some odour, but not heat, moisture or most fine
particles"). The aerosol that passes a charcoal filter lands on the uppers, the dust shelves
(K-1) and the ceiling. This is the largest single kitchen-cleaning lever.
*Change:* duct it out at 300-400 cfm (the same hood converts). Staying at or under 400 cfm
avoids IRC M1503.6 makeup air. *Cost:* one 6" wall penetration through the metal wall
(`PenetrationStandard` already handles boots/sleeves) and a damper cap; an envelope hole.
*Rejected if* the owner holds the "no envelope penetration" line; then at least specify the
hood's metal baffle filters and a dishwasher cycle schedule.

**C-2. AXSTAD + black BAGGANÄS against the owner's own rules.** The 2026-10-22 selection
(DESIGN-LOG "Kitchen and living casework: AXSTAD and black BAGGANÄS") put a recessed-panel
front and matte black hardware in the kitchen. `notes/interior_selections.md` rule 2 ("a slab
rather than a shaker... the inside corner of a shaker rail is where cooking grease lives")
and its metal-finish line ("matte black was explicitly rejected on cleanability") say the
opposite; `plan/products_ikea.py`'s VOXTORP note says the same.
*Change:* either return the kitchen run to VOXTORP + SS304 bar pulls (the earlier
cleanability pick), or keep AXSTAD and update `interior_selections.md` so it stops
contradicting the decision. With a recirculating hood (C-1) the shaker rail matters more.
*Cost:* VOXTORP is in the same price band. *Aesthetic:* owner taste governs.

### 3.2 Baths

**C-3. Smooth panels instead of "Modern Subway" relief in BATH2's shower.** WP-M-BATH2-SURR
is Swanstone with a moulded subway relief (2 x MSMK-9636-1, `notes/interior_selections.md`).
The relief grooves hold soap film like a shallow grout joint. A smooth Swanstone panel is
the same product without them. Adjacent to the fixed tub deck, but the panels are separate.

**C-4. Skirted WC in RM-B-BATH.** `FX-B-BATH-WC` is a TOTO Drake (exposed trapway), justified
as a little-used bath (`plan/fixture_types_wc.py` above `TOTO_DRAKE`). Since 2026-11-25 that
bath is also the sauna's rinse, so it is not a guest bath any more. The Aquia IV floor-fed
variant is already in the catalog (`FX-TOTO-AQUIA-IV-FLOOR`): one SKU, consistent. Keep the
Drake in `RM-A-STUBATH` (guest-only). *Cost:* roughly the price gap per bowl.

**C-5. Linear drain in BATH2 if the shower base is ever reopened.** `KERDI-LINE-VARIO` is
catalogued but unused (`plan/products_interior.py`). Curbless + linear is the easiest floor
to squeegee, but needs a recessed subfloor and a tiled pan (more grout). With the moulded
base and solid-surface walls already chosen, **not recommended now**; noted only.

**C-6. RM-S-VANITY polished onyx.** 0.76 LF/sf of epoxy grout is excellent, but a polished
face shows every water spot and footprint and its DCOF is under 0.42
(`materials_flooring.py`). A honed or matte face of the same size keeps the grout benefit.

### 3.3 Horizontal dust surfaces and air terminals

**C-7. Second-storey double-deflection sidewalls.** 14 terminals on `plan/mep_registers_second.py`
are adjustable double-deflection aluminium grilles at ~94-95" AFF
(`plan/air_terminal_types.py` ~210-255); the suite's is a chevron louver. Two banks of
louvers at ladder height are the owner's "ribbed baffle that traps dust" in another form,
and inconsistent with the main storey's disc valves.
*Change:* once the throw is set, a fixed-blade stamped-face or bar grille of the same neck,
or disc valves where the duct can drop to the ceiling. Check throw against
`mep.*` terminal checks before swapping.

**C-8. Attic floor registers.** `REG-T-HP-FLOOR-0612` and the floor extract
`REG-T-ERV-EXH-FLOOR` (`plan/mep_registers_attic.py`) catch crumbs, grit and pet hair, and an
extract at the floor pulls dust into its own duct. A low sidewall or toe-space grille is
cleaner; if they stay, choose a lift-out bar grille with a removable catch basket.

**C-9. Exposed ducts and pipe in finished rooms.** `RM-A-STUDIO` (lav lines, west-deck ducts,
`plan/storeys/attic_studio.py` ~445), `RM-B-STAIR` (three ERV branches, sauna vent, painted
with the joists, `plan/storeys/basement.py` ~1162), `RM-B-GYM` (condensate line,
`basement.py` ~1283). Every horizontal round is a dust shelf. Mech room and workshop are
exempt by owner rule; these three are finished rooms.
*Change:* keep them, but paint gloss-or-semi rather than flat, hold runs tight to the deck
(less top surface exposed), and group runs so one pass with a duster reaches them.

**C-10. LED shadow-gap tape is bare.** E4/E6 COB tape (10-12 mm) sits in the 5/8" Z-bead
reveal facing down with no lens (`plan/drywall.py`, `plan/lighting_types.py` E4/E6). Facing
down keeps dust off the emitter, but cobwebs and dust on silicone COB are hard to remove
without damage. A clip-in flat opal lens in a channel would be wipeable but costs output
and depth; the owner's COB decision (`interior_selections.md`) explicitly retired the deep
diffuser. *Recommendation:* keep, and write "soft brush or blower only, no wet cloth on the
tape" into the manual.

**C-11. Cellular shades.** SmartWings cellular in the studies and JUL-E
(`notes/window_coverings.md`); the note already says "cellular pleats catch dust" and that
rollers are wipeable. Cellular won on insulation. Keep cellular where the R-value matters
(north glass) and use rollers elsewhere, or accept a vacuum-brush pass twice a year.

**C-12. Oiled window stools.** Walnut (BED, hardwax oil) and cherry (suite, oiled) stools
(`plan/window_stools.py`). Oil wipes but water-spots under a plant pot or condensation; the
locust and ash stools have film finishes. Use the waterborne film throughout for one look
and one cleaning rule, unless the oil look is the point.

### 3.4 Floors

**C-13. Gym rubber stall mats.** `catlin-rubber-stall-mat`, recycled rubber loose-laid over
~287 sf (`materials_flooring.py`): porous, holds sweat odour, seams collect grit, heavy to
lift for a deep clean. Fine for a home gym; a vulcanised interlocking tile with tight joints
is easier to mop if the budget allows.

**C-14. Dark cut-pile theater carpet.** `catlin-theater-carpet` (Emphatic II, near-black)
shows lint and pet hair. Owner chose dark for the room; noted only.

**C-15. LVP bevel.** Karndean AKP-RL38 has a bevelled edge (`plan/flooring_selection.py`).
Micro-bevels collect fine grit, most visibly at the entry. A square-edge plank cleans flatter;
check the line offers one before switching. Low priority if E-1's mat is in.

### 3.5 Robot vacuum and furniture

**C-16. Plan a dock per storey and record clearances.** The main floor is robot-ready
(§1). No dock location or receptacle is planned; the model does not record clearance under
furniture. *Change:* pick a dock spot with a receptacle and ~20" clear in front on each
storey (mud closet, laundry, hall closet), and when buying beds, sofas and media units
choose ≥4" leg clearance or a closed plinth, nothing in between. Robot choice should respect
the local-only rule (`smart-home` notes): a model with local control.

### 3.6 Exterior

**C-17. Fixed upper windows have no inside access to the outer pane.** `WIN-S-STAIR-N`,
`WIN-A-N1`, `WIN-A-S2`, `WIN-A-S3`, from 2026-12-27 also `WIN-S-STAIR-N2`, `WIN-S-LINEN-N` and `WIN-A-N2` (and the triad `WIN-M-DINING-E`) are fixed
(`CLAUDE.md` "Fixed picture selection"). The attic and stair units are two storeys up.
*Change:* either accept a pole-and-ladder or service wash once a year, or make the two attic
south units tilt-turn like their neighbours. *Tradeoff:* the fixed units are cheaper, tighter
and a better U; a tilt-turn adds cost per unit and a sash line.

**C-18. Gutter outlets.** Metal Sales 5x4 box gutters, no guards (`notes/box_gutter_sizing.md`).
Unknown tree cover on the lot, so no case for full guards. A basket strainer at each outlet
keeps leaves out of the leaders and the 4" PVC laterals, which are much harder to clear than
a gutter. *Cost:* a few dollars each.

**C-19. Court and soakaway debris.** The sunken court's floor drains laterally into the
field rootzone and `FD-SG-FIELD` (`plan/assemblies/site.py`); the house perimeter overflows
to it (`plan/mep_drainage.py` `FD-SG-OVERFLOW`). A sunken space collects leaves and snow.
*Change:* add an annual "sweep the court, clear the grate" line to the maintenance list;
`notes/court_soakaway_storage.md` has no maintenance section.

**C-20. Linen White panels, matte black trim, white entry screen.** Every metal panel is
24 ga PVDF Linen White (81), not a low-gloss colour; the trim, gutters and leaders are Matte
Black (106) (`plan/exterior_palette.py`, `CLAUDE.md` cladding section). White PBR/B&B streaks
below window sills, trim ledges and at the base splash zone; the black trim shows pollen
and water spots. The white MDO screen (`notes/entry_screen_mdo.md`) shows splash at its foot.
All are vertical and rain-rinsed; a soft-brush hose wash from the hydrants (`FX-M-PORCH-HYD`,
`FX-S-BALCONY-HYD`, `FX-G-HYDRANT`) reaches the ground-floor faces. No change; put "mild
detergent, soft brush, no pressure washer on PVDF or the EPDM washers" in the manual.

### 3.7 Sauna (open, not the fixed Bask)

**C-21. Sauna floor and liner.** Sealed concrete dished 1/8"/ft to `FX-B-SAUNA-FD`
(`notes/sauna_shower_basement_detail.md`), unfinished basswood/aspen liner and benches.
Unfinished soft wood greys at hand and head height. *Change:* removable duckboards in the
hot zone (owner option already named) keep sweat off the slab and lift out to scrub; a
paraffin sauna-bench oil on bench tops and backrests only. Keep walls unfinished.

### 3.8 Engine (optional, not this house)

**C-22. A `dust_ledge` advisory.** The model already knows casework tops and ceilings. A
house-preference advisory for a casework top between ~1" and ~12" below a finished ceiling
would have caught K-1 automatically. Preference-level, never code (`advisory.*`).

---

## 4. Rejected, and why

- **Porcelain in the mudroom suite.** Tried 2026-09-05 (+$298 to +$627); it forces
  thresholds against the one-plane LVP hall, and `integrity.concrete_finish_needs_concrete_deck`
  rules out sealed concrete on the wood deck. E-1 gets most of the benefit for retail money.
- **A mudroom or garage floor drain.** Garage has none by decision and falls to the door
  (`notes/garage_hydrant.md`); a mudroom drain on a wood deck needs a membrane pan. Not worth
  it for a mat-and-tray zone.
- **Curbless showers.** Recessed subfloor and tiled pans throughout, more grout, against the
  moulded-base, no-grout approach. See C-5.
- **Wall-hung WCs everywhere.** Best to clean, but each needs a carrier in a 2x6 or deeper
  wall and an access panel; BATH1 already has the one where it fits. Skirted one-pieces get
  ~90% of the benefit.
- **Central vacuum.** Robot vacuums plus a cordless stick cover a single-family house of
  this size; the tubing would compete with the routed MEP for joist bays.
- **Shadow-gap / flush base.** No flush base exists in the model and none is proposed: a
  reveal at the floor is a dust and mop-water channel. The painted FJ base with a
  semi-gloss top edge is easier.
- **Full gutter guards.** No evidence of heavy tree cover; outlet strainers (C-18) instead.
- **Sealing the sauna walls.** Finishes on the hot-room liner off-gas and get sticky;
  manufacturers advise against it.

---

## 5. Small fixes made in this pass

- `plan/drywall.py`: header comment said the shadow-gap tape is 8 mm COB; the placed types are
  12 mm (E4) and 10 mm (E6) per `plan/lighting_types.py`.
- `notes/interior_selections.md`: cleanability rule 1's grout formula gives **inches** per
  square foot; the units were missing (the "1.0 lineal ft/sf" example only works in inches ÷12).
- `notes/sauna_basement_wall_detail.md`: the floor bullet still described a liquid membrane
  with duckboards; added a pointer that the model is sealed concrete
  (`notes/sauna_shower_basement_detail.md`).

Not changed (flagged): `plan/products_interior.py` Marazzi MF01 source text still says "the
mudroom takes the same tile in TEXTURED"; the mudroom is LVP and `tile-floor-24` is marked
legacy in `plan/assemblies/materials.py`. Left for the owner, since the product row is kept
for "existing non-room references".
