"""The wall-roof flashings as formed metal: an apron per headwall, steps per sidewall.

``roof_flashing`` counts them, ``takeoff/roofing.py`` bills them and R903.2.1 grades their
legs; this draws them. Each wall leg stands on the sheathing face behind the siding's hem.
An apron's roof leg lies on the roofing down the slope. A sidewall's lapped steps are drawn
as one bent run, its roof leg under the shingles. An unauthored leg draws nothing: the
check is already UNKNOWN there.
"""

from __future__ import annotations

import math
from dataclasses import replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.flashing_solids import flashing_solid
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.model import ResolvedModel

_SHEET_M = 0.019 * M_PER_IN  # R905.2.8.1's minimum
_CLEAR_M = M_PER_IN / 8.0  # an apron rides this far over the roofing, a step this far under


def resolve_wall_roof_flashings(model: ResolvedModel) -> None:
    from typehaus.resolve.roof_vent_paths import roofing_standard

    standard = roofing_standard(model.plan)
    if standard is None or not standard.flashing_material:
        return
    for roof in model.roofs:
        counts = {"headwall": 0, "sidewall": 0}
        for junction in roof.junctions:
            wall = model.wall(junction.wall) if junction.kind in counts else None
            if wall is None:
                continue
            counts[junction.kind] += 1
            head = junction.kind == "headwall"
            mesh = (_apron if head else _steps)(model, standard, roof, wall, junction)
            if mesh is None:
                continue
            name = "apron" if head else "step"
            index = counts[junction.kind]
            model.solids.append(flashing_solid(
                uid=f"{wall.uid}-{name}-{roof.tag}-{index}",
                tag=f"{wall.tag}-{name.upper()}-{roof.tag}-{index}", storey=wall.storey,
                category="flashing", mesh=mesh, material=standard.flashing_material,
                host_ref=wall.tag))


def _face_run(wall, junction):
    """``(low point, high point, direction, outward)`` of the junction on the sheathing face,
    held inside the sheathing's own length; None on an unclad wall."""
    from typehaus.resolve.wall_abutment import _outboard

    found = _outboard(wall)
    if found is None:
        return None
    offset, sign = found
    origin, tangent, normal, _run = wall_frame(wall)

    def station(p) -> float:
        return (p[0] - origin[0]) * tangent[0] + (p[1] - origin[1]) * tangent[1]

    skin = [station(p) for ly in wall.layers for p in ly.polygon]
    s0, s1 = sorted((station(junction.p0), station(junction.p1)))
    s0, s1 = max(s0, min(skin)), min(s1, max(skin))
    if s1 - s0 < M_PER_IN:
        return None
    a, b = ((origin[0] + tangent[0] * s + normal[0] * offset,
             origin[1] + tangent[1] * s + normal[1] * offset) for s in (s0, s1))
    return a, b, tangent, (normal[0] * sign, normal[1] * sign)


def _bent(section, a, b, z, out):
    from typehaus.resolve.cladding_trim.section import folded_section_mesh

    return folded_section_mesh(section, (*a, z), (*out, 0.0), (0.0, 0.0, 1.0),
                               (b[0] - a[0], b[1] - a[1], 0.0), _SHEET_M, back_face=True)


def _apron(model, standard, roof, wall, junction):
    from typehaus.resolve.cladding_trim.roof_line import roofing_top_at

    run = _face_run(wall, junction)
    if run is None or standard.apron_wall_leg is None or standard.apron_roof_leg is None:
        return None
    a, b, _along, out = run
    leg = standard.apron_roof_leg.meters
    # Read the roofing outboard, where it is whole, and carry it back to the face.
    near, far = (roofing_top_at(model, roof, (a[0] + out[0] * d, a[1] + out[1] * d))
                 for d in (leg, 2.0 * leg))
    fall = (near - far) / leg
    reach = leg / math.hypot(1.0, fall)
    return _bent(((0.0, standard.apron_wall_leg.meters), (0.0, 0.0), (reach, -reach * fall)),
                 a, b, near + fall * leg + _CLEAR_M, out)


def _steps(model, standard, roof, wall, junction):
    """Bent level, then sheared up the slope: plumb ends, the leg square to the slope."""
    from typehaus.resolve.cladding_trim.roof_line import roofing_top_at
    from typehaus.resolve.geometry_walls import body_top_at

    run = _face_run(wall, junction)
    if run is None:
        return None
    a, b, along, out = run
    z0, z1 = (roofing_top_at(model, roof, p) for p in (a, b))
    rise = (z1 - z0) / math.dist(a, b)
    leg = standard.step_flashing_leg.meters
    mesh = _bent(((0.0, leg * math.hypot(1.0, rise)), (0.0, 0.0), (leg, 0.0)),
                 a, b, z0 - _CLEAR_M, out)
    return replace(mesh, positions=tuple(
        (x, y, min(z + rise * ((x - a[0]) * along[0] + (y - a[1]) * along[1]),
                   body_top_at(wall, x, y)))
        for x, y, z in mesh.positions))
