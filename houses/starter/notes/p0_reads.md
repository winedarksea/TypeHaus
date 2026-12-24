# Two-storey conversion, P0 reads (code and maker)

**House:** starter. **Read:** 2026-12-19. **Method:** each item gives the answer, the basis and
what it means for the model. "Not read" means no source text was seen this session; no number is
filled in from memory unless it is tagged *(recalled)*.

**Source limits.** `codes.iccsafe.org` refuses automated fetches. Direct UpCodes viewer URLs
returned 404 to the fetch tool, so IRC 2018 / IECC 2012 base text was **not** read on UpCodes
today. Minnesota rules were read on revisor.mn.gov (the amendments govern). Where base-code text
is cited it comes from a named secondary source or from the repo's own UpCodes transcriptions
(`docs/local-code-notes/`, `checks/structural/footing_tables.py`, read 2026-11-05).
Three PDFs (ESR-3373, ZIP-R spec, EZSheath ESR) were unreadable or absent; noted per item.

Owner has said no stops: where a read leaves a choice open the cheapest code-compliant pick is
made and tagged **Pick**. No retailer price was visible for any panel, board or hood, so "cheapest"
means the least material and the fewest listed parts unless a price is quoted.

## 1. Sub-slab R-10 basis

**Code basis (separate from the owner's choice): not required under this slab.**

- MN 1322.0402 amends the table, not the slab text. Table R402.1.1, zone 6: *Slab R-value and
  depth* **R-10, 3.5 ft**; basement wall **R-15**; wood wall **20 or 13+5**; ceiling **49**;
  window U **0.32**; floor **30**. Footnote d: "Insulation R-values for **heated slabs** shall be
  installed to the depth indicated or to the top of the footing, whichever is less."
  https://www.revisor.mn.gov/rules/1322.0402/ (read 2026-12-19)
- The slab row belongs to **R402.2.9 slab-on-grade floors "with a floor surface less than 12
  inches below grade"**. That trigger text is *(recalled)* from IECC 2012 and is quoted in the
  IRC-style handout https://www.northoaksmn.gov/sites/g/files/vyhlif5416/f/uploads/underslab_insulation_requirements.pdf
  (secondary; MN's own R402.2.9 not seen on UpCodes).
- The basement slab top is -105.375" against grade -24" (`site.py`, `basement.py`): 81" below
  grade, so it is not a slab-on-grade floor. The basement is governed by the basement-wall row
  (R-15 ci; the TSX-8500 at R-16.7 already meets it).
- DLI fact sheet (https://www.dli.mn.gov/sites/default/files/pdf/fs-barndominiums.pdf, read
  2026-12-19): "Slab-on-grade insulation must meet the MNREC requirements ... The slab-on-grade
  required insulation depth can be a total of the combined vertical and horizontal insulation
  dimensions. (See illustration) [MNREC R402.2.9 and Table R402.1.1]". It is a slab-on-grade
  example (post-frame); it says nothing of a basement slab.

**Owner's choice:** R-10 under the basement slab regardless. Record it as a choice, not a code
requirement; a model check on it would be advisory.

**Board for R-10** (ASTM C578 minimums at 75 °F; EPS table from the EPS-IA EPD at
https://www.sips.org:443/documents/101.1_EPD_EPS-Insulation.pdf, via search summary 2026-12-19):

| Board | R per in (75 °F min) | psi (10%) | Thickness for R-10 |
|---|---|---|---|
| EPS Type I | 3.6 | 10 | 2.8" (2" = R-7.2) |
| EPS Type II | 4.0 | 15 | 2.5" |
| EPS Type IX | 4.2 | 25 | 2.4" (2.5" stock = R-10.5) |
| EPS Type XV | 4.3 | 60 | 2.35" |
| XPS Type IV (Foamular 250, 2") | 5.0 (maker marks 2" = R-10) | 25 | **2.0"** |

Polyiso is not for below slab (wet). Residential 4" slab loads are well under 1 psi dead + live,
so 15 psi is ample. Home Depot lists Foamular 250 2" R-10 XPS
(https://homedepot.com/p/Owens-Corning-FOAMULAR-NGX-F-250-2-in-x-4-ft-x-8-ft-SSE-R-10-XPS-Rigid-Foam-Board-Insulation-52DDNGX/315197962)
and a Henry 2" EPS at R-7.7 (below R-10); **no price was visible** on any.

**Pick:** **2" XPS Type IV, R-10 (25 psi)**. Why: it is the thinnest board that reaches R-10, so
the datum change in section 2 is the smallest, it is a stocked retail item, and EPS at 2.5"
needs a 0.5" thicker bed with no confirmed price advantage. Fallback if EPS is cheaper on the
day: Type II 2.5".

**Model:** add a 2" XPS layer (R-10) to `SLAB_4_POLY10_STONE4` between slab and stone (the
gas-permeable stone stays 4" under it); the engine's slab-on-grade edge term is unchanged.

## 2. Slab datum

From `houses/starter/plan/storeys/basement.py` (read 2026-12-19):

- Wall `top_elevation` -13.375", `bottom_elevation` **-109.375"**; footing 20" wide, 8" deep, its
  top at the wall bottom (-109.375"), bottom -117.375"; footing centred on the 8" wall so the
  inside lip is 6".
- Slab 4", outline from x = 8" (the wall's inside face); slab bottom -109.375" sits on the
  lip top; top **-105.375"** (storey datum). Stone 4" under the slab: -109.375" to -113.375".

| | A. Board stops at the footing's inner face | B. Footing top drops 2" |
|---|---|---|
| Slab top / bottom | -105.375" / -109.375" | same |
| Board | -109.375" to -111.375", butts the footing's inner face | same, runs over the lip to the wall |
| Stone | -111.375" to -115.375" (interior dug 2" deeper, +145 cf = 5.4 yd³ stone) | same |
| Wall / footing | **unchanged** (-109.375" / -117.375") | wall bottom -111.375" (+13.8 cf = 0.5 yd³ per 124 ft), footing -119.375" |
| Edge | 6" strip of slab edge bearing on the lip: uninsulated, beside an R-16.7 wall | continuous R-10 to the wall |
| Plan edits | slab assembly only | 4 walls, 6 footings, 4 beddings, SM-RADON pit, FT-B-STR-S/N |
| Code | complete (slab not required) | n/a |

**Pick: A.** No concrete or footing change, nothing keyed to -109.375" moves, the slab top and
the stair, well and drains stay; the 6" strip is a thermal-bridge detail, not a code gap (no
slab insulation is required here). B costs concrete, deeper excavation and ~10 plan edits for a
6" strip.

## 3. Attic

**Vent ratio.** IRC 2018 R806.2: 1/150; exception 1/300 where both (local paraphrase,
`docs/local-code-notes/mn-irc-2018-cape-paraphrase.md`, from UpCodes): (1) CZ 6-8, a Class I or II
vapour retarder on the warm side of the ceiling; (2) 40-50% of the area is upper vents within 3 ft
of the ridge, balance low. The 2012 IRC text (which says "one or more") is at
https://iccsafe.org/wp-content/uploads/bcac/IRC-R806.pdf (a 2012 code-change form, not the 2018
text). The St Paul handout (rev 2015) shows the same and "R-49 or R-38 with 7-1/2" energy heel":
https://www.stpaul.gov/sites/default/files/Media%20Root/Safety%20%26%20Inspections/Attic%20Insulation%20and%20Ventilation%202015..pdf
Both conditions are met by design: the ceiling primer (below) + ridge/soffit split.
**Net free area** = attic plan area / 300 = 936 sf / 300 = 3.12 sf (449 sq in); upper 40-50% =
180-225 sq in at the ridge, the balance 225-270 sq in at the soffits.

**Class II primer for the gypsum ceiling** (a perm is the number the owner's check needs):

| Product | Perm (method) | Thickness / coats | Source |
|---|---|---|---|
| BM Insl-x VB-5000 | 0.58 (ASTM D1653), "Class II"; thinning lowers it | DFT 1.2-1.3 mil | https://media.benjaminmoore.com/WebServices/prod/assets/production/datasheets/TDS_VB-5000/VB-5000_TDS_US.pdf |
| BM Super Spec 260 | 0.5 (ASTM E96), 2014 sheet | not stated | https://media.benjaminmoore.com/WebServices/prod/assets/production/datasheets/TDS_0260/20140423_260_TDS_US.pdf |
| SW Moisture Vapor Barrier Interior Latex Primer/Sealer | "<1 WVP perms (US)" | DFT, coats not on the PDS | https://images.sherwin-williams.com/content_images/SW-Moisture-Vapor-Barrier.pdf |
| Glidden / PPG | not read | | |

**Pick:** VB-5000, the only one with a published perm and DFT (one coat at the sheet's spread
rate gives its 1.2-1.3 mil). Class II is perm >0.1 to <=1.0 *(recalled, IRC R702.7 definition)*.
Spec it on the drawings (MN R702.7 requires Class II be specified).

**R806.3 baffles.** Base text *(recalled, confirmed in the 2012 form above)*: "insulation shall
not block the free flow of air. A minimum of a 1-inch space shall be provided between the
insulation and the roof sheathing at the location of the vent." Model: a baffle at each soffit
bay with the 1" space held; it sets the heel's top.

**R807.1 attic access.** Not read on UpCodes. *(recalled)* IRC 2018 R807.1: 22" x 30" opening
with 30" clear headroom above; IECC 2012 R402.2.4: access weatherstripped and insulated to the
surrounding R-value with a dam to hold the insulation. Pick: one gasketed, insulated 22x30
hatch over the hall; give it a cellulose dam of the full R-60 depth. Not verified; check before
P5.

**Energy heel.** MN Table R402.1.1 footnote j (read): "Roof/ceiling assemblies shall have a
minimum 6-inch energy heel." MN R402.2.1 itself (R-38 allowed over the plate) was **not** in the
page read; the St Paul handout is the only support for "R-38 with a raised heel".

**Cellulose coverage** (GreenFiber Sanctuary 25 lb attic card, letters of the chart read from
https://images.thdstatic.com/catalog/pdfImages/15/150be4cb-9eda-417b-b23a-e1c2f0dc573e.pdf,
2026-12-19; the text extract lost row/column labels, so columns are inferred):

| R | min installed (in) | settled (in) | bags per 1,000 sf | lb/sf |
|---|---|---|---|---|
| 38 | 11.2 | 10.9 / 10.4 | 52.6 | 1.32 |
| 49 | 14.3 | 13.9 / 13.3 | 70.8 | 1.77 |
| 60 | **17.3** | 16.9 / 16.1 | **86.0** (83.5 adjusted for 2x6 @16 framing) | 2.16 |

Settled depth reads as ~90-98% of installed; GreenFiber's own card says R is on settled
thickness. R-60 over 936 sf: 86 bags/1000 sf x 0.936 = **81 bags** (25 lb). R per inch settled
= 60/16.1 = 3.7 (3.5 on installed). The ambiguity (16.1 vs 16.9) does not matter below: the
heel is sized on the **installed** 17.3".

**Heel height** (outside face of wall top plate to underside of roof sheathing; baffle 1" is the
space above the insulation):

| Target at the plate | Insulation | + 1" space | heel_height |
|---|---|---|---|
| R-38 (only if the unread R402.2.1 allowance holds) | 11.2" | 12.2" | 12.5" |
| R-49 (code, Table R402.1.1) | 14.3" | 15.3" | **15.5"** |
| R-60 full depth | 17.3" | 18.3" | 18.5" |

At 8:12, R-60 depth is reached 3" x 12/8 = 4.5 in inboard of the plate in the R-49 case.
*(Corrected 2026-12-24: the baffle bought holds 1 1/2", not 1", so 13.7" is over the plate: R-38
uncompressed, not R-49. It passes on R402.2.1's R-38 allowance; `starter_basis.md` §3.)*
**Pick: `heel_height` = 15.5"**: it gives R-49 at the eave on the table value itself, with no
reliance on the R-38 allowance whose MN text was not read, and R-60 over the field. If the owner
wants R-60 at the edge, 18.5".

## 4. Structure for 2 storeys

**Footing width.** `checks/structural/footing_tables.py` (IRC 2018 Table R403.1(1), read on
UpCodes 2026-11-05 by the repo): 50 psf ground snow, **2 stories + basement**, 1,500 psf soil
(`site.py`, `soil_class="ML"`): **25" x 7"** for the 32-ft basis width; footnote b for a 26-ft
house: 3 steps of 2 ft below 32 ft = -6" W, -3" T (T not under 6") = **19" x 6"**. The Cape was
already read as 2 stories over the footing (main + upper, `cape_basis.md` §3 "20" against 19""),
so the perimeter **20" x 8" strip stays**: no change. FT-B-STR-S (40" x 18") carries the girder
line and is graded by `girder_footing`; its load rises with the new upper-storey roof/walls and
the study moves it: re-run in P5. Ground snow 50 psf is the table's column; the roof snow is
0.7 x 50 = 35 psf (Minn. R. 1309.0301 fn, per `cape_basis.md` §3).

**R602.10 bracing and insulated sheathing** (HUB 3021 rev 02/12/2025 ZIP-R manual,
https://huberwood.com/uploads/documents/technical/ZIP-System-R-sheathing-Installation-Manual.pdf,
read 2026-12-19):

| Panel | Bracing method | Basis |
|---|---|---|
| ZIP-R (3/6/9/12) | **WSP intermittent** only | Table 1 (prescriptive WSP); "Only the intermittent bracing method can be used"; panel edges blocked |
| LP NovaCore | **WSP intermittent** (IRC/IBC) | sales sheet fn 2, APA PR-N139; "not approved ... where wind design is required by R301.2.1.1" |
| OC EZSheath | none stated | maker sheet: "A licensed design professional should verify all loading and bracing requirements" |

ZIP-R is not CS-WSP (continuous) and the manual says it does not replace structural panels where
wall sheathing resists combined uplift and shear. **EZSheath is out** as a template baseline:
no ESR found and bracing is engineered. ESR-3373 itself (ZIP-R bracing and values) was **not
read**: the PDF would not decode. The manual's Table 1 is the maker's transcription.
Nailing schedule, 2x4 @24" min framing, 0.131" shank: R-3, R-6 at 4"/12" with 1.5" stud
penetration; R-9, R-12 at 3"/12". Gypsum 1/2" is the thermal barrier.

**R602.7 headers.** Tables R602.7(1) (girder/header, bearing) and R602.7(2) (nonbearing) and
the flat 2x of R602.7.4; the engine derives them (`resolve/header_loads.py`, decision #116). No
hand read.

## 5. Ventilation (MN 1322 R403.5.2)

Source: https://www.revisor.mn.gov/rules/1322.0403/ (read 2026-12-19).
- Total (cfm) = 0.02 x conditioned sf + 15 x (bedrooms + 1). Continuous = total / 2, minimum
  40 cfm (R403.5.3).
- **CFA** (basement in, stair wells deducted per storey, as `cape_basis.md` §10): 936 + 902.1 +
  900.8 = **2,739 sf** (gross 3 x 936 = 2,808). The two-storey box has the same wells.
- Bedrooms: 3 upstairs + flex = **4**.
- **Total = 0.02 x 2,739 + 15 x 5 = 54.8 + 75 = 129.8, so 130 cfm** (131 at 2,808 sf).
  **Continuous = 65 cfm.**

**B130E65RT reconciliation.** The maker data, as recorded in `cape_basis.md` §11 /
`sources_makers.md` (not re-read today): 131 cfm at 0.2" w.g., 119 cfm at 0.4". The model sets
`ventilation_cfm=115.0` (`mep_types.py:45`), the old 4-person-less value. The new need (130) is
above the 0.4" delivered flow (119) and equals the 0.2" flow only at 130 = ~0.217". **The 115 is
obsolete.** Decision: the repo's duct budget is 0.4" (`erv-static-budget-is-0p4`), where the unit
delivers 119 < 130. **Pick:** move to the next ERV size whose 0.4" flow is >= 130 (maker row not
read, so P0 cannot name it); set `ventilation_cfm` to its 0.4" figure and run continuous at the
set 65+ . Cheapest alternative, a trunk redesign to <= 0.21", costs more duct. Do not set 130 on
the B130 at 0.4".

## 6. Makeup air (Minn. R. 1346.0501)

https://www.revisor.mn.gov/rules/1346.0501/ (read 2026-12-19). New dwellings use **Table 501.4.1**
(501.4.1), not 501.4.3; 501.4.3 items 4-5 ("exhaust system > 300 cfm installed in a dwelling
constructed ...") are the *installed-in-existing-dwelling* triggers, so the 300 cfm figure is not
this house's threshold.

- Column **A** (power-vent, direct-vent or no combustion appliances): 0.15 cfm/sf. After the HPWH,
  the only combustion appliance is the sealed-combustion 96% furnace (direct vent): A.
- 1: infiltration = 0.15 x CFA (unfinished basement included) = 0.15 x 2,739 = **411 cfm**.
- 2a: dryer **135**. 2b: **80% of the largest exhaust**. 2c: n/a in column A. Largest exhaust is
  the hood (B130 ERV is balanced; baths 80-110 cfm fan).
- Makeup = 135 + 0.8 H - 411; no makeup if <= 0.
- **Threshold H = (411 - 135) / 0.8 = 345 cfm.** Any hood rated **<= 345 cfm** needs none. At
  2,808 sf the number is 360 cfm. If a hood exceeds it, passive openings (Table 501.4.2 col A: 3"
  to 36 cfm ... 11" to 679 cfm); above 8" a motorized damper interlocked with the exhaust.
- Pick: a hood <= 300 cfm (see section 10), which clears with 68 cfm to spare at H = 260.
- Model: `ventilation` check in `mep` reads the Table for the vented dryer + hood; HPWH is not
  vented (no atmospheric appliance), as the Cape's PV heater no longer exists.
- 2026-12: the dryer is now a ventless heat pump, so 2a is 0 and H = 411 / 0.8 = 514 cfm
  (starter_basis §8 re-works it at the current 2,758 sf).

## 7. Condensate (Minn. R. 4714.0814)

https://www.revisor.mn.gov/rules/4714.0814/ (read 2026-12-19): subp. 1 (UPC 814.1) "Where
discharged into the drainage system, equipment shall drain by means of an indirect waste pipe."
Subp. 4 (UPC 814.5): air-conditioning condensate "shall connect indirectly to the interior
drainage system" through an air gap or break to a trapped, vented receptor, the tailpiece of a
fixture, or an approved exterior place; not over a public way. The rule does not mention pumps,
HPWHs or standpipes. **Pick:** HPWH condensate pump to the **laundry standpipe** (trapped, vented
receptor) with an air break at the top of the standpipe; the HPWH's 3/4" condensate connection
is on the Rheem spec sheet. UPC text for the standpipe height and air gap itself: not read.

**Radon.** Minn. R. 1303.2402 subp. 3 E (read, https://www.revisor.mn.gov/rules/1303.2402/): "A
sump connected to interior drain tile may serve as the termination point for the vent pipe, if the
sump cover is sealed or gasketed and designed to accommodate the vent pipe." It does not
mention condensate pumps or forbid them; it does require the cover sealed. **Pick:** never route
the pump into the SM-RADON pit (adds a penetration through the sealed cover and puts water into
the soil-gas collection); this is a design rule, not a code prohibition.

## 8. Walls

- Table R402.1.1 zone 6 wood-frame wall **R-20 or 13+5** (read, above). Footnote f: "First value
  is cavity insulation, second is continuous insulation or insulated siding"; with structural
  sheathing covering <= 40% of the exterior the ci may drop by R-3. A plain 2x6 + R-20 batt
  meets it. **ISS (insulated structural sheathing) is the owner's choice, not a code
  requirement.**
- **Vapour retarder.** Minn. R. 1309.0702, https://www.revisor.mn.gov/rules/1309.0702/ (read):
  "Section R702.7 is amended to read as follows: **A Class I or II vapor retarder is required on
  the interior side of frame walls in Climate Zones 6 and 7.** Class II vapor retarders are
  permitted only when specified on the construction documents." The page has no Class III
  route and no ratio table: **no ci-based Class III option exists in MN**, so thicker foam buys
  nothing for this rule. ISS walls still need the smart Class II membrane (section 10) on the
  interior; kraft stays on the variant walls.
- `code.MN_1309_0702_vapor_retarder` and the Glaser read must PASS per candidate, not yet run.

## 9. Design temperatures

MN 1322.0403 Table R403.5.17, Minneapolis/St. Paul (read 2026-12-19): winter dry bulb **-15 °F**,
summer dry bulb **88 °F**, summer wet bulb **72 °F**. `site.py`: heating -15 (matches), cooling
**90** (differs by 2 °F). **Pick:** set `design_temp_cooling=degF(88)`; 2 °F above the table
oversizes cooling slightly and reads as a different source.

## 10. Maker reads

### Insulated structural sheathing

Layer stacks exterior -> interior, 4x8, nominal. (HUB 3021 and the LP / OC sheets, read
2026-12-19.)

| Panel | Exterior | Mid | Interior | Total | R | Structural |
|---|---|---|---|---|---|---|
| ZIP-R3 | 7/16" ZIP OSB (WRB face out) | 1/2" foam | | 15/16" | 3 | WSP, ESR-3373 |
| ZIP-R6 | 7/16" OSB | 1" foam | | 1-7/16" | 6 | same |
| ZIP-R9 | 7/16" OSB | 1-1/2" foam | | 1-15/16" | 9 | same |
| ZIP-R12 | 7/16" OSB | 2" foam | | 2-7/16" | 12 | same |
| LP NovaCore | nominal 7/16" OSB | 1" Foamular NGX XPS (25 psi) | | ~1-7/16" (APA) | 5.1 | WSP, APA PR-N139 |
| OC EZSheath | polycarbonate face | XPS NGX | polycarbonate face | 1/2", 1", 2" | 3, 5, 10 | **not evaluated here: engineered** |

- ZIP-R foam is polyiso (EnergyShield CGF, ESR-1375, <1 perm per the ESR-3373 excerpt seen in
  search); WRB, air and exterior insulation in one when taped with 3-3/4" ZIP tape (ESR-2227
  tape; ESR-1474 for the wall sheathing); cover with cladding within 180 days; 1/2" gypsum is the
  thermal barrier. Foam is **inboard** of the OSB (OSB faces out). Foam overhangs one 4' and
  one 8' edge to self-space; panel is Exposure 1.
- NovaCore: "Sheathing is installed with the foam facing towards the studs (i.e., the OSB facing
  the outside)"; 2x4 24" o.c. min 0.131" x 3" nail 4"/12". The warranty lists R-3, R-5, R-7.5
  (search snippet; the sheet itself shows 1" = R-5.1). WRB/air listing: not read.
  https://assets.lpcorp.com/pdfs/lp-novacore-sales-sheet.pdf
- EZSheath: air/water barrier per ASTM E2357/E331 only with EasySealR/FlashSealR; foam
  perm **<0.1** (E96); reversible; 165 °F max; cover taped panels within 60-180 days.
  https://dcpd6wotaa0mb.cloudfront.net/mdms/dms/Residential%20Insulation/10027677/10027677-EZSHEATH-Structural-Insulated-Sheathing.pdf
- **Published perm of faces.** ZIP-R foam <1 perm (above). EZSheath <0.1 (foam core). The OSB
  face of ZIP and NovaCore: **not read** (neither sheet states it). Since the foam is inboard of
  the OSB, the wall dries outward through the OSB face and is held by the foam inboard: this is
  the reason the interior retarder is the smart (variable-perm) membrane.
- **Vinyl siding through the foam.** Neither panel maker publishes a nail schedule for siding.
  ZIP-R manual, lap siding step 2: "Install lapped siding in accordance with siding
  manufacturer's written instructions. Fastening to be determined by the cladding
  manufacturer." The Vinyl Siding Institute's cladding-over-ci guide
  (https://polymericexteriors.org/wp-content/uploads/2026/01/PoylmericCladdingOverContinuousInsulation_January2026.pdf):
  nail 0.120" shank, 0.313" head, corrosion-resistant; "total penetration into sheathing,
  furring, framing, or other nailable substrate" **>= 1-1/4"**; VS/IVS nails <= 16" o.c.
  (12" o.c. for the ring-shank method); foam up to 2" allowed. CertainTeed (via search of its
  install guide) says foam over 1" cannot attach siding properly.
  Derived nail length (foam is not nailable; OSB 7/16" counts as substrate):
  **R-3: 1/2" foam + 7/16" OSB + 13/16" stud (to 1-1/4") = 1-3/4", use 2"**;
  **R-6: 1" + 7/16" + 13/16" = 2-1/4", use 2-1/2"**. Check against the Monogram ESR §4.4 head gap
  (existing note in `sources_makers.md`). The vinyl siding's own max-substrate/furring limit is
  still **UNVERIFIED** there.
- **Shiners / missed nails.** The ZIP manual's non-structural rule is 0.131" nails at 6"/12", "must
  penetrate the studs at least 1 inch"; it says holes from missed fasteners are "large holes" only
  for big openings; a **maker's rule for missed nails was not found** in the extract. Pick: pull
  the shiner and tape it as a tape-sealed fastener hole.
- **Retail prices:** none visible. Pick **ZIP-R3** as the baseline: thinnest foam (15/16" panel
  keeps window bucks and the 1-3/4" nail simple), listed WSP table and WRB/air in one, only
  3/4" total over a 2x6; NovaCore (1" foam, R-5.1) and ZIP-R6 are variants. EZSheath is
  excluded (no prescriptive bracing).

### Smart Class II retarder

| Product | Perm | Class II statement | Air barrier |
|---|---|---|---|
| CertainTeed MemBrain | <1.0 (E96 desiccant/dry) to >10 (E96 water/wet); closes at 60% RH ... "above 60% the pores expand" | not on the sheet | with standard tape and sealing practice; sheet says "2 mm" film (likely 2 mil, polyamide) |
| Pro Clima Intello Plus | ~0.23 (E96-A dry) to 13 (summer sd 0.25 m) | "listed as IRC 2015 R702.7 Class II" per its spec sheet | with Tescon tapes |
| Siga Majrex | not read | | |

Sources: https://cdn.shopify.com/s/files/1/0516/3866/5392/files/30-26-074_MemBrainSpecSheet_English-CA_July_2019.pdf ;
https://cdn.shopify.com/s/files/1/0694/2117/0961/files/spec_sheet_intello_plus.pdf (search summary).
MemBrain limits: heating/mixed climates; not for >50% RH, no low-perm interior finishes
(vinyl wallpaper, vapour-retarding paint) over it. Unfaced batts only.
**Pick: MemBrain** (US retail listing exists: Walmart/Ace, 10' x 100' roll). Open: its Class II
listing is not on the sheet read; if CertainTeed's IRC listing cannot be shown, use Intello Plus.
MN R702.7 demands Class II be named on the drawings either way.

### Blown cellulose
GreenFiber Sanctuary, section 3: R-60 = 17.3" installed, 86 bags per 1,000 sf, 2.16 lb/sf (25 lb
bags). Density ~1.5-1.6 lb/ft3 *(derived from lb/sf over thickness)*. 81 bags for 936 sf.

### 65-gal HPWH

| Model | Height | FHR | Elec | Basis |
|---|---|---|---|---|
| **Rheem ProTerra PROPH65 T2 RH400-SO** | 64-3/16" x 24-1/4" dia; 245 lb | 76.6 gal; 27 gph at 90 °F rise | 30 A breaker, max 21 A, 4.5 kW elements, 4,200 Btu/h comp. | https://files.rheem.com/blobazrheem/wp-content/uploads/sites/2/Hybrid-Electric-HPWH-with-LeakGuard-Spec-Sheet.pdf |
| Bradford White RE2HP65 | tank 44.6" x 22" (ES) | 82 | max 19 A, 240 V | https://www.energystar.gov/productfinder/product/certified-heat-pump-water-heaters/details/4439731/export/pdf/download |
| A.O. Smith Premier 66 | 61-1/2" (retail) | 82 | 30 A | https://www.ferguson.com/product/state-premier-66-gal.-tall-4.5kw-residential-smart-hybrid-electric-heat-pump-water-heater-with-anti-leak-technology-shpsx66dhpt45/9845373.html |

**Pick: Rheem PROPH65 T2 RH400-SO** (the only one with a full spec sheet read).
- NEC 422.13 (storage water heater <= 120 gal: branch circuit >= 125% of rating *(recalled)*):
  21 A x 1.25 = 26.3 A, so **30 A breaker, 10 AWG**, 240 V. The Rheem sheet gives 30 A.
- Room volume: "operate in rooms less than 700 ft3 down to 450 ft3 but at reduced energy
  efficiency"; optimum is **>= 700 ft3** unducted (e.g. 7' x 10' x 10'), 6" clear above, 0" sides.
  Louver 3.25 sf only for a closet. Basement air ~7,500 ft3: **ample (10x)**.
- Height 64-3/16" vs clear under the joists: slab -105.375" to the joist bottom at 0 - 11.875" =
  **93.5"**, 29" left; the heater needs 6" above, so under any duct.
- Condensate: 3/4" condensate drain connection (to the standpipe pump, section 7).
- FHR vs load: Rheem FHR 76.6 gal, higher than the 4-bedroom Cape sizing hand-check implied
  (>50 gal first-hour need); the MN inlet-water FHR was **not** in the sheet.

### Partition STC (published, with the weak points)

| Assembly | STC | Source |
|---|---|---|
| 2x4 @16", 1/2" gypsum each side, R-13 3-5/8" batts | JM/NAIMA table lists values 35-40 for the 2x4 single-stud rows; the extraction lost which STC belongs to the 1/2", R-13 row (empty cavity 35, batts 38-40 most likely) | https://www.jm.com/content/dam/jm/global/en/building-insulation/Files/BI%20Toolbox/Acoustical-Assemblies-STC-Rating-Reference-Guide.pdf |
| 2x4 @16", one 5/8" SCX each side, 3-1/2" fibreglass | **34** (USG assembly 30237, search snippet) | https://www.usg.com/content/usgcom/en/design-studio/assemblies/assembly-detail.30237.html |
| 2x6 @16", one 5/8" SCX each side, 6-1/4" fibreglass | **40** (USG 30242, load-bearing, search snippet) | https://www.usg.com/content/usgcom/en/design-studio/assemblies/assembly-detail.30242.html |
| 2x6 with 1/2" gypsum | not read | |

Batts add only a few STC points in single 16" wood-stud walls (resonance, search snippets from
the NRC/USG material). GA-600 was not read. **Cheapest fibre with a published STC:** unpriced;
standard R-13/R-19 fibreglass batts are the one with a published row (JM/NAIMA, USG). Pick
unfaced fibreglass. Set the **assumed** STC for the partition at 34-36, the bearing wall 38-40.

### Bath fan under 1 sone
**Panasonic WhisperCeiling DC FV-0511VQ1**: 50/80/110 cfm selector, sound **<0.3 sone** (sell
sheet table jumbled; distributor shows <0.3 at all three speeds), integrated 4"/6" duct adapter,
ECM motor, built-in damper and flange, UL for tub/shower on GFCI, 7-3/8" housing depth
(search snippet). https://cdn.shopify.com/s/files/1/0355/9043/9052/files/WhisperCeilingDC_sellsheet.pdf
Use 6" duct and 80 cfm to keep static low.

### Heat-pump outdoor stand
DiversiTech "Universal 18 in. High Steel Mini-Split Stand" QSMS1801, $283.27 on Home Depot
(search snippet, 2026-12-19; sold as DiversiTech Quick-Sling; snow rating **not read**). A 12"
version (QSMS1200) also lists. A wall bracket was not priced. Snow depth in the Twin Cities
roughly tops out near 18-24" in a heavy event *(recalled; not a read)*, so choose 18".
The 2-ton unit is a conventional split condenser: confirm the stand's rated load against the
unit's weight (maker rated load **not read**).

### Range hood
Broan Sahale **BKSH130**: 250 cfm, **1.5 sone (low) / 5 high**, 7" round or 3-1/4" x 10" rect,
19-7/8" deep (retail summary, https://www.fergusonhome.com/broan-bksh130/s1429872). Another
listing of the same product says 300 cfm; the maker sheet was not read, so use the 300
(conservative): makeup threshold 345, so it clears. The existing BUEZ330SS is 2/6 sones, 7" round
(`design review`). **Pick: BKSH130 at 300 cfm,** ~6 dB quieter at the low setting, 7" duct. Does
it cover the front burners: a 30" 19-7/8"-deep hood covers a 30" range's front burners only if
mounted at the maker's height (not read).

## 11. Cape-notes §9 flags

**(a) Rim insulation.** `cape_basis.md` §9: rim band at ~R-13 vs R-20 passes only through the UA
trade-off. **What the model carries:** 2" FROTH-PAK at the main-deck band over the basement
(`CR-RIM-FOAM`, a `ConstructionRule` of kind `blocking`, takeoff category `rim-spray-foam`,
`site.py` neighbours in `assemblies.py`). **Does the heat-loss read it:** no. `grep` of
`checks/building_science/energy_load.py` and `checks/code/mn_energy*.py` finds no rim/band-joist
term (the UA sums walls, foundation, roof, slabs, openings); the foam is quantity only. The new
upper-floor rim has the same gap. **Resolve:** treat as an owner note; carry ~R-13 at the main
rim and add the upper rim as a wall-ratio detail in the P2 UA trade-off. Add no engine term
before P5.

**(b) Window U.** `library/windows.py` sets `_STANDARD_U_FACTOR = u_us(0.25)` on every type
except the `-HP` ones (U-0.14). `energy_load.py` uses `product.u_factor` when set, and
`preferences.window_u` (0.28 in `houses/starter/preferences.toml`) **only when the type has no
u_factor**: so the model uses **0.25**, not the intended 0.28 (Andersen 100 Low-E per
`sources_makers.md`: U 0.28 / SHGC 0.28, "sample" values). Both pass 0.32. **Resolve:** override
the library types in the house with `model_copy(update={"u_factor": u_us(0.28), "shgc": 0.28})`
(the pattern `mep_types.py` uses for the ERV), so loads read the product.

## 12. Window schedule, first cut

Library types used (all exist in `library/windows.py`): WT-3660 (36x60 casement, 15 sf),
WT-3048 (30x48, 10 sf, the R310 unit), WT-3036 (30x36, 7.5 sf), WT-2736 (27x36, 6.75 sf),
WT-2036-T (20x36 tempered, 5 sf). Five sizes. Areas nominal. R303.1: 8% glazing, 4% openable
per habitable room; casement openable assumed 60% of nominal (**an assumption; the Andersen
clear-opening table for these sizes was not read**; the only maker data point is casement 2640:
21-11/16" x 41-13/16" = 6.30 sf clear, `sources_makers.md`).

| Room | Area sf | 8% / 4% need | Windows | Glass sf | % floor | Openable (60%) |
|---|---|---|---|---|---|---|
| Living SW (11'4" x 13') | 147 | 11.8 / 5.9 | 1 x 3660 (S) + 1 x 3036 (W) | 22.5 | 15% | 13.5 |
| Dining SE | 147 | 11.8 / 5.9 | 3660 (S) + 3036 (E) | 22.5 | 15% | 13.5 |
| Kitchen NE (15'6" x 9'6") | 147 | 11.8 / 5.9 | 3660 (N) + 3036 (E) | 22.5 | 15% | 13.5 |
| Flex NW (11' x 13') | 143 | 11.4 / 5.7 | 2 x 3048 (N, W) | 20 | 14% | 12 |
| Child NW | 143 | 11.4 / 5.7 | 3048 (W) + 3036 (N) | 17.5 | 12% | 10.5 |
| Child SW | 143 | 11.4 / 5.7 | 3048 (W) + 3036 (S) | 17.5 | 12% | 10.5 |
| Primary E | 143 | 11.4 / 5.7 | 2 x 3048 (E, N) | 20 | 14% | 12 |
| Study 5' x 7' | 35 | 2.8 / 1.4 | 1 x 2736 | 6.75 | 19% | 4.1 |
| Main bath, primary bath | n/a (fan) | | 2 x 2036-T | 10 | | |
| **Total** | | | 17 units | **159** | | |

Within the 145-165 sf trial; the dormer's fixed attic window is separate. Count by type:
3 x 3660, 6 x 3048, 5 x 3036, 1 x 2736, 2 x 2036-T. Egress (R310.2.1, 5.7 sf net, 20" W, 24" H,
sill <= 44") on **WT-3048** in flex, child NW, child SW and primary; the engine rates library
types on nominal size ("legacy estimate" in `egress.py`), so they pass; real Andersen clear
openings for the 30x48 are **not read**, so confirm in P5 before ordering (the 2640 data point is
6.30 sf, which passes 5.7). Sill height: 30x48 with a 6'-8" head puts the sill at 32" (matches
WIN-101), under 44". Baths are covered by the fan (R303.3 exception *(recalled)*).

## 13. Structure and acoustics reads (2026-12-19)

Method: UpCodes Minnesota Residential Code 2020 (IRC 2018 as amended) pages fetched and parsed directly. Not read: codes.iccsafe.org, IECC 2012 itself, GA-600, any 2x6 sound row.

### 13.1 Table R802.11 uplift (lb per connection, ASD), Exposure B, 115 mph
Source: https://up.codes/viewer/minnesota/irc-2018/chapter/8/roof-ceiling-construction (Table R802.11 and R802.11.1). 115 mph is a tabulated column; no wind interpolation. Spans tabulated: 12, 18, 24, 28, 32, 36, 42, 48 ft.

| Spacing | Pitch | 24 ft | 28 ft | **26 ft (linear interp., R802.11 note g)** |
|---|---|---|---|---|
| 24" o.c. (the table's own rows, no adjustment) | >= 5:12 | 158 | 176 | **167** |
| 24" o.c. | < 5:12 | 178 | 198 | 188 |
| 16" o.c. (own rows, not a multiplier) | >= 5:12 | 105 | 117 | 111 |
| 16" o.c. | < 5:12 | 118 | 132 | 125 |

- The table has its own 12", 16" and 24" o.c. rows, so there is no spacing multiplier to apply. (The 0.67 factor for 16" belongs to the IBC 2308 table, not this one.)
- Footnotes: (a) based on max 33 ft mean roof height, Exposure B or C, with no R301.2(3) factors. (b) includes a **15 psf** roof+ceiling dead load. (c) limited to a **maximum 24" overhang**, which the design (24") meets exactly. (d) x0.75 for connections not within 8 ft of building corners, so 167 x 0.75 = 125 lb. (e) hip roof >= 5:12 x0.70, not combinable. (f) wall-to-wall and wall-to-foundation reduction of 60 plf per full wall above. (g) linear interpolation is permitted. (h) the 12" o.c. values give plf.
- **R802.11.1 exceptions:** uplift <= 200 lb, or (basic wind <= 115 mph, Exposure B, pitch >= 5:12, span <= 32 ft, spacing <= 24" o.c.), lets trusses and rafters attach to the wall by **Table R602.3(1)** (toe-nails). Both apply here: 167 lb < 200 lb, and all five conditions hold. A truss design drawing may still call out a tie. R802.11.1.1: trusses take the uplift on their design drawings or Table R802.11.
- Simpson **H2.5A**, 18 ga, (5) 0.131x2-1/2 to truss and (5) to plate: allowable uplift (160% duration) **SPF/HF 615 lb** (with 0.131x1-1/2 nails: 540 lb); DF/SP 700 lb (625 lb with 1-1/2 nails). Lateral F1/F2 110/110 lb. Source: Simpson Wood Construction Connectors C-C-2024 p. "Seismic and Hurricane Ties" (H/TSP), https://cdn.shopify.com/s/files/1/0398/5188/4705/files/H_-_TSP.pdf (the C-C-2021 sheet matches: https://fastenersplus.com/cdn/shop/files/H-TSP_Seismic_and_Hurricane_Ties.pdf). The strongtie.com product page returned no table text, so the current web catalog was not read. R802.11 values are ASD wind loads, so compare to the 160% value: 167 vs 615 lb, ratio about 0.27.

### 13.2 Braced wall lines (IRC 2018 R602.10.3)
Source: https://up.codes/viewer/minnesota/irc-2018/chapter/6/wall-construction (Tables R602.10.3(1), (2), R602.10.5; R602.10.1.3; R602.10.2.2).

**Table R602.10.3(1)** (<= 115 mph, Exposure B, 30 ft mean roof height, 10 ft walls, 2 lines), column "DWB, WSP, SFB, PBS, PCP, HPS, ...", required total panel length per braced wall line. The story icons did not survive the page, so story is read from block order (1st = top/only storey, 2nd = first storey of two), the standard layout. Check against the printed table.

| Story | 20 ft | 30 ft | 40 ft | 26 ft spacing (for the 36' lines) | 36 ft spacing (for the 26' lines) |
|---|---|---|---|---|---|
| Top storey of two | 3.5 | 5.5 | 7.0 | **4.7 ft** | **6.4 ft** |
| First storey of two | 7.5 | 10.5 | 13.5 | **9.3 ft** | **12.3 ft** |

Interpolation is permitted (note a). The required length is a total per line, not per 25 ft. Note c: spacing is the distance between adjacent parallel lines.

**Table R602.10.3(2)** wind factors (multiply):
| Item | Condition here | Factor |
|---|---|---|
| 1 Exposure | B, two-storey | 1.00 |
| 2 Eave-to-ridge | Ridge rise = 13 ft x 8/12 = 8.67 ft plus a raised-heel allowance (not read from the truss; <= 1 ft assumed), so about 9.7 ft. Top storey = "Roof only" (5 ft 0.70, 10 ft 1.00); first storey = "Roof + 1 floor" (5 ft 0.85, 10 ft 1.00) | top 0.98; first 0.99 (1.00 is the safe round-up) |
| 3 Story height (R301.3 = floor to floor, 11'-7" max) | 9.15 ft (9 ft 0.95, 10 ft 1.00) | 0.957 |
| 4 Number of braced wall lines per direction | 2 | 1.00 (3 lines would be 1.30; note c lets an intermediate line be ignored) |
| 5 Hold-down 800 lb, top storey only | optional | 0.80 |
| 6 Interior gypsum omitted | gypsum on | 1.00 |
| 8 Horizontal blocking omitted (WSP) | blocked | 1.00 (2.0 if omitted) |

No roof-pitch factor exists in the 2018 table. Adjusted required lengths (product of the factors): top 36' lines 4.4 ft, top 26' lines 6.0 ft, first 36' lines 8.8 ft, first 26' lines 11.7 ft. With every factor at 1.00 they are 4.7, 6.4, 9.3 and 12.3 ft.

- **Seismic:** R602.10.3 text: "Seismic Design Categories A and B shall use Table R602.10.3(1) and the applicable adjustment factors in Table R602.10.3(2)". Table R602.10.3(3) is used for SDC C townhouses and D0-D2 only, so it is moot in SDC A. R602.10.1.3: a detached house in SDC A-C uses the wind spacing criteria (max 60 ft, 100 to <140 mph); both 26 ft and 36 ft qualify.
- **R602.10.2.2:** a braced wall panel begins within **10 ft** of each end of the line, and adjacent panel edges are <= **20 ft** apart. The "12.5 ft" in the plan brief is not in the 2018 text read, and the 10 ft limit governs. The SDC D requirement for a panel at each end does not apply.
- **R602.10.5, Table (min panel length), WSP:** **48"** at 8 ft and 9 ft wall height (53" at 10 ft; 58" at 11 ft); contributing length is the actual length. The 8'-1 7/8" wall is under 48" at the 8 ft column, so 48" holds.
- R602.10.2.1: the Table (1) lengths apply only with uplift resisted per R602.3.5. WSP method sheathing minimum is 3/8" panels, 6" edge / 12" field (Table R602.10.4); the ZIP R-sheathing ESR-3373 nail length over 1/2" foam is not checked here.

### 13.3 MSP monthly normals 1991-2020
Temperature: NOAA U.S. Climate Normals, station USW00014922, https://www.ncei.noaa.gov/data/normals-monthly/1991-2020/access/USW00014922.csv (MLY-TAVG-NORMAL, read directly). RH: **not 1991-2020**. The only monthly RH found is the Wikipedia weather-box for Minneapolis, whose source line reads "NOAA (relative humidity, dew point and sun 1961-1990)", https://en.wikipedia.org/wiki/Minneapolis (wikitext). No NOAA 1991-2020 monthly RH normal was found, so treat RH as 1961-1990 and secondhand.

| Month | Mean T (F) | Mean RH (%) |
|---|---|---|
| Jan | 16.2 | 69.9 |
| Feb | 20.6 | 69.5 |
| Mar | 33.3 | 67.4 |
| Apr | 47.1 | 60.3 |
| May | 59.5 | 60.4 |
| Jun | 69.7 | 63.8 |
| Jul | 74.3 | 64.8 |
| Aug | 71.8 | 67.9 |
| Sep | 63.5 | 70.7 |
| Oct | 49.5 | 68.3 |
| Nov | 34.8 | 72.6 |
| Dec | 22.0 | 74.1 |
| Year | 46.9 | 67.5 |

### 13.4 Published STC
All wood-stud walls, 16" o.c. unless noted. Laboratory ratings per each maker's table; test numbers are the makers' own.

| Assembly | STC | Source row |
|---|---|---|
| (a) 2x4, 5/8" Type X each side, **no** insulation (library row) | 34 | USG SA924 p.2 (system D): "34 based on 16" stud spacing", test USG-30-FT-G&H. https://www.usg.com/content/dam/USG/pdpmovedocuments/drywall-wood-framed-systems-SA924.pdf (read via the equivalent USG_Marketing_Communications copy) |
| same, 24" o.c. | 37 | SA924, USG-860807 |
| same, 24" o.c. + 3" Thermafiber SAFB (mineral wool) | 46 | SA924, BBN-700725 (the only insulated sibling in SA924; **no 16" o.c. + 3-1/2" batt row exists in SA924**) |
| (a) 2x4, 5/8" Type X, **3-1/2" fiberglass**, ordinary Sheetrock Firecode X (SCX) | **34** | USG tested-assemblies table (Sheetrock Firecode X sound selector): RAL-TL11-130 (uninsulated twin: 32, RAL-TL11-129). https://www.usg.com/content/dam/USG_Marketing_Communications/canada/product_promotional_materials/finished_assets/sheetrock-ultralight-panels-firecode-x-sound-selector-en-can.pdf |
| same with UltraLight Firecode X (ULX/ULIX) | 36 | USG-151235 (uninsulated twin: 33, USG-151234), same file |
| (a) same wall, Owens Corning QuietZone Pink Next Gen 3-1/2" glass-fibre batt | **36** | OC Wall & Floor Assembly Guide p.12, assembly SLWS147 (tests NBC-W1a 16" and 24", UL U305/U309; uninsulated SLWS157 = 32/32, 34 for OCF424). Listed ratings are the NBC rows. https://www.owenscorning.com/en/documents/uploads/acoustics-and-fire-rated-assemblies-guide |
| (b) 2x4, **1/2" Type X** each side, 3-1/2" glass batt | 34 (NBC-W1b, 16" and 24"); one test line W2069 reads 39 | OC guide p.12, SLWS127 (uninsulated SLWS137: 32/32/35). **1/2" regular (non-X) gypsum row not read.** |
| (c) 2x6 @16", 5/8" each side, 5-1/2" batt | **not read** | No row found in SA924, the USG selector or the OC guide; do not infer. |

- Insulation adds only 2-3 STC to a single-layer, rigidly attached 2x4 wall; do not credit more than 34-36.
- Cheapest fibre with a published row: the USG row names plain "3-1/2" fiberglass insulation" (no product), so an ordinary unfaced R-13 glass batt maps to the 34 row. OC's row names QuietZone (36), a premium batt. Prices were not looked up.

### 13.5 R807.1 attic access and the hatch
- **R807.1** (https://up.codes/viewer/minnesota/irc-2018/chapter/8/roof-ceiling-construction): "Buildings with combustible ceiling or roof construction shall have an attic access opening to attic areas that exceed 30 square feet and have a vertical height of 30 inches or greater" (measured from the top of the ceiling framing to the underside of the roof framing). "The rough-framed opening shall be not less than 22 inches by 30 inches and shall be located in a hallway or other readily accessible location." In a wall: 22" wide x 30" high. In a ceiling: minimum unobstructed headroom of **30"** at some point above the access, measured vertically from the bottom of the ceiling framing. MN adds a pointer to chapter 1346 for access to mechanical equipment in attics.
- **MN energy code:** R402.2.4 is quoted by a home inspector as "Access doors from conditioned spaces to unconditioned spaces (e.g., attics and crawl spaces) shall be weatherstripped and insulated to a level equivalent to the insulation on the surrounding surfaces" (https://homesmsp.com/2016/04/attic-access-hatches-must-now-be-weatherstripped-not-sealed.html). MN Rules 1322.0402 (https://www.revisor.mn.gov/rules/1322/full) shows no amendment to R402.2.4, but the IECC 2012 text itself was not read. 1322.0402 sets the ceiling at **R-49** in climate zone 6, so the hatch should be about R-49 or better.
- **Retail kit:** Battic Door E-Z Hatch Attic Access Door, 22" x 30", **R-50**, triple gasket, fits a **22-1/2" x 30-1/2"** rough opening (frame the opening slightly over the 22x30 minimum). Home Depot https://www.homedepot.com/p/205177948 (the page returned 403; about $357 in a search snippet, unverified). Maker https://batticdoor.com/product/ez-hatch-attic-access; a 22x30 R-50 triple-gasketed unit is also at https://bestaccessdoors.com/22-x-30-r-50-insulated-attic-access-door. The gasket material for the R-50 model was not confirmed.

### 13.6 R703.11.2 vinyl siding over foam (`structural.siding_attachment`)
- **Code (IRC 2018, MN):** R703.11.2 asks vinyl over foam plastic sheathing for a design wind pressure resistance per Table R703.11.2, unless the foam sits on a backing that resists the pressure alone (Ex. 1), the maker publishes a foam rating (Ex. 2), or the foam's own attachment resists it (Ex. 3). Table R703.11.2 (ASD psf, suction, ≤ 30 ft mean roof height, zone 5, 10 sf): V_ult 115 mph, Exp. B = **49.2** with interior gypsum (Case 1), **70.3** without (Case 2); > 130 mph not allowed. https://up.codes/viewer/minnesota/irc-2018/chapter/7/wall-covering (R703.11.2.1 was not in the text read.)
- **Product:** CertainTeed Monogram D4 (the library's `vinyl-lap-siding`), 16" nail to studs, allowable negative wind load **160.6 psf**, ESR-1066 Table 2 (the 05/2017 reissue was read; the 06/2026 reissue PDF would not decompress here, so re-confirm 160.6). https://wolverinesiding.com/wp-content/uploads/SPG_Vinyl_ICC_ESR-1066_Report.pdf
- **Read:** 160.6 ≥ 70.3 (graded Case 2, no gypsum credit): PASS. Starter's mean roof height is 29.5 ft, 0.5 ft under the table's 30 ft; a taller roof turns it UNKNOWN. Authored as `Material.siding_wind_rating_psf`; the check reads Table R703.11.2 in `checks/structural/siding_wind.py`.
