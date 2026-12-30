"""PEET Original boot dryer (M97): a low base and two upright tubes with hooked air outlets.

Envelope is a retailer's 9.5 x 9.5 x 22 in; tube and collar setout is read from a product
photograph, so it is representative, not a fabrication model. Front is -y.
"""

from typehaus.model.placeable_symbols._frame import box, circle, polygon, prism
from typehaus.model.placeable_symbols._mesh import scale_part
from typehaus.model.placeable_symbols._round_hardware import round_bar, round_cylinder
from typehaus.model.placeable_symbols.registry import register_symbol

WIDTH_IN = 9.5
HEIGHT_IN = 22.0
TUBE_X_IN = 2.3
TUBE_Y_IN = 0.6
CORNER_IN = 1.0
# Bottom, top, radius: socket ring, lower tube, joint collar, upper sleeve.
TUBE_COURSES_IN = (
    (1.9, 2.4, 1.05),
    (2.4, 11.4, 0.85),
    (11.4, 12.9, 1.1),
    (12.9, 19.6, 0.95),
)


def _ring(half_w: float, half_d: float, corner: float):
    """A plan rectangle with clipped corners."""
    w, d, c = half_w, half_d, corner
    return ((-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c),
            (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c))


@register_symbol("peet-original-m97")
def peet_original(width: float, depth: float, height: float):
    """Built in inches, then stretched to the type's box."""
    def ring(inset: float):
        half = WIDTH_IN / 2 - inset
        return _ring(half, half, CORNER_IN)

    parts = [prism(ring(0.0), 0.0, 1.3, "metal-black"),
             prism(ring(0.45), 1.3, 1.9, "metal-black"),
             # The maker's badge on the deck, ahead of the tubes.
             box(0.0, -2.6, 1.9, 1.94, 4.0, 1.1, "hydrant-orange")]
    for side in (-1, 1):
        x = side * TUBE_X_IN
        for low, high, radius in TUBE_COURSES_IN:
            parts.append(round_cylinder((x, TUBE_Y_IN, (low + high) / 2), radius,
                                        high - low, axis=2, color="metal-black"))
        # The outlet turns back to reach into the toe.
        parts.append(round_bar((x, TUBE_Y_IN, 19.3), (x, TUBE_Y_IN + 1.9, 21.45), 0.62,
                               "metal-black"))
    scale = (width / WIDTH_IN, depth / WIDTH_IN, height / HEIGHT_IN)
    strokes = (polygon(tuple((x * scale[0], y * scale[1]) for x, y in ring(0.0))),
               circle(-TUBE_X_IN * scale[0], TUBE_Y_IN * scale[1], 0.95 * scale[0]),
               circle(TUBE_X_IN * scale[0], TUBE_Y_IN * scale[1], 0.95 * scale[0]))
    return strokes, tuple(scale_part(part, scale) for part in parts)
