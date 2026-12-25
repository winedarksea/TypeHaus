> Brick load assumptions below are historical. Current white MDO screen: 34.23 plf including edge nailers and a hardware/paint reserve; see [current detail](entry_screen_mdo.md).

# Column base rotation — the fixed base as a spring, hand-worked

**Oracle for** `engineering/base_rotation.py`, `engineering/base_supports.py` and
`engineering/base_spring.py`; reproduced by `tests/test_base_rotation_calcs.py`. Worked
2026-09-20 in a separate pass from the code, with a calculator and no engine import.

**What this is about.** `deck_post` magnifies each lateral-system column's moment for sway at
ACI Table R6.2.5's `k = 2.1` — a base that does not turn. `column_base` grades whether the
ground can hold the column up (strength). Neither says how far the base ROTATES first, and
on a shallow pole in presumptive soil that turns out to be the question that decides it.

---

> ⚠ **WITHDRAWN 2026-09-21 for the four LANDING columns** (`PT-BW-W`/`-E`/`-GW`/`-GE`): the landing
> is tied to the garage stem (`north_entry_piers.md` §10), so they lean and are no longer
> lateral columns; `base_rotation` stops enumerating them. Their rows below are history. `PT-BW-RE`/`-RNE`
> are untouched — the tie does not reach them (they stand 20' east, on the canopy's own line).

## 0. The answer

> **2026-09-21: `PT-BW-RE`/`-RNE` are graded OK (0.81) on a PRESUMED n_h, 8.10 pci —
> Terzaghi's loose dry sand (§10).** The band table below is still the no-report answer.

| column | base | δ_ref 0.25" | δ_ref 1.0" | verdict | turns at |
|---|---|---:|---:|---|---:|
| `PT-BW-RE` | 8.33' pole, 1.5' pad | δ 1.305 | δ 1.953 | **straddles** | 0.40" |
| `PT-BW-RNE` | 8.33' pole, 2.0' pad | δ 1.295 | δ 1.868 | **straddles** | 0.43" |
| `PT-BW-W` | 7.12' pole, 1.5' pad | δ 1.110 | δ 1.442 | **straddles** | 0.92" |
| `PT-BW-E` | 7.12' pole, 1.5' pad | δ 1.034 | δ 1.106 | ok — magnified d/c 0.157 | 3.2" |
| `PT-BW-GW` | 4.50' pole, 2.0' pad | δ **1.456** | **mechanism** | **OVER at both ends** | 0.23" |
| `PT-BW-GE` | 4.50' pole, 1.5' pad | δ 1.099 | δ 1.538 | **straddles** | 0.81" |
| `PT-SG-BF1`/`BF3` | W-SG-W1/E1 top | δ 1.044 | δ 1.045 | ok — d/c 0.169 | never |
| `PT-SG-BR1`/`BR3` | W-SG-W1/E1 top | δ 1.045 | δ 1.046 | ok — d/c 0.172 | never |

`δ` is ACI 318-19 §6.6.4.5.2's magnifier at the column's own `1.2D + 1.6L`; the verdict
fails where `δ > 1.4` (§6.2.5.3), where `Pu ≥ 0.75 Pc`, or where the magnified moment
exceeds φMn. With the base rigid, `deck_post` has these at δ 1.012–1.174.

**The balcony columns close; the north entry's do not close on presumptive soil.** Four
straddle the band — a measured modulus decides them — and `PT-BW-GW` is over §6.2.5.3 even
at the stiff end. That is a finding, not a tuning problem: §8 says what closes it.

## 1. The column on a spring

A free-top cantilever of length `L` and stiffness `EI` on a base spring `k_θ`:

```
R = k_θ L / EI
exact:   (μL) tan(μL) = R,  k = π / (μL)            R -> inf gives k = 2.0
graded:  Pc,flex = Pc,rigid · Δ_flex / Δ_total = Pc,rigid / (1 + 3/R)
         Δ_flex = PL³/3EI,  Δ_base = PL²/k_θ
```

`Pc,rigid` is `deck_post`'s own, at `k = 2.1`, and is **not changed**: it is the rigid-base
bound this record cites. The graded form is the smaller of the two at every `R` (at `R → 0`
it is `0.746 k_θ/L` against the exact `k_θ/L`; at `R → ∞` it keeps deck_post's 2.1 against
2.0), so the exact root is printed beside it and never graded.

`EI = 0.4 E_c I_g / (1 + β_dns)` with `β_dns = 1.2D / Pu` — deck_post's, verbatim.
`E_c = 57,000 √5,000 = 4.0305e6 psi`, `I_g = π·12⁴/64 = 1,017.9 in⁴`.

## 2. The soil, anchored in the code

No report is on file. IBC §1806.3.4 permits **two times** Table 1806.2's lateral bearing where
**1/2" of motion at the ground surface** is acceptable. Read as a secant:

```
n_h = 2 S1 / δ_ref          S1 = 150 psf/ft (class 4, GM)
δ_ref 0.25"  n_h = 300 / (0.25/12) = 14,400 lb/ft⁴   (8.33 pci at b = 1 ft)
δ_ref 0.50"                           7,200            (4.17 pci)
δ_ref 1.00"                           3,600            (2.08 pci)
δ_ref 2.00"  (sensitivity only)       1,800            (1.04 pci)
```

`p(z) = n_h · z · u(z) · b(z)`, per foot of width as §1807.3.2.1 is. Taking `u` at grade as
`δ_ref` everywhere is conservative: below grade a turning pole moves less, so the real secant
at depth is stiffer. For scale, Terzaghi (1955) gives n_h ≈ 7 tons/ft³ ≈ 8.1 pci for LOOSE dry
sand: the whole band sits at or below loose sand.

