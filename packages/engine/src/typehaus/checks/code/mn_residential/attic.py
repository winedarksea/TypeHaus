"""R807.1 attic access.

The rule only bites where there is an attic to get into: R807.1 exempts a space with less
than 30 sf at 30" of vertical height, which is most cathedral and low-slope roofs. That
applicability test is the whole difficulty, and it is answerable from the resolved roof.
"""

from __future__ import annotations

from shapely.geometry import Point, Polygon

from typehaus.checks.code.mn_residential._common import (
    SF_PER_M2,
    _fail,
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
    from typehaus.model.floors import FloorOpening, FloorOpeningPurpose, FloorSystem

    if not ctx.plan.storeys:
        return [_unknown(cid, "the plan states no storeys", (), code)]
    top = max(ctx.plan.storeys, key=lambda s: s.elevation.meters)
    roofs = [roof for roof in ctx.model.roofs if roof.footprint]
    if not roofs:
        return [_unknown(cid, f"no roof resolves above storey {top.tag}, so there is no "
                         "attic volume to measure", (top.tag,), code)]

    # A truss roof over the top storey hangs its ceiling: the attic is above it (decision 169).
    trussed = [r for r in roofs if r.storey == top.tag and roof_is_trussed(ctx.model, r)]
    if trussed:
        from typehaus.checks.code.mn_residential.attic_trussed import trussed_attic_access
        return trussed_attic_access(ctx.model, top.tag, trussed)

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
    """MN 1322 / 2012 IECC R402.2.4: a hatch from conditioned space into the attic is
    weatherstripped, insulated to the ceiling's level, and dammed against loose fill."""
    cid, code = "code.R402_2_4_attic_access", "IECC 2012 R402.2.4"
    from typehaus.checks.code.mn_energy import MN_ZONE_6
    from typehaus.checks.code.mn_residential.attic_trussed import accesses
    from typehaus.resolve.roof_geometry import roof_structure_framing

    table = MN_ZONE_6.ceiling_r
    lib = ctx.plan.library
    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        trussed = [r for r in ctx.model.roofs if r.storey == storey.tag and r.footprint
                   and roof_is_trussed(ctx.model, r)]
        for hatch in accesses(ctx.model, storey.tag):
            tags = (hatch.tag,)
            # The fill around it: the truss layer's cavity fill over the hatch.
            centre = Point(*[sum(c) / len(hatch.outline)
                             for c in zip(*(p.xy_m for p in hatch.outline), strict=True)])
            roof = next((r for r in trussed if Polygon(r.footprint).contains(centre)), None)
            assembly = lib.resolve_assembly(roof.assembly) if roof else None
            spec = roof_structure_framing(ctx.model, roof) if roof else None
            layer = next((ly for ly in (assembly.layers if assembly else ())
                          if ly.framing is spec and spec is not None), None)
            fills = [(f, (f.thickness or layer.thickness).meters)
                     for f in (layer.cavity_fills if layer is not None else ())]
            fill = sum(t for _f, t in fills)
            field_r = sum(t / .0254 * (getattr(lib.material(f.material_ref), "r_per_inch", None)
                                       or 0.0) for f, t in fills)
            # "Equivalent to the insulation on the surrounding surfaces", never under the table.
            required = max(table, field_r)
            if hatch.r_value is None or hatch.weatherstripped is None:
                out.append(_unknown(cid, f"{hatch.tag} states no lid R-value or weatherstrip",
                                    tags, code))
                continue
            # Table floor strict; 0.5 slack only for the fill's computed R (a rated R-49 lid
            # over 49.3 of fill).
            if (hatch.r_value < table or hatch.r_value + 0.5 < field_r
                    or not hatch.weatherstripped):
                out.append(_fail(cid, f"{hatch.tag}: lid R-{hatch.r_value:g}, "
                                 f"{'' if hatch.weatherstripped else 'not '}weatherstripped; "
                                 f"R402.2.4 asks weatherstripped and R-{required:.0f} "
                                 "(the surrounding ceiling's, at least Table R402.1.2's)",
                                 tags, code))
                continue
            dam = ""
            if fill > 1e-9:
                if hatch.dam_height is None:
                    out.append(_unknown(cid, f"{hatch.tag}: {fill / .0254:.1f}\" of loose fill "
                                        "around it and no dam height stated", tags, code))
                    continue
                if hatch.dam_height.meters + 1e-9 < fill:
                    out.append(_fail(cid, f"{hatch.tag}: {hatch.dam_height.inches:g}\" dam under "
                                     f"{fill / .0254:.1f}\" of loose fill; R402.2.4 asks a "
                                     "retainer that holds it back", tags, code))
                    continue
                dam = (f", {hatch.dam_height.inches:g}\" dam over {fill / .0254:.1f}\" of "
                       "fill")
            out.append(_pass(cid, f"{hatch.tag}: lid R-{hatch.r_value:g} (>= R-{required:.0f}, "
                             f"the surrounding ceiling), weatherstripped{dam}", code))
    return out
