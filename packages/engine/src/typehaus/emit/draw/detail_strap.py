"""A cast-in hold-down strap: drawn heavy wherever a detail cuts one, and one typical detail
of a strap that passes a floor on its way up to the studs.

Every height is the placed strap's (``ResolvedModel.embedded_straps``): the top of the pour,
the first stud a nail can reach, the strap's own ends.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable, Sequence

from shapely.geometry import Point, Polygon

from typehaus.emit.draw.detail_components.stack_dimensions import dim, dim_text
from typehaus.emit.draw.lineweights import LADDER
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline
from typehaus.hardware.esr2920 import STANDARD_CLEAR_SPAN_IN
from typehaus.quantities import M_PER_IN, m, pt
from typehaus.resolve.compass import wall_outward_normal
from typehaus.resolve.connector_geometry.embedded_straps import EmbeddedStrap, first_stud_z_m
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.strap_studs import STRAP_WIDE_M
from typehaus.resolve.model import ResolvedModel

KEY = "strap_at_floor"           #: the detail's key: its view id is ``detail.strap_at_floor``
TITLE = "Hold-down strap past a floor, typical"
_TOL_IN = 1.0 / 16.0
_PEN = LADDER[-1]                #: over the cut outline it stands against
_MARGIN_M = 0.10                 #: paper past either end of the strap
_IN_M, _OUT_M = 0.42, 0.30       #: the floor shown inside the wall, the ground outside


def clear_m(model: ResolvedModel, strap: EmbeddedStrap) -> tuple[float, float] | None:
    """``(top of concrete, first stud)``: the length the strap crosses with nothing to nail."""
    wall = model.wall(strap.framed_tag) if strap.framed_tag else None
    first = first_stud_z_m(wall, strap.leaf_xy) if wall is not None else None
    core = model.wall(strap.core_tag)
    return (core.z1_m, first) if core is not None and first is not None else None


def passes_floor(model: ResolvedModel, strap: EmbeddedStrap) -> bool:
    """Whether more than a sill plate stands between the concrete and the first stud."""
    clear = clear_m(model, strap)
    return clear is not None and (
        clear[1] - clear[0]) / M_PER_IN > STANDARD_CLEAR_SPAN_IN + _TOL_IN


def ends_m(model: ResolvedModel, strap: EmbeddedStrap) -> tuple[float, float]:
    """The strap's low and high ends, off its solid."""
    solid = next(s for s in model.solids if s.uid == strap.uid)
    return strap.line_z_m - strap.embedment_in * M_PER_IN, solid.z1_m


def strap_detail(model: ResolvedModel):
    """The one detail of a strap past a floor, or None in a house without one: cut through a
    strap in the commonest build-up, off any slab or opening beside the wall."""
    from typehaus.emit.draw.detail_crop import wall_u_extent
    from typehaus.emit.draw.detail_derive import DerivedDetail
    from typehaus.emit.draw.detail_station import stands_clear
    from typehaus.model.enums import SliceKind
    from typehaus.model.views import Slice
    from typehaus.resolve.detail_keys import detail_keys

    joints = {frozenset(c.element_tags): c for c, _key, _kind in detail_keys(model)
              if c.kind.value == "wall_foundation"}
    found = [(s, joint) for s in model.embedded_straps if passes_floor(model, s)
             and (joint := joints.get(frozenset((s.core_tag, s.framed_tag)))) is not None]
    if not found:
        return None
    count = Counter(joint.key for _s, joint in found)
    strap, joint = min(found, key=lambda f: (   # a cut draws no derived hardware
        -count[f[1].key], f[0].derived,
        not stands_clear(model, f[1], model.wall(f[0].framed_tag), f[0].leaf_xy), f[0].tag))
    wall = model.wall(strap.framed_tag)
    (x0, y0), (x1, y1) = wall.axis
    direction = "y" if abs(x1 - x0) >= abs(y1 - y0) else "x"
    station, across = strap.leaf_xy if direction == "y" else strap.leaf_xy[::-1]
    station = _on_a_stud(wall, 0 if direction == "y" else 1, station)
    low, high = wall_u_extent(wall, direction, station, across)
    outward = wall_outward_normal(wall, model)[1 if direction == "y" else 0]
    west, east = (_IN_M, _OUT_M) if outward > 0 else (_OUT_M, _IN_M)
    foot, top = ends_m(model, strap)
    view = Slice(uid="", tag="D-strap-at-floor", kind=SliceKind.DETAIL, title=TITLE,
                 cut_origin=pt(m(station), m(across)) if direction == "y" else pt(
                     m(across), m(station)),
                 cut_direction=direction,
                 crop=(pt(m(low - west), m(foot - _MARGIN_M)),
                       pt(m(high + east), m(top + _MARGIN_M))))
    return DerivedDetail(key=KEY, condition=joint, transition=None, view=view,
                         direction=direction, station=station)


def _on_a_stud(wall, axis: int, at: float) -> float:
    """``at`` moved within the strap's own width onto a stud it is nailed to."""
    half = STRAP_WIDE_M / 2.0
    laps = [(max(min(spans), at - half), min(max(spans), at + half)) for member in wall.members
            if member.category in ("stud", "king", "corner", "jack")
            for spans in ([p[axis] for p in member_footprint(member)[0]],)]
    laps = [(a, b) for a, b in laps if b - a > 0.2 * M_PER_IN]
    return min(((a + b) / 2.0 for a, b in laps), key=lambda u: abs(u - at), default=at)


