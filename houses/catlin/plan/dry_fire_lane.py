# haus: editable
from typehaus import ClearZone, Slice, SliceDimension, SliceKind, inch, pt

# The owner's minimum is 10 m long x 6' high.
# A thin paper target sits 1/16" proud of the south concrete face. The north limit
# is the inverter's actual front: 403 9/16" = 10.2504875 m of usable dry-fire length.
# Keep the inverter's working space free of fixed furniture. The lane crosses one open
# room since 2026-12-21, so nothing is excepted. All MEP clears 72" AFF.
DRY_FIRE_LANE = [
    ClearZone(uid="EN85FVSX1Q", tag="CZ-B-DRYFIRE",
              outline=(pt(inch(40.5), inch(8.0625)), pt(inch(68), inch(8.0625)),
                       pt(inch(68), inch(411.625)), pt(inch(40.5), inch(411.625))),
              bottom=inch(0), top=inch(72),
              purpose="10.25 m dry-fire lane down the open workshop",
              # required since the ERV moved east of the lane (2026-10-17)
              policy="required"),
    Slice(uid="18XSSZCHEA", tag="SL-S-DRYFIRE", kind=SliceKind.SECTION,
          title="Dry-fire lane section",
          cut_origin=pt(inch(54), inch(0)), cut_direction="y",
          # The usable length, target face to the inverter's front (C7-E8, D2-014).
          dimensions=(SliceDimension(start=pt(inch(8.0625), inch(-40)),
                                     end=pt(inch(411.625), inch(-40)), axis="u",
                                     at=inch(-40), text="{} usable"),),
          crop=(pt(inch(0), inch(-112)), pt(inch(420), inch(-10)))),
]
