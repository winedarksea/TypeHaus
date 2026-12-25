"""The snow drift a taller roof casts on the lower one dying into its wall (ASCE 7-16 §7.7.1).

Derived for a roof ``wall_abutment`` joined to a taller wall under a higher roof; an authored
drift (``preferences.toml [structural] roof_beam_*``, ``engineering/snow_drift.py``) is a
different subject and stays its own. A roof in a re-entrant corner takes one drift per face
line; where two overlap the deeper governs, they are not added. Figure 7.6-1's height,
leeward off the upper roof's length square to the wall and 0.75 of it windward off the lower
roof's, the larger; capped by the clear height ``h_c`` over the balanced snow. Figure 7.7-2's
triangle: peak at the wall. The lower roof's flat-roof snow is taken unreduced for slope
(C_s = 1), the safe side for h_b in a truss order. Oracle:
``houses/starter/notes/garage_reads.md`` §4.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.quantities import M_PER_FT
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.roof_snow import flat_roof_snow_psf, roof_snow_thermal_factor

_MIN_FETCH_FT = 25.0
_WINDWARD = 0.75
_EXEMPT = 0.2  # h_c / h_b under this: no drift
_REACH_M = 1.0
_ONE_FACE_M = 0.15  # walls whose faces are this near one line cast one drift


@dataclass(frozen=True)
class StepDrift:
    """One lower roof's drift triangle, square to the wall it dies into."""

    roof: str
    upper: str
    walls: tuple[str, ...]
    case: str  # "leeward" | "windward"
    fetch_ft: float
    ground_psf: float
    balanced_psf: float
    density_pcf: float
    clear_height_ft: float
    height_ft: float
    width_ft: float
    #: The wall's face, and the outward unit normal the triangle decays along.
    origin: tuple[float, float]
    normal: tuple[float, float]

    @property
    def peak_psf(self) -> float:
        return self.height_ft * self.density_pcf

    def distance_ft(self, point) -> float:
        return ((point[0] - self.origin[0]) * self.normal[0]
                + (point[1] - self.origin[1]) * self.normal[1]) / M_PER_FT

    def surcharge_psf(self, point) -> float:
        """The surcharge over the balanced snow at a plan point (m)."""
        at = max(self.distance_ft(point), 0.0)
        return self.peak_psf * max(0.0, 1.0 - at / self.width_ft)


def surcharge_psf(drifts, point) -> float:
    """The deepest of a roof's ``drifts`` at a plan point (m)."""
    return max((drift.surcharge_psf(point) for drift in drifts), default=0.0)


def mean_psf(drifts, a, b) -> float:
    """:func:`surcharge_psf` averaged along the segment ``a``..``b`` (plan points, m)."""
    n = 48
    return sum(surcharge_psf(drifts, (a[0] + (b[0] - a[0]) * (i + 0.5) / n,
                                      a[1] + (b[1] - a[1]) * (i + 0.5) / n))
               for i in range(n)) / n


def drift_height_ft(fetch_ft: float, ground_psf: float) -> float:
    """Figure 7.6-1: ``0.43 l_u^(1/3) (p_g + 10)^(1/4) - 1.5``."""
    return max(0.43 * max(fetch_ft, _MIN_FETCH_FT) ** (1 / 3)
               * (ground_psf + 10.0) ** 0.25 - 1.5, 0.0)


def snow_density_pcf(ground_psf: float) -> float:
    """Eq. 7.7-1: ``0.13 p_g + 14``, at most 30 pcf."""
    return min(0.13 * ground_psf + 14.0, 30.0)


def drifts_on(model, tag: str) -> tuple[StepDrift, ...]:
    """The drift against each face line roof ``tag`` dies into, deepest first; empty with no
    ground snow stated."""
    site = getattr(model.plan.project, "site", None)
    ground = getattr(site, "ground_snow_load_psf", None)
    roof = next((r for r in model.roofs if r.tag == tag), None)
    if not ground or roof is None:
        return ()
    found = [_drift(model, roof, *face, float(ground)) for face in _faces(model, roof)]
    return tuple(sorted((d for d in found if d is not None), key=lambda d: -d.peak_psf))


