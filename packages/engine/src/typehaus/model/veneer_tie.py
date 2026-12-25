"""The tie an anchored masonry veneer is detailed with: one ``VeneerTieStandard`` per plan.

``checks/structural/veneer_cavity.py`` grades it and ``typehaus/veneer_ties.py`` holds the code's
tables. A house with a veneer and none is UNKNOWN there; ``library/veneer.py`` offers one.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import Element
from typehaus.model.registry import register_constructor, register_element


@register_element
class VeneerTieStandard(Element):
    #: The TMS 402-22 Table 6 row the tie is graded at (``veneer_ties.TIE_TABLE_6``).
    kind: Literal["adjustable_slotted", "adjustable_pintle"]
    #: The product, and why it is read at that row; printed in the finding.
    reading: str
    #: The IRC edition whose Table R703.8.4(1) row the tie is built to, and that row's detail.
    #: It may be later than the adopted one, whose table can stop short of the cavity.
    detail_irc_year: int
    detail: str
    #: Brick and mortar on the base flashing. None grades at a stated upper bound of 1.0.
    friction_on_flashing: float | None = None
    source: str | None = None


register_constructor("VeneerTieStandard", VeneerTieStandard)
