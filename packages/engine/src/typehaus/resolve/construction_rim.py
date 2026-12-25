"""Rim-cavity fill: closed-cell foam, and the batt a dry house adds inboard of it.

The rim is where a wood-framed control layer most often fails — the sheathing stops at the
top plate and restarts at the sole plate above, with the floor structure in between — and it
is where a *sheet* barrier cannot go, because there is no continuous plane to lap one onto
between joist ends. In an ordinary room that is an air-sealing problem, and the
``rim-band-air-seal`` detail answers it with a membrane strip and two beads of sealant.

In a room deliberately run wet it is a vapour problem as well, and the only product that is
simultaneously the air barrier, the vapour retarder and the insulation in a cavity that shape
is closed-cell spray foam: bonded, monolithic, no seams. That is material somebody buys, and
a bare Transition (``TR-CATLIN-PLANT-RIM``) can document it but cannot put a quantity in a
takeoff (#45).

Everything here reads the **plan**, not the resolved rooms and floors, because construction
rules run pre-framing: at that point ``model.walls`` exists but ``model.rooms`` and
``model.floors`` do not. ``construction_ceiling.py`` derives a room's face from plan inputs
for exactly the same reason, and this module reuses that derivation rather than repeating it.

``wall:rim_cavity_batt`` shares the foam's deck geometry. It takes a deck only, never a room:
a room scope means a wet room, and a batt there would sit on the warm side of its barrier.
"""

from __future__ import annotations

import math
from collections.abc import Iterator

from typehaus.model.assembly import ConstructionRule
from typehaus.model.floors import FloorSystem
from typehaus.resolve.construction_ceiling import _room_clear_face, _room_storey
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedConstructionReturn, ResolvedModel, ResolvedWall
from typehaus.resolve.partition import faces_weather
from typehaus.resolve.room_walls import bounding_walls

# A floor band whose near face is within this of a wall's own base or top is a band that wall
# crosses. Generous enough for the platform-framing offset (#43) between a wall's z extent and
# the joist band it passes, tight enough never to claim a deck a storey away.
_BAND_REACH_M = 0.40
_EPS = 1e-9
#: The product this rule bills. Named here rather than read off a layer because the foam is
#: not *in* any assembly — it fills the cavity between two of them.
_FOAM_MATERIAL = "closed-cell-spray-foam"
_DEFAULT_DEPTH_M = 0.0762  # 3"
_BATT_MATERIAL = "fiberglass-r13"
_BATT_DEPTH_M = 0.0889  # 3 1/2"

RIM_FOAM = "wall:rim_cavity_foam"
RIM_BATT = "wall:rim_cavity_batt"


def _weather_exposed(wall: ResolvedWall) -> bool:
    """Does this wall face the weather — i.e. is its rim band a cold cavity?

    The rim of an interior partition has conditioned space on both sides and nothing to seal
    against, so foaming it would be a takeoff that invents work. Same test
    ``rim_band_air_seal`` applies before drawing anything.
    """
    return faces_weather(wall)


def _plan_floor_bands(model: ResolvedModel) -> list[tuple[FloorSystem, float, float]]:
    """Every interior floor deck's joist band, as ``(system, z0, z1)``, from plan inputs.

    A deck's joists top out at its storey datum and hang their own depth below it — the same
    arithmetic ``construction_ceiling`` uses to hang a ceiling off the joist soffit.

    ``service="deck"`` systems are excluded, and that exclusion is the whole reason the
    balcony does not get foamed: an exterior walking surface on posts and beams has outdoor
    air on both sides of its rim, so there is no interior-to-exterior band there to close.
    """
    out: list[tuple[FloorSystem, float, float]] = []
    for storey in model.plan.storeys:
        for system in model.plan.storey_elements(storey.tag):
            if not isinstance(system, FloorSystem) or system.service != "floor":
                continue
            depth = cross_section(system.joists.member).depth_m
            out.append((system, storey.elevation.meters - depth, storey.elevation.meters))
    return out


def _run_outline(wall: ResolvedWall, u0: float, u1: float,
                 depth_m: float) -> list[tuple[float, float]]:
    """A rectangle along ``wall``'s axis from ``u0`` to ``u1``, ``depth_m`` across.

    Drawn on the wall axis rather than on a layer face: the foam fills the framing's own
    depth at the rim, and the axis is the one line that is the same for both floor systems
    the wall crosses.
    """
    (x0, y0), (x1, y1) = wall.axis
    length = math.hypot(x1 - x0, y1 - y0)
    if length <= _EPS:
        return []
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -uy * depth_m / 2.0, ux * depth_m / 2.0
    a = (x0 + ux * u0, y0 + uy * u0)
    b = (x0 + ux * u1, y0 + uy * u1)
    return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny),
            (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]


