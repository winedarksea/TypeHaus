"""Frames for authored tension ties across a joint (catlin's landing, G5 2026-11-23).

* an MSTA flat strap between coplanar wall faces: length along ``axis``, width plumb,
  thickness off the face;
* a DTT2Z pair on one horizontal rod across a wall (Simpson's deck lateral detail): each
  body runs AWAY from the wall along ``axis``, width plumb;
* an LS30 at a post's foot: one leg up the post, one on what it stands on, the heel along
  ``axis``. Its position is the heel's end that is on the right, seen from outside the post.
"""

from __future__ import annotations

from typing import Any

Vec3 = tuple[float, float, float]


def tie_frame(index: Any, part: str, references: Any, point: Any, axis: str | None,
              tangent: tuple[float, float]) -> tuple[Vec3, Vec3, Vec3] | None:
    if axis not in ("x", "y"):
        return None
    if part.startswith("MSTA"):
        return (0.0, 0.0, 1.0), (*tangent, 0.0), (-tangent[1], tangent[0], 0.0)
    if part in ("LS30", "LS30Z") and references:
        post = index.solids.get(references[0])
        if post is None or post.category != "column":
            return None
        normal = (tangent[1], tangent[0])
        xs, ys = zip(*post.outline, strict=False)
        centre = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        out = 1.0 if sum((point[i] - centre[i]) * normal[i] for i in range(2)) > 0 else -1.0
        away = (out * normal[0], out * normal[1], 0.0)
        return (0.0, 0.0, 1.0), away, (-away[1], away[0], 0.0)
    if part == "DTT2Z" and len(references) == 2:
        wall = index.model.wall(references[1])
        if wall is None:
            return None
        xs, ys = zip(*wall.axis, strict=False)
        centre = (sum(xs) / len(xs), sum(ys) / len(ys))
        away = 1.0 if sum((point[i] - centre[i]) * tangent[i] for i in range(2)) > 0 else -1.0
        return (0.0, 0.0, -away), (-tangent[1], tangent[0], 0.0), \
            (away * tangent[0], away * tangent[1], 0.0)
    return None


def framing_face(wall: Any, y_axis: Vec3) -> float | None:
    """The framed layer's outer face (toward the cladding), projected on ``y_axis``.

    An envelope wall's axis runs on a stud face, not its centre; a partition has no cladding,
    so its -y_axis face stands in.
    """
    def project(layer: Any) -> list[float]:
        return [x * y_axis[0] + y * y_axis[1] for x, y in layer.polygon]

    framed = next((layer for layer in wall.layers if layer.framed and layer.polygon), None)
    if framed is None:
        return None
    face = project(framed)
    clad = next((layer for layer in wall.layers if layer.function == "cladding"
                 and layer.polygon), None)
    if clad is not None and sum(project(clad)) / 4 > sum(face) / len(face):
        return max(face)
    return min(face)
