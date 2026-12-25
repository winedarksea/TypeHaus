"""The two floors a flight joins, where its ``Stair`` states no elevations.

R311.7.5.1 measures a riser between walking surfaces, so the default rise is finished floor to
finished floor, not storey datum to storey datum (the tops of joists). Stairs resolve before
floors and rooms, so both planes are read from the plan (``resolve/door_floor_finish``), at the
points ``code.R311_7_5_1_stair_end_risers`` later measures the built flight against.
"""

from __future__ import annotations

from typehaus.resolve.door_floor_finish import DoorFloorFinish
from typehaus.resolve.model import ResolvedModel


def opening_deck(model: ResolvedModel, storey: str, opening_tag: str) -> str | None:
    """The ``FloorSystem`` or ``Slab`` the well is cut in."""
    return next((element.tag for element in model.plan.storey_elements(storey)
                 if opening_tag in getattr(element, "openings", ())
                 and element.element_kind in ("FloorSystem", "Slab")), None)


def finished_ends(model: ResolvedModel, stair, foot_points, head_points) -> tuple[float, float]:
    """``(base, top)``: the finished floor at the foot, and that of the well's own deck, or of
    decking laid on it, at the head. An end with no floor under it keeps the storey's
    elevation."""
    finishes = DoorFloorFinish(model.plan)
    foot = finishes.walking_surface(stair.from_storey, foot_points)
    head = finishes.walking_surface(
        stair.to_storey, head_points,
        deck=opening_deck(model, stair.to_storey, stair.floor_opening))
    return (model.plan.storey(stair.from_storey).elevation.meters if foot is None else foot,
            model.plan.storey(stair.to_storey).elevation.meters if head is None else head)
