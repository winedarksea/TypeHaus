# Point load on a top plate (IRC R602.3.2, R602.3.3) - hand-worked basis

**House:** catlin
**Written:** 2026-11-28, by hand from the resolved framing, before comparing with the check.
**Oracle for:** `checks/structural/point_load_on_plate.py`, reported by
`structural.point_load_on_plate`; pinned by `tests/test_point_load_on_plate.py`.
**Companions:** `notes/header_spans_r602_7.md` 5c (FO-A-STAIR's trimmer), `structural.wall_post_bearing`
(a post inside a wall), `structural.header_span` (a load over a lower header).

> Code text: 2018 IRC chapter 6 as read on UpCodes' Minnesota Residential Code 2020 viewer
> (Minn. R. 1309 adopts the 2018 IRC; MN amendments do not touch these sections). Paraphrase,
> not the text.

## 1. What the code says

| section | paraphrase |
|---|---|
| R602.3.2 | Walls take a double top plate, overlapped at corners and intersections; plate end joints at least 24" apart and need not fall on studs. |
| R602.3.2 exception | A single top plate is allowed if (1) tied at corners, intersections and in-line splices (Table R602.3.2), (2) **rafters or joists are centred over the studs within 1"**, (3) it may be omitted over a header that is tied to the adjacent walls. |
| R602.3.3 | Where joists, trusses or rafters are more than 16" o.c. and the studs below are 24" o.c., such members **bear within 5"** of the studs beneath. Exceptions: double 2x6 or double 3x4 plates; a third plate; solid blocking, stud-sized, reinforcing the double plate. |
| R602.7.5 | A header is carried at each end by one or more jack studs (Tables R602.7(1), R602.7(2)). |
| R502.10 | Floor openings take header and trimmer joists; trimmers double where the header spans over 4 ft. |

No section prescribes how a **concentrated** load (a trimmer pack, a header's jack pack) crosses a plate
off a stud. R602.7.2 sends rim-board headers under concentrated loads to "accepted engineering
practice". The check therefore grades distance only and says what it cannot read.

## 2. What the check grades

Load = a floor-opening trimmer pack lying across a wall, or the jack pack of a BEARING header whose
derived condition (`header_loads`) carries something, standing on the wall below. Support = a stud,
king, corner or vertical block in that wall. Gap = centre of the pack's footprint on the plate to the
support's centre, along the wall (a load straddling two collinear walls reads both).

| gap | plates | verdict |
|---|---|---|
| <= 1" | any | PASS, the exception's tolerance (R602.3.2 item 2) |
| <= 5" | two or more | PASS, R602.3.3's limit **read by analogy** for a pack |
| > 1" | one, and the load is a joist | FAIL, R602.3.2 exception item 2 |
| otherwise | | UNKNOWN: no prescriptive row, the plate carries it as an engineered beam |

A pack over a lower header is that header's (`structural.header_span`). The load's size is not derived:
`header_loads` says what bears, not plf.

## 3. FO-A-STAIR, by hand

`FO-A-STAIR` trimmers (2 x 1.75" LVL per side, `trimmer-FO-A-STAIR-0-0/-0-1`) at y = 67.0 and 68.75",
so the south pack spans y 66.125..69.625", centre 67.875".

| wall | support | support centre | gap | verdict |
|---|---|---|---|---|
| `W-S-E1` (x 428.75") | `king-0-r0` (WIN-S-STUDY3's north king, 64.75..66.25") | y 65.5" | 2.375" | PASS (within 5", double 2x6 plate) |
| `W-S-C1` (x 216") | `stud-001` | y 64.0" | 3.875" | PASS |

The pack stands beside the king, not on it: 1/8" of its face overlaps the king's. `notes/header_spans_r602_7.md`
5c puts about 500 lb on it. On a double 2x6 plate 2.4" off the stud that is not an engineering question;
the code simply gives no number. North pack (y 105.75..109.25", straddling `W-S-E1`/`W-S-E2` and
`W-S-C1`/`W-S-C2`): 4.5" to the nearest stud on the far wall, PASS but 1/2" under the limit.

**`FO-M-STAIR`'s south pack** (y 308 1/4 to 311 3/4, centre 310") lands 2" onto `W-B-CN`'s plate, 6"
from `stud-002` at y 304: UNKNOWN until `P-B-CN-TRIM`, a stud added at y 310 on the wall's sole (gap 0).
Until 2026-12-25 the plate was drawn 1 9/16" below the pack, so the check did not see it.
`center_beams.md` §6 has the load.

**`FO-M-ERV-OA`'s south pack** (y 398 to 401 1/2, centre 399 3/4") lands on `W-B-STR`'s plate 7 3/4"
from its nearest stud. The same 1 9/16" gap hid it; `P-B-STR-TRIM`, a stud at y 399 3/4, stands
under it (gap 0). The pack also crosses `W-B-ESS-W`'s single plate, 4 1/4" from the stud at y 404, where
1" is allowed; `P-B-ESS-TRIM` stands under it there (2026-12-28, when the battery closet's door left that wall).

## 4. The three header jack packs that landed off a stud (derived studs since 2026-11-28)

| load | on | support | gap |
|---|---|---|---|
| `D-S-SUITE` jack pack l (`W-S-C2B`, y 150.6..153") | `W-M-C1` (ends y 156") | `stud-006`, y 144" | 8.1" |
| `D-A-HALVES` jack pack l (`W-A-C1B`, station 70") | `W-S-C1` | `stud-001`, y 64" | 6.0" |
| `D-A-HALVES` jack pack r (`W-A-C1B`, station 105.7") | `W-S-C1` (ends y 108") | `stud-003`, y 96" | 9.7" |

Each lands in the last foot of a wall run, where the 16" module has run out. A stud added under the pack
settles it (centre-to-centre 0"). Since 2026-11-28 the engine derives it
(`resolve/framing/load_studs.py`): `W-M-C1` `stud-load-0` at y 152.1" and `W-S-C1` `stud-load-1` at
105.7", each under its pack. The 70" pack's bay holds `AO-S-XFER-PLANT-HI/-LO` (RO 66.75..77.25"), so
`stud-load-0` is a sister nailed to `stud-001` at 65.5": 4.5" off the pack, inside R602.3.3's 5" on the
double plate, 1/2" clear of the RO. All three PASS. Sanity of the plate carrying 500 lb unaided: plate flat-wise, two 1.5" x
5.5" plies, S = 2 x 5.5 x 1.5^2 / 6 = 4.1 in^3; 500 lb at mid-span of a 14.5" clear bay, M = P L / 4 =
1,812 in-lb, f_b = 440 psi. Compare with the NDS allowable for the plate species and grade (not tabulated
here); it is a demand, not a verdict.
