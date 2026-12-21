"""Posts in bearing order: each after the post it stands on, whatever order a plan lists them."""

from __future__ import annotations

from typing import Any

from typehaus.model.plan import PlanModel
from typehaus.model.structure import Post


def posts_by_bearing(plan: PlanModel) -> list[tuple[Any, Post]]:
    """Every ``(storey, post)``, a supporting post before the one it carries."""
    authored = [(storey, element) for storey in plan.storeys
                for element in plan.storey_elements(storey.tag) if isinstance(element, Post)]
    by_tag = {post.tag: (storey, post) for storey, post in authored}
    out: list[tuple[Any, Post]] = []
    placed: set[str] = set()
    for entry in authored:
        chain = []
        while entry is not None and entry[1].tag not in placed:
            placed.add(entry[1].tag)  # also ends a post chain that names itself
            chain.append(entry)
            entry = by_tag.get(entry[1].supported_by)
        out += reversed(chain)
    return out
