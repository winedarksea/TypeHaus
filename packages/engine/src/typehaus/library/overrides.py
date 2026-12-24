"""House-side overrides of library catalog items.

A library item cannot name a house-owned ``Product`` (every other house would resolve the tag
to nothing), and a house appending a duplicate tag is shadowed for geometry yet wins in
``product_labels``. The seam is a same-tag row: wrap the library items in the house manifest.

- ``with_product_refs`` / ``with_updates``: change some fields of a library row.
- ``with_replacements``: swap in a whole row of the house's own.
- ``with_house_rows``: the library's rows, then the house's, which win any shared tag.

The first three keep the catalog's order and raise on a tag that matches nothing: a silent
miss is the override not applying.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any, TypeVar

T = TypeVar("T", bound=Any)


def with_replacements(items: Iterable[T], rows: Iterable[T]) -> tuple[T, ...]:
    """``items`` with each of ``rows`` standing in for the item of its tag."""
    base, by_tag = tuple(items), {row.tag: row for row in rows}
    unmatched = set(by_tag) - {item.tag for item in base}
    if unmatched:
        raise ValueError(f"library override: no item with tag {sorted(unmatched)}")
    return tuple(by_tag.get(item.tag, item) for item in base)


def with_updates(items: Iterable[T], updates: Mapping[str, Mapping[str, Any]]) -> tuple[T, ...]:
    """``items`` with each tag in ``updates`` copied under those field values."""
    base = tuple(items)
    unmatched = set(updates) - {item.tag for item in base}
    if unmatched:
        raise ValueError(f"library override: no item with tag {sorted(unmatched)}")
    return tuple(item.model_copy(update=dict(updates[item.tag])) if item.tag in updates
                 else item for item in base)


def with_product_refs(items: Iterable[T], refs: Mapping[str, str]) -> tuple[T, ...]:
    """``items`` with each tag in ``refs`` copied under its ``product_ref``."""
    return with_updates(items, {tag: {"product_ref": ref} for tag, ref in refs.items()})


def with_house_rows(items: Iterable[T], rows: Iterable[T]) -> tuple[T, ...]:
    """``items`` less every tag ``rows`` restates, then ``rows``: the house's row wins."""
    house = tuple(rows)
    taken = {row.tag for row in house}
    return (*(item for item in items if item.tag not in taken), *house)
