"""RF-HOUSE eave water: 6 in black K-style gutters, their aprons and 3 x 4 leaders.

The eaves are the WEST and EAST footprint edges (ridge N-S). RF-HOUSE has no fascia: the roof
footprint IS the wall cladding's outer face, and the eave is the Image II Extended Eave
(``resolve/roof_image_ii.py``). The chain, each piece shedding onto the next:

    Image II pan -> Extended Eave -> gutter apron -> K-style gutter -> north-end leader

The gutter's lip stands 1/2 in below the pan's plane carried out, so sliding snow passes over,
read off the same ``EaveStack`` the engine stacks the eave with. The apron carries the wall
line from behind the eave face down into the trough. notes/box_gutter_sizing.md sizes and
hangs it; ``test_catlin_eave_water.py`` holds the laps.

Not `# haus: editable`: params-generated trim, not UI-movable.
"""

from __future__ import annotations

from params.cladding import HOUSE_EW_OUTBOARD_IN, HOUSE_NS_OUTBOARD_IN
from params.roof_panel import EAVE_DECK_IN, PITCH, ROOFING_BASE_IN
from typehaus import (
    DischargeExtension,
    Downspout,
    Flashing,
    FormedFlashingSection,
    Gutter,
    TrimKind,
    ft,
    inch,
    pt,
)
from typehaus.authoring import SHEET_24_GA_M, EaveStack
from typehaus.library.trim.kstyle import (
    KSTYLE_6_BACK_IN,
    KSTYLE_6_BOTTOM_IN,
    KSTYLE_6_FRONT_IN,
    KSTYLE_6_TOP_IN,
)
from typehaus.quantities import M_PER_IN

_HOUSE_FT = 36.0
#: The cladding face (== roof footprint edge); see params/cladding.py for the stack.
_WALL_OUTBOARD_IN = HOUSE_EW_OUTBOARD_IN
_EAVE_X_W = ft(0) - inch(_WALL_OUTBOARD_IN)
_EAVE_X_E = ft(_HOUSE_FT) + inch(_WALL_OUTBOARD_IN)
_EAVE_DECK = inch(EAVE_DECK_IN)  # structure plane at the eave edge (ResolvedRoof.eave_z_m)

#: The eave stack only needs the pitch and the roofing's base; the strip-in does not move it.
EAVE_STACK = EaveStack(slope=PITCH, membrane_top_w=ROOFING_BASE_IN * M_PER_IN,
                       strip_thickness_m=0.0, strip_material=None)
_GUTTER_BACK_IN = EAVE_STACK.gutter_origin()[0] / M_PER_IN   # back water face, out from the face
#: Berger appendix: at 6:12 the lip stands 1/2 in below the roof line (the field pan carried out).
_LIP_CLEARANCE_IN = 0.5
_ROOF_LINE_AT_LIP_IN = EAVE_STACK.z_at(
    EAVE_STACK.membrane_top_w + SHEET_24_GA_M,
    (_GUTTER_BACK_IN + KSTYLE_6_TOP_IN) * M_PER_IN) / M_PER_IN
_LIP_IN = _ROOF_LINE_AT_LIP_IN - _LIP_CLEARANCE_IN
_GUTTER_TOP_IN = _LIP_IN + KSTYLE_6_BACK_IN - KSTYLE_6_FRONT_IN   # back top, above the deck plane
#: Underside of the trough floor: the leader's top.
_TROUGH_FLOOR_IN = _GUTTER_TOP_IN - KSTYLE_6_BACK_IN - SHEET_24_GA_M / M_PER_IN
#: Mid-width of the floor, where the leader takes its outlet.
_TROUGH_MID_IN = _GUTTER_BACK_IN + KSTYLE_6_BOTTOM_IN / 2.0

#: Factory black seamless aluminium, and the apron in the eave's own steel coil.
_CHAIN_MATERIAL = "metal-dark-kstyle-6"
_APRON_MATERIAL = "metal-dark-exterior"

