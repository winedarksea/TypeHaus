# Type:Haus starter house — agent guide

This directory **is the state**: the house is defined by the editable plan source under
`plan/`. Edit that source; never edit `out/` (generated). Read `brief.md` (intent) **and**
`preferences.toml` (targets) before proposing any design.

## Project map
- `plan/manifest.py` — plain-Python assembler (NOT editable); wires the modules into `PLAN`.
- `plan/storeys/*.py` — `# haus: editable` element files (Nodes, Walls, Openings, Rooms, Floor).
- `plan/assemblies.py`, `plan/site.py` — editable library + site.
- `plan/window_types.py` — the windows: Aluplast Ideal 4000 types, sizes and maker's deductions (NOT editable).
- `plan/court.py` — the sunken patio off the basement window: walls, stair, gate, walk legs.
- `plan/landscape.py` — the two rain gardens, their planting beds, the front-door shrubs and the patio's dogwoods.
- `brief.md` / `preferences.toml` — intent / machine-read thresholds.
- `out/` — generated (model.json, IFC, sheets, render snapshots). **Never hand-edit.**

## Editable-dialect rules (the grammar the linter enforces)
- Only imports from `typehaus.*` / `library.*`, named constants, and **constructor calls
  with keyword args**. No loops, conditionals, math, f-strings, or comprehensions — move
  parametric logic into a `params/` module (create one).
- Every element carries a `uid=` (immutable identity) and a `tag=` (human name). If you add
  an element without a uid, run `haus fmt` to mint one. Never change an existing `uid`.
- All dimensions go through quantity constructors (`ft(12, 6)`, `inch(5.5)`) — never bare
  floats.

Engine traps any house hits: `docs/authoring-traps.md` in the Type:Haus repository.

## The loop: edit → build → check → *look* → fix
```
haus build .            # -> out/model.json (+ IFC when ifcopenshell present)
haus check .            # integrity / code / structural findings
haus render --view plan # -> out/render/plan_*.png  — LOOK at what you made
haus ls --summary       # compact whole-plan digest to re-orient a fresh session
```
After any spatial edit, **render and look** — spatial judgment ("the hallway is awkward")
joins the text findings. After assembly edits, `haus explain <ASM> --card`.

## Held to a clean report

`haus check .` exits 0: no FAIL. `haus check . --no-suppress` shows exactly one,
`code.site_parcel_is_surveyed`. It is suppressed in `preferences.toml` because the template
ships a placeholder parcel; a house made from it replaces the ring with its certified survey
and deletes that line. The only other entries accept two 30" windows over the house's own cap. Suppress nothing else. A new red is a real finding: fix the plan or the
check, never silence it.

- **Transitions.** The manifest imports `library/transitions/generic.py`'s
  `GENERIC_TRANSITIONS`, an opt-in catalog. It declares every
  junction between the library assemblies here: the rim band, the openings, the wall to the
  foundation, the wall to the roof, and the overframed dormer's opening and eave. It stars
  the ones a permit set details. A house that changes assemblies authors its own rows.
- **Electrical** is the smallest honest set:
  - one basement panel and the NEC 210.11 circuits;
  - a light and a switch in each room 210.70 names, with three-way stair lights (R303.7);
  - NEC 210.52 receptacles; a lampholder at the attic hatch (`plan/electrical_upper.py`);
  - lights are library classes (`plan/lighting_types.py`), gridded to meet
    `advisory.room_illuminance` and centred elsewhere (`notes/starter_basis.md` §12);
  - ED-RADON-FAN-JB in the attic (Minn. R. 1303.2402 subp. 6).
- **Hand-worked numbers** are in `notes/starter_basis.md`, one section per lane: stairs,
  rooms and windows, the truss roof and attic, the dormer, foundation, bracing, ventilation,
  makeup air, ducts, DWV and radon, water, electrical, acoustics, exterior steps and gutters.
  `notes/p0_reads.md` holds the code and maker reads. Re-work a section when you change what
  it reads.

