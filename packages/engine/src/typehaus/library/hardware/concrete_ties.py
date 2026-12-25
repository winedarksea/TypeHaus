"""Ties from wood to concrete: the masonry gusset and the cast-in beam straps."""

from __future__ import annotations

from typehaus.hardware.catalog import (
    ROLE_EMBEDDED_BEAM_ANCHOR,
    ROLE_MASONRY_GUSSET_ANGLE,
    AllowableLoads,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON
from typehaus.model.refs import HeadConnector

HGAM10_MASONRY_GUSSET = StructuralHardware(
    tag="simpson-hgam10-masonry-gusset-angle",
    name="HGAM10 masonry gusset angle",
    role=ROLE_MASONRY_GUSSET_ANGLE,
    manufacturer=_SIMPSON,
    model="HGAM10",
    source="Simpson Strong-Tie HGAM masonry/concrete gusset angle (strongtie.com/hgam) — "
           "#14 screws into the wood leg, Titen Turbo concrete screws into the masonry leg; "
           "1-1/2 in minimum edge distance to the anchors",
    # Florida product approval FL11473 Table 1, HGAM10 row — the SPF/HF column, which is what
    # this house frames in and which is published here (unlike the hurricane ties above,
    # Simpson do print both species for the masonry connectors).
    #
    # ** F1 630, NOT 870 — RE-VERIFIED 2026-09-21. ** The 870 (and F2 950) that search results
    # quote is FL11473-R0's (report SIM200802, 2008) note 3, superseded. R4 (sealed
    # 2017-10-19) and R5 (sealed 2020-10-13) both print 585 / 630 / 795 into, 460 away.
    #
    # F2 is directional and the table says so in footnote 5: 795 lbf for force INTO the
    # connector, 460 lbf away from it. **The lower, away-from figure is recorded**, because
    # nothing in this model orients a gusset against a load direction, and a value that only
    # holds for one sign of the load is not a capacity a check can use. The 795 is in the
    # citation for a reviewer who can establish the sign.
    #
    # **This said "the two HGAM10s at the cast column tops" until 2026-09-14, when there were
    # already twelve.** There are twenty-four now: every one of the twelve joints carries a
    # PAIR, one gusset each side of the beam, because a single angle is an eccentric rotation
    # restraint and NDS 3.3.3 wants beam ends restrained against rotation. Footnote 4 is the
    # condition that permits it — a minimum 2-1/2" member "where anchors are installed on each
    # side" — and every beam at these joints is 3" or wider.
    #
    # A pair does NOT raise the recorded number, and it is worth being explicit about why the
    # temptation exists. With gussets on opposing faces, whichever way the load goes one of
    # them takes it as force INTO the connector, so the 795 is always available to *some*
    # gusset. That is a real observation and it is still not a capacity to record here: which
    # gusset, under which load case, is a question this model cannot answer. The recorded
    # value stays 460.
    #
    # (That sentence used to lean on a second argument — "the three `lateral_uplift` items
    # are UNKNOWN pending a PE seal regardless" — which stopped being true on 2026-09-14
    # when that kind retired. It was never the load-bearing half: an unanswerable question
    # is not recordable whether or not something downstream is blocked, and a capacity that
    # only held while a register entry happened to be open would be the wrong kind of
    # number to carry here.)
    #
    # ** INTERIOR / PROTECTED USE ONLY, AND G90 ONLY. ** Simpson C-C-2021 p.252: "Products
    # shall be installed such that the Titen Turbo screws and Titen HD screw anchors are not
    # exposed to the exterior environment" — a roof or deck overhead does not make a joint
    # interior. No ZMAX/HDG/SS HGAM exists, and G90 against treated wood misses IRC R317.3.1.
    # catlin used sixteen at exterior column heads until 2026-09-21 and retyped them to the
    # cast-in HETA20Z below; the record stays for a protected joint and as a documented
    # backup (`houses/catlin/notes/column_head_connector_options.md`). Its last four (the
    # landing's stem ties) went to HL33HDG angles the same day (`hardware/ties.py`).
    allowable=AllowableLoads(
        uplift_lb=585.0,
        lateral_f1_lb=630.0,
        lateral_f2_lb=460.0,
        load_duration_factor=1.6,
        species="SPF/HF — the column recorded; the DF/SP column is 810 / 875 / 640 lbf",
        fasteners="(4) 1/4 in x 1-1/2 in SDS to the wood leg + (4) 1/4 in x 1-3/4 in "
                  "Titen 2 (or Titen Turbo) into concrete, 1-1/2 in min. edge distance, "
                  "min f'c 2,500 psi",
        citation=("Simpson Strong-Tie Florida product approval FL11473 (masonry products), "
                  "Table 1, HGAM10 row, sealed 2017-10-19, read 2026-08-30. SPF/HF column: "
                  "uplift 585, F1 630, F2 795 lbf INTO the connector / 460 lbf away "
                  "(footnote 5) — the 460 is recorded. Footnote 1: already increased 60 % "
                  "for wind. Footnote 4: a min. 2-1/2 in member thickness is required where "
                  "anchors are installed on each side. Footnote 8: min f'c 2,500 psi. "
                  "Same row in FL11473-R5 (sealed 2020-10-13); R0's 870/950 is superseded. "
                  "§9 item 4: combined directions by linear interaction <= 1.0. "
                  "https://www.floridabuilding.org/upload/PR_Tech_Docs/"
                  "FL11473_R4_AE_SIM201701%20Sealed%202017-10-19.pdf"),
    ),
)

HETA20Z_EMBEDDED_BEAM_ANCHOR = StructuralHardware(
    tag="simpson-heta20z-embedded-truss-anchor",
    name="HETA20Z embedded truss anchor (ZMAX), installed in pairs",
    role=ROLE_EMBEDDED_BEAM_ANCHOR,
    manufacturer=_SIMPSON,
    model="HETA20Z",
    source="Simpson Strong-Tie HETA heavy embedded truss anchor, 16 ga, ZMAX (G185) — the "
           "spoon cast 4\" into the pour, the 1-1/8\" strap nailed to the member's face. "
           "Cast in, so there is no post-installed concrete anchor and no anchor-exposure "
           "condition (contrast HGAM10); G185 meets IRC R317.3.1 against treated wood with "
           "HDG 16d nails",
    # ** THE ROW IS THE PAIR'S. ** FL11473 Table 3 rates two HETAs, one each face, as ONE
    # installation; a single HETA20 is Table 2's 1,810 / 340 / 770. `HeadConnector.set_rated`
    # carries that, so the grade credits the pair's value once and never per part.
    #
    # Table 3's "2- or 3-ply" row: 16d nails, 12 total (6 per strap), anchors >= 3" apart
    # (fn 6), spaced <= 1/8" wider than the member (fn 3). A 2-2x8 and a 3-2x12 are that row
    # as printed; a 3-1/2" glulam is it by WIDTH, not by ply count — a reading, flagged. Read
    # as 1-ply instead, the lateral is Table 2's single 340 lb (fn 6).
    #
    # F1 1,350 < F2 1,430: the lower is recorded, as for every tie here. ZMAX carries the
    # G90 part's published values (Simpson corrosion guide); the table prints SP only, which
    # is what every beam at catlin's column heads is.
    allowable=AllowableLoads(
        uplift_lb=2560.0,
        lateral_f1_lb=1350.0,
        lateral_f2_lb=1430.0,
        load_duration_factor=1.6,
        species="SP — Table 3 prints no other column; the PAIR's values (2- or 3-ply, "
                "concrete, 16d). A single HETA20 is 1,810 uplift / 340 F1 / 770 F2 "
                "(Table 2)",
        fasteners="(12) 16d HDG (0.162 x 3-1/2), 6 per strap (Table 3 note 4: half the count "
                  "in each), into a 2- or 3-ply member; spoons 4\" into f'c >= 2,500 psi "
                  "concrete, >= 6\" wide, 1-1/2\" min. edge distance. WHICH holes: Table 2 "
                  "note 2's lowest FOUR of each strap, then the next two up. The 7 in Table 2 "
                  "note 6 is the SINGLE anchor's lateral floor (\"lateral loads do not apply "
                  "when fewer than 7 fasteners are used\"); a pair's lateral is Table 3 note 6's "
                  "(2- or 3-ply, anchors >= 3\" apart), so 6 per strap is the full row. "
                  "Note 8: no wrap needed, so a strap may be field-trimmed above its nails",
        citation=("Simpson Strong-Tie Florida product approval FL11473 (masonry products), "
                  "Table 3, double HETA, concrete, 2- or 3-ply, sealed 2017-10-19, read "
                  "2026-09-21: uplift 2,560, F1 1,350, F2 1,430 lb; the same row in "
                  "FL11473-R5 (sealed 2020-10-13) p. 10 of 15, re-read 2026-10-31. Note 1: "
                  "already +60 % for wind. Note 6: lateral applies only to 2- or 3-ply with "
                  "anchors >= 3\" apart. Note 7: F1 may add 1/16\" deflection when not "
                  "wrapped over. §4.6: every HETA is G90 as evaluated — the ZMAX coating is "
                  "Simpson's, and no HETA12/16 is listed in ZMAX or stainless"),
    ),
)

#: The same strap read on Table 3's **1-ply** columns, for a single-ply member wrapped over
#: (review B-09, owner decision 8): a capacity record only, so nothing here is ordered or billed
#: (the part is ``HETA20Z``). The model string is a house label for the row, not a Simpson part.
HETA20Z_1PLY_EMBEDDED_BEAM_ANCHOR = StructuralHardware(
    tag="simpson-heta20z-1ply-embedded-truss-anchor",
    name="HETA20Z embedded truss anchor pair, 1-ply row (capacity record)",
    role=ROLE_EMBEDDED_BEAM_ANCHOR,
    manufacturer=_SIMPSON,
    model="HETA20Z-1PLY",
    source="Simpson Strong-Tie HETA double installation, Table 3's 1-ply Rafter / Truss "
           "columns, concrete, SP: the same part and nails as ``HETA20Z`` with the 1-ply "
           "figures",
    allowable=AllowableLoads(
        uplift_lb=1920.0,
        lateral_f1_lb=1115.0,
        lateral_f2_lb=900.0,
        load_duration_factor=1.6,
        species="SP — Table 3, double HETA, 1-ply, concrete: uplift 1,920, F1 1,115, F2 900 lb "
                "for the PAIR (the 2- or 3-ply row is 2,560 / 1,350 / 1,430)",
        fasteners="(10) 0.148 x 1-1/2 in nails, half in each strap (Table 3 note 4), into the "
                  "1-ply member; the straps WRAPPED over the member's top; spoons 4 in into "
                  "f'c >= 2,500 psi concrete, anchors >= 3 in apart; lowest four holes of each "
                  "strap filled (Table 2 note 2)",
        citation=("Simpson Strong-Tie Florida product approval FL11473 R6 (report SIM202301, "
                  "sealed 2023-10-17, floridabuilding.org), p. 10 of 14, TABLE 3: DETAL20 and "
                  "Double META, HETA, and HHETA — HETA, concrete, 1-ply: 10 nails, uplift "
                  "1,920, F1 1,115, F2 900. Note 1: already +60 % for wind. Note 3: spoons "
                  "outward and no more than 1/8 in wider than the truss. **Note 6 reads: "
                  "\"Lateral loads for double META, HETA, and HHETA apply only to 2- or 3-ply "
                  "applications with anchors spaced a minimum of 3 in apart\" — while the "
                  "table prints 1-ply F1/F2 cells.** ACCEPTED READING of a "
                  "self-conflicting document (2026-11-23): this record takes the "
                  "printed 1-ply row; the document's note and its table disagree, and the "
                  "catalog edition (Simpson C-C-2026) was not read. Note 7: F1 on 2- or 3-ply "
                  "may add 1/16 in of deflection beyond 1/8 in when the straps are NOT "
                  "wrapped over the heel — a deflection note for unwrapped straps; these are "
                  "wrapped. Limitations §9 item 4: combined directions sum to under 1.0."),
    ),
)

#: Opt-in cast-in column-head joints quoted off the rows above. The stand-off pack under the
#: beam is the house's: ``model_copy`` its ``bearing`` and plan size in.
HETA20Z_PAIR_HEAD = HeadConnector(
    tie="HETA20Z", tie_count=2, set_rated=True, uplift_lb=2560.0, lateral_lb=1350.0,
    load_duration_factor=1.6,
    source="Simpson Strong-Tie FL11473 Table 3, double HETA, concrete, 2- or 3-ply, SP: "
           "uplift 2,560, F1 1,350, F2 1,430 lb for the pair; note 1 already +60% for wind",
    interaction_rule="FL11473-R4 §9 Limitations item 4: (Design Uplift / Allowable Uplift) + "
                     "(Lateral Parallel / Allowable) + (Lateral Perpendicular / Allowable) "
                     "< 1.0, for more than one direction on a single connection")

#: The lateral is Table 3's printed 1-ply cell, which its own note 6 disputes: the house
#: that takes the row accepts that reading.
HETA20Z_PAIR_HEAD_1_PLY = HeadConnector(
    tie="HETA20Z-1PLY", tie_count=2, set_rated=True, uplift_lb=1920.0, lateral_lb=900.0,
    load_duration_factor=1.6,
    source="Simpson Strong-Tie FL11473 R6 (sealed 2023-10-17) p. 10 of 14, Table 3, double "
           "HETA, concrete, 1-PLY columns, SP: uplift 1,920, F1 1,115, F2 900 lb for the pair, "
           "10 nails 0.148x1-1/2 (5 per strap), straps wrapped over the beam top; note 1 "
           "already +60% for wind; note 6 limits double-anchor lateral to 2-/3-ply while the "
           "table prints 1-ply cells",
    interaction_rule="FL11473 R6 §9 Limitations item 4: (Design Uplift / Allowable Uplift) + "
                     "(Lateral Parallel / Allowable) + (Lateral Perpendicular / Allowable) "
                     "< 1.0, for more than one direction on a single connection")
