"""Catalog dimensions of the ties, straps, bases, caps and angles, and the one gauge table.

Inches, as Simpson prints them; ``docs/simpson-tie-geometry.md`` and
``docs/simpson-base-cap-geometry.md`` name the pages. Hangers are in ``hanger_dimensions``.
"""

from __future__ import annotations

from dataclasses import dataclass

#: Nominal Manufacturers' Standard Gauge sheet, before coating. Gauge minima in code reports
#: are manufacturing tolerances, not the intended thickness.
STEEL_GAUGE_THICKNESS_IN = {3: 0.2391, 7: 0.1793, 10: 0.1345, 12: 0.1046, 14: 0.0747,
                            16: 0.0598, 18: 0.0478, 20: 0.0359}
#: The same table to three places, as C-C-2026 p. 24 prints 14, 16 and 18 ga: a hanger's steel.
SHEET_THICKNESS_IN = {gauge: round(thickness, 3)
                      for gauge, thickness in STEEL_GAUGE_THICKNESS_IN.items()}


@dataclass(frozen=True)
class LateralTiePlateDimensions:
    """LTP4 envelope, matching the C-C-2026 drawing used by the body builder."""

    width_in: float = 3.0
    height_in: float = 4.25


LATERAL_TIE_PLATE_DIMENSIONS = LateralTiePlateDimensions()


@dataclass(frozen=True)
class HurricaneTieDimensions:
    leaf_width_in: float
    upper_height_in: float
    lower_height_in: float
    gauge: int = 18
    opening_width_in: float = 0.0
    return_depth_in: float = 0.0


HURRICANE_TIES = {
    "H2.5A": HurricaneTieDimensions(1.375, 3.8125, 2.1875),
    "H10A": HurricaneTieDimensions(5.0, 3.5, 2.75,
                                   opening_width_in=1.5625, return_depth_in=1.1875),
}


@dataclass(frozen=True)
class FramingAngleDimensions:
    leaf_width_in: float
    height_in: float
    gauge: int


FRAMING_ANGLES = {
    "A35": FramingAngleDimensions(1.4375, 4.5, 18),
    "LS30": FramingAngleDimensions(2.25, 3.375, 18),
    "HGAM10": FramingAngleDimensions(3.0, 3.0, 14),
}


@dataclass(frozen=True)
class StrapDimensions:
    width_in: float
    length_in: float
    gauge: int


STRAPS = {
    "LSTA18": StrapDimensions(1.25, 18.0, 20),
    "LSTA24": StrapDimensions(1.25, 24.0, 20),
    "MSTA12": StrapDimensions(1.25, 12.0, 18),
    "MSTA49": StrapDimensions(1.25, 49.0, 18),
    "CS16": StrapDimensions(1.25, 0.0, 16),
    "MSTC52": StrapDimensions(3.0, 52.0, 16),
}


@dataclass(frozen=True)
class EmbeddedStrapDimensions:
    width_in: float
    exposed_height_in: float
    embedment_depth_in: float
    gauge: int
    spoon_projection_in: float


EMBEDDED_STRAPS = {
    "STHD14": EmbeddedStrapDimensions(3.0, 26.125, 14.0, 12, 5.0),
    "STHD14RJ": EmbeddedStrapDimensions(3.0, 39.625, 14.0, 12, 5.0),
    "STHD10": EmbeddedStrapDimensions(3.0, 24.625, 10.0, 12, 5.0),
    "STHD10RJ": EmbeddedStrapDimensions(3.0, 38.125, 10.0, 12, 5.0),
    "HETA20": EmbeddedStrapDimensions(1.125, 16.0, 4.0, 16, 1.0),
}

#: Stud-plate ties: (opening, leaf length).
STUD_TIES = {"SP4": (3.5625, 7.25), "SP6": (5.5625, 7.75)}


@dataclass(frozen=True)
class AdjustableBaseDimensions:
    clear_width_in: float
    length_in: float
    height_in: float
    standoff_gauge: int
    strap_gauge: int


