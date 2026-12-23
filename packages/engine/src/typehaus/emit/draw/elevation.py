"""Hidden-line orthographic exterior elevations.

:mod:`elevation_project` turns the geometry IR into a front-to-back list of visible regions;
this module decides how they are drawn and what is lettered round them.

Depth: the *dominant plane* (the depth holding the most visible area, on every facade the
facade's own cladding) and anything nearer keep their weight; anything behind it by more than
:data:`_FACADE_BAND_M` recedes to ``A-WALL-BEYD``. The building's own outline is the heaviest
line. Foundations hidden below grade are drawn whole and dashed on ``A-FNDN-ELEV``.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, replace

import shapely
from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import linemerge

from typehaus.emit.draw.elevation_annotate import (
    emit_grade_hatch,
    facade_grade_points,
    grade_datum,
)
from typehaus.emit.draw.elevation_candidates import collect_candidates
from typehaus.emit.draw.elevation_finish import emit_cladding_texture
from typehaus.emit.draw.elevation_finish_key import Keys, emit_keys, set_keys
from typehaus.emit.draw.elevation_notes import emit_footing_labels, emit_slopes, roofs_shown
from typehaus.emit.draw.elevation_openings import emit_opening_glyphs
from typehaus.emit.draw.elevation_project import (
    OUTWARD,
    Candidate,
    ElevationView,
    VisiblePiece,
    occlude,
    view_for,
)
from typehaus.emit.draw.elevation_tags import OpeningMarks, emit_opening_tags, opening_marks
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import IRNode, Polyline, Scene, SceneBuilder, Text
from typehaus.emit.draw.section_levels import elevation_rungs, emit_ladder
from typehaus.emit.draw.section_place import ClearPaper
from typehaus.emit.draw.typography import TAG_PT
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_finished import finished_roof_elevations

#: The scale elevation lettering is reserved at when no sheet scale is given.
ELEVATION_SCALE = 0.1875
_LOG = logging.getLogger(__name__)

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
_CUT_BY_MARKS = frozenset({"A-WALL-FINI", "A-DOOR-ELEV"})
_RECEDES_TO_BEYOND = frozenset({"body", "roof", "trim", "rail"})

#: A walk or drive lies on the ground: the ground line says it.
_FLATWORK_M = 0.15
#: A slab this far down is a floor of something built below grade.
_BURIED_FLOOR_M = 0.9
#: What stands lower than this takes no outline: a pad or a garden wall is not the house.
_LOW_M = 1.5
#: The outline closes over gaps twice this wide, so a downspout reads as part of the wall.
_CLOSE_M = 0.127
_ON_GROUND_M = 0.02
_FAR_M = 1000.0
#: A wall no wider than this in view is seen on its end.
_END_ON_M = 0.7
_CORNER_M = 0.2
_HIDDEN = {"wall": "wall", "footing": "footing", "pad": "footing", "column": "column"}


#: Project-axis view keys (see ``elevation_project._VIEWS``), not compass names: with a
#: rotated ``Site.true_north`` the face a key looks at is named by :func:`display_facing`.
FACINGS = ("north", "south", "east", "west")
FACE_NAMES = {"N": "north", "S": "south", "E": "east", "W": "west"}


def display_facing(model: ResolvedModel, key: str) -> str:
    """The true-compass name (``"north"``..) of the face the project-axis ``key`` looks at."""
    from typehaus.resolve import compass

    return FACE_NAMES[compass.facade_name(OUTWARD[key], model.plan.project.site)]


def display_bearing(model: ResolvedModel, key: str) -> str | None:
    """``"faces N 37° W"`` when that face is off its cardinal, else ``None``."""
    from typehaus.resolve import compass

    return compass.facade_bearing_text(OUTWARD[key], model.plan.project.site)


def keys_by_display(model: ResolvedModel) -> dict[str, str]:
    """``{display name: project-axis key}`` in :data:`FACINGS` order of the display name."""
    named = {display_facing(model, key): key for key in FACINGS}
    return {name: named[name] for name in FACINGS}


def scene_titles(model: ResolvedModel, key: str) -> tuple[str, ...]:
    """What the elevation letters as its own name, for a sheet whose caption says it."""
    title, bearing = f"{display_facing(model, key).upper()} ELEVATION", display_bearing(model, key)
    return (title, bearing.upper()) if bearing else (title,)


def elevation_title(model: ResolvedModel, key: str) -> str:
    """``"North exterior elevation"``, with the bearing appended when off-cardinal."""
    title = f"{display_facing(model, key).title()} exterior elevation"
    bearing = display_bearing(model, key)
    return f"{title} · {bearing}" if bearing else title


@dataclass(frozen=True)
class Hidden:
    """One kind of buried work of one building, outlined whole, under its largest member's
    uid and tag."""

    building: str
    kind: str
    shape: BaseGeometry
    uid: str
    tag: str


@dataclass(frozen=True)
class ProjectedElevation:
    """One facing's scale-free linework, plus what the annotation pass needs from it."""

    view: ElevationView
    nodes: tuple[IRNode, ...]
    pieces: tuple[VisiblePiece, ...]
    facade_depth: float
    grade_z: float
    #: The ground line along the facade, metres ``(u, z)``.
    ground: tuple[tuple[float, float], ...]
    #: Everything drawn, metres ``(u0, z0, u1, z1)``.
    bounds: tuple[float, float, float, float]
    #: The foundation hidden below grade.
    hidden: tuple[Hidden, ...] = ()
    #: The marked openings seen face-on.
    marks: OpeningMarks = OpeningMarks()


