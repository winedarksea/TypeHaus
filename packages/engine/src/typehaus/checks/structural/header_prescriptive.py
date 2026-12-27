"""``structural.header_prescriptive`` — a wall header graded against the beam maker's own table.

Past 8' the IRC's table stops and something else has to answer. Until 2026-09-11 that was
always an engineering item, which was right for a one-off beam and wrong for the ordinary
case: an LVL over a garage door is a row in the supplier's own header table, and reading it
is a prescriptive act. An authored ``Door.published_span`` is that read;
``checks/structural/published.py`` grades against it and refuses the row when the model
drifts away from what it was read at. A house that authors neither the row nor the beam
gets UNKNOWN with the hint.

Within 8' R602.7 answers, so an opening there is graded only when it opts out of the table
by authoring BOTH an LVL ``header_spec`` and the ``published_span`` that sizes it.

Either way the read is graded on the header's whole clear span (a pocket's cavity
included), and refused while ``resolve/header_loads.py`` finds a point load inside it:
header guides are uniform load only. A row that states no load is read only at 50 psf ground
snow (``published.unstated_load``). A load-table row that also states the member's shear
(``PublishedSpan.shear_lb``) takes a beam's end there, sized by ``resolve/header_points.py``.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result, not_applicable, unknown
from typehaus.resolve.framing.tables import ENGINEERED_LVL
from typehaus.resolve.roof_snow import ground_snow_psf

from .header_spans import _pack, published_read, published_stations
from .published import UNSTATED_LOAD_FIX, graded_against_published, unstated_load
from .published_line_load import graded_against_published_line_load

_CID = "structural.header_prescriptive"
_PRESCRIPTIVE_SPAN_M = 8.0 * 0.3048
_STUD_FACE_IN = 1.5  # a 2x jack's face along the wall: one jack, 1 1/2" of bearing


@check(Tier.STRUCTURAL, _CID)
def header_within_prescriptive(ctx: CheckContext) -> list[Finding]:
    """Grade an authored header-table read, and flag a header past R602.7 with none."""
    from typehaus.resolve.framing.tables import flat_header_member, header_profile_from_spec
    from typehaus.resolve.header_loads import LoadIndex

    out: list[Finding] = []
    index = None
    for op in ctx.model.openings:
        source = ctx.plan.by_tag(op.tag) if ctx.plan is not None else None
        spec = getattr(source, "header_spec", None)
        published = getattr(source, "published_span", None)
        wide = op.width_m > _PRESCRIPTIVE_SPAN_M
        if not wide:
            if (spec is None or published is None or flat_header_member(spec) is not None
                    or header_profile_from_spec(spec) is None):
                continue
        else:
            if spec is None and source is not None:
                type_ref = getattr(source, "type_ref", None)
                door_type = ctx.plan.by_tag(type_ref) if type_ref else None
                spec = getattr(door_type, "header_spec", None)
            if spec is None:
                out.append(_advisory(
                    _CID, f"opening {op.tag} is {op.width_m * 3.281:.1f}' wide, past IRC "
                    f"R602.7's table, and no header size is authored for it{_stand_in(ctx, op)}",
                    (op.tag,),
                    Result.UNKNOWN, code="IRC R602.7",
                    fix_hint="author Door.header_spec (or DoorType.header_spec) with the "
                             "beam, and Door.published_span with the table row that sizes it"))
                continue
        span_ft = op.width_m / 0.3048
        if ctx.plan is not None:
            index = index or LoadIndex.of(ctx.plan, ctx.model)
            span_ft, points = published_read(ctx, op, index)
            if (points and published is not None
                    and (published.capacity_plf is None or published.shear_lb is None)):
                out.append(_advisory(
                    _CID, f"opening {op.tag}, headed with {spec}: the published row is "
                    f"uniform load only and point load(s) {', '.join(points)} bear inside "
                    f"its {span_ft:.2f}' span", (op.tag,), Result.UNKNOWN,
                    code=published.source,
                    fix_hint="move the opening so the point lands on its jamb pack, or "
                             "carry the header as an engineered item"))
                continue
        if published is not None and published.capacity_plf is not None:
            out.append(_line_load_read(ctx, op, index, spec, published, span_ft))
            continue
        ground = None if ctx.plan is None else ground_snow_psf(ctx.plan)
        if (gap := unstated_load(published, ground)) is not None:
            out.append(_advisory(_CID, f"opening {op.tag}, headed with {spec}: {gap}", (op.tag,),
                                 Result.UNKNOWN, code=published.source,
                                 fix_hint=UNSTATED_LOAD_FIX))
            continue
        out.append(graded_against_published(
            _CID, f"opening {op.tag}, headed with {spec}", (op.tag,), span_ft, published,
            spec,
            # ** THE LOAD BASIS THE ROW IS INDEXED AT HAS TO BE ANSWERED, AND THIS CHECK
            # CANNOT TELL ROOF FROM FLOOR. ** So it answers with the LARGER of the two
            # (`_wide_header_demand_psf`), the safe direction on an allowable, and with the
            # REASON where there is no roof load: an unverified guard is UNKNOWN, not a
            # silent PASS (2026-09-18).
            demand_psf=_wide_header_demand_psf(ctx),
            structure_width_ft=_structure_width_ft(ctx, op, index, published),
            bearing_in=_jack_bearing_in(ctx, op),
            fix=("author Door.published_span with the manufacturer's header-table row "
                 "that sizes this beam, or leave the opening to an engineered design") if wide
            else ("re-read the manufacturer's header-table row at the model's own "
                  "condition, or drop header_spec and let R602.7 size the header")))
    if not out:
        widest = max((op.width_m for op in ctx.model.openings), default=0.0) / 0.3048
        return [not_applicable(_CID, f"no opening is wider than 8' (widest {widest:.1f}' of "
                                     f"{len(ctx.model.openings)}) and none opts out of IRC "
                                     "R602.7 with a published header read", code="IRC R602.7")]
    return out


def _framed_header(ctx, op):
    return next((m for m in getattr(ctx.model.wall(op.host_wall), "members", ())
                 if m.category == "header" and m.opening_tag == op.tag), None)


def _stand_in(ctx, op) -> str:
    """What the framing and the take-off carry where no one has chosen the header."""
    header = _framed_header(ctx, op)
    if header is None or header.profile != ENGINEERED_LVL:
        return ""
    depth_in = (header.z1_m - header.z0_m) / 0.0254
    return (f"; the framing and the take-off carry a {depth_in:g}\" deep {ENGINEERED_LVL} in "
            "its place, drawn at span/20 and sized by nobody")


def _jack_bearing_in(ctx, op) -> float | None:
    """The framed jacks' bearing under ``op``'s header (the row's trimmer count), inches."""
    header = _framed_header(ctx, op)
    return (None if header is None
            else _pack(ctx.model.wall(op.host_wall), header)[0] * _STUD_FACE_IN)


def _structure_width_ft(ctx, op, index, published) -> float | None:
    """The derived building width at ``op`` (feet), asked for only by a row that states one."""
    if published is None or published.structure_width_ft is None or index is None:
        return None
    wall = ctx.model.wall(op.host_wall)
    if wall is None:
        return None
    lo, hi = published_stations(ctx, op)
    width_m = index.condition(wall, lo, hi).building_width_m
    return None if width_m is None else width_m / 0.3048


def _line_load_read(ctx, op, index, spec, published, span_ft: float) -> Finding:
    """A load-table row: the demand is the derived plf and the span runs to the jack centres."""
    from typehaus.resolve.beam_takedown import TOTAL_COMBOS, Load
    from typehaus.resolve.header_line_load import header_line_load
    from typehaus.resolve.header_points import points_on_header, with_points

    wall = ctx.model.wall(op.host_wall)
    header = _framed_header(ctx, op)
    if header is None:
        return unknown(_CID, f"opening {op.tag} quotes a header load-table row, and its host wall "
                       f"{op.host_wall} frames no header to read it for", (op.tag,),
                       code="IRC R602.7",
                       fix="host the opening in a framed wall, or drop its published_span")
    jacks, _cripples = _pack(wall, header)
    bearing_in = jacks * _STUD_FACE_IN
    lo, hi = published_stations(ctx, op)
    condition = index.condition(wall, lo, hi)
    points = points_on_header(ctx, wall, condition.point_loads, lo, hi)
    load = points if isinstance(points, str) else header_line_load(
        ctx, index, wall, replace(condition, point_loads=()), (lo, hi))
    if isinstance(load, str):
        return graded_against_published_line_load(_CID, f"opening {op.tag}, headed with {spec}",
                                                  (op.tag,), span_ft, published, spec, load,
                                                  bearing_in=bearing_in)
    half = bearing_in / 2 * 0.0254
    demand, shear = with_points(Load(lo - half, hi + half, load.dead_plf, load.live_plf,
                                     load.snow_plf, "line"), points)
    beams = "".join(f"with {p.what} {max(p.of(f) for f in TOTAL_COMBOS):,.0f} lb at "
                    f"{(p.lo - lo + half) / 0.3048:.1f}', the uniform load of equal moment or "
                    "deflection; " for p in points)
    return graded_against_published_line_load(
        _CID, f"opening {op.tag}, headed with {spec}", (op.tag,), span_ft + bearing_in / 12,
        published, spec, demand if points else load.governing_plf, bearing_in=bearing_in,
        shear_lb=shear, points=bool(points),
        load_basis=f"{beams}D {load.dead_plf:,.0f} + L {load.live_plf:,.0f} + "
                   f"S {load.snow_plf:,.0f} plf: {load.basis}")


def _wide_header_demand_psf(ctx: CheckContext) -> float | str:
    """The uniform load a header read is compared against where the check cannot tell roof from
    floor: the larger. Else why there is none."""
    from typehaus.loads import FLOOR_TOTAL_LOAD_PSF
    from typehaus.resolve.roof_snow import roof_load

    load = roof_load(ctx.plan)
    return load if isinstance(load, str) else max(load.total_psf, FLOOR_TOTAL_LOAD_PSF)
