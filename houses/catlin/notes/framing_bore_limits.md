# What the trades may cut out of this house's framing — worked by hand

Oracle for `typehaus/resolve/mep_bores.py` (and its geometry half, `mep_bore_geometry.py`),
`mep.run_through_stud`, `mep.run_through_plate`,
`mep.run_through_header` and the R502.8.1 half of `mep.run_member_crossing`. Reproduced by
`packages/engine/tests/test_mep_bores.py` (§1-§5) and
`packages/engine/tests/test_e2_header_and_plate_tie.py` (§6-§9).

IRC R502.8.1 (joists) and R602.6 / R602.6.1 (studs and plates) were on the Minnesota profile's
**not-covered** list from the day the profile was written until 2026-09-17. Everything below
was worked from the code text and this house's own resolved members, before the predicates
existed.

---

## 1. The three percentages, and why the wall's job decides them

R602.6 states its limits as fractions of the stud's **depth** — the 5 1/2" of a 2x6, the
3 1/2" of a 2x4 — not of its 1 1/2" face. Four numbers, and the pair that matters most here
is the first two:

| condition | notch | bore |
|---|---|---|
| bearing wall / exterior wall | 25% | 40% |
| non-bearing partition | 40% | 60% |
| doubled stud (max **two successive**) | — | 60% |

And one dimension that is not a percentage: **5/8" of stud must remain either side of the
hole**, whatever the fraction says.

**Worked on this house's two stud sizes, for a 2" DWV vent** (2.375" real outside, from
`resolve/pipe_sections` — the nominal 2" is not the hole):

* **2x4, non-bearing.** 60% × 3.500" = **2.100"**. The pipe is 2.375". **Over by 0.275".**
  This single line of arithmetic is the whole reason a vent wall is framed 2x6, and it is
  why `PR-B-SAUNA-VENT`, `PR-A-STUBATH-VENT` and `PR-A-BAR-VENT` are all findings.
* **2x6, non-bearing.** 60% × 5.500" = **3.300"** ≥ 2.375". Legal, with
  (5.500 − 2.375)/2 = **1.562"** of stud either side — comfortably past the 5/8" edge rule.
* **2x6, bearing.** 40% × 5.500" = **2.200"**. The pipe is 2.375". **Over by 0.175".** The
  same pipe, the same stud, and the wall's job flips the verdict. Nothing in the geometry
  says which it is, so the check reads `JoistSpec.bearing_refs` — the model's own statement
  of what carries what — rather than guessing from "exterior".

**And a 3" drain**, 3.500" outside: 3.500 > 3.300, so a 3" drain through a non-bearing
2x6 stud is over the limit by two-tenths of an inch. `PR-B-WC2-DRAIN` was that case at its
original x=2'-6" crossing of `W-B-CW`; on 2026-09-30 the route shifted 1 1/2" west into a
clear stud bay, so it no longer bores a stud and the wall no longer needs a deeper assembly.
The 2x8 wet-wall / furred-chase choice applies only when a 3" drain actually has to cross
through a 2x6 stud.

**And a 4" ERV radial**, 4.000" outside: over the non-bearing 2x6's 3.300" by seven-tenths
of an inch and over a bearing 2x6's 2.200" by nearly two. Three of catlin's basement
radials are that case. A 4" round duct is not bored through a stud in practice at all — it
goes over the plate, through a soffit or in a floor bay — so these want re-routing rather
than a bigger hole.

**What is NOT a bore at all.** Once the penetration is **as wide as the member's own
depth** it has stopped being a hole drilled in a member that stays whole: a 6" duct does
not go through a 2x6, it goes through a framed opening with a header over it, and R602.6
governs neither. The verdict there is **UNKNOWN with that sentence**, not "exceeds 60%" —
reporting an 18" duct as an over-size bore is arithmetic about a hole nobody would drill.
No table in this engine grades the header either, and §6 says so by name rather than by
silence. Catlin's 6",
10" and 18" duct-through-wall penetrations are all in this class, and they were eight of
the nineteen findings before the rule was stated.

---

## 2. `W-S-SN3`, the suite bath's wet wall — bored as a BEARING wall

**Retyped 2026-11-22 (decision 22).** It was `INT_2X6_STAGGERED_PLUMBING` (2x6 plates, 2x4 studs
alternating between two rows) and not bearing. FO-A-HALL's south trimmer lies on its plate and loads
W-M-HS3/HS4, so it is now `INT_2X6_BRG_HALF`: continuous 2x6 studs, BEARING
(`notes/header_spans_r602_7.md` §4b). The same 6 1/2" wall thickness, so no face moved.

**The limit, read as the engine reads it** (R602.6(2), read 2026-11-23 in the City of Minneapolis's
*Cutting, Notching, Boring Wood Frame Members* guide, which quotes it, and on jaspector.com's 2018
page): any stud may be bored to 60% of its width with 5/8" left at each edge, but a stud in an
exterior wall or bearing partition over 40% must also be doubled (no more than two successive
doubled studs bored). So a single bearing stud takes 40% of its depth.

| | stud | 40% | widest bore through the wall | stud left each side |
|---|---|---|---|---|
| before | 2x4 non-bearing | 60% = 2.10" | 1.90" (the 1 1/2" vents) | 0.80" |
| now | 2x6 bearing | 40% = 2.20" | 1.90" (same vents) | 1.80" |

0.86 of the limit on the PIPE; the DRILLED HOLE is what R602.6 grades. A 1 1/2" vent (1.90" OD)
takes a hole of **2 1/8" at most** (2.125 / 2.20 = **0.97**, 1.69" of stud each side), bored with a
2 1/8" bit or smaller, not a 2 1/4" or a hole saw cut oversize; state it on the drawing. A 2" vent
(2.375" outside) would not pass, a 1 1/2" one does. The engine grades the pipe's outside diameter
(`mep.run_through_stud`); it has no drilled-hole allowance, so the 2 1/8" bit is the field rule that
keeps the 0.86 it prints true, pinned in `test_mep_bores.py`. Nothing through
this wall is larger: the supplies are 0.62"/0.88", the lav drain 1.90". (A bore of 2.375" in a
2x6 bearing stud is over by 0.175" — §1.) Stud positions are now a 16" grid from the wall start
(0, 12 1/2, 28 1/2, 44 1/2, ... 92 1/2, 97"), so the five backing bands that were cut for the
old 8" stagger end on stud faces: `BK-S-SN3-MID/-HIGH/-MIRROR-LIGHT` run 29 1/4"..75 3/4"
(stud-002's right face to stud-005's left), and `BK-S-SN3-AP`'s access-panel frame sits in the
14 1/2" bay 77 1/4"..91 3/4" (`FURN-S-SUITEBATH-AP` moved 81" -> 84 1/2" with it).

**What the stagger used to decide, and no longer does.** A 2" vent travelling along the old wall hit
11, 5 or 6 studs depending on its y; on a continuous grid it hits one stud per 16" wherever it
lies. Each is a 1.90" bore at 86% of the limit, which is legal and needs no rerouting.

---

## 3. A top plate is conditional, not forbidden

R602.6.1: a top plate cut or notched more than **50% of its width** needs a galvanized metal
tie **16 ga (0.054") × 1 1/2"**, lapping **6" past the opening each way**, with **eight 10d
nails each side**.

* **2x6 plate, 3.500" wide face** — wait, a plate lies flat, so its width is the wall's
  nominal depth: 5.500" for a 2x6 wall, 3.500" for a 2x4. Half of those is **2.750"** and
  **1.750"**.
* A 2" drain (2.375") through a **2x4** plate is over the line and needs the tie.
  A 3" drain (3.500") through a **2x6** plate is over it too. Both are the ordinary detail.
* A 1 1/4" supply (1.375" outside) through either is under it and needs nothing.

**The over-50% case was UNKNOWN until 2026-09-19, and the reason was a missing word.** The
section *permits* the cut with a tie, and the model had no vocabulary for a plate tie at all —
`FramedMember.connection` is a free-form string nothing reads for this — so the absence of a
tie in the model was not evidence of absence on the job. §7 closes that.

---

## 4. Joists: R502.8.1, and the two limits the z window does not cover

`mep.run_member_crossing` already asks whether a run FITS between a floor's members
(`resolve/mep_crossings.member_window`, the drain note's §3). That is not the same question
as whether the HOLE is legal, and on a solid-sawn joist the two can disagree:

* **hole ≤ D/3.** A 2x8 is 7.250" deep, so the window under R502.8.1 (2" clear of both
  edges) is 3.250" — and D/3 is **2.417"**. A 3" drain at 3.500" outside fails both; a
  2 1/2" hole at 2.875" fits the window comfortably and is still **0.458" over D/3**. That
  gap is what the second limit is for.
* **2" clear of any other hole or notch.** Two 2" drains crossing the same joist 3" apart
  on centre leave 3.000 − 1.1875 − 1.1875 = **0.625"** between their edges. Each hole is
  legal on its own; the pair is not. No per-run pass can see this, so the check collects
  every crossing on a floor keyed by member first.
* **no notch in the middle third of the span**, ever; ≤ D/6 in the outer thirds, ≤ D/4 at
  an end bearing, and no notch longer than D/3.

