"""Snow-related structural screens: sliding discharge, and rafter spans at the snow load.

Both are the same class of answer the sibling structural checks give — a prescriptive table
lookup or a geometric screen, labeled "[advisory, not engineering]" and never presented as a
design. What is new here is that they are the *snow* cases the roof framing sheet explicitly
disclaims (``emit/draw/roofframingplan.py``): that sheet prints Pg and Pf and says drift,
sliding and unbalanced cases are the engineer's. This module takes exactly one of those back
— whether a sliding-snow *exposure* exists and whether retention was authored for it — and
leaves the rest where the sheet put it.
"""

from __future__ import annotations

from typehaus.checks._authoring import engineered as _engineered
from typehaus.checks._authoring import not_applicable
from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.published import drift_reason, graded_against_published
from typehaus.engineering import item_id
from typehaus.findings import Finding, Result
from typehaus.model.enums import ConnectorKind
from typehaus.quantities import M_PER_FT as _M_PER_FT
from typehaus.resolve.framing.roof_ridge_closure import RIDGE_PLATE_CONNECTION
from typehaus.resolve.roof_geometry import roof_bearing_walls
from typehaus.resolve.roof_snow import ground_snow_psf, roof_load

# How far downslope of an eave sliding snow is assumed to land. A documented heuristic, not a
# computed trajectory: a real one needs the slope, the surface friction, the snow density and
# the release depth, none of which the model carries. The rule below is deliberately coarse
# and deliberately conservative — snow off a taller roof reaches at least a body-length out,
# roughly as far as it fell, and past about 15' the assumption stops being defensible at all.
_MIN_REACH_FT = 6.0
_MAX_REACH_FT = 15.0

# Allowable rafter spans (ft), SPF #2, at 50 psf ground snow, from the IRC R802.4.1 rafter
# span tables. Keyed by (profile, o.c. spacing) because a rafter table is published per
# spacing and interpolating between two published rows is not a lookup, it is a design.
# Engineered profiles (I-joist, LVL, PSL) are deliberately absent: they are sized by their
# manufacturer's software against the actual load case, so they resolve UNKNOWN below rather
# than borrowing a sawn-lumber row.
#: The table's ground snow columns transcribed here. A site between two reads the next one up.
_RAFTER_SNOW_COLUMNS_PSF = (50.0,)
#: The one ground snow a published roof row with no ``load_psf`` is believed at.
_UNSTATED_ROW_SNOW_PSF = 50.0
_RAFTER_SPAN_FT: dict[tuple[str, float], float] = {
    ("2x6", 16.0): 9.1,
    ("2x8", 16.0): 11.5,
    ("2x10", 16.0): 14.1,
    ("2x12", 16.0): 16.3,
    ("2x6", 24.0): 7.4,
    ("2x8", 24.0): 9.5,
    ("2x10", 24.0): 11.5,
    ("2x12", 24.0): 13.4,
}


# --- sliding snow ---------------------------------------------------------------------


def _bbox(points) -> tuple[float, float, float, float]:
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _downslope_eaves(roof) -> list[tuple[str, tuple[float, float, float, float]]]:
    """The eave edges snow can slide off, as (label, (x0, y0, x1, y1)) segments.

    ``ridge_direction`` names the axis the ridge runs along, so the slopes fall across the
    *other* axis: a ridge running in x sheds north and south. A shed roof still resolves with
    a ridge direction, and taking both edges of it is the conservative reading — the model
    does not record which way a shed falls, and screening the uphill edge too costs a false
    positive at worst, where missing the downhill one costs the whole check.
    """
    x0, y0, x1, y1 = _bbox(roof.footprint)
    if roof.ridge_direction == "x":
        return [("south", (x0, y0, x1, y0)), ("north", (x0, y1, x1, y1))]
    return [("west", (x0, y0, x0, y1)), ("east", (x1, y0, x1, y1))]