def project_elevation(model: ResolvedModel, facing: str) -> ProjectedElevation:
    """The hidden-line projection and its linework — the expensive, scale-free half."""
    view = view_for(facing)
    b = SceneBuilder(name=f"elevation-{view.facing}", units="in")
    grade_z = grade_datum(model)
    pieces = _merge_wall_runs(occlude(
        [c for c in collect_candidates(model, view) if not _is_flatwork(c, grade_z)], view))
    facade_depth = _dominant_plane_depth(pieces)
    ends = [v for piece in pieces for v in piece.geometry.bounds[::2]] or [0.0]
    ground = facade_grade_points(model, view, facade_depth, min(ends), max(ends))
    sky = above_ground(ground)
    hidden = _hidden_foundation(model, pieces, sky, grade_z)
    for piece in pieces:
        _emit_piece(b, piece, facade_depth, sky)
    _emit_outline(b, pieces, facade_depth, sky)
    soil_line = LineString(ground).buffer(_ON_GROUND_M)
    for found in hidden:
        for line in _lines(overlay.difference(found.shape.boundary, soil_line)):
            b.add(Polyline(points=_inch_points(line.coords), layer="A-FNDN-ELEV",
                           lineweight=LIGHT, linetype="DASHED", uid=found.uid, tag=found.tag))
    emit_cladding_texture(b, model, [
        replace(p, geometry=overlay.intersection(p.geometry, sky)) for p in pieces
        if _band_of(p, facade_depth) == "facade" and p.geometry.intersects(sky)], view)
    emit_opening_glyphs(b, model, pieces, view)
    boxes = [piece.geometry.bounds for piece in pieces
             if piece.geometry.bounds[3] > grade_z] + [found.shape.bounds for found in hidden]
    bounds = ((min(x[0] for x in boxes), min(grade_z, *(x[1] for x in boxes)),
               max(x[2] for x in boxes), max(x[3] for x in boxes))
              if boxes else (0.0, grade_z, 0.0, grade_z))
    return ProjectedElevation(view, b.build().nodes, tuple(pieces), facade_depth, grade_z,
                              tuple(ground), bounds, hidden, opening_marks(model, pieces, view))


