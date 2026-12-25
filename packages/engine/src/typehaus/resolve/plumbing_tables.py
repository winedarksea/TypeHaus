"""The pure MN Plumbing Code (UPC) tables the checks, the take-off and the router share.

Moved out of ``takeoff/plumbing_calc.py`` (which re-exports every name) so ``routing`` may
read the trap-arm, wet-vent and branch-size rules the checks grade: a router aimed at a
different limit from the check that judges it cannot close the loop.
"""

from __future__ import annotations

from collections.abc import Iterable

from typehaus.model.fixture_class import BATHING, FixtureClass
from typehaus.quantities import M_PER_IN

_C = FixtureClass

# UPC 2018 Table 702.1 (private), as Minn. R. 4714.0702 reprints it (read). The model table was
# not read: every row but the floor drain, and note 2 below, match a UPC excerpt King County,
# Washington, publishes with no edition named. A tub-shower is one fixture, valued as a tub, and a
# wall-hung closet or lavatory as any other: the table values the fixture, not its mounting.
DFU_BY_CLASS: dict[FixtureClass, float] = {
    _C.WATER_CLOSET: 3.0,  # 1.6 gpf gravity tank
    _C.LAVATORY: 1.0,
    _C.BATHTUB: 2.0,
    _C.TUB_SHOWER: 2.0,
    _C.SHOWER: 2.0,
    _C.KITCHEN_SINK: 2.0,  # incl. food-waste grinder / dishwasher branch
    _C.BAR_SINK: 1.0,
    _C.LAUNDRY_SINK: 2.0,
    _C.CLOTHES_WASHER: 3.0,  # 2" standpipe
    # One washer: the heat-pump dryer over it drains condensate to an indirect waste.
    _C.LAUNDRY_TOWER: 3.0,
    _C.DISHWASHER: 2.0,
    _C.FLOOR_DRAIN: 2.0,
}

# Minimum drain size by fixture, applied over Table 703.2's capacity row. 710.1: no water
# closet discharges to a drain under 3" (the table alone would put a 3 DFU closet on 2").
# Table 702.1 note 2: a laundry tub/utility sink, kitchen sink or dishwasher
# takes a 2" minimum drain. Only fixtures a rule names appear; no row means no floor.
MINIMUM_DRAIN_IN_BY_CLASS: dict[FixtureClass, float] = {
    _C.WATER_CLOSET: 3.0,
    _C.KITCHEN_SINK: 2.0,
    _C.DISHWASHER: 2.0,
    _C.LAUNDRY_SINK: 2.0,
}

# UPC 2018 Table 703.2 (MN 4714, unamended): max DFU on a horizontal drainage branch, by
# size (in). Note 1: trap arms excluded; the 2" row excludes water closets (710.1 above).
# Source: secondary copies agreeing (WA 2015 UPC exam guide, King County, Hawaii 2021 UPC on
# up.codes); the IAPMO 2018 table itself was not read.
DRAIN_BRANCH_CAPACITY_DFU: tuple[tuple[float, float], ...] = (
    (1.25, 1.0),
    (1.5, 1.0),
    (2.0, 8.0),
    (2.5, 14.0),
    (3.0, 35.0),
    (4.0, 216.0),
)

# UPC 2018 Table 1002.2: max trap-arm length (inches) by trap-arm size (inches). Read in
# Nevada's 2018 UPC on UpCodes; Minn. R. 4714.1002 amends 1002.2's words, not the table.
TRAP_ARM_MAX_IN: dict[float, float] = {
    1.25: 30.0,
    1.5: 42.0,
    2.0: 60.0,
    3.0: 72.0,
    4.0: 120.0,
}


# MN Plumbing Code 908 (2018 UPC, Minn. R. 4714.0050) wet venting. Sources: 908.2.x text per
# IAPMO TIA UPC-001-12 (908.2.1 where permitted, .1 vent connection, .2 size, .3 trap arm,
# .4 water closet last, .5 additional fixtures); 908.2.2's sizes as quoted by MN Plumbing Board
# PB0225 (2026-02-24). That the size holds for the ENTIRE wet vent is the Board's own reading,
# which says the model text admits another (``LocalRules.wet_vent``); 908.1 as summarized on
# MN DLI's "Vertical Wet Venting" sheet (1/22). Horizontal: ≥2" for ≤4 DFU, ≥3" for ≥5 DFU.
# Vertical: upper fixtures 1-2 DFU, ≤4 fixtures, one storey, ≤6 ft developed, each section
# one size over the larger of the upper fixture's waste and the Table 703.2 size for its
# sum, never under 2". 908.1.1's per-section split is graded on the whole section.
WET_VENT_HORIZONTAL_MIN_IN: tuple[tuple[float, float], ...] = ((4.0, 2.0), (float("inf"), 3.0))
WET_VENT_VERTICAL_MAX_IN = 72.0
WET_VENT_VERTICAL_MAX_FIXTURES = 4
WET_VENT_VERTICAL_UPPER_DFU_MAX = 2.0
WET_VENT_MIN_IN = 2.0
#: How a refusal resting on the Board's whole-length reading ends.
WHOLE_LENGTH_READING = "whole length (PB0225)"
#: A bathroom group (UPC 204.0): water closet, lavatories, bath/shower, bidet, floor drain.
#: Horizontal wet venting admits no other fixture (908.2.1).
BATHROOM_GROUP: frozenset[FixtureClass] = BATHING | {_C.WATER_CLOSET, _C.LAVATORY, _C.BIDET,
                                                     _C.FLOOR_DRAIN}


def required_drain_diameter_in(dfu: float,
                               classes: Iterable[FixtureClass | None] = ()) -> float | None:
    """Smallest horizontal-branch size carrying ``dfu`` (Table 703.2), raised to the largest
    ``MINIMUM_DRAIN_IN_BY_CLASS`` floor among ``classes``; None = beyond the table."""
    floor_in = max((MINIMUM_DRAIN_IN_BY_CLASS.get(c, 0.0) for c in classes), default=0.0)
    for size_in, capacity in DRAIN_BRANCH_CAPACITY_DFU:
        if dfu <= capacity + 1e-9:
            return max(size_in, floor_in)
    return None


def trap_arm_limit_in(diameter_m: float) -> float | None:
    """Max trap-arm length for a trap-arm diameter (Table 1002.2); None = no row."""
    diameter_in = round(diameter_m / M_PER_IN, 2)
    for size_in, limit in TRAP_ARM_MAX_IN.items():
        if abs(diameter_in - size_in) < 0.06:
            return limit
    return None
