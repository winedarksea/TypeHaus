"""The ground a member stands in and the wind is measured from: the LOWEST finished ground
nearby, one rule at two reaches. An embedment is lost to a hole within the frost reach of it;
the wind's height is over the ground within ``wind.ADJACENT_GROUND_FT``, as the building's is.

``Site.grade`` alone credits soil a court, a walkout or a sloping yard has taken away; the
lowest spot anywhere on the site measures a porch's wind from a hole on the other side of the
house. ``resolve/site_earth.local_grade_elevation_m`` is the reading used for frost cover and
burial, and it is used here: an open excavation within reach, or a lower grade station.

Oracle: ``houses/catlin/notes/north_entry_piers.md`` §8b (the wind height) and
``entry_column_base_fixity.md`` §10 (the embedment).
"""

from __future__ import annotations

from typing import Any

_FT = 0.3048


def _lowest_ft(model: Any, ring_m: Any, **reach: float) -> tuple[float, str]:
    """``(elevation ft, what set it)`` of the lowest ground over or beside a plan ring."""
    from typehaus.resolve.site_earth import local_grade_elevation_m

    level, source = local_grade_elevation_m(model, [(x, y) for x, y in ring_m], **reach)
    return level / _FT, source or "Site.grade"


def wind_ground_ft(model: Any, ring_m: Any) -> tuple[float, str]:
    """The ground a wind height is measured from, for what covers this plan ring."""
    from typehaus.wind import ADJACENT_GROUND_FT

    return _lowest_ft(model, ring_m, reach_m=ADJACENT_GROUND_FT * _FT)


def ring_about_m(points_m: Any) -> list[tuple[float, float]]:
    """The box around plan points, a foot proud, for members that have no outline."""
    xs, ys = zip(*points_m, strict=True)
    x0, x1, y0, y1 = min(xs) - _FT, max(xs) + _FT, min(ys) - _FT, max(ys) + _FT
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def column_ground_ft(ctx: Any, tag: str) -> tuple[float, str] | None:
    """The lowest ground beside a column's own base (its pad or footing, else the shaft).

    ``None`` where the site states no grade: an embedment has nothing to be measured from.
    """
    from typehaus.model.structure import Footing, Pad

    if getattr(getattr(ctx.plan.project, "site", None), "grade", None) is None:
        return None
    post = ctx.plan.by_tag(tag)
    base = ctx.plan.by_tag(getattr(post, "supported_by", "") or "")
    if not isinstance(base, Pad):
        base = next((e for e in ctx.plan.all_elements()
                     if isinstance(e, Footing) and e.under == tag), None)
    solid = ctx.model.by_tag(base.tag) if base is not None else None
    ring = getattr(solid, "outline", None) or ring_about_m([post.position.xy_m])
    return _lowest_ft(ctx.model, ring)
