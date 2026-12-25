"""A framing angle nailed member-to-plate: one leaf up a member face, one flat on the sill.

The A35 as a joist-to-sill or block-to-sill tie (C-C-2026 A35 installation "joist to sill"):
the strip's width runs along the face, and its length folds half up the face and half
across the sill top. ``ties._angle_tie`` keeps the upright post-to-beam frame the authored
angles use. Heights come from the sill return under the tie, never from authored values.
A landing's edge angle stands upright instead, in the corner of its joist and rim. A gable
that carries its roof's deck edge takes an angle down each tied stud from the raked plates.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.hardware.catalog import (
    ROLE_GABLE_PLATE_TIE,
    ROLE_LANDING_EDGE_ANGLE,
    ROLE_SILL_TIE,
    ROLE_WALL_TOP_TIE,
)
from typehaus.hardware.connector_dimensions import (
    FRAMING_ANGLES,
    HEAVY_ANGLES,
    STEEL_GAUGE_THICKNESS_IN,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.connector_geometry.mesh import box_mesh, combine_meshes, transform_mesh
from typehaus.resolve.geometry_ir import GMesh

_ALIASES = {"A35Z": "A35", "A35SS": "A35"}


@dataclass(frozen=True)
class PlateAngle:
    width_m: float  # along the face
    leg_m: float  # each leaf, off the heel
    thickness_m: float


def plate_angle_dims(part: str) -> PlateAngle | None:
    name = _ALIASES.get(part.strip().upper(), part.strip().upper())
    if name != "A35":
        return None
    d = FRAMING_ANGLES[name]
    return PlateAngle(d.leaf_width_in * M_PER_IN, d.height_in / 2.0 * M_PER_IN,
                      STEEL_GAUGE_THICKNESS_IN[d.gauge] * M_PER_IN)


def is_plate_angle(joint, part: str) -> bool:
    return joint.role in (ROLE_LANDING_EDGE_ANGLE, ROLE_GABLE_PLATE_TIE) or (
        joint.role in (ROLE_WALL_TOP_TIE, ROLE_SILL_TIE) and plate_angle_dims(part) is not None)


def plate_angle_mesh(dims: PlateAngle, centre, inward, z_m: float) -> GMesh:
    """The L with its heel centred on ``centre`` (on the face, at ``z_m``), flat leaf inward."""
    w, leg, t = (v / M_PER_IN for v in (dims.width_m, dims.leg_m, dims.thickness_m))
    body = combine_meshes(box_mesh((-w / 2, 0.0, 0.0), (w / 2, leg, t)),
                          box_mesh((-w / 2, 0.0, t), (w / 2, t, leg)))
    nx, ny = inward
    return transform_mesh(body, origin_m=(centre[0], centre[1], z_m),
                          x_axis=(ny, -nx, 0.0), y_axis=(nx, ny, 0.0), z_axis=(0.0, 0.0, 1.0))


def footprint(centre, inward, dims):
    """The flat leaf's plan rectangle on the sill."""
    from shapely.geometry import Polygon

    h, (nx, ny) = dims.width_m / 2.0, inward
    heel = (ny, -nx)
    return Polygon([(centre[0] + heel[0] * s + nx * d, centre[1] + heel[1] * s + ny * d)
                    for s, d in ((-h, 0.0), (h, 0.0), (h, dims.leg_m), (-h, dims.leg_m))])


def _returns(index) -> list:
    """``sill_returns``, built once per index."""
    from typehaus.joints.wall_top import sill_returns

    if "_plate_angle_returns" not in index.__dict__:
        index.__dict__["_plate_angle_returns"] = sill_returns(index.model)
    return index.__dict__["_plate_angle_returns"]


def _sill_tie_face(index, joint, floor, dims):
    """``(centre, inward)`` for a joist-end tie: the pack's faces this member owns, in order
    (``sill_tie_pack``); ``#n`` on the joint's member key is the nth."""
    from typehaus.resolve.connector_geometry.sill_tie_pack import sill_pack

    key, _, ply = (joint.carried_member_key or "").partition("#")
    member = index.members.get(key)
    if member is None:
        return None
    ties = sill_pack(member, joint.point, floor, index.model.floors, dims,
                     sills=_returns(index)).ties
    if not ties:
        return None
    tie = ties[min(int(ply or 0), len(ties) - 1)]
    return tie.centre, tie.inward


