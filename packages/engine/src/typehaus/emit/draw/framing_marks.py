"""One number for each joist, header, beam, post and floor opening in the whole set.

Numbered floors first, bottom up, then roofs. Members that one schedule line serves share a
mark wherever they are; a beam, a post or an opening has its own. A cast column or grade beam
keeps the mark the foundation plan gives it.
"""

from __future__ import annotations

from collections import Counter

from typehaus.emit.draw.datum import drawn_from, model_at_level
from typehaus.emit.draw.foundation_marks import foundation_marks
from typehaus.emit.draw.framing_levels import bare_levels, level_items
from typehaus.emit.draw.framing_openings import openings_in_order
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.roof_framing_level import carried_by, roof_groups, roofs_named
from typehaus.resolve.model import ResolvedModel


def framing_marks(model: ResolvedModel) -> dict[str, str]:
    """Element tag or member key -> its mark. ``model`` may be one level of the house."""
    house = drawn_from(model)
    return memo(house, "framing_marks", lambda: _marks(house))


def _marks(house: ResolvedModel) -> dict[str, str]:
    cast = foundation_marks(house)
    out = {**cast.column, **cast.beam}
    count: Counter[str] = Counter()
    known: dict[tuple, str] = {}

    def put(key: str, prefix: str, spec: tuple) -> None:
        if key in out:
            return
        if (prefix, spec) not in known:
            count[prefix] += 1
            known[prefix, spec] = f"{prefix}{count[prefix]}"
        out[key] = known[prefix, spec]

    for primary, _here in house.plan.levels():
        model = model_at_level(house, primary.tag)
        levels = bare_levels(model, primary.tag)
        for item in level_items(levels):
            put(*item)
        for opening in openings_in_order(model, levels):
            put(opening.tag, "FO", (opening.tag,))
    for tags in roof_groups(house):
        for item in carried_by(house, roofs_named(house, tags)).items():
            put(*item)
    return out
