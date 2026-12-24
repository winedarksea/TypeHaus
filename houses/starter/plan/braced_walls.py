# haus: editable
# IRC R602.10 braced wall panels, Method WSP (intermittent): ZIP-R is listed for WSP only,
# never CS-WSP (Huber HUB 3021, notes/p0_reads.md). Every full-height pier between openings
# is a panel; a run crossing a wall butt is authored per wall and merged by the resolver.
# The two 44 1/4" piers at W-101E/W-201E's east ends are under R602.10.5's 48" and stand alone,
# so they are not authored. The marker is for `haus fmt`; nothing in the UI moves a panel.
from typehaus import BracedWallPanel, Connector, ConnectorKind, inch, pt

MAIN_BRACED_WALLS = [
    BracedWallPanel(uid="WB506W4NTA", tag="BWP-101W-0000", wall_ref="W-101W", start=inch(0), width=inch(50.25), method="WSP"),
    BracedWallPanel(uid="7AS1KWAAZJ", tag="BWP-101W-0078", wall_ref="W-101W", start=inch(77.75), width=inch(58.25), method="WSP"),
    BracedWallPanel(uid="CVNBE7CCNA", tag="BWP-101E-0000", wall_ref="W-101E", start=inch(39.75), width=inch(68.5), method="WSP"),
    BracedWallPanel(uid="EH7B2Q103S", tag="BWP-101E-0061", wall_ref="W-101E", start=inch(135.75), width=inch(50.25), method="WSP"),
    BracedWallPanel(uid="NR3NYSHAZZ", tag="BWP-102-0000", wall_ref="W-102", start=inch(0), width=inch(166), method="WSP"),
    BracedWallPanel(uid="T2QS46NZD7", tag="BWP-102-0204", wall_ref="W-102", start=inch(204.24), width=inch(107.76), method="WSP"),
    BracedWallPanel(uid="1DZZXS8D2R", tag="BWP-103E-0000", wall_ref="W-103E", method="WSP"),
    BracedWallPanel(uid="YFY53FJ7F3", tag="BWP-103K-0061", wall_ref="W-103K", start=inch(77.75), width=inch(50.25), method="WSP"),
    BracedWallPanel(uid="02C49THA2B", tag="BWP-103K-0000", wall_ref="W-103K", start=inch(0), width=inch(50.25), method="WSP"),
    BracedWallPanel(uid="MPT7FZVMN3", tag="BWP-103M-0000", wall_ref="W-103M", method="WSP"),
    BracedWallPanel(uid="1TXV7HTS6T", tag="BWP-103-0000", wall_ref="W-103", method="WSP"),
    BracedWallPanel(uid="F5JPT24REP", tag="BWP-103W-0046", wall_ref="W-103W", start=inch(45.75), width=inch(90.25), method="WSP"),
    BracedWallPanel(uid="9WWA5WAQAM", tag="BWP-104-0000", wall_ref="W-104", start=inch(0), width=inch(66.25), method="WSP"),
    BracedWallPanel(uid="5X5GZN1QTQ", tag="BWP-104-0094", wall_ref="W-104", start=inch(93.75), width=inch(62.25), method="WSP"),
    BracedWallPanel(uid="95SYAD9S92", tag="BWP-104S-0000", wall_ref="W-104S", start=inch(0), width=inch(62.25), method="WSP"),
    BracedWallPanel(uid="BW8XVQZFPE", tag="BWP-104S-0090", wall_ref="W-104S", start=inch(89.75), width=inch(66.25), method="WSP"),
]

# The garage (decision 171): its N and E walls two WSP panels each, one at each end. The door
# wall is Method CS-G (panels beside a garage door under roof load only) on its two end piers;
# the 12" middle pier is no panel. Gypsum inside and 9' sheets are part of the method. Its west
# end butts W-102's face, which Figure R602.10.7 does not draw as a corner return, so that panel
# takes the figure's 800 lb hold-down (end condition 2).
GARAGE_BRACED_WALLS = [
    BracedWallPanel(uid="WZV704TQHX", tag="BWP-1G-N-0000", wall_ref="W-1G-N", start=inch(0), width=inch(96), method="WSP"),
    BracedWallPanel(uid="8HK9YDME2X", tag="BWP-1G-N-0191", wall_ref="W-1G-N", start=inch(190.5625), width=inch(96), method="WSP"),
    BracedWallPanel(uid="8W73RC7Z3N", tag="BWP-1G-E-0000", wall_ref="W-1G-E", start=inch(0), width=inch(96), method="WSP"),
    BracedWallPanel(uid="EGDS2CAQ23", tag="BWP-1G-E-0168", wall_ref="W-1G-E", start=inch(168), width=inch(96), method="WSP"),
    BracedWallPanel(uid="R15071CJ1W", tag="BWP-1G-S-0000", wall_ref="W-1G-S", start=inch(0), width=inch(34), method="CS-G", hold_down_ref="CN-1G-BWHD-SW"),
    BracedWallPanel(uid="BDQ7ZF60MG", tag="BWP-1G-S-0270", wall_ref="W-1G-S", start=inch(262), width=inch(24.5625), method="CS-G",
                    note="24 5/16 in minimum: the door cannot move east"),
]

