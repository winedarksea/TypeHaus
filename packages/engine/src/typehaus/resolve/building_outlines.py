"""The roofed structures on the lot, by their plan outlines."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.quantities import SF_PER_M2
from typehaus.resolve.model import ResolvedModel

OPEN_ROOF = "OPEN-SIDED ROOF"
# Walls of adjoining structures standing this close read as one building.
_ABUT_M = 0.3


@dataclass(frozen=True)
class Building:
    """One roofed structure on the lot, as the zoning table lists it."""

    label: str
    footprint: object  # shapely polygon, metres

    @property
    def area_ft2(self) -> float:
        return float(self.footprint.area) * SF_PER_M2  # type: ignore[attr-defined]


def buildings(model: ResolvedModel) -> list[Building]:
    """Every roofed structure, largest first: walled ones by their walls' outline over all
    storeys, then an open roof on posts by what of it no building above already covers."""
    from shapely.geometry import LineString, Polygon
    from shapely.ops import polygonize

    from typehaus.resolve.overlay import difference, union_all

    roofs = [Polygon(roof.footprint) for roof in model.roofs if len(roof.footprint) >= 3]
    loops = []
    for storey in dict.fromkeys(wall.storey for wall in model.walls):
        lines = [LineString(wall.axis) for wall in model.walls if wall.storey == storey]
        loops += list(polygonize(union_all(lines)))
    # The gap where an attached garage's wall stands off the house's is inside the building.
    merged = union_all([loop.buffer(_ABUT_M, join_style=2) for loop in loops]).buffer(
        -_ABUT_M, join_style=2) if loops else Polygon()
    parts = [p for p in getattr(merged, "geoms", (merged,)) if not p.is_empty]
    walled = sorted((p for p in parts if sum(r.intersection(p).area for r in roofs)
                     >= p.area / 2.0), key=lambda p: -p.area)
    if not walled and parts:  # walls no roof covers yet: the largest outline is the house
        walled = [max(parts, key=lambda p: p.area)]
    garages = [Polygon(room.axis_face).representative_point() for room in model.rooms
               if room.occupancy == "garage" and len(room.axis_face) >= 3]
    out = []
    for index, part in enumerate(walled):
        garage = any(part.covers(point) for point in garages)
        out.append(Building(
            ("HOUSE AND ATTACHED GARAGE" if garage else "HOUSE") if index == 0
            else "DETACHED GARAGE" if garage else "ACCESSORY BUILDING", part))
    for roof in roofs:
        if any(roof.intersection(p).area > roof.area / 2.0 for p in walled):
            continue
        rest = difference(roof, union_all([b.footprint for b in out])) if out else roof
        if rest.area * SF_PER_M2 >= 1.0:
            out.append(Building(OPEN_ROOF, rest))
    return out
