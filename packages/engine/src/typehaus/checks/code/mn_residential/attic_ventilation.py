"""R806.2 attic ventilation — net free area against the vented attic floor.

The requirement is an *area* ratio, which is why ``EaveSoffit.vented`` alone could never
answer it: a vented soffit is not a quantity. The net free area printed on the product is,
and R806.2 divides the sum of it by the attic floor it ventilates.

A roof's vented eave is nested: ``Roof.eave_trim.soffit_vented``. The walk therefore starts
at every plan roof, and the run lengths come from that roof's resolved soffit panels and
ridge run, since a nested trim carries no geometry of its own.

The rule's real subtlety is scope. An unvented (conditioned) roof assembly is a different
compliance path entirely — R806.5, insulation against the deck, no ventilation at all — and
demanding a 1/150 ratio of one would be applying the wrong section. So an assembly with no
vented eave anywhere scope-passes naming that, rather than failing.
"""

from __future__ import annotations

from typehaus.checks._authoring import not_applicable, passed
from typehaus.checks.code.mn_residential._common import _fail, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.library.trim._image_ii import PROFILE_VENT_NFA_IN2_PER_FT
from typehaus.model.spatial import Roof
from typehaus.model.trim import EaveTrim
from typehaus.resolve.roof_edge_geometry import roof_ridge_run
from typehaus.resolve.roof_geometry import roof_bearing_footprint, roof_ceiling_area_m2
from typehaus.resolve.roof_shingle_ridge import shingle_ridge_layout
from typehaus.resolve.roof_vent_paths import (
    VENT_SPACE_M,
    bay_vent,
    ridge_nfa_in2_per_ft,
    soffit_nfa_in2_per_ft,
    vented_soffits_by_roof,
)
from typehaus.resolve.roof_vent_paths import (
    VENTED_SOFFIT as _VENTED_SOFFIT,
)

_BASE_RATIO = 1 / 150.0   # R806.2 default
_REDUCED_RATIO = 1 / 300.0  # R806.2 exception 2, with balanced upper/lower distribution
_MIN_UPPER_FRACTION = 0.40  # ...40-50% of the area in the upper portion
_MAX_UPPER_FRACTION = 0.50
_IN2_PER_M2 = 1550.0031
_M_PER_FT = 0.3048
_M2_PER_SF = 0.09290304
_PROFILE_VENT = "ridge:profile-vent"  # resolve/roof_ridge_trim.py, the RDM p. 41 vented peak


@check(Tier.CODE, "code.R806_2_attic_ventilation")
def attic_ventilation(ctx: CheckContext) -> list[Finding]:
    """R806.2 — vented attic net free area is 1/150 of the attic floor, or 1/300 if balanced."""
    cid, code = "code.R806_2_attic_ventilation", "R806.2"
    resolved = {roof.tag: roof for roof in ctx.model.roofs if roof.footprint}
    if not resolved:
        return [_unknown(cid, "no roofs resolve, so there is no attic to ventilate", (), code)]

    by_roof = vented_soffits_by_roof(ctx.plan, ctx.model)
    if None in by_roof:
        tags = tuple(soffit.tag for soffit in by_roof[None])
        return [_unknown(cid, f"vented soffit {', '.join(tags)} runs along no roof's edge, so the "
                         "attic it ventilates is not known", tags, code)]
    soffits = [soffit for run in by_roof.values() for soffit in run]
    vented_pairs = []
    for tag, trim in _vented_roofs(ctx):
        if tag not in resolved:
            return [_unknown(cid, f"the vented eave on {tag} resolves no roof, so there is no "
                             "attic to ventilate", (tag,), code)]
        vented_pairs.append((resolved[tag], trim))
    if not soffits and not vented_pairs:
        return [_pass(cid, "no vented eave is authored — the roof assemblies are unvented "
                      "(R806.5 insulation against the deck), which R806.2 does not govern",
                      code)]

    vented = dict.fromkeys([*(roof.tag for roof, _ in vented_pairs), *by_roof])
    attic_roofs = [resolved[tag] for tag in vented]
    attic_m2 = 0.0
    for roof in attic_roofs:
        area = roof_ceiling_area_m2(ctx.model, roof)
        if area is None:
            return [_unknown(cid, f"the attic floor over {roof.tag} does not resolve (no bearing "
                             "footprint or pitch), so R806.2 has no area to divide", (roof.tag,),
                             code)]
        attic_m2 += area
    if attic_m2 <= 1e-9:
        return [_unknown(cid, "roof footprints resolve no attic floor to ventilate", (), code)]

    intake_in2, exhaust_in2, unrated = _vent_areas(ctx.model, vented_pairs, soffits)
    total_in2 = intake_in2 + exhaust_in2
    attic_sf = attic_m2 / _M2_PER_SF
    required_base = attic_m2 * _IN2_PER_M2 * _BASE_RATIO
    if total_in2 + 1e-6 >= required_base:
        # Unrated runs can only add, so a known total that clears 1/150 is a real PASS.
        return [_pass(cid, f"{total_in2:.0f} in² net free area over {attic_sf:.0f} sf of attic "
                      f"(>= 1/150 = {required_base:.0f} in²)", code)]
    if unrated:
        labels = ", ".join(f"{tag} {what}" for tag, what in unrated)
        tags = tuple(sorted({tag for tag, _ in unrated}))
        return [_unknown(cid, f"{total_in2:.0f} in² known against 1/150 = {required_base:.0f} "
                         f"in²; these runs state no net free area per foot: {labels}", tags, code)]

    required_reduced = attic_m2 * _IN2_PER_M2 * _REDUCED_RATIO
    upper_fraction = exhaust_in2 / total_in2 if total_in2 > 1e-9 else 0.0
    balanced = _MIN_UPPER_FRACTION <= upper_fraction <= _MAX_UPPER_FRACTION
    if total_in2 + 1e-6 >= required_reduced and balanced:
        return [_pass(cid, f"{total_in2:.0f} in² net free area with {upper_fraction:.0%} in "
                      f"the upper portion — R806.2 exception 2's 1/300 = "
                      f"{required_reduced:.0f} in²", code)]
    detail = (f"{total_in2:.0f} in² net free area over {attic_sf:.0f} sf of attic; R806.2 "
              f"requires {required_base:.0f} in² (1/150), or {required_reduced:.0f} in² (1/300) "
              f"with 40-50% of it in the upper portion — this roof has "
              f"{upper_fraction:.0%} up high")
    return [_fail(cid, f"attic ventilation short: {detail}",
                  tuple(sorted({roof.tag for roof in attic_roofs})), code)]