def _discharge_strip(edge: tuple[float, float, float, float], label: str, reach_m: float):
    """The plan-space band outboard of ``edge`` that sliding snow is assumed to reach.

    The roof footprint already includes its overhang, so the band starts at the footprint
    edge rather than adding one.
    """
    from shapely.geometry import box

    x0, y0, x1, y1 = edge
    if label == "south":
        return box(x0, y0 - reach_m, x1, y0)
    if label == "north":
        return box(x0, y1, x1, y1 + reach_m)
    if label == "west":
        return box(x0 - reach_m, y0, x0, y1)
    return box(x1, y0, x1 + reach_m, y1)


def _lower_surfaces(ctx: CheckContext, upper) -> list[tuple[str, object, float]]:
    """Everything sliding snow off ``upper`` could land *on*: (tag, polygon, top elevation).

    Roofs below this one, plus horizontal glazing panels: a polycarbonate canopy sheet is
    precisely the surface an impact load matters for.
    """
    from shapely.geometry import Polygon

    from typehaus.model.structure import GlazingPanel

    out: list[tuple[str, object, float]] = []
    for roof in ctx.model.roofs:
        if roof.tag == upper.tag or roof.ridge_z_m >= upper.eave_z_m:
            continue
        out.append((roof.tag, Polygon(roof.footprint), roof.ridge_z_m))
    for element in ctx.plan.all_elements():
        if not isinstance(element, GlazingPanel) or element.plane != "horizontal":
            continue
        top = element.top_elevation.meters
        if top >= upper.eave_z_m:
            continue
        out.append((element.tag, Polygon([p.xy_m for p in element.outline]), top))
    return out


def _snow_guard_tags(ctx: CheckContext) -> set[str]:
    """Roof tags a modeled snow guard is authored on.

    Presence, not adequacy: a row of guards is either authored on the shedding slope or it is
    not. How many, at what spacing, and whether they hold the drift is the manufacturer's
    calculation off the real snow load — which is why this reports PASS-with-a-note and not
    "the retention is sufficient".
    """
    from typehaus.model.structure import Connector

    tags: set[str] = set()
    for element in ctx.plan.all_elements():
        if isinstance(element, Connector) and element.kind is ConnectorKind.SNOW_GUARD:
            tags.update(element.connects)
    return tags


@check(Tier.STRUCTURAL, "structural.sliding_snow")
def sliding_snow(ctx: CheckContext) -> list[Finding]:
    """Does a pitched roof discharge sliding snow onto a lower surface, and is it retained?

    Scope, stated plainly: this screens **exposure and retention presence only**. It computes
    no impact load, no drift, no unbalanced case, and no sliding trajectory — the discharge
    band is the documented heuristic at the top of this module. A FAIL means "an engineer or a
    snow-retention manufacturer has to look at this", never "this will collapse"; a PASS means
    "retention is authored here", never "the retention is adequate".
    """

    cid = "structural.sliding_snow"
    ground = ctx.plan.project.site.ground_snow_load_psf
    if ground is None:
        return [_unknown(cid, "the site declares no ground_snow_load_psf, so there is no "
                              "snow case to screen for")]
    if ground <= 0.0:
        return [not_applicable(cid, "the site's ground snow load is zero, so no snow slides")]

    guarded = _snow_guard_tags(ctx)
    out: list[Finding] = []
    for upper in ctx.model.roofs:
        if upper.ridge_z_m <= upper.eave_z_m:
            continue  # flat: nothing slides
        targets = _lower_surfaces(ctx, upper)
        if not targets:
            continue
        for label, edge in _downslope_eaves(upper):
            for tag, polygon, top in targets:
                drop_ft = (upper.eave_z_m - top) / _M_PER_FT
                reach_ft = min(max(drop_ft, _MIN_REACH_FT), _MAX_REACH_FT)
                strip = _discharge_strip(edge, label, reach_ft * _M_PER_FT)
                if not strip.intersects(polygon) or strip.intersection(polygon).area <= 0:
                    continue
                where = (f"{upper.tag}'s {label} eave discharges onto {tag}, "
                         f"{drop_ft:.1f}' below (assumed reach {reach_ft:.0f}')")
                if upper.tag in guarded:
                    out.append(_advisory(
                        cid, f"{where} — snow retention authored on {upper.tag}; sizing and "
                             "spacing remain the retention manufacturer's calculation at "
                             f"Pg = {ground:.0f} psf", (upper.tag, tag), Result.PASS))
                else:
                    out.append(_advisory(
                        cid, f"sliding snow from {where} — snow retention or an engineered "
                             "impact load is required", (upper.tag, tag), Result.FAIL,
                        fix_hint=f"author a row of Connector(kind=SNOW_GUARD, "
                                 f"connects=(\"{upper.tag}\",)) on the shedding slope"))
    if not out:
        out.append(_advisory(cid, "no pitched roof discharges onto a lower roof or glazed "
                                  "surface within the assumed reach", (), Result.PASS))
    return out


