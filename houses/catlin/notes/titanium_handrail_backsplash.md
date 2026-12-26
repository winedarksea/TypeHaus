# Titanium basement handrail and range backsplash — hand-worked basis

**House:** catlin
**Structure:** `RL-M-HANDRAIL-E`, `RL-M-HANDRAIL-W` (ST-B2M); `WP-M-KIT-BACKSPLASH` (W-M-E1).
**Written:** 2026-10-09, by hand, from the authored geometry and the resolved rail sweeps.
**Junction update:** 2026-10-13 — W-M-STRW2 removed; the W rail now stops 3 1/8" short
of its old end so a stock square return lands on W-M-STRW at the W-M-STOS2 L (owner).
**Oracle for:** the R301.5 support-spacing limit on `RAILING-INT-TI-HANDRAIL-42`
(`bracket_spacing_max = 1000 mm`), graded by `code.R301_5_handrail_support_spacing`;
reproduced by `tests/test_catlin_titanium_handrail.py`.
**Companions:** `notes/wall_backing.md` — the backing schedule this rail's blocks join.
**What is asked of the reviewer:** §4's arithmetic, and §2's fit table against the delivered
spigots.

> ⚠ **An end cap alone does not meet the code.** IRC R311.7.8.2: "Handrail ends shall be
> returned or shall terminate in newel posts or safety terminals." Every end of these rails
> RETURNS to the wall (`start_termination` / `end_termination = "wall_return"`), and the
> wall end plate is what closes the tube. `code.R311_7_8_2_handrail_ends` reads the drawn
> return.

> ⚠ **The tube is 42.0 x 37.0 mm, the fittings are for 42.4 mm tube.** Nobody stocks 42.0.
> The 0.4 mm is a field fit with a shim, set screw or tube expander (owner, 2026-11-15).
> Measure each delivered spigot and pick its row in §2's table before any epoxy is mixed.

---

## 1. Stock on hand (owner-furnished, Waltly Titanium, 2026-10)

| item | bought | used | spare |
|---|---|---|---|
| Ti alloy tube 42 OD x 2.5 wall x ~1200 | 5 | 4 (2 per rail) | 1 full tube + 4 offcuts ~260-370 mm |
| Gr 2 sheet 500 x 1000 x 0.8, teardrop hem | 5 | 2 | 3 |

Tube grade is not on the order (a bike-frame supplier, so likely Gr 9 Ti-3Al-2.5V). Ask for
the mill cert. §4 grades on Gr 2's floor, so the answer does not change the verdict.

Cut plan per rail, developed (sloped) length off the resolved RAIL1 sweep:

| rail | developed | supports (developed station) | pieces |
|---|---|---|---|
| RL-M-HANDRAIL-E | 74.1" = 1882 mm | 0 / 37.3" / 74.1" | 2 x ~941 mm, spliced at the mid bracket |
| RL-M-HANDRAIL-W | 69.4" = 1763 mm | 0 / 36.8" / 69.4" | ~935 + ~828 mm, spliced at the mid bracket |

All four returns are stock 90-degree elbows, square to the wall. Cut each rail piece to
the elbow's measured socket, not to these lengths.

Main to second (ST-M2S) needs ~4.2-4.5 m more and is NOT covered by this stock. It stays
dark steel unless more tube is ordered (same lot, so the brushed finish matches).

## 2. Fittings (stock 316 stainless for 42.4 mm tube)

Revised 2026-11-15. One US seller, Stair Warehouse (listings read 2026-11-15). The engine
carries these parts as `RAILING-INT-TI-HANDRAIL-42.wall_mount` (`plan/titanium_types.py`),
and S-602 names them.

| part | count | product | fit on 42.0 / 37.0 tube |
|---|---|---|---|
| wall bracket, cupped saddle | 2 | Adjustable Wall Rail Bracket, $52 | saddle R21.2 on R21.0 seats; bed in epoxy, take up the gap with a set screw or tape shim |
| 90-degree wall-return elbow | 4 | 90 Degree Angle Elbow 1.66", 316, $42.80 | by spigot, below |
| wall end plate (flange) | 4 | Stainless Steel Wall Termination 1.66", 316, $24 | closes the return; flange size unpublished, drawn at 70 mm |
| internal splice | 2 | Handrail Connector 1.66", 316, $17.07 | by spigot, below; bonded with their E4584 adhesive |

The seller publishes no dimensions and does not say which tube wall a spigot is made for.
The fit is set by the spigot OD, read against the Ti bore (ID 37.0):

| spigot made for | spigot OD | on the 37.0 bore | fix |
|---|---|---|---|
| 42.4 x 3.2 tube | ~36.0 | 0.5 mm radial, loose | shim plus structural epoxy, or set screws. **Preferred.** |
| 42.4 x 2.6 tube | ~37.2 | up to 0.2 mm tight | dress the spigot lightly, or open the Ti end with a tube expander |
| 42.4 x 2.0 tube | ~38.4 | 1.4 mm tight | too much to dress or expand: turn it on a lathe, or return it for a heavier-wall part |

The step at each joint is 0.2 mm a side (42.0 vs 42.4). It is cosmetic: blend it or accept
it. The stock connector retires the old fallback of a machined 36.85 x 100 mm bar, which was
the one custom part. Ti and 316 are both passive and sit close in the galvanic series, so the
pair is benign indoors. Anchors are A4/316. The brackets are accepted at the maker's spacing,
and no load rating is chased (owner rule, `product-selection-preferences`).

## 3. Mounting and backing

- **E rail (W-B-CN, framed since 2026-11-09):** returns and mid bracket fall between studs, on
  `BK-B-CN-HANDRAIL-LOW`/`-MID`/`-HIGH` (2x8 blocks); structural wood screws into the blocks.
