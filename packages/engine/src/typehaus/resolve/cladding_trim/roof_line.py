"""The receiver where a lower roof meets a sided wall (``TrimCondition.ROOF_LINE``).

Lap siding stops short of the roofing in a J-channel held off it (CertainTeed CTS205: at
least 1/2"; the house standard is 1", so a reroof does not bury it). The step flashing
under it stays the roof's. A face is met where the roofing's top surface, just outboard of
the siding, lies inside a roof footprint and between the face's bottom and top; the run is
split where the roof's slope along it changes (a gable end abutting the wall).
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import Point, Polygon

from typehaus.library.trim.catalog import trim_profiles
from typehaus.model.cladding_trim import TrimCondition
from typehaus.quantities import M_PER_IN
from typehaus.resolve.cladding_trim.runs import (
    _emit,
    _pieces,
    _section_m,
    add_vertical_run,
    hem_depth,
    kit_faces,
)
from typehaus.resolve.cladding_trim.section import folded_section_mesh
from typehaus.resolve.metal_skin_profiles import SHEET_24_GA_M
from typehaus.resolve.roof_edge_geometry import roof_slope
from typehaus.resolve.roof_geometry import roof_height_at
from typehaus.resolve.roof_layer_setbacks import above_structure_layers
from typehaus.resolve.roof_planes import on_planes

ROOF_LINE_CLEARANCE_IN = 1.0  # house standard over CTS205's 1/2" minimum
_STEP_M = 2 * M_PER_IN
_REACH_M = 2 * M_PER_IN  # sample this far outboard of the siding's face


def roofing_top_at(model, roof, point) -> float:
    """The roofing's top surface over a plan point: deck plane + the stack above it, plumb."""
    assembly = model.plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    stack = sum(layer.thickness.meters for layer in above_structure_layers(assembly))
    return roof_height_at(roof, point) + stack * math.hypot(1.0, roof_slope(roof))


def _face_top_at(face, station: float) -> float:
    """The face's top at an along station: a ``ToRoof`` wall's raked top, else ``z1``."""
    wall = face.wall
    z0, z1 = getattr(wall, "top_z0_m", None), getattr(wall, "top_z1_m", None)
    if z0 is None or z1 is None:
        return face.z1
    (ax, ay), (bx, by) = wall.axis
    s0 = ax * face.d[0] + ay * face.d[1]
    s1 = bx * face.d[0] + by * face.d[1]
    t = 0.0 if abs(s1 - s0) < 1e-9 else (station - s0) / (s1 - s0)
    return min(face.z1, z0 + (z1 - z0) * min(max(t, 0.0), 1.0))


def roof_line_spans(model, face, roof):
    """[(s0, z0, s1, z1)] stations and roofing tops where ``roof`` meets ``face``."""
    footprint = Polygon(roof.footprint)
    reach = face.layer.thickness_m + _REACH_M
    count = max(1, int((face.hi - face.lo) / _STEP_M))
    # A piece cut to the roofing (``wall_abutment``) is exactly the stretch the J runs.
    margin = -(ROOF_LINE_CLEARANCE_IN + 0.1) * M_PER_IN if face.on_roof() else _STEP_M
    samples = []
    for i in range(count + 1):
        s = face.lo + (face.hi - face.lo) * i / count
        x, y = face.xy(s, reach)
        # The higher of the roofing at the face and outboard of it: a roof falling away
        # from the wall (a dormer's front) is highest at the wall.
        top = max(roofing_top_at(model, roof, face.xy(s, depth))
                  for depth in (reach, face.layer.thickness_m, 0.0, hem_depth(face)))
        # The wall must stand above the roofing here: a raked gable top stops under its rake.
        inside = (footprint.contains(Point(x, y)) and on_planes(roof, (x, y))
                  and face.z0 + margin < top < _face_top_at(face, s) - margin)
        samples.append((s, top) if inside else None)
    spans, run = [], []
    for sample in [*samples, None]:
        if sample is not None and len(run) >= 2:
            slope = (run[-1][1] - run[-2][1]) / (run[-1][0] - run[-2][0])
            if abs((sample[1] - run[-1][1]) / (sample[0] - run[-1][0]) - slope) > 1e-3:
                spans.append(run)
                run = [run[-1]]
        if sample is None:
            if len(run) >= 2:
                spans.append(run)
            run = []
        else:
            run.append(sample)
    return [(r[0][0], r[0][1], r[-1][0], r[-1][1]) for r in spans]


