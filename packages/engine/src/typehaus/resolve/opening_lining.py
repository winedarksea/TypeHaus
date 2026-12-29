"""A floor opening's lining: the finish closing the joist band on every edge of the well.

Inside a house the platform lap has nothing to lap: a wall's finish stops at its plate
(``layer_bands.clamp_to_plates``), and a stair well shows the truss ends and trimmers
between that plate and the deck above. ``FloorOpening.lining`` closes the band in the plane
of the finished hole — the outline — from the ceiling below, or the lower top of a wall
under that edge, to the joist tops, where the deck sheet runs over it to that same edge.
The framing behind it has already stepped back by the stack's thickness
(``floor_openings``). The face coat is drawn as a film; the bill reads ``ResolvedFloor``.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace

from shapely.geometry import LineString, Polygon

from typehaus.model.floors import FloorSystem
from typehaus.resolve.coatings import COATING_SKIN_M
from typehaus.resolve.floor_openings import OpeningFrame
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.layer_bands import wall_body_band
from typehaus.resolve.model import ResolvedSolid, ResolvedStair, ResolvedWall
from typehaus.resolve.overlay import union_all

_EDGES = ("south", "north", "west", "east")
#: A wall finish stopping further than this under the ceiling plane is not closing the band.
_MAX_DROP_M = 0.1
#: A wall must run this far along an edge to carry it; a butting end does not.
_MIN_EDGE_RUN_M = 0.1
_FACE_TOLERANCE_M = 1e-3


def _edge_lines(frame: OpeningFrame) -> dict[str, LineString]:
    x0, x1, y0, y1 = frame.minx, frame.maxx, frame.miny, frame.maxy
    return {"south": LineString([(x0, y0), (x1, y0)]), "north": LineString([(x0, y1), (x1, y1)]),
            "west": LineString([(x0, y0), (x0, y1)]), "east": LineString([(x1, y0), (x1, y1)])}


def _edge_bases(frame: OpeningFrame, z0: float,
                walls: Iterable[ResolvedWall]) -> dict[str, float]:
    """Each edge's lining bottom: ``z0``, dropped to a wall top stopping just under it."""
    bases = dict.fromkeys(_EDGES, z0)
    lines = _edge_lines(frame)
    for wall in walls:
        top = wall_body_band(wall)[1]
        if not z0 - _MAX_DROP_M <= top < z0:
            continue
        polygons = [Polygon(layer.polygon) for layer in wall.body_layers()
                    if len(layer.polygon) >= 3]
        if not polygons:
            continue
        face = union_all(polygons).buffer(_FACE_TOLERANCE_M)
        for edge, line in lines.items():
            if line.intersection(face).length >= _MIN_EDGE_RUN_M:
                bases[edge] = min(bases[edge], top)
    return bases


def _film_boxes(frame: OpeningFrame) -> tuple[tuple[float, float, float, float], ...]:
    """The face coat's display skin, inside the outline, one box per edge, tiled."""
    x0, x1, y0, y1 = frame.minx, frame.maxx, frame.miny, frame.maxy
    s = COATING_SKIN_M
    return ((x0, x1, y0, y0 + s), (x0, x1, y1 - s, y1),
            (x0, x0 + s, y0 + s, y1 - s), (x1 - s, x1, y0 + s, y1 - s))


def lining_solids(frame: OpeningFrame, storey: str, z0: float, z1: float,
                  coating: str | None = None, walls: Iterable[ResolvedWall] = (),
                  stairs: Iterable[ResolvedStair] = (), decks: Iterable[Polygon] = ()
                  ) -> tuple[list[ResolvedSolid], float]:
    """``(solids, well-face area m²)``: one solid per edge per layer, corners lapped.

    Layer ``i`` sits at offset ``o`` outboard of the outline. The south/north strips run
    the full outer corner; the west/east strips stop at the inner face of those, so no two
    strips of one layer overlap. ``unlined_edges`` get none, and a strip stops at each of
    ``decks``: a smaller deck filled into the well, whose own floor closes that run.
    """
    opening = frame.opening
    x0, x1, y0, y1 = frame.minx, frame.maxx, frame.miny, frame.maxy
    bases = _edge_bases(frame, z0, walls)
    solids: list[ResolvedSolid] = []
    offset = 0.0
    for layer_index, layer in enumerate(opening.lining):
        t = layer.thickness.meters
        o, ot = offset, offset + t
        w, e = (0.0 if side in opening.unlined_edges else ot for side in ("west", "east"))
        boxes = ((x0 - w, x1 + e, y0 - ot, y0 - o), (x0 - w, x1 + e, y1 + o, y1 + ot),
                 (x0 - ot, x0 - o, y0 - o, y1 + o), (x1 + o, x1 + ot, y0 - o, y1 + o))
        for edge, (bx0, bx1, by0, by1) in zip(_EDGES, boxes, strict=True):
            solids.append(ResolvedSolid(
                f"{opening.uid}-LN{layer_index}{edge[0].upper()}",
                f"{opening.tag}-lining-{edge}-{layer.name}", storey, "opening_lining",
                [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], bases[edge], z1,
                material=layer.material_ref))
        offset = ot
    if opening.lining and coating is not None:
        for edge, (bx0, bx1, by0, by1) in zip(_EDGES, _film_boxes(frame), strict=True):
            solids.append(ResolvedSolid(
                f"{opening.uid}-LNP{edge[0].upper()}", f"{opening.tag}-lining-{edge}-paint",
                storey, "opening_lining",
                [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], bases[edge], z1,
                material=coating))
    if not opening.lining:
        return solids, 0.0
    skipped = tuple(f"{opening.tag}-lining-{edge}-" for edge in opening.unlined_edges)
    solids = [solid for solid in solids if not solid.tag.startswith(skipped)]
    decks = tuple(deck.buffer(_FACE_TOLERANCE_M, join_style="mitre") for deck in decks)
    solids = _cut_for_stairs(solids, stairs, decks)
    lines = {edge: line for edge, line in _edge_lines(frame).items()
             if edge not in opening.unlined_edges}
    if decks:
        filled = union_all(list(decks))
        lines = {edge: line.difference(filled) for edge, line in lines.items()}
    area = sum(line.length * (z1 - bases[edge]) for edge, line in lines.items())
    return solids, area