- **W rail mid bracket** (y = 28'-8") is centred on W-M-STRW stud-005; a path vertex
  holds it there, since a bracket otherwise sits at the run's midpoint.
- **W rail top return** (y = 26'-7 1/4"): square onto W-M-STRW's stair face. Behind the
  flange are the wall's end stud and corner stud at the W-M-STOS2 L (y 26'-5 3/4" ..
  26'-8 3/4"); the 70 mm flange (y 26'-5 7/8" .. 26'-8 5/8") lands wholly on them, so no
  backing block is needed. Re-pinned 1 1/2" north on 2026-10-21, to the corner studs as the
  wall now stands; it was at 26'-5 3/4" before.
- **W rail foot return** (y = 31'-1 5/8", ~6" below the main floor) lands in the floor
  band, behind the stair plywood. W-B-STR's plates stop at the joists' underside, 11 7/8" below the floor, and
  FS-M-MECH's joist end is 2 5/8" behind the face. **Field item:** block solid between the
  joist end and the plywood there before the plywood goes on. A `WallBacking` cannot sit
  above its wall's framing.
- The W rail stops at y = 26'-7 1/4", 4 5/8" short of the upper flight's top nosing
  (26'-2 5/8"), because W-M-STRW's face ends at the L corner (owner, 2026-10-13: return
  where there is wall rather than reach into the open hall). `code.R311_7_8_handrail` still
  passes: it skips the arrival station. Read literally, R311.7.8.2 wants the rail over the
  top riser, so the AHJ may ask about this 3 1/8".

## 4. R301.5 hand-calc — 200 lb concentrated, any direction

| term | working | value |
|---|---|---|
| D, d | 42.0, 42.0 - 2 x 2.5 | 42.0, 37.0 mm |
| I | pi (42^4 - 37^4) / 64 = pi x 1,237,535 / 64 | 60,746 mm^4 |
| S | I / 21 | 2,893 mm^3 |
| P | 200 lb x 4.448 | 890 N |
| M at L = 1000 mm, simple span, load at midspan | P L / 4 | 222,400 N mm |
| stress | M / S | **76.9 MPa** |
| ratio vs Gr 2 F_y,min 275 MPa | 76.9 / 275 | **0.28** |
| deflection | P L^3 / (48 E I), E = 105 GPa | 2.9 mm |
| at the widest drawn span, 947 mm | 890 x 947 / 4 / 2893 | 72.8 MPa |

Bending governs at 0.28 on a 1000 mm span. That span is the type's `bracket_spacing_max`,
and the drawn spans are 828-947 mm. Each support (bracket or flange) sees at most 890 N.
The splice sits over a bracket, so the sleeve carries shear and a small continuity moment,
not midspan moment.

## 5. Backsplash (WP-M-KIT-BACKSPLASH)

- **Layout:** two sheets, landscape, stacked, uncut: 1000 x 1000 mm centred on the range
  (y = 372 3/8"), spanning y 352 11/16"..392 1/16".
- **Height:** 36" AFF (counter top) to 75 3/8" AFF, hemmed seam at 55 11/16" AFF.
  `offset` is wall-local (from the wall base, which is the structural floor), so the
  authored 36 15/16" is the 36" counter.
- **Hood:** APPL-M-HOOD (66"-84" AFF, 30" wide) hides the top edge across its own width.
  The sheet shows 4 3/4" past each side of the hood above 66".
- **Hood height:** 66" AFF is 30" over the cooktop, inside the install guide's 26"-36" range
  (pp.3, 5), and the flue cover (25-3/8" to 40-3/8" overall) reaches the 8'-10" ceiling.
- **North upper:** the sheet laps 1 7/8" behind FURN-M-KIT-WN2 (bottom 73 1/2"). Shim or
  notch that upper's back by the sheet's edge thickness.
- **Clearances:** KGF3's plate edge is 2 1/16" clear of the south edge, and WIN-M-KIT-E is
  clear.
- **Hood power:** `ED-M-LIVING-KHOOD` at 79" AFF, 3" south of the hood's centre line, above the
  sheet and behind the flue cover, on `CKT-RANGE-HOOD`. The hood is cord-and-plug, 120 V 2.6 A
  ([Broan BWP1 install guide](https://broan-nutone.com/getmedia/6f4c8188-12ce-4dc9-9abd-39dc732a16f0/Installation-Guide-BWP1-BWP2.pdf?ext=.pdf)
  p.4: outlet 11"-22" above the hood bottom, within 4" of centre; [catalog sheet 88078B](https://www.canadianappliance.ca/pdf/broan/ducted-hood/BWP1244SS-catalog-sheet-canada.pdf)
  gives 2.6 A).
- **Hem direction:** confirm which face the hems return to. Folded to the back, they stand
  the field ~5 mm off the wall, and the adhesive bed (MS-polymer, or a VHB stack) takes that.
- **Combustibility:** induction range, noncombustible sheet; no clearance question arises.

## 6. What is NOT graded here

- **Bracket and anchor capacity:** accepted at the maker's spacing (owner rule).
  `advisory.wall_backing_present` does not see railing supports.
- **The splice bond:** sleeve shear and bond are the epoxy maker's table.
- **Backsplash fixing:** no check reads `model.panelings`.

## Sources

- IRC 2018 (MN 1309) R301.5 Table, R311.7.1, R311.7.8.1-.3 — handrail load, projection,
  height, continuity, returns and the 1 1/2" wall space, grip size.
- ASTM B338 / B861 — titanium tube; Gr 2 F_y min 275 MPa (40 ksi); E ~105 GPa.
- EN 10217-7 / common 42.4 mm stainless handrail fittings catalogues — 42.4 x 2.0 and
  42.4 x 2.6 tube sizes.
