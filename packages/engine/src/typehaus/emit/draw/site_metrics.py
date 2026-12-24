"""Zoning arithmetic for C-101 and the cover sheet — pure, no drawing IR.

One module, two consumers: the site plan's coverage table and the cover's PROJECT DATA
block. That is deliberate. Lot area, building coverage and paving percentage are the three
numbers a zoning reviewer checks first, and a set where the cover and C-101 disagree about
any of them is a set that gets returned — so both read the same functions over the same
parcel ring, and no lot area is stored anywhere to drift from it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.model.enums import SLEEPING_OCCUPANCIES, RoofForm
from typehaus.model.project import Site
from typehaus.quantities import M_PER_IN, Point2D
from typehaus.resolve import compass
from typehaus.resolve.model import ResolvedModel

SF_PER_M2 = 10.763910416709722
FT_PER_M = 3.280839895013123

# St Paul Ord. 23-43 (2023-11-26) repealed R1-R4 / RT1 / RT2; the residential districts are
# RL, H1 and H2. Only the maximum lot coverage is tabulated here — the setbacks are authored
# per parcel as ``SetbackSpec`` because front-setback averaging off the adjoining houses
# makes them a survey result, not a district constant. Height is the district's own limit.
#
# Accessory heights: 63.501(d) as adopted by Ord. 23-43, for RL-RM2: a building with no
# dwelling, 15' under a flat or shed roof and 18' under any other. Measured as 60.203 says
# (highest point; else halfway from eave to ridge). Heritage sites are set by design review.
#
# Minnesota profile only: another jurisdiction's district names would collide with these,
# so a caller outside the MN profile passes ``None`` and gets a table with no limit column
# rather than St Paul's numbers silently applied elsewhere.
@dataclass(frozen=True)
class ZoningLimits:
    max_lot_coverage_pct: float
    max_height_ft: float
    accessory_max_height_ft: float | None = None        #: pitched: to mid-roof
    accessory_max_height_flat_ft: float | None = None   #: flat or shed: to the top


_ACCESSORY = {"accessory_max_height_ft": 18.0, "accessory_max_height_flat_ft": 15.0}

ZONING_LIMITS: dict[str, ZoningLimits] = {
    "RL": ZoningLimits(max_lot_coverage_pct=40.0, max_height_ft=35.0, **_ACCESSORY),
    "H1": ZoningLimits(max_lot_coverage_pct=45.0, max_height_ft=35.0, **_ACCESSORY),
    "H2": ZoningLimits(max_lot_coverage_pct=50.0, max_height_ft=39.0, **_ACCESSORY),
}

# Ord. 23-43: driveway and parking paving in a residential district is capped at the LESSER
# of 15% of the lot or 1,000 sf, and a front-yard driveway at 12 feet wide.
MAX_PAVING_FRACTION = 0.15
MAX_PAVING_FT2 = 1000.0
MAX_FRONT_DRIVEWAY_WIDTH_FT = 12.0

# Paving that counts against the driveway/parking cap, as opposed to total impervious area.
_PAVING_KINDS = ("driveway", "pad")

_KIND_LABELS = {"walk": "WALKS", "patio": "PATIOS", "driveway": "DRIVEWAY",
                "pad": "PARKING PADS", "equipment_pad": "EQUIPMENT PADS",
                "stair": "EXTERIOR STAIRS", "other": "OTHER PAVED SURFACES"}

# Walls of adjoining structures standing this close read as one building.
_ABUT_M = 0.3

OVER_LIMIT = ", EXCEEDED"


def _ring_area_ft2(points: tuple[Point2D, ...]) -> float:
    """Shoelace area of a plan ring, in square feet. Sign-free — a ring is a ring."""
    verts = [p.xy_m for p in points]
    if len(verts) < 3:
        return 0.0
    twice = 0.0
    for i, (x0, y0) in enumerate(verts):
        x1, y1 = verts[(i + 1) % len(verts)]
        twice += x0 * y1 - x1 * y0
    return abs(twice) / 2.0 * SF_PER_M2


def lot_area_ft2(site: Site) -> float | None:
    """Area of the parcel ring, or ``None`` when fewer than three vertices are authored."""
    if len(site.parcel) < 3:
        return None
    return _ring_area_ft2(site.parcel)


OPEN_ROOF = "OPEN-SIDED ROOF"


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


def building_heights(model: ResolvedModel,
                     building: Building | None = None) -> tuple[float, float] | None:
    """The tallest roof (over ``building``) above finished grade, metres: to its ridge, and to
    halfway between eave and ridge, where many zoning codes measure a sloped roof."""
    from typehaus.resolve.roof_finished import finished_roof_elevations

    roofs = model.roofs if building is None else _roofs_over(model, building)
    if not roofs or model.plan.project.site.grade is None:
        return None
    grade = model.plan.project.site.grade.meters
    eave, ridge = max((finished_roof_elevations(model, roof) for roof in roofs),
                      key=lambda ends: ends[1])
    return ridge - grade, (eave + ridge) / 2.0 - grade


def _roofs_over(model: ResolvedModel, building: Building) -> list:
    from shapely.geometry import Polygon

    return [r for r in model.roofs if len(r.footprint) >= 3
            and (s := Polygon(r.footprint)).intersection(building.footprint).area > s.area / 2]


def accessory_height_allowed(model: ResolvedModel, limits: ZoningLimits,
                             building: Building) -> str | None:
    """The ALLOWED words for an outbuilding's height, ``None`` where no limit is held: no
    roof over it, or somebody sleeps in it (a dwelling has its own limit)."""
    from shapely.geometry import Polygon

    from typehaus.resolve.roof_finished import finished_roof_elevations

    heights = building_heights(model, building)
    sleeps = {o.value for o in SLEEPING_OCCUPANCIES}
    if heights is None or any(
            r.occupancy in sleeps and len(r.axis_face) >= 3
            and building.footprint.covers(Polygon(r.axis_face).representative_point())
            for r in model.rooms):
        return None
    top = max(_roofs_over(model, building),
              key=lambda r: finished_roof_elevations(model, r)[1])
    flat = top.form == RoofForm.SHED.value
    limit = limits.accessory_max_height_flat_ft if flat else limits.accessory_max_height_ft
    if limit is None:
        return None
    over = heights[0 if flat else 1] * FT_PER_M > limit + 1e-6
    return f"{limit:.0f}' MAX{OVER_LIMIT if over else ''}"


def building_coverage_ft2(model: ResolvedModel) -> float | None:
    """Footprint area of every building on the lot, square feet.

    ``None`` rather than zero where no footprint closes: "no coverage" and "not derivable"
    are different answers and only one of them is a compliance statement.
    """
    found = buildings(model)
    return sum(building.area_ft2 for building in found) if found else None


def impervious_ft2(site: Site) -> dict[str, float]:
    """Impervious hardscape area by ``ImperviousSurface.kind``, square feet."""
    out: dict[str, float] = {}
    for surface in site.impervious_surfaces:
        area = _ring_area_ft2(surface.outline)
        if area <= 0.0:
            continue
        out[surface.kind] = out.get(surface.kind, 0.0) + area
    return out


def _surfaces(site: Site) -> list:
    from shapely.geometry import Polygon

    return [Polygon([p.xy_m for p in s.outline]) for s in site.impervious_surfaces
            if len(s.outline) >= 3]


def _exterior_pours(model: ResolvedModel, site: Site) -> object:
    """Slabs on the ground outside every building that no ``ImperviousSurface`` covers."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import difference, union_all
    from typehaus.resolve.solid_categories import is_pour_slab

    pours = [difference(Polygon(solid.outline),
                        union_all([Polygon(ring) for ring in solid.voids]))
             for solid in model.solids
             if is_pour_slab(solid.category) and len(solid.outline) >= 3]
    counted = [b.footprint for b in buildings(model)] + _surfaces(site)
    return difference(union_all(pours), union_all(counted))


