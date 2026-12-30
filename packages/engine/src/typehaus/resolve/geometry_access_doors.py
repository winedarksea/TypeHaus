"""A flanged access door (``DoorType.access_frame``): frame, flush leaf and latch."""

from __future__ import annotations

from typehaus.model.access_door import AccessDoorFrame
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_door_products import handing
from typehaus.resolve.geometry_ir import GPart

_PROUD_M = 0.003        # frame face off the drywall
_LEAF_M = 0.0016        # 16 ga sheet
_GAP_M = 0.0016         # leaf to frame, all round
_LATCH_M = 0.019        # screwdriver latch head
_LATCH_INSET_M = 0.04   # latch centre in from the leaf's latch edge


def face_envelope(wall, opening, face_normal: tuple[float, float]
                  ) -> tuple[float, float, float]:
    """``(half width, z0, z1)`` an opening takes out of the wall face whose outward normal is
    ``face_normal``: the RO, or an access door's flange on its swing face."""
    half, z0 = opening.width_m / 2.0, wall.base_ref_z_m + opening.sill_m
    z1 = z0 + opening.height_m
    frame = getattr(opening, "access_frame", None)
    if frame is not None:
        _origin, _tangent, (nx, ny), _length = wall_frame(wall)
        if (face_normal[0] * nx + face_normal[1] * ny) * handing(opening)[1] > 0:
            lap = (frame.overall.height.meters - opening.height_m) / 2.0
            half, z0, z1 = frame.overall.width.meters / 2.0, z0 - lap, z1 + lap
    return half, z0, z1


def access_door_parts(box, frame: AccessDoorFrame, faces: tuple[float, float],
                      swing_sign: float, hinge_sign: float, mid_z: float) -> tuple[GPart, ...]:
    """``mid_z`` is the RO's mid-height; the frame centres on the RO and sits on the swing face."""
    face = faces[1] if swing_sign > 0 else faces[0]
    normal = face + swing_sign * _PROUD_M / 2.0
    width, height = frame.overall.width.meters, frame.overall.height.meters
    flange = frame.flange_width.meters
    inner_w, inner_h = width - 2 * flange, height - 2 * flange
    bands = [box(flange, height, _PROUD_M, side * (width - flange) / 2, mid_z, normal)
             for side in (-1, 1)]
    bands += [box(inner_w, flange, _PROUD_M, 0.0, mid_z + side * (height - flange) / 2, normal)
              for side in (-1, 1)]
    leaf_w, leaf_h = inner_w - 2 * _GAP_M, inner_h - 2 * _GAP_M
    leaf = box(leaf_w, leaf_h, _LEAF_M, 0.0, mid_z, face + swing_sign * _LEAF_M / 2.0)
    latch = box(_LATCH_M, _LATCH_M, _PROUD_M, -hinge_sign * (leaf_w / 2 - _LATCH_INSET_M),
                mid_z, face + swing_sign * (_LEAF_M + _PROUD_M / 2.0))
    return (GPart(key="frame", material_key="door_leaf", solids=tuple(bands)),
            GPart(key="leaf", material_key="door_leaf", solids=(leaf,)),
            GPart(key="latch", material_key="door_hardware", solids=(latch,)))
