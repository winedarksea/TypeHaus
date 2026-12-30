"""WarmlyYours Infinity towel warmer: two uprights, ten round bars (3 over 7), four standoffs.

Anchor setout (568 x 388 mm) and the 600 x 800 x 120 mm envelope are the maker's manual; bar
heights are scaled from its front photo, tube diameters estimated. Back is +y.
https://www.warmlyyours.com/en-US/publications/INFINITY-DUAL-CONNECTION-TOWEL-WARMER-INSTALLATION-AND-OPERATION-MANUAL-A.pdf
"""

from typehaus.model.placeable_symbols._frame import polygon
from typehaus.model.placeable_symbols._mesh import scale_part
from typehaus.model.placeable_symbols._round_hardware import round_cylinder
from typehaus.model.placeable_symbols.registry import register_symbol

# Millimetres. Width takes in the wall flanges, which stand just past the uprights.
WIDTH_MM, DEPTH_MM, HEIGHT_MM = 613.0, 120.0, 800.0
UPRIGHT_X_MM = 284.0
UPRIGHT_RADIUS_MM = 16.0
BAR_RADIUS_MM = 9.5
BARS_BELOW_TOP_MM = (80, 143, 203, 339, 403, 464, 525, 586, 651, 712)
STANDOFF_HEIGHTS_MM = (213, 596)
STANDOFF_RADIUS_MM = 12.5
FLANGE_RADIUS_MM, FLANGE_MM = 22.5, 8.0
ROCKER_MM = 5.0


@register_symbol("warmlyyours-infinity-tw10")
def infinity_towel_warmer(width: float, depth: float, height: float):
    """Built in millimetres, then stretched to the type's box."""
    front, wall = -DEPTH_MM / 2, DEPTH_MM / 2
    axis_y = front + UPRIGHT_RADIUS_MM
    parts = []

    def rod(center, radius, length, axis, color="brushed-nickel"):
        parts.append(round_cylinder(center, radius, length, axis=axis, color=color))

    for side in (-1, 1):
        x = side * UPRIGHT_X_MM
        rod((x, axis_y, (HEIGHT_MM + ROCKER_MM) / 2), UPRIGHT_RADIUS_MM, HEIGHT_MM - ROCKER_MM, 2)
        for above in STANDOFF_HEIGHTS_MM:
            rod((x, (axis_y + wall) / 2, above), STANDOFF_RADIUS_MM, wall - axis_y, 1)
            rod((x, wall - FLANGE_MM / 2, above), FLANGE_RADIUS_MM, FLANGE_MM, 1)
    for below in BARS_BELOW_TOP_MM:
        rod((0.0, axis_y, HEIGHT_MM - below), BAR_RADIUS_MM, 2 * UPRIGHT_X_MM, 0)
    # The lit rocker in the right upright's bottom end.
    rod((UPRIGHT_X_MM, axis_y, ROCKER_MM / 2), 10.0, ROCKER_MM, 2, "metal-black")
    scale = (width / WIDTH_MM, depth / DEPTH_MM, height / HEIGHT_MM)
    half = width / 2
    strokes = (polygon(((-half, -depth / 2), (half, -depth / 2), (half, depth / 2),
                        (-half, depth / 2))),)
    return strokes, tuple(scale_part(part, scale) for part in parts)
