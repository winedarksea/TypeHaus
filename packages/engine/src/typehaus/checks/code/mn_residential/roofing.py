"""R905 asphalt shingles: slope, ice barrier, wind class and fasteners.

Each reads the roof's shingle (``Material.shingle``) and the house's ``RoofingStandard``.
A roof with no shingle layer is outside R905.2; a shingle roof with no standard, or a roof
whose assembly does not resolve, is UNKNOWN.
"""

from __future__ import annotations

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import LayerFunction
from typehaus.model.spatial import Roof
from typehaus.resolve.roof_geometry import roof_slope_factor
from typehaus.resolve.roof_vent_paths import roofing_standard

_SLOPE, _ICE, _WIND, _NAILS = ("code.R905_2_2_shingle_slope", "code.R905_1_2_ice_barrier",
                               "code.R905_2_4_shingle_wind_class",
                               "code.R905_2_5_shingle_fasteners")
_IN = 0.0254
# IRC 2018 Table R905.2.4.1: (V_ult ceiling, D7158 classes, D3161 classes).
_WIND_ROWS = ((116, "DGH", "ADF"), (129, "GH", "ADF"), (142, "GH", "F"), (155, "GH", "F"),
              (194, "H", "F"))


def _shingle_roofs(ctx: CheckContext):
    """``([(plan roof, resolved roof, shingle spec, deck m), ...], [unresolved roof tag])``."""
    library = ctx.plan.library
    resolved = {r.tag: r for r in ctx.model.roofs}
    out, unread = [], []
    for roof in ctx.plan.all_elements():
        if not isinstance(roof, Roof) or roof.tag not in resolved:
            continue
        assembly = library.resolve_assembly(roof.assembly) if roof.assembly else None
        if assembly is None:
            unread.append(roof.tag)
            continue
        layers = assembly.layers
        spec = next((getattr(library.material(lay.material_ref), "shingle", None)
                     for lay in layers
                     if getattr(library.material(lay.material_ref), "shingle", None)), None)
        if spec is None:
            continue
        deck = next((lay.thickness.meters for lay in layers
                     if lay.function is LayerFunction.SHEATHING), None)
        out.append((roof, resolved[roof.tag], spec, deck))
    return out, unread


def _close(cid: str, code: str, out: list[Finding], unread: list[str]) -> list[Finding]:
    """Unreadable roofs are UNKNOWN; N/A only when every roof was read and none is shingled."""
    out += [unknown(cid, f"{tag}: its assembly does not resolve, so its roofing is unread",
                    (tag,), code=code) for tag in unread]
    return out or [not_applicable(cid, "no roof is clad in asphalt shingles", code=code)]


def _rise(resolved) -> float:
    return 12.0 * (roof_slope_factor(resolved) ** 2 - 1.0) ** 0.5


@check(Tier.CODE, _SLOPE)
def shingle_slope(ctx: CheckContext) -> list[Finding]:
    """R905.2.2: 2:12 minimum; under 4:12 takes two underlayment plies."""
    code, standard = "IRC R905.2.2", roofing_standard(ctx.plan)
    out, (roofs, unread) = [], _shingle_roofs(ctx)
    for roof, resolved, _spec, _deck in roofs:
        rise = _rise(resolved)
        if rise < 2.0 - 1e-6:
            out.append(failed(_SLOPE, f"{roof.tag} is {rise:.2f}:12, under the 2:12 shingle "
                              "minimum", (roof.tag,), code=code))
        elif rise < 4.0 - 1e-6 and standard is None:
            out.append(unknown(_SLOPE, f"{roof.tag} is {rise:.2f}:12, under 4:12, and no "
                               "RoofingStandard states its underlayment plies", (roof.tag,),
                               code=code))
        elif rise < 4.0 - 1e-6 and standard.underlayment_plies < 2:
            out.append(failed(_SLOPE, f"{roof.tag} is {rise:.2f}:12, which needs two "
                              "underlayment plies", (roof.tag,), code=code))
        else:
            out.append(passed(_SLOPE, f"{roof.tag} is {rise:.2f}:12 (shingles at 2:12 and up)",
                              (roof.tag,), code=code))
    return _close(_SLOPE, code, out, unread)


def ice_barrier_reach_m(standard, roof, resolved) -> float:
    """How far up the slope from the eave edge the barrier runs: to its reach inside the wall
    line, or its least up the slope."""
    overhang = roof.overhang.meters if roof.overhang is not None else 0.0
    return max(standard.ice_barrier_up_slope.meters,
               (overhang + standard.ice_barrier_inside_wall.meters) * roof_slope_factor(resolved))


