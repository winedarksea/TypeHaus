"""What forms the ceiling over a room, and how low its underside hangs.

Two very different consumers ask the same question, each deriving its own answer:

* ``resolve/construction_ceiling.py`` bills resilient channel across the joist soffit of
  "the deck above this room", and derived that privately;
* ``checks/code/residential/rules.py`` grades R305.1 clear height, and did not derive it
  at all — it read ``Storey.default_ceiling_height``, which is an authored number nothing
  reconciles against the structure. Catlin's basement authors 9'-0" and the decks over it
  actually leave 8'-3 1/2".

Deriving it twice is how the drawing and the code check come to disagree about the same
ceiling, so the selection lives here and both call it.

Nothing in this module reads framing: it works off authored outlines, storey elevations and
member profiles, so it is safe both pre-framing (where the channel finder runs) and
post-resolve (where the checks run).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from shapely.geometry import Polygon

from typehaus.model.assembly import Layer
from typehaus.model.enums import FloorOpeningPurpose, LayerFunction
from typehaus.model.floors import FloorSystem, Slab
from typehaus.model.plan import PlanModel
from typehaus.model.refs import FollowRoof
from typehaus.model.spatial import Roof
from typehaus.resolve.coatings import layer_depth_m
from typehaus.resolve.construction_geometry import _EPS
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, intersection, polygons, union_all

_HOLE_TOLERANCE_M2 = 1e-6


def decks_covering(face: Polygon,
                   candidates: Sequence[tuple[Any, Any]]) -> list[tuple[Any, Any]]:
    """Those of ``candidates`` — ``(storey, deck)`` pairs — that actually roof ``face``.

    AREA, not ``intersects()``: two split-deck halves share a boundary edge, and a boundary
    touch alone satisfies ``intersects()`` for both, so a room on one side of the split
    would read as sitting under both.

    A candidate with NO authored outline cannot be tested and is kept. That is right where
    it is the storey's only deck — catlin's ``FS-ATTIC`` authors none because it spans the
    whole attic footprint — an outlined candidate is always tested, even when it is the only one.
    """
    return [(storey, deck) for storey, deck in candidates
            if not getattr(deck, "outline", ())
            or Polygon([point.xy_m for point in deck.outline]).intersection(face).area > _EPS]


def _is_ceiling_deck(element: Any) -> bool:
    """Could this element be somebody's ceiling?

    A ``walking_surface`` Slab is explicitly not: it rides on TOP of a floor system's
    joists, so its underside is that deck's top, not a room's head. The rule is the
    model's, not any particular house's.
    """
    if isinstance(element, FloorSystem):
        # An open exterior/entry platform sharing a building storey is not that room's
        # ceiling. A deck can opt in explicitly by declaring a ceiling below it.
        return element.service == "floor" or bool(element.ceiling_below)
    return isinstance(element, Slab) and element.datum != "walking_surface"


def ceiling_decks_over(plan: PlanModel, room_storey_tag: str,
                       face: Polygon) -> list[tuple[Any, Any]]:
    """The ``(storey, deck)`` pairs whose underside is the ceiling over ``face``.

    Storeys are searched upward from the room's own and the FIRST one that covers the room
    wins. Elevation order alone is not enough: catlin wedges its garage storey between main
    and second by elevation and the garage decks nothing over the basement, so a storey that
    is merely higher has to be able to come back empty and let the search continue.

    More than one pair comes back where the room straddles a split deck (the second floor's
    truss/I-joist halves) or sits under two different structures — a concrete deck band and
    a joisted deck, which is exactly catlin's basement. Every one of them is a real ceiling
    over PART of the room, and the two kinds of caller take that differently: a clear-height
    check wants the MINIMUM underside (the worst head in the room), while anything drawing
    or billing the ceiling itself wants the pieces apportioned — :func:`ceiling_regions`.
    Neither may pick one and call it the room's.
    """
    room_storey = next((storey for storey in plan.storeys
                        if storey.tag == room_storey_tag), None)
    if room_storey is None:
        return []
    above = [storey for storey in sorted(plan.storeys, key=lambda s: s.elevation.meters)
             if storey.elevation.meters > room_storey.elevation.meters]
    # "Directly overhead" is the next storey drawn as its own floor: a datum drawn with
    # another (``Storey.level``, an attached garage's frost-wall top, decision #171) that
    # sorts between is not the room's ceiling and must not hide the one that is.
    overhead = next((s for s in above if not s.level), None)
    for index, storey in enumerate(above):
        candidates = [(storey, element) for element in plan.storey_elements(storey.tag)
                      if _is_ceiling_deck(element)]
        if not candidates:
            continue
        # A ``level`` datum stands BESIDE the storeys it sorts under, so only real overlap
        # roofs it: the starter's garage (level "main") hung a phantom ceiling off the
        # house's unoutlined decks (#173).
        if (index == 0 or storey is overhead) and not room_storey.level:
            covering = decks_covering(face, candidates)
        else:
            # Past the storey directly overhead, an UNTESTABLE candidate is not evidence.
            # ``decks_covering``'s "keep a deck that authors no outline" rule is safe one
            # storey up, where the deck is the thing over your head by construction; four
            # storeys up it is how the garage came to report its ceiling as the attic floor
            # 20 feet above it, having stepped past a main and a second floor that plainly
            # do not cover it. Real overlap, or nothing.
            outlined = [(s, deck) for s, deck in candidates
                        if getattr(deck, "outline", ())]
            covering = [(s, deck) for s, deck in outlined
                        if Polygon([point.xy_m for point in deck.outline])
                        .intersection(face).area > _EPS]
        if covering:
            return covering
    return []


def stands_in_a_hole(plan: PlanModel, deck: Any, face: Polygon) -> bool:
    """Is ``face`` wholly inside one of ``deck``'s openings, so the deck is not over it?"""
    for tag in getattr(deck, "openings", ()):
        hole = Polygon([point.xy_m for point in plan.by_tag(tag).outline])
        if difference(face, hole).area <= _HOLE_TOLERANCE_M2:
            return True
    return False


