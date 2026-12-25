# Roof loads by ground snow: hand sums

`resolve/roof_snow.roof_load`, checked by `test_roof_loads_by_ground_snow.py`.

Total = max(0.7 × p_g, 20) + 15 psf of plan. 0.7 p_g is ASCE 7-16 eq. 7.3-1 with
C_e = I_s = 1.0 and, in this table, C_t = 1.0; 20 psf is IRC R301.6's roof live load; 15 psf is the dead load.
ASCE 7-16 §7.3's low-slope minimum is not applied: the repository does not hold its text.

An unheated roof has C_t = 1.2 (Table 7.3-2, as `roof_snow.SNOW_CT_UNHEATED` holds it): at 60 psf
that is 0.7 × 1.2 × 60 + 15 = 65.4 psf, not 57; at 25 psf the snow is 21, over the 20 psf roof
live load, so 36. At 50 psf the read still takes C_t = 1.0 for every roof, 50 psf and not 57: the
owner has yet to rule on it (decision #228). The rafter table is read at C_t × p_g: 25 psf reads as
30, and 45 psf as 54, past the 50 psf column, so UNKNOWN.
7 ft of such a roof puts on a header, in snow alone: 25 psf 147 plf; 45 psf 264.6; 60 psf 352.8.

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

**Header.** In the same box's bearing wall, 7 ft of roof to the ridge, nothing above.
25 psf: D 15 × 7 = 105, L_r 20 × 7 = 140, total 245 plf.
60 psf: D 105, S 42 × 7 = 294, total 399 plf.