## The roof is a supplier's trusses

RF-MAIN is `HOUSE_ROOF_TRUSS_VENTED` (8:12 raised heel, R-60 cellulose, vented soffit and
ridge). The trusses are an order, not a calculation: `specified_reactions` and the S-001
truss criteria carry what the supplier designs to, and uplift is the engine's R802.11 read.
The dormer DM-S is overframed on the deck (`Dormer.framing="overframed"`): the trusses run
unbroken, the roofing takes the hole, and its load is a truss-order row. It is cold, so it
is outside the envelope.

## P6 mechanicals: placed and routed

`plan/mep_equipment.py` holds the dual-fuel furnace with its coil, the side-return box, the heat
pump water heater (`EQ-B-WH`), the ERV, the heat pump on four legs on its pad, and the vent
terminals. `plan/placeables.py` holds fixtures and appliances, and `plan/mep_types.py` their types.
Routes: `plan/plumbing.py` (DWV), `plan/mep.py` (radon), `plan/supply.py`, `plan/gas.py` (the furnace only),
`plan/furnace_vent.py` (the furnace's 2" PVC flue and intake, port to terminal, decision 179),
`plan/ducts.py` (furnace supply and return, the one `DuctStandard`), `plan/ducts_erv.py` and
`plan/lineset.py`.
- **DWV:** 3" collectors run in FS-MAIN's 240-256" joist bay to one stack at (246,218), then a 4"
  building drain south. The laundry takes a 2" standpipe; its 2" vent crosses the attic (in the
  cellulose, truss drawings to confirm) onto VR-STACK, the one plumbing roof pipe, 4" at the top.
  A basement 3/4 bath is roughed in, drains and a capped vent (`ROUGH_*` in `plan/plumbing.py`, §10).
  Showers take curtains, so the shower-door rule is N/A.
- **Radon:** the riser climbs from the north-wall sump lid diagonally through I-joist webs, then up
  W-131/W-255. Its fan sits in the vented attic, outside the envelope.
- **Ducts:** the furnace supply and the 4" ERV feed rise to the primary in one corner chase,
  `SF-M-PRI-CHASE`, between D-108 and the fridge. The other upper rooms take wall stacks.
- **ERV:** fresh air runs through a 6-port manifold to home-run radials for the bedrooms, study and
  flex. It extracts from the three baths, the laundry and a kitchen pickup; no bath has its own fan.
- **Furnace vent:** both 2" PVC pipes rise off the cabinet top, run west under the ceiling, then
  through FS-MAIN's webs and out the west rim at y=3'-5"/2'-4 3/4", and turn up outside
  (IOG-2029A Fig. 19): 24/27 ft and 7/8 elbows against Table 4's 45/40 ft, 1/4"/ft back to the
  furnace, the flue's outdoor leg in 1/2" foam (`notes/starter_basis.md` §19). Keep them off the
  south wall: the court is there. The coil sits flush with the furnace rear to clear the stubs.
- **Hoods:** the range hood vents out a main-floor wall through a `plan/exhaust.py` hood. The dryer
  is a ventless heat pump (`APPL-DRYER-HP`): no duct, cap or makeup path.
- **Open UNKNOWNs a template keeps:** no Manual J/D per-register `design_cfm`, schematic lineset
  ports, the primary's transfer grilles, and the six shower valve inlets until a valve is chosen
  (UNKNOWN is attention, not a red). The other water stubs are this house's setout, exact
  (`plan/mep_types.py`); move a drawn end with its port.

## The basement is built to be finished later

The main house carries every service: ducts at 6'-6" or higher (Minn. R. 1309.0305 allows 6'-4" in an
altered basement), a small supply to each future room, a capped return and a capped ERV radial
(`DuctRun.end_capped`), and the bath rough-in. The variant `finished-basement` adds only finish:
`plan/storeys/basement_finish.py` (walls, doors, rooms, furniture) laid on by `plan/finish.py`,
which re-rooms whatever names RM-Basement. Look at it with `haus check . --variant finished-basement`
and `haus render . --view plan --variant finished-basement`.
- It keeps three FAILs, all one cause: a fifth bedroom needs 145 cfm and the ERV gives 140. The owner
  resolves it when finishing. Do not suppress them.