def _vented_roofs(ctx: CheckContext) -> list[tuple[str, EaveTrim]]:
    """Every plan roof whose nested eave trim is vented, as (tag, trim)."""
    return [(element.tag, element.eave_trim) for element in ctx.plan.all_elements()
            if isinstance(element, Roof) and element.eave_trim is not None
            and element.eave_trim.soffit_vented]


def _run_length_m(run) -> float:
    points = [p.xy_m for p in getattr(run, "path", ())]
    # Pairwise along the path: ``points[1:]`` is one shorter on purpose.
    return sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
               for a, b in zip(points, points[1:], strict=False))


def _vent_areas(model, pairs, soffits) -> tuple[float, float, list[tuple[str, str]]]:
    """Intake and exhaust net free area in in², and every vent run stating no rating.

    Each rating is per foot, so lengths come from the resolved geometry: a roof's vented soffit
    panels (the eave and rake runs its trim closes) and its ridge over the attic (the bearing
    footprint: the run past a gable overhang vents nothing). A ridge with no authored rating
    takes its Profile Vent's printed one. Ratings derive in ``resolve/roof_vent_paths``. An
    unrated run is reported, never counted as zero.
    """
    intake, exhaust = 0.0, 0.0
    unrated: list[tuple[str, str]] = []
    for roof, trim in pairs:
        soffit_ft = sum(m.length_m for m in roof.members
                        if m.connection == _VENTED_SOFFIT) / _M_PER_FT
        if soffit_ft > 0:
            soffit = soffit_nfa_in2_per_ft(model.plan, roof, trim)
            # A path's NFA is its narrowest element: where a rafter bay carries the air, the
            # baffle's per-bay rating caps the soffit's share (resolve/roof_vent_paths).
            bay = bay_vent(model.plan, roof, trim)
            if soffit is not None and bay is not None and bay.intake_in2 is not None:
                soffit = min(soffit, bay.intake_in2 / (bay.spacing_m / _M_PER_FT))
            if soffit is None:
                unrated.append((roof.tag, "soffit net free area"))
            else:
                intake += soffit * soffit_ft
        ridge = roof_ridge_run(roof)
        if ridge is not None:
            rating = ridge_nfa_in2_per_ft(model.plan, trim)
            if rating is None and any(m.connection == _PROFILE_VENT for m in roof.members):
                rating = PROFILE_VENT_NFA_IN2_PER_FT
            layout = shingle_ridge_layout(model, roof)
            if rating is None:
                unrated.append((roof.tag, "ridge vent net free area"))
            elif layout is not None and layout.undimensioned:
                unrated.append((roof.tag, "ridge vent slot dimensions"))
            else:
                exhaust += rating * _ridge_over_attic_m(model, roof, ridge, layout) / _M_PER_FT
    for soffit in soffits:
        if soffit.net_free_area_in2_per_ft is None:
            unrated.append((soffit.tag, "net free area"))
        else:
            intake += soffit.net_free_area_in2_per_ft * _run_length_m(soffit) / _M_PER_FT
    return intake, exhaust, unrated


