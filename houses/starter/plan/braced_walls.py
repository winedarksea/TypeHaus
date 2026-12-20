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
    BracedWallPanel(uid="C34DBXECCN", tag="BWP-101-0000", wall_ref="W-101", start=inch(0), width=inch(9), method="WSP"),
    BracedWallPanel(uid="SNZXWVQRKN", tag="BWP-101-0047", wall_ref="W-101", start=inch(47.24), width=inch(62.76), method="WSP"),
    BracedWallPanel(uid="CVNBE7CCNA", tag="BWP-101E-0000", wall_ref="W-101E", start=inch(0), width=inch(34.5), method="WSP"),
    BracedWallPanel(uid="EH7B2Q103S", tag="BWP-101E-0061", wall_ref="W-101E", start=inch(61.5), width=inch(53), method="WSP"),
    BracedWallPanel(uid="NR3NYSHAZZ", tag="BWP-102-0000", wall_ref="W-102", start=inch(0), width=inch(66.5), method="WSP"),
    BracedWallPanel(uid="11JP1JMXKT", tag="BWP-102-0094", wall_ref="W-102", start=inch(93.5), width=inch(72.5), method="WSP"),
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
    BracedWallPanel(uid="95SYAD9S92", tag="BWP-104S-0000", wall_ref="W-104S", start=inch(0), width=inch(66.5), method="WSP"),
    BracedWallPanel(uid="BW8XVQZFPE", tag="BWP-104S-0094", wall_ref="W-104S", start=inch(93.5), width=inch(62.5), method="WSP"),
]

UPPER_BRACED_WALLS = [
    BracedWallPanel(uid="S388XD3XYJ", tag="BWP-201W-0000", wall_ref="W-201W", start=inch(0), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="ZCBBE8H1WS", tag="BWP-201W-0078", wall_ref="W-201W", start=inch(77.5), width=inch(58.5), method="WSP"),
    BracedWallPanel(uid="8RGCZ6PYZB", tag="BWP-201-0000", wall_ref="W-201", start=inch(0), width=inch(34.5), method="WSP"),
    BracedWallPanel(uid="H3FBRAWR80", tag="BWP-201-0061", wall_ref="W-201", start=inch(61.5), width=inch(48.5), method="WSP"),
    BracedWallPanel(uid="6GPCMWY8S6", tag="BWP-201E-0000", wall_ref="W-201E", start=inch(0), width=inch(34.5), method="WSP"),
    BracedWallPanel(uid="3YERB1GXYK", tag="BWP-201E-0061", wall_ref="W-201E", start=inch(61.5), width=inch(53), method="WSP"),
    BracedWallPanel(uid="05DK17NYP8", tag="BWP-202-0000", wall_ref="W-202", start=inch(0), width=inch(65), method="WSP"),
    BracedWallPanel(uid="WVKMM9ESN1", tag="BWP-202-0095", wall_ref="W-202", start=inch(95), width=inch(145), method="WSP"),
    BracedWallPanel(uid="NW437J0ZNE", tag="BWP-202N-0000", wall_ref="W-202N", method="WSP"),
    BracedWallPanel(uid="2DYWCCY0XD", tag="BWP-203E-0000", wall_ref="W-203E", method="WSP"),
    BracedWallPanel(uid="8SPQHFP18F", tag="BWP-203K-0000", wall_ref="W-203K", start=inch(0), width=inch(22), method="WSP"),
    BracedWallPanel(uid="JGP03MV1KB", tag="BWP-203K-0042", wall_ref="W-203K", start=inch(42), width=inch(28.87), method="WSP"),
    BracedWallPanel(uid="J1F38TJ2V9", tag="BWP-203M-0000", wall_ref="W-203M", start=inch(0), width=inch(22), method="WSP"),
    BracedWallPanel(uid="RTNQEFB5R0", tag="BWP-203M-0042", wall_ref="W-203M", start=inch(42), width=inch(24), method="WSP"),
    BracedWallPanel(uid="84XQW5SDFR", tag="BWP-203-0000", wall_ref="W-203", method="WSP"),
    BracedWallPanel(uid="AE4FYYN6ZG", tag="BWP-203W-0000", wall_ref="W-203W", start=inch(0), width=inch(50.5), method="WSP"),
    BracedWallPanel(uid="0WCM04NP67", tag="BWP-203W-0078", wall_ref="W-203W", start=inch(77.5), width=inch(58.5), method="WSP"),
    BracedWallPanel(uid="C3Y68ZGHWE", tag="BWP-204-0000", wall_ref="W-204", start=inch(0), width=inch(49), method="WSP"),
    BracedWallPanel(uid="RK6PAAGSZX", tag="BWP-204-0079", wall_ref="W-204", start=inch(79), width=inch(53), method="WSP"),
    BracedWallPanel(uid="NCDNE6X38Q", tag="BWP-204C-0000", wall_ref="W-204C", method="WSP"),
    BracedWallPanel(uid="1XXMJAM90N", tag="BWP-204D-0000", wall_ref="W-204D", method="WSP"),
    BracedWallPanel(uid="98ZGYEV78F", tag="BWP-204S-0000", wall_ref="W-204S", start=inch(0), width=inch(49), method="WSP"),
    BracedWallPanel(uid="WDRQXC96H0", tag="BWP-204S-0079", wall_ref="W-204S", start=inch(79), width=inch(53), method="WSP"),
]
