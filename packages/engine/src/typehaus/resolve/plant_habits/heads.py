"""Flat clusters and daisies (inches, z up)."""

from __future__ import annotations

import math
from collections.abc import Callable

from typehaus.resolve.plant_habits.parts import daisy, polar, tangent, unit
from typehaus.resolve.plant_models import MeshBuilder, Vec3, _frame

_TAU = 2.0 * math.pi
_GOLDEN = math.pi * (3.0 - math.sqrt(5.0))


def _add(p: Vec3, d: Vec3, k: float = 1.0) -> Vec3:
    return (p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k)


def _leaf(mesh: MeshBuilder, base: Vec3, a: float, tilt: float, length: float,
          width: float) -> None:
    along = (math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt))
    mesh.lozenge("foliage", base, along, tangent(a), length, width)


def _dome(mesh: MeshBuilder, radius: float, height: float, sides: int,
          rings: tuple[tuple[float, float], ...], lump: float) -> None:
    """A closed-top foliage cushion from the ground up; ``rings`` are (radius, height) shares."""
    rng = mesh.rng
    points: list[Vec3] = []
    for i, (r, z) in enumerate(rings):
        for s in range(sides):
            a = _TAU * (s + 0.5 * (i % 2)) / sides
            k = 1.0 + rng.uniform(-lump, lump)
            points.append(polar(radius * r * k, a, height * z * k))
    points.append((0.0, 0.0, height))
    tris: list[tuple[int, int, int]] = []
    for i in range(len(rings) - 1):
        for s in range(sides):
            a, b = i * sides + s, i * sides + (s + 1) % sides
            c, d = a + sides, b + sides
            if i % 2:       # the upper ring sits half a step behind this one
                tris += [(a, b, d), (a, d, c)]
            else:
                tris += [(a, b, c), (b, d, c)]
    last = (len(rings) - 1) * sides
    tris += [(last + s, last + (s + 1) % sides, len(points) - 1) for s in range(sides)]
    mesh.add("foliage", points, tris)


# --- swamp milkweed ----------------------------------------------------------------------------
def _umbel(mesh: MeshBuilder, at: Vec3, r: float) -> None:
    """A wide shallow flower head: flat underside, rounded six-sided top (22 triangles)."""
    rng = mesh.rng
    spin = rng.uniform(0.0, _TAU)
    points: list[Vec3] = []
    for share, lift in ((1.0, 0.0), (0.72, 0.45)):
        for i in range(6):
            k = r * share * rng.uniform(0.9, 1.1)
            x, y, z = polar(k, spin + _TAU * i / 6, lift * r)
            points.append((at[0] + x, at[1] + y, at[2] + z))
    points.append(_add(at, (0.0, 0.0, 0.65 * r)))
    tris: list[tuple[int, int, int]] = [(0, i + 1, i) for i in range(1, 5)]
    for i in range(6):
        j = (i + 1) % 6
        tris += [(i, j, 6 + j), (i, 6 + j, 6 + i), (6 + i, 6 + j, 12)]
    mesh.add("bloom", points, tris)


