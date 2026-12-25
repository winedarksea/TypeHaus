# Bearing lines and floor decks

House facts that must stay true. Reasons and rejected options: `DESIGN-LOG.md`, same section titles.

## Main deck is wood

`SL-M-DECK` is `FS-M-NE`, 11 7/8" open-web
trusses at 16" o.c. (TRIFORCE OJ418S published row, 40/25 psf L/480, the 316/332 lines doubled under the peninsula, two strongbacks; amended 2026-11-02), and `W-B-CS2`/`-CN2`/`-CN`
are framed 2x6 bearing walls; one flat basement ceiling, no movement joint, no cast sleeves.
Every joist/truss (or trimmer) end on a concrete wall takes an A35Z (`JoistSpec.sill_tie`; ends closer than a tie's slot, a sistered pack or a seam, are one pack, one on each outer face; a tie on framing is UNKNOWN) and the parallel
walls take blocking stations with five derived A35Z each (`JoistSpec.station_ties`), graded by `code.MN_1309_0404_wall_top`; the
x=18' line has DF-L top plates (`notes/main_floor_truss_basis.md` §4-§5). The main floor is Cotton Oak
LVP (7 mm, floating) on the subfloor throughout, cabinets on the subfloor; the theater ceiling
is on resilient channel. No tile medallions (review in `plans/TODO.md`).

## TJI 230 house-wide

(floors on TJ-4000 p.7, IUS2.37/11.88). Backing bands are cut at the
studs; `WallBacking.datum="finished-floor"` puts grab courses at true AFF; `furred=True` is an
out-of-plane nailer; a band goes on its body's face.

## Bearing lines and floor decks

- Bearing lines: west wall, center N-S wall (x=18'), east wall; 18' spans E-W, on every
  storey and in both materials.
- **Second storey has a fourth bearing line, x=10'-0".** `W-S-BA-E`, `W-S-BA-E1B` carry
  `FO-A-HALL`'s attic joist cut ends: `structural_role=BEARING` and
  `INT_2X6_BRG_PLUMBING_HALF` (continuous studs, not staggered — `structural.wet_wall_bearing`
  FAILs a staggered BEARING wall). Thickness unchanged (6.52"): no face/area moved,
  `FX-S-BATH1-LAV.wall_ref` untouched. `W-S-BD-N1B` (y=26'-6") is NONBEARING since
  2026-11-06 (owner): `D-S-BATH1` takes the R602.7.4 flat head and sits 11 1/2" off N-S-V2,
  its east king butting W-S-BA-E1B's corner, which keeps the L under `BM-S-BATH-E`.
  - `stacks_on` is MANDATORY: `W-M-STRW` has two collinear upper candidates (`W-S-BA-E`,
    `W-S-BA-E1B`) and `integrity.stack_ambiguous` is a hard ERROR without one. Only
    `W-S-BA-E1B` names `W-M-STRW` — do not also point `W-S-BA-E` at it, only one upper wall
    may claim a lower wall.
  - y=22'-4" to 26'-6" on this line has no wall and never can (the hall stub mouth to
    `D-S-BATH1`); `BM-S-BATH-E` spans it, `3-1.75x11.875 LVL` flush (`top_elevation=ft(20)`).
    Ply count (3, matching `BM-S-HALL`) is set by bearing WIDTH so the 4.77" attic partition
    doesn't overhang, not by bending demand (→ DESIGN-LOG.md, "Bearing lines and floor decks").
- **Basement ceiling: ONE FLAT BEARING SEAT at -13 7/16", ONE DEPTH, ALL WOOD (decision #112,
  2026-11-01).** `FS-M-WEST`, `FS-M-MECH`, `FS-M-STAIR` (x 0'-18') and `FS-M-EAST` (x 18'-36',
  y 0'-12'-9") are 11 7/8" TJI 230 at 16" o.c. (TJ-4000 p.7 via `FloorSystem.published_span`,
  IUS2.37/11.88 hangers). `FS-M-NE` (x 18'-36', y 13'-36', where `SL-M-DECK` was) is 11 7/8"
  open-web floor trusses at **16" o.c. on TRIFORCE's published OJ418S row** (40 psf live / 25 dead,
  L/480, 18'-0"; `TRIFORCE_OJ418S_FLOOR_SPAN`, L/720 live on the order), with TRIFORCE's one published web
  opening (a 7 1/4" round, `TRIFORCE_OJ_WEB_OPENINGS`; the Warren pitch is assumed). 18 trusses (y 156..396 on 16", then 408/420) and the north edge an LSL rim at 432, so the N1 bays stay 12"; the 316 and 332
  lines are doubled under the peninsula boxes (each pack end takes two A35Z, one an outer face), and two 2x6 `Strongback`s (x 317.75"/330.25", TRIFORCE pp. 20-22)
  are cut at stations 180/196/292/414 where lanes cross (`notes/main_floor_truss_basis.md` §3). Constants live in
  `params/main_deck.py`; `integrity.floor_bearing_grid` and `floor_end_bearing` hold the grid.
  - **The x=18' line is framed end to end.** `W-B-CS2`/`-CN2`/`-CN` are 2x6 bearing walls on their
    old strip footings (`params/foundations._FRAMED_WALLS`); the plate splits 3 1/2" truss / 2" TJI
    (`end_bearing`), as on the second floor. `W-B-CN`'s stair face is plain 1/2" gypsum on the studs since 2026-11-09, x=17'-8 3/4", the
    plane `W-M-C5` and `FO-S-STAIR` hold above: `FO-M-STAIR`'s east edge, `ST-B2M`'s east lane and
    `RL-M-HANDRAIL-E` are struck off it (`BK-B-CN-HANDRAIL-*` back that rail). **Top plates are DF-L No. 2** (`top_plate_material_ref="df-l-no2"`; SPF Fc⊥ reads d/c
    0.98 with no margin, DF-L 0.66) on all five segments: `INT_2X6_BRG_HALF_DFL` (`-CS3`/`-CS2`/`-CN2`/`-CN`),
    `SAUNA_LINER_INT_2X6_BRG` (`-CS`). The sole plate is
    the PT SYP sill already. Same stud grid (basis note §5).
  - **Wall-top restraint (Minn. R. 1309.0404, `code.MN_1309_0404_wall_top`).** Table R404.1(1),
    8' wall, GM: 400 plf. Perpendicular fields (`FS-M-NE`/`-EAST`/`-WEST`/`-MECH`) name
    `sill_tie="A35Z"`: one per end on the concrete walls, 533 lb a truss (16" o.c.) against 538 (SPF ×0.86,
    C_D 0.9), 533 lb a TJI against 563 (onto the LSL rim, ×0.90). The x=18' plate ends are
    toe-nailed again (no net uplift). Parallel walls `W-B-N1`/`-N3`/`-N4`/`-S1`/`-S4` take
    blocking stations (first three spaces, ≤72") with five A35Z each, derived beside the block
    (`JoistSpec.station_ties=5`; a tie never lies on framing; `FO-M-ERV-OA`'s north pack stands on the N3/N4 sill, so it stops 3" past its header, `resolve/floor_opening_packs.py`);
    a MASA is added at each with none within 8" (`joints/sills._snap_to_blocking`). **`W-B-N2`'s top**
    is restrained by `FO-M-STAIR`'s edge pack, 3 LVL plies spanning flat under R404.1(1)'s 400 plf
    (fb 0.86), screwed SDW22 and tied with A35Z/SD9112 (end ties 0.98), graded in
    `code.MN_1309_0404_wall_top` (`checks/code/residential/wall_top_edge_pack.py`, 2026-11-23). Basis note §4.
  - Ceiling is 5/8" gypsum end to end, ONE plane: the TJI/truss seam at y=13' is a doubled member,
    not a step, and `RM-B-GYM` resolves one ceiling. `RM-B-PLAY-N` (the theater) hangs its board on
    resilient channel at 24" o.c. (`CR-PLAY-CEIL-RC`, `notes/theater_ceiling_acoustics.md`): 1"
    Type S into the channel only, 1/4" caulked perimeter, no ceiling boxes.
  - BuildDeck is a named revert: `DECK_EPS_INT`, `eps-deck-form`, `DECK_CAP_MIX` and their price
    rows at 0 (`DESIGN-LOG.md`, "Main deck goes wood").
  - Floor finish: the whole main floor is Karndean Cotton Oak AKP-RL38 LVP (7.0 mm, floating)
    on the 3/4" subfloor, no zones (decision #112; the coated cap and `SL-M-DECK` are gone, and
    `coated-concrete`/`polished-concrete` stay as named reverts). `Material.floating` cuts fixed
    base cabinets' boxes (less the 3" kick) out of the plank.
  - `RM-M-MUDROOM` + its closets (`RM-M-MECH`, `RM-M-MUD-CLOSET`) share the hall LVP
    plane at +1.02559". Their doors open into the mudroom, and the bypass guide at
    `D-M-MUDC` needs one level field. The exterior `D-M-ENTRY` has the catalog ZAI5625FN on a
    1/16" membrane pan, crest 1.20" over the LVP, 1.45" with 1/4" (R311.3.1; 2026-11-18,
    `notes/exterior_door_sill_beam.md` §6). `RM-M-MUD-CLOSET` prints as `MUD CL.`
    (`Room.short_label`, used only where the full name finds no clear spot).
  - **`W-M-STRW`'s mudroom face is open bays to 7'-0"** (2026-10-14): three flat
    `oak-8q` red-oak courses (bench support 15"-16 1/2", a 6' shelf, the 7' cap under the
    gypsum) and `FURN-M-STRW-BENCH`, a notched red-oak 2x10 seated on the support course, 3 3/4"
    proud. Its sole plate is KDAT (`FramingSpec.sole_plate_material_ref`): boots drip on it,
    and LVP butts it, because R602.3.4 keeps a nominal 2x plate on a bearing wall. No device
    may go on that face below 7'; the mudroom switches are a 3-gang plate on the east
    face of `W-M-MUDC-E`, clear of the open entry leaf. The mechanical door wall lays out
    west to east; the mudroom closet door wall lays out east to west. This keeps their
    shifted openings on the stud module.
    The bays are backed by the stair leaf, **1/2" MDO painted white on both faces**
    (2026-10-23), with two painted poplar 1x4 hook rails on its back at 42"/60" AFF
    (`BK-M-STRW-HOOK-*`; the low one stops short of `REG-M-XFER-MUD`'s bay). **The stair face
    is x=10'-3 1/8", and `FO-S-STAIR`'s west edge and `ST-M2S.start` are struck off it**:
    change the leaf thickness and move both, or the opening edge reads as unsupported
    (`notes/stair_wall_finish.md`).
  - LVP tops at +1.02559" (3/4" + 7 mm) across the main floor; no cap edge remains. The main
    bedroom entry and second-storey plant room retain reducers. Oak +1 1/2"
    now runs through the second hall and linen closet as well as the suite and studies;
    never extend it to a cap edge. Plank notes: `notes/lvp_flooring.md`
    (`notes/mixed_deck_movement_joint.md` is retired).
- **Second floor's deck is mixed for services, not material.** `FS-S-WEST` (x 0'-18') is
  11 7/8" open-web trimmable floor trusses at 16" o.c.; `FS-S-EAST` (x 18'-36') is 11 7/8"
  TJI 230. West carries nearly every 2nd-floor service crossing (both drain stacks, 4
  supply risers, radon/plumbing chase, hydrant distribution, data conduits) through the
  webs (8 7/8" clear opening, `resolve/framing/profiles.py::open_web_opening_m`) rather than
  boring/soffiting/chasing. Both fields stay 11 7/8" deliberately, so the split needs no
  movement joint or finish break.
  - **FS-S-WEST is TrimJoist J12** (`J12_WEB_OPENINGS`, `J12_FLOOR_SPAN` in the library's `joists.py`):
    stock 4'-24' in 2' steps with a 12" OSB TrimEnd each end, 1 3/4" minimum bearing, D = 5" round,
    R1 8x16 in an 18" chase at the STOCK centreline, R2 4x9. Panel pitch is NOT published: 24"
    Warren is assumed (`panel_pitch_assumed`) until TrimJoist's shop layout, and
    `resolve/open_web.py` derives each truss's `OpenWebShape` (TrimEnds, chase, pockets;
    `notes/open_web_truss_geometry.md`). The 15 psf dead column needs TrimJoist's confirmation where
    tile sits on this half. Bearing grid is 18'-0" but the truss is 17'-11" (`resolve/floor_ends.py`),
    clear span 17'-3¼"; 216" stock trimmed 1" covers it. The shared x=18' plate splits 3½" to the
    truss / 2" to the I-joist (`params/second_deck.py`, also holds the shared depth constant
    `params/main_deck.py` imports); both clear the 1 3/4" minimum, and the truss's published reaction
    rises with its seat (`integrity.floor_end_bearing` grades this). `FO-S-STAIR` clips five joist
    lines in the west half to 10'-0 3/4" (behind its 5/8" gypsum lining): 12' stock trimmed 11 5/8" an
    end, inside the 12" limit; a sixth is headed off again at `FO-S-ERV-CHASE`.
  - Truss price row in `prices.toml` is a placeholder pending a fabricator quote; the
    borrowed I-joist span-table row (`checks/structural/checks.py::_IJOIST_SPAN_FT`) is
    advisory only at 18'-0" — the fabricator's table governs.