def _find_rim_cavity_foam(model: ResolvedModel, rule: ConstructionRule) \
        -> Iterator[ResolvedConstructionReturn]:
    """Closed-cell foam in every floor band the scoped room's exterior walls cross.

    One return per (bounding weather-exposed wall, floor band); two decks meeting on one
    level share that band and its one rim. So a room on a framed storey
    yields two per wall — the deck under it and the deck over it. Both are needed, and for
    the same reason: joists run one way, so one wall takes their *ends* while the wall at
    right angles takes a parallel rim bay, and each is a direct path from a floor cavity into
    the coldest part of an exterior wall.

    ``length_m`` is the shared run of wall and room, not the wall's whole length: a wall that
    borders the room over part of its run is foamed over that part. ``thickness_m`` is the
    authored ``dimension`` — the depth specified, which is what turns lineal feet into the
    board-feet a sprayer quotes.

    ``scope_ref`` is required. A predicate that fired on "every exterior wall of every room"
    would foam the whole house; which rooms are run wet is a room decision, exactly as the
    resilient channel under one living-room ceiling is.
    """
    if rule.scope_ref is None:
        return
    material = rule.material_ref or _FOAM_MATERIAL
    bands = _plan_floor_bands(model)
    deck = [band for band in bands if band[0].tag == rule.scope_ref]
    if deck:
        depth_m = rule.dimension.meters if rule.dimension is not None else _DEFAULT_DEPTH_M
        yield from _deck_rim(model, rule, deck[0], material, depth_m)
        return
    storey = _room_storey(model.plan, rule.scope_ref)
    if storey is None:
        return
    face = _room_clear_face(model, storey.tag, rule.scope_ref)
    if face is None:
        return
    depth_m = rule.dimension.meters if rule.dimension is not None else _DEFAULT_DEPTH_M
    room = _RoomProbe(storey.tag, list(face.exterior.coords[:-1]))

    for wall, (u0, u1) in bounding_walls(model, room):
        if not _weather_exposed(wall) or u1 - u0 <= _EPS:
            continue
        outline = _run_outline(wall, u0, u1, depth_m)
        if not outline:
            continue
        for system, band_z0, band_z1 in _one_per_level(bands):
            if _crosses(wall, band_z0, band_z1):
                yield _rim_return(rule, wall, system, band_z0, band_z1, outline, depth_m,
                                   u1 - u0, material)


def _find_rim_cavity_batt(model: ResolvedModel, rule: ConstructionRule) \
        -> Iterator[ResolvedConstructionReturn]:
    """The batt inboard of the foam, over the whole rim of the deck ``scope_ref`` names."""
    depth_m = rule.dimension.meters if rule.dimension is not None else _BATT_DEPTH_M
    for band in _plan_floor_bands(model):
        if band[0].tag == rule.scope_ref:
            yield from _deck_rim(model, rule, band, rule.material_ref or _BATT_MATERIAL, depth_m)


def deck_tags(model: ResolvedModel) -> list[str]:
    """What a batt rule's ``scope_ref`` may name."""
    return [system.tag for system, _z0, _z1 in _plan_floor_bands(model)]


def _one_per_level(bands):
    """One band per deck top, the deepest: decks side by side on a level share the rim."""
    levels: dict[float, tuple[FloorSystem, float, float]] = {}
    for band in bands:
        held = levels.get(round(band[2], 3))
        if held is None or band[1] < held[1] - _EPS:
            levels[round(band[2], 3)] = band
    return list(levels.values())


def _crosses(wall: ResolvedWall, band_z0: float, band_z1: float) -> bool:
    return (abs(band_z1 - wall.z0_m) <= _BAND_REACH_M
            or abs(band_z0 - wall.z1_m) <= _BAND_REACH_M)


def _deck_rim(model: ResolvedModel, rule: ConstructionRule,
              band: tuple[FloorSystem, float, float], material: str,
              depth_m: float) -> Iterator[ResolvedConstructionReturn]:
    """A deck-scoped rule: the whole band of one floor system, every weather wall on it.

    The band is cold on every side, so the run is each wall's full length. Only the walls
    standing on the deck count: the ones under it end at the same band.
    A storey that joins the deck's level stands beside the deck, not on it (#171), so its
    walls never meet this band however close their heights.
    """
    system, band_z0, band_z1 = band
    beside = {storey.tag for storey in model.plan.storeys
              if storey.level and storey.level != storey.tag
              and system not in model.plan.storey_elements(storey.tag)}
    for wall in model.walls:
        if (wall.storey in beside or not _weather_exposed(wall)
                or abs(band_z1 - wall.z0_m) > _BAND_REACH_M):
            continue
        (x0, y0), (x1, y1) = wall.axis
        run = math.hypot(x1 - x0, y1 - y0)
        outline = _run_outline(wall, 0.0, run, depth_m)
        if outline:
            yield _rim_return(rule, wall, system, band_z0, band_z1, outline, depth_m, run,
                               material)


def _rim_return(rule, wall, system, band_z0, band_z1, outline, depth_m, run_m,
                 material) -> ResolvedConstructionReturn:
    foam = rule.applies_to == RIM_FOAM
    return ResolvedConstructionReturn(
        uid=f"CR-{wall.uid}-{system.tag}-rim{'foam' if foam else 'batt'}",
        tag=rule.tag, storey=wall.storey, kind=rule.kind,
        applies_to=rule.applies_to, takeoff_category=rule.takeoff_category,
        material_ref=material,
        element_tags=(wall.tag, system.tag, rule.scope_ref),
        outline=outline,
        z0_m=band_z0, z1_m=band_z1,
        thickness_m=depth_m, length_m=run_m,
        lap_m=depth_m,
        # Foam is the insulation, the air barrier and the vapour retarder at once; a batt
        # is insulation only.
        thermal_continuity=True,
        air_vapor_continuity=foam,
        sealant="foam-to-sheathing bond (no seam)" if foam else None,
        returning_layer=material,
        # The rim band is already a derived storey-stack condition, so this joins the
        # Transition that documents it rather than inventing a key of its own.
        condition_key=None,
    )


class _RoomProbe:
    """The two fields :func:`bounding_walls` reads, for a room that is not resolved yet.

    Not a ``ResolvedRoom``: that record carries an occupancy, an area and a floor finish
    which do not exist at the construction stage, and inventing them to satisfy a
    constructor would put three fabricated values into the one place a reader would trust
    them.
    """

    __slots__ = ("storey", "clear_face")

    def __init__(self, storey: str, clear_face: list[tuple[float, float]]) -> None:
        self.storey = storey
        self.clear_face = clear_face


__all__ = ["RIM_BATT", "RIM_FOAM", "_find_rim_cavity_batt", "_find_rim_cavity_foam", "deck_tags"]
