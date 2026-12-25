"""``integrity.siding_roof_clearance`` — the J over a roof stands clear of the roofing.

Where a lower roof meets a sided wall the siding stops in a J-channel held off the roofing
by at least 1/2" (CertainTeed CTS205), so water off the step flashing is not wicked up
behind it (R703.4 lists wall-roof intersections). Graded off the drawn J
(``resolve/cladding_trim/roof_line.py``): its lowest point against the roofing top below it.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import failed, not_applicable, passed, unknown
from typehaus.library.trim.catalog import kit_part
from typehaus.model.cladding_trim import TrimCondition
from typehaus.quantities import M_PER_IN
from typehaus.resolve.cladding_trim.roof_line import roof_line_spans, roofing_top_at
from typehaus.resolve.cladding_trim.runs import cladding_face, kit_faces

_CID = "integrity.siding_roof_clearance"
_CODE = "IRC R703.4 / CertainTeed CTS205"
MIN_CLEARANCE_IN = 0.5


def _unkitted_faces(model):
    """Sided faces (their material carries a trim kit) whose kit names no roof-line receiver."""
    materials = {m.tag: m for m in model.plan.library.materials}
    for wall in model.walls:
        layer = wall.layers[-1] if wall.layers else None
        material = materials.get(layer.material_ref) if layer is not None else None
        kit = material.trim_kit if material is not None else None
        if kit and kit_part(material, TrimCondition.ROOF_LINE, model.plan) is None and (
                face := cladding_face(wall, layer)) is not None:
            yield face


@check(Tier.INTEGRITY, _CID)
def siding_roof_clearance(ctx: CheckContext) -> list:
    model = ctx.model
    roofs = {roof.tag: roof for roof in model.roofs}
    faces = list(kit_faces(model, TrimCondition.ROOF_LINE))
    met = sum(len(roof_line_spans(model, face, roof))
              for face, _key in faces for roof in model.roofs)
    bare = sorted({face.wall.tag for face in _unkitted_faces(model) for roof in model.roofs
                   if roof_line_spans(model, face, roof)})
    out = [unknown(_CID, f"{tag}'s siding meets a roof and its kit names no roof-line "
                   "receiver, so the clearance cannot be read", (tag,), code=_CODE)
           for tag in bare]
    if not met:
        return out or [not_applicable(
            _CID, f"no roof meets a sided face ({len(faces)} face(s) whose siding kit has a "
            f"roof-line receiver, {len(roofs)} roof(s))", code=_CODE)]
    graded = len(out)
    receivers = [s for s in model.solids if s.category == "cladding_trim"
                 and s.host_ref in roofs and "-ROOF-LINE-" in s.tag]
    for solid in receivers:
        roof = roofs[solid.host_ref]
        gap = min(z - roofing_top_at(model, roof, (x, y))
                  for x, y, z in solid.body_mesh.positions) / M_PER_IN
        if gap + 1e-6 < MIN_CLEARANCE_IN:
            out.append(failed(_CID, f"{solid.tag}: J stands {gap:.2f}\" off {roof.tag}'s "
                              "roofing; the siding maker asks 1/2\"", (solid.tag,), code=_CODE))
    if len(receivers) == 0:
        out.append(failed(_CID, f"{met} roof line(s) meet a sided face and no receiver is "
                          "drawn", (), code=_CODE))
    elif len(out) == graded:
        out.append(passed(_CID, f"{len(receivers)} roof-line J piece(s) stand at least 1/2\" "
                          "off the roofing", code=_CODE))
    return out