def annotate_elevation(model: ResolvedModel, drawn: ProjectedElevation,
                       scale: float = ELEVATION_SCALE, keys: Keys | None = None) -> Scene:
    """Ground line, marks, keys, datums and title, lettered in points at ``scale``."""
    keys = keys or set_keys(model, [drawn])
    b = SceneBuilder(name=f"elevation-{drawn.view.facing}", units="in")
    busy = _busy(drawn)
    paper = ClearPaper(scale, list(getattr(busy, "geoms", [busy])))
    lo, bottom, hi, top = (v / M_PER_IN for v in drawn.bounds)
    room = paper.inches(0.15)

    ground = list(drawn.ground)
    b.add(Polyline(points=_inch_points(ground), layer="L-SITE-GRAD", lineweight=CUT_HEAVY))
    emit_grade_hatch(b, ground)
    paper.take_line(LineString(_inch_points(ground)).buffer(paper.inches(0.03)))

    for mark in emit_opening_tags(b, drawn.marks, scale, drawn.grade_z):
        paper.take(mark)
    roofs = roofs_shown(model, drawn.view, drawn.pieces)
    emit_slopes(b, paper, model, drawn.view.u_axis, roofs, busy)
    missed = emit_keys(b, paper, model, drawn, keys, busy)
    if missed:
        report(_LOG, "lost", f"key {', '.join(missed)}", "no clear paper",
               "no clear paper for %s on the %s elevation", ", ".join(missed),
               drawn.view.facing)
    emit_footing_labels(b, paper, model, drawn.hidden, drawn.grade_z)

    ridge = max((roof.ridge_z_m for roof in model.roofs), default=0.0)
    lower = [(roof_name(model, r.tag), finished_roof_elevations(model, r)[1])
             for r in model.roofs if r.uid in roofs and r.ridge_z_m < ridge - 0.3]
    emit_ladder(b, paper, elevation_rungs(model, lower), hi + room, lambda _z: hi + room)

    title, *bearing = scene_titles(model, drawn.view.facing)
    for text, pt, up in ((title, 1.5 * TAG_PT, 1.5),
                         *((line, TAG_PT, 4.0) for line in bearing)):
        b.add(Text(anchor=(lo, top + up * TAG_PT * paper.per_pt), content=text,
                   height=pt * paper.per_pt, height_pt=pt, align="left"))
    scene = b.build()
    return scene.model_copy(update={"nodes": (*_cut_texture(drawn.nodes, paper), *scene.nodes)})


def build_elevation(model: ResolvedModel, facing: str, *,
                    scale: float = ELEVATION_SCALE) -> Scene:
    """Project the building into one cardinal elevation, hidden lines removed.

    A "south elevation" is the view of the south face, seen from the south. ``scale`` is the
    sheet scale the lettering is reserved at. Drawn alone it letters its own finishes; a set
    letters them once for all four (``elevation_sheet``).
    """
    from typehaus.emit.draw.elevation_sheet import elevation_blocks
    from typehaus.emit.draw.section_keys import block_lines

    drawn = project_elevation(model, facing)
    keys = set_keys(model, [drawn])
    scene = annotate_elevation(model, drawn, scale, keys)
    return scene.model_copy(update={"notes": block_lines(elevation_blocks(model, [drawn], keys))})


# --- lettering ---------------------------------------------------------------------------
def _busy(drawn: ProjectedElevation) -> BaseGeometry:
    """What a key or note may not cover: every line but the cladding's, and all of an opening
    or a guard. Model inches."""
    shapes = [_inches(piece.edges()) for piece in drawn.pieces]
    shapes += [box(*(v / M_PER_IN for v in target.bounds)) for target in drawn.marks.targets]
    if drawn.marks.rails is not None:
        shapes += [box(*_inches(part).bounds)
                   for part in getattr(drawn.marks.rails, "geoms", [drawn.marks.rails])]
    shapes += [_inches(found.shape.boundary) for found in drawn.hidden]
    return overlay.union_all([shape for shape in shapes if not shape.is_empty])


def _cut_texture(nodes: Sequence[IRNode], paper: ClearPaper) -> list[IRNode]:
    """Cladding and door-panel lines stop short of the lettering that stands on them."""
    masks = paper.labels()
    out: list[IRNode] = []
    for node in nodes:
        if not isinstance(node, Polyline) or node.layer not in _CUT_BY_MARKS or masks.is_empty:
            out.append(node)
            continue
        ring = (*node.points, node.points[0]) if node.closed else node.points
        rest = overlay.difference(LineString(ring), masks)
        out += [node.model_copy(update={"points": tuple(part.coords), "closed": False})
                for part in getattr(rest, "geoms", (rest,))
                if part.geom_type == "LineString" and part.length > 1.0]
    return out


# --- linework ----------------------------------------------------------------------------
def _is_flatwork(candidate: Candidate, grade_z: float) -> bool:
    return (candidate.kind.startswith("slab") and candidate.z1 < grade_z + _FLATWORK_M
            and candidate.z0 > grade_z - _BURIED_FLOOR_M)