def plate_angle_body(index, joint) -> GMesh | None:
    """The tie at a wall-top station or a joist end, on its face and the sill top."""
    from typehaus.joints.wall_top import edge_face, sill_top_z

    if joint.role == ROLE_LANDING_EDGE_ANGLE:
        return _edge_angle_body(index, joint)
    if joint.role == ROLE_GABLE_PLATE_TIE:
        return _gable_angle_body(index, joint)
    dims = plate_angle_dims(joint.part)
    wall = index.model.wall(joint.members[0]) if joint.members else None
    floor = index.hosts.get(joint.members[1]) if len(joint.members) > 1 else None
    if dims is None or wall is None or floor is None:
        return None
    if joint.role == ROLE_WALL_TOP_TIE:
        face = edge_face(floor, wall)
        if face is None:
            return None
        placed = (joint.point, face[1])
    else:
        placed = _sill_tie_face(index, joint, floor, dims)
        if placed is None:
            return None
    centre, inward = placed
    top = wall.plate_top_z_m if wall.plate_top_z_m is not None else wall.z1_m
    probe = (centre[0] + inward[0] * dims.leg_m / 2, centre[1] + inward[1] * dims.leg_m / 2)
    z_m = sill_top_z(index.model, probe, top, _returns(index))
    return plate_angle_mesh(dims, centre, inward, joint.z_m if z_m is None else z_m)


def _gable_angle_body(index, joint) -> GMesh | None:
    """The angle hung under the raked plates: its heel across the stud's face, on their line."""
    wall = index.model.wall(joint.members[0])
    plate = next((m for m in wall.members if m.category == "raked_plate"), None)
    dims = FRAMING_ANGLES.get(joint.part.removesuffix("Z"))
    if plate is None or dims is None:
        return None
    w, leg, t = dims.height_in, dims.leaf_width_in, STEEL_GAUGE_THICKNESS_IN[dims.gauge]
    body = combine_meshes(box_mesh((-w / 2, 0.0, 0.0), (w / 2, leg, t)),
                          box_mesh((-w / 2, 0.0, t), (w / 2, t, leg)))
    nx, ny = joint.outward_xy
    off = (plate.p0[0] - joint.point[0]) * -ny + (plate.p0[1] - joint.point[1]) * nx
    return transform_mesh(
        body, origin_m=(joint.point[0] - ny * off, joint.point[1] + nx * off, joint.seat_z_m),
        x_axis=(-ny, nx, 0.0), y_axis=(nx, ny, 0.0), z_axis=(0.0, 0.0, -1.0))


def _edge_angle_body(index, joint) -> GMesh | None:
    """The angle upright in the joist's corner, on the side the rim runs on past: its wide leg
    out along the joist, centred on the rim's depth."""
    from typehaus.resolve.connector_geometry.bases_caps import base_cap_mesh

    rim, body = index.members.get(joint.members[0]), base_cap_mesh(joint.part)
    if rim is None or body is None:
        return None
    out = joint.outward_xy
    middle = [(rim.p0[i] + rim.p1[i]) / 2 - joint.point[i] for i in (0, 1)]
    side = (-out[1], out[0])
    if middle[0] * side[0] + middle[1] * side[1] < 0:
        side = (out[1], -out[0])
    t = STEEL_GAUGE_THICKNESS_IN[HEAVY_ANGLES[joint.part.removesuffix("Z")].gauge] * M_PER_IN
    off = joint.member_width_m / 2 + t
    return transform_mesh(
        body, origin_m=(joint.point[0] + side[0] * off + out[0] * t,
                        joint.point[1] + side[1] * off + out[1] * t, (rim.z0_m + rim.z1_m) / 2),
        x_axis=(0.0, 0.0, 1.0), y_axis=(*out, 0.0), z_axis=(*side, 0.0))
