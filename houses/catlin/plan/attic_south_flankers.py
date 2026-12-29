# haus: editable
# The two small south attic windows: variant "attic-four-windows" only (variants.toml).
# plan/manifest.py leaves this file out of the base house, where the wall is plain.
# Placement rules: guide/windows-facade.md, Gables.

from typehaus import WallBacking, Window, from_node
from typehaus.model import ft, inch

SOUTH_FLANKER_WINDOWS = [
    Window(uid="CAX302AAAA", tag="WIN-A-S2", host="W-A-S2", type_ref="WT-2730-FIX",
           position=from_node("N-A-S1", ft(2, 2.25)), sill_height=ft(2, 2), header_spec="2-2x6"),   # ctr x 12'-0"
    # West jamb stands over D-S-BALCONY's header (notes/header_spans_r602_7.md).
    Window(uid="CAX303AAAA", tag="WIN-A-S3", host="W-A-S3", type_ref="WT-2730-FIX",
           position=from_node("N-A-S2", ft(4, 10.25)), sill_height=ft(2, 2), header_spec="2-2x6"),   # ctr x 24'-0"
]

SOUTH_FLANKER_BACKING = [
    # The 20 1/2" pier between two windows 4'-0" apart has an open bay between its kings, so the
    # short girts there need a flat 2x6 to screw to, tight to the sheathing.
    WallBacking(uid="MPPT87688P", tag="BK-A-S2-GIRT-24", wall_ref="W-A-S2", face="right",
                start=inch(56.75), length=inch(14.5), elevation=inch(23),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="677CH5BFFT", tag="BK-A-S2-GIRT-48", wall_ref="W-A-S2", face="right",
                start=inch(56.75), length=inch(14.5), elevation=inch(47),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="R3DJ4HKT09", tag="BK-A-S3-GIRT-24", wall_ref="W-A-S3", face="right",
                start=inch(40.75), length=inch(14.5), elevation=inch(23),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
    WallBacking(uid="8B18T9XQW3", tag="BK-A-S3-GIRT-48", wall_ref="W-A-S3", face="right",
                start=inch(40.75), length=inch(14.5), elevation=inch(47),
                height=inch(5.5), profile="2x6", material_ref="spf",
                purpose="girt screw block between the windows, against the sheathing"),
]
