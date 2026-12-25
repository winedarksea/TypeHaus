"""``code.MN_1346_0501_makeup_air``: MN 1346.0501 Table 501.4.1, computed from the model.

Decision #166. In Minnesota the IRC mechanical chapters are deleted (1309.0010 subp. 3 C) and
IMC 505.2 as adopted sends a ducted domestic hood here. The table (summary in
``docs/code-notes/mn-energy-mech-cape-paraphrase.md``):

1. the column by the combustion appliances: A (power/direct vent, or none) 0.15 cfm/sf,
   B (fan-assisted with PV/DV) 0.09, C (one atmospheric or solid-fuel) 0.06, D (several) 0.03;
2. infiltration = factor x conditioned floor area "(including unfinished basements)": the
   CFA plus every unconditioned room on a below-grade storey;
3. exhaust = the dryer's fixed 135 cfm + 80% of the largest exhaust (+ 80% of the next in
   B-D). A powered opening interlocked with an exhaust and matched to its airflow drops
   that exhaust's line;
4. makeup = exhaust - infiltration; none where negative. Table 501.4.2 sizes a positive one:
   passive to 8", a motorized damper to 11", powered past it.

What is drawn (``checks/mep/makeup_openings.py``) is graded against that size, against the
table's duct length (footnote E) and, from 175 cfm, against the room it opens into (501.4.2.3).

An exhaust is a ducted appliance (``ApplianceType.exhaust_cfm``, needs ``EXHAUST_AIR``) or a
fan register (its type needs ``EXHAUST_AIR``) at its ``design_cfm``. A hood with no exhaust
service is recirculating, which the table drops. With no ducted exhaust, a plan with no kitchen is
N/A (not a dwelling's kitchen to vent), and a kitchen modelling no appliance is a gap (UNKNOWN);
a kitchen with its appliances modelled computes on the table's fixed dryer line.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import SF_PER_M2
from typehaus.checks.mep.makeup_openings import MakeupOpening, makeup_openings
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, failed, not_applicable, passed, unknown
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.model.enums import Service
from typehaus.quantities import M_PER_FT, M_PER_IN

CID, CODE = "code.MN_1346_0501_makeup_air", "Minn. R. 1346.0501 Table 501.4.1"
#: Every table value below read at https://www.revisor.mn.gov/rules/1346.0501/ (Table 501.4.2
#: whole, against its rows, 2026-12-25).
COMBUSTION = frozenset({"natural_gas", "propane", "oil", "wood"})
_FACTOR = {"A": 0.15, "B": 0.09, "C": 0.06, "D": 0.03}
_DRYER_CFM = 135.0
_LARGEST = 0.80
#: Table 501.4.2: (diameter in., the most cfm it serves by column).
_OPENING = ((3, {"A": 36, "B": 22, "C": 15, "D": 9}), (4, {"A": 66, "B": 41, "C": 28, "D": 17}),
            (5, {"A": 109, "B": 66, "C": 46, "D": 28}), (6, {"A": 163, "B": 100, "C": 69, "D": 42}),
            (7, {"A": 232, "B": 143, "C": 99, "D": 61}),
            (8, {"A": 317, "B": 195, "C": 135, "D": 83}),
            (9, {"A": 419, "B": 258, "C": 179, "D": 110}),
            (10, {"A": 539, "B": 332, "C": 230, "D": 142}),
            (11, {"A": 679, "B": 419, "C": 290, "D": 179}))
_PASSIVE_MAX_IN = 8  # 501.4.2 item 1.3: past it, a damper interlocked with the largest exhaust
#: Footnote E: feet of smooth round duct, less the hood and each 90-degree elbow.
_DUCT_FT, _HOOD_FT, _ELBOW_FT = 100.0, 40.0, 10.0
_SAME_ROOM_CFM = 175.0  # 501.4.2.3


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


def _opening_in(makeup: float, column: str) -> int | None:
    """Table 501.4.2's diameter, or None where only powered makeup air will do."""
    return next((dia for dia, most in _OPENING if makeup <= most[column]), None)


def _provision(dia: int | None) -> str:
    if dia is None:
        return "powered makeup air, interlocked and matched"
    if dia <= _PASSIVE_MAX_IN:
        return f'a {dia}" passive opening'
    return f'a {dia}" opening with a motorized damper interlocked with the largest exhaust'


def _matched(openings: list[MakeupOpening], exhausts) -> set[str]:
    """The exhausts a powered opening is interlocked with and moves the airflow of."""
    rating = dict(exhausts)
    return {o.register.makeup_for for o in openings if o.kind == "powered"
            and (o.register.design_cfm or 0.0) >= rating.get(o.register.makeup_for, float("inf"))}


