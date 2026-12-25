"""A steel HSS post pinned at both ends under a roof header — ``steel_post/<post tag>``.

The canopy's east posts (``EAST_POST_SYSTEM = "steel"``) are hollow structural sections,
welded to a saddle at the head and a base plate at the foot, galvanized after fabrication
and powder-coated. Pinned at both ends, they carry gravity and their own drag and nothing
else — the roof's lateral load is the neighbour's (``diaphragm_delivery``).

Graded, each against its own standard:

* **AISC 360-16 §E7** — the wall's width-to-thickness against Table B4.1a (case 6 for a
  rectangular tube, case 9 for a round), so §E3 applies unreduced;
* **§E2** — KL/r against the user-note limit of 200, K = 1.0 pinned-pinned;
* **§E3** — flexural buckling, ``P_n / Ω_c`` at Ω_c 1.67, against D + S on the roof share;
* **§H1.1** — the post's own drag as a simple-span moment beside that axial, a bound;
* **the saddle** — the through-bolts its POST_CAP connector states (``Connector.saddle``), AWC
  NDS 2018 §12.3.1's yield-limit equations in double shear with steel side plates, against the
  net 0.6D + 0.6W uplift;
* **the base** — the bolt its POST_BASE connector states (``Connector.anchor``) in the pier,
  ACI 318-19 Ch. 17 through ``holdown_anchor`` (the §8f single centred bolt, which bounds a
  group from below).

A joint with no such connector, or one that states no bolts, is INCOMPLETE by name.

**The published section is read, not derived.** A500's tabulated properties include the
corner radii, which a sharp-corner tube overstates by ~7% in I (``analytical/pynite_map``
computes the stiffness; this grades the strength). A section not in :data:`PUBLISHED`
is INCOMPLETE naming itself — never a computed guess.

**The grade is ASTM A500 Gr C and it is an assumption the record prints**: F_y 50 ksi for a
rectangular tube, 46 ksi round. Nothing in the model names a steel grade.

**Oracle.** ``houses/catlin/notes/canopy_garage_diaphragm.md`` §5;
``tests/test_steel_post_calcs.py``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from typehaus.engineering.context import EngineeringContext
from typehaus.engineering.item import (
    EngineeringRecord,
    LimitState,
    Oracle,
    Quantity,
    Status,
    item_id,
)
from typehaus.engineering.registry import calc, keys, oracled_by
from typehaus.engineering.retaining_basis import PRESUMPTIVE_FC_PSI

KIND = "steel_post"
BASIS = ("AISC 360-16 §B4.1, §E2, §E3, §E7, §H1.1 (ASD, Ω_c 1.67, Ω_b 1.67); AWC NDS 2018 "
         "§12.3.1 (bolts, steel side plates); ACI 318-19 Ch. 17 (the cast-in base anchors)")
#: 1: the kind as introduced, 2026-09-29.
BASIS_VERSION = "1"

oracled_by(KIND, Oracle(note="canopy_garage_diaphragm.md", section="§5",
                        test="tests/test_steel_post_calcs.py"))

E_KSI = 29_000.0
OMEGA_C = 1.67
OMEGA_B = 1.67
SLENDERNESS_LIMIT = 200.0
#: ASTM A500 Gr C: 50 ksi for a shaped (rectangular) tube, 46 for a round one.
FY_KSI = {"hss": 50.0, "hss_round": 46.0}


@dataclass(frozen=True)
class Section:
    """AISC Manual Table 1-12 / 1-13 properties: A in2, I in4, r in, Z in3, b/t (or D/t)."""

    area_in2: float
    inertia_in4: float
    radius_in: float
    plastic_in3: float
    slender_ratio: float
    weight_plf: float


#: The sections this engine may grade, read from the AISC Manual (15th ed.) Tables 1-12
#: and 1-13. Keyed on the profile spelling ``cross_section`` reads.
PUBLISHED = {
    "HSS4x4x0.25": Section(3.37, 7.80, 1.52, 4.69, 14.2, 12.21),
}

#: The header's C_D / C_M at an exposed eave; its G is its material's (``_header_g``).
C_D_WIND = 1.6
C_M_WET = 0.7


def _pinned_posts(ctx: EngineeringContext) -> list:  # type: ignore[type-arg]
    """``(post, its roof's wind)`` for every free-standing steel post under a roof's bearing
    beam. A roof no wind can be formed on still lists its posts, with ``None`` for the wind."""
    from typehaus.engineering.roof_lateral import bearing_beams, pinned_posts, roof_winds
    from typehaus.model.spatial import Roof
    from typehaus.resolve.framing.profiles import cross_section

    winds = roof_winds(ctx)
    out = []
    for tag in sorted({roof.tag for roof in ctx.model.roofs}):
        roof, wind = ctx.plan.by_tag(tag), winds.get(tag)
        if not isinstance(roof, Roof):
            continue
        for post in wind.pinned if wind else pinned_posts(ctx, bearing_beams(ctx, roof), 0.0):
            element = ctx.plan.by_tag(post.tag)
            if cross_section(getattr(element, "size", "") or "").shape in FY_KSI:
                out.append((post, wind))
    return sorted(out, key=lambda row: row[0].tag)


@keys(KIND)
def enumerate_steel_posts(ctx: EngineeringContext) -> list[str]:
    return [post.tag for post, _ in _pinned_posts(ctx)]


@calc(KIND)
def compute(ctx: EngineeringContext) -> list[EngineeringRecord]:
    return [_one(ctx, post, wind) for post, wind in _pinned_posts(ctx)]


def flexural_buckling_ksi(fy_ksi: float, klr: float) -> tuple[float, float]:
    """``(F_e, F_cr)`` ksi, AISC 360-16 Eq. E3-4 and E3-2/E3-3."""
    fe = math.pi ** 2 * E_KSI / klr ** 2
    fcr = (0.658 ** (fy_ksi / fe)) * fy_ksi if fy_ksi / fe <= 2.25 else 0.877 * fe
    return fe, fcr


def slender_limit(shape: str, fy_ksi: float) -> float:
    """Table B4.1a: case 6 (rectangular HSS walls) 1.40 sqrt(E/F_y); case 9 (round) 0.11 E/F_y."""
    return 0.11 * E_KSI / fy_ksi if shape == "hss_round" else 1.40 * math.sqrt(E_KSI / fy_ksi)


def bolt_double_shear_lb(diameter_in: float, main_in: float, side_in: float, g: float,
                         perpendicular: bool, fes_psi: float,
                         fyb_psi: float) -> tuple[float, dict[str, float]]:
    """NDS 2018 §12.3.1, double shear, steel side plates: the least yield mode, lb.

    ``fes_psi`` is the side plate's bearing strength, ``fyb_psi`` the bolt's bending yield.
    """
    fem = (6100.0 * g ** 1.45 / math.sqrt(diameter_in) if perpendicular
           else 11200.0 * g)
    k_theta = 1.25 if perpendicular else 1.0
    re = fem / fes_psi
    k3 = -1.0 + math.sqrt(2.0 * (1.0 + re) / re
                          + 2.0 * fyb_psi * (2.0 + re) * diameter_in ** 2
                          / (3.0 * fem * side_in ** 2))
    modes = {
        "I_m": diameter_in * main_in * fem / (4.0 * k_theta),
        "I_s": 2.0 * diameter_in * side_in * fes_psi / (4.0 * k_theta),
        "III_s": 2.0 * k3 * diameter_in * side_in * fem / ((2.0 + re) * 3.2 * k_theta),
        "IV": (2.0 * diameter_in ** 2 / (3.2 * k_theta)
               * math.sqrt(2.0 * fem * fyb_psi / (3.0 * (1.0 + re)))),
    }
    return min(modes.values()), modes


def _one(ctx: EngineeringContext, post, wind) -> EngineeringRecord:  # type: ignore[no-untyped-def]
    from typehaus.engineering.holdown_anchor import anchor_inputs, round_pier_anchor
    from typehaus.engineering.holdown_anchor import states as anchor_states
    from typehaus.engineering.pier_basis import (
        design_roof_dead_psf,
        design_roof_snow_psf,
        roof_tributaries,
    )
    from typehaus.engineering.post_readings import _round_size
    from typehaus.model.enums import ConnectorKind
    from typehaus.resolve.concrete import concrete_spec_for, fc_psi
    from typehaus.resolve.framing.profiles import cross_section
    ident = item_id(KIND, post.tag)
    element = ctx.plan.by_tag(post.tag)
    size = element.size
    shape = cross_section(size).shape
    section = PUBLISHED.get(size)
    header = next(iter(_headers(ctx, post.tag)), None)
    header_g = _header_g(ctx, header)
    header_in = _header_width_in(ctx, header)
    cap = _joint(ctx, ConnectorKind.POST_CAP, header, post.tag)
    base = _joint(ctx, ConnectorKind.POST_BASE, post.tag, post.below)
    saddle, bolt = getattr(cap, "saddle", None), getattr(base, "anchor", None)
    pier = ctx.plan.by_tag(post.below or "")
    pier_size = _round_size(getattr(pier, "size", "") or "") if pier is not None else None
    tags = tuple(t for t in (post.tag, header, post.below) if t)
    roof_trib, _ = roof_tributaries(ctx)
    trib = roof_trib.get(post.tag, 0.0)
    missing = [text for ok, text in (
        (wind is not None, "the wind on the roof it carries: a site wind basis and a roof "
                           "standing above its ground"),
        (section is not None, f"AISC Manual properties for `{size}` in steel_post.PUBLISHED"),
        (trib > 0.0, "a roof tributary on this post (`pier_basis.roof_tributaries`)"),
        (header_g is not None, "Material.specific_gravity on the header's structure layer"),
        (header_in is not None, f"a size on the header {header or '(none bears on this post)'}"),
        (saddle is not None, f"the bolted saddle at its head: a POST_CAP Connector joining "
                             f"{header or 'the header'} and {post.tag} that states `saddle`"),
        (pier_size is not None, "a round cast pier under it for its base anchors to live in"),
        (bolt is not None, f"the bolt cast in under its base: a POST_BASE Connector joining "
                           f"{post.tag} and {post.below or 'its pier'} that states `anchor`"),
    ) if not ok]
    if missing:
        return EngineeringRecord(item_id=ident, kind=KIND, key=post.tag,
                                 basis_version=BASIS_VERSION, basis=BASIS,
                                 status=Status.INCOMPLETE,
                                 summary=f"{post.tag}: the steel post could not be graded",
                                 missing=tuple(missing), element_tags=tags)
    assert section is not None and header_g is not None and header_in is not None
    assert saddle is not None and bolt is not None and pier_size is not None
    fy = FY_KSI[shape]
    length_in = post.length_ft * 12.0
    klr = length_in / section.radius_in
    fe, fcr = flexural_buckling_ksi(fy, klr)
    allowable_kip = fcr * section.area_in2 / OMEGA_C
    snow, snow_basis = design_roof_snow_psf(ctx)
    roof_dead = design_roof_dead_psf(ctx)
    axial_lb = trib * (roof_dead + snow) + section.weight_plf * post.length_ft
    drag_plf = wind.pressure_psf * post.width_ft
    moment_lb_ft = drag_plf * post.length_ft ** 2 / 8.0
    mc_kip_ft = fy * section.plastic_in3 / OMEGA_B / 12.0
    p_ratio = axial_lb / 1000.0 / allowable_kip
    m_ratio = moment_lb_ft / 1000.0 / mc_kip_ft
    interaction = p_ratio / 2.0 + m_ratio if p_ratio < 0.2 else p_ratio + 8.0 / 9.0 * m_ratio
    uplift = trib * (wind.pressure_psf - 0.6 * roof_dead)
    z, modes = bolt_double_shear_lb(saddle.bolt_diameter.inches, header_in,
                                    saddle.side_plate.inches, header_g, perpendicular=True,
                                    fes_psi=saddle.plate_bearing_psi,
                                    fyb_psi=saddle.bolt_yield_psi)
    z_adj = z * C_D_WIND * C_M_WET
    limit = slender_limit(shape, fy)

    states = [
        LimitState("wall slenderness, §E7", section.slender_ratio, limit, "",
                   f"AISC 360-16 Table B4.1a case {'9 D/t' if shape == 'hss_round' else '6 b/t'}"
                   f", {section.slender_ratio:.1f} against λ_r {limit:.2f} at F_y {fy:.0f} ksi"
                   " — nonslender, so §E3 applies with Q = 1.0",
                   is_detailing=True),
        LimitState("slenderness KL/r, §E2", klr, SLENDERNESS_LIMIT, "",
                   f"K 1.0 (pinned-pinned) x {length_in:.2f}\" / r {section.radius_in:.2f}\""),
        LimitState("axial, flexural buckling §E3", axial_lb, allowable_kip * 1000.0, "lb",
                   f"F_e {fe:.2f} ksi, F_cr {fcr:.3f} ksi, P_n {fcr * section.area_in2:.2f} "
                   f"kip / Ω_c {OMEGA_C}; D + S: {trib:.1f} ft2 x ({roof_dead:g} + "
                   f"{snow:.1f}) psf plus the post's {section.weight_plf:.2f} plf"),
        LimitState("combined axial and drag, §H1.1", interaction, 1.0, "",
                   f"H1-1{'b' if p_ratio < 0.2 else 'a'}: {p_ratio:.4f} axial with the post's "
                   f"own drag {drag_plf:.2f} plf as a simple span, M {moment_lb_ft:.2f} lb-ft "
                   f"against M_c {mc_kip_ft:.3f} kip-ft — D + S taken with the full 0.6W, a "
                   f"bound"),
        LimitState("saddle bolts, uplift", uplift, saddle.bolts * z_adj, "lb",
                   f"NDS 2018 §12.3.1 double shear, {saddle.bolt_diameter.inches:g}\" bolts, "
                   f"{saddle.side_plate.inches:g}\" steel side plates, load perpendicular to "
                   f"{header or 'the header'}'s grain (G {header_g:g}): modes "
                   + ", ".join(f"{k} {v:,.0f}" for k, v in modes.items())
                   + f" lb; Z {z:,.0f} x C_D {C_D_WIND} x C_M {C_M_WET} = {z_adj:,.0f} lb "
                   f"per bolt. Demand 0.6D + 0.6W on {trib:.1f} ft2"),
    ]
    notes = [
        f"THE GRADE IS AN ASSUMPTION: ASTM A500 Gr C, F_y {fy:.0f} ksi. The published section "
        f"({size}: A {section.area_in2}, I {section.inertia_in4}, r {section.radius_in}, "
        f"Z {section.plastic_in3}) is AISC Manual Table 1-12's.",
        f"SNOW: {snow_basis}.",
        *(f"{end}: {part.tag}, {part.size}{f' — {part.source}' if part.source else ''}."
          for end, part in (("HEAD", cap), ("BASE", base))),
    ]
    inputs = [Quantity("axial_lb", axial_lb, "lb", 1.0),
              Quantity("uplift_lb", uplift, "lb", 1.0),
              Quantity("length_in", length_in, "in", 0.01),
              Quantity("roof_tributary_ft2", trib, "ft2", 0.01),
              Quantity("header_g", header_g, "", 0.01),
              Quantity("saddle_bolts", saddle.bolts, "", 1.0),
              Quantity("saddle_bolt_diameter_in", saddle.bolt_diameter.inches, "in", 0.001),
              Quantity("saddle_bolt_yield_psi", saddle.bolt_yield_psi, "psi", 1.0),
              Quantity("saddle_plate_in", saddle.side_plate.inches, "in", 0.001),
              Quantity("saddle_plate_bearing_psi", saddle.plate_bearing_psi, "psi", 1.0)]

    anchor = round_pier_anchor(f"{post.tag} base", pier_size[0],
                               fc_psi(concrete_spec_for(ctx.plan, pier)) or PRESUMPTIVE_FC_PSI,
                               bolt)
    inputs += anchor_inputs(base.tag, anchor)
    states += anchor_states(
        anchor, max(uplift, 0.0), post.base_lb,
        f"the post's net roof uplift {uplift:,.1f} lb (0.6D + 0.6W)",
        f"the post's base drag reaction {post.base_lb:,.2f} lb")
    notes.append(
        f"THE BASE PLATE'S ANCHORS ARE GRADED AS ONE CENTRED BOLT IN {post.below}: a group's "
        f"breakout cone is the same pier-bounded area, and one bolt's pullout and steel are at "
        f"most the group's, so this is the lower bound. Anchors in an open gap under the plate "
        f"see bending under the {post.base_lb:,.1f} lb of shear, which is named, not graded.")

    over = any(not s.ok for s in states)
    worst = max(states, key=lambda s: s.demand / s.capacity if s.capacity else 0.0)
    return EngineeringRecord(
        item_id=ident, kind=KIND, key=post.tag, basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if over else Status.OK,
        summary=(f"{post.tag}: {size} pinned-pinned, {length_in:.2f}\" — {worst.name} governs "
                 f"at {worst.demand / worst.capacity:.2f}"),
        inputs=tuple(inputs), limit_states=tuple(states), notes=tuple(notes),
        element_tags=tags)


def _headers(ctx: EngineeringContext, post_tag: str) -> list[str]:
    from typehaus.model.structure import Beam

    return sorted(e.tag for e in ctx.plan.all_elements()
                  if isinstance(e, Beam) and post_tag in (e.bearing_refs or ()))


def _header_g(ctx: EngineeringContext, header: str | None) -> float | None:
    from typehaus.resolve.assembly_material import assembly_structure_material

    element = ctx.plan.by_tag(header or "")
    ref = assembly_structure_material(ctx.plan, getattr(element, "assembly", None))
    material = ctx.plan.library.material(ref) if ref else None
    return getattr(material, "specific_gravity", None)


def _joint(ctx: EngineeringContext, kind: Any, upper: str | None, lower: str | None) -> Any:
    """The connector of ``kind`` joining these two members, or ``None``."""
    return next((e for e in ctx.plan.all_elements() if getattr(e, "kind", None) is kind
                 and {upper, lower} <= set(getattr(e, "connects", ()) or ())), None)


def _header_width_in(ctx: EngineeringContext, header: str | None) -> float | None:
    from typehaus.resolve.framing.profiles import cross_section

    element = ctx.plan.by_tag(header or "")
    size = getattr(element, "size", None)
    width_m = cross_section(size).width_m if size else None
    return width_m / 0.0254 if width_m else None
