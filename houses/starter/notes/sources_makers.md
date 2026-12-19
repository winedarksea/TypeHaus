# Maker sources for the Cape starter: products, numbers, where each came from

**House:** starter (the Cape plan, decisions #159–#166)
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

**Andersen 100 Series.**

- Glass sheet, c 10/26: Low-E dual-pane casement U 0.28 / SHGC 0.28. These are "sample"
  values; the configured unit's are in the order tool.
  https://edge.sitecorecloud.io/andersencor0d3d-andersencorae0f-prod102c-dc69/media/Project/AndersenCorporation/AndersenWindows/AndersenWindows/files/product-info-sheets/100s-dual-triple-pane-glass-ss.pdf
- Product guide 9045491 (c 2022), casement 2640: clear opening 6.30 sf, 21 11/16 in. wide,
  41 13/16 in. high, marked as meeting 5.7 sf / 20 in. / 24 in.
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

> ⚠ **The ICC-ES listing page returns 404 and no reissue after Feb 2022 was found.** DrJ TER
> 1309-03 is current (revised 2026-06-09, renewal 2027-07-01: https://www.drjcertification.org/ter/1309-03),
> but its exposure clause was not read. P5 must confirm a *current* listing before the
> exposed-foam PASS (open read 4).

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
- Cabinet: 17½ in. wide, 34⅝ in. high (0603BN); depth **UNVERIFIED** (28¾ vs 23 in.).
  Upflow clearances: 0 sides/rear, 3 in. front, 1 in. top; 24 in. front for service.
- Vent length / elbow table and termination clearances: **UNVERIFIED** (install manual not
  retrieved). IFGC 503.8 governs meanwhile.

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
