"""A sawn wood post under a dropped ridge beam — ``ridge_post/<post tag>``.

A Cape's ridge beam bears on posts standing on the upper deck. The beam has a published row
(``structural.ridge_published_span``); the post under it has none, since no residential
table publishes a column, so it is graded here: NDS 2018 §3.7 column stability, dry
service, pinned at head and foot, at the species and grade its ``Post.assembly`` names.

**The grade is authored, never assumed.** A post whose material states no
``Material.stress_grade`` in :data:`TIMBER_DRY` is INCOMPLETE naming the gap: a 6x6 of unnamed
stock reads anywhere from SPF's to DF-L's Fc, and that spread decides this check.

**The load is the ridge check's own**: ``ROOF_DEAD_PSF + ROOF_SNOW_PSF`` over the roof's
half plan depth to the eave tails (:func:`ridge_tributary_ft`), times half of each beam's
post-to-post span, plus the post's own weight. One roof, one ridge load.

Oracle: ``houses/starter/notes/cape_basis.md`` §3; ``tests/test_ridge_post_calcs.py``.
"""

from __future__ import annotations

import math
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
from typehaus.engineering.nds import column_stability, structural_stock
from typehaus.engineering.registry import calc, keys, oracled_by
from typehaus.loads import DERIVED_AT_GROUND_SNOW_PSF, ROOF_DEAD_PSF, ROOF_SNOW_PSF

KIND = "ridge_post"
#: 1: the kind as introduced, 2026-12-19.
BASIS_VERSION = "1"
BASIS = ("AWC NDS 2018 §3.7.1 (column stability, K_e 1.0), Table 4.3.1 (C_D 1.15 snow), "
         "Supplement Table 4D (Posts and Timbers, dry service); ASCE 7-16 §2.4.1(3) D + S")
oracled_by(KIND, Oracle(note="cape_basis.md", section="§3",
                        test="tests/test_ridge_post_calcs.py"))

#: NDS 2018 Supplement Table 4D, Posts and Timbers, dry service: (Fc psi, E_min psi, row).
#: Keyed on the ``Material.stress_grade`` of the post's STRUCTURE layer.
TIMBER_DRY = {
    "Douglas Fir-Larch No. 2": (700.0, 470_000.0, "Douglas Fir-Larch No. 2, Posts and Timbers"),
}
#: Table 4D's size class: 5" x 5" nominal and larger (4.5" dressed).
MIN_TIMBER_IN = 4.5
CD_SNOW = 1.15
SLENDERNESS_LIMIT = 50.0
_FT = 0.3048
_IN = 0.0254
_KG_M3_TO_PCF = 0.0624279606


def ridge_tributary_ft(roof: Any) -> float:
    """Half the roof's plan depth across its ridge, to the eave tails — a bound, since the
    knee walls take the tails."""
    axis = 1 if roof.ridge_direction == "x" else 0
    values = [p[axis] for p in roof.footprint]
    return (max(values) - min(values)) / 2.0 / _FT


def ridge_beams(ctx: EngineeringContext) -> list[tuple[Any, Any]]:
    """(roof, beam) for every ridge beam the model resolves under a roof."""
    from typehaus.model.structure import Beam

    beams = {e.uid: e for e in ctx.plan.all_elements() if isinstance(e, Beam)}
    out = []
    for roof in ctx.model.roofs:
        uids = dict.fromkeys(m.parent_uid for m in roof.members if m.category == "ridge_beam")
        out += [(roof, beams[uid]) for uid in uids if uid in beams]
    return out


def _wood_posts(ctx: EngineeringContext) -> dict[str, list[tuple[Any, Any]]]:
    """Post tag -> the (roof, beam) pairs bearing on it; steel posts and ``wood_roof_post``'s
    have records of their own."""
    from typehaus.engineering.wood_roof_post import enumerate_posts
    from typehaus.model.structure import Post
    from typehaus.resolve.framing.profiles import cross_section

    graded_wet = set(enumerate_posts(ctx))
    out: dict[str, list[tuple[Any, Any]]] = {}
    for roof, beam in ridge_beams(ctx):
        for ref in beam.bearing_refs or ():
            post = ctx.plan.by_tag(ref)
            if not isinstance(post, Post) or cross_section(post.size).shape.startswith("hss") \
                    or ref in graded_wet:
                continue
            out.setdefault(ref, []).append((roof, beam))
    return out


@keys(KIND)
def enumerate_ridge_posts(ctx: EngineeringContext) -> list[str]:
    return sorted(_wood_posts(ctx))


@calc(KIND)
def compute(ctx: EngineeringContext) -> list[EngineeringRecord]:
    return [_one(ctx, tag, pairs) for tag, pairs in sorted(_wood_posts(ctx).items())]


def ridge_post_axial_lb(ctx: EngineeringContext, tag: str) -> float | None:
    """The axial a ridge post's record grades, or ``None`` where it grades none."""
    record = next((r for r in compute(ctx) if r.key == tag), None)
    return None if record is None or record.status is Status.INCOMPLETE \
        else record.value("axial_lb")


def _other_beams(ctx: EngineeringContext, tag: str, ridges: set[str]) -> list[str]:
    """Beams bearing on the post that are no ridge beam: their load is not in its demand."""
    from typehaus.model.structure import Beam

    return sorted(e.tag for e in ctx.plan.all_elements() if isinstance(e, Beam)
                  and tag in (e.bearing_refs or ()) and e.tag not in ridges)


def _span_ft(ctx: EngineeringContext, beam: Any) -> float | None:
    posts = [ctx.plan.by_tag(ref) for ref in beam.bearing_refs or ()]
    if len(posts) != 2 or any(getattr(p, "position", None) is None for p in posts):
        return None
    (x0, y0), (x1, y1) = (p.position.xy_m for p in posts)
    return math.hypot(x1 - x0, y1 - y0) / _FT


