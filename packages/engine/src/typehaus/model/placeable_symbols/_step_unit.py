"""A loose three-step unit: open under the treads, the high tread at the back (+y).

Equal rises and goings off the envelope: 3/4" stepped sides, 1 1/2" treads, a 1x4 cleat
under each front edge, both thinner where the rise is low.
"""

from typehaus.model.placeable_symbols._frame import box, line, rect

STEPS = 3
SIDE_M, TREAD_M, CLEAT_M = 0.01905, 0.0381, 0.0889


def step_unit(width: float, depth: float, height: float):
    going, rise = depth / STEPS, height / STEPS
    tread, cleat = min(TREAD_M, rise / 3), min(CLEAT_M, rise / 2)
    strokes = [rect(0, 0, width, depth, fill="wood")]
    parts = []
    for n in range(STEPS):
        front, top = -depth / 2 + n * going, (n + 1) * rise
        middle = front + going / 2
        if n:
            strokes.append(line((-width / 2, front), (width / 2, front)))
        parts.append(box(0, middle, top - tread, top, width, going, "wood"))
        parts.append(box(0, front + SIDE_M / 2, top - tread - cleat, top - tread,
                         width - 2 * SIDE_M, SIDE_M, "wood"))
        parts += [box(sign * (width - SIDE_M) / 2, middle, 0, top - tread, SIDE_M, going, "wood")
                  for sign in (-1, 1)]
    return tuple(strokes), tuple(parts)
