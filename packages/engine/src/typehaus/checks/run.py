"""Check orchestration: load preferences, build a CheckContext, run the registry (→ 12)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path

try:  # tomllib is stdlib on 3.11+; fall back to tomli on older interpreters
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore[no-redef]

from typehaus.checks.code.mn_residential.profile import DEFAULT_PROFILE_NAME, get_profile
from typehaus.checks.jurisdiction import JurisdictionProfile
from typehaus.checks.print_layout import parse_sheet_layouts
from typehaus.checks.registry import (
    CheckContext,
    CheckReport,
    FramingPreferences,
    MepPreferences,
    PlumbingPreferences,
    Preferences,
    PrintPreferences,
    ReferenceUnderlay,
    StructuralPreferences,
    Tier,
    run_checks,
)
from typehaus.checks.soil import site_soil_basis, site_soil_class
from typehaus.engineering import (
    EngineeringContext,
    EngineeringRegister,
    EngineeringResults,
    load_register,
)
from typehaus.findings import Finding
from typehaus.model.plan import PlanModel
from typehaus.resolve import ResolvedModel, resolve


def load_preferences(house_dir: Path) -> Preferences:
    path = house_dir / "preferences.toml"
    if not path.exists():
        return Preferences()
    data = tomllib.loads(path.read_text())
    project = data.get("project", {})
    env = data.get("envelope", {})
    framing = data.get("framing", {})
    plumbing = data.get("plumbing", {})
    structural = data.get("structural", {})
    underlays = tuple(ReferenceUnderlay(
        path=item["path"], storey=item["storey"],
        origin_x_m=float(item.get("origin_x_m", 0.0)),
        origin_y_m=float(item.get("origin_y_m", 0.0)),
        width_m=float(item["width_m"]), height_m=float(item["height_m"]),
        rotation_deg=float(item.get("rotation_deg", 0.0)),
        opacity=float(item.get("opacity", 0.25)),
    ) for item in data.get("underlay", ()))
    mep = data.get("mep", {})
    suppressed = frozenset(data.get("checks", {}).get("suppress", []))
    printing = data.get("print", {})
    return Preferences(
        window_u=env.get("window_u"), ach50=env.get("ach50"),
        cfm50=env.get("cfm50"),
        infiltration_n_factor=env.get("infiltration_n_factor"),
        infiltration_storeys=env.get("infiltration_storeys"),
        interior_setpoint_f=env.get("interior_setpoint_f", 70.0),
        cooling_setpoint_f=env.get("cooling_setpoint_f", 75.0),
        cooling_relative_humidity=env.get("cooling_relative_humidity", 0.50),
        interior_relative_humidity=env.get("interior_relative_humidity", 0.35),
        monthly_interior_relative_humidity=env.get(
            "monthly_interior_relative_humidity", 0.35),
        exterior_relative_humidity=env.get("exterior_relative_humidity", 0.80),
        south_wwr_threshold=env.get("south_wwr_threshold", 0.40),
        adequate_overhang_ft=env.get("adequate_overhang_ft", 2.0),
        min_partition_stc=data.get("acoustics", {}).get("min_partition_stc"),
        framing=FramingPreferences(
            module_in=framing.get("module_in", 16.0),
            corner=framing.get("corner", "3-stud"),
            max_window_ro_unbroken_in=framing.get("max_window_ro_unbroken_in", 14.0),
            max_window_ro_nonbearing_in=framing.get("max_window_ro_nonbearing_in", 30.0),
            max_window_ro_bearing_in=framing.get("max_window_ro_bearing_in", 27.0),
            interference_tolerance_in=framing.get("interference_tolerance_in", 0.25),
        ),
        plumbing=PlumbingPreferences(
            drain_stack_required_structure_in=plumbing.get(
                "drain_stack_required_structure_in", 5.5),
            visible_basement_material=plumbing.get("visible_basement_material"),
            visible_basement_finish=plumbing.get("visible_basement_finish"),
        ),
        mep=MepPreferences(
            max_run_developed_over_straight=mep.get(
                "max_run_developed_over_straight", 2.5),
            min_graded_run_ft=mep.get("min_graded_run_ft", 20.0),
            ceiling_intrusion_in=mep.get("ceiling_intrusion_in", 3.0),
            min_ceiling_exposure_ft=mep.get("min_ceiling_exposure_ft", 0.5),
            terminal_grace_in=mep.get("terminal_grace_in", 24.0),
            vent_terminal_above_grade_in=mep.get("vent_terminal_above_grade_in"),
            exposed_service_headroom_ft=mep.get(
                "exposed_service_headroom_ft", 80.0 / 12.0),
            fixture_drain_reach_in=mep.get("fixture_drain_reach_in", 12.0),
            max_drain_offset_slope_in_per_ft=mep.get(
                "max_drain_offset_slope_in_per_ft", 12.0),
            max_drain_offset_fall_in=mep.get("max_drain_offset_fall_in", 18.0),
            max_undrawn_deck_hole_in=mep.get("max_undrawn_deck_hole_in", 2.0),
            door_transfer_max_pa=mep.get("door_transfer_max_pa", 3.0),
            min_drain_slope_margin_in_per_ft=mep.get(
                "min_drain_slope_margin_in_per_ft", 0.0625),
            fireblock_min_web_in=mep.get("fireblock_min_web_in", 1.5),
            routing=dict(mep.get("routing") or {}),
            illuminance_lux=dict(mep.get("illuminance_lux") or {}),
            luminaire_body_clear_height_in=mep.get("luminaire_body_clear_height_in", 38.0),
            luminaire_tall_body_height_in=mep.get("luminaire_tall_body_height_in", 72.0),
            luminaire_tall_face_setback_in=mep.get("luminaire_tall_face_setback_in", 12.0),
            luminaire_service_band_in=mep.get("luminaire_service_band_in", 24.0),
            luminaire_opener_clearance_in=mep.get("luminaire_opener_clearance_in", 6.0),
        ),
        structural=StructuralPreferences(
            max_guard_dead_load_on_wood_plf=structural.get(
                "max_guard_dead_load_on_wood_plf", 50.0),
            roof_beam_snow_psf=structural.get("roof_beam_snow_psf"),
            roof_beam_dead_psf=structural.get("roof_beam_dead_psf", 10.0),
            deck_snow_psf=structural.get("deck_snow_psf"),
            roof_beam_drift_width_ft=structural.get("roof_beam_drift_width_ft"),
            roof_beam_balanced_snow_psf=structural.get("roof_beam_balanced_snow_psf"),
            roof_beam_drift_surcharge_psf=structural.get("roof_beam_drift_surcharge_psf"),
            hanging_seat_impact_factor=structural.get("hanging_seat_impact_factor"),
            balcony_planter=dict(structural.get("balcony_planter") or {}),
            deck_balanced_snow_psf=structural.get("deck_balanced_snow_psf"),
        ),
        underlays=underlays,
        print_options=PrintPreferences(
            issue=printing.get("issue"),
            permit_add=tuple(printing.get("permit_add", ())),
            permit_drop=tuple(printing.get("permit_drop", ())),
            sheets=parse_sheet_layouts(printing.get("sheets", ())),
            review_stamp=tuple(float(printing["review_stamp"][key]) for key in (
                "width_in", "height_in", "right_in", "bottom_in"))
            if "review_stamp" in printing else None,
        ),
        suppressed=suppressed,
        jurisdiction=project.get("jurisdiction"),
    )


def resolve_profile(preferences: Preferences,
                    explicit: str | None = None) -> JurisdictionProfile:
    """Pick the jurisdiction, in precedence order: explicit flag > preferences.toml > default.

    This lets a house state its own jurisdiction via ``preferences.toml``'s ``jurisdiction``
    key, which ``haus new`` already writes, without needing an explicit flag at every call
    site.
    """
    name = explicit or preferences.jurisdiction or DEFAULT_PROFILE_NAME
    return get_profile(name)


def build_engineering(model: ResolvedModel, prefs: Preferences, house_dir: Path | None,
                      soil_class: str | None = None,
                      soil_basis: object = None,
                      seismic_design_category: str | None = None,
                      irc_base: str | None = None,
                      ) -> tuple[EngineeringResults,
                                                          EngineeringRegister]:
    """The suite's result map and the house's seal register, for one CheckContext.

    One construction point, called from both context builders below, so ``haus check``,
    ``run_from_model`` (the cover sheet's caller) and the pytest plugin cannot disagree
    about whether a house has engineering in it.

    The results map is lazy: constructing it computes nothing.
    """
    from typehaus.checks.structural.bracing_surplus import surplus_reader

    results = EngineeringResults(
        EngineeringContext(plan=model.plan, model=model, preferences=prefs,
                           soil_class=soil_class, soil_basis=soil_basis,
                           bracing=surplus_reader(model),
                           seismic_design_category=seismic_design_category,
                           irc_base=irc_base))
    return results, load_register(house_dir)


def build_context(plan: PlanModel, house_dir: Path | None = None,
                  profile: str | None = None) -> tuple[CheckContext, list[Finding]]:
    model, resolve_findings = resolve(plan)
    return build_context_from_model(model, resolve_findings, house_dir, profile), resolve_findings


def build_context_from_model(
    model: ResolvedModel, resolve_findings: list[Finding],
    house_dir: Path | None = None, profile: str | None = None,
    preferences: Preferences | None = None,
) -> CheckContext:
    """Compose checks and engineering over the caller's resolved snapshot, without resolving."""
    prefs = preferences or (load_preferences(house_dir) if house_dir else Preferences())
    jurisdiction = resolve_profile(prefs, profile)
    # The site's soil report wins over the jurisdiction's regional presumption.
    engineering, register = build_engineering(
        model, prefs, house_dir, site_soil_class(model.plan, jurisdiction),
        site_soil_basis(model.plan, jurisdiction), jurisdiction.seismic_design_category,
        jurisdiction.irc_base)
    return CheckContext(
        plan=model.plan, model=model, preferences=prefs, profile=jurisdiction,
        resolve_findings=list(resolve_findings), engineering=engineering,
        engineering_register=register,
    )


def run(plan: PlanModel, house_dir: Path | None = None, profile: str | None = None,
        tier: Tier | None = None, *, suppress: bool = True) -> CheckReport:
    """The registry against a plan.

    ``suppress=False`` lifts ``[checks] suppress`` for this run alone and writes nothing.
    A suppression in ``preferences.toml`` is a debt with a number on it — the entries say so
    themselves — and measuring that number should not mean editing the file and remembering
    to put it back. It is the diagnostic an open campaign is worked against.
    """
    ctx, _ = build_context(plan, house_dir, profile)
    if not suppress:
        # ctx is freshly built above and belongs to this call, so clearing the field on it
        # cannot reach another reader; `replace` keeps every other preference intact.
        ctx.preferences = replace(ctx.preferences, suppressed=frozenset())
    return run_checks(ctx, tier)


def run_from_model(model: ResolvedModel, resolve_findings: list[Finding],
                   house_dir: Path | None = None, profile: str | None = None,
                   tier: Tier | None = None,
                   preferences: Preferences | None = None,
                   only: str | Iterable[str] | None = None) -> CheckReport:
    """Run the registry against an already-resolved model (``only``: see ``run_checks``).

    ``preferences`` wins over ``house_dir`` for callers that have already loaded them and
    hold no directory — the cover sheet is exactly that caller. Passing neither would
    silently fall back to an empty ``Preferences()``, hiding ``[envelope].ach50`` and every
    other authored preference from the gate.
    """
    ctx = build_context_from_model(model, resolve_findings, house_dir, profile, preferences)
    return run_checks(ctx, tier, only=only)
