"""Per-room ceiling construction: what covers a room overhead, and its finished plane.

Three sources, in priority order, mirroring ``Room.wall_lining``'s precedence over a wall
assembly's own ``default_lining``:

1. ``Room.ceiling_lining`` — an explicit override authored on the room (the plant room's
   humidity liner, the sauna's T&G).
2. The covering deck's ``ceiling_below`` (``FloorSystem`` or ``Slab``,
   :func:`typehaus.resolve.ceiling_over.ceiling_decks_over`).
3. Where the room has no deck above it at all, its own ``Roof``'s ``default_lining``
   (:func:`typehaus.resolve.ceiling_over.room_roof_over`) — the garage's boarded truss
   bottom chord, or an attic room's ``FollowRoof`` ceiling.

Open-to-structure — none of the three resolves a stack — is a legitimate fallback, not an
error: nothing is billed and nothing is drawn.

A flat plane (a deck overhead, or a room sitting under a truss roof's flat bottom chord)
gets a ``ResolvedSolid`` too, which is what makes it render — the same
``ResolvedSoffit``/``ResolvedSolid`` split :mod:`typehaus.resolve.envelope` already uses
for a dropped ceiling. A room whose ceiling follows a sloped roof
(``Room.ceiling=FollowRoof(...)``) has no single flat plane, so only the layer stack is
carried here; :mod:`typehaus.resolve.roof_linings` draws its sloped board.

**A room is not guaranteed one ceiling.** Where two decks meet inside a room, each hangs
its own board at its own elevation, so the room resolves one record per deck region
(:func:`typehaus.resolve.ceiling_over.ceiling_regions`) — see catlin's `RM-B-GYM`, which
steps 1 9/16" where `FS-M-EAST`'s joist soffit meets `SL-M-DECK`'s deeper EPS band. Every
consumer here reads ``model.ceilings`` as a list and filters by ``room_ref``, so this is a
question of how many records a room contributes, not of a changed shape.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import cached_property
from typing import Any, Literal, NamedTuple

from shapely.geometry import Point, Polygon

from typehaus.model.assembly import Layer
from typehaus.model.plan import PlanModel
from typehaus.model.refs import FollowRoof
from typehaus.resolve.attic_insulation import attic_fill_sweep
from typehaus.resolve.ceiling_over import (
    ceiling_channel_depth_m,
    ceiling_regions,
    ceiling_soffits,
    finish_layer,
    polygon_parts,
    room_roof_over,
    split_holes,
)
from typehaus.resolve.coatings import coating_tags, layer_depth_m
from typehaus.resolve.model import ResolvedCeiling, ResolvedModel, ResolvedSolid, Ring
from typehaus.resolve.overhead import OverheadIndex
from typehaus.resolve.overlay import union_all
from typehaus.resolve.roof_geometry import (
    roof_height_at,
    roof_is_trussed,
    roof_slope_factor,
    roof_underside_depth_m,
)
from typehaus.resolve.room_paint import paint_room, paint_stack_end, paint_standard
from typehaus.resolve.sloped_ceiling import follow_roof_face_at

#: A ceiling's layer stack, room side first — the shape ``ResolvedCeiling.layers`` carries.
Stack = tuple[Layer, ...]
#: Two stacks with equal keys are the same construction, so the decks carrying them line
#: up as ONE ceiling rather than a step. A ``Layer`` is not itself hashable.
StackKey = tuple[tuple[str, str, float, str], ...]


def resolve_ceilings(plan: PlanModel, model: ResolvedModel) -> None:
    """Populate ``model.ceilings`` (and a "ceiling" ``ResolvedSolid`` per flat one).

    Runs after :func:`typehaus.resolve.rooms.resolve_rooms`: it reads each room's resolved
    clear face, so a room that has not yet claimed one has nothing for this stage to hang a
    ceiling under.
    """
    standard = paint_standard(plan)[0]
    for storey in plan.storeys:
        for room in (e for e in plan.storey_elements(storey.tag)
                     if e.element_kind == "Room"):
            resolved_room = next((r for r in model.rooms if r.tag == room.tag), None)
            if resolved_room is None or len(resolved_room.clear_face) < 3:
                continue
            face = Polygon(resolved_room.clear_face)
            painter = paint_room(room, face, 0.0, 0.0, standard, "ceilings")
            coatings = coating_tags(plan.library)
            for uid, tag, outline, layers, structure_z, host in _pieces(
                    model, storey.tag, room, face, resolved_room.clear_face):
                # The room owns its ceiling's paint (resolve/room_paint.py); no depth moves.
                layers = tuple(paint_stack_end(list(layers), 0, [painter], plan.library,
                                               envelope=False)[0])
                z0 = None if structure_z is None else structure_z - sum(
                    layer_depth_m(plan.library, layer) for layer in layers)
                z1 = structure_z
                model.ceilings.append(ResolvedCeiling(
                    uid=uid, tag=tag, storey=storey.tag, room_ref=room.tag,
                    outline=outline, z0_m=z0, z1_m=z1, layers=layers,
                ))
                if z0 is not None and z1 is not None:
                    # The solid is the board: a coating draws no solid of its own.
                    finish = finish_layer(tuple(layer for layer in layers
                                                if layer.material_ref not in coatings))
                    # The solid is filed under the deck that hangs it, like the deck's joists
                    # and its resilient channel (resolve/construction_ceiling.py): hiding a
                    # level in 3D lifts the lid off the rooms below. The record keeps the
                    # room's storey — MEP routing reads it as the room's floor.
                    model.solids.append(ResolvedSolid(
                        uid, tag, host, "ceiling", outline, z0, z1,
                        material=finish.material_ref if finish is not None else None,
                    ))
                    model.solids.extend(_roof_cavity_insulation(
                        plan, model, storey.tag, room, uid, tag, host, outline, z1))
    _drop_clear_heads(model)


def _drop_clear_heads(model: ResolvedModel) -> None:
    """Lower ``clear_height_m`` to a ceiling hung below the deck (a ``ceiling_lining``
    furred down: the sauna's T&G, the plant room's liner), which the room stage, reading
    decks and soffits only, cannot see. A ceiling never raises the head."""
    from dataclasses import replace

    from typehaus.resolve.room_floor import room_finished_floor_elevation

    lowest: dict[str, float] = {}
    for ceiling in model.ceilings:
        if ceiling.z0_m is not None:
            lowest[ceiling.room_ref] = min(ceiling.z0_m, lowest.get(ceiling.room_ref, ceiling.z0_m))
    for index, room in enumerate(model.rooms):
        if room.clear_height_m is None or room.tag not in lowest:
            continue
        head = lowest[room.tag] - room_finished_floor_elevation(model, room)
        if head < room.clear_height_m:
            model.rooms[index] = replace(room, clear_height_m=head)


#: ``(storey, room_ref, cover, face z)`` per flat resolved ceiling — :func:`flat_board_at`.
CeilingFace = tuple[str, str, Any, float]


def ceiling_faces(model: ResolvedModel) -> list[CeilingFace]:
    """Every flat ceiling's plan cover and room face, built once for many point queries."""
    return [(c.storey, c.room_ref, Polygon(c.outline).buffer(1e-6), c.z0_m)
            for c in model.ceilings if c.z0_m is not None and len(c.outline) >= 3]


