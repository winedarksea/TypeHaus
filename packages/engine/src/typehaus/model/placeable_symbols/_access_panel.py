"""Wall access panels: a door face in a shadow-line joint, screwed on or snapped on.

Local ``-y`` is the room face and ``+y`` the wall. Everything proud of the wallboard stays in
the front of the footprint, so a type's depth is panel thickness plus projection.
"""

from __future__ import annotations

from typehaus.model.placeable_symbols._frame import (
    Part,
    Stroke,
    box,
    depth_cylinder,
    rect,
)
from typehaus.quantities import M_PER_IN

# Drawn projections, big enough to clear the viewer's depth buffer against the wall face.
_PROUD = 0.0625 * M_PER_IN
_SCREWED_GAP = 0.0625 * M_PER_IN
_SNAP_GAP = 0.125 * M_PER_IN  # 13-3/4 x 29 door in a 14 x 29-1/4 face
# Trim screw and its finish washer: radius and height, and the inset from each edge.
_WASHER_R = 0.25 * M_PER_IN
_HEAD_R = 0.14 * M_PER_IN
_SCREW_INSET = 0.875 * M_PER_IN


Geometry = tuple[tuple[Stroke, ...], tuple[Part, ...]]


def flush_access_panel(width: float, depth: float, height: float) -> Geometry:
    """A site-built painted panel on four trim screws with finish washers."""
    screw = min(_PROUD, depth / 4)
    strokes, parts = _face(width, depth, height, screw, _SCREWED_GAP)
    face = -depth / 2 + screw
    scale = min(1.0, width / (8 * _SCREW_INSET), height / (8 * _SCREW_INSET))
    inset = _SCREW_INSET * scale
    screws = []
    for x in (-width / 2 + inset, width / 2 - inset):
        for z in (inset, height - inset):
            screws.append(depth_cylinder(x, face - screw / 4, z, _WASHER_R * scale,
                                         screw / 2, "brushed-nickel"))
            screws.append(depth_cylinder(x, face - screw * 3 / 4, z, _HEAD_R * scale,
                                         screw / 2, "metal"))
    return strokes, parts + tuple(screws)


def snap_in_access_panel(width: float, depth: float, height: float) -> Geometry:
    """A stock snap-in door, flush mounted: the door and its seam, nothing on the face."""
    return _face(width, depth, height, 0.0, _SNAP_GAP)


def _face(width: float, depth: float, height: float, proud: float, seam: float) -> Geometry:
    """The door face ``proud`` behind the footprint front, ``seam`` of shadow round it."""
    face = -depth / 2 + proud
    joint = face + min(_PROUD / 2, depth / 8)  # the shadow line, a hair behind the face
    gap = min(seam, width / 20, height / 20)
    parts = (
        box(0, (joint + depth / 2) / 2, 0, height, width, depth / 2 - joint, "casework-shadow"),
        box(0, (face + joint) / 2, gap, height - gap, width - 2 * gap, joint - face,
            "appliance-white"),
    )
    return (rect(0, 0, width, depth),), parts
