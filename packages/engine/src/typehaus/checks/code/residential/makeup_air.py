"""``code.MN_1346_0501_makeup_air``: MN 1346.0501 Table 501.4.1, computed from the model.

Decision #166. In Minnesota the IRC mechanical chapters are deleted (1309.0010 subp. 3 C) and
IMC 505.2 as adopted sends a ducted domestic hood here. The table (summary in
``docs/code-notes/mn-energy-mech-cape-paraphrase.md``):

1. the column by the combustion appliances: A (power/direct vent, or none) 0.15 cfm/sf,
   B (fan-assisted with PV/DV) 0.09, C (one atmospheric or solid-fuel) 0.06, D (several) 0.03;
2. infiltration = factor x conditioned floor area "(including unfinished basements)": the
   CFA plus every unconditioned room on a below-grade storey;
3. exhaust = the dryer's fixed 135 cfm + 80% of the largest exhaust (+ 80% of the next in
   B-D);
4. makeup = exhaust - infiltration; none where negative. Table 501.4.2 sizes a positive one:
   passive to 8", a motorized damper to 11", powered past it.

An exhaust is a ducted appliance (``ApplianceType.exhaust_cfm``, needs ``EXHAUST_AIR``) or a
fan register (its type needs ``EXHAUST_AIR``) at its ``design_cfm``. A hood with no exhaust
service is recirculating, which the table drops. The model carries no makeup-air opening, so
a positive result FAILs with the size it needs. With no ducted exhaust, a plan with no kitchen is
N/A (not a dwelling's kitchen to vent), and a kitchen modelling no appliance is a gap (UNKNOWN);
a kitchen with its appliances modelled computes on the table's fixed dryer line.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import SF_PER_M2
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, failed, not_applicable, passed, unknown
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.model.enums import Service

CID, CODE = "code.MN_1346_0501_makeup_air", "Minn. R. 1346.0501 Table 501.4.1"
#: Every table value below read 2026-12-19 at https://www.revisor.mn.gov/rules/1346.0501/
COMBUSTION = frozenset({"natural_gas", "propane", "oil", "wood"})
_FACTOR = {"A": 0.15, "B": 0.09, "C": 0.06, "D": 0.03}
_DRYER_CFM = 135.0
_LARGEST = 0.80
#: Table 501.4.2, column A only (the others need an atmospheric appliance this check would
#: otherwise have to size against too): (upper cfm, passive diameter in.).
_PASSIVE_A = ((36, 3), (66, 4), (109, 5), (163, 6), (232, 7), (317, 8))
_DAMPER_A = ((419, 9), (539, 10), (679, 11))


def _column(burners) -> str | None:
    """Table 501.4.1's column, or None where a burner's venting is unstated."""
    ventings = [getattr(t, "venting", None) if t.fuel != "wood" else "natural_draft"
                for t in burners]
    if any(v is None for v in ventings):
        return None
    atmospheric = sum(v == "natural_draft" for v in ventings)
    if atmospheric > 1:
        return "D"
    if atmospheric == 1:
        return "C"
    return "B" if "fan_assisted" in ventings else "A"


def _exhausts(plan) -> tuple[list[tuple[str, float]], list[str]]:
    appliance_types = {t.tag: t for t in plan.library.appliance_types}
    register_types = {t.tag: t for t in plan.library.register_types}
    rated: list[tuple[str, float]] = []
    unrated: list[str] = []
    for el in plan.all_elements():
        if el.element_kind == "Appliance":
            kind = appliance_types.get(el.type_ref)
            if kind is None or Service.EXHAUST_AIR not in kind.needs:
                continue
            cfm = kind.exhaust_cfm
        elif el.element_kind == "Register":
            kind = register_types.get(el.type_ref)
            if kind is None or Service.EXHAUST_AIR not in kind.needs:
                continue
            cfm = el.design_cfm
        else:
            continue
        (unrated.append(el.tag) if cfm is None else rated.append((el.tag, float(cfm))))
    return sorted(rated, key=lambda row: -row[1]), sorted(unrated)


def _provision(makeup: float) -> str:
    for upper, dia in _PASSIVE_A:
        if makeup <= upper:
            return f'a {dia}" passive opening'
    for upper, dia in _DAMPER_A:
        if makeup <= upper:
            return f'a {dia}" opening with a motorized damper interlocked with the largest exhaust'
    return "powered makeup air, interlocked and matched"


def _unfinished_basement_sf(ctx: CheckContext) -> tuple[float, list[str]]:
    """Unconditioned rooms on below-grade storeys (finish-face area), and undecidable storeys."""
    from typehaus.checks.code.residential._common import _storey_is_below_grade

    area, unsure = 0.0, []
    for storey in ctx.plan.storeys:
        rooms = [r for r in ctx.model.rooms if r.storey == storey.tag and not r.conditioned
                 and str(getattr(r.occupancy, "value", r.occupancy)) != "garage"]
        if not rooms:
            continue
        below = _storey_is_below_grade(ctx, storey)
        if below is None:
            unsure.append(storey.tag)
        elif below:
            area += sum(r.area_m2 for r in rooms) * SF_PER_M2
    return area, unsure


def _no_exhaust_scope(ctx: CheckContext) -> Finding | None:
    """N/A or UNKNOWN for a plan with no ducted exhaust; None where the table still runs."""
    kitchens = [r for r in ctx.model.rooms
                if str(getattr(r.occupancy, "value", r.occupancy)) == "kitchen"]
    appliances = [el for el in ctx.plan.all_elements() if el.element_kind == "Appliance"]
    if not kitchens:
        # An open-plan kitchen sits in a living room: its appliances are the evidence.
        return None if appliances else not_applicable(
            CID, "no kitchen and no appliance: nothing exhausts", code=CODE)
    tags = {r.tag for r in kitchens}
    if not any(getattr(el, "room", None) in tags for el in appliances):
        return unknown(CID, f"{', '.join(sorted(tags))} model no appliance, so whether a "
                            "ducted hood exhausts is unknown", tuple(sorted(tags)), code=CODE)
    return None


@check(Tier.CODE, CID, requires=MINNESOTA)
def makeup_air(ctx: CheckContext) -> list[Finding]:
    """Table 501.4.1's makeup-air demand from the hood, the dryer and the floor area."""
    from typehaus.resolve.conditioned_area import conditioned_floor_area

    plan = ctx.plan
    exhausts, unrated = _exhausts(plan)
    if not exhausts and not unrated:
        scope = _no_exhaust_scope(ctx)
        if scope is not None:
            return [scope]
    types = {t.tag: t for t in plan.library.equipment_types}
    burners = [types[e.type_ref] for e in plan.all_elements()
               if e.element_kind == "Equipment" and e.type_ref in types
               and types[e.type_ref].fuel in COMBUSTION]
    column = _column(burners)
    if column is None:
        return [unknown(CID, "a fuel-burning appliance's type states no venting category, so "
                             "Table 501.4.1's column cannot be chosen", (), code=CODE)]
    cfa = conditioned_floor_area(ctx.model).area_m2 * SF_PER_M2
    if cfa <= 1e-6:
        return [unknown(CID, "no conditioned floor area resolves", (), code=CODE)]
    basement_sf, unsure = _unfinished_basement_sf(ctx)
    if unsure:
        return [unknown(CID, f"storey {', '.join(unsure)} holds unconditioned rooms but the "
                             "site states no grade datum, so whether they are an unfinished "
                             "basement (counted by Table 501.4.1) is unknown", tuple(unsure),
                        code=CODE)]
    cfa += basement_sf
    if unrated:
        return [unknown(CID, f"{', '.join(unrated)} exhaust(s) state no rated or design cfm",
                        tuple(unrated), code=CODE)]
    counted = exhausts[:1] if column == "A" else exhausts[:2]
    exhaust = _DRYER_CFM + sum(_LARGEST * cfm for _tag, cfm in counted)
    infiltration = _FACTOR[column] * cfa
    makeup = exhaust - infiltration
    terms = " + ".join(f"0.8 x {cfm:.0f} ({tag})" for tag, cfm in counted)
    detail = (f"column {column}: exhaust 135 (dryer){' + ' + terms if terms else ''} = "
              f"{exhaust:.0f} cfm, infiltration {_FACTOR[column]:.2f} x {cfa:,.0f} sf"
              f"{' (unfinished basement in)' if basement_sf else ''} = "
              f"{infiltration:.0f} cfm, makeup {makeup:+.0f} cfm")
    tags = tuple(tag for tag, _cfm in counted)
    if makeup <= 0:
        return [passed(CID, f"{detail}: none required", tags, code=CODE)]
    need = _provision(makeup) if column == "A" else "an opening sized by Table 501.4.2"
    return [failed(CID, f"{detail}: {need} is required and no makeup-air opening is modeled",
                   tags, code=CODE,
                   fix="pick a hood of fewer cfm or a recirculating one; the plan has no "
                       "element that can state a makeup-air opening yet")]
