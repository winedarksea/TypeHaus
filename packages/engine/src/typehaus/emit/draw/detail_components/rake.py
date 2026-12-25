"""The rake (a gable wall under the roof's edge): leaders only, over what the cut draws.

The rake metal, the wall head and the raked top plate are all resolved geometry, so the
section already cuts them; this overlay names them from the model (C7-E7). A piece the cut
does not pass through gets no leader. House claims belong to the Transition's sheet notes.
"""

from __future__ import annotations

from typehaus.emit.draw.detail_components.eave import eave_frame
from typehaus.emit.draw.detail_components.eave_labels import (
    Anchor,
    eave_labels,
    member_anchor,
    roof_labels,
)
from typehaus.emit.draw.detail_components.eave_water import catalog_name
from typehaus.emit.draw.detail_components.geometry import layer_intervals
from typehaus.emit.draw.scene import IRNode
from typehaus.emit.draw.typography import TEXT_PT
from typehaus.library.trim._image_ii import IMAGE_II_RESIDENTIAL_RAKE
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry_members import member_solid
from typehaus.resolve.geometry_slice import CutPlane, slice_solid

#: The rake piece's child-key suffix (``roof_image_ii``); ``-rake-foot`` is the eave corner.
_RAKE_LEG = "-image-ii-rake"


def rake(model, wall, crop, direction, station, scale=None) -> list[IRNode]:
    """Name the rake metal and its leg, the closure, the raked plate and the head foam."""
    frame = eave_frame(model, wall, direction, station) if crop is not None else None
    if frame is None:
        return []
    roof, clad_out, junction_z, out_sign, slope = frame
    at = (roof, direction, station, clad_out, junction_z)
    entries = roof_labels(model, roof, clad_out, junction_z, out_sign, slope, climbs=False) + [
        (member_anchor(*at, "drip_edge", _RAKE_LEG),
         f"{catalog_name(IMAGE_II_RESIDENTIAL_RAKE)} at the deck edge"),
        (_rake_leg_foot(roof, direction, station, clad_out, junction_z),
         "rake leg below the wall head"),
    ]
    head = _band_head(model, wall, direction, station, junction_z, "cladding", 2.0)
    if head is not None:
        entries.append((head[0], f"{head[1]} slope-cut at the rake"))
    plate = _wall_member(wall, direction, station, "raked_plate")
    if plate is not None:
        entries.append((plate[0], f"{plate[1]} raked top plate"))
    foam = _band_head(model, wall, direction, station, junction_z, "insulation", 3.0)
    if foam is not None:
        entries.append((foam[0], f"{foam[1]} tight to the deck underside"))
    entries = [(target, text) for target, text in entries
               if target is not None and _in_crop(target, crop)]
    entries.sort(key=lambda entry: -entry[0][1])
    return eave_labels(entries, clad_out, junction_z, out_sign, scale, step_pt=1.5 * TEXT_PT)


def _cut_points(solids, direction: str, station: float) -> list[Anchor]:
    plane = CutPlane(axis=direction, station_m=station)
    points: list[Anchor] = []
    for solid in solids:
        for profile in slice_solid(solid, plane):
            points += [(u / M_PER_IN, z / M_PER_IN) for u, z in profile.outline]
    return points


def _rake_leg_foot(roof, direction, station, clad_out, junction_z) -> Anchor | None:
    """The lowest point of the rake piece the cut passes through: its leg's drip."""
    if roof is None:
        return None
    solids = [member_solid(m) for m in roof.members
              if m.category == "drip_edge" and m.child_key.endswith(_RAKE_LEG)]
    points = [p for p in _cut_points([s for s in solids if s is not None], direction, station)
              if abs(p[0] - clad_out) <= 6.0 and abs(p[1] - junction_z) <= 12.0]
    return min(points, key=lambda p: p[1]) if points else None


def _wall_member(wall, direction, station, category: str) -> tuple[Anchor, str] | None:
    """The centre of the cut ``category`` members, and their section."""
    members = [m for m in getattr(wall, "members", ()) if m.category == category]
    solids = [member_solid(m) for m in members]
    points = _cut_points([s for s in solids if s is not None], direction, station)
    if not points:
        return None
    us = [u for u, _ in points]
    zs = [z for _, z in points]
    return ((min(us) + max(us)) / 2.0, (min(zs) + max(zs)) / 2.0), members[0].profile


def _band_head(model, wall, direction, station, junction_z, function: str,
               drop_in: float) -> tuple[Anchor, str] | None:
    """The wall's outermost ``function`` layer, ``drop_in`` under the roof at the wall,
    and its material's name."""
    bands = [(name, iv) for name, iv in layer_intervals(wall, direction, station).items()
             if iv[2] == function]
    if not bands:
        return None
    from typehaus.emit.draw.schedules.component_words import material_name

    name, (lo, hi, _function) = bands[-1]
    ref = next(la.material_ref for la in wall.layers if la.name == name)
    return ((lo + hi) / 2.0, junction_z - drop_in), material_name(model, ref)


def _in_crop(point, crop) -> bool:
    (cu0, cz0), (cu1, cz1) = crop
    u, z = point[0] * M_PER_IN, point[1] * M_PER_IN
    return min(cu0, cu1) <= u <= max(cu0, cu1) and min(cz0, cz1) <= z <= max(cz0, cz1)
