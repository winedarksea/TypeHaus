"""Partial elevations: openings another building or the ground hides from all four views.

Each is one wall drawn alone, everything in front of it taken away, under the elevation that
faces the same way.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, replace
from math import inf

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw.elevation import (
    ProjectedElevation,
    busy_shapes,
    cut_texture,
    display_facing,
    drawn_nodes,
)
from typehaus.emit.draw.elevation_annotate import grade_datum
from typehaus.emit.draw.elevation_candidates import collect_candidates
from typehaus.emit.draw.elevation_finish_key import Keys, emit_keys
from typehaus.emit.draw.elevation_linework import emit_piece, inch_points, merge_wall_runs
from typehaus.emit.draw.elevation_openings import emit_opening_glyphs
from typehaus.emit.draw.elevation_project import (
    OUTWARD,
    Candidate,
    ElevationView,
    VisiblePiece,
    occlude,
    view_for,
)
from typehaus.emit.draw.elevation_tags import emit_opening_tags, opening_marks
from typehaus.emit.draw.elevation_tone import emit_tone
from typehaus.emit.draw.floor_sheet.wall_types import lining_wall
from typehaus.emit.draw.layer_words import _words
from typehaus.emit.draw.lineweights import CUT_HEAVY, LIGHT
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Hatch, IRNode, Polyline, Pt, SceneBuilder, Text
from typehaus.emit.draw.section_linings import board_extent, board_words
from typehaus.emit.draw.section_place import ClearPaper
from typehaus.emit.draw.sheet_style import ROOM_NAME
from typehaus.emit.draw.typography import TAG_PT
from typehaus.emit.draw.view_titles import building_words, sentence, storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.ceiling_over import polygon_parts
from typehaus.resolve.model import ResolvedModel, ResolvedOpening, ResolvedWall
from typehaus.resolve.room_lookup import owns
from typehaus.resolve.solid_categories import is_pour_slab

_LOG = logging.getLogger(__name__)

_SIDE_M = 0.9       #: wall shown past the outer openings
_APART_M = 10.0     #: openings further apart than this are two partial elevations
_IN_FRONT_M = 0.35  #: a sill, casing or step this far off the wall still belongs to it
_PLANE_M = 0.15
_OUT_M = 0.6        #: where the ground in front of an opening is read
_ABOVE_M = 0.1
_GAP_IN = 0.6       #: paper between partial elevations


@dataclass(frozen=True)
class Inset:
    """One wall's hidden stretch, and its name."""

    drawn: ProjectedElevation
    title: str
    why: str = "Hidden in the elevation above"


def hidden_openings(model: ResolvedModel,
                    drawn: Sequence[ProjectedElevation]) -> list[ResolvedOpening]:
    """The marked openings in clad walls that none of ``drawn`` shows."""
    seen = {target.tag for item in drawn for target in item.marks.targets}
    marks = opening_type_marks(model)
    clad = {wall.tag for wall in model.walls
            if any(layer.function == "cladding" for layer in wall.layers)}
    return [opening for opening in model.openings
            if opening.tag in marks and opening.tag not in seen and opening.host_wall in clad]


def inset_elevations(model: ResolvedModel,
                     drawn: Sequence[ProjectedElevation]) -> dict[str, list[Inset]]:
    """By facing, a partial elevation of each stretch of wall whose openings are hidden."""
    planes: dict[str, list[tuple[float, str, float, float, ResolvedOpening, ResolvedWall]]] = {}
    for opening in hidden_openings(model, drawn):
        wall = model.wall(opening.host_wall)
        if wall is None or (faced := _faced(wall)) is None:
            continue
        facing, depth = faced
        u = view_for(facing).u_of(*_centre(opening, wall))
        planes.setdefault(facing, []).append(
            (depth, wall.storey, u - opening.width_m / 2.0, u + opening.width_m / 2.0,
             opening, wall))
    out: dict[str, list[Inset]] = {}
    for facing, found in planes.items():
        view = view_for(facing)
        candidates = _by_layer(model, view, collect_candidates(model, view))
        groups: list[list] = []
        for item in sorted(found, key=lambda f: (f[1], round(f[0] / _PLANE_M), f[2])):
            last = groups[-1][-1] if groups else None
            if (last and last[1] == item[1] and abs(last[0] - item[0]) < _PLANE_M
                    and item[2] - last[3] < _APART_M):
                groups[-1].append(item)
            else:
                groups.append([item])
        shown = [_inset(model, view, candidates, group) for group in groups]
        if any(shown):
            out[facing] = [inset for inset in shown if inset is not None]
    return out


