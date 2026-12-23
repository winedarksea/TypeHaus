"""A sill plate stops at each door: the pieces left are what is laid, sealed and anchored."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import replace

from typehaus.resolve.construction_geometry import _EPS
from typehaus.resolve.geometry import sub, unit
from typehaus.resolve.model import ResolvedConstructionReturn, ResolvedModel

#: The shortest framed wall on a pour that has a plate: the pier between two garage doors is
#: under 2 ft and is anchored like any other. Less than a stud's 1 1/2" is no board.
LEAST_PLATE_M = 1.5 * 0.0254


def cut_at_doors(model: ResolvedModel, plates: Iterable[ResolvedConstructionReturn]) \
        -> Iterator[ResolvedConstructionReturn]:
    """Cut each plate at the doors that reach its top.

    A door hung below its wall's base takes the wall's plate too, whatever the pour under it
    has been lowered to: no board lies on the curb of a garage door. Joists on the same plate
    keep it.
    """
    from typehaus.joints.sills import split_segments

    for plate in plates:
        wall = next((model.wall(tag) for tag in plate.element_tags[1:]
                     if model.wall(tag) is not None), None)
        if wall is None:
            yield plate
            continue
        direction = unit(sub(wall.axis[1], wall.axis[0]))
        points = plate.outline
        projections = [sum((p[i] - wall.axis[0][i]) * direction[i] for i in (0, 1))
                       for p in points]
        lo, hi = min(projections), max(projections)
        segments = [(lo, hi)]
        joists = any(model.wall(tag) is None for tag in plate.element_tags[1:])
        for opening in model.openings:
            bottom = wall.base_ref_z_m + opening.sill_m
            # Runs before rooms, so not is_passage: the z tests below say if it crosses the plate.
            if (opening.host_wall == wall.tag
                    and (opening.is_door or opening.is_leafless_through)
                    and opening.depth_m is None
                    and (bottom <= plate.z1_m + _EPS
                         or (opening.sill_m < -_EPS and not joists))
                    and bottom + opening.height_m > plate.z0_m):
                segments = split_segments(segments, opening.center_along_m - opening.width_m / 2,
                                          opening.center_along_m + opening.width_m / 2)
        if segments == [(lo, hi)]:
            yield plate
            continue
        segments = [(start, end) for start, end in segments if end - start >= LEAST_PLATE_M]
        for index, (start, end) in enumerate(segments):
            # Translate the two ends of the existing rectangular strip along its axis.
            outline = []
            for point, projection in zip(points, projections, strict=True):
                shift = start - lo if abs(projection - lo) < abs(projection - hi) else end - hi
                outline.append(tuple(point[i] + direction[i] * shift for i in (0, 1)))
            outline = tuple(outline)
            yield replace(plate, uid=f"{plate.uid}-{index}", outline=outline, length_m=end-start)
