"""One section per handrail type, across the stair it climbs: the tread at its nosing, the wall as
built, and the rail on its bracket. The numbers are the resolver's; the bracket's shape is not.
"""

from __future__ import annotations

import math
from textwrap import wrap

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.guard_detail import (
    _RAIL,
    _STRUCT,
    _TEXT_PT,
    _box,
    _dim,
    _hardware,
    _in,
    _name,
    _notes,
    _pitch,
    _text,
    _titled,
    _where,
)
from typehaus.emit.draw.layer_words import _words
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.scene import Hatch, Polyline, SceneBuilder
from typehaus.emit.draw.schedules.guard_schedule import _rail_faces
from typehaus.quantities import M_PER_IN
from typehaus.resolve.assembly_material import mineral_body
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.railing_hardware import inch_text

_NEAR_IN = 6.0       #: a wall further from the rail than this is not the one it hangs on
_WALL_IN = 5.5       #: how deep a wall is drawn where the model has none beside the rail
_LEFT_IN = 20.0      #: tread shown on the open side of the rail
_BELOW_IN, _ABOVE_IN = 13.0, 9.0   #: drawing under the nosing and over the rail
_BLOCK_IN = 7.25     #: a 2x8 between studs
_LABEL_AT_IN, _LABEL_WRAP = 5.0, 34
_WOOD, _BOARD, _POUR = "#e2d2b3", "#f3f3f1", "#d2d2d0"


def handrail_panel(b: SceneBuilder, model: ResolvedModel, key, railings, ox: float) -> None:
    """Draw one type with its rail's centre at ``ox`` and the nosing at y = 0."""
    from typehaus.resolve.railings.parts import railing_type, resolve_parts

    rep = railings[0]
    parts = resolve_parts(model, rep)
    product = railing_type(model.plan.library, rep)
    top = _rail_faces(model, rep)[0] / M_PER_IN
    radius = parts.rail_section_m / M_PER_IN / 2
    gap, bands = _wall_behind(model, railings) if rep.mount == "wall" else (None, [])
    under = top - 2 * radius
    labels: list[tuple[str, tuple[float, float]]] = []
    wall = ox + (gap or _NEAR_IN / 2 if rep.mount == "wall" else 14.0)
    _stair(b, model, rep, ox - _LEFT_IN, wall, labels)
    if rep.mount == "wall":
        _wall(b, bands or [("structure", "", _WALL_IN, True)], wall, under - 2.5, top, labels)
        b.add(Polyline(points=((ox, under), (ox, under - 1.5), (wall, under - 2.5)),
                       layer=_RAIL, lineweight=PROFILE))
        _box(b, wall - 0.25, under - 4, wall, under - 1, weight=PROFILE)
        labels.append(("Bracket", (wall - 0.2, under - 1.4)))
    else:
        half = parts.post_section_m / M_PER_IN / 2
        _box(b, ox - half, 0, ox + half, under, dashed=True)
    circle = tuple((ox + radius * math.cos(a / 16 * math.pi),
                    top - radius + radius * math.sin(a / 16 * math.pi)) for a in range(32))
    b.add(Polyline(points=circle, closed=True, layer=_RAIL, lineweight=PROFILE))
    right = wall + sum(depth for _f, _w, depth, _s in bands) + _LABEL_AT_IN
    _labels(b, [("Handrail", (ox + radius * 0.7, top - 0.6 * radius)), *labels], right)
    _dim(b, (ox - radius, 0), (ox - radius, top), -8, inch_text(round(top * 16) / 16))
    pitch = max(_pitch(model, r) for r in railings)
    ends = sorted({str(getattr(t, "value", t)).replace("_", " ")
                   for t in (rep.start_termination, rep.end_termination) if t})
    returned = rep.mount == "wall" and ends == ["wall return"]
    lines = [_titled(_name(model, key), rep.mount,
                     "on a wall" if rep.mount == "wall" else "on posts"),
             _where(model, railings),
             f"{_in(parts.rail_section_m)} diameter; top of rail "
             f"{inch_text(round(top * 16) / 16)} above the "
             + ("nosings" if rep.serves_stair else "walking surface"),
             *([f"{inch_text(round((gap - radius) * 16) / 16)} clear to the wall"]
               if gap else []),
             ("Supports, brackets and wall returns together, " if returned else "Supports ")
             + f"{_in(pitch)} apart at most"
             + (f" ({_in(product.bracket_spacing_max.meters)} allowed)"
                if product and product.bracket_spacing_max else ""),
             *(["Both ends of each run return to the wall and are fixed to it; the brackets "
                "stand between them"] if returned
               else [f"Ends: {' and '.join(ends)}"] if ends else []),
             *_hardware(model, key[0], railings)]
    _notes(b, ox - _LEFT_IN, -_BELOW_IN - 4.0, lines)


