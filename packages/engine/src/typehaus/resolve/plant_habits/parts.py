"""Shared pieces of the species shapes (inches, z up)."""

from __future__ import annotations

import math

from typehaus.resolve.plant_models import MeshBuilder, Vec3, _frame


def polar(r: float, a: float, z: float) -> Vec3:
    return (r * math.cos(a), r * math.sin(a), z)


def tangent(a: float) -> Vec3:
    """Horizontal, across a blade that leans out along azimuth ``a``."""
    return (-math.sin(a), math.cos(a), 0.0)


def unit(v: Vec3) -> Vec3:
    length = math.sqrt(sum(c * c for c in v)) or 1.0
    return (v[0] / length, v[1] / length, v[2] / length)


def daisy(mesh: MeshBuilder, centre: Vec3, axis: Vec3, radius: float, *, rays: int,
          cone: float = 0.28, droop: float = 0.0) -> None:
    """Flat rays (``bloom``) round a low cone (``fruit``), facing ``axis``.

    ``cone`` is the disc's radius over the flower's; ``droop`` drops the ray tips by that
    share of ``radius``. Costs ``2 * rays + 4`` triangles.
    """
    n = unit(axis)
    u, v = _frame(n)
    spin = mesh.rng.uniform(0.0, 2.0 * math.pi)
    step = 2.0 * math.pi / rays
    points: list[Vec3] = []
    tris: list[tuple[int, int, int]] = []

    def at(r: float, a: float, h: float) -> Vec3:
        ca, sa = r * math.cos(a), r * math.sin(a)
        return (centre[0] + u[0] * ca + v[0] * sa + n[0] * h,
                centre[1] + u[1] * ca + v[1] * sa + n[1] * h,
                centre[2] + u[2] * ca + v[2] * sa + n[2] * h)

    for k in range(rays):
        a = spin + k * step
        points += [centre, at(radius, a - 0.36 * step, -droop * radius),
                   at(radius, a + 0.36 * step, -droop * radius)]
        tris.append((3 * k, 3 * k + 1, 3 * k + 2))
    mesh.add("bloom", points, tris, two_sided=True)
    r = cone * radius
    disc = [at(r, spin + k * math.pi / 2.0, 0.02 * radius) for k in range(4)]
    mesh.add("fruit", [*disc, at(0.0, 0.0, 0.9 * r)],
             [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
