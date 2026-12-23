"""A-301's detail callouts: a bubble for every starred detail this cut shows (D2-003)."""

from __future__ import annotations

import logging
import math
from functools import partial

from shapely.geometry import Point

from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Polyline
from typehaus.emit.draw.section_place import ClearPaper, leader
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_slice import CutPlane
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

_RING_IN = 0.16           #: the dashed ring round a junction, paper inches
_REACH_IN = 1.6           #: how far off its bubble may stand


def _detail_callouts(model: ResolvedModel, paper: ClearPaper, plane: CutPlane, scale: float,
                     middle_u: float, crop=None) -> list:
    """A split circle on clear paper for every detail this cut passes through, led to a small
    dashed ring round the junction it draws.

    The condition's own wall is ringed when the detail's cut is perpendicular and crosses it,
    else a wall of the same condition (storey + assembly pair) standing on one line of the
    cut. Anything else points at nothing (D2-003).
    """
    from typehaus.emit.draw.callouts import (
        CALLOUT_LAYER,
        bubble_radius_in,
        callout_nodes,
        detail_view_id,
    )
    from typehaus.emit.draw.view_index import view_index

    index = view_index(model)
    ring_r = paper.inches(_RING_IN)
    out: list = []
    for derived, anchor in callout_anchors(model, plane, crop):
        ref = index.ref(detail_view_id(derived))
        assert ref is not None  # callout_anchors placed it
        radius = bubble_radius_in(scale, ref.sheet)
        side = -1.0 if anchor[0] < middle_u else 1.0
        at = paper.either(partial(_bubble_spot, paper, anchor, side, radius, ring_r))
        if at is None:
            report(_LOG, "lost", f"detail callout {ref}", "no clear paper",
                   "no clear paper for the %s callout", ref, box=(*anchor, *anchor))
            continue
        paper.take(Point(at).buffer(radius))
        line = leader(anchor, at, radius)
        share = 1.0 - ring_r / line.length
        rim = line.interpolate(share, normalized=True)
        paper.take_line(line)
        out.append(Polyline(points=_circle(anchor, ring_r), layer=CALLOUT_LAYER, closed=True,
                            lineweight=LIGHT, linetype="HIDDEN"))
        out.append(Polyline(points=(line.coords[0], (rim.x, rim.y)), layer=CALLOUT_LAYER,
                            lineweight=REFERENCE))
        out.extend(callout_nodes(at, ref.bubble, ref.sheet, scale))
    return out


def _bubble_spot(paper: ClearPaper, anchor, side: float, radius: float, ring_r: float):
    return next((spot for reach in (1.0, 2.0) if (spot := paper.beside(
        anchor, radius + paper.inches(0.05), paper.inches(reach * _REACH_IN),
        prefer=(side, 0.0), near=ring_r + radius + paper.inches(0.12))) is not None), None)


def _circle(at: tuple[float, float], radius: float, sides: int = 24) -> tuple:
    return tuple((at[0] + radius * math.cos(2 * math.pi * i / sides),
                  at[1] + radius * math.sin(2 * math.pi * i / sides)) for i in range(sides))


def callout_anchors(model: ResolvedModel, plane: CutPlane, crop=None) -> list:
    """``(DerivedDetail, (u, z))`` for every callout a section at ``plane`` places."""
    from typehaus.emit.draw.callouts import detail_view_id
    from typehaus.emit.draw.details import derive_detail_slices
    from typehaus.emit.draw.view_index import view_index

    index = view_index(model)
    placed: list[tuple[float, float]] = []
    out: list = []
    for derived in derive_detail_slices(model):
        # Star is the curation the house has already done — the details a builder actually
        # opens. Bubbling all 76 would put more callouts on the section than section.
        if derived.transition is None or not derived.transition.stars(derived.key) \
                or index.ref(detail_view_id(derived)) is None:
            continue
        anchor = _condition_point(model, derived, plane)
        if anchor is None or _too_close(anchor, placed):
            continue
        # A bubble points AT a condition, so one outside the crop points at nothing: on
        # catlin's fireplace cut four of them stood in open sheet twenty feet west of the
        # only thing the drawing shows.
        if crop is not None:
            (cu0, cz0), (cu1, cz1) = crop
            if not (cu0 / M_PER_IN <= anchor[0] <= cu1 / M_PER_IN
                    and cz0 / M_PER_IN <= anchor[1] <= cz1 / M_PER_IN):
                continue
        placed.append(anchor)
        out.append((derived, anchor))
    return out


