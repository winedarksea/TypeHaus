"""Upright switchgrass and three sedges (inches, z up)."""

from __future__ import annotations

import math
from collections.abc import Callable

from typehaus.resolve.plant_habits.parts import polar, tangent
from typehaus.resolve.plant_models import MeshBuilder, Vec3

TAU = 2.0 * math.pi
GOLDEN = 2.39996  # spreads azimuths so no side is left bare


def _blade(mesh: MeshBuilder, a: float, rz: list[tuple[float, float]], width: float,
           role: str = "foliage", twist: float = 0.0) -> None:
    """A ribbon through ``(r, z)`` stations on azimuth ``a``, closing to a point."""
    spine = [polar(r, a, z) for r, z in rz]
    last = len(rz) - 1
    widths = [width * (1.0 - 0.6 * (k / last) ** 2) if k < last else 0.0 for k in range(last + 1)]
    mesh.strip(role, spine, widths, tangent(a + twist))


def _bead(mesh: MeshBuilder, role: str, top: Vec3, bottom: Vec3, r: float) -> None:
    """A closed three-sided spindle: an oval seed head seen from any side (6 triangles)."""
    mx, my, mz = (0.5 * (p + q) for p, q in zip(top, bottom, strict=True))
    spin = mesh.rng.uniform(0.0, TAU)
    ring = [(mx + r * math.cos(spin + k * TAU / 3), my + r * math.sin(spin + k * TAU / 3), mz)
            for k in range(3)]
    tris = [(k, (k + 1) % 3, 3) for k in range(3)] + [((k + 1) % 3, k, 4) for k in range(3)]
    mesh.add(role, [*ring, top, bottom], tris)


def northwind_switchgrass(mesh: MeshBuilder) -> None:
    """A stiff narrow column of blades under an airy haze of golden wisps."""
    rng = mesh.rng
    spin = rng.uniform(0.0, TAU)
    for n in range(17):
        a = spin + n * GOLDEN
        root = rng.uniform(0.5, 4.5)
        flare = rng.uniform(1.0, 4.5)
        tall = rng.uniform(32.0, 46.0)
        _blade(mesh, a, [(root, 0.0), (root + 0.3 * flare, 0.4 * tall),
                         (root + 0.6 * flare, 0.75 * tall), (root + flare, tall)],
               rng.uniform(1.3, 1.8), twist=rng.uniform(-1.0, 1.0))
    spin = rng.uniform(0.0, TAU)
    for n in range(10):
        a = spin + n * GOLDEN
        out = 2.0 + 10.0 * math.sqrt((n + 0.5) / 10.0) + rng.uniform(-0.8, 0.8)
        if n == 9:  # the one tip at full spread
            out = 17.5
        top = 60.0 if n == 0 else rng.uniform(56.0, 60.0) - 0.6 * out
        neck = polar(0.6 * out, a, top - 14.0)
        _blade(mesh, a, [(0.2 * out, 0.0), (0.6 * out, top - 14.0), (out, top)], 0.45,
               role="stem", twist=rng.uniform(-1.2, 1.2))
        tip = polar(out, a, top)
        # Upright thin spikelets in a loose cone round the upper culm.
        for k in range(8):
            t = k / 7.0
            c = [neck[i] + (tip[i] - neck[i]) * (0.1 + 0.9 * t) for i in range(3)]
            b = k * GOLDEN + a
            reach = (1.0 - t) * 2.4 + 0.3
            p = (c[0] + reach * math.cos(b), c[1] + reach * math.sin(b),
                 c[2] + rng.uniform(3.0, 4.2))
            half = 0.48
            mesh.add("bloom", [(c[0], c[1], c[2]),
                               (p[0] - half * math.sin(b), p[1] + half * math.cos(b), p[2]),
                               (p[0] + half * math.sin(b), p[1] - half * math.cos(b),
                                p[2] + 0.5)],
                     [(0, 1, 2)], two_sided=True)


def oval_sedge(mesh: MeshBuilder) -> None:
    """A low fine tuft, with straight stalks each holding a knot of tan oval heads."""
    rng = mesh.rng
    spin = rng.uniform(0.0, TAU)
    for n in range(22):
        a = spin + n * GOLDEN
        root = rng.uniform(0.2, 1.8)
        out = rng.uniform(3.5, 7.0)
        tall = rng.uniform(9.0, 15.0)
        _blade(mesh, a, [(root, 0.0), (root + 0.45 * out, tall), (root + out, 0.75 * tall)],
               rng.uniform(0.6, 0.8))
    spin = rng.uniform(0.0, TAU)
    for n in range(5):
        a = spin + n * GOLDEN
        out = rng.uniform(1.0, 2.0) + 0.8 * n
        top = 23.0 - rng.uniform(0.0, 1.0) - 1.4 * n
        _blade(mesh, a, [(0.3, 0.0), (out, top - 1.0)], 0.6, role="stem")
        # Three heads packed up the tip, the signature knot.
        for k, (off, rise) in enumerate(((0.65, -2.4), (-0.6, -1.3), (0.05, 0.0))):
            side = tangent(a)
            x, y, _ = polar(out, a, 0.0)
            x, y = x + side[0] * off, y + side[1] * off
            _bead(mesh, "bloom", (x + side[0] * off * 0.3, y + side[1] * off * 0.3,
                                  top + rise + 1.3), (x, y, top + rise - 1.2),
                  0.95 if k == 2 else 0.85)


