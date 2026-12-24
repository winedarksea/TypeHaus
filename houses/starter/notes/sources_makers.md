# Maker sources for the Cape starter: products, numbers, where each came from

**House:** starter (the Cape plan, decisions #159–#166)
**Status (2026-12-19):** the two-storey starter (decision 167) keeps the shingles, windows,
doors and siding rows; the cathedral roof, ridge and cut-in dormer rows are history. The new
products (ZIP-R, Intello Plus, raised-heel trusses, H2.5A, the hatch) are in `p0_reads.md`.
**Written:** 2026-12-17, from maker documents and evaluation reports. Haiku agents fetched the
documents; the main session spot-checked the starred (*) rows against the saved text.
**Rule:** every number carries its URL. **UNVERIFIED** means no maker document was read for it;
never encode one as fact. A "conflict" names both sources and which governs.

> ⚠ Several documents are retailer or distributor copies (noted). Before a value goes into a
> library row's `source=`, prefer the maker's own URL and record the revision date.

## Roofing: Owens Corning TruDefinition Duration

Sources:

- [A] install instructions, Pub. 10014283-L (July 2026): https://www.owenscorning.com/dms/10014283
- [B] brochure, Pub. 10024201-E (Aug 2026): https://www.owenscorning.com/dms/10024201
- [C] warranty, Pub. 10023873-I (Aug 2026): https://www.owenscorning.com/dms/10023873

| Field | Value | Source |
|---|---|---|
| Wind class* | ASTM D7158 Class H; ASTM D3161 Class F | B |
| Standard | ASTM D3462 | B |
| Size / exposure | 13¼ x 39⅜ in.; exposure 5⅝ in.; 6½ in. offset | A, B |
| Fasteners | 12 ga shank, ≥ 3/8 in. head, ≥ 3/4 in. into deck or through it | A |
| Nail count | standard pattern in SureNail zone (count only in Fig. 4); "use 6 fasteners" pattern listed; 6 nails + 4 cement spots required over 21:12 | A |
| Current standard count | **UNVERIFIED** (4 appears only in the May 2014 brochure, Pub. 10013980-E) | — |
| Wind warranty | 130 mph standard; 160 mph enhanced, 15-yr wind period | C |
| 160 mph conditions | OC starter on eaves and rakes, OC hip & ridge, OC synthetic underlayment, OC IWB options, VentSure; enhanced nail count **UNVERIFIED** | B fn ###, C |
| Algae | StreakGuard, 25-yr AR with qualifying OC hip & ridge (else 10 yr) | B, C |
| Ice & water | OC self-adhered IWB at eaves to ≥ 24 in. inside the **interior** wall line, measured horizontally (stricter than R905.1.2's exterior wall line); "most applications will require 2 courses" | A |
| Step flashing | ≥ 4 x 4 x 8 in. and 2 in. wider than the exposure | A |
| Closed-cut valley | 36 in. liner; metal valleys "acceptable" (Fig. 6), width and gauge **UNVERIFIED** | A |
| Apron / headwall legs | **UNVERIFIED** (not in A) | — |
| Min slope | 2:12 to < 4:12 low-slope underlayment option in A; explicit minimum **UNVERIFIED** (IRC R905.2.2 governs at 2:12) | A |

## Insulation and baffles: Owens Corning

Batts: "Fiberglas Batts & Rolls" data sheet, Pub. 10021569-H (July 2026):
https://www.owenscorning.com/dms/10021569. It names "Pink Fiberglas Thermal Batt (Kraft
Faced)"; that it is the product sold as EcoTouch is **UNVERIFIED**.

| Field | Value |
|---|---|
| R-20 2x6 kraft* | 5.5 in.; 15 in. x 93/105 in. and 23 in. x 93 in. |
| Kraft facing* | "Water Vapor Permeance 1 perm"; "Kraft facing is a Class II vapor retarder. Cannot be left exposed" (test method **UNVERIFIED**) |
| R-38C cathedral kraft | 10.25 in.; 15.5/23.75 in. x 48 in. |

Raft-R-Mate PDS, Pub. 102899-I (Sept 2022), buildsite copy:
https://www.buildsite.com/pdf/owenscorning/Raft-R-mate-Attic-Rafter-Vents-Product-Data-1678986.pdf

| Field | Value |
|---|---|
| NFA* | 22.3 sq in. per vent (UL Classified, cert. U-210) |
| Channel depth | 1.5 in. |
| Size | 22.5 x 48 in., XPS; sized for 24 in. o.c.; "can be split in half for 16-inch o.c." |
| NFA of a half vent | **UNVERIFIED** |

> ⚠ **For P3.** At 2x12 @ 16 in. (decision 8) each bay takes a half vent, whose NFA nobody
> has published. Also, a 2x12 is 11¼ in. deep, while R-38C (10¼ in.) plus a 1½ in. channel
> is 11¾ in., so the batt is compressed about ½ in. Hand-work both in `cape_basis.md` before
> encoding decision 19.

## Sheathing: Huber ZIP System (7/16 in., non-R)

Sources:

- ICC-ES ESR-1474, "ZIP System Wall Sheathing", reissued Oct 2026, revised 2026-11-17:
  https://icc-es.org/wp-content/uploads/report-directory/ESR-1474.pdf
- Huber PDS (2026): https://www.huberwood.com/uploads/documents/technical/Product-Data-Sheet-Wall-and-Roof-ZIP-System.pdf

| Field | Value | Source |
|---|---|---|
| WRB | "equivalent ... to an ASTM E2556 Type II or 60-minute Grade D" WRB (§3.1, evidence AC310) | ESR |
| WRB, maker wording | "AC38 Grade D WRB" | PDS |
| Overlay permeance | ≥ 12 perms (ASTM E96 water method); PDS 12–16 perms | ESR §3.1, PDS |
| Assembly air leakage | ≤ 0.008 cfm/sf infiltration, 0.005 exfiltration at 75 Pa (ASTM E2357) | ESR §4.2.3 |
| Material air barrier | ASTM E2178, 0.0016 L/(s·m²) at 300 Pa | PDS |
| Warranty / exposure | 30-year system warranty; 180-day exposure | PDS |
| Cladding | must be covered by a code-complying or ESR-listed wall covering; **no vinyl conditions in this report** | ESR §5.3 |
| Tape | ZIP flashing tape is ESR-2227 (not read) | ESR §3.2.1 |

## Siding: CertainTeed Monogram (Double 4 in.) and vinyl soffit

ESR-1066 (CertainTeed vinyl siding and soffit), reissued May 2026, revised June 2026:
https://cdn-v2.icc-es.org/wp-content/uploads/report-directory/ESR-1066.pdf. Install guide
CTS205 (c 01/17):
https://res.cloudinary.com/monsma-dam/image/upload/v1737558412/CertainTeed_Vinyl_Siding_Installation_Guide_saaebb.pdf

| Field | Value | Source |
|---|---|---|
| Standard | ASTM D3679 | ESR §3.0 |
| Thickness* | 0.046 in. (codes 33101/33110, Double 4-inch) | ESR Table 2 |
| Projection | ¾ in. nominal | spec sheet https://res.cloudinary.com/amerhart/image/upload/Documents/Product/Certainteed%20Monogram%20(Specifications).pdf |
| Allowable wind, 16 in. o.c., nailed to studs* | 160.6 psf (2012/2015/2018 IBC/IRC); 115.6 psf (2021/2024) | ESR Table 3 ("Monogram D4") |
| Fasteners* | 0.313 in. head, 0.120 in. shank, corrosion-resistant | ESR §4.4 |
| Penetration* | ≥ 3/4 in. into framing over wood-based sheathing (G ≥ 0.42); ≥ 1¼ in. over other sheathing | ESR §4.4 |
| Penetration, guide | "at least 1-1/4 in." into a nailable surface / solid framing | CTS205 |
| Nail spacing | 16 in. on siding, 8–12 in. on accessories; starter 8–10 in. | CTS205, ESR §4.2.1 |
| Head gap | conflict: ESR ≥ 1/32 in. (governs, ESR §5.1) vs guide 1/16–1/8 in. | ESR §4.2.1, CTS205 |
| Laps / end gap | ESR: 1 in. lap, 1/4 in. clear of accessories; guide: 1¼ in. lap and 1/4 in. gap at ≥ 40°F, 1 in. and 3/8 in. below 40°F | ESR, CTS205 |
| J at roof line | "a minimum of 1/2 in. away from the roof line" | CTS205 |
| Max substrate / furring | **UNVERIFIED** | — |
| Butt height | **UNVERIFIED** | — |

Vented soffit (Vinyl Carpentry / CertainTeed, spec sheets c 01/21, distributor copies):

- InvisiVent Triple 3-1/3 in. (ESR code 46228, 0.044 in.): > 10.0 sq in. NFA per sq ft.
  https://buymbs.com/Images/variant/medium/CertainTeed/InvisiVentSpecs.pdf
- Perimeter Triple 3-1/3 in. hidden-vent (ESR code 46230, 0.040 in.): **9.65 sq in. per sq
  ft**, the decision-32 figure.
  https://homeimprovementsupply.com/Images/variant/medium/CertainTeed/PerimeterTriple3-Specs.pdf
- NFA per linear foot: none published; derive it from the soffit width (decision 32).
  ESR-1066 §7.3 puts the NFA on the label.

## Windows and doors

**Aluplast Ideal 4000 (the house's windows since 2026-12-24).** All read 2026-12-24.

- NFRC directory (search.nfrc.org), Eko-Okna S.A., 4/16Ar/4 with PLANITHERM XN: EKO-K-7-00001-00001
  "IDEAL 4000 Inswing Casement" **U 0.28 / SHGC 0.33 / VT 0.42**; EKO-K-6-00001-00001 "IDEAL 4000
  Fixed" **U 0.27 / SHGC 0.50 / VT 0.66**. Code limit U 0.32. Eko-Okna's own page says U 0.27,
  simulated, 70 mm deep, 24 mm glass. https://ekookna.us/ekous/products/ideal-4000
- Prime Portal quote WEB/25/0827539 (2025-05-24): frame 140001 (70 mm deep, 65 mm face), sash 140020
  (77 mm). 610 x 1220 mm tilt-turn: opening 458 x 1090 mm with the sash at 90 degrees (480 at 180),
  glass 381 x 991 mm, so 114.5 mm of frame and sash a side. CA$975.31, tempered, anthracite.
  https://primeportal.ca/docs/samples/Aluplast%20Ideal%204000_Anthracite.pdf
- Aluplast data sheet 07/2022: section with a 70 mm frame face, sash bottom 42 mm above the frame's on the
  room side; the 65 mm frame is taken as 37 mm (**worked out, not read**).
  https://www.fensterversand.at/fileadmin/pdf/at/product-data-sheet-IDEAL4000.pdf
- **Not found:** a NAFS rating; a clear-opening table for the US market.

**Andersen 100 Series (replaced 2026-12-24; kept as the fallback read).** Its 27" casement misses the
20" escape width.

- Glass sheet, c 10/26: Low-E dual-pane casement U 0.28 / SHGC 0.28. These are "sample"
  values; the configured unit's are in the order tool.
  https://edge.sitecorecloud.io/andersencor0d3d-andersencorae0f-prod102c-dc69/media/Project/AndersenCorporation/AndersenWindows/AndersenWindows/files/product-info-sheets/100s-dual-triple-pane-glass-ss.pdf
- Product guide 9045491 (c 2022), casement 2640: clear opening 6.30 sf, 21 11/16 in. wide,
  41 13/16 in. high, marked as meeting 5.7 sf / 20 in. / 24 in. (p.21, read 2026-12-23).
  Not meeting it: 2636 (4.33 sf) and 2630 (17 3/8 x 29 13/16 in., 3.60 sf). 3036 does: 23 3/8 x
  35 13/16 in., 5.82 sf. Custom single casement, p.88: clear width = window - 12.103 in. (wash hinge) or
  - 7.790 in. (widest-clear hinge); clear height = window - 5.694 in.; window = rough opening - 1/2 in.
  https://detroitmi.gov/sites/detroitmi.localhost/files/hdc-submitted-materials/2024-10/product-guide-100-series-window-door-9045491.pdf
- "AND-N-84" was not found, so **UNVERIFIED**.
- New-construction flanged install guide: **not retrieved**. The guide read is the
  replacement (no-flange) one.

**Therma-Tru prehung entry door** (Lowe's copies; 49448005 is c 2016).
https://pdf.lowes.com/productdocuments/54509770-8852-4422-927f-9024b5d62b0b/60927101.pdf

- With a sill pan: "Do Not Caulk the bottom of the Sill when using a sill Pan".
- The pan is "sealed to the sub-floor" with hybrid polymer, elastomeric or polyurethane
  sealant.

## Basement: Rmax TSX-8500, Delta-MS

**Rmax TSX-8500 polyiso.** ESR-1864 (reissued Feb 2022, "subject to renewal February 2023"):
https://static1.squarespace.com/static/57a39be0579fb3a3a8540f56/t/6206a1d2ca0a0b0e85d08fd6/1644601818598/ESR-1864%20(2022-02).pdf

- R per thickness: R-6.0 at 1 in., R-32 at 4½ in. (ESR Table 1). DrJ TER 1309-03 (copy
  marked "renewal 7/1/2023"): 2 in. R-13.1, 3 in. R-20.3.
  https://usa.sika.com/dam/dms/us01/6/RmaxTER1309-03_TS_TS-XP_TSX_FR_FRW.pdf
- No thermal barrier* (§4.3.1, UL 1715 / NFPA 286): "may be installed without an approved
  thermal barrier when the boards are installed on walls only or ceilings only ... up to a
  maximum thickness of 4 1/2 inches (114 mm) on walls only".
- Basements (§2.2): interior or exterior of basement foundation walls is in scope.

**Current listing, read 2026-12-19 (P5, closes open read 4):** DrJ TER 1309-03, revised
2026-06-09, renewal 2027-07-01 (https://www.drjcertification.org/report/download/661).
- §6.6.2.1: "TSX-8500, TSX-8510, ECOMAXci FR and ECOMAXci FR White: Up to 4.5" in walls only,
  or up to 12" in ceilings only, are approved for use without a thermal barrier or ignition
  barrier, based on large scale testing conducted in accordance with UL 1715".
- §12.2.10: in scope "On the interior side of basement walls".
- §6.2 table: 2.50 in. R-16.7 (ASTM C518). The ICC-ES ESR-1864 reissue stays unread.

**DuPont FROTH-PAK (rim foam).** ICC-ES ESR-3228, reissued Jan 2026, renewal Jan 2027:
https://icc-es.org/wp-content/uploads/report-directory/ESR-3228.pdf
- §3.1: closed cell, 1.75 pcf. §3.2: FSI ≤ 25 / SDI ≤ 450 (ASTM E84) at max 2 in.
- Table 1: R-6.2 at 1 in., R-12 at 2 in.
- §4.6: max 2 in. "may be applied to sill plates, band joists and headers without a thermal
  barrier or ignition barrier ... (2018 IRC Section R316.5.11)".

**Delta-MS dimple board.** ESR-2303 (reissued Dec 2025, renewal Dec 2027):
https://cdn-v2.icc-es.org/wp-content/uploads/report-directory/ESR-2303.pdf

- Membrane: dimples 0.31 in. against the wall; 28 mil; 5,200 psf compressive.
- Installation: 6 in. laps with interlocked dimples and a 1/2 in. sealant bead; top
  termination fastened at 8 in. o.c.; walls ≤ 16 ft tall; not installed below −24°F;
  backfilled within 30 days.
- Use (§5.7): IRC damp-proofing and wall waterproofing.

## Mechanical

**Goodman GM9S96** (spec sheet SS-GM9S96, no date printed):
https://cdn.shopify.com/s/files/1/0794/3104/1346/files/GM9S96_GC9S96_Spec_Sheet.pdf

- 40k is **GM9S960403AN** (40,000 in / 38,440 out); 60k is GM9S960603BN (60,000 / 57,660).
  Both 96% AFUE.
- Venting: 2 or 3 in. PVC by input, elbows and length; 1 or 2 pipes.
- Cabinet: **14 in. wide (0403AN)**, 17½ in. (0603BN), 34⅝ in. high; **28¾ in. deep** (spec
  sheet p.5 dimension drawing). Upflow clearances: 0 sides/rear, 3 in. front, 1 in. top; 24 in.
  front for service.
- Vent stubs (spec p.5): 2 in. intake and flue on top, 2⅝ in. back from the front; flue 1⅞ in.
  in from the right side, intake C to its left: C = 10½ (A 14), 13⅞ (17½), 17⅜ (21), 20⅞ (24½).
- Install manual **IOG-2029A** (read 2026-12-21, `library/hvac_gas.py` `_goodman_vent`):
  - p.12: PVC, CPVC or ABS (Sch 40 D1785/F891, SDR D2241, fittings D2466); 90s medium or long
    radius. p.13: never common vent; supports every 3-5 ft; 1/4 in./ft down to the furnace; 1/2 in.
    closed-cell foam where exposed to freezing.
  - p.14 Table 4, max ft per pipe at 1-8 elbows: 040 2 in. 75-40 (5 ft steps), 3 in. 114-65
    (7 ft); 060 2 in. 45-10, 3 in. 168-119. Min 5 ft and one elbow; the termination tee counts;
    two 45 long sweeps are one 90.
  - p.16-18: 12 in. over grade or snow; Fig. 17 level pair 10-24 in. on centre, vent 8-12 in.
    out, intake 6 in. max; Figs. 18-19 flue turned up, 3-24 in. between pipes, 12 in. min
    intake to vent.

- Electrical (spec p.3): 0403AN and 0603BN, minimum circuit ampacity 10.3 A, largest breaker 15 A.

**Goodman GLZS5BA2410A** (R-32 heat pump). Sources:

- [S] SS-GLZS5B-R32 (2024): https://cdn.shopify.com/s/files/1/0785/1494/6352/files/GLZS5B_specs.pdf
- [I] IOG-4064 (July 2024): https://cdn.shopify.com/s/files/1/0785/1494/6352/files/GLZS5B_instal_manual.pdf
- [T] TP-110 (May 2024): https://daikincomfort.com/docs/default-source/dx3sq/ag-tp-110.pdf

| Field | Value | Source |
|---|---|---|
| Heating with AMST24BU1300A* | 23.00 MBh at 47°F, 13.00 MBh at 17°F (5.67 at −5°F) | S |
| Nominal | 24,000 Btu/h; SEER2 15.2; HSPF2 **UNVERIFIED** | S |
| Lines | 3/8 in. liquid, 3/4 in. suction at the valves; charged for 15 ft | S |
| Line-size conflict | I's 2-ton table gives 1/4 + 5/8 in. at 0–24 ft; unresolved | I |
| Long lineset | ≤ 250 ft equivalent, ≤ 200 ft linear; outdoor below indoor ≤ 80 ft rise; 0.55 oz/ft past 15 ft | T |
| Size / clearance | 29 x 29 x 39½ in.; airflow clearance 10/10/18/20 in. (letters A/B/C/AA; mapping **UNVERIFIED**); 60 in. overhead | S, I |
| Electrical | MCA 13.8 A, MOCP 20 A | S |
| Cooling capacity on the CAPTA coil | **UNREAD**: the sheet's tables are for the AMST24BU1300A air handler | S |

> ⚠ **AMST24BU1300A is an air handler, not a cased coil.** Its manual (AMST***U1400**, ships
> R-410A) does not print the 1300A model:
> https://cdn.shopify.com/s/files/1/0794/3104/1346/files/AMST_Install_Manual_80bf2e1f-3fbe-4ad8-a859-e4f01ea7c513.pdf.
> On a furnace the indoor side is a cased coil, e.g. Goodman CHPTA (R-32, factory TXV):
> https://www.goodmanmfg.com/products/air-handlers-and-coils/r32-chpta-series. The AHRI
> pairing and its 47/17°F capacities are **UNVERIFIED**. See decision #165.

**Rheem XG40T06PV40UO** (spec THD-PGPV N Rev. 12, 12/23, Home Depot copy):
https://images.thdstatic.com/catalog/pdfImages/8d/8daba46c-36ca-4520-9738-d3d858dd288c.pdf

- Tank: 40 gal nominal (38 rated), 40 kBtu/h input, UEF 0.69, FHR 86 gal.
- Size: 66¼ in. to the top of the assembly, 59 in. tank, 19¾ in. diameter, T&P at 53½ in.
- Vent: up to 150 equivalent ft in PVC/ABS/CPVC
  (https://www.rheem.com/product/rheem-performance-series-power-vent-xg40t06pv40uo).
- Conflict: the product page says "up to 42,000 Btu/h" and "Tank Capacity 50". The model row
  governs.
- Vent diameter, termination clearances, T&P and expansion-tank guidance: **UNVERIFIED**.
  Decision 42's "3 in. PVC" is unverified; IFGC 503.8 item 2 governs the terminal.

**Broan B130E65 ERV** (spec B130E65RT/RS, created 2023-02-06):
https://www.hvacquick.com/catalog_files/Broan_B130E65RT_B130E65RS_Specs.pdf

| Field | Value |
|---|---|
| Airflow* | 35–131 cfm at 0.2 in. w.g.; 35–119 cfm at 0.4 in. w.g. |
| Power | 120 V, 2.4 A, 110 W |
| Size | 5 in. ports (RT top, RS side); 16⅛ in. wide x 21 in. deep; height 21½ or 21 9/16 in. (**UNVERIFIED** which); 37 lb |
| Recovery | recirculation defrost; SRE 67% at 32°F, 56% at −13°F (66 cfm); MERV 8 |
| HVI 920 −13°F listing | **UNVERIFIED** (needed by 1322.0403 R403.5.5) |

**Broan B160E75RT ERV** (the one used; spec sheet, Feb 2025):
https://www.broan-nutone.com/getmedia/514709ca-fbe8-40d1-9f2b-546bbd33b698/Spec_Sheet_B160E75RT_B160E75RS_1.pdf

- 120 V, 60 Hz, 2.4 A, 163 W; about 37 lb.

**EZ Handrail round wall rail** (Madden Mfg. manual, Home Depot copy):
https://images.homedepot-static.com/catalog/pdfImages/09/09daeb7d-0204-4503-b348-8a0d887be0ec.pdf

- p.4-5: 1.9 in. OD Schedule 40 rail; wall bracket EZA200, end bracket EZA400, wall return EZA575,
  5 in. splice EZA650. p.8 step 15: brackets every 4 to 6 ft into solid studs.
- Load rating and bracket projection: **not printed**.

**Broan Sahale BKSH130SS** (spec sheet, AJ Madison copy):
https://assets.ajmadison.com/ajmadison/itemdocs/BKSH130-spec_sheet.pdf

- 300 cfm max; 1.5 / 5.0 sones.
- Duct: 3¼ x 10 in. rectangular or 7 in. round.
- 30 in. only; 120 V, 1.4 A.

> ⚠ It is 300 cfm, not the 250 cfm decision 45 assumes, which moves the Table 501.4.1 result
> (decision #166).

**Panasonic FV-0511VQ1** (submittal, distributor copy: https://elliottelectric.com/Media/FV0511VQ1-PSN)

- Pick-A-Flow 50/80/110 cfm; < 0.3 sone at 0.1 in.; ≤ 0.4/0.6/0.9 sone at 0.25 in.
- 4.0/5.9/10.6 W at 0.1 in.; 4 or 6 in. duct; ENERGY STAR.
- The 0.375 in. values conflict between table and text; not used.

## W1-C reads (2026-12)

Read 2026-12-18. Each row says READ or UNREAD; an UNREAD row keeps its fallback as a house standard.

**1. Raft-R-Mate baffle (Owens Corning)** — READ for the full width, half-width **UNREAD**.
https://www.buildsite.com/pdf/owenscorning/Raft-R-mate-Attic-Rafter-Vents-Product-Data-1678986.pdf
(Product Data Sheet, Sept 2022)

- Technical Data: 22.5" x 48", air channel depth 1.5", "NET-FREE AIR FLOW 22.3 sq. inches",
  extruded polystyrene (UL Classified, Certificate U-210).
- Text: "can be split in half for 16-inch o.c. rafter spacing." **No half-width NFA is published.**
- Fallback: 22.3 / 2 = 11.15 in² per bay is arithmetic, not a maker value. Mark it a house
  standard. The sheet's own channel depth (1.5") is the thing to hold.
- **Superseded 2026-12-19:** the starter uses Brentwood AccuVent (Original, ACBP11754),
  1.5" deep x 14.5" x 41" for 16" o.c., "Airflow 15.5 sq/in" — READ,
  https://www.brentwoodindustries.com/product-categories/accuvent. The half Raft-R-Mate left
  intake at 0.93x the ridge (`cape_basis.md` §6).

**2. Shingle ridge vent, slot and caps** (decision 175) — chosen: **GAF Cobra Snow Country Advanced**
(12 in. caps), over OC ProEdge. Kept GAF: it is the 18 in²/LF the house already read, with a snow
filter and external baffles (GAF: "recommends ... filtered ridge vents in geographic areas prone to
regular snowfall"), 3 in. ring shank nails and EasyTear in the box, no end caps. Not chosen: OC
VentSure 4-ft strip (20 in²/LF per OC's page, READ as a search snippet only; its instructions
carry no NFA and no dimensions; 1 in. slot each side, 6 in. from the rake) and Air Vent ShingleVent II
(18 in²/LF per retailer sheets; maker instructions UNREAD, ESR-2071 not opened). Cobra Rigid Vent 3
is the same body without the filter. GAF's data sheet (RESCB173) 403s on a direct fetch.

| Field | Value | Source |
|---|---|---|
| NFVA | 18.0 in²/LF; sized 1/2 x (sf NFVA) x 144/18; intake must match | [G] |
| Body (12 in. caps) | 13-13/16 in. wide x 7/8 in. high x 48 in. long; 3-16:12 slope; not on hips | [N], [G] |
| Slot, no ridge board | 7/8 in. each side of the ridge line (1 3/4 in. total) | [G] |
| Slot, ridge board | 1 5/8 in. each side (3 1/4 in. total, the maximum) | [G] |
| Slot ends | >= 6 in. from end walls; >= 12 in. from hip/ridge intersections or chimneys; dormer or short ridge: >= 12 in. from the intersection | [G] fig. C, D |
| Vent past slot | extends >= 6 in. past the slot; ends >= 6 in. short of a hip/ridge intersection | [G] |
| Fasteners | 3 in. ring shank included (Snow Country Advanced, Rigid Vent 3); cap shingles nailed through the vent on its nail line; nails through plywood/OSB; 1/8 in. gap between sticks in cold weather | [G] |
| Sticks | 48 in.; EasyTear in 3 in. steps; box of 10 = 40 ft (Rigid Vent 3 sell sheet) | [G], [S] |
| Nails per box | 26 per 12 in. box (Texas TDI RV-29, search snippet) — **UNREAD** | — |
| Cap shingle | "available in two widths to work with 12 in. or 10 in. ridge cap shingles" | [S] |
| ProEdge cap | 12 x 12 in. piece, 6 in. exposure, 22 shingles (66 pieces) per bundle = **33 LF**; 1 nail each side, 1 in. from the edge, 7 1/4 in. from the exposed end; 12 ga, 3/8 in. head, through OSB | [P], [D] |
| ProEdge over a vent | no restriction in [P]; OC states restrictions only for ProEdge STORM / ImpactRidge (off-ridge vents) — **UNREAD** | — |
| ProEdge ply thickness | unpublished — house standard 1/4 in. (the field shingle's), two plies at 6 in. exposure | — |
| OC warranty with a GAF vent | **UNREAD** (OC names VentSure in its 160 mph conditions) | C |
| Class 3 impact | Duration is "classified as a UL 2218 and FM 4473 Class 3 Impact-Resistant shingle" (brochure fn. 6); Class 4 is an owner/insurer decision, not taken | B |

- [G] GAF Cobra 4 ft plastic ridge vents install instructions, ©2019 GAF 7/19 #092 (Home Depot
  copy; GAF's own PDF 403s): https://images.thdstatic.com/catalog/pdfImages/e4/e4f82791-5337-44a7-bc1c-29b4ccc15eec.pdf
- [N] Miami-Dade NOA 18-0521.04 (Height 7/8", Width 13-13/16", Length 48"; its own slot text says
  1 foot short each end, a county rule, not GAF's):
  https://www.miamidade.gov/building/library/productcontrol/noa/18052104.pdf; FL6267-R18
  (13-13/16 in., 48 in. sections, 3 in. nails):
  https://www.floridabuilding.org/upload/PR_Tech_Docs/FL6267_R18_AE_2023_10_12_FINAL_PEER-GAF-001.A_VENTS_FL6267-R18.pdf
- [S] Cobra Rigid Vent 3 sell sheet RESCB173, 7/16: https://images.homedepot-static.com/catalog/pdfImages/cb/cb576e28-03b0-4079-9575-fcbf0c7a2b22.pdf
- [P] OC ProEdge install instructions Pub. 10017200 (04/2025): https://www.owenscorning.com/dms/10017200
- [D] OC ProEdge data sheet Pub. 10016668-H (03/2017): https://pdf.lowes.com/productdocuments/0360b7b7-f341-448d-9129-9909a31de39e/48029182.pdf
- OC VentSure instructions (05/2025), READ: https://www.owenscorning.com/dms/10010622
- FL6267-R14 s.4 (earlier read): the 18 in²/LF, as before.

**3. LVL guides**

| Guide | Edition | Applies | Status |
|---|---|---|---|
| Weyerhaeuser TJ-9000, Beams, Headers and Columns | **July 2026** (footer) | 2.0E Microllam LVL, 1¾" and 2-ply 3½": "Snow Roof Load Tables" (Roof - Snow 115%, plf, total load + L/240 line) for the ridge; "Floor Load Tables" for the basement beam | READ |
| Boise Cascade LVL-E2000, US East VL 2.1E Design Guide | Rev 06.08.20 | 2.1E 3100: "US EAST FLOOR LOAD TABLES" (total L/240, live L/360, plf, bearing) and "US EAST ROOF SNOW LOAD TABLES" (total L/180, live L/240); 1¾" 1-4 ply | READ |
| LP SolidStart LVL Beam & Header Technical Guide (US ASD, 2.0E) | unknown | page is script-rendered, no PDF reached | **UNREAD** |

- TJ-9000: https://www.weyerhaeuser.com/application/files/7917/8525/8572/TJ-9000_Specifiers_Guide_for_Trus_Joist_Beams_Headers_and_Columns.pdf
  (library page: https://www.weyerhaeuser.com/woodproducts/document-library/tj-9000/).
  Example row, 2.0E Microllam 1¾" x 11¼", snow roof, 12' span: total 509 plf, 488 plf at L/240.
  Read the live row when encoding. The table is
  in plf (convert the roof/floor area load by tributary width); it has no "ridge beam" table
  as such, so a ridge beam uses the snow-roof table.
- Boise LVL-E2000: https://cdn.mediavalet.com/usva/boisecascade/h0GCus6go0e4teKKi3M-aA/jrFcwJW2J0eQ8PeuS26czQ/Large/LVL-E2000%20US%20East%20VL%202_1%20design%20guide.pdf
  (listing page: https://www.bc.com/?p=9951). Same plf form. The older W2003 header guide the
  notes used (2011) is superseded for design by this one.
- A beam under a bearing wall above is a point/line-load case: these tables are uniform-load
  only, so a floor with a bearing wall above needs the wall's plf added to the floor plf.
  Neither guide gives a bearing-wall-above table.
- LP: https://lpcorp.com/resources/product-literature/technical-guides/lvl-beam-header-technical-guide
  (page reached; the 2.0E PDF and its tables not). Fallback: use Weyerhaeuser and Boise only.

**4. ESR-1864 / polyiso exposed in a basement** — the listing is **Rmax (Sika)**, not DuPont
Thermax or Kingspan. Current reissue: **UNREAD**.
- Copy read: ESR-1864, "Reissued February 2022", "subject to renewal February 2023" (report
  holder RMAX, a business unit of Sika, Dallas TX; ICC-ES copy mirrored on squarespace):
  https://static1.squarespace.com/static/57a39be0579fb3a3a8540f56/t/6206a1d2ca0a0b0e85d08fd6/1644601818598/ESR-1864+%282022-02%29.pdf
- Products: Thermasheath, TSX-8500, TSX-8510, ECOMAXci FR / FR White. Section 2.2: used without
  a thermal barrier "within or on interior walls, the inside face of exterior walls, roof
  assemblies, floor assemblies, ceiling assemblies and wall cavities in any construction type",
  and "on the exterior or interior of basement foundation walls in any construction type".
  Thickness limit in 4.3.1 is 4½" on walls only or 12" on ceilings only (not both) per UL 1715 /
  NFPA 286 room-corner tests.
- Section 5.5: other uses need a ½" gypsum thermal barrier (IRC R316.4). Attics and crawl
  spaces without an ignition barrier: 4.3.2 conditions (ventilation, combustion air, entry for
  utilities only).
- Companion: DrJ TER 1309-03 (Rmax), "SUBJECT TO RENEWAL 7/1/2023":
  https://usa.sika.com/dam/dms/us01/6/RmaxTER1309-03_TS_TS-XP_TSX_FR_FRW.pdf
- icc-es.org/report-listing path returned 404 and the report-directory PDF 404s under a bot
  filter; a post-2023 reissue is not found. **Closed in P5** by the current DrJ TER 1309-03
  (§6.6.2.1, quoted above under Basement), which `polyiso-tsx-8500` cites.

**5. Goodman GM9S96 vent length table and terminal clearances** — install manual **UNREAD**.
- Read: spec sheet SS-GM9S96/GC9S96 (2/22): "Vent pipe must be either 2" or 3" in diameter,
  depending upon furnace input, number of elbows, length of run and installation (1 or 2
  pipes)"; the combustion-air pipe is optional and also 2" or 3" PVC. Models: GM9S960403AN to
  GM9S961205DN.
  https://cdn.shopify.com/s/files/1/0794/3104/1346/files/GM9S96_GC9S96_Spec_Sheet.pdf
  (also https://cdn.shopify.com/s/files/1/0766/1171/5363/files/GM9S960603BN.pdf)
- No GM9S96 installation manual ("*M9S96/*C9S96 & *M9S92", 68 pp., 2021) could be downloaded.
  The Goodman GR9S96 manual (a different series) was read but is not used here.
- Fallback stays: IFGC 503.8 governs terminals; the vent table is a house standard until read.

**6. Rheem PV vent** — READ. Spec THD-PGPV N Rev. 12 (the XG40T06PV40UO sheet already above):
https://images.thdstatic.com/catalog/pdfImages/8d/8daba46c-36ca-4520-9738-d3d858dd288c.pdf

- Table "Maximum and Minimum Vent Lengths for 2 - 3" Vents", 0 to 2,000 ft: 42,000, 40,000,
  36,000 and 32,000 Btu/h, natural and propane: **2" min 7 ft, max 55 ft; 3" min 7 ft, max
  150 ft** (equivalent, 45° elbow termination). The 40-gal natural gas row in the 2,000 to
  7,800 ft band drops 2" to 25 ft (3" stays 150).
- "For the 2" and 3" vent, one 90° elbow is approximately equal to 5 feet of pipe. One 45°
  elbow is approximately equal to 2.5 feet of pipe."
- High-ambient kit SP21171: first 10 equivalent ft in CPVC or ABS where ambient is 100 to 175°F.
- Closes the "vent diameter" gap: 3" or 2" both listed. Terminal clearances and T&P: still the
  use-and-care manual, **UNREAD**.

**7. Goodman CHPTA with GLZS5** — pairing AHRI capacities **UNREAD** (AHRI directory, not reachable).
- CHPTA (R-32, "A" coils, cased, with internal TXV; catalog 06.25 and SS-GCoil-R32):
  CHPTA2426B3 / 2426C3 1½-2 ton; **CHPTA3026B3 / 3026C3 2-2½ ton**; **CHPTA3630B3 / 3630C3
  2½-3 ton**; weights 55/57/59/62/66/70 lb; line sets 3/8" liquid, 7/8" suction (1822: 3/4").
  https://apps.goodmanmfg.com/brochures/files/66b687204a60bSS-GCoil-R32.pdf
  https://apps.goodmanmfg.com/brochures/files/68596ea13d999CT-Goodman_06-25(R32).pdf
- GLZS5BA2410A / 3010A / 3610A: nominal 24,000 / 30,000 / 36,000 Btu/h cool and heat, SEER2
  15.2 (all single-stage; 1810A 15.2 too); GLZS5B spec says "All AHRI system ratings are
  accessible in the System Configurator tool via PartnerLink."
  https://cdn.shopify.com/s/files/1/0785/1494/6352/files/GLZS5B_specs.pdf
- No per-pair AHRI cooling/heating capacity was published in a document that could be read.
  Fallback: nominal capacities as a house standard, pairing noted "AHRI cert # unconfirmed".

**8. Broan ERV HVI** — READ for the Canadian twin; the US sheet was already read above.
- V130E65RT/RS spec (Broan-NuTone, HVI table): net airflow 35-131 cfm at 0.2 in. w.g.,
  **35-119 cfm at 0.4 in. w.g.** (119 cfm at 0.4; 138 cfm at 0.1). Energy performance, heating:
  32°F, 66 cfm, 30 W: sensible recovery efficiency **67%**, adjusted sensible 70%, apparent
  sensible effectiveness 71%, latent recovery 0.56; 32°F, 110 cfm, 73 W: 63%; **-13°F, 66 cfm,
  62 W: 56%**, adjusted 58%, apparent 72%. Cooling, 95°F, 51 cfm: 68% apparent; total 64%.
  Rows marked "*" are not HVI certified.
  https://www.broan-nutone.com/getmedia/261deff1-041c-499d-8ccb-26789cb130ff/Spec_Sheet_V130E65RT_V130E65RS.pdf
- The US product page for the B130E65RT states "HVI Certified: Yes", SRE 67% at 32°F and 56%
  at -13°F, apparent sensible 72% at 32°F (the page rounds the test cfm to 64):
  https://broan-nutone.com/en-us/product/freshairsystems/b130e65rt
- Not read: the HVI Certified Products Directory entry itself. So R403.5.5's "-13°F listing" rests
  on Broan's own statement; keep "directory entry UNVERIFIED" until a P-gate reads it.

**9. UPC 608.3 (2018)** — text READ (IAPMO's reproduction from the 2018 UPC Illustrated
Training Manual, Aug 2018 Codes Spotlight; codes.iccsafe.org and UpCodes did not serve):
https://forms.iapmo.org/email_marketing/codespotlight/2018/aug16.htm

- 608.3, "Expansion Tanks, and Combination Temperature and Pressure-Relief Valves": a water
  system with "a check valve, backflow preventer, or other normally closed device that prevents
  dissipation of building pressure back into the water main, independent of the type of water
  heater used, shall be provided with an approved, listed, and adequately sized expansion tank
  or other approved device ... to control thermal expansion." It goes "on the building side of the
  check valve, backflow preventer, or other device" and is "sized and installed in accordance
  with the manufacturer's installation instructions."
- A system with storage water heating equipment takes "an approved, listed, adequately sized
  combination temperature and pressure-relief valve", "installed on the water-heating device in
  an approved location based on its listing requirements" and "provided with a drain in
  accordance with Section 608.5".
- Reading: the tank trigger is the closed system (meter or PRV check), not the heater; the T&P
  drain is 608.5 as amended by MN 4714.0608 (18" of the floor, air gap). This closes the open
  half of item 7 in `cape_open_reads.md`. It is a training-manual reproduction, not the
  published code page; the edition is 2018 UPC.

**10. Apron flashing legs** — READ. Owens Corning Roofing Install Manual (2018-era; the copy
cites a 2018 brand study; Technical Services Bulletin "Sidewall and Front Wall Flashing", p. 167):
https://inspectapedia.com/roof/Owens-Corning-Roofing-Install-Manual.pdf

- "Flashing Against Vertical Front Walls": "The metal flashing strip should be bent to extend
  **at least 5" up the vertical wall and at least 4" onto the last shingle course**. Do not nail
  the strip to the wall." Embedded in asphalt roof cement and nailed to the roof; optional extra
  shingle row over the strip.
- Chimney front apron (26 ga), Figure 27/28: the lower section "extends at least 4" over the
  shingles". The upper leg figure is in the figure, not the text.
- Replaces the house-standard fallback (>= 4" up, >= 4" on). The maker value is 5" up, 4" on.
  Current OC Duration/Supreme sheets give step flashing only (4x4x8 or 8x6), no apron leg; GAF
  R-173 still 403s. The manual is a third-party host copy; the OC site PDF was not reached.

**11. Vinyl soffit NFA**

| Product | NFA | Basis |
|---|---|---|
| CertainTeed Ironmax Double 5" Fully Vented | 6.4 in² / sq ft | CertainTeed brochure, "Net-free intake area / Square Foot" |
| CertainTeed Universal Triple 4" Fully Vented | 5.9 in² / sq ft | same table |
| CertainTeed Universal Double 5" Fully Vented | 6.4 in² / sq ft | same table |
| CertainTeed InvisiVent Triple 3-1/3" / Perimeter Hidden Vent | > 10 / 9.65 in² / sq ft | same table (hidden-vent, not perforated) |
| Alside D5 Punched, 12' fully vented panel | 5.3 in² / linear ft | Alside sell sheet: "Vented panels provide 5.3 square inches of net free..." |

- https://www.buildsite.com/pdf/certainteed/Vinyl-Carpentry-Ironmax-Soffit-Summary-Brochure-2264028.pdf
- https://www.alside.com/wp-content/uploads/sites/3/2023/01/Alside-D5-Punched-Soffit-Sell-Sheet.pdf
- Units differ (per sq ft vs per linear ft; a 12" panel makes 1 sq ft = 1 LF). Royal and Mastic:
  **UNREAD**. Use the lowest read value, **5.3 in² per LF** (Alside), as the house standard
  for a perforated panel, and 5.9 per sq ft for a CertainTeed Universal Triple 4".
