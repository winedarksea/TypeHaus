"""``structural.siding_attachment`` — a hung lap siding's nail, read off its maker's rule.

IRC R703.11.1 sends vinyl to the maker's instructions; CertainTeed CTS205 (and ESR-1066
s.4.4) asks for a corrosion-resistant nail with a 0.120" shank and a 5/16" head, at most
16" o.c., penetrating at least 1-1/4" into solid framing. The nail's reach into the stud is
its length less the 1/16" the head is left proud (the panel must slide), the nailing hem
(two plies of the panel), and every layer between the hem and the stud: sheathing, WRB and
foam. The siding's own hollow is not crossed: the hem lies on the WRB.

Over foam sheathing, R703.11.2 asks the siding's rated pressure (``siding_wind_rating_psf``)
to meet Table R703.11.2 (``siding_wind``); an unrated siding is UNKNOWN.

A lap siding is "hung" when its cladding layer sits on its own AIRGAP with no furring
behind it (the assembly's spelling of the hem stand-off; ``hung_lap_siding``).
"""

from __future__ import annotations

from typehaus import wind
from typehaus.checks._authoring import structural_advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.siding_wind import MAX_MEAN_ROOF_HEIGHT_FT, required_psf
from typehaus.findings import Finding, Result, not_applicable
from typehaus.model.enums import LayerFunction
from typehaus.resolve.assembly_material import mineral_body

_CID = "structural.siding_attachment"
_CODE = "IRC R703.11.1 / CertainTeed CTS205"
MIN_PENETRATION_IN = 1.25
MIN_SHANK_IN = 0.120
MIN_HEAD_IN = 0.313
MAX_PITCH_IN = 16.0
HEAD_GAP_IN = 1 / 16


def hung_lap_siding(layers) -> int | None:
    """Index of a cladding layer hung on its own AIRGAP over the WRB, else None."""
    layers = list(layers)
    for i, layer in enumerate(layers):
        if (layer.function is LayerFunction.CLADDING and i >= 1
                and layers[i - 1].function is LayerFunction.AIRGAP
                and not (i >= 2 and layers[i - 2].function is LayerFunction.FURRING)):
            return i
    return None


def siding_penetration_in(assembly, material) -> tuple[float, tuple[str, ...]] | None:
    """(inches into the stud, the layers the nail crosses) or None without a stud."""
    layers = list(assembly.layers)
    clad = hung_lap_siding(layers)
    stud = max((i for i, layer in enumerate(layers[:clad or 0]) if layer.framing is not None),
               default=None)
    if clad is None or stud is None or material.panel_fastener_length_in is None:
        return None
    crossed = [layer for layer in layers[stud + 1:clad]
               if layer.function is not LayerFunction.AIRGAP]
    hem = 2 * layers[clad].thickness.inches
    reach = (material.panel_fastener_length_in - HEAD_GAP_IN - hem
             - sum(layer.thickness.inches for layer in crossed))
    return reach, tuple(crossed)


def _foam_wind(ctx: CheckContext, tag: str, material) -> Finding:
    """R703.11.2: the siding's rating against Table R703.11.2 (Case 2, no gypsum credit)."""
    code = "IRC R703.11.2"
    rating = material.siding_wind_rating_psf
    if rating is None:
        return structural_advisory(
            _CID, f"{tag}: the siding hangs over foam sheathing; R703.11.2 asks for a rated "
            "design wind pressure and none is authored", (tag,), Result.UNKNOWN, code=code)
    basis = wind.wind_basis(ctx.plan.project.site)
    height = wind.mean_roof_height_ft(ctx.model)
    if basis is None or height is None:
        return structural_advisory(
            _CID, f"{tag}: the site's design wind basis or the roof height is not authored",
            (tag,), Result.UNKNOWN, code=code)
    if height > MAX_MEAN_ROOF_HEIGHT_FT:
        return structural_advisory(
            _CID, f"{tag}: mean roof height {height:.1f} ft is past Table R703.11.2's 30 ft",
            (tag,), Result.UNKNOWN, code=code)
    need = required_psf(basis.speed_mph, basis.exposure, gypsum=False)
    if need is None:
        return structural_advisory(
            _CID, f"{tag}: {basis.describe()} is not allowed over foam by Table R703.11.2",
            (tag,), Result.FAIL, code=code)
    ok = rating + 1e-6 >= need
    return structural_advisory(
        _CID, f"{tag}: over foam, {material.name} rates {rating:g} psf (ESR-1066 Table 2, "
        f"nailed 16\" o.c. to studs) {'>=' if ok else '<'} {need:.1f} psf required by Table "
        f"R703.11.2 ({basis.describe()}, h = {height:.1f} ft, no gypsum credit)",
        (tag,), Result.PASS if ok else Result.FAIL, code=code)


@check(Tier.STRUCTURAL, _CID)
def siding_attachment(ctx: CheckContext) -> list[Finding]:
    library = ctx.plan.library
    out: list[Finding] = []
    for tag in sorted({w.assembly for w in ctx.model.walls if not w.is_foundation}):
        assembly = library.resolve_assembly(tag)
        clad = hung_lap_siding(assembly.layers) if assembly else None
        # Masonry over an air gap is laid and tied, never nailed: the veneer checks' subject.
        if clad is None or mineral_body(ctx.plan, assembly.layers[clad].material_ref):
            continue
        material = library.material(assembly.layers[clad].material_ref)
        read = siding_penetration_in(assembly, material) if material else None
        if read is None:
            out.append(structural_advisory(_CID, f"{tag}: the siding names no nail length or "
                                           "the wall no stud", (tag,), Result.UNKNOWN,
                                           code=_CODE))
            continue
        reach, crossed = read
        shortfalls = [text for bad, text in (
            (reach + 1e-6 < MIN_PENETRATION_IN, f"{reach:.2f}\" into the stud < 1.25\""),
            ((material.panel_fastener_diameter_in or 0) + 1e-6 < MIN_SHANK_IN,
             f"shank {material.panel_fastener_diameter_in}\" < 0.120\""),
            ((material.panel_fastener_head_dia_in or 0) + 1e-6 < MIN_HEAD_IN,
             f"head {material.panel_fastener_head_dia_in}\" < 5/16\""),
            ((material.panel_fastener_pitch_in or 99) > MAX_PITCH_IN + 1e-6,
             f"{material.panel_fastener_pitch_in}\" o.c. > 16\""),
        ) if bad]
        nail = (f"{material.panel_fastener_length_in:g}\" x {material.panel_fastener_diameter_in}"
                f"\" nail through {', '.join(layer.name for layer in crossed) or 'nothing'}")
        if shortfalls:
            out.append(structural_advisory(_CID, f"{tag}: {nail}: {'; '.join(shortfalls)}",
                                           (tag,), Result.FAIL, code=_CODE))
        else:
            out.append(structural_advisory(_CID, f"{tag}: {nail} reaches {reach:.2f}\" into "
                                           f"the stud (>= 1.25\") at "
                                           f"{material.panel_fastener_pitch_in:g}\" o.c.",
                                           (tag,), Result.PASS, code=_CODE))
        if any(layer.function is LayerFunction.INSULATION for layer in crossed):
            out.append(_foam_wind(ctx, tag, material))
    if not out:
        return [not_applicable(_CID, "no wall in this plan hangs lap siding on its hems "
                               "over the WRB", (), code=_CODE)]
    return out
