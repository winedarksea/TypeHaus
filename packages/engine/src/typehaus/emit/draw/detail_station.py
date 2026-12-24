"""Where a wall-junction detail cuts along its wall: clear of openings, onto a floor member.

A stack detail (rim band, stack shelf) is about the floor between two walls, so its cut must
pass a joist or rim of that floor; a cut down a joist bay draws no floor (REPORT §1.17).
"""

from __future__ import annotations

import math

from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.solid_categories import is_pour_slab

# Clearance kept between a wall-junction cut and any opening's framed extent.
_OPENING_CLEAR_M = 0.15
_BAND_TOL_M = 0.05  # matches floor_band_at's straddle tolerance
_MAX_CANDIDATES = 24
_BESIDE_M = 0.30         #: a slab this near a wall's face is poured against it
_AT_GRADE = frozenset({"wall_foundation", "wall_slab", "storey_stack", "stack_width_change"})


def _axis_frame(wall):
    (x0, y0), (x1, y1) = wall.axis
    length = math.hypot(x1 - x0, y1 - y0)
    if length <= 1e-9:
        return 0.0, lambda px, py: 0.0
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    return length, lambda px, py: (px - x0) * ux + (py - y0) * uy


def _clear_limits(model, cond, wall):
    """``(length, lo_ok, hi_ok, blocked)`` along the wall axis for a cut clear of openings."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    (x0, y0), (x1, y1) = wall.axis
    length, along = _axis_frame(wall)
    if length <= 1e-9:
        return 0.0, 0.0, 0.0, []
    walls = [w for w in condition_walls(model, cond) if w.tag != wall.tag]
    tags = {w.tag for w in walls} | {wall.tag}
    span_lo, span_hi = 0.0, length
    for other in walls:
        a, b = (along(*point) for point in other.axis)
        span_lo, span_hi = max(span_lo, min(a, b)), min(span_hi, max(a, b))
    if span_hi - span_lo <= 2 * _OPENING_CLEAR_M:
        span_lo, span_hi = 0.0, length
    blocked: list[tuple[float, float]] = []
    for opening in model.openings:
        host = model.wall(opening.host_wall) if opening.host_wall in tags else None
        if host is None:
            continue
        (hx0, hy0), (hx1, hy1) = host.axis
        h_len = math.hypot(hx1 - hx0, hy1 - hy0)
        if h_len <= 1e-9:
            continue
        hux, huy = (hx1 - hx0) / h_len, (hy1 - hy0) / h_len
        lo = opening.center_along_m - opening.width_m / 2
        hi = opening.center_along_m + opening.width_m / 2
        if opening.pocket_sign > 0:
            hi += opening.pocket_run_m
        elif opening.pocket_sign < 0:
            lo -= opening.pocket_run_m
        ends = [along(hx0 + hux * a, hy0 + huy * a) for a in (lo, hi)]
        blocked.append((min(ends) - _OPENING_CLEAR_M, max(ends) + _OPENING_CLEAR_M))
    for well in model.window_wells:   # its courses would stand in for the soil
        if well.wall_tag in tags:
            ends = [along(*point) for point in well.outer_ring]
            blocked.append((min(ends) - _OPENING_CLEAR_M, max(ends) + _OPENING_CLEAR_M))
    for ring in _dormers_over(model, cond):   # a wall on the roof there is not this eave's
        ends = [along(*point) for point in ring]
        blocked.append((min(ends) - _OPENING_CLEAR_M, max(ends) + _OPENING_CLEAR_M))
    return length, span_lo + _OPENING_CLEAR_M, span_hi - _OPENING_CLEAR_M, blocked


def _with_flatwork(model, cond, wall, blocked) -> list[tuple[float, float]]:
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    _length, along = _axis_frame(wall)
    out = list(blocked)
    for solid in _flatwork_beside(model, cond, [wall, *condition_walls(model, cond)]):
        ends = [along(*point) for point in solid.outline]
        out.append((min(ends) - _OPENING_CLEAR_M, max(ends) + _OPENING_CLEAR_M))
    return out


def _limits(model, cond, wall):
    """:func:`_clear_limits` with the flatwork poured beside the wall blocked too, wherever
    that leaves a station: paving the whole length of a wall is typical of it."""
    length, lo_ok, hi_ok, blocked = _clear_limits(model, cond, wall)
    more = _with_flatwork(model, cond, wall, blocked)
    stops = [lo_ok, hi_ok, *(edge for pair in more for edge in pair)]
    free = any(lo_ok <= at <= hi_ok and not any(lo < at < hi for lo, hi in more) for at in stops)
    return length, lo_ok, hi_ok, more if free else blocked


def _dormers_over(model, cond):
    """The footprint of each dormer roof standing on the roof of an eave condition."""
    if cond.kind.value != "wall_roof":
        return
    for dormer in model.plan.elements_of_kind("Dormer"):
        roof = next((r for r in model.roofs if r.tag == dormer.roof), None)
        if dormer.host_roof in cond.element_tags and roof is not None:
            yield roof.footprint


def _flatwork_beside(model, cond, walls):
    """Each stoop, walk or drive poured outside against the wall: it is at one place along it,
    and the joint there is the door's detail."""
    from shapely.geometry import LineString, Polygon

    from typehaus.resolve.compass import wall_outward_normal

    base = next((w for w in walls if w.is_foundation), None)
    if base is None or cond.kind.value not in _AT_GRADE:
        return
    (x0, y0), (x1, y1) = base.axis
    # The clad wall over it knows its outside; a bare one-layer foundation wall does not.
    clad = next((w for w in walls if not w.is_foundation), base)
    out = wall_outward_normal(clad, model)
    reach = base.thickness_m + _BESIDE_M
    strip = LineString(base.axis).buffer(reach, cap_style="flat")
    for solid in model.solids:
        if not is_pour_slab(solid.category) or solid.z1_m < base.z0_m:
            continue
        shape = Polygon(solid.outline)
        near = shape.intersection(strip)
        if near.is_empty or near.area < 1e-3:
            continue
        middle = near.centroid
        if (middle.x - (x0 + x1) / 2.0) * out[0] + (middle.y - (y0 + y1) / 2.0) * out[1] > 0.0:
            yield solid


