"""Check orchestration: load preferences, build a CheckContext, run the registry."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import replace
from pathlib import Path

from typehaus.checks.registry import CheckContext, CheckReport, Tier, registered, run_checks
from typehaus.checks.soil import site_soil_basis, site_soil_class
from typehaus.engineering import (
    EngineeringContext,
    EngineeringRegister,
    EngineeringResults,
    load_register,
)
from typehaus.findings import Finding, HouseInputError
from typehaus.jurisdictions import JurisdictionProfile, profiles
from typehaus.model.plan import PlanModel
from typehaus.preferences import Preferences, load_preferences, resolve_profile
from typehaus.resolve import ResolvedModel, resolve


def build_engineering(model: ResolvedModel, prefs: Preferences, house_dir: Path | None,
                      soil_class: str | None = None,
                      soil_basis: object = None,
                      seismic_design_category: str | None = None,
                      irc_year: int | None = None,
                      ) -> tuple[EngineeringResults, EngineeringRegister]:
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
    if prefs.place is not None and jurisdiction.name == prefs.place.name:
        _refuse_unknown_checks(jurisdiction)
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


def _refuse_unknown_checks(place: JurisdictionProfile) -> None:
    """A checklist line of the house's own naming no check would read UNKNOWN for ever."""
    known = {check_id for check_id, _fn in registered()}
    shipped = {check_id for profile in profiles() for check_id in profile.permit_check_ids()}
    if unknown := sorted(place.permit_check_ids() - known - shipped):
        raise HouseInputError(f"jurisdiction.toml [[permit_items]]: no check is named "
                              f"{', '.join(unknown)}")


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
                   only: str | Iterable[str] | None = None,
                   pause: Callable[[], object] | None = None) -> CheckReport:
    """Run the registry against an already-resolved model (``only``, ``pause``: ``run_checks``).

    ``preferences`` wins over ``house_dir`` for callers that have already loaded them and
    hold no directory — the cover sheet is exactly that caller. Passing neither would
    silently fall back to an empty ``Preferences()``, hiding ``[envelope].ach50`` and every
    other authored preference from the gate.
    """
    ctx = build_context_from_model(model, resolve_findings, house_dir, profile, preferences)
    return run_checks(ctx, tier, only=only, pause=pause)