def _by_layer(model: ResolvedModel, view: ElevationView,
              candidates: Sequence[Candidate]) -> list[Candidate]:
    """Each framed wall as its layers: siding stops where another building stands against it."""
    walls = {wall.uid for wall in model.walls if not wall.is_foundation}
    out: list[Candidate] = []
    for found in candidates:
        if found.kind != "wall" or found.uid not in walls:
            out.append(found)
            continue
        for uid in (found.uid, f"{found.uid}::skin"):
            element = model.geometry.by_uid(uid)
            for index, part in enumerate(element.parts if element is not None else ()):
                layer = replace(found, key=(uid, found.family, index), solids=[],
                                near_depth=inf, far_depth=-inf, u0=inf, z0=inf, u1=-inf, z1=-inf,
                                material_ref=part.catalog.material_ref if part.catalog else None)
                for solid in part.solids:
                    layer.absorb(solid, view)
                out += [layer] if layer.solids else []
    return out


def _indoors(model: ResolvedModel, pieces: list[VisiblePiece],
             ) -> tuple[list[VisiblePiece], VisiblePiece | None]:
    """``pieces`` with the bare layers of a wall set apart from its siding, and the board or
    sheathing that shows most."""
    clad = {layer.material_ref for wall in model.walls for layer in wall.layers
            if layer.function == "cladding" or wall.is_foundation}
    bare = [p for p in pieces if p.candidate.kind == "wall"
            and p.candidate.material_ref not in clad]
    most = max(bare, key=lambda p: p.geometry.area, default=None)
    siding = sum(p.geometry.area for p in pieces if p.candidate.kind == "wall" and p not in bare)
    kept = [replace(p, candidate=replace(p.candidate, kind="lining")) if p in bare else p
            for p in pieces]
    return kept, most if most is not None and most.geometry.area > siding else None


def _centre(opening: ResolvedOpening, wall: ResolvedWall) -> Pt:
    (x0, y0), (x1, y1) = wall.axis
    length = LineString(wall.axis).length or 1.0
    along = opening.center_along_m / length
    return (x0 + (x1 - x0) * along, y0 + (y1 - y0) * along)


def _faced(wall: ResolvedWall) -> tuple[str, float] | None:
    """The view that looks square at the wall's cladding, and that cladding's depth in it."""
    skin = [layer for layer in wall.layers if layer.function == "cladding"]
    core = [layer for layer in wall.layers if layer.function == "structure"]
    if not skin or not core:
        return None
    outer, inner = (Polygon(max(found, key=lambda la: Polygon(la.polygon).area).polygon)
                    for found in (skin, core))
    line = LineString(wall.axis)
    axis = "x" if abs(wall.axis[1][0] - wall.axis[0][0]) > 0.99 * line.length else "y"
    if axis == "y" and abs(wall.axis[1][1] - wall.axis[0][1]) < 0.99 * line.length:
        return None   # a skew wall is square to no view
    dx, dy = outer.centroid.x - inner.centroid.x, outer.centroid.y - inner.centroid.y
    for facing, (nx, ny) in OUTWARD.items():
        if view_for(facing).u_axis == axis and dx * nx + dy * ny > 0.0:
            view = view_for(facing)
            return facing, min(view.depth_of(x, y) for x, y in outer.exterior.coords)
    return None


def _ground_at(model: ResolvedModel, view: ElevationView, group: list) -> float:
    """The highest paving under the group in front of its wall, else grade."""
    nx, ny = OUTWARD[view.facing]
    sill = min(opening.sill_m for *_f, opening, _w in group)
    tops = []
    for depth, _storey, _u0, _u1, opening, wall in group:
        x, y = _centre(opening, wall)
        reach = view.depth_of(x, y) - depth + _OUT_M
        at = Point(x + nx * reach, y + ny * reach)
        tops += [solid.top_at(at.x, at.y) for solid in model.solids
                 if is_pour_slab(solid.category) and len(solid.outline) >= 3
                 and Polygon(solid.outline).contains(at)]
    low = min(wall.base_ref_z_m for *_f, wall in group) + sill
    below = [top for top in tops if top <= low + _ABOVE_M]
    return max(below) if below else min(grade_datum(model), low)


