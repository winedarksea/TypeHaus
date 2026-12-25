"""Project / Site / Building / Storey containers."""

from __future__ import annotations

import uuid
from typing import Any, Literal

from pydantic import model_validator

from typehaus.model.base import Element, HausModel
from typehaus.model.refs import FaceRef, face
from typehaus.model.registry import register_constructor, register_element
from typehaus.model.site import (
    Benchmark,
    ConcreteServiceTemperature,
    Contour,
    Easement,
    ErosionControl,
    ImperviousSurface,
    MonthlyNormal,
    SetbackSpec,
    SoilBasis,
    SoilParameters,
    SpotElevation,
    StreetFrontage,
    SubgradeModulus,
    UtilityLine,
    ZoningLimits,
)
from typehaus.quantities import Angle, Length, Point2D, Temperature, deg


class Site(HausModel):
    """Georeferencing + design-day boundary conditions (#11, #41)."""

    lat: float  # lat/lon is the plan origin (0, 0): survey imports and IfcMapConversion
    lon: float  # are measured from it
    elevation: Length
    # The metre grid lat/lon is projected in: the NAD83 UTM zone of ``lon`` unless authored.
    # None outside zones 1-23N, where a house states its own.
    crs: str | None = None
    # θ, clockwise on the plan from project north (+y) to true north: true bearing = plan
    # bearing − θ. Read only through ``resolve/compass.py`` (decision #153).
    true_north: Angle = deg(0)
    grade: Length | None = None
    design_temp_heating: Temperature | None = None  # 99% heating design temp
    design_temp_cooling: Temperature | None = None  # 1% cooling design temp
    # The wet bulb coincident with ``design_temp_cooling`` (the "88/72" a code table prints).
    # It sets the outdoor humidity ratio, and so the infiltration and ventilation latent load.
    design_wet_bulb_cooling: Temperature | None = None
    # Ground snow load p_g (ASCE 7 / IRC Table R301.2(1) — a jurisdictional figure, not a
    # derived one). Minneapolis is 50 psf. The roof framing sheet prints the load case from
    # this; without it that sheet states no load case at all.
    ground_snow_load_psf: float | None = None
    # Frost depth stated for this lot. The deeper of this and the place's governs, so it can
    # raise the adopted depth and never lower it (``checks/soil.governing_frost_depth_in``).
    frost_depth: Length | None = None
    # Design air-freezing index for IRC R403.3, in degree-days F. None: not stated.
    air_freezing_index_f_days: float | None = None
    # Design wind, the same kind of fact as the snow load above: a jurisdictional figure and
    # two site observations, not anything the model can derive.
    #
    # ``design_wind_speed_mph`` is V_ult, the ASCE 7 *basic* wind speed — a 3-second gust at
    # 33 ft in Exposure C, strength-level. It is NOT an exposure-adjusted number: exposure
    # enters later through K_z, which is why the two fields are independent and why a house
    # may legitimately carry V_ult from a code table and an exposure read off its own
    # surroundings.
    design_wind_speed_mph: float | None = None
    # ASCE 7-16 §26.7.3 surface-roughness exposure, determined per site (IRC R301.2.1.4
    # defers to it). B = suburban/wooded, C = open terrain, D = open water.
    wind_exposure: Literal["B", "C", "D"] | None = None
    # "flat": none of the three topographic conditions of ASCE 7-16 §26.8.1 is met here, so K_zt
    # is 1.0. Every calculation uses 1.0; unstated, the calculation package prints it as still
    # to be confirmed.
    topography: Literal["flat"] | None = None
    # ASCE 7-16 Table 1.5-1 / IBC Table 1604.5. A dwelling is II. The category selects which
    # wind map is read (return period), so it belongs beside the speed, not apart from it.
    risk_category: Literal["I", "II", "III", "IV"] | None = None
    # Monthly climate normals, January..December, for the seasonal-mean (ISO 13788-style)
    # condensation gate. Empty means the gate is not evaluable; the design-hour screen
    # still runs off design_temp_heating.
    monthly_normals: tuple[MonthlyNormal, ...] = ()
    # Below-grade boundary temperature, °F (≈ annual mean deep-ground temperature).
    # Below-grade envelope ΔT uses this instead of treating soil as 99% design-hour air.
    soil_temp_f: float | None = None
    # Peak-to-mean swing of the GROUND SURFACE temperature about that annual mean, °F.
    # ASHRAE Fundamentals Ch. 18 Fig. 13's amplitude map; 22 °F for the North Central US.
    # The same class of fact as ``ground_snow_load_psf`` and ``design_wind_speed_mph``: one
    # figure read off one published map for this location, citable, not derivable.
    #
    # It is the other half of ``soil_temp_f``, and the below-grade load needs both.
    # ``soil_temp_f`` is where the ground sits on ANNUAL AVERAGE, which is the right
    # boundary for an annual energy model; a 99% heating design hour sits at the BOTTOM of
    # the swing, ``annual_mean - amplitude``. Charging a basement wall the annual mean at
    # the design hour understated its ΔT by that amplitude — 23 °F where the real figure is
    # 45 (→ ``checks/building_science/ground.py``).
    ground_surface_amplitude_f: float | None = None
    # The site's own soil, when it has been established for THIS parcel — the same class of
    # fact as ``ground_snow_load_psf`` and ``design_wind_speed_mph`` above, and stated here
    # for the same reason: a code profile is shared by every house that names it, so a
    # county's soil survey does not belong in one. The engine profile keeps a presumptive
    # value and the site's answer wins where it is given; a house with no soils report
    # states neither and gets the profile's presumption, unchanged.
    #
    # ``soil_class`` is the IRC Table R405.1 / Unified group ("GM", "SC", "CL", …), which
    # selects the equivalent-fluid lateral pressure the foundation checks read.
    soil_class: str | None = None
    # The group of the soil placed against the walls, where it is not the site's own: a clay
    # site backfilled with sand. The lateral pressures read it; bearing and sliding stay on
    # ``soil_class``. It is taken to fill the whole wedge a wall holds back.
    backfill_class: Literal["GW", "GP", "SW", "SP", "GM", "GC", "SM", "SM-SC", "ML", "SC",
                            "ML-CL", "CL"] | None = None  # Table 1610.1 gives MH and CH none
    # Presumptive load-bearing value, psf (IRC Table R401.4.1), or a geotechnical report's
    # allowable. Stated apart from ``soil_class`` because a report routinely gives one
    # without the other.
    soil_bearing_psf: float | None = None
    # The owner's assumption for a cast window well's footing alone (Minn. R. 1309.0404 note f);
    # no other footing is sized on it, and a ``soil_bearing_psf`` overrides it.
    cast_well_soil_bearing_psf: float | None = None
    # Where ``soil_class`` came from. Absent, every engineering record takes the class as
    # PRESUMED and says so — saying nothing is not evidence. A ``provenance="geotechnical"``
    # basis is what an investigation on this parcel writes, and it clears the flag.
    soil_basis: SoilBasis | None = None
    # Soil parameters a retaining court's design is closed on (``specified_soil``), and the
    # report's values once it is in (``confirmed_soil``); records grade on the confirmed
    # values where given, else the specified, else the IBC Table 1806.2 presumptions.
    specified_soil: SoilParameters | None = None
    confirmed_soil: SoilParameters | None = None
    # A geotechnical report's subgrade stiffness. Absent, ``engineering/base_rotation`` runs a
    # presumptive band anchored on IBC §1806.3.4; present, the measured value governs.
    lateral_subgrade_modulus: SubgradeModulus | None = None
    # The concrete's effective service temperature range and the specified set floor,
    # cited (AASHTO LRFD Table 3.12.2.1.1-1 row). Read by ``thermal_break`` in place of
    # design AIR temperatures, which a buried, lagging mass never reaches.
    concrete_service_temperature: ConcreteServiceTemperature | None = None
    # --- Parcel identity (title block, cover PROJECT DATA, C-101) -----------------------
    # Facts about the lot, not preferences about how to grade it, so they live on the model.
    # A permit reviewer reads all four off the title block before anything else.
    address: str | None = None
    pin: str | None = None  # county parcel identification number
    legal_description: str | None = None
    zoning_district: str | None = None  # St Paul post-Ord. 23-43: "RL" | "H1" | "H2"
    zoning_limits: ZoningLimits | None = None   # None: no limit is printed
    # Where the parcel ring came from. ``None`` means nobody has said, which is a different
    # and worse answer than an honest "placeholder": the drawing then cannot mark itself.
    # ``"survey"`` is the only value a permit set may print without a caveat, and it earns
    # ``survey_by`` / ``survey_date`` beside it.
    # ``"plat"`` sits between the two: the dimensions are STATED — off a recorded plat, a
    # county parcel record or a deed — but nobody has certified them and no corner has been
    # located in the field. That is a real and common project state, and it is neither a
    # drawn stand-in nor a survey, so it grades UNKNOWN rather than borrowing either
    # verdict (``checks/code/site.py::site_parcel_is_surveyed``). A survey is still owed.
    parcel_basis: Literal["placeholder", "plat", "survey"] | None = None
    survey_by: str | None = None  # licensed surveyor of record
    survey_date: str | None = None  # ISO date of the certified survey
    # NOTE: no stored lot area. It is derived from ``parcel`` (emit/draw/site_metrics.py) so
    # the cover sheet and C-101 cannot disagree about the same ring.
    parcel: tuple[Point2D, ...] = ()  # closed CCW ring, plan frame
    setbacks: tuple[SetbackSpec, ...] = ()
    spot_elevations: tuple[SpotElevation, ...] = ()
    impervious_surfaces: tuple[ImperviousSurface, ...] = ()  # walks/patios/slabs abutting the house
    utilities: tuple[UtilityLine, ...] = ()
    contours: tuple[Contour, ...] = ()  # survey topo lines from a GeoJSON basemap
    # --- What St Paul reviews on C-101, in the order it reads them ---------------------
    easements: tuple[Easement, ...] = ()  # recorded burdens nothing may be built over
    erosion_controls: tuple[ErosionControl, ...] = ()  # silt fence, rock entrance, inlet
    streets: tuple[StreetFrontage, ...] = ()  # abutting public streets and their ROW
    benchmark: Benchmark | None = None  # the point every elevation on the set recovers from

    @model_validator(mode="before")
    @classmethod
    def _derive_crs(cls, data: Any) -> Any:
        """NAD83 / UTM zones 1N-23N are EPSG:26901-26923, 6 degrees each from 180 W."""
        if isinstance(data, dict) and data.get("crs") is None and "lon" in data:
            zone = int((float(data["lon"]) + 180.0) // 6.0) + 1
            if 1 <= zone <= 23 and float(data.get("lat", 0.0)) > 0.0:
                return {**data, "crs": f"EPSG:{26900 + zone}"}
        return data

    @model_validator(mode="after")
    def _expansive_is_about_a_stated_soil(self) -> Site:
        if self.soil_class is None and getattr(self.soil_basis, "expansive", None) is not None:
            raise ValueError("soil_basis.expansive is about the site's soil: state soil_class")
        return self


@register_element
class Storey(Element):
    """A level *within one building*. Resolves in the shared project-north plan frame.

    ``building`` names the :class:`Building` this level belongs to, and is the axis a storey
    key was overloaded to carry. A storey is a DATUM PLANE, not a container of structures —
    Revit's Level, IFC's ``IfcBuildingStorey``; the container is the building. Two buildings
    may hold a level at the same ``elevation`` (a detached garage's deck is at the house's
    main datum), which a single flat storey list cannot express.

    Empty means "the one implicit building" — see ``PlanModel.building_of``. A house that
    knows about only one structure authors nothing and reads exactly as before.
    """

    elevation: Length
    default_ceiling_height: Length
    vertical_datum: FaceRef = face("sheathing-ext")  # #43 default
    building: str = ""
    level: str = ""
    """The storey this one is DRAWN WITH — same floor plan, same work package. Empty = alone.

    Names another storey's ``tag`` rather than a free label, so there is nothing to keep in
    sync: ``Storey(tag="garage", level="main")`` says "the garage is drawn on the main floor
    plan", and ``main`` itself authors nothing.

    The third axis, and the one a drawing actually wants. ``building`` says which structure a
    storey belongs to and ``elevation`` says where its datum is; neither answers "is this the
    same floor as that". The garage bears its wood walls at ``-1'-0"`` (the ICF stem top) and
    the house's main deck is at ``0'-0"``, so grouping on elevation alone puts them on
    separate floor plans and cuts the north entry — whose landing is ``0'-0"`` and whose
    screen wall stands on the garage's datum — in half. A foot is a step, not a storey, and no
    builder wants the garage on its own sheet away from the house it is attached to.

    Authored rather than inferred from a tolerance: "within four feet is the same floor" is a
    magic number that works here and silently merges two real floors in the next house. Which
    storeys are one floor is a claim the designer makes, like building membership.
    """


@register_element
class Building(Element):
    """One structure on the site. ``IfcSite -> IfcBuilding[] -> IfcBuildingStorey[]``.

    Membership is AUTHORED on the storey, not derived: a building is a design claim, not a
    geometric fact (a canopy may be strapped to a garage and still be its own structure).
    ``integrity.building_partition`` verifies the claim against the wall graph.

    ``tag`` defaults to empty so ``Project.building`` — the unrelated title-block name —
    still constructs as ``Building(name=...)``; an entry in ``Project.buildings`` must name
    one, which the loader enforces.
    """

    tag: str = ""
    name: str = "Building"
    # Not an occupancy and not a structural fact: which kind of thing this is for the
    # purpose of the checks that only reach dwellings. ``sitework`` covers pads, raised
    # garden beds and the like — structures nothing is occupied in.
    kind: Literal["dwelling", "accessory", "sitework"] = "dwelling"


class Project(HausModel):
    """The plan root. ``project_uuid`` is generated once by ``haus new``."""

    name: str
    project_uuid: uuid.UUID
    site: Site
    # The TITLE-BLOCK name, printed on every sheet. Deliberately NOT re-overloaded into the
    # structure axis: ``buildings`` below is that, and conflating them would re-create the
    # exact overload this field pair exists to undo.
    building: Building = Building()
    # The structures on the site, in sheet order — the order ``(building_order, elevation)``
    # sorts by, so a sheet index cannot interleave two buildings. Empty means one implicit
    # building holding every storey.
    buildings: tuple[Building, ...] = ()
    format_version: int = 1
    requires_engine: str = ">=0.1,<0.2"
    active_code_profile: str | None = None
    # Title-block identity. No ``firm``/``architect``: Minn. Stat. 326.03 exempts a one- or
    # two-family dwelling from needing a design professional at all, so a set that printed an
    # empty ARCHITECT row would be asserting a gap that is not one. ``preparer`` is whoever
    # drew the set, licensed or not.
    number: str | None = None  # project / job number
    owner: str | None = None
    preparer: str | None = None
    # The derived opening head flashing's metal (resolve/opening_flashing.py). A house names
    # its own trim coil here; the engine cannot name a house-local tag.
    opening_flashing_material: str = "formed-steel-flashing"
    # Treated-framing nail per material tag (``takeoff/treated_framing_fasteners.py``); a
    # treated material not named here takes the library's HDG A153 default.
    treated_framing_fasteners: dict[str, str] = {}


for _name, _obj in (
    ("Site", Site),
    ("Storey", Storey),
    ("Building", Building),
    ("Project", Project),
    ("face", face),
    ("FaceRef", FaceRef),
):
    register_constructor(_name, _obj)
