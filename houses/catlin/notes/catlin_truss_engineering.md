# The catlin truss — engineering basis for an engineer's review and stamp

**House:** catlin, Minnesota (MN 2020 Residential Code, adopting the 2018 IRC).
**Element:** the exterior wall's cladding stand-off — one tier of flat horizontal 2x4 girts
carried on 4-1/2" blocks, standing in free air outboard of 4" of closed-cell spray foam.
Every number below is recomputed here from first principles, with the arithmetic shown, so a
reviewer can check the whole chain without opening the model.
**Oracle for:** `typehaus/wind.py`, reproduced by `tests/test_wind_loads.py` (§2, including
§2's mean-roof-height-above-lowest-ground); the `rafter/RF-*` deferral in
`engineering/deferred.py`; and **§3 for `checks/structural/girt_fastening.py`**
(`structural.girt_fastening`, a published read since 2026-11-22; no engineering item),
reproduced by `tests/test_girt_fastening.py`.
**What is asked of the reviewer:** this is a plain NDS connection design under IRC R301.1.3
engineered design. It is not a prescriptive furring schedule and does not claim to be one.
See §6 (Code path) for why IRC Table R703.15.1 is not the applicable provision.

**And one thing to read first, because it changes where a reviewer's attention belongs.**
This wall now has a **single load path**: one screw per crossing, and nothing else holds the
cladding to the building. There is no second tier, no second fastener pass and no nail. The
compensation is that the load is small and simple: the wall is vertical, so the cladding's
weight (~11 lb per crossing) acts PARALLEL to the sheathing, hung ~5-6" off its face. It
shears the block joint and **pries each block onto its screw** (§3.5a), on top of the wind
suction, so the screw is a withdrawal element with a small shear and a prying term, and §3
is the whole of the design. **The screw pattern is the one thing this wall cannot miss.**

---

## 1. The assembly

Two bands outboard of the 1/2" plywood sheathing, both 2x stock laid flat, both horizontal:

| band | depth off sheathing | what | material |
|---|---|---|---|
| A | 0 – 4" | ccSPF, ONE application, crossed by **the block**: three loose 3-1/2" x 3-1/2" x 1-1/2" offcuts stacked flat on the sheathing, over every OTHER stud, at every 24" course | KDAT |
| A' | 4 – 4-1/2" | the block's proud 1/2": the **continuous vent gap** behind every course | — |
| B | 4-1/2 – 6" | **the girt** — 2x4 flat, horizontal, 24" o.c., standing in free air; the cladding nailer and the window mount plane. One **8" SDWS22800DB** per crossing through girt + block + sheathing, 1-1/2" into the stud | KDAT |

Foam total 4", in one lift. Cladding face 6" proud of the sheathing at the mount plane and
7-1/4" at the panel face — **both unchanged from the two-tier wall**, which is why nothing
outside this wall moved when the tier was deleted. Windows are OUTIE: the mount plane is the
outer face of the girt.

**Why there is only one girt tier.** A second, inner tier — plain SPF 2x4 flat, buried in the
foam, with the outer tier's blocks bearing on it and a second screw into it — is rejected for
three reasons, in order of size:

1. **It sat directly on the sheathing**, so it gave its own screw no thermal break at all,
   and it cost a **10.9 % framing fraction in the first 1-1/2" of the foam** to hold up
   nothing but the tier above it. §7 prices that at R-2.7.
2. **The foam does not need backing.** IAPMO **ER-859** §3.3.4.2.2 permits 7-1/2" of the
   selected product on a vertical surface with nothing in it (ESR-4073 §4.4.2 gives a
   qualifying alternate 7-1/4") (self-weight ~0.05 psi against ASTM
   D1623 tensile adhesion of 32 psi and up); planed lumber in the foam is a shrinkage-crack
   interface, not a support. **ESL-1372** lists 3-3/4" of ccSPF between horizontal Z-girts
   screwed to studs at 28" o.c. — the same wall with a steel girt instead of a wooden one.
3. **Its rigidity contribution was nil.** ccSPF's racking bonus is its bond to the sheathing
   FACE, which is unchanged; a girt lying on that face adds no diaphragm.

**Materials are by exposure, and the rule got simpler.** Everything outboard of the sheathing
is now KDAT — the girt is a 3-1/2"-deep horizontal ledge behind the cladding that will
wet-cycle for the life of the wall, and the block plies stand in the same foam-face plane at
every crossing. The SPF tier that was encapsulated and never wet no longer exists, so there
is no longer an untreated piece anywhere out here. **KDAT on the girt and on the plies is
mandatory.**

**The block is a stack of three loose offcuts, not a machined spacer.** 3-1/2" x 3-1/2" x
1-1/2" pieces dropped on a snapped stud line and clamped by the girt screw — no tack, no
glue. Four things follow: the plies are cut from the girt stock at the saw; the block takes
the cladding's gravity as shear at its joint and a prying moment onto the screw (§3.5a, §4),
which the screw is graded for; the block's **proud 1/2"** is what holds the girt off the foam and IS the vent
gap; and its depth is read off the resolved stack by
`resolve/framing/truss_girts.py`, never authored, so moving the girt out in the assembly
moves the ply count, the screw length and the BOM row with it.

**The screw is one screw.** 8" x 0.220" through the girt (1-1/2"), the three plies (4-1/2")
and the sheathing (1/2"), 1-1/2" into the stud. It is **wood-to-wood with continuous lateral
support over its whole through-length** — no gap, no foam and no standoff in the path — which
is the failure mode IRC Table R703.15.1 tabulates and the reason that table's geometry does
not describe this wall. The foam is sprayed around it afterwards.

As built by the model: **1,385 blocks** (4,155 plies) and **1,379 screws** across the house,
one screw per station (6 blocks are door sill seats with their own screws), block on every OTHER stud and one near each end of every board (last section). The crossing tributary is
**32" x 24" = 5.33 ft2**, and every load below moves with it.

**Openings are framed the same way as the field, and this must not drift.** At every rough
opening the one KDAT band carries **jamb posts** (vertical, inner face ON the RO edge) and
**head and sill courses** (horizontal, spanning post to post), each standing on its own
three-ply offcut block at **≤ 24" centres** — on the king or jack, on the header above the
head, or on the rough sill framing below the sill, all of which are already there. The window
flange bears on those posts and courses at the 6" mount plane
(`notes/outie_window_truss_detail.md`).

**The buck is 3/8" plywood and carries no window load.** It lines the RO on four sides from
the sheathing face out to the mount plane; it dams the foam at the reveal, faces the reveal,
and carries the sill pan and the head flashing. **It is not a 6"-deep timber**, and it is not
what the window hangs on — the posts and courses are. Its thermal contribution is small for
the same reason it is not structural, and §7 gives the number, because the opposite is easy
to assume from a drawing.

**Two courses are not on the field module:**

- a **starter** at the bottom of the band. On a main-storey wall the band runs 13-7/16" below
  the sole plate, over the floor rim board, because that is where the cladding laps; the
  starter is the nailer for it. Its blocks bear on the **rim board**, not on a stud — 1-1/2"
  of thread into a 1-1/2" rim, the same penetration §3 designs to, into the same SPF. That
  is the one place in the wall where the screw does not reach a stud, and it is why
  the stud-lap measurement in `test_truss_girt_geometry.py` (`_stud_laps`) skips them;
- a **rake nailer** along each gable's raked top, with its own blocks on the same module. It
  closes the cladding's raked edge, which the courses below could only reach to within one
  board of. Its blocks stand behind it and bear on the double raked top plate; they are drawn
  square and cut on the rake on the job. Tributary on a rake block is bounded by the field's
  own 32" x 24" — the nailer is the top edge of the band, so it collects from one side only.

---

## 2. Loads

### Wind (governs)

ASCE 7-16 Components & Cladding, Minnesota Risk Category II.

- V<sub>ult</sub> = 115 mph; Exposure **C** (taken conservatively — the site is Exposure B by
  surroundings, and the Exposure B numbers are given below for reference); mean roof height
  h = 30 ft; K<sub>z</sub> = 0.98, K<sub>zt</sub> = 1.0, K<sub>d</sub> = 0.85, K<sub>e</sub> = 1.0.

```
q_h = 0.00256 · K_z · K_d · V²
    = 0.00256 · 0.98 · 0.85 · 115²
    = 0.00256 · 0.98 · 0.85 · 13,225
    = 28.2 psf
```

- Wall zone 5 (corner), GC<sub>p</sub> = −1.4; GC<sub>pi</sub> = ±0.18 (enclosed):

```
p_ult = q_h · (GC_p − GC_pi) = 28.2 · (−1.4 − 0.18) = −44.6 psf
p_ASD = 0.6 · p_ult                                 = −26.7 psf   ← used everywhere below
```

- Wall zone 4 (field), GC<sub>p</sub> = −1.1: p<sub>ult</sub> = 28.2 · (−1.28) = −36.1 psf →
  **−21.6 psf ASD**.
- Positive (inward) pressure, GC<sub>p</sub> = +1.0: 28.2 · (1.0 + 0.18) = +33.3 psf →
  **+20.0 psf ASD**.
- Exposure B reference: K<sub>z</sub> = 0.70 → q<sub>h</sub> = 20.1 psf → −31.8 psf ult →
  **−19.1 psf ASD**. The design carries the Exposure C number, 40 % higher.

**Every check below uses the zone 5 corner suction, −26.7 psf ASD, over the whole house.**
That is deliberately conservative: the corner zone is a fraction of the wall area and the
field is 19 % lower.

### Mean roof height is above the LOWEST ADJACENT ground (2026-11-22)

ASCE 7-16 §26.2 measures the mean roof height above the ground at the building. The model's
roof heights are main-floor-datum heights, and the datum is not the ground: the site grade is
2'-10" below it and the sunken court floor (a `structure` spot elevation) is 9'-1-7/16"
below. The engine takes the lowest of the grade and every spot elevation **within 30 ft of the
above-grade wall footprint** (`wind.ADJACENT_GROUND_FT`; a far-off low spot cannot drive h).
The court floor stations stand 20 ft south of the south wall, so they count, and the court
**governs conservatively**: the court-facing wall really does stand on that floor, and the
canopy calcs always measured from it, so h is not measured two ways in one package. (Taking
`grade` stations only would give h = 25.64 + 3.33 = 28.97 ft.) Exposure B, by hand:

```
eave 20.9918 ft, ridge 30.2939 ft above datum     mean = 25.6428 ft
lowest ground = -(9 + 1.4375/12)                   = -9.1198 ft
h = 25.6428 + 9.1198                               = 34.7626 ft
K_h = 2.01 (34.7626 / 1200)^(2/7)                  = 0.73071     (was 0.66987 at 25.64 ft)
q_h = 0.00256 x 0.73071 x 0.85 x 115^2             = 21.0282 psf (was 19.2773)
zone 5 suction   21.0282 x (1.4 + 0.18) = 33.2246 psf ult  -> ASD 0.6 x = 19.9348 psf (was 18.2749)
zone 5 inward    21.0282 x (1.0 + 0.18) = 24.8133 psf ult  -> ASD 0.6 x = 14.8880 psf (was 13.6483)
zone 4 suction   21.0282 x (1.1 + 0.18) = 26.9161 psf ult  -> ASD 0.6 x = 16.1497 psf
```

+9.1 % on every wall C&C pressure. It moves `structural.cladding_wind` (outward 0.3437 against
58 psf, inward 0.3462 against 43) and `structural.veneer_cavity_width`'s pressure (19.93 psf,
still under R703.8.4.1's 30 psf, so the one-tie-per-2.67-sf area does not change).

### Dead

- 24 ga snap-lock standing seam ≈ **1.2 psf**; 26 ga exposed-fastener ribbed ≈ **0.9 psf**
  (the owner's likely substitution).
- SPF 2x4 ≈ **1.3 plf**.

### Tributary per crossing

One block on every OTHER stud (32" o.c. horizontally), girt courses at 24" o.c. vertically:

```
A = 32" x 24" = 768 in² = 5.33 ft²

suction  = 26.7 psf x 5.33 ft² = 142 lb   (Exposure C, the design basis — withdrawal)
suction  = 19.1 psf x 5.33 ft² = 102 lb   (Exposure B, what the site actually is)
pressure = 20.0 psf x 5.33 ft² = 107 lb   (bearing, block on sheathing; inward)
gravity  ≈ 1.2 psf x 5.33 ft² + a course's share of the girt's 1.3 plf ≈ 10 lb
```

A jamb-post block sees the same numbers: the posts are on the same panel and are blocked at
every course elevation the RO crosses, so at 24" or better.

**The tributary is 50 % larger than the 3.56 ft² of the two-tier wall**, and that is the
price of halving the screw count. It is paid in §3, where the utilisation rises and stays
well under one.

---

## 3. The girt crossing screw — the ONLY load path, and three limit states

**FastenMaster TimberLOK, 8", part TLOK08** — 0.189" shank, **2" thread** (ICC-ES ESR-1078,
revised 2026-12, Table 1A). Coating rated for ACQ-D at or below 0.40 pcf (§4.1.9 / Table 5),
which is what the KDAT girt it passes through requires.

(From here to the last section, quoted section numbers are the January 2026 text's. The December 2026 revision renumbers:
NDS adjustments §4.1.6, combined loading §4.1.8, corrosion §4.1.9, exposure Table 5, connection
geometry Table 6. Tables 1A to 4 read the same here.)

**ESR-1078 as opened 2026-11-22** (icc-es.org report directory, "Reissued January 2026, subject
to renewal January 2027", OMG, Inc. / MiTek, FastenMaster LOK Series Structural Wood Screws),
the rows this section reads, in the report's own words:

- **Table 1A**, OlyLog and TimberLOK dimensions and strengths: TLOK08 or LOG008, head marking F8.0,
  overall length 8", length of thread 2", unthreaded shank diameter 0.189", allowable fastener
  strength tensile 1,300 lbf, shear 940 lbf (shear "only to shearing in the unthreaded shank").
- **Table 2**, reference withdrawal design values W90 for installation into the face of the wood
  member, OlyLog/TimberLOK, minimum embedded thread length 1.25": 270 / 260 / 220 / 200 / 180 / 170
  lbf/in at specific gravities 0.57 / 0.55 / 0.5 / 0.46 / 0.43 / 0.42.
- **Table 3**, reference head pull-through design values (WH), OlyLog/TimberLOK, minimum side member
  thickness 1.5": 220 / 200 / 160 / 130 / 110 / 110 lbf at the same specific gravities.
- **§4.1.3**: the allowable load for a single-screw connection in tension is "the least of (a) the
  reference withdrawal design value given in Table 2, multiplied by the embedded thread length,
  and adjusted by all applicable adjustment factors; (b) the reference head pull-through design
  value given in Table 3, adjusted ...; and (c) the allowable screw tension strength given in
  Tables 1A through 1E."
- **§4.1.7**: the fasteners "may be used as alternates to hot-dip galvanized fasteners ... in wood
  chemically treated with waterborne alkaline copper quaternary, type D (ACQ-D), with a maximum
  retention of 0.40 pcf", limited to the exposure conditions of Table 6 (1: treated wood in dry
  use; 3: general construction, "no saltwater exposure"). **The girt order is KDAT at ACQ-D
  retention of 0.40 pcf or less.**
- **§3.2**: "Use of the screws in engineered wood products (EWP) other than those addressed above is
  outside the scope of this report" (the LSL studs, §3.6).

**Superseded 2026-09-12:** this was the Simpson SDWS22800DB. It is not a preference change —
see "the engagement check" below; the SDWS cannot clamp this stack, and nothing in the house
had ever written down the thread length that decides it.

### 3.1 The screw's length, term by term — and there are TWO stacks, not one

```
girt                  1-1/2"  \
block, three plies    4-1/2"  /  the CLAMPED STACK       6"
sheathing               1/2"     nailed to the stud
                      ------
through                 6-1/2"
screw                   8"
                      ------
into the stud           1-1/2"     <- the embedded thread the design is worked at
```

The distinction is the correction. **The sheathing is nailed to the stud**, so it is on the
stud's side of the joint and is not one of the members being drawn together. The clamped
stack is therefore **6.0"**, not the 6-1/2" a through-count gives. Everything below turns on
that number.

The stud is 5-1/2" deep, so 3" of penetration is available and the screw is nowhere near
bottoming out.

### 3.2 The engagement check — the one this note did not previously make

A lag-type screw draws two members together only if the members being clamped are spanned by
**plain shank**. Thread biting in the near member jacks it away from the far one and the
joint stands open, whatever the withdrawal number says.

```
required:  plain shank  >=  clamped stack

TimberLOK 8":   8" - 2" thread = 6.0" shank   vs  6.0" stack   ->  OK, exactly
SDWS22800DB:    8" - 3" thread = 5.0" shank   vs  6.0" stack   ->  1.0" of thread
                                                                   INSIDE the stack
```

**Every SDWS22 of 5" and longer has a 3" thread** — IAPMO UES ER-192 Table 1 (the 3" and
4" thread 1-1/2" and 2-3/8").
That is the fact this note was missing. An earlier draft cited ESR-2236, which is the
report for the SDS, not the SDWS. At 8" long the SDWS stands an inch of thread in the girt
and block and jacks the girt off its blocks; the fix at 10" (SDWS221000DB) restores the
engagement and the owner wants an 8" screw. TimberLOK's 2" thread clears the stack exactly
and starts where the stud does.

Rothoblaas HBS/TBS 8 mm was checked and rejected — 3-1/8" thread at every length, and
ESR-4645 is dry-service only. HECO TOPIX-plus has no US evaluation report.

### 3.3 Withdrawal from the stud

ESR-1078 **Table 2**, withdrawal per inch of embedded thread, SPF G = 0.42:

```
W      = 170 lb/in                          (ESR-1078 Table 2, published test value)
p      = 1-1/2" of embedded thread          (§3.1)
W'p    = 170 x 1.5 x C_D(1.6) x C_M(1.0)    =  408 lb
```

**Adjustment factors, read 2026-11-23 from the NDS 2018 itself** (AWC, "NDS 2018 with
commentary", Chapter 11 pp. 66-67 on awc.org, and the full 2018 text; the C_D table is
Table 2.3.2). ESR-1078 §4.1.2: the reference values "must be adjusted in accordance with the
requirements for dowel-type fasteners in Section 11.3 of the NDS ... including the wet
service factor, C_M, where applicable." And §4.1.3: the screw's tensile strength in Table 1A
is the third limit, and "when the capacity of a connection is controlled by the fastener
strength, the allowable connection strength must not be increased".

- **Table 11.3.1** (applicability): *withdrawal*, W' = W x C_D C_M C_t C_eg C_tn; *pull-through*
  (fasteners with round heads), W'H = WH x C_D C_M C_t; *lateral* Z' = Z x C_D C_M C_t C_g
  C_delta C_eg C_di C_tn. So C_D applies to all three.
- **Table 2.3.2**: ten-minute load, "Wind/Earthquake Load", C_D = **1.6**; permanent (dead)
  0.9. **11.3.2** caps connections at 1.6 "except when the capacity of the connection is
  controlled by metal strength", and 2.3.2's footnote 2 bars more than 1.6 for connections
  and water-borne-preservative-treated members. 1.6 is exactly the cap, never over it. The
  1,300 lbf Table 1A tension is metal strength: **no C_D**.
- **Table 11.3.3** (wet service, in-service moisture content over 19 percent): lag screws and
  wood screws in withdrawal **0.7**; "fasteners with round heads" in pull-through **0.7**;
  dowel-type lateral **0.7**.

**C_D is 1.6 (wind, combination 5) for this connection**, and this note originally kept 1.0 on
"a clause nobody has read". Now it is read; §3.5 applies it.

**C_M is 1.0 for withdrawal: the stud is dry.** The embedded thread lands in a stud inside a
continuous closed-cell foam air and water barrier (inboard of the sheathing, behind the
ccSPF). The girt is the other member and is wet-cycling (§3.4).

**Cross-check against the code's own equation**, printed the way
`notes/board_batten_girt_span.md` prints ER-309's DFL row:

```
NDS 2018 §12.2.1   W = 2,850 G² D = 2,850 x 0.42² x 0.189 = 95.0 lb/in   (unadjusted)
```

The tested 170 lb/in governs; the general equation is here so a reviewer can see the two are
the same order and the report is not an outlier.

**Minimum embedded thread.** Table 2's TimberLOK row is for at least **1.25"** of embedded
thread (it subsumes NDS §12.1.4.6's 6 D = 6 x 0.189" = 1.134"), against 1.5" embedded.
Satisfied; the check refuses the row below it.

### 3.4 Head pull-through of the girt

ESR-1078 **Table 3**, 1-1/2" side member. The girt IS that side member — a single flat 2x4
of KDAT at SG 0.55 — so the table's assumption is the built condition and not an analogy:

```
head pull-through = 200 lb          (Table 3, OlyLog/TimberLOK, 1-1/2" side member, SG 0.55)
```

The row is indexed by the SIDE member's specific gravity: 220/200/160/130/110/110 lb at SG
0.57/0.55/0.50/0.46/0.43/0.42. KDAT is Southern Pine (SG 0.55, NDS Table 12.3.3A), so 200. A
girt in SPF (0.42) would read **110 lb**, and `structural.girt_fastening` refuses an authored
value the row at the girt's SG does not support. **Wet service: C_M 0.70 on the girt's pull-through.** The report's values are dry (§4.1.2 names
C_M). The girt is a 3-1/2" ledge in the vented gap behind the panel that wet-cycles for the life of
the wall (the assembly says so, and `cladding_fastener` already grades the same girt at C_M
0.7), and the door-sill course reads the same factor on the same KDAT: one member is not graded
under opposite conditions by two checks. Table 11.3.3, "fasteners with round heads", pull-through,
in-service moisture content over 19 percent: **0.7**. With C_D 1.6 for wind (§3.3):

```
head pull-through = 200 x 0.70 x 1.6 = 224 lb
```

This is the *lowest* of the capacities and it is what governs. HeadLOK 8" (HLGM8) is
the recorded alternate: same 2" thread, flat head, 600 lb pull-through at SG 0.55 — three
times the margin. It is not specified because ESR-1078 Table 2 wants **2.0"** of embedded
thread for it, which needs the 1/2" ply counted on the stud side, and the report is silent
on sheathing. If the reviewer is willing to count it, HeadLOK is the better screw.

### 3.5 The demand, and the ratios

The site's own basis — **115 mph V_ult, Exposure B, Risk Category II** — at the building's
mean roof height **above the lowest ground, 34.76 ft** (§2; it was 25.64 ft above the
datum until 2026-11-22), worked in full in `notes/board_batten_girt_span.md` §2-§4 and
recomputed identically here because the panel and the screw carry **one** suction:

```
q_h      = 21.0282 psf
GC_p     = -1.4   (ASCE 7-16 Fig. 30.3-1, Zone 5 corner, at 1.33 ft^2 effective area)
GC_pi    =  0.18  (Table 26.13-1, enclosed)
strength = 21.0282 x (1.4 + 0.18)       = 33.2246 psf
ASD      = 0.6 x 33.2246                = 19.9348 psf      (ASCE 7-16 §2.4.1)

tributary = 32" x 24"                   = 5.3333 ft^2
simple    = 19.9348 x 5.3333            = 106.32 lb per crossing
```

**Continuity (2026-11-22, review C-7).** 106.32 lb is the SIMPLE-span reaction. The 2x4 girt is
continuous over the blocks and the panel is continuous over the girts, and from statics an
interior support takes more than wL: **1.25 wL** at the interior support of two equal spans
(5wL/4) for the girt, and for the panel, which runs over five or more girts, the worst
interior reaction over three or more equal spans: 3 spans 1.100, **4 spans 8/7 = 1.143**,
5 spans 1.132, many 1.134 (verifier, 2026-11-23: it first read 1.10, the 3-span value). The
screw is the interior support:

```
demand = 106.32 x 1.25 x 8/7           = 151.88 lb per crossing   (0.6W; was 97.47 lb, simple, h 25.64 ft)
```

### 3.5a Gravity prying, and the load combination (2026-11-23)

The wall is vertical, so the cladding's weight acts **parallel** to the sheathing, hung off its
face. It is not carried in bearing; each block tips about its bottom edge and the screw (at the
block's mid-height, 3.5"/2 = 1.75" above that edge) takes the moment as tension. Hand weights and
arms, measured off the sheathing face (stack: block 4.5", girt 1.5", panel profile up to 1.25"):

```
panel   1.2 psf x 5.333 sf                       =  6.400 lb  at 6.0 + 1.25/2 = 6.625"   42.40 in-lb
girt    1.5 x 3.5 x 32 in3 x 0.021676 lb/in3     =  3.642 lb  at 4.5 + 0.75   = 5.25"    19.12
block   3.5 x 3.5 x 4.5 in3 x 0.021676 (KDAT 600 kg/m3) = 1.195 lb  at 2.25"             2.69
                                                  ------                                -----
                                                  11.237 lb                              64.21 in-lb
screw tension from prying  = 64.21 / 1.75        = 36.69 lb
```

**ASCE 7-16 §2.4.1 combination 5, D + 0.6W**: the suction (tension) and the prying (also tension)
add, and the gravity shears the joint:

```
T = 151.88 + 36.69 = 188.57 lb tension          V = 11.24 lb shear
```

(Combination 7, 0.6D + 0.6W, has 0.6 x 36.69 = 22.0 lb of prying and is enveloped. Dead alone is
36.69 lb at C_D 0.9, shown as its own d/c.)

**Combined lateral and withdrawal, ESR-1078 §4.1.6 -> NDS 2018 eq. 12.4-1** (read 2026-11-23):

```
Z'a = W'p Z' / (W'p cos^2 a + Z' sin^2 a)     a = angle between the wood surface and the load
a   = atan(188.57 / 11.24) = 86.59 deg        W'p = 408 lb (above)      resultant R = 188.91 lb
Z'  = Table 4 lateral x C_D 1.6 x C_M 0.70
```

Table 4's row for a TimberLOK of minimum overall length 2-1/2" (footnote 4: full thread embedment not
required) has a 1-1/2" side member and 1" of main-member penetration; footnote 2 allows a thicker
side member where the row's main penetration is still achieved, and the stud takes 2" (1.5" of
thread plus the 1/2" sheathing). At SG 0.42 (the lower of stud 0.42 and girt 0.55) Z is 200 (parallel)
and **180 (perpendicular, the lower)**. ESR-1078 §5.4 puts NDS-*designed* lateral connections outside
the report; this reads the report's tabulated row, not an NDS yield calculation. It is a stated
reading of the table's footnote, and the one judgement in this subsection a reviewer should confirm.
`Z' = 180 x 1.6 x 0.70 = 201.6 lb`:

```
Z'a = 408 x 201.6 / (408 x 0.00354 + 201.6 x 0.99646) = 406.5 lb       R / Z'a = 188.91 / 406.5 = 0.465
```

| limit state (D + 0.6W) | demand | capacity | d/c |
|---|---|---|---|
| thread engagement (shank across the clamped stack) | 6.0 in | 6.0 in | **1.000** |
| withdrawal from the stud (Table 2 x C_D 1.6) | 188.57 lb | 408 lb | 0.462 |
| **head pull-through of the girt (Table 3 x C_M 0.70 x C_D 1.6)** | 188.57 lb | **224 lb** | **0.842** |
| screw tension (Table 1A TLOK08, no factor) | 188.57 lb | 1,300 lb | 0.145 |
| combined lateral + withdrawal (NDS 12.4-1) | 188.91 lb | 406.5 lb | 0.465 |
| dead alone, pull-through (C_D 0.9) | 36.69 lb | 126 lb | 0.291 |

Engagement is a *detailing* row: it reads 1.000 because the screw fits exactly, which is the
right answer and not a margin to be spent. The governing strength state is head pull-through at
**d/c 0.842** (it was 0.487 on the simple-span, unfactored read), just under the 0.85 owner
cost-review trigger.

**Exposure C, printed as the alternate.** §2 works the same wall at Exposure C as a
conservatism on a site that is Exposure B by its surroundings; it is not the design basis
and its old 142 lb simple-span figure is not comparable to the 146 lb above.

**What this is graded against, and how.** Table 1A (TLOK08: 8" long, 2" thread, 0.189" shank,
tensile 1,300 lbf), Table 2, Table 3 and Table 4 are quoted in the report's own words in §3's heading
and above; `structural.girt_fastening` reads them as a published row and refuses the authored
values when the part, its length and thread, the stud's or girt's SG, the stud being engineered
wood, the 1.25" embedded thread or the 1-1/2" side member stop matching. Report conditions it
cannot see and prints: installed perpendicular to the face, head flush, no lead hole, not
overdriven (§4.2); ACQ-D retention at most 0.40 pcf and Table 6 exposure conditions 1 and 3 (no
salt water, §4.1.7 and §5.5); §3.2's sawn-lumber SG, 19 percent moisture or less.

### 3.6 What a reviewer should know about the wood

**The main-storey studs are LSL (14 of the 36 girt walls), which ESR-1078 §3.2 leaves out** ("Use
of the screws in engineered wood products (EWP) other than those addressed above is outside the
scope of this report"). Only the WITHDRAWAL into the stud is affected: the head pull-through is in
the KDAT girt (sawn, in scope) and the tension is steel. Searched 2026-11-23, in this order:

1. **A FastenMaster bulletin giving TimberLOK withdrawal in LSL or any SCL: none found.** The
   catalog and ESR-1078 give sawn-lumber SG rows only. The one FastenMaster document that touches SCL
   is DrJ TER 1105-02 (TimberLOK uplift of trusses and rafters at wall tops, revised 2023-02-20),
   Table 2 note 2: "Equivalent specific gravity of structural composite lumber (SCL) shall be equal
   to or greater than the specific gravities provided in this table. Refer to product information
   from SCL manufacturer." That is the principle (an SCL takes the row at its manufacturer's
   equivalent SG) for a different connection, not a withdrawal value; it is cited, not relied on.
2. **ESR-1387 (Weyerhaeuser SCL, reissued February 2025, revised July 2026), §4.2:** "The design of
   mechanical connections for ... TimberStrand LSL ... must be in accordance with the NDS.
   Equivalent specific gravities for nailed, screwed, bolted and lag screwed connections are given
   in Table 2." **Table 2, TimberStrand LSL, Nails and Screws, Withdrawal: installed in edge 0.42,
   installed in face 0.50** (dowel bearing 0.50 both). Note 1: "Connection design values must be
   calculated in accordance with NDS Chapters 11 and 12, using the tabulated equivalent specific
   gravities". Neither ESR-1078 nor a bulletin permits dropping that SG into ESR-1078's Table 2,
   so **the ESR-1078 row is not used for LSL.** The route the NDS and ESR-1387 do publish is
   NDS 2018 12.2.2.1 (wood screw, cut or rolled thread, side grain), eq. 12.2-2:

```
W = 2850 G^2 D = 2850 x 0.42^2 x 0.189 = 95.02 lb/in      (G 0.42: the wall stud's sheathing side is its EDGE)
W'p = 95.02 x 1.5" x C_D 1.6 x C_M 1.0 (dry)               = 228.05 lb       d/c 188.57 / 228.05 = 0.827
```

   At the same SG the tested ESR-1078 Table 2 value for sawn lumber is 170 lb/in, so the NDS
   equation (written for ASME B18.6.1 wood screws; TimberLOK is an alternate threaded fastener) is
   the LOWER bound and the reading is conservative. NDS 12.4.1's combined check with W'p 228 lb:
   Z'a = 228.05 x 201.6 / (228.05 cos^2 + 201.6 sin^2) = 227.9 lb at 86.59 deg, R / Z'a = 0.829
   (the lateral value is held at ESR-1078 Table 4's SG 0.42 column, a stated reading that does not
   govern). The girt's head pull-through, 0.842, still governs both groups.
3. LVL and PSL have no route here (ESR-1387 gives them 0.50 for screws, but nothing reads it for
   this screw); `structural.girt_fastening` still reports a wall on them **UNKNOWN**. Closing the
   LSL reading further would take a FastenMaster letter giving TimberLOK withdrawal in
   TimberStrand; the owner rule is no written approvals, so the NDS + ESR-1387 route above is the
   published one.

The second-storey and attic studs, W-A-N1 among them (attic, SPF), are ordinary dimensional SPF
and carry the ESR-1078 Table 2 read at SG 0.42.

**Lateral support.** The screw is wood-to-wood over its whole through-length with no gap, no
foam and no standoff in the path. This is an ordinary connection, not a cantilevered
fastener through insulation.

### 3.7 There is no redundancy behind it

The two-tier wall put two independent screws at every station on two different modules. This
one puts one, and it is the only thing tying the cladding assembly to the structure. What
buys it back: the gravity it carries is ~11 lb of shear and ~37 lb of prying (§3.5a), the pattern is simple enough to
inspect from the ground before the foam goes on, and the girt lying across the blocks is
continuous and screwed at every block along its run, so no single screw resists a rotation on
its own.

**Stainless was considered and rejected** (SDWS27800SS, Type 316, IAPMO UES ER-192). It
carries the SDWS's 3" thread and therefore fails §3.2 for the same reason, before cost,
driving torque or thermal bridging is reached. The full cost and thermal argument is recorded
against the screw row in `prices.toml`.

**This section is oracled by `checks/structural/girt_fastening.py`** (`structural.girt_fastening`),
reproduced by `tests/test_girt_fastening.py`. The engineering item `girt_screw/W-A-N1` was
retired on 2026-11-22 (owner decision 21): a published report's row is a prescriptive read, not
something a seal adds to. Run `haus check houses/catlin --plain --only all | grep girt_fastening`
to see every term above printed from the model.

---

## 4. Bending, bearing and shear

### The girt — uniform suction, 32" span between blocks

Cladding tributary on one course is 24" of wall height:

```
w   = 26.7 psf x (24/12) ft = 53.4 plf = 4.45 lb/in
M   = w·L²/8 = 4.45 x 32² / 8 = 4.45 x 128 = 570 in-lb
S   = b·d²/6 = 3.5 x 1.5² / 6 = 1.31 in³      (2x4 laid FLAT: b = 3.5", d = 1.5")
f_b = 570 / 1.31 = 435 psi

F_b' = 875 (No.2 SPF) x C_D 1.6 x C_F 1.5 = 2,100 psi     ->  21 % utilised
```

Deflection, E = 1.4 x 10⁶ psi, I = b·d³/12 = 0.98 in⁴, w = 4.45 lb/in over 32":

```
δ = 5·w·L⁴ / (384·E·I) = 5 x 4.45 x 1,048,576 / (384 x 1.4e6 x 0.98) = 0.044"
  = L/727                                                    -> far inside L/240
```

The span doubled (16" -> 32") and the load per foot fell a third (24" of tributary instead
of 32"), so the moment rose from 190 to 570 in-lb — **21 % where the outer girt was 7 %**.
It is still the second-least-utilised element in the wall.

### Block bearing — and why the screw carries no gravity

The block bears on 3-1/2" x 3-1/2" = 12.25 in² of sheathing face, and it is a stack of three
loose plies clamped by the screw, not a glued or nailed built-up member. Every ply bears on
the one below it over the same 12.25 in²; nothing is in tension between them.

```
inward pressure:  107 lb / 12.25 in² = 8.7 psi
gravity:           10 lb / 12.25 in² = 0.8 psi
F_c⊥ = 425 psi (SPF sheathing face / SPF stud behind it)   ->  2 % utilised
```

**CORRECTED 2026-11-23: this paragraph used to say the screw never sees gravity.** That is
true of a horizontal bearing and false here: the wall is vertical, the block stands against
the sheathing face and the cladding's weight is a load PARALLEL to that face, not
perpendicular to it. Nothing bears it in compression. It is carried as shear across the
block-to-sheathing joint (friction plus the screw) and, because it hangs 5-6" off the face,
as a moment about each block's bottom edge that the screw takes as tension. §3.5a grades both.
The block's bearing above (inward pressure and the 0.8 psi of dead load seen on its face) is
still real and still 2 %.

### Shear on the screw

~11.2 lb per crossing of gravity (§3.5a), against a lateral design value in the hundreds of
pounds. Not close, but it is designed-for: the same weight pries the screw (§3.5a) and the two
are combined per NDS 12.4.1 there.

**Nothing in the wood is above 21 % utilised.** The design is governed by the screw
withdrawal at 54 % (Exposure C) / 38 % (Exposure B), and that is where a reviewer's attention
belongs.

---

## 5. Cladding fastening

Shown for completeness; the panel manufacturer's schedule governs the panel-to-girt
connection, and it has margin against the pressures of §2.

**Exposed-fastener ribbed panel** (#12 gasketed screw, D = 0.216", 1-1/4" thread in the
1-1/2" girt, at 12" o.c. across a 24" course spacing):

```
W      = 2,850 x 0.42² x 0.216 = 108.6 lb/in
W_ASD  = 108.6 x 1.25 x 1.6    = 217 lb
demand = 26.7 psf x (12" x 24" = 2.00 ft²) = 53 lb          ->  25 % utilised
```

Closing the courses from 32" to 24" took this from 33 % to 25 %, and it took the panel's own
span question with it (below).

> **Superseded:** the screw went to the 1" on 2026-09-14 and to **#10-12 x 1-1/2"** on
> 2026-09-22 (owner, D3); `notes/board_batten_girt_span.md` §6 is current. History follows.

**THE CLADDING SCREW IS 2", TYPE 17 WOOD POINT, STAINLESS OR ASTM A153 CLASS D HDG**
(2026-09-11). Not the 1" "plated" stock pancake screw a panel order ships with, and not the
1-1/2" this note specified before, and this is a specification line:

- it has to take the **full 1-1/2" thickness** of the KDAT girt, because there is no
  sheathing behind the nailer to catch a short screw — the girt stands in free air;
- it lands in treated stock, in weather, galvanically coupled to a coated steel panel. That
  is the one genuine corrosion exposure in this assembly, and it is the opposite case from
  the girt screw of §3, which lives encapsulated in closed-cell foam in dry service;
- Metal Sales' published detail asks for **1/2" past the inside face of the support**.
  **THIS IS NOW CLOSED, not an open variance.** A 1-1/2" screw in a 1-1/2" girt could never
  give it; the 2" does, with the tip standing outside the girt's inboard face, and no
  supplier variance is needed. See `notes/board_batten_girt_span.md` §6, which works the
  withdrawal at the 2" length and prints the 1" and 1-1/2" alternates in d/c;
- **a wood point, not a drill point.** It is graded as an NDS wood screw, and a self-drilling
  point in a 1-1/2" girt reams its own thread away.

> **For the reviewer — the panel's own span.**
> The arithmetic above is the fastener into the girt. The **panel spanning between courses**
> is a separate question. **ESR-4729 does not cover this wall**: it is Western States'
> report, it covers ROOF panels only, and it is written for 24 ga minimum over 16 ga STEEL
> supports. The correct sources are the manufacturers' own wall span tables, and at 24" they
> are comfortable — ASC PS230, Metal Panels Inc. and Homewood all publish 144-168 psf
> allowable negative for PBR at a 3'-0" span, so 6x or better at 24"; Metal Sales publishes
> 58 psf outward / 43 psf inward for 24 ga board & batten at 24", which is d/c 0.31 / 0.43
> against the 18.2 psf ASD zone-5 suction that `notes/board_batten_girt_span.md` works from
> the house's actual mean roof height.

**Coating.** The girt screw of §3 passes through KDAT into SPF, so TimberLOK's coating
rated for ACQ-D at or below 0.40 pcf (ESR-1078 §4.1.7 / Table 6) is the specification. See §9 for the one open question behind
that: which preservative the KDAT actually carries.

---

## 6. Code path

Minnesota 2020 Residential Code, adopting the 2018 IRC.

- **IRC R703.15** governs *cladding attachment directly over foam sheathing* — a furring
  strip or a cladding fastener that passes **through** the foam and bears on it or spans it.
  Table R703.15.1 tabulates fastener size and spacing for exactly that geometry, and its
  4" foam-thickness limit belongs to it.
- **Here nothing is attached through foam, and the one-tier wall makes that clearer, not
  less clear.** The girt is fastened to the structure BEFORE any foam exists: all the wood
  and the whole screw pass happen on the flat wall (§8), and the ccSPF is sprayed around a
  finished frame afterwards. The screw is wood-to-wood over its whole through-length. R703.15
  is not the applicable provision and its 4" limit is moot for the same reason.
- **IRC R703.3.2** makes a cladding attachment above 30 psf a designed one in any case, which
  is what this note is.
- **The applicable path is IRC R301.1.3 engineered design**, and the girt-to-framing
  connection is a plain NDS connection — §3.
- **Cladding-to-girt** is IRC R703.3 plus the panel manufacturer's schedule (§5).
- **IRC R702.7.1 / the SPFA 50 % ratio** — the condensation-control ratio for a Class II
  interior vapour situation. 4" of ccSPF is R-26 over a bay at R-20.4, i.e. **56 % of the
  assembly's R outboard of the framing**, against the 50 % SPFA guidance and comfortably over
  the R-11.25 that zone 6 asks for a 2x6 wall. It cleared before and it clears by more now:
  the deleted inner girt was wood in the outboard half.
- **The water, air and vapour control layer is the ccSPF**, exactly as
  `notes/outie_window_truss_detail.md` records. There is no WRB sheet: the foam is sprayed
  after the window bucks are set and is continuous around every opening.

---

## 7. Thermal

1-D parallel path, the same reading `analysis._layer_rsi` takes, at ccSPF R-6.5/in, KDAT
R-0.95/in, fibreglass R-3.7/in.

| band | make-up | framing fraction | R |
|---|---|---|---|
| A | 4" ccSPF (R 26.0), crossed by the 3-1/2" x 3-1/2" block over a 32" x 24" crossing | **1.6 %** | **23.8** |
| A' | the block's proud 1/2" — vented gap | — | **0** |
| B | the girt, outboard of the vent gap | — | **0** |

```
ff = (3.5 x 3.5) / (32 x 24) = 12.25 / 768 = 0.0160

band A: 1/R = 0.984/26.0 + 0.016/3.80 = 0.03785 + 0.00421 = 0.04205  ->  R 23.78
```

(The block is 4-1/2" deep but only 4" of it is in the band; the proud 1/2" is the gap.)

**The foam zone went 21.1 -> 23.8, and every point of it is the deleted inner girt.** That
tier put 3-1/2" of flat wood across every course through the first 1-1/2" of the foam — a
10.9 % framing fraction — plus a second block tier in band C. What replaced all of it is a
single 1.6 % block, and the fraction fell for two reasons at once: there is one block tier
instead of two, and its crossing grid opened from 16" x 32" (512 in²) to 32" x 24" (768 in²),
so the same 12.25 in² of wood is spread over half again as much wall.

**Whole wall, wood only: R-39.8.** Everything inboard of the foam zone — gypsum, the 2x6 stud
bay with its fibreglass batt at 23 % framing, the sheathing and the air films — sums to
**R-16.1**, and 16.1 + 23.8 = 39.85. It was **R-37.3** on the two-tier wall.

### 7.0 The fasteners, counted the same way the wood is

The wood-only number above is what this note has always reported, and it leaves the screws
out. They are not negligible, and both designs deserve the same treatment.

A screw is 0.220" diameter = **0.038 in²** of steel (k ≈ 300 Btu·in/hr·ft²·°F), and it runs
up the **middle of the block**, so it is a steel core inside the wood path rather than a
fourth path through the foam. Counted the same isothermal-planes way the blocks are:

```
band A with the screw:
  foam    (768 - 12.25) / 26.00        = 29.067
  wood    (12.25 - 0.038) / 3.80       =  3.214
  steel   0.038 / (4.0/300 = 0.01333)  =  2.851
  total C = 35.132 over 768 in²  ->  U = 0.04574  ->  R 21.86
```

**So the screws cost R-1.9 in the band and the wall is R-37.9, not R-39.8.** On the two-tier
wall the same arithmetic gives band A 8.86 -> 7.83 and band C 5.99 -> 5.50, a foam zone of
20.0 against 21.6, and a whole wall of **R-36.1**.

**The through-screw IS slightly worse than the two it replaces — and the deleted girt pays
for it three times over.** A third as many screws each crossing three times the depth is
roughly a wash in count-times-length, and the new one loses on top of that because it crosses
foam where the old block-1 screw crossed only 1-1/2". The comparison, wall to wall:

| | two tiers | one tier (this wall) |
|---|---|---|
| wood only | R-37.6 | **R-39.8** |
| with fasteners | R-36.1 | **R-37.9** |
| fastener penalty | −1.5 | −1.9 |

**Both columns of that table are an upper bound on the penalty, and the reason is worth
stating.** The isothermal-planes method used throughout §7 assumes heat spreads laterally
between layers, which for a small high-conductance rod overstates the bridge; the opposite
bound — a strictly isolated parallel path, where the screw's 0.0096 % of the area carries the
whole wall's R in series behind it — puts the penalty near **zero**. The truth is in between
and nearer the isothermal figure, and pinning it needs a 2-D or 3-D model that this note does
not build. **Quote the range, never one end of it.**

`preferences.toml` sets `wall_r = 40`. **At R-39.8 wood-only the wall now effectively meets
it** (0.2 short, inside the noise of any of these readings); at R-37.9 with the fasteners
counted it is 2.1 short. It was 2.7 short before this change on the wood-only basis and 3.9
short with fasteners. **The model's own card reads R-43.5 and is 3.7 points optimistic**, for
two reasons that have not changed: the blocks are framed by the resolver rather than authored
as a `CavityFill`, so band A reads as unbroken foam; and the girt is a solid layer with no
fill, so the card credits its R-1.4 although it stands outboard of a vented gap and is
thermally outside the envelope.

### 7.0.1 The bucks are not the bridge; the blocks are

It is easy to look at a section and conclude the opposite — the buck is a continuous ring of
wood right through the insulation at every opening, and the blocks are little pieces. Counted,
it is the other way round by an order of magnitude:

```
buck   3/8" plywood, 512 LF of reveal, k ≈ 0.80 Btu·in/hr·ft²·°F, path 6"
       A = 0.375" x 512 LF = 16.0 ft²        C = 0.80 x 16.0 / 6.0   =  2.1 Btu/hr·°F
block  1,128 blocks x 12.25 in², KDAT k ≈ 1.05, path 4" (the foam band)
       A = 96.0 ft²                          C = 1.05 x 96.0 / 4.0   = 25.3 Btu/hr·°F
```

**The blocks are roughly 12x the bucks.** Two reasons compound: the buck is a thin *sheet* on
its edge — 3/8" against the block's full 3-1/2" x 3-1/2" — and it is plywood, which is about
25 % less conductive than the solid KDAT of a block. If the fastener term is ever worth
chasing (§3, and the stainless rejection recorded in `prices.toml`), the blocks are the term
to chase and the bucks are not.

### 7.1 Against the rigid-foam wall — the comparison this wall type exists to win

This is the argument the owner's intuition raises: *this wall pays for wood inside the
insulation layer, and a rigid-foam wall does not.* That is true. Here is what it buys back.

Same studs, same OSB, same 4" exterior layer, same 8" screws; only the exterior layer differs.

| exterior layer | ccSPF + block girt (this wall) | 4" polyiso + furring |
|---|---|---|
| nominal | R-26 (6.5/in aged) | R-22 (24 on the label, cold-derated) |
| wood crossing the layer | 1.6 % blocks | **none** — the furring is outboard of the foam |
| screws crossing it | 1 per 5.33 ft² | 1 per ~2.7 ft² |
| effective, screws counted / not | **R-21.9 to R-23.8** | **R-19.0 to R-22.0** |

```
polyiso, 1 screw per 2.7 ft² = 388.8 in²:
  foam   (388.8 - 0.038) / 22.0        = 17.671
  steel  0.038 / (4.0/300)             =  2.851
  total C = 20.52 over 388.8 in²  ->  U = 0.05278  ->  R 18.95
```

The three terms, in size order:

1. **ccSPF's R/inch over cold-derated polyiso is worth ≈ +4 R and dominates.** Polyiso's
   labelled R-6/in is measured at 75 °F mean and falls through a Minnesota winter; 6.5/in
   aged for ccSPF does not.
2. **Half the screw density is worth ≈ +1 R, and it is a consequence of the BLOCK, not of
   the fastener.** The block carries the cladding's gravity as shear and a small prying
   moment (§3.5a), so this screw is nearly a pure withdrawal element. A furring screw over rigid board
   carries that same gravity in bending across a compressible 4" span, and **its spacing is
   set by that**, not by withdrawal.
3. **The blocks cost ≈ −1.6 R.** This is the owner's objection, and it is real.

**Net ≈ +3 R**, before two differences that are not R-values at all: the foam is the air and
water barrier (no WRB, no taped seams, no sequencing risk at an opening), and it is bonded to
the sheathing rather than standing the cladding off a creeping substrate.

> **The one number here that is an argument rather than a citation** is the "roughly 2x"
> furring-screw density. It is reasoned from what sets that spacing — gravity in bending over
> a compressible span — and not read off a table. Read IRC R703.15's own table at 4" foam
> before this note is printed with the ratio in it, or print the argument without the ratio.

`prices.toml` (~767-770) says the structural half of this in its own words: the girt screws
replaced *"the 10" screws holding 1/2" furring through 4" of rigid board... every fastener
here is wood-to-wood with continuous lateral support and nothing bears on foam."* This
section is that sentence with the R numbers attached.

---

## 8. Sequencing

**This is the labour case for the whole design, and it is the owner's first priority.** All
the wood and the entire screw pass happen ON THE FLAT WALL, before it is stood up; the
sprayer arrives once, to a finished frame. There is no framing operation between two foam
lifts any more, which is what used to force a second mobilisation.

1. **Sheathe**, flat on the deck. 1/2" plywood, ordinary schedule.
2. **Mark the 24" course lines off the sole plate**, and snap the stud lines across them.
3. **Bucks.** 6" deep, all four sides of every rough opening — unchanged.
4. **Drop three offcuts at each crossing** on every other stud line. Loose, no tack: the
   girt screw clamps them.
5. **Lay the girt over them, mark the stud line across its face, drive the 8" TimberLOK
   (TLOK08).** The mark is not optional — the screw is otherwise blind through 6" of wood
   into a 1-1/2" target. Drive on the mark, **the stud's centreline, not the block's**, 1" or more
   from the block's edge. **Head seated FLUSH** — not recessed, not proud; the panel bears on
   this face, and the screw's 6" of plain shank is what draws girt and block down onto the
   sheathing. **If the head will not pull down, the screw is wrong.** That is the field
   symptom of §3.2: a thread standing in the clamped stack jacks the girt off its blocks, and
   no amount of driver is the answer.
6. **Jamb posts and head/sill courses at each RO**, on their own blocks, screwed at ≤ 24".
7. **Tilt.**
8. **Foam: 4" in one visit**, of Enverge OnePass HFO (IAPMO ER-859; any substitute must qualify
   under `notes/ccspf_spec.md`), sprayed
   through the 20-1/2" clear between courses and behind them — the girt stands 1/2" off the
   foam face, so the whole plane is reachable from outside. **Dry sheathing, 60-80 F.**
   Recommended: a 1" pass picture-framing every block, buck and jamb, then 3" back to back;
   one 4" pass is acceptable. Never a sub-1" flash coat, and never a 2"/pass product
   (Heatlok HFO *Pro*, ESL-1372), which forces a cooling wait. **Fillet against the block sides** (BSI-048), do not butt square. **Shave to a
   gauge 1/2" behind the block's outer face**; the blocks stand proud at every crossing and
   are the gauge.
9. **Sill pans, jamb trim, windows, head flashing, head trim, cladding.**

**What is given up, and it is a real cost.** With every wall section framed on its own deck
off its own sole plate, a **±1" course step between wall sections is tolerated**. The
alternative — stringing the courses across a whole facade after tilt-up — is the standard
mitigation for oil-canning, whose named cause is support misalignment. It is given up
deliberately, on the owner's premise that the labour is worth more than the line. Say so to
the cladding installer rather than letting them discover it.

## 9. Risks, stated plainly

**THE FOAM IS THE ONLY WATER PLANE, AND ITS WRB LISTING IS WHY THE PRODUCT WAS CHOSEN.**
This wall has no housewrap, no building paper and no membrane: the ccSPF is air, water,
vapour and thermal in one application, and §1 says so. **Enverge OnePass HFO is selected
(owner, 2026-10-21): IAPMO ER-859 §3.5 lists it as the R703.2 / IBC 1403.2 water-resistive
barrier at ≥ 1-1/2" continuous**, so the item closes on the report. It reopens if the
product changes: **ICC-ES ESR-4073** (Heatlok HFO High Lift) and **IAPMO ER-565** (Heatlok
HFO Pro) do not evaluate WRB (re-read 2026-10-21; a reviewer's citation of both was to
Huntsman's literature, not the reports), nor does ER-720 (SealTite). **BASF WALLTITE LWP
(ESR-2642 §4.5, ≥ 1") is the one other current WRB listing**; it is 2"/pass, so it is the
fallback that keeps this item closed at a labour cost (`ccspf_spec.md` §2b). Any other
substitute's water plane runs through **Minn. R. 1300.0110** on **the maker's own ASTM E331 and ASTM E2178 data
for the product actually bought**, in hand before the order. Hold the substitution, not the
inspection.


**Foam shrinkage at the block, and the fillet.** Planed lumber shrinks; a square cold joint
where the foam meets a block side is exactly where a crack goes, and this wall has 1,131
blocks with four sides each. The specification is **a fillet against every block side**
(BSI-048's rule for foam against a projecting member), not a butt. It is a spray technique,
it costs nothing in material, and it is inside the labour half of the ccSPF rate in
`prices.toml`. It is a hold point on the first wall, not an inspection at the end.

**The screw is blind, and the mark is the mitigation.** 8" through 6" of wood into a 1-1/2"
stud, driven from outside the girt. The stud line must be marked ACROSS the girt face as it
is laid (§8 step 5). A missed stud is invisible once the foam is on, and this is a single
load path. **Inspect the screw pattern from the ground before the sprayer arrives** — it is
the last moment it can be seen, and it is cheap.

**A course the rake cuts carries its end on the stud inside the cut** (2026-11-01). The
heel-anchored plane (decision #109) dropped every gable rake 0.973", which slid each
rake-cut course end 1.95" along the wall: 15 end blocks on `W-A-S1..S3` / `W-A-N1..N2B` landed
3.7" past their stud, on sheathing. The frame now moves such a block inward onto the nearest
stud within 16" (`girt_support_spacing.land_free_ends`), and the girt end cantilevers past it
to the rake girt, at most 12.3". Course heights do not move; only the blocks along them.
`test_truss_girt_geometry.py::test_catlins_girt_blocks_are_on_studs_and_every_course_is_carried`
holds the count of blocks lapping under half a stud at zero.

**Water on the flat girt top.** A 3-1/2" horizontal ledge behind cladding will collect what
gets past the panel. It can go back into the 1/2" gap behind the girt (which is the drainage
plane, and is CONTINUOUS now that nothing else stands in it) or forward past the girt's face.
Both drain down the vented cavity to the screened base. A bevel rip on the girt top is **not**
required and is not modelled. What carries this is the vent plus the KDAT — and the KDAT is
not optional for that reason.

**Which preservative the KDAT actually carries — OPEN.** §3's rejection of stainless rests on
the DB coating being sufficient for the girt screw, which holds comfortably for copper azole
or micronized CA in dry service. Simpson rates **ACQ-Type D** as more corrosive than either
and asks for ZMAX/HDG as the *connector* minimum against it. Zelinka, Glass & Derome (USFS
Forest Products Lab, *Corrosion Science* 83 (2014) 67-74) measured fastener corrosion in
ACQ-treated wood as **"nearly undetectable" at 75 % RH (~14 % MC)**, with a sigmoidal
threshold near 15 % MC — and this screw is encapsulated in closed-cell foam, which is dry
service by definition. **Confirm the supplier's treatment before this note closes the
corrosion question.**

**Two owner-optional upgrades, not material swaps.** Switching the girt to 20 ga hat channel
or a composite/FRP section was assessed and rejected — KDAT 2x4 stays: steel loses
too much screw pullout margin for the PBR field fastening (§5) and still needs KDAT jamb posts
and head/sill courses at every opening either way, and FRP runs 4-6x the KDAT rate for
durability this wall's vent gap and PBR rib voids already cover. Two narrower items are worth
carrying as options:

- **Brush-treat field-cut ends** with copper naphthenate as they are cut. KDAT's .15 pcf
  retention does not follow the saw, and a course-to-course butt is a fresh untreated cut.
  **The block plies make this bigger than it was**: 3,384 offcuts, six cut faces each.
- **Acetylated wood (e.g. Accoya) for the jamb posts and head/sill courses at openings**
  (~192 LF) — the hardest KDAT to inspect or replace later, sitting behind the window returns
  where the sill pan and panel jamb closure meet. Also drops the DB-coating requirement on
  fasteners into it.

**Field courses stop clear of every opening.** The girt frame holds field courses one piece
width (3-1/2") clear of each rough opening in both axes and fills that zone with the opening's
own frame — a jamb post on each side with its inner face on the RO edge, and head and sill
courses spanning the opening. There is no 60" unsupported head course: the head course is
blocked back to the cripples at every module station under it.

**Window elevations and course breaks.** Every window taller than 24" now interrupts some
field courses; that is inherent to a horizontal girt and is not a defect. What *is* avoidable
is a near-miss — a head or sill landing an inch or two off a course line, which turns one
clean junction into two pieces of framing inches apart. **The design rule:**
`course_offset` is 0, so a course BOTTOM lands on the framing-base
module, and a new opening wants its **HEAD on a 24" multiple above the sole plate, or its
SILL 3-1/2" above one**. Thirteen of catlin's opening edges land exactly on a course line and
thirty sit in the 7" shadow of one, which is the swept optimum among the phases that keep
every bay within the module. See
`test_truss_girt_courses.py::test_no_field_course_lands_in_the_shadow_of_a_head_or_sill_course`
for the sweep and `notes/outie_window_truss_detail.md` for the per-opening table.

---

## 10. What the reviewer is being asked to confirm

1. The ASCE 7-16 C&C pressures in §2, and whether Exposure C is the right conservatism.
2. **The single load path.** §3 at 0.487 governing (Exposure B, the site's own basis) /
   0.712 (Exposure C) on one 8" screw per 5.33 ft², with the block carrying gravity in
   bearing so the screw is pure withdrawal. Is one fastener per crossing acceptable without
   redundancy, and is 1-1/2" of thread into the stud the right design penetration when 3" is
   available?
3. The ESR-1078 Table 2 withdrawal value in §3.3, and its NDS §12.2 cross-check.
4. That §6's reading is right: that a wood-to-wood screw with continuous lateral support
   between framing members, driven before any foam exists, is an R301.1.3 engineered
   connection and not an R703.15 through-foam furring attachment.
5. Whether anything in §9 needs to become a specification line rather than a note — the
   fillet at the blocks and the marked stud line are the two candidates.
6. **§3.2, the thread engagement check**, and whether the clamped stack is rightly read as
   6.0" (girt + block) rather than 6-1/2". The sheathing is nailed to the stud; the note's
   position is that it is therefore on the stud's side of the joint and is not a member being
   drawn together. If a reviewer reads it the other way, the TimberLOK no longer clears and
   the screw goes to 10".
7. **§3.4, head pull-through**, which is the governing state and the lowest of the three
   capacities. Specifically: is ESR-1078 Table 3's 1-1/2" side member at SG 0.55 the right
   row for a single flat KDAT 2x4 standing in free air, and is HeadLOK worth the 2.0"
   embedded-thread reading it would require?
8. **§3.3's C_D of 1.0.** ESR-1078 §4 should be checked; if the report authorises a
   load-duration adjustment, withdrawal capacity rises to 408 lb and d/c falls to 0.239.

---

## Sources

Every standard and document this note rests on, collected from the citations above.
Citation style is the house style: issue year on first use (`ASCE 7-16 §29.3`),
section form after. A document is listed here only if a number in this note came
out of it.

- **ASCE 7-16**
- ASTM A153, ASTM D1623
- **IAPMO UES ER-192** (SDWS thread lengths, Table 7 — the superseded screw)
- **ICC-ES ESR-1078** (FastenMaster TimberLOK, reissued 2026-01, revised 2026-12; Tables 1A, 2, 3, 5, 6)
- **DrJ TER 1009-01** (FastenMaster HeadLOK through foam sheathing; related evidence only, last section)
- **IAPMO UES ER-859** (Enverge OnePass HFO, the selected product; §3.3.4.2.2, §3.5)
- ICC-ES ESR-4073 (Huntsman Heatlok HFO High Lift; §4.2, §4.4.2 — a qualifying alternate)
- IAPMO UES ER-565 (Heatlok HFO Pro — no WRB, cited only as not usable)
- ICC-ES ESR-3493 (Icynene ProSeal Eco §4.6 — expired 2021, cited only as not usable)
- IAPMO UES ER-309 (AEP Span; the published open-framing alternative, §5)
- Minn. R. 1300.0110
- IRC R301.1.3, IRC R702.7.1, IRC R703.15, IRC R703.3, IRC R703.3.2, IRC Table R703.15.1

## The screw has to find wood (`structural.girt_block_backing`, 2026-12-27)

One 0.189" shank needs wood across its whole width, 0.0945" to each side. A block is 3-1/2" wide
and does not always stand square over its stud, so the **screw** is placed, not only the block
(`resolve/girt_screws.py`). It may stand 1.75 - 1.04 = **0.71"** off the block's centre, which
keeps 4D = 4 x 0.260 = 1.04" to the block's or the jamb post's edge. Worked by hand, and pinned in
`tests/test_girt_screws.py`:

| where | before | now |
|---|---|---|
| jamb post centred on its stud's edge (48 blocks) | screw on the edge | 0.71" along: 0.71" inside a stud whose half is 0.75" |
| course ends cut by the rake (16) | 0.05" inside the edge | 0.70" along, on the stud's centreline |
| jamb posts beside no stud in reach (4: `W-M-W1C`, `W-S-N3B` right) | 0.25" past the rough sill or head | 0.71" up or down: 0.46" inside the board |
| `W-S-N3B` left (2) | 0.37" past the stud | 0.71" up or down and 0.67" along, into the same boards, 0.46" inside |
| wall ends `W-B-S2-FR`, `W-B-S3-FR` (12) | 1.0" past the end stud | block 0.75" out to 1.75", its edge on the sheathing's end; screw 0.71" more, to 1.04": 0.46" inside the stud |
| `W-M-E1` over the fire niche (1) | 1.25" above the sill's centre, 9" from a jack | gone; blocks at 70.25" and 105.75", on the jack each side |
| rake nailers' lower ends (2) | 0.50" past the corner post | on the raked plate, below |

**The wall ends clear their neighbours.** Both walls' sheathing stops at the end stud (0 and 98"),
the girts run 3.75" past it. The moved blocks stay on their own sheathing (0 to 3.5" and 94.5 to
98"), so they meet no other wall's sheathing, girt or framing.

**`W-M-E1`'s bays.** 64, 70.25, 105.75, 130.25: the longest is 35.5" = 32 + 3.5, the frame's limit.
The two new blocks carry (6.25 + 35.5)/2 = 20.9" and (35.5 + 24.5)/2 = 30.0" of girt, under the 32"
of section 3.

**The rake nailers' blocks stood a board too low.** They were drawn with their tops at the
nailer's foot, so the screw at the block's centre passed 1.75" under the nailer. They now stand
behind it, on the double raked plate, the screw 0.75" into the lower or upper ply. That also ends
the overlap with the course-end block below (`W-A-S1`, 24 to 27.5" against 24.53 to 28.03").

**They stand 7/8" low, or their corners pierce the roof deck.** A square block level with a 6:12
nailer at its middle rises 0.5 x 1.75 = 0.875" past it at the lower corner. Dropped by that, a square
offcut fits uncut; the screw stays on the plate (0.75" in), 2.12" above the block's foot and 1.25"
inside the nailer. Eight course ends stand 0.7" beside one, so their blocks go down 0.5 x 0.7 =
0.35" to clear it; the screw, in the block's middle, is then 1.4" above the girt's lower edge (4D is 1.04").

**Two blocks in one place.** At three doors a field course met the jamb posts within 3-1/2" of the
door's sill course, and each post had two overlapping blocks. The course's block stays, 6 fewer.

**Prying of a screw off its block's middle.** A screw moved down has a shorter arm. At the lowest,
1.04": 64.21 / 1.04 = 61.74 lb for a full crossing. No such screw carries a full crossing: the
worst is a course that carries 17.6" of height with a 1.50" arm,

```
suction 151.88 x 17.6/24 = 111.3 lb     prying (panel 31.1 + 19.12 + 2.69) / 1.50 = 35.3 lb
T = 146.6 lb < 188.57 lb, d/c 0.654     (17.594" of height)
```

so section 3.5's crossing, driven in the middle, still governs at 0.842.

As built: **1,379 screws**, every one in framing the model shows: 1,199 in studs, plates, headers and
rough sills, 180 in a floor's rim (below). The other 6 blocks are the door sill seats, two each at
`W-M-S2`, `W-M-N3` and `W-S-S2`, whose screws are `exterior_door_sill_beam.md`'s.

### One board runs through a wall joint (`resolve/girt_runs.py`)

A facade the model splits into walls is one facade to the crew. Girts in one plane, at one height, of
one stock, that touch end to end are **one board**. It ends at a corner, a change of plane, an
opening's jamb post, or where the stick runs out. The lumber takeoff joins straps from sticks up to
**20 ft**, so a longer run is cut.

**Where it is cut: on the stud midway between two blocks**, by hand:

```
blocks 32" apart, cut at 16": each board overhangs its block a = 16"   (<= 17.75", below)
bending   w a^2 / 2 = 4.45 x 16^2 / 2 = 570 in-lb = w 32^2 / 8         no worse than the span
tip       w a^4 / 8EI = 4.45 x 16^4 / (8 x 1.4e6 x 0.984) = 0.026"     I = 3.5 x 1.5^3 / 12 = 0.984
          the span's own turn at the block, M L / 3EI - w L^3 / 24EI, is 0 at a = L / 2
          mid-span for scale: 5 w 32^4 / 384EI = 0.044"
screw     (16 + 32)^2 / (2 x 32) = 36" of girt                         <= 40"
```

So a joint takes **no block of its own**. On the block instead, a 3-1/2" face cannot hold two boards
(the screw needs 1.04" of each and its stud is 1-1/2" wide), and a block each side costs one or two a
joint. A 36 ft facade is 432" = a 20 ft and a 16 ft stick: cut at 240" = 15 x 16", on a stud between
the blocks at 224" and 256".

### Every board is held near both ends (`resolve/girt_piece_supports.py`)

For a longest bay L = 32 + 3.5 = 35.5":

```
overhang a <= L / 2 = 17.75"
bending     w a^2 / 2 = w L^2 / 8           the overhang is no worse than the span (section 4)
            4.45 x 17.75^2 / 2 = 701 in-lb, / 1.31 = 535 psi of 2,100
screw       (a + b)^2 / 2b = 53.25^2 / 71 = 39.94" of girt  <=  32 x 1.25 = 40"  (section 3.5)
one screw   the whole piece, at most 35.5"
```

So 188.57 lb still bounds every screw. The most any takes in the model is 38.3" (`W-S-N1`).

**What it takes.** Before the rule the model had 1,217 blocks; with every wall's girts cut at its ends
it needed 1,529. With boards running through it needs **1,376**: 163 added, 4 dropped. Of the added,
65 are on head and sill courses and 98 on courses that stop at an opening or a wall's true end. A jamb
post does not hold either: its screw is in the post, 1.75" or more past the course's cut end. 84 of the
87 head and sill courses have the fewest blocks their length allows (one to 35.5", two to 71"); the
other three have one more, on the block grid. 66 joints, none with a block of its own; 54 are over a
stud or other framing, the rest at mid-bay where the studs shift.

**Ten thin screws stay**, each 0.21" inside its framing's edge: 48" and 72" up at x 22'-0" (`W-S-N1`) and on the
ridge at 18'-0" (`W-S-N1B`), and 24", 48" and 72" up on the ridge piers of `W-A-S2` and `W-A-N1`. The gable windows
(2026-12-27) added all but two. Three other piers they made (`W-S-N2`, `W-A-S2`, `W-A-S3`) had no framing in reach, so each takes a
flat 2x6 block per screw (`plan/backing.py`, `BK-*-GIRT-*`). The counts under "What it takes" and "Lumber" are
the rule's own before and after, not today's.

**Lumber:** the same 2,493 ft of 2x4 girt, courses and posts, in 349 pieces, not 440, from 2,790 ft of
stock, not 2,876.

Section 7's block term: 1,376 x 12.25 in^2 = 117 ft^2, C = 1.05 x 117 / 4 = 30.7 Btu/hr F, against
25.3 there.

### The screws into the rim

180 screws stand opposite a floor: 150 in the 1-1/4" x 11-7/8" rim board and 30 in 1-3/4" LSL. The
screw comes 8 - 6.5 = 1.5" past the sheathing, so in the rim board it has **1.25"** of thread and its
point 1/4" out the back. **ESR-1078 covers neither.** Section 3.3: "Wood members may be sawn lumber or
structural glued laminated timber (glulam)", the face of CLT too, and "engineered wood products
(EWP) other than those addressed above is outside the scope"; and "the tip of the screw is fully
embedded in the wood". (Table 4's footnote 7 does name an LSL rimboard, 1" or thicker with the
fastener through it, for the lateral load of LedgerLOK, not for withdrawal of this screw.)

For scale only, if both are TimberStrand LSL, by section 3.6's route with the screw in the **face**,
G 0.50 (ESR-1387 Table 2):

```
W    = 2850 x 0.50^2 x 0.189 = 134.66 lb/in
rim  = 134.66 x 1.25 x 1.6   = 269 lb       LSL = 134.66 x 1.5 x 1.6 = 323 lb
real tributary, half way to the course above and the one below: 3.5 to 12.4" of height
rim  12.0":  19.93 x 32 x 12 / 144 x 1.4286 = 75.9 suction + 43.0 / 1.75 = 24.6 prying = 100.5 lb
LSL  12.4":  78.5 + 43.7 / 1.71 = 25.6                                                  = 104.1 lb
```

About 0.37 and 0.32 of that reading. It is not a pass: the rim's maker and grade are not stated in
the model and the report does not rate it, so `structural.girt_screw_rim` says UNKNOWN, once.

### Open: edge and end distance

**ESR-1078 Table 6** (reissued January 2026, revised December 2026, p. 11, read 2026-12-27),
"Connection geometry requirements for fasteners installed perpendicular to the face of wood
members", self-drilled at SG below or at and above 0.50 / predrilled, with D = 0.260", Table 1A's
"Outside thread diameter":

| axial loading | asks | the wall gives |
|---|---|---|
| edge distance | 4D = 1.04" / 3D = 0.78" | **0.75" at most** in a 1-1/2" stud face; 0.21" at the least |
| end distance | 10D = 2.60" / 7D = 1.82" | 1.75" at an ordinary girt end or post end; **1.05"** at the 16 rake-cut ends |

1,081 of the 1,379 screws are under 4D and 188 under 10D. The rake-cut ends trade 0.70" of end
distance for the stud's centreline. A lead hole does not close it: 0.75 < 0.78 and 1.75 < 1.82.
Footnote 1: the distances "must be sufficient to prevent splitting of the wood, or as required by
this table, whichever is the more restrictive". Footnote 3: "applicable to wood-to-wood
connections". No footnote excepts a stud's narrow face, and section 4.1.1 leaves edge and end
distance to the designer. Every d/c above assumes the wood does not split.

**Related, not matching:** DrJ **TER 1009-01** (FastenMaster HeadLOK, cladding or furring through foam
to wood framing). Table 3: 73 psf at 16 x 16", 49 at 24 x 16", 33 at 24 x 24", that is 130 to 132 lb a
screw, into studs of "2" nominal thickness" at SG 0.42 or more. HeadLOK has TimberLOK's thread (D
0.260", root 0.172", 2" long). It states no stud edge distance, and it is another screw, with "a
minimum 2" of penetration" against 1-1/2" here, through at most 4" of foam rather than a wood block,
at other spacings.

`structural.girt_screw_edge` reports this as one UNKNOWN for the house. What closes it, any one:

1. an engineer's acceptance of 0.75" (less at 58 blocks: 0.46" at 40, 0.21" at 18) and of the end
   distances;
2. FastenMaster's written edge and end distances for TLOK08 in a 2x stud;
3. the 8-1/2" HeadLOK (FMHLGM812): 8.5 - 6.5 = 2.0" into the stud, 6.5" of shank over the 6" stack.
   131 lb / 5.33 sf = **24.6 psf against 19.93 psf** by that report's own tributary area. With the
   continuity of section 3.5 the suction is 151.9 lb, over 131, so the maker or an engineer must
   still accept the reading, and the 4-1/2" block in place of foam.

The screw has not been changed.
