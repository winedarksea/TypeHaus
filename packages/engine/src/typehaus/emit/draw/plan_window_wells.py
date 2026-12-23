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


def emit_window_wells(b: SceneBuilder, model: ResolvedModel, storey: str) -> None:
    for well in sorted(getattr(model, "window_wells", ()), key=lambda w: w.uid):
        if well.storey != storey:
            continue
        for ring, key in ((well.inner_ring, "inner"), (well.outer_ring, "outer"),
                          (well.ladder_ring, "ladder")):
            if not ring:
                continue
            b.add(Polyline(points=tuple(_in(p) for p in ring), layer=_LAYER, closed=True,
                           lineweight=LIGHT, linetype="HIDDEN2", uid=f"{well.uid}-{key}",
                           tag=well.tag))
        cx = sum(p[0] for p in well.inner_ring) / len(well.inner_ring)
        cy = sum(p[1] for p in well.inner_ring) / len(well.inner_ring)
        b.add(Text(anchor=_in((cx, cy)), content=f"WINDOW WELL ({well.tag})",
                   height_pt=TEXT_PT, layer=_LAYER, align="center"))


def emit_site_window_wells(b: SceneBuilder, model: ResolvedModel) -> None:
    for well in sorted(getattr(model, "window_wells", ()), key=lambda w: w.uid):
        b.add(Polyline(points=tuple(_in(p) for p in well.outer_ring), layer="A-SITE-FOUND",
                       closed=True, lineweight=PROFILE, uid=well.uid, tag=well.tag))
