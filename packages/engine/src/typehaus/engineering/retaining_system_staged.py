"""Staged backfill: the court is a structure while it is being filled (free body §13).

The completed body's sliding row assumes every retained side full. While they are filled, a
side may stand higher than another. Each retained side is taken at a fill fraction f of its
H on a grid (2" steps under RULE_FT, else twelfths): earth thrust ½ K0 γ (H f)² over that
side's projected width (the apron comes later), the soil on its heel to its fill line, the
corner squares at the lower of their two sides. The spliced braced walls stand EMPTY until
their tops are braced and add their concrete only, as in the completed body.

**The permitted sequence is part of the design**: the row grades the worst stage the rule
allows — no retained side more than :data:`RULE_FT` above another (else :data:`RULE` of its
height) — and the drawing's backfill note (AN-SG-BACKFILL) states that rule.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass

from typehaus.engineering.retaining_system_body import STONE_PCF, Body, _exterior

#: The rule as a fraction of H on a grid of twelfths, graded only when RULE_FT is None.
RULE = 0.5
_GRID = tuple(i / 12.0 for i in range(13))
#: The field rule graded (AN-SG-BACKFILL, free body §15e): no retained side more than 3'-0"
#: above another. The grid steps 2" down from full height, so a whole-foot difference lies on
#: it. The note prints four 8" lifts (2'-8"), 4" inside it.
RULE_FT: float | None = 3.0
_STEP_FT = 2.0 / 12.0


def _rule_and_grid(height_ft: float) -> tuple[float, tuple[float, ...]]:
    if RULE_FT is None:
        return RULE, _GRID
    step = _STEP_FT / height_ft
    grid = {max(0.0, 1.0 - k * step) for k in range(int(1.0 / step) + 2)} | {0.0}
    return RULE_FT / height_ft + 1e-9, tuple(sorted(grid))


def _split(body: Body, members, stem_ft: float  # type: ignore[no-untyped-def]
           ) -> tuple[list[tuple[float, float, tuple[int, ...]]], float]:
    """``([(soil sf, column sf, members it stands beyond)], weight of everything else)``."""
    soil = next(p for p in body.prisms if p.label == "heel soil")
    column = next((p for p in body.prisms if p.label == "heel soil:drain column"), None)
    halves = [_exterior(m, stem_ft) for m in members]
    regions: dict[tuple[int, ...], list[float]] = {}
    pieces = [soil.shape] if soil.shape.geom_type == "Polygon" else list(soil.shape.geoms)
    for piece in pieces:
        for keys in _keys(len(members)):
            region = piece
            for i, half in enumerate(halves):
                region = region.intersection(half) if i in keys else region.difference(half)
            if region.area > 1e-6:
                col = region.intersection(column.shape).area if column else 0.0
                acc = regions.setdefault(keys, [0.0, 0.0])
                acc[0] += region.area
                acc[1] += col
    rest = sum(p.weight() for p in body.prisms if not p.label.startswith("heel soil"))
    return [(a, c, k) for k, (a, c) in regions.items()], rest


def _keys(n: int):  # type: ignore[no-untyped-def]
    for size in range(1, n + 1):
        yield from itertools.combinations(range(n), size)


@dataclass(frozen=True)
class Stage:
    """One fill stage, every term the sheet prints (``staged_steps``)."""

    fills: tuple[float, ...]
    #: Per push: ``(tag, unit direction, fill height ft, thrust lb)``.
    thrusts: tuple[tuple[str, tuple[float, float], float, float], ...]
    rx: float
    ry: float
    demand: float
    #: Everything but the heel soil (concrete, strut, stems, spliced walls), lb.
    rest: float
    credit: float
    #: Heel soil per region: ``(label, soil sf, drain-column sf, rise ft, column rise ft)``.
    soil_parts: tuple[tuple[str, float, float, float, float], ...]
    soil: float
    weight: float
    friction: float
    fs: float


def staged(body: Body, members, footing_top_ft: float, stem_ft: float,  # type: ignore[no-untyped-def]
           key: tuple[float, tuple[float, float]] | None = None
           ) -> tuple[float, float, float, Stage]:
    """``(worst FS under the rule, worst with one side empty, worst under the rule with the
    spliced braced walls' concrete left out, the governing stage under the rule)``. ``key``:
    a resistance ``(K lb, unit direction)`` that acts along one direction only
    (``directional_fs``)."""
    regions, rest = _split(body, members, stem_ft)
    pushes = list(body.pushes)
    heights = [p.top_ft - body.plane_ft for p in pushes]
    depth = footing_top_ft - body.plane_ft
    column = next((p for p in body.prisms if p.label == "heel soil:drain column"), None)
    col_h = column.z1_ft - column.z0_ft if column else 0.0

    # The grid is every combination of fills, so each term a fill decides is taken once.
    spliced = sum(p.weight() for p in body.prisms
                  if p.label.partition(":")[2] in body.spliced)
    rule, steps = _rule_and_grid(max(heights))
    loads = []  # per push: fill -> (fill height, thrust, its x and y)
    for p, h in zip(pushes, heights, strict=True):
        terms = {}
        for f in steps:
            t = 0.5 * p.efp * (h * f) ** 2 * p.width_ft
            terms[f] = (h * f, t, t * p.direction[0], t * p.direction[1])
        loads.append(terms)
    weighed = [(area, col, keys, area * body.soil_pcf, col * (STONE_PCF - body.soil_pcf))
               for area, col, keys in regions]

    def state(fills: tuple[float, ...]) -> tuple[list, float, float, float, float]:
        rx = ry = 0.0
        terms = [load[f] for load, f in zip(loads, fills, strict=True)]
        for _high, _t, tx, ty in terms:
            rx += tx
            ry += ty
        soil = 0.0
        for _area, _col, keys, per_rise, per_col_rise in weighed:
            low = terms[keys[0]][0]
            for k in keys:
                if terms[k][0] < low:
                    low = terms[k][0]
            rise = low - depth
            if not rise > 0.0:
                rise = 0.0
            soil += per_rise * rise + per_col_rise * (col_h if col_h < rise else rise)
        return terms, rx, ry, (rx * rx + ry * ry) ** 0.5, soil

    def factor(rx: float, ry: float, demand: float, friction: float) -> float:
        if demand < 1.0:
            return float("inf")
        if key is not None:
            return directional_fs((rx, ry), friction, *key)
        return friction / demand

    worst = empty = loop_only = None
    governing_fills: tuple[float, ...] = ()
    for fills in itertools.product(steps, repeat=len(pushes)):
        high = max(fills)
        if not high > 0:
            continue
        _terms, rx, ry, demand, soil = state(fills)
        fs = factor(rx, ry, demand, body.friction * (rest - 0.0 + soil))
        if empty is None or fs < empty:
            empty = fs
        if high - min(fills) <= rule + 1e-9:
            if worst is None or fs < worst:
                worst, governing_fills = fs, fills
            bare = factor(rx, ry, demand, body.friction * (rest - spliced + soil))
            if loop_only is None or bare < loop_only:
                loop_only = bare

    terms, rx, ry, demand, soil = state(governing_fills)
    parts = []
    for area, col, keys in regions:
        rise = max(0.0, min(heights[k] * governing_fills[k] for k in keys) - depth)
        parts.append((" + ".join(pushes[k].tag for k in keys), area, col, rise,
                      min(rise, col_h)))
    weight = rest - 0.0 + soil
    governing = Stage(
        governing_fills,
        tuple((p.tag, p.direction, high, t)
              for p, (high, t, _tx, _ty) in zip(pushes, terms, strict=True)),
        rx, ry, demand, rest, 0.0, tuple(parts), soil, weight, body.friction * weight,
        worst)
    return worst, empty, loop_only, governing



def directional_fs(thrust, friction: float, k: float, direction) -> float:  # type: ignore[no-untyped-def]
    """FS where friction (a disc) and a one-way resistance ``k`` along ``direction`` resist
    the thrust vector: the root of |FS T − k d| = friction."""
    tx, ty = thrust
    tt = tx * tx + ty * ty
    if tt < 1.0:
        return float("inf")
    td = tx * direction[0] + ty * direction[1]
    disc = (k * td) ** 2 - tt * (k * k - friction * friction)
    return (k * td + max(0.0, disc) ** 0.5) / tt