def deck_structure_underside_m(storey: Any, deck: Any) -> float | None:
    """Absolute elevation of the naked structure underside — no ceiling hung on it yet.

    A FloorSystem's storey datum is the TOP of its structure, so this is the joist soffit.
    A Slab hangs its own thickness below the datum (or below ``top_elevation`` where it
    authors one), so this is the slab's own bottom face. Shared by
    :func:`ceiling_underside_m` (the deck's own authored ceiling) and
    :mod:`typehaus.resolve.ceilings` (which may hang a different, room-authored stack off
    the same structure), so both derive the same structural fact and only the layers below
    it can differ.
    """
    if isinstance(deck, Slab):
        top: float = (deck.top_elevation.meters if deck.top_elevation is not None
                      else storey.elevation.meters)
        return top - deck.thickness.meters
    if not isinstance(deck, FloorSystem):
        return None
    section = cross_section(deck.joists.member)
    if section is None:
        return None
    top = deck.top_elevation.meters if deck.top_elevation is not None else storey.elevation.meters
    return top - section.depth_m


#: The stock a ``floor:ceiling_channel`` rule hangs a ceiling on — the partitions' RC-1
#: member and ``[framing]`` price key. Its depth is the profile's, never a literal here.
RC_PROFILE = "25 ga. resilient channel"


def rc_depth_m() -> float:
    """RC-1's standoff: laid flat, the profile's ``width_m`` is the depth through the band."""
    return cross_section(RC_PROFILE).width_m


