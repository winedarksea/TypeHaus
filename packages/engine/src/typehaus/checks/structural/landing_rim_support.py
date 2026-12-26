"""Every stair landing rim and joist end has a support, and a hung one its hanger's capacity.

A rim end is carried by one of: a hanger on an authored column face (graded against the
part's published floor-column download, SPF row), the wall it is fastened along, a post
under it with IRC R502.6's 1 1/2" of bearing, or the wall-carried member it frames into at a
corner. A joist end hangs on a rim's face, hangs on a column's, or bears on a post. A rim
running into a column, or an end on none of these, FAILs. Winder boxes bear through their own
decks and are out of scope. Hand check:
houses/catlin/notes/stair_landing_post_hangers.md.
"""

from __future__ import annotations

import math

from typehaus.checks._authoring import structural_advisory as _advisory
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result, not_applicable
from typehaus.loads import STAIR_DEAD_LOAD_PSF, STAIR_LIVE_LOAD_PSF
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.model import FramedMember, ResolvedStair
from typehaus.resolve.stairs.landing_joists import (
    MIN_BEARING_IN,
    half_width,
    landing_joists,
    landing_rims,
    post_bearing_in,
    post_boxes,
    run_axis,
)

CHECK_ID = "structural.landing_rim_support"
_R502_6 = "IRC R502.6"
_WALL_CARRIED = ("framed-wall-ledger:", "concrete-wall-hanger:", "framed-wall-spacer:")
_PSF_TO_PA = 47.880259
_N_PER_LB = 4.448222
_TOL = 1e-4
#: SD9112, the L70Z's screw in both legs (``connector_schedules``): #9 x 1 1/2".
_ANGLE_SCREW_IN = 1.5
_NEAR_M = 2 * M_PER_IN  # a stringer end this close to a member's depth bears on it


def _box(outline) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    return min(xs), min(ys), max(xs), max(ys)


def _into_column(rim: FramedMember, columns) -> str | None:
    """The column a rim's own footprint runs into, if any (more than a hair of overlap)."""
    axis = run_axis(rim)
    lo, hi = sorted((rim.p0[axis], rim.p1[axis]))
    c, half = rim.p0[1 - axis], half_width(rim)
    for solid in columns:
        box = _box(solid.outline)
        if rim.z0_m >= solid.z1_m - _TOL or rim.z1_m <= solid.z0_m + _TOL:
            continue
        run = min(hi, box[axis + 2]) - max(lo, box[axis])
        side = min(c + half, box[3 - axis]) - max(c - half, box[1 - axis])
        if run > M_PER_IN / 16 and side > M_PER_IN / 16:
            return solid.tag
    return None


def _framed_into(stair: ResolvedStair, rim: FramedMember, end) -> str | None:
    """A wall-carried member of the stair the rim end butts at a corner, level with it."""
    axis = run_axis(rim)
    for other in stair.members:
        if (other is rim or other.p0 == other.p1 or run_axis(other) == axis
                or not (other.connection or "").startswith(_WALL_CARRIED)
                or abs(other.z1_m - rim.z1_m) > M_PER_IN / 8):
            continue
        lo, hi = sorted((other.p0[1 - axis], other.p1[1 - axis]))
        if (abs(end[axis] - other.p0[axis]) <= half_width(other) + _TOL
                and lo - _TOL <= end[1 - axis] <= hi + _TOL):
            return other.child_key
    return None


def _wall_reaches(ctx: CheckContext, stair: ResolvedStair, rim: FramedMember, end) -> bool:
    """The rim's own host wall (or its ledger board) runs past this end."""
    connection = rim.connection or ""
    if not connection.startswith(_WALL_CARRIED):
        return False
    axis = run_axis(rim)
    host = connection.split(":", 1)[1]
    board = next((m for m in stair.members if m.child_key.endswith(f"-{host}-{rim.child_key}")
                  and m.category == "hanger"), None)
    if board is not None:
        lo, hi = sorted((board.p0[axis], board.p1[axis]))
    else:  # the rim is its own ledger: read the wall's run the way resolve did
        from typehaus.resolve.stairs.bearing import _best_host_wall

        plan_stair = ctx.model.plan.by_tag(stair.tag)
        wall, interval = _best_host_wall(ctx.model, plan_stair, rim.p0, rim.p1)
        if wall is None:
            return False
        lo, hi = interval
    return lo - 1e-3 <= end[axis] <= hi + 1e-3


