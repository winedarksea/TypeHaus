"""Posts standing in the open inside a storey's rooms, on its floor plan.

A post inside a wall is that wall's framing and stays off the plan; an exterior one is the
foundation and framing plans' subject.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.lineweights import PROFILE
from typehaus.emit.draw.scene import Polyline, SceneBuilder
from typehaus.resolve.model import ResolvedModel


def emit_posts(b: SceneBuilder, model: ResolvedModel, storey: str) -> None:
    rooms = [Polygon(room.clear_face) for room in model.rooms
             if room.storey == storey and len(room.clear_face) >= 3]
    for solid in model.solids:
        if solid.category != "column" or solid.storey != storey or len(solid.outline) < 3:
            continue
        post = Polygon(solid.outline)
        if any(post.intersection(room).area > 0.5 * post.area for room in rooms):
            b.add(Polyline(points=tuple(to_in(p) for p in solid.outline), closed=True,
                           layer="S-COLS", lineweight=PROFILE, uid=solid.uid, tag=solid.tag))
