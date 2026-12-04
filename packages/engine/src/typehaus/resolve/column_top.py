"""A round post's authored top (``Post.top``): its revolved body and its reveal bead.

The body keeps the plan outline every other reader uses (``post_outline``) and gains a
``body_mesh`` turned from one (radius, z) profile on the same ``COLUMN_FACETS`` rings, so the
face it draws is the face the checks measure. The groove is cut from that mesh; the bead is
its own ``column_bead`` solid, billed in ``[column_trim]`` by the length round its flat face.
"""

from __future__ import annotations

import math
from dataclasses import replace

from typehaus.model.column_top import ColumnTop
from typehaus.model.structure import Post
from typehaus.resolve.framing.profiles import COLUMN_FACETS, cross_section
from typehaus.resolve.geometry import circle_outline
from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.model import ResolvedSolid

_ARC_STEPS = 4  # a quarter-round edge
_BEAD_STEPS = 8  # a half-round bead


def _revolve(center, profile, *, closed: bool) -> GMesh:
    """Turn a (radius, z) profile, counter-clockwise round its region in the (r, z) plane, into
    outward-wound triangles; a radius of 0 is a single pole vertex."""
    positions, rings = [], []
    for radius, z in profile:
        ring = circle_outline(center, radius, COLUMN_FACETS) if radius > 0 else [center]
        start = len(positions)
        positions.extend((x, y, z) for x, y in ring)
        rings.append([start + (i if radius > 0 else 0) for i in range(COLUMN_FACETS)])
    pairs = list(zip(rings, rings[1:], strict=False))
    if closed:
        pairs.append((rings[-1], rings[0]))
    triangles = []
    for lo, hi in pairs:
        for i in range(COLUMN_FACETS):
            j = (i + 1) % COLUMN_FACETS
            if lo[i] != lo[j]:
                triangles.append((lo[i], lo[j], hi[j]))
            if hi[i] != hi[j]:
                triangles.append((lo[i], hi[j], hi[i]))
    return GMesh(positions=tuple(positions), triangles=tuple(triangles))


def _groove(post: Post, top: ColumnTop, z1: float) -> tuple[float, float, float] | None:
    reveal = top.reveal
    if reveal is None:
        return None
    centre = z1 - reveal.centre_below_top.meters
    half = reveal.height.meters / 2.0
    return centre - half, centre + half, reveal.depth.meters


def _body_profile(post: Post, top: ColumnTop, radius: float, z0: float, z1: float):
    edge = top.edge_size.meters if top.edge != "square" else 0.0
    groove = _groove(post, top, z1)
    profile = [(0.0, z0), (radius, z0)]
    if groove is not None:
        lo, hi, depth = groove
        if not (z0 < lo < hi < z1 - edge) or not 0.0 < depth < radius:
            raise ValueError(f"{post.tag}: the reveal does not fit between base and top edge")
        profile += [(radius, lo), (radius - depth, lo), (radius - depth, hi), (radius, hi)]
    if top.edge == "radius" and edge > 0:
        profile += [(radius - edge + edge * math.cos(a), z1 - edge + edge * math.sin(a))
                    for a in (math.pi / 2 * k / _ARC_STEPS for k in range(_ARC_STEPS + 1))]
    elif top.edge == "chamfer" and edge > 0:
        profile += [(radius, z1 - edge), (radius - edge, z1)]
    else:
        profile.append((radius, z1))
    profile.append((0.0, z1))
    return profile


def apply_column_top(post: Post,
                     solid: ResolvedSolid) -> tuple[ResolvedSolid, ResolvedSolid | None]:
    """The post's solid with its turned body, and its bead solid (``None`` without a bead)."""
    top = post.top
    section = cross_section(post.size)
    if section.shape not in ("round", "hss_round"):
        raise ValueError(f"{post.tag}: Post.top is for a round post, not {post.size!r}")
    center, radius = post.position.xy_m, section.width_m / 2.0
    if top.edge != "square" and not 0.0 < top.edge_size.meters < radius:
        raise ValueError(f"{post.tag}: the top edge must be larger than 0 and under the radius")
    body = _revolve(center, _body_profile(post, top, radius, solid.z0_m, solid.z1_m), closed=False)
    turned = replace(solid, body_mesh=body)
    reveal = top.reveal
    if reveal is None or reveal.bead_ref is None:
        return turned, None
    lo, hi, depth = _groove(post, top, solid.z1_m)
    seat, width, thick = radius - depth, reveal.bead_width.meters, reveal.bead_thickness.meters
    if width > hi - lo + 1e-9:
        raise ValueError(f"{post.tag}: the bead is wider than its groove")
    centre = (lo + hi) / 2.0
    arc = [(seat + thick * math.cos(a), centre + width / 2.0 * math.sin(a))
           for a in (-math.pi / 2 + math.pi * k / _BEAD_STEPS for k in range(_BEAD_STEPS + 1))]
    bead = ResolvedSolid(
        f"{post.uid}-bead", f"{post.tag}-BEAD", solid.storey, "column_bead",
        tuple(circle_outline(center, seat + thick, COLUMN_FACETS)),
        centre - width / 2.0, centre + width / 2.0,
        product=reveal.bead_ref, host_ref=post.tag,
        trim_length_m=2.0 * math.pi * seat,
        body_mesh=_revolve(center, arc, closed=True))
    return turned, bead
