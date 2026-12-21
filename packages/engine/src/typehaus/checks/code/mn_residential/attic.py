"""R807.1 attic access.

The rule only bites where there is an attic to get into: R807.1 exempts a space with less
than 30 sf at 30" of vertical height, which is most cathedral and low-slope roofs. That
applicability test is the whole difficulty, and it is answerable from the resolved roof.
"""

from __future__ import annotations

from typehaus.checks.code.mn_residential._common import (
    SF_PER_M2,
    _fail,
    _na,
    _pass,
    _unknown,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.quantities import inch
from typehaus.resolve.roof_geometry import (
    roof_headroom_areas,
    roof_is_trussed,
    roof_underside_depth_m,
)

_MIN_ATTIC_AREA_SF = 30.0  # R807.1 applicability
_MIN_ATTIC_HEIGHT = inch(30)  # R807.1 applicability, and the headroom above the opening
_MIN_HATCH_LONG = inch(30)  # R807.1: rough opening 22" x 30"
_MIN_HATCH_SHORT = inch(22)
_SF_PER_M2 = SF_PER_M2


@check(Tier.CODE, "code.R807_1_attic_access")
def attic_access(ctx: CheckContext) -> list[Finding]:
    """R807.1 — an attic over 30 sf with 30" of headroom needs a 22" x 30" access.

    A stair into the attic satisfies it outright and is the ordinary way a habitable attic
    complies — this house's does — so a stairway serving the attic storey is a PASS naming
    the stair rather than a demand for a scuttle nobody would build.
    """
    cid, code = "code.R807_1_attic_access", "R807.1"
    if not ctx.plan.storeys:
        return [_unknown(cid, "the plan states no storeys", (), code)]
    top = max(ctx.plan.storeys, key=lambda s: s.elevation.meters)
    roofs = [roof for roof in ctx.model.roofs if roof.footprint]
    if not roofs:
        return [_unknown(cid, f"no roof resolves above storey {top.tag}, so there is no "
                         "attic volume to measure", (top.tag,), code)]

    # A truss roof hangs its storey's ceiling, on any storey: the attic is above it (#173).
    from typehaus.checks.code.mn_residential.attic_trussed import trussed_attic_access
    from typehaus.resolve.attic_regions import trussed_roofs

    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        trussed = trussed_roofs(ctx.model, storey.tag)
        if trussed:
            out += trussed_attic_access(ctx.model, storey.tag, trussed)
    if trussed_roofs(ctx.model, top.tag):
        return out
    rafters = [r for r in roofs if not roof_is_trussed(ctx.model, r)]
    return out + _rafter_attic(ctx, top, rafters)


def _rafter_attic(ctx: CheckContext, top, roofs) -> list[Finding]:
    """The top storey under rafters: a stair or a hatch in its own deck reaches the attic."""
    cid, code = "code.R807_1_attic_access", "R807.1"
    from typehaus.model.floors import FloorOpening, FloorOpeningPurpose, FloorSystem

    area_sf = 0.0
    for roof in roofs:
        depth = roof_underside_depth_m(ctx.model, roof)
        if depth is None:
            return [_unknown(cid, f"{roof.tag} has no framed structure to measure attic "
                             "headroom under", (roof.tag,), code)]
        total, at_height = roof_headroom_areas(
            roof.footprint, roof, top.elevation.meters, _MIN_ATTIC_HEIGHT.meters + depth)
        if total > 1e-9:
            area_sf += at_height * _SF_PER_M2
    if area_sf < _MIN_ATTIC_AREA_SF:
        return [_pass(cid, f"attic has {area_sf:.0f} sf at 30\" of height — under the 30 sf "
                      "R807.1 threshold, so no access is required", code)]

    stair = next((s for s in ctx.model.stairs if s.to_storey == top.tag), None)
    if stair is not None:
        return [_pass(cid, f"attic ({area_sf:.0f} sf at 30\") is reached by stair "
                      f"{stair.tag}", code)]

    # Only a hatch in the top storey's own deck reaches the attic (a porch floor door does not).
    top_floors = {f.tag for f in ctx.model.floors if f.storey == top.tag}
    attic_openings = {tag for e in ctx.plan.all_elements()
                      if isinstance(e, FloorSystem) and e.tag in top_floors for tag in e.openings}
    hatches = [e for e in ctx.plan.all_elements()
               if isinstance(e, FloorOpening) and e.purpose is FloorOpeningPurpose.HATCH
               and e.tag in attic_openings]
    if not hatches:
        return [_fail(cid, f"attic has {area_sf:.0f} sf at 30\" of height with no stair and "
                      "no hatch; R807.1 requires a 22\" x 30\" access", (top.tag,), code)]
    out: list[Finding] = []
    for hatch in hatches:
        verts = [p.xy_m for p in hatch.outline]
        if len(verts) < 3:
            out.append(_unknown(cid, f"{hatch.tag} has no usable outline to measure",
                                (hatch.tag,), code))
            continue
        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        short, long = sorted((max(xs) - min(xs), max(ys) - min(ys)))
        if (short + 1e-9 < _MIN_HATCH_SHORT.meters
                or long + 1e-9 < _MIN_HATCH_LONG.meters):
            out.append(_fail(cid, f"{hatch.tag} is {short / .0254:.0f}\" x "
                             f"{long / .0254:.0f}\"; R807.1 requires 22\" x 30\"",
                             (hatch.tag,), code))
        else:
            out.append(_pass(cid, f"{hatch.tag} is {short / .0254:.0f}\" x "
                             f"{long / .0254:.0f}\" (>= 22\" x 30\")", code))
    return out


@check(Tier.CODE, "code.R402_2_4_attic_access")
def attic_access_insulation(ctx: CheckContext) -> list[Finding]:
    """IECC R402.2.4: a hatch from conditioned space into the attic is weatherstripped,
    insulated to the ceiling's level, and dammed against loose fill."""
    cid, code = "code.R402_2_4_attic_access", "IECC R402.2.4"
    from typehaus.resolve.attic_regions import truss_fills
    from typehaus.resolve.envelope_geometry import envelope_geometry

    lib = ctx.plan.library
    out: list[Finding] = []
    for record in ctx.model.attic_accesses:
        tags = (record.tag,)
        hatch = ctx.plan.by_tag(record.tag)
        if record.ceiling_z_m is None or record.chord_bottom_z_m is None:
            out.append(_unknown(cid, f"{record.tag} is not in a flat ceiling under a truss "
                                "roof, so the spaces either side are unread", tags, code))
            continue
        envelope = envelope_geometry(ctx.model)
        below = envelope.space_at(list(record.ring), record.ceiling_z_m, -1)
        above = envelope.space_at(list(record.ring), record.chord_bottom_z_m, +1)
        if below[0] != "conditioned" or above[0] == "conditioned":
            out.append(_na(cid, f"{record.tag} opens from {below[1] or record.room_ref} "
                           f"({below[0]}) into {above[0]} space: it is not in the thermal "
                           "envelope's ceiling", tags, code))
            continue
        climate = ctx.profile.climate
        if climate is None:
            out.append(_unknown(cid, f"{record.tag}: the code profile states no prescriptive "
                                "ceiling R-value to hold the lid to", tags, code))
            continue
        table = climate.ceiling_r
        roof = next((r for r in ctx.model.roofs if r.tag == record.roof_ref), None)
        fills = truss_fills(ctx.model, roof) if roof is not None else []
        fill = sum(t for _f, t in fills)
        field_r = sum(t / .0254 * (getattr(lib.material(f.material_ref), "r_per_inch", None)
                                   or 0.0) for f, t in fills)
        # "Equivalent to the insulation on the surrounding surfaces", never under the table.
        required = max(table, field_r)
        if hatch.r_value is None or hatch.weatherstripped is None:
            out.append(_unknown(cid, f"{record.tag} states no lid R-value or weatherstrip",
                                tags, code))
            continue
        # Table floor strict; 0.5 slack only for the fill's computed R (a rated R-49 lid
        # over 49.3 of fill).
        if (hatch.r_value < table or hatch.r_value + 0.5 < field_r
                or not hatch.weatherstripped):
            out.append(_fail(cid, f"{record.tag}: lid R-{hatch.r_value:g}, "
                             f"{'' if hatch.weatherstripped else 'not '}weatherstripped; "
                             f"R402.2.4 asks weatherstripped and R-{required:.0f} "
                             "(the surrounding ceiling's, at least the climate table's)",
                             tags, code))
            continue
        dam = ""
        if fill > 1e-9:
            if hatch.dam_height is None:
                out.append(_unknown(cid, f"{record.tag}: {fill / .0254:.1f}\" of loose fill "
                                    "around it and no dam height stated", tags, code))
                continue
            if hatch.dam_height.meters + 1e-9 < fill:
                out.append(_fail(cid, f"{record.tag}: {hatch.dam_height.inches:g}\" dam under "
                                 f"{fill / .0254:.1f}\" of loose fill; R402.2.4 asks a "
                                 "retainer that holds it back", tags, code))
                continue
            dam = (f", {hatch.dam_height.inches:g}\" dam over {fill / .0254:.1f}\" of "
                   "fill")
        out.append(_pass(cid, f"{record.tag}: lid R-{hatch.r_value:g} (>= R-{required:.0f}, "
                         f"the surrounding ceiling), weatherstripped{dam}", code))
    return out
