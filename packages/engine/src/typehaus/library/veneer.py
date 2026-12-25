"""Anchored masonry veneer parts. Identity only: no prices."""

from __future__ import annotations

from typehaus.model import VeneerTieStandard

#: A stud-mounted plate and hook for a deep cavity over exterior foam. Set it on a plan with a
#: masonry wythe; the plate's length follows the foam.
VENEER_TIE_HB_213_2X = VeneerTieStandard(
    uid="XQSE48Y6YY", tag="VENEER-TIE-STANDARD", kind="adjustable_slotted",
    reading="a READING of Hohmann & Barnard HB-213-2X adjustable veneer anchor (H&B's sheet does "
            "not use the word slotted; its own test is over 200 lbf at the 1 1/4\" maximum offset)",
    detail_irc_year=2024,
    detail="W2.8 (3/16\") adjustable wire tie, 2 pintle legs, offset at most 1 1/4\", brick "
           "face to pintle end at most 2\"; backing plate at least 0.074\" x 1 1/4\" "
           "(Table R703.8.4(1)); fastener not smaller than an 8d common nail, long enough to "
           "seat in the stud through the foam and sheathing. Product: "
           "H&B HB-213-2X plate with 400H-2X hooks (adjustable slotted, TMS 402-22 Table 6)",
    source="Hohmann & Barnard HB-213-2X, 14 ga plate with 400H-2X hooks, 3/16\" compressed legs; "
           "data sheet (c) MiTek / H&B 2013-2021, buildsite.com HB-213-2X 2281554: 235-332 lb "
           "working load at a 1 1/4\" offset and 0.05\" deflection, 4 1/2\" and 7 1/2\" cavities")
