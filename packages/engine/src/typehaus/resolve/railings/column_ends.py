"""A guard end that dies into a structural column: the column is that end's post.

``Railing.start_post_ref``/``end_post_ref`` may name a ``Post`` as well as another guard. A
house draws the path to the face or into the column; :func:`trim_column_ends` stops it on the
column's drawn face (:func:`post_outline`, the ring the column solid is extruded from) before
anything resolves, so the rails, the checks and the take-off read one line. The guard draws no
post of its own at that end, only a bracket plate per rail against the face,
``{tag}-COLBRK{n}``, which the take-off counts.
"""

from __future__ import annotations

import math

from shapely.geometry import Point, Polygon

from typehaus.model.plan import PlanModel
from typehaus.model.structure import Post, Railing
from typehaus.quantities import M_PER_FT, Point2D, ft
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.geometry import Vec
from typehaus.resolve.model import ResolvedModel, ResolvedSolid, SolidSweep
from typehaus.resolve.railings.parts import RAILING_CATEGORY, RailingParts
from typehaus.resolve.railings.spans import RailingSurface
from typehaus.resolve.sweep import rect_profile, sweep_plan_silhouette, sweep_z_extent

#: The rail-end bracket as drawn: a 2" x 3" plate, 3/16" thick. A drawing size only.
_PLATE_W_M, _PLATE_H_M, _PLATE_T_M = 0.0508, 0.0762, 0.0048
#: A path end this near the face is on it, not inside the column.
_ON_FACE_M = 1e-4


def trim_column_ends(plan: PlanModel) -> PlanModel:
    """``plan`` with each railing end that reaches into its named column cut at the face."""
    for storey, items in list(plan.elements.items()):
        trimmed = [_trimmed(plan, el) if isinstance(el, Railing) else el for el in items]
        if any(new is not old for new, old in zip(trimmed, items, strict=True)):
            plan = plan.with_elements(storey, trimmed)
    return plan


def _trimmed(plan: PlanModel, el: Railing) -> Railing:
    path = list(el.path)
    for ref in (el.start_post_ref, el.end_post_ref):
        post = plan.by_tag(ref) if ref is not None else None
        if isinstance(post, Post):
            path = _cut_at_face(path, post)
        path.reverse()  # the end's turn, then back to the authored order
    return el if path == list(el.path) else el.model_copy(update={"path": tuple(path)})


def _cut_at_face(path: list[Point2D], post: Post) -> list[Point2D]:
    """``path`` starting on ``post``'s face where it starts inside it, else as drawn."""
    ring = post_outline(post.position.xy_m, cross_section(post.size))
    cover = Polygon(ring).buffer(-_ON_FACE_M)
    outside = next((i for i, p in enumerate(path) if not cover.contains(Point(p.xy_m))), None)
    if not outside:  # already clear of the column, or never out of it
        return path
    (x0, y0), (x1, y1) = path[outside].xy_m, path[outside - 1].xy_m
    run = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / run, (y1 - y0) / run
    cuts = []
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1], strict=True):
        ca, cb = (ax - x0) * uy - (ay - y0) * ux, (bx - x0) * uy - (by - y0) * ux
        if ca != cb and min(ca, cb) <= 0.0 <= max(ca, cb):
            s = ca / (ca - cb)
            cuts.append((ax + s * (bx - ax), ay + s * (by - ay)))
    x, y = min(cuts, key=lambda cut: math.dist(cut, (x0, y0)))
    keep = path[outside]  # a square run keeps its authored coordinate
    return [Point2D(ft(x / M_PER_FT) if ux else keep.x, ft(y / M_PER_FT) if uy else keep.y),
            *path[outside:]]


def column_face_distance(post: Post, point: Vec) -> float:
    """How far ``point`` stands off ``post``'s drawn face, in plan."""
    ring = Polygon(post_outline(post.position.xy_m, cross_section(post.size)))
    return ring.exterior.distance(Point(point))


def column_end_indices(plan, el: Railing, path: list[Vec]) -> list[int]:
    """Path end indices (0 / -1) whose ref names a ``Post`` — whatever the station check says."""
    if plan is None or len(path) < 2:
        return []
    return [index for index, ref in ((0, el.start_post_ref), (-1, el.end_post_ref))
            if ref is not None and isinstance(plan.by_tag(ref), Post)]


def emit_column_brackets(model: ResolvedModel, el: Railing, storey: str, path: list[Vec],
                         surface: RailingSurface, parts: RailingParts,
                         rises: list[float], ends: list[int]) -> None:
    """One plate per rail at each column end, on the face and reaching into the bay."""
    count = 0
    for index in ends:
        end, inward = (path[0], path[1]) if index == 0 else (path[-1], path[-2])
        dx, dy = inward[0] - end[0], inward[1] - end[1]
        run = (dx * dx + dy * dy) ** 0.5
        if run < 1e-9:
            continue
        ux, uy = dx / run, dy / run
        for rise in rises:
            z = surface.height_at(end) + rise
            sweep = SolidSweep(
                path=((end[0], end[1], z),
                      (end[0] + ux * _PLATE_T_M, end[1] + uy * _PLATE_T_M, z)),
                profile=rect_profile(_PLATE_W_M, _PLATE_H_M))
            count += 1
            z0, z1 = sweep_z_extent(sweep)
            model.solids.append(ResolvedSolid(
                uid=f"{el.uid}-cb{count:02d}", tag=f"{el.tag}-COLBRK{count}",
                storey=storey, category=RAILING_CATEGORY,
                outline=sweep_plan_silhouette(sweep), z0_m=z0, z1_m=z1,
                assembly=el.assembly, material=parts.post_material, sweep=sweep))
