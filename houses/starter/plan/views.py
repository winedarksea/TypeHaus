"""Starter authored detail slices — A-401+ (→ Permit-ready plan set Phase 6)."""

from typehaus import Slice, SliceKind, ft, pt

DETAIL_SLICES = [
    # Typical exterior wall section — south wall through the living room, footing to the
    # upper knee wall.
    Slice(uid="SVD901AAAA", tag="SL-D-WALLTYP", kind=SliceKind.DETAIL,
         title="Typical exterior wall section",
         cut_origin=pt(ft(6), ft(0)), cut_direction="y",
         crop=(pt(ft(-2), ft(-11)), pt(ft(7), ft(12)))),
]
