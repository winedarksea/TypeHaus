"""Which side of the floor plan's match line a trade has work on, and what each side takes: a
sheet, or, for a single thing, an inset on the other side's sheet."""

from __future__ import annotations

from typing import TYPE_CHECKING

from shapely.geometry import Polygon

from typehaus.emit.draw.floor_sheet.part import LARGEST, StoreyView, match_height, storey_views
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.trade_sheet.sheet import Trade

_STRIP_IN = 0.40       #: paper between a wall and the match line past it
_PAD_M2 = 4.0          #: a slab this small is a machine's pad, not a floor


def trade_views(model: ResolvedModel, storey: str, paper: tuple[float, float], trade: Trade,
                ) -> tuple[StoreyView, ...]:
    """The sheets ``storey`` takes for ``trade``, cut where the floor plan is. ``model`` is the
    level's. A side with one thing on it takes none (:func:`lone_side`)."""
    base, sides = f"{trade.family}.{storey}", sides_of(model, storey, paper, trade)
    if not sides:
        return (StoreyView(base),)
    shown = [side for side, at in sides if at] or [sides[0][0]]
    lone = lone_side(model, storey, paper, trade)
    if lone is not None:
        return tuple(StoreyView(base, half, name, beyond) for half, name, beyond in shown
                     if half != lone.half)
    ids = {half: base if i == 0 else f"{base}.{name.split()[0].lower()}"
           for i, (half, name, _b) in enumerate(shown)}
    out = []
    for half, name, beyond in shown:
        far = "N" if half == "S" else "S"
        # No sheet of this trade past the line: the cut stands, with nothing to point at.
        out.append(StoreyView(ids[half], half, name, *(
            (beyond, ids[far]) if far in ids else ("", ""))))
    return tuple(out)


def sides_of(model: ResolvedModel, storey: str, paper: tuple[float, float], trade: Trade) -> list:
    """Each side of the storey's match line, ``(half, its name, the other's)``, with the trade's
    points on it, model inches; none where the storey has no match line."""
    first = storey_views(model, storey, paper)[0]
    strip = match_height(model, storey) if first.half else None
    if strip is None:
        return []
    cut = cut_height(model, storey, strip)
    at = [(x / M_PER_IN, y / M_PER_IN) for x, y in trade.points(model, storey)]
    past = first.beyond.split(" F")[0]
    sides = [(first.half, first.name, past),
             ("N" if first.half == "S" else "S", past, first.name)]
    return [(side, [p for p in at if (p[1] < cut) is (side[0] == "S")]) for side in sides]


def lone_side(model: ResolvedModel, storey: str, paper: tuple[float, float], trade: Trade,
              ) -> StoreyView | None:
    """The side with a single thing on it, where the other has more: an inset, not a sheet."""
    sides = sides_of(model, storey, paper, trade)
    lone = [side for side, at in sides if len(at) == 1]
    if len(lone) != 1 or not all(at for _side, at in sides):
        return None
    return StoreyView(f"{trade.family}.{storey}", *lone[0])


def cut_height(model: ResolvedModel, storey: str, strip: tuple[float, float]) -> float:
    """The match line's own y (model inches): in the open strip, across no machine or its pad."""
    machines = [Polygon(o.footprint) for o in model.canvas_objects
                if o.storey == storey and o.domain == "mechanical" and len(o.footprint) >= 3]
    pads = [Polygon(s.outline) for s in model.solids if s.storey == storey
            and s.category == "slab" and len(s.outline) >= 3]
    stood = [shape.bounds for shape in
             (*machines, *(p for p in pads if p.area < _PAD_M2
                           and any(p.intersects(m) for m in machines)))]
    low = min(strip[0] + _STRIP_IN * 12.0 / LARGEST, (strip[0] + strip[1]) / 2.0)
    y = low
    while y < strip[1] - 6.0:
        if not any(b[1] / M_PER_IN - 2.0 < y < b[3] / M_PER_IN + 2.0 for b in stood):
            return y
        y += 2.0
    return low


def on_side(level, storey: str, view: StoreyView, wall) -> bool:
    strip = match_height(level, storey) if view.half else None
    if strip is None:
        return True
    north = sum(p[1] for p in wall.axis) / 2.0 / M_PER_IN > strip[0]
    return north is (view.half == "N")


def way(view: StoreyView) -> str:
    return "NORTH" if view.half == "N" else "SOUTH"
