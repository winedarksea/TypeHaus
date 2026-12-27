"""The uniform line load on a wall header, walked down the stack.

What a published load table's Allowable Total Load (plf) is read against: the takedown on
``HeaderCondition``'s own roofs, floors and walls above, at each one's tributary to this
wall's line. Floor psf is ``typehaus.loads``', roof psf ``roof_snow.roof_load``'s; a roof's eave
tail is levered onto its wall. Walls above are their resolved assemblies, or ``_WALL_PSF`` where
a layer states no density (the basis names that wall), heaviest per storey. The header's own
weight and the short wall over it are left out: the table's capacity is net of self weight and
the rest is a few plf.

A point load or stair ledger in the span is outside a uniform row, so it returns a reason, as
does anything not derivable. Oracle: ``houses/catlin/notes/header_spans_r602_7.md`` §5b.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.loads import (
    FLOOR_DEAD_LOAD_PSF,
    FLOOR_LIVE_LOAD_PSF,
    ROOF_DEAD_PSF,
)
from typehaus.quantities import M_PER_FT
from typehaus.resolve.assembly_weight import wall_line_plf
from typehaus.resolve.floor_shape import storey_points
from typehaus.resolve.roof_snow import RoofLoad, roof_load

_TOL_M = 0.0127
#: A stud wall sheathed with gypsum both faces (ASCE 7-16 Table C3.1-1a: wood studs 4 psf at
#: 2x4, 5 taken at 2x6, gypsum board 2.2 psf per 1/2" a face, rounded up).
_WALL_PSF = 10.0


@dataclass(frozen=True)
class HeaderLineLoad:
    dead_plf: float
    live_plf: float
    snow_plf: float
    basis: str

    @property
    def governing_plf(self) -> float:
        """The largest ASCE 7-16 §2.4.1 ASD combination of these three."""
        dead, live, snow = self.dead_plf, self.live_plf, self.snow_plf
        return max(dead + live, dead + snow, dead + 0.75 * (live + snow))


def assumed_weight(tag: str) -> str:
    """The words for a wall taken at ``_WALL_PSF``."""
    return f"{tag} assumed at {_WALL_PSF:g} psf, its layers state no weight"


def _tributary(c: float, lines: list[float], edges: tuple[float, float] | None = None
               ) -> float | None:
    """Metres of deck this line carries: halfway to its nearest bearing line each side. On a side
    with none, the tail ``a`` to the deck's edge, by moments about the span ``L`` behind it:
    a + a^2 / 2L. The far side's own tail relieves nothing."""
    left = [line for line in lines if line < c - _TOL_M]
    right = [line for line in lines if line > c + _TOL_M]
    if not any(abs(line - c) <= _TOL_M for line in lines) or not (left or right):
        return None
    before, after = c - max(left) if left else 0.0, min(right) - c if right else 0.0
    if left and right or edges is None:
        return (before + after) / 2
    span, tail = before + after, max(0.0, edges[1] - c if left else c - edges[0])
    return (span + tail) ** 2 / (2 * span)


def _roof_tributary(index, tag: str, axis: int, c: float) -> float | None:
    roof = index.plan.by_tag(tag)
    if (0 if roof.ridge_direction == "y" else 1) != axis:
        return None
    lines = [line for ref in roof.bearing_refs
             if (line := index._line_coordinate(ref, axis)) is not None]
    resolved = next((r for r in index.model.roofs if r.tag == tag), None)
    for ridge in index._ridge_beams(resolved) if resolved is not None else ():
        if (line := index._line_coordinate(ridge, axis)) is not None:
            lines.append(line)
    across = [p[axis] for p in resolved.footprint] if resolved is not None else []
    return _tributary(c, lines, (min(across), max(across)) if across else None)


