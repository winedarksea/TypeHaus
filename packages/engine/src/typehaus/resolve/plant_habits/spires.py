"""Sword leaves, bushes and flower spikes (inches, z up)."""

from __future__ import annotations

import math
import random
from collections.abc import Callable

from typehaus.resolve.plant_habits.parts import polar, tangent, unit
from typehaus.resolve.plant_models import MeshBuilder, Vec3

_TAU = 2.0 * math.pi


def _at(p: Vec3, d: Vec3, s: float) -> Vec3:
    return (p[0] + d[0] * s, p[1] + d[1] * s, p[2] + d[2] * s)


def _dir(a: float, tilt: float) -> Vec3:
    """Unit vector along azimuth ``a``, ``tilt`` radians above level."""
    return (math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt))


def _lerp(p: Vec3, q: Vec3, t: float) -> Vec3:
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def _blade(mesh: MeshBuilder, role: str, base: Vec3, along: Vec3, across: Vec3, length: float,
           width: float) -> None:
    """A one-triangle pointed leaf or floret, attached at its base (2 with its back)."""
    mesh.add(role, [base, _at(_at(base, along, 0.5 * length), across, width),
                    _at(base, along, length)], [(0, 1, 2)], two_sided=True)


def _rolled(a: float, roll: float) -> Vec3:
    """``tangent(a)`` tipped up by ``roll``: a level leaf still shows its face side on."""
    t = tangent(a)
    return (t[0] * math.cos(roll), t[1] * math.cos(roll), math.sin(roll))


# --- blue flag iris ---------------------------------------------------------------------------
def _iris_flower(mesh: MeshBuilder, top: Vec3) -> None:
    """Three broad drooping falls, three small upright standards."""
    rng = mesh.rng
    spin = rng.uniform(0.0, _TAU)
    for k in range(3):
        a = spin + k * _TAU / 3.0
        out = _dir(a, 0.0)
        spine = [top, _at(_at(top, out, 2.0), (0, 0, 1), 0.8),
                 _at(_at(top, out, 3.7), (0, 0, 1), -0.1),
                 _at(_at(top, out, 4.1), (0, 0, 1), -2.4)]
        mesh.strip("bloom", spine, [0.8, 2.2, 2.8, 0.0], tangent(a))
        b = a + math.pi / 3.0
        mesh.strip("bloom", [top, _at(_at(top, _dir(b, 0.0), 0.9), (0, 0, 1), 1.6),
                             _at(_at(top, _dir(b, 0.0), 0.8), (0, 0, 1), 3.0)],
                   [0.5, 1.2, 0.0], tangent(b))


def blue_flag_iris(mesh: MeshBuilder) -> None:
    rng = mesh.rng
    fans = 3 if rng.random() < 0.6 else 4
    spin = rng.uniform(0.0, _TAU)
    centres = []
    for f in range(fans):
        a = spin + f * _TAU / fans + rng.uniform(-0.3, 0.3)
        centre = polar(rng.uniform(2.0, 3.6), a, 0.0)
        centres.append(centre)
        plane = a + math.pi / 2.0 + rng.uniform(-0.6, 0.6)
        inplane = _dir(plane, 0.0)
        blades = 7 if fans == 3 else 6
        for i in range(blades):
            s = -1.0 + 2.0 * i / (blades - 1) + rng.uniform(-0.1, 0.1)
            tall = 28.0 * (1.0 - 0.28 * abs(s)) * rng.uniform(0.85, 1.05)
            lean = 6.5 * s
            out = rng.uniform(-0.5, 2.0)
            foot = _at(centre, inplane, 0.9 * s)
            mid = _at(_at(_at(foot, inplane, lean * 0.4), _dir(a, 0.0), out * 0.3),
                      (0, 0, 1), tall * 0.6)
            tip = _at(_at(_at(foot, inplane, lean), _dir(a, 0.0), out),
                      (0, 0, 1), tall * (0.93 if abs(s) > 0.8 else 1.0))
            mesh.strip("foliage", [foot, mid, tip], [1.3, 1.1, 0.0], inplane)
    stalks = fans if fans == 4 else 4
    for k in range(stalks):
        c = centres[k % fans]
        a = math.atan2(c[1], c[0]) + rng.uniform(-0.9, 0.9)
        top = _at(polar(rng.uniform(3.0, 5.4), a, 0.0), (0, 0, 1),
                  rng.uniform(24.5, 28.5) - (2.5 if k >= fans else 0.0))
        mesh.tube("stem", c, top, 0.35, 0.25, sides=3)
        _iris_flower(mesh, top)


