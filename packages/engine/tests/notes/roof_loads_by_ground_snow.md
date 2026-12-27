# Roof loads by ground snow: hand sums

`resolve/roof_snow.roof_load`, checked by `test_roof_loads_by_ground_snow.py`.

Total = max(0.7 × p_g, 20) + 15 psf of plan. 0.7 p_g is ASCE 7-16 eq. 7.3-1 with
C_e = C_t = I_s = 1.0; 20 psf is IRC R301.6's roof live load; 15 psf is the dead load.
ASCE 7-16 §7.3's low-slope minimum is not applied: the repository does not hold its text.

C_t is 1.0 over unheated space too. IRC 2018 Tables R602.7(1) and R802.4.1(3) to (8) are entered at
the ground snow alone and say nothing of heated or unheated space (read on up.codes 2026-12-25), and
the owner holds these reads to the prescriptive code. The engineered calculations count
ASCE 7-16 Table 7.3-2's 1.2.

| p_g | 0.7 p_g | variable | total |
|---|---|---|---|
| 25 | 17.5 | 20 (roof live) | 35 |
| 50 | 35 | 35 | 50 |
| 60 | 42 | 42 | 57 |

**Rafter.** 2x10 SPF No. 2 at 16 in, 7 ft from the wall's axis to the ridge, and half the 5 1/2 in
wall outside it: 7 + 2.75/12 = 7.2 ft horizontal between supports. The 1 ft tail spans nothing. Table R802.4.1's 50 psf column allows 14.1 ft.
25 psf: 35 × 16/12 = 46.7 plf; the 50 psf column covers it, 7.2 < 14.1, passes.
60 psf: 57 × 16/12 = 76.0 plf; past the 50 psf column, the only one held, so UNKNOWN.
A rafter past the limit at 25 psf is also UNKNOWN: a lighter column would allow more.

**Ridge post.** 6x6 DF-L No. 2, 118.82 in, one 10 ft beam, roof 10 ft deep to the tails, so
5 ft of tributary and 5 ft of beam. Own weight 600 kg/m³ = 37.46 pcf × 30.25/144 ft² ×
9.90 ft = 78 lb.
25 psf: 35 × 5 × 5 + 78 = 953 lb. 60 psf: 57 × 5 × 5 + 78 = 1,503 lb.

**Header.** In the same box's bearing wall, nothing above: the roof spans 14 ft wall to wall and runs 1 ft
past. By moments about the far wall, 7 + 1 + 1²/28 = 8.036 ft.
25 psf: D 15 × 8.036 = 120.5, L_r 20 × 8.036 = 160.7, total 281 plf.
60 psf: D 120.5, S 42 × 8.036 = 337.5, total 458 plf.
