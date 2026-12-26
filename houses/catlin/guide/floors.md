# Bearing lines and floor decks

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Main deck is wood

- `FS-M-NE` (x 18'-36', y 13'-36') is 11 7/8" open-web trusses at **16" o.c.** (TRIFORCE OJ418S published
  row, 40/25 psf, L/480; L/720 live on the order; one published web opening, pitch assumed), the 316/332
  lines doubled under the peninsula, two strongbacks. `params/main_deck.py`;
  `integrity.floor_bearing_grid`, `floor_end_bearing`; `notes/main_floor_truss_basis.md`.
- One flat basement ceiling, no movement joint, no cast sleeves; 5/8" gwb end to end. The theater
  (`RM-B-PLAY-N`) hangs on resilient channel, no ceiling boxes (`notes/theater_ceiling_acoustics.md`).
- Every joist or truss end on concrete takes an A35Z (`JoistSpec.sill_tie`); parallel walls take blocking
  stations with five A35Z (`station_ties`); `code.MN_1309_0404_wall_top`. `W-B-N2`'s top is restrained by
  `FO-M-STAIR`'s 3-ply LVL edge pack (`wall_top_edge_pack.py`).
- **The x=18' line is framed end to end** (`W-B-CS2`/`-CN2`/`-CN`, 2x6 bearing on strip footings), top
  plates **DF-L No. 2** on all five segments (SPF has no margin). **Its plates land on the joists and trusses at -11 7/8"**
  (`top=97 9/16"`, 93 1/16" studs), not on the 8'-0" seat the pours and partitions are authored to.
  The stair line at x=10' (`W-B-STR`/`STR3`/`STR3B`) is framed to the same height.
  Studs added under a point load are `Post`s with `supported_by` = `within_wall` = the wall
  (`P-B-CN-C3`, `P-B-CN-TRIM`, `P-B-STR-TRIM`; `notes/center_beams.md` §6). `FO-M-STAIR`'s east edge, `ST-B2M`'s east
  lane and `RL-M-HANDRAIL-E` are struck off `W-B-CN`'s face (x=17'-8¾").
- Floor finish: the whole main floor is Cotton Oak LVP (7 mm floating) on the subfloor, cabinets on the
  subfloor (`Material.floating` cuts base boxes out of the plank). `coated-concrete`,
  `polished-concrete`, BuildDeck (`DECK_EPS_INT` etc.) are named reverts. No tile medallions
  (`plans/TODO.md`).

## TJI 230 house-wide

TJ-4000 p.7, IUS2.37/11.88. Backing bands are cut at studs; `WallBacking.datum="finished-floor"` puts
grab courses at true AFF; `furred=True` is an out-of-plane nailer.

## Bearing lines and floor decks

- Bearing lines: west wall, x=18' centre wall, east wall; 18' spans, every storey, both materials.
- **Second storey adds x=10'-0"**: `W-S-BA-E`, `W-S-BA-E1B` carry `FO-A-HALL`'s joist cut ends
  (`structural_role=BEARING`, `INT_2X6_BRG_PLUMBING_HALF` with continuous studs; staggered would FAIL
  `structural.wet_wall_bearing`). `W-S-BD-N1B` is NONBEARING (owner).
  - **`stacks_on` is mandatory** (`integrity.stack_ambiguous`): only `W-S-BA-E1B` names `W-M-STRW`.
  - y=22'-4" to 26'-6" has no wall ever: `BM-S-BATH-E` (3-ply LVL, flush) spans it; ply count is set by
    bearing width.
- Basement fields: `FS-M-WEST`/`-MECH`/`-STAIR`/`-EAST` TJI 230 at 16"; `FS-M-NE` as above. The TJI/truss
  seam at y=13' is a doubled member, not a step.
- **`RM-M-MUDROOM`, `-MECH`, `-MUD-CLOSET` share the hall LVP plane** (+1.02559"): the bypass guide needs
  one level. `D-M-ENTRY` sits on a 1/16" membrane pan, crest 1.20" over the LVP (R311.3.1;
  `notes/exterior_door_sill_beam.md`). `RM-M-MUD-CLOSET` prints `MUD CL.` (`short_label`).
- **`W-M-STRW`'s mudroom face is open bays to 7'-0"**: oak courses and `FURN-M-STRW-BENCH`; sole plate
  KDAT (boots drip; R602.3.4 keeps a 2x plate). **No device on that face below 7'**: mudroom switches are a
  3-gang on `W-M-MUDC-E`'s east face. Bays are backed by the stair leaf (1/2" painted MDO, two hook
  rails). **The stair face is x=10'-3⅛" and `FO-S-STAIR`'s edge and `ST-M2S.start` are struck off it**
  (`notes/stair_wall_finish.md`).
- LVP tops at +1.02559" across the main floor; reducers at the main bedroom and plant room. Oak (+1½")
  runs through the second hall and linen closet, suite and studies; never to a cap edge.
  `notes/lvp_flooring.md`.

### Second floor

- `FS-S-WEST` 11 7/8" open-web **TrimJoist J12** at 16", `FS-S-EAST` TJI 230, both 11 7/8" (no joint).
  West carries nearly all service crossings through the webs (`resolve/framing/profiles.py`).
- J12 (`J12_WEB_OPENINGS`, `J12_FLOOR_SPAN` in the library): 4'-24' stock with 12" TrimEnds, 1¾" min
  bearing. **Panel pitch and 15 psf dead under tile are unconfirmed** (`notes/open_web_truss_geometry.md`).
  Bearing grid 18'-0", truss 17'-11" (`resolve/floor_ends.py`). The shared x=18' plate splits 3½"
  truss / 2" I-joist (`params/second_deck.py`). `FO-S-STAIR` trims five joist lines behind its lining.
- Truss price is a placeholder pending a quote; the borrowed I-joist span row is advisory only, the
  fabricator's table governs.
