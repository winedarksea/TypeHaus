"""The engineered-item table: one row per kind, its check and its permit line.

Every place's checklist takes these lines (:func:`permit_items`), and
``checks/structural/engineered_items.py`` registers the checks they name.
A line blocks iff its kind has a registered, non-deferred calculation.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.engineering import DEFERRALS
from typehaus.engineering.registry import has_calc
from typehaus.jurisdictions.profile import PermitItemSpec


@dataclass(frozen=True)
class ItemRow:
    """One engineering kind's check and its permit line."""

    name: str  # the check id is ``structural.<name>``
    kind: str
    doc: str
    subject: str
    code: str  # the finding's citation
    absent: str  # the earned N/A
    label: str  # the permit line
    code_refs: tuple[str, ...]  # the permit line's citations
    plain: str = ""  # the permit line in a homeowner's words

    @property
    def check_id(self) -> str:
        return f"structural.{self.name}"


ROWS: tuple[ItemRow, ...] = (
    ItemRow("base_rotation", "base_rotation",
            "Base STIFFNESS of a fixed cast column — the sway its rotating footing adds.",
            "the fixed column base's rotational stiffness and the sway it adds",
            "ACI 318-19 §6.6.4; IBC 2018 §1806.3.4",
            "no cast column in this plan is fixed at its base",
            "Fixed column base rotation (stiffness and sway)",
            ("ACI 318-19 §6.6.4", "ACI 318-19 §6.2.5.3", "IBC 2018 §1806.3.4"),
            plain="Fixed column bases, stiffness and sway"),
    ItemRow("deck_tie", "deck_tie",
            "A deck braced by a tie to a concrete wall, and whether the tie carries it.",
            "the tie bracing this deck to a concrete wall — every load on the deck, "
            "torsion included, against the tie part's published allowables",
            "the tie part's evaluation report; ASCE 7-16 §29.3; IRC R301.5",
            "no deck in this plan is tied to a concrete wall",
            "Deck lateral tie to a concrete wall",
            ("IRC R301.5", "ASCE 7-16 §29.3", "the tie part's evaluation report"),
            plain="Deck ties to the concrete wall"),
    ItemRow("column_head_joint", "column_head_joint",
            "The joint at a lateral-system column's head: connector, shear, torsion, seat.",
            "the column head joint — connector capacity, column shear and torsion, "
            "and bearing at the beam seat",
            "ACI 318-19 §22.5, §22.7, §22.8",
            "no cast column in this plan is a lateral system",
            "Cast column head joint (connector, shear, torsion)",
            ("ACI 318-19 §22.5", "ACI 318-19 §22.7", "ACI 318-19 §22.8"),
            plain="Connections at concrete column heads"),
    ItemRow("steel_post", "steel_post",
            "A steel HSS post pinned under a roof header: section, saddle and base anchors.",
            "the steel post — flexural buckling, wall slenderness, the saddle's bolts in "
            "the header and the base plate's anchors in the pier",
            "AISC 360-16 §E3, §E7, §H1; AWC NDS 2018 §12.3; ACI 318-19 Ch. 17",
            "no steel post in this plan carries a roof header",
            "Steel HSS roof post (section, saddle, base)",
            ("AISC 360-16 §E3", "AWC NDS 2018 §12.3", "ACI 318-19 Ch. 17")),
    ItemRow("wood_roof_post", "wood_roof_post",
            "A pinned wood roof post in the weather: wet-service column, cap, base, pier anchor.",
            "the wood post's axial and drag capacity and its head, base and pier-anchor loads",
            "AWC NDS 2018 §3.7, §3.9; ICC-ES ESR-2604; ACI 318-19 Ch. 17",
            "no free-standing wood post in this plan carries a roof header",
            "Exposed wood roof post (column, cap, base, anchor)",
            ("AWC NDS 2018 §3.7", "ICC-ES ESR-2604", "ACI 318-19 Ch. 17"),
            plain="Treated wood roof posts, caps and bases"),
    ItemRow("ridge_post", "ridge_post",
            "A sawn wood post under a ridge beam: dry-service column stability at its grade.",
            "the ridge post's axial capacity at its authored species and grade",
            "AWC NDS 2018 §3.7.1; NDS Supplement Table 4D",
            "no sawn wood post in this plan carries a ridge beam",
            "Wood ridge post (column stability)",
            ("AWC NDS 2018 §3.7.1", "NDS 2018 Supplement Table 4D")),
    ItemRow("veneer_beam", "veneer_beam",
            "A cast beam carrying a masonry wythe between two walls.",
            "a cast beam carrying a masonry wythe — flexure, shear, torsion, "
            "deflection and end anchorage",
            "ACI 318-19 §9, §22.7, §24.2, §25.4.3",
            "no footingless wall in this plan carries another wall on its top over a "
            "span (a wall bedded on stone is a footing, not a span)",
            "Cast beam carrying a masonry veneer",
            ("ACI 318-19 §9.5", "ACI 318-19 §22.7", "ACI 318-19 §24.2.2",
             "ACI 318-19 §25.4.3", "TMS 402-22 §13.1.2.3")),
    ItemRow("veneer_anchor", "veneer_anchor",
            "The ties of an anchored masonry wythe standing past the adopted IRC tie table.",
            "masonry veneer ties past the adopted IRC Table R703.8.4(1) — detailed to a "
            "later edition's row, a dependency on the code in force at permit application, "
            "else an R104.11 request",
            "IRC R703.8.4, Table R703.8.4(1); IRC R104.11",
            "every anchored masonry wythe in this plan is inside the adopted IRC's "
            "Table R703.8.4(1)",
            "Masonry veneer ties beyond the IRC tie table",
            ("IRC R703.8.4", "IRC Table R703.8.4(1)", "IRC R104.11")),
    ItemRow("thermal_break", "thermal_break_transfer",
            "An isolation joint between two separately founded pours — the board and its thrust.",
            "an isolation board between separately founded pours — the board's "
            "strain and the thrust it passes along the house's lateral path",
            "ACI 347R-14; ACI 318-19 §22.3; ASTM C578",
            "no isolation board in this plan separates two pours",
            "Isolation joint between separately founded pours",
            ("ACI 347R-14", "ACI 318-19 §22.3", "ASTM C578"),
            plain="Isolation joint between separate foundations"),
)


def is_blocking(kind: str) -> bool:
    """A registered calculation gates; a deferred or uncomputed kind is UNKNOWN and cannot."""
    return has_calc(kind) and kind not in DEFERRALS


def permit_items() -> tuple[PermitItemSpec, ...]:
    return tuple(PermitItemSpec(r.label, (r.check_id,), r.code_refs,
                                blocking=is_blocking(r.kind), plain=r.plain) for r in ROWS)
