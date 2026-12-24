"""Starter authored detail slices — A-401+ (→ Permit-ready plan set Phase 6)."""

from typehaus import Slice, SliceKind, ft, inch, pt

DETAIL_SLICES = [
    # Typical exterior wall section: the south wall between the sunken patio and WIN-110,
    # footing to the raised heel. x=126.4: past the patio's footing (126), short of the joist at 128
    # and of W-120's blocking.
    Slice(uid="SVD901AAAA", tag="SL-D-WALLTYP", kind=SliceKind.DETAIL,
         title="Typical exterior wall section",
         cut_origin=pt(inch(126.4), ft(0)), cut_direction="y",
         crop=(pt(ft(-2.75), ft(-11)), pt(ft(7), ft(22)))),
]
