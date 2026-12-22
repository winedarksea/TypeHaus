"""MN climate-zone-6 prescriptive envelope check (→ Permit-ready plan set Phase 7).

``evaluate_envelope`` is the pure analysis both the check and the EN-1 sheet consume (the
same "one function, two consumers" shape as ``analyze_wwr``/``estimate_block_load``).
Per-assembly rows are tri-state: an assembly with ``unknown_materials`` (missing
``r_per_inch``) surfaces UNKNOWN, never a silent PASS — the honest-EN-1 point of this phase.
A component only earns a row when the prescriptive table actually binds it: interior
partitions/floors between two conditioned spaces and freestanding unconditioned structures
are scoped out rather than reported as failures they are not.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.analysis import assembly_r_value
from typehaus.checks.registry import CheckContext, Preferences, Tier, check
from typehaus.findings import Finding, Result, Severity
from typehaus.model.plan import PlanModel
from typehaus.resolve.envelope_geometry import envelope_geometry
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.solid_categories import is_pour_slab


@dataclass(frozen=True)
class PrescriptiveEnvelope:
    """MN 2024 Residential Code, IRC Table N1102.1.2, climate zone 6 (Minnesota)."""

    ceiling_r: float = 49.0
    floor_r: float = 30.0
    basement_wall_r: float = 15.0
    slab_r: float = 10.0
    window_u_max: float = 0.32
    # Same column, not a second number. IRC Table N1102.1.2 carries ONE fenestration
    # U-factor for climate zone 6 and R202 makes a glazed door fenestration, so a French or
    # sliding leaf is graded on the window limit. The separate "door U-factor" column of the
    # 2009-era table is gone; what remains is R402.3.4's exemption for ONE side-hinged
    # opaque door of 24 sf or less, which is why an opaque exterior leaf that states nothing
    # is not reported as a gap below.
    door_u_max: float = 0.32


MN_ZONE_6 = PrescriptiveEnvelope()


@dataclass(frozen=True)
class PrescriptiveRow:
    """One EN-1 table row: a component checked against its MN zone-6 requirement."""

    component: str  # tag (assembly, window type, or door type)
    role: str  # "roof" | "above-grade wall" | "foundation wall" | "slab" | "window" | "door"
    required: str  # "R-49" | "U-0.32"
    provided: str  # "R-95.2" | "UNKNOWN (missing r_per_inch: ...)"
    verdict: str  # "pass" | "fail" | "unknown" | "n/a"




def _row_for_assembly(plan: PlanModel, tag: str, role: str, required_r: float) -> PrescriptiveRow:
    assembly = plan.library.resolve_assembly(tag)
    if assembly is None:
        return PrescriptiveRow(tag, role, f"R-{required_r:.0f}",
                               f"UNKNOWN (assembly {tag} not found)", "unknown")
    result = assembly_r_value(assembly, plan.library)
    if result.value is None:
        return PrescriptiveRow(tag, role, f"R-{required_r:.0f}", result.fmt(), "unknown")
    r = result.value.r_us
    if r + 1e-6 < required_r and role == "roof":
        # Table R402.1.1's ceiling R is NOMINAL insulation (cavity + continuous, the lining's
        # board included); the parallel-path assembly R under-reads a framed bay against it.
        nominal = _nominal_ceiling_r(assembly, plan)
        if nominal is not None and nominal + 1e-6 >= required_r:
            return PrescriptiveRow(tag, role, f"R-{required_r:.0f}",
                                   f"R-{nominal:.1f} nominal (assembly R-{r:.1f})", "pass")
    verdict = "pass" if r + 1e-6 >= required_r else "fail"
    return PrescriptiveRow(tag, role, f"R-{required_r:.0f}", f"R-{r:.1f}", verdict)


def _nominal_ceiling_r(assembly, plan: PlanModel) -> float | None:
    from typehaus.checks.code.mn_energy_walls import nominal_r
    from typehaus.model.enums import LayerFunction

    core = nominal_r(assembly, plan.library)
    if core is None:
        return None
    lining = 0.0
    for layer in assembly.default_lining:
        if layer.function is LayerFunction.INSULATION:
            material = plan.library.material(layer.material_ref)
            if material is None or material.r_per_inch is None:
                return None
            lining += material.r_per_inch * layer.thickness.inches
    return core[0] + core[1] + lining


def evaluate_envelope(model: ResolvedModel, plan: PlanModel,
                      envelope: PrescriptiveEnvelope = MN_ZONE_6) -> list[PrescriptiveRow]:
    """Classify every roof/wall/slab assembly + window type and check it against the MN
    zone-6 prescriptive table. Pure — no Findings, no CheckContext; the check below and
    the EN-1 sheet both consume this directly."""
    rows: list[PrescriptiveRow] = []

    geometry = envelope_geometry(model)
    for tag in sorted({roof.assembly for roof in model.roofs
                       if geometry.is_envelope_roof(roof)[0]}):
        rows.append(_row_for_assembly(plan, tag, "roof", envelope.ceiling_r))
    # A FollowRoof's flat part (a Cape's attic floor) is a ceiling of its own assembly.
    for tag in _flat_ceiling_assemblies(model, plan, geometry):
        rows.append(_row_for_assembly(plan, tag, "roof", envelope.ceiling_r))
    # A wall with interior on both faces is a partition, whatever its assembly is named.
    for tag in sorted({w.assembly for w in model.walls
                       if not w.is_foundation and geometry.is_envelope_wall(w)}):
        # MN Table R402.1.1 is nominal "R-20 or 13+5", or R402.1.4's U-factor (mn_energy_walls).
        from typehaus.checks.code.mn_energy_walls import REQUIRED, wood_wall_verdict

        rows.append(PrescriptiveRow(tag, "above-grade wall", REQUIRED,
                                    *wood_wall_verdict(plan, tag)))
    for tag in sorted({w.assembly for w in model.walls
                       if w.is_foundation and geometry.is_envelope_wall(w)}):
        rows.append(_row_for_assembly(plan, tag, "foundation wall", envelope.basement_wall_r))
    # A slab earns a row when it is a thermal-boundary floor — derived, not read off a
    # tag prefix. ``is_envelope_slab`` answers "exactly one side conditioned", which drops
    # the interior floors (catlin's 9" main-floor deck, conditioned above and below), the
    # yard pads and the porch decks in one geometric test; the retired
    # ``_FREESTANDING_SLAB_PREFIXES`` was a list of this house's names for them.
    for slab in sorted((s for s in model.solids if is_pour_slab(s.category)
                       and geometry.is_envelope_slab(s)[0]), key=lambda s: s.tag):
        depth_in = _depth_below_grade_in(model, slab)
        if depth_in is not None:
            rows.append(PrescriptiveRow(slab.tag, "slab", f"R-{envelope.slab_r:.0f}",
                                        f"not slab-on-grade: top {depth_in:.0f}\" below "
                                        "the nearest exterior grade (R402.2.9)", "n/a"))
            continue
        if slab.assembly is None:
            rows.append(PrescriptiveRow(slab.tag, "slab", f"R-{envelope.slab_r:.0f}",
                                        "UNKNOWN (no assembly authored)", "unknown"))
            continue
        row = _row_for_assembly(plan, slab.assembly, "slab", envelope.slab_r)
        rows.append(PrescriptiveRow(slab.tag, row.role, row.required, row.provided,
                                    row.verdict))

    # The house's own fenestration: a catalog type nobody placed is not on its envelope.
    placed = {opening.type_ref for opening in model.openings}
    for window_type in plan.library.window_types:
        if window_type.tag not in placed:
            continue
        if window_type.u_factor is None:
            rows.append(PrescriptiveRow(window_type.tag, "window",
                                        f"U-{envelope.window_u_max:.2f}", "UNKNOWN (no U-factor)",
                                        "unknown"))
            continue
        u = window_type.u_factor.u_us
        verdict = "pass" if u <= envelope.window_u_max + 1e-6 else "fail"
        rows.append(PrescriptiveRow(window_type.tag, "window", f"U-{envelope.window_u_max:.2f}",
                                    f"U-{u:.2f}", verdict))

    # Only EXTERIOR doors: the prescriptive table grades the thermal envelope, and an
    # interior leaf is not on it. DT-INT-SWING30-GLAZED is glazed and states no U-factor —
    # a loop over every door type would report that as a gap in the envelope it is not part
    # of. An exterior OPAQUE leaf with nothing stated is left silent for R402.3.4's
    # side-hinged-door exemption; a GLAZED one is fenestration and owes a number.
    for door_type in plan.library.door_types:
        if not door_type.exterior or door_type.tag not in placed:
            continue
        if door_type.u_factor is None:
            if door_type.glazed:
                rows.append(PrescriptiveRow(door_type.tag, "door",
                                            f"U-{envelope.door_u_max:.2f}",
                                            "UNKNOWN (no U-factor)", "unknown"))
            continue
        u = door_type.u_factor.u_us
        verdict = "pass" if u <= envelope.door_u_max + 1e-6 else "fail"
        rows.append(PrescriptiveRow(door_type.tag, "door", f"U-{envelope.door_u_max:.2f}",
                                    f"U-{u:.2f}", verdict))
    return rows


def _flat_ceiling_assemblies(model: ResolvedModel, plan: PlanModel, geometry) -> list[str]:
    from typehaus.model.refs import FollowRoof

    envelope_roofs = {roof.tag for roof in model.roofs if geometry.is_envelope_roof(roof)[0]}
    return sorted({room.ceiling.flat_assembly for room in plan.all_elements()
                   if isinstance(getattr(room, "ceiling", None), FollowRoof)
                   and room.ceiling.flat_assembly
                   and room.ceiling.roof_ref in envelope_roofs})


_PRESCRIPTIVE_REF = "N1102.1.2"
# 2012 IECC R402.2.9: only a slab floor surface less than 12" below grade is insulated.
_SLAB_ON_GRADE_DEPTH_M = 12 * 0.0254


def _depth_below_grade_in(model: ResolvedModel, slab) -> float | None:
    """Inches the slab's highest top sits under its nearest exterior grade, when that is
    12" or more (R402.2.9 then sets no slab requirement); None otherwise."""
    from typehaus.resolve.site_earth import local_grade_elevation_m
    from typehaus.resolve.slab_clip import floor_outline

    outline = floor_outline(model, slab)
    if len(outline) < 3:
        return None
    grade_m, _ = local_grade_elevation_m(model, outline)
    top_m = max(slab.top_at(x, y) for x, y in outline)
    depth_m = grade_m - top_m
    return depth_m / 0.0254 if depth_m >= _SLAB_ON_GRADE_DEPTH_M - 1e-9 else None