def ceiling_channel_depth_m(library: Any, deck: Any, room_tag: str | None) -> float:
    """How far a ``floor:ceiling_channel`` rule drops ``deck``'s ceiling over ``room_tag``.

    Mirrors the decks ``resolve/construction_ceiling.py`` bills — a membraned FloorSystem,
    under a rule scoped to this room, or under an unscoped rule where the deck authors an
    outline — though the two can part on unusual stacks (a scoped room whose first deck up
    is a Slab or bare). One channel, however many rules name it.
    """
    if not (isinstance(deck, FloorSystem) and deck.ceiling_below):
        return 0.0
    hit = any(rule.applies_to == "floor:ceiling_channel"
              and (rule.scope_ref == room_tag if rule.scope_ref is not None
                   else bool(deck.outline))
              for rule in getattr(library, "construction_rules", ()))
    return rc_depth_m() if hit else 0.0


def ceiling_underside_m(storey: Any, deck: Any, library: Any,
                        room_tag: str | None) -> float | None:
    """Absolute elevation of the underside of ``deck``'s OWN ceiling, or None if derivable.

    A FloorSystem's storey datum is the TOP of its structure, so the room below sees the
    joist soffit less whatever membrane hangs on it. A Slab hangs its own thickness below
    the datum (or below ``top_elevation`` where it authors one). Over ``room_tag``, a
    resilient channel hung on the soffit drops the membrane by its depth.
    """
    underside = deck_structure_underside_m(storey, deck)
    if underside is None:
        return None
    return (underside - ceiling_channel_depth_m(library, deck, room_tag)
            - sum(layer_depth_m(library, layer) for layer in deck.ceiling_below))


#: A soffit box closer to the floor than this hides a riser, floor to deck: nobody passes
#: under it, so it stands in the room like a wall and is no part of its ceiling.
CHASE_HEAD_M = 0.3048  # 1'-0"


def ceiling_soffits(model: ResolvedModel, storey_tag: str,
                    floor_m: float) -> list[tuple[Any, Polygon]]:
    """``(soffit, plan cover)`` for each soffit box hung over the floor at ``floor_m``."""
    covers = [(soffit, Polygon(soffit.outline)) for soffit in getattr(model, "soffits", ())
              if soffit.storey == storey_tag and len(soffit.outline) >= 3
              and soffit.z0_m - floor_m >= CHASE_HEAD_M]
    return [(soffit, cover) for soffit, cover in covers if cover.is_valid]


def room_roof_over(model: ResolvedModel, storey_tag: str, room: Any,
                   face: Polygon) -> Roof | None:
    """The ``Roof`` directly overhead a room with no deck above it, or None.

    An authored ``Room.ceiling=FollowRoof(roof_ref=...)`` names it outright — the room's
    ceiling follows that roof's slope, which is the whole reason ``FollowRoof`` exists.
    Absent that, the room's own storey may carry a ``Roof`` directly (a single-storey
    volume like the garage, ceilinged flat on the truss bottom chord). A porch or a wing may
    carry another, so it is the one covering most of ``face``, the first authored on a tie.
    """
    ceiling = getattr(room, "ceiling", None)
    roofs = {element.tag: element for element in model.plan.storey_elements(storey_tag)
             if isinstance(element, Roof)}
    if isinstance(ceiling, FollowRoof):
        return roofs.get(ceiling.roof_ref)
    best, covered = None, _MIN_REGION_M2
    for tag, element in roofs.items():
        resolved = next((r for r in model.roofs if r.tag == tag), None)
        if resolved is None:
            continue
        area = intersection(Polygon(resolved.footprint), face).area
        if area > covered + _MIN_REGION_M2:
            best, covered = element, area
    return best


