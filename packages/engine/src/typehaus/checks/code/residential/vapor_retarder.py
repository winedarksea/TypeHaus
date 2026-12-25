"""Minn. R. 1309.0702 — the interior vapour retarder on a frame wall.

The amendment rewrites R702.7's two sentences: in climate zones 6 and 7 a frame wall takes a
Class I or II vapour retarder on its interior side, and a Class II one counts only where the
construction documents specify it. R702.7.1 and its Table survive the amendment (revisor text,
read beside UpCodes' integrated MN Residential Code 2020, 2026-12-19), so a Class III warm side
is admitted where the wall carries the Table's continuous insulation
(docs/code-notes/mn-irc-2018-cape-paraphrase.md).

The interior side is every layer inboard of the stud core, the same warm-side span the
Glaser walk credits. "Specified" is a layer authored as the wall's vapour control
(``ControlLayer.VAPOR``): the wall-type schedule prints it by name. A Class II film that is
only a by-product of some other layer is not on the drawings and does not count as Class II,
though it is still at least the Class III the Table asks for.
"""

from __future__ import annotations

from typehaus.analysis import _layer_rsi
from typehaus.checks.building_science.glaser import layer_permeance_perms, vapor_retarder_class
from typehaus.checks.code.residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions import PrescriptiveEnvelope
from typehaus.jurisdictions.books import MINNESOTA
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.quantities import rsi
from typehaus.resolve.envelope_geometry import envelope_geometry

_CID, _CODE = "code.MN_1309_0702_vapor_retarder", "Minn. R. 1309.0702"
_CORE = (LayerFunction.STRUCTURE, LayerFunction.SHEATHING)

#: IRC Table R702.7.1, continuous-insulation rows: zone -> (R over 2x4, R over 2x6).
#: The vented-cladding rows are not read. A stud deeper than a 2x6 has no row: UNKNOWN.
TABLE_R702_7_1_CI: dict[str, tuple[float, float]] = {
    "5": (5.0, 7.5), "6": (7.5, 11.25), "7": (10.0, 15.0), "8": (10.0, 15.0),
}
#: Footnote 1: cavity spray foam at <= 1.5 perm installed counts as the continuous insulation.
_FOAM_MAX_PERMS = 1.5


def _ci_credit(assembly, library, zone: str, north_zone: str) -> tuple[str, str]:
    """(``met`` | ``short`` | ``unread``, what was read) for Table R702.7.1's ci row."""
    layers = list(assembly.layers)
    stud_at = next((i for i, layer in enumerate(layers)
                    if layer.function == LayerFunction.STRUCTURE and layer.framing), None)
    if stud_at is None or zone not in TABLE_R702_7_1_CI:
        return "short", "no Table R702.7.1 row applies"
    studs = layers[stud_at]
    depth = studs.thickness.inches
    if depth > 5.5 + 1e-3:
        return "unread", f"Table R702.7.1 has no row for a {depth:.3g}\" stud"
    member = "2x4" if depth <= 3.5 + 1e-3 else "2x6"
    need = TABLE_R702_7_1_CI[zone][member == "2x6"]
    # ci: unframed insulation anywhere outboard of the studs, either side of the sheathing.
    unknown: list[str] = []
    ci = sum(_layer_rsi(layer, library, unknown) for layer in layers[stud_at + 1:]
             if layer.function == LayerFunction.INSULATION and layer.framing is None)
    if unknown:
        return "unread", f"{', '.join(unknown)} has no R-value, so the ci is not read"
    ci_r = rsi(ci).r_us
    # Footnote 1: foam on the cavity side of a sheathing, at <= 1.5 perm as installed.
    sheathed = any(layer.function == LayerFunction.SHEATHING for layer in layers[stud_at + 1:])
    foam_r = 0.0
    for fill in studs.cavity_fills if sheathed else ():
        mat = library.material(fill.material_ref)
        if mat is None or not (mat.foam_plastic and mat.air_impermeable):
            continue
        inches = studs.cavity_thickness(fill).inches
        perms = mat.vapor_permeance_at(inches)
        if mat.r_per_inch is None or perms is None:
            return "unread", f"{fill.material_ref}'s R or permeance is not on record"
        if perms <= _FOAM_MAX_PERMS:
            foam_r = max(foam_r, mat.r_per_inch * inches)
    got, what = (ci_r, "ci") if ci_r >= foam_r else (foam_r, "cavity spray foam")
    north = TABLE_R702_7_1_CI.get(north_zone)
    said = (f"R-{got:.3g} {what} over {member} vs R-{need:g} (zone {zone}"
            + (f"; zone {north_zone} R-{north[member == '2x6']:g})" if north else ")"))
    return ("met" if got + 1e-6 >= need else "short"), said


