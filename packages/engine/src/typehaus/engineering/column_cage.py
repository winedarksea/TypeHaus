"""A round cast column's cage, mix, cover and dowels, as its authored spec states them.

Read by ``deck_post`` and by every calculation that grades the joints at that column's head and
base."""

from __future__ import annotations

import re
from dataclasses import dataclass

from typehaus.engineering.pier_basis import _Pier
from typehaus.engineering.retaining_basis import _BAR, PRESUMPTIVE_FC_PSI


@dataclass(frozen=True)
class _Cage:
    """A parsed column cage: ``(4) #5 vertical, #3 ties @ 10" o.c.``"""

    count: int
    bar: int
    tie_bar: int
    tie_spacing_in: float

    @property
    def area_in2(self) -> float:
        return self.count * _BAR[self.bar][0]

    @property
    def bar_diameter_in(self) -> float:
        return _BAR[self.bar][1]

    @property
    def tie_diameter_in(self) -> float:
        return _BAR[self.tie_bar][1]


def parse_cage(spec: str | None) -> _Cage | None:
    """``'(4) #5 vertical, #3 ties @ 10" o.c.'`` -> ``_Cage(4, 5, 3, 10.0)``.

    Deliberately strict about the four things that carry meaning — bar count, bar size, tie
    size and tie spacing — and indifferent to everything around them, because the field is
    free text a house authors for a drawing. **A string this cannot read is reported as NO
    steel**, the conservative reading and the same contract
    ``retaining_basis.parse_reinforcement`` keeps for a wall.

    The wall's spec is a SPACING and this one is a COUNT, which is not an inconsistency: ACI
    bounds a column's steel by ``0.01Ag`` and its bar count by four, and neither question can
    be asked of a spacing.
    """
    if not spec:
        return None
    text = spec.strip()
    # Longitudinal: "(4) #5", "4-#5", "4 #5". The tie group is excluded by requiring the
    # count to precede the bar, which "#3 ties" never does.
    longitudinal = re.search(r"\(?\s*(\d+)\s*\)?\s*[-x]?\s*#\s*(\d+)", text)
    ties = re.search(r"#\s*(\d+)\s*(?:ties?|hoops?|stirrups?)\D*?@\s*([0-9]+(?:\.[0-9]+)?)",
                     text, re.IGNORECASE)
    if longitudinal is None or ties is None:
        return None
    count, bar = int(longitudinal.group(1)), int(longitudinal.group(2))
    tie_bar, spacing_in = int(ties.group(1)), float(ties.group(2))
    if bar not in _BAR or tie_bar not in _BAR or count <= 0 or spacing_in <= 0.0:
        return None
    return _Cage(count=count, bar=bar, tie_bar=tie_bar, tie_spacing_in=spacing_in)


def cage_for(pier: _Pier) -> _Cage | None:
    """The cage to grade: the structured ``ReinforcementSpec`` where one is authored, else
    the free-text string.

    **Structured first, free text second, never both.** A house that has authored a spec has
    said what it means, and re-reading the drawing string beside it is exactly how the two
    come to disagree without anybody noticing — which is what
    ``integrity.reinforcement_spec_agrees`` is there to catch when they do. Keeping
    :func:`parse_cage` as the fallback is what let every oracle test pass untouched on the
    day the struct arrived, and what lets a house migrate pour by pour rather than in one
    sweep.

    A cage needs a longitudinal COUNT and a tie SPACING to be gradeable at all — ACI bounds
    a column's steel by ``0.01Ag`` and its bar count by four, and neither question can be
    asked of a spacing. A struct missing either half is read as no cage, which is the same
    conservative contract the parser keeps for an unreadable string.
    """
    spec = getattr(pier, "reinforcement", None)
    if spec is None:
        return parse_cage(pier.vertical_reinforcement)
    longitudinal = ties = None
    for entry in getattr(spec, "bars", ()) or ():
        if entry.role == "vertical" and entry.count and entry.bar in _BAR:
            longitudinal = entry
        elif entry.role == "ties" and entry.spacing is not None and entry.bar in _BAR:
            ties = entry
    if longitudinal is None or ties is None:
        return None
    spacing_in = float(ties.spacing.inches)
    if spacing_in <= 0.0:
        return None
    return _Cage(count=longitudinal.count, bar=longitudinal.bar,
                 tie_bar=ties.bar, tie_spacing_in=spacing_in)


def dowel_entry(pier: _Pier):  # noqa: ANN201 — a BarSpec, typed loosely like `reinforcement`
    """The authored ``dowels`` row of this column's structured cage, or ``None``."""
    spec = getattr(pier, "reinforcement", None)
    return next((e for e in getattr(spec, "bars", ()) or () if e.role == "dowels"), None)


#: ACI 318-19 §20.5.1.3(a) — cast against and permanently in contact with ground is 3"; a
#: column exposed to weather takes 1-1/2". Used only when the house authors no cover.
DEFAULT_COVER_IN = 1.5


def _fc_psi(pier: _Pier) -> float:
    """The f'c to grade this pier on: the mix its assembly SPECIFIES, else the code floor.

    Before ``ConcreteSpec`` existed there was nowhere for a house to state a mix, so every
    concrete calc in this engine read one presumptive 3,000 psi and the catlin garden
    columns' real 5,000 psi F3+C2 durability mix was silently unread. Now a specified mix is
    read; the fallback stays, because 3,000 is the code minimum and assuming *more* than the
    floor is the unsafe direction.
    """
    return pier.specified_fc_psi or PRESUMPTIVE_FC_PSI


def _cover_in(pier: _Pier) -> float:
    """The cover to grade this pier on, in inches.

    Four sources in falling order of authority, resolved by ``resolve/concrete.cover_for``
    for the first two: the ``ReinforcementSpec.cover`` authored on the pier itself, the
    ``ConcreteSpec.cover`` on its assembly, the ``N" cover`` fragment scraped out of the
    free-text cage string, and the Code minimum. The schedule outranks the mix because cover
    is a property of a face and a mix is one ticket serving many faces. The regex is kept as
    the third rung so that a house which has not yet migrated a pour to a structured spec is
    graded exactly as it was before — migration is pour by pour, never one sweep.
    """
    if pier.specified_cover_in is not None:
        return pier.specified_cover_in
    return _authored_cover_in(pier.vertical_reinforcement)


def _authored_cover_in(spec: str | None) -> float:
    """The cover the house wrote into ``Post.vertical_reinforcement``, or the Code minimum.

    The field is free text for a drawing, so this reads a ``2" cover`` fragment out of it
    the same way ``parse_cage`` reads the four numbers that carry meaning. Cover changes the
    bar circle and therefore the lever arm, so a house that specifies 2" for durability
    should be graded on 2" and not quietly credited with 1-1/2"'s longer arm.

    Superseded by ``ConcreteSpec.cover`` where a pour authors one — see :func:`_cover_in`.
    """
    if not spec:
        return DEFAULT_COVER_IN
    found = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(?:\"|in\b|inch)\s*cover", spec,
                      re.IGNORECASE)
    return float(found.group(1)) if found else DEFAULT_COVER_IN
