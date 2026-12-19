"""Minn. R. 1309.0702 — the interior vapour retarder on a frame wall.

The amendment replaces IRC R702.7 with two sentences: in climate zones 6 and 7 a frame wall
takes a Class I or II vapour retarder on its interior side, and a Class II one counts only
where the construction documents specify it. Nothing of R702.7's subsections survives, so
the IRC's Class III table is not read (docs/code-notes/mn-irc-2018-cape-paraphrase.md).

The interior side is every layer inboard of the stud core, the same warm-side span the
Glaser walk credits. "Specified" is a layer authored as the wall's vapour control
(``ControlLayer.VAPOR``): the wall-type schedule prints it by name. A Class II film that is
only a by-product of some other layer is not on the drawings and does not count.
"""

from __future__ import annotations

from typehaus.checks.building_science.glaser import layer_permeance_perms, vapor_retarder_class
from typehaus.checks.code.mn_residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.resolve.envelope_geometry import envelope_geometry

_CID, _CODE = "code.MN_1309_0702_vapor_retarder", "Minn. R. 1309.0702"
_CORE = (LayerFunction.STRUCTURE, LayerFunction.SHEATHING)


def retarder_verdict(assembly, library) -> tuple[str, str]:
    """(``pass`` | ``fail`` | ``unknown``, what the warm side carries) for one frame wall."""
    layers = [*assembly.default_lining, *assembly.layers]
    core = next((i for i, layer in enumerate(layers) if layer.function in _CORE), len(layers))
    best = None
    for layer in layers[:core]:
        perms = layer_permeance_perms(layer, library)
        if perms is None:
            return "unknown", f"{layer.name} ({layer.material_ref}) has no permeance"
        rated = vapor_retarder_class(perms)
        if rated in ("I", "II"):
            # A specified (or Class I) layer outranks an unspecified Class II one.
            rank = (rated == "II" and ControlLayer.VAPOR not in layer.control, perms)
            if best is None or rank < best[3]:
                best = (layer, perms, rated, rank)
    if best is None:
        return "fail", "no Class I or II layer inboard of the studs (paint is Class III)"
    layer, perms, rated, _ = best
    said = f"{layer.name} ({layer.material_ref}, {perms:.2g} perm, Class {rated})"
    if rated == "II" and ControlLayer.VAPOR not in layer.control:
        return "fail", f"{said} is Class II but not specified as the vapour retarder"
    return "pass", said


@check(Tier.CODE, _CID)
def mn_vapor_retarder(ctx: CheckContext) -> list[Finding]:
    """Every above-grade frame envelope wall carries a specified interior Class I/II layer."""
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
        verdict, said = retarder_verdict(assembly, ctx.plan.library)
        if verdict == "pass":
            out.append(_pass(_CID, f"{tag}: {said} on the interior side", _CODE))
        elif verdict == "fail":
            out.append(_fail(_CID, f"{tag}: {said}; CZ6/7 frame walls need Class I or a "
                               "specified Class II", (tag,), _CODE))
        else:
            out.append(_unknown(_CID, f"{tag}: {said}, so its class is not known", (tag,),
                                _CODE))
    if not out:
        out.append(_na(_CID, "no above-grade envelope wall in this plan is framed", (), _CODE))
    return out