def total_impervious_ft2(model: ResolvedModel, site: Site) -> float:
    """Ground covered by roofs, paving and exterior concrete, each square foot once."""
    from typehaus.resolve.overlay import union_all

    shapes = [building.footprint for building in buildings(model)]
    shapes += _surfaces(site)
    shapes.append(_exterior_pours(model, site))
    return float(union_all(shapes).area) * SF_PER_M2


def paving_ft2(site: Site) -> float:
    """Driveway and parking paving only — what Ord. 23-43's 15% / 1,000 sf cap bounds."""
    by_kind = impervious_ft2(site)
    return sum(by_kind.get(kind, 0.0) for kind in _PAVING_KINDS)


def coverage_table(model: ResolvedModel, site: Site, *,
                   zoning_district: str | None = None) -> list[tuple[str, ...]]:
    """The C-101 coverage table as rows of ``(ITEM, VALUE, ALLOWED)``.

    ``ALLOWED`` is empty wherever the district is unstated or unknown to ``ZONING_LIMITS``:
    a coverage percentage with no limit beside it is still the number the reviewer wants,
    and inventing a limit would be worse than printing none. Rows the model cannot derive
    are omitted, not printed as zero.
    """
    district = zoning_district if zoning_district is not None else site.zoning_district
    limits = ZONING_LIMITS.get(district or "")
    lot = lot_area_ft2(site)
    rows: list[tuple[str, ...]] = [("ZONING DISTRICT", district or "NOT STATED", "")]
    if lot is None:
        rows.append(("LOT AREA", "NOT SURVEYED", ""))
        return rows
    rows.append(("LOT AREA", f"{lot:,.0f} SF", ""))

    found = buildings(model)
    rows.extend((item.label, f"{item.area_ft2:,.0f} SF", "") for item in found)
    building = sum(item.area_ft2 for item in found) if found else None
    if building is not None:
        pct = building / lot * 100.0
        allowed = f"{limits.max_lot_coverage_pct:.0f}% MAX" if limits else ""
        rows.append(("BUILDING COVERAGE", f"{building:,.0f} SF ({pct:.1f}%)", allowed))

    by_kind = impervious_ft2(site)
    for kind in sorted(by_kind):
        rows.append((_KIND_LABELS.get(kind, kind.upper().replace("_", " ")),
                     f"{by_kind[kind]:,.0f} SF", ""))
    other = float(_exterior_pours(model, site).area) * SF_PER_M2  # type: ignore[attr-defined]
    if other >= 1.0:
        rows.append(("OTHER EXTERIOR CONCRETE", f"{other:,.0f} SF", ""))

    paving = paving_ft2(site)
    if paving > 0.0:
        cap = min(lot * MAX_PAVING_FRACTION, MAX_PAVING_FT2)
        rows.append(("DRIVEWAY / PARKING PAVING", f"{paving:,.0f} SF "
                     f"({paving / lot * 100.0:.1f}%)",
                     f"{cap:,.0f} SF MAX (LESSER OF 15% / 1,000 SF)"))

    total_impervious = total_impervious_ft2(model, site)
    if total_impervious > 0.0:
        rows.append(("TOTAL IMPERVIOUS", f"{total_impervious:,.0f} SF "
                     f"({total_impervious / lot * 100.0:.1f}%)", ""))
    heights = building_heights(model)
    if heights is not None or limits:
        said = "SEE ELEVATIONS" if heights is None else _height_words(heights)
        rows.append(("BUILDING HEIGHT", said, f"{limits.max_height_ft:.0f}' MAX" if limits else ""))
    # The district's height is its principal building's; an outbuilding has its own.
    for item in found[1:]:
        own = building_heights(model, item) if item.label != OPEN_ROOF else None
        if own is not None:
            allowed = ""
            if limits:
                allowed = accessory_height_allowed(model, limits, item) or "Limit not stated"
            rows.append((f"{item.label} HEIGHT", _height_words(own), allowed))
    return rows


