"""Ceiling joists under a ``FollowRoof(flat_at=...)`` flat (a Cape's attic floor).

One joist beside each rafter pair, across the ridge, at the flat's framing height (finished
ceiling + the flat assembly's lining). It runs out to where its top meets the roof deck, so
its ends lap the rafter faces for nailing. A joist that would pass through a post is dropped.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.model.enums import LayerFunction
from typehaus.model.refs import FollowRoof
from typehaus.model.structure import Post
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.framing.roof_gable_edge import gable_edges
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_geometry import roof_height_at


def _flat(model: ResolvedModel, roof: ResolvedRoof):
    """(flat height above datum m, assembly) off the rooms flat under ``roof``.

    Rooms resolve after framing, so the joists run every rafter station, not per room.
    """
    rooms = [room for room in model.plan.storey_elements(roof.storey)
             if isinstance(getattr(room, "ceiling", None), FollowRoof)
             and room.ceiling.roof_ref == roof.tag and room.ceiling.flat_at is not None
             and room.ceiling.flat_assembly]
    if not rooms:
        return None
    first = rooms[0].ceiling
    return first.flat_at.meters, model.plan.library.resolve_assembly(first.flat_assembly)


def ceiling_joists(model: ResolvedModel, roof: ResolvedRoof,
                   rafters: tuple[FramedMember, ...]) -> tuple[FramedMember, ...]:
    flat = _flat(model, roof)
    if flat is None:
        return ()
    flat_m, assembly = flat
    structure = next((layer for layer in assembly.layers
                      if layer.function is LayerFunction.STRUCTURE and layer.framing is not None),
                     None) if assembly else None
    if structure is None:
        return ()
    storey = next(s for s in model.plan.storeys if s.tag == roof.storey)
    lining = sum(layer.thickness.meters for layer in assembly.default_lining or ())
    z0 = storey.elevation.meters + flat_m + lining
    depth = structure.thickness.meters
    profile = structure.framing.member
    along = 0 if roof.ridge_direction == "x" else 1
    offset = (cross_section(rafters[0].profile).width_m + cross_section(profile).width_m) / 2 \
        if rafters else 0.0
    posts = [Polygon(post_outline(post.position.xy_m, cross_section(post.size)))
             for post in model.plan.storey_elements(roof.storey) if isinstance(post, Post)]
    stations = sorted({round(r.p0[along], 6) for r in rafters if r.category == "rafter"})
    lines = [station + offset for station in stations]
    gables, half = gable_edges(model, roof), cross_section(profile).width_m / 2
    if gables and stations:  # beside the end rafter, or against a gable no rafter stands at
        bands = [(g.lo, g.hi) for g in gables]
        lines = [s - offset if any(lo < v + half and v - half < hi for lo, hi in bands) else v
                 for s, v in zip(stations, lines, strict=True)]
        faces = [g.hi + half if g.end < stations[0] else g.lo - half for g in gables]
        lines = sorted(lines + [f for f in faces
                                if min(abs(f - s) for s in stations) > 2 * offset])
    out: list[FramedMember] = []
    for value in lines:
        ends = _ends(roof, along, value, z0 + depth)
        if ends is None:
            continue
        p0, p1 = _points(along, value, ends)
        line = LineString([p0, p1])
        if any(line.buffer(depth / 2).intersects(p) for p in posts):
            continue
        out.append(FramedMember(roof.uid, f"ceiling-joist-{len(out):03d}", "joist", profile,
                                p0, p1, z0, z0 + depth, abs(ends[1] - ends[0])))
    return tuple(out)


def _points(along: int, value: float, ends: tuple[float, float]):
    if along == 0:
        return (value, ends[0]), (value, ends[1])
    return (ends[0], value), (ends[1], value)


def _ends(roof: ResolvedRoof, along: int, value: float, top: float):
    """Span stations either side of the ridge where the roof deck comes down to ``top``."""
    xs = [p[1 - along] for p in roof.footprint]
    lo, hi = min(xs), max(xs)
    mid = (lo + hi) / 2

    def height(u):
        return roof_height_at(roof, (value, u) if along == 0 else (u, value))

    if height(mid) <= top:
        return None
    ends = []
    for a, b in ((lo, mid), (hi, mid)):
        if height(a) >= top:
            return None
        for _ in range(40):
            m = (a + b) / 2
            a, b = (m, b) if height(m) < top else (a, m)
        ends.append((a + b) / 2)
    return ends[0], ends[1]
