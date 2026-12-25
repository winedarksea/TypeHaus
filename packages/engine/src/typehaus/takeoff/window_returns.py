"""Installed return finish area, never solid volume; the beads bill in ``drywall_trims``.

A fabricated frame cut from a countertop material bills there instead (``countertop_returns``).
"""

from collections import defaultdict

from typehaus.quantities import SF_PER_M2
from typehaus.resolve.model import ResolvedModel


def window_return_finish_rows(model: ResolvedModel) -> list[dict[str, object]]:
    from typehaus.takeoff.countertops import countertop_returns

    billed = {reveal.uid for reveal, _ref, _t in countertop_returns(model)}
    areas: dict[tuple[str, float], float] = defaultdict(float)
    for reveal in model.window_returns:
        # A frame cut from a top bills there; the wall layers closing its sill strip bill here.
        for layer in reveal.layers[1:] if reveal.uid in billed else reveal.layers:
            areas[(layer.material_ref, layer.thickness_m)] += layer.area_m2
    return [{"scope": "window return", "function": "finish", "material": material,
             "thickness_in": round(thickness / 0.0254, 3),
             "net_area_sqft": round(area * SF_PER_M2, 1), "also_in_sheet_goods": False}
            for (material, thickness), area in sorted(areas.items())]