#: Below this, an overlap between a room face and a deck outline is a noding sliver rather
#: than a piece of ceiling. 1e-3 m2 is 1.6 sq in — smaller than any real ceiling region and
#: several orders above the micron grid :mod:`typehaus.resolve.overlay` snaps to.
_MIN_REGION_M2 = 1e-3
#: A wall counts as filling the ceiling plane if its z band reaches it within this.
#: Elevations are derived through several sums, so an exact compare would miss.
_FILL_TOL_M = 1e-6
#: How much of a chase a wall must fill before the ceiling below runs through it. The exact
#: figure is not load-bearing; "most of it" is the claim, not "any of it". FO-M-TUBDK is 2%
#: clipped by a partition that merely shares the elevation and stays a void.
#:
#: **The positive case is authored geometry now, not a measured fraction.** ``FO-M-FIRE`` was
#: the one chase on the filled side (~67% brick) until 2026-09-19, when it was retired: the
#: fireplace piers stand in real joist pockets and cut the subfloor directly
#: (``resolve/through_deck.py``), so no chase in catlin is full any more. The rule stays —
#: the day somebody authors a chase round something solid it is the right answer, and
#: subtracting the opening instead cut RM-B-GYM's one 234 SF plane into four fragments nobody
#: builds. ``tests/test_ceilings.py`` covers the branch synthetically.
_FILLED_FRACTION = 0.5


@dataclass(frozen=True)
class CeilingRegion:
    """One piece of a room's ceiling — the part of it under a single deck.

    A room under one deck has exactly one region, carrying the room's whole clear face.
    A room that straddles two decks has one per deck, because the two hang at *different
    elevations* and are two planes, not one: catlin's `RM-B-GYM` sits 234 SF under
    `FS-M-EAST`'s joist soffit at -11 7/8" and 90 SF under `SL-M-DECK`'s EPS soffit at
    -13 7/16", the 1 9/16" step one flat bearing seat costs (`params/main_deck.py`).
    Averaging them, or taking the lower as the room's one ceiling, draws 234 SF of gypsum
    an inch and a half below the joists it is screwed to.
    """

    storey: Any
    deck: Any
    face: Polygon
    structure_z_m: float
    #: True where a deck opening was cut out of this region — the face below is open to the
    #: storey above and there is no ceiling to hang there. Callers that would otherwise
    #: substitute the room's whole clear face (:mod:`typehaus.resolve.ceilings`) have to
    #: use ``face`` instead once this is set, or they draw gypsum across a stair shaft.
    voided: bool = False


def hung_regions(regions: Sequence[CeilingRegion]) -> list[CeilingRegion]:
    """The regions a room's own ``ceiling_lining`` hangs from.

    A deck whose underside is above its storey's datum (a tub platform) stands on that floor.
    Seen through a seam between the decks below, it is not this room's ceiling.
    """
    hung = [r for r in regions if r.structure_z_m <= r.storey.elevation.meters + _EPS]
    return hung or list(regions)


def polygon_parts(geometry: Any) -> list[Polygon]:
    """``geometry`` as a list of real polygons — an overlay result may be neither.

    A ``GeometryCollection`` is unwrapped rather than discarded: cutting a face along a
    line that grazes a hole's edge returns the polygons *and* the degenerate edge itself,
    and dropping the whole collection loses a real piece of ceiling with it.
    """
    return polygons(geometry, _MIN_REGION_M2)


def wall_fill_face(walls: Sequence[Any], z_m: float) -> Polygon | None:
    """The plan footprint of everything standing THROUGH the ceiling plane at ``z_m``.

    Reaching the plane is necessary and NOT sufficient, which is why the caller also weighs
    how much of the opening is covered. Plenty of ordinary partitions cross this elevation —
    catlin's ``W-B-BT-N`` is a basement wall whose z band runs to the main datum — and one of
    them clipping 2% of a chase says nothing about whether the chase is full.
    """
    faces = [Polygon(layer.polygon)
             for wall in walls
             if wall.z0_m - _FILL_TOL_M <= z_m <= wall.z1_m + _FILL_TOL_M
             for layer in wall.layers if len(layer.polygon) >= 3]
    return union_all(faces) if faces else None


