"""SEKTION bases behind matte-white AXSTAD inset-panel fronts: one door, or three drawers."""

from __future__ import annotations

from typehaus.library.symbols.sektion_fronts import (
    DOOR_THICKNESS_M,
)
from typehaus.library.symbols.sektion_fronts import (
    axstad_front as _front,
)
from typehaus.library.symbols.sektion_seat import (
    BASE_FRAME_HEIGHT_M,
    BASE_HEIGHT_M,
    REVEAL_M,
    SEAT_TOP_THICKNESS_M,
    _carcass,
    _plinth,
)
from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import DETAIL_WEIGHT, box, line, rect
from typehaus.model.placeable_symbols.registry import register_symbol

DRAWER_COUNT = 3


def _strokes(width: float, depth: float, door_t: float) -> tuple:
    front = -depth / 2
    return (rect(0, 0, width, depth, fill="appliance-white"),
            line((-width / 2, front + door_t), (width / 2, front + door_t),
                 weight=DETAIL_WEIGHT))


@register_symbol("sektion-axstad-base", ifc_parts=True)
def sektion_axstad_base(width: float, depth: float, height: float) -> Geometry:
    """Overall depth includes the door; the carcass stays behind its back face."""
    nominal = BASE_HEIGHT_M + BASE_FRAME_HEIGHT_M + SEAT_TOP_THICKNESS_M
    scale = min(1.0, height / nominal)
    base_h = BASE_HEIGHT_M * scale
    frame_top = height - SEAT_TOP_THICKNESS_M * scale
    front = -depth / 2
    door_t = min(DOOR_THICKNESS_M, depth / 8)
    shelf = base_h + (frame_top - base_h) / 2
    parts = [*_plinth(width, depth, base_h),
             *_carcass(width, depth, base_h, frame_top, front + door_t, (shelf,)),
             box(0, 0, frame_top, height, width, depth, "counter"),
             *_front(width - REVEAL_M, front, door_t,
                     base_h + REVEAL_M / 2, frame_top - REVEAL_M / 2)]
    return _strokes(width, depth, door_t), tuple(parts)


@register_symbol("sektion-axstad-drawers", ifc_parts=True)
def sektion_axstad_drawers(width: float, depth: float, height: float) -> Geometry:
    """A frame standing on the floor, no plinth, three equal drawer fronts, a 1" top."""
    nominal = BASE_FRAME_HEIGHT_M + SEAT_TOP_THICKNESS_M
    frame_top = height - SEAT_TOP_THICKNESS_M * min(1.0, height / nominal)
    front = -depth / 2
    door_t = min(DOOR_THICKNESS_M, depth / 8)
    pitch = frame_top / DRAWER_COUNT
    parts = [*_carcass(width, depth, 0.0, frame_top, front + door_t),
             box(0, 0, frame_top, height, width, depth, "counter")]
    for index in range(DRAWER_COUNT):
        parts += _front(width - REVEAL_M, front, door_t,
                        index * pitch + REVEAL_M / 2, (index + 1) * pitch - REVEAL_M / 2)
    return _strokes(width, depth, door_t), tuple(parts)
