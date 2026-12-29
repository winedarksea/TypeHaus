# The block load, component by component

**House:** catlin
**Structure:** the whole thermal envelope — every wall, roof, slab, window and door
`estimate_block_load` sums, plus the two air-side terms.
**Written:** 2026-09-18, by hand, against the arithmetic the engine had been doing since
M5 WP5.3.
**Oracle for:** `checks/building_science/ground.py` (§§1–3), the grade split in
`checks/building_science/energy_load.py` and
`resolve/site_earth.strip_grade_elevation_m` (§4), the raked-wall area (§5) and the air side
(§6). Reproduced by `tests/test_energy_ground.py` and
`tests/test_energy_envelope_scope.py`.
**Companions:** `notes/room_heat_loss_baths.md` (the same load, scoped to one room, and its
§4 moved with this pass); `notes/heat_pump_turndown.md` (what this load is then sized
against).
**What is asked of the reviewer:** nothing is deferred here and no seal is wanted — this is
a *calculation* note, not an engineering one. What it asks is that the eight figures in §7
be read as eight figures. **The total was right to 1% before any of this and every one of
its parts was wrong**, in both directions, by 0.5–2.0 kBtu/h.

> ⚠ **THIS IS NOT A MANUAL J.** It carries no hourly solar, no shading, no internal gains,
> no latent load and no duct losses, and its cooling term is a single all-orientations-peak
> window gain that overstates the glass by about 1.6×. What it *is* is every term written
> down where a reviewer can see which one is wrong. Sizing equipment off §7's heating figure
> is defensible; sizing a compressor off its cooling figure is not, and
> `mep.cooling_capacity` says so in every message it prints.

---

## 1. The ground design temperature is derived, and it checks itself

`Site.soil_temp_f` is 47.0 °F and `plan/site.py` says where that came from: the annual mean
of the twelve MSP 1991–2020 monthly TAVG normals, hand-computed and rounded. The twelve
normals are authored on the same object, so the engine can do the same sum:

```
(16.2 + 20.6 + 33.3 + 47.1 + 59.5 + 69.7 + 74.3 + 71.8 + 63.5 + 49.5 + 34.8 + 22.0) / 12
  = 562.3 / 12
  = 46.858 °F
```

Which rounds to 47. **That agreement is free and it is a real check**: two independent
statements of the same fact, one authored by hand and one derived, and the engine now names
a disagreement over 1 °F instead of letting one of them be wrong quietly.

But 47 °F is the **annual mean**, and the block load charged every below-grade surface
against it — a 23 °F ΔT at a 99% heating hour. The ground surface does not sit at its annual
mean in January. It swings about it, and ASHRAE Fundamentals Ch. 18 Fig. 13 publishes the
amplitude: **22 °F** for the North Central US, now authored as
`Site.ground_surface_amplitude_f` beside `ground_snow_load_psf`, which is the same class of
fact.

```
T_ground,design  = 46.858 − 22 = 24.858 °F   ->  heating ΔT = 70 − 24.86 = 45.14 °F
T_ground,summer  = 46.858 + 22 = 68.858 °F   ->  cooling ΔT = max(0, 68.86 − 75) = 0
```

**45 °F, not 23.** Nearly a factor of two on every below-grade surface in the house. And the
cooling side lands honestly at zero rather than at the 20 °F an air ΔT would have charged a
basement in July.

## 2. A basement wall's conductance falls with depth (Latta & Boileau)

Heat leaving a basement wall at depth *z* does not go straight out. It runs up through the
soil to the ground surface, and that path is about `π z / 2` long. So the conductance at
depth *z* is the assembly in series with that soil path:

```
U(z) = 1 / (R_assembly + π z / (2 k))        k_soil = 0.8 Btu/h·ft·°F
```

Averaged over the buried depth *D*, in closed form:

```
U_avg = (1 / D) ∫₀ᴰ dz / (R + π z / 2k)
      = (2 k / π D) · ln(1 + π D / (2 k R))
```