def deck_void_face(plan: PlanModel, storey_tag: str, deck: Any,
                   walls: Sequence[Any] = (), z_m: float | None = None) -> Polygon | None:
    """The union of the ``FloorOpening`` faces this deck carries, or None if it carries none.

    A hole in the deck is a hole in the ceiling hung under it — the same ``gross -
    openings`` the take-off already bills (:mod:`typehaus.takeoff.framing`). Without it, a
    room under a stair well resolves a gypsum plane straight across the shaft, in the 3D
    model and in every section cut through it.

    **A FILLED hole is not a void, and that is the difference between a shaft and a chase.**
    An opening exists so that something can pass through the deck, and only sometimes is that
    something air. Catlin's ``FO-M-FIRE`` is the hole ``W-M-FIRE-STUB``'s brick rises through
    on its way from ``W-B-E1``'s pour to the living-room floor: it is full of masonry at every
    elevation, so the gypsum below simply stops at the brick and ``RM-B-GYM`` sees a plain
    ceiling, exactly as ``plan/storeys/main.py`` says it does. Subtracting the whole opening
    instead cut that room's one 234 SF plane into four fragments — 219 + 7 + 2.5 + 1.4 — none
    of which anybody builds.

    So an opening MOSTLY full at the ceiling plane is not a void here at all; a stair well,
    with nothing in it, stays one in full. It is deliberately all-or-nothing rather than a
    subtraction of the fill's own footprint: the wythe is thinner than
    the chase it rises in, and differencing the two leaves an annular gap that resolves to
    1 SF slivers of gypsum nobody hangs. What is really built is board run through and cut to
    the penetration, with the residue packed — one plane, which is what this returns. ``z_m``
    is that plane, and without it (or without ``walls``) this falls back to the whole opening,
    which is the conservative answer.
    """
    tags = tuple(getattr(deck, "openings", ()))
    if not tags:
        return None
    # Unioning every wall footprint is not cheap and almost no deck needs it, so the fill is
    # built at most once and only when a CHASE actually asks for it. Most decks carry no
    # opening at all and return above; the rest usually carry a stair, which never asks.
    fill: Polygon | None = None
    fill_built = False
    faces = []
    for tag in tags:
        opening = plan.by_tag(tag)
        if not getattr(opening, "cuts_ceiling_below", True):
            continue
        outline = getattr(opening, "outline", ())
        if len(outline) < 3:
            continue
        face = Polygon([point.xy_m for point in outline])
        # Only a CHASE can be full. A STAIR is walked through and a HATCH reached through,
        # so both are open by definition however much wall runs along their edges — and the
        # stair well's own trimmer studs DO span the deck, which is why this asks the
        # opening what it is for rather than measuring what stands in it.
        if (walls and z_m is not None
                and getattr(opening, "purpose", None) is FloorOpeningPurpose.CHASE):
            if not fill_built:
                fill, fill_built = wall_fill_face(walls, z_m), True
            if (fill is not None
                    and intersection(face, fill).area >= _FILLED_FRACTION * face.area):
                continue
        faces.append(face)
    return union_all(faces) if faces else None


def ceiling_regions(plan: PlanModel, room_storey_tag: str, face: Polygon,
                    walls: Sequence[Any] = ()) -> list[CeilingRegion]:
    """``face``, cut into one region per deck overhead, each with its structure elevation.

    The single-deck case returns the WHOLE face rather than its intersection with the
    deck's outline: a deck is authored to its own bearing lines and a room's clear face is
    inset from its wall axes, so the two agree to within a fraction of an inch that a clip
    would turn into a missing strip of ceiling. Only where two decks compete for one room
    does the outline become the thing that apportions them.

    A deck that authors no outline (catlin's ``FS-ATTIC``) takes whatever is left of the
    face after the outlined decks have taken their share — it is the storey's blanket deck,
    so "everything the others do not cover" is precisely what it covers.
    """
    usable = [(storey, deck, z)
              for storey, deck in ceiling_decks_over(plan, room_storey_tag, face)
              if (z := deck_structure_underside_m(storey, deck)) is not None]
    if not usable:
        return []
    if len(usable) == 1:
        storey, deck, z = usable[0]
        return _cut_voids(plan, storey, deck, z, [face], walls)
    regions: list[CeilingRegion] = []
    taken: list[Polygon] = []
    # Where two outlines lap, the lower deck hides the higher except through its openings.
    shares: dict[int, list[CeilingRegion]] = {}
    seen: list[Polygon] = []
    for index, (storey, deck, z) in sorted(enumerate(usable), key=lambda item: item[1][2]):
        if not getattr(deck, "outline", ()):
            continue
        # Board follows the sheet, which may run past the joist field to a flush beam's face.
        ring = getattr(deck, "subfloor_outline", ()) or deck.outline
        under = intersection(face, Polygon([point.xy_m for point in ring]))
        lapped = intersection(under, union_all(seen)).area > _MIN_REGION_M2 if seen else False
        parts = polygon_parts(difference(under, union_all(seen)) if lapped else under)
        shares[index] = _cut_voids(plan, storey, deck, z, parts, walls)
        seen.extend(region.face for region in shares[index])
        taken.extend(parts)
    for index in sorted(shares):
        regions.extend(shares[index])
    for storey, deck, z in usable:
        if getattr(deck, "outline", ()):
            continue
        rest = difference(face, union_all(taken)) if taken else face
        parts = polygon_parts(rest)
        regions.extend(_cut_voids(plan, storey, deck, z, parts, walls))
        taken.extend(parts)
    return regions