**None of it applies to an engineered member.** An open-web truss hands a service its web
space and cuts nothing; an I-joist and an LVL are cut to the fabricator's chart. Those are
**UNKNOWN**, and a generic "open webs are borable" is not evidence that THIS hole is. On
catlin that covers nearly every floor — the 11 7/8" floor trusses and the 11 7/8" I-joists
alike — which is why §4 has no catlin FAIL to point at and §1 and §2 have eleven.

---

## 5. What this note does not do

* **No structural grading of what is left.** R502.8.1 and R602.6 are prescriptive envelopes.
  What a legal hole does to a member's capacity is `structural.*`'s question, and neither
  section asks it.
* **No repair is proposed.** R602.6.1's tie is stated as the condition under which a cut
  plate is acceptable, never as something the engine adds to a model. Introducing a strap,
  a reinforcement or a wider stud to make a route legal is a structural redesign and
  belongs to a person.
* **No notch is ever proposed.** A run wants a bore; where the model authors a notch it is
  graded, and the router will not invent one at any price.

---

## 6. A header is collected, and honestly ungraded

**The bug was one literal.** `leg_crossings` listed the categories it would measure —
`stud`, `king`, `jack`, `cripple`, `plate`, `sill` — and `header` was not among them. So a
run passing over a door met *nothing*, and the report was silent about the one member in a
wall carrying an opening's whole tributary load into two jacks. Silence is not a verdict, and
it is the failure mode this whole module exists to end.

**`header` is NOT added to `STUD_CATEGORIES`, and that is deliberate.** R602.6 describes
studs. A stud is a column: the question a hole asks it is how much section is left to carry
axial load, which is why the rule is a plain fraction of the depth. A header is a beam with a
point load's worth of roof or floor on it, and what a hole costs it depends on where along
the span it sits and what the span carries. The two questions are not the same question and
one table cannot answer both. So a header gets its own predicate, `header_bore`, and its own
check id, `mep.run_through_header`.

**And the honest answer is UNKNOWN.** No IRC section publishes a bore or notch table for a
header: R502.8.1 is floor joists, R802.7 is rafters and ceiling joists, R602.6 is studs, and
R602.7 sizes headers without saying anything about drilling one. Grading a 2-2x8 header
against R502.8.1 because its section is also a rectangle is exactly the mistake `_engineered`
refuses one product family further along. So the verdict prints the numbers — the diameter,
the depth — and names the gap, with the remedy being the header designer's own allowable.
R502.8.1's D/3 is quoted **for scale only**, and the basis text says so in those words.

**One case is determinate and needs no table**: a penetration as deep as the member. That is
not a hole drilled in a member that stays whole, it is the header's removal, and a severed
header does not carry the opening under it. FAIL.

**Worked on this house.** Six runs meet a header, all of them `2-2x8` (3.000" x 7.250"):

| run | wall | penetration | verdict |
|---|---|---|---|
| `PR-B-KITCH-DRAIN` | `W-B-CW` | 2.38" | UNKNOWN — inside a joist's D/3 = 2.42", which decides nothing here |
| `PR-M-S-BATH1-DRAIN` | `W-B-CW` | 3.50" | UNKNOWN |
| `PR-B-MAIN-DRAIN` | `W-B-CW` | 4.50" | UNKNOWN |
| `DU-B-ERV-R-SAUNA-SUP` / `-EXH` | `W-B-CW` | 4.00" | UNKNOWN |
| `DU-B-ERV-R-GYM` | `W-B-CS3` | 4.00" | UNKNOWN |

Six UNKNOWNs where there were none is not a regression — it is six holes through a header
that nobody had looked at. Four of the six are over half the header's depth, which is the
kind of number a person wants in front of them whether or not a table grades it.

### 6a. Where along the header, and how much of it (2026-09-22)

**Every one of those six printed dead midspan until today, and the station was a bug.**
`leg_crossings` read `shape.centroid` for both the station and the elevation it sampled the
run at. For a STUD that is where the run meets it, and nothing moved. For a HORIZONTAL
member — a plate, a sill, a header — the centroid is the member's own midpoint, so all six
crossings of `header-0` reported x = 57.00" (the middle of a 37.50"–76.50" member) and were
graded at the elevation the run happens to have there. A hole's cost to a bending member is
a question about WHERE ALONG THE SPAN it sits, so a midspan station is not a detail: it is
the single fact a hole chart is indexed on. The station is now the centroid of the run's own
AXIS where it lies inside the member, falling back to the swept envelope where the axis
misses and only the envelope grazes. (The axis, not the envelope: an envelope clipped by the
member's END drags its own centroid inward, which put the 39.00" crossing at 39.25".)

**And a partial overlap is a NOTCH, not a bore.** `MemberCut.through_in` is how much of the
run's outside diameter the member actually loses at that station — the run's OD band clipped
against the member's own z band. `DU-B-ERV-R-SAUNA-SUP` runs at −21.94", 0.25" above the
header's −22.19" top, so a 4" duct takes **1.75" off the top face** and not a 4" bore; it
was only ever admitted by `leg_crossings`' ±radius slop and now says why. The rest sit
wholly inside the member and their `through_in` equals their diameter.

| run | member | station (x, y) | z | OD | cut | reading |
|---|---|---|---|---|---|---|
| `DU-B-ERV-R-SAUNA-SUP` | `W-B-CW` `header-0` | **39.00", 216"** | −21.94" | 4.00" | **1.75"** | notch off the top, **dead on the west jack face** (RO is x 39"-75") |
| `DU-B-ERV-R-SAUNA-EXH` | `W-B-CW` `header-0` | **45.00", 216"** | −23.44" | 4.00" | **3.25"** | notch off the top, 7.50" in from the member end (6.00" from the west jack face) |
| `PR-B-KITCH-DRAIN` | `W-B-CW` `header-0` | **54.00", 216"** | −27.21" | 2.38" | 2.38" | bore, 3.00" west of midspan, low in the section |
| `PR-M-S-BATH1-DRAIN` | `W-B-CW` `header-0` | **54.77", 216"** | −26.48" | 3.50" | 3.50" | bore, near midspan |
| `PR-B-MAIN-DRAIN` | `W-B-CW` `header-0` | **72.00", 216"** | −25.04" | 4.50" | 4.50" | bore, **3.00" from the east jack face** (RO ends x=75") |
| `DU-B-ERV-R-GYM` | `W-B-CS3` `header-0` | **216", 156.00"** | −25.44" | 4.00" | 4.00" | bore, 8.94" from the member's north end (7.44" from the north jack face) |

Both headers are `2-2x8` (3.000" x 7.250"), 39.00" long, z −29.44"…−22.19". Every verdict is
still UNKNOWN: no IRC table reaches a header and none was invented to reach one. What changed
is that the numbers a person (or a published chart) needs are now true.

**The short-cripple gap — closed 2026-09-22, and it was live.** Above `D-B-FURN`'s header
there is **6.56"** of cripple to the plate. `stud_bore` graded a hole against the stud's DEPTH
(a non-bearing 2x8: 60% of 7.25" = 4.35") and never its LENGTH — so it would have **PASSed a
4.00" hole through a 6.56" cripple**, leaving 1.28" of wood above it and 1.28" below. R602.6
is written about a stud running floor to plate; a 6.56" block with a 4" hole in it is not a
bored stud, it is two 1.28" slivers. This was called hypothetical and was not: `PR-B-COND`
already crossed `W-B-CS3`'s **5.75"** `cripple-head-0-02` and read PASS.

The gate is a **length** gate, not an edge gate: a member shorter than **2 x its depth**
(`STUD_MIN_LENGTH_DEPTHS`) is a block, and a bore in it is **UNKNOWN with the numbers**, never
FAIL — nothing published governs it. 5.75" < 2 x 5.50" = 11.00", so `PR-B-COND` x `W-B-CS3`
is now the one UNKNOWN this adds on catlin; 6.56" < 2 x 7.25" = 14.50" for the 2x8. (A bare
"clear wood above and below" edge rule was weighed and refused: it flips six findings, five
of them noise.)

---

## 7. `PlateTie` — the word the model was missing

R602.6.1 permits a top plate cut past 50% of its width **with** a galvanized 16 ga x 1 1/2"
tie lapping 6" past the opening each way on eight 10d nails a side (§3). The check could only
say UNKNOWN because nothing in the model could say the strap was there. `PlateTie` is that
word: `wall`, an optional `covers` list of run tags (empty = every cut in that wall's top
plate), a `product`, and R602.6.1's own four numbers as defaults.

It is a **spec and not a solid** — it resolves to no geometry and bills no unit — for the
same reason the check reads it off the authored plan rather than the resolved model: the fact
being recorded is "this detail is drawn", not "this part is here at this point". The engine
reads it and never writes it, exactly as `mep_bores` states the tie as a *remedy* and never
applies one: introducing a strap to make a route legal is a structural redesign.

**With the word, absence becomes evidence of absence, and the verdict becomes a FAIL** naming
the element to author. That is the trade the suppression in `preferences.toml` was waiting
for.

**And the same "this is not a cut at all" guard that §1 gives a stud now applies to a plate.**
Once the penetration is as wide as the plate, the plate is *interrupted* rather than notched:
that is a framed opening with a header over it, and R602.6.1 is about a plate that stays
continuous either side of a cut. Reporting `18.00" out of a 3.50" plate` was arithmetic about
a notch nobody would cut.

**Width is not the only way to sever a plate (2026-09-22).** `PR-B-SAUNA-VENT` crosses
`W-B-ESS-W`'s 2x6 `plate-top-1` level, at -15.31", and its 2.38" outside takes the plate's
**whole 1.50" thickness** across its whole 5.50" width. 2.38 / 5.50 = 43%, under the 2.75"
line, so the width rule read PASS about a plate with nothing left at that station. The prior
question is now asked first: full thickness **and** both long faces met ⇒ severed, UNKNOWN
with the header remedy. A vertical bore through a plate meets neither face and stays an
R602.6.1 cut. On catlin it moves that one PASS to UNKNOWN and nothing else; the existing
`mep.run_through_plate:PR-B-SAUNA-VENT` suppression already covers it.

**The whole crossing, not one leg (2026-12-25).** `PR-B-KITCH-DRAIN` turns 45 degrees inside
`W-B-STR`'s plate line, so no one leg met both long faces and the drain read PASS. The legs are
measured as one cut now: at each point across the ply, how deep the run goes (`resolve/mep_plate_loss.py`).
Summed over the width and divided by the 1.50" thickness that is the hole that would take as much
wood. All 5.50" severs the ply; over 2.75" wants the tie; a riser is its own diameter, as before.
The code says "50 percent of its width" and nothing of depth, so counting a shallow cut across the
whole width by its share is this engine's reading. Newly named, both on `W-B-STR`'s upper ply:

| run | depth into the 1.50" ply | as a hole | |
|---|---|---|---|
| `PR-B-KITCH-DRAIN` | 0.81" to 0.99" | 3.14" | FAIL |
| `PR-B-CW-TRUNK` | 0.825", square across: 5.50 x 0.825 / 1.50 | 3.02" | FAIL |

Both have since moved below the plates, which rose 1 9/16" to the joists (underside -14 7/8"): the
drain at y 415, centre -16.3" at the wall, and the trunk at y 418, centre -15.81". Each clears the
plate by 1/4" in the stud bay between y 408 and 423 1/4, so neither needs a tie.

**Catlin's thirteen, split by that guard** (it was fifteen when §3 was written; D3 moved two
ducts):

