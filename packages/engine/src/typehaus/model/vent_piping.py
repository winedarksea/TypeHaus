"""A burner's vent and combustion-air piping, as its installation manual tables it (#179).

Read by ``resolve/appliance_vents.py`` and graded by ``checks/mep/appliance_vents.py``. Every
field is the maker's; ``None`` is unread and grades UNKNOWN, never a default.
"""

from __future__ import annotations

from typing import Literal

from typehaus.model.base import HausModel
from typehaus.quantities import Length


class VentLengthRow(HausModel):
    """One pipe size's limit, per pipe (vent or intake), in one of two shapes.

    ``max_by_elbows``: entry ``i`` is the limit with ``i + 1`` elbows; ``None`` is "N/A" in
    the table (not permitted). Otherwise ``max_equivalent`` with ``elbow_equivalent`` feet
    added per 90 degree elbow (a pair of 45s is one 90).
    """

    diameter: Length
    max_by_elbows: tuple[Length | None, ...] = ()
    max_equivalent: Length | None = None
    min_equivalent: Length | None = None
    elbow_equivalent: Length | None = None


class VentTerminationRule(HausModel):
    """The pair's spacing at one sidewall arrangement. ``level``: both pipes out level
    (Goodman Fig. 17); ``raised``: the vent turned up outside (Fig. 18-19). Centre spacing is
    plan distance between the two ends; clear spacing the gap between the outdoor legs;
    height difference the vent end over the intake end."""

    arrangement: Literal["level", "raised"]
    center_spacing_min: Length | None = None
    center_spacing_max: Length | None = None
    clear_spacing_min: Length | None = None
    clear_spacing_max: Length | None = None
    height_difference_min: Length | None = None
    height_difference_max: Length | None = None
    vent_projection_min: Length | None = None
    vent_projection_max: Length | None = None
    intake_projection_max: Length | None = None


class VentPiping(HausModel):
    """The maker's piping rules for one appliance. Lengths are per pipe."""

    #: ``PipeRun.material`` spellings the manual lists (e.g. "pvc", "cpvc", "abs").
    materials: tuple[str, ...] = ()
    #: The vent's minimum fall back to the appliance, inches per foot.
    min_slope_in_per_ft: float | None = None
    #: Largest spacing between supports on a level leg.
    support_spacing: Length | None = None
    min_elbows: int | None = None
    #: True where the manual counts two 45s as one 90; None (unread) counts each 45 as a 90.
    pair_of_45s_is_one_90: bool | None = None
    lengths: tuple[VentLengthRow, ...] = ()
    #: Closed-cell insulation wall the vent takes where it is exposed to freezing.
    outdoor_insulation: Length | None = None
    terminations: tuple[VentTerminationRule, ...] = ()
    source: str

    def length_row(self, diameter_m: float) -> VentLengthRow | None:
        return next((r for r in self.lengths if abs(r.diameter.meters - diameter_m) < 1e-4),
                    None)