def _landing_boxes(solid: ResolvedSolid, stairs: Iterable[ResolvedStair], along: int
                   ) -> list[tuple[float, float, float, float]]:
    """``(lo, hi, z0, z1)`` where each flight's stringers and their ledger pass this board."""
    from typehaus.resolve.stairs.stringer_ends import FOOT, HEAD

    board = Polygon(solid.outline)
    found: dict[tuple[str, str], list[tuple[float, float, float, float]]] = {}
    for stair in stairs:
        for member in stair.members:
            job = (member.connection or "").startswith((HEAD, FOOT))
            if not job and (member.category != "stringer" or member.connection is not None):
                continue
            ring, z0, z1 = member_footprint(member)
            meet = Polygon(ring).intersection(board)
            if meet.area < 1e-6 or z0 >= solid.z1_m or z1 <= solid.z0_m:
                continue
            if member.elevation_profile is not None:  # only what stands over the board
                start, run = member.p0[1 - along], member.p1[1 - along] - member.p0[1 - along]
                near = [abs(p[1 - along] - start) for p in meet.exterior.coords]
                zs = [z for s, z in member.elevation_profile
                      if min(near) - 0.05 <= s <= max(near) + 0.05]
                if abs(run) < 1e-6 or not zs:
                    continue
                z0, z1 = min(zs), max(zs)
            low, _, high, _ = meet.bounds if along == 0 else (meet.bounds[1], 0, meet.bounds[3], 0)
            flight = member.connection.split(":")[1] if job else member.child_key.split("-")[1]
            found.setdefault((stair.uid, flight), []).append((low, high, z0, z1))
    return [(min(b[0] for b in boxes), max(b[1] for b in boxes),
             max(solid.z0_m, min(b[2] for b in boxes)),
             min(solid.z1_m, max(b[3] for b in boxes))) for boxes in found.values()]


def filled_decks(plan, system, storey) -> list[Polygon]:
    """The sheets of the storey's other decks level with ``system``'s."""
    top = system.top_elevation or storey.elevation
    return [Polygon([p.xy_m for p in ring]) for other in plan.storey_elements(storey.tag)
            if isinstance(other, FloorSystem) and other.tag != system.tag
            and len(ring := other.subfloor_outline or other.outline) >= 3
            and abs((other.top_elevation or storey.elevation).meters - top.meters) < 1e-6]


def _cut_for_stairs(solids: list[ResolvedSolid], stairs: Iterable[ResolvedStair],
                    decks: tuple[Polygon, ...] = ()) -> list[ResolvedSolid]:
    """The lining cut over each deck filled in beside it, and where a flight's stringers
    land on the framing behind it (``stairs/stringer_ends.py``): one rectangle a flight."""
    stairs = tuple(stairs)
    out: list[ResolvedSolid] = []
    for solid in solids:
        xs, ys = [p[0] for p in solid.outline], [p[1] for p in solid.outline]
        along = 0 if max(xs) - min(xs) > max(ys) - min(ys) else 1
        pieces = [(min((xs, ys)[along]), max((xs, ys)[along]), solid.z0_m, solid.z1_m)]
        fills = [hit.bounds for deck in decks
                 if (hit := deck.intersection(Polygon(solid.outline))).area > 1e-6]
        cuts = [(b[along], b[along + 2], solid.z0_m, solid.z1_m) for b in fills]
        for lo, hi, z0, z1 in (*cuts, *_landing_boxes(solid, stairs, along)):
            pieces = [part for a, b, c, d in pieces for part in (
                ((a, b, c, d),) if hi <= a or lo >= b or z1 <= c or z0 >= d else
                ((a, max(a, lo), c, d), (min(b, hi), b, c, d),
                 (max(a, lo), min(b, hi), c, max(c, z0)), (max(a, lo), min(b, hi), min(d, z1), d)))
                      if part[1] - part[0] > 1e-3 and part[3] - part[2] > 1e-3]
        for i, (a, b, c, d) in enumerate(pieces):
            box = ((a, min(ys)), (b, min(ys)), (b, max(ys)), (a, max(ys))) if along == 0 else (
                (min(xs), a), (max(xs), a), (max(xs), b), (min(xs), b))
            out.append(solid if len(pieces) == 1 and (c, d) == (solid.z0_m, solid.z1_m)
                       and b - a >= max((xs, ys)[along]) - min((xs, ys)[along]) - 1e-9
                       else replace(solid, uid=solid.uid + (f"-{i}" if i else ""),
                                    outline=list(box), z0_m=c, z1_m=d))
    return out
