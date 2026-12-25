"""The plane a foot actually lands on, storey by storey.

A storey elevation is the TOP OF JOISTS. A deck's ``deck_z1_m`` is the top of the subfloor
sheet. Neither is the walking surface: the floor finish stands on the second of those, and
until ``Material.finish_thickness_in`` existed nobody could say by how much — ``Room``
carries a bare ``floor_finish`` tag with no depth. That gap is why catlin's basement flight
climbed to the main joist tops and left an 8 1/4" step onto a floor 15/16" higher, at 0 FAIL
(plans/TODO.md).

Two rules make this honest rather than convenient:

* **Structure and finish are separate answers.** ``deck_top_m`` is measured; ``finish_in``
  may be ``None`` because a covering exists whose depth nobody stated. A reader that wants
  the walking surface gets ``None`` in that case and must report UNKNOWN — never the deck
  top, which would silently under-measure by whatever the finish is.
* **A coating is a sourced zero, not a missing number.** ``Material.coating`` says outright
  that a sealer or a polish has no plane of its own, so a sealed slab resolves to a surface
  exactly at the deck rather than to UNKNOWN.

Leaf module: it reads ``ResolvedModel`` and the plan's material catalog and imports no
check, takeoff or emitter.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from shapely.geometry import Point, Polygon

from typehaus.resolve.door_floor_finish import DECK_ABOVE_M
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.room_lookup import axis_polygon, axis_ring
from typehaus.resolve.slab_clip import floor_plan
from typehaus.resolve.solid_categories import SLAB_FAMILY, in_slab_family

# Deck covers shrink by this before containment. Stair edges and room boundaries are
# authored on the very lines a deck's outline and voids are cut to, so a boundary probe
# otherwise flips between in-void and on-deck on float summation error. 5 mm decides no
# real floor — the same epsilon ``code.R311_7_2_stair_headroom`` samples cover with.
_PLAN_EPS_M = 0.005


@lru_cache(maxsize=4096)
def _ring_bounds(ring: tuple[tuple[float, float], ...]):
    xs, ys = zip(*ring, strict=True)
    return min(xs), max(xs), min(ys), max(ys)


def _ring_key(ring):
    if isinstance(ring, tuple) and (not ring or isinstance(ring[0], tuple)):
        return ring
    return tuple(tuple(vertex) for vertex in ring)


@lru_cache(maxsize=2048)
def _shrunk_polygon(
    outline: tuple[tuple[float, float], ...],
    holes: tuple[tuple[tuple[float, float], ...], ...],
) -> Polygon:
    """Reuse the costly inward buffer for the many probes against each floor outline."""
    return Polygon(outline, holes=[list(void) for void in holes]).buffer(-_PLAN_EPS_M)


@dataclass(frozen=True)
class FloorSurface:
    """What stands at one point, structure and finish stated separately."""

    deck_tag: str
    #: Top of the subfloor sheet, decking, slab or hardscape — always known.
    deck_top_m: float
    #: The room whose finish was read, or ``None`` where no room covers the probe.
    room_tag: str | None
    #: The authored ``floor_finish`` tag, or ``None`` for a bare deck.
    finish_ref: str | None
    #: Inches the finish stands proud of the deck. ``0.0`` for a coating or a bare deck;
    #: ``None`` where a covering exists whose depth the catalog does not state.
    finish_in: float | None

    @property
    def surface_m(self) -> float | None:
        """The plane underfoot, or ``None`` when the finish depth is unstated."""
        if self.finish_in is None:
            return None
        return self.deck_top_m + self.finish_in * 0.0254


def finish_depth_in(model: ResolvedModel, finish_ref: str | None) -> float | None:
    """Inches a ``floor_finish`` tag adds, ``0.0`` for a coating, ``None`` if unstated."""
    if finish_ref is None:
        return 0.0
    for material in model.plan.library.materials:
        if material.tag != finish_ref:
            continue
        if material.finish_thickness_in is not None:
            return material.finish_thickness_in
        # A coating is a sourced zero: it is billed by area and has no plane of its own.
        return 0.0 if material.coating else None
    return None


def _bbox_misses(point: tuple[float, float], ring) -> bool:
    """True when ``point`` lies outside ``ring``'s bounding box.

    A cheap gate in front of the expensive one. ``buffer(-eps)`` only ever *shrinks* a
    polygon, so a probe outside the raw outline's bbox cannot be covered by the shrunk one —
    and that negative buffer is a GEOS offset-curve build, the single most expensive call in
    the resolve pipeline: every probe used to buffer every deck and every slab in the house
    (~1,300 offsets per ``resolve.placeables``, ~40% of the stage). Almost none of them can
    contain the probe.
    """
    x, y = point
    ring = _ring_key(ring)
    min_x, max_x, min_y, max_y = _ring_bounds(ring)
    return not (min_x <= x <= max_x and min_y <= y <= max_y)


def _covers(model: ResolvedModel, point: tuple[float, float], over_wells: bool = False):
    """(tag, storey, structural top) for every modelled surface standing at ``point``;
    ``over_wells`` reads each deck as if its own holes were floor.

    **Deliberately not filtered by storey.** A storey is a filing decision and the question
    here is physical: catlin's garage service flight is filed on ``garage`` at both ends and
    arrives on ``FS-BW-GARAGE``, a deck filed on ``main``, so a storey-scoped lookup finds
    only the slab 2'-10" under its own foot and reports a 27" top riser. The caller
    disambiguates by elevation instead, which is the honest question anyway.

    A framed deck's stair wells are holes in its cover, so a probe inside one finds the deck
    it passes *through* rather than the deck it lands on. Hardscape is included because an
    exterior flight foots on it: a surface's near edge is the one against the building,
    which is the edge a flight meets (the far edge falls 2% away under R401.3).
    """
    probe = Point(*point)
    for floor in model.floors:
        outline = _ring_key(floor.deck_outline)
        if len(outline) < 3 or _bbox_misses(point, outline):
            continue
        holes = tuple(_ring_key(void) for void in floor.open_voids)  # a lid is floor
        holes = () if over_wells else holes
        cover = _shrunk_polygon(outline, holes)
        if not cover.is_empty and cover.contains(probe):
            yield floor.tag, floor.storey, floor.deck_top_at(*point)
    for solid in model.solids:
        if solid.category not in SLAB_FAMILY:
            continue
        floor_ring, floor_voids = floor_plan(model, solid)  # a flush footing is floor
        outline = _ring_key(floor_ring)
        if len(outline) < 3 or _bbox_misses(point, outline):
            continue
        holes = () if over_wells else tuple(_ring_key(void) for void in floor_voids)
        cover = _shrunk_polygon(outline, holes)
        if not cover.is_empty and cover.contains(probe):
            yield solid.tag, solid.storey, solid.top_at(*point)  # a falling pour's plane
    for well in getattr(model, "window_wells", ()):
        if well.cast is not None and _shrunk_polygon(
                _ring_key(well.inner_ring), ()).contains(probe):
            yield well.tag, well.storey, well.floor_top_at(point)
    for surface in getattr(model.plan.project.site, "impervious_surfaces", ()):
        verts = tuple(vertex.xy_m for vertex in surface.outline)
        if (len(verts) >= 3 and not _bbox_misses(point, verts)
                and _shrunk_polygon(verts, ()).contains(probe)):
            yield f"'{surface.label}'", None, surface.near_elevation.meters


def surfaces_at(model: ResolvedModel, point: tuple[float, float],
                over_wells: bool = False) -> list[FloorSurface]:
    """Every plane a foot could land on at ``point``, finish resolved, unordered.

    More than one is the normal case, not an error: a bridge deck laps the slab under it,
    and a landing laps the floor it serves. Which one a flight means is an elevation
    question, so this reports them all and leaves that to the caller.
    """
    out: list[FloorSurface] = []
    for tag, storey, top in _covers(model, point, over_wells):
        room_tag, finish_ref, finish_in = (
            room_finish_at(model, storey, point) if storey is not None
            else (None, None, 0.0))
        # A deck carrying its own ``floor_finish`` outranks the room's, which is the FIELD
        # finish (resolve/rooms.py::_derived_finish_zones bills the same way). Catlin's
        # RM-M-LIVING is the case: it is authored LVP and spans a wood bay and a coated
        # concrete band, and its centroid lands on the band. Taking the room's finish there
        # stood the plank on top of the cap and lifted the floor 6 mm.
        own = own_finish(model, tag)
        if own is not None:
            finish_ref, finish_in = own, finish_depth_in(model, own)
        out.append(FloorSurface(deck_tag=tag, deck_top_m=top, room_tag=room_tag,
                                finish_ref=finish_ref, finish_in=finish_in))
    return out


def underfoot(surfaces: list[FloorSurface]) -> list[FloorSurface]:
    """``surfaces`` of one point less each one another lies on: decking hides its joists."""
    def top(surface: FloorSurface) -> float:
        return surface.deck_top_m + (surface.finish_in or 0.0) * 0.0254

    return [s for s in surfaces if not any(
        top(s) < top(other) and other.deck_top_m <= s.deck_top_m + DECK_ABOVE_M
        for other in surfaces)]


def laid_on(model: ResolvedModel, storey: str, deck_tag: str, deck_top_m: float,
            point: tuple[float, float]) -> list[FloorSurface]:
    """The decking of ``storey`` lying on ``deck_tag`` at ``point``, any well read as floor."""
    filed = {getattr(element, "tag", None) for element in model.plan.storey_elements(storey)}
    return [s for s in surfaces_at(model, point, over_wells=True)
            if s.deck_tag in filed - {deck_tag}
            and deck_top_m <= s.deck_top_m <= deck_top_m + DECK_ABOVE_M]


def own_finish(model: ResolvedModel, deck_tag: str) -> str | None:
    """The ``floor_finish`` a ``FloorSystem``/``Slab`` states for itself, if any."""
    by_tag = getattr(model.plan, "by_tag", None)
    element = by_tag(deck_tag) if by_tag is not None else None
    return getattr(element, "floor_finish", None)


def room_finish_at(model: ResolvedModel, storey: str, point: tuple[float, float]
                   ) -> tuple[str | None, str | None, float | None]:
    """(room tag, finish ref, inches) for the room covering ``point``, finish alone.

    Split from ``floor_surface_at`` because the two halves are not always asked at the same
    place. A stair's top nosing stands inside its own well, where no deck covers it — the
    arrival deck is the one the well is a hole in — but a ``Room``'s axis cell is not
    cut by a floor opening, so the room whose finish the flight lands on is readable right
    there. Returns ``(None, None, 0.0)`` where no room covers the probe: outdoors and in a
    garage bay there is no covering to stand on, which is a bare deck, not a missing number.
    """
    probe = Point(*point)
    for room in model.rooms:
        if (room.storey != storey or len(axis_ring(room)) < 3
                or _bbox_misses(point, axis_ring(room))):
            continue
        if axis_polygon(room).covers(probe):
            excluded = any(Polygon(outline, holes=list(holes)).covers(probe)
                           for outline, holes in room.floor_finish_exclusions)

            ref = room.floor_finish
            for zone in room.finish_zones:
                if len(zone.outline) >= 3 and Polygon(zone.outline).covers(probe):
                    ref = zone.material_ref
                    break
            if excluded and not any(material.tag == ref and material.coating
                                    for material in model.plan.library.materials):
                return room.tag, None, 0.0
            return room.tag, ref, finish_depth_in(model, ref)
    return None, None, 0.0


def deck_owning_opening(model: ResolvedModel, storey: str,
                        opening_tag: str) -> tuple[str, float] | None:
    """(tag, top of the structural plane) for the deck a FloorOpening is cut in.

    A stair's arrival floor is the deck its well is a hole in, and that cannot be probed in
    plan: every point of the well is inside the hole. The authored element is the one that
    knows, and ``resolve/stairs/dispatch.py`` has already refused any stair whose opening no
    deck on the destination storey owns.
    """
    from typehaus.model.floors import FloorSystem, Slab

    for element in model.plan.storey_elements(storey):
        if not isinstance(element, (FloorSystem, Slab)):
            continue
        if opening_tag not in element.openings:
            continue
        for floor in model.floors:
            if floor.tag == element.tag:
                # A tilted deck is read at the opening's own centre.
                opening = model.plan.by_tag(opening_tag)
                ring = [p.xy_m for p in getattr(opening, "outline", ())]
                if floor.deck_plane is None or not ring:
                    return floor.tag, floor.deck_z1_m
                cx = sum(p[0] for p in ring) / len(ring)
                cy = sum(p[1] for p in ring) / len(ring)
                return floor.tag, floor.deck_top_at(cx, cy)
        for solid in model.solids:
            if solid.tag == element.tag and in_slab_family(solid.category):
                opening = model.plan.by_tag(opening_tag)
                ring = [p.xy_m for p in getattr(opening, "outline", ())]
                if not solid.lifts or not ring:
                    return solid.tag, solid.z1_m
                return solid.tag, solid.top_at(sum(p[0] for p in ring) / len(ring),
                                               sum(p[1] for p in ring) / len(ring))
    return None