def resolve_roof_line_trim(model) -> None:
    """Lay the kit's J over every roof line a sided face meets."""
    clearance = ROOF_LINE_CLEARANCE_IN * M_PER_IN
    laid: dict[tuple[str, str], int] = {}  # a cut face is several pieces of one wall
    for face, key in list(kit_faces(model, TrimCondition.ROOF_LINE)):
        profile, depth = trim_profiles(model.plan)[key], hem_depth(face)
        section = _section_m(profile)
        for roof in model.roofs:
            for s0, z0, s1, z1 in roof_line_spans(model, face, roof):
                n = laid[(face.wall.tag, roof.tag)] = laid.get((face.wall.tag, roof.tag), 0) + 1
                length = math.hypot(s1 - s0, z1 - z0)
                rise = (z1 - z0) / (s1 - s0)
                # The section's up axis stands square to a sloped run, in the wall plane.
                norm = math.hypot(1.0, rise)
                up = (-face.d[0] * rise / norm, -face.d[1] * rise / norm, 1.0 / norm)
                tag = f"{face.wall.tag}-ROOF-LINE-{roof.tag}-{n}"
                for index, (start, end, stock) in enumerate(_pieces(profile, length)):
                    a, b = start / length * (s1 - s0), end / length * (s1 - s0)
                    x, y = face.xy(s0 + a, depth)
                    mesh = folded_section_mesh(
                        section, (x, y, z0 + a * rise + clearance), (*face.n, 0.0), up,
                        (face.d[0] * (b - a), face.d[1] * (b - a), (b - a) * rise),
                        SHEET_24_GA_M)
                    mesh = _plumb_ends(mesh, face.d, s0, s1, rise)
                    _emit(model, face, profile, key, tag, roof.tag, index, mesh, end - start,
                          stock)
    _resolve_abutment_ends(model)


def _plumb_ends(mesh, d, s0: float, s1: float, rise: float):
    """The run's square cut trimmed plumb: what overshoots a station end slides back along
    the slope, so a J's nose never passes the corner it dies at."""
    def trim(p):
        s = p[0] * d[0] + p[1] * d[1]
        back = min(max(s, s0), s1) - s
        return (p[0] + d[0] * back, p[1] + d[1] * back, p[2] + rise * back)

    return replace(mesh, positions=tuple(trim(p) for p in mesh.positions))


def _resolve_abutment_ends(model) -> None:
    """A plumb J where the siding stops against an attached building's wall, up to its roof."""
    from typehaus.resolve.wall_abutment import CUT_NAME

    for record in model.wall_abutments:
        roof = next(r for r in model.roofs if r.tag == record.roof)
        for face, key in list(kit_faces(model, TrimCondition.ROOF_LINE)):
            if face.wall.tag != record.wall or f"-{CUT_NAME}-" not in face.layer.name \
                    or face.layer.bottom_plane is not None:
                continue
            origin = sum(p * c for p, c in zip(face.wall.axis[0], face.d, strict=True))
            for side, end, stop, inward in (("LO", face.hi, record.s0, -1.0),
                                            ("HI", face.lo, record.s1, 1.0)):
                if abs(end - origin - stop) > M_PER_IN:
                    continue
                top = min(face.z1, roofing_top_at(model, roof, face.xy(end)))
                if top - face.z0 > _STEP_M:
                    add_vertical_run(model, face, trim_profiles(model.plan)[key], key,
                                     f"{face.wall.tag}-ABUT-END-{side}", end, face.z0, top,
                                     inward, depth=hem_depth(face), host_ref=roof.tag)