**Worked for `W-B-E1`**, R-21.8, buried 6.12 ft below its local grade (§4):

```
π D / (2 k)       = 3.14159 × 6.12 / 1.6      = 12.018
1 + 12.018 / 21.8                             = 1.5513
ln(1.5513)                                    = 0.43904
2 k / (π D)       = 1.6 / (3.14159 × 6.12)    = 0.083205
U_avg             = 0.083205 × 0.43904        = 0.03653 Btu/h·ft²·°F
R_eff             = 1 / 0.03653               = 27.4
```

**R-27.4, not R-21.8** — the soil adds R-5.6 on this wall. Two sanity gates on the algebra,
because both were live errors in drafts of it:

* Dropping the π (using `z / 2k`) gives `U_avg = 0.04226`, R-23.7. Too small a change to
  notice by eye, which is exactly why it is written down.
* Putting the π in the wrong place — `π / (2 k z)` rather than `π z / (2 k)` — gives R-76,
  which is absurd and is the form to watch for.

The house's own numbers, from the resolved model:

| wall | R | buried | U_avg | R_eff |
|---|---|---|---|---|
| `W-B-E1`, `W-B-E2` | 21.8 | 6.12 ft | 0.0365 | 27.4 |
| `W-B-N1`, `W-B-S1`, `W-B-W1`, `W-B-W2` | 21.5 | 6.12 ft | 0.0370 | 27.0 |
| `W-B-N3`, `W-B-S4` | 21.5 | 6.04 ft | 0.0371 | 27.0 |
| `W-B-N2`, `W-B-N4` | 21.5 | 5.79 ft | 0.0374 | 26.7 |

Total: **763.3 ft² at UA 28.16**, where `A / R` would have claimed UA 35.4.

## 3. A basement floor: the soil IS the insulation

The same path, from the bottom of it. The distance out is set by how far the middle of the
floor is from the nearest exterior wall — the floor's **shortest plan dimension** *w* — and
by its depth *z* (ASHRAE Fundamentals Ch. 18):

```
U = (2 k / π w) · ln( (w/2 + z/2 + k R / π) / (z/2 + k R / π) )
```

**Worked for `SL-B-FLOOR`**, R-11.13, 36.0 ft on its short side, 6.286 ft below grade:

```
k R / π      = 0.8 × 11.13 / 3.14159 = 2.8345
near         = 6.286 / 2 + 2.8345    = 5.97755
far          = 36.0 / 2 + 5.97755    = 23.97755
ln(far/near) = ln(4.01127)           = 1.389076
2 k / (π w)  = 1.6 / (3.14159 × 36)  = 0.0141471
U            = 0.0141471 × 1.389076  = 0.0196524 Btu/h·ft²·°F
R_eff        = 50.88
```

**R-50.9 over an R-11.1 assembly.** The soil is four fifths of it. Billing this floor at
`A / R_assembly` against a soil ΔT overstated it about 2×: 1,296 ft² at `1/11.13` is UA 116
against the honest 25.5.