def door_flatwork_note(model, derived) -> list[str]:
    """Where a door's cut passes a stoop or drive: the stone bed under it, and that the rest
    of its wall does not have it."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.detail_derive import _condition_opening, _host_wall, detail_keys
    from typehaus.emit.draw.view_index import view_index

    if derived.condition.kind.value != "opening_perimeter":
        return []
    opening = _condition_opening(model, derived.condition)
    host = _host_wall(model, derived.condition)
    if opening is None or host is None or not opening.is_door:
        return []
    length, along = _axis_frame(host)
    for cond, key, _kind in detail_keys(model):
        if cond.kind.value != "wall_foundation" or host.tag not in cond.element_tags:
            continue
        beside = [(sorted((min(ends), max(ends))), solid) for solid in _flatwork_beside(
            model, cond, [host, *condition_walls(model, cond)])
            if (ends := [along(*point) for point in solid.outline])]
        here = [(s, solid) for s, solid in beside if s[0] < opening.center_along_m < s[1]]
        if not here:
            continue
        notes = _bed_note(model, [solid for _s, solid in here])
        there = view_index(model).refs.get(f"detail.{key}")  # a junction may have no detail
        if there and max(s[1] - s[0] for s, _solid in here) < length - 2 * _BESIDE_M:
            notes.append("The concrete outside is at this door only; for the rest of the wall "
                         f"see {there}.")
        return notes
    return []


def _bed_note(model, pours) -> list[str]:
    """One line where a single stone bed lies under all of the concrete at the door."""
    from shapely.geometry import Polygon

    from typehaus.emit.draw.detail_components.stack_dimensions import dim_text
    from typehaus.emit.draw.foundation_schedule import _material_words
    from typehaus.resolve.overlay import union_all

    tags = {f"{pour.tag}:capillary-break" for pour in pours}
    beds = [solid for solid in model.solids if solid.tag in tags]
    if not beds:
        return []
    under = union_all([Polygon(bed.outline) for bed in beds]).buffer(0.001)
    if not all(under.covers(Polygon(pour.outline)) for pour in pours):
        return []
    pour = next(p for p in pours if f"{p.tag}:capillary-break" == beds[0].tag)
    assembly = model.plan.library.resolve_assembly(pour.assembly or "")
    stone = next((la for la in getattr(assembly, "layers", ())
                  if la.name == "capillary-break"), None)
    if stone is None:
        return []
    what = f"all {len(pours)} concrete tiers" if len(pours) > 1 else "the concrete"
    return [f"Under {what} outside: {dim_text(stone.thickness.meters / 0.0254)} of "
            f"{_material_words(model, stone.material_ref).lower()}, compacted."]


def stands_clear(model, cond, wall, at_xy) -> bool:
    """Whether a cut at ``at_xy`` along ``wall`` passes no opening, stoop or window well."""
    _length, along = _axis_frame(wall)
    at = along(*at_xy)
    openings = _clear_limits(model, cond, wall)[3]
    return not any(lo < at < hi for lo, hi in _with_flatwork(model, cond, wall, openings))


def clear_fraction(model, cond, wall) -> float:
    """Axis fraction for a wall-junction cut: inside every named wall, clear of their openings.

    A wall-junction detail (rim, foundation, eave) is about the wall, not a window, and a
    stack is only a stack where both walls exist: a 9' upper wall over a 36' lower one has
    no rim at the lower wall's midpoint. The midpoint stands when it cuts cleanly; otherwise
    the cut slides to the nearest station inside the walls' common span that misses every
    opening on any of them.
    """
    length, lo_ok, hi_ok, blocked = _limits(model, cond, wall)
    if length <= 1e-9:
        return 0.5
    mid = length / 2
    if lo_ok <= mid <= hi_ok and not any(lo < mid < hi for lo, hi in blocked):
        return 0.5  # the midpoint already cuts the junction cleanly
    target = min(max(mid, lo_ok), hi_ok)
    candidates = [a for a in (target, *(edge for pair in blocked for edge in pair))
                  if lo_ok <= a <= hi_ok and not any(lo < a < hi for lo, hi in blocked)]
    return min(candidates, key=lambda a: abs(a - mid), default=target) / length


def is_clear(model, cond, wall) -> bool:
    """Whether :func:`clear_fraction` finds a station that misses everything it should."""
    length, lo_ok, hi_ok, openings = _clear_limits(model, cond, wall)
    blocked = _with_flatwork(model, cond, wall, openings)
    at = clear_fraction(model, cond, wall) * length
    return length > 1e-9 and lo_ok - 1e-6 <= at <= hi_ok + 1e-6 and not any(
        lo + 1e-6 < at < hi - 1e-6 for lo, hi in blocked)


def stack_pair(model, cond):
    """``(lower, upper)`` walls of a stack condition, or ``(None, None)``."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    walls = sorted(condition_walls(model, cond), key=lambda w: w.z0_m)
    if len(walls) < 2 or walls[-1].z0_m <= walls[0].z0_m:
        return None, None
    return walls[0], walls[-1]