def swamp_milkweed(mesh: MeshBuilder) -> None:
    """Splayed upright stems with paired lance leaves, topped by shallow pink umbels."""
    rng = mesh.rng
    stems = 5
    spin = rng.uniform(0.0, _TAU)
    forked = set(rng.sample(range(stems), 2))
    tallest = rng.randrange(stems)
    for n in range(stems):
        a = spin + _TAU * n / stems + rng.uniform(-0.25, 0.25)
        root = polar(rng.uniform(0.8, 2.2), a, 0.0)
        height = 46.0 if n == tallest else rng.uniform(37.0, 44.0)
        head = polar(rng.uniform(7.5, 9.5), a, height)
        mesh.tube("stem", root, head, 0.55, 0.35, sides=3)

        def along(t: float, root: Vec3 = root, head: Vec3 = head) -> Vec3:
            return tuple(root[i] + (head[i] - root[i]) * t for i in range(3))  # type: ignore

        # Opposite pairs, each a quarter turn from the last.
        turn = rng.uniform(0.0, math.pi)
        for node, t in enumerate((0.06, 0.23, 0.4, 0.57, 0.74)):
            for side in (0.0, math.pi):
                b = turn + node * math.pi / 2.0 + side
                tilt = rng.uniform(0.35, 0.65)
                d = (math.cos(b) * math.cos(tilt), math.sin(b) * math.cos(tilt), math.sin(tilt))
                # Blades twisted half upright, so they show from the side too.
                across = unit(_add(tangent(b), (0.0, 0.0, 0.8)))
                mesh.lozenge("foliage", along(t), d, across, rng.uniform(5.2, 6.0), 2.0)
        _umbel(mesh, head, rng.uniform(2.8, 3.1))
        if n in forked:
            fork = along(0.8)
            b = a + rng.choice((-1.0, 1.0)) * rng.uniform(1.2, 1.8)
            tip = _add(polar(rng.uniform(3.8, 4.6), b, rng.uniform(3.5, 5.5)), fork)
            mesh.tube("stem", fork, tip, 0.3, 0.22, sides=3)
            _umbel(mesh, tip, rng.uniform(2.3, 2.6))


# --- black-eyed Susan --------------------------------------------------------------------------
def black_eyed_susan(mesh: MeshBuilder) -> None:
    """A loose leafy mound with gold daisies held just clear of it on short stems."""
    rng = mesh.rng
    _dome(mesh, 8.5, 13.0, 7, ((0.78, 0.0), (1.0, 0.34), (0.68, 0.76)), 0.14)
    # Leaves shingled over the core, their tips drooping to the ground round the foot.
    spin = rng.uniform(0.0, _TAU)
    for i in range(49):
        up = (i + 0.5) / 49
        a = spin + i * _GOLDEN + rng.uniform(-0.2, 0.2)
        flat = math.sqrt(1.0 - 0.85 * up * up)
        base = polar(8.0 * flat * rng.uniform(0.75, 1.0), a, 0.5 + 12.0 * up)
        tilt = -0.05 + 1.0 * up + rng.uniform(-0.2, 0.3)
        along = (math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt))
        tip = _add(base, along, rng.uniform(5.5, 7.5))
        side = _add(tangent(a + rng.uniform(-0.6, 0.6)), (0.0, 0.0, 0.45))
        mesh.add("foliage", [_add(base, side, -2.2), tip, _add(base, side, 2.2)],
                 [(0, 1, 2)], two_sided=True)
    count = 15
    spin = rng.uniform(0.0, _TAU)
    for i in range(count):
        s = math.sqrt((i + 0.5) / count)        # area-even from the crown out
        a = spin + i * _GOLDEN + rng.uniform(-0.2, 0.2)
        r = 13.0 * s * rng.uniform(0.93, 1.05)
        z = 22.0 - 9.0 * s * s + rng.uniform(-1.6, 1.2)
        head = polar(r, a, z)
        lean = 0.15 + 1.05 * s
        axis = unit((math.cos(a) * lean + rng.uniform(-0.15, 0.15),
                     math.sin(a) * lean + rng.uniform(-0.15, 0.15), 1.0 - 0.35 * s))
        if i % 2 == 0:
            root = polar(r * 0.5, a, 7.0)
            u, _ = _frame(axis)
            mesh.add("stem", [_add(root, u, -0.45), _add(root, u, 0.45), _add(head, axis, -0.2)],
                     [(0, 1, 2)], two_sided=True)
        daisy(mesh, head, axis, rng.uniform(1.8, 2.05), rays=7, cone=0.36, droop=0.22)


