# Site, the four structures and the north entry

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.
Live ratios: `haus engineering houses/catlin --item <id>`.

## Canopy on the garage truss lines

`BM-BW-RW`/`-RE` centre on the garage's 2x6 plates (`GARAGE_PLATE_INSET_FT` reads the assemblies),
carrying posts, bases, piers, screen, band and HP1 with them. **One truss serves both roofs**: 23'-11⅛"
out to out, bottom chord across 5½", SBCA standard heel at the outside face of bearing; ridge 139.79",
eave 86.46", overhang 1'-7 3/16" so the fascia line is one. Collector blocks 2-2x8. The trusses' chord
bearing governs (`roof_beam`). `D-G-SERVICE` stops at 87° (`SB-BW-BAND`; owner). Sill is oiled KDAT;
metal only on the west cladding top (`TR-BW-SCREEN-TOP`). `notes/canopy_west_band.md`,
`canopy_garage_diaphragm.md`.

## Canopy headers

- `BM-BW-RW`/`-RE`: **5½" x 11⅞" treated DF glulam**, 24F-V4 (`BEAM_GLULAM_TREATED_DF`; treated SYP stops
  at 5¼"), graded wet (`engineering/roof_beam_glulam.py`). Chosen for the joints: AC/ACE caps are
  published for a 5½" beam on a 6x6 (ESR-2604). Balcony beams stay SYP 24F-V5M1.
- They end flush on the outer faces of their end posts (65¼", no tails): `ACE6Z` caps at all four heads,
  one `A35Z` per post on the inboard face. The bearing run starts ¾" in so truss 1 bears fully; canopy
  `edge_overhangs` 1⅜" south, 6⅛" north.
- Open air at both beam ends (8" to house, 5¼" to garage cladding). **Do not run the beams into the
  garage** (rejected).

## Canopy band

`SB-BW-BAND` is one 6x6 per bay, corner to corner, chord to top plate, two standard open-knee KBS1Z each
end on flush faces. The c = -6½" 4x6 and the chevron are backups (`canopy_west_band.md` §8).

## Current north entry

`RF-BW-CANOPY` spans 24' between the two headers, which top out at +7'-4" (the garage plate), so the two
roofs are **one plane**; change either and they step apart.

- **Posts:** four 6x6 KDAT gravity posts (`EAST_POST_SYSTEM = "kdat"`; `"steel"`/`"cast"` stay graded
  alternatives). West pair `PT-BW-CW`/`-CNW` are the chords of `W-BW-SCREEN` in every variant. Each:
  `ACE6Z`, `A35Z`, cast-in `CBSTQ66Z-SDS2` base in a **14"** pier (3" cover); `axis="y"` puts straps on
  E/W faces, so seat beams start `SEAT_END_GAP_IN` off the columns and the LUS26-2Z hangs on an 11/32"
  notched filler (owner).
- **Lateral:** two ways, each graded at 100% of N-S shear on purpose (owner keeps the double envelope):
  across the joint into `RF-GARAGE` (six `LSTA24` `CN-BW-JOINT-*`, seven `LTP4` gable clips into
  `W-G-S`), and on the west line one `MSTA49Z` collector strap from the band into `W-G-W`, so screen
  chords, bases and piers carry no N-S. The garage joint is a **tie** (roofs move together); the only
  movement joint is at the house end.
- **Screen:** `W-BW-SCREEN` is guard, closure and declared shear panel: west 7/16" taped ZIP (the
  garage's) under `corrugated-panel-24` carries shear alone, nailed **4" at edges** (SDPWS 4.3A; read over
  its 5.44' chord-to-chord width); east is white ¾" MDO, finish only (`notes/entry_screen_mdo.md`). Its
  `alignment=face("stud-ext", offset=inch(-1.75))` keeps the corrugated in the garage plane; chord
  columns carry `within_wall`. **A panel stopping short of its collector with nothing across the band is
  INCOMPLETE** (`engineering/lateral_band.py`). `W-BW-SCREEN-SKIRT` carries the west sheet down and
  stops 1" above the pier tops (**keep that edge open**: flutes drain, bases dry). Filed on the
  `garage` storey.
- Every truss ties to its header with `H2.5ASS` at both ends. Both eaves carry the garage fascia and a
  trough falling north to `TR-G-LEADER-E`/`-W`; no south leader, no soffit.
- **Snow retention:** one ColorGard 2.0 run `CN-BW-SNOW-E-1` on the east eave, south setback 7⅝" (under
  the 8" end-cantilever limit), north 2", no west run (`notes/s5_snow_retention_review.md`,
  `notes/north_entry_structure.md` §5). Rail reactions and panel attachment are open.

### Piers, landing and stair

- **All six pier bases are `Pad`s** (crushed-stone footings carry no `cast_with`). `PD-BW-W`/`-E`/`-RE`
  are 2'-6" x 1'-6" **rectangles** (a 24" square laps `FT-B-N1..N4`), one size for all three
  (S-100 schedule height), cast in the open basement excavation. `-GW`/`-GE`/
  `-RNE` sit on the garage strip's plane, cast with the garage. `_DOWELED_PIERS` (W, E, GW, GE) take the
  dowel cage and a 12" pad that bottoms deeper to develop the #5; pad tops are held
  (`notes/north_entry_piers.md` §6). The deep east pads belong to the `"cast"` post variant only.
