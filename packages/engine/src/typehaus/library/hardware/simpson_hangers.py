"""Joist, stringer and concrete face-mount hangers, and the ridge strap.

Split out of the former ``library/hardware.py``; see the package docstring.
"""

from __future__ import annotations

from typehaus.hardware.catalog import (
    EXPOSURE_DRY,
    EXPOSURE_TREATED,
    ROLE_FACE_MOUNT_JOIST_HANGER,
    ROLE_FLOOR_TRUSS_HANGER,
    ROLE_IJOIST_FACE_MOUNT_HANGER,
    ROLE_RIDGE_TIE_STRAP,
    ROLE_SCL_FACE_MOUNT_HANGER,
    ROLE_SLOPED_JOIST_HANGER,
    ROLE_STAIR_STRINGER_CONNECTOR,
    AllowableLoads,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON

LSSR_SLOPED_HANGER = StructuralHardware(
    tag="simpson-lssr-adjustable-slope-hanger",
    name="LSSR2.37Z field-adjustable slope/skew hanger",
    role=ROLE_SLOPED_JOIST_HANGER,
    manufacturer=_SIMPSON,
    model="LSSR2.37Z",
    fits_nominal=("11.875 TJI 230",),
    source="Simpson Strong-Tie LSSR adjustable slope/skew joist and rafter hanger "
           "(strongtie.com/lssr) — the hanger published for a raked member framing into "
           "the face of a ridge beam; LSSR2.37Z is the 2-5/16\" joist row, W 2-3/8\", 18 ga "
           "ZMAX (C-C-2026 p. 178)",
    allowable=AllowableLoads(
        uplift_lb=510.0,
        download_lb=1090.0,
        load_duration_factor=1.0,
        species="The HEADER is a 2-ply 1.75x16 LVL, which ER-280 §3.2.2 puts in the DF/SP "
                "column (\"minimum equivalent specific gravity of 0.50 for engineered "
                "lumber\") and TJ-4000 p. 15's Support Requirements assume outright. The "
                "carried member is an 11-7/8\" TJI 230, not sawn lumber, and that is why "
                "the download below is TJ-4000's and not the catalog's: on an I-joist the "
                "governing number is the JOIST BEARING capacity, not the hanger's steel",
        fasteners="(14) 0.148\" x 1-1/2\" into the header (C-C-2026 p. 178 sloped-only, "
                  "DF/SP, roof/snow: 1,175 lbf, over the 1,090 joist cap; the 2-1/2\" row is "
                  "1,565 and TJ-4000 p. 15 prints 10d x 3\", which cross an opposing "
                  "hanger's in a 3-1/2\" ridge) and (12) 10d 0.148\" x 1-1/2\" into the "
                  "joist (TJ-4000 p. 15). Web stiffeners are "
                  "REQUIRED with this hanger — 4\" wide, (4) 0.148\" nails each side — and "
                  "beveled rather than square wherever the joist slope exceeds 1/4:12",
        citation="Weyerhaeuser TJ-4000 Specifier's Guide, Jul 2025, p. 15 \"Variable Slope "
                 "Seat Joist Hanger\" — TJI 230 / LSSR2.37Z, **Sloped Only 1,090 lbf** "
                 "(Sloped and Skewed 1,060). Its general note is the reason this record "
                 "carries that number and not C-C's larger one: \"Hanger capacities shown "
                 "are either joist bearing capacity or hanger capacity — whichever is "
                 "less.\" At 100% duration; p. 16 footnote 1 permits +15% for snow roofs "
                 "(1,254 lbf) and +25% for non-snow. Uplift 510 lbf is C-C-2026 p. 178, "
                 "identical in the skewed row. ER-280 Table 11 note 4 bounds the whole "
                 "table at +/-45 degrees of slope AND skew with **no angle multiplier "
                 "inside that range** — the 0.85 above 45 degrees belongs to the LRUZ, and "
                 "CSG-TJUS25 p. 3's sloped-joist reductions belong to ITS/IUS/MIT/MIU/BA/"
                 "HB/WP/HU, hangers with no sloped seat. 6:12 is 26.57 degrees",
    ),
)

LSCZ_STRINGER_CONNECTOR = StructuralHardware(
    tag="simpson-lscz-adjustable-stringer-connector",
    name="LSCZ adjustable stair-stringer connector (ZMAX)",
    role=ROLE_STAIR_STRINGER_CONNECTOR,
    manufacturer=_SIMPSON,
    model="LSCZ",
    complete_model=True,
    source="Simpson Strong-Tie LSC adjustable stringer connector, 18 ga, field-slopeable to "
           "any common stringer pitch; LSCZ is the ZMAX finish (strongtie.com/lsc)",
    # The STANDARD row: footnote 4 puts an LSC at the end of a rim over support framing
    # there, and a stringer head at a header's end over its post is that case.
    allowable=AllowableLoads(
        download_lb=650.0,
        load_duration_factor=1.0,
        species="SPF/HF stringer; DF/SP is 755 lbf on the same row",
        fasteners="(8) 0.148\" x 1-1/2\" into the rim board, (8) 0.148\" x 1-1/2\" into the "
                  "stringer wide face, (1) 0.148\" x 1-1/2\" into the stringer narrow face "
                  "(second-to-last hole)",
        citation="Simpson Strong-Tie C-C-2026 p. 321 (the C-C-2024 p. 309 row unchanged), "
                 "LSCZ/LSCSS, Standard installation, SPF/HF Floor (100) 650 lbf. No uplift or "
                 "lateral is published for the part",
    ),
)

LSTA24_RIDGE_STRAP = StructuralHardware(
    tag="simpson-lsta24-ridge-tie-strap",
    name="LSTA24 twist-free strap tie, rafter to rafter over the ridge",
    role=ROLE_RIDGE_TIE_STRAP,
    manufacturer=_SIMPSON,
    model="LSTA24",
    source="Weyerhaeuser TJI roof detail H5S (sloped hanger at a ridge beam, required for "
           "slopes over 3:12) — \"LSTA24 (Simpson or USP) strap with twelve 10d "
           "(0.148\" x 1-1/2\") nails\", 2-3/8\" minimum end distance; APA EWS D710 detail "
           "10c calls for the same strap from 1/4:12 to 12:12. The sloped hanger carries the "
           "rafter's weight into the beam; this carries its tension across the peak.",
    # ** THE FULL 18 NAILS, OR THIS NUMBER IS NOT THE PART'S. ** Table 3's row is tabulated
    # through 18-10d, nine into each member (footnote 1), and the detail that specifies this
    # strap over a ridge names only twelve. Twelve nails is a DIFFERENT connection; the
    # tabulated 1,235 lbf is the STEEL value (footnote 5) and the nail group behind it is
    # what has to be installed for the steel to be what governs.
    allowable=AllowableLoads(
        uplift_lb=1235.0,
        load_duration_factor=1.6,
        species="wood of assigned or equivalent SG >= 0.50 (Table 3 footnote 2) — southern "
                "pine and DF-L qualify; SPF (0.42) does not, and nothing here lands in it",
        fasteners="18 - 10d x 2-1/2 in common nails, 9 into each member (Table 3 footnote 1)",
        citation=("ICC-ES ESR-2105 (Simpson Strong-Tie straps), reissued January 2026, "
                  "Table 3, LSTA24 row — read 2026-09-22: 20 ga, 24 in, allowable TENSION "
                  "1,235 lbf. Footnote 5: the value is governed by STEEL strength and "
                  "carries neither the one-third stress increase nor C_D, so the C_D 1.6 "
                  "recorded here is the table's column heading and not an increase applied "
                  "to this row. Footnote 4's connection strength (18 nails x the NDS yield "
                  "mode value) is higher, which is why the steel governs. This is an "
                  "AXIAL tension rating; it does not rate transverse shear of the strap"),
    ),
)

LUS_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-lus-face-mount-hanger",
    name="LUS face-mount joist hanger",
    role=ROLE_FACE_MOUNT_JOIST_HANGER,
    manufacturer=_SIMPSON,
    model="LUS",
    exposure=EXPOSURE_DRY,
    source="Simpson Strong-Tie LUS/LUS2 face-mount joist hanger family "
           "(strongtie.com/lus) — level joist into the face of a wood carrier",
)
LUSZ_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-lusz-face-mount-hanger",
    name="LUS ZMAX face-mount joist hanger",
    role=ROLE_FACE_MOUNT_JOIST_HANGER,
    exposure=EXPOSURE_TREATED,
    manufacturer=_SIMPSON,
    model="LUSZ",
    source="Simpson Strong-Tie LUS in ZMAX (G185), e.g. LUS28Z (strongtie.com/lus) — the "
           "LUS above where the carrier is preservative-treated, per IRC R317.3.1 and "
           "Simpson's own treated-wood guidance; same stamping and allowables",
)

