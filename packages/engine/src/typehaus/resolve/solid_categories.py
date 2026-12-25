"""The ``SolidCategory`` registry: one row per ``ResolvedSolid.category`` and IR element kind.

A category is user-facing text (the 3D Inspector heading) AND a routing key read by the trade
axis, the IFC emitter, the elevations, the finish vocabulary, the bid packages and the
concrete-interference check. Those used to be seven hand-written tables, four of which failed
silently on a new category. They are derived from :mod:`.solid_category_table` now, and
:func:`solid_category` raises on a name nobody registered.

Leaf module: imports nothing from ``emit``.
"""

from __future__ import annotations

from typehaus.resolve.solid_category_row import SolidCategory
from typehaus.resolve.solid_category_table import ROWS


def _registry() -> dict[str, SolidCategory]:
    out: dict[str, SolidCategory] = {}
    for row in ROWS:
        if row.name in out:
            raise ValueError(f"solid category {row.name!r} registered twice")
        out[row.name] = row
    return out


SOLID_CATEGORIES: dict[str, SolidCategory] = _registry()


def solid_category(name: str) -> SolidCategory:
    """The registered row for ``name``; raises ``KeyError`` on an unregistered category."""
    try:
        return SOLID_CATEGORIES[name]
    except KeyError:
        raise KeyError(f"unregistered solid category {name!r}: add a row to "
                       "resolve/solid_category_table.py") from None


def categories_where(**match: object) -> frozenset[str]:
    """Names of every row whose fields equal ``match``."""
    return frozenset(row.name for row in SOLID_CATEGORIES.values()
                     if all(getattr(row, key) == value for key, value in match.items()))


# Every category a ``Slab`` resolves to; a set because the floor lookups ask per solid.
SLAB_FAMILY: frozenset[str] = frozenset(
    name for name, row in SOLID_CATEGORIES.items() if row.slab_family == "slab")


def in_slab_family(category: str) -> bool:
    """Any category a ``Slab`` resolves to — pour, deck, platform or band. Unregistered: no."""
    return category in SLAB_FAMILY


def is_pour_category(category: str) -> bool:
    """A cast pour (``SolidCategory.is_pour``). Unregistered: no."""
    row = SOLID_CATEGORIES.get(category)
    return row is not None and row.is_pour


def is_pour_slab(category: str) -> bool:
    """A ``Slab`` of kind ``pour`` — slab family and cast. Footings and pads are not."""
    row = SOLID_CATEGORIES.get(category)
    return row is not None and row.is_pour and row.slab_family == "slab"
