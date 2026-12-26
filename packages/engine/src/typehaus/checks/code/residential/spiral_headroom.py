"""Plumb clearance over a spiral's nosing line and over its platform, or the landing round it.

R311.7.10.1 gives 6'-6" and no way to measure it. R311.7.2's way is used: plumb from the
sloped line through the nosings, the platform's edges included, to the lowest thing overhead.
That covers finished ceilings (flat and sloped), decks, soffits, MEP runs, and the stair's own
platform and upper treads.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from shapely.geometry import LineString, Point, Polygon

from typehaus.model.spatial import Furniture
from typehaus.resolve.mep_envelopes import envelopes
from typehaus.resolve.overhead import OVERHEAD_EPS_M, OverheadIndex
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.sloped_ceiling import sloped_plane
from typehaus.resolve.stair_headroom import run_clearances
from typehaus.resolve.stairs.spiral_landing import spiral_landing

_ANGLE_STEP = math.radians(2.5)
_RADII = (0.0, 0.25, 0.5, 0.75, 1.0)
_GRID_M = 0.0254
#: The plate's own edge is over a nosing standing on it: the strict reading.
_EDGE_M = 1e-6


@dataclass(frozen=True)
class Clearance:
    height_m: float
    over: str  # "treads" | "platform"
    under: str  # what is overhead
    at: tuple[float, float]


@dataclass(frozen=True)
class SpiralHeadroom:
    clearances: tuple[Clearance, ...]  # the lowest per (over, under), worst first
    unknown_at: tuple[float, float] | None  # a sample with nothing modelled over it
    excluded: tuple[str, ...]  # fixed bodies taken off the platform's walking surface


def fixed_bodies(model: Any, spiral: Any) -> list[Any]:
    """Fixed cabinetry standing on the platform: nobody walks where it stands."""
    plate = Polygon(spiral.platform)
    types = {t.tag: t for t in model.plan.library.furniture_types}
    out = []
    for body in model.canvas_objects:
        element = model.plan.by_tag(body.tag)
        kind = types.get(body.type_ref)
        if (isinstance(element, Furniture) and kind is not None
                and kind.work_surface is not None and len(body.footprint) >= 3
                and body.body_z0_m is not None
                and abs(body.body_z0_m - spiral.platform_z1_m) <= 0.0254
                and intersection(Polygon(body.footprint), plate).area > 1e-6):
            out.append(body)
    return out


def walking_platform(model: Any, stair: Any) -> tuple[Any, tuple[str, ...]]:
    """The platform, or the whole landing it is part of, less fixed bodies, and their tags."""
    bodies = fixed_bodies(model, stair.spiral)
    landing = spiral_landing(model, stair)
    plate = landing.shape if landing is not None else Polygon(stair.spiral.platform)
    if bodies:
        plate = difference(plate, union_all([Polygon(b.footprint) for b in bodies]))
    return plate, tuple(sorted(b.tag for b in bodies))


def tread_samples(stair: Any):
    """``(x, y, z)`` along the nosing line, hub to rim, bottom nosing to the platform edge.

    The platform's two edge angles are sampled exactly: a tread that starts plumb under an
    edge is where a kit fails.
    """
    spiral = stair.spiral
    total = spiral.tread_count * spiral.tread_angle
    start = spiral.nosing_angle(1)
    swept = {total * k / math.ceil(total / _ANGLE_STEP)
             for k in range(math.ceil(total / _ANGLE_STEP) + 1)}
    swept |= {spiral.tread_angle * k for k in range(spiral.tread_count + 1)}
    for edge in (spiral.arrival_angle, spiral.arrival_angle - spiral.sign * math.pi / 2):
        first = (spiral.sign * (start - edge)) % (2 * math.pi)
        turn = 0
        while first + turn * 2 * math.pi <= total + 1e-9:
            swept.add(min(first + turn * 2 * math.pi, total))
            turn += 1
    r0, r1 = spiral.inner_radius_m, spiral.radius_m
    for s in sorted(swept):
        angle = start - spiral.sign * s
        z = stair.base_elevation_m + stair.riser_height_m * (1 + s / spiral.tread_angle)
        for f in _RADII:
            r = r0 + (r1 - r0) * f
            yield (spiral.center[0] + r * math.cos(angle),
                   spiral.center[1] + r * math.sin(angle), z)


def platform_samples(spiral: Any, walking: Any):
    """The walking platform's corners, edges and field, and the arrival nosing."""
    z = spiral.platform_z1_m
    parts = getattr(walking, "geoms", (walking,))
    for part in parts:
        for ring in (part.exterior, *part.interiors):
            steps = max(1, math.ceil(ring.length / _GRID_M))
            for k in range(steps):
                p = ring.interpolate(k / steps, normalized=True)
                yield p.x, p.y, z
            for x, y in ring.coords:
                yield x, y, z
    line = LineString(spiral.arrival_line())
    for k in range(33):
        p = line.interpolate(k / 32, normalized=True)
        yield p.x, p.y, z