@check(Tier.CODE, _ICE)
def ice_barrier(ctx: CheckContext) -> list[Finding]:
    """R905.1.2: 24" inside the exterior wall line; from 8:12, also 36" up from the eave."""
    code, standard = "IRC R905.1.2", roofing_standard(ctx.plan)
    out, (roofs, unread) = [], _shingle_roofs(ctx)
    for roof, resolved, _spec, _deck in roofs:
        tags = (roof.tag,)
        if standard is None or not standard.ice_barrier_material:
            out.append(unknown(_ICE, f"{roof.tag}: no RoofingStandard names an ice barrier",
                               tags, code=code))
            continue
        if not standard.ice_barrier_required:
            out.append(not_applicable(_ICE, "the jurisdiction marks no ice barrier", tags,
                                      code=code))
            continue
        inside = standard.ice_barrier_inside_wall.meters
        reach = ice_barrier_reach_m(standard, roof, resolved)
        rise = _rise(resolved)
        short = []
        if inside + 1e-6 < 24 * _IN:
            short.append(f"{inside / _IN:.0f}\" inside the wall line, under 24\"")
        if rise >= 8.0 - 1e-6 and reach + 1e-6 < 36 * _IN:
            short.append(f"{reach / _IN:.0f}\" up the slope at {rise:.0f}:12, under 36\"")
        if short:
            out.append(failed(_ICE, f"{roof.tag}'s {standard.ice_barrier_material}: "
                              + "; ".join(short), tags, code=code))
        else:
            out.append(passed(_ICE, f"{roof.tag}'s {standard.ice_barrier_material} runs "
                              f"{inside / _IN:.0f}\" inside the wall line, "
                              f"{reach / _IN:.0f}\" up the slope from the eave", tags,
                              code=code))
    return _close(_ICE, code, out, unread)


@check(Tier.CODE, _WIND)
def shingle_wind_class(ctx: CheckContext) -> list[Finding]:
    """R905.2.4.1: the shingle's D7158 or D3161 class against Table R905.2.4.1 for V_ult."""
    code = "IRC R905.2.4.1"
    site = getattr(ctx.plan.project, "site", None)
    speed = getattr(site, "design_wind_speed_mph", None)
    out, (roofs, unread) = [], _shingle_roofs(ctx)
    for roof, _resolved, spec, _deck in roofs:
        tags = (roof.tag,)
        row = None if speed is None else next((r for r in _WIND_ROWS if speed <= r[0]), None)
        if row is None:
            out.append(unknown(_WIND, f"{roof.tag}: no design wind speed in the table's range",
                               tags, code=code))
            continue
        ok = bool(spec.d7158_class and spec.d7158_class in row[1]) or bool(
            spec.d3161_class and spec.d3161_class in row[2])
        classes = f"D7158 {spec.d7158_class or '-'}, D3161 {spec.d3161_class or '-'}"
        if ok:
            out.append(passed(_WIND, f"{roof.tag}: {classes} at V_ult {speed:g} mph "
                              f"(D7158 {'/'.join(row[1])} or D3161 {'/'.join(row[2])})",
                              tags, code=code))
        else:
            out.append(failed(_WIND, f"{roof.tag}: {classes} is not rated for V_ult "
                              f"{speed:g} mph", tags, code=code))
    return _close(_WIND, code, out, unread)


@check(Tier.CODE, _NAILS)
def shingle_fasteners(ctx: CheckContext) -> list[Finding]:
    """R905.2.5/.6: 12 ga shank, 3/8" head, 3/4" into or through the deck, 4+ per shingle."""
    code = "IRC R905.2.5, R905.2.6"
    out, (roofs, unread) = [], _shingle_roofs(ctx)
    for roof, _resolved, spec, deck in roofs:
        tags = (roof.tag,)
        values = (spec.nails_per_shingle, spec.nail_shank_in, spec.nail_head_in,
                  spec.nail_penetration_in)
        if None in values or deck is None:
            out.append(unknown(_NAILS, f"{roof.tag}: the shingle states no complete nailing "
                               "or the assembly no deck", tags, code=code))
            continue
        need = min(0.75, deck / _IN)
        short = [f"{label} {have:g} < {want:g}" for label, have, want in (
            ("nails", spec.nails_per_shingle, 4), ("shank", spec.nail_shank_in, 0.105),
            ("head", spec.nail_head_in, 0.375), ("penetration", spec.nail_penetration_in, need))
            if have + 1e-6 < want]
        if short:
            out.append(failed(_NAILS, f"{roof.tag}: " + "; ".join(short), tags, code=code))
        else:
            out.append(passed(_NAILS, f"{roof.tag}: {spec.nails_per_shingle} nails, "
                              f"{spec.nail_shank_in:g}\" shank, {spec.nail_head_in:g}\" head, "
                              f"{spec.nail_penetration_in:g}\" into a {deck / _IN:g}\" deck",
                              tags, code=code))
    return _close(_NAILS, code, out, unread)
