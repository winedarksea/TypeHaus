"""Red-stem dogwood and low chokeberry (inches, z up)."""

from __future__ import annotations

import math
from collections.abc import Callable

from typehaus.resolve.plant_habits.parts import polar, tangent, unit
from typehaus.resolve.plant_models import MeshBuilder, Vec3

_TAU = 2.0 * math.pi
_GOLDEN = 2.39996


def _lerp(a: Vec3, b: Vec3, t: float) -> Vec3:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _leaf(mesh: MeshBuilder, base: Vec3, along: Vec3, length: float, width: float) -> None:
    """A leaf lying as flat as its direction allows, so it shows from above and beside."""
    along = unit(along)
    side = unit((-along[1], along[0], 0.0))
    roll = mesh.rng.uniform(-1.3, 1.3)
    up = unit((-along[2] * along[0], -along[2] * along[1], along[0] ** 2 + along[1] ** 2))
    across = unit((side[0] * math.cos(roll) + up[0] * math.sin(roll),
                   side[1] * math.cos(roll) + up[1] * math.sin(roll),
                   up[2] * math.sin(roll)))
    # A pointed oval (3 triangles): (fraction along, share of width across).
    outline = ((0.0, 0.0), (0.28, 0.48), (0.74, 0.4), (1.0, 0.0), (0.5, -0.52))
    points = [tuple(base[c] + along[c] * length * f + across[c] * width * w for c in range(3))
              for f, w in outline]
    mesh.add("foliage", points, [(0, 1, 4), (1, 2, 4), (2, 3, 4)], two_sided=True)


def _cluster(mesh: MeshBuilder, centre: Vec3, radius: float) -> None:
    """A flat-topped flower head: a ragged, nearly level six-sided cap (6 triangles)."""
    spin = mesh.rng.uniform(0.0, _TAU)
    x, y, z = centre
    ring = [polar(radius * (1.0 if k % 2 else 0.8), spin + k * _TAU / 6.0, 0.0) for k in range(6)]
    points = [(x, y, z + 0.22 * radius)] + [(x + px, y + py, z) for px, py, _ in ring]
    mesh.add("bloom", points, [(0, 1 + k, 1 + (k + 1) % 6) for k in range(6)])


def _fruit(mesh: MeshBuilder, c: Vec3, r: float) -> None:
    """A tetrahedron berry: half an octahedron's triangles."""
    a = mesh.rng.uniform(0.0, _TAU)                       # turned, or it reads as a square
    points = [(c[0] + r * math.cos(a + k * _TAU / 3.0), c[1] + r * math.sin(a + k * _TAU / 3.0),
               c[2] - 0.35 * r) for k in range(3)]
    points.append((c[0], c[1], c[2] + r))
    mesh.add("fruit", points, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)])


def redtwig_dogwood(mesh: MeshBuilder) -> None:
    """A vase of bare-footed red canes under an open head of oval leaves."""
    rng = mesh.rng
    count = 12
    canes: list[tuple[Vec3, Vec3, Vec3, float]] = []
    spin = rng.uniform(0.0, _TAU)
    for n in range(count):
        a = spin + n * _GOLDEN + rng.uniform(-0.2, 0.2)
        out = math.sqrt((n + 0.6) / count)                  # inner canes upright and tall
        reach = 4.0 + 15.0 * out * rng.uniform(0.9, 1.08)
        tall = 46.0 - 13.0 * out * out + rng.uniform(-3.0, 1.5)
        foot = polar(rng.uniform(0.8, 4.0), a + rng.uniform(-0.3, 0.3), 0.0)
        knee = polar(reach * 0.52, a + rng.uniform(-0.12, 0.12), tall * 0.55)
        tip = polar(reach, a + rng.uniform(-0.15, 0.15), tall)
        mesh.tube("stem", foot, knee, 0.55, 0.42, sides=3)
        mesh.tube("stem", knee, tip, 0.42, 0.22, sides=3)
        canes.append((foot, knee, tip, a))

    for n in rng.sample(range(count), 4):                   # forked near the top
        _, knee, tip, a = canes[n]
        start = _lerp(knee, tip, rng.uniform(0.2, 0.45))
        turn = a + rng.choice((-1.0, 1.0)) * rng.uniform(0.7, 1.4)
        end = (start[0] + 6.0 * math.cos(turn), start[1] + 6.0 * math.sin(turn),
               min(start[2] + rng.uniform(9.0, 12.0), 45.0))
        mesh.tube("stem", start, end, 0.34, 0.2, sides=3)
        canes.append((start, _lerp(start, end, 0.5), end, turn))

    # Leaves from about 40% of the height up; the canes below stay bare and red.
    def leaf_at(node: Vec3, b: float) -> None:
        along = (math.cos(b), math.sin(b), rng.uniform(-0.15, 0.65))
        length = rng.uniform(7.6, 9.4)
        _leaf(mesh, node, along, length, length * 0.62)

    for i, (foot, knee, tip, a) in enumerate(canes):
        if i >= count:                                       # a fork's own leaf
            leaf_at(tip, a + rng.uniform(-0.8, 0.8))
            continue
        for j, t in enumerate((0.1, 0.52, 0.93)):
            leaf_at(_lerp(knee, tip, t), a + j * 2.2 + rng.uniform(-0.6, 0.6))
        if i >= count - 10:                                   # outer canes: the low skirt
            leaf_at(_lerp(foot, knee, rng.uniform(0.74, 0.88)), a + rng.uniform(-0.9, 0.9))

    top = sorted(canes, key=lambda c: -c[2][2])
    for _, _, tip, _ in rng.sample(top[:10], 5):
        _cluster(mesh, (tip[0], tip[1], tip[2] + 0.2), rng.uniform(3.7, 4.3))


