"""Cladding edge conditions and material-level trim kit assignments."""

from enum import Enum

#: The wall panels trimmed by an exposed-fastener kit (standing seam is a roof's, clipped).
METAL_PANEL_FINISHES = frozenset({"ribbed-panel", "board-and-batten", "corrugated"})


class TrimCondition(str, Enum):
    BASE = "base"
    OUTSIDE_CORNER = "outside_corner"
    #: The panel's end under a wide outside corner, where the leg rides the closure's face.
    CORNER_CLOSURE = "corner_closure"
    HORIZONTAL_JOINT = "horizontal_joint"
    #: A batten over each vertical joint of a sheet-laid panel (``resolve/sheet_layout.py``).
    VERTICAL_JOINT = "vertical_joint"
    EAVE_TOP = "eave_top"
    RAKE_TOP = "rake_top"
    SCREEN_END = "screen_end"
    OPENING_HEAD = "opening_head"
    OPENING_JAMB = "opening_jamb"
    OPENING_SILL = "opening_sill"
    DOOR_HEAD = "door_head"
    DOOR_JAMB = "door_jamb"
    #: Where a roof meets the cladding face below its top (sidewall, headwall): a receiver
    #: held clear of the roofing (``resolve/cladding_trim/roof_line.py``).
    ROOF_LINE = "roof_line"
    #: The rib closure behind a window head or sill, where the panel ends on it.
    PANEL_END = "panel_end"
    #: The rib closure on a cut panel top over a soffit receiver, and behind a flat block.
    PANEL_TOP = "panel_top"


# At dissimilar exterior faces one corner covers both panels; it must be
# selected for the pair rather than independently by either panel's kit.
CORNER_PROFILE_BY_KIT_PAIR = {
    frozenset(("WIDE_OUTSIDE_CORNER", "CORRUGATED_OUTSIDE_CORNER")): "WIDE_OUTSIDE_CORNER",
}
