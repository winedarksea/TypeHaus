"""Fixed ladders. The back (+y) is the wall face.

``fixed-ladder`` is the WLA6SS style (round rails 14" past the top rung). ``fixed-ladder-flush``
is a flat-bar ladder whose rails stop at the top rung, under a floor hatch's lid.
"""

from typehaus.model.placeable_symbols._frame import Part, Stroke, box, rect
from typehaus.model.placeable_symbols._round_hardware import round_cylinder
from typehaus.quantities import M_PER_IN

_RAIL_DIAMETER = 1.5 * M_PER_IN
_RUNG_DIAMETER = 0.75 * M_PER_IN
_RUNG_PITCH = 12 * M_PER_IN
_RAIL_EXTENSION = 14 * M_PER_IN

# The WLA6SS product photo shows three pairs. Approximate their size and setout for the
# court model, where the upper pair must meet the wall below the rail extensions.
_BRACKET_ELEVATIONS = tuple(inches * M_PER_IN for inches in (3, 54, 102))
_BRACKET_ARM_WIDTH = 0.75 * M_PER_IN
_BRACKET_ARM_HEIGHT = 1.25 * M_PER_IN
_WALL_PLATE_WIDTH = 2 * M_PER_IN
_WALL_PLATE_HEIGHT = 3 * M_PER_IN
_WALL_PLATE_THICKNESS = 0.25 * M_PER_IN
_WALL_PLATE_INSET = 0.5 * M_PER_IN


def fixed_ladder(width: float, depth: float, height: float
                 ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    return _ladder(width, depth, height, _RAIL_EXTENSION)


def fixed_ladder_flush(width: float, depth: float, height: float
                       ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    return _ladder(width, depth, height, _RUNG_DIAMETER / 2)


def _ladder(width: float, depth: float, height: float, extension: float
            ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    rail_x = (width - _RAIL_DIAMETER) / 2
    rail_y = -depth / 2 + _RAIL_DIAMETER / 2
    wall_y = depth / 2
    plate_front_y = wall_y - _WALL_PLATE_THICKNESS
    top_rung_z = height - extension

    parts = [round_cylinder((sign * rail_x, rail_y, height / 2), _RAIL_DIAMETER / 2,
                            height, axis=2, color="metal") for sign in (-1, 1)]
    rung_z = _RUNG_PITCH
    while rung_z <= top_rung_z + 1e-6:
        # Run the rungs to the rail centrelines so the round profiles meet across the weld.
        parts.append(round_cylinder((0, rail_y, rung_z), _RUNG_DIAMETER / 2,
                                    2 * rail_x, axis=0, color="metal"))
        rung_z += _RUNG_PITCH

    for bracket_z in _BRACKET_ELEVATIONS:
        if bracket_z + _WALL_PLATE_HEIGHT / 2 > top_rung_z:
            break
        for sign in (-1, 1):
            parts.append(box(sign * rail_x, (rail_y + plate_front_y) / 2,
                             bracket_z - _BRACKET_ARM_HEIGHT / 2,
                             bracket_z + _BRACKET_ARM_HEIGHT / 2,
                             _BRACKET_ARM_WIDTH, plate_front_y - rail_y, "metal"))
            parts.append(box(sign * (rail_x - _WALL_PLATE_INSET),
                             wall_y - _WALL_PLATE_THICKNESS / 2,
                             bracket_z - _WALL_PLATE_HEIGHT / 2,
                             bracket_z + _WALL_PLATE_HEIGHT / 2,
                             _WALL_PLATE_WIDTH, _WALL_PLATE_THICKNESS, "metal"))
    return (rect(0, 0, width, depth),
            rect(0, rail_y, width, _RAIL_DIAMETER, fill="metal")), tuple(parts)