- The bedroom wall is at x=11'-4", under W-120: Child S's and the study's duct stacks stand in it. The
  water heater, the main shutoff and the return box stay east of it.
- The bath (`plan/storeys/basement_bath.py`) stands on the rough-in, behind the wall under W-131 that
  hides the soil stack. The sump and the ERV fix its north wall. Storage is entered from the bedroom.
- Move a basement duct, pipe or light and check the variant too.

## The kitchen

`plan/kitchen.py` (placements) and `plan/kitchen_types.py` (types, products): a U of IKEA SEKTION
complete sets with laminate tops, a 16 ga drop-in sink and no island (decisions 181 and 185,
`notes/starter_basis.md` §20). A cabinet set omits its rail, legs, toe kick and pulls, so
`_parts` adds them. The range hood goes straight out W-103K's x=358-374 bay; WIN-108 and that
cap must stay 3' apart. A carousel base and a diagonal upper fill each corner; L-shaped tops are
hosted on the carousels. The sink states its own mount (26", borne by the top): a type's wall
height is never inherited, and `integrity.placeable_mount` FAILs a body that leaves it out.

## The garage is a storey beside main

The attached two-car garage (decision 171) is storey `garage` (`level="main"`, datum -1'-1 3/8",
the stem top, level with the house pour so the siding courses run through): `plan/storeys/garage.py` and `garage_foundation.py`. On main, the house's deck,
envelope and member checks would read it as house. Its walls reuse the dormer's cold
`DORMER_WALL_2X4_ZIP_VINYL`; W-1G-W and W-1G-WS (split under the ridge) are a
`role="lining"` skin, 1/2" gypsum on W-102's garage face to the RF-GARAGE deck (R302.6), holed
at D-108 by derivation; D-108 swings in, so its three risers climb straight to the sill with no landing (R311.7.6), 22" into the bay; D-108 is solid core and self-closing. SL-G-FLOOR falls
1/8"/ft to the doors (R309.1). The stems step down to bear under EX-HOUSE's 1:1 cut
(`plan/earthwork.py`), and drop under the slab at each overhead door. AL-Kitchen-CO is the
R315.2.1 alarm. Where the garage meets the house (decision 174) is derived: the siding stops
over the garage roofing, flashing and the snow drift follow, and the 9' door headers read a
published row (`notes/garage_reads.md`). The front is Method CS-G with no corner return at the house, so
its house end takes an HTT4 over a cast SSTB16 (decision 197); the door wall is
`GARAGE_DOOR_WALL_2X4_ZIP_VINYL`. Open: the stone under SL-G-FLOOR is deeper than
R506.2.1's 24", so it waits on the building official (`BackfillZone.approval`).

## Two rain gardens take the roof

`RG-FRONT` (between the walk and the drive) and `RG-BACK` each hold 1" of rain off one house and
one garage leader, 9" deep, in the native soil (decision 189, `notes/rain_gardens.md`: sizing,
planting plan, swaps, care). The house's leaders are `DS-SE` and `DS-NE`; both of the garage's
stand at its house end. At the back, `DS-NE` joins `DS-G-NW`'s pipe (`discharge_ref` names that
leader), so only `DS-G-NW` is in `RG-BACK`'s `inlet_refs`. Neither basin can shrink at 1". Before moving one, re-read the service lines in
`plan/site.py`: they end where the house takes them. Plant types come from `library/plants.py`; a
bed's tag must not extend another's. Move a bed and the note's table moves with it. Open UNKNOWNs:
the soil test for both, and the front's 9' to the street line.