class _Overhead:
    """Everything a spiral's walker can meet overhead, the stair's own parts included."""

    def __init__(self, model: Any, stair: Any) -> None:
        self.index = OverheadIndex(model, finishes=True)
        self.sloped = []
        for ceiling in model.ceilings:
            plane = (sloped_plane(model, model.plan, ceiling)
                     if ceiling.z0_m is None and len(ceiling.outline) >= 3 else None)
            if plane is not None:
                self.sloped.append((Polygon(ceiling.outline), plane, ceiling.tag))
        spiral = stair.spiral
        self.own = [(Polygon(spiral.platform).buffer(_EDGE_M), spiral.platform_z0_m,
                     "its own platform")]
        self.own += [(Polygon(m.plan_outline).buffer(_EDGE_M), m.z0_m, "its own treads")
                     for m in stair.members if m.plan_outline]

    def at(self, x: float, y: float, z: float) -> dict[str, float]:
        """Source -> underside elevation, for each thing over the point."""
        point, out = Point(x, y), {}
        for cover, underside, tag in self.own:
            if underside > z + OVERHEAD_EPS_M and cover.covers(point):
                out[tag] = min(underside, out.get(tag, math.inf))
        for cover, plane, tag in self.sloped:
            height = plane.z_at((x, y))
            if height > z + OVERHEAD_EPS_M and cover.covers(point):
                out[tag] = height
        structure = self.index.lowest_above(x, y, z)
        if structure is not None:
            out[structure.tag] = structure.z_m
        return out


def measure_headroom(model: Any, stair: Any) -> SpiralHeadroom:
    spiral = stair.spiral
    walking, excluded = walking_platform(model, stair)
    overhead = _Overhead(model, stair)
    worst: dict[tuple[str, str], Clearance] = {}
    unknown = None

    def keep(item: Clearance) -> None:
        key = (item.over, item.under)
        if key not in worst or item.height_m < worst[key].height_m:
            worst[key] = item

    for over, samples in (("treads", tread_samples(stair)),
                          ("platform", platform_samples(spiral, walking))):
        for x, y, z in samples:
            found = overhead.at(x, y, z)
            if not found and unknown is None and (
                    overhead.index.covers(x, y) or not overhead.index.has_roof):
                unknown = (x, y)
            if found:
                tag = min(found, key=found.__getitem__)
                keep(Clearance(found[tag] - z, over, tag, (x, y)))
    for tag, (height, at) in run_clearances(model, stair).items():
        keep(Clearance(height, "treads", tag, at))
    for envelope in envelopes(model):
        for prism in envelope.prisms:
            if prism.z1_m <= spiral.platform_z1_m + 1e-3:
                continue
            meet = intersection(prism.footprint, walking)
            if not meet.is_empty:
                p = meet.representative_point()
                keep(Clearance(prism.z0_m - spiral.platform_z1_m, "platform", prism.tag,
                               (p.x, p.y)))
    return SpiralHeadroom(tuple(sorted(worst.values(), key=lambda c: c.height_m)),
                          unknown, excluded)
