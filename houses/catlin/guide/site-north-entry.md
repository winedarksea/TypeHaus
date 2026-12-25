# Site, the four structures and the north entry

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Canopy on the garage truss lines

`BM-BW-RW`/`-RE` centre on
the garage's 2x6 plates (x 6'-3 3/16" / 29'-8 13/16" behind the 7/16" ZIP, 2026-11-18;
`GARAGE_PLATE_INSET_FT` reads the assemblies) with their posts, bases, piers, screen, band and
HP1 (12 3/16" off `PT-BW-PE`). ONE truss on both roofs: 23'-11 1/8" out to out, bottom chord across the full 5 1/2", SBCA standard heel 3.939" (plumb 3.689" +
1/4" butt cut) at the OUTSIDE face of bearing; ridge 139.79", eave 86.46". Canopy
overhang 1'-7 3/16" keeps one fascia line. Collector blocks 2-2x8. `roof_beam` grades the
trusses' chord bearing (0.877, governs). `D-G-SERVICE` stops at **87°** (SB-BW-BAND;
owner, 2026-11-10). The sill is oiled KDAT; metal only on the west cladding top
(`TR-BW-SCREEN-TOP`; the pierced cap retired 2026-11-20). Notes: `canopy_west_band.md` / `canopy_garage_diaphragm.md`
2026-10-31.

## Canopy headers

`BM-BW-RW`/`-RE` end flush on the outer faces of their
end posts (65¼″, no tails) on ACE6Z end caps at all four heads; one A35Z per post, on its
inboard face. The bearing run starts ¾″ in (`TRUSS_DATUM_Y_FT`) so truss 1 bears fully;
the deck edges did not move (north oversails 6⅛″, south 1⅜″). Open air at both beam ends:
8″ to the house, 5¼″ to the garage cladding. The 10-14/10-26 tails, paired AC6Z and the
beam-tail hoods are retired. West heads govern at 0.552; header bearing 0.326. Running the
beams into the garage was rejected (DESIGN-LOG). Calcs: `notes/canopy_west_band.md`
2026-10-28 amendment.

## Canopy band

SB-BW-BAND is one 6x6 per bay, exactly corner to corner,
chord → top plate, two standard open-knee KBS1Z each end on flush faces (8 total, type 1,
interpolated to 45.868°). Connector 0.751; west column 0.536; ACE6Z head 0.552 (2026-10-28). The
c = −6½″ 4x6 and the chevron are backups: note §8.

## Current north entry

`RF-BW-CANOPY` spans between two **5-1/2" x 11-7/8"
glulam** headers on four independent 6x6 KDAT gravity posts (`EAST_POST_SYSTEM = "kdat"`;
`"steel"`/`"cast"` remain graded alternatives). Every post has an `ACE6Z` end cap (both
headers end flush on their posts since 2026-10-28), one `A35Z` across the beam, and a cast-in `CBSTQ66Z-SDS2` base in
a **14"** pier (3" strap cover). The canopy braces through the tied roof diaphragm into the
garage and through `W-BW-SCREEN`, whose 2'-4 1/8" band up to the header is braced by one corner-to-corner 6x6 knee per bay, two KBS1Z per end
on both faces (`params/entry_band_brace.py`). Hand oracle: `notes/canopy_west_band.md`.

**2026-09-11: `D-G-SERVICE` is hard in the garage's SW corner** (model opening now 6'-11"..9'-7", centre
x=8'-3", three inches off `D-M-ENTRY`), the landing narrowed to its east jamb (3'-7" wide, piers
at x=6'-0"/9'-7"), `ST-G-SERVICE` stands against `W-G-W` with a
wall-mounted handrail, the stem gap under the door is closed, and
`ED-M-ENTRY-LT` lights the entry landing. Garage +30in north; bridge composite finish 0; SL-G-STEP-0,
pads, glazing and the six invented seat connectors retired; HP3 west in open yard.
**2026-10-13: `D-G-SERVICE` swings OUT, hinged west, now 32in with a frame-mounted overhead stop-only (90° then, 87° since 2026-11-10), and the
interior garage landing is gone** (R311.7.6 exception, AHJ to confirm:
`notes/garage_service_door_outswing.md`). `ST-G-SERVICE` rises straight to the threshold and
its stringers seat on the `W-G-S` stem; deck tie line 1 is two HL43HDG from `BM-BW-FE`. See
notes/north_entry_structure.md (the bearing map), notes/north_entry_piers.md (the
arithmetic) and notes/hp3_north_relocation.md.

## Site and the four structures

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
