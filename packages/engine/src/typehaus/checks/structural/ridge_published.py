"""A ridge beam on posts, graded against its published allowable-load row.

The demand is the roof's design load over a tributary taken to the eave tails (half the
roof's plan depth across the ridge: conservative, since the knee walls take the tails). The
span is the centre-to-centre of the beam's bearing posts, as the maker's tables read it. The
deflection limit is IRC Table R301.7's L/240 for a gypsum (flexible) finish on the rafters.
"""

from __future__ import annotations

from math import hypot

from typehaus.checks._authoring import not_applicable, structural_advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.loads import DERIVED_AT_GROUND_SNOW_PSF, ROOF_DEAD_PSF, ROOF_SNOW_PSF
from typehaus.model.structure import Beam, Post
from typehaus.resolve.framing.profiles import cross_section

from .published_line_load import graded_against_published_line_load

_CID = "structural.ridge_published_span"
_DEFLECTION = "L/240"
_FT = 0.3048
_IN = 0.0254
_REACH_TOL_IN = 0.125


def _tributary_ft(roof) -> float:
    axis = 1 if roof.ridge_direction == "x" else 0
    values = [p[axis] for p in roof.footprint]
    return (max(values) - min(values)) / 2.0 / _FT


@check(Tier.STRUCTURAL, _CID)
def ridge_published_span(ctx: CheckContext) -> list[Finding]:
    """Each ridge beam authoring a ``published_span`` carries the roof within its row."""
    if ctx.plan is None:
        return []
    out: list[Finding] = []
    site = getattr(ctx.plan.project, "site", None)
    ground = getattr(site, "ground_snow_load_psf", None)
    for roof in ctx.model.roofs:
        uids = dict.fromkeys(m.parent_uid for m in roof.members if m.category == "ridge_beam")
        beams = [e for e in ctx.plan.all_elements()
                 if isinstance(e, Beam) and e.uid in uids and e.published_span is not None]
        for beam in beams:
            out.append(_grade(ctx, roof, beam, ground))
    if not out:
        return [not_applicable(_CID, "no ridge beam authors a published span row")]
    return out


def _grade(ctx: CheckContext, roof, beam: Beam, ground) -> Finding:
    tags = (roof.tag, beam.tag)
    posts = [ctx.plan.by_tag(ref) for ref in beam.bearing_refs]
    if len(posts) != 2 or not all(isinstance(p, Post) for p in posts):
        return structural_advisory(
            _CID, f"{beam.tag} names no two bearing posts, so its span is not derivable",
            tags, Result.UNKNOWN, code=beam.published_span.source)
    # A post short of the soffit is no bearing: the span read is moot until it reaches.
    soffit = min(m.z0_m for m in roof.members
                 if m.category == "ridge_beam" and m.parent_uid == beam.uid)
    tops = {s.tag: s.z1_m for s in ctx.model.solids if s.category == "column"}
    missing = [p.tag for p in posts if p.tag not in tops]
    if missing:
        return structural_advisory(
            _CID, f"{beam.tag}: {', '.join(missing)} resolved no solid, so its bearing "
                  "under the soffit is not derivable", tags, Result.UNKNOWN,
            code=beam.published_span.source)
    short = [f"{p.tag} {(soffit - tops[p.tag]) / _IN:.1f}\" short" for p in posts
             if abs(soffit - tops[p.tag]) > _REACH_TOL_IN * _IN]
    if short:
        return structural_advisory(
            _CID, f"{beam.tag} under {roof.tag} does not bear on its posts: "
                  f"{', '.join(short)} of the soffit", tags, Result.FAIL,
            "stand each post to the beam soffit (drop Post.height to derive it)",
            code=beam.published_span.source)
    (x0, y0), (x1, y1) = (p.position.xy_m for p in posts)
    span_ft = hypot(x1 - x0, y1 - y0) / _FT
    bearing_in = min(cross_section(p.size).width_m for p in posts) / _IN
    trib = _tributary_ft(roof)
    demand: float | str = (
        (ROOF_SNOW_PSF + ROOF_DEAD_PSF) * trib
        if ground is not None and abs(float(ground) - DERIVED_AT_GROUND_SNOW_PSF) < 1e-6
        else "the roof load figures are derived at 50 psf ground snow only")
    return graded_against_published_line_load(
        _CID, f"ridge beam {beam.tag} under {roof.tag}", tags, span_ft, beam.published_span,
        beam.size, demand, bearing_in=bearing_in, bearing_on="its posts",
        deflection_limit=_DEFLECTION,
        load_basis=f"D {ROOF_DEAD_PSF:g} + S {ROOF_SNOW_PSF:g} psf x {trib:.2f}' to the eave "
                   "tails")
