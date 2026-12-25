"""The code books the rules here are read from. A place lists the ones it adopts
(``JurisdictionProfile.books``) and a check names the one it needs (``@check(requires=)``).

One edition of each: a place on another edition leaves the book off its list, and the report
says which rules did not run for it.
"""

from __future__ import annotations

IRC = "irc-2018"
IMC = "imc-2018"
UPC = "upc-2018"
NEC = "nec-2026"
IECC = "iecc-2012"
#: Rules Minnesota wrote or rewrote. A model rule it only renumbers is the model book's.
MINNESOTA = "mn-2020"

#: Needs no adopted book: geometry, engineering, the house's own standards.
ANY = ""

#: Each book in a reader's words, for a place that does not adopt it.
TITLES: dict[str, str] = {
    IRC: "the 2018 IRC",
    IMC: "the 2018 IMC and IFGC",
    UPC: "the 2018 UPC",
    NEC: "the 2026 NEC",
    IECC: "the 2012 IECC, residential chapters",
    MINNESOTA: "another state's own rules",
}
MODEL_BOOKS: tuple[str, ...] = (IRC, IMC, UPC, NEC, IECC)
