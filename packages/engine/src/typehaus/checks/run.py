"""Check orchestration: load preferences, build a CheckContext, run the registry."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path

from typehaus.checks.code.mn_residential.profile import DEFAULT_PROFILE_NAME, get_profile
from typehaus.checks.jurisdiction import JurisdictionProfile
from typehaus.checks.preferences_file import load_preferences
from typehaus.checks.registry import (
    CheckContext,
    CheckReport,
    Preferences,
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
                      irc_year: int | None = None,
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
                           bracing=surplus_reader(model, seismic_design_category),
                           seismic_design_category=seismic_design_category,
                           irc_year=irc_year))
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
        jurisdiction.irc_year)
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
