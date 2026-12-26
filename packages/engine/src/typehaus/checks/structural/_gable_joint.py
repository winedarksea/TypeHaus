"""What joins a gable-end wall to its roof, in words: the gable leg of ``uplift_path``."""

from __future__ import annotations

import math
import re
from typing import NamedTuple

from typehaus.hardware.catalog import (
    EXPOSURE_DRY,
    EXPOSURE_TREATED,
    ROLE_STUD_PLATE_TIE,
    hardware_for_role_and_nominal,
)
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.bearing import is_treated
from typehaus.model.enums import LayerFunction
from typehaus.quantities import M_PER_FT
from typehaus.resolve.assembly_material import assembly_structure_material
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable_edge import edge_strips_m, gable_edges
from typehaus.resolve.roof_geometry import roof_slope_factor
from typehaus.wind import mean_roof_height_ft, wind_basis
from typehaus.wind_tables import roof_corner_suction_psf

_NAIL = re.compile(r"(\d?\.\d+)x(\d+(?:\.\d+)?)")
_IN = 0.0254
_C_D = 1.6
_RING_IN = 1.5  # an RSRS nail's deformed length, from the point (NDS Table L6)
_HEAD_IN = 0.234  # Table 12.2F's smallest head: no nail record here states its own


class GableJoint(NamedTuple):
    name: str
    hardware: str | None = None  # what connects it
    gap: str | None = None  # why it cannot be read
    compared: bool = False  # ``hardware`` is held to a demand
    over: str | None = None  # what connects it, and by how much the demand passes it
    fix: str | None = None


def gable_joint(model, end) -> GableJoint:
    ties = len(end.stations_m)
    feet = f"{end.length_m * 3.28084:.1f} ft of"
    if end.carries_deck:
        return _to_deck(model, end, ties, feet)
    hardware = (f"{ties} derived LTP4 tying {end.gable_truss}" if end.gable_truss
                else f"{ties} derived gable-end ties") if ties else None
    name = f"gable-end wall {end.wall_tag} to {end.roof_tag} over {feet} top plate"
    return GableJoint(name, hardware)


def _to_deck(model, end, ties: int, feet: str) -> GableJoint:
    """The deck nailed into the raked plates, and those strapped down to each stud."""
    name = f"gable-end wall {end.wall_tag} to the deck of {end.roof_tag} over {feet} raked plate"
    wall = model.wall(end.wall_tag)
    rules = DEFAULT_HARDWARE_TAKEOFF_CONFIG.wall_ties
    studs = [m for m in wall.members if m.category in rules.tied_stud_categories]
    if not studs:
        return GableJoint(name)
    stud = studs[0]
    exposure = EXPOSURE_TREATED if is_treated(model, wall.assembly, stud.material) \
        else EXPOSURE_DRY
    strap = hardware_for_role_and_nominal(ROLE_STUD_PLATE_TIE, stud.profile, exposure=exposure,
                                          plan=model.plan)
    if strap.allowable is None or strap.allowable.uplift_lb is None:
        return GableJoint(name, gap=f"no published uplift is on record for the {strap.model} at "
                                    "each stud")
    roof = next(r for r in model.roofs if r.tag == end.roof_tag)
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    deck = next((layer for layer in assembly.layers
                 if layer.function is LayerFunction.SHEATHING and layer.nailing), None)
    if deck is None:
        return GableJoint(name, gap="the deck is nailed straight into the wall's raked plate, "
                                    "and the roof assembly states no nailing for its deck")
    plate = next(m for m in wall.members if m.category == "raked_plate")
    ref = plate.material or assembly_structure_material(model.plan, wall.assembly)
    nail = nail_uplift_lb(deck.nailing.part, _gravity(model, ref), deck.thickness.meters / _IN,
                          cross_section(plate.profile).width_m / _IN,
                          _gravity(model, deck.material_ref))
    if isinstance(nail, str):
        return GableJoint(name, gap="the deck's nails into the raked plate have no uplift value: "
                                    f"{nail}")
    lb, basis = nail
    line_lb = lb * 12 / deck.nailing.edge_oc_in
    per_stud = strap.allowable.uplift_lb
    demand = _demand(model, roof, wall, studs)
    if isinstance(demand, str):
        said = f"no uplift demand is summed: {demand}"
    else:
        plf, stud_lb, psf, width = demand
        said = (f"the demand is {plf:.0f} plf and {stud_lb:.0f} lb at the most loaded stud: "
                f"{psf:.1f} psf, IRC Table R301.2(2) roof zone 3 with R301.2(3), over {width:.2f}' "
                "of deck, no dead load taken off")
        short = [(f"{what} hold {has:,.0f} {unit} and are asked for {asked:,.0f}, "
                  f"{asked / has - 1:.0%} over", fix) for what, has, asked, unit, fix in (
            (f"the deck's nails at {deck.nailing.edge_oc_in:g}\" o.c. into the raked plate",
             line_lb, plf, "plf", "nail the deck closer together along the gable"),
            (f"the {strap.model} ties at the most loaded stud", per_stud, stud_lb, "lb",
             "stand the gable's studs closer together, or tie them with a stronger strap"))
            if asked > has]
        if short:
            return GableJoint(name, over=f"{'; '.join(text for text, _fix in short)}; {said}",
                              fix="; ".join(fix for _text, fix in short))
    return GableJoint(name, (
        f"the deck's {deck.nailing.part} nails at {deck.nailing.edge_oc_in:g}\" o.c. into the "
        f"upper raked plate ({lb:.0f} lb a nail, {line_lb:.0f} plf: {basis}) and an {strap.model} "
        f"over the plates at each of {len(studs)} studs ({per_stud:,.0f} lb, "
        f"{strap.allowable.species}; the maker's page does not address a sloped plate, and this "
        f"one runs {_rise(roof) * 12:g}:12); {said}; the {ties} stud angles are the lateral "
        "tie and are not counted here"), compared=not isinstance(demand, str))


