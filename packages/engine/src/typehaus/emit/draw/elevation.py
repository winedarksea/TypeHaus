"""Hidden-line orthographic exterior elevations.

:mod:`elevation_project` turns the geometry IR into a front-to-back list of visible regions;
:mod:`elevation_linework` draws them; this module composes the drawing and letters round it.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, replace

from shapely.geometry import LineString, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_annotate import (
    emit_grade_hatch,
    facade_grade_points,
    grade_datum,
)
from typehaus.emit.draw.elevation_candidates import collect_candidates
from typehaus.emit.draw.elevation_finish import emit_cladding_texture
from typehaus.emit.draw.elevation_finish_key import Keys, emit_keys, set_keys
from typehaus.emit.draw.elevation_linework import (
    ON_GROUND_M,
    Hidden,
    Mass,
    above_ground,
    band_of,
    dominant_plane_depth,
    emit_outlines,
    emit_piece,
    hidden_foundation,
    inch_points,
    inches,
    is_flatwork,
    lines,
    masses,
    merge_wall_runs,
    stands_under,
)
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
from typehaus.emit.draw.elevation_tone import emit_tone
from typehaus.emit.draw.lineweights import CUT_HEAVY, REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Scene, SceneBuilder, Text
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
_STAND_M = 0.1   #: how far a unit's stand may reach past it
#: Lines that stop short of the lettering that stands on them.
_CUT_BY_MARKS = frozenset({"A-WALL-FINI", "A-ROOF-PATT", "A-DOOR-ELEV"})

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
    #: The roofed volumes, nearest first.
    volumes: tuple[Mass, ...] = ()


def project_elevation(model: ResolvedModel, facing: str,
                      without: frozenset[str] = frozenset()) -> ProjectedElevation:
    """The hidden-line projection and its linework, the expensive, scale-free half; ``without``
    names kinds of piece to leave out."""
    view = view_for(facing)
    b = SceneBuilder(name=f"elevation-{view.facing}", units="in")
    grade_z = grade_datum(model)
    found = collect_candidates(model, view)
    units = [c for c in found if c.kind == "equipment"]
    found = [c for c in found if not is_flatwork(c, grade_z) or stands_under(c, units)]
    gone = [c for c in found if c.kind in without]
    seen = occlude([c for c in found if c.kind not in without and not _holds_up(c, gone)], view)
    pieces = merge_wall_runs(seen)
    facade_depth = dominant_plane_depth(pieces)
    ends = [v for piece in pieces for v in piece.geometry.bounds[::2]] or [0.0]
    ground = facade_grade_points(model, view, facade_depth, min(ends), max(ends))
    sky = above_ground(ground)
    hidden = hidden_foundation(model, pieces, sky, grade_z)
    volumes = masses(model, seen, sky)
    emit_tone(b, model, view, pieces, sky)
    for piece in pieces:
        emit_piece(b, piece, facade_depth, sky)
    emit_outlines(b, volumes, seen, facade_depth)
    soil_line = LineString(ground).buffer(ON_GROUND_M)
    for found in hidden:
        for line in lines(overlay.difference(found.shape.boundary, soil_line)):
            b.add(Polyline(points=inch_points(line.coords), layer="A-FNDN-ELEV",
                           lineweight=REFERENCE, linetype="DASHED", uid=found.uid, tag=found.tag))
    emit_opening_glyphs(b, model, pieces, view)
    boxes = [piece.geometry.bounds for piece in pieces
             if piece.geometry.bounds[3] > grade_z] + [found.shape.bounds for found in hidden]
    bounds = ((min(x[0] for x in boxes), min(grade_z, *(x[1] for x in boxes)),
               max(x[2] for x in boxes), max(x[3] for x in boxes))
              if boxes else (0.0, grade_z, 0.0, grade_z))
    return ProjectedElevation(view, b.build().nodes, tuple(pieces), facade_depth, grade_z,
                              tuple(ground), bounds, hidden, opening_marks(model, pieces, view),
                              volumes)


def _holds_up(candidate: Candidate, gone: Sequence[Candidate]) -> bool:
    """The stand of a unit left out: a post or beam that ends under it."""
    if candidate.kind not in ("column", "beam"):
        return False
    return any(c.u0 - _STAND_M <= candidate.u0 and candidate.u1 <= c.u1 + _STAND_M
               and candidate.z1 <= c.z0 + _STAND_M and candidate.near_depth < c.far_depth + _STAND_M
               and c.near_depth < candidate.far_depth + _STAND_M for c in gone)


def drawn_nodes(model: ResolvedModel, drawn: ProjectedElevation, scale: float) -> list[IRNode]:
    """The facade as it prints at ``scale``: tone, the cladding's own lines, then the building."""
    sky = above_ground(drawn.ground)
    b = SceneBuilder(name="elevation-cladding", units="in")
    emit_cladding_texture(b, model, [
        (replace(p, geometry=overlay.intersection(p.geometry, sky)),
         band_of(p, drawn.facade_depth) == "beyond") for p in drawn.pieces
        if p.geometry.intersects(sky)], drawn.view, scale)
    tone = [node for node in drawn.nodes if isinstance(node, Hatch)]
    return [*tone, *b.build().nodes, *(n for n in drawn.nodes if not isinstance(n, Hatch))]


def annotate_elevation(model: ResolvedModel, drawn: ProjectedElevation,
                       scale: float = ELEVATION_SCALE, keys: Keys | None = None) -> Scene:
    """Ground line, marks, keys, datums and title, lettered in points at ``scale``."""
    keys = keys or set_keys(model, [drawn])
    b = SceneBuilder(name=f"elevation-{drawn.view.facing}", units="in")
    busy = busy_shapes(drawn)
    paper = ClearPaper(scale, list(getattr(busy, "geoms", [busy])))
    lo, bottom, hi, top = (v / M_PER_IN for v in drawn.bounds)
    room = paper.inches(0.15)

    ground = list(drawn.ground)
    b.add(Polyline(points=inch_points(ground), layer="L-SITE-GRAD", lineweight=CUT_HEAVY))
    emit_grade_hatch(b, ground)
    paper.take_line(LineString(inch_points(ground)).buffer(paper.inches(0.03)))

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
    return scene.model_copy(update={"nodes": (
        *cut_texture(drawn_nodes(model, drawn, scale), paper), *scene.nodes)})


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
def busy_shapes(drawn: ProjectedElevation) -> BaseGeometry:
    """What a key or note may not cover: every line but the cladding's, and all of an opening
    or a guard. Model inches."""
    shapes = [inches(piece.edges()) for piece in drawn.pieces]
    shapes += [box(*(v / M_PER_IN for v in target.bounds)) for target in drawn.marks.targets]
    if drawn.marks.rails is not None:
        shapes += [box(*inches(part).bounds)
                   for part in getattr(drawn.marks.rails, "geoms", [drawn.marks.rails])]
    # A key inside a machine would name the machine.
    shapes += [box(*inches(piece.geometry).bounds) for piece in drawn.pieces
               if piece.candidate.kind == "equipment"]
    shapes += [inches(found.shape.boundary) for found in drawn.hidden]
    return overlay.union_all([shape for shape in shapes if not shape.is_empty])


def cut_texture(nodes: Sequence[IRNode], paper: ClearPaper) -> list[IRNode]:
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