#: Level I-joist face-mount, the family a series with no sized row below bills as.
IUS_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-ius-ijoist-face-mount-hanger",
    name="IUS face-mount I-joist hanger",
    role=ROLE_IJOIST_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="IUS",
    source="Simpson Strong-Tie IUS face-mount I-joist hanger (strongtie.com/ius) — "
           "nailless-seat hanger for a level I-joist into the face of a wood carrier; "
           "IUS2.37/11.88 is published for a 2-5/16\" (TJI 230/360) joist flange",
)

#: The sized IUS row for an 11-7/8" TJI 230 (2-5/16" flange), derived or authored.
IUS237_TJI230_HANGER = StructuralHardware(
    tag="simpson-ius2-37-11-88-ijoist-hanger",
    name="IUS2.37/11.88 face-mount I-joist hanger",
    role=ROLE_IJOIST_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="IUS2.37/11.88",
    fits_nominal=("11.875 TJI 230",),
    source="Simpson Strong-Tie IUS face-mount I-joist hanger (strongtie.com/ius), 18 ga, "
           "W 2-7/16\" H 11-7/8\" B 2\", for a 2-5/16\" x 11-7/8\" I-joist",
    allowable=AllowableLoads(
        uplift_lb=70.0, download_lb=1185.0, load_duration_factor=1.0,
        species="DF/SP header column: the headers are LVL, SG 0.50 (ER-280 §3.2.2)",
        fasteners="(10) 0.148\" x 3\" into the header face; none into the joist",
        citation="Simpson Strong-Tie C-C-2026 p. 159, Face-Mount Hangers — I-Joists, row "
                 "2 5/16 x 11 7/8, IUS2.37/11.88: uplift (160) 70, DF/SP floor (100) 1,185, "
                 "snow 1,345, roof 1,455; SPF/HF 1,020/1,160/1,250. p. 164 note 6: "
                 "downloads are at a 750 psi joist-bearing capacity"),
)

