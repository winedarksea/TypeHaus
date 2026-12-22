"""Plain names for what the plan letters: rooms, outdoor floors, openings in a floor."""

from __future__ import annotations

import re

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.features import standing_on
from typehaus.emit.draw.floorplan import _surface_name
from typehaus.emit.draw.plan_labels import room_display_name
from typehaus.model.enums import EquipmentKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

#: Words a tag files a surface under that tell a reader nothing.
_BARE = frozenset({"floor", "deck", "pad", "slab", "field", "band"})
_COURT_M = 30.0 * M_PER_IN


def room_name(model: ResolvedModel, room) -> str:
    """The room's authored ``name``, else its tag in words: ``RM-S-BED1`` is BED 1."""
    authored = getattr(model.plan.by_tag(room.tag), "name", None)
    if authored:
        return authored.upper()
    return re.sub(r"(?<=[A-Z])(?=\d)", " ", room_display_name(room.tag).upper())


def surface_name(model: ResolvedModel, tag: str, shape: Polygon, storey: str) -> str:
    """What an outdoor floor is for, read off what is on it before its tag."""
    on = standing_on(model, shape, storey)
    if on:
        kinds = {getattr(model.plan.by_tag(o.tag), "kind", None) for o in on}
        return "HEAT PUMP PAD" if EquipmentKind.HEAT_PUMP in kinds else "EQUIPMENT PAD"
    top = max((s.z1_m for s in model.solids if s.tag == tag), default=None)
    grade = _grade(model)
    if top is not None and grade is not None and top < grade - _COURT_M:
        return "SUNKEN COURT"
    words = [w for w in _surface_name(tag).lower().split() if len(w) > 1 and not w.isdigit()]
    if words and not set(words) <= _BARE and not any(w.endswith("pad") for w in words):
        return " ".join(words).upper()
    touches = any(len(s.outline) >= 3 and shape.buffer(2.0).intersects(
        Polygon([to_in(p) for p in s.outline])) for s in model.stairs)
    return "LANDING" if touches else "PAD" if shape.area < 24 * 144 else "DECK"


def _grade(model: ResolvedModel) -> float | None:
    from typehaus.resolve.site_earth import site_grade_elevation_m

    return site_grade_elevation_m(model)