def flat_board_at(faces: list[CeilingFace], storey_tag: str, room_tag: str | None,
                        xy: tuple[float, float]) -> float | None:
    """The finished ceiling face over ``xy`` in ``room_tag`` (any room when None), or None.

    The plane a ceiling mount with no stated elevation hangs from: the board as resolved
    here, channel and all, not ``Storey.default_ceiling_height``. None over an open well or
    under a sloped ceiling, where the caller keeps its own fallback.
    """
    point = Point(xy)
    hits = [z for storey, room, cover, z in faces
            if storey == storey_tag and (room_tag is None or room == room_tag)
            and cover.covers(point)]
    return min(hits) if hits else None


CeilingKind = Literal["board", "sloped", "soffit", "roof", "stair", "none"]


class CeilingOver(NamedTuple):
    """The finished face over a point. ``z_m`` is None only for ``none``."""

    z_m: float | None
    kind: CeilingKind
    #: The room's ceiling record at the point; under a soffit, the one whose lining it takes.
    board: ResolvedCeiling | None = None
    #: What carries the face when it is no board: the soffit, the roof it slopes with, the stair.
    host: Any = None


class CeilingIndex:
    """The covers :func:`finished_ceiling_at` reads, built once for many point queries."""

    def __init__(self, model: ResolvedModel) -> None:
        self.model = model
        self.boards = [(c, Polygon(c.outline).buffer(1e-6)) for c in model.ceilings
                       if len(c.outline) >= 3]
        self.rooms = {room.tag: room for room in model.rooms}
        self._floors: dict[tuple[str, str | None], float] = {}
        self._soffits: dict[tuple[str, float], list[tuple[Any, Polygon]]] = {}

    @cached_property
    def overhead(self) -> OverheadIndex:
        return OverheadIndex(self.model)

    def floor_m(self, storey_tag: str, room_tag: str | None) -> float:
        """The structural floor a probe starts from: the room's, else the storey datum."""
        from typehaus.resolve.room_floor import room_floor_elevation

        key = (storey_tag, room_tag)
        if key not in self._floors:
            room = self.rooms.get(room_tag or "")
            self._floors[key] = (room_floor_elevation(self.model, room) if room is not None
                                 else self.model.plan.storey(storey_tag).elevation.meters)
        return self._floors[key]

    def soffits(self, storey_tag: str, floor_m: float) -> list[tuple[Any, Polygon]]:
        key = (storey_tag, floor_m)
        if key not in self._soffits:
            self._soffits[key] = [(soffit, cover.buffer(1e-6)) for soffit, cover
                                  in ceiling_soffits(self.model, storey_tag, floor_m)]
        return self._soffits[key]


