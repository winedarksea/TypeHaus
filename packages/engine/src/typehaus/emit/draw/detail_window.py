"""The window a derived detail prints through, and the details that print as one drawing.

The derived crop measures its margins low side and high side; printed, the wide one is
always outdoors. Two details whose cuts are the same drawing, turned round or not, take one
cell: the second is the ``twin_of`` the first, and every reference to it lands there.
"""

from __future__ import annotations

from dataclasses import replace

from shapely.geometry import Polygon

from typehaus.emit.draw.detail_crop import (
    CROP_WINDOWS,
    DEFAULT_WINDOW,
    top_at,
    wall_u_extent,
)
from typehaus.emit.draw.detail_derive import DerivedDetail, _host_wall
from typehaus.emit.draw.detail_strap import KEY as STRAP_KEY
from typehaus.emit.draw.scene import Polyline
from typehaus.quantities import M_PER_IN, m, pt
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals
from typehaus.resolve.solid_categories import is_pour_slab

#: A printed cell's own (below, above) and (inboard, outboard) margins, metres: a foundation
#: shows a foot or so of ground and floor, so that its layers print half as large again.
_PRINT_HEIGHTS = {"wall_foundation": (1.25, 0.70), "storey_stack": (0.50, 0.50)}
_PRINT_MARGINS = {"wall_foundation": (0.32, 0.46)}
_FOOTING_MORE_M = 0.20   #: and this much more to reach a footing's edge
_EDGE_M = 0.03
_SLAB_MORE_M = 0.20      #: a slab further through the window's edge than this is left out
_SAME_IN = 0.1        #: outlines this near are the same outline
#: An opening's marks say which units it covers, so each keeps a cell of its own.
_ALONE = frozenset({"opening_perimeter", "roof_ridge"})
_NEXT_WALL_M = 0.20      #: less than this of the wall over an opening's own is left out
_ROOF_M = 0.25           #: and this much of the roof over it is shown


def faces_high(model, derived: DerivedDetail) -> bool:
    """Whether outdoors is at the drawing's right; an interior wall says yes."""
    from typehaus.emit.draw.detail_components.geometry import outboard_is_high

    wall = _host_wall(model, derived.condition)
    return wall is None or outboard_is_high(wall, derived.direction, derived.station) is not False


def print_view(model, derived: DerivedDetail) -> DerivedDetail:
    """``derived`` at its printed margins, the wide one outdoors."""
    wall = _host_wall(model, derived.condition)
    kind = derived.condition.kind.value
    if derived.part is not None or wall is None or derived.key == STRAP_KEY:
        return derived
    below, above, inboard, outboard = CROP_WINDOWS.get(kind, DEFAULT_WINDOW)
    (u0, z0), (u1, z1) = (corner.xy_m for corner in derived.view.crop)
    under, over = _PRINT_HEIGHTS.get(kind, (below, above))
    z0, z1 = z0 + below - under, z1 - above + over
    low, high = wall_u_extent(wall, derived.direction, derived.station, (u0 + u1) / 2.0)
    if kind in _PRINT_MARGINS:
        inner, outer = _PRINT_MARGINS[kind]
        west, east = (inner, outer) if faces_high(model, derived) else (outer, inner)
        for a, b in _footings(model, derived, z0):   # one nearly in view shows its edge
            west = low - a if west < low - a <= west + _FOOTING_MORE_M else west
            east = b - high if east < b - high <= east + _FOOTING_MORE_M else east
    elif faces_high(model, derived):
        west, east = low - u0, u1 - high
    else:   # trim that reached past a margin keeps its whole reach
        west = max(outboard, low - u0) if low - u0 > inboard + 1e-6 else outboard
        east = max(inboard, u1 - high) if u1 - high > outboard + 1e-6 else inboard
    if kind == "opening_perimeter":
        z1 = _over_the_wall(model, derived, wall, z1)
    z0, z1 = _whole_slabs(model, derived, (low - west, high + east), (z0, z1))
    crop = (pt(m(low - west), m(z0)), pt(m(high + east), m(z1)))
    return replace(derived, view=derived.view.model_copy(update={"crop": crop}))


def _over_the_wall(model, derived: DerivedDetail, wall, high: float) -> float:
    """``high`` where an opening's window runs past the top of its wall: a sliver of the wall
    above is left out, and a roof shows to one depth whichever opening is drawn."""
    top = top_at(wall, derived.direction, derived.station)
    if high <= top:
        return high
    if any(w.uid != wall.uid and abs(w.z0_m - top) < _NEXT_WALL_M
           and w.storey != wall.storey for w in model.walls):
        return top if high - top < _NEXT_WALL_M else high
    return top + _ROOF_M


