# Cape plan P0: the open reads, closed or held open

**House:** starter. **Written:** 2026-12-17.
**Status (2026-12-19):** written for the retired Cape. Reads on code and the products the
two-storey starter still uses stand; roof, ridge and cut-in dormer reads are history.
`p0_reads.md` holds the reads for decision 167.
**Companions:**

- `docs/code-notes/mn-irc-2018-cape-paraphrase.md` and `mn-energy-mech-cape-paraphrase.md`:
  the code summaries;
- `notes/sources_makers.md`: the maker rows.

Each item gives the finding and its citation, or says it is still open and names the
fallback. "Changes decision N" means the decision log row says so too (#159–#166).

## 1. MN 1346 routing and the Table 501.4.1 column — CLOSED

- **Routing.** Minn. R. 1309.0010 subp. 3 C deletes IRC chapters 12–24, so M1503.6 is not in
  force. IMC 505.2 as adopted sends a ducted domestic hood to 1346.0501 for makeup air.
- **Column.** The sealed-combustion GM9S96 is direct vent and the Rheem PV is power vent, so
  the column is **A**: 0.15 cfm/sf, with no "next largest exhaust" term.
- **Arithmetic (a P7 note hand-works it).** Exhaust = 135 (dryer) + 0.8 x hood. Infiltration
  = 0.15 x CFA, unfinished basement included. CFA ≈ 936 + 936 + ~620 ≈ 2,490 sf, so
  infiltration ≈ 374 cfm. The CFA is an estimate; P7 measures it, since at 300 cfm the
  answer flips near 2,500 sf.
  - A 250 cfm hood gives 335 cfm: **none required**.
  - The Sahale BKSH130 is rated 300 cfm, which gives 375 cfm: makeup ≈ 1 cfm, a 3"
    passive opening in column A (Table 501.4.2).
- **Changes decision 45:** the outcome hangs on the hood's rated cfm, so P6 picks a hood
  ≤ ~295 cfm or provides the opening. The conditional damper stays the fallback.
- Source: revisor.mn.gov/rules/1346.0501; UpCodes MN IMC 2018 §505.2.

## 2. R402.4.1.2 ACH50 limit — CLOSED

- 1322 does not amend R402.4, so the 2012 IECC limit stands: ≤ 3 ACH50 in CZ 3–8, testing
  mandatory.
- Source for the value: DOE BECP FAQ
  (https://www.energycodes.gov/technical-assistance/faqs/were-provisions-air-leakage-changed-2012-iecc-compared-2009-iecc);
  the ICC text itself was not fetched (403).
- MN's own R402.2.8 exception cites the same test at 2.6. Design 2.5 passes both.

## 3. 1309.0406 waterproofing vs damp-proofing — CLOSED

- Minn. R. 1309.0406 deletes R406.1 and requires **waterproofing** of earth-retaining walls
  around below-grade space, from the footing top to grade.
- 40-mil polymer-modified asphalt is a listed material. Laps are sealed.
- 1322.0402 subp. 2 (R402.1.1) adds two things. The waterproofing wraps the wall top from
  the interior edge, and a full-width closed-cell sill gasket satisfies that part. Exposed
  waterproofing gets a rigid cover to 6" below grade.
- Decision 34 stands; P5 adds the wall-top wrap / gasket.

## 4. R402.2.8 interior basement methods — PARTLY CLOSED, one question OPEN

- **Closed.** R402.1.1.4–.5 (1322.0402 subp. 2) list rigid interior insulation to ASTM C1289
  as a method. Its conditions:
  - in contact with the wall;
  - acoustic sealant at vertical edges, at the top and at the bottom;
  - every joint, edge and penetration sealed;
  - not pierced by frame-wall fasteners or utilities.

  TSX-8500 polyiso is C1289. ESR-1864 §4.3.1 lets it stand exposed on walls up to 4½".
- **Open (a).** R402.2.8 item a ("R-15 … and a minimum of a R-10 … on the exterior";
  interior other than ccSPF ≤ R-11) sits under the unconditioned-basement sentence.
  - The engine reads it as governing only that path, not a conditioned basement. MN's own
    R402.1.1.7 interior-batt method and NAIMA's MN summary point the same way.
  - This is an AHJ question, recorded here. If the AHJ reads item a as general, the
    interior-only design fails, and so does the plan's XPS + R-13 fallback. The compliant
    cheap path is then R-10 exterior foam with R-5 interior, or interior ccSPF.
- **Closed (b), P5.** DrJ TER 1309-03 (rev. 2026-06-09, renewal 2027-07-01) §6.6.2.1 read:
  TSX-8500 to 4.5" on walls only needs no barrier (`sources_makers.md`). No gypsum fallback.
- **Changes decision 35** by adding the sealant rules and the listing gate; the design is
  otherwise unchanged.

## 5. R806.2 1/300 reading — CLOSED (grading still 1/150 until P3)

R806.2's exception allows 1/300 when both of these hold:

1. In CZ 6–8, a Class I/II retarder is on the warm side of the ceiling.
2. 40–50% of the NFA is upper vents within 3 ft of the ridge, the rest in the bottom third.

Each enclosed rafter space is ventilated by itself (R806.1). For the Cape:

- the sloped bays carry the foil polyiso (Class I);
- the flat 8' ceiling needs a named Class I/II layer to qualify;
- the ridge share is 18 / (18 + 2 x 12.9) = 41%, inside the band. The 18 in²/LF ridge
  NFA (decision 24, "Cobra SnowCountry class") is **UNVERIFIED**, and at 15 or less the
  share drops below 40%. P3 sources it.

P3 grades both conditions per bay; until then the engine grades 1/150.

## 6. R310.1 unfinished basement — CLOSED, engine gap found

- Minn. R. 1309.0310 R310.1 requires an escape opening in **every basement**. It exempts only
  storm shelters, mechanical-only basements ≤ 200 sf, and sprinklered basements.
- `code.R310_1_storey_egress` (`checks/code/mn_residential/egress.py:41`) applies R310.1 only
  to a basement holding habitable space. That is narrower than the MN text, so the plan's
  condition ("unless that text says so") is met.
- **Changes decision 5:** the egress is required, not optional. The engine fix belongs in
  P5, and needs a catlin blast-radius check first: catlin already carries basement egress
  per #156.

## 7. 4715.2215 edition — CLOSED; the expansion-tank text is OPEN

- Part 4715.2215 is **repealed** (40 SR 71).
- The MN Plumbing Code is chapter 4714 on the 2018 UPC (4714.0050).
- The expansion tank falls under UPC 608.3, which 4714 does not amend (4714.0608 amends only
  608.5). The UPC text itself was not read online, so that half stays open. Fallback: the
  tank is provided anyway (decision 42).
- T&P discharge per 4714.0608: within 18" of the floor or to a safe place, by air gap, never
  into the heater's pan.
- Decision 42 stands; its "MN 4714.0507" basis becomes 4714.0608 + UPC 608.3.

## 8. Apron leg source — OPEN

- IRC R905.2.8.4 sends front-wall flashing to the shingle maker's printed instructions, and
  the code gives no dimension.
- OC Duration's instructions (Pub. 10014283-L) give step flashing (≥ 4 x 4 x 8 in.) but no
  apron leg.
- Secondary figures only:
  - ARMA's 2019 draft manual, a chimney apron ≥ 4" over the shingles and ≥ 12" up:
    https://www.asphaltroofing.org/wp-content/uploads/2019/09/TAC-ARMA-Residential-Asphalt-Roofing-Manual-2019-DRAFT.pdf
  - GAF R-173, 5" / 5", from a search snippet only (the PDF 403s):
    https://www.gaf.com/en-us/document-library/documents/technical-bulletins-&-notes/r-173-the-use-of-4_-x-4_-step-flashing.pdf
- **Fallback:** a house standard of ≥ 4" up and ≥ 4" onto the roof, mirroring R905.2.8.3,
  held as a `RoofingStandard` value and marked as a house standard. P3 re-asks OC or reads
  GAF's bulletin.

## 9. LVL maker rows — PARTLY CLOSED

Candidate rows (both editions are old; P3 re-reads the current guide before encoding):

- **Ridge, 12 ft span, 26 ft house** (both use the 30 ft row): 3½ x 11¼ LVL.
  - Boise Cascade VERSA-LAM 1.7 2650 Western guide (rev 07/21/2011), "Ridge Beams",
    40 psf roof snow + 15 dead, L/240 live, L/180 total:
    https://cdn.mediavalet.com/usva/boisecascade/SJhkfl5fyEqaOQGRni0Maw/91zKX_bjAk-Y4PCMmd8Rzg/Large/LVL-W2003%20W%20versa-lam%201_7e%202650%20header%20guide.pdf
  - Weyerhaeuser TJ-9000 (May 2015), "Ridge Beams" (snow), 40 + 15 (a City of Portland ME
    copy): https://parcelsfolder.portlandmaine.gov/Files/182/182%20%20a007/2015-02920%20Additions%20-%20Single%20Family/2.%20Documents/Truss%20joist%20LVL.PSL.LSL_TJ-9000.pdf
  - MN roof snow is 0.7 x 50 = 35 psf (1309.0301 fn f), inside both tables' 40 psf rows.
- **Flush floor beam, 12 ft span**:
  - Boise, 40 + 12, 28 ft row: 3½ x 14;
  - TJ-9000, 40 + 12: 3½ x 11⅞.

  Take the deeper one until the current guide is read.
- **Basement beam (floor plus a bearing wall above): OPEN.** Neither guide has a
  wall-above case. Fallback: a maker table that tabulates one (LP SolidStart, not reached);
  else an `engineered()` item hand-worked in `cape_basis.md`.

## 10. "ESR-1474 vinyl conditions" — CLOSED (wrong report)

- ESR-1474 is **Huber ZIP System wall sheathing** (reissued Oct 2026), not vinyl. Its only
  cladding condition is a code-complying or ESR-listed wall covering (§5.3).
- The vinyl conditions are in **ESR-1066** (CertainTeed, reissued May 2026):
  - 160.6 psf allowable at 16" o.c. nailed to studs (2012–2018 basis; 115.6 psf on 2021/24);
  - nails 0.120" / 0.313";
  - ≥ 3/4" into framing over wood-based sheathing, 1¼" otherwise;
  - ≥ 1/32" under the head; 1" laps; starter nailed at 8–10".
- Decision 29's ≥ 1¼" into the stud stays as a house standard: the maker's guide asks for
  it, and the ESR asks less over OSB.
- **Changes decision 29's gap:** the ESR minimum is 1/32" (it governs) and the guide's
  practice is 1/16–1/8". Use ≥ 1/32", target 1/16".

## 11. Unverified maker rows — PARTLY CLOSED (see `sources_makers.md`)

Closed:

- GLZS5BA2410A lineset: ≤ 250 ft equivalent / 200 ft linear / 80 ft rise (TP-110). The pad
  clearances are read (10/10/18/20 in.), but which side each letter means is
  **UNVERIFIED**, so grade the largest (20 in.) on every side until it is read;
- Rheem PV dimensions (19¾" x 66¼") and 150 equivalent ft of vent;
- Broan B130E65 (16⅛ x 21 in., 110 W, 119 cfm at 0.4");
- TSX-8500 R per inch: R-6.0 at 1" (ESR-1864 Table 1, the Feb 2022 copy; listing currency is
  item 4b).

Still **UNVERIFIED**, with fallbacks:

- GM9S96 vent-length table and terminal clearances: IFGC 503.8 governs; P6 reads the
  install manual.
- Rheem vent diameter and terminal clearances: IFGC 503.8 item 2.
- The furnace-coil pairing: **changes decision 41**. AMST24BU1300A is an air handler, so a
  cased coil (Goodman CHPTA) and its AHRI capacities replace it.
- The B130E65's HVI 920 cold-weather listing. Fallback: P6 confirms it in the HVI directory,
  else picks a listed ERV (R403.5.5's other path is a PE certification).

## Other findings from the reads

- **Decision 46, WH terminal.** The power-vent water heater is mechanical draft but not
  direct vent, so IFGC 503.8 item 2 sets ≥ 4 ft below or beside, or ≥ 1 ft above, any door,
  operable window or gravity inlet. That is not 12". The furnace (direct vent) takes Table
  503.8's 9"/12".
- **Decision 46, all terminals.** Both vents stay ≥ 3 ft above any forced-air inlet within
  10 ft. The ERV intake also keeps IMC 401.4: ≥ 10 ft from plumbing vents and the radon
  stack, or ≥ 3 ft below a source within 10 ft.
- **Decision 22.** The ice barrier is required by MN Table R301.2(1) ("Yes"), not only a
  house switch.
- **Decision 37.** The radon fan box must sit outside conditioned space and the basement
  (1303.2402 subp. 6): in the attic.
- **Decision 43.** The ERV may supply the furnace return or exhaust from it, not both
  (1322.0403 R403.5.9). Supply-to-return with bath/laundry pickups complies.
