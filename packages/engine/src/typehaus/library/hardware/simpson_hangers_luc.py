"""Simpson concealed-flange face-mount hangers for a post: LUC on sawn lumber, HUCQ on one LVL
ply (C-C-2026, read 2026-11-20 and 2026-12-24).

p. 110: "LUC — Concealed-flange hanger available for 2x6, 2x8, 2x10 and 2x12 lumber. Ideal
for end of ledger/header or post conditions." An LUS's 1" outside flanges make it 3 9/16"
wide (p. 112), wider than a 4x4 face; the LUC's stay inside its 1 9/16" seat. Sold in ZMAX
only. Allowables are the SPF/HF table (pp. 119-120): every post these land on is SPF or
better, and the DF/SP row (pp. 114-115) is higher. Footnote 1 (p. 123): uplift is already
increased for wind; side-grain nailing, so the p. 110 end-grain 0.67 does not apply.

Screwed, not nailed: a post can carry hangers on opposite faces at one seat (the cut rim
through P-M-STRWELL-S), and a 0.162 x 3 1/2 header nail from each side would meet in a
3 1/2" post. p. 26 replaces the 0.162 x 3 1/2 face-mount header nail with a #10 x 1 1/2 SD
screw (SD10112) and the 0.148 x 1 1/2 joist nail with a #9 x 1 1/2 (SD9112), both 1.00
download/uplift; footnote 5 forbids mixing nails and screws in one connection. Each side
then reaches ~1 7/16" into the post, so opposite faces stay ~5/8" apart.
"""

from __future__ import annotations

from typehaus.hardware.catalog import (
    ROLE_CONCEALED_FLANGE_HANGER,
    ROLE_LANDING_EDGE_ANGLE,
    AllowableLoads,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON

_SPF = ("Simpson Strong-Tie Wood Construction Connectors C-C-2026, \"Face-Mount Hangers - "
        "Solid Sawn Lumber (SPF/HF)\"")

LUC26Z_CONCEALED_HANGER = StructuralHardware(
    tag="simpson-luc26z-concealed-hanger",
    name="LUC26Z concealed-flange face-mount hanger, 2x6/2x8 (ZMAX)",
    role=ROLE_CONCEALED_FLANGE_HANGER,
    manufacturer=_SIMPSON,
    model="LUC26Z",
    fits_nominal=("2x6", "2x8"),
    source="Simpson Strong-Tie LUC26Z — 18 ga, W 1-9/16\", H 4-3/4\", B 1-3/4\", flanges "
           "concealed (C-C-2026 pp. 110, 119); listed on both the 2x6 and the 2x8 joist rows",
    allowable=AllowableLoads(
        uplift_lb=630.0,
        download_lb=610.0,
        load_duration_factor=1.0,
        species="SPF/HF carrier and joist",
        fasteners="(6) SD10112 into the header, (4) SD9112 into the joist (p. 26, 1.00)",
        citation=(_SPF + " p. 119, 2x8 joist size, LUC26Z row: uplift (160) 630, floor (100) "
                  "610, snow (115) 695, roof (125) 755 lb. download_lb is the floor column. "
                  "DF/SP p. 114: 730 / 845 / 965 / 1,040"),
    ),
)

LUC210Z_CONCEALED_HANGER = StructuralHardware(
    tag="simpson-luc210z-concealed-hanger",
    name="LUC210Z concealed-flange face-mount hanger, 2x10/2x12 (ZMAX)",
    role=ROLE_CONCEALED_FLANGE_HANGER,
    manufacturer=_SIMPSON,
    model="LUC210Z",
    fits_nominal=("2x10", "2x12"),
    source="Simpson Strong-Tie LUC210Z — 18 ga, W 1-9/16\", H 7-3/4\", B 1-3/4\", flanges "
           "concealed (C-C-2026 pp. 110, 120)",
    allowable=AllowableLoads(
        uplift_lb=845.0,
        download_lb=1020.0,
        load_duration_factor=1.0,
        species="SPF/HF carrier and joist",
        fasteners="(10) SD10112 into the header, (6) SD9112 into the joist (p. 26, 1.00)",
        citation=(_SPF + " p. 120, 2x10 joist size, LUC210Z row: uplift (160) 845, floor "
                  "(100) 1,020, snow (115) 1,155, roof (125) 1,250 lb. DF/SP p. 115: 985 / "
                  "1,410 / 1,605 / 1,735"),
    ),
)

#: One 1 3/4" x 11 7/8" LVL on a post face: the landing edge a stair flight's stringers hang on.
HUCQ181_11_CONCEALED_HANGER = StructuralHardware(
    tag="simpson-hucq1.81-11-sds-concealed-hanger",
    name="HUCQ1.81/11-SDS concealed-flange face-mount hanger, 1 3/4 x 11 7/8 LVL",
    role=ROLE_CONCEALED_FLANGE_HANGER,
    manufacturer=_SIMPSON,
    model="HUCQ1.81/11-SDS",
    fits_nominal=("1.75x11.875 LVL",),
    source="Simpson Strong-Tie HUCQ1.81/11-SDS — 14 ga, W 1-13/16\", H 11\", B 3\" (C-C-2026 "
           "p. 158, 1 3/4 x 11 7/8 row); p. 113: \"Designed and tested for installation at the "
           "end of a beam or on a post\", its SDS screws \"provided\"",
    allowable=AllowableLoads(
        uplift_lb=1310.0,
        download_lb=1800.0,
        load_duration_factor=1.0,
        species="SPF/HF header",
        fasteners="(10) SDS 1/4 x 1-3/4 into the header, (4) SDS 1/4 x 1-3/4 into the joist",
        citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2026, \"Face-Mount Hangers "
                  "- I-Joists, Glulam and SCL\" p. 158, HUCQ1.81/11-SDS row: uplift (160) 1,310, "
                  "SPF/HF floor (100) 1,800, snow (115) 2,070, roof (125) 2,250 lb. DF/SP: "
                  "2,500 / 2,875 / 3,125"),
    ),
)

#: The same LVL edge's other end, on a 2x8 rim it hangs 4 5/8" below: no hanger that deep has
#: a header to be fastened to there.
L70Z_LANDING_EDGE_ANGLE = StructuralHardware(
    tag="simpson-l70z-landing-edge-angle",
    name="L70Z reinforcing angle, 7 in (ZMAX), landing edge to rim",
    role=ROLE_LANDING_EDGE_ANGLE,
    manufacturer=_SIMPSON,
    model="L70Z",
    source="Simpson Strong-Tie L70Z — 16 ga, L 7\", legs 2-3/8\" (into the joist) x 1-3/8\" "
           "(C-C-2026 p. 313); one in the corner, as its \"Typical L50 Installation\" is drawn",
    allowable=AllowableLoads(
        download_lb=415.0,
        lateral_f2_lb=415.0,
        load_duration_factor=1.0,
        species="SPF/HF joist and rim",
        fasteners="(8) SD9112, four per leg (p. 313 fn. 6: same load as the 0.148 x 1-1/2 nail)",
        citation=("Simpson Strong-Tie Wood Construction Connectors C-C-2026, \"L/LS/GA\" p. 313, "
                  "L70 row, F1 and F2: SPF/HF floor (100) 415, snow (115) 475, roof (125) 510 lb. "
                  "DF/SP: 485 / 550 / 595. download_lb is F1, drawn vertical at a joist end. Fn. "
                  "4: both sides for F2 both ways"),
    ),
)