# --- false indigo -----------------------------------------------------------------------------
def _mound(mesh: MeshBuilder) -> list[tuple[Vec3, Vec3, Vec3]]:
    """The bush's body, ground to crown, widest low down (40 triangles); returns its faces."""
    rng = mesh.rng
    sides = 8
    spin = rng.uniform(0.0, _TAU)
    points = [polar(r * rng.uniform(0.9, 1.1), spin + (s + 0.5 * i) * _TAU / sides, z)
              for i, (r, z) in enumerate(((11.4, 0.0), (14.2, 10.0), (10.4, 18.0)))
              for s in range(sides)]
    points.append((0.0, 0.0, 23.0))
    tris: list[tuple[int, int, int]] = []
    for i in range(2):
        for s in range(sides):
            lo, hi = i * sides + s, i * sides + (s + 1) % sides
            tris += [(lo, hi, lo + sides), (hi, hi + sides, lo + sides)]
    tris += [(2 * sides + s, 2 * sides + (s + 1) % sides, 3 * sides) for s in range(sides)]
    mesh.add("foliage", points, tris)
    return [(points[i], points[j], points[k]) for i, j, k in tris]


def _surface(faces: list[tuple[Vec3, Vec3, Vec3]], count: int,
             rng: random.Random) -> list[tuple[Vec3, Vec3]]:
    """``count`` points spread evenly by area over ``faces``, each with its outward normal."""
    normals = []
    for p, q, r in faces:
        u = [q[i] - p[i] for i in range(3)]
        v = [r[i] - p[i] for i in range(3)]
        normals.append((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
                        u[0] * v[1] - u[1] * v[0]))
    areas = [math.hypot(*n) for n in normals]
    step = sum(areas) / count
    out, done, k = [], 0.0, 0
    for i in range(count):
        want = (i + 0.5) * step
        while done + areas[k] < want and k < len(faces) - 1:
            done += areas[k]
            k += 1
        s, t = math.sqrt(rng.random()), rng.random()
        p, q, r = faces[k]
        point = _lerp(p, _lerp(q, r, t), s)
        out.append((point, unit(normals[k])))
    return out


def false_indigo(mesh: MeshBuilder) -> None:
    rng = mesh.rng
    # Leaflets rooted on the body itself, flaring up and out to break its outline.
    spin = rng.uniform(0.0, _TAU)                     # for the spikes
    for p, n in _surface(_mound(mesh), 98, rng):
        side = unit((-n[1], n[0], 0.0))
        up = unit((-n[0] * n[2], -n[1] * n[2], 1.0 - n[2] * n[2]))
        sway = rng.uniform(-1.0, 1.0)
        flat = unit((up[0] + side[0] * sway, up[1] + side[1] * sway, up[2] + side[2] * sway))
        lift = rng.uniform(0.35, 0.65)                 # share of its length standing proud
        lie = math.sqrt(1.0 - lift * lift)
        along = unit((n[0] * lift + flat[0] * lie, n[1] * lift + flat[1] * lie,
                      n[2] * lift + flat[2] * lie))
        across = unit((along[1] * n[2] - along[2] * n[1], along[2] * n[0] - along[0] * n[2],
                       along[0] * n[1] - along[1] * n[0]))
        size = rng.uniform(6.2, 8.2)
        mid = _at(p, along, 0.5 * size)
        points = [p, _at(mid, across, 0.8 * size), _at(p, along, size)]
        mesh.add("foliage", [(x, y, max(z, 0.0)) for x, y, z in points], [(0, 1, 2)],
                 two_sided=True)
    spikes = 7
    for k in range(spikes):
        a = spin + k * _TAU / (spikes - 1) + rng.uniform(-0.3, 0.3)
        r = 1.5 if k == spikes - 1 else rng.uniform(7.0, 11.0)
        top = 36.0 if k == spikes - 1 else rng.uniform(31.0, 35.0)
        foot = polar(r * 0.6, a, 14.0)
        tip = polar(r, a, top)
        mesh.tube("stem", foot, tip, 0.35, 0.25, sides=3)
        start = _lerp(foot, tip, 0.42)
        florets = 10
        for j in range(florets):
            t = j / florets
            p = _lerp(start, tip, t)
            b = j * 2.39996 + k
            _blade(mesh, "bloom", p, _dir(b, 0.35 + 0.8 * t), tangent(b), 3.5 - 1.6 * t,
                   2.7 - 1.2 * t)


