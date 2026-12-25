"""Plain names for what the plan letters: rooms, outdoor floors, openings in a floor."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.features import standing_on
from typehaus.emit.draw.view_titles import sentence
from typehaus.model.enums import EquipmentKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.site_surface import ground_surface

_COURT_M = 30.0 * M_PER_IN


def place_words(name: str) -> str:
    """A room's drawn name as a table has it: ``CHILD N`` -> ``Child N``."""
    words = [w if len(w) == 1 else w.lower() for w in name.split()]
    return sentence(" ".join(words))


def surface_name(model: ResolvedModel, tag: str, shape: Polygon, storey: str) -> str:
    """What an outdoor floor is called: its authored name, else its use. Never its tag.
    ``shape`` is its outline in inches."""
    element = model.plan.by_tag(tag)
    if printed := getattr(element, "printed_name", None):
        return printed.upper()
    on = standing_on(model, shape, storey)
    if on:
        kinds = {getattr(model.plan.by_tag(o.tag), "kind", None) for o in on}
        return "HEAT PUMP PAD" if EquipmentKind.HEAT_PUMP in kinds else "EQUIPMENT PAD"
    top = max((s.z1_m for s in model.solids if s.tag == tag), default=None)
    at = shape.centroid
    if top is not None and top < ground_surface(model).z_at(
            at.x * M_PER_IN, at.y * M_PER_IN) - _COURT_M:
        return "SUNKEN COURT"
    touches = any(len(s.outline) >= 3 and shape.buffer(2.0).intersects(
        Polygon([to_in(p) for p in s.outline])) for s in model.stairs)
    if touches:
        return "LANDING"
    if element is not None and element.element_kind == "FloorSystem":
        return "DECK"
    return "PAD" if shape.area < 24 * 144 else "PATIO"
