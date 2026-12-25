"""Simpson hanger envelopes, as the catalog prints them: the drawn body and the seat check."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HangerDimensions:
    clear_width_in: float
    height_in: float
    bearing_depth_in: float
    gauge: int
    face_flange_width_in: float


# Simpson C-C-2026 pp. 113–117, 219–221: W, H and B are product dimensions,
# never the nominal lumber section or a percentage of the carried member's depth.
LUS_DIMENSIONS = {
    "LUS24": HangerDimensions(1.5625, 3.125, 1.75, 18, 1.0),
    "LUS26": HangerDimensions(1.5625, 4.75, 1.75, 18, 1.0),
    "LUS28": HangerDimensions(1.5625, 6.625, 1.75, 18, 1.0),
    "LUS210": HangerDimensions(1.5625, 7.8125, 1.75, 18, 1.0),
    "LUS24-2": HangerDimensions(3.125, 3.125, 2.0, 18, 1.0),
    "LUS26-2": HangerDimensions(3.125, 4.875, 2.0, 18, 1.0),
    "LUS28-2": HangerDimensions(3.125, 7.0, 2.0, 18, 1.0),
    "LUS210-2": HangerDimensions(3.125, 9.0, 2.0, 18, 1.0),
    "LUS214-2": HangerDimensions(3.125, 10.9375, 2.0, 18, 1.0),
    "LUS28-3": HangerDimensions(4.625, 6.25, 2.0, 18, 1.0),
    "LUS210-3": HangerDimensions(4.625, 8.1875, 2.0, 18, 1.0),
    "LUS46": HangerDimensions(3.5625, 4.75, 2.0, 18, 1.0625),
    "LUS48": HangerDimensions(3.5625, 6.75, 2.0, 18, 1.0625),
    "LUS410": HangerDimensions(3.5625, 8.75, 2.0, 18, 1.0625),
    "LUS414": HangerDimensions(3.5625, 10.75, 2.0, 18, 1.0625),
}

# C-C-2026 pp. 110, 119-120: LUC's flanges turn in, so it draws as a concealed hanger.
LUC_DIMENSIONS = {
    "LUC26": HangerDimensions(1.5625, 4.75, 1.75, 18, 0.78125),
    "LUC210": HangerDimensions(1.5625, 7.75, 1.75, 18, 0.78125),
}

HU_DIMENSIONS = {
    "HU28": HangerDimensions(1.5625, 5.25, 2.25, 14, 1.25),
    "HU210": HangerDimensions(1.5625, 7.125, 2.25, 14, 1.25),
    "HU212": HangerDimensions(1.5625, 9.0, 2.25, 14, 1.25),
    "HU28-2": HangerDimensions(3.125, 6.3125, 2.5, 14, 1.25),
    "HU210-2": HangerDimensions(3.125, 8.625, 2.5, 14, 1.25),
    "HU212-2": HangerDimensions(3.125, 10.5625, 2.5, 14, 1.25),
    "HU210-3": HangerDimensions(4.6875, 8.0625, 2.5, 14, 1.25),
    "HU212-3": HangerDimensions(4.6875, 9.8125, 2.5, 14, 1.25),
    "HU44": HangerDimensions(3.5625, 2.875, 2.5, 14, 1.25),
    "HU46": HangerDimensions(3.5625, 4.75, 2.5, 14, 1.25),
    "HU48": HangerDimensions(3.5625, 6.125, 2.5, 14, 1.25),
    "HU410": HangerDimensions(3.5625, 8.375, 2.5, 14, 1.25),
    "HU412": HangerDimensions(3.5625, 10.375, 2.5, 14, 1.25),
}

# C-C-2026 pp. 158–161: IUS clear W exceeds the designation's flange width.
IUS_FLANGE_WIDTHS = {"1.81": (1.75, 1.875), "2.06": (2.0, 2.125),
                     "2.37": (2.3125, 2.4375), "2.56": (2.5625, 2.625),
                     "3.56": (3.5, 3.625)}
IUS_HEIGHTS = {"9.5": 9.5, "11.88": 11.875, "14": 14.0, "16": 16.0}
IUS_DIMENSIONS = {
    f"IUS{width}/{depth}": HangerDimensions(clear, height, 2.0, 18, 1.125)
    for width, (_, clear) in IUS_FLANGE_WIDTHS.items()
    for depth, height in IUS_HEIGHTS.items()
}

# C-C-2026 pp. 115–117, 158–161. Concealed flanges remain inside the seat width.
HUCQ_DIMENSIONS = {
    "HUCQ210-2-SDS": HangerDimensions(3.25, 9.0, 3.0, 14, 1.25),
    "HUCQ210-3-SDS": HangerDimensions(4.625, 9.0, 3.0, 14, 1.25),
    "HUCQ410-SDS": HangerDimensions(3.5625, 9.0, 3.0, 14, 1.25),
    "HUCQ412-SDS": HangerDimensions(3.5625, 11.0, 3.0, 14, 1.25),
    "HUCQ1.81/11-SDS": HangerDimensions(1.8125, 11.0, 3.0, 14, 0.90625),
}
LSSR_DIMENSIONS = {
    "LSSR1.81": HangerDimensions(1.8125, 8.9375, 4.125, 18, 1.25),
    "LSSR2.1": HangerDimensions(2.125, 8.9375, 4.125, 18, 1.25),
    "LSSR2.37": HangerDimensions(2.375, 8.9375, 4.125, 18, 1.25),
    "LSSR2.56": HangerDimensions(2.5625, 8.9375, 4.125, 18, 1.25),
    "LSSR210-2": HangerDimensions(3.125, 8.9375, 5.125, 16, 1.25),
    "LSSR410": HangerDimensions(3.625, 8.9375, 5.125, 16, 1.25),
}
# C-C-2026 p. 126: single 2x sawn rafters only, sloped down 0 to 49 degrees or up 0 to 45, on a
# carrier 3" thick (fn 2: a single 2x carrier takes other nails). Face flange scaled.
LRU_SLOPE_DEG = (-49.0, 45.0)  # of the rafter leaving the hanger
LRU_MIN_CARRIER_IN = 3.0
LRU_DIMENSIONS = {
    "LRU26": HangerDimensions(1.5625, 5.25, 1.9375, 18, 1.0),
    "LRU28": HangerDimensions(1.5625, 6.9375, 1.9375, 18, 1.0),
    "LRU210": HangerDimensions(1.5625, 8.1875, 1.9375, 18, 1.0),
    "LRU212": HangerDimensions(1.5625, 10.6875, 1.9375, 18, 1.0),
}
HHUS410_DIMENSIONS = HangerDimensions(3.625, 9.0, 3.0, 14, 2.0)
THA422_DIMENSIONS = HangerDimensions(3.625, 22.0, 1.75, 16, 1.75)