def _one(ctx: EngineeringContext, tag: str, pairs: list[tuple[Any, Any]]) -> EngineeringRecord:
    from typehaus.resolve.framing.profiles import cross_section

    post = ctx.plan.by_tag(tag)
    ident = item_id(KIND, tag)
    tags = (tag, *sorted({beam.tag for _roof, beam in pairs}))
    material, grade, stated = structural_stock(ctx, post.assembly)
    row = TIMBER_DRY.get(grade or "")
    section = cross_section(post.size)
    width_in, depth_in = section.width_m / _IN, (section.depth_m or section.width_m) / _IN
    least_in = min(width_in, depth_in)
    solid = next((s for s in ctx.model.solids if s.category == "column" and s.tag == tag), None)
    spans = [_span_ft(ctx, beam) for _roof, beam in pairs]
    site = getattr(ctx.plan.project, "site", None)
    ground = getattr(site, "ground_snow_load_psf", None)
    others = _other_beams(ctx, tag, {beam.tag for _roof, beam in pairs})
    missing = [text for ok, text in (
        (row is not None, f"a species and grade that NDS Table 4D is read for here: "
                          f"Material.stress_grade on what Post.assembly names (it is "
                          f"{stated}; known: {', '.join(TIMBER_DRY)})"),
        (least_in >= MIN_TIMBER_IN, f"a Posts-and-Timbers section (5x5 and up); {post.size} "
                                    f"is dimension lumber, Table 4A"),
        (solid is not None, "a resolved column solid for the post's height"),
        (all(s is not None for s in spans), "two bearing posts on every ridge beam it carries"),
        (not others, f"the load {', '.join(others)} brings: only a ridge beam's is worked here"),
        (ground is not None and abs(float(ground) - DERIVED_AT_GROUND_SNOW_PSF) < 1e-6,
         "a ground snow the roof load figures are derived at (50 psf)"),
    ) if not ok]
    if missing:
        return EngineeringRecord(item_id=ident, kind=KIND, key=tag, basis_version=BASIS_VERSION,
                                 basis=BASIS, status=Status.INCOMPLETE,
                                 summary=f"{tag}: the ridge post could not be graded",
                                 missing=tuple(missing), element_tags=tags)
    assert row is not None and solid is not None
    fc, emin, row_name = row
    length_in = (solid.z1_m - solid.z0_m) / _IN
    area = width_in * depth_in
    density_pcf = (getattr(material, "density", None) or 0.0) * _KG_M3_TO_PCF
    own_lb = density_pcf * area / 144.0 * length_in / 12.0
    shares = []
    for (roof, beam), span in zip(pairs, spans, strict=True):
        plf = (ROOF_DEAD_PSF + ROOF_SNOW_PSF) * ridge_tributary_ft(roof)
        shares.append((beam.tag, plf, span, plf * span / 2.0))
    axial = sum(s[3] for s in shares) + own_lb
    fc_star = fc * CD_SNOW
    fce, cp = column_stability(length_in, least_in, fc_star, emin)
    capacity = fc_star * cp * area
    slender = length_in / least_in
    load_text = " + ".join(f"{b} {plf:,.0f} plf x {span:.2f}'/2" for b, plf, span, _ in shares)
    states = (
        LimitState("slenderness l_e/d, §3.7.1.4", slender, SLENDERNESS_LIMIT, "",
                   f"K_e 1.0 x {length_in:.2f}\" / d {least_in:.2f}\"", is_detailing=True),
        LimitState("axial, column stability §3.7.1", axial, capacity, "lb",
                   f"{row_name}: F_c {fc:g} x C_D {CD_SNOW} = F_c* {fc_star:.0f} psi; "
                   f"F_cE 0.822 x {emin:,.0f} / {slender:.2f}^2 = {fce:.0f} psi; C_P {cp:.3f}; "
                   f"P' {fc_star * cp:.0f} psi x {area:.2f} in2. Demand: {load_text} "
                   f"(D {ROOF_DEAD_PSF:g} + S {ROOF_SNOW_PSF:g} psf to the eave tails) "
                   f"+ the post's own {own_lb:.0f} lb",
                   combination="ASCE 7-16 §2.4.1(3) D + S",
                   combination_factors=(("D", 1.0), ("S", 1.0))),
    )
    inputs = (Quantity("axial_lb", axial, "lb", 1.0),
              Quantity("length_in", length_in, "in", 0.01),
              Quantity("least_dimension_in", least_in, "in", 0.01),
              Quantity("area_in2", area, "in2", 0.01),
              Quantity("fc_psi", fc, "psi", 1.0),
              Quantity("emin_psi", emin, "psi", 1000.0))
    notes = (f"THE GRADE IS AUTHORED on {tag}'s assembly ({material.tag}): stock bought as "
             f"{row_name}, stamped, dry interior service.",
             "The head and foot are held laterally by the beam's straps and the deck; no "
             "lateral load reaches an interior post, so it is graded for axial alone.")
    worst = states[1]
    return EngineeringRecord(
        item_id=ident, kind=KIND, key=tag, basis_version=BASIS_VERSION, basis=BASIS,
        status=Status.OVER if any(not s.ok for s in states) else Status.OK,
        summary=(f"{tag}: {post.size} {row_name}, {length_in:.2f}\" pinned — axial "
                 f"{worst.demand:,.0f} lb against {worst.capacity:,.0f} lb "
                 f"({worst.demand / worst.capacity:.2f})"),
        inputs=inputs, limit_states=states, notes=notes, element_tags=tags)
