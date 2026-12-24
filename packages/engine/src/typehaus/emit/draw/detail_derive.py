"""Which details exist, and where each one cuts — the derivation half of A-4xx.

One detail is scaffolded per distinct bound condition key: this module decides the cut
plane, direction and extent from the resolved model, and hands ``details.py`` a
:class:`DerivedDetail` to draw. The seam is real — the server's ``/details`` endpoints
need the index and the payload without ever building a scene.
"""

from __future__ import annotations

import hashlib
import math
import weakref
from dataclasses import dataclass

from typehaus.emit.draw.detail_crop import (
    CROP_WINDOWS,
    DEFAULT_WINDOW,
    TRIM_MARGIN_M,
    barrier_top,
    junction_z,
    mid_pan_station,
    trim_reach,
    wall_u_extent,
)
from typehaus.emit.draw.detail_station import (
    clear_fraction,
    floor_fractions,
    is_clear,
    stack_has_floor,
    stack_pair,
)
from typehaus.model.enums import SliceKind
from typehaus.model.patterns import first_match
from typehaus.model.views import Slice
from typehaus.quantities import m, pt
from typehaus.resolve.detail_keys import detail_keys
from typehaus.resolve.model import BoundaryCondition, ResolvedModel


@dataclass(frozen=True)
class DerivedDetail:
    """One scaffolded transition detail: a cut slice + its bound condition/transition."""

    key: str
    condition: BoundaryCondition
    transition: object | None  # model.views.Transition, if a binding matched
    view: Slice
    direction: str
    station: float
    part: str | None = None  # "head" | "sill" on an enlarged child (``enlarged_details``)
    opening_kind: str | None = None  # "window" | "door" where one key holds both
    twin_of: str | None = None  # the key whose drawing this one repeats (``detail_window``)


def _matched_transition(model: ResolvedModel, cond: BoundaryCondition, key: str | None = None):
    """The binding of a detail key, falling back to its condition's own key: a qualified
    opening key (``opening_kind_key``) takes its assembly's transition unless one names it."""
    transitions = model.plan.library.transitions
    return (key and first_match(transitions, key)) or first_match(transitions, cond.key)


def _host_wall(model: ResolvedModel, cond: BoundaryCondition):
    """The wall the condition is about — named directly, or via its opening's host.

    ``opening_perimeter`` conditions carry the *opening's* tag, so the wall has to be
    reached through ``ResolvedOpening.host_wall``; without that hop every opening
    condition silently derived no detail at all.
    """
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    walls = condition_walls(model, cond)
    return walls[0] if walls else None


def _condition_opening(model: ResolvedModel, cond: BoundaryCondition):
    from typehaus.emit.draw.detail_components.geometry import condition_opening

    return condition_opening(model, cond)


#: ``id(model) -> (weakref, signature, details)``. Sheet numbering re-derives the whole set for
#: every detail, callout and schedule row (~0.2 s a call on catlin, 81 calls per print).
_DERIVED_CACHE: dict[int, tuple[weakref.ref, tuple, tuple[DerivedDetail, ...]]] = {}


def _signature(model: ResolvedModel) -> tuple:
    """Cheap staleness guard for a model mutated after a first derive (tests do)."""
    return (id(model.plan), len(model.walls), len(model.solids), len(model.junctions),
            len(model.conditions))


def derive_detail_slices(model: ResolvedModel) -> list[DerivedDetail]:
    """:func:`_derive_detail_slices`, memoized per model object."""
    hit = _DERIVED_CACHE.get(id(model))
    signature = _signature(model)
    if hit is not None and hit[0]() is model and hit[1] == signature:
        return list(hit[2])
    from typehaus.emit.draw.detail_strap import strap_detail
    from typehaus.emit.draw.detail_window import with_twins

    strap = strap_detail(model)
    details = sorted([*with_twins(model, _derive_detail_slices(model)),
                      *([strap] if strap else [])], key=lambda d: d.key)
    key = id(model)
    _DERIVED_CACHE[key] = (weakref.ref(model, lambda _ref: _DERIVED_CACHE.pop(key, None)),
                           signature, tuple(details))
    return details


