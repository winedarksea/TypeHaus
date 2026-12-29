"""The maker's trim kit per cladding family: ``Material.trim_kit`` values, by profile key."""

from typehaus.model.cladding_trim import TrimCondition

#: A window-first opening: the stock head, and a jamb and sill braked to the reveal.
_WINDOW_FIRST = {
    TrimCondition.OPENING_HEAD: "OPENING_HEAD",
    TrimCondition.OPENING_JAMB: "WINDOW_JAMB_CUSTOM",
    TrimCondition.OPENING_SILL: "WINDOW_SILL_CUSTOM",
}
PBR_KIT = {
    **_WINDOW_FIRST,
    TrimCondition.OPENING_JAMB: "PBR_WINDOW_JAMB",
    TrimCondition.PANEL_END: "6460800",
    TrimCondition.PANEL_TOP: "6460800",
    TrimCondition.OUTSIDE_CORNER: "WIDE_OUTSIDE_CORNER",
    TrimCondition.BASE: "PBR_BASE",
    TrimCondition.EAVE_TOP: "6460800",
    # PBR pp. 60-61: a cut rake takes the universal closure; the PBR one stops at 3:12.
    TrimCondition.RAKE_TOP: "6411499",
    TrimCondition.DOOR_HEAD: "DOOR_HEAD_CUSTOM",
    TrimCondition.DOOR_JAMB: "PBR_DOOR_JAMB",
}
BBD_KIT = {
    **_WINDOW_FIRST,
    TrimCondition.PANEL_END: "55548XX",
    TrimCondition.PANEL_TOP: "6411499",
    TrimCondition.OUTSIDE_CORNER: "WIDE_OUTSIDE_CORNER",
    TrimCondition.CORNER_CLOSURE: "BBD_C_CLOSURE",
    TrimCondition.BASE: "BBD_BASE",
    TrimCondition.RAKE_TOP: "6411499",
    TrimCondition.HORIZONTAL_JOINT: "BBD_TRANSITION",
    TrimCondition.DOOR_HEAD: "DOOR_HEAD_CUSTOM",
    TrimCondition.DOOR_JAMB: "BBD_PANEL_STARTER",
}
#: Fiber cement has no maker's metal kit: its heads take the generic Z drip flashing.
FIBER_CEMENT_KIT = {
    TrimCondition.OPENING_HEAD: "OPENING_HEAD_DRIP_FLASHING",
    TrimCondition.DOOR_HEAD: "OPENING_HEAD_DRIP_FLASHING",
}
CORRUGATED_KIT = {
    **_WINDOW_FIRST,
    TrimCondition.PANEL_END: "corrugated-closure",
    TrimCondition.PANEL_TOP: "corrugated-outside-closure",
    TrimCondition.OUTSIDE_CORNER: "CORRUGATED_OUTSIDE_CORNER",
    TrimCondition.BASE: "CORRUGATED_BASE",
    TrimCondition.EAVE_TOP: "CORRUGATED_SILL_TO_SOFFIT",
    TrimCondition.RAKE_TOP: "corrugated-outside-closure",
    TrimCondition.SCREEN_END: "CORRUGATED_JAMB",
    TrimCondition.DOOR_HEAD: "DOOR_HEAD_CUSTOM",
    TrimCondition.DOOR_JAMB: "CORRUGATED_JAMB",
}
#: Vinyl lap siding's accessories (CertainTeed CTS205): starter, corner posts, J at heads,
#: jambs, rakes and roof lines, undersill at sills, F-channel under the soffit.
VINYL_SIDING_KIT = {
    TrimCondition.BASE: "VINYL_STARTER_STRIP",
    TrimCondition.OUTSIDE_CORNER: "VINYL_OUTSIDE_CORNER_POST",
    TrimCondition.EAVE_TOP: "VINYL_F_CHANNEL",
    TrimCondition.RAKE_TOP: "VINYL_J_CHANNEL",
    TrimCondition.OPENING_HEAD: "VINYL_J_CHANNEL",
    TrimCondition.OPENING_JAMB: "VINYL_J_CHANNEL",
    TrimCondition.OPENING_SILL: "VINYL_UNDERSILL_TRIM",
    TrimCondition.DOOR_HEAD: "VINYL_J_CHANNEL",
    TrimCondition.DOOR_JAMB: "VINYL_J_CHANNEL",
    TrimCondition.ROOF_LINE: "VINYL_J_CHANNEL",
}
#: The same siding framed in flat lineals: a 3-1/2 in. casing round every window and door
#: (head, jambs, sill) and 6 in. corners; rakes, roof lines and the eave keep J and F.
VINYL_LINEAL_KIT = {
    **VINYL_SIDING_KIT,
    TrimCondition.OUTSIDE_CORNER: "VINYL_SUPERCORNER",
    TrimCondition.OPENING_HEAD: "VINYL_LINEAL",
    TrimCondition.OPENING_JAMB: "VINYL_LINEAL",
    TrimCondition.OPENING_SILL: "VINYL_LINEAL",
    TrimCondition.DOOR_HEAD: "VINYL_LINEAL",
    TrimCondition.DOOR_JAMB: "VINYL_LINEAL",
}
