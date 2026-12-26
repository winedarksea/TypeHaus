"""The layout against the arithmetic it replaced: ``area / spacing`` (decision #75 D3).

Before the layout, ``takeoff/reinforcement.py`` billed a spaced bar as ``area / spacing`` over
the plane it lies in — the run length cancels. That arithmetic survives here as a
TOLERANCE ORACLE. The layout counts ``ceil(L/s) + 1`` bars where the area reads ``L/s``, so
the expected count is one bar per layer over the area figure, ±1 bar per layer for the ceil
and the cover strip the area ignores: ``[area/s − 1, area/s + 2]`` bars a layer, each bar
the longest the role lays. A layout that dropped a row, doubled a face or ran bars through
the cover lands outside it. Two things the old arithmetic never knew are taken out first:
the leg of a vertical continued into the pour below, and the part of a mat's outline that a
larger overlapping pour reinforces instead. A mat's area is taken inside its cover: on a long
mat whose bars run the short way (FT-SG-S, 34 bars of 94" in 100") the cover strip is worth
~1.5 bars, not the one the band allows. A zoned role (``BarSpec.zone``) is end pieces by
design and has no area figure; ``test_rebar_layout_oracle`` counts FT-SG-S's bar for bar.
"""

from __future__ import annotations

from collections import defaultdict

from typehaus.model.enums import LayerFunction
from typehaus.resolve.geometry import polygon_area
from typehaus.resolve.rebar.beams import BEAM_ROLES
from typehaus.resolve.rebar.walls import _rows, _top_fn, structure_layer, wall_frame
from typehaus.resolve.solid_categories import in_slab_family

_M_TO_FT = 1.0 / 0.3048
_SPACED = {"vertical", "horizontal", "top-x", "top-y", "bottom-x", "bottom-y"}


def _wall_area_m2(model, wall) -> float:
    """The old module's face: run × mean height of the concrete band, less openings."""
    from typehaus.resolve.geometry import length, sub

    run = length(sub(wall.axis[1], wall.axis[0]))
    layer = next(ly for ly in wall.layers if ly.function == LayerFunction.STRUCTURE.value)
    z0, z1 = layer.band(wall)
    top = ((wall.top_z0_m or z1) + (wall.top_z1_m or z1)) / 2.0
    area = run * (min(z1, top) - z0)
    for o in model.openings:
        if o.host_wall == wall.tag:
            area -= o.width_m * o.height_m
    return max(0.0, area)


def _solid_area_m2(model, solid, cover_m: float = 0.0) -> float:
    from shapely.geometry import Polygon

    own = Polygon(solid.outline)
    area = abs(polygon_area(list(solid.outline))) - sum(
        abs(polygon_area(list(v))) for v in solid.voids)
    if cover_m:
        area -= own.area - own.buffer(-cover_m, join_style="mitre").area
    reinforced = {s.host_tag for s in model.rebar}
    for other in model.solids:
        if (other.tag != solid.tag and other.tag in reinforced and not other.derived
                and (other.category in ("footing", "pad") or in_slab_family(other.category))
                and other.z0_m < solid.z1_m and solid.z0_m < other.z1_m
                and (Polygon(other.outline).area, other.tag) > (own.area, solid.tag)):
            area -= own.intersection(Polygon(other.outline)).area
    return area


def _leaves(bar, solid) -> bool:
    from shapely.geometry import Point, Polygon

    ring = Polygon(solid.outline).buffer(1e-3)
    return any(not ring.contains(Point(p[0], p[1])) for p in bar.path)


def _spacing_m(entry, wall, spec) -> float | None:
    """The authored spacing, or the one a wall's stated rows imply."""
    if entry.spacing is not None:
        return entry.spacing.meters
    if (wall is None or entry.role != "horizontal" or (entry.count or 0) < 2
            or any(e.role in BEAM_ROLES for e in spec.bars)):
        return None
    frame, _ = wall_frame(wall, structure_layer(wall))
    rows = _rows(entry, frame, 0.0, 0.0, _top_fn(wall, frame))
    return (rows[-1] - rows[0]) / (entry.count - 1)


def test_every_spaced_role_is_within_one_bar_per_layer_of_area_over_spacing(
        catlin_model_ro) -> None:
    model = catlin_model_ro
    plan = model.plan
    misses: list[str] = []
    checked = 0
    for rebar_set in model.rebar:
        element = plan.by_tag(rebar_set.host_tag)
        spec = element.reinforcement
        if spec is None:
            continue  # only derived STHD bars (resolve/rebar/strap_bars.py), no spacing
        placed: dict[str, float] = defaultdict(float)
        longest: dict[str, float] = defaultdict(float)
        wall = model.wall(rebar_set.host_tag)
        host = None if wall is not None else next(
            s for s in model.solids if s.tag == rebar_set.host_tag)
        for bar in rebar_set.bars:
            if "/sthd/" in bar.key:
                continue  # an STHD's own bar, laid beside the spaced rows
            if host is not None and _leaves(bar, host):
                continue  # a ``continues_into`` splice: it bills, the area never knew it
            below = 0.0
            if wall is not None and bar.role == "vertical":
                below = max(0.0, wall.z0_m - min(p[2] for p in bar.path))
            # By role AND size: a mat's ``count`` edge row shares its role with the spaced one.
            key = (bar.role, bar.bar)
            placed[key] += bar.placed_length_m - below
            longest[key] = max(longest[key], bar.placed_length_m + bar.lap_length_m)
        if wall is not None:
            area = _wall_area_m2(model, wall)
        else:
            cover = spec.cover.meters if spec.cover is not None else 0.0
            area = _solid_area_m2(model, next(s for s in model.solids
                                              if s.tag == rebar_set.host_tag), cover)
        for entry in spec.bars:
            spacing_m = _spacing_m(entry, wall, spec)
            if entry.role not in _SPACED or spacing_m is None or entry.zone is not None:
                continue
            area_here = area
            layers = max(1, entry.layers)
            bar = longest[(entry.role, entry.bar)]
            expected = area_here / spacing_m * layers
            tolerance = layers * bar
            got = placed[(entry.role, entry.bar)]
            checked += 1
            if not expected - tolerance - 1e-6 <= got <= expected + 2 * tolerance + 1e-6:
                misses.append(f"{rebar_set.host_tag} {entry.role} #{entry.bar}: laid "
                              f"{got * _M_TO_FT:.1f} LF, area/spacing "
                              f"{expected * _M_TO_FT:.1f} LF, tolerance "
                              f"{tolerance * _M_TO_FT:.1f} LF")
    assert checked > 45  # a coverage floor: 49 spaced roles since W-GF-N-DR retired (2026-09-23)
    assert not misses, "\n".join(misses)
