"""Whether the framing drawn puts wood behind the whole width of a cast-in hold-down strap: the
strap is cast before the wall stands, so a stud beside it cannot be moved to it later."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.detail_strap import STRAP_WIDE_M
from typehaus.emit.draw.open_items import OpenItem
from typehaus.hardware.catalog import allowable_for_model
from typehaus.quantities import M_PER_IN
from typehaus.resolve.connector_geometry.embedded_straps import EmbeddedStrap
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import HoldDown

_ROW = "bracing.strap_studs"
_UPRIGHTS = frozenset({"stud", "king", "corner", "jack"})
_REACH_M = 1.0 * M_PER_IN       #: either way from the strap's own face, to the wood it lies on
_TOL_M = 0.125 * M_PER_IN
_NEEDS = "double 2x"            #: the catalog's words for the member such a strap nails to


def strap_stud_items(model: ResolvedModel, holds: Sequence[HoldDown]) -> list[OpenItem]:
    """One item a strap, in one row: a floor's own straps never stand for another floor's."""
    straps = {strap.tag: strap for strap in model.embedded_straps}
    short = [hold.mark for hold in holds if (strap := straps.get(hold.tag)) is not None
             and _needs_double(strap.part) and (wood := backed_m(model, strap)) is not None
             and wood < STRAP_WIDE_M - _TOL_M]
    wide = f"{STRAP_WIDE_M / M_PER_IN:.0f}\""
    return [OpenItem(
        f"Hold-down strap {mark}: the studs drawn do not back the full {wide} width. It nails into "
        "a double 2x. Add studs there, or move the strap, before it is cast.",
        "Designer, before the pour", key=f"{_ROW}:{mark}", row=_ROW, names=(mark,),
        whole=f"Hold-down straps {{}}: the studs drawn do not back the full {wide} width. Each "
        "nails into a double 2x. Add studs there, or move the strap, before it is cast.")
        for mark in short]


def _needs_double(part: str) -> bool:
    load = allowable_for_model(part)
    return load is not None and _NEEDS in load.fasteners


def backed_m(model: ResolvedModel, strap: EmbeddedStrap) -> float | None:
    """How much of the strap's width has a stud behind it, its own wall's or a corner's other
    one; ``None`` for no framed wall."""
    wall = model.wall(strap.framed_tag) if strap.framed_tag else None
    if wall is None or not wall.members:
        return None
    (x0, y0), (x1, y1) = wall.axis
    length = LineString(wall.axis).length
    u, (x, y) = ((x1 - x0) / length, (y1 - y0) / length), strap.leaf_xy
    half = STRAP_WIDE_M / 2.0
    band = LineString([(x - u[0] * half, y - u[1] * half), (x + u[0] * half, y + u[1] * half)]
                      ).buffer(_REACH_M, cap_style="flat")
    wood = [Polygon(member_footprint(member)[0]) for other in model.walls
            if other.storey == wall.storey for member in other.members
            if member.category in _UPRIGHTS]
    spans = [LineString([(min(at), 0.0), (max(at), 0.0)]) for shape in wood
             if not (hit := shape.intersection(band)).is_empty and hit.area > 0
             for at in [[(px - x) * u[0] + (py - y) * u[1] for px, py in hit.exterior.coords]]]
    return union_all(spans).length