def _mound_body(mesh: MeshBuilder) -> list[tuple[Vec3, Vec3, Vec3]]:
    """A lumpy half-dome, widest at the ground (70 triangles); returns its faces."""
    rng = mesh.rng
    sides = 10
    points: list[Vec3] = []
    # Radius and height of each ring: round-shouldered, a touch fuller above the foot.
    for level, (radius, z) in enumerate(((13.0, 0.0), (13.8, 7.0), (11.8, 14.5), (7.4, 20.0))):
        for k in range(sides):
            lump = rng.uniform(0.94, 1.06)
            a = (k + 0.5 * (level % 2)) * _TAU / sides
            points.append(polar(radius * lump, a, z * lump))
    points.append((0.0, 0.0, 22.8))
    tris: list[tuple[int, int, int]] = []
    for level in range(3):
        for k in range(sides):
            i, j = level * sides + k, level * sides + (k + 1) % sides
            if level % 2:
                tris += [(i, j, j + sides), (i, j + sides, i + sides)]
            else:
                tris += [(i, j, i + sides), (j, j + sides, i + sides)]
    tris += [(3 * sides + k, 3 * sides + (k + 1) % sides, 4 * sides) for k in range(sides)]
    mesh.add("foliage", points, tris)
    return [(points[i], points[j], points[k]) for i, j, k in tris]


def _on_faces(mesh: MeshBuilder, faces: list[tuple[Vec3, Vec3, Vec3]],
              count: int) -> list[tuple[Vec3, Vec3]]:
    """``count`` points and normals on ``faces``, spread evenly by area."""
    normals = []
    for a, b, c in faces:
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        normals.append((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
                        u[0] * v[1] - u[1] * v[0]))
    areas = [math.sqrt(sum(q * q for q in n)) for n in normals]
    step, at, done, out = sum(areas) / count, mesh.rng.random(), 0.0, []
    for face, n, area in zip(faces, normals, areas, strict=True):
        done += area
        while len(out) < count and (len(out) + at) * step < done:
            s, t = math.sqrt(mesh.rng.random()), mesh.rng.random()
            w = (1.0 - s, s * (1.0 - t), s * t)
            p = tuple(sum(w[v] * face[v][c] for v in range(3)) for c in range(3))
            out.append((p, unit(n)))
    return out


def mound_chokeberry(mesh: MeshBuilder) -> None:
    """A dense low mound, leafy to the ground, with white flower heads and black berries."""
    rng = mesh.rng
    faces = _mound_body(mesh)

    # One-triangle leaves, stalk end on the body, broad end standing 1.5-2.8" proud.
    for p, n in _on_faces(mesh, faces, 167):
        side = unit((-n[1], n[0], 0.0)) if abs(n[2]) < 0.99 else (1.0, 0.0, 0.0)
        up = (n[1] * side[2] - n[2] * side[1], n[2] * side[0] - n[0] * side[2],
              n[0] * side[1] - n[1] * side[0])
        turn = rng.uniform(-math.pi, math.pi)
        length = rng.uniform(4.6, 6.2)
        rise = min(rng.uniform(1.5, 2.8) / length * (0.6 if n[2] > 0.8 else 1.0), 0.7)
        flat = math.sqrt(1.0 - rise * rise)
        along = tuple(flat * (math.cos(turn) * up[c] + math.sin(turn) * side[c]) + rise * n[c]
                      for c in range(3))
        across = unit((n[1] * along[2] - n[2] * along[1], n[2] * along[0] - n[0] * along[2],
                       n[0] * along[1] - n[1] * along[0]))
        half = length * 0.34
        end = [p[c] + along[c] * length for c in range(3)]   # broad end out: less spiky
        points = [p, tuple(end[c] + across[c] * half for c in range(3)),
                  tuple(end[c] - across[c] * half for c in range(3))]
        mesh.add("foliage", [(x, y, max(z, 0.0)) for x, y, z in points], [(0, 1, 2)],
                 two_sided=True)

    spin = rng.uniform(0.0, _TAU)

    def surface(a: float, level: int) -> tuple[Vec3, Vec3]:
        """The body point nearest azimuth ``a`` in ring band ``level`` (0 low .. 3 cap)."""
        band = faces[level * 20:level * 20 + (20 if level < 3 else 10)]
        mids = [tuple(sum(f[v][c] for v in range(3)) / 3.0 for c in range(3)) for f in band]
        k = max(range(len(band)), key=lambda i: math.cos(math.atan2(mids[i][1], mids[i][0]) - a))
        p = mids[k]
        return p, unit((p[0], p[1], p[2] * 0.45))

    for i, level in enumerate((3, 2, 1, 2)):                 # flower heads, upper dome
        p, n = surface(spin + i * _GOLDEN, level)
        _cluster(mesh, (p[0] + 1.8 * n[0], p[1] + 1.8 * n[1], p[2] + 1.8 * n[2] + 0.6), 3.0)

    for i in range(6):                                       # berry bunches, flanks
        a = spin + 1.2 + i * _TAU / 6.0 + rng.uniform(-0.2, 0.2)
        p, n = surface(a, i % 2 if i != 4 else 2)
        side = tangent(a)
        for dx, dz in ((-1.2, 0.5), (1.2, 0.3), (0.0, -1.3)):
            _fruit(mesh, (p[0] + 1.8 * n[0] + side[0] * dx, p[1] + 1.8 * n[1] + side[1] * dx,
                          p[2] + 1.8 * n[2] + dz), 1.9)


BUILDERS: dict[str, Callable[[MeshBuilder], None]] = {
    "redtwig-dogwood": redtwig_dogwood,
    "mound-chokeberry": mound_chokeberry,
}
