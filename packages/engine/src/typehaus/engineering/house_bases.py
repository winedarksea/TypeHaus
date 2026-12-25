"""What the house's owner stated or accepted, on the calculations that rest on it.

The engine words no owner decision of its own. ``preferences.toml [[stated_basis]]`` names the
calculation kinds each one reaches; :func:`with_house_bases` puts it on their records, after any
basis a calculation built from the house's own inputs (``owner_bases``).
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import replace

from typehaus.engineering.item import BasisKind, EngineeringRecord, StatedBasis
from typehaus.findings import HouseInputError


def structural_input(ctx: object, name: str) -> object | None:
    """``preferences.toml [structural] <name>``, or ``None`` where the house does not state it."""
    structural = getattr(getattr(ctx, "preferences", None), "structural", None)
    return getattr(structural, name, None)


def house_bases(ctx: object, kind: str) -> tuple[StatedBasis, ...]:
    rows = getattr(getattr(ctx, "preferences", None), "stated_bases", ())
    return tuple(StatedBasis(BasisKind[row.kind.upper()], row.subject, row.statement,
                             reopens_if=row.reopens_if, reference=row.reference)
                 for row in rows if kind in row.applies_to)


def with_house_bases(record: EngineeringRecord, ctx: object) -> EngineeringRecord:
    stated = house_bases(ctx, record.kind)
    return replace(record, bases=(*record.bases, *stated)) if stated else record


def refuse_unknown_kinds(ctx: object, kinds: Collection[str]) -> None:
    """A basis on a calculation nobody runs would silently print nowhere."""
    rows = getattr(getattr(ctx, "preferences", None), "stated_bases", ())
    if unknown := sorted({k for row in rows for k in row.applies_to} - set(kinds)):
        raise HouseInputError(f"preferences.toml [[stated_basis]] applies_to: no calculation is "
                              f"named {', '.join(unknown)}; known: {', '.join(sorted(kinds))}")
