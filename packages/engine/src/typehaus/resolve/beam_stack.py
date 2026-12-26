"""Which beams stand over a beam through the walls between, and what lies wholly on walls.

A beam's reaction comes down the studs of its wall onto whatever is under them. Where that is
another beam's top - its lap on its own support included - the lower beam's plate and studs take
both. The wall's axis may stop short of the corner the upper beam sits on, so this reads
footprints, not axes. Oracle: ``houses/catlin/notes/center_beams.md`` section 5.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.resolve.beam_bearings import BeamLine, structure_ring
from typehaus.resolve.geometry_walls import wall_top_at
from typehaus.resolve.overlay import union_all
from typehaus.resolve.solid_categories import is_pour_slab

_IN = 0.0254
_MIN_M = 1.0 * _IN
_MIN_AREA_M2 = _MIN_M ** 2
_STAND_M = (-0.5 * _IN, 2.5 * _IN)  # a wall's plate above the beam top: the subfloor
#: A wall's plate above the wall top below it: a floor. One drawn deeper is read as drawn.
_FLOOR_M = (0.0, 30.0 * _IN)
_HALF_BAY_M = 12.0 * _IN


def beams_over(model, line: BeamLine, lines) -> list[tuple[BeamLine, int, int, float, bool]]:
    """(beam, its span, 0 left | 1 right, station on ``line``, followed) of each end standing on
    it; ``followed`` is False where the end is over it and what stands between is not told."""
    body = Polygon(line.ring(0.0, line.length_m))
    found: list[tuple[BeamLine, int, int, float, bool]] = []
    held: set[tuple[str, int, int]] = set()
    for other in sorted((o for o in lines if o is not line and o.soffit_z > line.top_z),
                        key=lambda o: (o.soffit_z, o.beam.tag)):
        hit = False
        for (index, end), ring in _ends(other):
            land = body.intersection(ring)
            # A nearer beam that holds this end hands its load down with its own.
            if land.area < _MIN_AREA_M2 or (other.beam.tag, index, end) in held:
                continue
            span = other.spans()[index]
            refs = (span.right if end else span.left).refs
            stands = _stands(model, line, refs, land)
            if stands is not False:
                centre, hit = land.centroid, True
                found.append((other, index, end, line.station((centre.x, centre.y)),
                              stands is True))
        if hit:
            held |= _held(model, other, lines)
    return found


def _held(model, line: BeamLine, lines) -> set[tuple[str, int, int]]:
    """Every beam end standing on ``line``, straight or through another beam on it."""
    ends = {(o.beam.tag, i, end): o for o, i, end, *_ in beams_over(model, line, lines)}
    return set(ends).union(*(_held(model, o, lines) for o in ends.values()))


def _ends(line: BeamLine):
    """((span, 0 | 1), footprint) of each end of ``line`` that lies on a wall."""
    depth = line.section.depth_m
    for i, span in enumerate(line.spans()):
        for end, b in enumerate((span.left, span.right)):
            if b.kind == "wall":
                reach = min(b.length_m, depth)
                lo, hi = (b.lo, b.lo + reach) if end else (b.hi - reach, b.hi)
                yield (i, end), Polygon(line.ring(lo, hi))


def _stands(model, line: BeamLine, refs, land) -> bool | None:
    """Do ``refs``' walls under ``land`` come down on ``line``'s top, one on the next? None
    where one of them stops over it and nothing drawn says what it stands on."""
    here = [w for w in model.walls if len(ring := structure_ring(w)) >= 3
            and Polygon(ring).intersection(land).area > _MIN_AREA_M2]
    return _any(_down(model, line, w, here, land, frozenset()) for w in here if w.tag in refs)


def _any(answers) -> bool | None:
    found = set(answers)
    return True if True in found else None if None in found else False


def _down(model, line: BeamLine, wall, here, land, seen) -> bool | None:
    base = wall.frame_base_z_m
    if _STAND_M[0] <= base - line.top_z <= _STAND_M[1]:
        return True
    if base < line.top_z:
        return False  # it runs down beside the beam
    soffit = _floor_soffit(model, base, land)
    if soffit is not None and soffit - line.top_z <= _STAND_M[1]:
        return True  # it stands on the floor whose joists are on the beam
    under = []
    for below in here:
        # A raked wall is as tall here as its rake is here, not as its ridge.
        tops = [wall_top_at(below, x, y) for x, y in land.exterior.coords]
        if below.tag != wall.tag and below.tag not in seen and (
                base - min(tops) >= _FLOOR_M[0] and base - max(tops) <= _FLOOR_M[1]
                or soffit is not None
                and min(tops) - _MIN_M <= soffit <= max(tops) + _MIN_M):
            under.append(below)
    if under:
        return _any(_down(model, line, below, here, land, seen | {wall.tag}) for below in under)
    if soffit is not None:
        return False  # it stands on a floor with a room under it
    if any((s.category == "beam" or is_pour_slab(s.category)) and s.tag != line.beam.tag
           and _STAND_M[0] <= base - s.z1_m <= _STAND_M[1]
           and Polygon(s.outline).intersection(land).area > _MIN_AREA_M2 for s in model.solids):
        return False
    return None


def _floor_soffit(model, base: float, land) -> float | None:
    """The underside of the framed floor a wall at ``base`` stands on over ``land``."""
    for floor in model.floors:
        joists = [m for m in floor.members if m.category == "joist"]
        if (joists and _STAND_M[0] <= base - max(m.z1_m for m in joists) <= _STAND_M[1]
                and _covers(floor, joists, land)):
            return min(m.z0_m for m in joists)
    return None


def _covers(floor, joists, land) -> bool:
    """Is the floor under ``land`` as drawn: its deck less its openings, or, where it has no
    deck, the joists themselves and half a bay each side?"""
    if len(floor.deck_outline) >= 3:
        deck = Polygon(floor.deck_outline)
        for void in floor.deck_voids:
            if len(void) >= 3:
                deck = deck.difference(Polygon(void))
    else:
        deck = union_all([LineString((m.p0, m.p1)).buffer(_HALF_BAY_M, cap_style=2)
                          for m in joists if m.p0 != m.p1])
    return deck.intersection(land).area > _MIN_AREA_M2


def stands_on(model, line: BeamLine, wall) -> bool | None:
    """Does ``wall``, running along ``line`` a floor's depth over it, stand on that floor and the
    floor on the beam? None where nothing drawn says what carries the wall."""
    ring = structure_ring(wall)
    land = Polygon(line.ring(0.0, line.length_m)).intersection(Polygon(ring)) \
        if len(ring) >= 3 else None
    if land is None or land.area < _MIN_AREA_M2:
        return False
    if land.geom_type != "Polygon":
        return None
    along = [w for w in model.walls if len(ring := structure_ring(w)) >= 3
             and Polygon(ring).intersection(land).area > land.area / 2]
    return _down(model, line, wall, along, land, frozenset())


def lies_on_walls(model, line: BeamLine) -> bool:
    """Its whole length, both ends included, is on walls as tall as the ones it names."""
    walls = {w.tag: w for w in model.walls}
    named = [walls[r] for b in line.bearings for r in b.refs if r in walls]
    if not named:
        return False
    storeys, low = {w.storey for w in named}, min(w.z1_m for w in named)
    cover = union_all([Polygon(ring) for w in model.walls
                       if w.storey in storeys and w.z1_m >= low - _MIN_M
                       and len(ring := structure_ring(w)) >= 3]).buffer(1e-4)
    bare = LineString(line.axis).difference(cover)
    return all(part.length <= _MIN_M for part in getattr(bare, "geoms", [bare]))
