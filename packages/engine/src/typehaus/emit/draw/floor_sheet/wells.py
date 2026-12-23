"""An escape well on the floor plan: its walls, ladder, size and depth."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, Canvas
from typehaus.emit.draw.floor_sheet.labels import _grid, _stack, _stack_size
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.typography import feet_inches_m
from typehaus.emit.draw.window_well_words import well_size
from typehaus.resolve.model import ResolvedModel


def emit_well_lines(c: Canvas, model: ResolvedModel, storey: str) -> None:
    for well in model.window_wells:
        if well.storey != storey:
            continue
        for ring in (well.inner_ring, well.outer_ring):
            c.line([to_in(p) for p in ring], "A-FLOR-PLAN", LIGHT, closed=True, soft=1.5)
        if well.ladder_ring:
            c.line([to_in(p) for p in well.ladder_ring], "A-FLOR-PLAN", REFERENCE, closed=True,
                   soft=4.0)


def name_wells(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """The name, the clear size and rim to floor, inside the well; its table has the sizes too."""
    for well in model.window_wells:
        shape = Polygon([to_in(p) for p in well.inner_ring]).buffer(0)
        if well.storey != storey or not c.holds(shape.centroid.coords[0]):
            continue
        name = ("WINDOW WELL",)
        facts = (well_size(well), f"{feet_inches_m(well.depth_m)} DEEP")
        for words in ((*name, *facts), name):
            block = [(t, NOTE) for t in words]
            size = _stack_size(c, block)
            found = c.best(size, _grid(c, shape, *size))
            if found is not None and found[1] < HARD:
                _stack(c, found[0], block)
                break
        else:
            c.lose("WINDOW WELL", shape.bounds)
