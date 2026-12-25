"""What the cast columns standing on a free retaining wall's top do to the wall.

``deck_post`` grades a column's own section; its axial load, base shear and base moment then
enter the wall. ``EngineeringContext`` cannot read another calculation's record, so the piers
are read again here (``pier_basis.cast_piers``) and published as fingerprinted inputs. The
wall-top JOINT is ``column_support``'s. A column on a wall braced top and bottom is not read:
that wall is not in ``retaining_wall``'s scope.

Oracle: ``houses/catlin/notes/sunken_garden_retaining_screening.md`` §4A.5.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import replace

from typehaus.engineering.context import EngineeringContext
from typehaus.engineering.item import item_id
from typehaus.engineering.retaining_basis import Surcharge, _geometry
from typehaus.engineering.tier_surcharge import TierLoad
from typehaus.wind import ASD_WIND_FACTOR

_M_PER_FT = 0.3048
#: ASCE 7-16 §2.3.1 on the guard's live load; the wind enters at 1.0W, i.e. ASD / 0.6.
_LIVE_FACTOR = 1.6


def with_tier(column: Surcharge | None, tier: TierLoad | None) -> Surcharge | None:
    """The column's surcharge with the apron's lateral terms laid on it, or either alone."""
    if tier is None:
        return column
    if column is None:
        return tier.surcharge
    lateral = tier.surcharge
    return replace(column, source=f"{column.source}, {lateral.source}",
                   lateral_plf=lateral.lateral_plf, lateral_arm_ft=lateral.lateral_arm_ft,
                   stem_moment_plf=lateral.stem_moment_plf)


def column_surcharges(ctx: EngineeringContext, walls: Iterable) -> dict[str, Surcharge]:
    """``wall tag -> Surcharge`` for the columns on each of ``walls``.

    The axial load, shear and moment are smeared over the wall's run for the rigid body's
    rows; the STEM takes the shear and moment over the columns' 45 degree spreads only.
    """
    from typehaus.engineering.column_support_stem import _shear_asd_lb
    from typehaus.engineering.pier_basis import cast_piers
    from typehaus.model.structure import FoundationWall

    scope = {w.tag for w in walls}
    by_wall: dict[str, list] = {}
    for pier in cast_piers(ctx):
        post = ctx.plan.by_tag(pier.tag)
        wall = ctx.plan.by_tag(getattr(post, "supported_by", None) or "")
        if isinstance(wall, FoundationWall) and wall.tag in scope:
            by_wall.setdefault(wall.tag, []).append(pier)
    out: dict[str, Surcharge] = {}
    for tag, piers in by_wall.items():
        wall = ctx.plan.by_tag(tag)
        run_ft = _wall_run_ft(ctx, wall)
        geometry, _ = _geometry(ctx, wall)
        if not run_ft or geometry is None:
            continue
        h = geometry.stem_height_ft
        dead = live = moment = shear = strength = 0.0
        for pier in piers:
            wind_v, guard_v = _shear_asd_lb(pier)
            wind = (pier.wind_base_moment_lb_ft, wind_v)
            guard = (pier.guard_base_moment_lb_ft, guard_v)
            m, v = max(wind, guard, key=lambda case: case[0] + case[1] * h)
            moment, shear = moment + m, shear + v
            strength += max((wind[0] + wind[1] * h) / ASD_WIND_FACTOR,
                            (guard[0] + guard[1] * h) * _LIVE_FACTOR)
            dead, live = dead + pier.dead_unplanted_lb, live + pier.service_lb - (
                pier.dead_unplanted_lb)
        out[tag] = Surcharge(
            axial_plf=dead / run_ft, live_plf=live / run_ft, moment_plf=moment / run_ft,
            shear_plf=shear / run_ft,
            stem_strength_plf=strength / _spread_ft(ctx, tag, piers, h, run_ft),
            # A column sits on the stem, so its axis is the stem's own.
            arm_ft=geometry.toe_ft + geometry.stem_thickness_ft / 2.0,
            source=", ".join(item_id("deck_post", p.tag) for p in piers))
    return out


def _spread_ft(ctx: EngineeringContext, wall_tag: str, piers: list, stem_ft: float,
               run_ft: float) -> float:
    """The length of stem base the columns bend: 45 degrees each side down the stem, joined
    where they lap and stopped at the pour's ends (``column_support_stem``'s own reading)."""
    from typehaus.engineering.column_support_stem import pour_extents_in

    spans = []
    for pier in piers:
        ends = pour_extents_in(ctx, wall_tag, pier)
        if ends is None:
            continue
        # From the pour's own start, so two columns' spans share an origin.
        at, reach = ends[0] / 12.0, pier.diameter_in / 24.0 + stem_ft
        spans.append((max(at - reach, 0.0), min(at + reach, (ends[0] + ends[1]) / 12.0)))
    total, top = 0.0, -math.inf
    for lo, hi in sorted(spans):
        total, top = total + max(hi - max(lo, top), 0.0), max(top, hi)
    return min(total, run_ft) if total > 0.0 else run_ft


def _wall_run_ft(ctx: EngineeringContext, wall) -> float | None:  # type: ignore[no-untyped-def]
    """The wall's plan length, for smearing a point load over it. ``None`` when unknown."""
    from typehaus.engineering.pier_basis import _node_positions

    nodes = _node_positions(ctx)
    start, end = nodes.get(wall.start_node), nodes.get(wall.end_node)
    return None if start is None or end is None else math.dist(start, end) / _M_PER_FT