# --- beardtongue ------------------------------------------------------------------------------
def _bell(mesh: MeshBuilder, neck: Vec3, a: float, droop: float, length: float) -> None:
    """Two crossed triangles, a point at the stem and a wide mouth (4 with backs)."""
    mouth = _at(neck, _dir(a, -droop), length)
    for across in (tangent(a), _dir(a, math.pi / 2.0 - droop)):
        mesh.add("bloom", [neck, _at(mouth, across, -1.0), _at(mouth, across, 1.0)],
                 [(0, 1, 2)], two_sided=True)


def beardtongue(mesh: MeshBuilder) -> None:
    rng = mesh.rng
    spin = rng.uniform(0.0, _TAU)
    for i in range(12):                               # low basal rosette
        a = spin + i * 2.39996
        base = polar(rng.uniform(0.3, 2.0), a, 0.2)
        mesh.lozenge("foliage", base, _dir(a, rng.uniform(0.15, 0.6)), _rolled(a, 0.5),
                     rng.uniform(7.0, 9.0), rng.uniform(3.0, 3.8))
    stems = 5
    for k in range(stems):
        a = spin + k * _TAU / (stems - 1) + rng.uniform(-0.3, 0.3)
        middle = k == stems - 1
        foot = polar(1.0, a, 0.0)
        top = polar(1.0 if middle else rng.uniform(4.0, 7.0), a,
                    33.0 if middle else rng.uniform(26.0, 31.5))
        mesh.tube("stem", foot, top, 0.4, 0.2, sides=3)
        for j, t in enumerate((0.2, 0.38, 0.54)):     # opposite pairs, crossed
            p = _lerp(foot, top, t)
            for side in (0.0, math.pi):
                b = a + j * math.pi / 2.0 + side + 0.4
                _blade(mesh, "foliage", p, _dir(b, 0.45), _rolled(b, 0.8), 6.0 - j, 2.1)
        # Open panicle: tiers of small nodding bells, bare gaps between.
        b0 = rng.uniform(0.0, _TAU)
        for tier, (t, count) in enumerate(((0.66, 5), (0.81, 4), (0.94, 3))):
            p = _lerp(foot, top, t)
            for j in range(count):
                b = b0 + tier * 1.1 + j * _TAU / count
                _bell(mesh, _at(p, (0, 0, 1), rng.uniform(-0.6, 0.6)), b,
                      rng.uniform(0.4, 0.65), 2.0 - 0.2 * tier)
        mesh.berry("bloom", top, 0.6)


