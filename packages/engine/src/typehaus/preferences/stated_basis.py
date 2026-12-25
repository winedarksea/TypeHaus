"""``[[stated_basis]]`` in ``preferences.toml``: a decision a calculation rests on, as the house
words it. ``engineering/house_bases.py`` prints each on the calculations it names."""

from __future__ import annotations

from dataclasses import dataclass

#: How the basis entered the design (``engineering.item.BasisKind``, lower case).
KINDS = ("owner_basis", "owner_accepted", "owner_reading", "specified")


@dataclass(frozen=True)
class HouseBasis:
    #: The calculation kinds that rest on it: ``["glulam_beam", "deck_post"]``.
    applies_to: tuple[str, ...]
    subject: str
    statement: str
    kind: str = "owner_basis"
    #: What it leaves out, or what would reopen it.
    reopens_if: str = ""
    #: Where it is recorded: a note, a drawing note, a catalog page.
    reference: str = ""