**The plan anchored on `S1`, not `2 S1`, and this note disagrees.** "n_h = k/δ_ref = 3,600
lb/ft⁴ at 0.5"" pairs the TABULAR value with the half inch; the section pairs the DOUBLED one
with it. The plan's reading equals this note's at twice the δ_ref, so under it every straddle
above moves stiffer-ward by a factor of two and `PT-BW-RE`/`-RNE` straddle harder (δ 1.467 at
the plan's own 0.25", 5.80 at its 1.0"). Neither reading closes the north entry.

The strip footing's vertical modulus is the same idea on the other axis: `k_v = q_a / δ_ref`,
`q_a = 2,000 psf`, the 1" end being Terzaghi & Peck's settlement criterion. §4 shows it barely
matters.

## 3. The pole, worked

A rigid pole from grade to the pad bottom, the shaft `b = 1.0'` and the pad at its LEAST plan
width (a column buckles about its own weakest axis). `u = u0 − θz`:

```
I1 = ∫ b z dz    I2 = ∫ b z² dz    I3 = ∫ b z³ dz    det = I1 I3 − I2²
ΣH = 0:  n_h (u0 I1 − θ I2) = H          ->  u0 = H (I3 + I2 h) / (n_h det)
ΣM = 0:  n_h (θ I3 − u0 I2) = H h        ->  θ  = H (I1 h + I2) / (n_h det)
```

The pad counts because `deck_post` grades the dowels developed into it (d/c 0.76); without
that the shaft stands alone. `k_θ = L² / Δ_base`, `Δ_base = u0 + θ h_head` under 1 lb at the
column head — the base spring that gives the same head drift.

### 3a. `PT-BW-RE`, δ_ref 1.0"

Grade −2'-10" (−2.8333'), pad −10'-2" to −11'-2": shaft 7.3333', pole 8.3333', pad 1.5'.
Head `198.75/12 − 7.3333 = 9.2292'` above grade.

```
I1 = 7.3333²/2 + 1.5(8.3333² − 7.3333²)/2                    = 38.639
I2 = 7.3333³/3 + 1.5(8.3333³ − 7.3333³)/3                    = 223.63
I3 = 7.3333⁴/4 + 1.5(8.3333⁴ − 7.3333⁴)/4                    = 1,446.97
det = 38.639 × 1,446.97 − 223.63²                            = 5,901
u0 = (1,446.97 + 223.63 × 9.2292) / (3,600 × 5,901)          = 1.653e-4 ft = 0.001983 in/lb
θ  = (38.639 × 9.2292 + 223.63) / (3,600 × 5,901)            = 2.731e-5 rad/lb
Δ_base = 0.001983 + 2.731e-5 × 9.2292 × 12                   = 0.005008 in/lb
k_θ = 198.75² / 0.005008                                     = 7.887e6 lb-in/rad
β = 1.2 × 2,351.2 / 7,538.3 = 0.3743    EI = 0.4 × 4.0305e6 × 1,017.9 / 1.3743 = 1.1941e9
R = 7.887e6 × 198.75 / 1.1941e9                              = 1.313
Pc,rigid = π² × 1.1941e9 / (2.1 × 198.75)²                   = 67,653 lb   (deck_post: δ 1.174)
Pc,flex  = 67,653 / (1 + 3/1.313)                            = 20,593 lb
δ = 1 / (1 − 7,538.3 / (0.75 × 20,593))                      = 1.953   > 1.4
```

At δ_ref 0.25" everything above scales by 4 in `n_h`: `k_θ = 3.155e7`, `R = 5.251`,
`Pc = 43,056`, `δ = 1.305`, magnified `12,257 × 1.305 / 25,380 = 0.630`. **One end passes,
one does not.** The exact spring root at 1.0" is `k = 3.32` — the base more than halves the
column's buckling load against the rigid 2.1.

> ⚠ **WITHDRAWN 2026-09-21 for the four LANDING columns** (`PT-BW-W`/`-E`/`-GW`/`-GE`): the landing
> is tied to the garage stem (`north_entry_piers.md` §10), so they lean and are no longer
> lateral columns; `base_rotation` stops enumerating them. Their rows below are history. `PT-BW-RE`/`-RNE`
> are untouched — the tie does not reach them (they stand 20' east, on the canopy's own line).

### 3b. `PT-BW-GW`, δ_ref 0.25" — over at the STIFF end

Pad −6'-4" to −7'-4": shaft 3.5000', pole 4.5000', pad 2.0' square. Head
`60.5/12 − 3.5 = 1.5417'` above grade. `Pu = 7,389.7 lb` (1.2D + 1.6L, as deck_post reads
it), `D = 1,319.1 lb`.

```
I1 = 3.5²/2 + 2(4.5² − 3.5²)/2 = 6.125 + 8.000           = 14.125
I2 = 3.5³/3 + 2(4.5³ − 3.5³)/3 = 14.292 + 32.167         = 46.458
I3 = 3.5⁴/4 + 2(4.5⁴ − 3.5⁴)/4 = 37.516 + 130.000        = 167.52
det = 14.125 × 167.52 − 46.458²                          = 207.78
per lb at the head, n_h 14,400:
u0 = (167.52 + 46.458 × 1.5417) / (14,400 × 207.78)      = 0.000959 in
θ  = (14.125 × 1.5417 + 46.458) / (14,400 × 207.78)      = 2.281e-5 rad
Δ_base = 0.000959 + 2.281e-5 × 18.5                      = 0.001381 in/lb
k_θ = 60.5² / 0.001381                                   = 2.650e6 lb-in/rad
β = 1.2 × 1,319.1 / 7,389.7 = 0.2142   EI = 1.3515e9 lb-in²
R = 2.650e6 × 60.5 / 1.3515e9                            = 0.1186
Pc,rigid = π² EI / (2.1 × 60.5)²                         = 826,366 lb   (deck_post: δ 1.012)
Pc,flex  = 826,366 / (1 + 3/0.1186)                      = 31,438 lb
δ = 1 / (1 − 7,389.7 / 23,578)                           = 1.456   > 1.4  -> d/c (0.456/0.4) 1.14
```

At 1.0" `Pc,flex = 8,090 lb` and `0.75 Pc = 6,068 < Pu`: a mechanism. The magnified MOMENT is
harmless (0.148) — it is the sensitivity §6.2.5.3 exists to forbid that fails. The exact
spring root gives `δ 1.305` at 0.25", under 1.4; the graded series form is 25% more
conservative at this small `R`, and it is what is graded because it keeps deck_post's 2.1.
**Read GW as at the edge at loose-sand stiffness and past it at anything softer.**