| class | count | runs |
|---|---|---|
| real R602.6.1 cut, over 50%, no tie authored → **FAIL** | 4 | `PR-B-KITCH-DRAIN` @ `W-B-ESS-W`; `PR-B-SAUNA-VENT` @ `W-B-SA-N2`, `W-B-ESS-W`, `W-B-ESS-S` — all 2.38" through a 2x4 plate against the 1.75" line |
| penetration as wide as the plate → framed opening, **UNKNOWN** | 9 | the 4", 6", 10" and 18" ducts (`DU-B-ERV-R-SAUNA-*`, `DU-ERV-RISER-*`, `DU-S-HP-*`) |

Four is the number this house has to answer, and it answers it by authoring four ties:

```python
PlateTie(uid="", tag="PTIE-W-B-ESS-W", wall="W-B-ESS-W", product="Simpson PSPN516Z")
PlateTie(uid="", tag="PTIE-W-B-ESS-S", wall="W-B-ESS-S", product="Simpson PSPN516Z")
PlateTie(uid="", tag="PTIE-W-B-SA-N2", wall="W-B-SA-N2", product="Simpson PSPN516Z")
```

(Three, not four: `W-B-ESS-W` carries two of the four cuts and one tie with an empty `covers`
ties every cut in that wall. Where a wall's plate is cut in two places far apart, author two
ties with explicit `covers` instead — the strap is a real 12"-long part at a real station, and
a single blanket entry would be claiming one part does two jobs.)

---

## 8. A header hole chart, read — and why no row of it reaches these six (2026-09-22)

**Superseded 2026-12-21 for the four over `D-B-FURN`:** that door and `W-B-CW` are removed, so no
catlin run meets a header. The chart reading stands; read §8.2-§8.5's present tense as 2026-09-22.

§6 said the verdict is UNKNOWN because no **IRC** table publishes a bore limit for a header.
The remedy it named was "the header designer's own allowable", and for a Trus Joist header
that allowable is published: Weyerhaeuser **TJ-9000** *Trus Joist Beam, Header and Column
Specifier's Guide*, April 2021, **p.26, ALLOWABLE HOLES**. The engine can hold it now —
`PublishedHole` on `Door`/`DoorType`/`RoughOpening`, graded by
`resolve/mep_hole_chart.py` through `header_bore(..., chart=...)`. What follows is the chart
as read, then the chart worked against this house.

### 8.1 The chart, transcribed

**1.55E TimberStrand® LSL headers and beams.** Allowed hole zone suitable for headers and
beams with uniform and/or concentrated loads anywhere along the member. **Round holes only.
No holes in headers or beams in plank orientation.** The zone is drawn as **8" off each
bearing**, the middle **1/3 of the depth**, and two holes no closer than **2 x the diameter
of the largest hole**.

| header or beam depth | maximum round hole |
|---|---|
| 9 1/2" | 3" |
| 11 7/8" | 3 5/8" |
| 14"–16" | 4 5/8" |

**Other Trus Joist® headers and beams** (1.3E TimberStrand LSL, Microllam® LVL, Parallam®
PSL). **Uniform loads only**; no holes in cantilevers; round holes only; none in plank
orientation. Microllam LVL and Parallam PSL take the **middle 1/3 of the SPAN** as their
zone, which is a stricter shape than the LSL page's 8".

| header or beam depth | maximum round hole |
|---|---|
| 4 3/8" | 1" |
| 5 1/2" | 1 3/4" |
| 7 1/4"–20" | **2"** |

Note the shape of the first table: every maximum is a shade under a third of its own depth
(11.875/3 = 3.96 against 3.625). The diameter limit and the depth band are one rule stated
twice, which is why a chart transcribed as a diameter alone is not the chart.

### 8.2 What depth actually fits

Neither of these headers can simply grow. Above `D-B-FURN`'s head there is **13.82"** to the
top plate (the 7 1/4" header plus 6 9/16" of cripple) and above `D-B-GYM`'s **13.00"**. So
**11 7/8" is the deepest Trus Joist member either opening can take**, and 11 7/8" caps the
LSL page at **3 5/8"** and the LVL/PSL page at **2"**. A 14" member — the row that publishes
4 5/8" and would be the only one reaching `PR-B-MAIN-DRAIN`'s 4.50" — does not fit in either
wall.

### 8.3 The six, each against the row that would be best for it

Read at the deepest member that fits, **1.55E TimberStrand LSL, 11 7/8"**: 3.625" maximum,
8" off each bearing, hole zone 3.958"–7.917" up from the bottom face (so **3.958" of clear
wood** to the nearer face), holes 2 x diameter apart. The bearing is the **jack face** and
not the member end — a header runs over its jacks, so `D-B-FURN`'s 39.00" member bears on a
36.00" clear span with 1.50" of jack at each end.

| run | cut | from bearing | clear to nearer face | to the next hole | verdict |
|---|---|---|---|---|---|
| `DU-B-ERV-R-SAUNA-SUP` | 1.75" **notch** | 0.00" | 0.00" | 6.00" | **refused: round holes only** |
| `DU-B-ERV-R-SAUNA-EXH` | 3.25" **notch** | 6.00" | 0.00" | 6.00" | **refused: round holes only** |
| `PR-B-KITCH-DRAIN` | 2.38" bore | 15.00" ✓ | **1.04"** vs 3.96" | **0.77"** vs 7.00" | over the zone, twice |
| `PR-M-S-BATH1-DRAIN` | 3.50" bore ✓ | 15.77" ✓ | **1.20"** vs 3.96" | **0.77"** vs 7.00" | over the zone, twice |
| `PR-B-MAIN-DRAIN` | **4.50"** vs 3.625" | **3.00"** vs 8" | 0.60" vs 3.96" | 17.23" ✓ | over on every term |
| `DU-B-ERV-R-GYM` | **4.00"** vs 3.625" | **7.44"** vs 8" | 1.25" vs 3.96" | — | over on size and zone |

**One fact governs all six and it is not the diameter.** Every one of these runs passes
within **1 1/4" of the header's bottom face**, because every one of them is a service under
a floor deck crossing a wall just above a 6'-8" door head. The chart's hole zone is the
middle third of the depth, so **a deeper header moves the zone UP and further from every one
of them**: 11 7/8" wants 3.96" of clear wood where 7 1/4" wants 2.42", and not one of the six
has even 1.30". **Depth is not the lever here, and retyping either header to LSL buys
nothing** — which is why neither was retyped and neither opening carries a `PublishedHole`
row. Authoring one would turn six honest UNKNOWNs into six FAILs and state a design that is
not built.

`PR-B-MAIN-DRAIN` is the one that does not even get to that argument: 4.50" is over the
3 5/8" of the only depth that fits, and 3.00" from the east jack face is inside the 8" no row
of this chart allows a hole in. **No published chart closes it**; it is a rerouted run or an
engineered header, and §8.2's 13.82" is the number any such design starts from.

