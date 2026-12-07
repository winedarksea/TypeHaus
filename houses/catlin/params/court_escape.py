"""The court escape ladder's hatch hole in FS-SG-PORCH (2026-12-06).

`LAD-SG-ESCAPE` climbs W-SG-E1's court face under the porch and leaves through
`FURN-SG-ESCAPE-HATCH` (plan/court_ladder.py). This is the framed hole the hatch frame
sits in. Kept out of `sunken_garden.py`, which only names it in `FS-SG-PORCH.openings`.

North-south it is boxed by what may not move: the SE guard post's base (y -9'-0 3/4"..
south) and daybed line 003, a 3-ply whose south face is y -6'-7 1/2" (notes/court_daybed_anchor.md).
The resolver lays a single trimmer outboard of each long edge (R502.10.1: a header under
4' takes single members), so the north trimmer packs flush on line 003 and the south one
picks up the guard base's inner screw row. Lines 001/002 are cut and hung on one 2x12
header at x 23'-0"; the east edge is BM-SG-LDGE's face, which carries their stubs' place.
Oracle: notes/court_escape_ladder.md. Uids are minted by tool, not by `haus fmt`.
"""

from __future__ import annotations

from params.sunken_garden import COURT_X_FT
from typehaus import Connector, ConnectorKind, FloorOpening, FloorOpeningPurpose, ft, inch, pt

_LEDGER_FACE_FT = COURT_X_FT[1] - 1.5 / 12.0  # 26'-4 1/2": BM-SG-LDGE's court face
HATCH_X_FT = (23.0, _LEDGER_FACE_FT)
HATCH_Y_FT = (-(9.0 + 0.75 / 12.0), -6.75)

HATCH_OPENING = FloorOpening(
    uid="3K6XQFVY2T", tag="FO-SG-HATCH", purpose=FloorOpeningPurpose.HATCH,
    bearing_refs=("BM-SG-LDGE",),
    outline=(pt(ft(HATCH_X_FT[0]), ft(HATCH_Y_FT[0])), pt(ft(HATCH_X_FT[1]), ft(HATCH_Y_FT[0])),
             pt(ft(HATCH_X_FT[1]), ft(HATCH_Y_FT[1])), pt(ft(HATCH_X_FT[0]), ft(HATCH_Y_FT[1]))))

# Tail joists 001/002 run 13.25' to the header: over R502.10's 12', so framing anchors. The
# porch is wet, so stainless like the ledgers' (a spec: every hung end in that header).
HATCH_HEADER_HANGERS = Connector(
    uid="6C1Y6393XW", tag="CN-SG-LUS-HATCH", kind=ConnectorKind.JOIST_HANGER, size="LUS210SS",
    position=pt(ft(HATCH_X_FT[0] - 0.75 / 12.0), ft(-7.4375)), elevation=inch(0),
    connects=("SGFS01AAAA:header-FO-SG-HATCH-0", "FS-SG-PORCH"))

MAIN_ELEMENTS = [HATCH_OPENING, HATCH_HEADER_HANGERS]
