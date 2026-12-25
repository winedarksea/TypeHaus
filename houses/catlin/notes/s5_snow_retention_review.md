# S-5! canopy review — online resources and owner-supplied load tables, 2026-11-10

Owner direction: use online resources only; no supplier contact. The model and
component budget are resolved below. **The clamps now pass** on the triangular drift
integral (2026-11-14, last section: 3,182 lbf against 4 × 863, d/c 0.922, ideal
sharing). Rail/end reactions and the panel attachment remain ungraded.

## Modeled installation

East canopy clamp line: x = 31 ft, 4 inches inside the roof footprint eave
(3.80 inches inside the field metal edge). The old x = 30.5 ft line was about
10 inches inboard. [ColorGard 2.0 instructions, revision 110426](https://3482954.fs1.hubspotusercontent-na1.net/hubfs/3482954/Resources/Product%20Documents/Snow%20Retention/ColorGard%202.0/ColorGard-2-0-%20Installation%20013125%20WEB.pdf)
place clamps 3–6 inches from the eave. The 62-3/8-inch rail has four full S-5-N
supports at 16-inch centers, with a 7-15/16-inch south cantilever and a 6-7/16-inch
north cantilever. These meet the instructions' 42-inch maximum spacing, 8-inch end
cantilever and two-support minimum for cut sections. This establishes installation
geometry, not allowable snow load.

The nine remaining garage/canopy Mini clamps occupy the northwest, northeast and
southwest corners. Three southeast Minis are omitted per owner direction because
that corner carries ColorGard. This is not an engineered equivalence between
snow-retention and wind-clamp locations; the house's authored uplift schedule still
needs a wind design. Twelve house Minis remain, for **21 Minis total**.

Roof clamps and ColorGard share an open-throat clamp body. Full N length is
2 inches; Mini length is 1.18 inches. Pitch and height follow the resolved roof pan
and seam; the former garage elevation of 7 ft 11.44 in was stale.

## Compatibility and pan support

The modeled panel is Metal Sales Image II, 24 ga steel, 16-inch coverage with a
1-inch seam. The [S-5-N product page](https://www.s-5.com/products/s-5-n-clamps/)
specifies the N for 1-inch nail-flange profiles, with full clamps for snow retention.
S-5!'s hosted [Los Angeles RB12 bulletin](https://3482954.fs1.hubspotusercontent-na1.net/hubfs/3482954/Codes%20and%20Certifications/RB12%20S-5%20Clamps_01-24-22%20%28la_country%29.pdf)
explicitly lists N Mini on **Image II 24 ga**: 1,064 lb parallel ultimate and
1,577 lb uplift ultimate, at 115 in-lb installation torque. Those are ultimate
values in a jurisdiction-specific bulletin, not allowable snow-retention loads
for our full N clamps. They support the profile match without supplying the
full-N design value subsequently supplied below. Do not substitute Mini, another gauge, or an
ultimate value for the full N's allowable drag capacity.

### Owner-supplied S-5! load tables

On 2026-11-10 the owner supplied screenshots from the authenticated
[S-5! load-test table](https://calculators.s-5.com/load-tests), filtered to Metal
Sales Image II. The parallel screenshot explicitly shows its orientation; the
owner confirmed the earlier screenshot is normal-to-seam uplift. These values
are transcribed from the supplied images, rather than independently retrieved
through the login. All rows show **115 in-lb test screw tension**; that is a test
condition, not a field installation torque specification. Failure-mode letters
are reproduced without interpretation because the supplied images omit the key.

| Direction | Clamp | Steel gauge | Ultimate (lbf) | Safety factor | Displayed allowable (lbf) | Failure mode |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Parallel | S-5-N | 24 | 1,726 | 2 | **863** | F |
| Parallel | S-5-N | 26 | 826 | 2 | 413 | B |
| Parallel | S-5-N Mini | 26 | 689 | 2 | 345 | B, D, F |
| Parallel | S-5-S | 24 | 1,391 | 2 | 696 | B, F |
| Uplift | S-5-N | 26 | 1,107 | 3 | 369 | D |
| Uplift | S-5-N Mini | 26 | 741 | 3 | 247 | D |
| Uplift | S-5-S Mini | 24 | 993 | 3 | 331 | C, D |
| Uplift | S-5-S Mini | 26 | 965 | 3 | 322 | C, D |

The **863 lbf parallel allowable** matches the specified full N and 24 ga panel,
closing the missing clamp snow-drag datum at the displayed safety factor of 2.
The screenshots do not establish 24 ga **N Mini uplift** capacity: the 24 ga
uplift row is S Mini, a different clamp. However, the RB12 bulletin cited above
does supply the exact N Mini / Image II 24 ga uplift test datum: **1,577 lbf
ultimate**, report **MET-071019-1 RP1**, with clamp fabrication identifiers
NG73-A-1-A and NG73-A-0-A. Thus locating a published test value is complete.
RB12's own design requirements specify safety factor **4**, giving **394.25 lbf
allowable** under that bulletin's method. Do not mix this with the screenshots'
safety factors or assume that the Los Angeles approval establishes local
acceptance. Retain the separate check of applicable product revision, design
basis, corner-zone wind demand and panel/fastener load path; this is not a
completed wind-clamp design or PVKIT assembly capacity check.

SnoClip 2.0 II fits the 1-inch seam. The three modeled rubber feet bear on flat pan
intervals clear of striations, over a continuously sheathed roof with 19/32-inch
plywood and membrane. There is no unsupported purlin bay beneath them. The
[ColorGard product notice](https://www.s-5.com/products/colorgard/)
requires adequately supported toes and prohibits use where panel deflection lets
the clip rotate beneath the rail. Continuous decking and geometric clearance
support the choice; foot contact with the modeled sheet alone does not prove
acceptable loaded deflection.

## Tributary snow and row count

The garage and canopy are coplanar. Garage snow is adjacent along the ridge,
rather than dropping from a higher garage roof onto the canopy. The higher HOUSE
causes the drift. `preferences.toml` carries 73.7 psf canopy-average design snow,
including a drift extending into the southern garage. Ground snow is 50 psf and
must not replace the roof design load.

[S-5!'s calculation explanation](https://knowledge.s-5.com/knowledge/how-to-calculate-snow-retention-on-roofs-over-12/12-pitch)
gives downslope force as vertical snow weight times the sine of roof angle. Here
sin(atan(4/12)) = 0.31623. From x = 31 ft to the x = 18 ft ridge is a 13-ft
horizontal run. Even the narrow strip immediately upslope of the rail has
13 × (62.375/12) = 67.57 sf plan area. At 73.7 psf that is **1,575 lb drag**.

The MCA's [Metal Roof Design for Cold Climates, Figure 12](https://blog.s-5.com/hubfs/MCA-ColdClimates-Nov-20-2023-04-31-10-1756-PM.pdf?hsLang=en-us),
hosted by S-5!, illustrates an approximate 45-degree tributary wedge at 4:12 and
requires checking panel pinning for isolated entry guards. Applying a screening
assumption of boundaries widening 45 degrees in the roof surface gives a larger wedge: integrate the width
`62.375/12 + s + min(s, 7.625/12)` over the slope, with `s = t*sqrt(1+(4/12)^2)`
and horizontal `t = 0..13 ft`. The south boundary clips at the canopy rake;
the north boundary extends into the garage. Result: **164.71 sf plan area**,
including **87.86 sf on the garage** north of its south cladding line. Uniform
73.7 psf on that wedge gives **3,839 lb drag**. This is an explicit screening
assumption, not a confirmed tributary boundary or drift integration: 73.7 psf is
a canopy average, and actual pressure varies along the ridge. It demonstrates why
a doorway-width strip and four equally loaded clamps cannot be presumed adequate.
The full drift distribution, rail bending, end reactions and panel attachments
must all enter the final check.

Using the owner's exact 24 ga full-N datum, four clamps provide an aggregate
allowable of **4 × 863 = 3,452 lbf**, assuming all four can reach that allowable
simultaneously. The 3,839 lbf screening demand exceeds this sum by **387 lbf
(11.2%)**. Even ideal equal sharing therefore fails this screening case; actual
rail and end reactions can govern sooner. The narrow-strip demand of 1,575 lbf
is below the sum but excludes the adjacent garage tributary area. Dividing the
wedge demand by 863 gives 4.45, or at least five fully effective clamps for this
screen alone. That is not a five-clamp layout or a row-count design: the current
rail has four seam supports, and adding rows changes load distribution and must
also satisfy rail, panel and attachment limits. **Superseded by the triangular
integral below**, which the uniform 73.7 psf overstated.

The [S-5! snow calculator](https://calculators.s-5.com/snow-project) requires login.
No supplier was contacted.

## Final clamp check — the triangular drift integral (2026-11-14)

Oracle for `structural.snow_retention_capacity`. Same 45° wedge as above; the load is
now the real ASCE 7 §7.7 triangle of `north_entry_piers.md` §3, not its canopy average.

**Load.** Balanced B = 42 psf on the whole wedge, garage included (§3's C_t 1.2; the
garage heater is intermittent, and a heated C_t of 1.0 would only lower it). Drift surcharge P = 50.3 psf at its peak, falling linearly
to zero over w = 9.8 ft northward. The peak is laid on the canopy's **south footprint
edge**, y_d = 37.21875 ft, as `snow_drift.drift_reach` and §3a lay it: 0.615 ft north
of the cladding face, so the triangle is shifted onto the wedge — conservative. With
z = y − y_d:

    p(z) = B + P(1 − z/w)   for 0 ≤ z ≤ w;      p = B   beyond.

**Geometry** (resolved model). Clamp line x = 31.0 ft, ridge x = 18.0 ft, so T = 13.0 ft
of horizontal run. Rail a = 37.85417 to b = 43.05208 ft (L = 62.375" = 5.19792 ft); the
rake is the drift origin, so the south clip is c = a − y_d = 7.625" = 0.63542 ft. The
north side runs on onto `RF-GARAGE` (coplanar, to y = 68.55 ft, never reached).
k = √(1 + (4/12)²) = 1.054093; sin θ = 1/√10 = 0.316228. At horizontal distance t
upslope the wedge spans ℓ(t) = a − min(kt, c) to u(t) = b + kt.

**Plan area** (checks the screen): A = LT + kT²/2 + cT − c²/(2k)
= 67.5729 + 89.0708 + 8.2604 − 0.1915 = **164.713 sf**, as above.

**Balanced:** V_b = 42 × 164.713 = **6,917.93 lb**.

**Drift.** Let D(z) = ∫₀ᶻ(1 − ζ/w)dζ = z − z²/(2w) for 0 ≤ z ≤ w, and w/2 beyond. Then
∫∫(1 − z/w)⁺ dy dt = ∫₀ᵀ [D(z_u) − D(z_ℓ)] dt.

- North edge: z_u = z₀ + kt, z₀ = b − y_d = 5.83333 ft. It reaches w at
  t₁ = (9.8 − 5.83333)/k = 3.76311 ft.
  ∫₀^t₁ D dt = [(w² − z₀²)/2 − (w³ − z₀³)/(6w)]/k = (31.00611 − 12.63090)/k = 17.43226.
  ∫_t₁^T D dt = (w/2)(T − t₁) = 4.9 × 9.23689 = 45.26076.
- South edge: z_ℓ = c − kt until t = c/k, then 0.
  ∫ D dt = (c²/2 − c³/(6w))/k = (0.201877 − 0.004363)/k = 0.18738.
- Net 17.43226 + 45.26076 − 0.18738 = 62.50564 ft²; V_d = 50.3 × 62.50564 = **3,144.03 lb**.

**Drag.** V = 10,061.96 lb; W·sin θ = 10,061.96 × 0.316228 = **3,181.87 lbf**. Of that,
4,140 lb vertical (1,309 lbf drag, 41%) lies on the garage north of y = 43.146 ft
(numerical split, not an oracle figure).

**Clamps.** Four S-5-N on the rail (`snow_retention_layout`), 863 lbf each (table
above): 3,452 lbf. **d/c = 3,181.87 / 3,452 = 0.922, PASS**, 270 lbf to spare,
assuming the four share equally. No layout change.

**Level wedge** (a roof no drift reaches: P = 0). Not this house. A 64" rail 16" below the
ridge of a 96"-wide gable rising 1.0 m in 1.2192 m, clear of both rakes: slope 0.8202,
k = 1.29335, sin θ = 0.8202/k = 0.63417; L = 5.3333 ft, T = 1.3333 ft.
A = LT + kT² = 7.1111 + 2.2993 = 9.4104 sf; at B = 42 psf, V = **395.24 lb** and the drag
395.24 × 0.63417 = **250.65 lbf**.

**Still ungraded — missing inputs, named in the finding:** the ColorGard 2.0 rail's
bending and support/end reactions (a continuous rail on four supports with
cantilevers does not share equally, and the garage share arrives at the north end),
and the Image II panel's attachment to the deck carrying the drag. Both need S-5!'s
rail section/allowables and Metal Sales' clip/fastener drag values, neither public.

## Online component budget

Observed USD prices, excluding tax, freight, installation and design, on 2026-11-10:

| Component | Quantity | Unit price | Extension |
| --- | ---: | ---: | ---: |
| ColorGard 2.0 unpunched, 92 inches, splice included | 1 | $39.35 | $39.35 |
| VersaClip 2.0 | 4 | $1.95 | $7.80 |
| SnoClip II 2.0 | 3 | $3.55 | $10.65 |
| Full S-5-N | 4 | $7.05 | $28.20 |
| Hardware subtotal | | | **$86.00** |

Sources: [Big Rock ColorGard components](https://www.bigrocksupply.com/s-5-colorgard-2-0-snow-retention-system.aspx)
and [N clamps](https://www.bigrocksupply.com/store/c/3326-S-5-N.aspx). The SnoClip
page shows inconsistent base-price text; use its displayed $3.55 sale price as a
snapshot, not a guaranteed checkout price. ColorStrip remains an $8–16 allowance,
so the displayed-price assembly plus strip is **$94–102 before exclusions**.
The model budget keeps contingency in its upper unit ranges. Mini clamps are
listed at $6.08 each: 21 × $6.08 = $127.68 for the separate wind-clamp scope.
Prices cover the provisional quantities and do not establish sufficient coverage.
