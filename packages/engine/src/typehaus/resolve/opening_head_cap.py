"""K6 on a metal-wall window: a steel cap that floors the rainscreen cavity over the head.

The cavity above a window drains, it does not vent. The cap's upstand stands on the foam
face, stripped in; its top crosses the cavity, the head course and both jamb posts, falling
outward; its face leg runs down the girt plane over the head trim's back leg, so water in the
cavity leaves over the head trim and the 1/2" pocket behind the course stays dry
(``notes/opening_flashing_spec.md`` §4). A custom brake from 24 ga PVDF coil.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.flashing_config import FLASHING, FlashingConfig

CAP_PRODUCT = "OPENING_HEAD_CAP"
CAP_UPSTAND_IN = 2.0
CAP_FACE_LEG_IN = 2.5
#: The face leg laps the head trim's back leg by at least this much.
CAP_HEAD_LAP_IN = 1.0


def head_trim_back_leg_in(model, wall) -> float | None:
    """The wall's window head trim's back-leg top above its seat; None with no head trim."""
    from typehaus.model.cladding_trim import TrimCondition
    from typehaus.resolve.cladding_trim.openings import opening_trim

    trim = opening_trim(model, wall, TrimCondition.OPENING_HEAD)
    return max(z for _, z in trim[1].section_in) if trim else None


@dataclass(frozen=True)
class HeadCap:
    start: float
    span: float
    #: (depth, z) from the face leg's foot up to the upstand's top.
    points: tuple[tuple[float, float], ...]
    course_top: float
    head_trim_top: float


def head_cap(model, wall, opening, frame, cfg: FlashingConfig = FLASHING) -> HeadCap | None:
    """The cap's section and span over a seated metal-wall window, or None."""
    from typehaus.resolve.rainscreen_closures import opening_head_spans

    seat = opening.window_seat
    if seat is None or not seat.metal_trim:
        return None
    back_leg = head_trim_back_leg_in(model, wall)
    if back_leg is None:
        return None
    span = next(((s0, s1, z) for o, s0, s1, z in opening_head_spans(model, wall)
                 if o.uid == opening.uid), None)
    if span is None:
        return None
    s0, s1, top = span
    head_trim_top = (wall.base_ref_z_m + opening.sill_m + opening.height_m - seat.head_drop_m
                     + back_leg * M_PER_IN)
    # The face leg laps over the head trim's back leg, itself on the course-face membrane;
    # the top beds on the course-top membrane. The upstand stands on bare foam, stripped in.
    from typehaus.resolve.metal_skin_profiles import SHEET_24_GA_M

    face = frame.mount + cfg.perimeter_membrane_m + SHEET_24_GA_M
    seat = top + cfg.perimeter_membrane_m
    leg = max(CAP_FACE_LEG_IN * M_PER_IN, seat - (head_trim_top - CAP_HEAD_LAP_IN * M_PER_IN))
    fall = (face - frame.water) * cfg.drainage_slope
    points = ((face, seat - leg), (face, seat), (frame.water, seat + fall),
              (frame.water, seat + fall + CAP_UPSTAND_IN * M_PER_IN))
    return HeadCap(s0, s1 - s0, points, top, head_trim_top)


def head_cap_solids(model, wall, opening, frame, material, cfg: FlashingConfig = FLASHING):
    """The cap swept from stock, with its 3/4" end dams, as billable trim."""
    from typehaus.library.trim.catalog import PROFILES
    from typehaus.resolve.opening_head_drip import swept_head_trim

    cap = head_cap(model, wall, opening, frame, cfg)
    if cap is None:
        return []
    _, (mount, top), (water, high), _ = cap.points
    rise = cfg.head_end_dam_m
    dam = ((water, high), (mount, top), (mount, top + rise), (water, high + rise))
    solids = swept_head_trim(wall, opening, frame, PROFILES[CAP_PRODUCT], points=cap.points,
                             dam=dam, start=cap.start, span=cap.span, product=CAP_PRODUCT,
                             material=material, uid=f"{opening.uid}-headcap",
                             tag=f"{opening.tag}-HEADCAP")
    # Its face leg bears on the girt plane, directly behind the pan.
    return [replace(solid, under_skin=True) for solid in solids]