def _derive_detail_slices(model: ResolvedModel) -> list[DerivedDetail]:
    """One derived DETAIL slice per distinct bound condition key (skip authored-claimed keys).

    The cut plane runs perpendicular to the host wall at its midpoint, slid clear of any
    opening (``clear_fraction``); the crop is a junction
    z-window × u-window sized to the junction kind.
    """
    claimed = {
        s.condition_key for s in model.plan.elements_of_kind("Slice")
        if getattr(s, "condition_key", None)
    }
    out: list[DerivedDetail] = []
    seen: set[str] = set()
    # A wall under an abutting roof has lost its siding there: any whole wall speaks first.
    covered = {a.wall for a in model.wall_abutments}
    keyed = sorted(detail_keys(model), key=lambda k: _touches(model, k[0], covered))
    for cond, key, opening_kind in keyed:
        if key in seen or key in claimed:
            continue
        tr = _matched_transition(model, cond, key)
        if tr is None:
            continue  # unbound conditions are the coverage check's concern, not a detail
        if getattr(tr, "suppress", False):
            seen.add(key)
            continue  # bound-but-suppressed: covered for integrity, no sheet derives
        wall = _host_wall(model, cond)
        if wall is None:
            # roof_ridge conditions carry a roof and a beam, never a wall — the cut frame
            # comes from the ridge member instead.
            if cond.kind.value == "roof_ridge":
                derived = _build_ridge_derived(model, cond, tr)
                if derived is not None:
                    seen.add(key)
                    out.append(derived)
            continue
        seen.add(key)
        if cond.kind.value in _STACK_KINDS:
            derived = _stack_detail(model, key, [c for c, k, _ in keyed if k == key])
        else:
            if cond.kind.value != "opening_perimeter":
                cond, tr, wall = _clear_condition(model, key, keyed) or (cond, tr, wall)
            derived = _build_derived(model, cond, tr, wall, key, opening_kind)
        if derived is not None:
            out.append(derived)
    out.sort(key=lambda d: d.key)
    return out


def _clear_condition(model, key: str, keyed):
    """The first condition of ``key`` whose wall has a station clear of what is not typical."""
    for cond, other, _kind in keyed:
        if other != key:
            continue
        tr, wall = _matched_transition(model, cond, key), _host_wall(model, cond)
        if tr is not None and wall is not None and is_clear(model, cond, wall):
            return cond, tr, wall
    return None


def _touches(model, cond, walls: set[str]) -> bool:
    host = _host_wall(model, cond) if walls else None
    return bool(walls.intersection(cond.element_tags)) or (host is not None and host.tag in walls)


_STACK_KINDS = frozenset({"storey_stack", "stack_width_change"})


def _stack_detail(model, key: str, conds) -> DerivedDetail | None:
    """The stack detail of ``key``, cut where a floor member of the floor between the walls
    is cut (REPORT §1.17): the default station first, then joist/rim lines, then the key's
    other conditions. A rim band with no floor in frame at any station (stacking pairs walls
    across storeys that carry no wall on the line, or the floor is open at a stair well)
    derives no detail; a stack shelf (width change) keeps its default cut, since the step
    in the wall is its subject."""
    fallback = None
    for cond in conds:
        tr = _matched_transition(model, cond, key)
        wall = _host_wall(model, cond)
        lower, upper = stack_pair(model, cond)
        if tr is None or wall is None or upper is None:
            continue
        derived = _build_derived(model, cond, tr, wall, key)
        if derived is None:
            continue
        if stack_has_floor(model, derived, upper):
            return derived
        base_t = clear_fraction(model, cond, wall)
        for t in floor_fractions(model, cond, wall, upper, base_t):
            moved = _build_derived(model, cond, tr, wall, key, t_override=t)
            if moved is not None and stack_has_floor(model, moved, upper):
                return moved
        fallback = fallback or derived
    return fallback if conds[0].kind.value == "stack_width_change" else None


def _build_derived(model, cond, tr, wall, key: str, opening_kind: str | None = None,
                   t_override: float | None = None) -> DerivedDetail | None:
    (x0, y0), (x1, y1) = wall.axis
    opening = (_condition_opening(model, cond)
               if cond.kind.value == "opening_perimeter" else None)
    if opening is not None:
        # Cut through the opening, not the wall midpoint: the head and sill this detail is
        # about only exist in the plane that actually crosses the opening.
        length = math.hypot(x1 - x0, y1 - y0)
        t = opening.center_along_m / length if length > 1e-9 else 0.5
        mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    else:
        t = t_override if t_override is not None else clear_fraction(model, cond, wall)
        mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    if dx >= dy:
        # wall runs along x → cut perpendicular is a plane at x=const (u = world y).
        direction, station, center_u = "y", mx, my
    else:
        direction, station, center_u = "x", my, mx

    below, above, inboard, outboard = CROP_WINDOWS.get(cond.kind.value, DEFAULT_WINDOW)
    if opening is not None:
        # The z-window holds the whole opening: below measures off the sill, above off the
        # head, so a full-height door and a high awning window both crop to their subject.
        sill_z = wall.base_ref_z_m + opening.sill_m
        z0, z1 = sill_z - below, sill_z + opening.height_m + above
    else:
        plane_z = junction_z(model, cond, wall)
        z0, z1 = plane_z - below, plane_z + above

    # Measure the margins off the wall's real faces, not its axis: a wall aligned on its
    # sheathing plane is nowhere near centred on its axis, so an axis-centred window leaves
    # a wide empty band on one side and clips the drawing on the other.
    u_lo, u_hi = wall_u_extent(wall, direction, station, center_u)
    if cond.kind.value == "wall_roof":
        station = mid_pan_station(model, cond, direction, station, u_lo, u_hi)
        plane_z = junction_z(model, cond, wall, direction, station)
        z0, z1 = plane_z - below, plane_z + above
        # Hold the roof's eave trim (fascia, soffit, drip edge, gutter) whole: an overhung
        # eave reaches well past a fixed margin, and a crop through the fascia hides it.
        reach_lo, reach_hi = trim_reach(model, cond, direction, station, u_lo, u_hi)
        outboard = max(outboard, reach_hi - u_hi + TRIM_MARGIN_M)
        inboard = max(inboard, u_lo - reach_lo + TRIM_MARGIN_M)
        if (top := barrier_top(model, cond, direction, station, u_lo, u_hi)) is not None:
            z1 = max(z1, top + 2.0 * TRIM_MARGIN_M)
    view = Slice(
        uid="", tag=f"D-{_key_slug(key)}", kind=SliceKind.DETAIL,
        title=(tr.title or tr.tag if tr is not None else key),
        cut_origin=pt(m(station if direction == "y" else center_u),
                      m(center_u if direction == "y" else station)),
        cut_direction=direction,
        crop=(pt(m(u_lo - inboard), m(z0)), pt(m(u_hi + outboard), m(z1))),
    )
    return DerivedDetail(key=key, condition=cond, transition=tr, view=view,
                         direction=direction, station=station, opening_kind=opening_kind)


