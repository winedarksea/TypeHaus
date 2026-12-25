"""Shared primitives for the structural permit sheets S-100/S-101.

Notation (feet-and-inches, bearing elevations) and the handful of plan-geometry helpers
both structural sheet builders need. Keeping them here rather than in ``_shared`` keeps the
architectural plan family and the structural sheet family independent.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.typography import feet_inches_8th, level_feet_inches
from typehaus.model.assembly import FramingSpec
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof

if TYPE_CHECKING:
    from typehaus.engineering.snow_drift import DriftReach

M_TO_FT = 3.280839895013123
IN_PER_FT = 12.0


def feet_inches(meters: float) -> str:
    """``12'-6 1/4"``: to the eighth, or to the sixteenth a length was made to."""
    total = meters / M_PER_IN
    made_to_16ths = abs(total * 16.0 - round(total * 16.0)) < 0.02
    return feet_inches_8th(total, 16) if made_to_16ths else feet_inches_8th(total)


def inches(meters: float) -> str:
    """Thickness notation to the sixteenth, e.g. ``8"`` / ``3-1/2"`` / ``5/16"``."""
    return inches_text(meters / M_PER_IN)


SIXTEENTHS_PER_INCH = 16


def inches_text(total_inches: float) -> str:
    ticks = round(total_inches * SIXTEENTHS_PER_INCH)
    whole, remainder = divmod(abs(ticks), SIXTEENTHS_PER_INCH)
    sign = "-" if ticks < 0 else ""
    if remainder == 0:
        return f"{sign}{whole}\""
    numerator, denominator = remainder, SIXTEENTHS_PER_INCH
    while numerator % 2 == 0:
        numerator //= 2
        denominator //= 2
    return f"{sign}{whole}-{numerator}/{denominator}\"" if whole else \
        f"{sign}{numerator}/{denominator}\""


def elevation_text(meters: float) -> str:
    """Elevation off the project datum in feet and inches, as the sections print a level."""
    return level_feet_inches(meters / M_PER_IN)


def elevation_feet(meters: float) -> str:
    """Elevation in decimal feet off the project datum (the zero floor level, not grade):
    the site plan's surveying convention."""
    return f"{meters * M_TO_FT:+.2f}'"


def outline_center(outline) -> tuple[float, float]:
    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def outline_bbox(outline) -> tuple[float, float, float, float]:
    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    return min(xs), min(ys), max(xs), max(ys)


def bboxes_overlap(a: tuple[float, float, float, float],
                   b: tuple[float, float, float, float], tolerance: float = 0.0) -> bool:
    return (a[0] <= b[2] + tolerance and b[0] <= a[2] + tolerance
            and a[1] <= b[3] + tolerance and b[1] <= a[3] + tolerance)


def point_in_bbox(point: tuple[float, float],
                  box: tuple[float, float, float, float]) -> bool:
    return box[0] <= point[0] <= box[2] and box[1] <= point[1] <= box[3]


def outline_area_m2(outline) -> float:
    """Shoelace area of a plan ring (rings are simple, → resolve.model.Ring)."""
    if len(outline) < 3:
        return 0.0
    total = 0.0
    for index, (x0, y0) in enumerate(outline):
        x1, y1 = outline[(index + 1) % len(outline)]
        total += x0 * y1 - x1 * y0
    return abs(total) / 2.0


def wall_center(wall) -> tuple[float, float]:
    (x0, y0), (x1, y1) = wall.axis
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def wall_length_m(wall) -> float:
    (x0, y0), (x1, y1) = wall.axis
    return ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5


def truss_heel_note(spec: FramingSpec) -> str | None:
    """``STANDARD HEEL`` for an unauthored truss heel; else the height and where it is taken.

    The heel is measured at the outside face of bearing (decision #108), and that is printed
    with the number because a plant reading it at the wall line builds a different truss.
    """
    if spec.roof_frame != "truss":
        return None
    if spec.heel_height is None:
        return "STANDARD HEEL"
    return f"HEEL {inches(spec.heel_height.meters)} AT OUTSIDE FACE OF BEARING"


def roof_snow_drift(model: ResolvedModel, roof: ResolvedRoof,
                    preferences: object) -> DriftReach | None:
    """The authored drift on ``roof`` as ``structural.truss_reactions`` grades it, or ``None``."""
    from typehaus.engineering.registry import EngineeringContext
    from typehaus.engineering.roof_beam import compute
    from typehaus.engineering.snow_drift import drift_reach

    if not drifted_design_snow_psf(preferences):
        return None
    def records() -> tuple:  # holds ``preferences`` so its id stays its own
        ctx = EngineeringContext(plan=model.plan, model=model, preferences=preferences)
        return preferences, {record.item_id: record for record in compute(ctx)}

    kept = memo(model, ("roof_beam_records", id(preferences)), records)[1]
    return drift_reach(model, preferences, kept, roof)


def drifted_design_snow_psf(preferences: object) -> float | None:
    """The house's authored design snow for a roof-carrying beam (``roof_beam_snow_psf``)."""
    psf = getattr(getattr(preferences, "structural", None), "roof_beam_snow_psf", None)
    return float(psf) if psf else None


@dataclass(frozen=True)
class TrussSnow:
    """One truss's own snow: the flat-roof load plus the deepest drift on it, psf."""

    key: str
    flat_psf: float
    drift_psf: float

    @property
    def total_psf(self) -> float:
        return self.flat_psf + self.drift_psf


def truss_snow(model: ResolvedModel, roof: ResolvedRoof,
               preferences: object) -> list[TrussSnow]:
    """Every truss of ``roof`` with the snow IT carries; empty with no truss or ground snow.

    The drift is placed at each station (``truss_on_beam.drift_triangle``, the reading the
    beams' bearing is graded on). A drift authored as an average alone holds every truss in
    its reach to that average.
    """
    from typehaus.engineering.registry import EngineeringContext
    from typehaus.engineering.truss_on_beam import drift_triangle
    from typehaus.resolve.roof_snow import flat_roof_snow_psf, roof_snow_thermal_factor
    from typehaus.resolve.step_drift import drifts_on, surcharge_psf

    trusses = [m for m in roof.members if m.category == "roof_truss"]
    ground = getattr(getattr(model.plan.project, "site", None), "ground_snow_load_psf", None)
    if not trusses or not ground:
        return []
    flat = flat_roof_snow_psf(float(ground), roof_snow_thermal_factor(model, roof))
    along = 0 if roof.ridge_direction == "x" else 1
    added = {m.child_key: 0.0 for m in trusses}
    reach = roof_snow_drift(model, roof, preferences)
    if reach is not None:
        ctx = EngineeringContext(plan=model.plan, model=model, preferences=preferences)
        source = (roof if reach.whole else
                  next(r for r in model.roofs if r.tag == reach.source))
        triangle = drift_triangle(ctx, source)
        average = max((drifted_design_snow_psf(preferences) or 0.0) - flat, 0.0)
        for m in trusses:
            if triangle is not None:
                added[m.child_key] = triangle.surcharge_psf(m.p0[along])
            elif reach.whole or m.child_key.strip().lower() in reach.trusses:
                added[m.child_key] = average
    elif steps := drifts_on(model, roof.tag):
        # Each drift falls in a straight line off its wall, so a truss's deepest is at an end.
        added = {m.child_key: max(surcharge_psf(steps, m.p0), surcharge_psf(steps, m.p1))
                 for m in trusses}
    return [TrussSnow(m.child_key, flat, added[m.child_key]) for m in trusses]
