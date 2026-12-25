"""A crushed-stone footing's stone and how it is compacted, off its own ``CrushedStoneSpec``."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.emit.draw.foundation_marks import bearing_solids, foundation_marks, mark_list
from typehaus.emit.draw.foundation_reinforcement import is_stone_footing
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.structural_common import inches_text
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.jurisdictions import JurisdictionProfile

_NO_STONE = "footing.stone"
_ACCEPT = "footing.stone.accept"


def _stone_marks(model: ResolvedModel) -> dict[object, list[str]]:
    """The spec (``None`` where nothing is stated) -> the footing marks built of it."""
    marks, out = foundation_marks(model), {}
    for solid in bearing_solids(model):
        if is_stone_footing(model, solid.tag):
            said = out.setdefault(model.plan.by_tag(solid.tag).stone, [])
            mark = marks.footing.get(solid.tag) or marks.pad[solid.tag]
            if mark not in said:
                said.append(mark)
    return out


def stone_notes(model: ResolvedModel) -> tuple[str, ...]:
    notes = []
    for stone, marks in _stone_marks(model).items():
        who = f"{mark_list(marks)}: consolidated crushed stone, no concrete"
        if stone is None:
            notes.append(f"{who}. Stone and compaction: {open_cell(_NO_STONE)}.")
            continue
        sizes = f"{inches_text(stone.min_size.inches)} to {inches_text(stone.max_size.inches)}"
        clean = ", free of organic soil, clay and silt" if stone.free_of_fines else ""
        notes.append(f"{who}. {'Angular ' if stone.angular else ''}{stone.gradation} stone, "
                     f"{sizes}{clean}. Compact with a {stone.consolidation} in lifts of "
                     f"{inches_text(stone.lift_thickness.inches)} or less (2024 IRC R403.4.1, "
                     "R403.5).")
    return tuple(notes)


def stone_items(model: ResolvedModel, profile: JurisdictionProfile | None) -> list[OpenItem]:
    found = _stone_marks(model)
    if not found:
        return []
    items = []
    if None in found:
        items.append(OpenItem(f"Footing {mark_list(found[None])}: the crushed stone and its "
                              "compaction are not stated.", "Designer, before the pour",
                              key=_NO_STONE))
    if profile is None or (profile.irc_year or 0) >= 2024:
        return items
    every = mark_list(mark for marks in found.values() for mark in marks)
    items.append(OpenItem(f"Footing {every}: crushed stone under a cast concrete wall is 2024 "
                          f"IRC R403.5, a section the adopted code ({profile.irc_base}) does not "
                          "have. Needs acceptance.", "Building official", key=_ACCEPT))
    return items
