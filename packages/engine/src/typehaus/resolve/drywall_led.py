"""LED shadow gaps: which runs sit in a board's edge reveal, and the reveal they cut.

A run is in a shadow gap when the house's ``DrywallStandard`` names a ``led_profile`` and
the run sits in a gypsum board overhead: its soffit's underside (``soffit_ref``), or a flat
room ceiling whose board holds the run's height. Derived from the host face, never authored
(decision #103). Each leg moves onto its reveal's centre, half the reveal off the gypsum
face it washes on its ``emission_side``; a leg with no such face within the profile's reach
is ``integrity.light_run_host``.

A ceiling host loses the reveal from its ``ceiling`` solid (split into simple pieces, the
first keeping its uid). A soffit's reveal is cut with its board in ``resolve/soffits.py``.
"""

from __future__ import annotations

import dataclasses
from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.findings import Finding, Result, Severity, element_error
from typehaus.model.drywall import (
    DEFAULT_DRYWALL_STANDARD,
    DrywallStandard,
    ShadowGapProfile,
)
from typehaus.resolve.ceiling_over import rc_depth_m, split_holes
from typehaus.resolve.geometry import add, length, normal, scale, sub, unit
from typehaus.resolve.interior_trim_scope import face_is_gypsum
from typehaus.resolve.model import ResolvedLightRun, ResolvedModel, ResolvedSolid
from typehaus.resolve.soffits import SOFFIT_LINING_THICKNESS
from typehaus.resolve.trim_bands import shadow_gap_parts

_CID = "integrity.light_run_host"
# A run "in" a board: its height within the board, to this.
_BOARD_TOL_M = 0.0016
# An unhosted ceiling run this near a board face is a missed host, not a surface run.
_NEAR_M = 0.15
# A face is parallel to a leg within this sine, and reaches it if it overlaps this much.
_PARALLEL = 1e-3
_MIN_OVERLAP = 0.5
# How far below the ceiling the washed face's material is probed.
_WASH_PROBE_M = (0.05, 0.3)
_IN = 0.0254


def host_shadow_gap_runs(model: ResolvedModel, standard: DrywallStandard | None) -> list[Finding]:
    """Put each gypsum-hosted run in its wall's shadow gap and cut the reveal from a ceiling."""
    profile = standard.led_profile if standard is not None else None
    if profile is None:
        return []
    materials = {m.tag: m for m in model.plan.library.materials}
    reveal = profile.reveal.meters
    types = {t.tag: t for t in model.plan.library.electrical_device_types}
    findings: list[Finding] = []
    bodies: dict[int, object] = {}  # wall bodies are fixed for the pass; built once each
    for index, run in enumerate(model.light_runs):
        if run.z_path_m and len(set(run.z_path_m)) > 1:
            continue  # a raked run is never set into a flat board
        host = _host(model, run, materials, bodies)
        if host is None:
            findings.extend(_missed_host(model, run))
            continue
        host_ref, face_z, candidates = host
        path = _reveal_path(run, profile, candidates, face_z, materials)
        if isinstance(path, Finding):
            findings.append(path)
            continue
        developed = sum(length(sub(b, a)) for a, b in zip(path, path[1:], strict=False))
        strip = getattr(types.get(run.type_ref), "strip", None)
        parts = shadow_gap_parts(reveal, profile.depth.meters, profile.flange.meters,
                                 strip.tape_width.meters if strip is not None else None)
        model.light_runs[index] = dataclasses.replace(
            run, path=path, length_m=developed, z_m=face_z, z_path_m=(), profile="shadow_gap",
            section=parts, host_ref=host_ref, aperture_m=reveal, channel_ref=None,
            aperture="down", end_caps=False)
        if run.soffit_ref is None:
            _cut_ceiling(model, host_ref, path, reveal / 2.0, face_z)
    return findings


def _host(model: ResolvedModel, run: ResolvedLightRun, materials: dict, bodies: dict):
    """``(host ref, board face z, wash candidates)`` or None for a surface run.

    Candidates are ``(segment, wall or None)``: the room's clear-face edges with their wall,
    and a soffit host's own outline edges (its bulkhead, which the light spills past).
    """
    path_line = LineString(run.path)
    room = next((r for r in model.rooms if r.tag == run.room), None)
    if run.soffit_ref is not None:
        soffit = next((s for s in model.soffits if s.tag == run.soffit_ref), None)
        if soffit is None or not _in_board(run.z_m, soffit.z0_m, SOFFIT_LINING_THICKNESS.meters):
            return None
        ring = list(soffit.outline)
        edges = [((ring[i], ring[(i + 1) % len(ring)]), None) for i in range(len(ring))]
        return soffit.tag, soffit.z0_m, edges + _room_edges(model, room, bodies)
    # Any height from the board face up to the structure it hangs from (a channel's depth
    # over its back) selects the board; the nearest wins where two cover the path.
    hang = rc_depth_m()
    covering = [c for c in _flat_ceilings(model, run.storey, path_line)
                if _in_board(run.z_m, c.z0_m, c.z1_m - c.z0_m + hang)]
    if not covering:
        return None
    ceiling = min(covering, key=lambda c: abs(run.z_m - c.z0_m))
    board = next((layer for layer in ceiling.layers
                  if not getattr(materials.get(layer.material_ref), "coating", False)), None)
    if board is None or getattr(materials.get(board.material_ref), "gypsum_type", None) is None:
        return None
    owner = next((r for r in model.rooms if r.tag == ceiling.room_ref), room)
    return ceiling.uid, ceiling.z0_m, _room_edges(model, owner, bodies)


