"""How far each side of a roof passes the cladding under it, for every drawing that says."""

from __future__ import annotations

from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof

_ALIKE_IN = 1.0 / 16.0   #: overhangs this near are one length


def roof_overhangs(model: ResolvedModel, roof: ResolvedRoof) -> dict[str, float]:
    """Cladding face to roof edge by side, metres; empty where no wall stands under it. Those
    within 1/16" of one another are one length, so that they round alike."""
    xs_f, ys_f = [p[0] for p in roof.footprint], [p[1] for p in roof.footprint]
    x0, x1, y0, y1 = min(xs_f), max(xs_f), min(ys_f), max(ys_f)
    faces = [p for w in model.walls if w.storey == roof.storey and all(
        x0 - 0.01 <= q[0] <= x1 + 0.01 and y0 - 0.01 <= q[1] <= y1 + 0.01 for q in w.axis)
        for layer in w.depth_layers()[-1:] if layer.function == "cladding" for p in layer.polygon]
    if not faces or roof.host_roof is not None:
        return {}
    xs, ys = [p[0] for p in faces], [p[1] for p in faces]
    sides = {"west": max(min(xs) - x0, 0.0), "east": max(x1 - max(xs), 0.0),
             "south": max(min(ys) - y0, 0.0), "north": max(y1 - max(ys), 0.0)}
    out: dict[str, float] = {}
    for side in sorted(sides, key=lambda side: -sides[side]):
        out[side] = next((wide for wide in out.values()
                          if wide - sides[side] <= _ALIKE_IN * M_PER_IN), sides[side])
    return out
