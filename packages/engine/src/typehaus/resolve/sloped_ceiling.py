"""The ceiling plane of a ``FollowRoof`` room, for run and headroom checks.

A room whose ceiling follows its roof has no flat plane; its finished ceiling is the roof
structure's underside less the lining hung on it. A gable folds at the ridge, so a segment
crossing it is cut there and each half meets a plane that is linear along it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.findings import Finding, element_error
from typehaus.model.refs import FollowRoof
from typehaus.resolve.ceiling_over import room_roof_over
from typehaus.resolve.coatings import layer_depth_m
from typehaus.resolve.model import ResolvedCeiling, ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_geometry import (
    MIN_COUNTABLE_HEAD_M,
    roof_headroom_region,
    roof_height_at,
    roof_ridge_coordinate,
    roof_slope_coordinate,
    roof_slope_factor,
    roof_structure_depth_m,
    roof_underside_depth_m,
)

#: ``(start xy, z at start, z at end, segment, plane at start, plane at end)``
Piece = tuple[tuple[float, float], float, float, LineString, float, float]


@dataclass(frozen=True)
class SlopedPlane:
    """A finished ceiling that follows ``roof``: its plane sits ``drop_m`` under the deck."""

    roof: ResolvedRoof
    drop_m: float

    def z_at(self, point: tuple[float, float]) -> float:
        return roof_height_at(self.roof, point) - self.drop_m

    def standing_part(self, outline: Polygon, floor_m: float) -> Any:
        """``outline`` where the finished ceiling clears R304.3's 5'-0" over the floor.

        The line ``room_head_limited_area_m2`` uses for area; the check names, rather than
        grades, a run under the rake beyond it.
        """
        region = roof_headroom_region(self.roof, floor_m, MIN_COUNTABLE_HEAD_M + self.drop_m)
        return outline.intersection(region)

    def pieces(self, a: tuple[float, float], b: tuple[float, float], za: float,
               zb: float) -> list[Piece]:
        """The segment cut at the ridge, each piece with the plane's height at its ends."""
        ridge = roof_ridge_coordinate(self.roof)
        cuts = [0.0, 1.0]
        if ridge is not None:
            ca, cb = roof_slope_coordinate(self.roof, a), roof_slope_coordinate(self.roof, b)
            if (ca - ridge) * (cb - ridge) < 0:
                cuts.insert(1, (ridge - ca) / (cb - ca))
        out: list[Piece] = []
        for t0, t1 in zip(cuts, cuts[1:], strict=False):
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            if p0 == p1:
                continue
            out.append((p0, za + (zb - za) * t0, za + (zb - za) * t1, LineString([p0, p1]),
                        self.z_at(p0), self.z_at(p1)))
        return out


def follow_roof_face_at(model: ResolvedModel, room_tag: str | None, xy: tuple[float, float],
                        ) -> tuple[float, ResolvedRoof | None] | None:
    """The finished ceiling over ``xy`` in a ``FollowRoof`` room, and the roof it slopes with.

    The roof is None where ``FollowRoof.flat_at`` caps the slope with a flat. None for any
    other room, and for one whose roof does not resolve or has no framed structure.
    """
    room = model.plan.by_tag(room_tag) if room_tag else None
    ceiling = getattr(room, "ceiling", None)
    if not isinstance(ceiling, FollowRoof):
        return None
    roof = next((r for r in model.roofs if r.tag == ceiling.roof_ref), None)
    depth = None if roof is None else roof_underside_depth_m(model, roof, room_tag)
    if depth is None:
        return None
    z = roof_height_at(roof, xy) - depth
    if ceiling.flat_at is not None:
        storey = next(s for s in model.plan.storeys if s.tag == roof.storey)
        flat = storey.elevation.meters + ceiling.flat_at.meters
        if flat < z:
            return flat, None
    return z, roof


def sloped_mount_face(model: ResolvedModel, item: Any, room_tag: str | None,
                      xy: tuple[float, float]) -> tuple[float | None, list[Finding]]:
    """The slope a ceiling mount with no stated height hangs from, or why it has none.

    ``(None, [])`` for a room that follows no roof: its caller keeps the storey default.
    """
    room = model.plan.by_tag(room_tag) if room_tag else None
    ceiling = getattr(room, "ceiling", None)
    if not isinstance(ceiling, FollowRoof):
        return None, []
    face = follow_roof_face_at(model, room_tag, xy)
    if face is not None:
        return face[0], []
    return None, [element_error(
        "integrity.ceiling_mount", f"{item.tag} hangs from {room_tag}'s ceiling, which follows "
        f"roof {ceiling.roof_ref}, and that roof gives no underside to hang from: author its "
        "mount elevation, or the roof assembly's framing", item.tag)]


def sloped_plane(model: ResolvedModel, plan: Any, ceiling: ResolvedCeiling) -> SlopedPlane | None:
    """The plane under a ``FollowRoof`` ceiling, or ``None`` when its roof does not resolve."""
    room = next((e for e in plan.storey_elements(ceiling.storey)
                 if getattr(e, "tag", None) == ceiling.room_ref
                 and isinstance(getattr(e, "ceiling", None), FollowRoof)), None)
    source = (room_roof_over(model, ceiling.storey, room, Polygon(ceiling.outline))
              if room is not None else None)
    roof = next((r for r in model.roofs if source is not None and r.tag == source.tag), None)
    if roof is None or not roof.footprint:
        return None
    lining = sum(layer_depth_m(plan.library, layer) for layer in ceiling.layers)
    # Both are stacked perpendicular to the slope; the plane drops by them measured plumb.
    return SlopedPlane(roof, (roof_structure_depth_m(model, roof) + lining)
                       * roof_slope_factor(roof))