A slab **on grade** is a different quantity entirely and is not this formula. Its loss is
around its edge, which is why every standard publishes it as an **F-factor in Btu/h per
linear foot of exposed perimeter per °F**, against outdoor design *air*. catlin has no slab
on grade inside its envelope, so the engine's F-factor branch never fires here; it is in
`ground.py` with the two published ASHRAE 90.1 Table A6.3 rows (F-0.73 uninsulated, F-0.54
with R-10 to 24") because an area-times-soil-ΔT reading of an uninsulated one is about 10×
low, and the next house should not have to rediscover that.

## 4. Grade is local, and it is read off a strip, not a radius

`Site.grade` is a single plane at **−0.864 m**. Two of this house's basement walls do not
live under it:

```
W-B-S2-FR / W-B-S3-FR   z0 = −2.596 m,  top = 0.000 m
SL-SG-FLOOR (the sunken-garden court floor)  top = −2.780 m
```

The court floor is the ground surface those walls face. Splitting them at the global plane
buries **1.73 m of open-air walkout wall in soil ΔT** — a 3.7× understatement on the very
walls the envelope-scope fix has just added to the load.

`resolve/site_earth.py` already solves the general problem for the frost check and its
`nearest_grade_station` is already clamped never to raise a local grade above `Site.grade`.
What it could not do is *direction*: `local_grade_elevation_m` measures distance
**radially**, which is right for frost — frost drives in from every exposed face — and wrong
for a thermal ΔT, where a wall is graded by the soil it is backfilled against, on one side.

`W-B-S1` is the wall that proves it. It is collinear with the walkout and clips the court's
corner, so radius cannot separate the two:

```
radial distance to SL-SG-FLOOR:   W-B-S1  0.148 m      W-B-S2-FR  0.100 m
```

0.148 against 0.100 is not a separation. `strip_grade_elevation_m` sweeps an 18" strip off
the wall's **exterior face** — the face `both_faces_interior` has already identified, so no
new geometry — and asks what share of that strip the court floor covers. The separation is
about 25×, and the answer is right for every wall in the house:

| wall | graded at | governed by | buried |
|---|---|---|---|
| `W-B-S2`, `W-B-S2-FR`, `W-B-S3`, `W-B-S3-FR` | −2.780 m | `SL-SG-FLOOR` | **0.00 ft** |
| `W-B-S1`, `W-B-E1`, `W-B-W1`, … | −0.914 m | nearest grade station | 6.12 ft |
| `W-A-S2`, `W-A-S3` (attic gables) | −2.780 m | `SL-SG-FLOOR` | 0.00 ft |

The split emits **three** wall components, not two:

| component | area | UA | heating ΔT |
|---|---|---|---|
| `walls` (framed, above its local grade) | 3,233.7 ft² | 73.66 | 85 °F |
| `foundation_walls` (below its local grade, ground-coupled) | 763.3 ft² | 28.16 | 45.14 °F |
| `foundation_walls_above_grade` (concrete in the open air) | 253.1 ft² | 11.53 | 85 °F |

The third is a component rather than a line folded into `walls` for two reasons. Folded into
`foundation_walls` it charges open-air concrete a soil ΔT; folded into `walls` it claims to
carry cladding, which breaks the `walls.area_ft2 ≤ clad_wall_area_ft2` bound the energy sheet
test asserts. And a **framed** wall below its local grade goes to the ground-coupled band,
because a split that only reached foundation walls would fail the first framed walkout,
which is literally `W-B-S2-FR`'s family.

## 5. A raked gable wall is a trapezoid

`ResolvedWall.z1_m` is the wall's *bounding* height, and for a `ToRoof` wall that is the
**ridge**. `top_z0_m` / `top_z1_m` are the real top at the two ends. Billing
`length × (z1_m − z0_m)` makes every gable a rectangle:

```
W-A-N2B   z0 = 6.096 m,  z1 = ridge,  top_z0/top_z1 = 8.611 / 6.096 m
```

Over catlin's attic gables: **657.6 ft² billed against 414.0 ft² real — 243.6 ft² of
invented wall, about 470 Btu/h of heating.** A straight rake between two end elevations makes
the face a trapezoid, and a trapezoid's area is its length times the *mean* of its two
heights, which is what `_wall_top_z_m` returns.

## 6. The air side: three multipliers, all of them missing

```
q = 1.08 × ACF × CFMnat × uplift × ΔT
```

**N is a table, not a number.** `CFMnat = CFM50 / N` is the LBL model (Sherman & Grimsrud),
and N is `base × height × shielding`. The flat 18.0 the engine defaulted to is one cell of
that table — two storeys, normal shelter — read as though it were the whole thing:

```
base 18.5 × height(2 storeys) 0.8 × shielding(Exposure B, well-shielded) 1.2  =  17.76
```

Shielding comes off `Site.wind_exposure`, which this house already authors for wind: ASCE 7
§26.7.3's B / C / D are the same three surroundings the LBL shielding classes name, so there
is nothing new to keep in sync. Height is authored (`infiltration_storeys = 2`) because "how
many storeys" in the LBL sense is above-grade conditioned height over the leakage plane, and
a storey list holding a basement, an attic pocket and a detached garage on the house's own
keys cannot answer it.

**Sherman's N yields an ANNUAL AVERAGE.** A design hour is not an average hour. Below four
storeys the heating design rate is about **1.5×** the annual average — the design hour is the
year's coldest and windiest, which is what drives stack and wind pressure — and the cooling
design rate is about **0.84×** it. The uplift is on infiltration only: an ERV runs at its
commissioned airflow whatever the weather is doing.

**1.08 is a sea-level figure.** At 830 ft the air is thinner:

```
ACF = (1 − 6.8754e−6 × 830)^5.2559 = 0.9704
```

Net, on the house's 1.0 ACH50 over 41,291 ft³ of conditioned volume (room clear-face area ×
the storey's `default_ceiling_height`, which is what `_volume_ft3` measures; 46,159 ft³ until
2026-09-24, when the clear face became the finish face rather than the axis cell):

