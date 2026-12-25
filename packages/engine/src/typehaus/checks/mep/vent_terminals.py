"""``mep.vent_termination_clearance``: where a combustion vent and an ERV intake may end.

Decision #165 (Cape plan #46). A combustion terminal is an ``Equipment(kind=VENT_TERMINAL)``
on the outside of a wall, naming its appliance (``vent_of_ref``) and its pipe (``vent_role``).
Each rule takes the stricter of the code and the maker's ``VentTerminalLimits``:

* every terminal's bottom >= 12" over grade (IFGC 503.8 items 2-3; makers alike);
* a direct-vent exhaust clears any air opening by IFGC Table 503.8 (9" to 50 kBtu/h, 12" to
  150 kBtu/h);
* a mechanical-draft (power-vent) exhaust is >= 4 ft below or beside, or >= 1 ft above, any
  door, operable window or gravity inlet (503.8 item 2); another appliance's combustion
  intake counts as an opening (Rheem AP23057 "J");
* any mechanical-draft exhaust stands >= 3 ft above a forced-air inlet within 10 ft (item 1);
  the appliance's own intake is exempt.

* a direct-vent pair keeps the maker's spacing, height difference and projection
  (``appliance_vent_pairs.py``, decision #179).

The ERV intake's own height is ``mep.erv_outdoor_terminals``'s. ``MepPreferences.
vent_terminal_above_grade_in`` is a house snow line: below it is an advisory, never a FAIL.
A terminal whose maker table is unread, or that cannot be measured, is UNKNOWN, never PASS.
Not graded: corners, regulators, walkways (the model carries none of them).
"""

from __future__ import annotations

from typehaus.checks._authoring import defect, failed, not_applicable, passed, unknown
from typehaus.checks.mep.appliance_vent_pairs import pair_findings
from typehaus.checks.mep.erv_exhaust_openings import box_gap_m, operable_openings
from typehaus.checks.mep.makeup_openings import makeup_ducts
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.jurisdictions.books import IMC
from typehaus.model.enums import DuctSystem, EquipmentKind
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN as _IN

CID = "mep.vent_termination_clearance"
_COMBUSTION = frozenset({"natural_gas", "propane", "oil"})
_TERMINAL_ABOVE_GRADE_IN = 12.0  # IFGC 503.8 items 2-3; IMC 401.4 / R403.5.11 for intakes
_POWER_BESIDE_FT, _POWER_ABOVE_FT = 4.0, 1.0  # IFGC 503.8 item 2
_FORCED_ABOVE_FT, _FORCED_WITHIN_FT = 3.0, 10.0  # IFGC 503.8 item 1


def _table_503_8_in(input_btuh: float) -> float | None:
    """IFGC Table 503.8: a through-the-wall direct-vent terminal to any air opening."""
    if input_btuh < 10000:
        return 6.0
    if input_btuh <= 50000:
        return 9.0
    if input_btuh <= 150000:
        return 12.0
    return None


def _len_in(value, fallback: float) -> float:
    return fallback if value is None else max(fallback, value.meters / _IN)


def _placed(ctx: CheckContext) -> dict[str, tuple[float, float, float, float]]:
    """uid -> (x, y, body bottom, body centre z) for every placed object."""
    out = {}
    for obj in ctx.model.canvas_objects:
        z0 = obj.body_z0_m if obj.body_z0_m is not None else obj.z_m
        z1 = obj.body_z1_m if obj.body_z1_m is not None else z0
        out[obj.uid] = (obj.position[0], obj.position[1], z0, (z0 + z1) / 2.0)
    return out


def _intakes(ctx: CheckContext, forced: bool
             ) -> list[tuple[str, tuple[float, float, float] | None]]:
    """The fan-driven, or the gravity (unpowered makeup air), outdoor-air ducts' intake points;
    None where a duct's elevations are unresolved."""
    makeup = makeup_ducts(ctx)
    out = []
    for duct in ctx.model.ducts:
        if duct.system != DuctSystem.OUTDOOR_AIR.value or not duct.path:
            continue
        if (makeup.get(duct.tag, "powered") == "powered") is not forced:
            continue
        ok = duct.z_m and len(duct.z_m) == len(duct.path)
        out.append((duct.tag, (duct.path[0][0], duct.path[0][1], duct.z_m[0]) if ok else None))
    return out


