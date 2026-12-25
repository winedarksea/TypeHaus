"""R807.1 attic access.

The rule only bites where there is an attic to get into: R807.1 exempts a space with less
than 30 sf at 30" of vertical height, which is most cathedral and low-slope roofs. That
applicability test is the whole difficulty, and it is answerable from the resolved roof.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import (
    _fail,
    _na,
    _pass,
    _unknown,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions.books import IECC
from typehaus.resolve.roof_geometry import roof_is_trussed


@check(Tier.CODE, "code.R807_1_attic_access")
def attic_access(ctx: CheckContext) -> list[Finding]:
    """R807.1 — an attic over 30 sf with 30" of headroom needs a 22" x 30" access.

    A stair into the attic satisfies it outright and is the ordinary way a habitable attic
    complies, so a stairway serving the attic storey is a PASS naming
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
    from typehaus.checks.code.residential.attic_rafter import rafter_attic_access
    from typehaus.checks.code.residential.attic_trussed import trussed_attic_access
    from typehaus.resolve.attic_regions import trussed_roofs

    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        trussed = trussed_roofs(ctx.model, storey.tag)
        if trussed:
            out += trussed_attic_access(ctx.model, storey.tag, trussed)
    if trussed_roofs(ctx.model, top.tag):
        return out
    rafters = [r for r in roofs if not roof_is_trussed(ctx.model, r)]
    return out + rafter_attic_access(ctx, top, rafters)


@check(Tier.CODE, "code.R402_2_4_attic_access", requires=IECC)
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
    if out:
        return out
    if not ctx.model.roofs:
        return [_unknown(cid, "no roof resolves, so no attic can be read", (), code)]
    return [_na(cid, "no AtticAccess is drawn, so none opens the ceiling; whether an attic "
                "needs one is code.R807_1_attic_access", (), code)]
