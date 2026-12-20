# Retired Cape: oracle only

**House:** the 1½-storey Cape the starter was until decision 167 (git history holds its plan).
**Kept for:** `engineering/ridge_post.py` and `engineering/girder_footing.py` name this §3 as
their oracle (`oracled_by`), and `tests/test_ridge_post_calcs.py` pins it. The two-storey
starter's numbers are in `starter_basis.md`; nothing here describes the current house.

Datums (Cape `manifest.py`): basement slab top −105.375", main joist top 0, upper joist top
109.75". Walls 26' × 36' to the outside stud face.

## 3. Ridge, posts and load path

Each ridge segment carries half of each rafter's span. That is ~6.4' a side between the plate
and the beam, read as **13'** of roof.

- **Snow.** Minn. R. 1309.0301 fn: 0.7 × Pg 50 = 35 psf. No Cs slope reduction is taken (at
  45° it would be 0.625).
- **Dead load, per sloped sf:**
  - shingles 2.5, ⅝ OSB 2.0, underlayment 0.2;
  - 2x12 @16" 2.9, R-38C 0.8, 2½" polyiso 0.4;
  - strapping 0.3, ½" gypsum 2.2.

  That totals ≈ **11.3 psf sloped = 16.0 psf horizontal** (× √2).
- **Beam self-weight.** 2-ply 1¾ × 11⅞ LVL ≈ 12 plf.

w = 13 × (35 + 16.0) + 12 = **675 plf**. The roof.py comment uses 650 plf, taking 15 psf as
horizontal.

| Segment | Span read | TJ-9000 p.14 capacity | Hand w | Ratio |
|---|---|---|---|---|
| BM-RIDGE-W, -E | 133¼" c/c (12' row) | 1,128 plf | 675 | 0.60 |
| BM-RIDGE-C | 160" c/c (14' row) | 734 plf (L/240) | 675 | **0.92** |

**Basis, resolved 2026-12-19.** The assembly's layers are thicknesses measured square to the
slope, so its weight is per *sloped* sf: 11.3 psf, 16.0 psf in plan. A flat 15 psf read per
sloped sf (743 plf, 1.01) is not this roof. The demand is derived, not authored:
`structural.ridge_published_span` takes D 15 + S 35 psf over 14.33' of plan to the eave tails,
**717 plf**, BM-RIDGE-C at **0.98** of 734. That bounds the hand's 675: the extra 1.33' of
tributary outweighs the 1 psf of dead load and the 12 plf of beam. The roof.py comment's 650 is
gone. No member change.

### Post loads at 675 plf (simple spans)

- **PO-RIDGE-W and -E:** 675 × (133.25/2 + 2.75)/12 = **3.90 k**. Add the 12" rake ladder if
  the ridge cantilevers to carry it: +0.7 k.
- **PO-RIDGE-CW and -CE:** 675 × (133.25/2 + 160/2)/12 = **8.25 k**.

The post species and grade are not authored. For a 6x6 DF-L No. 2 P&T (NDS: Fc 700, Emin
470 ksi), unbraced over its 158.9" (deck 110.5" to beam soffit 269.4"):

- le/d = 28.9, FcE = 0.822 × 470,000 / 28.9² = 463 psi;
- Fc* = 700 × 1.15 = 805 psi, Cp = 0.484;
- P' = 390 psi × 30.25 in² = **11.8 k**, ratio 0.70.

A grade with Fc ≤ ~500 psi fails. The posts now name it: `assembly="POST_DFL_NO2"` (6x6 DF-L
No. 2 P&T, dry). **Engine:** `ridge_post/PO-RIDGE-CW` and `-CE` (NDS §3.7.1, Table 4D) grade
**8,849 lb** (717 plf × (11.10 + 13.33)/2 + 91 lb of post) against **11,790 lb**, **0.75**;
the end posts 4,071 lb, 0.35. A post with no grade is INCOMPLETE.

### Path

1. PO-RIDGE-CW at x = 136" lands on the W-110/W-111 junction. PO-RIDGE-CE at x = 296" lands
   on W-112/W-113. Both need squash blocks in FS-UPPER.
2. Down to FS-MAIN, then BM-MAIN (3-ply LVL), which sits on W-B-STR-S (x 136 → 304⅜").
3. FT-B-STR-S, 24" × 10".
4. The end posts ride the gable walls into W-104 and W-102 and the perimeter pours.

### FT-B-STR-S, by hand

- Line load on the bearing line:
  - main floor 13' × (40 + 10) = 650 plf;
  - upper floor 13' × (30 + 10) = 520 plf;
  - walls ≈ 100 plf;
  - total 1,270 plf.
- Over the wall's 14.03': 17.8 k.
- Two posts: 16.5 k.
- BM-MAIN's outer spans: 1,270 × (11.08 + 10.38)/2 = 13.6 k.
- Σ ≈ **47.9 k** over 28.1 sf = **1,705 psf** average.

That passes 2,000 psf and fails IRC Table R401.4.1's 1,500 psf for CL/ML. The x = 136" end
takes ~15.6 k (post + west span) at the wall's open end.

**Resolved 2026-12-19.** With no soils report the site states `soil_class="ML"`, R401.4.1's
1,500 psf row (R404 keeps its 45 psf/ft column). The perimeter strips still pass Table
R403.1(1) (20" against 19"). FT-B-STR-S is now **40" × 18"** (18" keeps the plain strip's
projection, 17¼", under T). Its hand load is 47.9 k + 10.5 k of footing = 58.4 k over 46.8 sf =
**1,248 psf**. `structural.footing_size` now hands a strip a girder bears on to
`girder_footing/FT-B-STR-S`. That record is a bound: both floors at 40 + 10 psf over 13', and
BM-MAIN's outer spans at 5/8 (continuous over the wall). It reads **67.3 k, 1,439 psf, 0.96**.
FT-B-STR-N, which carries no girder, is read on Table R403.1(1) and widened to 20" × 9".
BM-MAIN itself is still graded by no check.