def _ridge_over_attic_m(model, roof, ridge, layout) -> float:
    """The ridge run clipped to the bearing footprint's extent along it, and to the slot where
    a shingle ridge vents (the air passes only where the deck is cut)."""
    axis = 0 if roof.ridge_direction == "x" else 1
    start, end = ridge.p0[axis], ridge.p1[axis]
    if layout is not None:
        if layout.slot is None:
            return 0.0
        sign = 1.0 if end >= start else -1.0
        start, end = (start + sign * s for s in layout.slot)
    lo, hi = sorted((start, end))
    footprint = roof_bearing_footprint(model, roof)
    if footprint is not None:
        lo = max(lo, min(p[axis] for p in footprint))
        hi = min(hi, max(p[axis] for p in footprint))
    return max(hi - lo, 0.0)


@check(Tier.CODE, "code.R806_3_vent_space")
def vent_space(ctx: CheckContext) -> list[Finding]:
    """R806.3 — 1" of air over the insulation in every vented rafter bay, soffit to ridge."""
    cid, code = "code.R806_3_vent_space", "R806.3"
    out: list[Finding] = []
    for element in ctx.plan.all_elements():
        trim = getattr(element, "eave_trim", None)
        if not isinstance(element, Roof) or trim is None or not trim.soffit_vented:
            continue
        resolved = next((r for r in ctx.model.roofs if r.tag == element.tag), None)
        if resolved is None or ctx.plan.library.resolve_assembly(element.assembly or "") is None:
            out.append(_unknown(cid, f"{element.tag}: its assembly does not resolve, so its "
                                "rafter bays are unread", (element.tag,), code))
            continue
        bay = bay_vent(ctx.plan, resolved, trim)
        if bay is None:
            continue  # no insulated rafter bays: the attic floor carries the insulation
        space_in = bay.space_m / 0.0254
        intake = ("unrated" if bay.intake_in2 is None
                  else f"{bay.intake_in2:.1f} in² effective intake per bay")
        if bay.space_m + 1e-6 < VENT_SPACE_M:
            out.append(_fail(cid, f"{element.tag}: {space_in:.2f}\" of air over the rafter "
                             "fill, short of R806.3's 1\"", (element.tag,), code))
        else:
            out.append(_pass(cid, f"{element.tag}: {space_in:.2f}\" of air over the fill in "
                             f"every {bay.spacing_m / 0.0254:.0f}\" bay ({intake})", code))
        # A dormer's header cuts the bays above it off their soffit. Where the header meets
        # the flat ceiling's joists, in plan and in height, those bays open into the attic
        # over it: their air is the attic's, graded by R806.2's net free area.
        for o in getattr(ctx.model, "roof_openings", ()):
            if o.host_roof != element.tag:
                continue
            bays = round(o.header_span_m / bay.spacing_m)
            what = f"{element.tag}: the {bays} bays above {o.dormer}'s header"
            tags = (element.tag, o.dormer)
            if not _header_at_attic_floor(resolved, o.dormer):
                out.append(_unknown(cid, f"{what} have no soffit under them, and no intake "
                                    "through the header is modelled", tags, code))
                continue
            attic = attic_ventilation(ctx)[0]
            said = f"{what} open into the attic over the flat ceiling, vented with it: "
            if attic.result is Result.PASS:
                out.append(passed(cid, said + attic.message, tags, code=code))
            elif attic.result is Result.FAIL:
                out.append(_fail(cid, said + attic.message, tags, code))
            else:
                out.append(_unknown(cid, said + "the attic's net free area is not graded ("
                                    + attic.message + ")", tags, code))
    if not out:
        return [not_applicable(cid, "no vented roof fills its rafter bays, so no bay vent "
                               "path to keep open", code=code)]
    return out


#: How far a ceiling joist's end may stand off a dormer header and still meet it.
_HEADER_REACH_M = 0.15
#: ...and the header's depth must overlap the joists' in height, to this tolerance.
_Z_TOL_M = 0.5 * 0.0254


def _header_at_attic_floor(roof, dormer: str) -> bool:
    """Every ceiling joist across the header's span starts at it: the bays above are attic."""
    from shapely.geometry import LineString

    headers = [m for m in roof.members if m.child_key.startswith(f"opening-{dormer}-header")]
    joists = [m for m in roof.members if m.child_key.startswith("ceiling-joist")]
    if not headers or not joists:
        return False
    line = LineString([headers[0].p0[:2], headers[0].p1[:2]])
    lo, hi = line.bounds[0:2], line.bounds[2:4]
    along = 0 if hi[0] - lo[0] >= hi[1] - lo[1] else 1
    across = [j for j in joists if lo[along] < j.p0[along] < hi[along]]
    h = headers[0]
    return bool(across) and all(
        LineString([j.p0[:2], j.p1[:2]]).distance(line) <= _HEADER_REACH_M
        and j.z0_m < h.z1_m + _Z_TOL_M and h.z0_m < j.z1_m + _Z_TOL_M for j in across)
