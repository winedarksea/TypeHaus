"""A solid door leaf cut around its ``LiteRow``: leaf pieces, proud frames and glass."""

from __future__ import annotations

from collections.abc import Callable

from typehaus.model.lite_row import LiteRow
from typehaus.resolve.geometry_door_products import _GLAZED_LEAF_PANE_THICKNESS_M
from typehaus.resolve.geometry_ir import GPart, GPrism

_FRAME_PROUD_M = 0.006  # each face; reads as an applied window frame


def lite_row_leaf_parts(box: Callable[..., GPrism], row: LiteRow, door_width: float,
                        door_bottom: float, leaf_width: float, leaf_bottom: float,
                        leaf_top: float, leaf_thickness: float,
                        leaf_key: str) -> tuple[GPart, GPart]:
    """``box`` is ``_opening_parts``' builder ``(w, h, t, along, mid_elevation)``.

    Frames are part of the leaf so they take its finish (factory colour-matched). The
    glass is keyed ``lite``, not ``glass``: it must not be re-seated as a full glazed leaf.
    """
    width, height, face = row.width.meters, row.height.meters, row.frame_face.meters
    mid = door_bottom + row.center_above_bottom.meters
    low, high = mid - height / 2.0, mid + height / 2.0
    centres = row.offsets_m(door_width)

    def piece(left: float, right: float, z0: float, z1: float, thickness: float) -> GPrism:
        return box(right - left, z1 - z0, thickness, (left + right) / 2.0, (z0 + z1) / 2.0)

    edge = leaf_width / 2.0
    leaf = [piece(-edge, edge, leaf_bottom, low, leaf_thickness),
            piece(-edge, edge, high, leaf_top, leaf_thickness)]
    stiles = [-edge, *(c + side * width / 2.0 for c in centres for side in (-1, 1)), edge]
    leaf += [piece(left, right, low, high, leaf_thickness)
             for left, right in zip(stiles[::2], stiles[1::2], strict=True)]
    frame_thickness = leaf_thickness + 2.0 * _FRAME_PROUD_M
    for c in centres:
        left, right = c - width / 2.0, c + width / 2.0
        leaf += [piece(left, right, low, low + face, frame_thickness),
                 piece(left, right, high - face, high, frame_thickness),
                 piece(left, left + face, low + face, high - face, frame_thickness),
                 piece(right - face, right, low + face, high - face, frame_thickness)]
    glass = tuple(piece(c - width / 2.0 + face, c + width / 2.0 - face, low + face,
                        high - face, _GLAZED_LEAF_PANE_THICKNESS_M) for c in centres)
    return (GPart(key="leaf", material_key=leaf_key, solids=tuple(leaf)),
            GPart(key="lite", material_key="glass", solids=glass))
