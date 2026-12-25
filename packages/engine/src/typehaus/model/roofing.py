"""Roofing accessories, declared once: the ``TrimStandard`` / ``PaintStandard`` pattern.

A ``ShingleSpec`` on the roofing ``Material`` says what the shingle IS (its standard, wind
class, nail count and minimum slope, read off the maker). The house's one ``RoofingStandard``
says how it goes on: the ice barrier, underlayment, drip edge, ridge vent and flashing legs.
``code.R905_*`` grade the pair against the resolved roof; ``takeoff/roofing.py`` bills it.
"""

from __future__ import annotations

from pydantic import field_validator

from typehaus.model.base import Element, HausModel, positive
from typehaus.model.registry import register_constructor, register_element
from typehaus.quantities import Length, inch


class ShingleSpec(HausModel):
    """A strip/laminated asphalt shingle as its maker publishes it."""

    standard: str = "ASTM D3462"
    # ASTM D7158 class ("D", "G", "H"); and/or ASTM D3161 ("A", "D", "F").
    d7158_class: str | None = None
    d3161_class: str | None = None
    # The maker's nail count per shingle for the pattern installed (R905.2.6: never under 4).
    nails_per_shingle: int | None = None
    # Shank gauge diameter, head and deck penetration the maker requires (R905.2.5).
    nail_shank_in: float | None = None
    nail_head_in: float | None = None
    nail_penetration_in: float | None = None
    exposure: Length | None = None
    width: Length | None = None
    source: str = ""


class FormedRoofTrim(HausModel):
    """Brake-formed trim on a metal roof, off the roof's own coil.

    ``edge_leg`` is the barge board of a zero-overhang gable, where nothing else stands at the
    rake: at 2" it read as no edge at all against a wall of the same metal.
    """

    edge_lap: Length = inch(1.25)  # how far the edge piece stands past the edge, over the drip lap
    edge_leg: Length = inch(4)  # down over the wall panels' heads
    ridge_half_width: Length = inch(6)
    ridge_stand: Length = inch(2)  # an open formed cap's top over the roofing at the peak

    _positive = field_validator("edge_lap", "edge_leg", "ridge_half_width", "ridge_stand")(positive)


class RoofingStandard(Element):
    """How the house's roofs are finished: one per plan. ``formed_trim`` is a metal roof's;
    the rest is the shingle installation.

    ``ice_barrier_required`` is the Table R301.2(1) column, a switch the jurisdiction sets
    (Minnesota marks it Yes statewide). Lengths are measured as R905.1.2 measures them.
    """

    ice_barrier_material: str = ""  # empty: no barrier named
    ice_barrier_required: bool = True
    # Horizontal reach inside the exterior wall line, and slope reach up from the eave edge.
    ice_barrier_inside_wall: Length = inch(24)
    ice_barrier_up_slope: Length = inch(36)
    # Underlayment, drip edge and ridge cap are the assembly's layers and the EaveTrim's.
    underlayment_plies: int = 1
    # What ``takeoff/roofing.py`` bills each eave's starter course, the ridge vent and the
    # shingle nails against; empty bills no row.
    starter_strip_material: str = ""
    ridge_vent_material: str = ""
    nail_material: str = ""
    # Shingle ridge vent net free area, in² per LF, as published.
    ridge_vent_nfa_in2_per_ft: float | None = None
    # The vent as the maker prints it (``resolve/roof_shingle_ridge.py``): across the ridge
    # along the slope, standing height, and one stick's length (sold whole, torn to length).
    ridge_vent_width: Length | None = None
    ridge_vent_height: Length | None = None
    ridge_vent_stick_length: Length | None = None
    # Its slot, each side of the ridge line: without and with a ridge board. The slot stops
    # this far inside an end wall, and from a roof the ridge dies into; the vent runs
    # past the slot by ``ridge_vent_past_slot`` and stops short of that roof by the last.
    ridge_slot_half: Length | None = None
    ridge_slot_half_board: Length | None = None
    ridge_slot_end_wall: Length | None = None
    ridge_slot_end_roof: Length | None = None
    ridge_vent_past_slot: Length | None = None
    ridge_vent_short_of_roof: Length | None = None
    # The hip-and-ridge shingle capping the ridge, vented or not: piece width across the ridge,
    # exposure, lineal coverage per bundle, nails per piece and the nail (3" ring shank where
    # the vent supplies it), and one ply's thickness (a house standard where unpublished).
    ridge_cap_material: str = ""
    ridge_cap_width: Length | None = None
    ridge_cap_exposure: Length | None = None
    ridge_cap_lf_per_bundle: float | None = None
    ridge_cap_nails_per_piece: int | None = None
    ridge_cap_ply_thickness: Length | None = None
    ridge_nail_material: str = ""
    # The rafter-bay vent baffle's net free area per bay (R806.3's channel is the depth the
    # assembly's cavity fills leave; this is what flows through it).
    baffle_nfa_in2_per_bay: float | None = None
    # The baffle bought: its material (empty prints "not chosen" and bills none), the air
    # channel it holds under the deck, square to it (None: R806.3's 1"), and how many a bay takes
    # at each eave.
    baffle_material: str = ""
    baffle_air_gap: Length | None = None
    baffles_per_bay: int = 1
    # The metal eave's two bought choices, both unstated = open on the detail: the gutter
    # hanger with its sealed fastener (a material ref or product name), and the confirmed
    # width of the membrane strip-in over the eave and gutter flanges.
    gutter_hanger: str = ""
    eave_strip_width: Length | None = None
    # Sidewall step flashing (R905.2.8.3) and front-wall apron legs, maker read.
    step_flashing_leg: Length = inch(4)
    apron_wall_leg: Length | None = None
    apron_roof_leg: Length | None = None
    # Kick-out where a sidewall ends at an eave: its length (MN R903.2.1: at least 2 1/2").
    kickout_length: Length | None = None
    flashing_material: str = ""
    # Open metal valley lining (R905.2.8.2): a Table R905.2.8.2 row, its thickness, width,
    # and the ice-barrier band laid under it (a house standard; empty bills none).
    valley_lining_material: str = ""
    valley_lining_metal: str = ""  # a Table R905.2.8.2 row key, e.g. "galvanized_steel"
    valley_lining_thickness_in: float | None = None
    valley_lining_width: Length | None = None
    valley_ice_band_width: Length | None = None
    formed_trim: FormedRoofTrim = FormedRoofTrim()
    source: str = ""


register_constructor("FormedRoofTrim", FormedRoofTrim)
register_constructor("ShingleSpec", ShingleSpec)
register_element(RoofingStandard)
register_constructor("RoofingStandard", RoofingStandard)
