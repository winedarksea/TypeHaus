"""A round cast column in bending: its P-M point, and its sway magnifier (ACI 318-19 Ch. 6, 22).

Read by ``deck_post``, which grades the shaft, and by the base, support and head-joint
calculations, which carry the same moment on.

**Oracle.** ``houses/catlin/notes/balcony_moment_columns.md``."""

from __future__ import annotations

import math

from typehaus.engineering.column_cage import _Cage, _fc_psi
from typehaus.engineering.deck_post_working import PMSection, SwayDetail
from typehaus.engineering.pier_basis import _Pier
from typehaus.engineering.retaining_basis import _BAR, REINFORCEMENT_FY_PSI
from typehaus.resolve.concrete import concrete_ec_psi

#: ACI 318-19 Table 21.2.2, compression-controlled with ties (0.75 with spirals).
PHI_COMPRESSION_TIED = 0.65

#: ACI 318-19 §6.2.5. Slenderness may be neglected in a NON-SWAY frame below
#: ``34 + 12(M1/M2)``, capped at 40; 34 is that expression's conservative floor and is what
#: is used here, which sidesteps the sign convention on M1/M2 entirely. The SWAY limit is 22,
#: and it is the one that would apply if the leaning-column assumption below failed.
NONSWAY_SLENDERNESS_FLOOR = 34.0
SWAY_SLENDERNESS_LIMIT = 22.0


#: ACI 318-19 Table 22.2.2.4.3 — the equivalent rectangular stress block depth factor.
#: 0.85 to 4,000 psi, then 0.05 off per 1,000 psi, floored at 0.65.
def _beta_1(fc_psi: float) -> float:
    return min(0.85, max(0.65, 0.85 - 0.05 * (fc_psi - 4000.0) / 1000.0))


#: ACI 318-19 §20.2.2.2 — the modulus of elasticity of non-prestressed bars.
STEEL_MODULUS_PSI = 29_000_000.0
#: ACI 318-19 §22.2.2.1 — the concrete strain at the extreme compression fibre at nominal.
CONCRETE_ULTIMATE_STRAIN = 0.003
#: ACI 318-19 Table 21.2.2 — phi runs 0.65 (compression-controlled) to 0.90
#: (tension-controlled) between the compression-controlled strain limit and
#: ``epsilon_ty + 0.003``. For Grade 60, ``epsilon_ty`` is 60/29,000 = 0.00207.
PHI_TENSION_CONTROLLED = 0.90

#: ACI 318-19 §6.2.5 / §6.6.4.4.4 — the effective length factor for a column FIXED at its
#: base and free at its top. Theoretically 2.0; §R6.2.5's Table R6.2.5 recommends 2.1 for
#: the real, non-ideal fixity a doweled lap into a wall provides, and 2.1 is what is used.
CANTILEVER_EFFECTIVE_LENGTH_FACTOR = 2.1
#: A leaning column whose head a braced structure holds: the non-sway value.
LEANING_EFFECTIVE_LENGTH_FACTOR = 1.0


def _segment(radius_in: float, depth_in: float) -> tuple[float, float]:
    """A circular segment of height ``depth_in`` measured down from the top of the circle.

    Returns ``(area in2, centroid above the circle's centre in inches)``. This is the
    compression block on a round column: ACI's stress block is rectangular in DEPTH, not in
    plan, so on a circle it cuts a segment rather than a rectangle, and using ``b*a`` with
    any single width is the classic way to get a round column's Mn wrong.
    """
    if depth_in <= 0.0:
        return (0.0, 0.0)
    if depth_in >= 2.0 * radius_in:
        return (math.pi * radius_in ** 2, 0.0)
    offset = radius_in - depth_in                       # chord's distance above the centre
    half_chord2 = max(radius_in ** 2 - offset ** 2, 0.0)
    area = radius_in ** 2 * math.acos(offset / radius_in) - offset * math.sqrt(half_chord2)
    if area <= 0.0:
        return (0.0, 0.0)
    centroid = (2.0 / 3.0) * half_chord2 ** 1.5 / area
    return (area, centroid)


def _bar_offsets(pier: _Pier, cage: _Cage, cover_in: float) -> tuple[float, ...]:
    """Each bar's distance ABOVE the section centre, along the bending axis.

    The cage is laid out evenly around a bar circle whose radius is the column radius less
    the cover, the tie and half a bar. The layout is then ROTATED so that no bar sits on the
    extreme compression or tension fibre — for four bars that puts them at +/-45 degrees,
    which is the WEAK orientation of a four-bar cage and about 8% below the strong one. It
    is taken deliberately: a round column is built in a round tube and nothing on site
    orients the cage to the wind.
    """
    radius = pier.diameter_in / 2.0 - cover_in - cage.tie_diameter_in - cage.bar_diameter_in / 2.0
    radius = max(radius, 0.0)
    step = 2.0 * math.pi / cage.count
    start = step / 2.0
    return tuple(radius * math.cos(start + index * step) for index in range(cage.count))


def _phi(strain: float) -> float:
    """ACI 318-19 Table 21.2.2, the transition on the extreme tension bar's strain."""
    yield_strain = REINFORCEMENT_FY_PSI / STEEL_MODULUS_PSI
    if strain <= yield_strain:
        return PHI_COMPRESSION_TIED
    if strain >= yield_strain + 0.003:
        return PHI_TENSION_CONTROLLED
    span = PHI_TENSION_CONTROLLED - PHI_COMPRESSION_TIED
    return PHI_COMPRESSION_TIED + span * (strain - yield_strain) / 0.003


