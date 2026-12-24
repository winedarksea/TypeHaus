"""The upper edge of the ice barrier on the roof plan (IRC R905.1.2)."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import Canvas
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.roof_tables import ice_barriers
from typehaus.resolve.model import ResolvedModel

LINE = "PHANTOM"
_FAR = 1e4


def ice_lines(c: Canvas, model: ResolvedModel, hidden) -> bool:
    """A line across each slope as far up from its low edge as the barrier runs, less what
    ``hidden(roof)`` covers; whether any was drawn."""
    reaches, drawn = ice_barriers(model), False
    for roof in model.roofs:
        reach = reaches.get(roof.tag)
        for plane in roof.planes if reach is not None else ():
            a, b, k = plane.equation
            fall = math.hypot(a, b)
            if fall < 1e-6 or len(plane.outline) < 3:
                continue
            low = min(a * x + b * y + k for x, y in plane.outline)
            # The level line ``reach`` up the slope: its height, then its foot on the plan.
            off = low + reach * fall / math.sqrt(1.0 + fall * fall) - k
            foot, along = (a * off / fall**2, b * off / fall**2), (-b / fall, a / fall)
            line = LineString([to_in((foot[0] + along[0] * s, foot[1] + along[1] * s))
                               for s in (-_FAR, _FAR)])
            inside = line.intersection(Polygon([to_in(p) for p in plane.outline]).buffer(0))
            for run in getattr(shape := inside.difference(hidden(roof)), "geoms", [shape]):
                if run.length > 6.0:
                    c.line(list(run.coords), "A-ROOF", LIGHT, linetype=LINE, soft=1.0)
                    drawn = True
    return drawn