# The apron: up behind the eave face, out over the gutter back, a drip inside the trough. It
# stands off the aluminium back (no steel-to-aluminium contact).
_APRON_OUT_IN = 0.25
_APRON_UP_IN = 2.25
_APRON_DRIP_IN = 0.5
_APRON_SHEET_IN = 0.024

#: The gutter design basis (SMACNA): St Paul 10-yr 5-min depth, NOAA Atlas 14 point table
#: (HDSC PDS, 2026-10-27). Intensity is depth over 5 min, x 12. notes/box_gutter_sizing.md §1.
_DESIGN_DEPTH_10YR_5MIN_IN = 0.628
_DESIGN_INTENSITY_IN_HR = _DESIGN_DEPTH_10YR_5MIN_IN * 12.0   # 7.54


def _above_deck(vertical_in: float):
    """An absolute elevation from a vertical offset above the deck plane at the eave."""
    return _EAVE_DECK + inch(vertical_in)


# The eaves run the full footprint, to the gable cladding faces; the engine carries the
# trough on to the eave piece's own end and caps it there. One seamless piece a side.
_EAVE_Y0 = ft(0) - inch(HOUSE_NS_OUTBOARD_IN)
_EAVE_Y1 = ft(_HOUSE_FT) + inch(HOUSE_NS_OUTBOARD_IN)


def _out(eave_x, outward: float, inches_val: float):
    offset = inch(inches_val)
    return eave_x + offset if outward > 0 else eave_x - offset


def _eave_water(side: str, index: int, eave_x, outward: float):
    """One eave's gutter; ``outward`` is -1 west / +1 east.

    Both runs go south->north (+y), whose left-hand normal points west: the house is on the
    right of the west run and on the left of the east one, which tells the section its back.
    """
    x = _out(eave_x, outward, _GUTTER_BACK_IN)
    return Gutter(
        uid=f"RTGT0{index}AAAA", tag=f"TR-RF-GUTTER-{side}", kind=TrimKind.GUTTER,
        path=(pt(x, _EAVE_Y0), pt(x, _EAVE_Y1)),
        top_elevation=_above_deck(_GUTTER_TOP_IN), depth=inch(KSTYLE_6_BACK_IN),
        thickness=inch(KSTYLE_6_TOP_IN), material=_CHAIN_MATERIAL, host_ref="RF-HOUSE",
        slope=f"level to 1/4 in. down to the north outlet ({side})",
        downspout_ref=f"TR-RF-LEADER-{side}",
        back_side="right" if outward < 0 else "left", product="KSTYLE_6")


def _apron(side: str, uid: str, eave_x, outward: float):
    # The run's thickness is its width across: centred so the upstand is on the gutter's back line.
    x = _out(eave_x, outward, _GUTTER_BACK_IN + _APRON_OUT_IN / 2.0)
    return Flashing(
        uid=uid, tag=f"TR-RF-GAPRON-{side}", kind=TrimKind.DRIP_FLASHING,
        path=(pt(x, _EAVE_Y0), pt(x, _EAVE_Y1)),
        top_elevation=_above_deck(_GUTTER_TOP_IN + 0.05), depth=inch(_APRON_UP_IN),
        thickness=inch(_APRON_OUT_IN), material=_APRON_MATERIAL, host_ref="RF-HOUSE",
        back_side="right" if outward < 0 else "left",
        section=FormedFlashingSection(
            profile="counter", sheet_thickness=inch(_APRON_SHEET_IN), upstand=inch(_APRON_UP_IN),
            drip=inch(_APRON_DRIP_IN), hem=inch(0)))


