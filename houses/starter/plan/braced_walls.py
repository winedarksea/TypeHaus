# haus: editable
# IRC R602.10 braced wall panels, Method WSP (intermittent): ZIP-R is listed for WSP only,
# never CS-WSP (Huber HUB 3021, notes/p0_reads.md). Every full-height pier between openings
# is a panel; a run crossing a wall butt is authored per wall and merged by the resolver.
# The two 44 1/2" piers at W-101E/W-201E's east ends are under R602.10.5's 48" and stand alone,
# so they are not authored. The marker is for `haus fmt`; nothing in the UI moves a panel.
from typehaus import BracedWallPanel, inch

MAIN_BRACED_WALLS = [
    BracedWallPanel(uid="WB506W4NTA", tag="BWP-101W-0000", wall_ref="W-101W", start=inch(0), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="7AS1KWAAZJ", tag="BWP-101W-0078", wall_ref="W-101W", start=inch(77.5), width=inch(58.5), method="WSP"),
    BracedWallPanel(uid="CVNBE7CCNA", tag="BWP-101E-0000", wall_ref="W-101E", start=inch(39.5), width=inch(69), method="WSP"),
    BracedWallPanel(uid="EH7B2Q103S", tag="BWP-101E-0061", wall_ref="W-101E", start=inch(135.5), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="NR3NYSHAZZ", tag="BWP-102-0000", wall_ref="W-102", start=inch(0), width=inch(166), method="WSP"),
    BracedWallPanel(uid="T2QS46NZD7", tag="BWP-102-0204", wall_ref="W-102", start=inch(204.24), width=inch(107.76), method="WSP"),
    BracedWallPanel(uid="1DZZXS8D2R", tag="BWP-103E-0000", wall_ref="W-103E", start=inch(0), width=inch(66.5), method="WSP"),
    BracedWallPanel(uid="YFY53FJ7F3", tag="BWP-103E-0094", wall_ref="W-103E", start=inch(93.5), width=inch(92.5), method="WSP"),
    BracedWallPanel(uid="MPT7FZVMN3", tag="BWP-103M-0000", wall_ref="W-103M", start=inch(0), width=inch(22), method="WSP"),
    BracedWallPanel(uid="HCS305K8VQ", tag="BWP-103M-0042", wall_ref="W-103M", start=inch(42), width=inch(24), method="WSP"),
    BracedWallPanel(uid="1TXV7HTS6T", tag="BWP-103-0000", wall_ref="W-103", method="WSP"),
    BracedWallPanel(uid="5A4PN4CPYK", tag="BWP-103W-0000", wall_ref="W-103W", start=inch(0), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="F5JPT24REP", tag="BWP-103W-0078", wall_ref="W-103W", start=inch(77.5), width=inch(58.5), method="WSP"),
    BracedWallPanel(uid="9WWA5WAQAM", tag="BWP-104-0000", wall_ref="W-104", start=inch(0), width=inch(66.5), method="WSP"),
    BracedWallPanel(uid="5X5GZN1QTQ", tag="BWP-104-0094", wall_ref="W-104", start=inch(93.5), width=inch(62.5), method="WSP"),
    BracedWallPanel(uid="95SYAD9S92", tag="BWP-104S-0000", wall_ref="W-104S", start=inch(0), width=inch(62.5), method="WSP"),
    BracedWallPanel(uid="BW8XVQZFPE", tag="BWP-104S-0090", wall_ref="W-104S", start=inch(89.5), width=inch(66.5), method="WSP"),
]