def _to_finding(row: PrescriptiveRow) -> Finding:
    message = f"{row.role} {row.component}: {row.provided} vs. {row.required} required"
    if row.verdict == "unknown":
        return Finding(severity=Severity.WARN, check_id="code.energy_prescriptive",
                       message=f"UNKNOWN — {row.role} {row.component} {row.provided}",
                       element_tags=(row.component,), code_ref=_PRESCRIPTIVE_REF,
                       result=Result.UNKNOWN)
    if row.verdict == "n/a":
        return Finding(severity=Severity.WARN, check_id="code.energy_prescriptive",
                       message=f"N/A — {row.role} {row.component}: {row.provided}",
                       element_tags=(row.component,), code_ref="IECC 2012 R402.2.9",
                       result=Result.NOT_APPLICABLE)
    if row.verdict == "pass":
        return Finding(severity=Severity.WARN, check_id="code.energy_prescriptive",
                       message=message, element_tags=(row.component,),
                       code_ref=_PRESCRIPTIVE_REF, result=Result.PASS)
    return Finding(severity=Severity.ERROR, check_id="code.energy_prescriptive", message=message,
                   element_tags=(row.component,), code_ref=_PRESCRIPTIVE_REF,
                   result=Result.FAIL)


@check(Tier.CODE, "code.energy_prescriptive")
def energy_prescriptive(ctx: CheckContext) -> list[Finding]:
    """Check the envelope against *this jurisdiction's* prescriptive table.

    The table is read off the profile rather than assumed: a profile that states no climate
    zone gets an honest UNKNOWN, not Minnesota's numbers applied to someone else's house.
    """
    envelope = ctx.profile.climate
    if envelope is None:
        return [Finding(
            severity=Severity.WARN, check_id="code.energy_prescriptive",
            message=(f"UNKNOWN — profile {ctx.profile.name} states no prescriptive envelope "
                     "table, so no component requirement can be evaluated"),
            code_ref=_PRESCRIPTIVE_REF, result=Result.UNKNOWN,
        )]
    return [_to_finding(row) for row in evaluate_envelope(ctx.model, ctx.plan, envelope)]


