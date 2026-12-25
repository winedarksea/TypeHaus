"""R905.2.8.2 valley lining and R903.2.1 wall-roof flashing at a roof's junctions.

Both read ``resolve/roof_flashing.roof_flashings`` against the house ``RoofingStandard``.
A valley exists only where a ``Dormer`` joins two roofs (``envelope.py`` rejects any other
roof meeting), so a plan with no Dormer earns N/A; a Dormer whose junction does not resolve
is UNKNOWN. Wall-roof lines are a dormer's cheeks and front and the lines where a lower roof
dies into a taller wall (``resolve/wall_abutment.py``); a plan with neither earns N/A.
"""

from __future__ import annotations

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.roof_flashing import roof_flashings
from typehaus.resolve.roof_intersection import dormers
from typehaus.resolve.roof_vent_paths import roofing_standard

_VALLEY, _WALL = "code.R905_2_8_2_valley_lining", "code.R903_2_1_wall_roof_flashing"
# IRC 2018 Table R905.2.8.2, minimum thickness in inches where the table gives one.
VALLEY_METAL_MIN_IN = {
    "copper": 0.0216, "lead_coated_copper": 0.0216, "high_yield_copper": 0.0162,
    "lead_coated_high_yield_copper": 0.0162, "aluminum": 0.024, "galvanized_steel": 0.0179,
    "zinc_alloy": 0.027,
}
_MIN_WIDTH_IN = 24.0
_MIN_STEP_LEG_IN = 4.0
_MIN_KICKOUT_IN = 2.5  # Minn. R. 1309.0903, R903.2.1


def _exposure_m(ctx: CheckContext) -> float | None:
    from typehaus.resolve.roof_code_facts import shingle_roofs

    roofs, _unread = shingle_roofs(ctx.model)
    return next((spec.exposure.meters for *_r, spec, _d in roofs if spec.exposure), None)


def _unresolved(ctx: CheckContext) -> list:
    """Dormers whose host carries none of their junction lines."""
    seen = {j.dormer for roof in ctx.model.roofs for j in roof.junctions}
    return [d for d in dormers(ctx.plan) if d.tag not in seen]


@check(Tier.CODE, _VALLEY)
def valley_lining(ctx: CheckContext) -> list[Finding]:
    code, standard = "IRC R905.2.8.2", roofing_standard(ctx.plan)
    valleys = [f for f in roof_flashings(ctx.model, None) if f.kind == "valley"]
    lost = _unresolved(ctx)
    if lost:
        return [unknown(_VALLEY, f"{d.tag}: its junction with {d.host_roof} does not resolve, "
                        "so its valleys are unread", (d.tag,), code=code) for d in lost]
    if not valleys:
        return [not_applicable(_VALLEY, "no Dormer is authored, and only a dormer makes one "
                               "roof meet another", code=code)]
    total = sum(f.length_m for f in valleys) / 0.3048
    tags = tuple(sorted({f.roof for f in valleys}))
    if standard is None or not standard.valley_lining_material:
        return [unknown(_VALLEY, f"{total:.1f} LF of valley and no RoofingStandard names "
                        "its lining", tags, code=code)]
    floor = VALLEY_METAL_MIN_IN.get(standard.valley_lining_metal)
    width = standard.valley_lining_width
    if floor is None or standard.valley_lining_thickness_in is None or width is None:
        return [unknown(_VALLEY, f"{standard.valley_lining_material}: its Table R905.2.8.2 "
                        "row, thickness or width is not stated", tags, code=code)]
    short = []
    if width.meters / _IN + 1e-6 < _MIN_WIDTH_IN:
        short.append(f"{width.meters / _IN:.0f}\" wide, under 24\"")
    if standard.valley_lining_thickness_in + 1e-6 < floor:
        short.append(f"{standard.valley_lining_thickness_in}\" {standard.valley_lining_metal}, "
                     f"under the table's {floor}\"")
    if short:
        return [failed(_VALLEY, f"{standard.valley_lining_material}: " + "; ".join(short),
                       tags, code=code)]
    return [passed(_VALLEY, f"{total:.1f} LF of valley lined in {width.meters / _IN:.0f}\" "
                   f"{standard.valley_lining_material} ({standard.valley_lining_thickness_in}\" "
                   f"{standard.valley_lining_metal}, table minimum {floor}\")", tags, code=code)]