def stack_has_floor(model, derived, upper) -> bool:
    """Whether the cut shows the floor between the stacked walls: a floor member is cut and its
    band sits in the crop (what the drawing reads; a band out of frame draws nothing)."""
    from typehaus.emit.draw.detail_components.geometry import floor_band_at

    c0, c1 = derived.view.crop
    band = floor_band_at(model, upper.z0_m, derived.direction, derived.station,
                         (c0.xy_m, c1.xy_m))
    if band is None:
        return False
    z_lo, z_hi = sorted((c0.xy_m[1], c1.xy_m[1]))
    return band[1] >= z_lo and band[0] <= z_hi


def floor_fractions(model, cond, wall, upper, base_t: float) -> list[float]:
    """Axis fractions that land on a joist or rim of the floor under ``upper``, clear of
    openings, nearest the default cut first."""
    from typehaus.emit.draw.detail_components.geometry import _BAND_STRADDLE_TOLERANCE_M

    length, lo_ok, hi_ok, blocked = _limits(model, cond, wall)
    if length <= 1e-9:
        return []
    _length, along = _axis_frame(wall)
    z, mid = upper.z0_m, base_t * length
    found: dict[float, float] = {}
    for floor in model.floors:
        for member in floor.members:
            if member.category not in ("joist", "rim"):
                continue
            low, high = sorted((member.z0_m, member.z1_m))
            if not low - _BAND_STRADDLE_TOLERANCE_M <= z <= high + _BAND_STRADDLE_TOLERANCE_M:
                continue
            ring = member_footprint(member)[0]
            spans = [along(px, py) for px, py in ring]
            a0, a1 = max(min(spans), lo_ok), min(max(spans), hi_ok)
            if a0 > a1:
                continue
            at = (a0 + a1) / 2 if a1 - a0 < 0.1 else min(max(mid, a0 + 0.02), a1 - 0.02)
            if not any(lo < at < hi for lo, hi in blocked):
                found[round(at, 3)] = at
    ordered = sorted(found.values(), key=lambda at: abs(at - mid))
    return [at / length for at in ordered[:_MAX_CANDIDATES]]