### 3c. The rest, same arithmetic

| column | δ_ref | n_h pci | R | Pc,flex lb | δ | magnified d/c |
|---|---:|---:|---:|---:|---:|---:|
| `PT-BW-RNE` | 0.25 / 1.0 | 8.33 / 2.08 | 5.639 / 1.410 | 44,160 / 21,628 | 1.295 / 1.868 | 0.625 / 0.902 |
| `PT-BW-W` | 0.25 / 1.0 | | 1.292 / 0.323 | 104,474 / 33,733 | 1.110 / 1.442 | 0.149 / 0.193 |
| `PT-BW-E` | 0.25 / 1.0 | | 1.591 / 0.398 | 97,668 / 32,990 | 1.034 / 1.106 | 0.147 / 0.157 |
| `PT-BW-GE` | 0.25 / 1.0 | | 0.135 / 0.034 | 29,603 / 7,647 | 1.099 / 1.538 | 0.118 / 0.165 |

Inputs as deck_post reads them: `W` Pu 7,760.0, D 1,627.7, φMn 25,438; `E` Pu 2,377.5, D 1,072.9,
φMn 24,029 (both L 91.94", Mu 1.6 × 2,132.3 guard); `GE` Pu 2,007.1, D 764.3, φMn 23,932, pad
1.5'; `RNE` as RE with a 2.0' pad. Pad bottoms −9.953' (W/E), −7.333' (GW/GE).

## 4. The wall-borne balcony columns, worked

`PT-SG-BF1` stands on `W-SG-W1`: 12" concrete at f'c 5,000, 109.44" from footing to head,
held at its head by the porch diaphragm (`lateral_support="top_and_bottom"`), on the 84" × 12"
`FT-SG-W1`. The strip is the column's own 12" — no spread credited.

```
EI_wall = 0.35 × 4.0305e6 × (12 × 12³/12)                = 2.4377e9 lb-in²   (Table 6.6.3.1.1(a))
4EI/H = 8.9097e7    2EI/H = 4.4549e7    3EI/H = 6.682e7   lb-in/rad
k_v (1.0") = 2,000 / (1/12) = 24,000 lb/ft³
k_f = k_v · b · B³/12 = 24,000 × 1 × 7³/12 = 686,000 lb-ft = 8.232e6 lb-in/rad
k_θ = 8.9097e7 − (4.4549e7)² / (8.9097e7 + 8.232e6)      = 6.8707e7 lb-in/rad
β = 1.2 × 1,544.8 / 4,947.2 = 0.3747   EI_col = 1.1937e9
R = 6.8707e7 × 108.125 / 1.1937e9                        = 6.223
Pc,rigid = 228,514    Pc,flex = 228,514 / (1 + 3/6.223)  = 154,187 lb
δ = 1 / (1 − 4,947.2 / 115,640)                          = 1.0447
magnified = 4,003.3 × 1.0447 / 24,702.5                  = 0.169
```

At 0.25" `k_f = 3.293e7`, `R = 6.597`, `δ = 1.0438`. A footing that resisted no rotation at
all (`3EI/H`) still gives `R = 6.05`. **The soil does not decide the balcony**; the wall's
own flexibility does, and it is small. `PT-SG-BR1` (L 109.96", Pu 4,968.7, D 1,562.8):
`R 6.341`, `δ 1.0463`, magnified 0.172. This answers `column_support`'s third sub-question —
the foundation's rotational restraint — and not its first two.

## 5. Where the sway comes from, and the motion at grade

`PT-BW-GW` under the R301.5 guard push, 200 lb at 8.04' above its base (4.54' above grade),
pad width normal to the motion 2.0':

| δ_ref | u0 at grade | at the column head, ground | column's own flexure |
|---:|---:|---:|---:|
| 0.25" | 0.304" | 0.440" | 0.0207" |
| 0.50" | 0.607" | 0.881" | 0.0207" |
| 1.00" | 1.214" | 1.762" | 0.0207" |

Flexure: `200 × 60.5³/(3 EI) + 200 × 36 × 60.5²/(2 EI) = 0.0109 + 0.0098 = 0.0207"`, the push
taken at the head with its 36" rail arm. **All of this column's sway is the ground turning** —
twenty to eighty-five times its flexure. Grading it at `k = 2.1` was numerically harmless (δ 1.012)
and conceptually backwards.

**The motion at grade is not independent evidence for §1806.3.4.** At 0.5" the push moves the
ground surface 0.61" — but the modulus was calibrated on the half inch, so a pole loaded near
its §1807.3.2.1 capacity reproducing roughly that motion is the calibration agreeing with
itself, to about 20%. The plan predicted 0.21" here; see §7.

Rigid-pole validity (Matlock & Reese, rigid below about `D/T = 2`, `T = (EI/n_h)^(1/5)`):
GW `T = 3.65'` at 0.25", `D/T = 1.23`; RE at 1.0" `T = 4.70'`, `D/T = 1.77`. Rigid holds where
the verdict is decided; at RE's stiff end `D/T ≈ 2.3` and the shaft's own bending would soften
it slightly, which is the passing end.

## 6. Where it turns

The δ_ref at which each verdict changes, by bisection on the same arithmetic: RE 0.40",
RNE 0.43", W 0.92", E 3.2", GW **0.23"**, GE 0.81"; the balcony never. At the 2.0" sensitivity
RE is δ 5.80 (d/c 2.80), GW is a mechanism, GE is δ 3.29 and E is still δ 1.22. Recorded,
never a band end.

## 7. Where this note and the plan disagree

The plan predicted `PT-BW-RE`/`-RNE` d/c 0.567 → **0.635** at 0.5", `PT-BW-GW` 0.103 →
**0.135**, "0.044" of flexure against 0.73" of base rotation" and "0.21" at grade", and every
verdict passing the band. Worked here: at its stated `n_h = 3,600 lb/ft⁴` RE is δ 1.953 (d/c
0.943, over §6.2.5.3) and GW is a mechanism. The plan's RE figure is approximately
reproduced at `n_h ≈ 14,400` — four times its stated modulus, this note's STIFF end (RE
0.630) — and its GW figures at no single modulus (at 14,400: d/c 0.148, 0.30" at grade, 0.44"
at the head). **This note is believed**: the two-equation solve is checked in §3a line by
line, and the plan's figures are not reachable from its own stated inputs. The plan also did not grade §6.2.5.3's 1.4, which is what decides three of the six.