#: The same family for a solid 3-1/2" x 11-7/8" block or beam. Face nails only, so it suits a
#: packed-out I-joist web. Authored by name; no profile selects it.
IUS356_SCL_HANGER = StructuralHardware(
    tag="simpson-ius3-56-11-88-hanger",
    name="IUS3.56/11.88 face-mount hanger, 3-1/2\" x 11-7/8\"",
    role=ROLE_IJOIST_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="IUS3.56/11.88",
    source="Simpson Strong-Tie IUS face-mount hanger (strongtie.com/ius), 18 ga, "
           "W 3-5/8\" H 11-7/8\" B 2\"",
    allowable=AllowableLoads(
        uplift_lb=70.0, download_lb=1220.0, load_duration_factor=1.0,
        species="SPF/HF header column (DF/SP 1,420)",
        fasteners="(12) 0.148\" x 3\" into the header face; none into the joist",
        citation="Simpson Strong-Tie face-mount hanger tables, I-joists/glulam/SCL, row "
                 "3 1/2 x 11 7/8, IUS3.56/11.88: uplift (160) 70, SPF/HF floor (100) 1,220"),
)

#: A 2-ply 1 3/4" x 11 7/8" LVL opening header into its trimmer pack.
HHUS410_SCL_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-hhus410-scl-face-mount-hanger",
    name="HHUS410 face-mount hanger, 2-ply 1-3/4\" LVL",
    role=ROLE_SCL_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="HHUS410",
    exposure=EXPOSURE_DRY,
    fits_nominal=("2-1.75x11.875 LVL",),
    source="Simpson Strong-Tie HHUS face-mount hanger (strongtie.com/hhus) — HHUS410 for a "
           "3-1/2\" wide structural-composite-lumber member, W 3-5/8\" H 9\" B 3\"",
    allowable=AllowableLoads(
        uplift_lb=3565.0, download_lb=4845.0, load_duration_factor=1.0,
        species="Download: SPF/HF header column (DF/SP is 5,635, which an all-LVL joint at SG "
                "0.50 may use). Uplift: the DF/SP column, the only one read",
        fasteners="(30) 0.162\" x 3-1/2\" into the header face, (10) into the joist",
        citation="Simpson Strong-Tie face-mount hanger tables, I-joists/glulam/SCL, row "
                 "3 1/2 x 11 7/8, HHUS410: uplift (160) 3,565, DF/SP floor (100) 5,635, "
                 "SPF/HF floor 4,845"),
)

