"""A loose pedestal paper holder: weighted base, post, and a side arm carrying the roll bar."""

from typehaus.model.placeable_symbols._frame import Part, Stroke, circle, line
from typehaus.model.placeable_symbols._round_hardware import round_bar, round_cylinder


def floor_paper_stand(width: float, depth: float, height: float, color: str = "brushed-nickel"
                      ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    """Roll bar across the width along the front (-y); the post stands behind it."""
    base_r = min(width * 0.394, depth / 2)
    post_y = depth / 2 - base_r
    inset = width * 0.04
    bar_r = min(inset, height * 0.03)
    bar_y, bar_z = -depth / 2 + inset, height * 0.857
    end_x, top_z = width / 2 - inset, height * 0.96
    strokes = [circle(0, post_y, base_r), line((-end_x, bar_y), (end_x, bar_y)),
               line((0, post_y), (0, bar_y))]
    parts = [round_cylinder((0, post_y, height * (z0 + z1) / 2), base_r * share,
                            height * (z1 - z0), axis=2, color=color)
             for share, z0, z1 in ((1.0, 0.0, 0.025), (0.7, 0.025, 0.08), (0.35, 0.08, 0.13))]
    parts.append(round_cylinder((0, post_y, height * 0.555), width * 0.042, height * 0.85,
                                axis=2, color=color))
    parts.append(round_cylinder((0, post_y, height * 0.98), height * 0.02, height * 0.04,
                                axis=2, color=color))
    parts.append(round_cylinder((0, bar_y, bar_z), bar_r, 2 * end_x, axis=0, color=color))
    parts.extend(round_bar((0, post_y, top_z), (x, bar_y, bar_z), bar_r / 2, color)
                 for x in (-end_x, end_x))
    return tuple(strokes), tuple(parts)