def retarder_verdict(assembly, library, climate: PrescriptiveEnvelope) -> tuple[str, str]:
    """(``pass`` | ``fail`` | ``unknown``, what the warm side carries) for one frame wall.

    A layer with no permeance only adds resistance, so the walk passes over it: a Class I or
    specified Class II layer anywhere on the warm side still governs. UNKNOWN is left for a
    wall nothing else qualifies.
    """
    layers = [*assembly.default_lining, *assembly.layers]
    core = next((i for i, layer in enumerate(layers) if layer.function in _CORE), len(layers))
    best = film = unknown = None
    for layer in layers[:core]:
        perms = layer_permeance_perms(layer, library)
        if perms is None:
            unknown = unknown or layer
            continue
        rated = vapor_retarder_class(perms)
        if rated in ("I", "II"):
            # A specified (or Class I) layer outranks an unspecified Class II one.
            rank = (rated == "II" and ControlLayer.VAPOR not in layer.control, perms)
            if best is None or rank < best[3]:
                best = (layer, perms, rated, rank)
        elif rated == "III" and (film is None or perms < film[1]):
            film = (layer, perms, "Class III")
    if best is not None:
        layer, perms, rated, rank = best
        said = f"{layer.name} ({layer.material_ref}, {perms:.2g} perm, Class {rated})"
        if not rank[0]:
            return "pass", said
        film = (layer, perms, "unspecified Class II")  # at least the Class III film
    state, ci = (_ci_credit(assembly, library, climate.zone, climate.neighbour_zone) if film
                 else ("short", ""))
    if state == "met":
        return "pass", f"{film[2]} {film[0].name} ({film[0].material_ref}), {ci} (R702.7.1)"
    if unknown is not None:
        return "unknown", f"{unknown.name} ({unknown.material_ref}) has no permeance"
    if state == "unread":
        return "unknown", ci
    if best is not None:
        return "fail", f"{said} is Class II but not specified as the vapour retarder; {ci}"
    tail = f"; {ci}" if ci else ""
    return "fail", f"no Class I or II layer inboard of the studs (paint is Class III){tail}"


@check(Tier.CODE, _CID, requires=MINNESOTA)
def mn_vapor_retarder(ctx: CheckContext) -> list[Finding]:
    """Every above-grade frame envelope wall carries a specified Class I/II layer, or Class III
    with Table R702.7.1's continuous insulation."""
    if ctx.profile.climate is None:
        return [_unknown(_CID, "this place states no climate zone", (), _CODE)]
    geometry = envelope_geometry(ctx.model)
    tags = sorted({w.assembly for w in ctx.model.walls
                   if not w.is_foundation and geometry.is_envelope_wall(w)})
    out: list[Finding] = []
    for tag in tags:
        assembly = ctx.plan.library.resolve_assembly(tag)
        if assembly is None:
            out.append(_unknown(_CID, f"{tag} does not resolve", (tag,), _CODE))
            continue
        if not any(layer.framing is not None for layer in assembly.layers):
            continue
        verdict, said = retarder_verdict(assembly, ctx.plan.library, ctx.profile.climate)
        if verdict == "pass":
            out.append(_pass(_CID, f"{tag}: {said} on the interior side", _CODE))
        elif verdict == "fail":
            out.append(_fail(_CID, f"{tag}: {said}; CZ6/7 frame walls need Class I, a "
                               "specified Class II, or Class III over R702.7.1's ci",
                               (tag,), _CODE))
        else:
            out.append(_unknown(_CID, f"{tag}: {said}, so its class is not known", (tag,),
                                _CODE))
    if not out:
        out.append(_na(_CID, "no above-grade envelope wall in this plan is framed", (), _CODE))
    return out
