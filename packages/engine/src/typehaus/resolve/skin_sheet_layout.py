"""The wall sheathing above the plate, laid sheet by sheet (decision #183).

Faces come from ``ResolvedModel.wall_skin_extensions``. The joint falls at the plate, so the
wall's own sheets never move. A gable is laid by the walk its wall uses, from the end the gable
truss's verticals are spaced from, and its joints are backed by that truss's sticks. An eave
strip is a ``short`` piece, cut from offcuts first. The layouts stay out of ``sheet_layouts``:
nothing over a truss is a braced panel.
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.truss_sticks import truss_sticks
from typehaus.resolve.model_wall_skin import host_layer
from typehaus.resolve.sheet_layout_backing import Rect
from typehaus.resolve.sheet_layout_runs import Face, build_runs, direction
from typehaus.resolve.sheet_stock import layer_sheet_length_in, wall_layer

_PARALLEL = 0.999
_REACH_M = 12.0 * M_PER_IN  # the gable truss stands on this wall, not the next one in
_RAKE_STEP_M = 6.0 * M_PER_IN


def resolve_skin_sheet_layouts(plan, model, params) -> None:
    from typehaus.resolve.sheet_layout import lay_run

    walls = {wall.uid: wall for wall in model.walls}
    groups = defaultdict(list)
    for ext in model.wall_skin_extensions:
        if ext.function == "sheathing":
            groups[ext.kind, ext.wall_uid, ext.layer_name].append(ext)
    faces = defaultdict(list)
    for (kind, uid, _name), exts in groups.items():
        wall = walls[uid]
        layer = host_layer(wall, exts[0])
        if layer is None:
            continue
        length_in = layer_sheet_length_in(
            wall_layer(plan, wall, layer.source_layer_name or layer.name))
        if length_in is None:
            continue
        structure = next((ly for ly in wall.layers
                          if ly.function == "structure" and not ly.is_cavity), None)
        members = [ext.member for ext in exts]
        faces[kind].append(Face(
            wall, layer, structure, length_in * M_PER_IN,
            min(min(m.z0_m, m.z0_m if m.z0_end_m is None else m.z0_end_m) for m in members),
            max(max(m.z1_m, m.z1_m if m.z1_end_m is None else m.z1_end_m) for m in members),
            band_at=_band_at(exts),
            truss=gable_truss(model, wall, exts[0]) if kind == "gable" else None))
    model.skin_sheet_layouts[:] = [
        replace(layout, skin=kind, pieces=tuple(
            replace(p, kind="short") if kind == "eave" else p for p in layout.pieces))
        for kind in sorted(faces) for layout in
        (lay_run(model, run, params) for run in build_runs(faces[kind]))]


def _band_at(exts):
    """``(x, y) -> (bottom, top)``, off the segment abreast of the point."""
    def past(ext, x, y) -> float:
        m = ext.member
        dx, dy = m.p1[0] - m.p0[0], m.p1[1] - m.p0[1]
        t = ((x - m.p0[0]) * dx + (y - m.p0[1]) * dy) / (dx * dx + dy * dy)
        return max(0.0, -t, t - 1.0) * math.hypot(dx, dy)

    return lambda x, y: min(exts, key=lambda ext: past(ext, x, y)).z_at(x, y)


def gable_truss(model, wall, ext):
    """The gable truss standing on ``wall`` under ``ext``'s roof, or None."""
    d = direction(wall)
    n, origin = (-d[1], d[0]), ext.member.p0
    best = None
    for roof in model.roofs:
        for m in roof.members if roof.tag == ext.roof_tag else ():
            span = math.dist(m.p0, m.p1)
            if m.truss is None or not m.truss.gable or span < 1e-9:
                continue
            if abs((m.p1[0] - m.p0[0]) * d[0] + (m.p1[1] - m.p0[1]) * d[1]) < _PARALLEL * span:
                continue
            off = abs((m.p0[0] - origin[0]) * n[0] + (m.p0[1] - origin[1]) * n[1])
            if off <= _REACH_M and (best is None or off < best[0]):
                best = (off, m)
    return best[1] if best else None


def truss_rects(member, origin, d) -> list[Rect]:
    """The truss's sticks as rectangles on a run's face, raked chords stepped."""
    def station(s: float) -> float:
        t = s / math.dist(member.p0, member.p1)
        x, y = (a + (b - a) * t for a, b in zip(member.p0, member.p1, strict=True))
        return (x - origin[0]) * d[0] + (y - origin[1]) * d[1]

    rects = []
    for i, stick in enumerate(truss_sticks(member, cross_section(member.profile))):
        (sa, za), (sb, zb), (_sc, zc), (_sd, zd) = stick
        raked = abs(zb - za) > 1e-6 and abs(sb - sa) > abs(zd - za)
        steps = max(1, math.ceil(abs(sb - sa) / _RAKE_STEP_M)) if raked else 1
        for k in range(steps):
            t0, t1 = k / steps, (k + 1) / steps
            if raked:
                ss = [sa + (sb - sa) * t for t in (t0, t1)]
                zs = [a + (b - a) * t for a, b in ((za, zb), (zd, zc)) for t in (t0, t1)]
            else:
                ss, zs = [p[0] for p in stick], [p[1] for p in stick]
            ends = sorted((station(min(ss)), station(max(ss))))
            rects.append(Rect(*ends, min(zs), max(zs), f"{member.child_key}:{i}"))
    return rects