- **One tier of beams:** two east-west seat beams on the piers, 2x8 joists north-south,
  `BM-BW-FE` (3-ply) on the RO jamb line; nothing crosses the stem into the garage
  (`params/entry_landing_edge.py`, `notes/north_entry_structure.md`, `north_entry_piers.md`). Deck tie
  line 1 is two HL43HDG from `BM-BW-FE`.
- `D-G-SERVICE` is hard in the garage's SW corner, **32", swings out, hinged west**; no interior landing
  (R311.7.6 exception, **AHJ to confirm**: `notes/garage_service_door_outswing.md`). `ST-G-SERVICE` (KDAT)
  rises to the threshold, stringers seated on the `W-G-S` stem, rail wall-mounted on `W-G-W`; five equal
  6.564" risers off the falling slab. The stem does **not** gap under it (`W-GF-S-DR` full stem, nodes
  pinned so `SP-GF-S-HYD` keeps its host).
- **No guard on `ST-BW-ENTRY`** (walled, under 30"): `RL-BW-ENTRY` is only a R311.7.8 wall rail on `W-G-S`.
- `structural.deck_footing_size` takes a roof-only post's share (`(10 + design snow)/50`, from
  `pier_basis.landed_roof_tributaries`), and pads add their own weight and shaft net of displaced soil
  (presumptive allowable is net).

## Site and the four structures

- Four structures: house, garage (7'-2⅝" north gap, foundation to foundation), court concrete structure
  (3¼" to cladding), north-entry bridge (4' gap).
- **Soil is presumed, not measured** (`Site.soil_basis`, `plan/site.py`; no profile fallback). Every
  soil-based calc prints it; only a geotechnical investigation clears it. Provenance never changes a
  ratio.
- **Every wood-on-concrete beam seat is a drained standoff, never a sill gasket** (owner):
  `SS316-SHIM-35` packs (`CN-BW-STDF-*`, `CN-SG-STDF-*`), cast ¾" low so the pack is modelled
  (`column_heads.STANDOFF_PACK_IN`). HETA straps: trim the north entry's (`AN-BW-HETA-TRIM`), wrap the
  balcony's over the beam and never trim them (`AN-SG-HETA-TRIM`). No grout islands. The tie
  is a cast-in `HETA20Z` pair, **never `HGAM10`** (its screws can't go outdoors). `BM-BW-RW` never touches
  concrete. No IRC provision requires more; a closed-cell gasket would hold water. Backups and pour-day
  items: `notes/column_head_connector_options.md`.
- **Grade is 2'-10" below the main floor. Datum is top of joists**, not finish floor (FFE +¾"): a slab
  landing there needs an explicit `top_elevation` (`params/main_deck.py`).
- Basement storey -9'-1 7/16" independent of grade; pour exactly 8'-0", clear 8'-0 15/16" (#112).
  `code.R305_ceiling_height` derives this; `default_ceiling_height` (9') is fictional.
- Grade-dependent: garage and foundation, bridge piers, hydrant bury, court floor, nine spot elevations,
  impervious surfaces. `SITE_GRADE` (`params/foundations.py`) repeats as a literal in `plan/site.py`;
  `plan/manifest.py` asserts they agree.

### Garage

- **The `garage` storey datum (-1'-0") is not its floor**: walls bear on the ICF stem at
  `GARAGE_STEM_REVEAL` (1'-10") above grade; the slab pours at grade with absolute `top_elevation`.
  Heights come from `resolve/room_floor.py` (`test_garage_overhead_door_opens_from_the_slab_at_grade`).
- `SL-G-FLOOR` falls 1/8"/ft north to the overhead door (#138): 3½" pour, -2'-10" at the door.
- `D-G-OVERHEAD` has the plan's only negative `sill_height`; the stem gaps there and there is **no grade
  beam**. The open U is why every `W-GF-*` names `interior_room="RM-GARAGE"`. Its header is a 2-ply 14"
  LVL; `D-G-SERVICE`'s is three 2x4s on edge, all the 3 1/2" under the plates takes
  (`integrity.header_under_plate`). Plates are
  8'-4".
- `Stair.floor_opening` is optional, but slabs instead of a `Stair` draw no riser or handrail finding.
- **ICF stem and wood wall are coplanar outside** (`GARAGE_Y_SOUTH`/`NORTH`): walls align `sheathing-ext`,
  stem `concrete-ext` + EPS. A sheathing swap is also an alignment edit. **Never fix alignment by moving
  stem nodes** (`stacking._axis_match`'s ½" drops the stack). `FT-GF-*` follow via
  `Footing.center_on="wall"`.
- **The sill is a 2x8 PT flush with the studs' outside** (72% on the 6" core; 2x6 fails
  `structural.sill_bearing_on_core`), a 1¾" inside ledge under PVC flashing (never aluminium). Outside
  ESR-2555: ½" cast-in bolts with 3x3 washers (S-103).
- **No STHD** (owner; the strap would need an undrawn jog). BWHD-SW and BWHD-S-DR are **HTT4 on the end
  stud over cast-in SSTB16** (`structural.anchor_rod_hold_down`, `notes/sthd_esr2920.md`): move a panel
  end and its rod moves too.

## Floors that dish

`RM-B-SAUNA`'s floor dishes 1/8"/ft to `FX-B-SAUNA-FD` (#148), a level rim flush with the gym, dish only
in the east aisle (x 179¼"..203½", y 21"..90¾"); `FT-B-S2`/`FT-B-CS` strips stay level and the decks
stand on the rim (`notes/sauna_shower_basement_detail.md`).
