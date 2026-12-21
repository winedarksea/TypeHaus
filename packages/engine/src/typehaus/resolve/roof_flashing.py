"""Valley, step and apron flashing off a roof's junctions (decision #160).

Read from ``ResolvedRoof.junctions`` and the house ``RoofingStandard``: a valley is lined
its whole length; a sidewall takes one step flashing per shingle course (R905.2.8.3); a
headwall takes an apron. A kickout goes where a sidewall's low end meets an eave rather than
a headwall (R903.2.1). Checks and ``takeoff/roofing.py`` read the same records.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

_TOUCH_M = 0.05


@dataclass(frozen=True)
class RoofFlashing:
    roof: str
    kind: str  # "valley" | "step" | "apron" | "kickout"
    dormer: str | None
    wall: str | None
    length_m: float  # along the slope (valley, step run) or the wall (apron)
    count: int = 0  # step pieces / kickouts


def roof_flashings(model, exposure_m: float | None) -> list[RoofFlashing]:
    out: list[RoofFlashing] = []
    for roof in model.roofs:
        heads = [j for j in roof.junctions if j.kind == "headwall"]
        for junction in roof.junctions:
            if junction.kind == "valley":
                out.append(RoofFlashing(roof.tag, "valley", junction.dormer, None,
                                        junction.length_m))
            elif junction.kind == "headwall":
                out.append(RoofFlashing(roof.tag, "apron", junction.dormer, junction.wall,
                                        junction.plan_length_m))
            elif junction.kind == "sidewall":
                pieces = (math.ceil(junction.length_m / exposure_m) + 1
                          if exposure_m else 0)
                out.append(RoofFlashing(roof.tag, "step", junction.dormer, junction.wall,
                                        junction.length_m, pieces))
                low = min((junction.p0, junction.p1), key=lambda p: p[2])
                if junction.dormer is None:  # an abutting roof's line says so itself
                    if junction.eave_end:
                        out.append(RoofFlashing(roof.tag, "kickout", None, junction.wall, 0.0, 1))
                elif not any(_near(low, h.p0) or _near(low, h.p1) for h in heads):
                    out.append(RoofFlashing(roof.tag, "kickout", junction.dormer,
                                            junction.wall, 0.0, 1))
    return out


def _near(a, b) -> bool:
    return math.dist(a[:2], b[:2]) <= _TOUCH_M