def _build_ridge_derived(model, cond, tr) -> DerivedDetail | None:
    """A ridge detail cut perpendicular to the ridge member at its midpoint.

    The frame comes from the resolved ridge-beam member (falling back to the roof's own
    ridge line), and the crop is a symmetric window about the ridge line at the ridge
    elevation — there are no wall faces to measure margins from.
    """
    from typehaus.emit.draw.detail_components.ridge import ridge_beam_member

    roof = next((r for r in model.roofs if r.tag in cond.element_tags), None)
    if roof is None:
        return None
    member = ridge_beam_member(roof)
    if member is not None:
        (x0, y0), (x1, y1) = member.p0, member.p1
    else:
        xs = [p[0] for p in roof.footprint]
        ys = [p[1] for p in roof.footprint]
        if roof.ridge_direction == "x":
            (x0, y0), (x1, y1) = ((min(xs), (min(ys) + max(ys)) / 2.0),
                                  (max(xs), (min(ys) + max(ys)) / 2.0))
        else:
            (x0, y0), (x1, y1) = (((min(xs) + max(xs)) / 2.0, min(ys)),
                                  ((min(xs) + max(xs)) / 2.0, max(ys)))
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    if dx >= dy:
        direction, station, center_u = "y", mx, my
    else:
        direction, station, center_u = "x", my, mx
    below, above, inboard, outboard = CROP_WINDOWS.get("roof_ridge", DEFAULT_WINDOW)
    ridge_z = roof.ridge_z_m
    view = Slice(
        uid="", tag=f"D-{_key_slug(cond.key)}", kind=SliceKind.DETAIL,
        title=(tr.title or tr.tag if tr is not None else cond.key),
        cut_origin=pt(m(station if direction == "y" else center_u),
                      m(center_u if direction == "y" else station)),
        cut_direction=direction,
        crop=(pt(m(center_u - inboard), m(ridge_z - below)),
              pt(m(center_u + outboard), m(ridge_z + above))),
    )
    return DerivedDetail(key=cond.key, condition=cond, transition=tr, view=view,
                         direction=direction, station=station)


def _key_slug(key: str) -> str:
    slug = key.replace(":", "-").replace("|", "-").replace("*", "x")
    if len(slug) <= 40:
        return slug
    # Two long keys can share their first 40 characters (the PORCH_RAILING pair did),
    # and a shared slug means one render filename silently overwriting the other.
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:6]
    return f"{slug[:33]}-{digest}"


def detail_index(model: ResolvedModel) -> list[dict]:
    """Pure-data index of scaffolded details (server ``/details`` + Pyodide, offline-safe)."""
    out = []
    for d in derive_detail_slices(model):
        tr = d.transition
        authored = any(
            getattr(a, "condition_key", None) == d.key
            for a in model.plan.elements_of_kind("DetailAnnotation")
        )
        out.append({
            "key": d.key,
            "kind": d.condition.kind.value,
            "title": d.view.title or d.key,
            "transition": tr.tag if tr is not None else None,
            "overlay": getattr(tr, "overlay", None) if tr is not None else None,
            "elements": list(d.condition.element_tags),
            "state": "authored" if authored else "seed",
            # ``star`` is the effective, per-condition answer the UI toggles and the
            # primary export filters on; ``transition_star`` plus the two override lists
            # are the raw authored state, so the navigator can tell "starred because the
            # pattern is" from "starred by an override on this key alone".
            "star": bool(tr.stars(d.key)) if tr is not None else False,
            "transition_star": bool(getattr(tr, "star", False)) if tr is not None else False,
            "starred_conditions": list(getattr(tr, "starred_conditions", ()))
                                  if tr is not None else [],
            "unstarred_conditions": list(getattr(tr, "unstarred_conditions", ()))
                                    if tr is not None else [],
        })
    return out