def _level_tributary(index, tags: list[str], axis: int, c: float) -> float | None:
    """A floor LEVEL's tributary: each side's longest field, so two fields one side of the
    line meeting inside the span (FS-M-EAST / FS-M-NE at D-B-GYM) count once."""
    lefts: list[float] = [0.0]
    rights: list[float] = [0.0]
    for tag in tags:
        floor = index.plan.by_tag(tag)
        if (0 if floor.joists.direction == "x" else 1) != axis:
            return None
        # An outline-less deck fills its storey: the same fallback as ``LoadIndex._floor_width``.
        storey = index.storey_of.get(tag)
        coords = [p.xy_m[axis] for p in floor.outline] or [
            p[axis] for p in storey_points(index.plan, index.walls.values(), storey)]
        if not coords:
            return None
        lefts.append(max(0.0, c - min(coords)))
        rights.append(max(0.0, max(coords) - c))
    return (max(lefts) + max(rights)) / 2


def _roof_snow(index, tag: str, wall, span, usual: RoofLoad) -> tuple[float, str]:
    """``(psf, what it is)``: a roof under a taller one's step drift takes its own balanced
    snow plus the drift averaged over the header's ``span`` (stations, m)."""
    from typehaus.resolve.step_drift import drifts_on, mean_psf

    drifts = drifts_on(index.model, tag) if span is not None else ()
    if not drifts:
        return usual.variable_psf, ""
    (x0, y0), (x1, y1) = wall.axis
    run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    ends = [(x0 + (x1 - x0) * s / run, y0 + (y1 - y0) * s / run) for s in span]
    mean, balanced = mean_psf(drifts, *ends), drifts[0].balanced_psf
    return (max(usual.variable_psf, balanced) + mean,
            f" at {balanced:.0f} psf balanced snow + {mean:.0f} psf step drift")


def header_line_load(ctx, index, wall, condition, span=None) -> HeaderLineLoad | str:
    """The derived load on the span ``condition`` describes, or why there is none."""
    if condition.point_loads or condition.strips:
        return "a point load or stair ledger stands in the span"
    (x0, _y0), (x1, _y1) = wall.axis
    axis = 0 if abs(x1 - x0) <= _TOL_M else 1
    c = wall.axis[0][axis]
    dead = live = snow = 0.0
    parts: list[str] = []
    roofs = [(tag, _roof_tributary(index, tag, axis, c)) for tag in condition.roofs]
    edges = [(edge.roof, edge.width_m) for edge in condition.edges]
    for tag, trib in [*roofs, *edges]:
        if trib is None:
            why = next((f": {edge.unknown}" for edge in condition.edges
                        if edge.roof == tag and edge.width_m is None), "")
            return f"{tag} has no tributary to this wall's line{why}"
        usual = roof_load(index.plan)
        if isinstance(usual, str):
            return usual
        feet = trib / M_PER_FT
        dead += feet * ROOF_DEAD_PSF
        psf, note = _roof_snow(index, tag, wall, span, usual)
        snow += feet * psf
        parts.append(f"{tag} {feet:.1f}'{note}")
    for level, _kind in condition.floors:
        trib = _level_tributary(index, level.split("+"), axis, c)
        if trib is None:
            return f"{level}'s joists do not span to this wall's line"
        feet = trib / M_PER_FT
        dead += feet * FLOOR_DEAD_LOAD_PSF
        live += feet * FLOOR_LIVE_LOAD_PSF
        parts.append(f"{level} {feet:.1f}'")
    heaviest: dict[str, float] = {}
    assumed: list[str] = []
    for tag in condition.via:
        upper = index.walls[tag]
        plf, _basis = wall_line_plf(ctx, upper)
        if plf is None:
            plf = _WALL_PSF * (upper.z1_m - upper.z0_m) / M_PER_FT
            assumed.append(assumed_weight(tag))
        heaviest[upper.storey] = max(heaviest.get(upper.storey, 0.0), plf)
    walls = sum(heaviest.values())
    dead += walls
    parts.append(f"walls above {walls:.0f} plf" + (f" ({'; '.join(assumed)})" if assumed else ""))
    return HeaderLineLoad(dead, live, snow, ", ".join(parts))
