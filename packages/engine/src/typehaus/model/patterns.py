"""Shared fnmatch glob helper (coverage check, scaffolder, annotation binding).

Extracted from ``checks/integrity/checks.py`` so condition-key matching, LayerJoin
layer globs, and detail-annotation binding all agree on one wildcard semantics.
"""

from __future__ import annotations

import fnmatch


def matches(pattern: str, key: str) -> bool:
    """True when ``key`` matches the fnmatch wildcard ``pattern``."""
    return fnmatch.fnmatch(key, pattern)


def role_key(library, key: str) -> str:
    """``key`` with each assembly's ``role`` for its tag, once each and in order:
    ``wall_foundation:MY_POUR|MY_WALL`` is ``wall_foundation:@exterior_wall|@foundation_wall``.
    A name that is no assembly stays."""
    kind, _, names = key.rpartition(":")
    found = {name: library.resolve_assembly(name) for name in names.split("|")}
    roles = sorted({f"@{asm.role}" if asm is not None else name for name, asm in found.items()})
    return f"{kind}:{'|'.join(roles)}"


def binds(library, transition, key: str) -> bool:
    """Whether the row's pattern takes this joint: one with an ``@role`` in it reads the
    joint's :func:`role_key`, any other the assembly tags themselves."""
    pattern = transition.condition_pattern
    return matches(pattern, role_key(library, key) if "@" in pattern else key)


def first_match(library, key: str):
    """The Transition that binds ``key``: the FIRST whose pattern matches, in authored order.

    Every reader of a binding (the derived detail, coverage, continuity, star curation) goes
    through this, so a later, narrower pattern behind a wildcard binds nothing anywhere.
    """
    by_role = role_key(library, key)
    return next((tr for tr in library.transitions
                 if matches(tr.condition_pattern,
                            by_role if "@" in tr.condition_pattern else key)), None)
