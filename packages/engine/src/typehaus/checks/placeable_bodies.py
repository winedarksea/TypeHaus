"""The placeables that stand as a body on the floor: casework, appliances, equipment.

A ``Furniture`` counts only when its type is storage or a work surface (a chair does not);
shared by ``advisory.luminaire_placement`` and R807.1's readily-accessible test.
"""

from __future__ import annotations

from dataclasses import dataclass

from shapely.geometry import Polygon

from typehaus.resolve.model import ResolvedModel

_BODY_KINDS = frozenset({"Furniture", "Appliance", "Equipment"})


@dataclass(frozen=True)
class PlaceableBody:
    tag: str
    shape: Polygon
    z0: float
    z1: float
    storey: str
    room: str | None
    kind: str


def placeable_bodies(model: ResolvedModel, library=None) -> list[PlaceableBody]:  # noqa: ANN001
    furniture = {t.tag: t for t in (library or model.plan.library).furniture_types}
    out: list[PlaceableBody] = []
    for obj in model.canvas_objects:
        if (obj.kind not in _BODY_KINDS or obj.body_z0_m is None or obj.body_z1_m is None
                or len(obj.footprint) < 3):
            continue
        if obj.kind == "Furniture":
            product = furniture.get(obj.type_ref or "")
            if product is None or not (product.storage or product.work_surface):
                continue
        out.append(PlaceableBody(obj.tag, Polygon(obj.footprint), obj.body_z0_m,
                                 obj.body_z1_m, obj.storey, obj.room, obj.kind))
    return out
