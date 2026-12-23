"""Sharing repeated work between calculations, for one pass only.

The scope is one ``run_checks`` call, or one kind's calculation outside it: nothing edits the
model in between. Outside a scope :func:`once` just calls, so a caller that edits a plan or
patches a model between direct calls never reads a stale value.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any, TypeVar

_T = TypeVar("_T")
_SCOPE: ContextVar[dict | None] = ContextVar("engineering_memo", default=None)


@contextmanager
def scope() -> Iterator[None]:
    """Open a memo scope; a nested one joins the outer."""
    if _SCOPE.get() is not None:
        yield
        return
    token = _SCOPE.set({})
    try:
        yield
    finally:
        _SCOPE.reset(token)


def once(ctx: Any, key: Hashable, fn: Callable[[], _T]) -> _T:
    """``fn()``, once per scope for what ``ctx`` reads. Callers must not mutate the value."""
    memo = _SCOPE.get()
    if memo is None:
        return fn()
    # By the fields' identity, not the context's: checks build equal contexts per finding.
    slot = (key, id(ctx.plan), id(ctx.model), id(ctx.preferences), ctx.soil_class,
            id(ctx.soil_basis), id(ctx.bracing), ctx.seismic_design_category, ctx.irc_base)
    if slot not in memo:
        memo[slot] = (ctx, fn())  # holding ctx keeps those ids from being reused
    return memo[slot][1]