def finished_ceiling_at(index: CeilingIndex, storey_tag: str, room_tag: str | None,
                        xy: tuple[float, float], *, above_m: float | None = None) -> CeilingOver:
    """What ceiling is over ``xy`` in ``room_tag`` (any room when None): the lowest finished face.

    The room's board, flat or sloped, as resolved here, channel and all (a room that follows its
    roof has the slope, lined or not); a soffit hung under it; with neither, a lined roof's or a
    stair's gypsum underside. ``none`` over an open well
    or under bare framing, where the caller keeps its own rule. Only faces above ``above_m``
    count, when it is given.
    """
    model, point = index.model, Point(xy)
    floor = index.floor_m(storey_tag, room_tag)
    best = CeilingOver(None, "none")

    def lower(found: CeilingOver) -> None:
        nonlocal best
        z = found.z_m
        if (z is not None and (above_m is None or z > above_m)
                and (best.z_m is None or z < best.z_m)):
            best = found

    board = None
    for ceiling, cover in index.boards:
        if (ceiling.storey != storey_tag or room_tag not in (None, ceiling.room_ref)
                or not cover.covers(point)):
            continue
        board = board or ceiling
        if ceiling.z0_m is not None:
            lower(CeilingOver(ceiling.z0_m, "board", ceiling))
        elif (face := follow_roof_face_at(model, ceiling.room_ref, xy)) is not None:
            lower(CeilingOver(face[0], "sloped", ceiling, face[1]))
    if board is None and (face := follow_roof_face_at(model, room_tag, xy)) is not None:
        lower(CeilingOver(face[0], "sloped", None, face[1]))  # open to the rafters
    for soffit, cover in index.soffits(storey_tag, floor):
        if cover.covers(point):
            lower(CeilingOver(soffit.z0_m, "soffit", best.board or board, soffit))
    if best.kind != "none":
        return best
    hit = index.overhead.lowest_above(*xy, floor if above_m is None else above_m)
    if hit is None:
        return best
    stair = next((s for s in model.stairs if s.tag == hit.tag and s.undersides), None)
    if stair is not None:
        return CeilingOver(hit.z_m, "stair", None, stair)
    roof = next((r for r in model.roofs if r.tag == hit.tag), None)
    z = None if roof is None else _lined_roof_z(model, roof, xy)
    return best if z is None else CeilingOver(z, "roof", None, roof)


def roof_lining(model: ResolvedModel, roof: Any) -> Stack:
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    return tuple(getattr(assembly, "default_lining", ()) or ())


def _lined_roof_z(model: ResolvedModel, roof: Any, xy: tuple[float, float]) -> float | None:
    """The room face of the board a roof's assembly hangs under its slope, else None."""
    lining, depth = roof_lining(model, roof), roof_underside_depth_m(model, roof)
    if not lining or depth is None:
        return None
    board = sum(layer_depth_m(model.plan.library, layer) for layer in lining)
    return roof_height_at(roof, xy) - depth - board * roof_slope_factor(roof)