def _inset(model: ResolvedModel, view: ElevationView, candidates: Sequence[Candidate],
           group: list) -> Inset | None:
    depth = min(item[0] for item in group)
    walls = [item[5] for item in group]
    base = _ground_at(model, view, group)
    window = box(min(item[2] for item in group) - _SIDE_M, base,
                 max(item[3] for item in group) + _SIDE_M, max(w.z1_m for w in walls))
    # An overhang's end is a cut, not something that stands against the wall.
    near = [c for c in candidates if c.kind != "roof_edge"
            and c.near_depth >= depth - _IN_FRONT_M
            and c.bbox.intersects(window)]
    pieces: list[VisiblePiece] = []
    for piece in merge_wall_runs(occlude(near, view)):
        seen = overlay.union_all(list(polygon_parts(
            overlay.intersection(piece.geometry, window))))
        if not seen.is_empty:
            pieces.append(replace(piece, geometry=seen))
    pieces, board = _indoors(model, pieces)
    marks = opening_marks(model, pieces, view)
    if not marks.targets:
        return None
    b = SceneBuilder(name="elevation-part", units="in")
    emit_tone(b, model, view, pieces, window)
    for piece in pieces:
        emit_piece(b, piece, depth, window)
    emit_opening_glyphs(b, model, pieces, view)
    b.add(Polyline(points=inch_points(window.exterior.coords[:-1]), layer="A-WALL",
                   closed=True, lineweight=LIGHT))
    u0, _z0, u1, _z1 = window.bounds
    ground = ((u0, base), (u1, base))
    storey = walls[0].storey
    house = building_words(model, model.plan.building_of(storey))
    title = f"{house} {display_facing(model, view.facing)} wall"
    if (floor := storey_name(storey)) != house:
        title += f", {floor}"
    drawn = ProjectedElevation(view, b.build().nodes, tuple(pieces), depth, base, ground,
                               window.bounds, (), marks)
    if board is None:
        return Inset(drawn, title.upper())
    room = _room_before(model, view, *group[0][-2:])
    lining = next(filter(None, (lining_wall(model, wall) for wall in walls)), None)
    face = _words(model, board.candidate.material_ref or "interior board") if lining is None \
        else f"{board_words(model, lining)}, {board_extent(model, lining)}"
    return Inset(drawn, title.upper(), f"Inside the {room}, hidden in the elevation above. "
                                       f"{sentence(face)}")


def _room_before(model: ResolvedModel, view: ElevationView, opening: ResolvedOpening,
                 wall: ResolvedWall) -> str:
    x, y = _centre(opening, wall)
    nx, ny = OUTWARD[view.facing]
    at = (x + nx * _OUT_M, y + ny * _OUT_M)
    here = [r for r in model.rooms if owns(r, at)]
    return room_name(model, here[0].tag).lower() if here else "building"


def place_insets(model: ResolvedModel, insets: Sequence[Inset], scale: float, keys: Keys,
                 over: Sequence[IRNode], left: float) -> list[IRNode]:
    """The partial elevations lettered in a row below everything in ``over``."""
    out: list[IRNode] = []
    floor, at = min(_lowest(node) for node in over), left
    for inset in insets:
        drawn = inset.drawn
        b = SceneBuilder(name="elevation-part", units="in")
        busy = busy_shapes(drawn)
        paper = ClearPaper(scale, list(getattr(busy, "geoms", [busy])))
        lo, _bottom, hi, top = (v / M_PER_IN for v in drawn.bounds)
        b.add(Polyline(points=inch_points(drawn.ground), layer="L-SITE-GRAD",
                       lineweight=CUT_HEAVY))
        for mark in emit_opening_tags(b, drawn.marks, scale, drawn.grade_z):
            paper.take(mark)
        if missed := emit_keys(b, paper, model, drawn, keys, busy):
            report(_LOG, "lost", f"key {', '.join(missed)}", "no clear paper",
                   "no clear paper for %s on the %s", ", ".join(missed), inset.title.lower())
        pt = ROOM_NAME.pt
        for text, size, up in ((inset.title, pt, 3.1), (inset.why, TAG_PT, 1.2)):
            b.add(Text(anchor=(lo, top + up * TAG_PT * paper.per_pt), content=text,
                       height=size * paper.per_pt, height_pt=size, align="left"))
        head = top + 4.5 * TAG_PT * paper.per_pt
        move = (at - lo, floor - paper.inches(_GAP_IN) - head)
        wall = cut_texture(drawn_nodes(model, drawn, scale), paper)
        out += [_moved(node, move) for node in (*wall, *b.build().nodes)]
        wide = max(hi - lo, paper.text_size(inset.title, pt)[0],
                   paper.text_size(inset.why, TAG_PT)[0])
        at += wide + paper.inches(_GAP_IN)
    return out


def _lowest(node: IRNode) -> float:
    if isinstance(node, Polyline):
        return min(y for _x, y in node.points)
    return node.anchor[1] if isinstance(node, Text) else float("inf")


def _moved(node: IRNode, by: Pt) -> IRNode:
    def shift(at: Pt) -> Pt:
        return (at[0] + by[0], at[1] + by[1])

    if isinstance(node, Polyline):
        return node.model_copy(update={"points": tuple(map(shift, node.points))})
    if isinstance(node, Hatch):
        return node.model_copy(update={"boundary": tuple(map(shift, node.boundary))})
    assert isinstance(node, Text)
    return node.model_copy(update={"anchor": shift(node.anchor)})