# The garage (decision 171): its N and E walls two WSP panels each, one at each end; the door
# wall's three piers are R602.10.6.4 CS-PF portal frames (16" at 8') on its continuous ZIP.
# The door wall's west end tees into W-102's sheathed panel BWP-102-0000: that is its
# Figure R602.10.7 return.
GARAGE_BRACED_WALLS = [
    BracedWallPanel(uid="WZV704TQHX", tag="BWP-1G-N-0000", wall_ref="W-1G-N", start=inch(0), width=inch(96), method="WSP"),
    BracedWallPanel(uid="8HK9YDME2X", tag="BWP-1G-N-0191", wall_ref="W-1G-N", start=inch(190.5625), width=inch(96), method="WSP"),
    BracedWallPanel(uid="8W73RC7Z3N", tag="BWP-1G-E-0000", wall_ref="W-1G-E", start=inch(0), width=inch(96), method="WSP"),
    BracedWallPanel(uid="EGDS2CAQ23", tag="BWP-1G-E-0168", wall_ref="W-1G-E", start=inch(168), width=inch(96), method="WSP"),
    BracedWallPanel(uid="R15071CJ1W", tag="BWP-1G-S-0000", wall_ref="W-1G-S", start=inch(0), width=inch(17.5), method="CS-PF"),
    BracedWallPanel(uid="N3H8T10FEY", tag="BWP-1G-S-0126", wall_ref="W-1G-S", start=inch(125.5), width=inch(36), method="CS-PF"),
    BracedWallPanel(uid="BDQ7ZF60MG", tag="BWP-1G-S-0270", wall_ref="W-1G-S", start=inch(269.5), width=inch(17.06), method="CS-PF"),
]


UPPER_BRACED_WALLS = [
    BracedWallPanel(uid="S388XD3XYJ", tag="BWP-201W-0000", wall_ref="W-201W", start=inch(0), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="ZCBBE8H1WS", tag="BWP-201W-0078", wall_ref="W-201W", start=inch(77.5), width=inch(58.5), method="WSP"),
    BracedWallPanel(uid="6GPCMWY8S6", tag="BWP-201E-0000", wall_ref="W-201E", start=inch(39.5), width=inch(69), method="WSP"),
    BracedWallPanel(uid="HSW8JHTJPV", tag="BWP-201E-0135", wall_ref="W-201E", start=inch(135.5), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="05DK17NYP8", tag="BWP-202-0000", wall_ref="W-202", start=inch(0), width=inch(65), method="WSP"),
    BracedWallPanel(uid="WVKMM9ESN1", tag="BWP-202-0095", wall_ref="W-202", start=inch(95), width=inch(73), method="WSP"),
    BracedWallPanel(uid="NW437J0ZNE", tag="BWP-202N-0000", wall_ref="W-202N", method="WSP"),
    BracedWallPanel(uid="2DYWCCY0XD", tag="BWP-203E-0000", wall_ref="W-203E", method="WSP"),
    BracedWallPanel(uid="JGP03MV1KB", tag="BWP-203K-0030", wall_ref="W-203K", start=inch(30), width=inch(66), method="WSP"),
    BracedWallPanel(uid="J1F38TJ2V9", tag="BWP-203M-0000", wall_ref="W-203M", start=inch(0), width=inch(22), method="WSP"),
    BracedWallPanel(uid="RTNQEFB5R0", tag="BWP-203M-0042", wall_ref="W-203M", start=inch(42), width=inch(24), method="WSP"),
    BracedWallPanel(uid="84XQW5SDFR", tag="BWP-203-0000", wall_ref="W-203", method="WSP"),
    BracedWallPanel(uid="AE4FYYN6ZG", tag="BWP-203W-0000", wall_ref="W-203W", start=inch(0), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="0WCM04NP67", tag="BWP-203W-0078", wall_ref="W-203W", start=inch(77.5), width=inch(58.5), method="WSP"),
    BracedWallPanel(uid="C3Y68ZGHWE", tag="BWP-204-0000", wall_ref="W-204", start=inch(0), width=inch(65), method="WSP"),
    BracedWallPanel(uid="RK6PAAGSZX", tag="BWP-204-0095", wall_ref="W-204", start=inch(95), width=inch(37), method="WSP"),
    BracedWallPanel(uid="NCDNE6X38Q", tag="BWP-204C-0000", wall_ref="W-204C", method="WSP"),
    BracedWallPanel(uid="1XXMJAM90N", tag="BWP-204D-0000", wall_ref="W-204D", method="WSP"),
    BracedWallPanel(uid="98ZGYEV78F", tag="BWP-204S-0000", wall_ref="W-204S", start=inch(0), width=inch(37), method="WSP"),
    BracedWallPanel(uid="WDRQXC96H0", tag="BWP-204S-0067", wall_ref="W-204S", start=inch(67), width=inch(65), method="WSP"),
]