def _stair(b: SceneBuilder, model: ResolvedModel, rep, left: float, wall: float,
           labels: list) -> None:
    """The tread cut across at its nosing, the stringer under it, and the next risers beyond."""
    stair = next((s for s in model.stairs if s.tag == rep.serves_stair), None)
    treads = [m for m in stair.members if m.category == "tread"] if stair is not None else []
    if not treads:
        _fill(b, left, -1.25, wall, 0.0, _WOOD)
        _box(b, left, -1.25, wall, 0.0, layer=_STRUCT, weight=CUT)
        labels.append(("Walking surface", (wall - 1.0, 0.0)))
        return
    thick = (treads[0].z1_m - treads[0].z0_m) / M_PER_IN
    rise = stair.riser_height_m / M_PER_IN
    for step in (1, 2):   # the flight climbing away from the cut
        _box(b, left, step * rise - thick, wall, step * rise, layer=_STRUCT, weight=REFERENCE)
    _box(b, left, 0.0, wall, rise - thick, layer=_STRUCT, weight=REFERENCE)
    wood = "concrete" not in (treads[0].material or "")
    _fill(b, left, -thick, wall, 0.0, _WOOD if wood else _POUR)
    _box(b, left, -thick, wall, 0.0, layer=_STRUCT, weight=CUT)
    if any(m.category == "stringer" for m in stair.members):
        _fill(b, wall - 1.5, -_BELOW_IN, wall, -thick, _WOOD)
        b.add(Polyline(points=((wall - 1.5, -_BELOW_IN), (wall - 1.5, -thick)), layer=_STRUCT,
                       lineweight=CUT))
        labels.append(("Stringer", (wall - 0.7, -0.6 * _BELOW_IN)))
    labels.append(("Tread, cut at its nosing", (wall - 2.5, -0.5 * thick)))
    labels.append(("Risers beyond", (wall - 2.5, 1.6 * rise)))
    _break(b, left, -thick - 1.0, 2 * rise + 1.0, upright=True)


def _wall(b: SceneBuilder, bands, wall: float, bracket: float, top: float, labels: list) -> None:
    """The wall's layers from the rail's side, broken off top and bottom."""
    low, high, at = -_BELOW_IN, top + _ABOVE_IN, wall
    boards = [words for function, words, *_ in bands if function != "structure"]
    for function, words, depth, stud in bands:
        _fill(b, at, low, at + depth, high,
              _BOARD if function != "structure" else "#ffffff" if stud else _POUR)
        for u in (at, at + depth):
            b.add(Polyline(points=((u, low), (u, high)), layer=_STRUCT, lineweight=PROFILE))
        if stud:
            z0, z1 = bracket - _BLOCK_IN / 2.0, bracket + _BLOCK_IN / 2.0
            _fill(b, at, z0, at + 1.5, z1, _WOOD)
            _box(b, at, z0, at + 1.5, z1, layer=_STRUCT, weight=PROFILE)
            for a, c in ((z0, z1), (z1, z0)):
                b.add(Polyline(points=((at, a), (at + 1.5, c)), layer=_STRUCT, lineweight=LIGHT))
            labels.append(("At each bracket and wall return: a stud, or 2x blocking between studs",
                           (at + 0.75, bracket + 1.5)))
            labels.append((f"{words[:1].upper()}{words[1:]}" if words else "Stud wall",
                           (at + 0.6 * depth, 0.45 * bracket)))
        elif words in boards:
            both = ", each side" if boards.count(words) > 1 else ""
            labels.append((f"{words}{both}", (at + depth / 2.0, 0.6 * bracket)))
            boards = [other for other in boards if other != words]   # named once
        at += depth
    for z in (low, high):
        _break(b, z, wall - 1.0, at + 1.0, upright=False)


