"""A bypass set's product view: jambs and head, track, two leaves in their lanes, guide, pulls.

Both leaves are drawn closed, each in its own lane ``lane_pitch / 2`` either side of the
track's centre, lapping ``overlap`` at the middle. ``sliding_door_dimensions`` is the one
source of those plan dimensions: the solids here, the plan symbol and the canvas read it.
The track, guide and pulls carry the set's ``product_ref`` (``PartCatalogRef.name``), so a
picked piece names it in the inspector.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, pi, sin

from typehaus.resolve.door_sizing import CASED_DOOR_DEFAULTS
from typehaus.resolve.geometry_door_products import finish_faces
from typehaus.resolve.geometry_ir import GPart, GSweep, PartCatalogRef
from typehaus.resolve.model_door_products import BypassDoorPlacement

_PULL_EDGE_INSET_M = 0.0508  # pull centre 2" in from the leaf's outer edge (Johnson IN183834)
_PULL_RECESS_M = 0.003  # what of the cup reads proud of the face
_PULL_FACETS = 24
_HARDWARE_KEY = "door_hardware"
# A slider with no hardware set (a glazed one included) draws at a typical set's dimensions.
_TYPICAL_LANE_PITCH_M = 1.6875 * 0.0254
_TYPICAL_OVERLAP_M = 1.0 * 0.0254


@dataclass(frozen=True)
class SlidingDoorDimensions:
    """A sliding pair in plan, metres; normals are off the wall axis along its left normal."""

    finished_width_m: float  # between the jambs
    leaf_width_m: float  # each leaf
    leaf_thickness_m: float
    lane_pitch_m: float
    overlap_m: float
    jamb_thickness_m: float
    centre_normal_m: float  # the track's centre: mid wall depth
    frame_normal_low_m: float
    frame_normal_high_m: float

    def leaves(self, room_sign: float) -> tuple[tuple[float, float], tuple[float, float]]:
        """Each leaf's ``(centre along, centre normal)``: the room-side lane from the -along
        jamb, then the back lane from +along. ``room_sign`` is ``handing``'s swing sign."""
        along = (self.finished_width_m - self.leaf_width_m) / 2.0
        lane = room_sign * self.lane_pitch_m / 2.0
        return ((-along, self.centre_normal_m + lane), (along, self.centre_normal_m - lane))


def sliding_door_dimensions(opening, wall) -> SlidingDoorDimensions:
    """The pair's plan dimensions: its resolved bypass set's, else typical ones."""
    faces = finish_faces(wall) or (-wall.thickness_m / 2.0, wall.thickness_m / 2.0)
    doorway = getattr(opening, "doorway", None)
    if doorway is not None and doorway.exterior_placement:
        placement = doorway.exterior_placement
        faces = (min(placement.frame_inner_m, placement.frame_outer_m),
                 max(placement.frame_inner_m, placement.frame_outer_m))
    centre = (faces[0] + faces[1]) / 2.0
    placed = opening.bypass_door
    if placed is not None:
        return SlidingDoorDimensions(
            placed.finished_width_m, placed.leaf_width_m, placed.leaf_thickness_m,
            placed.lane_pitch_m, placed.overlap_m, placed.jamb_allowance_m, centre, *faces)
    jamb = (opening.sizing.jamb_allowance_m if opening.sizing is not None
            else CASED_DOOR_DEFAULTS.jamb_allowance_m)
    finished = opening.width_m - 2.0 * jamb
    thickness = opening.leaf_thickness_m or CASED_DOOR_DEFAULTS.leaf_thickness_m
    return SlidingDoorDimensions(
        finished, (finished + _TYPICAL_OVERLAP_M) / 2.0, thickness,
        max(_TYPICAL_LANE_PITCH_M, thickness), _TYPICAL_OVERLAP_M, jamb, centre, *faces)


def bypass_door_parts(box, frame, placement: BypassDoorPlacement, plan: SlidingDoorDimensions,
                      room_sign: float, head_z: float, frame_key: str,
                      leaf_key: str) -> tuple[GPart, ...]:
    """``box`` is ``_opening_parts``' box builder; ``frame`` ``(x, y, ux, uy, nx, ny)`` the
    opening centre and wall axes; ``plan`` the pair's plan dimensions; ``room_sign`` the
    pull side."""
    p = placement
    a = plan.jamb_thickness_m
    floor = p.finished_floor_z_m
    centre = plan.centre_normal_m
    depth = plan.frame_normal_high_m - plan.frame_normal_low_m
    half = plan.finished_width_m / 2.0
    jamb_h = head_z - floor
    under_head = head_z - a
    parts = [GPart(key="frame", material_key=frame_key, solids=(
        box(a, jamb_h, depth, -half - a / 2.0, floor + jamb_h / 2.0, centre),
        box(a, jamb_h, depth, half + a / 2.0, floor + jamb_h / 2.0, centre),
        box(plan.finished_width_m + 2 * a, a, depth, 0.0, head_z - a / 2.0, centre)))]
    catalog = PartCatalogRef(role="bypass", name=p.product_ref)
    parts.append(GPart(key="bypass_track", material_key=_HARDWARE_KEY, catalog=catalog, solids=(
        box(plan.finished_width_m, p.track_height_m, p.track_width_m, 0.0,
            under_head - p.track_height_m / 2.0, centre),)))
    bottom = floor + p.floor_clearance_m
    leaves = plan.leaves(room_sign)
    parts.append(GPart(key="leaf", material_key=leaf_key, solids=tuple(
        box(plan.leaf_width_m, p.leaf_height_m, plan.leaf_thickness_m, along,
            bottom + p.leaf_height_m / 2.0, lane)
        for along, lane in leaves)))
    gw, gd, gh = p.guide_size_m
    parts.append(GPart(key="bypass_guide", material_key=_HARDWARE_KEY, catalog=catalog,
                       solids=(box(gw, gh, gd, 0.0, floor + gh / 2.0, centre),)))
    pulls = []
    for edge, (_along, lane) in zip((-half, half), leaves, strict=True):
        along = edge - (1 if edge > 0 else -1) * _PULL_EDGE_INSET_M
        face = lane + room_sign * plan.leaf_thickness_m / 2.0
        pulls.append(_disc(frame, along, bottom + p.pull_height_m, face, room_sign,
                           p.pull_diameter_m / 2.0))
    parts.append(GPart(key="bypass_pull", material_key=_HARDWARE_KEY, catalog=catalog,
                       solids=tuple(pulls)))
    return tuple(parts)


def _disc(frame, along: float, z: float, face: float, side: float, radius: float) -> GSweep:
    """A cup pull's rim: a disc on the leaf face, swept ``_PULL_RECESS_M`` out of it."""
    x, y, ux, uy, nx, ny = frame
    ring = [(radius * cos(2 * pi * i / _PULL_FACETS), radius * sin(2 * pi * i / _PULL_FACETS))
            for i in range(_PULL_FACETS)]
    if side > 0:  # (tangent, up) faces -normal; reverse for an outward sweep
        ring.reverse()
    profile = tuple((x + ux * (along + s) + nx * face, y + uy * (along + s) + ny * face, z + h)
                    for s, h in ring)
    return GSweep(profile, (nx * side * _PULL_RECESS_M, ny * side * _PULL_RECESS_M, 0.0))
