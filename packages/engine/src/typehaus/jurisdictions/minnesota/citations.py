"""How Minnesota's own books word a model code citation (``JurisdictionProfile.cite``)."""

from __future__ import annotations

_FUEL_GAS = "IFGC 2018 (Minn. R. 1346)"

CITATIONS: tuple[tuple[str, str], ...] = (
    ("UPC 2018", "MN Plumbing Code (ch. 4714)"),
    ("UPC 2018 707.9", "2020 MN Plumbing Code (2018 UPC) 707.9"),
    ("UPC 904.1", "UPC 904.1 (MN 4714.0050)"),
    ("UPC 905.3", "MN 905.3"),
    ("UPC 1002.2", "MN 1002.2"),
    ("IMC 2018 ", "MN Mechanical Code (Minn. R. 1346.0050, IMC 2018) "),
    ("IFGC 2018 503.2.3 /", f"{_FUEL_GAS} 503.2.3 /"),
    ("IFGC 2018 503.4.1 /", f"{_FUEL_GAS} 503.4.1 /"),
    ("IFGC 2018 503.9;", f"{_FUEL_GAS} 503.9;"),
    ("IECC 2012 R403.4.2", "MN Rules 1322.0010 (2012 IECC) R403.4.2"),
    ("IRC 2018 R311.7.5.1 exception 1",
     "IRC 2018 R311.7.5.1 exception 1, unamended by Minn. R. 1309.0311"),
)