# --- rafter spans ---------------------------------------------------------------------

#: A rafter this far past the end of a wall's axis still stands on it (a corner's depth).
_SEAT_REACH_M = 0.3


@check(Tier.STRUCTURAL, "structural.rafter_span")
def rafter_span(ctx: CheckContext) -> list[Finding]:
    """Resolved rafter spans against the IRC R802.4.1 table at this site's snow load.

    Same shape as ``structural.ijoist_span`` next door, and the same honesty about its edges:
    an engineered profile (I-joist, LVL), a spacing the table is not published at, or a roof
    with no rafters at all (trusses, a ridge-beam roof whose members resolve as beams) reports
    UNKNOWN — engineered — rather than borrowing a row that does not describe it.
    """
    cid = "structural.rafter_span"
    ground = ctx.plan.project.site.ground_snow_load_psf
    if ground is None:
        return [_unknown(cid, "the site declares no ground_snow_load_psf, so no rafter span "
                              "table applies")]

    out: list[Finding] = []
    for roof in ctx.model.roofs:
        rafters = [member for member in roof.members if member.category == "rafter"]
        if not rafters:
            # A trussed roof. The fabricator's sealed design governs it, this engine will
            # never compute one, and that is the case the two-gate split exists for: the
            # item can never reach draft, so it correctly blocks a *sealed* submittal while
            # never pretending the engine computed something it did not.
            out.append(_engineered(
                ctx, cid, item_id("rafter", roof.tag),
                f"roof {roof.tag} resolves no rafters (trussed, or framed on a ridge beam)",
                (roof.tag,), code="IRC R802.4"))
            continue
        load = roof_load(ctx.plan, ctx.model, roof)
        if isinstance(load, str):
            out.append(_unknown(cid, f"roof {roof.tag}: {load}", (roof.tag,)))
            continue
        profile = rafters[0].profile
        spacing_in = round(_spacing_in(roof, rafters), 1)
        allowable = _RAFTER_SPAN_FT.get((profile, spacing_in))
        if allowable is None:
            # An engineered profile: no sawn-lumber row reaches it. Its maker publishes a
            # span table of its own, though, and reading that is a prescriptive act — so
            # the roof may author the row and be graded against it rather than wait for a
            # seal nobody owes. See ``checks/structural/published.py``.
            #
            # The comparison is the HORIZONTAL projection, because that is what an I-joist
            # roof table is indexed by. ``member.length_m`` is the sloped length and using
            # it would fail a roof the table passes, by the secant of the pitch.
            row = _authored_row(ctx, roof.tag)
            if (gap := _unstated_load(row, ground)) is not None:
                out.append(_unknown(
                    cid, f"roof {roof.tag}, framed with {profile}: {gap}", (roof.tag,),
                    fix="state the row's own load in PublishedSpan.load_psf, off the table it "
                        "was read from"))
                continue
            out.append(graded_against_published(
                cid, f"roof {roof.tag}, framed with {profile}",
                (roof.tag,), _horizontal_span_ft(ctx.model, roof, rafters),
                row, profile,
                spacing_in=spacing_in, demand_psf=load.total_psf, lighter_spans_more=True,
                high_end=_high_end(roof, rafters),
                fix="author Roof.published_span with the manufacturer's span-table row for "
                    "this joist at this spacing, or leave the roof to an engineered design"))
            continue
        # R802.4.1's spans are horizontal projections, as above.
        span_ft = _horizontal_span_ft(ctx.model, roof, rafters)
        read_at = load.table_ground_psf
        counted = f"{ground:g} psf" + ("" if abs(read_at - ground) <= 1e-6 else
                                       f" ({read_at:g} psf over unheated space)")
        column = _snow_column(read_at)
        if column is None:
            out.append(_unknown(
                cid, f"roof {roof.tag}: {profile} rafters at {spacing_in:.0f}\" o.c. span "
                     f"{span_ft:.1f}', and the site's ground snow, {counted}, is past the "
                     f"{_RAFTER_SNOW_COLUMNS_PSF[-1]:g} psf column, the heaviest of IRC Table "
                     "R802.4.1 held in this engine: a heavier column has not been transcribed",
                (roof.tag,)))
            continue
        within = span_ft <= allowable + 1e-6
        # Read a column up, a pass holds; a miss says nothing of the site's own column.
        up = column > read_at + 1e-6
        read = f"{column:.0f} psf, read for the site's {counted}" if up else \
            counted
        said = (f"roof {roof.tag} {profile} rafter span {span_ft:.1f}' (horizontal, "
                f"between supports) {'is within' if within else 'exceeds'} the "
                f"{allowable:.1f}' table limit at {spacing_in:.0f}\" o.c., SPF #2, Pg = {read}")
        if up and not within:
            out.append(_unknown(cid, f"{said}. That is the lightest column of IRC Table R802.4.1 "
                                     "held in this engine, and a lighter one allows more",
                                (roof.tag,)))
            continue
        out.append(_advisory(cid, said, (roof.tag,), Result.PASS if within else Result.FAIL))
    if not out:
        out.append(_unknown(cid, "the model resolves no roofs"))
    return out