def _height_words(heights: tuple[float, float]) -> str:
    return "{} to ridge, {} to mid-roof".format(
        *(feet_inches_8th(h / M_PER_IN) for h in heights))


def _bearing(dx_m: float, dy_m: float, site: Site) -> str:
    """Surveyor's quadrant bearing of a lot line from TRUE north, e.g. ``N 45°00' E``.

    The plan frame's +y is project north; ``compass.true_bearing`` subtracts
    ``Site.true_north`` (decision #153).
    """
    return compass.quadrant_bearing_text(compass.true_bearing(dx_m, dy_m, site))


def lot_line_dimensions(site: Site) -> list[tuple[int, float, str]]:
    """One ``(edge index, length in feet, bearing)`` per parcel edge, in ring order.

    The edge index is the same convention ``SetbackSpec.edge`` and ``StreetFrontage.edge``
    use — ``parcel[i] -> parcel[(i + 1) % n]`` — so a dimension and the setback measured
    against it name the same line.
    """
    verts = [p.xy_m for p in site.parcel]
    if len(verts) < 3:
        return []
    out: list[tuple[int, float, str]] = []
    for i, (x0, y0) in enumerate(verts):
        x1, y1 = verts[(i + 1) % len(verts)]
        dx, dy = x1 - x0, y1 - y0
        out.append((i, math.hypot(dx, dy) * FT_PER_M, _bearing(dx, dy, site)))
    return out