def _cut_voids(plan: PlanModel, storey: Any, deck: Any, z: float,
               parts: Sequence[Polygon], walls: Sequence[Any] = ()) -> list[CeilingRegion]:
    """``parts`` as regions, less whatever ``deck``'s openings take out of them.

    The share the deck's outline apportions is taken FIRST and the voids come out of that
    share, so a room straddling two decks loses the hole only from the deck that has it.
    """
    voids = deck_void_face(plan, storey.tag, deck, walls, z)
    if voids is None:
        return [CeilingRegion(storey, deck, part, z) for part in parts]
    out: list[CeilingRegion] = []
    for part in parts:
        if not voids.intersects(part) or intersection(part, voids).area <= _MIN_REGION_M2:
            out.append(CeilingRegion(storey, deck, part, z))
            continue
        for piece in polygon_parts(difference(part, voids)):
            for simple in split_holes(piece):
                out.append(CeilingRegion(storey, deck, simple, z, voided=True))
    return out


def split_holes(part: Polygon) -> list[Polygon]:
    """``part`` as one or more polygons with no interior rings.

    A ``Ring`` — the shape every consumer of a resolved outline carries — is a single
    closed loop with no holes, so a ceiling with a stair well punched through its middle
    cannot be expressed as one. Dropping the interior ring is not an option: that is
    exactly the bug this whole subtraction exists to fix, and it fails silently.

    So the donut is sliced into simple pieces along the vertical lines through each hole's
    x-bounds. Cutting at *every* hole bound guarantees each band's x-interval either
    contains a hole's whole width — in which case the hole severs the band into disjoint
    pieces and no interior survives — or misses it entirely. Openings are rectangular and
    axis-aligned, so the seam this leaves runs along the well's own edge, which is where a
    reader would draw it anyway.
    """
    if not part.interiors:
        return [part]
    minx, miny, maxx, maxy = part.bounds
    cuts = sorted({minx, maxx} | {value for interior in part.interiors
                                  for value in (interior.bounds[0], interior.bounds[2])
                                  if minx < value < maxx})
    if len(cuts) < 3:
        return [part]  # the hole spans the full width — nothing to cut against
    out: list[Polygon] = []
    for lo, hi in zip(cuts, cuts[1:], strict=False):
        band = Polygon([(lo, miny), (hi, miny), (hi, maxy), (lo, maxy)])
        for piece in polygon_parts(intersection(part, band)):
            out.extend(split_holes(piece) if piece.interiors else [piece])
    return out


def finish_layer(layers: tuple[Layer, ...]) -> Layer | None:
    """The FINISH-function layer of a layer tuple, room side, or None if it has none."""
    return next((layer for layer in layers if layer.function == LayerFunction.FINISH), None)
