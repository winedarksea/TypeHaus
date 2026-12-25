"""Room macros + wall-draw — geometry-aware builders that emit :class:`MutationResult`s.

These are *server-side* helpers, not new grammar: each returns ordinary ``add|update|delete``
PatchOps that ride the standard :class:`~typehaus.source.coordinator.ProjectCoordinator`
patch/undo path, so undo/redo and revision-hash write safety come for free. Geometry math
lives here (the "server owns all geometry" rule) — the client only sends screen intent
(draw endpoints, the wall to split, the drag delta). Node positions are read from the authored
:class:`~typehaus.model.plan.PlanModel`; new coordinates are emitted as :class:`RawExpr`
``pt(...)`` so no re-encoding round-trip can lose precision.

Implementations live in sibling modules: :mod:`~typehaus.source.macros_common` (error
type, tolerances, lookup and coordinate helpers), :mod:`~typehaus.source.macros_geometry`
(pure plan-frame primitives), :mod:`~typehaus.source.macros_openings` (hosted placement —
openings, rooms, stairs), :mod:`~typehaus.source.macros_placeables` (placeable editing +
coupled drain followers), and :mod:`~typehaus.source.macros_walls` (draw, stretch, split,
heal). This module is the one public door: the server's macro dispatch
(``server/macros_api.py``) and every other caller import from ``typehaus.source.macros``.
"""

from __future__ import annotations

from typehaus.source.macros_common import (
    ROOM_BOUNDARY_NODE_TOLERANCE_M,
    ROTATION_SNAP_DEGREES,
    SNAP_M,
    XY,
    MacroError,
)
from typehaus.source.macros_duplicate import duplicate_canvas_object
from typehaus.source.macros_geometry import COLLINEAR_TOL
from typehaus.source.macros_openings import (
    move_opening,
    place_opening,
    place_room,
    place_rough_opening,
    place_stair,
    rehost_opening,
)
from typehaus.source.macros_placeables import (
    _containing_room,
    assign_placeable_room,
    attach_placeable,
    delete_placeable,
    detach_placeable,
    move_placeable,
    place_placeable,
    retype_placeable,
    rotate_placeable,
    set_placeable_mount,
    slide_placeable,
)
from typehaus.source.macros_rooms import delete_wall, draw_room_rect
from typehaus.source.macros_storeys import copy_storey_layout
from typehaus.source.macros_walls import (
    _rooms_with_moved_boundaries,
    draw_wall,
    heal_walls,
    move_nodes,
    split_wall,
)

# The two underscore names are here because the canvas tests import them by that name.
__all__ = [
    "COLLINEAR_TOL", "MacroError", "ROOM_BOUNDARY_NODE_TOLERANCE_M", "ROTATION_SNAP_DEGREES",
    "SNAP_M", "XY", "assign_placeable_room", "attach_placeable", "copy_storey_layout",
    "delete_placeable", "delete_wall", "detach_placeable", "draw_room_rect", "draw_wall",
    "duplicate_canvas_object", "heal_walls", "move_nodes", "move_opening", "move_placeable",
    "place_opening", "place_placeable", "place_room", "place_rough_opening", "place_stair",
    "rehost_opening", "retype_placeable", "rotate_placeable", "set_placeable_mount",
    "slide_placeable", "split_wall", "_containing_room", "_rooms_with_moved_boundaries",
]