## 8. What closes it

- **A geotechnical report** — and until one, a presumed table row (§10, done 2026-09-21).
  `Site.lateral_subgrade_modulus = SubgradeModulus(n_h_pci=…,
  source=…, basis=…)` re-grades every record with no code change. At the turning points of
  §6 (`n_h = 2 S1 / δ_ref`): RE needs about 5.2 pci, RNE 4.8, W 2.3, GE 2.6, E 0.6 — and GW
  about 9.2, denser than Terzaghi's loose sand.
- **A stiffer base**: deeper or wider pads on the landing pair. Deepening GW also lengthens
  it, so at δ_ref 1.0" a 6.0' pole gives δ 1.88 and a 7.0' pole 1.41 — W's depth, and W
  itself straddles. It reaches the hydrant cone the entry note records
  (`entry_column_base_fixity.md` §6e). A measured modulus is the cheaper answer.
- **The storey sum** of §6.6.4.6.2 for the four landing columns, which share one deck: at
  1.0" `ΣPu = 19,534`, `0.75 ΣPc = 61,845`, δ_s 1.46 — still over 1.4, so it helps W and GE
  and does not close the storey. Not graded (the record magnifies each column alone, as
  deck_post does).

## 9. What this does NOT settle

- **How the base moment splits between the buried shaft and the pad.** The pole carries it
  wholly in lateral bearing; the pad's own bearing on the soil below is a second, parallel
  spring and is left out (conservative for sway). Counting the pad as part of the pole
  (`column_base`, 2026-09-20) makes it part of one body; it does not divide one moment
  between two mechanisms, and that division is a soil-structure interaction problem.
- **The coupling with the §1604.4 split.** Flexible bases make the canopy columns less rigid,
  so they would take LESS of the canopy's shear — conservative for them, unconservative for
  `W-BW-SCREEN` and the deck, which `lateral_system` grades at the share a rigid base gave
  them. The split is not re-run.
- A linear secant stands in for a p-y curve; creep under sustained load; `β_ds` (deck_post's
  `β_dns` is used, conservative for wind); group effect.
- For the balcony: the wall top's capacity and the dowels' development
  (`column_support/W-SG-*`), and the diaphragm at the wall head, taken as declared.

## 10. The presumed n_h — RE and RNE close as draft (2026-09-21)

**No report still.** The owner's call: grade on a presumptive PUBLISHED value, marked
presumed, so the rows close as draft and the gap register keeps the report owed.

