"""What the house's owner stated or accepted, on the calculations that rest on it.

The engine words no owner decision of its own. ``preferences.toml [[stated_basis]]`` names the
calculation kinds each one reaches; :func:`with_house_bases` puts it on their records, after any
basis a calculation built from the house's own inputs (``owner_bases``).
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass, replace

from typehaus.engineering.item import BasisKind, EngineeringRecord, Quantity, StatedBasis
from typehaus.findings import HouseInputError

#: ``retaining_perched_snow_excluded`` in words, for the two records that rest on it.
SNOW_APART = "the house states snow and perched water never act together"


def structural_input(ctx: object, name: str) -> object | None:
    """``preferences.toml [structural] <name>``, or ``None`` where the house does not state it."""
    structural = getattr(getattr(ctx, "preferences", None), "structural", None)
    return getattr(structural, name, None)


def stated_flag(ctx: object, name: str, words: str) -> tuple[Quantity, ...]:
    """The input that pins a seal to a stated reason, or ``()`` where the house states none. A
    flag, not the wording: a reworded reason is the same decision."""
    return (Quantity(name, 1.0, "-", label=words),) if structural_input(ctx, name) else ()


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


@dataclass(frozen=True)
class LeanWall:
    width_in: float
    fc_psi: float


def lean_wall(ctx) -> tuple[LeanWall | None, str | None]:  # type: ignore[no-untyped-def]
    """``(the fallback the house states, the half of it that is missing)``."""
    keys = ("retaining_lean_wall_width_in", "retaining_lean_wall_fc_psi")
    width, fc = (structural_input(ctx, key) for key in keys)
    if width is not None and fc is not None:
        return LeanWall(float(width), float(fc)), None
    if width is None and fc is None:
        return None, None
    return None, (f"preferences.toml [structural] {keys[0] if width is None else keys[1]}: the "
                  f"other half of the lean-wall fallback the house states")
