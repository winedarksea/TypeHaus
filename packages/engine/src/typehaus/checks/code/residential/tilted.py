"""Surfaces that are not level: decks on tilted bearings, and falling pours."""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.checks.registry import CheckContext


def tilted_decks(ctx: CheckContext) -> dict:
    """By tag. ``_landing_surfaces`` lists these at their datum and never merges them; a caller
    reads one where it stands (``deck_top_at``, or ``deck_top_range`` over points)."""
    out = {f.tag: f for f in ctx.model.floors if f.deck_plane is not None}
    for s in ctx.model.solids:
        if s.lifts:
            def span(points, at=s.top_at):
                tops = [at(x, y) for x, y in points]
                return min(tops), max(tops)

            out[s.tag] = SimpleNamespace(deck_top_at=s.top_at, deck_top_range=span)
    return out
