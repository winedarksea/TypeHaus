"""An escape well on the plan sheets (decision #172): its rings off the derived record.

The host storey's plan draws the liner's inner and outer rings and the ladder below the cut
(hidden, on ``A-WALL-BELW``) with a label; the site plan draws the rim outline.
"""

from __future__ import annotations

from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import TEXT_PT
from typehaus.resolve.model import ResolvedModel

_LAYER = "A-WALL-BELW"


def well_title(well: object) -> str:
    """What the sheets call it: a cast court is a patio, not a well."""
    return "SUNKEN PATIO" if getattr(well, "cast", None) is not None else "WINDOW WELL"


def well_rings(well: object) -> list[tuple]:
    """``(ring, key)`` for every outline a plan draws of it."""
    rings = [(well.inner_ring, "inner"), (well.outer_ring, "outer"),
             (well.ladder_ring, "ladder")]
    if well.cast is not None:
        rings += [(ring, f"opening{n + 1}") for n, ring in enumerate(well.cast.opening_rings)]
        rings.append((well.cast.notch_ring, "notch"))
    return [(ring, key) for ring, key in rings if ring]


def wells_on(model: ResolvedModel, storey: str) -> list:
    """The wells a storey's plan draws: its own, and a court whose stair is filed on it."""
    stairs = {stair.tag for stair in model.stairs if stair.storey == storey}
    return [well for well in sorted(getattr(model, "window_wells", ()), key=lambda w: w.uid)
            if well.storey == storey
            or (well.cast is not None and well.cast.steps_ref in stairs)]


def emit_window_wells(b: SceneBuilder, model: ResolvedModel, storey: str) -> None:
    for well in wells_on(model, storey):
        for ring, key in well_rings(well):
            b.add(Polyline(points=tuple(_in(p) for p in ring), layer=_LAYER, closed=True,
                           lineweight=LIGHT, linetype="HIDDEN2", uid=f"{well.uid}-{key}",
                           tag=well.tag))
        cx = sum(p[0] for p in well.inner_ring) / len(well.inner_ring)
        cy = sum(p[1] for p in well.inner_ring) / len(well.inner_ring)
        b.add(Text(anchor=_in((cx, cy)), content=f"{well_title(well)} ({well.tag})",
                   height_pt=TEXT_PT, layer=_LAYER, align="center"))


def emit_site_window_wells(b: SceneBuilder, model: ResolvedModel) -> None:
    for well in sorted(getattr(model, "window_wells", ()), key=lambda w: w.uid):
        b.add(Polyline(points=tuple(_in(p) for p in well.outer_ring), layer="A-SITE-FOUND",
                       closed=True, lineweight=PROFILE, uid=well.uid, tag=well.tag))