## The sunken patio is a window well

`WW-B-EGRESS` in `plan/court.py` is a `cast_concrete` `WindowWell` (decision 191,
`notes/starter_basis.md` §18), poured with W-B-S. Do not author its walls as `Wall`s.
`structural.cast_well_wall` reads it against Minn. R. 1309.0404 Table R404.1.1(6), 10" walls: keep the slab, its
openings 8" off the walls, the bars at the **soil** face, and no wall longer than 2x its height.
Its note f (2,000 psf) rests on the owner's assumption, `Site.cast_well_soil_bearing_psf`; a soils
report replaces it. The floor is as low as the table, the stock stringers and frost allow; the window stays
put (§18). Keep clear: 36" in front of the window,
the sash's inward sweep over `FU-B-STEPS` (loose furniture, `plan/basement_types.py`), and vents,
duct terminals and buried lines off the patio. The gate never locks. The old covered
block well is `BLOCK_WELL_STANDARD` in the library.

## Windows are inward tilt-turns

Aluplast Ideal 4000 (`plan/window_types.py`, `notes/starter_basis.md` §2). An escape window opens its unit
less 152 mm x 130 mm: a 27 1/2" rough opening clears 20.98", so never narrow one, and 27 1/2" is the
bearing limit (`[framing]`). Every braced panel edge beside a window sits on its rough opening
(`plan/braced_walls.py`): move both. Nothing taller than the sill stands in a sash's inward sweep, which
no check reads: the flex bed is 32" high at most under WIN-103. WIN-110 is fixed. Open with the
supplier: the written 20" clear opening and the NFRC number.

## Windows are drywall-wrapped

Every window in a gypsum wall takes painted drywall returns on its jambs, head and sill, with
corner bead at the room edge and an L-bead at the frame (decision 176). It is the default;
nothing is authored. For a wood or stone sill, author a `WindowStool` naming the window and the
sill board gives way to it. `drywall_returns=False` on a `Window` drops the returns.

## Vinyl trims itself from the siding's kit

The wall is `HOUSE_WALL_2X6_ISS_VINYL`: unfaced batts behind a smart Class II membrane
(Intello Plus, the Minn. R. 1309.0702 retarder; the monthly Glaser gate reads it), ZIP-R
insulated sheathing, vinyl nailed through the foam. Bracing reads ZIP-R as Method WSP, so
`plan/braced_walls.py` authors `method="WSP"` on every panel. `variants.toml` carries the
familiar walls for `haus variants compare`, and `finished-basement` (below). `plan/siding_selection.py` swaps the vinyl rows for
Monogram XL D4 20' in Colonial White carrying `VINYL_LINEAL_KIT` (`notes/vinyl_siding.md`):
a 3-1/2" lineal frames every window and door (starter strip under it, undersill in the sill),
6" SuperCorners, metal starter, roof-line J; soffit and coil match the siding. Change the
siding and the trim follows. A device on the siding stands on the `PenetrationStandard`'s
`lap_mount_block`, clear of the lineals (`integrity.wall_penetration_closure`).

The child closets' `D-209`/`D-210` are 60" bypass pairs on the library's Johnson 138F set
(138F602D): RO 61" (2W - 1" plus jambs), offsets 17 1/2" so they stay centred. `swing` names the
bedroom side, which the front leaf and the pulls face (south at `D-209`, north at `D-210`).

## Command crib
`haus new <dir>` · `haus serve . --open` (the app; shows the error when the house does not build) · `haus build` · `haus check` ·
`haus render` · `haus print` (DXF/PDF) · `haus diff <ext.ifc>` · `haus fmt` · `haus ls`.

## Skills
- `/add-room` — add nodes + walls + a room claim, then build + check + render.
- `/import-review` — walk an architect's IFC diff, accept/reject changes into plan source.