def _pm_section(pier: _Pier, cage: _Cage, cover_in: float, c: float,
                offsets: tuple[float, ...]) -> PMSection:
    """The round section at neutral-axis depth ``c``: force, moment and the pieces they add."""
    radius = pier.diameter_in / 2.0
    fc_psi = _fc_psi(pier)
    beta = _beta_1(fc_psi)
    bar_area = _BAR[cage.bar].area_in2
    depth = min(beta * c, 2.0 * radius)
    area, centroid = _segment(radius, depth)
    concrete = 0.85 * fc_psi * area
    force = concrete
    moment = force * centroid
    worst_tension = 0.0
    bars: list[tuple[float, float]] = []
    for offset in offsets:
        bar_depth = radius - offset                      # from the extreme compression fibre
        strain = CONCRETE_ULTIMATE_STRAIN * (c - bar_depth) / c
        stress = max(-REINFORCEMENT_FY_PSI,
                     min(REINFORCEMENT_FY_PSI, STEEL_MODULUS_PSI * strain))
        # A bar inside the stress block displaces concrete that is already counted.
        if bar_depth <= beta * c:
            stress -= 0.85 * fc_psi
        force += stress * bar_area
        moment += stress * bar_area * offset
        worst_tension = min(worst_tension, strain)
        bars.append((offset, stress))
    return PMSection(force, moment, -worst_tension, area, centroid, tuple(bars), c, depth,
                     fc_psi, bar_area, concrete)


def _pm_point_detail(pier: _Pier, cage: _Cage, cover_in: float,
                     axial_lb: float) -> tuple[float, float, float, PMSection]:
    """``(phi*Mn in lb-ft, phi, the neutral-axis depth c in inches, the section at c)`` at a
    given ``Pu``.

    Straight strain compatibility on the round section: bisect the neutral-axis depth until
    ``phi*Pn`` equals the factored axial load, then report ``phi*Mn`` at that same ``c``.
    That is the point on the P-M interaction diagram the column is actually being asked to
    reach, rather than the pure-flexure intercept — which on a column carrying any axial
    load at all is the conservative answer by a wide margin, since axial compression
    *increases* a lightly loaded column's moment capacity up to the balance point.
    """
    offsets = _bar_offsets(pier, cage, cover_in)
    low, high = 0.05 * pier.diameter_in, 4.0 * pier.diameter_in
    for _ in range(80):
        mid = 0.5 * (low + high)
        section = _pm_section(pier, cage, cover_in, mid, offsets)
        if _phi(section.tension) * section.force < axial_lb:
            low = mid
        else:
            high = mid
    c = 0.5 * (low + high)
    section = _pm_section(pier, cage, cover_in, c, offsets)
    phi = _phi(section.tension)
    return (phi * section.moment / 12.0, phi, c, section)


def _pm_point(pier: _Pier, cage: _Cage, cover_in: float,
              axial_lb: float) -> tuple[float, float, float]:
    """``(phi*Mn in lb-ft, phi, c in inches)`` at a given ``Pu`` — see ``_pm_point_detail``."""
    return _pm_point_detail(pier, cage, cover_in, axial_lb)[:3]


def column_sway(pier: _Pier, axial_lb: float,
                k: float = CANTILEVER_EFFECTIVE_LENGTH_FACTOR) -> SwayDetail:
    """The column's slenderness and moment magnifier with every intermediate, ACI 318-19
    §6.6.4: ``EI = 0.4 Ec Ig / (1 + beta_dns)`` (§6.6.4.4.4(a)), ``delta`` by §6.6.4.5.2.

    The default ``k`` is the CANTILEVER's, and the difference from ``_slenderness``'s 1.0 is
    the whole point: that one designs a LEANING column that sheds its P-delta to a braced
    bay, and a moment column has no braced bay to shed it to. Its threshold is §6.2.5's SWAY
    limit of 22, not the non-sway 34.
    """
    radius_of_gyration = pier.diameter_in / 4.0          # d/4 for a circular section
    slenderness = k * pier.height_in / radius_of_gyration
    modulus = concrete_ec_psi(_fc_psi(pier))
    inertia = math.pi * pier.diameter_in ** 4 / 64.0
    sustained = (1.2 * pier.dead_lb / pier.factored_lb) if pier.factored_lb else 0.0
    stiffness = 0.4 * modulus * inertia / (1.0 + sustained)
    effective = k * pier.height_in
    critical = math.pi ** 2 * stiffness / effective ** 2
    magnifier = max(1.0 / (1.0 - axial_lb / (0.75 * critical)), 1.0) if critical > 0 else 1.0
    return SwayDetail(slenderness, modulus, inertia, sustained, stiffness, effective, critical,
                      axial_lb, magnifier, k, pier.height_in,
                      radius_of_gyration, pier.dead_lb, pier.factored_lb, _fc_psi(pier))


def _sway_magnifier(pier: _Pier, axial_lb: float) -> tuple[float, float]:
    """``(k*lu/r, delta)`` for a cantilever column, ACI 318-19 §6.6.4 (see ``column_sway``)."""
    detail = column_sway(pier, axial_lb)
    return (detail.slenderness, detail.magnifier)
