"""A sunken court's steps: one name everywhere, and a section flag beside them on the plan."""

from __future__ import annotations

from types import SimpleNamespace as NS

import pytest

from typehaus.emit.draw.floor_sheet import refs
from typehaus.emit.draw.schedules.guard_schedule import stair_name
from typehaus.quantities import M_PER_IN

_STAIR = NS(uid="s", tag="ST-COURT", storey="main", to_storey="main",
            outline=[(1.0, -2.0), (2.0, -2.0), (2.0, -1.0), (1.0, -1.0)])
_WELL = NS(uid="w", storey="basement", name="Sunken patio", cast=NS(steps_ref="ST-COURT"),
           outer_ring=[(0.0, -2.2), (3.0, -2.2), (3.0, 0.0), (0.0, 0.0)])
_MODEL = NS(stairs=[_STAIR], window_wells=[_WELL])


def test_the_steps_a_cast_well_names_are_the_sunken_patio_steps() -> None:
    assert stair_name(_MODEL, _STAIR) == "Sunken patio steps"


def test_a_cut_down_the_court_steps_is_flagged_past_the_court() -> None:
    start, end = refs._past_steps(_MODEL, "basement", NS(axis="x", station_m=-1.5))
    assert start > 3.0 / M_PER_IN and end - start == pytest.approx(refs._FLAG_IN)
    # A cut in the yard that misses the steps, or a floor that draws no court, gets none.
    assert refs._past_steps(_MODEL, "basement", NS(axis="x", station_m=-5.0)) is None
    assert refs._past_steps(_MODEL, "attic", NS(axis="x", station_m=-1.5)) is None