def _snow_column(ground_psf: float) -> float | None:
    """The held column that covers a ground snow, or ``None`` past the last."""
    return next((c for c in _RAFTER_SNOW_COLUMNS_PSF if ground_psf <= c + 1e-6), None)


def rafter_table_read(plan, model, roof) -> tuple[float, str] | None:
    """(longest horizontal span ft, the table row in its words) of a roof whose rafters
    ``rafter_span`` passes, for a sheet to print."""
    rafters = [member for member in roof.members if member.category == "rafter"]
    ground, load = ground_snow_psf(plan), roof_load(plan, model, roof)
    if not rafters or ground is None or isinstance(load, str):
        return None
    column = _snow_column(load.table_ground_psf)
    profile, spacing = rafters[0].profile, round(_spacing_in(roof, rafters), 1)
    span, limit = _horizontal_span_ft(model, roof, rafters), _RAFTER_SPAN_FT.get((profile, spacing))
    if limit is not None and column is None:
        return None
    words = (f"IRC Table R802.4.1, {profile} SPF No. 2 at {spacing:.0f}\" o.c., "
             f"{column or 0.0:.0f} psf ground snow: {limit or 0.0:.1f} ft")
    if limit is None:
        row = getattr(plan.by_tag(roof.tag), "published_span", None)
        if row is None or _unstated_load(row, ground) is not None or drift_reason(
                row, profile, spacing_in=spacing, demand_psf=load.total_psf,
                high_end=_high_end(roof, rafters)) is not None:
            return None
        limit, words = row.span.meters / _M_PER_FT, f"{row.table}. {row.source}"
    return (span, words) if span <= limit + 1e-6 else None


