"""What the model says about a post, for every calculation that reads one: its section, whether a
knee brace holds its frame, and the ridge beams it may stand under. Readings only."""

from __future__ import annotations

from typing import Any

from typehaus.engineering.context import EngineeringContext
from typehaus.resolve.framing.tables import section_of


def _round_size(size: str | None) -> tuple[float, bool] | None:
    """``"12 round"`` -> ``(12.0, True)``; ``"6x6"`` -> ``(5.5, False)``.

    A nominal square post is read at its DRESSED size, because that is the section that
    carries load; a size already dressed (``"5.5x5.5"``) passes through (``section_of``).
    """
    section = section_of(size)
    return None if section is None else (min(section[:2]), section[2])


def post_section(size: str | None) -> tuple[float, bool] | None:
    """``Post.size`` -> ``(least lateral dimension in, is round)``, the public name.

    ``checks/structural/deck.py`` needs the same reading to weigh a shaft, and a second
    parser for "6x6 means 5.5" is the ``post-size-nominal-silently-wrong`` trap waiting to
    happen twice.
    """
    return _round_size(size)


def knee_braced(plan: Any, tags: set[str]) -> bool:
    """Is a ``KneeBrace`` attached to THIS structure? **Not: does the plan hold one.**

    A brace elsewhere in the house does not switch this column's moment grading off.

    A brace is placed by the post and beam its ``connects`` names, else by its ``position``,
    the braced post's own plan centre.
    """
    from typehaus.model.structure import KneeBrace, Post

    here = {plan.by_tag(t).position.xy_m for t in tags
            if isinstance(plan.by_tag(t), Post)}
    for brace in plan.all_elements():
        if not isinstance(brace, KneeBrace):
            continue
        if set(brace.connects or ()) & tags:
            return True
        if not brace.connects and brace.position.xy_m in here:
            return True
    return False


def ridge_beams(ctx: EngineeringContext) -> list[tuple[Any, Any]]:
    """(roof, beam) for every ridge beam the model resolves under a roof."""
    from typehaus.model.structure import Beam

    beams = {e.uid: e for e in ctx.plan.all_elements() if isinstance(e, Beam)}
    out = []
    for roof in ctx.model.roofs:
        uids = dict.fromkeys(m.parent_uid for m in roof.members if m.category == "ridge_beam")
        out += [(roof, beams[uid]) for uid in uids if uid in beams]
    return out