# --- great blue lobelia -----------------------------------------------------------------------
def blue_lobelia(mesh: MeshBuilder) -> None:
    rng = mesh.rng
    spin = rng.uniform(0.0, _TAU)
    for i in range(8):                                # leaves at the ground
        a = spin + i * 2.39996
        _blade(mesh, "foliage", polar(1.0, a, 0.2), _dir(a, rng.uniform(0.15, 0.5)), tangent(a),
               rng.uniform(5.0, 6.5), 2.2)
    stems = 6
    for k in range(stems):
        a = spin + k * _TAU / (stems - 1) + rng.uniform(-0.3, 0.3)
        middle = k == stems - 1
        foot = polar(1.2, a, 0.0)
        height = 30.0 if middle else rng.uniform(21.0, 28.0)
        top = polar(0.8 if middle else rng.uniform(3.5, 5.6), a, height)
        start = _lerp(foot, top, rng.uniform(0.52, 0.6))
        mesh.tube("stem", foot, start, 0.45, 0.35, sides=3)
        for j in range(7):                            # alternate leaves, shrinking upward
            t = 0.08 + 0.075 * j
            b = a + j * 2.39996
            _blade(mesh, "foliage", _lerp(foot, top, t), _dir(b, 0.55), tangent(b),
                   5.6 - 0.4 * j, 2.5 - 0.15 * j)
        # A dense tapering spike: solid core, florets bristling off it.
        mesh.tube("bloom", start, top, 1.0, 0.25, sides=4)
        florets = 14
        for j in range(florets):
            t = j / florets
            p = _lerp(start, top, t)
            b = j * 2.39996 + k
            _blade(mesh, "bloom", p, _dir(b, 0.25 + 0.8 * t), tangent(b), 2.6 - 1.2 * t,
                   1.7 - 0.6 * t)


# --- turtlehead -------------------------------------------------------------------------------
def _turtle_flower(mesh: MeshBuilder, base: Vec3, a: float, size: float) -> None:
    """A fat closed pouch rising from the head and hooking outward."""
    belly = _at(base, _dir(a, 0.85), 1.7 * size)
    tip = _at(belly, _dir(a, 0.3), 1.5 * size)
    across = tangent(a)
    out = unit((-0.7 * math.cos(a), -0.7 * math.sin(a), 0.7))
    ring = [_at(belly, out, 1.45 * size), _at(_at(belly, across, 1.3 * size), out, -0.6 * size),
            _at(_at(belly, across, -1.3 * size), out, -0.6 * size)]
    points = [base, *ring, tip]
    tris = [(0, 2, 1), (0, 3, 2), (0, 1, 3), (4, 1, 2), (4, 2, 3), (4, 3, 1)]
    mesh.add("bloom", points, tris)


def turtlehead(mesh: MeshBuilder) -> None:
    rng = mesh.rng
    spin = rng.uniform(0.0, _TAU)
    stems = 6
    for k in range(stems):
        a = spin + k * _TAU / (stems - 1) + rng.uniform(-0.25, 0.25)
        middle = k == stems - 1
        foot = polar(2.0, a, 0.0)
        height = 27.0 if middle else rng.uniform(21.0, 26.0)
        top = polar(1.0 if middle else rng.uniform(5.0, 6.8), a, height)
        mesh.tube("stem", foot, top, 0.45, 0.35, sides=3)
        for j, t in enumerate((0.08, 0.3, 0.52, 0.73)):   # broad opposite pairs to the head
            p = _lerp(foot, top, t)
            for side in (0.0, math.pi):
                b = a + j * math.pi / 2.0 + side + rng.uniform(-0.25, 0.25)
                mesh.lozenge("foliage", p, _dir(b, rng.uniform(0.1, 0.5)),
                             _rolled(b, rng.uniform(0.6, 1.0)),
                             7.2 - 0.6 * j + rng.uniform(-0.5, 0.5), 4.8 - 0.4 * j)
        for j in range(5):                            # a short, blunt, stacked head
            b = a + j * 2.39996
            _turtle_flower(mesh, _at(top, (0, 0, 1), -3.6 + 0.9 * j), b,
                           rng.uniform(0.95, 1.15))


BUILDERS: dict[str, Callable[[MeshBuilder], None]] = {
    "blue-flag-iris": blue_flag_iris,
    "false-indigo": false_indigo,
    "beardtongue": beardtongue,
    "blue-lobelia": blue_lobelia,
    "turtlehead": turtlehead,
}