def _roof_cavity_insulation(plan: PlanModel, model: ResolvedModel, storey_tag: str, room: Any,
                            ceiling_uid: str, ceiling_tag: str, host: str,
                            outline: Ring, ceiling_top_m: float) -> list[ResolvedSolid]:
    """Render trussed roof cavity fills as insulation blankets above a flat ceiling.

    Cavity fills normally share their host layer's geometry, so they do not make a second
    solid. That is right for wall bays and roof slopes, but leaves a truss attic's loose fill
    invisible when the room's horizontal ceiling is the geometry the viewer shows. A single
    fill under a gable is cut to the roof plane at the eaves (:mod:`.attic_insulation`).
    """
    if host != storey_tag:
        return []
    roof = room_roof_over(model, storey_tag, room, Polygon(outline))
    if roof is None or not roof.assembly:
        return []
    assembly = plan.library.resolve_assembly(roof.assembly)
    if assembly is None:
        return []
    structure = next((layer for layer in assembly.layers
                      if layer.framing is not None
                      and layer.framing.roof_frame == "truss"), None)
    if structure is None:
        return []

    solids: list[ResolvedSolid] = []
    z0_m = ceiling_top_m
    fills = structure.cavity_fills
    for index, fill in enumerate(fills, start=1):
        thickness_m = (fill.thickness or structure.thickness).meters
        if thickness_m <= 0:
            continue
        sweep = (attic_fill_sweep(model, roof.tag, outline, z0_m, thickness_m)
                 if len(fills) == 1 else None)
        if sweep is not None:
            z1_m = z0_m + max(v for _u, v in sweep.profile)
            solids.append(ResolvedSolid(
                uid=f"{ceiling_uid}-insulation-{index}", tag=f"INSUL-{ceiling_tag}-{index}",
                storey=host, category="insulation", outline=outline, z0_m=z0_m, z1_m=z1_m,
                material=fill.material_ref, sweep=sweep))
            continue
        solids.append(ResolvedSolid(
            uid=f"{ceiling_uid}-insulation-{index}",
            tag=f"INSUL-{ceiling_tag}-{index}",
            storey=host,
            category="insulation",
            outline=outline,
            z0_m=z0_m,
            z1_m=z0_m + thickness_m,
            material=fill.material_ref,
        ))
        z0_m += thickness_m
    return solids


def _pieces(model: ResolvedModel, storey_tag: str, room: Any, face: Polygon,
            clear_face: Ring,
            ) -> Iterator[tuple[str, str, Ring, Stack, float | None, str]]:
    """``(uid, tag, outline, layers, structure_z, host)`` per ceiling this room resolves.

    ``host`` is the storey the ceiling hangs from: the covering deck's, or the room's own
    where a roof on its storey carries it.

    A room whose ceiling resolves to ONE plane — under a single deck, under none, or under
    two decks that hang the same board at the same elevation — keeps the plain
    ``CEIL-<room>`` tag and the room's own clear face verbatim, which is the shape this
    stage emitted before a room could be split, and what an IFC GlobalId minted from the
    uid depends on staying put. Only a room whose ceiling genuinely *steps* takes suffixed
    tags: a deck seam is not by itself a step, and `RM-M-LIVING` spanning both halves of
    the second floor's 11 7/8"-deep truss/I-joist split is one flat ceiling, deliberately.
    What splits `RM-B-GYM` is the 1 9/16" the EPS band hangs
    below the joists beside it, not the fact that two decks meet in the room.
    """
    plan = model.plan
    regions = ceiling_regions(plan, storey_tag, face, model.walls)
    if not regions:
        layers, structure_z = _no_deck_stack(model, storey_tag, room, face)
        if not layers:
            return
        yield (f"{room.uid}-ceiling", f"CEIL-{room.tag}", clear_face, layers, structure_z,
               storey_tag)
        return
    planes: dict[tuple[float, StackKey], list[tuple[Any, Stack]]] = {}
    hung: dict[int, float] = {}  # region id -> the plane the stack hangs from
    for region in regions:
        layers = tuple(room.ceiling_lining or region.deck.ceiling_below)
        if not layers:
            continue
        # A resilient channel on the soffit hangs the board its depth lower.
        hung[id(region)] = z = region.structure_z_m - ceiling_channel_depth_m(
            plan.library, region.deck, room.tag)
        planes.setdefault((round(z, 6), _stack_key(layers)), []).append((region, layers))
    if len(planes) == 1:
        group, = planes.values()
        region, layers = group[0]
        if not any(part.voided for part, _ in group):
            yield (f"{room.uid}-ceiling", f"CEIL-{room.tag}", clear_face, layers,
                   hung[id(region)], region.storey.tag)
            return
        # A deck opening took a bite out of the plane, so the room's clear face is no
        # longer the ceiling's outline — a stair well is open to the storey above and has
        # no board across it. Keep the plain uid/tag on the first (largest) piece so the
        # IFC GlobalId survives the correction; only a plane broken into genuinely
        # disjoint patches by the hole needs an ordinal to tell them apart.
        for index, part in enumerate(_merged(group), start=1):
            nth = "" if index == 1 else f"-{index}"
            yield (f"{room.uid}-ceiling{nth}", f"CEIL-{room.tag}{nth}", part, layers,
                   hung[id(region)], region.storey.tag)
        return
    for group in planes.values():
        region, layers = group[0]
        # Named for the deck, not numbered: "the piece under SL-M-DECK" is what a reader
        # wants off a step, and a deck belongs to exactly one plane so it stays unique.
        # Where a plane is more than one disjoint patch (an L around a chase), the ordinal
        # separates them and nothing else does.
        stem = f"ceiling-{region.deck.tag}"
        for index, part in enumerate(_merged(group), start=1):
            nth = "" if index == 1 else f"-{index}"
            yield (f"{room.uid}-{stem}{nth}", f"CEIL-{room.tag}-{region.deck.tag}{nth}",
                   part, layers, hung[id(region)], region.storey.tag)