def _hung_reaction_lb(stair: ResolvedStair, member: FramedMember, end) -> float:
    """(D + L) at a hung end, lever-ruled: a joist's uniform strip plus the stringer feet on
    it; a rim's joists framing into it (never less than its half-joist strip, smeared)."""
    psf = STAIR_LIVE_LOAD_PSF + STAIR_DEAD_LOAD_PSF
    length = math.dist(member.p0, member.p1)
    if member.child_key.startswith("landing-rim-"):
        # Both halves of a level landing hang on its shared rim; the deck over the rim is its own.
        joists = [m for m in stair.members if m.child_key.startswith("landing-joist-")
                  and m.p0 != m.p1 and abs(m.z1_m - member.z1_m) <= M_PER_IN / 8]
        width = max((math.dist(j.p0, j.p1) for j in joists), default=0.0) / 2.0
        smeared = psf * _PSF_TO_PA * width * length / 2.0 / _N_PER_LB
        own = psf * _PSF_TO_PA * 2 * half_width(member) * length / 2.0 / _N_PER_LB
        point = sum(_hung_reaction_lb(stair, joist, foot)
                    * _lever(member, foot, end, length)
                    for joist in joists for foot in (joist.p0, joist.p1)
                    if _lands_on(member, foot))
        return max(smeared, own + point)
    name = member.child_key.split("-")[2]
    joists = [m for m in stair.members if m.child_key.startswith(f"landing-joist-{name}-")
              and m.p0 != m.p1]
    axis = run_axis(member)
    here = member.p0[1 - axis]
    stations = [m.p0[1 - axis] for m in joists if abs(m.p0[1 - axis] - here) > _TOL]
    below = [here - s for s in stations if s < here]
    above = [s - here for s in stations if s > here]
    width = ((min(below) / 2.0 if below else half_width(member))
             + (min(above) / 2.0 if above else half_width(member)))
    uniform = psf * _PSF_TO_PA * width * length / 2.0
    point = 0.0
    for flight in stringer_tributaries(stair).values():
        for stringer, tributary_m in flight:
            ends = ((stringer.p0, stringer.z0_m, stringer.z1_m),
                    (stringer.p1, _or(stringer.z0_end_m, stringer.z0_m),
                     _or(stringer.z1_end_m, stringer.z1_m)))
            for foot, z0, z1 in ends:
                if abs(foot[1 - axis] - here) > half_width(member) + 1.5 * M_PER_IN:
                    continue
                if z1 < member.z0_m - _NEAR_M or z0 > member.z1_m + _NEAR_M:
                    continue  # a flight on another landing over the same plan point
                lo, hi = sorted((member.p0[axis], member.p1[axis]))
                if not lo - 2 * M_PER_IN <= foot[axis] <= hi + 2 * M_PER_IN:  # the rim's 2x
                    continue
                run = math.dist(stringer.p0, stringer.p1)
                load = psf * _PSF_TO_PA * tributary_m * run / 2.0
                point += load * _lever(member, foot, end, length)
    return (uniform + point) / _N_PER_LB


def _or(value: float | None, default: float) -> float:
    return default if value is None else value


def _lever(member: FramedMember, at, end, length: float) -> float:
    """The share of a load at ``at`` that reaches ``end`` of a simple span; past it, over 1."""
    axis = run_axis(member)
    inward = 1.0 if sum((member.p0[axis], member.p1[axis])) > 2 * end[axis] else -1.0
    return max(0.0, 1.0 - inward * (at[axis] - end[axis]) / max(length, 1e-9))


def _lands_on(rim: FramedMember, foot) -> bool:
    """A joist end inside the rim's run, at its face or on its line."""
    axis = run_axis(rim)
    lo, hi = sorted((rim.p0[axis], rim.p1[axis]))
    return (abs(foot[1 - axis] - rim.p0[1 - axis]) <= half_width(rim) + _TOL
            and lo + _TOL < foot[axis] < hi - _TOL)


