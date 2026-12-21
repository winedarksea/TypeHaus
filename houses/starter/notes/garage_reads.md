# Garage reads: codes, header, drift (decisions 171, 174)

Read 2026-12-20. "Quoted" is page text as fetched, not checked against a printed book.
Minnesota text: revisor.mn.gov Minn. R. 1309 and UpCodes' Minnesota IRC 2018.

## 1. Code text
- **R302.5.1 (MN).** Garage door to the dwelling: 1 3/8" solid wood, solid or honeycomb steel,
  or 20-minute. No self-closing sentence in the MN text; D-108's closer is the house's own.
- **R302.5.2.** Ducts in the garage: No. 26 gage steel, no openings into the garage.
- **R302.6 (MN).** 1/2" gypsum on the garage side toward the residence and its attic; 5/8" Type X
  only under a habitable room.
- **R309.1 (MN).** The MN text lists allowed surfaces (concrete, asphalt, gravel...) and, as read,
  has no slope sentence. The 1/8"/ft fall is kept from the base IRC.
- **R401.2, R403.1.** Footings bear on "undisturbed natural soils or engineered fill".
- **R506.2.1.** Fill "shall not exceed 24 inches for clean sand or gravel and 8 inches for earth",
  "except where approved". R506.2.3 exception 1: no vapour retarder under a garage.
- **R903.2.1 (MN).** A kick-out where the eave of a sloped roof meets a vertical sidewall, at
  least 2 1/2" long. R905.2.8.3: step flashing 4" x 4", its leg under the siding.
- **Not read:** R317.1, R609.4, the CS-PF row of Table R602.10.5, the NEC garage sections beyond
  a secondary read of 210.8(A)(2).

## 2. Fill under the slab
SL-G-FLOOR stands over EX-HOUSE's refilled over-dig near the house: 94" at the wall. Earth stops
at 8", so the refill inside the frost walls (24' x 22') is #57 stone in 8" lifts: 37.9 cy. Past
24" the building official approves it. `BackfillZone.approval` stays empty until that is in hand,
so `code.R506_2_1_slab_fill` stays UNKNOWN.

## 3. Overhead-door headers
Boise Cascade VERSA-LAM 1.7 2650 Eastern Header Guide (06/2009, rev 07/21/2011) p.7, "Garage Door
and Other Roof Headers", 40 psf snow (115%) + 15 dead, 9'-3" clear, 36'-0" structure width: 3 1/2"
x 8 5/8" on two trimmers (3" bearing), L/240 and L/180, 2' overhang, dry, uniform load; two 1 3/4"
plies allowed, p.22 nailing 2 rows 16d @ 12". The plan carries 2-ply 11 7/8".
- Row's own load: (40 + 15) x (18' + 2') = **1,100 plf**.
- D-G1, the door nearer the house: 11' tributary. Dead 15 x 11 = 165. Snow 42 x 11 = 462. Drift
  (§4) mean 21 psf over the opening x 11 = 231. **858 plf**, 0.78.
- With the 2' overhang on the demand too: (15 + 42 + 21) x 13 = 1,014 plf, still under.
- D-G2, clear of the drift: 627 plf.

## 4. Step drift off the house (oracle for `resolve/step_drift.py`)
ASCE 7-16 §7.7.1. The primary text was not available. The height formula, density and w = 4 h_d
are read from FEMA's roof snowdrift guide (Aug 2019), which cites it. The 25' least fetch, the 0.75
windward share, the 30 pcf cap, the h_d > h_c width and the h_c/h_b < 0.2 exemption are recalled,
not read; none governs here.
- p_g = 50. Garage p_f = 0.7 x 1.2 x 50 = 42 psf. Density 0.13 x 50 + 14 = 20.5 pcf. h_b = 2.05'.
- Leeward fetch: RF-MAIN's 38.0' (36' + two 12" rakes).
  h_d = 0.43 x 38^(1/3) x 60^(1/4) - 1.5 = 0.43 x 3.362 x 2.783 - 1.5 = **2.52'**.
- Windward: 25' fetch, 0.75 x (0.43 x 2.924 x 2.783 - 1.5) = 1.50'. Leeward governs.
- h_c is over 9', so h_d stands. Peak 2.52 x 20.5 = **51.7 psf** at the wall, zero at
  4 x 2.52 = **10.1'**. It adds to the balanced 42 psf.
- The trusses run square to the house wall's slope line, so each carries its own drift ordinate;
  S-001 prints them for the supplier.
