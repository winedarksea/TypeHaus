"""The line a shear panel stands on, and what the model puts across the band above it.

Read by ``lateral_band`` and ``lateral_band_slats``, which grade that band, by ``lateral_system``,
and by ``wood_roof_post``, whose post takes a slat band's push. ``notes/canopy_west_band.md`` §3."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

_M_PER_FT = 0.3048
#: How far off the wall's line a strap or a collector may stand and still be ON it, ft.
_ON_LINE_FT = 0.5


def _line(ctx: Any, wall: Any) -> tuple[tuple[float, float], tuple[float, float]] | None:
    from typehaus.engineering.lateral_lines import _ends_ft

    return _ends_ft(ctx, wall)


def _offset_and_station(line, x: float, y: float) -> tuple[float, float]:
    (x0, y0), (x1, y1) = line
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    return abs((x - x0) * uy - (y - y0) * ux), (x - x0) * ux + (y - y0) * uy


def collector_on(ctx: Any, spec: Any, line) -> Any | None:
    """The DiaphragmSpec collector beam running along the wall's line, or ``None``."""
    for tag in getattr(spec, "collector_refs", ()) or ():
        beam = ctx.plan.by_tag(tag)
        ends = [ctx.plan.by_tag(getattr(beam, n, "") or "") for n in ("start_node", "end_node")]
        if beam is None or any(getattr(e, "position", None) is None for e in ends):
            continue
        offsets = [_offset_and_station(line, *(c / _M_PER_FT for c in e.position.xy_m))[0]
                   for e in ends]
        if max(offsets) <= _ON_LINE_FT:
            return beam
    return None


def _beam_z_ft(beam: Any) -> tuple[float, float]:
    from typehaus.resolve.framing.profiles import cross_section

    top = float(beam.top_elevation.inches) / 12.0
    return top - (cross_section(beam.size).depth_m or 0.0) / _M_PER_FT, top


@dataclass(frozen=True)
class SlatBand:
    """A slat band on a wall's line and the one force it is graded on."""

    band: Any
    layout: Any
    shear_lb: float
    crossing: int  # slats crossing mid-band in one bay

    @property
    def per_end_lb(self) -> float:
        """``h``: a slat's horizontal component at each end."""
        return self.shear_lb / 2.0 / self.crossing

    @property
    def slat_lb(self) -> float:
        return self.per_end_lb * math.hypot(1.0, self.layout.braces(0)[0].slope)

    @property
    def vertical_per_end_lb(self) -> float:
        return self.per_end_lb * self.layout.braces(0)[0].slope

    @property
    def angle_degrees(self) -> float:
        """The braced slats' angle above the plates."""
        return math.degrees(math.atan(self.layout.braces(0)[0].slope))

    def landings(self, which: str) -> int:
        """Braced slats of ONE bay landing on ``chord`` | ``sill`` | ``centre`` | ``top``."""
        return sum(1 for s in self.layout.braces(0) if which in (s.low, s.high))

    @property
    def mid_band_ft(self) -> float:
        el, lay = self.band, self.layout
        return (el.base_elevation.meters + lay.plate + lay.height / 2.0) / _M_PER_FT

    @property
    def chord_landing_ft(self) -> float:
        """Force centroid of the chord landings, all carrying the same end force."""
        landings = [s.elevation(s.u0) for s in self.layout.braces(0) if s.low == "chord"]
        if not landings:
            return self.mid_band_ft  # zero chord push; the lever has no effect
        return (self.band.base_elevation.meters + self.layout.plate
                + sum(landings) / len(landings)) / _M_PER_FT

    def chord_push_lb(self) -> float:
        """A compression bay's outward push on its chord, at their landing centroid (note §3f)."""
        return self.landings("chord") * self.per_end_lb

    def couple_lb_ft(self) -> float:
        """The two bays' top landings on the header: equal, opposite, mirrored (note §3h)."""
        lay = self.layout
        top = [s for s in lay.braces(0) if s.high == "top"]
        if not top:
            return 0.0
        centroid = sum((lay.height + s.c) / s.slope for s in top) / len(top)
        lever = 2.0 * (lay.width + lay.centre_half - centroid) / _M_PER_FT
        return len(top) * self.vertical_per_end_lb * lever


def slat_band_on(ctx: Any, wall: Any, line, panel_top_ft: float, soffit_ft: float,
                 shear_lb: float) -> SlatBand | None:
    """The SlatBrace on ``wall``'s line reaching panel top to soffit, laid out, or ``None``."""
    from typehaus.model.braces import SlatBrace
    from typehaus.resolve.slat_braces import slat_layout

    for el in ctx.plan.all_elements():
        if not isinstance(el, SlatBrace):
            continue
        ends = [_offset_and_station(line, *(c / _M_PER_FT for c in p.xy_m))[0]
                for p in (el.start, el.end)]
        z0, z1 = el.base_elevation.inches / 12.0, el.top_elevation.inches / 12.0
        if max(ends) > _ON_LINE_FT or z0 > panel_top_ft + 0.25 or z1 < soffit_ft - 0.25:
            continue
        layout = slat_layout(el)
        crossing = layout.crossing_mid(0) if layout is not None else 0
        if crossing:
            return SlatBand(el, layout, shear_lb, crossing)
    return None


def band_for_wall(ctx: Any, wall: Any, roof_tag: str, shear_lb: float) -> SlatBand | None:
    """``slat_band_on`` from a wall and its roof, for ``wood_roof_post``."""
    spec = getattr(ctx.plan.by_tag(roof_tag), "diaphragm", None)
    line = _line(ctx, wall) if wall is not None else None
    if spec is None or line is None or wall.base_elevation is None or wall.top is None:
        return None
    collector = collector_on(ctx, spec, line)
    if collector is None:
        return None
    soffit_ft, _ = _beam_z_ft(collector)
    top_ft = (wall.base_elevation.inches + wall.top.inches) / 12.0
    return slat_band_on(ctx, wall, line, top_ft, soffit_ft, shear_lb)
