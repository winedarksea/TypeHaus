"""``integrity.siding_roof_clearance`` — the J over a roof stands clear of the roofing.

Where a lower roof meets a sided wall the siding stops in a J-channel held off the roofing
by at least 1/2" (CertainTeed CTS205), so water off the step flashing is not wicked up
behind it (R703.4 lists wall-roof intersections). Graded off the drawn J
(``resolve/cladding_trim/roof_line.py``): its lowest point against the roofing top below it.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import failed, not_applicable, passed
from typehaus.model.cladding_trim import TrimCondition
from typehaus.quantities import M_PER_IN
from typehaus.resolve.cladding_trim.roof_line import roof_line_spans, roofing_top_at
from typehaus.resolve.cladding_trim.runs import kit_faces

_CID = "integrity.siding_roof_clearance"
_CODE = "IRC R703.4 / CertainTeed CTS205"
MIN_CLEARANCE_IN = 0.5


@check(Tier.INTEGRITY, _CID)
def siding_roof_clearance(ctx: CheckContext) -> list:
    model = ctx.model
    roofs = {roof.tag: roof for roof in model.roofs}
    faces = list(kit_faces(model, TrimCondition.ROOF_LINE))
    met = sum(len(roof_line_spans(model, face, roof))
              for face, _key in faces for roof in model.roofs)
    if not met:
        return [not_applicable(_CID, f"no roof meets a sided face ({len(faces)} face(s) whose "
                               f"siding kit has a roof-line receiver, {len(roofs)} roof(s))",
                               code=_CODE)]
    out = []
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
    elif not out:
        out.append(passed(_CID, f"{len(receivers)} roof-line J piece(s) stand at least 1/2\" "
                          "off the roofing", code=_CODE))
    return out
