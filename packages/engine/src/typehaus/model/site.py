"""Site model: parcel, setbacks, spot elevations, utilities (→ Permit-ready plan set Phase 4).

These are plain value objects nested inside ``Site`` (like ``JoistSpec`` inside
``FloorSystem``) — not independently identified elements, since nothing else references
them by tag.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import model_validator

from typehaus.model.base import HausModel
from typehaus.model.enums import UtilityKind
from typehaus.model.registry import register_constructor
from typehaus.quantities import Length, Point2D, ft, m, pt


class MonthlyNormal(HausModel):
    """One month's climate normals — mean outdoor dry-bulb + mean RH.

    Twelve of these (January..December) on ``Site.monthly_normals`` feed the seasonal-mean
    (ISO 13788-style) condensation gate; the 99% design-hour walk keeps using
    ``Site.design_temp_heating`` as a cold-snap screen. Plain unit-suffixed floats, like
    ``Site.ground_snow_load_psf`` — these are published normals, not authored quantities.
    """

    temp_f: float  # monthly mean outdoor dry-bulb, °F
    rh: float  # monthly mean outdoor relative humidity, percent (0-100)


class SubgradeModulus(HausModel):
    """A geotechnical report's soil stiffness — the input ``engineering/base_rotation`` runs
    a presumptive band for when it is absent.

    ``n_h_pci`` is the constant of horizontal subgrade reaction, Terzaghi's ``n_h``: lateral
    reaction per unit length ``p = n_h·z·y`` for a 12" pile, lb/in³. ``k_v_pci`` is the
    vertical modulus FOR A STRIP FOOTING at its real width (not a 1-ft plate value). Both
    are secants at service load; ``source`` names the report and ``basis`` how the value
    was obtained (plate test, pressuremeter, correlation), because a correlated number
    and a measured one are not the same fact.

    ``provenance`` says which kind of fact: ``"measured"`` (a report on this parcel) or
    ``"presumed"`` (a published table row for the presumed soil, cited in ``source``).
    A presumed value grades a record as draft and never stands in for the report. Either
    modulus may be absent; a reader that needs one treats ``None`` as not stated.
    """

    source: str
    basis: str
    n_h_pci: float | None = None
    k_v_pci: float | None = None
    provenance: Literal["measured", "presumed"] = "measured"


class SoilBasis(HausModel):
    """Where the site's soil CLASS came from — the provenance beside ``Site.soil_class``.

    The mirror of :class:`SubgradeModulus`'s ``provenance``, and it exists for the same
    reason: a number and the fact of where it came from are two different things, and an
    engineering record that cannot tell them apart prints a screening as if it were a
    design. ``"presumed"`` is a class read regionally — a county soil survey, a
    jurisdiction profile, the till everyone around here stands on. ``"geotechnical"`` is an
    investigation on THIS parcel, and it earns ``report_date`` and ``investigated_by``.

    ``source`` names where the reading comes from and ``basis`` says what kind of reading it
    is, exactly as on :class:`SubgradeModulus`. Absent altogether, every calculation takes
    the class as presumed: saying nothing is not evidence.

    ``expansive`` is the report's word on whether the ground shrinks and swells; None where it
    says nothing, which leaves an MH or CH site's footings open.
    """

    provenance: Literal["presumed", "geotechnical"] = "presumed"
    source: str | None = None
    basis: str | None = None
    report_date: str | None = None
    investigated_by: str | None = None
    expansive: bool | None = None

    @model_validator(mode="after")
    def _a_report_says_it(self) -> SoilBasis:
        if self.expansive is not None and self.provenance != "geotechnical":
            raise ValueError("expansive is a soils report's finding: it needs "
                             'provenance="geotechnical"')
        return self


class SoilParameters(HausModel):
    """Design soil parameters for a retaining structure's sliding planes.

    ``Site.specified_soil`` is what the design is closed on and a site report must confirm;
    ``Site.confirmed_soil`` is what the report says. Absent, the records grade on the IBC
    Table 1806.2 presumptions. The truss pattern: closed on specified values, then confirmed.
    """

    #: Design friction, concrete on the compacted washed-stone footing bed.
    bed_friction: float
    #: Specified only: the highest bed friction the design takes. Restraint rows (a court
    #: contracting against its base) grade at it until a report value is entered; a report
    #: value above it needs those rows re-checked.
    bed_friction_max: float | None = None
    #: Drained friction angle (and interface angle) on the native at the beds' bottom, deg.
    native_phi_deg: float
    #: Where the values are stated: the drawing note (specified) or the report (confirmed).
    source: str | None = None
    #: What the report must deliver (specified only): borings, groundwater, lab tests.
    report_scope: str | None = None


class ConcreteServiceTemperature(HausModel):
    """The temperature range a site's exposed concrete moves through, and its set floor.

    ``max_f``/``min_f`` are the concrete's effective service extremes (not design air:
    concrete lags and averages it), a published row named in ``source``. ``placement_min_f``
    is the lowest as-placed temperature the job SPECIFIES, which bounds the set temperature
    from below; the warmest set is bounded by ``max_f`` itself. Movement across a joint
    closes by ``max_f - placement_min_f`` and opens by ``max_f - min_f``.
    """

    max_f: float
    min_f: float
    source: str
    basis: str
    placement_min_f: float | None = None
    placement_source: str | None = None
    provenance: Literal["measured", "published"] = "published"


class SetbackSpec(HausModel):
    """A required setback from one parcel edge (``parcel[edge] -> parcel[(edge+1) % n]``)."""

    edge: int
    distance: Length
    label: str = ""  # "FRONT" | "SIDE" | "REAR"


class SpotElevation(HausModel):
    """An authored elevation at a point, relative to the main-floor 0 datum.

    ``kind`` says what the reading *is*. ``"grade"`` is the soil plane and is what an
    elevation's or a section's ground line is drawn through. ``"structure"`` is the top of
    something built — a sunken-court floor, a retaining wall's cap — which is a real
    elevation the model needs (``engineering/balcony_wind`` takes the lowest spot on the
    site, R401.3 reads every station) but is **not** ground: drawn into a ground line it
    ramps the profile down into a courtyard 20 feet away from the facade.
    """

    position: Point2D
    elevation: Length
    kind: Literal["grade", "structure"] = "grade"


class ImperviousSurface(HausModel):
    """A hardscape abutting the building (walk, patio, driveway, slab) — R401.3 requires it to
    slope away from the foundation at a minimum of 2% within the first 10 feet.

    Declarative and vibe-code-friendly: author the hardscape ``outline`` in the plan frame plus
    the grade ``near_elevation`` at the edge meeting the foundation and the ``far_elevation`` at
    the outer edge (both datum-relative, like :class:`SpotElevation`). ``code.R401_3_impervious``
    derives the run away from the foundation from the outline and computes the fall/run slope.
    """

    label: str  # "front walk" | "patio" | "driveway" | ...
    outline: tuple[Point2D, ...]  # hardscape polygon ring, plan frame
    near_elevation: Length  # grade where the surface meets the foundation
    far_elevation: Length  # grade at the outer edge, away from the foundation
    # What the hardscape IS, as opposed to what it is called. The zoning coverage table
    # groups on this: St Paul bounds driveway-and-parking paving separately from total
    # impervious area, so a driveway has to be distinguishable from a patio by something
    # better than reading ``label``. A driveway needs no element type of its own. ``pad`` is a
    # parking pad and counts as paving; a mechanical unit's slab is ``equipment_pad``.
    kind: Literal["walk", "patio", "driveway", "pad", "equipment_pad", "stair", "other"] = "other"


class UtilityLine(HausModel):
    """A utility run from the street/main to a building penetration point."""

    kind: UtilityKind
    path: tuple[Point2D, ...]  # street/main -> entry
    entry: Point2D  # building penetration point
    depth: Length | None = None


class Contour(HausModel):
    """A survey contour line at a constant grade elevation (site-plan basemap topo).

    Elevation is relative to the main-floor 0 datum, like ``SpotElevation`` — a GeoJSON
    basemap in feet above the datum is normalized to that convention on load.
    """

    elevation: Length
    points: tuple[Point2D, ...]


class Easement(HausModel):
    """A recorded burden on the parcel — the one thing on a site plan a reviewer will not
    let you build over.

    ``outline`` is the easement area itself, in the plan frame, rather than a centreline
    plus a width, because that is what gets hatched on C-101 and what a footprint has to be
    checked against. ``width`` is carried anyway when the instrument states one (a 6' side
    utility easement), since the recorded document is the authority and the drawn ring is a
    depiction of it.
    """

    kind: str  # "utility" | "drainage" | "access" | "sewer" | ...
    outline: tuple[Point2D, ...]
    width: Length | None = None
    description: str = ""  # recording reference / instrument wording


class ErosionControl(HausModel):
    """One erosion and sediment control measure, as the site plan shows it.

    A permit set carries these as lines and a symbol, not as a computed quantity: silt
    fence runs along the downhill parcel lines, a rock construction entrance sits where
    vehicles leave the site, inlet protection sits on the storm structure that receives the
    runoff. ``path`` is a polyline for a fence and may be a single point for an entrance or
    an inlet — the drawing decides how to render it, and the model does not pretend the
    three measures share a geometry.
    """

    kind: Literal["silt_fence", "construction_entrance", "inlet_protection"]
    path: tuple[Point2D, ...]
    description: str = ""


class StreetFrontage(HausModel):
    """A public street abutting one parcel edge, and its right-of-way width.

    The ROW matters because the front setback is measured from the property line and the
    street centreline is a different line entirely; naming the frontage is also what makes
    "FRONT" mean something on a corner lot with two of them.
    """

    name: str  # street name, or "TBD" before the lot is chosen
    edge: int  # index into ``Site.parcel``, same convention as SetbackSpec
    right_of_way_ft: float | None = None


class Benchmark(HausModel):
    """The surveyed point every other elevation on the set is referenced to.

    ``elevation`` is datum-relative like :class:`SpotElevation` — the benchmark's job here
    is to say *which* physical object on the ground carries the datum ("top nut of hydrant
    at the NE corner"), so a field crew can recover it. Its assumed value in a public datum,
    where one exists, belongs in ``description``.
    """

    position: Point2D
    elevation: Length
    description: str = ""


@dataclass(frozen=True)
class Basemap:
    """Parsed GeoJSON site basemap: the parcel ring plus survey contour lines.

    Held as a plain value object (not a plan element) — the loader hands it to the
    manifest, which attaches the contours to :class:`Site` and may adopt the parcel.
    """

    parcel: tuple[Point2D, ...] = ()
    contours: tuple[Contour, ...] = ()


def load_basemap_geojson(path: str | Path, *, unit: str = "ft", frame: str = "plan",
                         site: Any = None) -> Basemap:
    """Load a parcel boundary + contour lines from a GeoJSON ``FeatureCollection``.

    ``frame`` says what the coordinates are:

    - ``"plan"`` (default): the project plan frame in ``unit`` (feet or metres), so a
      freshly surveyed basemap drops straight onto the authored geometry.
    - ``"crs"``: ``Site.crs`` easting/northing in metres.
    - ``"lonlat"``: WGS84 lon/lat degrees.

    The last two need ``site`` and are rotated by ``Site.true_north`` (and grid convergence)
    into the plan frame, origin at ``Site.lat/lon`` (``resolve/compass``). ``unit`` is the
    plan frame's unit and the unit of ``elevation`` properties in every frame.  A feature is a
    *parcel* when its ``role`` property is ``"parcel"`` or its geometry is a ``Polygon``;
    a *contour* when ``role`` is ``"contour"`` or the geometry is a ``LineString``.
    Contour grade comes from the ``elevation`` (or ``elev``/``z``) property.
    """
    if unit not in ("ft", "m"):
        raise ValueError(f"unsupported basemap unit {unit!r}; use 'ft' or 'm'")
    if frame not in ("plan", "crs", "lonlat"):
        raise ValueError(f"unsupported basemap frame {frame!r}; use 'plan', 'crs' or 'lonlat'")
    if frame != "plan" and site is None:
        raise ValueError(f"basemap frame {frame!r} needs the Site (origin, CRS, true north)")
    to_length = ft if unit == "ft" else m
    to_xy = _frame_to_plan(frame, site, to_length)
    data = json.loads(Path(path).read_text())
    features = data.get("features", []) if data.get("type") == "FeatureCollection" else [data]

    parcel: tuple[Point2D, ...] = ()
    contours: list[Contour] = []
    for feature in features:
        geometry = feature.get("geometry") or {}
        properties = feature.get("properties") or {}
        role = properties.get("role")
        gtype = geometry.get("type")
        coords = geometry.get("coordinates") or []
        if role == "parcel" or (role is None and gtype == "Polygon"):
            ring = coords[0] if gtype == "Polygon" and coords else coords
            parcel = _ring_to_points(ring, to_xy)
        elif role == "contour" or (role is None and gtype in ("LineString", "MultiLineString")):
            elevation = properties.get("elevation",
                                       properties.get("elev", properties.get("z", 0.0)))
            lines = coords if gtype == "MultiLineString" else [coords]
            for line in lines:
                pts = tuple(to_xy(c[0], c[1]) for c in line)
                if len(pts) >= 2:
                    contours.append(Contour(elevation=to_length(elevation), points=pts))
    return Basemap(parcel=parcel, contours=tuple(contours))


def _frame_to_plan(frame: str, site: Any, to_length):
    """``(x, y)`` in a basemap frame to a plan ``Point2D``."""
    if frame == "plan":
        return lambda x, y: pt(to_length(x), to_length(y))
    # Lazy: model sits below resolve; compass imports nothing from model at module level.
    from typehaus.resolve import compass

    convert = compass.grid_to_plan if frame == "crs" else compass.lonlat_to_plan

    def to_xy(x: float, y: float) -> Point2D:
        px, py = convert(x, y, site)
        return Point2D(m(px), m(py))
    return to_xy


class ZoningLimits(HausModel):
    """What the lot's district allows, as the house states it. None: not stated."""

    max_lot_coverage_pct: float | None = None
    max_height_ft: float | None = None
    accessory_max_height_ft: float | None = None        #: pitched: to mid-roof
    accessory_max_height_flat_ft: float | None = None   #: flat or shed: to the top
    #: Driveway and parking paving: the lesser of the share of the lot and the area.
    max_paving_pct: float | None = None
    max_paving_ft2: float | None = None
    #: A retaining wall's, fence's or cast court's own setback, from every lot line. Stated only
    #: from the district's adopted text; None prints the distance with no limit.
    yard_wall_setback_ft: float | None = None


def _ring_to_points(ring: list, to_xy) -> tuple[Point2D, ...]:
    pts = [to_xy(c[0], c[1]) for c in ring]
    # GeoJSON polygons repeat the first vertex to close the ring; the plan frame does not.
    if len(pts) >= 2 and pts[0].xy_m == pts[-1].xy_m:
        pts = pts[:-1]
    return tuple(pts)


for _name, _obj in (
    ("MonthlyNormal", MonthlyNormal),
    ("ZoningLimits", ZoningLimits),
    ("SubgradeModulus", SubgradeModulus),
    ("SoilBasis", SoilBasis),
    ("SoilParameters", SoilParameters),
    ("ConcreteServiceTemperature", ConcreteServiceTemperature),
    ("SetbackSpec", SetbackSpec),
    ("SpotElevation", SpotElevation),
    ("ImperviousSurface", ImperviousSurface),
    ("UtilityLine", UtilityLine),
    ("Contour", Contour),
    ("Easement", Easement),
    ("ErosionControl", ErosionControl),
    ("StreetFrontage", StreetFrontage),
    ("Benchmark", Benchmark),
):
    register_constructor(_name, _obj)