# --- Purple Dome aster -------------------------------------------------------------------------
def _starflower(mesh: MeshBuilder, centre: Vec3, axis: Vec3, r: float) -> None:
    """A six-point violet star (two triangles) and a yellow eye: 3 one-sided triangles."""
    u, v = _frame(axis)
    spin = mesh.rng.uniform(0.0, _TAU)

    def at(k: float, a: float, lift: float) -> Vec3:
        ca, sa = k * math.cos(a), k * math.sin(a)
        return tuple(centre[i] + u[i] * ca + v[i] * sa + axis[i] * lift  # type: ignore
                     for i in range(3))

    star = [at(r, spin + k * _TAU / 6, 0.0) for k in (0, 2, 4, 1, 3, 5)]
    mesh.add("bloom", star, [(0, 1, 2), (3, 4, 5)])
    mesh.add("fruit", [at(0.42 * r, spin + 0.5 + k * _TAU / 3, 0.2) for k in range(3)],
             [(0, 1, 2)])


def dome_aster(mesh: MeshBuilder) -> None:
    """A tight half-dome, widest at the ground, shingled over with small violet daisies."""
    rng = mesh.rng
    rx, h, e = 11.6, 16.0, 0.85

    def profile(t: float) -> tuple[float, float]:
        """(radius, height) at angle ``t``: a quarter ellipse, a little flat on top."""
        return rx * math.cos(t), h * math.sin(t) ** e

    rings = tuple((r / rx, z / h) for r, z in map(profile, (0.0, 0.36, 0.76, 1.18)))
    _dome(mesh, rx * 1.03, h * 1.02, 10, rings, 0.03)
    # Cumulative surface area from 2 in up, so the daisies spread evenly.
    low = math.asin((2.0 / h) ** (1.0 / e))
    angles = [low + (math.pi / 2.0 - low) * k / 40 for k in range(41)]
    area = [0.0]
    for t0, t1 in zip(angles, angles[1:], strict=False):
        (r0, z0), (r1, z1) = profile(t0), profile(t1)
        area.append(area[-1] + math.hypot(r1 - r0, z1 - z0) * (r0 + r1))
    count = 104
    spin = rng.uniform(0.0, _TAU)
    for i in range(count):
        want = area[-1] * (i + 0.5) / count
        k = next(k for k in range(1, 41) if area[k] >= want)
        t = angles[k - 1] + (angles[k] - angles[k - 1]) * (
            (want - area[k - 1]) / (area[k] - area[k - 1]))
        a = spin + i * _GOLDEN + rng.uniform(-0.15, 0.15)
        r, z = profile(t)
        lump = 1.02 + 0.03 * math.sin(3.0 * a + spin) + rng.uniform(-0.01, 0.03)
        centre = polar(r * lump, a, z * lump)
        (r0, z0), (r1, z1) = profile(angles[k - 1]), profile(angles[k])
        n = unit(((z1 - z0) * math.cos(a), (z1 - z0) * math.sin(a), r0 - r1))
        axis = unit((n[0] + rng.uniform(-0.2, 0.2), n[1] + rng.uniform(-0.2, 0.2),
                     n[2] + rng.uniform(-0.2, 0.2)))
        _starflower(mesh, centre, axis, rng.uniform(1.7, 2.7))
    # Leaf tips splayed along the ground.
    for i in range(16):
        a = spin + _TAU * i / 16 + rng.uniform(-0.15, 0.15)
        base = polar(rx * 0.93, a, rng.uniform(0.2, 1.5))
        tip = polar(rx + rng.uniform(1.0, 2.0), a, rng.uniform(0.0, 0.8))
        side = _add(tangent(a), (0.0, 0.0, 0.5))
        mesh.add("foliage", [_add(base, side, -1.3), tip, _add(base, side, 1.3)],
                 [(0, 1, 2)], two_sided=True)


BUILDERS: dict[str, Callable[[MeshBuilder], None]] = {
    "swamp-milkweed": swamp_milkweed,
    "black-eyed-susan": black_eyed_susan,
    "dome-aster": dome_aster,
}
