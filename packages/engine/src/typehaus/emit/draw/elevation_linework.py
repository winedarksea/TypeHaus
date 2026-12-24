"""The linework of an exterior elevation: depth, line weight, outlines and buried work.

Depth: the *dominant plane* (the depth holding the most visible area, on every facade the
facade's own cladding) and anything nearer keep their weight; anything behind it by more than
:data:`_FACADE_BAND_M` recedes to ``A-WALL-BEYD``. Each roofed mass carries its own outline, the
heaviest line there is, so a garage in front of the house stands in front of it. Foundations
hidden below grade are drawn whole and dashed on ``A-FNDN-ELEV``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace

import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry
from shapely.ops import linemerge

from typehaus.emit.draw.elevation_project import Candidate, VisiblePiece
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.scene import Polyline, SceneBuilder
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_intersection import dormers

#: Two surfaces within this depth of each other read as one plane on a drawing — a wall and
#: its window casing, a roof and its drip edge. 24" is one wall thickness plus its trim and a
#: reveal; a jog smaller than that is detail, not massing.
_FACADE_BAND_M = 0.6096

#: Depth-bucket width for finding the dominant plane. Coarser than :data:`_FACADE_BAND_M` on
#: purpose: the question is which *massing* plane carries the elevation, and a facade whose
#: segments differ by an inch of cladding build-up must land in one bucket.
_PLANE_BUCKET_M = 0.3048  # 12"

#: Two wall segments whose outer faces agree to within this are the same plane of cladding.
#: 1/2" — every exterior wall in this house aligns on ``face("sheathing-ext")``, so coplanar
#: segments agree exactly and the tolerance only has to absorb the overlay grid.
_COPLANAR_M = 0.0127
_SEAM_GRID_M = 1e-5

#: Not part of a volume's outline: it stands on or beside the building.
_NOT_MASSING = frozenset({"equipment", "vent", "downspout", "solar_panel", "pad", "footing"})
_SAME_EDGE_M = 0.06      #: two outlines this near draw one line
#: A volume set back behind a nearer one, or standing on a roof, and one behind the facade.
_OUTLINE_BEHIND, _OUTLINE_BEYOND = 0.42, 0.30
_SET_BACK_M = 1.5

#: A sliver of building smaller than this takes no outline.
_MIN_OUTLINE_M2 = 0.25
#: Hidden work the ground alone hides shows this much of itself.
_MIN_HIDDEN = 0.3

#: Ring simplification after a merge, metres. Same tolerance the projector uses.
_SIMPLIFY_M = 1e-4

_WEIGHT = {"body": PROFILE, "roof": PROFILE, "trim": LIGHT, "rail": LIGHT, "glaz": REFERENCE,
           "sash": REFERENCE, "door": PROFILE}
_BEYOND_WEIGHT = 0.6   #: of the same line at the facade

#: The layer each family draws on at the facade plane. Receding *building* goes to A-WALL-BEYD;
#: an opening keeps its own layer wherever it stands and carries the depth in its weight.
_FAMILY_LAYER = {"body": "A-WALL", "roof": "A-ROOF", "trim": "A-ROOF-TRIM",
                 "rail": "A-RAIL", "glaz": "A-GLAZ", "sash": "A-GLAZ-SASH",
                 "door": "A-DOOR-ELEV"}
_RECEDES_TO_BEYOND = frozenset({"body", "roof", "trim", "rail"})

#: A walk or drive lies on the ground: the ground line says it.
_FLATWORK_M = 0.15
#: A slab this far down is a floor of something built below grade.
_BURIED_FLOOR_M = 0.9
#: What stands lower than this takes no outline: a pad or a garden wall is not the house.
_LOW_M = 1.5
#: The outline closes over gaps twice this wide, so a downspout reads as part of the wall.
_CLOSE_M = 0.127
ON_GROUND_M = 0.02
_FAR_M = 1000.0
#: A wall no wider than this in view is seen on its end.
_END_ON_M = 0.7
_CORNER_M = 0.2
_HIDDEN = {"wall": "wall", "footing": "footing", "pad": "footing", "column": "column"}


@dataclass(frozen=True)
class Hidden:
    """One kind of buried work of one building, outlined whole, under its largest member's
    uid and tag."""

    building: str
    kind: str
    shape: BaseGeometry
    uid: str
    tag: str


# --- linework ----------------------------------------------------------------------------
def is_flatwork(candidate: Candidate, grade_z: float) -> bool:
    return (candidate.kind.startswith("slab") and candidate.z1 < grade_z + _FLATWORK_M
            and candidate.z0 > grade_z - _BURIED_FLOOR_M)


def stands_under(slab: Candidate, units: Sequence[Candidate]) -> bool:
    """A pad a machine stands on: without it the machine floats."""
    return any(abs(unit.z0 - slab.z1) < _CORNER_M and slab.u0 < unit.u1 and unit.u0 < slab.u1
               and slab.near_depth < unit.far_depth and unit.near_depth < slab.far_depth
               for unit in units)


def hidden_foundation(model: ResolvedModel, pieces: Sequence[VisiblePiece],
                       sky: BaseGeometry, grade_z: float) -> tuple[Hidden, ...]:
    """Each building's foundation below grade, whole: footings, walls, posts, buried floors.

    Only what the ground alone hides: a court behind the house is hidden by the house.
    """
    storeys = {record.uid: record.storey for group in (model.walls, model.solids)
               for record in group}
    grouped: dict[tuple[str, str], list[tuple[BaseGeometry, Candidate]]] = {}
    for piece in pieces:
        candidate = piece.candidate
        kind = _HIDDEN.get(candidate.kind) or (
            "slab" if candidate.kind.startswith("slab") else None)
        if kind is None or candidate.uid not in storeys:
            continue
        below = overlay.difference(piece.silhouette, sky)
        if below.is_empty or (kind == "slab" and below.bounds[3] > grade_z - _BURIED_FLOOR_M):
            continue
        if overlay.difference(piece.geometry, sky).area < _MIN_HIDDEN * below.area:
            continue
        building = model.plan.building_of(storeys[candidate.uid])
        grouped.setdefault((building, kind), []).append(
            (shapely.set_precision(below, _SEAM_GRID_M), candidate))
    out = []
    for (building, kind), members in grouped.items():
        whole = overlay.union_all([shape for shape, _of in members]).simplify(_SIMPLIFY_M)
        largest = max(members, key=lambda member: member[0].area)[1]
        out.append(Hidden(building, kind, whole, largest.uid, largest.tag))
    return tuple(out)


def above_ground(ground: Sequence[tuple[float, float]]) -> Polygon:
    """Everything above the ground line."""
    lo, hi = ground[0], ground[-1]
    return Polygon([(lo[0] - _FAR_M, lo[1]), *ground, (hi[0] + _FAR_M, hi[1]),
                    (hi[0] + _FAR_M, _FAR_M), (lo[0] - _FAR_M, _FAR_M)])


def lines(geometry: BaseGeometry) -> list[LineString]:
    if geometry.geom_type == "MultiLineString":
        geometry = linemerge(geometry)
    return [line for line in getattr(geometry, "geoms", (geometry,))
            if line.geom_type == "LineString" and not line.is_empty]


def emit_piece(b: SceneBuilder, piece: VisiblePiece, facade_depth: float,
                sky: BaseGeometry) -> None:
    """The edges of one object that show above the ground."""
    family = piece.candidate.family
    beyond = band_of(piece, facade_depth) == "beyond"
    edges = piece.edges()
    if not sky.contains(edges):
        edges = overlay.intersection(edges, sky)
    for line in lines(edges):
        points = inch_points(line.coords)
        closed = len(points) > 3 and points[0] == points[-1]
        b.add(Polyline(points=points[:-1] if closed else points,
                       layer="A-WALL-BEYD" if beyond and family in _RECEDES_TO_BEYOND
                       else _FAMILY_LAYER[family], closed=closed,
                       lineweight=round(_WEIGHT[family] * (_BEYOND_WEIGHT if beyond else 1.0), 3),
                       uid=piece.candidate.uid, tag=piece.candidate.tag))


@dataclass(frozen=True)
class Mass:
    """One roofed volume as this view sees it, metres: its outline above ground, what nearer
    volumes hide left out."""

    shape: BaseGeometry
    near_depth: float
    dormer: bool = False
    behind: bool = False   #: a nearer volume stands well in front of part of it


def masses(model: ResolvedModel, pieces: Sequence[VisiblePiece],
           sky: BaseGeometry) -> tuple[Mass, ...]:
    """The volumes this view shows, nearest first: each roof with the walls and posts under it."""
    owner = _owners(model)
    hosts = {roof.uid: roof.host_roof for roof in model.roofs}
    tags = {roof.tag: roof.uid for roof in model.roofs}
    grouped: dict[str, list[VisiblePiece]] = {}
    loose = []
    for piece in pieces:
        uid, kind = piece.candidate.key[0].split("::", 1)[0], piece.candidate.kind
        if piece.candidate.family == "rail" or kind in _NOT_MASSING or _casing_on_end(piece):
            continue
        if (whose := owner.get(uid)) is not None:
            grouped.setdefault(whose, []).append(piece)
        elif piece.candidate.family == "trim":
            loose.append(piece)
    for piece in loose:   # a corner board is part of the volume it stands on
        near = [(abs(other.candidate.near_depth - piece.candidate.near_depth), whose)
                for whose, members in grouped.items() for other in members
                if other.candidate.kind in ("wall", "roof")
                and other.silhouette.distance(piece.silhouette) < _CORNER_M]
        if near and min(near)[0] < _FACADE_BAND_M:
            grouped[min(near)[1]].append(piece)
    found = []
    for whose, members in grouped.items():
        body = overlay.union_all([overlay.intersection(p.silhouette, sky) for p in members
                                  if p.silhouette.intersects(sky)])
        body = body.buffer(_CLOSE_M, join_style="mitre").buffer(-_CLOSE_M, join_style="mitre")
        if body.is_empty or body.bounds[3] - sky.bounds[1] <= _LOW_M:
            continue
        host = tags.get(hosts.get(whose) or "")
        over = host is not None and any(p.candidate.cleared is not None
                                        for p in grouped.get(host, ()))
        found.append((min(p.candidate.near_depth for p in members), whose, host if over else None,
                      host is not None, body))
    out = []
    ahead: list[tuple[str, float, BaseGeometry]] = []
    for depth, whose, over, dormer, body in sorted(found, key=lambda f: f[:2]):
        hiding = [(near, shape) for uid, near, shape in ahead if uid != over]
        shape = (overlay.difference(body, overlay.union_all([s for _near, s in hiding]))
                 if hiding else body)
        ahead.append((whose, depth, body))
        if not shape.is_empty:
            out.append(Mass(shape, depth, dormer, any(
                depth - near > _SET_BACK_M and hides.intersects(body) for near, hides in hiding)))
    return tuple(out)


def _casing_on_end(piece: VisiblePiece) -> bool:
    """An opening in a side wall, seen as the inch or two its casing stands proud."""
    u0, _z0, u1, _z1 = piece.silhouette.bounds
    seen = piece.candidate
    return seen.family in ("sash", "glaz", "door") and u1 - u0 < seen.far_depth - seen.near_depth


def _owners(model: ResolvedModel) -> dict[str, str]:
    """``uid -> the roof over it`` for every roof, wall, opening and post; a wall under no roof
    answers to its building."""
    roofs = [(Polygon(roof.footprint), roof.uid) for roof in model.roofs
             if len(roof.footprint) >= 3]
    host = {roof.tag: roof.uid for roof in model.roofs if roof.host_roof is None}
    own = {roof.uid: roof.uid for roof in model.roofs}
    for dormer in dormers(model.plan):
        found = next((r.uid for r in model.roofs if r.tag == dormer.roof), None)
        for tag in (*dormer.front_wall, *dormer.cheek_walls):
            if found is not None and (wall := model.wall(tag)) is not None:
                own[wall.uid] = found
    top = [(shape, uid) for shape, uid in roofs if uid in host.values()]

    def over(at: Point) -> str | None:
        return min(((shape.area, uid) for shape, uid in top if shape.covers(at)),
                   default=(0.0, None))[1]

    for wall in model.walls:
        at = LineString(wall.axis).interpolate(0.5, normalized=True)
        own.setdefault(wall.uid, over(at) or model.plan.building_of(wall.storey))
    walls = {wall.tag: wall.uid for wall in model.walls}
    for opening in model.openings:
        if opening.host_wall in walls:
            own[opening.uid] = own[walls[opening.host_wall]]
    for solid in model.solids:
        if solid.category == "column" and len(solid.outline) >= 3 and (
                found := over(Polygon(solid.outline).centroid)) is not None:
            own[solid.uid] = found
    return own


def emit_outlines(b: SceneBuilder, found: Sequence[Mass], pieces: Sequence[VisiblePiece],
                  facade_depth: float) -> None:
    """The heavy line round each volume, lighter round what stands behind another."""
    ahead: list[BaseGeometry] = []
    solid = [p for p in pieces if p.candidate.family == "body" and p.candidate.kind != "vent"]
    for mass in found:
        beyond = mass.near_depth > facade_depth + _FACADE_BAND_M and not mass.dormer
        weight = (_OUTLINE_BEYOND if beyond else
                  _OUTLINE_BEHIND if mass.dormer or mass.behind else CUT)
        # A garden wall in front is no volume, but it hides the line all the same.
        hidden = ahead + [p.silhouette.buffer(-_SAME_EDGE_M) for p in solid
                          if p.candidate.far_depth < mass.near_depth
                          or p.candidate.near_depth < mass.near_depth - _FACADE_BAND_M]
        for part in getattr(mass.shape, "geoms", (mass.shape,)):
            if part.area <= _MIN_OUTLINE_M2:
                continue
            ring: BaseGeometry = LineString(part.exterior.coords)
            if hidden:   # the edge it shares with a nearer volume is that volume's
                ring = overlay.difference(ring, overlay.union_all(hidden))
            for line in lines(ring):
                points = inch_points(line.coords)
                closed = len(points) > 3 and points[0] == points[-1]
                b.add(Polyline(points=points[:-1] if closed else points, closed=closed,
                               layer="A-WALL-BEYD" if beyond else "A-WALL", lineweight=weight))
        ahead += [LineString(part.exterior.coords).buffer(_SAME_EDGE_M)
                  for part in getattr(mass.shape, "geoms", (mass.shape,))]


def merge_wall_runs(pieces: list[VisiblePiece]) -> list[VisiblePiece]:
    """Dissolve the seams between coplanar wall segments of the same material.

    A facade is authored in segments because partitions land inside; none of those seams is a
    joint in the cladding. A material change, a plane change and an opening all break the group.
    The merged run carries its largest contributor's uid.
    """
    grouped: dict[tuple[str, str | None], list[VisiblePiece]] = {}
    out: list[VisiblePiece] = []
    roofs: dict[str, list[VisiblePiece]] = {}
    for piece in _cornered(pieces):
        if piece.candidate.kind == "roof":   # one cut round a dormer is still one roof
            roofs.setdefault(piece.candidate.uid, []).append(piece)
            continue
        if piece.candidate.kind != "wall":
            out.append(piece)
            continue
        grouped.setdefault((piece.candidate.family, piece.candidate.material_ref), []).append(piece)
    for members in grouped.values():
        members.sort(key=lambda piece: piece.candidate.near_depth)
        runs: list[list[VisiblePiece]] = []
        for piece in members:
            if runs and (piece.candidate.near_depth - runs[-1][0].candidate.near_depth
                         < _COPLANAR_M):
                runs[-1].append(piece)
            else:
                runs.append([piece])
        out += [_dissolved(run) if len(run) > 1 else run[0] for run in runs]
    return out + [_dissolved(run) if len(run) > 1 else run[0] for run in roofs.values()]


def _cornered(pieces: list[VisiblePiece]) -> list[VisiblePiece]:
    """A wall's end at an outside corner is behind the cladding of the wall it meets there."""
    faces = [p for p in pieces if p.candidate.kind == "wall"
             and p.silhouette.bounds[2] - p.silhouette.bounds[0] > 3.0 * _END_ON_M]
    out = []
    for piece in pieces:
        u0, _z0, u1, _z1 = piece.silhouette.bounds
        seen = piece.candidate
        if seen.kind == "wall" and u1 - u0 <= min(_END_ON_M, seen.far_depth - seen.near_depth):
            face = min((f for f in faces if f.silhouette.intersects(piece.silhouette)
                        and abs(f.candidate.near_depth - seen.near_depth) < _CORNER_M),
                       key=lambda f: abs(f.candidate.near_depth - seen.near_depth), default=None)
            if face is not None:
                piece = replace(piece, candidate=replace(
                    piece.candidate, material_ref=face.candidate.material_ref,
                    near_depth=face.candidate.near_depth))
        out.append(piece)
    return out