def _faces(model, roof) -> list[tuple[list, tuple[float, float], tuple[float, float]]]:
    """``(walls, a point on the face, outward normal)`` per face line the roof dies into."""
    faces: list[tuple[list, tuple[float, float], tuple[float, float]]] = []
    for tag in sorted({j.wall for j in roof.junctions if j.dormer is None and j.wall}):
        if (wall := model.wall(tag)) is None:
            continue
        origin = next(j.p0 for j in roof.junctions if j.dormer is None and j.wall == tag)[:2]
        _o, _t, normal, _run = wall_frame(wall)
        lo, hi = _span(roof.footprint, normal)
        here = origin[0] * normal[0] + origin[1] * normal[1]
        if hi - here < here - lo:
            normal = (-normal[0], -normal[1])
        for walls, point, facing in faces:
            if normal[0] * facing[0] + normal[1] * facing[1] > 0.999 and abs(
                    (origin[0] - point[0]) * facing[0]
                    + (origin[1] - point[1]) * facing[1]) <= _ONE_FACE_M:
                walls.append(wall)
                break
        else:
            faces.append(([wall], tuple(origin), normal))
    return faces


def _span(ring, axis) -> tuple[float, float]:
    values = [x * axis[0] + y * axis[1] for x, y in ring]
    return min(values), max(values)


def _drift(model, roof, walls, origin, normal, ground: float) -> StepDrift | None:
    """The larger of the two wind cases against the face line ``walls`` stand on."""
    tags = {wall.tag for wall in walls}
    hi = _span(roof.footprint, normal)[1]
    here = origin[0] * normal[0] + origin[1] * normal[1]
    ends = [p for j in roof.junctions if j.dormer is None and j.wall in tags
            for p in (j.p0, j.p1)]
    upper = _upper(model, roof, ends, normal, here)
    if upper is None:
        return None
    balanced = flat_roof_snow_psf(ground, roof_snow_thermal_factor(model, roof))
    density = snow_density_pcf(ground)
    depth = balanced / density
    clear = (min(_top(upper, p, normal) - p[2] for p in ends) / M_PER_FT) - depth
    if clear <= 0.0 or clear / depth < _EXEMPT:
        return None
    u0, u1 = _span(upper.footprint, normal)
    cases = [("leeward", (u1 - u0) / M_PER_FT, 1.0),
             ("windward", (hi - here) / M_PER_FT, _WINDWARD)]
    case, fetch, full = max(((name, fetch, share * drift_height_ft(fetch, ground))
                             for name, fetch, share in cases), key=lambda c: c[2])
    if full <= 0.0:
        return None
    height = min(full, clear)
    width = 4.0 * full if full <= clear else min(4.0 * full * full / clear, 8.0 * clear)
    return StepDrift(roof.tag, upper.tag, tuple(w.tag for w in walls), case, fetch, ground,
                     balanced, density, clear, height, width, origin, normal)


def _upper(model, roof, ends, normal, here: float):
    """The roof over the wall the lower one dies into: standing back of the face, higher."""
    best = None
    for other in model.roofs:
        if other.tag == roof.tag or other.host_roof or not other.planes:
            continue
        lo, hi = _span(other.footprint, normal)
        if not lo < here - _REACH_M or hi < here - _REACH_M:
            continue
        along = (-normal[1], normal[0])
        a0, a1 = _span(other.footprint, along)
        if all(not a0 <= p[0] * along[0] + p[1] * along[1] <= a1 for p in ends):
            continue
        if min(_top(other, p, normal) - p[2] for p in ends) > 0.0 and (
                best is None or other.ridge_z_m > best.ridge_z_m):
            best = other
    return best


def _top(upper, point, normal) -> float:
    """The upper roof's plane a hair back of the wall face over ``point``."""
    from shapely.geometry import Point, Polygon

    x, y = point[0] - normal[0] * 0.05, point[1] - normal[1] * 0.05
    plane = min(upper.planes, key=lambda p: Polygon(p.outline).distance(Point(x, y)))
    return plane.z_at(x, y)