def _opening_faults(ctx: CheckContext, opening: MakeupOpening, dia: int, makeup: float,
                    largest: str | None, rooms: set[str]) -> tuple[list[str], list[str]]:
    """What is wrong with one passive or dampered opening, and what cannot be told."""
    from typehaus.takeoff.runs import run_schedule

    duct, wrong, unsaid = opening.duct, [], []
    size = duct.diameter_m
    if not size:
        unsaid.append(f"ends {duct.tag}, which is not round, so its size is unstated")
    else:
        need = dia + (1 if duct.material == "flex" else 0)
        have = size / M_PER_IN
        if have < need - 0.05:
            wrong.append(f'is {have:.0f}" and needs {need}"'
                         f"{' in flexible duct' if need > dia else ''}")
        elif have > _PASSIVE_MAX_IN + 0.05 and opening.kind == "passive":
            wrong.append(f'is over {_PASSIVE_MAX_IN}" and has no motorized damper')
        row = next(r for r in run_schedule(ctx.model)
                   if r["kind"] == "duct" and r["tag"] == duct.tag)
        most = _DUCT_FT - _HOOD_FT - _ELBOW_FT * row["elbows"]
        run_ft = duct.length_m / M_PER_FT
        if run_ft > most + 0.05:
            wrong.append(f"runs {run_ft:.0f}' where the table allows {max(most, 0):.0f}' "
                         f"with {row['elbows']} elbow(s)")
    if opening.kind == "damper" and opening.register.makeup_for != largest:
        wrong.append(f"is not interlocked with the largest exhaust, {largest}")
    if makeup >= _SAME_ROOM_CFM and opening.register.room not in rooms:
        unsaid.append(f"opens into {opening.register.room or 'no stated room'}: from "
                      f"{_SAME_ROOM_CFM:.0f} cfm that must be the exhaust's or a vented "
                      "appliance's space, or one the building official accepts")
    return wrong, unsaid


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
    burning = [e for e in plan.all_elements() if e.element_kind == "Equipment"
               and e.type_ref in types and types[e.type_ref].fuel in COMBUSTION]
    column = _column([types[e.type_ref] for e in burning])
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
    drawn = makeup_openings(ctx)
    openings = [o for o in drawn if not o.fault]
    matched = _matched(openings, exhausts)
    exhaust = _DRYER_CFM + sum(_LARGEST * cfm for tag, cfm in counted if tag not in matched)
    infiltration = _FACTOR[column] * cfa
    makeup = exhaust - infiltration
    terms = " + ".join(f"0 ({tag}, matched by powered makeup air)" if tag in matched
                       else f"0.8 x {cfm:.0f} ({tag})" for tag, cfm in counted)
    detail = (f"column {column}: exhaust 135 (dryer){' + ' + terms if terms else ''} = "
              f"{exhaust:.0f} cfm, infiltration {_FACTOR[column]:.2f} x {cfa:,.0f} sf"
              f"{' (unfinished basement in)' if basement_sf else ''} = "
              f"{infiltration:.0f} cfm, makeup {makeup:+.0f} cfm")
    tags = tuple(tag for tag, _cfm in counted)
    if makeup <= 0:
        return [passed(CID, f"{detail}: none required", tags, code=CODE)]
    dia = _opening_in(makeup, column)
    need = _provision(dia)
    if not openings:
        found = "; ".join(f"{o.tag} {o.fault}" for o in drawn) or (
            "no makeup-air opening is modeled")
        return [failed(CID, f"{detail}: {need} is required and {found}",
                       (*(o.tag for o in drawn), *tags), code=CODE,
                       fix="pick a hood of fewer cfm or a recirculating one, or draw the opening: "
                           "a Register whose type states makeup_air, on an outdoor-air DuctRun "
                           "drawn from its hood inward")]
    names = tuple(o.tag for o in openings)
    open_to_air = [o for o in openings if o.kind != "powered"]
    if dia is None or not open_to_air:
        return [failed(CID, f"{detail}: {need} is required, and {', '.join(names)} is not it",
                       (*names, *tags), code=CODE,
                       fix="a powered opening names its exhaust in Register.makeup_for and moves "
                           "at least that exhaust's cfm (Register.design_cfm)")]
    largest = exhausts[0][0] if exhausts else None
    exhaust_tags = {tag for tag, _cfm in exhausts}
    rooms = {e.room for e in plan.all_elements() if e.tag in exhaust_tags and e.room} | {
        e.room for e in burning if e.room}
    graded = [(o, *_opening_faults(ctx, o, dia, makeup, largest, rooms)) for o in open_to_air]
    # One opening that does the job is enough; two smaller ones are not added together.
    opening, wrong, unsaid = min(graded, key=lambda g: (len(g[1]), len(g[2])))
    if wrong:
        return [failed(CID, f"{detail}: {need} is required; {opening.tag} {'; '.join(wrong)}",
                       (opening.tag, *tags), code=CODE)]
    if unsaid:
        return [unknown(CID, f"{detail}: {need} is required; {opening.tag} {'; '.join(unsaid)}",
                        (opening.tag, *tags), code=CODE)]
    return [passed(CID, f"{detail}: {need} is required and {opening.tag} is one",
                   (opening.tag, *tags), code=CODE)]