def _flat_ceilings(model: ResolvedModel, storey: str, path_line) -> list:
    return [c for c in model.ceilings
            if c.z0_m is not None and c.z1_m is not None and c.storey == storey
            and len(c.outline) >= 3 and Polygon(c.outline).buffer(1e-6).covers(path_line)]


def _missed_host(model: ResolvedModel, run: ResolvedLightRun) -> list[Finding]:
    """A ceiling-mount run left on the surface while a board sits just off its height."""
    element = model.plan.by_tag(run.tag)
    mount = getattr(element, "mount", None)
    if run.soffit_ref is None and (mount is None or mount.kind.value != "ceiling"):
        return []
    # (face, board band) — a run inside its band was refused for its board, not its height.
    if run.soffit_ref is not None:
        soffit = next((s for s in model.soffits if s.tag == run.soffit_ref), None)
        boards = ([] if soffit is None
                  else [(soffit.z0_m, SOFFIT_LINING_THICKNESS.meters)])
    else:
        boards = [(c.z0_m, c.z1_m - c.z0_m + rc_depth_m())
                  for c in _flat_ceilings(model, run.storey, LineString(run.path))]
    near = [z for z, band in boards
            if abs(run.z_m - z) <= _NEAR_M and not _in_board(run.z_m, z, band)]
    if not near:
        return []
    face = min(near, key=lambda z: abs(run.z_m - z))
    return [Finding(
        severity=Severity.WARN, check_id=_CID, result=Result.UNKNOWN,
        element_tags=(run.tag,),
        message=f"run {run.tag} is {(run.z_m - face) / _IN:+.2f}\" off the board face over "
                "it and outside the board, so it stays a surface run, not a shadow gap",
        fix_hint="set the run's mount elevation to the board face")]


def _in_board(z: float, face: float, thickness: float) -> bool:
    return face - _BOARD_TOL_M <= z <= face + thickness + _BOARD_TOL_M


def _room_edges(model: ResolvedModel, room, bodies: dict) -> list:
    """The room's clear-face edges, each with the wall whose body it lies on (or None)."""
    from typehaus.resolve.room_walls import _TOUCH_M
    from typehaus.resolve.wall_faces import wall_body

    if room is None or len(room.clear_face) < 3:
        return []
    ring = list(room.clear_face)
    walls = [w for w in model.walls if w.storey == room.storey and w.layers]

    def body(w):
        if id(w) not in bodies:
            bodies[id(w)] = wall_body(w, w.z0_m, w.z1_m)
        return bodies[id(w)]

    out = []
    for i in range(len(ring)):
        segment = (ring[i], ring[(i + 1) % len(ring)])
        line = LineString(segment)
        if line.length < 1e-6:
            continue
        mid = line.interpolate(0.5, normalized=True)
        wall = next((w for w in walls
                     if body(w).distance(mid) <= _TOUCH_M), None)
        out.append((segment, wall))
    return out


