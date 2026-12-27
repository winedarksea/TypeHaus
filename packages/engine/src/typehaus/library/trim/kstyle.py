"""Stock seamless K-style gutter: the published profile as a formed section.

Dimensions A-D are DMI's K-style table (https://dmimetals.com/product/kstylegutter/, read
2026-12-26): top B, back C, front A, bottom D. The ogee between them is drawn, not published.
Not a parts-list profile, so a run of it bills by the foot under [drainage].
"""

from __future__ import annotations

KSTYLE_6_TOP_IN = 6.0
KSTYLE_6_BACK_IN = 5.0
KSTYLE_6_FRONT_IN = 4.5
KSTYLE_6_BOTTOM_IN = 3.875
_HEM_IN = 0.5
#: A hidden hanger: its screw below the back top.
KSTYLE_HANGER_SCREW_DROP_IN = 1.25


def kstyle_6_section(slope: float = 0.0) -> tuple[tuple[float, float], ...]:
    """(out, up) inches from the back's water face at its top. ``slope`` is unused: no flange."""
    floor, lip = -KSTYLE_6_BACK_IN, -KSTYLE_6_BACK_IN + KSTYLE_6_FRONT_IN
    toe, top = KSTYLE_6_BOTTOM_IN, KSTYLE_6_TOP_IN
    return ((0.0, 0.0), (0.0, floor), (toe, floor), (toe + 0.6, floor + 0.4),
            (toe + 0.6, floor + 1.8), (toe + 1.4, floor + 2.4), (top, floor + 3.25),
            (top, lip), (top - _HEM_IN, lip))


def kstyle_6_end_cap(sheet_in: float) -> tuple[tuple[float, float], ...]:
    """The end plate closing the section, standing the sheet outboard of it."""
    outline = list(kstyle_6_section()[1:-1])
    return ((-sheet_in, 0.0), (-sheet_in, -KSTYLE_6_BACK_IN - sheet_in), *outline[1:], (0.0, 0.0))


#: product -> (section, end cap, (left cap part, right cap part)); as ``FORMED_GUTTERS``.
KSTYLE_GUTTERS = {
    "KSTYLE_6": (kstyle_6_section, kstyle_6_end_cap,
                 ("KSTYLE_6_END_CAP_L", "KSTYLE_6_END_CAP_R")),
}