def called_from(model: ResolvedModel) -> dict[str, str]:
    """``detail view id -> every printed foundation plan and section with a bubble to it, and
    the schedule whose rows cite it``."""
    from typehaus.emit.draw.callouts import detail_view_id
    from typehaus.emit.draw.foundation_labels import cut_wall, foundation_detail_refs
    from typehaus.emit.draw.foundation_views import view_at
    from typehaus.emit.draw.section import center_section_view, section_plane
    from typehaus.emit.draw.view_index import view_index

    index = view_index(model)
    views = [("section.center", center_section_view(model))]
    views += [(f"section.{item.tag}", item) for item in model.plan.elements_of_kind("Slice")
              if item.kind.value == "section"]
    found: dict[str, dict[str, None]] = {}
    for view_id, view in views:
        sheet = index.cite(view_id)
        if not sheet:
            continue
        crop = (view.crop[0].xy_m, view.crop[1].xy_m) if view.crop is not None else None
        for derived, _anchor in callout_anchors(model, section_plane(view), crop):
            found.setdefault(detail_view_id(derived), {})[sheet] = None
    for view_id, _ref, tags in foundation_detail_refs(model):
        wall = cut_wall(model, tags)
        if wall is not None:
            y = (wall.axis[0][1] + wall.axis[1][1]) / 2.0
            if sheet := index.cite(view_at(model, y)):
                found.setdefault(view_id, {})[sheet] = None
    for view_id, sheet in _cited_by_schedules(model, index):
        found.setdefault(view_id, {})[sheet] = None
    order = [str(ref) for ref in index.refs.values()]
    return {view_id: ", ".join(sorted(sheets, key=order.index))
            for view_id, sheets in found.items()}


def _cited_by_schedules(model: ResolvedModel, index) -> set[tuple[str, str]]:
    """``(detail view id, sheet)`` for the door and window rows: a door's cites its section,
    a window's the head and sill too."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.opening_facts import detail_refs

    refs, marks = detail_refs(model), opening_type_marks(model)
    views = {str(ref): view_id for view_id, ref in index.refs.items()}
    out = set()
    for opening in model.openings:
        cited = refs.get(opening.tag)
        door = opening.is_door
        sheet = index.cite("schedule.doors" if door else "schedule.windows")
        if cited is None or not sheet or not marks.get(opening.tag):
            continue
        for text in (cited.section,) if door else (cited.section, cited.head, cited.sill):
            if text in views:
                out.add((views[text], sheet))
    return out


def _condition_point(model: ResolvedModel, derived, plane: CutPlane):
    """Where this detail's condition lands in the section's own frame, or ``None``.

    The section's in-plane coordinate is world **y** for an ``x`` cut, and the derived
    detail's ``station`` is a coordinate on ITS cut axis — which, for a perpendicular
    detail, is exactly that y. The elevation comes from the walls the condition names.
    """
    from typehaus.emit.draw.detail_components.geometry import condition_walls

    named = condition_walls(model, derived.condition)
    # A detail cut parallel to this section has a station on the section's own depth axis,
    # so it is located only through a wall of its condition that this cut shows.
    walls = ([w for w in named if _crosses(w, plane)]
             if derived.direction != plane.axis else [])
    u = derived.station
    if not walls and derived.condition.kind.value == "opening_perimeter":
        return None  # an opening detail points at its opening, which this cut misses
    if not walls:
        # The detail was derived at a wall off this cut (D2-003: garage bubbles in the living
        # room). Point at a wall OF THE SAME CONDITION that the cut does show, or at nothing.
        kinds = {(w.storey, w.assembly) for w in named}
        walls = [w for w in model.walls
                 if (w.storey, w.assembly) in kinds and _crosses(w, plane)
                 and abs(w.axis[0][plane.u_index] - w.axis[1][plane.u_index]) < 0.05]
        if derived.condition.kind.value == "wall_roof":
            # An eave and a gable end share an assembly pair but not a joint: a stand-in
            # must meet the roof as the detail's own wall does.
            walls = [w for w in walls if any(_parallel(w, other) for other in named)]
        # Every wall of the condition must stand on one line of the cut, or it is another one.
        lines: dict[float, set] = {}
        for w in walls:
            lines.setdefault(round(w.axis[0][plane.u_index], 1), set()).add((w.storey, w.assembly))
        hit = next((line for line, got in sorted(lines.items()) if got == kinds), None)
        if hit is None:
            return None
        walls = [w for w in walls if round(w.axis[0][plane.u_index], 1) == hit]
        u = walls[0].axis[0][plane.u_index]
    tops = [w.top_z1_m if w.top_z1_m is not None else w.z1_m for w in walls]
    # A stacked junction is at the LOWER wall's top; an eave at the wall's own top.
    pick = max if derived.condition.kind.value in ("wall_roof", "opening_perimeter") else min
    return (u / M_PER_IN, pick(tops) / M_PER_IN)


def _parallel(wall, other) -> bool:
    (ax, ay), (bx, by) = wall.axis
    (cx, cy), (dx, dy) = other.axis
    run, across = (bx - ax, by - ay), (dx - cx, dy - cy)
    return abs(run[0] * across[1] - run[1] * across[0]) < \
        0.1 * math.hypot(*run) * math.hypot(*across)


def _crosses(wall, plane: CutPlane) -> bool:
    """Whether the wall's footprint spans the cut station (to half its depth)."""
    i = plane.perp_index
    (a, b) = wall.axis
    pad = wall.thickness_m / 2.0 + 0.01
    return min(a[i], b[i]) - pad <= plane.station_m <= max(a[i], b[i]) + pad


#: Two callouts closer than this (model inches) would overprint each other's bubble.
_CALLOUT_MIN_GAP_IN = 30.0


def _too_close(point, placed) -> bool:
    return any(abs(point[0] - p[0]) < _CALLOUT_MIN_GAP_IN
               and abs(point[1] - p[1]) < _CALLOUT_MIN_GAP_IN for p in placed)