### 8.4 What the engine now does with a chart it is given

Four outcomes and no fifth, the `checks/structural/published.py` discipline:

* **drift** — the row was read for a member the model no longer has, a ply count nothing
  states, or a span longer than the row's. UNKNOWN naming the mismatch, never a PASS off a
  stale row. A guard the crossing cannot answer (no span, no bearings) is a *mismatch*, not
  agreement.
* **refused** — a notch against a round-hole chart, a diameter over the row, a hole inside
  the bearing zone or outside the depth band, or two holes closer than the chart allows.
* **PASS** — with the zone printed term by term and the chart's own `condition` after it.
* **no chart** — exactly §6's answer, word for word. The `_engineered` refusal ("cut to the
  fabricator's chart") now sits BELOW the chart lookup, which is the whole feature: handing
  the engine that very chart has to be reachable, and without one nothing moved.

**Minimum spacing is a fact about the MEMBER, not about one run.** `PR-B-KITCH-DRAIN` and
`PR-M-S-BATH1-DRAIN` are 0.77" apart in one header and each is a legal diameter on its own;
the pair is what no chart allows. `mep.run_through_header` therefore collects every header
cut in the house keyed by member before it grades any of them — the R502.8.1 `nearest_cut_in`
idiom of §4, one member family along.

### 8.5 What moved, what refused, and what the refusals rest on (2026-09-22)

Two of the six left the header. Four did not, and each refusal is a measurement rather than
a shrug.

| run | outcome |
|---|---|
| `DU-B-ERV-R-SAUNA-SUP` | **moved.** x=3'-3" -> **x=1'-0 1/2"**, crossing `W-B-CW` in its west clear bay (x 9 1/2"..15 1/4"). Nothing cut. |
| `DU-B-ERV-R-GYM` | **moved.** Rises 6 1/8" to -19 5/16" and crosses **over** `D-B-GYM`'s header, in the 5 3/4" of open wall between the header top and the double top plate, 7.8" from the nearest cripple either way. Nothing cut. |
| `DU-B-ERV-R-SAUNA-EXH` | **refused.** |
| `PR-M-S-BATH1-DRAIN` | **refused.** |
| `PR-B-KITCH-DRAIN` | **refused.** |
| `PR-B-MAIN-DRAIN` | **refused.** |