# HTT4 on the end pack's east face over a cast-in SSTB16: rod 1 5/16" off the stud, 1 3/4" off the
# stem's outer face, 5 3/4" from the stem's end (Simpson C-C-2026 p. 63 and p. 43).
GARAGE_BRACED_CONNECTORS = [
    Connector(uid="7TB10FJMZX", tag="CN-1G-BWHD-SW", kind=ConnectorKind.HOLD_DOWN,
              position=pt(inch(437.75), inch(49.75)), elevation=inch(-11.875),
              size="HTT4", axis="x", connects=("W-1G-S", "W-GF-S1"),
              source="HTT4, (18) 0.148 x 1-1/2 nails into the east face of W-1G-S's end pack; seat on the sill over CN-1G-BWAB-SW. Nut finger tight plus 1/3-1/2 turn by hand (C-C-2026 general note f)."),
    Connector(uid="6WDQKNGWEZ", tag="CN-1G-BWAB-SW", kind=ConnectorKind.ANCHOR_BOLT,
              position=pt(inch(437.75), inch(49.75)), elevation=inch(-13.375),
              size="SSTB16", connects=("W-GF-S1", "W-1G-S"),
              source="SSTB16 end installation, embedment line at the stem top, AnchorMate holder; #4 bar 3-5in below the top (C-C-2026 p. 43)."),
]


UPPER_BRACED_WALLS = [
    BracedWallPanel(uid="S388XD3XYJ", tag="BWP-201W-0000", wall_ref="W-201W", start=inch(0), width=inch(50.25), method="WSP"),
    BracedWallPanel(uid="ZCBBE8H1WS", tag="BWP-201W-0078", wall_ref="W-201W", start=inch(77.75), width=inch(58.25), method="WSP"),
    BracedWallPanel(uid="6GPCMWY8S6", tag="BWP-201E-0000", wall_ref="W-201E", start=inch(39.75), width=inch(68.5), method="WSP"),
    BracedWallPanel(uid="HSW8JHTJPV", tag="BWP-201E-0135", wall_ref="W-201E", start=inch(135.75), width=inch(50.25), method="WSP"),
    BracedWallPanel(uid="05DK17NYP8", tag="BWP-202-0000", wall_ref="W-202", start=inch(0), width=inch(65), method="WSP"),
    BracedWallPanel(uid="WVKMM9ESN1", tag="BWP-202-0095", wall_ref="W-202", start=inch(95), width=inch(73), method="WSP"),
    BracedWallPanel(uid="NW437J0ZNE", tag="BWP-202N-0000", wall_ref="W-202N", method="WSP"),
    BracedWallPanel(uid="2DYWCCY0XD", tag="BWP-203E-0000", wall_ref="W-203E", method="WSP"),
    BracedWallPanel(uid="JGP03MV1KB", tag="BWP-203K-0000", wall_ref="W-203K", start=inch(0), width=inch(70), method="WSP"),
    BracedWallPanel(uid="J1F38TJ2V9", tag="BWP-203M-0000", wall_ref="W-203M", method="WSP"),
    BracedWallPanel(uid="84XQW5SDFR", tag="BWP-203-0000", wall_ref="W-203", method="WSP"),
    BracedWallPanel(uid="0WCM04NP67", tag="BWP-203W-0046", wall_ref="W-203W", start=inch(45.75), width=inch(90.25), method="WSP"),
    BracedWallPanel(uid="C3Y68ZGHWE", tag="BWP-204-0000", wall_ref="W-204", start=inch(0), width=inch(65), method="WSP"),
    BracedWallPanel(uid="RK6PAAGSZX", tag="BWP-204-0095", wall_ref="W-204", start=inch(95), width=inch(37), method="WSP"),
    BracedWallPanel(uid="NCDNE6X38Q", tag="BWP-204C-0000", wall_ref="W-204C", method="WSP"),
    BracedWallPanel(uid="1XXMJAM90N", tag="BWP-204D-0000", wall_ref="W-204D", method="WSP"),
    BracedWallPanel(uid="98ZGYEV78F", tag="BWP-204S-0000", wall_ref="W-204S", start=inch(0), width=inch(37), method="WSP"),
    BracedWallPanel(uid="WDRQXC96H0", tag="BWP-204S-0067", wall_ref="W-204S", start=inch(67), width=inch(65), method="WSP"),
]