```
CFM50  = 1.0 × 41,291 / 60            = 688.2
CFMnat = 688.2 / 17.76                = 38.75
q_heat = 1.08 × 0.9704 × 38.75 × 1.5 × 85   =  5,178 Btu/h   (was 5,788)
```

Against 3,924 Btu/h before: the uplift is 1.5×, the ACF takes 3% back, and the N-factor
change (18.0 → 17.76) adds 1.4%. And the ERV, which takes no uplift:

```
73.5 cfm net of sensible recovery
q_vent = 1.08 × 0.9704 × 73.5 × 85          =  6,547 Btu/h
```

## 7. The result, and what to read it as

| component | area | UA | heating ΔT | Btu/h |
|---|---|---|---|---|
| `walls` | 3,209.0 ft² | 73.08 | 85 | 6,212 |
| `foundation_walls` | 775.5 ft² | 28.60 | 45.14 | 1,291 |
| `foundation_walls_above_grade` | 255.7 ft² | 11.68 | 85 | 992 |
| `roof` | 1,547.9 ft² | 29.10 | 85 | 2,474 |
| `slab` | 1,296.0 ft² | 25.47 | 45.14 | 1,150 |
| `windows` | 268.7 ft² | 63.12 | 85 | 5,366 |
| `doors` | 120.0 ft² | 24.00 | 85 | 2,040 |
| infiltration | — | — | 85 | 5,178 |
| ERV ventilation air | — | — | 85 | 6,547 |
| | | | | **31,250** |

The table is current to 2026-09-27. Restoring `WIN-M-LIV-S2` replaces about 10 ft² of
insulated wall with glass; the engine reads 31,250 Btu/h. The prose after it is the
2026-09-18 pass.

The current cooling result is **21,010 Btu/h sensible + 1,400 latent = 1.867 tons**. Its
solar peak is 12,313 Btu/h at 10:30, with a further 875 Btu/h AED excursion. The earlier
calculation below records the method's development.

Cooling: **22,154 Btu/h, 1.846 tons**, of which 17,435 is the window-and-door solar term —
and that term is the one §0's warning is about.

**The heating total was 31,731 before any of this and is 31,714 after.** Seventeen Btu/h, on
a pass that changed five terms by 0.5–2.0 kBtu/h each. It is the clearest possible statement
of why a block load is a table and not a number: every correction here was real, several were
factor-of-two, and a reviewer looking only at the bottom line would have seen nothing at all.

