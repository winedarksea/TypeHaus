"""Lateral tie plates, sill anchors, hurricane and gable ties.

Split out of the former ``library/hardware.py``; see the package docstring.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.hardware.catalog import (
    EXPOSURE_DRY,
    EXPOSURE_TREATED,
    ROLE_GABLE_END_TIE,
    ROLE_GABLE_PLATE_TIE,
    ROLE_GABLE_TRUSS_ANCHOR,
    ROLE_HURRICANE_TIE,
    ROLE_IJOIST_ROOF_TIE,
    ROLE_LATERAL_TIE_PLATE,
    ROLE_RIDGE_PLATE_STRAP,
    ROLE_SILL_ANCHOR_BOLT,
    AllowableLoads,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON
from typehaus.library.hardware.simpson_hangers import _C_C_H_TIES
from typehaus.library.hardware.simpson_post_bases import _L_F_SSNAILS

#: One row, two records: the same part catalogued for two joints. Load directions G and H
#: are the report figure's two in-plane directions; ``lateral_f1_lb``/``_f2_lb`` carry them
#: so a reader who does not know the direction takes the lower (canopy_garage_diaphragm.md
#: §3c). SPF/HF, because the garage frames SPF.
_LTP4_ALLOWABLE = AllowableLoads(
    lateral_f1_lb=540.0,
    lateral_f2_lb=450.0,
    load_duration_factor=1.6,
    species="SPF/HF (DF/SP publishes 625 / 525)",
    fasteners="(12) 0.131 in x 1 1/2 in. Footnote 3: over 1/2 in sheathing with 1 1/2 in nails "
              "the plate carries 0.64 of these; 2 1/2 in nails restore 100%",
    citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2019 p.280, "
              "LTP4/LTP5/A34/A35 table, LTP4 row (connection 6), load directions G / H, "
              "SPF/HF (160) column: 540 / 450 lb; read 2026-09-29"),
)

LTP4_LATERAL_TIE_PLATE = StructuralHardware(
    tag="simpson-ltp4-lateral-tie-plate",
    name="LTP4 lateral tie plate",
    role=ROLE_LATERAL_TIE_PLATE,
    manufacturer=_SIMPSON,
    model="LTP4",
    source="Simpson Strong-Tie LTP4 lateral tie plate (strongtie.com/ltp) — transfers "
           "lateral load between a plate and the framing or rim under it",
    allowable=_LTP4_ALLOWABLE,
)

# A threaded rod set in wet concrete, plus the square plate washer that IRC R602.11.1 makes
# mandatory. Two parts, one joint: they are catalogued as one item because neither is
# ordered without the other and a bolt counted without its washer is not a buildable line.
# The model string leads with "AB-" so ``cost_codes.KEY_PATTERNS`` can file it with the
# concrete sub who sets it, not with the framer who lands on it.
SILL_ANCHOR_BOLT = StructuralHardware(
    tag="sill-anchor-bolt-half-inch",
    name="1/2 in x 10 in sill anchor bolt with BP1/2 plate washer",
    role=ROLE_SILL_ANCHOR_BOLT,
    manufacturer=_SIMPSON,
    model="AB-050-10-BP",
    source="IRC R403.1.6 anchor bolt (1/2 in diameter, 7 in embedment) with the "
           "Simpson Strong-Tie BP 1/2 plate washer R602.11.1 requires "
           "(strongtie.com/bp) — set in wet concrete; the anchor of a sill wider than "
           "ESR-2555's 2x4/2x6 MASAZ range (a 2x8 sill), 3x3 plate washer",
)

H25A_HURRICANE_TIE = StructuralHardware(
    tag="simpson-h2-5a-hurricane-tie",
    name="H2.5A hurricane/seismic tie",
    role=ROLE_HURRICANE_TIE,
    manufacturer=_SIMPSON,
    model="H2.5A",
    exposure=EXPOSURE_DRY,
    source="Simpson Strong-Tie H2.5A tie (strongtie.com/h25a) — rafter/joist-to-plate "
           "uplift connection. **G90 zinc, so DRY wood contact only**; "
           "the H2.5AZ is the part for a treated member",
    # ESR-2613 Table 1, H2.5A row. **The lateral values are the ones to notice: 110 lbf,
    # against 700 lbf uplift.** A check that compared a lateral demand against "the H2.5A's
    # 700 lb capacity" would pass a joint six times overloaded, which is precisely why
    # AllowableLoads is a vector. Footnote 2 goes further and requires a unity equation
    # across all three directions when a joint sees more than one at once.
    #
    # ** 700 -> 615 ON 2026-09-14: THE SPF NUMBER EXISTS AND THIS RECORD SAID IT DID NOT. **
    # It read: "Simpson do not print an SPF column for the hurricane ties the way they do for
    # the KBS1Z and the HGAM10, so there is no honest SPF number to record here." Half of that
    # was right. ESR-2613 has no species columns at all and governs species globally in
    # §3.2.2 at SG 0.50 — true, and true again in the June 2026 reissue. But Simpson's own
    # CATALOG splits the H/TSP table by species, and the SPF/HF uplift for this tie is **615
    # lbf at 160%**. The gap was in which document had been read, not in the data.
    #
    # **So this record now carries the SPF value**, which is the convention ``species``
    # already states: where the report gives both, record the column this house is built in.
    # The DF/SP 700 stays named in the species field, because it is the right number for the
    # same stamping bedded in southern pine — which is exactly what the H2.5AZ and H2.5ASS
    # records below are for, and why theirs did NOT move.
    #
    # It is 12% down, and the direction matters: every derived tie in this house was being
    # graded against a capacity 85 lbf higher than the framing can develop.
    #
    # **Do not derive this by factoring.** Simpson's General Note e sends a mixed-species
    # joint to the LOWEST specific gravity in it — here the SPF plate at 0.42, under an I-joist
    # flange at ~0.50 — and the only published multiplier on this page (0.86) belongs to the
    # stud-to-bottom-plate detail alone. NDS Table 12.3.3 governs individual fasteners, not a
    # tested proprietary connector whose capacity is part steel. A species Simpson does not
    # rate at all goes to their letter L-ALTSPECIES, not to arithmetic of ours.
    allowable=AllowableLoads(
        uplift_lb=615.0,
        lateral_f1_lb=110.0,
        lateral_f2_lb=110.0,
        load_duration_factor=1.6,
        species="SPF / HF (assigned SG 0.42 / 0.43), "
                "which is why the value is 615 rather than the 700 lbf the same tie "
                "carries in DF-L / SP (SG 0.50 / 0.55). ESR-2613 publishes only the DF/SP "
                "figure; the SPF/HF column is the catalog's",
        fasteners="5 - 0.131 in x 2-1/2 in to the rafter and 5 - 0.131 in x 2-1/2 in to "
                  "the plates (ESR-3096 Table publishes 625/450/110 lbf for the same tie "
                  "with 5-SD9112 screws each side — a different fastener, different values)",
        citation=(_C_C_H_TIES + ". The SPF/HF uplift is 615 lbf; the DF/SP half of the same "
                  "row reads 700 lbf and reproduces ICC-ES ESR-2613 (Simpson hurricane ties) "
                  "Table 1, H2.5A row, read 2026-08-30 — where footnote 2 requires a unity "
                  "check across uplift + both lateral directions for simultaneous loading "
                  "and footnote 5 states the uplift is already increased for wind with no "
                  "further increase allowed. The lateral F1/F2 do not move with species on "
                  "this page: 110 lbf in both halves"),
    ),
)

H8_HURRICANE_TIE = StructuralHardware(
    tag="simpson-h8-ijoist-roof-tie",
    name="H8 hurricane tie, roof I-joist through a web stiffener",
    role=ROLE_IJOIST_ROOF_TIE,
    manufacturer=_SIMPSON,
    model="H8",
    exposure=EXPOSURE_DRY,
    source="Weyerhaeuser NW-D217, TJI Roof Joist Uplift Connection (expires Jan 2027): H8 "
           "to 12:12, nailed through a web stiffener running 1 in past the plate. Note 1 "
           "limits H2.5A, H2.5T, RT7A and RT8A to 3:12 or less",
    allowable=AllowableLoads(
        uplift_lb=710.0,
        load_duration_factor=1.6,
        species="SPF / HF (DF/SP publishes 780)",
        fasteners="5 - 10d (0.148 in x 3 in) each leg, the joist leg through the stiffener "
                  "(NW-D217); the catalog's 0.148 in x 1-1/2 in row needs extra stiffener "
                  "nailing to reach this value",
        citation=("Simpson Strong-Tie C-C-2026 pp.299-301, H8 row, detail 13 \"H8 attaching "
                  "I-Joist to Double Top Plates\"; Weyerhaeuser NW-D217"),
    ),
)

LSTA18_RIDGE_PLATE_STRAP = StructuralHardware(
    tag="simpson-lsta18-ridge-plate-strap",
    name="LSTA18 strap tie, joist to joist over a beveled ridge plate",
    role=ROLE_RIDGE_PLATE_STRAP,
    manufacturer=_SIMPSON,
    model="LSTA18",
    source="Weyerhaeuser TJ-4000 Jul 2025 p.32 details R14/R14W: double-bevel bearing plate, "
           "LSTA18 with twelve 10d (0.148 in x 1-1/2 in) nails, 2-3/8 in minimum end distance",
    allowable=AllowableLoads(
        uplift_lb=1115.0,
        load_duration_factor=1.6,
        species="SPF / HF (DF/SP publishes 1,235)",
        fasteners="14 - 0.148 in x 2-1/2 in. R14 names twelve: x 12/14 x 1.15/1.6 = 687 lbf",
        citation="Simpson Strong-Tie C-C-2026 pp.290-291, LSTA18 row",
    ),
)

H25AZ_HURRICANE_TIE = StructuralHardware(
    tag="simpson-h2-5az-hurricane-tie",
    name="H2.5AZ ZMAX hurricane/seismic tie",
    role=ROLE_HURRICANE_TIE,
    exposure=EXPOSURE_TREATED,
    manufacturer=_SIMPSON,
    model="H2.5AZ",
    source="Simpson Strong-Tie H2.5AZ — the H2.5A above in ZMAX, Simpson\'s G185 "
           "hot-dip-galvanized-after-fabrication coating (strongtie.com/h25az). **The "
           "coating is the whole record.** IRC R317.3.1 requires fasteners and connectors "
           "in contact with preservative-treated wood to be hot-dip galvanized, stainless, "
           "silicon bronze or copper; the copper in a modern ACQ/CA preservative corrodes "
           "plain G90 zinc, and Simpson publish the same instruction per part. The tie "
           "for a joint on treated glulam or KDAT.",
    # **Same steel, same holes, same report row — only the coating differs.** ESR-2613 is a
    # structural report: it tabulates the H2.5A's allowable loads through a stated fastener
    # schedule and says nothing about zinc thickness, so the Z model is the same row. That is
    # a copy of a published value, not a derivation across a family:
    # `_H25AZ_ESR2613` names the table, the row, and the date it was read, and the ZMAX
    # coverage is the catalog's own — Simpson list the H2.5AZ under the same H2.5A entry.
    #
    # **The species caveat rides across unchanged and is, here, satisfied rather than
    # carried:** every joint this part is selected for lands on KDAT southern pine or treated
    # SYP glulam, both SG 0.55, which is inside the DF/SP column these values come from.
    #
    # ** SO THIS RECORD KEEPS 700 WHERE THE G90 H2.5A WENT TO 615 ON 2026-09-14, AND THAT IS
    # THE POINT OF THE SPLIT. ** Simpson's catalog publishes an SPF/HF column the ESR does
    # not (``_C_C_H_TIES``), and the galvanized record took it because it lands on SPF
    # plates. This one does not, because it does not. Same stamping, same report row, two
    # species columns, two houses' worth of framing — and General Note e is what decides
    # which: the LOWEST specific gravity in the connection.
    allowable=AllowableLoads(
        uplift_lb=700.0,
        lateral_f1_lb=110.0,
        lateral_f2_lb=110.0,
        load_duration_factor=1.6,
        species="DF-L / SP (assigned SG 0.50 / 0.55) — and unlike the galvanized record "
                "above, that is not a caveat in force here: the joints that select this "
                "part are all on SYP (KDAT and treated glulam, SG 0.55), inside the "
                "published column. The catalog's SPF/HF figure for the same tie is 615 lbf "
                "and is the galvanized record's, not this one's",
        fasteners="5 - 0.131 in x 2-1/2 in to the rafter/joist and 5 - 0.131 in x 2-1/2 in "
                  "to the plates — the carbon schedule, unchanged. **Drive it with "
                  "hot-dip-galvanized nails, not electrogalvanized**: R317.3.1 governs the "
                  "nail as much as the connector, and a G90 nail through a ZMAX tie into "
                  "treated wood is the same corrosion cell with a smaller anode",
        citation=("ICC-ES ESR-2613 (Simpson hurricane ties) Table 1, H2.5A row, read "
                  "2026-08-30 — the report tabulates the tie\'s structural capacity through "
                  "a stated nail schedule and does not distinguish the G90 and ZMAX "
                  "coatings, which are the same stamping; footnote 2 requires a unity check "
                  "across uplift + both lateral directions under simultaneous loading, "
                  "footnote 5 states the uplift already carries the wind increase"),
    ),
)
LS30_GABLE_END_TIE = StructuralHardware(
    tag="simpson-ls30-gable-end-tie",
    name="LS30 skewable angle, gable-end stud to rafter",
    role=ROLE_GABLE_END_TIE,
    manufacturer=_SIMPSON,
    model="LS30",
    exposure=EXPOSURE_DRY,
    source="Simpson Strong-Tie LS30 skewable angle, 18 ga, 3-3/8 in long, 2-1/4 in legs, "
           "field-bent 0-135 degrees (once). One leg on the 5-1/2 in face of a gable-end "
           "stud, the other bent to the bottom flange of the TJI 230 rafter above. A trussed "
           "gable takes an LTP4 instead. **The joint is lateral, not "
           "uplift:** no rafter bears on a non-bearing gable wall, and what the tie carries "
           "is the wall's out-of-plane reaction into the roof. The H10A was "
           "rejected because its row assumes a sawn 2x rafter (ESR-2613 Table 1 fn.1) "
           "and its rafter-leg nails do not fit a 1-1/2 in I-joist flange; the H6 was "
           "rejected because ESR-2613 publishes it for uplift only (F1/F2 blank).",
    # C-C-2019 p.284 publishes the LS in F1 ONLY — no F2, no uplift — and draws F1 for a
    # member crossing its support, loaded along itself. This joint loads the angle across
    # the wall; the owner's detail, not a table read. Unverified: Weyerhaeuser's rules for
    # nailing up into a TJI flange (1-1/2 in nails, so they stay inside it).
    allowable=AllowableLoads(
        lateral_f1_lb=275.0,
        load_duration_factor=1.6,
        species="SPF / HF (DF/SP reads 320 lbf)",
        fasteners="6 - 0.148 in x 1-1/2 in, three per leg. The 3 in nail row (340 lbf SPF) "
                  "is not used: it would pass through a 1-1/2 in flange",
        citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2019 p.284, "
                  "\"L/LS/GA Reinforcing and Skewable Angles\", LS30 row, SPF/HF "
                  "Wind/Seismic (160) column, read 2026-09-16. Installation note: the joist "
                  "must be constrained against rotation when a single LS is used per "
                  "connection"),
    ),
)

#: The same angle where the gable carries an I-joist roof's deck edge and no rafter is over it.
#: The deck's own nails into the raked plate take the load on from there.
LS30_GABLE_PLATE_TIE = replace(
    LS30_GABLE_END_TIE,
    tag="simpson-ls30-gable-plate-tie",
    name="LS30 skewable angle, gable-end stud to raked plate",
    role=ROLE_GABLE_PLATE_TIE,
    source="Simpson Strong-Tie LS30 skewable angle, 18 ga, 3-3/8 in long, 2-1/4 in legs, "
           "field-bent 0-135 degrees (once). One leg on the 5-1/2 in face of a gable-end "
           "stud, the other bent to the underside of the wall's raked top plates, whose upper "
           "face the roof deck is nailed into. Lateral: the wall's out-of-plane reaction.",
)

LTP4_GABLE_TRUSS_ANCHOR = StructuralHardware(
    tag="simpson-ltp4-gable-truss-anchor",
    name="LTP4 lateral tie plate, gable-end truss to top plate",
    role=ROLE_GABLE_TRUSS_ANCHOR,
    manufacturer=_SIMPSON,
    model="LTP4",
    exposure=EXPOSURE_DRY,
    source="Simpson Strong-Tie LTP4 lateral tie plate (strongtie.com/ltp), one mid-span "
           "on each gable-end truss, bottom chord to the wall's top plate. Lateral only: "
           "uplift is the H2.5A at each heel, which the bearing rule already derives. "
           "Replaced the HGA10 on 2026-09-16 (owner).",
    allowable=_LTP4_ALLOWABLE,
)

#: The heavier stainless tie on a joist crossing a beam: H10A geometry in Type 316 (owner,
#: 2026-09-22, catlin's balcony joists on their glulams). Its own record so
#: ``hardware_by_model`` does not caption it as the H10A.
H10ASS_HURRICANE_TIE = StructuralHardware(
    tag="simpson-h10ass-hurricane-tie",
    name="H10ASS stainless hurricane tie",
    role=ROLE_HURRICANE_TIE,
    manufacturer=_SIMPSON,
    model="H10ASS",
    source="Simpson Strong-Tie H10A in Type 316 stainless — joist to beam where the joist "
           "crosses a treated glulam",
    # C-C-2026 p.300 prints the H10ASS at 970/565/170 (DF/SP) with smooth-shank nails and,
    # footnote 10, the H10A's 1,040/565/285 with SCNR ring-shank nails — the H2.5ASS's rule.
    allowable=AllowableLoads(
        uplift_lb=1040.0,
        lateral_f1_lb=565.0,
        lateral_f2_lb=285.0,
        load_duration_factor=1.6,
        species="DF-L / SP — the joists are KDAT southern pine",
        fasteners="9 - SCNR Type 316 ring-shank to the joist and 9 to the beam, in place of "
                  "the catalog's 0.148 in x 1-1/2 in. **With stainless SMOOTH-shank nails "
                  "this is a 970/565/170 part**",
        citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2026, p.300, H/TSP "
                  "table, H10A and H10ASS rows and footnotes 9-10, read 2026-09-22; "
                  + _L_F_SSNAILS + ". H10ASS is not in ICC-ES ESR-2613"),
    ),
)

H25ASS_HURRICANE_TIE = StructuralHardware(
    tag="simpson-h2-5ass-hurricane-tie",
    name="H2.5ASS stainless hurricane/seismic tie",
    role=ROLE_HURRICANE_TIE,
    manufacturer=_SIMPSON,
    model="H2.5ASS",
    source="Simpson Strong-Tie H2.5ASS, 18 ga Type 316 stainless — the H2.5A above in "
           "stainless, and the only tie at RF-BW-CANOPY's eight truss bearings. It is a "
           "SEPARATE record and not a size within the H2.5A family on purpose: "
           '"H2.5ASS".startswith("H2.5A") is true, so without this row '
           "stainless ties would silently take the galvanized tie's price and its 700 lbf. "
           "For treated southern pine near winter road or walk salt.",
    # ** RESOLVED 2026-09-11, AND THE OLD NOTE'S PUZZLE IS WHAT RESOLVED IT. ** This record
    # carried no allowable for a day on the grounds that the figures in circulation for the
    # H2.5ASS were materially lower than the galvanized H2.5A's 700 lbf — a 440/75/70
    # uplift-F1-F2 row in secondary listings of the C-C catalog — and could not be tied to a
    # primary table. `_L_F_SSNAILS` explains both halves at once: the 440/75/70 row is a real
    # Simpson table, the STAINLESS SMOOTH-SHANK one, and the letter says the full carbon
    # values are recovered by substituting Strong-Drive SCNR ring-shank nails. The number was
    # not wrong; it was the answer to a different installation.
    #
    # ** WHICH MAKES THE NAIL A SPECIFICATION ITEM, NOT A PURCHASING DETAIL. ** 700 lbf here
    # is conditional on SSA8D. Drive this tie with stainless smooth-shank nails and the joint
    # is worth 440 lbf, at 0 FAIL, with nothing in the model able to tell. The demand is in
    # `notes/north_entry_piers.md` §4a — about 256 lbf per tie under 0.6W with no dead relief
    # — so the canopy survives either nail; the record says SSA8D because the next house may
    # not.
    allowable=AllowableLoads(
        uplift_lb=700.0,
        lateral_f1_lb=110.0,
        lateral_f2_lb=110.0,
        load_duration_factor=1.6,
        species="DF-L / SP (assigned SG 0.50 / 0.55) — in force and satisfied: this tie is "
                "nailed into treated southern pine headers (SG 0.55), inside the published "
                "column. The catalog's SPF/HF figure for the same stamping is 615 lbf "
                "(``_C_C_H_TIES``) and belongs to the G90 record, which lands on SPF "
                "plates; stainless parity is about the steel and the nails and says nothing "
                "about species either way",
        fasteners="5 - SSA8D stainless ring-shank to the rafter and 5 - SSA8D to the plates "
                  "— the letter's substitution for the catalog's 5 - 0.131 in x 2-1/2 in "
                  "(8d common) each side. **With stainless SMOOTH-shank nails instead, this "
                  "tie is a 440/75/70 part, not a 700/110/110 one**",
        citation=(_L_F_SSNAILS + ". The values are the H2.5A row of ICC-ES ESR-2613 "
                  "(Simpson hurricane ties) Table 1, read 2026-08-30; H2.5ASS is not in "
                  "that report and the parity is the letter's. ESR-2613 footnote 2 requires "
                  "a unity check across uplift + both lateral directions under simultaneous "
                  "loading, footnote 5 states the uplift already carries the wind increase"),
    ),
)