# Simpson C-C-2026 pp. 76–77: W/L/H and separate Base/Strap gauge columns.
ADJUSTABLE_BASE_DIMENSIONS = {
    "ABU44": AdjustableBaseDimensions(3.5625, 3.0, 5.5, 16, 12),
    "ABU44R": AdjustableBaseDimensions(4.0625, 3.0, 5.25, 16, 12),
    "ABU66": AdjustableBaseDimensions(5.5, 5.0, 6.0625, 12, 10),
    "ABU66R": AdjustableBaseDimensions(6.0625, 5.0, 5.8125, 12, 10),
}


@dataclass(frozen=True)
class ColumnBaseDimensions:
    clear_width_in: float
    seat_length_in: float
    strap_width_in: float
    height_in: float
    embedment_in: float
    standoff_gauge: int = 12
    strap_gauge: int = 10


# CBSTQ66Z-SDS2: C-C-2026 p. 85 (W1/W2 5-1/2, 10 ga x 3 straps, H 8-3/4, D 6-7/8).
COLUMN_BASE_DIMENSIONS = ColumnBaseDimensions(5.5, 5.5, 3.0, 8.75, 6.875)


@dataclass(frozen=True)
class ColumnCapDimensions:
    beam_clear_width_in: float
    post_clear_width_in: float
    seat_length_in: float = 11.0
    saddle_height_in: float = 7.0
    post_strap_length_in: float = 8.5
    post_strap_width_in: float = 2.5
    gauge: int = 7


# Simpson C-C-2026 pp. 98–99: W1 is the beam channel; W2 is the transverse post straps.
COLUMN_CAP_DIMENSIONS = {
    "CCQ44SDS2.5": ColumnCapDimensions(3.625, 3.625),
    "CCQ46SDS2.5": ColumnCapDimensions(3.625, 5.5),
    "CCQ66SDS2.5": ColumnCapDimensions(5.5, 5.5),
    "CCQ4.625.50SDS": ColumnCapDimensions(4.625, 5.5),
}


@dataclass(frozen=True)
class PostCapDimensions:
    clear_width_in: float = 5.5
    seat_length_in: float = 7.0
    beam_leaf_height_in: float = 3.0
    post_leaf_height_in: float = 1.625
    post_leaf_width_in: float = 2.625
    gauge: int = 16


POST_CAP_DIMENSIONS = PostCapDimensions()  # C-C-2026 p. 97, PC6Z.


@dataclass(frozen=True)
class AdjustableCapDimensions:
    nominal_post_width_in: float = 5.5
    beam_leaf_length_in: float = 8.5
    beam_leaf_height_in: float = 3.0
    post_leaf_height_in: float = 2.5
    post_return_in: float = 1.5
    gauge: int = 18


ADJUSTABLE_CAP_DIMENSIONS = AdjustableCapDimensions()  # C-C-2026 p. 94–95, AC6.
END_CAP_DIMENSIONS = AdjustableCapDimensions(beam_leaf_length_in=6.5)  # ESR-2604 Table 3.


@dataclass(frozen=True)
class HeavyAngleDimensions:
    length_in: float
    horizontal_leg_in: float
    vertical_leg_in: float
    gauge: int


# C-C-2026 pp. 313/315 (HL: C-C-2024 p. 303). L50's 5" is its longitudinal length, not
# either leg width.
HEAVY_ANGLES = {
    "L50": HeavyAngleDimensions(5.0, 2.375, 1.375, 16),
    "L70": HeavyAngleDimensions(7.0, 2.375, 1.375, 16),
    "HL33": HeavyAngleDimensions(2.5, 3.25, 3.25, 7),
    "HL35": HeavyAngleDimensions(5.0, 3.25, 3.25, 7),
    # C-C-2024 p. 303: 3 ga, 4-1/4" legs, 3" long.
    "HL43": HeavyAngleDimensions(3.0, 4.25, 4.25, 3),
}


@dataclass(frozen=True)
class LedgerAnchorDimensions:
    """Titen HD, Simpson C-A-2023 pp. 80–91 / THDSS product table."""

    diameter_in: float = 0.5
    length_in: float = 6.0
    head_across_flats_in: float = 0.75
    #: Hole past the tip; the maker's instruction quoted in ``library/hardware/specialty``.
    hole_overdrill_in: float = 0.5


LEDGER_ANCHOR = LedgerAnchorDimensions()
#: Anchors drilled into cured concrete, by model.
SCREW_ANCHORS = {"THD50600H6SS": LEDGER_ANCHOR, "THD50600H4SS": LEDGER_ANCHOR}
