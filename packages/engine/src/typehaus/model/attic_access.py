"""A ceiling scuttle into a trussed attic (IRC R807.1; IECC R402.2.4).

A truss's bottom chord IS the top storey's ceiling, so the attic has no deck to cut a
``FloorOpening`` in and no stair reaches it: the access is a hole in that ceiling, between
two chords. Storey membership comes from ``PlanModel.elements`` (the storey below the attic).
"""

from typing import Self

from pydantic import Field, model_validator

from typehaus.model.base import Element
from typehaus.model.registry import register_constructor, register_element
from typehaus.quantities import Length, Point2D


@register_element
class AtticAccess(Element):
    """The rough opening in the ceiling plane, plan frame, and the unit set in it."""

    outline: tuple[Point2D, ...]
    #: The purchased hatch kit (a library ``Product``); billed in ``[openings]``.
    product_ref: str | None = None
    #: R402.2.4: the lid's insulation, US R. ``None`` is unread.
    r_value: float | None = Field(default=None, ge=0)
    #: R402.2.4: weatherstripped. ``None`` is unstated.
    weatherstripped: bool | None = None
    #: R402.2.4's retainer for loose fill: height above the ceiling plane of the frame or
    #: dam holding the fill back from the opening. ``None`` is unstated.
    dam_height: Length | None = None
    #: R302.6: in an attached garage's ceiling, the lid's facing (a gypsum ``Material``).
    #: ``None`` is unstated.
    lid_material_ref: str | None = None

    @model_validator(mode="after")
    def _ring(self) -> Self:
        if len(self.outline) < 3:
            raise ValueError("AtticAccess outline needs at least three points")
        return self


register_constructor("AtticAccess", AtticAccess)