#: The same LVL where the carrying face has no room past the seat: flanges turned in.
HUCQ410_SCL_CONCEALED_HANGER = StructuralHardware(
    tag="simpson-hucq410-scl-concealed-hanger",
    name="HUCQ410-SDS concealed-flange hanger, 2-ply 1-3/4\" LVL",
    role=ROLE_IJOIST_FACE_MOUNT_HANGER,
    manufacturer=_SIMPSON,
    model="HUCQ410-SDS",
    exposure=EXPOSURE_DRY,
    source="Simpson Strong-Tie HUCQ concealed-flange hanger, 14 ga, W 3-9/16\" H 9\" B 3\"; "
           "ships with its SDS screws",
    allowable=AllowableLoads(
        uplift_lb=0.72 * 2265.0, download_lb=3240.0, load_duration_factor=1.0,
        species="SPF/HF header column (DF/SP floor is 4,500)",
        fasteners="(12) 1/4\" x 2-1/2\" SDS into the header face, (6) into the joist",
        citation="Simpson Strong-Tie C-C-2026 p.160, Face-Mount Hangers - I-Joists, Glulam and "
                 "SCL, read 2026-12-26, HUCQ410-SDS: uplift (160) DF/SP 2,265, x 0.72 for SPF/HF "
                 "with screws (p.164 fn. 2); floor 4,500 DF/SP, 3,240 SPF/HF"),
)

#: Level open-web floor truss: THA422's 4" seat takes FS-S-WEST's flat 2x4 chord (3.5" x
#: 1.5"), which the IUS, cut for an I-joist flange, does not. No table row read yet.
THA_FLOOR_TRUSS_HANGER = StructuralHardware(
    tag="simpson-tha422-floor-truss-hanger",
    name="THA422 top-flange floor truss hanger",
    role=ROLE_FLOOR_TRUSS_HANGER,
    manufacturer=_SIMPSON,
    model="THA422",
    source="Simpson Strong-Tie THA top-flange truss hanger (strongtie.com/tha) — THA422 is "
           "published for a 4\" wide, 2\" (nominal) thick wood floor-truss chord",
)

#: ** THE PAGE THAT CLOSED THE HURRICANE TIES' SPECIES GAP (2026-09-14). ** Two records in
#: this file said for weeks that "ESR-2613 publishes no SPF column for the hurricane ties,
#: so there is no honest SPF number to record". The first half is TRUE and still is — the
#: report reissued June 2026 governs species globally in §3.2.2 ("assigned minimum specific
#: gravity of 0.50"), with named exceptions only for the SPH (Table 5) and the SSP/DSP
#: (Table 7), and Table 1 has no species columns at all. The second half was FALSE: Simpson's
#: own CATALOG goes past the report and splits the H/TSP table by species, and the SPF/HF
#: column is right there.
#:
#: So the gap was never in the data, it was in which document had been read. Both records now
#: carry the catalog value for the framing they actually land in, and the ESR value stays
#: named beside it as the DF/SP figure — which is what the parts bedded in southern pine
#: (H2.5AZ, H2.5ASS) correctly use.
_C_C_H_TIES = (
    "Simpson Strong-Tie Wood Construction Connectors catalog C-C-2024, p. 288 "
    "\"H/TSP Seismic and Hurricane Ties\", read 2026-09-14. The table is split into "
    "\"DF/SP Allowable Loads\" and \"SPF/HF Allowable Loads\" halves, each with Uplift "
    "(160) and Lateral F1/F2 (160) columns — the species split ICC-ES ESR-2613 does not "
    "publish. Its DF/SP uplift column reproduces the ESR values exactly, which is what makes "
    "the SPF/HF column trustworthy as the same test programme rather than a second opinion. "
    "General Note e: \"For connections involving members with different specific gravities, "
    "use the allowable load corresponding to the LOWEST specific gravity in the connection, "
    "unless noted otherwise\" — and the catalog's species chart assigns DF 0.50, SP 0.55, "
    "SPF 0.42, HF 0.43, LVL (DF/SP) 0.50"
)


