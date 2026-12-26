"""What joins a gable-end wall to its roof, in words: the gable leg of ``uplift_path``."""

from __future__ import annotations

import math
import re

from typehaus.hardware.catalog import (
    EXPOSURE_DRY,
    EXPOSURE_TREATED,
    ROLE_STUD_PLATE_TIE,
    hardware_for_role_and_nominal,
)
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.bearing import is_treated
from typehaus.model.enums import LayerFunction
from typehaus.resolve.assembly_material import assembly_structure_material
from typehaus.resolve.framing.profiles import cross_section

_NAIL = re.compile(r"(\d?\.\d+)x(\d+(?:\.\d+)?)")
_IN = 0.0254
_C_D = 1.6
_RING_IN = 1.5  # an RSRS nail's deformed length, from the point (NDS Table L6)
_HEAD_IN = 0.234  # Table 12.2F's smallest head: no nail record here states its own


def gable_joint(model, end) -> tuple[str, str | None, str | None]:
    """(the joint, what connects it, why it cannot be read) for one ``GableEnd``."""
    ties = len(end.stations_m)
    feet = f"{end.length_m * 3.28084:.1f} ft of"
    if end.carries_deck:
        return _to_deck(model, end, ties, feet)
    hardware = (f"{ties} derived LTP4 tying {end.gable_truss}" if end.gable_truss
                else f"{ties} derived gable-end ties") if ties else None
    return f"gable-end wall {end.wall_tag} to {end.roof_tag} over {feet} top plate", hardware, None


def _to_deck(model, end, ties: int, feet: str) -> tuple[str, str | None, str | None]:
    """The deck nailed into the raked plates, and those strapped down to each stud."""
    name = f"gable-end wall {end.wall_tag} to the deck of {end.roof_tag} over {feet} raked plate"
    wall = model.wall(end.wall_tag)
    rules = DEFAULT_HARDWARE_TAKEOFF_CONFIG.wall_ties
    studs = [m for m in wall.members if m.category in rules.tied_stud_categories]
    if not studs:
        return name, None, None
    stud = studs[0]
    exposure = EXPOSURE_TREATED if is_treated(model, wall.assembly, stud.material) \
        else EXPOSURE_DRY
    strap = hardware_for_role_and_nominal(ROLE_STUD_PLATE_TIE, stud.profile, exposure=exposure,
                                          plan=model.plan)
    if strap.allowable is None or strap.allowable.uplift_lb is None:
        return name, None, f"no published uplift is on record for the {strap.model} at each stud"
    roof = next(r for r in model.roofs if r.tag == end.roof_tag)
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    deck = next((layer for layer in assembly.layers
                 if layer.function is LayerFunction.SHEATHING and layer.nailing), None)
    if deck is None:
        return name, None, ("the deck is nailed straight into the wall's raked plate, and the "
                            "roof assembly states no nailing for its deck")
    plate = next(m for m in wall.members if m.category == "raked_plate")
    ref = plate.material or assembly_structure_material(model.plan, wall.assembly)
    gravity = getattr(model.plan.library.material(ref) if ref else None, "specific_gravity", None)
    nail = nail_uplift_lb(deck.nailing.part, gravity, deck.thickness.meters / _IN,
                          cross_section(plate.profile).width_m / _IN)
    if isinstance(nail, str):
        return name, None, f"the deck's nails into the raked plate have no uplift value: {nail}"
    lb, basis = nail
    oc = deck.nailing.edge_oc_in
    return name, (
        f"the deck's {deck.nailing.part} nails at {oc:g}\" o.c. into the upper raked plate "
        f"({lb:.0f} lb a nail, {lb * 12 / oc:.0f} plf: {basis}) and an {strap.model} over the "
        f"plates at each of {len(studs)} studs ({strap.allowable.uplift_lb:,.0f} lb, "
        f"{strap.allowable.species}; the table states no plate slope); the {ties} stud "
        "angles are the lateral tie and are not counted here"), None


def nail_uplift_lb(part: str, gravity: float | None, side_in: float, main_in: float):
    """(a nail's allowable uplift at C_D 1.6 in one ply, its basis), or why there is none: the
    lesser of withdrawal and head pull-through, NDS 2018 12.2.3 and 12.2.5."""
    size = _NAIL.search(part)
    if gravity is None or size is None:
        return f"{part} or the plate's lumber states no size or specific gravity"
    dia, length = float(size[1]), float(size[2])
    bite = min(length, side_in + main_in)
    if part.startswith("RSRS"):
        unit, grip, eq = 1800 * gravity ** 2 * dia, bite - max(length - _RING_IN, side_in), "12.2-5"
    elif "common" in part:
        unit, grip, eq = 1380 * gravity ** 2.5 * dia, bite - side_in, "12.2-3"
    else:
        return f"no NDS withdrawal equation is on record for {part}"
    if grip <= 0:
        return f"{part} does not reach through the deck"
    head = math.pi * _HEAD_IN * gravity ** 2 * min(690 * side_in, 1725 * _HEAD_IN)
    pull, through = unit * grip * _C_D, head * _C_D
    return min(pull, through), (f"NDS 2018 eq. {eq}, SG {gravity:g}, {grip:.2f}\" in the ply"
                                if pull <= through else "NDS 2018 eq. 12.2-6, head pull-through")
