# haus: editable
# IRC R602.10 braced wall panels, Method CS-WSP: every exterior wall is taped ZIP over its
# whole face, above and below every opening (R602.10.4.2). The marker is for `haus fmt`; a
# panel is a designation and nothing in the UI moves one.
#
# A panel is a full-height run between openings, measured off the resolved walls (stations
# from each wall's start node). A run under Table R602.10.5's minimum beside its opening is
# not authored (W-101's 20 7/8" west of D-101, W-103E's 18 1/2" corner and 26 7/8" pier).
# A run crossing a wall butt is authored per wall and merged by the resolver.
from typehaus import BracedWallPanel, inch

MAIN_BRACED_WALLS = [
    # BWL-W-101, south (y=0, west to east).
    BracedWallPanel(uid="R3EW884Q7W", tag="BWP-101W-0000", wall_ref="W-101W", start=inch(0), width=inch(50.5)),
    BracedWallPanel(uid="WT8D5GF74G", tag="BWP-101W-0078", wall_ref="W-101W", start=inch(77.5), width=inch(58.5)),
    BracedWallPanel(uid="S3NNTA7EXC", tag="BWP-101-0000", wall_ref="W-101", start=inch(59.25), width=inch(100.75)),
    BracedWallPanel(uid="4FCXR1QTT9", tag="BWP-101E-0000", wall_ref="W-101E", start=inch(0), width=inch(50.5)),
    BracedWallPanel(uid="FDFKVTDMB8", tag="BWP-101E-0078", wall_ref="W-101E", start=inch(77.5), width=inch(58.5)),
    # BWL-W-102, east (x=36', south to north).
    BracedWallPanel(uid="9G3W916S9N", tag="BWP-102-0000", wall_ref="W-102", start=inch(0), width=inch(66.5)),
    BracedWallPanel(uid="EQYZPD495Z", tag="BWP-102-0094", wall_ref="W-102", start=inch(93.5), width=inch(133)),
    BracedWallPanel(uid="YQM3PJ9YMC", tag="BWP-102-0254", wall_ref="W-102", start=inch(253.5), width=inch(58.5)),
    # BWL-W-103, north (y=26', east to west).
    BracedWallPanel(uid="6TS4S343TA", tag="BWP-103E-0111", wall_ref="W-103E", start=inch(110.75), width=inch(25.25)),
    BracedWallPanel(uid="NS2NV49H6Q", tag="BWP-103M-0000", wall_ref="W-103M", start=inch(0), width=inch(80)),
    BracedWallPanel(uid="PTWVBT4CMD", tag="BWP-103-0000", wall_ref="W-103", start=inch(0), width=inch(80)),
    BracedWallPanel(uid="89F54H6APY", tag="BWP-103W-0000", wall_ref="W-103W", start=inch(0), width=inch(50.5)),
    BracedWallPanel(uid="0B0YG3XB3Z", tag="BWP-103W-0078", wall_ref="W-103W", start=inch(77.5), width=inch(58.5)),
    # BWL-W-104, west (x=0, north to south).
    BracedWallPanel(uid="YFRCH59D0M", tag="BWP-104-0000", wall_ref="W-104", start=inch(0), width=inch(66.5)),
    BracedWallPanel(uid="2EAFF6PA59", tag="BWP-104-0094", wall_ref="W-104", start=inch(93.5), width=inch(62.5)),
    BracedWallPanel(uid="BTM46H0R6M", tag="BWP-104S-0000", wall_ref="W-104S", start=inch(0), width=inch(66.5)),
    BracedWallPanel(uid="HYSF20DK0V", tag="BWP-104S-0094", wall_ref="W-104S", start=inch(93.5), width=inch(62.5)),
]

# The upper storey: the gables between their windows, and the 18" knee walls whole except
# W-201D (under the dormer's windows) and W-203M, so each eave line is two panels (R602.10.2.3).
UPPER_BRACED_WALLS = [
    BracedWallPanel(uid="FGR5EX7MWP", tag="BWP-201W", wall_ref="W-201W"),
    BracedWallPanel(uid="HYCPFKEAKA", tag="BWP-201", wall_ref="W-201"),
    BracedWallPanel(uid="34XDV85CKH", tag="BWP-201E", wall_ref="W-201E"),
    BracedWallPanel(uid="C3Z93Y1Z35", tag="BWP-203E", wall_ref="W-203E"),
    BracedWallPanel(uid="Q61B2P0HE0", tag="BWP-203", wall_ref="W-203"),
    BracedWallPanel(uid="1T7ZAKQ6A2", tag="BWP-203W", wall_ref="W-203W"),
    BracedWallPanel(uid="7A40C485T8", tag="BWP-202-0000", wall_ref="W-202", start=inch(0), width=inch(97)),
    BracedWallPanel(uid="QYR9HYHHX5", tag="BWP-202-0127", wall_ref="W-202", start=inch(127), width=inch(29)),
    BracedWallPanel(uid="1VMJV6S9AM", tag="BWP-202N-0000", wall_ref="W-202N", start=inch(0), width=inch(33)),
    BracedWallPanel(uid="PFAX1CP6HD", tag="BWP-202N-0063", wall_ref="W-202N", start=inch(63), width=inch(93)),
    BracedWallPanel(uid="6WEZ7DMACC", tag="BWP-204-0000", wall_ref="W-204", start=inch(0), width=inch(97)),
    BracedWallPanel(uid="9VYV64CXCH", tag="BWP-204-0127", wall_ref="W-204", start=inch(127), width=inch(29)),
    BracedWallPanel(uid="1F8H25FCW8", tag="BWP-204S-0000", wall_ref="W-204S", start=inch(0), width=inch(33)),
    BracedWallPanel(uid="6EBXH6FFN0", tag="BWP-204S-0063", wall_ref="W-204S", start=inch(63), width=inch(93)),
]