def _dissolved(run: list[VisiblePiece]) -> VisiblePiece:
    # The occlusion cuts leave shared edges a micron or two apart; snap them shut first.
    def joined(shapes: list[BaseGeometry]) -> BaseGeometry:
        whole = overlay.union_all([shapely.set_precision(shape, _SEAM_GRID_M)
                                   for shape in shapes])
        return whole.simplify(_SIMPLIFY_M, preserve_topology=True)

    principal = max(run, key=lambda piece: piece.geometry.area)
    return replace(principal, geometry=joined([piece.geometry for piece in run]),
                   silhouette=joined([piece.silhouette for piece in run]))


def inches(geometry: BaseGeometry) -> BaseGeometry:
    return affinity.scale(geometry, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0.0, 0.0))


def inch_points(points) -> tuple[tuple[float, float], ...]:
    return tuple((u / M_PER_IN, z / M_PER_IN) for u, z in points)


# --- depth banding -----------------------------------------------------------------------
def dominant_plane_depth(pieces: list[VisiblePiece]) -> float:
    """The depth of the plane carrying the most visible area — the facade's own cladding.

    Taking the *frontmost* plane instead is the obvious rule and it is wrong here: on this
    house's south elevation the freestanding court structure stands 30 feet in front
    of the building, and making that the reference greys out the entire house on its own
    principal elevation.
    """
    if not pieces:
        return 0.0
    area_by_bucket: dict[int, float] = {}
    for piece in pieces:
        bucket = round(piece.candidate.near_depth / _PLANE_BUCKET_M)
        area_by_bucket[bucket] = area_by_bucket.get(bucket, 0.0) + piece.geometry.area
    dominant: int = max(area_by_bucket.items(), key=lambda item: (item[1], -item[0]))[0]
    return float(dominant) * _PLANE_BUCKET_M


def band_of(piece: VisiblePiece, facade_depth: float) -> str:
    return "beyond" if piece.candidate.near_depth > facade_depth + _FACADE_BAND_M else "facade"