def _stack_key(layers: Stack) -> StackKey:
    """A comparable identity for a layer stack — two decks lining alike are one plane."""
    return tuple((layer.name, layer.material_ref, layer.thickness.meters,
                  str(layer.function)) for layer in layers)


def _merged(group: list[tuple[Any, Stack]]) -> list[Ring]:
    """One ring per connected patch of a plane's regions, dissolving any shared edge.

    Largest first, so the piece that keeps the un-suffixed tag is the main body of the
    ceiling rather than whichever patch the overlay happened to emit first.
    """
    merged = union_all([region.face for region, _ in group])
    # Dissolving the seams can hand a hole back: two regions either side of a stair well
    # re-close around it into a donut, and ``_ring`` keeps only an exterior loop. Split
    # again after the union so the hole survives being merged.
    parts = [simple for part in polygon_parts(merged) for simple in split_holes(part)]
    parts.sort(key=lambda part: part.area, reverse=True)
    return [_ring(part) for part in parts]


def _ring(polygon: Polygon) -> Ring:
    """A region polygon's exterior as an open ring, the shape ``Ring`` carries."""
    coords = list(polygon.exterior.coords)
    if len(coords) > 1 and coords[0] == coords[-1]:
        coords = coords[:-1]
    return [(float(x), float(y)) for x, y in coords]


def truss_ceiling_z_m(model: ResolvedModel, storey_tag: str, room: Any,
                      face: Polygon) -> float | None:
    """The underside of the flat board under the trussed roof over ``room``, else None."""
    layers, structure_z = _no_deck_stack(model, storey_tag, room, face)
    source = room_roof_over(model, storey_tag, room, face)
    roof = next((r for r in model.roofs if source is not None and r.tag == source.tag), None)
    if structure_z is None or roof is None or not roof_is_trussed(model, roof):
        return None
    return structure_z - sum(layer_depth_m(model.plan.library, layer) for layer in layers)


def _no_deck_stack(model: ResolvedModel, storey_tag: str, room: Any,
                   face: Polygon) -> tuple[Stack, float | None]:
    """The stack for a room with nothing decked over it — its own roof's lining, or none.

    The elevation is None only for a room following a sloped roof; a room ceilinged flat on
    a truss bottom chord still resolves the storey's own ceiling-height convention, which is
    the plane :mod:`typehaus.resolve.envelope` hangs a `Soffit` from.
    """
    roof = room_roof_over(model, storey_tag, room, face)
    if roof is None:
        return (), None
    plan = model.plan
    assembly = plan.library.resolve_assembly(roof.assembly)
    default_lining = assembly.default_lining if assembly is not None else ()
    layers = tuple(room.ceiling_lining or default_lining)
    if not layers:
        return (), None
    if isinstance(room.ceiling, FollowRoof):
        return layers, None
    storey = next(s for s in plan.storeys if s.tag == storey_tag)
    return layers, storey.elevation.meters + storey.default_ceiling_height.meters