def _break(b: SceneBuilder, at: float, low: float, high: float, *, upright: bool) -> None:
    """A light break line at ``at``, with one zigzag."""
    mid, z = (low + high) / 2.0, 0.8
    run = ((low, 0.0), (mid - z, 0.0), (mid - z / 2, z), (mid + z / 2, -z), (mid + z, 0.0),
           (high, 0.0))
    b.add(Polyline(points=tuple((at + off, s) if upright else (s, at + off) for s, off in run),
                   layer=_STRUCT, lineweight=LIGHT))


def _fill(b: SceneBuilder, x0: float, y0: float, x1: float, y1: float, colour: str) -> None:
    b.add(Hatch(boundary=((x0, y0), (x1, y0), (x1, y1), (x0, y1)), pattern="SOLID", fill=colour))


def _labels(b: SceneBuilder, labels, x: float) -> None:
    """One column right of the wall, top down in the order of what it names, a leader each."""
    from typehaus.emit.draw.guard_detail import _LINE_IN, _SCALE
    from typehaus.emit.draw.sheet_frame import view_scale

    held = view_scale()
    pitch = _LINE_IN / (held[0] if held else _SCALE)
    rows = [(at, wrap(text, _LABEL_WRAP)) for text, at in sorted(labels, key=lambda la: -la[1][1])]
    y = None
    for at, lines in rows:
        first = at[1] if y is None else min(at[1], y)
        for k, line in enumerate(lines):
            _text(b, x, first - k * pitch, line, pt=_TEXT_PT)
        b.add(Polyline(points=(at, (x - 1.5, first + 0.3 * pitch), (x - 0.4, first + 0.3 * pitch)),
                       layer="A-ANNO-TEXT", lineweight=LIGHT))
        b.add(Polyline(points=tuple((at[0] + 0.25 * math.cos(k * math.pi / 4),
                                     at[1] + 0.25 * math.sin(k * math.pi / 4)) for k in range(8)),
                       closed=True, layer="A-ANNO-TEXT", lineweight=PROFILE))
        y = first - (len(lines) + 0.5) * pitch


def _wall_behind(model: ResolvedModel, railings) -> tuple[float | None, list]:
    """``(rail centre to the face of the wall it hangs on, that wall's layers)``: the least of
    the runs'. A layer is ``(function, words, depth, is_stud)``, the rail's side first; inches."""
    found = []
    for railing in railings:
        middle = LineString([p.xy_m for p in railing.path]).interpolate(0.5, normalized=True)
        z = railing.base_elevation.meters + _rail_faces(model, railing)[0]
        for wall in model.walls:
            if not wall.z0_m <= z <= (wall.top_z1_m or wall.z1_m):
                continue
            near = [(Polygon(la.polygon).distance(middle) / M_PER_IN, la) for la in wall.layers
                    if len(la.polygon) > 3]
            gap = min((d for d, _la in near), default=0.0)
            if 1.0 < gap < _NEAR_IN:
                found.append((gap, sorted(near, key=lambda item: item[0]), wall, z))
    if not found:
        return None, []
    gap, near, wall, z = min(found, key=lambda item: item[0])
    bands, reached = [], gap
    for off, layer in near:
        depth, (low, high) = layer.thickness_m / M_PER_IN, layer.band(wall)
        if depth < 0.1 or off < reached - 0.1 or layer.is_cavity or not low <= z <= high:
            continue
        name = _words(model, layer.material_ref)
        framed = (layer.function == "structure"
                  and mineral_body(model.plan, layer.material_ref) is None)
        sawn = framed and round(depth, 2) in (3.5, 5.5)
        words = f"2x{math.ceil(depth)} studs" if sawn else (
            name if name[:1].isdigit() else f"{inch_text(depth)} {name}")
        stud = framed and "concrete" not in words and "block" not in words
        bands.append((layer.function, words, depth, stud))
        reached = off + depth
    return gap, bands
