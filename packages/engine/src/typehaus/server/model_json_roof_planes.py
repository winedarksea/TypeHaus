"""A roof a dormer cuts, served as its drawn bands (decision #160).

The viewer builds an uncut roof's stack from its footprint; a cut one (a host with a hole, a
dormer clipped at its valleys) would draw a second deck over the dormer, so its layers come
from the engine's own ``roof_parts`` instead. Absent on every uncut roof.
"""

from __future__ import annotations

from typing import Any

from typehaus.resolve.geometry_roofs import roof_parts
from typehaus.resolve.roof_planes import is_cut


def cut_roof_json(model, roof) -> dict[str, Any]:
    if not is_cut(roof):
        return {}
    assembly = model.plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    bands = []
    for part in roof_parts(roof, assembly):
        faces = [[list(mesh.positions[i]) for i in tri]
                 for mesh in part.solids for tri in mesh.triangles]
        bands.append({"layer": part.key.removeprefix("layer:"), "faces": faces})
    return {"cut_bands": bands,
            "planes": [{"key": p.key, "outline": [list(q) for q in p.outline],
                        "holes": [[list(q) for q in h] for h in p.holes],
                        "equation": list(p.equation)} for p in roof.planes],
            "junctions": [{"kind": j.kind, "p0": list(j.p0), "p1": list(j.p1),
                           "dormer": j.dormer, "wall": j.wall} for j in roof.junctions]}
