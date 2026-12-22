"""Which views belong to which SET, and the house's own overrides.

`haus print` emits two documents from one composer. ``full`` is everything this engine
can draw; ``permit`` is what a plan checker is asked to review, which is a deliberately
smaller thing — the Saint Paul DSI new-construction checklist wants fixtures on the floor
plans and lists no separate E or P drawings at all. Named sets rather than a boolean
because a third one (a bid set, an as-built) is a sheet-list question, not another flag on
every spec.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.checks.registry import Preferences

PERMIT_SET = "permit"
FULL_SET = "full"
BOTH_SETS = frozenset({PERMIT_SET, FULL_SET})
FULL_ONLY = frozenset({FULL_SET})

#: ``--details`` was the older name for the same filter and only ever had two values.
_DETAILS_ALIAS = {"primary": PERMIT_SET, "all": FULL_SET}
_NUMBER_PREFIX = re.compile(r"^[A-Z]{1,2}(-|$)")


class _Numbered(Protocol):
    number: str
    sets: frozenset[str]


def resolve_set_name(sets: str, details: str | None) -> str:
    """``details=`` wins when given, because a caller passing it means it."""
    if details is not None:
        return _DETAILS_ALIAS.get(details, FULL_SET)
    return sets


def is_number_prefix(entry: str) -> bool:
    """``E-1`` names sheets; anything else in ``permit_add`` / ``permit_drop`` is a view id."""
    return bool(_NUMBER_PREFIX.match(entry))


def in_set(sheet: _Numbered, name: str, preferences: Preferences | None,
           view_id: str | None = None, sets: frozenset[str] | None = None) -> bool:
    """Whether ``sheet`` (or its view ``view_id``) belongs in the named set, after the house's
    own overrides.

    ``permit_drop`` beats ``permit_add`` so a house cannot author a contradiction that
    silently resolves one way; and neither touches the full set, which is by definition
    everything the engine drew.
    """
    if name == FULL_SET:
        return True
    options = preferences.print_options if preferences is not None else None
    if options is not None and named(options.permit_drop, sheet.number, view_id):
        return False
    if options is not None and named(options.permit_add, sheet.number, view_id):
        return True
    return name in (sheet.sets if sets is None else sets)


def named(entries: Iterable[str], number: str, view_id: str | None) -> bool:
    """Whether ``permit_add`` / ``permit_drop`` names this sheet or view."""
    return any(_prefix_matches(number, entry) if is_number_prefix(entry) else entry == view_id
               for entry in entries)


def _prefix_matches(number: str, prefix: str) -> bool:
    """``E-1`` catches E-101; a decimal member ``A-560.1`` catches A-560.1.1, not A-560.10."""
    if not number.startswith(prefix):
        return False
    after = number[len(prefix):len(prefix) + 1]
    return not ("." in prefix and prefix[-1].isdigit() and after.isdigit())