@check(Tier.CODE, _WALL)
def wall_roof_flashing(ctx: CheckContext) -> list[Finding]:
    code, standard = "IRC R903.2.1 / R905.2.8.3-4", roofing_standard(ctx.plan)
    records = [f for f in roof_flashings(ctx.model, _exposure_m(ctx))
               if f.kind in ("step", "apron", "kickout")]
    out: list[Finding] = [unknown(_WALL, f"{d.tag}: its junction with {d.host_roof} does not "
                                  "resolve, so its sidewall and headwall lines are unread",
                                  (d.tag,), code=code) for d in _unresolved(ctx)]
    if not records and not out:
        out = [not_applicable(_WALL, "no dormer is drawn and no roof edge lies on a taller clad "
                              "wall", code=code) if ctx.model.roofs else
               unknown(_WALL, "no roof resolves", code=code)]
    if not records:
        return out
    if standard is None or not standard.flashing_material:
        return out + [unknown(_WALL, "no RoofingStandard names the flashing metal",
                              tuple(sorted({f.wall for f in records if f.wall})), code=code)]
    kicked = {(f.roof, f.wall) for f in records if f.kind == "kickout"}
    for f in records:
        tags = (f.roof, f.wall) if f.wall else (f.roof,)
        if f.kind == "step":
            leg = standard.step_flashing_leg.meters / _IN
            if not f.count:
                out.append(unknown(_WALL, f"{f.wall} on {f.roof}: no shingle exposure, so the "
                                   "step count is unread", tags, code=code))
            elif leg + 1e-6 < _MIN_STEP_LEG_IN:
                out.append(failed(_WALL, f"{f.wall} on {f.roof}: step legs {leg:.1f}\", under "
                                  "4\"", tags, code=code))
            else:
                low = ("" if (f.roof, f.wall) in kicked else "; its low end lands on the "
                       "headwall apron, so no eave meets this wall and R903.2.1 wants no kickout")
                out.append(passed(_WALL, f"{f.wall} on {f.roof}: {f.count} step flashings "
                                  f"({leg:.0f}\" legs) over {f.length_m / _IN:.0f}\" of "
                                  f"sidewall{low}", tags, code=code))
        elif f.kind == "apron":
            if standard.apron_wall_leg is None or standard.apron_roof_leg is None:
                out.append(unknown(_WALL, f"{f.wall} on {f.roof}: the apron's legs follow the "
                                   "shingle maker (R905.2.8.4) and none is stated", tags,
                                   code=code))
            else:
                out.append(passed(_WALL, f"{f.wall} on {f.roof}: apron "
                                  f"{standard.apron_wall_leg.meters / _IN:.0f}\" up the wall, "
                                  f"{standard.apron_roof_leg.meters / _IN:.0f}\" on the roof, "
                                  f"{f.length_m / _IN:.0f}\" long", tags, code=code))
        elif standard.kickout_length is not None:
            size = standard.kickout_length.meters / _IN
            grade = passed if size + 1e-6 >= _MIN_KICKOUT_IN else failed
            out.append(grade(_WALL, f"{f.wall} at {f.roof}'s eave: a {size:g}\" kick-out "
                             "against R903.2.1's 2 1/2\"", tags, code=code))
        else:
            out.append(unknown(_WALL, f"{f.wall} meets {f.roof}'s eave and the roofing "
                               "standard states no kick-out", tags, code=code,
                               fix="state RoofingStandard.kickout_length, 2 1/2\" or more"))
    return out