def _above_grade(tag: str, bottom: float, grade: float, need_in: float, house_in, code: str):
    above = (bottom - grade) / _IN
    if above < need_in - 1e-6:
        return failed(CID, f"{tag} sits {above:.0f}\" over grade; {code} wants {need_in:.0f}\"",
                      (tag,), code=code, fix="raise the terminal")
    if house_in is not None and above < house_in - 1e-6:
        return defect(CID, f"{tag} sits {above:.0f}\" over grade, under the house's "
                           f"{house_in:.0f}\" snow line (not code)", (tag,),
                      code=code)
    return passed(CID, f"{tag} sits {above:.0f}\" over grade (>= {need_in:.0f}\")", (tag,),
                  code=code)


def _openings(ctx, appliance_tag, terminals, placed):
    """Operable openings, plus other appliances' intake terminals and the gravity inlets as
    point boxes."""
    from shapely.geometry import Point

    found, skipped = operable_openings(ctx)
    for other in terminals:
        if other.vent_of_ref == appliance_tag or other.vent_role == "exhaust":
            continue
        at = placed.get(other.uid)
        if at is not None:
            found.append((other.tag, Point(at[:2]), at[3], at[3]))
    for tag, inlet in _intakes(ctx, forced=False):
        if inlet is None:
            skipped = [*skipped, tag]
        else:
            found.append((tag, Point(inlet[:2]), inlet[2], inlet[2]))
    return found, skipped


def _grade_exhaust(ctx, term, at, appliance, kind, limits, terminals, placed) -> list[Finding]:
    from shapely.geometry import Point

    out: list[Finding] = []
    point = (at[0], at[1], at[3])
    openings, skipped = _openings(ctx, appliance.tag, terminals, placed)
    if skipped:
        out.append(unknown(CID, f"{term.tag} cannot be measured to {', '.join(sorted(skipped))} "
                                "(type or wall unresolved)", (term.tag, *skipped),
                           code="IFGC 503.8"))
    if kind.venting == "direct_vent":
        table = _table_503_8_in(kind.input_btuh) if kind.input_btuh is not None else None
        if table is None:
            out.append(unknown(CID, f"{appliance.tag}'s input is unstated or past 150 kBtu/h, "
                                    "so IFGC Table 503.8 gives no clearance", (term.tag,),
                               code="IFGC Table 503.8"))
        else:
            need = max(table, *(v.meters / _IN for v in (limits.opening_beside,
                       limits.opening_above) if limits is not None and v is not None))
            for tag, box, z0, z1 in openings:
                gap = box_gap_m(point, box, z0, z1) / _IN
                if gap < need - 1e-6:
                    out.append(failed(CID, f"{term.tag} (direct vent) stands {gap:.0f}\" from "
                                           f"{tag}; IFGC Table 503.8 and the maker want "
                                           f"{need:.0f}\"", (term.tag, tag),
                                      code="IFGC Table 503.8"))
    elif kind.venting in ("power_vent", "fan_assisted"):
        beside = _len_in(limits and limits.opening_beside, _POWER_BESIDE_FT * 12) * _IN
        above = _len_in(limits and limits.opening_above, _POWER_ABOVE_FT * 12) * _IN
        for tag, box, z0, z1 in openings:
            ok = (point[2] >= z1 + above - 1e-6 or point[2] <= z0 - beside + 1e-6
                  or Point(point[:2]).distance(box) >= beside - 1e-6)
            if not ok:
                out.append(failed(CID, f"{term.tag} (mechanical draft) is within "
                                       f"{beside / _FT:.0f}' beside or below, and under "
                                       f"{above / _FT:.0f}' above, {tag} (IFGC 503.8 item "
                                       "2 and the maker)", (term.tag, tag),
                                  code="IFGC 503.8 item 2",
                                  fix="move the terminal 4' clear beside or 1' above it"))
    else:
        return [unknown(CID, f"{appliance.tag}'s type states no sidewall venting category "
                             "(direct or power vent), so its terminal is not graded",
                        (term.tag,), code="IFGC 503.8")]
    within = _len_in(limits and limits.forced_inlet_within, _FORCED_WITHIN_FT * 12) * _IN
    rise = _len_in(limits and limits.forced_inlet_above, _FORCED_ABOVE_FT * 12) * _IN
    for tag, inlet in _intakes(ctx, forced=True):
        if inlet is None:
            out.append(unknown(CID, f"{term.tag} cannot be measured to forced-air inlet {tag} "
                                    "(its elevations are unresolved)", (term.tag, tag),
                               code="IFGC 503.8 item 1"))
            continue
        if Point(point[:2]).distance(Point(inlet[:2])) < within \
                and point[2] - inlet[2] < rise - 1e-6:
            out.append(failed(CID, f"{term.tag} is within {within / _FT:.0f}' of forced-air "
                                   f"inlet {tag} and not {rise / _FT:.0f}' above it (IFGC "
                                   "503.8 item 1)",
                              (term.tag, tag), code="IFGC 503.8 item 1"))
    if not any(f.result in (Result.FAIL, Result.UNKNOWN) for f in out):
        out.append(passed(CID, f"{term.tag} clears every opening and forced-air inlet",
                          (term.tag,), code="IFGC 503.8"))
    return out


