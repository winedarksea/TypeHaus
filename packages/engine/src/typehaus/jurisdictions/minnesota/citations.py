"""How Minnesota's own books word a model code citation (``JurisdictionProfile.cite``), and
where they rule on their own."""

from __future__ import annotations

from typehaus.jurisdictions.local_rules import LocalRules, LocateRule

_FUEL_GAS = "IFGC 2018 (Minn. R. 1346)"

CITATIONS: tuple[tuple[str, str], ...] = (
    ("UPC 2018", "MN Plumbing Code (ch. 4714)"),
    ("UPC 2018 707.9", "2020 MN Plumbing Code (2018 UPC) 707.9"),
    ("UPC 402.5:", "UPC 402.5 (Minn. R. 4714.0050):"),
    ("UPC 904.1", "UPC 904.1 (MN 4714.0050)"),
    ("UPC 905.3", "MN 905.3"),
    ("UPC 1002.2", "MN 1002.2"),
    ("IRC 2018 Table M1601.1.1 (= IMC 2018 Table 603.4)",
     "IRC 2018 Table M1601.1.1 (= IMC 2018 Table 603.4, Minn. R. 1346)"),
    ("IMC 2018 ", "MN Mechanical Code (Minn. R. 1346.0050, IMC 2018) "),
    ("IFGC 2018 503.2.3 /", f"{_FUEL_GAS} 503.2.3 /"),
    ("IFGC 2018 503.4.1 /", f"{_FUEL_GAS} 503.4.1 /"),
    ("IFGC 2018 503.9;", f"{_FUEL_GAS} 503.9;"),
    ("IECC 2012 R403.4.2", "MN Rules 1322.0010 (2012 IECC) R403.4.2"),
    ("IRC 2018 R311.7.5.1 exception 1",
     "IRC 2018 R311.7.5.1 exception 1, unamended by Minn. R. 1309.0311"),
)

LOCAL_RULES = LocalRules(
    co_alarm="Minn. Stat. 299F.51",
    intake_height="MN 1322 R403.5.11",
    waterproofing="Minn. R. 1309.0406",
    wall_top="Minn. R. 1309.0404",
    wet_vent="MN Plumbing Board PB0225",
    radon="Minn. R. 1303.2400 to .2402",
    mechanical="MN 1346",
    notice_times="Minn. R. 1300.0210 subp. 4",
)

#: Minn. Stat. 216D.04: subd. 1a's 48 hours; subd. 3's 14 days, or six months under a written
#: refresh agreement, in calendar days.
LOCATE = LocateRule(name="Gopher State One Call", law="Minn. Stat. ch. 216D",
                    statute="Minn. Stat. 216D.04", arming_hours=48, ticket_days=14,
                    refresh_days=183, tolerance_ft=2.0)