def _unstated_load(row, ground_psf: float) -> str | None:
    """Why a roof row that names no load cannot be read at this site, or ``None``."""
    if row is None or row.load_psf is not None \
            or abs(ground_psf - _UNSTATED_ROW_SNOW_PSF) <= 1e-6:
        return None
    return (f"its published row ({row.table}) does not say what load it is for, so it is read "
            f"only at {_UNSTATED_ROW_SNOW_PSF:g} psf ground snow, and the site's is "
            f"{ground_psf:g} psf")


def _high_end(roof, rafters) -> str | None:
    """How the resolved rafters are held at the ridge: "bearing", "hung", or no ridge member."""
    if not any(member.category == "ridge_beam" for member in roof.members):
        return None
    connection = rafters[0].connection or ""
    return "bearing" if connection.startswith(RIDGE_PLATE_CONNECTION) else "hung"


def _authored_row(ctx: CheckContext, tag: str):
    """The ``PublishedSpan`` off the AUTHORED element, not the resolved one.

    ``ResolvedRoof`` carries geometry; a table quotation is authoring, and threading it
    through the resolver would put a document citation in the shape the emitters read.
    Same lookup ``structural.header_prescriptive`` makes.
    """
    source = ctx.plan.by_tag(tag) if ctx.plan is not None else None
    return getattr(source, "published_span", None)


def _horizontal_span_ft(model, roof, rafters) -> float:
    """The longest rafter's HORIZONTAL span between supports, which a span table is indexed by.

    Not ``member.length_m``, the sloped length, which fails roofs the table passes, and not the
    tail past the wall, which spans nothing. Measured across the slope from the outer face of
    the plate or beam under the eave (longer than the clear span, so no credit is taken) to the
    ridge or header at the top, or to the far face of a shed's high wall.
    """
    axis = 0 if roof.ridge_direction == "y" else 1
    bearings = roof_bearing_walls(model, roof)
    return max((_span_m(roof, rafter, bearings, axis) for rafter in rafters),
               default=0.0) / _M_PER_FT


def _span_m(roof, rafter, bearings, axis: int) -> float:
    low, run = rafter.p0[axis], abs(rafter.p1[axis] - rafter.p0[axis])
    up = 1.0 if rafter.p1[axis] >= low else -1.0
    station = rafter.p0[1 - axis]
    seats = []  # the faces of each support under this rafter, as distances from its low end
    for bearing in bearings:
        along = sorted(point[1 - axis] for point in bearing.axis)
        near, far = sorted(up * (face - low) for face in bearing.support_span(axis))
        if along[0] - _SEAT_REACH_M <= station <= along[1] + _SEAT_REACH_M \
                and near < run and far > 0.0:
            seats.append((near, far))
    if not seats:
        return run
    start, end = max(0.0, min(seats)[0]), run
    if roof.form == "shed" and max(seats)[0] - min(seats)[0] > _SEAT_REACH_M:
        end = min(run, max(seats)[1])
    return end - start


def _spacing_in(roof, rafters) -> float:
    """The rafters' actual o.c. spacing, read off the resolved members.

    Measured rather than read from a FramingSpec: the spec is optional and the solver has its
    own default, and the number that matters for a span table is the one the roof was framed
    at, not the one someone may or may not have authored.
    """
    from typehaus.model.enums import StructuralRole  # noqa: F401 — parity with siblings
    from typehaus.resolve.framing.roof_lines import EXTRA_RAFTER_KEY

    axis = 0 if roof.ridge_direction == "x" else 1
    seats = sorted({round(member.p0[axis], 4) for member in rafters
                    if not getattr(member, "child_key", "").startswith(EXTRA_RAFTER_KEY)})
    if len(seats) < 2:
        return 16.0
    gaps = [b - a for a, b in zip(seats[:-1], seats[1:], strict=True) if b - a > 1e-6]
    if not gaps:
        return 16.0
    return sorted(gaps)[len(gaps) // 2] / 0.0254