@check(Tier.CODE, CID, requires=IMC)
def vent_termination_clearance(ctx: CheckContext) -> list[Finding]:
    """Combustion vent terminals against grade, openings and forced-air inlets."""
    plan = ctx.plan
    equipment = {e.tag: e for e in plan.all_elements() if e.element_kind == "Equipment"}
    types = {t.tag: t for t in plan.library.equipment_types}
    terminals = sorted((e for e in equipment.values() if e.kind is EquipmentKind.VENT_TERMINAL),
                       key=lambda e: e.tag)
    burners = [e for e in equipment.values()
               if getattr(types.get(e.type_ref), "fuel", None) in _COMBUSTION]
    if not terminals and not burners:
        return [not_applicable(CID, "no fuel-burning appliance or vent terminal is modeled",
                               (), code="IFGC 503.8")]
    out: list[Finding] = []
    vented = {t.vent_of_ref for t in terminals}
    for burner in sorted(burners, key=lambda e: e.tag):
        if burner.tag not in vented:
            out.append(unknown(CID, f"{burner.tag} burns fuel but no VENT_TERMINAL names it, "
                                    "so its terminal cannot be located", (burner.tag,),
                               code="IFGC 503.8"))
    grade = plan.project.site.grade
    grade_m = grade.meters if grade is not None else None
    house_in = ctx.preferences.mep.vent_terminal_above_grade_in
    placed = _placed(ctx)
    for term in terminals:
        appliance = equipment.get(term.vent_of_ref or "")
        kind = types.get(appliance.type_ref) if appliance is not None else None
        at = placed.get(term.uid)
        if kind is None or at is None or term.vent_role is None:
            out.append(unknown(CID, f"{term.tag} names no placed appliance with a type, or no "
                                    "vent_role", (term.tag,), code="IFGC 503.8"))
            continue
        limits = kind.vent_terminal_limits
        if limits is None:
            out.append(unknown(CID, f"{term.tag}: {kind.tag}'s installation-manual terminal "
                                    "clearances are not read", (term.tag, appliance.tag),
                               code="IFGC 503.8"))
            continue
        if grade_m is None:
            out.append(unknown(CID, "the site states no grade", (term.tag,), code="IFGC 503.8"))
        else:
            need = _len_in(limits and limits.above_grade, _TERMINAL_ABOVE_GRADE_IN)
            out.append(_above_grade(term.tag, at[2], grade_m, need, house_in, "IFGC 503.8"))
        if term.vent_role in ("exhaust", "concentric"):
            out.extend(_grade_exhaust(ctx, term, at, appliance, kind, limits, terminals,
                                      placed))
    out.extend(pair_findings(ctx, types))
    return out
