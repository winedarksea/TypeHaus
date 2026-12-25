"""Typed inputs for the revised courtyard study.

Every field that normally comes from a survey, geotechnical report, product submittal or
structural calculation carries that basis.  A planning assumption is usable for screening,
but remains visible as an unresolved requirement in the published comparison.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class BasedValue(Generic[T]):
    value: T
    basis: str
    measured: bool = False


@dataclass(frozen=True)
class SoilProfile:
    ordinary_retained_height_ft: BasedValue[float]
    unit_weight_pcf: BasedValue[float]
    at_rest_efp_pcf: BasedValue[float]
    active_efp_pcf: BasedValue[float]
    interface_friction: BasedValue[float]
    allowable_bearing_psf: BasedValue[float]
    vertical_support_pci: BasedValue[float | None]
    horizontal_support_pci: BasedValue[float | None]
    groundwater_height_ft: BasedValue[float | None]


@dataclass(frozen=True)
class CourtWallTags:
    """Which authored element plays each role in the coupled model.

    Read off the model by ``model_inputs.court_wall_tags``; the defaults are role labels,
    used only where the study runs without a plan. ``*_upper`` is a leg's collinear
    extension beyond the open end; ``cross`` is the walls' ``base_restraint_ref``; ``tie``
    the veneer beam spanning the upper legs.
    """

    left_upper: str = "leg-L-upper"
    left: str = "leg-L"
    right_upper: str = "leg-R-upper"
    right: str = "leg-R"
    end: str = "end-wall"
    cross: str = "cross-member"
    tie: str = "veneer-tie"


@dataclass(frozen=True)
class CourtGeometry:
    clear_width_ft: float
    retained_side_length_ft: float
    concrete_stem_height_ft: float
    concrete_top_elevation_ft: float
    footing_depth_ft: float
    stem_thickness_in: float
    footing_width_ft: float
    toe_ft: float
    #: The end wall's footing is the legs' section plus this much more TOE (court side) and
    #: HEEL (outboard, FT-SG-S +6" since free body §15n); stem and depth are shared.
    end_toe_extension_ft: float = 0.0
    end_heel_extension_ft: float = 0.0
    walls: CourtWallTags = field(default_factory=CourtWallTags)
    #: The coupled model's own: the legs' run past the open end, the cross-member's and the
    #: veneer tie's depths, and the walls' f'c (the shells' and members' stiffness).
    #: ``None``: nothing in the model plays that part.
    upper_leg_length_ft: float | None = None
    cross_member_depth_in: float | None = None
    tie_depth_in: float | None = None
    concrete_fc_psi: float = 5000.0
    #: The clear span ``veneer_beam`` grades the tie at; ``None`` where it grades none.
    veneer_clear_span_ft: float | None = None

    @property
    def heel_ft(self) -> float:
        return self.footing_width_ft - self.toe_ft - self.stem_thickness_in / 12.0


@dataclass(frozen=True)
class PlantingProfile:
    layout: str
    raised_height_ft: float
    clear_width_ft: float
    setback_ft: float


@dataclass(frozen=True)
class ConnectionAssumptions:
    grade_beam: BasedValue[str]
    veneer_beam: BasedValue[str]
    porch_bracing: BasedValue[str]
    monolithic_corners: BasedValue[bool]
    thermal_break_connection: BasedValue[str]
    balcony_reactions_lb: BasedValue[tuple[float, float, float, float] | None]


@dataclass(frozen=True)
class DrainageInputs:
    wall_drain_outlet: BasedValue[str]
    bearing_stone_outlet: BasedValue[str]
    sump_available: BasedValue[bool | None]
    infiltration_rate_in_hr: BasedValue[float | None]
    blocked_drain_water_height_ft: BasedValue[float]


@dataclass(frozen=True)
class CourtDesignInput:
    geometry: CourtGeometry
    soil: SoilProfile
    connections: ConnectionAssumptions
    drainage: DrainageInputs

    def unresolved_requirements(self) -> tuple[str, ...]:
        checks = (
            (self.soil.vertical_support_pci, "vertical soil-support modulus"),
            (self.soil.horizontal_support_pci, "horizontal soil-support modulus"),
            (self.soil.groundwater_height_ft, "seasonal groundwater elevation"),
            (self.connections.balcony_reactions_lb, "four balcony-column reactions"),
            (self.drainage.sump_available, "sump availability and emergency power"),
            (self.drainage.infiltration_rate_in_hr, "field infiltration rate"),
        )
        return tuple(name for item, name in checks if item.value is None)


#: The ordinary yard the court walls stand in, measured **up from the footing top**, feet.
#:
#: ** THIS WAS 5.0 UNTIL 2026-09-14 AND THE MODEL HAS NEVER SAID 5.0. ** The authored yard
#: is -3'-4" and the footing top is -9'-1 7/16", so the ordinary fill against the stem is
#: 5.7865 ft; the 40" terrace above it makes up the rest of the 9.1198 ft stem
#: (5.7865 + 3.3333 = 9.1198 exactly). The old literal understated it by nine inches in the
#: **unsafe** direction: height taken out of "ordinary" lands in the finite-strip surcharge
#: instead, and the strip solution is gentler than direct at-rest pressure.
#:
#: It remains a literal only because this module must build a design input with no plan in
#: hand — the report's standalone path and the load benchmarks in
#: ``tests/test_retaining_court_study.py``. **The model supersedes it**:
#: ``model_inputs.design_input_from_model`` reads the yard from the site's own grade spots,
#: and that is the path the study script (houses/catlin/scripts) takes. If the two ever disagree,
#: ``tests/test_retaining_court_study.py`` says so and the model is right.
CATLIN_ORDINARY_RETAINED_HEIGHT_FT = 5.786458333333333


def default_design_input(*, stem_thickness_in: float = 12.0,
                         footing_width_ft: float = 7.0,
                         toe_ft: float = 3.0,
                         end_toe_extension_ft: float = 16.0 / 12.0,
                         end_heel_extension_ft: float = 0.5) -> CourtDesignInput:
    """Catlin study basis. Site-dependent values stay explicitly unresolved."""

    return CourtDesignInput(
        geometry=CourtGeometry(
            clear_width_ft=17.0, retained_side_length_ft=16.0 + 4.0 / 12.0,
            concrete_stem_height_ft=9.1198, concrete_top_elevation_ft=0.0,
            footing_depth_ft=1.0, stem_thickness_in=stem_thickness_in,
            footing_width_ft=footing_width_ft, toe_ft=toe_ft,
            end_toe_extension_ft=end_toe_extension_ft,
            end_heel_extension_ft=end_heel_extension_ft,
            upper_leg_length_ft=10.4429, cross_member_depth_in=12.0, tie_depth_in=17.75,
        ),
        soil=SoilProfile(
            ordinary_retained_height_ft=BasedValue(
                CATLIN_ORDINARY_RETAINED_HEIGHT_FT,
                "authored yard grade less the footing top; superseded by the model"),
            unit_weight_pcf=BasedValue(120.0, "midpoint of 110-130 pcf screening band"),
            at_rest_efp_pcf=BasedValue(60.0, "IBC 2018 Table 1610.1 presumptive SM"),
            active_efp_pcf=BasedValue(45.0, "IBC 2018 Table 1610.1 presumptive SM"),
            interface_friction=BasedValue(0.35, "IBC Table 1806.2 class 3 washed stone"),
            allowable_bearing_psf=BasedValue(3000.0, "IBC Table 1806.2 class 3; verify subgrade"),
            vertical_support_pci=BasedValue(None, "geotechnical report required"),
            horizontal_support_pci=BasedValue(None, "geotechnical report required"),
            groundwater_height_ft=BasedValue(None, "piezometer/seasonal observation required"),
        ),
        connections=ConnectionAssumptions(
            grade_beam=BasedValue("monolithic fixed connection", "authored pour sequence"),
            veneer_beam=BasedValue("fixed-ended until connection design", "screening model"),
            porch_bracing=BasedValue("excluded", "required no-credit comparison"),
            monolithic_corners=BasedValue(True, "authored single wall placement"),
            thermal_break_connection=BasedValue(
                "GFRP dowels transfer stated shear only; stiffness unresolved",
                "authored detail; manufacturer/engineer data required"),
            balcony_reactions_lb=BasedValue(None, "coupled gravity/lateral analysis required"),
        ),
        drainage=DrainageInputs(
            wall_drain_outlet=BasedValue(
                "soakaway course under the beds, overflow to SM-B-RADON", "modelled network"),
            bearing_stone_outlet=BasedValue(
                "shared storage; invert survey required", "modelled section"),
            sump_available=BasedValue(None, "owner/MEP decision required"),
            infiltration_rate_in_hr=BasedValue(None, "field test required"),
            blocked_drain_water_height_ft=BasedValue(5.0, "credible blocked-collection envelope"),
        ),
    )
