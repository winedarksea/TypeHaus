"""Which beams stand over a beam through the walls between, and what lies wholly on walls.

A beam's reaction comes down the studs of its wall onto whatever is under them. Where that is
another beam's top - its lap on its own support included - the lower beam's plate and studs take
both. The wall's axis may stop short of the corner the upper beam sits on, so this reads
footprints, not axes. Oracle: ``houses/catlin/notes/center_beams.md`` section 5.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.resolve.beam_bearings import BeamLine, structure_ring
from typehaus.resolve.overlay import union_all

_IN = 0.0254
_MIN_M = 1.0 * _IN
_MIN_AREA_M2 = _MIN_M ** 2
_STAND_M = (-0.5 * _IN, 2.5 * _IN)  # a wall's plate above the beam top: the subfloor
_FLOOR_M = (0.0, 30.0 * _IN)  # a wall's plate above the wall top below it: a floor


def beams_over(model, line: BeamLine, lines) -> list[tuple[BeamLine, int, int, float]]:
    """(beam, its span, 0 left | 1 right, station on ``line``) of each end standing on it."""
    body = Polygon(line.ring(0.0, line.length_m))
    found: list[tuple[BeamLine, int, int, float]] = []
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
            if _stands(model, line, refs, land):
                centre, hit = land.centroid, True
                found.append((other, index, end, line.station((centre.x, centre.y))))
        if hit:
            held |= _held(model, other, lines)
    return found


def _held(model, line: BeamLine, lines) -> set[tuple[str, int, int]]:
    """Every beam end standing on ``line``, straight or through another beam on it."""
    ends = {(o.beam.tag, i, end): o for o, i, end, _ in beams_over(model, line, lines)}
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


def _stands(model, line: BeamLine, refs, land) -> bool:
    """Walls under ``land``, one on the next, from one of ``refs`` down to ``line``'s top."""
    here = [w for w in model.walls if len(ring := structure_ring(w)) >= 3
            and Polygon(ring).intersection(land).area > _MIN_AREA_M2]
    level = [w for w in here if _STAND_M[0] <= w.frame_base_z_m - line.top_z <= _STAND_M[1]]
    seen: set[str] = set()
    while level:
        if any(w.tag in refs for w in level):
            return True
        seen.update(w.tag for w in level)
        level = [w for w in here if w.tag not in seen and any(
            _FLOOR_M[0] <= w.frame_base_z_m - below.z1_m <= _FLOOR_M[1] for below in level)]
    return False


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
