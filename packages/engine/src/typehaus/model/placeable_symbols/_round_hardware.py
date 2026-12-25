"""Smooth closed hardware cylinders shared by viewer, glTF and IFC tessellation."""

import math

from typehaus.model.placeable_symbols._frame import Part
from typehaus.model.placeable_symbols._mesh import mesh_part

ROUND_SEGMENTS = 32
BAR_SEGMENTS = 16


def round_cylinder(center: tuple[float, float, float], radius: float, length: float,
                   *, axis: int, color: str = "brushed-nickel") -> Part:
    """Axis is 0/1/2 for local width/depth/height; caps keep separate flat normals."""
    radial_axes = ((axis + 1) % 3, (axis + 2) % 3)
    positions, normals, triangles = [], [], []
    for sign in (-1, 1):
        for segment in range(ROUND_SEGMENTS):
            angle = math.tau * segment / ROUND_SEGMENTS
            normal = [0.0, 0.0, 0.0]
            normal[radial_axes[0]], normal[radial_axes[1]] = math.cos(angle), math.sin(angle)
            point = [center[i] + radius * normal[i] for i in range(3)]
            point[axis] += sign * length / 2
            positions.append(tuple(point))
            normals.append(tuple(normal))
    for segment in range(ROUND_SEGMENTS):
        following = (segment + 1) % ROUND_SEGMENTS
        a, b = segment, following
        c, d = segment + ROUND_SEGMENTS, following + ROUND_SEGMENTS
        triangles.extend(((a, b, c), (b, d, c)))
    for sign in (-1, 1):
        base = len(positions)
        normal = tuple(float(sign) if i == axis else 0.0 for i in range(3))
        point = list(center)
        point[axis] += sign * length / 2
        positions.append(tuple(point))
        normals.append(normal)
        ring_start = 0 if sign < 0 else ROUND_SEGMENTS
        positions.extend(positions[ring_start:ring_start + ROUND_SEGMENTS])
        normals.extend([normal] * ROUND_SEGMENTS)
        for segment in range(ROUND_SEGMENTS):
            a, b = base + 1 + segment, base + 1 + (segment + 1) % ROUND_SEGMENTS
            triangles.append((base, b, a) if sign < 0 else (base, a, b))
    size = tuple(length if i == axis else 2 * radius for i in range(3))
    return {"center": center, "size": size, "color": color, "points": (), "shape": "mesh",
            "mesh": {"positions": tuple(positions), "normals": tuple(normals),
                     "triangles": tuple(triangles)}}


def round_bar(start: tuple, end: tuple, radius: float, color: str = "metal-black") -> Part:
    """Closed round stock along either a horizontal pull or a projecting stem."""
    direction = tuple(end[i] - start[i] for i in range(3))
    length = sum(value * value for value in direction) ** 0.5
    axis = tuple(value / length for value in direction)
    reference = (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)
    first = (
        axis[1] * reference[2] - axis[2] * reference[1],
        axis[2] * reference[0] - axis[0] * reference[2],
        axis[0] * reference[1] - axis[1] * reference[0],
    )
    norm = sum(value * value for value in first) ** 0.5
    first = tuple(value / norm for value in first)
    second = (
        axis[1] * first[2] - axis[2] * first[1],
        axis[2] * first[0] - axis[0] * first[2],
        axis[0] * first[1] - axis[1] * first[0],
    )
    vertices = [
        tuple(
            center[i]
            + radius
            * (
                first[i] * math.cos(2 * math.pi * n / BAR_SEGMENTS)
                + second[i] * math.sin(2 * math.pi * n / BAR_SEGMENTS)
            )
            for i in range(3)
        )
        for center in (start, end)
        for n in range(BAR_SEGMENTS)
    ]
    vertices.extend((start, end))
    triangles = []
    for n in range(BAR_SEGMENTS):
        following = (n + 1) % BAR_SEGMENTS
        triangles.extend(
            (
                (n, following, following + BAR_SEGMENTS),
                (n, following + BAR_SEGMENTS, n + BAR_SEGMENTS),
                (2 * BAR_SEGMENTS, following, n),
                (2 * BAR_SEGMENTS + 1, n + BAR_SEGMENTS, following + BAR_SEGMENTS),
            )
        )
    return mesh_part(vertices, triangles, color)