def palm_sedge(mesh: MeshBuilder) -> None:
    """Upright leafy stems, short leaves in tiers and a little palm crown on each."""
    rng = mesh.rng
    spin = rng.uniform(0.0, TAU)

    def leaf(at: Vec3, a: float, length: float, rise: float, width: float) -> None:
        x, y, z = at
        side = tangent(a)
        mx, my = x + 0.4 * length * math.cos(a), y + 0.4 * length * math.sin(a)
        mz = z + 0.4 * length * rise + 0.6
        tip = (x + length * math.cos(a), y + length * math.sin(a), z + length * rise - 0.6)
        w = width / 2.0
        mesh.add("foliage", [at, tip, (mx + side[0] * w, my + side[1] * w, mz),
                             (mx - side[0] * w, my - side[1] * w, mz)],
                 [(0, 2, 1)] if rng.random() < 0.5 else [(0, 1, 3)], two_sided=True)

    for n in range(8):
        a = spin + n * GOLDEN
        out = 0.8 + 6.0 * math.sqrt((n + 0.3) / 8.0)
        top = 27.0 - 1.7 * n + rng.uniform(-1.0, 1.0)
        _blade(mesh, a, [(0.25 * out, 0.0), (out, top)], 0.55, twist=rng.uniform(-1.0, 1.0))
        tip = polar(out, a, top)
        turn = rng.uniform(0.0, TAU)
        for k in range(8):  # crown
            leaf(tip, turn + k * TAU / 8 + rng.uniform(-0.2, 0.2), rng.uniform(5.5, 7.2),
                 rng.uniform(-0.15, 0.4) if k % 4 else 0.7, 1.4)
        for tier, (t, count) in enumerate(((0.28, 3), (0.62, 2))):
            node = polar(0.25 * out + 0.75 * out * t, a, top * t)
            for k in range(count):
                leaf(node, turn + tier + k * TAU / count, rng.uniform(4.5, 6.0),
                     rng.uniform(0.4, 0.9), 1.0)


def sprengel_sedge(mesh: MeshBuilder) -> None:
    """A soft arching mound with fine bowed stalks and pale heads hanging from them."""
    rng = mesh.rng
    spin = rng.uniform(0.0, TAU)
    for n in range(7):  # outer leaves: an even bend over four segments
        a = spin + n * GOLDEN
        k = rng.uniform(0.8, 1.05)
        rise = rng.uniform(7.0, 12.0)
        root = rng.uniform(0.2, 1.2)
        _blade(mesh, a, [(root, 0.0), (root + 1.0 * k, rise), (root + 3.0 * k, rise + 3.2),
                         (root + 5.6 * k, rise + 3.6), (root + 8.0 * k, rise + 0.8)],
               rng.uniform(1.3, 1.7), twist=rng.uniform(-0.6, 0.6))
    for n in range(5):  # soft upright heart
        a = spin + 1.0 + n * GOLDEN
        tall = rng.uniform(11.0, 16.0)
        _blade(mesh, a, [(0.3, 0.0), (1.4, 0.75 * tall), (rng.uniform(3.0, 4.5), tall)],
               rng.uniform(0.9, 1.1))
    spin = rng.uniform(0.0, TAU)
    for n in range(4):
        a = spin + n * TAU / 4 + rng.uniform(-0.3, 0.3)
        k = rng.uniform(0.8, 1.0)
        top = 30.0 - rng.uniform(0.0, 0.8) - (n % 3) * 2.5
        bow = [(0.5, 0.0), (2.2 * k, top - 4.2), (4.0 * k, top - 1.0), (6.4 * k, top),
               (8.8 * k, top - 2.6)]
        mesh.strip("stem", [polar(x, a, z) for x, z in bow], [0.45, 0.45, 0.42, 0.4, 0.35],
                   tangent(a + rng.uniform(-0.5, 0.5)))
        for r, z in (bow[-1], bow[-2]):
            _bead(mesh, "bloom", polar(r, a, z), polar(r + 0.3, a, z - rng.uniform(2.9, 3.5)),
                  0.68)


BUILDERS: dict[str, Callable[[MeshBuilder], None]] = {
    "northwind-switchgrass": northwind_switchgrass,
    "oval-sedge": oval_sedge,
    "palm-sedge": palm_sedge,
    "sprengel-sedge": sprengel_sedge,
}