def stringer_tributaries(stair: ResolvedStair) -> dict[str, list[tuple[FramedMember, float]]]:
    """Stringers by flight, each with its tributary width (midpoints; at the ends the outer
    face, or the tread ends past it)."""
    groups: dict[str, list[FramedMember]] = {}
    for member in stair.members:
        if member.category == "stringer":
            groups.setdefault(member.child_key.rsplit("-", 1)[0], []).append(member)
    out = {}
    for key, stringers in groups.items():
        axis = 1 - run_axis(stringers[0])
        ordered = sorted(stringers, key=lambda m: m.p0[axis])
        cross = [m.p0[axis] for m in ordered]
        prefix = key.replace("stringer", "tread", 1) + "-"
        treads = [p[axis] for m in stair.members if m.category == "tread"
                  and m.child_key.startswith(prefix) for p in (m.p0, m.p1)] or cross
        rows = []
        for index, member in enumerate(ordered):
            left = ((cross[index] + cross[index - 1]) / 2.0 if index
                    else min(cross[index] - half_width(member), *treads))
            right = ((cross[index] + cross[index + 1]) / 2.0 if index + 1 < len(cross)
                     else max(cross[index] + half_width(member), *treads))
            rows.append((member, right - left))
        out[key] = rows
    return out


@check(Tier.STRUCTURAL, CHECK_ID)
def landing_rim_support(ctx: CheckContext) -> list[Finding]:
    """Grade every U-stair landing rim and joist end's support (IRC R502.6, the hanger's table)."""
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.authored import NO_PART, hanger_part, hanger_specs
    from typehaus.joints.column_hung import column_hung_connections
    from typehaus.joints.landing_hung import landing_hung_connections

    stairs = [(stair, landing_rims(stair.members)) for stair in ctx.model.stairs]
    rules = DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection
    hung = {}
    for connection in (*column_hung_connections(ctx.model, rules),
                       *landing_hung_connections(ctx.model)):
        hung.setdefault(connection.member_key, []).append(connection)
    if not hung and not any(rims for _, rims in stairs):
        return [not_applicable(CHECK_ID, "no stair has a framed landing platform")]
    specs = hanger_specs(ctx.model)
    bare = {key: missing for key, ends in hung.items()  # ends no catalog part fits
            if (missing := [c for c in ends
                            if hanger_part(c, specs, ctx.model.plan)[2].startswith(NO_PART)])}
    columns = [s for s in ctx.model.solids if s.category == "column" and s.outline]
    out: list[Finding] = []
    for stair, rims in stairs:
        posts = post_boxes(stair.members) + [(s.tag, _box(s.outline), s.z1_m) for s in columns]
        for rim in rims:
            label = f"{stair.tag}:{rim.child_key}"
            column = _into_column(rim, columns)
            if column is not None:
                out.append(_advisory(CHECK_ID, f"{label} runs into column {column}",
                                     (stair.tag, column), Result.FAIL,
                                     "stop the rim at the column faces and hang each end",
                                     code=_R502_6))
                continue
            for end in (rim.p0, rim.p1):
                if any(_hung_end(rim, c) == end
                       for c in bare.get(f"{rim.parent_uid}:{rim.child_key}", ())):
                    continue  # its one finding is the missing part, below
                out.append(_end_finding(ctx, stair, rim, end, label, posts))
        on_rims: dict[str, list[tuple[float, Finding]]] = {}
        for member in sorted(stair.members, key=lambda m: m.child_key):
            key = f"{member.parent_uid}:{member.child_key}"
            if key in bare:
                out.append(_no_part_finding(stair, member, bare[key]))
            for connection in hung.get(key, ()):
                if connection in bare.get(key, ()):
                    continue
                ratio, part, finding = _hung_finding(ctx, stair, member, connection, specs)
                if connection.carrier_category == "column" or finding.result is not Result.PASS:
                    out.append(finding)
                else:
                    on_rims.setdefault(part, []).append((ratio, finding))
        for _part, rows in sorted(on_rims.items()):  # one line a part, at its worst joint
            worst = max(rows, key=lambda row: row[0])[1]
            more = f"; the worst of {len(rows)} joist ends hung on rims by this part"
            out.append(worst.model_copy(update={"message": worst.message + more})
                       if len(rows) > 1 else worst)
        out += _loose_joists(stair, hung, posts)
    return out


