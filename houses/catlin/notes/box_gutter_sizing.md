# House eave gutter: 6 in black K-style, TR-RF-GUTTER-E/W

**Structures:** `TR-RF-GUTTER-E`/`-W`, aprons `TR-RF-GAPRON-E`/`-W`, leaders `TR-RF-LEADER-E`/`-W`,
roof `RF-HOUSE` (6:12, ridge N-S at x = 18'). Replaces the Metal Sales PBR 5 x 4 box gutter
(owner, 2026-12-26: practical, cheap, black, takes a leaf guard). The file name is kept.
**Oracle for:** `tests/test_gutter_sizing.py` (sections 2-5). **Read date for every URL: 2026-12-26.**

## 1. The parts

- Gutter: 6 in seamless aluminium K-style, factory black, .032 in, rolled on site in one piece a side.
  Profile (DMI, https://dmimetals.com/product/kstylegutter/): top B = 6, back C = 5, front A = 4-1/2,
  bottom D = 3-7/8 in. The ogee between them is drawn, not published.
- End caps sealed and riveted; one 3 x 4 outlet tube at the north end.
- Leader: 3 x 4 in corrugated aluminium, black, 3 in across the floor, with a 3 x 4 to 4 in round
  adapter into the PVC riser.
- Gutter apron: 24 ga PVDF steel from the eave's own coil (section 6).
- Hangers: aluminium hidden hanger with a 316 stainless screw, **12 in o.c.** (section 5).
- Guard (optional): section 7.

## 2. Rain and area

- **7.54 in/hr** (7.536): St Paul 10-yr 5-min, 0.628 in x 12, NOAA Atlas 14 Vol. 8 point query
  (lat 44.9537, lon -93.0900),
  https://hdsc.nws.noaa.gov/cgi-bin/new/cgi_readH5.py?lat=44.9537&lon=-93.0900&type=pf&data=depth&units=english&series=pds
  (read 2026-10-27). Cross-checks: 100-yr 1-hr 3.55, 25-yr 5-min 9.18, 100-yr 5-min 11.88.
- Area per side (`resolve/roof_catchment.py`): 18.604 x 37.125 = **690.68 sf plan**. Slope factor at
  6:12, sqrt(1 + 0.5^2) = 1.118: **772.2 sf design**. One leader per side, **L = 37.125 ft**.

## 3. Capacity

SMACNA level-gutter method (NIST chart), as printed by Metal Sales PGI-16
(`notes/sources/metal-sales-general-information.pdf`):
**W = 0.0106 M^(-4/7) L^(3/28) (IA)^(5/14)**, W ft, M = depth/width.

The method is for rectangles. The K section is read as the largest rectangle inside its published
dimensions, **3-7/8 wide x 4-1/2 deep** (M = 1.161); the ogee only adds room, so this is low.

| Case | I | A (sf) | W req (in) | against 3.875 |
|---|---|---|---|---|
| **10-yr 5-min, sloped (design)** | 7.536 | 772.2 | **3.80** | **PASS**, 0.07 |
| 10-yr 5-min, plan | 7.536 | 690.68 | 3.66 | PASS |
| 100-yr 1-hr, sloped | 3.55 | 772.2 | 2.91 | PASS |
| 25-yr 5-min, sloped | 9.18 | 772.2 | 4.08 | over |
| 10-yr 90% upper band, sloped | 9.73 | 772.2 | 4.17 | over |
| 100-yr 5-min, plan | 11.88 | 690.68 | 4.30 | over |

**Verdict: PASS on the design storm.** The margin is small on this low reading of the section; the
heavier storms are cross-checks, and a full gutter spills over the front lip, away from the wall.

## 4. Leader and outlet

Metal Sales PGI-18, one leader serves 1200 a / I sf: 3 x 4 = 12 sq in serves 1200 x 12 / 7.536 =
**1,911 sf** >= 772.2: PASS (1,212 sf at 11.88: PASS). PGI-15, downspout no wider than the bottom:
3 in across a 3-7/8 floor: PASS. PGI-19, 50 ft of gutter to a leader at most: 37.1 ft: PASS.

## 5. Position, hangers, movement

- **Snow.** Berger catalogue appendix p. 155-158,
  https://www.bergerbp.com/wp-content/uploads/2022/07/bbp_catalog_1-18_screenres.pdf : at 6:12 to
  8:12 the gutter stands **1/2 in below the extended roof line**. The line is the field pan's weather
  face carried out, z = 0.72 - u/2 (u out from the cladding face, z above the deck plane at the edge).
  At the lip (u = 6.06) it is -2.31, so the **lip top is -2.81**, the back top -2.31, the floor -7.31.
  Sliding snow passes over. No snow guard is added for the gutter.
- **Hanger spacing.** Same source: 36 in o.c. at most, 18 in where ice and snow lie long. Set at
  **12 in**, which lands every hanger on a PBR rib (12 in module).
- **Hanger load, by hand.** Full of ice the section is about 26 sq in x 57 pcf = 10 plf, plus metal;
  design **25 plf**, so **25 lb a hanger**. The screw sits 1-1/4 in below the back top, 3.75 in above
  the back's foot: tension = 25 x 3 / 3.75 = **20 lb**, shear 25 lb. #12 (0.216 in) with 1 in of
  thread in the G 0.42 girt, NDS 12.2.2, 2850 G^2 D = 108 lb/in, x 0.7 wet = **76 lb** > 20.
- **No tested hanger rating was found** that names its test. Retail claims of 250 lb and up could
  not be verified and are not relied on. The order asks for the maker's sheet.
- **Screw:** 316 stainless (the girt is treated), bonded EPDM washer, through back, rib and into the
  2x6 gutter girt (`notes/eave_gutter_girt.md`), about 3 in long. A solid block inside the rib keeps
  the screw from bending across the 1-1/4 in hollow.
- **Splices:** none. If a piece must be joined, lap 1 in with the flow, seal, rivet at 1 in (Berger p. 158).
- **Thermal movement:** aluminium 13.1e-6 /F (3105, 23.6 um/m-K) x 446 in x 150 F = **0.88 in**. Under
  PGI-19's 50 ft, so no expansion joint. Leave 1 in clear beyond each end cap.
- **Fall:** set level to 1/4 in down toward the north outlet, never back. Berger asks 1/16 in/ft, or a
  second leader if level; the SMACNA method above is a level-gutter method and passes with one.

## 6. Eave lap and isolation

The kick of the Extended Eave ends 1.0 in above the back top, so a **gutter apron** carries the wall
line down into the trough: 24 ga steel, 2-1/4 in up behind the eave face (laps its foot 0.78 in), 1/4 in out,
1/2 in down inside the back.

- Pan drip (u = 1.48) and the kick tip (u = 0.47) fall inside the trough.
- **Aluminium never touches the steel eave or apron:** the apron stands about 1/4 in off the gutter
  back. Where its drip rests on a hanger saddle, put a butyl tape patch on the saddle first.
- **Back against the steel wall panel:** both faces factory painted, plus a butyl or EPDM patch at
  each rib crest and the washer under each screw head. File no cut edge against the other metal.
- **Order:** eave trim with the apron behind it, strip-in, pan; then hang the gutter up behind the
  apron's drip.

## 7. Leaf guard (optional), snow and cleaning

One stock black perforated aluminium guard: K-style aluminium gutter guard, 6 in, black, 4 ft
lengths, https://www.guttersupply.com/p/k-style-aluminum-gutter-guard ($9.72-13.08 a length listed
across sizes and finishes; the 6 in black price was not shown). Riveted or screwed to the front lip,
resting on the hangers. It stays below the roof line, so snow still passes. It is not a capacity
device: holes ice over in thaws. Each autumn and spring brush it off from a ladder or a pole; lift a
length to flush the trough and test the outlet. Delete the line to leave the gutter open.

## 8. Open

1. No tested hanger rating (section 5).
2. SMACNA's manual is not in hand; the method is read from Metal Sales PGI-16, and the equivalent
   rectangle is this note's low reading.
3. Code basis (IPC 1106 / Minn. R. ch. 4714) not verified.
4. The strip-in's width stays PROVISIONAL; it is the eave's, not the gutter's.

## Sources

- Metal Sales, *General Information*, PGI-15 to PGI-19: `notes/sources/metal-sales-general-information.pdf`.
- DMI K-style profile table and Berger catalogue, URLs above.
- Model: `params/roof_trim.py`, `library/trim/kstyle.py`, `resolve/roof_catchment.py`.