**`W-B-CW` has exactly two bays a 4" run fits**, x 9 1/2"..15 1/4" (5 3/4") and
x 16 3/4"..31 1/4" (14 1/2"), and the wide one is already three lanes deep:
`DU-B-ERV-R-BENCH` at x=2'-0"/-27.94", `PR-B-WC2-DRAIN` at x 28 1/4"..31 3/4", and whatever
takes the 5 1/4" of free bay at x 16 3/4"..22". Everything below turns on that.

**`DU-B-ERV-R-SAUNA-EXH`** (3 1/4" notch). Its own tier, -23.44", is inside
`PR-B-SINK2-DRAIN`'s rake: measured clearance 0.43" at x=1'-8", 0.00" at x=1'-9", negative
east of that, and x=2'-4" lands 1.6"-3.2" inside SINK2, SH2 and WC2 at once. Jogging east at
**any** station between y=16'-2" and the wall crosses `PR-B-WC2-DRAIN`'s x=2'-4 1/2" lane at the
same elevation. Under the drains is BENCH; over them is the deck. The supply took the west
bay and only one 4" duct fits it.

**`PR-M-S-BATH1-DRAIN`** (3.50" bore) and **`PR-B-KITCH-DRAIN`** (2.38" bore, 0.77" from it).
The squared route the reroute pass tried — west at y=26'-6", south down x=1'-7", east to the
(3'-0", 16'-6") tie — puts the crossing in the free 5 1/4" of the wide bay and **costs no
developed length at all** (178" either way: an L and its diagonal differ only in the corner).
It still fails, and the reason is structural rather than incidental: **the bay is west of
x=2'-0" and the tie is at x=3'-0"**, so any route reaching it crosses `DU-B-ERV-R-BENCH`'s
x=2'-0" lane and `PR-B-WC2-DRAIN`'s x=2'-4 1/2" lane **twice**, in the four feet where every
basement service converges on one tie point. Measured, it adds four `mep.run_interference`
FAILs. Clearing them would want the drain above -22" (it is already under the deck) or below
-31" (it ties in at -28"), and a gravity drain cannot do either. The diagonal is clean
precisely because it never goes west of x=3'-0".

**`PR-B-MAIN-DRAIN`** (4.50" bore, 3.00" from the east jack face). `haus route --run
PR-B-MAIN-DRAIN --alternatives 3 --evaluate` returns **no proposal at all**: *"nothing
downstream of it is derivable, so there is no root to route to"* — it IS the building drain.
A 4.50" run needs the full 5 1/4" of free bay, which is the same slot the two drains above
cannot reach either; and §8.3 has already shown no TJ-9000 row covers 4.50" at a depth that
fits, at 3.00" from a bearing, in the bottom third of the section.

**Closed by §9 (B1): the header is gone, not designed.** Kept as the record of why. Four
holes remain in one 2-2x8: a 3 1/4" notch off the top face, two bores 0.77" apart near
midspan, and a 4.50" bore three inches from a jack. No published chart reaches any of them
and the engine said so in four UNKNOWNs rather than inventing a fraction.

---

## 9. B1: `W-B-CW` is nonbearing, so `D-B-FURN` takes R602.7.4's flat header (2026-09-22)

**Superseded 2026-12-21:** `W-B-CW`, `W-B-CW3` and `D-B-FURN` are removed; every crossing
listed here and in §8 is a free-air run. Kept for the R602.7.4 reading.

**The wall carries nothing, measured.** `FS-M-WEST`'s I-joists span x, parallel to `W-B-CW`
(axis y = 216"), on the y = 208" and 224" lines; the wall's 8.52" footprint (y 211.74"-220.26")
sits wholly between them. No floor names it in `bearing_refs`, no wall `stacks_on` it, no
post or beam lands on it, and its top plate (-12.63") stops 3/4" under the only framing in
that bay — the tub's blocking and the derived partition block, both at -11.88". It was
already graded as non-bearing by R602.6; it is now *authored* `NONBEARING`.

**R602.7.4**: "Load-bearing headers are not required in interior or exterior nonbearing
walls. A single flat 2-inch by 4-inch member shall be permitted to be used as a header ...
for openings up to 8 feet in width if the vertical distance to the parallel nailing surface
above is not more than 24 inches. For such nonbearing headers, cripples or blocking are not
required above the header." Three things follow in the engine:

* **The member is the wall's own 2x, laid flat** — `flat 2x8 nonbearing`. 2x4 is the code's
  minimum; a flat 2x4 in a 7.25" wall leaves one face's head finish with nothing to nail to.
  It resolves 1.50" tall (z -29.44"..-27.94"), not on edge. Nailing surface above: the plate
  underside at -15.63", 12.31" up, inside the 24".
* **No cripples.** The two 6.56" cripples are gone, so §6a's short-cripple gate has nothing
  here to govern: no run crosses a cripple.
* **A cut in the nailer is not a header bore.** It carries no tributary load, so
  `header_bore`'s question is not asked; `mep_bores.flat_header_cut` PASSes while wood is left
  and is UNKNOWN only where a run takes its whole 1.50" (the head nailing is severed).

**The four crossings, re-measured** (station, run z, OD band; the nailer top is -27.94"):

| run | before (2-2x8) | after (flat 2x8) |
|---|---|---|
| `DU-B-ERV-R-SAUNA-EXH` | 3.25" notch, UNKNOWN | x 45.00", band -25.44"..-21.44": **cuts nothing**, 2.50" over the nailer, 5.50" off the west king |
| `PR-B-KITCH-DRAIN` | 2.38" bore, UNKNOWN | x 54.00", band -26.29"..-23.91": **cuts nothing**, 1.65" over the nailer |
| `PR-M-S-BATH1-DRAIN` | 3.50" bore, UNKNOWN | x 60.00", band -26.51"..-23.01": **cuts nothing**, 1.43" over the nailer |
| `PR-B-MAIN-DRAIN` | 4.50" bore, UNKNOWN | x 72.00", band -25.41"..-20.91": **cuts nothing**, 2.53" over the nailer, 2.25" off the east king |

`PR-B-MAIN-DRAIN` never meets R602.6 at all: with no cripple in the head there is no stud
to measure its 4.50" against (a non-bearing 2x8's limit is 60% x 7.25" = 4.35", and it
would have been 0.15" over). No lane shift was needed.

**Dry-fire collector lift, 2026-10-13.** The y198" collector and CO-B-COLLECTOR rose
2 1/2"; the x36" underside is now 80.8875" AFF. Its ceiling branches were regraded
to arrive above the raised barrel. The kitchen drain retains its former northern
profile through y312", then falls 0.474"/ft into the collector; flattening the entire
leg hit CD-B-GARAGE and CD-B-DATA-MEDIA. The table above records the resulting current
crossings. Both former flat-header notches now clear the nailer; the four crossings
cut no header at all. The condensate no longer uses the door's west-jamb bay: it passes
W-B-CW3 at x90", between the x81" and x97" studs. D-B-FURN remains at x39" without
a condensate constraint.

**2026-10-29: stale above, corrected.** `W-B-CW` is now `INT_2X4_PLUMBING` (4.52" thick, a
3 1/2" stud plane), not the 8.52" wall this section measured, so "the wall's own 2x, laid
flat" is a flat 2x4; the door still authors `flat 2x8 nonbearing`, a 7 1/4" board that
overhangs both faces (an owner question in the door-sizing study). The crossings moved too:
`DU-B-ERV-R-SAUNA-EXH` runs at x 12.5" and `PR-B-KITCH-DRAIN` no longer crosses W-B-CW west of
x 100", so over the head (RO x 39"-75", nailer top -27.94" while held at 6'-8") only
`PR-M-S-BATH1-DRAIN` (x 60") and `PR-B-MAIN-DRAIN` (x 72") remain, both over it. The derived
81.51" RO (the door-sizing study) raises the nailer 1.51" and BATH1-DRAIN would notch it
0.09", undoing the lift above.

**Owner, 2026-10-29: released.** The header is a flat 2x4 (`flat 2x4 nonbearing`, flush with
both faces), its top at -26.43". The nailer cannot be nudged without holding the RO (its
underside is the derived head), so the 0.09" notch by `PR-M-S-BATH1-DRAIN` at x 60" is
accepted: `flat_header_cut` PASSes it with 1.41" of the 1.50" nailer left.

---

## 10. The router prices the same holes (2026-11-03)

`typehaus/routing/members.py` reads the resolved studs, plates and joist lines and grades
every lattice edge with the functions above, so a lane the search takes is one these checks
pass. Reproduced by `packages/engine/tests/test_routing_members.py`.

**One wall.** A 2x4 partition running in x, stud plane 3 1/2" deep (y 0..3 1/2"), studs at
x = 0, 16, 32, 48". A 1/2" PEX line (0.625" OD) runs along the cavity's centre, y = 1 3/4",
from x = 8" to x = 56".

* It meets the studs at 16, 32 and 48: **three bores**.
* Each is legal: 0.625" against a non-bearing stud's 60% x 3.50" = 2.10", leaving
  (3.50 - 0.625) / 2 = 1.4375" of stud either side against 5/8".
* Cost: 48" of travel + 3 x `bore_stud_in` 12" = **84"**.
* The lane may sit off the stud's centre by at most 1.75 - 0.3125 - 0.625 = **0.8125"**. At
  1" off it would leave 0.4375" of stud on one side, and the edge is refused.
* A 2" PVC drain (2.375" OD) in the same wall marked bearing is refused: 40% x 3.50" =
  1.40".

**One floor.** Solid-sawn 2x10 joists (9 1/4" deep) at y = 16 and 32", z 0..9 1/4". A 2" PVC
line crosses in y from y = 8" to 40" at z = 4 5/8".

* **Two bores**, each legal: 2.375" against D/3 = 3.083", and the centreline is inside
  R502.8.1's band, 2" + 1.1875" = 3.1875" .. 9.25 - 3.1875 = 6.0625" above the joist bottom.
* Cost: 32" of travel + 2 x `bore_joist_in` 36" = **104"**.
* At z = 7" the hole leaves 1.0625" to the top edge and the edge is refused.

**A run that stays still holds its holes.** A search hides the runs it may occupy (`touch`), and
the run a drain ties into is one of them; so a branch could take a D pocket, or sit 2.7" from a
TJI hole, beside its own parent. `holes.kept_lines` hands the touched runs that stay back as laid
lines, and a tree's `Branches.laid_lines()` hands the main and every branch laid so far: the same
rules as above (one run per D pocket, "2 x the larger hole" clear in a TJI), read off the same
`leg_crossings` stations. The 2" run through D13 in §13 is the worked case: it takes the pocket
once, and a second run through it is refused until the first is lifted.

## 11. The I-joist ladder: ESR-1153 Table A, read (2026-11-06, decision #117)

`typehaus/library/joists.py` transcribes the 11 7/8" TJI 230 round-hole row of ESR-1153 Fig. 2
Table A ("minimum distance from inside face of END support to nearest EDGE of hole"), with
TJ-4000 (July 2019 p.8, the edition read; the house cites July 2025 for spans) for the 5"
and 7" columns, which ESR-1153 omits. The two agree on every shared column:

| round hole up to | 1 1/2" (field) | 2" | 3" | 4" | 5" | 6 1/2" | 7" | 8 7/8" |
|---|---|---|---|---|---|---|---|---|
| support face to hole edge | 6" | 1'-0" | 1'-6" | 2'-0" | 2'-6" | 3'-0" | 3'-6" | 6'-6" |

Footnote 1: clear distance between holes >= 2 x the largest hole. TJ-4000: a 1 1/2" hole may
go anywhere outside the 6" hatched zone at each support, 3" edge to edge from a larger hole
(always inside fn 1's 2 x D). No span-adjustment factor is published, so none is modelled.
Table B (intermediate/cantilever) is not transcribed; a cantilevered tip grades UNKNOWN.

**The drilled hole is OD + 1/4"** (`DRILLED_HOLE_CLEARANCE_IN`): 1/2" PEX 0.625 -> 0.875,
3/4" PEX 0.875 -> 1.125, 1" 1.125 -> 1.375 (field holes); 1 1/4" 1.375 -> 1.625 (2" row);
1 1/2" PVC 1.900 -> 2.15 and 2" PVC 2.375 -> 2.625 (3" row, 18"); 3" PVC 3.500 -> 3.75 (4"
row, 24").

**Support faces** (`mep_crossings.support_faces`): a deck tip seated on a plate is tip +/- seat
(FS-ATTIC 2.25 + 3.75 = **6.0"**; FS-M-WEST 6.0" and 216 - 2.75 = **213.25"**); an end at a
floor header's face hangs there (FO-A-STAIR, FO-M-ERV-OA). Every other end is cut on its
support's AXIS (`resolve/floors.py`), so its face is the far edge of the plate or flush beam
under it: FS-ATTIC joists 017-019 end at x=120 on `BM-S-BATH-E` (120 - 2.625 = **117.375"**),
020-025 on `W-S-BA-E1B`/`-BA-E`'s 2x6 plate (120 - 2.75 = **117.25"**); east of `FO-A-HALL`
they start on `BM-S-HALL` (216 + 2.625 = 218.625"); a line split over the x=18' wall bears on
half its plate (216 -/+ 2.75). Where no support is found, the deck's larger seat is taken in.
(Until the review of 2026-11-06 the x=120 ends were read as hung at 120.0, 2.75" generous.)

Edge = |station - face| - hole/2. Worked, as found and as moved:

1. **`PR-S-SUITEBATH-VENT`** (1 1/2", hole 2.15, 3" row 18"): at x=108, 117.25 - 108 - 1.075 =
   **8.18" < 18 FAIL** on nine joists. Moved to x=90: 117.25 - 90 - 1.075 = 26.2" PASS.
   `PR-M-WC-VENT` (2", hole 2.625) at 98.5 stood 117.25 - 98.5 - 1.3125 = **17.44" < 18**, so
   its attic leg jogs to x=97.8: **18.14" PASS**, and 7.8 - 1.075 - 1.3125 = **5.41" >= 2 x
   2.625 = 5.25** clear of the suite vent. The window is 97.64..97.94; the two vents cannot
   move apart without moving the suite vent's stack connection. x=100.7 (the review's fix)
   would have overlapped WC-VENT's hole, so the three attic vents are laid out together.
2. **`PR-S-BATH1-VENT`** (2", hole 2.625): its diagonal met joist 023 at x=112.1: 117.25 -
   112.1 - 1.3125 = **3.8" < 18 FAIL**, and on 022 at x=94.7 it stood 98.5 - 94.7 - 2.625 =
   **1.2"** from WC-VENT against 5.25. Now square, on x=40: 40 - 6 - 1.3125 = **32.7" PASS**.
3. **`PR-B-CW-TRUNK`** (1 1/4", hole 1.625, 2" row 12"): at x=209 on FS-M-WEST joist 012,
   213.25 - 209 - 0.8125 = **3.44" FAIL**; at x=200, 213.25 - 200 - 0.8125 = **12.44" PASS**.
   Superseded 2026-11-12 (§11a): the trunk no longer runs on joist 012's line at all.
4. **`PR-B-HW-SAUNA` / `PR-B-CW-SAUNA`** (1/2", hole 0.875, field 6"): at 207/208, 5.81" and
   4.81" against 6, and 1 - 0.875 = **0.125"** apart against 1.75. Now 195 / 206.5
   (2026-11-09, BATH2 drain bay coordination): 17.8" and
   213.25 - 206.5 - 0.4375 = **6.31" PASS**, 10.62" apart. (The x=200 trunk hole in joist
   x00 is gone since 2026-11-12; the sauna hot's x=195 holes are at 103.2" now.)
5. **`PR-B-CW-BATH2`** (3/4", hole 1.125, field 6"): x=12, 12 - 6 - 0.5625 = **5.44" FAIL**;
   x=13, **6.44" PASS**.
6. **`PR-B-HW-BATH2`** (1/2", hole 0.875, field 6"): its riser foot at x=9 would be
   9 - 6 - 0.4375 = **2.56" FAIL** through joist 012, so it crosses at x=16: **9.56" PASS**
   and jogs west in the 192..208 bay (2026-11-12).

**What the review's probe missed is fn 1.** Graded by the check, the spacing rule also took
`PR-B-CW-BATH1` (1.6" off the trunk's 1.625 hole against 3.25; moved to 62), `PR-B-TUB2-DRAIN`
/ `CW-BATH1` on joist 013 (0.6" against 4.3) and `PR-B-CW-SUITE` (5.56" off the 3.75" suite
drain hole against 7.5; tee moved to 110). Every TJI crossing in the house now PASSes and cites
its row; the router refuses a lattice edge outside the zone and prices one inside it as
`bore_engineered_in`, not `bore_unpublished_in`.

### 11a. Nothing rides a web: FS-M-WEST's cold lanes off joist 012 (2026-11-12)

`mep.run_in_joist_web` FAILs a leg along, or a riser in, the web strip of an I-joist (the
web thickness, between the flanges). The cold trunk rode y=16'-0", which IS joist 012's
line, and seven branches teed or rose there. FS-M-WEST lines near it: 160, 170, x00 at 186,
012 at 192, 013 at 208 (TJI 230, bottom 97 9/16" basement-relative, flanges 1 1/4", window
98 13/16"..108 3/16"). A sister block at x=74.56" closes the 192..208 bay (a point load: not
bored). The band stays 100 5/8"; hot crossings ride 103.2".

| run | lane now | holes on x00 / 012 |
|---|---|---|
| `CW-TRUNK` | down x=4'-9" to the 170..186 bay, east on y=14'-8", step to y=15'-0" at x=200 | x=57 (1.625) |
| `CW-BATH2` / `CW-SBATH` / `FILLER-CW` | tee the trunk's x=57 leg in the 192..208 bay at y=200 / 204 / 196 | none |
| `CW-BATH1` | tees the trunk's x=57 leg at y=268, 3" east to its riser | none (four bores gone) |
| `CW-WASH`, `BATH-WC-CW`, `CW-WH`, `BATH2-SH-CW`, `CW-HYD` | square off y=14'-8" at x=100 / 139.5 / 138.15 / 96.365 / 72 | 100 and 139.5 (1.125 / 0.875) |
| `CW-SUITE` | square off at x=183, north, 6" east in the 208..224 bay to the riser | x=183 (1.125) |
| `HW-BATH2` | up at x=90 to 103.2", y=189 in the 186..192 bay, back through 012 at x=16 | 012 at 90 and 16 (0.875) |
| `BATH2-SH-HW` / `HW-SAUNA` | 99 7/16" / 100 5/8" -> 103.2" | 012 at 104 / 154.5; x00 at 195 |

Fn 1 on joist 012, the tight pair: x=100 (1.125) and x=104 (0.875) leave
4 - 0.5625 - 0.4375 = **3.00"** against 2 x 1.125 = 2.25. On 013 the TUB2 drain's diagonal
hole at x=91 (2.625) stands 9 - 1.3125 - 0.5625 = **7.1"** off the wash cold against 5.25;
`CW-BATH1`'s x=82 hole, which sat between them, is gone. On x00, x=183 / 195:
12 - 0.5625 - 0.4375 = 11.0". `CW-SUITE` left x=189 because `ED-B-STAIR-CAN3`'s housing is
on the x=190" line. With the runs gone, the resolver reframes `W-B-CW3`'s partition block at
x=81 (a box round the TUB2 drain) and `W-B-CW2`'s at x=168 (both walls gone 2026-12-21).

**Not graded, found on the way:** `PR-B-HW-SUITE`'s jacketed leg at (197", 204..216") is
centred 1/8" under joist 013 and its jacket reaches 0.81" into the bottom flange.
`leg_crossings` takes a crossing only when the centreline is inside the member's z band,
and `run_in_joist_flange` leaves "across" legs to the crossing check, so neither sees it.

## 12. A header hole chart for a FLOOR header, and the two tub drains it shuts out (2026-11-07)

**The chart.** Boise Cascade EWP, *BCI Joist and Versa-Lam LVL Specifier Guide: U.S. East*,
MTP-E7000 Rev. 07/26, p.26 "Versa-Lam LVL Allowable Holes" (read from the PDF). Round holes
only, anywhere in the shaded box of the figure: the middle third of the depth by the middle
third of the span, each hole drawn fully inside it. Max diameter by beam depth: 5 1/2"-<7 1/4"
3/4"; 7 1/4"-<9 1/4" 1"; **9 1/4"-<18" 2"**; 18"-<24" 3"; 24" 4". Spacing 2 x the larger hole,
no stacked holes, at most 3 per 4 ft. **"Valid only for beams supporting uniform load"**; for
concentrated loads or larger holes, BC Calc or Boise EWP Engineering. Applies to all Versa-Lam
(the guide's profiles: 1.8E 2650 and 2.1E 3100). The engine carries it as
`VERSA_LAM_HEADER_HOLES` (`typehaus/library/joists.py`), read through `FloorOpening.published_hole`
by `mep.run_through_floor_member`.

**`FO-S-ERV-CHASE`'s header** `header-FO-S-ERV-CHASE-1`: 2-1.75x11.875 LVL, x = 34.8", y
400.0"..425.4" (span 25.4"), z 108.125"..120.0". It carries one truss end,
`joist-0-026-1` at y = 413.75", 1.05" off midspan: a concentrated load, so the table's own
condition is not met whatever the geometry says.

Zone: span third = 25.4/3 = **8.47"**, so a hole centre lies in y 408.47..416.93. Depth third =
11.875/3 = **3.958"**, so a 1.9" outside needs 3.958 + 0.95 = 4.908" below the top: axis
**z <= 120.0 - 4.908 = 115.09"** (and >= 108.125 + 4.908 = 113.03"). Diameter 1.9" <= 2" ok.

1. **The authored `PR-M-S-BATH1-TUB-DRAIN` arm** (39.25, 409.5) -> (30.3, 402.8) crosses x =
   34.8 at t = (39.25-34.8)/8.95 = 0.497, y = 409.5 - 0.497 x 6.7 = 406.17": 6.17" from the
   header's south end against 8.47" (the check prints 6.13", the footprint's edge). **FAIL** (end
   third), and at z ~116.7 its top edge is 120.0 - 117.65 = 2.35" under the top, not 3.958".
2. **Any arm that reaches the chase vent is out of reach of both limits at once.** MN 905.5 /
   `mep.trap_arm_length`: the tee may be no more than one diameter + 1/16" under the weir,
   117.0 - 1.5625 = **115.44"** (weir = 120.75 - 3.75); the arm falls toward it, so the axis at
   the header is >= 115.44. The chart wants <= 115.09. **0.35" short**, whatever the plan
   path. Tried: straight arm y = 410 (mid third, 10" off the south end), tee at 115.0:
   `trap_arm_length` FAIL "falls 2.00" before the vent", header FAIL "3.39" of clear wood
   against 3.96"" (z = 115.66 at x = 34.8).
3. So the chase header cannot be bored for a tub drain, and with the tub's drain 8 1/4" off the
   end (x = 43.9) the arm cannot avoid it either: the vent riser must stand in the chase void.
   The honest remedies are a vent riser east of x = 36.5" (a furred tub-end wall carrying the
   riser and the drop over the bay), or Boise EWP Engineering's BC Calc approval of a
   non-table hole. Attaching the chart today turns the UNKNOWN into the FAIL above, so it is
   not attached.

**The suite bath.** `joist-0-016-0` is the truss at y = 256.00" (254.25..257.75"). Bays: 241.75..254.25
and 257.75..270.25 (the pipe's 1.9" wants 0.95" each side: drain y <= 253.3" or >= 258.7").
W-S-SN3's face is y = 264.625", so the drain must be **<= 5.9" or >= 11.3" off the end**. The
Sterling 71370116 (1214192-4-A p.2: 8 1/4" off the end studs, 14 5/8" off the back studs) puts it
at 264.625 - 8.125 = 256.5": inside the truss, a riser through it
(`mep.run_through_floor_member` FAIL "stands through ... joist-0-016-0" at 198.12", 256.50").
Alcove drains read: Sterling 71370116 8 1/4"; Kohler K-837 Bellwether (spec p.3) 8 1/2" from the
tub end, 14 1/2" off the back; American Standard Princeton 2390/2393 (790043-400 Rev. Q 2/18
p.1) 8" (203 mm), cutout centred 14 1/4"; Kohler K-1121-L Underscore (spec 5-29-2021)
**12 5/8"**, 15" off the back: 264.625 - 12.625 = 252.0", clear by 1.3". The standard is
8 to 8 1/2"; the Underscore is the one that clears this truss.

**Resolved 2026-11-08 (owner): a deeper plumbing end on both tubs, not a different tub.** No
one-piece 60x30 unit read (Aquatic 260330/6030SM/TS6030, Florestone TS6030/6032, Maax TS-3060,
Sterling 71370116) puts its drain outside 8 to 8 1/2" off the end; only Kohler's bare tubs do
(Underscore 12 5/8", Archer 11 1/4"). The Forum Curve 60x32 (71840120, 8 1/2", 33 1/4" deep)
fits neither room: its front stands 1/2" into BATH1's vanity top and 0.35" into the suite lav.
So both keep the Sterling Ensemble Medley 60x30 at its real 8 1/4" (`FX-TUBSHOWER-60-DIVERTED`'s
placeholder 3 1/2" is gone), and each plumbing end is 4 1/2" deeper:

- **BATH1.** `W-S-CH-W` moved 4 1/2" east (N-S-CH1/CH2 at x=37 1/2"); its cavity is x
  35 3/4"..39 1/4", clear of the header's east face at 36.5". The tub moved east with it (drain
  48.5", 409.5"), the shelf narrowed to 15 1/2". The arm runs 10 1/2" west in the 400"..412.9"
  bay to a tee at x=38" (0.25" under the weir), the vent rises in the chase wall, and the drop
  goes through `FO-S-BATH1-TUB-DRAIN` into RM-M-MECH's ceiling. Nothing bores the header, so
  `VERSA_LAM_HEADER_HOLES` is attached (`framing_charts.OPENING_DATA`) and reads N/A.
  Flipping the tub east was studied first and refused: the drain can drop only over RM-M-MECH
  (x < 6'), the vent would rise at the east end, and in the band the weir is 1.53" short of any
  tie (`haus route`).
- **SUITEBATH.** `W-S-SBF`, a 4 1/2" 2x4 wall on W-S-SN3's face, carries valve, risers and vent;
  the tub moved 4 1/2" south (drain y=251.875", 1.4" clear of the y=256" truss) and the shelf
  return went to 6 3/4". The arm runs west in the 241.75..254.25 bay and north through that
  truss's pocket D13 under W-S-SBF, where the vent takes off. That truss's seven pockets D9..D15
  were all spoken for, so `PR-B-CW-SUITE` moved from D13 to D14 and `CD-M-DATA-KITCH` left the
  truss for the 257.75..270.25 bay at y=22'-2".
  **Superseded again 2026-12-26:** the tub is on W-S-DC2, drain (133.5, 245.125) mid-bay, clear of every
  truss, and `PR-M-S-SUITE-TUB-DRAIN` crosses y=256" in an open web.
  **Superseded 2026-11-28 (owner, option R, `suite_tub_placement_options.md`):** W-S-SBF is
  gone. The tub turned onto W-S-SN3 as the right-drain 71370126, plumbing end on W-S-C2C: the
  w-and-o is (204.365", 250.0"), 3.06" / 4.25" clear in the 241.75..254.25 bay, with no
  furring. The arm still crosses the y=256" truss in D13 (x=185.5") and the vent rises in SN3.

---

## 13. A falling run through an open-web truss: the height each station leaves (2026-11-11)

A level run's crossing is graded exactly at graph build (§10, `members.cuts`). A falling run's
height is not known there, so until now its only limit was chord to chord, and `--tree
PR-M-S-SUITE-DRAIN` laid a 2" drain down pocket D13 and a 1 1/4" one through the top of R1.
`resolve/open_web.station_bands` solves the check's own outline test for z at one station;
`routing/gravity_webs` hands the search the complement. Reproduced by
`test_open_web_shape.py` and `test_gravity_search.py`.

**Constants** (`open_web_truss_geometry.md` §0-1, J12, the 18' truss): truss bottom z = 108.125,
x = u + 1.75, window 1.5 .. 10.375 above the bottom. Nodes: 142 top, 154 bottom, 166 top, 178
bottom, 190 top, end vertex 203.5 bottom. A 12" diagonal rises 8.875 / 12 = 0.7396, so its
secant is sqrt(1 + 0.7396^2) = 14.925 / 12 = 1.24375. A round of radius r clears a diagonal
when its centre stands off the diagonal's centreline, measured vertically, by
**0.75 x 1.24375 + r x 1.24375**: the half web and the radius, each square to the web. For 2"
PVC (2.375 OD, r = 1.1875): 1.9375 x 1.24375 = **2.4098**.

Chords, 2" PVC: bottom 1.5 + r = 2.6875, **110.8125**; top 10.375 - r = 9.1875, **117.3125**.

| Case | Working (above the bottom) | Band (absolute) |
|---|---|---|
| D11 (hung on the top chord, apex 154 bottom), u = 154 | both diagonals at 1.5; 1.5 + 2.4098 = 3.9098 | 112.035 .. 117.3125 |
| D11, u = 153.06 (x = 154.81) | 1.5 + 0.94 x 0.7396 = 2.195; + 2.4098 = 4.605 | 112.73 .. 117.3125 |
| Stacked, u = 172 | the 166-178 diagonal at mid-height 5.9375; under it 5.9375 - 2.4098 = 3.5277 (D12), over it 5.9375 + 2.4098 = 8.3473 (D13) | 110.8125 .. 111.653 and 116.472 .. 117.3125 |
| u = 177.94 (x = 179.69) | D12 ends at 178 - 1.261 = 176.74, D14 starts at 178 + 1.261 = 179.26, so only D13: 1.5 + 0.06 x 0.7396 + 2.4098 = 3.954 | 112.08 .. 117.3125; **none once D13 is taken** |
| 1 1/4" PVC (1.66 OD, r = 0.83) in R1 | R1 is 1.9375 .. 9.9375: 1.9375 + r = 2.7675, 9.9375 - r = 9.1075 | 110.8925 .. 117.2325 |

**The two proposals this refuses.**

1. **TUBSH, x = 179.69.** It crosses joists y = 224 and 240 at u = 177.94, the row above: D13
   alone, and `PR-B-CW-SUITE` holds D13 on both. The station is an all-z block, named.
2. **LAV at joist y = 256.** The leg x = 110.19 falls 117.5625 -> 116.75 between y = 263.25 and
   227.0625; at y = 256, t = 7.25 / 36.1875 = 0.2003, z = 117.5625 - 0.2003 x 0.8125 = **117.40**.
   Against R1's 117.2325 that is **0.17" over**: `mep.run_member_crossing`'s "ON A WEB".

**Why D14 does not rescue TUBSH.** D14 hangs on the bottom chord from apex 190 between 178 and
the end vertex 203.5. Its right diagonal is the 13.5" end diagonal, rise 8.875 / 13.5 = 0.6574,
secant 1.19675, offset 1.9375 x 1.19675 = 2.3187. Under the left diagonal the crown limit is
10.375 + 0.7396 d - 2.4098, under the right 10.375 - 0.6574 d - 2.3187, d = u - 190. They meet
at d = 0.0911 / 1.397 = 0.0652: the pocket's best height is 8.0134, **116.135 at x = 191.82**.
A lane there owes the tie (115.5 at x = 150, y = 216) its fall from joist y = 240:
(41.82 + 24) / 12 x 0.25 = 1.371, so z >= **116.871: 0.74" short** at the very best station.
At x = 192 exactly, d = 0.25, the limit is 10.2107 - 2.3187 = 7.892, 116.017, against 116.875:
0.86" short.

**Worked in the search.** A centreline at a station is `start - shift`, so each free band
`[low, high]` leaves the starts `[low + shift, high + shift]`; `gravity_webs` gives the search
everything else in the chord window, each free band inset 1/16" for the snap. Worked on §8's
row: ceiling 116.50, tie 114.00 at 72", 1/4"/ft, a truss at 36" (0.75" of fall), one pocket
115.50 .. 116.50. Inset, 115.5625 .. 116.4375, so the start is at least 115.5625 + 0.75 =
**116.3125**, where the tie alone wanted 115.50. The pocket taken, no start passes and the
crossing's tag names the holder.

**A lane on the line.** `leg_crossings` is strict, so a lattice node standing exactly on a truss
line (catlin has them at y = 208, 310, 324) makes neither edge a crossing; a straight lane
through it would pass unread. `gravity_webs` reads the line from both edges.

## 14. Two siblings of one group: the second sees the first's holes (2026-11-12)

A tree size group builds its space once, so a branch laid in it is not in `floor.holes` when the
next sibling is searched. `holes.ijoist_bores_ok` reads `floor.holes`; the sibling's holes ride
in per search instead (`gravity_webs.spacing_obstacles` for a falling run, `holes.drop_close_edges`
on a supply group's lattice), read off the same `leg_crossings` stations and judged by the same
function. Nothing is written to the shared space: its cuts memo and heel memo stay valid.

Fn 1 (§11): clear >= 2 x the larger hole, hole = OD + 1/4". Centre to centre that is
2 x larger + (hole_a + hole_b) / 2.

| sibling already laid | new run | larger hole | clear needed | centres at least |
|---|---|---|---|---|
| 1/2" PEX, 0.875 | 1/2" PEX, 0.875 | 0.875 | 1.75 | 1.75 + 0.875 = **2.625** |
| 1 1/2" PVC, 2.15 | 2" PVC, 2.625 | 2.625 | 5.25 | 5.25 + 2.3875 = **7.6375** |

Worked on the first row, FS-M-WEST (support face 213.25, §11): the laid sibling bores the joist
at x = 206.5 (`PR-B-CW-SAUNA`). A second 1/2" line at x = 204.0 is 2.5" over: clear
2.5 - 0.4375 - 0.4375 = **1.625" < 1.75**, refused. At x = 203.8, 2.7": clear **1.825" >= 1.75**,
passes. Both stand 213.25 - x - 0.4375 = 8.8" and 9.0" off the support, clear of the 6" field
zone, so only the spacing differs. The 2" row: a 2" drain 7.0" from the 1 1/2" sibling leaves
7.0 - 1.3125 - 1.075 = **4.61" < 5.25**; at 8.0" it leaves **5.61"**, and passes.

The refusal is a block at the crossing's station over the joist's own z range (a falling run's
height there is unknown, and a hole is a hole at any height); other joists and stations stay
open. A P8 re-lay searches through `band_obstacles(laid=branches.laid_lines())`, so it keeps
clear of every sibling still laid, the lifted ones aside.

## 15. A strongback across the joists: the router grades it as the check does (2026-11-13)

`mep.run_through_floor_member` bores any non-joist solid floor member a leg crosses with
`joist_bore(profile, OD)`: **D/3 of the member's own depth**, whatever the member's role. The
router graded only joist lines, so a 2" drain crossed FS-M-NE's `strongback-1-2` (2x6 on edge,
x = 334.75", y 300..408", z -10.38..-4.88") at no cost and the check FAILed it.
`routing/floor_bars.py` now reads the same members (`mep_crossings.is_solid_floor_member`, one
predicate for both) and the same function. Reproduced by `test_routing_members.py`.

D = 5.50" (2x6, the section's depth, not its 1.50" plan width): D/3 = **1.833"**.

| run | OD | vs 1.833" | level crossing |
|---|---|---|---|
| 1 1/4" PVC | 1.660" | 0.173" under | legal: one `bore_joist_in` (36") |
| 1 1/2" PVC | 1.900" | 0.067" over | refused |
| 2" PVC | 2.375" | 0.542" over | refused (the check's "2.38\"") |

* **Only a crossing at the member's height is a bore.** The envelope must reach into
  [z0, z1]: a centreline at z does when z + r > z0 and z - r < z1. 2" PVC (r 1.1875") clears the
  top above z = -4.88 + 1.1875 = **-3.69"**, and FS-M-NE's chord window tops out at -1.50", whose
  centreline limit is -1.50 - 1.1875 = **-2.69"**: a lane over the strongback has 1.0" of play.
  Under it needs z <= -10.38 - 1.1875 = -11.56", below the window's -10.375" floor: no lane.
* **A falling run's z is unknown**, so a bar its bore would FAIL is a banded prism over
  z0 - r - c .. z1 + r + c (`gravity_band.prepare_falling`), and the run passes over it in the
  band or not at all. A legal bar in the band is priced as a joist bore.
* **A riser through it, or a leg ending in its face, is the member's removal** (the check's
  `riser` / `along`): refused whatever the bore would be. A bar laid flat (z span under its plan
  width) takes a riser as a drilled hole, refused only when that hole is over D/3.
* Engineered members (LVL trimmers: `joist_bore` UNKNOWN) and headers (`header_bore`, charts)
  stay with the check; the router prices and refuses what the check can call PASS or FAIL.

## 16. `PR-B-HW-SUITE` crosses joist 013 inside the web (2026-11-13)

The jacketed 3/4" PEX rode 97.4375" at x = 197" over joist 013 (y = 208"): TJI 230 bottom
97.5625", flanges 1.25" (bottom 97.5625..98.8125", top 108.1875..109.4375"), web window
98.8125..108.1875" (9.375"). Jacket OD = 0.875 + 2 x 0.5 = 1.875", r = 0.9375": top at 98.375", so
98.375 - 97.5625 = **0.81"** in the bottom flange, and its underside (96.5") below the board's
face (96.9375").

Now 105.4" (0.95" over `PR-B-HW-KITCH`'s 103.2" lane, which a 103.2" crossing would have hit at
(158", 201.8")). Jacket 104.4625..106.3375": 104.4625 - 98.8125 = **5.65"** over the bottom
flange's top, 108.1875 - 106.3375 = **1.85"** under the top flange's underside.

Hole: the check bores the BARE pipe (the sleeve stops at the framing, as in a stud): 0.875 + 0.25 =
**1.125"**, field row (6"). x = 197: 213.25 - 197 - 0.5625 = **15.69" >= 6**; nearest hole on 013 is
`PR-B-CW-SUITE`'s at x = 183 (1.125"): 197 - 183 - 1.125 = **12.875" >= 2 x 1.125 = 2.25**. A sleeve
bored through (2.125" hole, 3" row 18") would stand 213.25 - 197 - 1.0625 = 15.19" < 18: the
sleeve is cut each side of the web, not drilled through.

## 17. Where the hole really is in the stud (2026-12-27)

Until now the 5/8" rule was read as if every hole were centred: (depth - diameter) / 2. A run off the
stud's centre passed with wood it does not have. The edge is now measured where the run crosses.
`resolve/mep_stud_crossing.py`; reproduced by `packages/engine/tests/test_mep_stud_crossing.py`.

Call the stud's 1 1/2" thickness (along the wall) `t`, its depth `d`, and the hole's axis `v` off the
stud's centre across `d`. Pipe 0.875" OD (3/4" PEX) unless stated, r = 0.4375".

| case | working | verdict |
|---|---|---|
| 2x4, v = 0 | 1.75 - 0.4375 = **1.3125"** each side | legal, no plate |
| 2x4, v = 0.6" | 1.75 - 0.6 - 0.4375 = **0.7125"** | legal (5/8"), under 1 1/4": steel plate |
| 2x4, v = 0.75" | 1.75 - 0.75 - 0.4375 = **0.5625"** | FAIL |
| 2x6 bearing, v = 1.75" | 2.75 - 1.75 - 0.4375 = **0.5625"** (centred it read 2.3125") | FAIL |
| 2x4, v = 2.0", one row | 1.75 - 2.0 - 0.4375 = **-0.6875"**: it breaks out of the edge | FAIL: the pipe stands 0.6875" out of the framing |

**The other row of a staggered wall.** There the same cut stays inside the 5 1/2" cavity, so it is a
notch, and R602.6 gives a notch its own depth: 40% of a nonbearing stud (0.40 x 3.5 = 1.40"), 25% of a
bearing one (0.875"). Depth = 1.75 - (v - r).
The cavity's faces are those of the wall's own studs. A 2x6 jack at one door of a 2x4 wall does not count:
a 0.875" pipe at v = 1.75" there still reaches 1.75 + 0.4375 = 2.1875", past the 1.75" face. FAIL.

| run, v from the other row's centre | depth | nonbearing |
|---|---|---|
| 3/4" PEX, v = 2.0" | 1.75 - 1.5625 = **0.1875"** | legal |
| 1 1/2" PVC (1.9" OD, r 0.95"), v = 2.0": centred on its own row | 1.75 - 1.05 = **0.70"** | legal |
| the same, v = 1.0": midway between the rows | 1.75 - 0.05 = **1.70"** | FAIL, in both rows |

The depth is measured from the edge the run breaks out of to the cut's far side. At an angle that far side is
at the stud's other face. 3/4" PEX at 40°, v = 2.0" at mid-stud, 1.371" and 2.629" at the two faces, half-width
0.4375 / cos 40° = 0.571": 1.75 - (1.371 - 0.571) = **0.950"**, legal nonbearing, FAIL bearing (0.875").
Measured back from the far edge it was 1.75 - (2.629 + 0.571) + 0.875 = -0.58", no cut at all.

So a 1 1/2" drain or vent runs along a staggered wall on ONE row's centre, never on the wall's axis.

**At an angle.** A run 30° off the wall's line crosses `t` while moving 1.5 x tan 30° = 0.866" across
the depth, so the axis is 0.433" further out at one face, and the hole's half-width on that face is
r / cos 30° = 0.505". Centred in a 2x4: 1.75 - 0.433 - 0.505 = **0.812"**, legal; 0.25" off centre,
**0.562"**, FAIL. Read at the stud's centre the second would show 1.062".

**Across the wall, or up inside the stud.** A run square to the wall whose line falls on a stud goes
through its 1 1/2" face: a 0.875" hole leaves (1.5 - 0.875) / 2 = 0.3125" each side, for the stud's whole
depth. Any pipe over 1/4" OD fails 5/8" there. A riser standing in a stud is a slot up its length. Both are
FAIL whatever the diameter. The one vertical that is only a hole is a hop no taller than the pipe plus
`t`.

**A touch is not a cut.** An envelope that reaches 1/8" or less into a stud is drawing tolerance, as in
`wall_cavity`. **Insulation** counts where the run says it goes through the framing, as before. **A
staggered stud** is measured from its own centre: y = 215" against rows at 215" and 217" (2x4, depth 3 1/2")
is centred in one and cuts a 0.19" notch in the other.

**The steel plate.** Concealed pipe under 1 1/4" from the stud's edge takes a 16 ga shield plate (IRC
P2603.2.1). Minnesota's plumbing code asks 18 ga within 1" (4714.0312, 312.9). It is a site item, so the
finding says it and still passes.