def shown(model: ResolvedModel, derived) -> list[EmbeddedStrap]:
    """The straps the cut of ``derived`` passes through."""
    at = 0 if derived.direction == "y" else 1
    (a, b) = (corner.xy_m for corner in derived.view.crop)
    span = sorted((a[0], b[0]))
    return [s for s in model.embedded_straps
            if abs(s.leaf_xy[at] - derived.station) < STRAP_WIDE_M / 2.0
            and span[0] <= s.leaf_xy[1 - at] <= span[1]]


def strap_strings(model: ResolvedModel, derived, crop, per: float) -> list[IRNode]:
    """What the strap crosses bare and the length of it nailed, beside the wall's room face."""
    from typehaus.emit.draw.detail_components.geometry import condition_walls
    from typehaus.emit.draw.detail_crop import wall_u_extent

    out: list[IRNode] = []
    z_low, z_high = (z / M_PER_IN for z in sorted((crop[0][1], crop[1][1])))
    for strap in shown(model, derived)[:1]:
        clear = clear_m(model, strap)
        wall = model.wall(strap.framed_tag) if strap.framed_tag else None
        if clear is None or wall is None or wall not in condition_walls(model, derived.condition):
            continue
        leaf = strap.leaf_xy[1 if derived.direction == "y" else 0]
        low, high = wall_u_extent(wall, derived.direction, derived.station, leaf)
        side = 1.0 if leaf > (low + high) / 2.0 else -1.0
        u = (high if side > 0 else low) / M_PER_IN + side * 0.35 * per
        foot, top = (z / M_PER_IN for z in ends_m(model, strap))
        pour, first = (z / M_PER_IN for z in clear)
        whole = top <= z_high + 0.01
        rows = [(first, min(top, z_high), "nailed" if whole else "")]
        if passes_floor(model, strap):
            rows.append((pour, first, "clear"))
        if foot >= z_low:
            rows.append((foot, pour, "cast in"))
        out += [dim((u, a), (u, b), 0.0, f"{dim_text(b - a)} {what}".strip())
                for a, b, what in rows if b - a > 1.0 and what]
    return out


def strap_words(model: ResolvedModel, strap: EmbeddedStrap) -> str:
    """How the strap meets the wood, as its label goes on to say it."""
    from typehaus.hardware.catalog import allowable_for_model

    wall = model.wall(strap.framed_tag) if strap.framed_tag else None
    face = "room" if wall is not None and _room_face(model, wall, strap) else "outside"
    load = allowable_for_model(strap.part, model.plan)
    nails = _nails(load.fasteners) if load is not None else ""
    return f"up the {face} face of the studs" + (
        f", {nails} above the bottom plate" if nails else "")


def _nails(fasteners: str) -> str:
    """``30 - 16d sinker nails into a double 2x ...`` as ``30 16d sinker nails``."""
    found = re.match(r"(\d+)\s*-\s*(16d sinker nails|10d nails|0\.\d+ x [\d\-/ ]+ in nails)",
                     fasteners)
    return f"{found[1]} {found[2]}" if found else ""


def _room_face(model: ResolvedModel, wall, strap: EmbeddedStrap) -> bool:
    normal = wall_outward_normal(wall, model)
    core = next((la.polygon for la in wall.layers if la.function == "structure" and la.polygon),
                None)
    if core is None:
        return True
    middle = Polygon(core).centroid
    return (strap.leaf_xy[0] - middle.x) * normal[0] + (strap.leaf_xy[1] - middle.y) * normal[1] < 0


def strap_notes(model: ResolvedModel, derived) -> list[str]:
    """What the floor and the nailing need where the strap goes by, off the placed parts."""
    strap = next(iter(shown(model, derived)), None)
    if strap is None:
        return []
    sheet = any(floor.deck_outline and Polygon(floor.deck_outline).covers(Point(strap.leaf_xy))
                and strap.line_z_m < floor.deck_z0_m < ends_m(model, strap)[1]
                for floor in model.floors)
    marks = sum(1 for s in model.embedded_straps if passes_floor(model, s))
    lines = [f"Typical of {marks} straps. The wall and the footing differ from place to place."
             if marks > 1 else ""]
    if sheet:
        lines.append("The strap passes through the subfloor: slot the sheet for it.")
    return [line for line in lines if line]


def heavy(model: ResolvedModel, nodes: Iterable[IRNode]) -> tuple[list[IRNode], list[IRNode]]:
    """``(nodes without the straps, each cut strap solid and heavy)``: at a tenth of an inch
    thick, a strap in outline reads as the edge of the board it stands against."""
    tags = {s.tag for s in model.embedded_straps}
    kept: list[IRNode] = []
    rings: list[Sequence] = []
    for node in nodes:
        if isinstance(node, Polyline) and node.closed and node.tag in tags:
            rings.append(node.points)
        else:
            kept.append(node)
    drawn = {tuple(ring) for ring in rings}
    kept = [n for n in kept if not (isinstance(n, Hatch) and tuple(n.boundary) in drawn)]
    return kept, [Polyline(points=_midline(ring), layer="S-FRAM", lineweight=_PEN,
                           tag="hold-down-strap") for ring in rings]


def _midline(ring: Sequence) -> tuple:
    """The long way down the middle of a thin leg of the strap."""
    a, b, c, d = Polygon(ring).minimum_rotated_rectangle.exterior.coords[:4]
    if math.dist(a, b) > math.dist(b, c):
        a, b, c, d = b, c, d, a
    return (((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0), ((c[0] + d[0]) / 2.0, (c[1] + d[1]) / 2.0))