def _whole_slabs(model, derived: DerivedDetail, us, zs) -> tuple[float, float]:
    """``zs`` moved off any slab it would cut through: the slab shows whole or not at all."""
    plane = CutPlane(axis=derived.direction, station_m=derived.station)
    low, high = zs
    for solid in model.solids:
        if not is_pour_slab(solid.category):
            continue
        for span in ring_intervals(solid.outline, plane):
            a, b = max(min(span), us[0]), min(max(span), us[1])
            if b - a < _EDGE_M:
                continue
            u = (a + b) / 2.0
            lift = solid.lift_at(*((derived.station, u) if derived.direction == "y"
                                   else (u, derived.station)))
            under, top = solid.z0_m + lift - _EDGE_M, solid.z1_m + lift + _EDGE_M
            if under < low < top:
                low = under if low - under <= _SLAB_MORE_M else top
            if under < high < top:
                high = top if top - high <= _SLAB_MORE_M else under
    return low, high


def _footings(model, derived: DerivedDetail, bottom: float):
    """Low and high ends of each footing the cut crosses whose top is above ``bottom``."""
    plane = CutPlane(axis=derived.direction, station_m=derived.station)
    for solid in model.solids:
        if solid.category == "footing" and solid.z1_m > bottom:
            for span in ring_intervals(solid.outline, plane):
                yield min(span) - _EDGE_M, max(span) + _EDGE_M


def with_twins(model, details: list[DerivedDetail]) -> list[DerivedDetail]:
    """``details`` with ``twin_of`` set on each that repeats an earlier one's drawing. A
    starred detail speaks before a plain one: it is in every set."""
    alike: dict[tuple, list[DerivedDetail]] = {}
    for item in details:
        if item.condition.kind.value not in _ALONE and item.view.crop is not None:
            alike.setdefault(_reads(model, item), []).append(item)
    twin: dict[str, str] = {}
    for group in (g for g in alike.values() if len(g) > 1):
        group.sort(key=lambda d: (not d.transition.stars(d.key), d.key))
        drawn: list[tuple[str, list]] = []
        for item in group:
            rings = _outlines(model, item)
            same = next((key for key, other in drawn if _match(rings, other)), None)
            if same is None:
                drawn.append((item.key, rings))
            else:
                twin[item.key] = same
    return [replace(d, twin_of=twin[d.key]) if d.key in twin else d for d in details]


def _reads(model, item: DerivedDetail) -> tuple:
    """What its labels and notes would say, without cutting anything."""
    from typehaus.emit.draw.detail_annotations import _notes_lines
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.section_keys import _layer_words, _layers

    walls = sorted(condition_walls(model, item.condition), key=lambda w: w.z0_m)
    stacks = tuple(tuple(_layer_words(model, la, "studs", la.thickness.inches)
                         for la in _layers(model, wall.assembly)) for wall in walls)
    roofs = tuple(r.assembly for r in model.roofs if r.tag in item.condition.element_tags)
    marked = [a.tag for a in model.plan.elements_of_kind("DetailAnnotation")
              if a.condition_key == item.key]   # the house wrote on this one
    return (item.condition.kind.value, id(item.transition), stacks, roofs, tuple(marked),
            tuple(_notes_lines(model, item, set())))


def _outlines(model, item: DerivedDetail) -> list[tuple[float, ...]]:
    """Each cut outline's bounds and area, measured outward from the wall's own faces."""
    from typehaus.emit.draw.section import build_section

    shown = print_view(model, item)
    wall = _host_wall(model, item.condition)
    low, high = (v / M_PER_IN for v in
                 wall_u_extent(wall, item.direction, item.station, 0.0))
    base = min(corner.xy_m[1] for corner in shown.view.crop) / M_PER_IN
    outward = faces_high(model, item)
    out = []
    for node in build_section(model, shown.view).nodes:
        if isinstance(node, Polyline) and node.closed and len(node.points) > 2:
            u0, z0, u1, z1 = Polygon(node.points).bounds
            a, b = (u0 - low, u1 - low) if outward else (high - u1, high - u0)
            out.append((a, z0 - base, b, z1 - base, Polygon(node.points).area ** 0.5))
    return sorted(out)


def _match(a: list[tuple[float, ...]], b: list[tuple[float, ...]]) -> bool:
    if len(a) != len(b):
        return False
    left = list(b)
    for ring in a:
        near = next((o for o in left if all(abs(p - q) <= _SAME_IN
                                            for p, q in zip(ring, o, strict=True))), None)
        if near is None:
            return False
        left.remove(near)
    return True