def _no_part_finding(stair, member, connections) -> Finding:
    """One FAIL a member, however many of its ends hang on a part that does not exist."""
    size = member.profile.split(":")[0].strip()
    carriers = sorted({c.carrier_tag.split(":")[-1] for c in connections})
    return _advisory(
        CHECK_ID, f"{stair.tag}:{member.child_key} hangs on {', '.join(carriers)}, and no hanger "
        f"in the catalog fits a {size}", (stair.tag,), Result.FAIL,
        f"frame the landing in 2x6, or define a hanger in Library.hardware whose fits_nominal "
        f"names {size} and pick it in hardware_roles")


def _hung_finding(ctx, stair, member, connection, specs) -> tuple[float, str, Finding]:
    """``(d/c, part, finding)`` of one hung end against the part's published download."""
    from typehaus.hardware.catalog import ROLE_LANDING_EDGE_ANGLE, allowable_for_model
    from typehaus.joints.authored import hanger_part

    role, item, part = hanger_part(connection, specs, ctx.model.plan)
    allowable = allowable_for_model(part, ctx.plan) or item.allowable
    capacity = allowable.download_lb if allowable else None
    carrier = connection.carrier_tag.split(":")[-1]
    where = f"{stair.tag}:{member.child_key} on {carrier} ({part})"
    tags = (stair.tag,) if ":" in connection.carrier_tag else (stair.tag, carrier)
    misfit = _misfit(role, item, connection) or (
        None if capacity is not None else
        ("no published download", "add the maker's row for this member to library/hardware"))
    if misfit:
        return 0.0, part, _advisory(CHECK_ID, f"{where}: {misfit[0]}", tags, Result.UNKNOWN,
                                    misfit[1])
    height, room = _part_height_in(role, part, connection, ctx.plan)
    if height > room + 1 / 8:
        return 0.0, part, _advisory(
            CHECK_ID, f"{where}: the {height:g}\" part is taller than the {room:.4g}\" of "
            f"{carrier} beside it", tags, Result.FAIL, "deepen the rim, or bear this end on a post")
    demand = _hung_reaction_lb(stair, member, _hung_end(member, connection))
    result = Result.PASS if demand <= capacity else Result.FAIL
    source = "p. 313" if role == ROLE_LANDING_EDGE_ANGLE else "face-mount table"
    return demand / capacity, part, _advisory(
        CHECK_ID, f"{where}: {demand:.0f} lb "
        f"(D+L {STAIR_DEAD_LOAD_PSF + STAIR_LIVE_LOAD_PSF:g} psf) "
        f"vs {capacity:.0f} lb floor (100), d/c {demand / capacity:.2f}",
        tags, result, code=f"Simpson C-C-2026 SPF/HF {source}")


def _misfit(role: str, item, connection) -> tuple[str, str] | None:
    """``(why, fix)`` where the part is not one the maker lists for these members."""
    from typehaus.hardware.catalog import ROLE_LANDING_EDGE_ANGLE

    if role != ROLE_LANDING_EDGE_ANGLE:
        if connection.member_profile.split(":")[0].strip() in item.fits_nominal:
            return None
        return (f"no row of this part is listed for a {connection.member_profile}",
                "add the maker's row for this member to library/hardware")
    thin = min(connection.member_width_m, connection.carrier_width_m) / M_PER_IN
    if thin >= _ANGLE_SCREW_IN - 1e-6:
        return None
    return (f"its screws are {_ANGLE_SCREW_IN:g}\" long and the thinner of joist and rim is "
            f"{thin:.3g}\"", "use a joist and a rim as thick as the screws are long")