# N1102.4.1.2 (MN Rules 1322): the blower-door result must not exceed 3.0 air changes per
# hour at 50 Pa. Minnesota amends the IRC's climate-zone table to a flat 3.0 statewide.
_MAX_ACH50 = 3.0
_AIR_LEAKAGE_REF = "N1102.4.1.2"


@dataclass(frozen=True)
class AirLeakageSummary:
    """The blower-door line, as both the check and G-004/G-005 need it.

    One function, two consumers — the same shape as ``evaluate_envelope``. ``result`` is a
    ``Result`` so the sheet can colour the row exactly as the check graded it, and
    ``message`` is the one sentence both print; nothing downstream re-derives a verdict from
    the numbers and risks disagreeing with the finding beside it.
    """

    max_ach50: float
    ach50: float | None
    cfm50: float | None
    result: Result
    message: str
    fix_hint: str | None = None


def air_leakage_summary(prefs: Preferences) -> AirLeakageSummary:
    """Grade the authored blower-door result against N1102.4.1.2's flat 3.0 ACH50.

    ``cfm50`` without ``ach50`` is UNKNOWN, not a conversion: dividing CFM50 by a volume
    this engine does not resolve as a single figure would turn a *measurement* into an
    estimate, which is the one thing a blower-door number must never become.
    """
    def summary(result: Result, message: str, fix_hint: str | None = None
                ) -> AirLeakageSummary:
        return AirLeakageSummary(max_ach50=_MAX_ACH50, ach50=prefs.ach50, cfm50=prefs.cfm50,
                                 result=result, message=message, fix_hint=fix_hint)

    if prefs.cfm50 is not None and prefs.ach50 is None:
        return summary(Result.UNKNOWN,
                       f"UNKNOWN — the house states cfm50 = {prefs.cfm50:g} but no ach50, "
                       "and converting between them needs a conditioned volume this engine "
                       "does not resolve")
    if prefs.ach50 is None:
        return summary(Result.UNKNOWN,
                       "UNKNOWN — no blower-door result authored ([envelope].ach50 in "
                       f"preferences.toml); N1102.4.1.2 requires {_MAX_ACH50:g} ACH50 or "
                       "less")
    if prefs.ach50 > _MAX_ACH50 + 1e-9:
        return summary(Result.FAIL,
                       f"envelope leaks {prefs.ach50:g} ACH50; N1102.4.1.2 allows at most "
                       f"{_MAX_ACH50:g}",
                       "tighten the air barrier, or correct [envelope].ach50 to the tested "
                       "value")
    return summary(Result.PASS,
                   f"envelope tests at {prefs.ach50:g} ACH50 (<= {_MAX_ACH50:g})")


@check(Tier.CODE, "code.N1102_4_air_leakage")
def air_leakage(ctx: CheckContext) -> list[Finding]:
    """N1102.4.1.2 — envelope air leakage at or under 3.0 ACH50.

    This is the one energy requirement with a *test* behind it rather than a table lookup,
    and the number is already authored: ``preferences.ach50`` (or ``cfm50``, which wins
    when both are present because a test report states CFM50 and the ACH50 is derived from
    it — see the Preferences docstring). All of the grading lives in
    ``air_leakage_summary`` so the energy sheet prints the finding rather than its own
    second opinion.
    """
    summary = air_leakage_summary(ctx.preferences)
    severity = Severity.ERROR if summary.result is Result.FAIL else Severity.WARN
    return [Finding(
        severity=severity, check_id="code.N1102_4_air_leakage", code_ref=_AIR_LEAKAGE_REF,
        message=summary.message, fix_hint=summary.fix_hint, result=summary.result)]