def _rise(roof) -> float:
    return math.sqrt(max(roof_slope_factor(roof) ** 2 - 1.0, 0.0))


def _gravity(model, ref: str | None) -> float | None:
    return getattr(model.plan.library.material(ref) if ref else None, "specific_gravity", None)


def _demand(model, roof, wall, studs) -> tuple[float, float, float, float] | str:
    """(plf along the wall, lb at the worst stud, psf, deck width ft), or why there is none."""
    site = model.plan.project.site
    basis, height = wind_basis(site), mean_roof_height_ft(model)
    edge = next((e for e in gable_edges(model, roof) if wall.tag in e.walls), None)
    if basis is None or height is None:
        return "the site states no complete design wind"
    if edge is None or not edge.flush:
        return "the rake overhangs, and an overhang takes more than the roof field's table"
    psf = roof_corner_suction_psf(basis.speed_mph, basis.exposure, height,
                                  math.degrees(math.atan(_rise(roof))))
    if psf is None:
        return f"IRC Tables R301.2(2) and (3) do not reach {basis.describe()} at {height:.0f} ft"
    strip_m = edge_strips_m(model, roof).get(wall.tag)
    if strip_m is None:
        return "the roof's joists are not framed"
    width = strip_m / M_PER_FT
    at = sorted({round(math.dist(wall.axis[0], m.p0) / M_PER_FT, 3) for m in studs})
    bounds = [-at[0], *at, 2 * math.dist(*wall.axis) / M_PER_FT - at[-1]]
    reach = max((b - a) / 2 for a, b in zip(bounds, bounds[2:], strict=False))
    return psf * width, psf * width * reach, psf, width


def nail_uplift_lb(part: str, gravity: float | None, side_in: float, main_in: float,
                   side_gravity: float | None):
    """(a nail's allowable uplift at C_D 1.6 in one ply, its basis), or why there is none: the
    lesser of withdrawal and head pull-through, NDS 2018 12.2.3 and 12.2.5."""
    size = _NAIL.search(part)
    if gravity is None or side_gravity is None or size is None:
        return f"{part}, the plate's lumber or the deck states no size or specific gravity"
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
    head = math.pi * _HEAD_IN * side_gravity ** 2 * min(690 * side_in, 1725 * _HEAD_IN)
    pull, through = unit * grip * _C_D, head * _C_D
    return min(pull, through), (f"NDS 2018 eq. {eq}, SG {gravity:g}, {grip:.2f}\" in the ply"
                                if pull <= through else
                                f"NDS 2018 eq. 12.2-6, head pull-through, SG {side_gravity:g}")