# --- Downspouts ---------------------------------------------------------------------------
# One 3 x 4 corrugated aluminium leader per eave, each draining half the roof (18' x 37.1'
# plan = 690.7 sf). Its 12 sq in serves 1,911 sf at the St Paul 10-yr 5-min intensity
# (PGI-18; notes/box_gutter_sizing.md section 4); 3 in across the 3-7/8 floor, so PGI-15
# holds. Its 4 in face lies along the wall.
#
# Both go to the NORTH end, discharging into the 4' gap toward the garage rather than onto
# the freestanding court structure 5" off the south face. Each hangs on the trough's
# centre line, so it takes the outlet straight down out of the gutter floor (no elbows), and
# drops into its buried extension's 4" PVC riser through a rect-to-round adapter, on to its
# own rain garden, mirrored about x=18'-0" (`_discharge`). Its straps sit at the stations
# plan/mep_electrical.py authors (CN-A-LEADER-*); they steady the leader and are explicitly
# not its primary support.
_LEADER_SECTION_IN = (4.0, 3.0)  # (along the wall, out from it)
_LEADER_Y = ft(_HOUSE_FT) - inch(6.0)
# The riser from +1'-0" down to the extension's inlet bills with the extension.
_LEADER_BOTTOM = ft(1)


def _leader(side: str, index: int, eave_x, outward: float):
    x = _out(eave_x, outward, _TROUGH_MID_IN)
    along, out = _LEADER_SECTION_IN
    return Downspout(
        uid=f"RTDS0{index}AAAA", tag=f"TR-RF-LEADER-{side}",
        position=pt(x, _LEADER_Y),
        top_elevation=_above_deck(_TROUGH_FLOOR_IN),
        bottom_elevation=_LEADER_BOTTOM,
        section=(inch(out), inch(along)),
        material=_CHAIN_MATERIAL, gutter_ref=f"TR-RF-GUTTER-{side}",
        # Three straps at roughly 6' o.c. down the ~24' run (plan/mep_electrical.py).
        clamp_refs=tuple(f"CN-A-LEADER-{side}{n}" for n in (1, 2, 3)),
        **_discharge(side, x))


# 4" solid PVC buried north to a pop-up emitter in the side's basin
# (params/landscape_gardens.py), the east run the west's mirror about x=18'-0". The WEST run
# passes west of SL-M-HP3PAD in open yard; the EAST one passes under walks D and C, so its
# inlet drops 8" to put the pipe's crown under their Class 5 base (-3'-7"). Both outlets
# stand within 2" of the basin floor (-4'-1"). notes/rain_garden_sizing.md §6.
# The WEST line also carries SM-B-RADON's pumped water: PR-B-SUMP-DISCH wyes into its riser
# at -1'-10" (plan/mep_drainage.py), so that basin takes groundwater too.
_INVERTS = {"W": (ft(-3, -4), ft(-3, -11)), "E": (ft(-4), ft(-4, -2))}


def _discharge(side: str, leader_x) -> dict:
    def mx(x_ft: float):
        return ft(x_ft) if side == "W" else ft(_HOUSE_FT - x_ft)

    inlet, outlet = _INVERTS[side]
    return dict(
        discharge_ref=f"RG-{side}-BASIN",
        extension=DischargeExtension(
            path=(pt(leader_x, _LEADER_Y), pt(mx(-1.5), ft(36, 2)),
                  pt(mx(-1.5), ft(46, 6)), pt(mx(-3.5), ft(49))),
            diameter=inch(4), material="pvc-sdr35",
            inlet_invert=inlet, outlet_invert=outlet))


# FORTIFIED Roof §4.5's drip is the Image II eave and rake pieces themselves.
ATTIC_ELEMENTS = [
    _eave_water("W", 1, _EAVE_X_W, -1.0), _eave_water("E", 2, _EAVE_X_E, 1.0),
    _apron("W", "WZ64KYZ2CM", _EAVE_X_W, -1.0), _apron("E", "BVD3BPWCVF", _EAVE_X_E, 1.0),
    _leader("W", 1, _EAVE_X_W, -1.0), _leader("E", 2, _EAVE_X_E, 1.0),
]


# Wall corners are derived from the resolved cladding faces and their trim kits.
MAIN_ELEMENTS = []