def _part_height_in(role: str, part: str, connection, plan) -> tuple[float, float]:
    """``(the part's height, the carrier's depth it has to stand on)``: a hanger from its seat
    up, an edge angle anywhere on the rim. A column runs past both."""
    from typehaus.hardware.catalog import ROLE_LANDING_EDGE_ANGLE
    from typehaus.hardware.connector_dimensions import HEAVY_ANGLES
    from typehaus.resolve.connector_geometry.hangers import hanger_dimensions

    top = connection.seat_z_m + connection.member_depth_m  # landing framing tops are flush
    if role == ROLE_LANDING_EDGE_ANGLE:
        angle = HEAVY_ANGLES[part.removesuffix("Z")]
        return angle.length_in, (top - connection.carrier_soffit_m) / M_PER_IN
    row = hanger_dimensions(part, member_depth_in=connection.member_depth_m / M_PER_IN,
                            plan=plan)
    return row.height_in if row is not None else 0.0, connection.member_depth_m / M_PER_IN


def _loose_joists(stair: ResolvedStair, hung, posts) -> list[Finding]:
    """A FAIL for each joist end that hangs on nothing and has no post under it."""
    out = []
    for joist in landing_joists(stair.members):
        carried = {_hung_end(joist, c)
                   for c in hung.get(f"{joist.parent_uid}:{joist.child_key}", ())}
        for end in {joist.p0, joist.p1} - carried:
            post = post_bearing_in(joist, end, posts)
            if post is None or post[1] < MIN_BEARING_IN - 1e-6:
                out.append(_advisory(
                    CHECK_ID, f"{stair.tag}:{joist.child_key} end ({end[0] / M_PER_FT:.2f}', "
                    f"{end[1] / M_PER_FT:.2f}') meets no rim, column or post", (stair.tag,),
                    Result.FAIL, "carry the joist end on a rim, a column or a post",
                    code=_R502_6))
    return out


def _hung_end(member: FramedMember, connection):
    """The member end the hung connection names (the one it leaves the face from)."""
    into = connection.outward_xy or (0.0, 0.0)
    return member.p0 if (member.p1[0] - member.p0[0]) * into[0] + (
        member.p1[1] - member.p0[1]) * into[1] > 0 else member.p1


def _end_finding(ctx, stair, rim, end, label, posts) -> Finding:
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.column_hung import _column_face_under

    feet = f"({end[0] / M_PER_FT:.2f}', {end[1] / M_PER_FT:.2f}')"
    columns = [s for s in ctx.model.solids
               if s.category in DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection
               .carrier_column_categories and s.outline]
    other = rim.p1 if end is rim.p0 else rim.p0
    run = math.dist(end, other)
    into = ((other[0] - end[0]) / run, (other[1] - end[1]) / run)
    column = _column_face_under(columns, end, into, 2 * half_width(rim), rim)
    if column is not None:
        return _advisory(CHECK_ID, f"{label} end {feet} hangs on {column.tag}'s face",
                         (stair.tag, column.tag), Result.PASS, code=_R502_6)
    if _wall_reaches(ctx, stair, rim, end):
        return _advisory(CHECK_ID, f"{label} end {feet} is fastened along "
                         f"{rim.connection.split(':', 1)[1]} (that fastening is not graded "
                         "here)", (stair.tag,), Result.PASS, code=_R502_6)
    post = post_bearing_in(rim, end, posts)
    if post is not None:
        result = Result.PASS if post[1] >= MIN_BEARING_IN - 1e-6 else Result.FAIL
        return _advisory(CHECK_ID, f"{label} end {feet} bears {post[1]:.2f}\" on {post[0]} "
                         f"(IRC R502.6 min {MIN_BEARING_IN}\")", (stair.tag,), result,
                         "set the post under the rim end for 1 1/2\" of bearing",
                         code=_R502_6)
    corner = _framed_into(stair, rim, end)
    if corner is not None:
        return _advisory(CHECK_ID, f"{label} end {feet} frames into wall-carried {corner}",
                         (stair.tag,), Result.PASS, code=_R502_6)
    return _advisory(CHECK_ID, f"{label} end {feet} bears on nothing", (stair.tag,),
                     Result.FAIL, "post the corner, hang it on a column face or ledger it",
                     code=_R502_6)