**The value.** Terzaghi (1955), Géotechnique 5(4), n_h for piles in cohesionless soil, row
**"dry or moist sand, loose": 7 tons/ft³** (as reproduced in Table 2 of
https://gnpgroup.com.my/wp-content/uploads/Publication/2009_11.pdf). `7 × 2,000 / 1,728 =
8.10 pci`. Two presumptions, both stated on the record: GM (silty gravel, glacial till) is
read at the LOOSEST cohesionless row, and it is **above groundwater** — none is established;
the submerged loose row, 4 tons/ft³ = 4.63 pci, would be under RE's 5.2 turn (§8) and would
condemn both columns. Authored on `Site.lateral_subgrade_modulus` beside workstream C's
presumed k_v, `provenance="presumed"`.

**Width.** Terzaghi's is `k_h = n_h z / B`: the reaction per unit length `n_h z y` does not
grow with width. So a STATED n_h is integrated at 1 ft on every segment — exact for the 12"
shaft, and the pad earns no width credit (basis 2). The IBC band keeps its width scaling,
because §1807.3.2.1 is a pressure.

`PT-BW-RE`, n_h = 14,000 lb/ft⁴ at b = 1 ft; shaft 7.3333', pole 8.3333', head 9.2292':

```
I1 = 8.3333²/2 = 34.722   I2 = 8.3333³/3 = 192.90   I3 = 8.3333⁴/4 = 1,205.6
det = 34.722 × 1,205.6 − 192.90²                          = 4,651
u0 = (1,205.6 + 192.90 × 9.2292) / (14,000 × 4,651)       = 4.586e-5 ft = 5.503e-4 in/lb
θ  = (34.722 × 9.2292 + 192.90) / (14,000 × 4,651)        = 7.884e-6 rad/lb
Δ_base = 5.503e-4 + 7.884e-6 × 9.2292 × 12                = 1.4234e-3 in/lb
k_θ = 198.75² / 1.4234e-3                                 = 2.775e7 lb-in/rad
R = 2.775e7 × 198.75 / 1.1941e9                           = 4.618
Pc,flex = 67,653 / (1 + 3/4.618)                          = 41,015 lb
δ = 1 / (1 − 7,538.3 / (0.75 × 41,015))                   = 1.3246
```

Second-order increment `0.3246 / 0.40 = 0.81` (governs); sway stability `7,538 / 30,761 =
0.245`; magnified moment `12,257 × 1.3246 / 25,380 = 0.640`. **OK.** `PT-BW-RNE` is the same
column on the same pole — the 2.0' pad earns no width — so the same numbers, **OK at 0.81**.
The balcony's wall-borne columns take the presumed k_v (88.4 pci) and stay OK at 0.17.

**What stays open, and says so.** Each record carries `n_h_presumed = 1` and a PRESUMED note,
and `out/calcs/03-open-items.md` lists both under "D. Graded on a presumed input" until a
report replaces the value. Two cautions: (1) Matlock & Reese's rigid-pole check at 8.10 pci
on the column's reduced EI gives `T = (8.29e6 / 14,000)^0.2 = 3.59'`, `D/T = 2.32` — just
past "rigid below about 2", so the pole's own flexure is not zero; (2) a report that finds
groundwater within the pole's depth moves the row to the submerged column.

## Sources

- ACI 318-19 §6.2.5.3 (second-order moment ≤ 1.4 first-order), §6.6.4.4.4, §6.6.4.5.2,
  Table 6.6.3.1.1(a), Table R6.2.5.
- IBC 2018 §1806.2, Table 1806.2, §1806.3.4, §1807.3.2.1.
- Terzaghi, K. (1955), "Evaluation of coefficients of subgrade reaction", Géotechnique 5(4).
- Terzaghi & Peck, *Soil Mechanics in Engineering Practice* — the 1" settlement criterion.
- Matlock & Reese (1960), rigid/flexible pile classification by `T = (EI/n_h)^(1/5)`.
- Tan et al. (2009), Table 2 (Terzaghi 1955 n_h, dry/submerged sand): https://gnpgroup.com.my/wp-content/uploads/Publication/2009_11.pdf
- Timoshenko & Gere, *Theory of Elastic Stability* — the cantilever on an elastic base.

## Addendum 2026-09-22 — the balcony columns at the 17'-0" court

The balcony joists span 18'-0" on two beams, so each corner column's P_u is 7,886 lb (BF) and
7,907 lb (BR) where §4 worked a smaller load. By §4's own method the magnifier δ at the band
ends is **1.0686 / 1.0701 (BF1/BF3)** and **1.0710 / 1.0725 (BR1/BR3)**, up from 1.044–1.046.
No verdict moves; `tests/test_base_rotation_calcs.py` carries the re-derived figures.

## Addendum 2026-09-23 — every deck beam on its own half-bay strip

`engineering/deck_tributary.py` gives each deck beam half of each adjacent bay plus its
overhang, where `pier_basis` gave it the whole joist span. §3/§4's arithmetic, k_θ unchanged:

| column | D | P_u | β | EI | R 0.25" / 1.0" | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PT-SG-BF1`/`BF3` | 1,532.7 | 4,855.4 | 0.3788 | 1.1902e9 | 6.616 / 6.242 | **1.0431** | **1.0439** |
| `PT-SG-BR1`/`BR3` | 1,550.8 | 4,877.0 | 0.3816 | 1.1878e9 | 6.742 / 6.360 | **1.0446** | **1.0455** |
| `PT-BW-W` | 1,556.8 | 7,220.7 | 0.2587 | 1.3037e9 | 1.299 / 0.325 | 1.1017 | 1.3997 |
| `PT-BW-E` | 1,001.9 | 1,838.1 | 0.6541 | 9.9209e8 | 1.707 / 0.427 | 1.0264 | 1.0810 |
| `PT-BW-GW` | 1,244.8 | 6,824.8 | 0.2189 | 1.3464e9 | 0.119 / 0.030 | 1.4074 | mechanism |
| `PT-BW-GE` | 689.9 | 1,442.2 | 0.5741 | 1.0425e9 | 0.146 / 0.036 | 1.0697 | 1.3363 |

The balcony is back within 2% of §4's own P_u and δ. The landing rows stay history (withdrawn
2026-09-21); `PT-BW-GW` is still over 1.4 at the stiff end. Worked, `PT-BW-E` at 0.25":
`R = 1.8421e7 × 91.94 / 9.9209e8 = 1.707`, `Pc,rigid = π² × 9.9209e8 / (2.1 × 91.94)² =
262,665`, `Pc,flex = 262,665 / (1 + 3/1.707) = 95,261`, `δ = 1 / (1 − 1,838.1 / 71,446) =
1.0264`.

## Addendum 2026-09-23b — the balcony 3" lower

`balcony_level_ft` 10.0 → 9.75' (R311.3 at `D-S-BALCONY`): L 108.125 → **105.125"** (BF),
109.958 → **106.958"** (BR); self weight −29 lb; k_θ unchanged (7.2833e7 at 0.25", 6.8706e7 at
1.0" — the wall and footing did not move).

| column | D | P_u | β | EI | R 0.25" / 1.0" | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PT-SG-BF1`/`BF3` | 1,503.3 | 4,820.0 | 0.3743 | 1.1941e9 | 6.412 / 6.049 | **1.0406** | **1.0414** |
| `PT-SG-BR1`/`BR3` | 1,521.3 | 4,841.6 | 0.3771 | 1.1917e9 | 6.537 / 6.167 | **1.0421** | **1.0429** |

Worked, BF1 at 0.25": `R = 7.2833e7 × 105.125 / 1.1941e9 = 6.412`, `Pc,rigid = π² × 1.1941e9 /
(2.1 × 105.125)² = 241,820`, `Pc,flex = 241,820 / (1 + 3/6.412) = 164,742`, `δ = 1 / (1 −
4,820.0 / 123,556) = 1.0406`. A shorter column is stiffer; δ falls ~0.3%.

## Addendum 2026-09-23c — the landing seat beams 2.75" shorter

The seat beams start at the column's east face: 3.5833 → 3.3542'. Each beam's strip is
unchanged (3.28125' house, 3.09375' garage), so its deck share falls to `3.28125 × 3.3542 =
11.006` / `3.09375 × 3.3542 = 10.377` ft², half to each pier; the floor beams' `2 × 12.165 / 6
= 4.055` is unchanged. Tributary **9.558** (W/E), **9.243** (GW/GE). k_θ and L unchanged.

| column | D | P_u | β | EI | R 0.25" / 1.0" | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PT-BW-W` | 1,553.0 | 7,192.1 | 0.2591 | 1.3033e9 | 1.299 / 0.325 | 1.1013 | 1.3975 |
| `PT-BW-E` | 998.2 | 1,809.5 | 0.6619 | 9.8741e8 | 1.715 / 0.429 | 1.0260 | 1.0797 |
| `PT-BW-GW` | 1,241.2 | 6,797.8 | 0.2191 | 1.3461e9 | 0.119 / 0.030 | 1.4052 | mechanism |
| `PT-BW-GE` | 686.4 | 1,415.3 | 0.5820 | 1.0373e9 | 0.146 / 0.037 | 1.0684 | 1.3280 |

Worked, `PT-BW-W`: `D = 9.558 × 10 + 400 + 902.6 + 56.5 + 98.3 = 1,553.0`, `L = 9.558 × 40 +
40 × 73.7 = 3,330.3`, `P_u = 1.2 D + 1.6 L = 7,192.1`, `EI = 1.6410e9 / 1.2591 = 1.3033e9`,
`Pc,rigid = π² × 1.3033e9 / (2.1 × 91.94)² = 345,084`; at 1.0", `R = 4.6047e6 × 91.94 /
1.3033e9 = 0.3248`, `Pc,flex = 345,084 / (1 + 3/0.3248) = 33,713`, `δ = 1 / (1 − 7,192.1 /
25,285) = 1.3975`. No verdict moves: GW is still over 1.4 at the stiff end (rows history).

## Addendum 2026-09-24 — the carriers stop at the landing header

`BM-BW-FC`/`-FE` now hang in `BM-BW-LAND-HDR`'s south face, so each is 4.5" shorter. Each
floor beam's strip loses `0.375 × 1.164 = 0.4365` ft², and its share to each of the six piers
goes `2 × 12.165 / 6 = 4.055` → `2 × 11.7285 / 6 = 3.9095`. The tributary is **9.412** (W/E) and
**9.098** (GW/GE). k_θ and L are unchanged; EI moves only through β.

| column | D | P_u | β | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|
| `PT-BW-W` | 1,551.5 | 7,181.0 | 0.2593 | 1.1011 | 1.3967 |
| `PT-BW-E` | 996.7 | 1,798.4 | 0.6651 | 1.0259 | 1.0792 |
| `PT-BW-GW` | 1,239.7 | 6,786.7 | 0.2192 | 1.4043 | mechanism |
| `PT-BW-GE` | 684.9 | 1,404.2 | 0.5853 | 1.0678 | 1.3246 |

Worked, `PT-BW-W`: `D = 9.412 × 10 + 400 + 902.6 + 56.5 + 98.3 = 1,551.5`, `L = 9.412 × 40 +
40 × 73.7 = 3,324.5`, `P_u = 7,181.0`, `EI = 1.6410e9 / 1.2593 = 1.3031e9`, `Pc,rigid =
345,029`; at 1.0", `R = 0.32488`, `Pc,flex = 345,029 / 10.2342 = 33,713`, `δ = 1 / (1 − 7,181.0
/ 25,285) = 1.3967`. No verdict moves.

## Addendum 2026-09-30 — `PT-BW-W` / `-GW` at 14" round

The west landing piers went 12" → 14" round for the cast-in CBSTQ66Z-SDS2's 3" side cover
(`canopy_west_band.md` §5e). Three terms move: the shaft self weight (× 196/144), I_g
(`π × 14⁴ / 64 = 1,885.7` in⁴, 0.4 E_c I_g = 3.0402e9), and the pole's k_θ, which is §3a's
solve with b = 14/12'. The wall line load is 97.7 lb (`north_entry_piers.md` §2). L unchanged.

| column | D | P_u | β | EI | k_θ 0.25" / 1.0" | R 0.25" / 1.0" | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `PT-BW-W` | 1,876.4 | 7,570.9 | 0.2974 | 2.3433e9 | 2.0893e7 / 5.2233e6 | 0.8197 / 0.2049 | 1.0820 | 1.3413 |
| `PT-BW-GW` | 1,453.2 | 7,042.9 | 0.2476 | 2.4368e9 | 3.0044e6 / 7.5111e5 | 0.0746 / 0.0186 | 1.3510 | mechanism |

Worked, `PT-BW-W` at 1.0": `P_u = 1.2 × 1,876.4 + 1.6 × 3,324.5 = 7,570.9`, `EI = 3.0402e9 /
1.2974 = 2.3433e9`, `Pc,rigid = π² × 2.3433e9 / (2.1 × 91.94)² = 620,436`, `R = 5.2233e6 ×
91.94 / 2.3433e9 = 0.2049`, `Pc,flex = 620,436 / (1 + 3/0.2049) = 39,673`, `δ = 1 / (1 −
7,570.9 / (0.75 × 39,673)) = 1.3413`. `PT-BW-GW` at 0.25": `Pc,flex = 1,489,963 / (1 +
3/0.0746) = 36,148`, `δ = 1 / (1 − 7,042.9 / 27,111) = 1.3510`; at 1.0" `0.75 × 9,204 = 6,903
< P_u`, a mechanism. No verdict moves: the landing is tied (`north_entry_piers.md` §10), and
these rows stay arithmetic only.

## Addendum 2026-10-13 — the interior garage landing is gone

The garage landing and its carriers went with the outswing `D-G-SERVICE`
(`garage_service_door_outswing.md`). Each of the four landing piers loses 3.91 ft² of deck:
`D −39.1`, `L −156.4` (`north_entry_piers.md` §6). The wall line load above `W`/`GW` reads
105 lb (it was 97.7). k_θ, L and I_g are unchanged, and EI moves only through β = 1.2D/P_u.

| column | D | L | P_u | β | EI | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PT-BW-W` | 1,844.3 | 3,168.1 | 7,282.1 | 0.3039 | 2.3316e9 | 1.0787 | 1.3242 |
| `PT-BW-E` | 957.7 | 220.1 | 1,501.4 | 0.7654 | 9.2951e8 | 1.0220 | 1.0658 |
| `PT-BW-GW` | 1,421.1 | 3,155.5 | 6,754.1 | 0.2525 | 2.4273e9 | 1.3318 | 46.32 |
| `PT-BW-GE` | 645.8 | 207.6 | 1,107.1 | 0.7000 | 9.6531e8 | 1.0529 | 1.2398 |

Worked, `PT-BW-GW` at 1.0":
- `Pc,rigid = π² × 2.4273e9 / (2.1 × 60.5)² = 1,484,157`
- `R = 7.5111e5 × 60.5 / 2.4273e9 = 0.01872`
- `Pc,flex = 1,484,157 / (1 + 3/0.01872) = 9,204`
- `0.75 × 9,204 = 6,903`, which now exceeds `P_u` by 149 lb
- `δ = 1 / (1 − 6,754.1 / 6,903) = 46.3`

It is no longer a mechanism, but a magnifier of 46 is unstable in every practical sense. No
verdict moves: the landing is tied (`north_entry_piers.md` §10h), and these rows stay
arithmetic only.


## 2026-10-15 actual composite thickness addendum (landing arithmetic only)

The entry deck stays 0'-0, but Trex's actual 0.94 inch thickness raises its supporting
wood and pier tops by 0.06 inch. PT-BW-GW's exposed length becomes **60.56 inch**.
The shaft's added self-weight gives P_u **6,754.904 lb**; EI is **2.427181025e9 lb-in²**.
At the soft band end k_theta remains **751,092.455 lb-in** (the buried soil profile and
pad did not change). Reapply §0's series-spring arithmetic:

- Pc,rigid = π² EI / (2.1 L)² = **1,481,124.586 lb**.
- R = k_theta L / EI = **0.0187403241**.
- Pc,flex = Pc,rigid / (1 + 3/R) = **9,194.814 lb**.
- δ = 1 / (1 - P_u / (0.75 Pc,flex)) = **48.8372**; stiff end **1.33234**.

This updates the dated 46.32 reproduction, without changing its verdict or reviving a
retired load path. These landing-pier rows remain arithmetic only: the active landing
is laterally tied to the garage, as §10h/§10i of north_entry_piers.md describe.

## Addendum 2026-10-25 — `W-BW-SCREEN`'s east thin brick (landing arithmetic only)

The veneer took the screen wall 30.54 → 75.23 plf, and the panel's 2.05' past the sill is now
weighed onto its chords too (`north_entry_piers.md` §2). The share above each of `W`/`GW`
goes 104.55 → 282.76 lb, so `D +178.2`. L, k_θ, I_g and both exposed lengths are unchanged;
EI moves only through β = 1.2D/P_u.

| column | D | L | P_u | β | EI | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PT-BW-W` | 2,023.2 | 3,168.1 | 7,496.8 | 0.3239 | 2.2965e9 | 1.0816 | 1.3378 |
| `PT-BW-GW` | 1,600.0 | 3,155.5 | 6,968.8 | 0.2755 | 2.3835e9 | 1.3467 | — |

Worked, `PT-BW-GW` at 1.0" (L 60.56"):
- `EI = 2.4019e9 × 1.2657 / 1.2755 = 2.3835e9`
- `Pc,rigid = π² × 2.3835e9 / (2.1 × 60.56)² = 1,454,479`
- `R = 7.5109e5 × 60.56 / 2.3835e9 = 0.019084`
- `Pc,flex = 1,454,479 / (1 + 3/0.019084) = 9,193.9`
- `0.75 × 9,193.9 = 6,895.4`, **73.5 lb under** `P_u`: no δ, a mechanism at the soft end

No verdict moves: `GW` was already OVER, the landing is tied (`north_entry_piers.md`
§10h), and these rows stay arithmetic only.

`W`'s D before this addendum was 1,946.0 in the engine, not the 1,945.3 an earlier draft of
it printed; that 0.7 lb slip sat inside the old pin's tolerance.

> **UNVERIFIED.** This addendum, the layer table in `north_entry_piers.md` §2 and the test
> pins share one author. The run and the share (565.5 lb, 282.75 lb a column) were re-worked
> by hand from the plan geometry and agree with the engine's 282.76; the rest is
> self-consistency, not an oracle. Needs an independent re-work before it is cited.

### Face-membrane simplification, 2026-10-25

Omitting the 0.50 kg/m² face liquid membrane reduces the above wall to **74.84 plf**,
with **563.0 lb** total delivery and **281.48 lb** per column (−1.27 lb D each).
Using the same L, base springs and section, the revised arithmetic is:

| column | D | L | P_u | β | EI | δ 0.25" | δ 1.0" |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PT-BW-W` | 2,021.9 | 3,168.1 | 7,495.3 | 0.3237 | 2.2967e9 | 1.0816 | 1.3377 |
| `PT-BW-GW` | 1,598.8 | 3,155.5 | 6,967.3 | 0.2754 | 2.3838e9 | 1.3466 | — |

At GW's soft end, Pc,flex = 9,193.8 lb; 0.75 Pc = 6,895.3 lb remains **72.0 lb**
under P_u. The existing verdicts and the addendum's independent-review limitation remain.

## Addendum 2026-10-31 — the landing came in 3 3/8"

The canopy column line moved east onto the garage truss line, so the landing deck is
3.3021' wide and the seat beams 3.0729' (`north_entry_piers.md` §10k). `PT-BW-GE`'s deck
share falls with them: D 646.43 -> 642.08 lb, L 207.54 -> 190.14 lb. The pole, k_θ and L
(60.56") do not move; P_u and the creep factor do:

```
P_u = 1.2 x 642.08 + 1.6 x 190.14 = 770.50 + 304.22 = 1,074.72 lb      (was 1,107.78)
β   = 770.50 / 1,074.72 = 0.7169      EI = 1.6410e9 / 1.7169 = 9.558e8
Pc,rigid = π² x 9.558e8 / (2.1 x 60.56)² = 9.4334e9 / 16,174 = 583,250
0.25"  R = 2.5085e6 x 60.56 / 9.558e8 = 0.15894   Pc = 583,250 / (1 + 3/0.15894) = 29,346
       δ = 1 / (1 − 1,074.72 / (0.75 x 29,346)) = 1 / 0.95117 = 1.0513
1.0"   R = 0.03974                                  Pc = 583,250 / (1 + 3/0.03974) =  7,624
       δ = 1 / (1 − 1,074.72 / 5,718) = 1 / 0.81205 = 1.2315
```

Still arithmetic only (the landing piers left the register 2026-09-21). W, E and GW move by
the same few percent of P_u (W 1.0817 -> 1.0813, 1.3382 -> 1.3361) and stay inside their
pinned tolerances.

## Addendum 2026-10-31b — every north-entry column one pack shorter (C3-E13)

The landing piers and the cast canopy columns stop 3/4" under their soffits so the SS316 pack
is a solid (`north_entry_piers.md` §12). Pads, pad tops and grade do not move, so each pole's
buried profile is unchanged; the head comes 3/4" nearer grade (W/E/GW/GE 18.56" → **17.81"**
= 1.48417'; RE/RNE 9.17708' → **9.11458'**) and the shaft loses 3/4". With §3a's integrals:

```
                 W           E           GW          GE          RE          RNE
L (in)           91.2475     91.2475     59.81       59.81       197.375     197.375
D / P_u (lb)     2,014.7 /   946.24 /    1,591.73 /  634.72 /    2,337.72 / as RE
                 7,457.1     1,458.14    6,931.1     1,065.88    7,522.07
β = 1.2D/P_u     0.3242      0.7787      0.2756      0.7146      0.3729
EI (lb-in²)      2.2959e9    9.2258e8    2.3834e9    9.5710e8    1.1953e9
Pc,rigid         617,114     247,985     1,491,103   598,782     68,666
I1 / I2 / I3     31.777 /    28.656 /    15.146 /    12.125 /    38.639 /    42.556 /
                 154.990 /   142.257 /   48.840 /    38.417 /    223.623 /   254.346 /
                 846.721     788.278     173.768     135.016     1,446.943   1,688.253
det              2,884.08    2,351.64    246.49      161.22      5,900.81    7,152.82
Δ_base 0.25"     3.9781e-4   4.5134e-4   1.1904e-3   1.4253e-3   1.2334e-3   1.1487e-3
k_θ 0.25"        2.0930e7    1.8448e7    3.0051e6    2.5098e6    3.1586e7    3.3913e7
R 0.25" / 1.0"   0.8318 /    1.8245 /    0.0754 /    0.1568 /    5.2158 /    5.6000 /
                 0.2080      0.4561      0.0189      0.0392      1.3040      1.4000
Pc,flex          133,967 /   93,783 /    36,563 /    29,749 /    43,593 /    44,713 /
                 40,005      32,729      9,312       7,725       20,804      21,848
δ 0.25" / 1.0"   1.0802 /    1.0212 /    1.3382 /    1.0502 /    1.2988 /    1.2892 /
                 1.3307      1.0632      131.95      1.2254      1.9309      1.8486
```

e.g. W at 0.25": `u0 = (846.721 + 154.990 x 1.48417)/(14,400 x 2,884.08) x 12 = 3.1112e-4 in`,
`θ = (31.777 x 1.48417 + 154.990)/(14,400 x 2,884.08) = 4.8675e-6`, `Δ = 3.1112e-4 + 4.8675e-6
x 1.48417 x 12 = 3.9781e-4`, `k_θ = 91.2475²/3.9781e-4 = 2.0930e7`, `R = 2.0930e7 x 91.2475 /
2.2959e9 = 0.8318`, `Pc = 617,114/(1 + 3/0.8318) = 133,967`, `δ = 1/(1 − 7,457.1/100,475) = 1.0802`.

**GW's soft end is no longer a mechanism**: 0.75 x 9,312 = 6,984 lb against P_u 6,931.1, so
1/δ = 1 − 6,931.1/6,984 = 0.0076 (δ ≈ 132). It was 72 lb under; the shorter shaft is stiffer.
Still OVER (δ 132 at the soft end is far past 1.4; the stiff end reads 1.338), and still
arithmetic only.

**§10 presumed n_h at RE/RNE** (b = 1 ft, head 9.11458'): `I1 34.722, I2 192.901, I3 1,205.63,
det 4,651.4`; `u0 = (1,205.63 + 192.901 x 9.11458)/(14,000 x 4,651.4) x 12 = 5.4617e-4`, `θ =
7.8223e-6`, `Δ = 1.4017e-3`, `k_θ = 197.375²/1.4017e-3 = 2.7792e7`, `R = 4.5893`, `Pc,flex =
68,666/(1 + 3/4.5893) = 41,523`, `δ = 1/(1 − 7,522.07/31,142) = 1.3185`: increment 0.3185/0.40
= **0.80**, OK (was 0.81). The garden rows move in their fourth figure (R 6.609 → 6.556 front).


## Addendum 2026-12-25 — the pole starts at the ground beside its pad

`entry_column_base_fixity.md` §10: `PT-BW-RE` stands in 8.1667' with its head 9.2813' up, `PT-BW-RNE` in
7.8333' with its head 9.6146' up (both were 8.3333' and 9.1146'). §10's presumed n_h, 14,000 lb/ft^4 on
b = 1 ft, by the rigid-pile closed form, `tip = [18/D^2 + 48 h/D^3 + 36 h^2/D^4] / n_h`:

```
RE    (0.2699 + 0.8179 + 0.6972) / 13,997 x 12 = 1.5303e-3 in    k_th 197.375^2 / 1.5303e-3 = 2.5457e7
      R 4.2037;  Pc 68,666 / (1 + 3/4.2037) = 40,070;  d 1/(1 - 7,522.07/30,052) = 1.3339   increment 0.334/0.40 = 0.835
RNE   (0.2934 + 0.9601 + 0.8839) / 13,997 x 12 = 1.8324e-3 in    k_th 2.1260e7
      R 3.5107;  Pc 37,026;  d 1/(1 - 7,522.07/27,769) = 1.3715                              increment 0.372/0.40 = 0.929
```

The code-anchored band (§3, stepped to the pad's width), from ΣH and ΣM on the pressure `n_h z b (u0 - th z)`
summed over the depth by a script outside the engine: RE 1.3117 / 2.0504, RNE 1.3291 / 2.2336.

## The screen's weight

The screen weighs 37.57 plf and each west chord receives 162.99 lb: `north_entry_piers.md` §2a. At that load the
retired cast-column spring example reads W stiff/soft magnifiers 1.078/1.321 and GW 1.327/33.52 (GW still OVER;
5.55 lb less on the chord is 1.2 x 5.55 / (0.75 x 9,270) = 0.00096 on 1/δ, from 1/34.76 to 1/33.64; the screen's
south end moving 1/2" north on 2026-11-18 takes 0.66 lb more off, 1.2 x 0.66 / 6,952.5 = 0.00011, 1/33.52;
the 7/16" ZIP the same day takes the screen to 35.65 plf, 156.74 lb a chord: 6.25 lb off is 1.2 x 6.25 / 6,952.5 =
0.00108, 1/32.35; the landing growing 3/16" with the column line puts 1.84 lb of P_u back, 0.00026, and the engine
reads 1/32.63 — that last share is the engine's figure, not re-derived here):
test oracles for the retired variant, not verdicts on the active pinned canopy posts.