def _hidden_foundation(model: ResolvedModel, pieces: Sequence[VisiblePiece],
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


def _lines(geometry: BaseGeometry) -> list[LineString]:
    if geometry.geom_type == "MultiLineString":
        geometry = linemerge(geometry)
    return [line for line in getattr(geometry, "geoms", (geometry,))
            if line.geom_type == "LineString" and not line.is_empty]


def _emit_piece(b: SceneBuilder, piece: VisiblePiece, facade_depth: float,
                sky: BaseGeometry) -> None:
    """The edges of one object that show above the ground."""
    family = piece.candidate.family
    beyond = _band_of(piece, facade_depth) == "beyond"
    edges = piece.edges()
    if not sky.contains(edges):
        edges = overlay.intersection(edges, sky)
    for line in _lines(edges):
        points = _inch_points(line.coords)
        closed = len(points) > 3 and points[0] == points[-1]
        b.add(Polyline(points=points[:-1] if closed else points,
                       layer="A-WALL-BEYD" if beyond and family in _RECEDES_TO_BEYOND
                       else _FAMILY_LAYER[family], closed=closed,
                       lineweight=round(_WEIGHT[family] * (_BEYOND_WEIGHT if beyond else 1.0), 3),
                       uid=piece.candidate.uid, tag=piece.candidate.tag))


def massing(pieces: Sequence[VisiblePiece], sky: BaseGeometry) -> BaseGeometry:
    """The building's shape above ground, less what stands too low to be the building."""
    ground = sky.bounds[1]
    parts = [(p, overlay.intersection(p.geometry, sky)) for p in pieces
             if p.geometry.intersects(sky) and p.candidate.family != "rail"
             and p.candidate.kind not in ("equipment", "vent")]
    parts = [(p, shape) for p, shape in parts if not shape.is_empty]
    tall = [(p, shape) for p, shape in parts if shape.bounds[3] - ground > _LOW_M]
    # A foundation is as low as a garden wall, but the house stands on it.
    under = [shape for p, shape in parts if shape.bounds[3] - ground <= _LOW_M
             and p.candidate.kind == "wall" and any(
                 abs(t.candidate.near_depth - p.candidate.near_depth) < _FACADE_BAND_M
                 and above.distance(shape) < _CLOSE_M for t, above in tall
                 if t.candidate.kind == "wall")]
    body = overlay.union_all([*(shape for _p, shape in tall), *under])
    return body.buffer(_CLOSE_M, join_style="mitre").buffer(-_CLOSE_M, join_style="mitre")


def _emit_outline(b: SceneBuilder, pieces: Sequence[VisiblePiece], facade_depth: float,
                  sky: BaseGeometry) -> None:
    """The heavy line round what stands at the facade or in front of it."""
    near = [piece for piece in pieces if _band_of(piece, facade_depth) == "facade"]
    body = massing(near, sky)
    for part in getattr(body, "geoms", (body,)):
        if part.area > _MIN_OUTLINE_M2:
            b.add(Polyline(points=_inch_points(Polygon(part.exterior).exterior.coords[:-1]),
                           layer="A-WALL", closed=True, lineweight=CUT))


def _merge_wall_runs(pieces: list[VisiblePiece]) -> list[VisiblePiece]:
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
        if piece.candidate.kind == "wall" and u1 - u0 <= _END_ON_M:
            face = next((f for f in faces if f.silhouette.intersects(piece.silhouette)
                         and abs(f.candidate.near_depth - piece.candidate.near_depth)
                         < _CORNER_M), None)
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


def _inches(geometry: BaseGeometry) -> BaseGeometry:
    return affinity.scale(geometry, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0.0, 0.0))


def _inch_points(points) -> tuple[tuple[float, float], ...]:
    return tuple((u / M_PER_IN, z / M_PER_IN) for u, z in points)


# --- depth banding -----------------------------------------------------------------------
def _dominant_plane_depth(pieces: list[VisiblePiece]) -> float:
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


def _band_of(piece: VisiblePiece, facade_depth: float) -> str:
    return "beyond" if piece.candidate.near_depth > facade_depth + _FACADE_BAND_M else "facade"