**Cooling moved 21,672 → 22,154 and the tonnage *fell*, 1.806 → 1.846 … then further.** The
envelope corrections put cooling up; splitting the cooling setpoint from the heating one
(Manual J's 75 °F, where one setpoint had been serving both) took the cooling ΔT from 20 °F
to 15 and took a quarter off every conduction term in that column. The two nearly cancel,
which is the same lesson again.

## 8. What is NOT in here

- **Solar is still wrong and was deliberately left wrong.** The orientation weights
  `{N 0.25, E 0.70, S 1.0, W 0.85}` put south at the peak; at 45 °N in July the own-peak
  irradiances are N 54 / E 240 / S 172 / W 240 Btu/h·ft², so south is 0.72 of the peak. The
  term is 71% of the cooling load and a *partial* fix moves the number the wrong way —
  raising E/W without adding shading or fixing the all-orientations-peak-at-once error makes
  it worse. It changes once, with an hourly method and an AED excursion.
- ~~Internal gains, latent load and SHR.~~ Carried since: internal gains and occupant latent
  in `solar_gain_basis.md` §5, the air-side latent in §9 below.
- **Buffer spaces.** A surface facing an unconditioned-but-enclosed space is charged the full
  outdoor ΔT — conservative, so it oversizes — and the gap is *named*. There is nowhere in
  this model to get a buffer temperature from, and "garage = (indoor + outdoor)/2" is the
  rule of thumb this package forbids. catlin emits zero such lines: its garage is detached.
- **Duct losses.** System 1's trunk runs in a conditioned soffit, so the omission is small
  here and would not be in a house with attic duct.

## 9. The air-side latent

```
q_lat = 0.68 × ACF × CFM × Δgr
```

Outdoor: MN Rule 1322 R403.5.17's Minneapolis/St. Paul row, 88 °F db / 72 °F coincident wb.
Indoor: Manual J's 75 °F / 50% RH. Both at the site pressure, 14.696 × 0.97037 = 14.2605 psia
(ASHRAE Fundamentals Ch. 1: Eq. 6 for p_ws, Eq. 35 for W off the wet bulb):

```
p_ws(72) = 0.38882 psia      W_s(72) = 0.62195 × 0.38882 / (14.2605 − 0.38882) = 0.017433
W_out    = ((1093 − 0.556·72) × 0.017433 − 0.240 × 16) / (1093 + 0.444·88 − 72)
         = 0.013694 lb/lb = 95.86 gr
p_ws(75) = 0.43007 psia      p_w = 0.21504       W_in = 0.009522 = 66.65 gr
Δgr      = 29.20 gr/lb
```

Infiltration at the cooling design rate, 38.92 × 0.84 = 32.69 cfm; the ERV at its 210 cfm with
**no latent recovery**, because the B210E75RT's summer latent rating is not in hand (a
retailer quotes 68% TRE at 95 °F; HVI's directory is the source to confirm). That makes the
ventilation line an upper bound, and the engine says so in a caveat:

```
infiltration   0.68 × 0.97037 × 32.69 × 29.20 =   630 Btu/h
ventilation    0.68 × 0.97037 × 210   × 29.20 = 4,046 Btu/h
occupants      7 × 200                        = 1,400 Btu/h
latent                                          6,076 Btu/h
```

## 10. Review 2026-11-08: the two figures that lean low, and the one that leans high

Own arithmetic, from authored inputs; pinned 30,183 Btu/h reconciles (tests agree to 0.01%).

**Wall R is the card's, not the oracle's.** `W` UA 72.30 on 3,151.6 ft² is R-43.6, the
assembly card (R-43.5). `catlin_truss_engineering.md` §7 works the same wall by parallel
paths: R-39.85 wood-only, R-37.9 with girt screws (the card reads the block band as
unbroken foam and credits the outboard girt):

```
A/R  3,151.6 / 39.85 = 79.09   (+6.79 UA)  x 85 = +577 Btu/h   (x 13 cooling = +88)
     3,151.6 / 37.90 = 83.16   (+10.86 UA) x 85 = +923 Btu/h   (x 13 cooling = +141)
```

**ERV recovery is a low-flow rating.** 0.65 is Broan's SRE at -13 F read at 83 cfm; the
house runs 204.5 cfm and SRE falls with flow. Published at 32 F: 78 % @ 81 cfm, 72 % @ 161
(-6 pts/80 cfm). Extended to 204.5 cfm: 72 - 0.075 x 43.5 = 68.7 %, a 0.881 ratio on 78 %;
at -13 F, 0.65 x 0.881 = 57.3 %:

```
net cfm  204.5 x (1 - 0.573) = 87.3   against 210 x 0.35 = 73.5
+13.8 cfm x 1.08 x 0.97037 x 85 = +1,229 Btu/h
```

(An extrapolation past the last published row; no row near 204 cfm exists.)

**Conditioned volume is high.** `_volume_ft3` multiplies the attic's 1,079 ft² of rooms by
the storey's nominal 11 ft; a 6:12 gable over 36 ft is 9 ft at the ridge, mean 4.5 ft, so
about 1,079 x 4.5 = 4,860 ft³ against 11,869 charged. Total 41.3k -> ~34.3k ft³, so
infiltration falls 17 %: 5,178 x 0.17 = **-880 Btu/h** (cooling 445 x 0.17 = -76).

Net: +577..923 +1,229 -880 = **+0.9..1.3 kBtu/h on 30.2 (+3..4 %)**: the pinned heating
figure is sound to ~4 %. Not independent of it: `ach50 = 1.0` is a target, not a test, and
each +1.0 ACH50 adds 5,178 Btu/h (1.5 uplift on) until a blower-door result exists.

Latent re-derived by hand (§9 constants): W_out 14.517 / 1,060.07 = 0.013694, W_in
0.62198 x 0.21504 / 14.0455 = 0.009522, 29.20 gr; 0.68 x 0.97037 x 242.69 cfm x 29.20 =
4,676. Ground floor U 0.019652 x 1,296 = 25.47 (engine 25.468). Cooling sums:
2,446 conduction (188.19 x 13) + 445 + 1,001 + 9,517 glass + 2,810 internal + 303 roof
sol-air = 16,522.

## Revisions

- **2026-09-22, court narrowed to 17'-0".** W-B-S2-FR/-S3-FR lost 17.0 sf of framed wall
  (UA −0.335, −28.5 Btu/h); W-B-S1/-S4 gained 12.2 sf buried and 2.6 sf above grade
  (+32.6 Btu/h). 31,714 → 31,718.
- **2026-09-23, WIN-A-S2/-S3 WT-1436 → WT-1424 (c3c46cff).** −2.33 sf of U-0.25 glass
  (UA −0.583) became wall (+2.33 sf × 0.0228 = UA +0.053): net UA −0.530 × 85 = −45 Btu/h.
  31,718 → **31,672**. Sensible cooling is `solar_gain_basis.md`'s, now 20,868 (1.856 tons).
- **2026-10-21, named window and door products** (`plan/window_types.py`,
  `plan/door_types.py`). Same 290.8 ft² of window: Drutex fixed U-0.15 (64.5 ft²), tilt-turn
  0.16 (94.0), tilt-only 0.18 (4.67), egress 0.20 (87.5; Max Light since 2026-11-13, same U), plant-room 0.14
  (40.1): UA 68.284 → **48.673**. Doors, 120 ft² at U-0.15: UA 24.00 → **18.00**. Net
  −25.611 × 85 = −2,177, so heating 31,649 → **29,472**. Cooling: −25.611 × 15 = −384 of
  conduction, +753 of 10:30 glass, −56 of AED excursion (`solar_gain_basis.md`):
  21,707 → **22,020** sensible, 1.952 tons.
- **2026-10-21 (later), `D-M-ENTRY` opaque.** Its U is still 0.15, so heating stays at
  **29,472**. Cooling loses the door's 10:30 glass (−301.0) and 13.9 of AED excursion
  (`solar_gain_basis.md`): 22,020.3 − 315.0 = **21,705** sensible, 1.952 − 315.0/12,000 =
  **1.925** tons.

- **2026-10-25, Smooth-Star / Endura French pairs.** The same 100 ft² of French pairs
  goes U 0.15 → 0.21: +6.00 UA, +510 Btu/h heating and +90 cooling conduction.
  Door UA is now 24.00 (including the unchanged opaque entry). Relative to the prior
  pinned basis, heating is 29,471.9 + 510 = **29,981.9 Btu/h**. The current model
  resolves **30,049.6 Btu/h**, within the oracle's 0.5% tolerance for intervening details.
  `solar_gain_basis.md` records SHGC 0.33 → 0.12: peak glass 13,528.0 → 12,075.8,
  AED 670.5 → 487.3. Sensible cooling changes by +90 − 1,452.2 − 183.2 = −1,545.4,
  so the pinned basis is **20,159.9 Btu/h**, **1.7967 tons** including 1,400 latent.
  Current model: **20,144.6 Btu/h**, **1.7954 tons**. These use provisional CPD
  THC-M-5-04493-00001, not a certified laminated-triple pair rating.
- **2026-10-31, Max Light tilt-turns** (`WT-1424-TT`/`-TT-T`). Same 3 × 2.333 ft² of glass:
  kitchen pair U 0.18 → 0.20, `WIN-M-BATH1-W` 0.15 → 0.20, ΔUA = (2 × 0.02 + 0.05) × 2.333
  = +0.210, so heating +17.9 Btu/h (all in HP2's zone, `heat_pump_turndown.md`). Cooling:
  +3.2 conduction, +80.9 glass and +23.2 AED (`solar_gain_basis.md`), +107.3 sensible:
  the pinned basis is 20,159.9 + 107.3 = **20,267.2 Btu/h**, **1.8056 tons**.
- **2026-11-04, load-calc audit.** Two corrections and one new term, heating unchanged at
  **30,183 Btu/h**:
  - **The glass is Manual J's daily average plus the excursion, not the peak plus it**
    (`solar_gain_basis.md` §4): −(12,217 − 9,001) = −3,216 sensible.
  - **Summer design 90 → 88 °F**, the MN 1322 R403.5.17 table row (winter −15 °F already
    matched): −2 × (188.17 UA + 1.08 × 0.97037 × (32.69 + 73.5) cfm) = −599.
  - **Air-side latent** (§9): +4,676.
  Sensible 20,337.4 − 3,216.4 − 598.9 = **16,522 Btu/h**; latent **6,076**; SHR 0.73;
  (16,522 + 6,076) / 12,000 = **1.883 tons**.
- **2026-11-08, review.** Nothing in the engine changed; §10 added. Engine reads heating
  30,182.8 / sensible 16,522.1 / latent 6,076.4 (`test_energy_envelope_scope.py` passes), the
  pins above stand. Bounds: heating +3..4 % (wall R, ERV SRE at flow, less the attic volume),
  cooling glass independent check in `solar_gain_basis.md`.

## Revision 2026-12-27 — gable windows

The north and south gable and second-storey north windows change (`DESIGN-LOG.md`). Glass 305.31 → **335.02 sf** (+29.71),
taken from the walls, 3,150.98 → 3,121.28 sf.

```
window UA   51.223 → 55.610   (+4.387)
wall UA     72.046 → 71.361   (−0.685)
heating     +3.702 × 85 = +314.7      30,337.5 → 30,652.2 Btu/h
sensible    17,083.9 → 17,717.4 Btu/h, of which glass 9,353.6 → 9,935.3 (+581.7) and conduction 3.702 × 14 = +51.8
cooling     1.9135 → 1.9663 tons
```

## Revision 2026-12-28 — two south attic windows are variant-only

`WIN-A-S2`/`S3` (27½" x 30", U-0.15) leave the house as drawn (`attic-four-windows`). Glass 335.02 → **323.56 sf**
(−11.46), back to wall, 3,121.28 → 3,132.73 sf.

```
window UA   55.610 → 53.892   (−1.718)
wall UA     71.361 → 71.625   (+0.264)
heating     −1.454 × 85 = −123.6      30,652.2 → 30,528.6 Btu/h
sensible    17,717.4 → 17,193.2 Btu/h: conduction −1.454 × 14 = −20.4, the rest glass and excursion
cooling     1.9663 → 1.9226 tons
```