def _reveal_path(run: ResolvedLightRun, profile: ShadowGapProfile, candidates: list,
                 face_z: float, materials: dict) -> list | Finding:
    """The path moved onto the reveal's centre, leg by leg; else the finding naming the fix."""
    reach, half = profile.wall_offset_max.meters, profile.reveal.meters / 2.0
    sign = 1.0 if run.emission_side == "left" else -1.0
    points = [p for i, p in enumerate(run.path)
              if i == 0 or length(sub(p, run.path[i - 1])) > 1e-6]
    lines = []  # per leg: (moved start, direction)
    for p0, p1 in zip(points, points[1:], strict=False):
        leg = sub(p1, p0)
        d = unit(leg)
        n = normal(d)
        toward = (n[0] * sign, n[1] * sign)
        best = None
        for (a, b), wall in candidates:
            e = sub(b, a)
            if length(e) < 1e-6 or abs(_cross(d, e)) / length(e) > _PARALLEL:
                continue
            offset = (a[0] - p0[0]) * toward[0] + (a[1] - p0[1]) * toward[1]
            if offset < -1e-6:
                continue
            ta = (a[0] - p0[0]) * d[0] + (a[1] - p0[1]) * d[1]
            tb = (b[0] - p0[0]) * d[0] + (b[1] - p0[1]) * d[1]
            overlap = min(max(ta, tb), length(leg)) - max(min(ta, tb), 0.0)
            if overlap < _MIN_OVERLAP * min(length(leg), length(e)):
                continue
            if best is None or offset < best[0]:
                best = (offset, a, b, wall)
        if best is not None and best[3] is not None:
            offset, a, b, wall = best
            mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            z0, z1 = face_z - _WASH_PROBE_M[1], face_z - _WASH_PROBE_M[0]
            if not face_is_gypsum(wall, mid, toward, z0, z1, materials):
                best = None
        if best is None:
            return element_error(_CID, (
                f"shadow-gap run {run.tag} has no gypsum face to wash on its "
                f"{run.emission_side} side: set emission_side toward the washed wall"),
                run.tag)
        if best[0] > reach + 1e-6:
            what = best[3].tag if best[3] is not None else "its soffit's edge"
            return element_error(_CID, (
                f"shadow-gap run {run.tag} sits {best[0] / _IN:.2f}\" from {what}, beyond "
                f"its profile's {reach / _IN:g}\" reach: move the run to the wall"), run.tag)
        lines.append((add(p0, scale(toward, best[0] - half)), d))
    return _join(lines, points)


def _join(lines: list, points: list) -> list:
    """Each leg's moved line, joined at the corners (a straight-on vertex keeps its leg's)."""
    out = [lines[0][0]]
    for (a, da), (b, db) in zip(lines, lines[1:], strict=False):
        turn = _cross(da, db)
        if abs(turn) < 1e-9:
            out.append(b)
            continue
        out.append(add(a, scale(da, _cross(sub(b, a), db) / turn)))
    last, d = lines[-1]
    out.append(add(last, scale(d, length(sub(points[-1], points[-2])))))
    return out


def _cross(a, b) -> float:
    return a[0] * b[1] - a[1] * b[0]


def _cut_ceiling(model: ResolvedModel, host_uid: str, path, half_width: float,
                 face_z: float) -> None:
    """Take the reveal out of every ``ceiling`` solid piece of ``host_uid`` it crosses."""
    slot = LineString(path).buffer(half_width, cap_style=2, join_style=2)
    taken = {solid.uid for solid in model.solids}
    out: list[ResolvedSolid] = []
    for solid in model.solids:
        if (solid.category != "ceiling" or not solid.uid.startswith(host_uid)
                or abs(solid.z0_m - face_z) > _BOARD_TOL_M
                or not Polygon(solid.outline).intersects(slot)):
            out.append(solid)
            continue
        cut = Polygon(solid.outline).difference(slot)
        pieces = [simple for part in getattr(cut, "geoms", (cut,)) if not part.is_empty
                  for simple in split_holes(part)]
        pieces.sort(key=lambda part: part.area, reverse=True)
        for number, piece in enumerate(pieces):
            uid, tag = solid.uid, solid.tag
            if number:
                k = 1
                while f"{solid.uid}-slot{k}" in taken:
                    k += 1
                uid, tag = f"{solid.uid}-slot{k}", f"{solid.tag}-SLOT{k}"
                taken.add(uid)
            ring = tuple((float(x), float(y)) for x, y in piece.exterior.coords[:-1])
            out.append(dataclasses.replace(solid, uid=uid, tag=tag, outline=ring))
    model.solids[:] = out


def drywall_standard(plan: Any) -> tuple[DrywallStandard | None, list[Finding]]:
    """The house's one ``DrywallStandard``, or the generic default where it authors none.

    ``None`` only beside an ``integrity.drywall_standard`` finding (two of them, a bad ref)."""
    found = [el for el in plan.all_elements() if isinstance(el, DrywallStandard)]
    if not found:
        return DEFAULT_DRYWALL_STANDARD, []
    if len(found) > 1:
        tags = ", ".join(sorted(el.tag for el in found))
        return None, [element_error("integrity.drywall_standard",
                                    f"a house declares at most one DrywallStandard; found "
                                    f"{len(found)}: {tags}", found[0].tag)]
    standard = found[0]
    materials = {m.tag for m in plan.library.materials}
    missing = [ref for ref in standard.material_refs() if ref not in materials]
    if missing:
        return None, [element_error("integrity.drywall_standard",
                                    f"drywall standard {standard.tag} names no material "
                                    f"{missing[0]!r}", standard.tag)]
    return standard, []