#: The single-2x12 face-mount on a treated ledger. Simpson publishes no LUS212: the 2x12
#: rows of the DF/SP face-mount table list LUS210, whose 7-13/16" is 70% of an 11-1/4" joist.
#: Its own record so ``hardware_by_model`` does not caption it as the LUS family.
LUS210Z_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-lus210z-face-mount-hanger",
    name="LUS210Z face-mount hanger, 2x10/2x12 (ZMAX)",
    role=ROLE_FACE_MOUNT_JOIST_HANGER,
    manufacturer=_SIMPSON,
    model="LUS210Z",
    exposure=EXPOSURE_TREATED,
    fits_nominal=("2x10", "2x12"),
    source="Simpson Strong-Tie LUS210 in ZMAX (G185) — 18 ga, W 1-9/16\", H 7-13/16\", "
           "B 1-3/4\"; ZMAX per IRC R317.3.1 on a preservative-treated carrier",
    allowable=AllowableLoads(
        uplift_lb=1165.0,
        download_lb=1340.0,
        load_duration_factor=1.0,
        species="DF/SP — the southern pine joists and ledger it is used on",
        fasteners="(8) 10d into the header, (4) 10d into the joist (double-shear)",
        citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2017 p. 127, "
                  "\"Face-Mount Hangers - Solid Sawn Lumber (DF/SP)\", 2x12 joist size, "
                  "LUS210 row, read 2026-09-22: uplift (160) 1,165, floor (100) 1,340, "
                  "snow (115) 1,525, roof (125) 1,650 lb. download_lb is the floor column"),
    ),
)


#: The triple-2x12 face-mount on a treated ledger: the porch line a SuspensionAnchor builds up
#: to three plies. ZMAX, not stainless: no LUS210-3SS is listed (C-C-2021's DF/SP table names
#: the stamping, the stainless LUS rows stop at the -2), so this part departs from the porch's
#: LUS210SS: a house that hangs a wet line in it states its owner's acceptance.
LUS210_3Z_FACE_MOUNT_HANGER = StructuralHardware(
    tag="simpson-lus210-3z-face-mount-hanger",
    name="LUS210-3Z face-mount hanger, triple 2x10/2x12 (ZMAX)",
    role=ROLE_FACE_MOUNT_JOIST_HANGER,
    manufacturer=_SIMPSON,
    model="LUS210-3Z",
    exposure=EXPOSURE_TREATED,
    fits_nominal=("3-2x10", "3-2x12"),
    source="Simpson Strong-Tie LUS210-3 in ZMAX (G185) — 18 ga, W 4-5/8\", H 8-3/16\", "
           "B 2\"; ZMAX per IRC R317.3.1 on a preservative-treated carrier. No stainless "
           "triple is listed: accept ZMAX here or name another part",
    allowable=AllowableLoads(
        uplift_lb=1445.0,
        download_lb=1830.0,
        load_duration_factor=1.0,
        species="DF/SP — the southern pine joists and ledger it is used on",
        fasteners="(8) 0.162 x 3-1/2 into the header, (6) 0.162 x 3-1/2 into the joist "
                  "(double-shear)",
        citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2021 p. 105, "
                  "\"Face-Mount Hangers - Solid Sawn Lumber (DF/SP)\", TPL 2x12 joist size, "
                  "LUS210-3 row, read 2026-10-13: uplift (160) 1,445, floor (100) 1,830, "
                  "snow (115) 2,075, roof (125) 2,245 lb. download_lb is the floor column; "
                  "dry values — take NDS C_M 0.70 in wet service, as Simpson direct"),
    ),
)


# **Retired from the knee-brace role, and kept as a capacity record.** It has no published
# allowable load of any kind (the citation below traces the whole chain). The balcony's
# knee braces are its *entire* lateral system —
# `checks/structural/lateral_racking.py` computes the demand — so an unrated connector there
# is not a documentation gap, it is a hole in the load path.
#
# ``KBS1Z_KNEE_BRACE`` below took the role. The rationale, the arithmetic and what it costs
# are in `houses/catlin/notes/balcony_lateral_bracing_design.md`. This record stays because
# deleting it would delete the finding: a later reader reaching for the Outdoor Accents part
# again should meet the report trail, not a blank.
