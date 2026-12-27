"""Stair structural guard passes: the subfloor clip and the wall-bearing pass."""

from __future__ import annotations

import math
from dataclasses import replace

from typehaus.model.enums import StructuralRole
from typehaus.model.spatial import Stair
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel
from typehaus.resolve.stairs.common import (
    _MIN_SHARED_RUN_M,
    _TREAD_THICKNESS_M,
    plumb_depth,
)
from typehaus.resolve.stairs.post_cuts import _authored_post_spans, frame_landing_to_posts

_TREATED = "pt-syp"
# The 2x board a framer lags to a framed host wall's face for a stringer/rim to bear on.
_LEDGER_PROFILE = "2x10"
# A skirted stringer instead stands off the studs on a flat 2x4 along its bottom edge, so the
# drywall and the skirt drop into the pocket behind its tread cuts (JLC, Reis 2002).
_SPACER_PROFILE = "2x4"


def _clip_stair_to_subfloor(members: tuple[FramedMember, ...],
                            subfloor: float) -> tuple[FramedMember, ...]:
    """Clamp generated stair framing to the subfloor the flight springs from.

    The U-stair well partition (and any carriage member) bears on the first framed deck
    and must never drop into the foundation below it. This is the clip guard the audit
    called for; for a flight already sized off that deck it is a no-op backstop.
    """
    out: list[FramedMember] = []
    for member in members:
        z0 = max(member.z0_m, subfloor)
        z1 = max(member.z1_m, subfloor)
        z0e = None if member.z0_end_m is None else max(member.z0_end_m, subfloor)
        z1e = None if member.z1_end_m is None else max(member.z1_end_m, subfloor)
        if (z0, z1, z0e, z1e) == (member.z0_m, member.z1_m, member.z0_end_m, member.z1_end_m):
            out.append(member)
        else:
            out.append(replace(member, z0_m=z0, z1_m=z1, z0_end_m=z0e, z1_end_m=z1e))
    return tuple(out)


def _wall_run_overlap(wall, p0: tuple[float, float], p1: tuple[float, float]
                      ) -> tuple[float, float, tuple[float, float]] | None:
    """Geometry of an axis-aligned member p0→p1 lying along ``wall``'s axis.

    Returns ``(offset, shared_run, (lo, hi))`` — the perpendicular distance from the
    member to the wall axis, the length they share, and the shared interval in the run
    coordinate — or ``None`` when the two are not colinear-parallel at all.
    """
    (wx0, wy0), (wx1, wy1) = wall.axis
    if abs(wx1 - wx0) < 1e-6 and abs(p1[0] - p0[0]) < 1e-6:  # both run in y
        offset = abs(p0[0] - wx0)
        lo, hi = sorted((p0[1], p1[1]))
        wlo, whi = sorted((wy0, wy1))
    elif abs(wy1 - wy0) < 1e-6 and abs(p1[1] - p0[1]) < 1e-6:  # both run in x
        offset = abs(p0[1] - wy0)
        lo, hi = sorted((p0[0], p1[0]))
        wlo, whi = sorted((wx0, wx1))
    else:
        return None
    shared_lo, shared_hi = max(lo, wlo), min(hi, whi)
    return offset, shared_hi - shared_lo, (shared_lo, shared_hi)


def _best_host_wall(model: ResolvedModel, stair: Stair, p0: tuple[float, float],
                    p1: tuple[float, float], skirt_m: float = 0.0):
    """The wall a stair member p0→p1 bears on, or ``(None, None)``.

    Three independent gates, all required:

    1. **Bearing intent** — the wall is foundation concrete, is authored
       ``StructuralRole.BEARING``, or is named in the stair's ``bearing_refs``. A
       non-bearing partition beside a flight carries nothing.
    2. **Geometry** — the member sits within a tread board of the wall's resolved faces
       (``_depth_extent``), or of a stair skirt's face (``skirt_m``) on a skirted side.
       Not ``axis ± thickness/2``: a face-aligned wall's axis is a face, and that read a
       joist flush on W-B-N2's inside face as 8" away.
    3. **Shared run** — they overlap by more than ``_MIN_SHARED_RUN_M``.

    Survivors rank by foundation first (concrete beats framing under the same member),
    then by the longest shared run, then by the closest axis — never by authoring order.

    Returns ``(wall, shared_interval)`` so the caller can tell which member endpoints the
    host actually reaches; the interval runs on through abutting segments of the host's face.
    """
    ranked = []
    for wall in model.walls:
        if wall.storey != stair.from_storey:
            continue
        if not (wall.is_foundation or wall.tag in stair.bearing_refs
                or _authored_is_bearing(model, wall.tag)):
            continue
        overlap = _wall_run_overlap(wall, p0, p1)
        if overlap is None:
            continue
        offset, shared_run, interval = overlap
        cross_axis = 1 if abs(p1[0] - p0[0]) > 1e-6 else 0
        near, far = _depth_extent(wall, cross_axis)
        if (max(near - p0[cross_axis], p0[cross_axis] - far, 0.0) - skirt_m
                > _TREAD_THICKNESS_M):
            continue
        if shared_run <= _MIN_SHARED_RUN_M:
            continue
        ranked.append((not wall.is_foundation, -shared_run, offset, wall.tag, wall, interval))
    if not ranked:
        return None, None
    best = min(ranked, key=lambda entry: entry[:4])
    cross_axis = 1 if abs(p1[0] - p0[0]) > 1e-6 else 0
    return best[4], _continuous_run(best, ranked, cross_axis, p0[cross_axis])


def _continuous_run(best, ranked, cross_axis: int, member_cross: float) -> tuple[float, float]:
    """``best``'s shared interval, grown across abutting survivors on the same face.

    A wall split at a node (a tee on its far side) is still one face to lag a board to, so
    the ledger runs through and the rim end past the split needs no post.
    """
    def face(wall) -> float:
        near, far = _depth_extent(wall, cross_axis)
        return far if member_cross >= (near + far) / 2.0 else near

    lo, hi = best[5]
    same_face = sorted(entry[5] for entry in ranked if entry[0] == best[0]
                       and abs(face(entry[4]) - face(best[4])) < 1e-3)
    for start, end in same_face:
        if start <= hi + 1e-3:
            hi = max(hi, end)
    for start, end in reversed(same_face):
        if end >= lo - 1e-3:
            lo = min(lo, start)
    return lo, hi


def _authored_is_bearing(model: ResolvedModel, tag: str) -> bool:
    """``ResolvedWall`` drops the authored structural role, so read it off the plan."""
    authored = model.plan.by_tag(tag)
    return getattr(authored, "structural_role", None) is StructuralRole.BEARING


def _depth_extent(host, cross_axis: int) -> tuple[float, float]:
    """The wall's resolved ``(near, far)`` faces on ``cross_axis``, off its layer polygons;
    ``axis ± thickness/2`` only for a bare axis with no resolved depth."""
    cross = [point[cross_axis] for layer in host.depth_layers() for point in layer.polygon]
    if cross:
        return min(cross), max(cross)
    wall_cross = host.axis[0][cross_axis]
    return wall_cross - host.thickness_m / 2.0, wall_cross + host.thickness_m / 2.0


def _face_line(host, member: FramedMember, board_width: float, lo: float,
               hi: float, skirt_m: float = 0.0
               ) -> tuple[tuple[float, float], tuple[float, float]]:
    """``(a, b)`` for a board flush against ``host``'s near face, spanning ``lo``→``hi``.

    Where the wall's depth actually sits is read off the resolved layer polygons rather
    than from ``axis``: an ``alignment=face(...)`` wall's authored line is one of its
    *faces*, not its centre, so ``axis ± thickness/2`` lands mid-wall and the board bites
    into the studs on one side (and floats outside the building on the other).

    Both host kinds go through here. A framed wall gets a lagged ledger board; concrete
    gets the hanger band let into the pour — neither is fastened along the *stringer's*
    own centreline, or the band would duplicate the member it carries. On a skirted side the
    board stands ``skirt_m`` further off the wall, where the stringer it carries moved.
    """
    # 0 → the member runs in x (cross coordinate is y); 1 → it runs in y (cross is x).
    run_axis = 1 if abs(member.p1[0] - member.p0[0]) < 1e-6 else 0
    cross_axis = 1 - run_axis
    near, far = _depth_extent(host, cross_axis)
    face = (far + skirt_m + board_width / 2.0 if member.p0[cross_axis] >= (near + far) / 2.0
            else near - skirt_m - board_width / 2.0)
    if run_axis == 1:
        return (face, lo), (face, hi)
    return (lo, face), (hi, face)


def _framed_ledger(stair: Stair, host, member: FramedMember,
                   interval: tuple[float, float], subfloor: float,
                   connection: str) -> FramedMember | None:
    """The ledger board a framed host wall carries ``member`` on, or ``None``.

    Landing framing is its own ledger where it already lies on the host's face: the
    wall-side rim or end joist is the board fastened to the studs, so no second board is
    drawn in it. Off the face a landing ledger takes the member's own depth, bottom flush,
    so nothing hangs below the landing framing into its soffit
    (houses/catlin/notes/stair_landing_post_hangers.md §6).

    Two deliberate differences from the concrete hanger band (both share ``_face_line``'s
    plan position, flush against the host's face on the member's side):

    - **Span** — exactly the run interval the host shares with the member
      (``_best_host_wall``'s third gate measured it); a board spanning the member's full
      run would float past the end of the wall that carries it.
    - **Top** — tracks the member top *interpolated at the interval ends*, so a ledger
      under a partially-carried raked stringer bears where that stretch of stringer
      actually is, clamped at the subfloor like every stair member.
    """
    landing = member.category == "landing_framing"
    profile = member.profile if landing else _LEDGER_PROFILE
    section = cross_section(profile)
    lo, hi = interval
    a, b = _face_line(host, member, section.width_m, lo, hi)
    if landing:
        cross = 0 if abs(member.p1[0] - member.p0[0]) < 1e-6 else 1
        if abs(a[cross] - member.p0[cross]) < section.width_m / 2.0 + 1e-6:
            return None
    top_lo, top_hi = _top_at(member, lo), _top_at(member, hi)
    return FramedMember(
        stair.uid, f"ledger-{host.tag}-{member.child_key}", "hanger", profile,
        a, b, max(subfloor, top_lo - section.depth_m), top_lo, hi - lo,
        z0_end_m=max(subfloor, top_hi - section.depth_m), z1_end_m=top_hi,
        connection=connection)


def _top_at(member: FramedMember, s: float) -> float:
    """The member's top at run coordinate ``s``: z1_m at p0, z1_end_m (raked) at p1."""
    run_axis = 1 if abs(member.p1[0] - member.p0[0]) < 1e-6 else 0
    s0, s1 = member.p0[run_axis], member.p1[run_axis]
    top0 = member.z1_m
    top1 = member.z1_m if member.z1_end_m is None else member.z1_end_m
    if abs(s1 - s0) < 1e-9:
        return max(top0, top1)
    return top0 + (top1 - top0) * (s - s0) / (s1 - s0)


def _spacer_carriage(stair: Stair, host, member: FramedMember,
                     interval: tuple[float, float], subfloor: float, skirt_m: float
                     ) -> tuple[FramedMember, ...]:
    """A skirted stringer held a 2x off the studs, and the flat 2x4 spacer it is screwed
    through. The spacer runs the stringer's bottom edge over the run the wall shares with it,
    from where that edge leaves the floor, so it stands below the skirt's bottom edge.
    Hand check: houses/catlin/notes/stair_skirt_basis.md §6."""
    run_axis = 1 if abs(member.p1[0] - member.p0[0]) < 1e-6 else 0
    cross = 1 - run_axis
    spacer = cross_section(_SPACER_PROFILE)
    near, far = _depth_extent(host, cross)
    studs = [p[cross] for layer in host.depth_layers() if layer.function == "structure"
             for p in layer.polygon] or [near, far]
    side = 1.0 if member.p0[cross] >= (near + far) / 2.0 else -1.0
    stud_face = max(studs) if side > 0 else min(studs)
    finish_face = far if side > 0 else near
    if side * (stud_face + side * spacer.width_m - finish_face) < skirt_m - 1e-6:
        raise ValueError(f"stair {stair.tag}: {host.tag}'s finish and a {skirt_m / 0.0254:.3f}"
                         f"\" skirt do not fit the {spacer.width_m / 0.0254:.2f}\" spacer pocket "
                         f"behind {member.child_key}")
    centre = stud_face + side * (spacer.width_m + cross_section(member.profile).width_m / 2.0)
    moved = []
    for point in (member.p0, member.p1):
        point = list(point)
        point[cross] = centre
        moved.append((point[0], point[1]))
    rise = abs(_top_at(member, member.p1[run_axis]) - _top_at(member, member.p0[run_axis]))
    run = math.dist(member.p0, member.p1)
    depth = plumb_depth(member.profile, rise, run)
    tall = plumb_depth(_SPACER_PROFILE, rise, run)
    lo, hi = interval

    def underside(s: float) -> float:
        return _top_at(member, s) - depth

    # Where the bottom edge is on the floor the stringer bears there, not on the spacer.
    for end in (lo, hi):
        if underside(end) < subfloor - 1e-9:
            other = hi if end == lo else lo
            if underside(other) <= subfloor:
                return (member,)
            reach = end + (other - end) * (subfloor - underside(end)) / (
                underside(other) - underside(end))
            lo, hi = (reach, hi) if end == lo else (lo, reach)
    tag = f"framed-wall-spacer:{host.tag}"
    a, b = [0.0, 0.0], [0.0, 0.0]
    a[cross] = b[cross] = stud_face + side * spacer.width_m / 2.0
    a[run_axis], b[run_axis] = lo, hi
    z_lo, z_hi = underside(lo), underside(hi)
    return (replace(member, p0=moved[0], p1=moved[1], connection=tag),
            FramedMember(stair.uid, f"spacer-{host.tag}-{member.child_key}", "blocking",
                         _SPACER_PROFILE, (a[0], a[1]), (b[0], b[1]), z_lo,
                         z_lo + tall, math.hypot(hi - lo, z_hi - z_lo),
                         z0_end_m=z_hi, z1_end_m=z_hi + tall, connection=tag))


def _bear_stair_on_walls(model: ResolvedModel, stair: Stair,
                         members: tuple[FramedMember, ...], subfloor: float,
                         skirts: dict[str, float] | None = None,
                         post_floor: float | None = None,
                         ) -> tuple[FramedMember, ...]:
    """Give the flight a resolvable load path against the walls it runs beside.

    A stair does not float: its outer stringers and its landing rims run against the
    walls flanking the well, and whatever they miss has to be posted down to the deck
    the flight springs from. Two host kinds, deliberately different:

    - **Foundation concrete** — the stringer/rim is carried on a wall-mounted
      (joist-hanger-style) ledger let into the pour. Annotated
      ``concrete-wall-hanger:{tag}`` *and* given a hanger band as connector geometry, so
      the bearing reads structurally. The band tracks the raked stringer top
      (``z1_m``/``z1_end_m``), so a lower-flight hanger bears at the landing and an
      upper-flight hanger at the arrival deck — never at ``max(z0, z1)`` of a full prism.
    - **Framed wall** — annotated ``framed-wall-ledger:{tag}`` *and* given a real ledger
      board (``_LEDGER_PROFILE``) as connector geometry. A wall ``axis`` is its
      *centreline*, so the board is NOT drawn there (that would be geometry invented
      inside the stud cavity — plans/TODO.md D3); it sits flush against the host's face
      on the member's side, spans exactly the run the host shares with the member, and
      its top tracks the (possibly raked) member top the way the concrete hanger band
      does. Category ``hanger`` on purpose: the interference rules and the hardware
      takeoff already treat that category as a stair-carriage connector, and the
      ``ledger-`` child-key prefix keeps the two kinds tellable apart.
    - **Skirted stringer on a framed wall** — no ledger: the stringer stands a 2x off the
      studs on a flat spacer it is screwed through (``_spacer_carriage``), annotated
      ``framed-wall-spacer:{tag}``.

    Any landing corner no host wall reaches gets a vertical 4x4 post to the subfloor.
    ``skirts`` maps a stringer a skirt board stands beside to the board's thickness.
    """
    hanger_depth = 0.2032  # 8" ledger band
    # Landing framing stops at an authored column's faces and hangs there (post_cuts.py).
    members = frame_landing_to_posts(model, members)

    def corner_key(point: tuple[float, float]) -> tuple[float, float]:
        return (round(point[0], 4), round(point[1], 4))

    def covered_ends(member: FramedMember,
                     interval: tuple[float, float]) -> list[tuple[float, float]]:
        """The member's endpoints the host wall's shared run actually reaches.

        ``interval`` is in the member's run axis — y for a member running in y, x for one
        running in x — matching what ``_wall_run_overlap`` measured.
        """
        axis = 1 if abs(member.p1[0] - member.p0[0]) < 1e-6 else 0
        return [point for point in (member.p0, member.p1)
                if interval[0] - 1e-6 <= point[axis] <= interval[1] + 1e-6]

    out: list[FramedMember] = []
    rims_by_platform: dict[str, list[FramedMember]] = {}
    # A generator-supplied post already occupies its corner; an additional landing post
    # at the same point would duplicate it. Winder boxes bear through their own decks.
    supported_corners: set[tuple[float, float]] = {
        (round(member.p0[0], 4), round(member.p0[1], 4))
        for member in members if member.p0 == member.p1 and member.category == "newel"}
    for member in members:
        if (member.category == "landing_framing"
                and member.child_key.startswith("landing-rim-")
                and not member.child_key.startswith("landing-rim-winder")):
            platform = "-".join(member.child_key.split("-")[:3])  # landing-rim-<name>
            rims_by_platform.setdefault(platform, []).append(member)
        if member.child_key.startswith("landing-rim-winder"):
            # Complete platforms bear through their own plywood decks to the first frame.
            # A second ledger here would occupy a lower deck and duplicate the fitted rim.
            host, _ = _best_host_wall(model, stair, member.p0, member.p1)
            connection = (f"framed-wall-anchor:{host.tag}" if host is not None else
                          "winder-tier-bearing")
            out.append(replace(member, connection=connection))
            continue
        # The deck is carried; the joists and rims under it are what carry. `replace` below
        # preserves whatever category the generator set, so re-emitting these keeps them
        # framing.
        bearable = member.category in ("stringer", "landing_framing")
        if bearable and member.p0 != member.p1:
            skirt_m = (skirts or {}).get(member.child_key, 0.0)
            host, interval = _best_host_wall(model, stair, member.p0, member.p1, skirt_m)
            if host is not None and not host.is_foundation and skirt_m > 0:
                out.extend(_spacer_carriage(stair, host, member, interval, subfloor, skirt_m))
                continue
            if host is not None and not host.is_foundation:
                tag = f"framed-wall-ledger:{host.tag}"
                out.append(replace(member, connection=tag))
                ledger = _framed_ledger(stair, host, member, interval, subfloor, tag)
                if ledger is not None:
                    out.append(ledger)
                if member.category == "landing_framing":
                    # Only the endpoints the wall actually runs past are carried; a host
                    # that overlaps half a rim leaves the far corner needing a post.
                    supported_corners.update(
                        corner_key(point) for point in covered_ends(member, interval))
                continue
            if host is not None:
                tag = f"concrete-wall-hanger:{host.tag}"
                # IRC R317.1: wood fastened straight to a concrete wall is treated.
                out.append(replace(member, connection=tag, material=_TREATED)
                           if member.category == "landing_framing"
                           else replace(member, connection=tag))
                run_axis = 1 if abs(member.p1[0] - member.p0[0]) < 1e-6 else 0
                band_a, band_b = _face_line(
                    host, member, cross_section("hanger").width_m,
                    member.p0[run_axis], member.p1[run_axis], skirt_m)
                if member.category == "stringer":
                    top_p0 = member.z1_m
                    top_p1 = member.z1_m if member.z1_end_m is None else member.z1_end_m
                    out.append(FramedMember(
                        stair.uid, f"hanger-{host.tag}-{member.child_key}", "hanger",
                        "hanger", band_a, band_b,
                        max(subfloor, top_p0 - hanger_depth), top_p0, member.length_m,
                        z0_end_m=max(subfloor, top_p1 - hanger_depth), z1_end_m=top_p1,
                        connection=tag))
                else:
                    out.append(FramedMember(
                        stair.uid, f"hanger-{host.tag}-{member.child_key}", "hanger",
                        "hanger", band_a, band_b,
                        # never below the landing framing, into its soffit
                        max(subfloor, member.z0_m, member.z1_m - hanger_depth), member.z1_m,
                        member.length_m, connection=tag))
                    supported_corners.update(
                        corner_key(point) for point in covered_ends(member, interval))
                continue
        out.append(member)
    # Any platform corner not on a ledgered edge bears on a 4x4 post to the subfloor.
    # The two rims' endpoints are exactly the platform's four corners; the corner shared
    # by both half-width platforms gets one post, sized to the higher platform.
    # An authored post the corner stands in, rising past the platform underside, already
    # carries it: a second 4x4 there would overlap it and bill twice.
    authored = _authored_post_spans(model) if rims_by_platform else []

    def authored_carries(point: tuple[float, float], z_top: float) -> bool:
        return any(box[0] - 1e-6 <= point[0] <= box[2] + 1e-6
                   and box[1] - 1e-6 <= point[1] <= box[3] + 1e-6
                   and z0 < z_top <= z1 + 1e-6
                   for box, z0, z1 in authored)

    posts: dict[tuple[float, float], float] = {}
    for rims in rims_by_platform.values():
        z_top = min(rim.z0_m for rim in rims)  # underside of the platform framing
        for rim in rims:
            for point in (rim.p0, rim.p1):
                key = corner_key(point)
                if key in supported_corners or authored_carries(point, z_top):
                    continue
                posts[key] = max(posts.get(key, z_top), z_top)
    # A post stands on the structural sheet, never on a floating finish laid round it.
    base = subfloor if post_floor is None else min(post_floor, subfloor)
    orient = (1.0, 0.0) if stair.run_direction == "x" else (0.0, 1.0)
    plates = [m for m in members if m.child_key == "well-partition-plate-bottom"]
    for index, (key, z_top) in enumerate(sorted(posts.items())):
        if z_top <= subfloor + 1e-9:
            continue
        point = _against_partition_end(key, plates)
        out.append(FramedMember(stair.uid, f"landing-post-{index:03d}", "landing_framing",
                                "4x4",
                                point, point, base, z_top, z_top - base,
                                orient=orient))
    return tuple(out)


def _against_partition_end(corner: tuple[float, float],
                           plates: list[FramedMember]) -> tuple[float, float]:
    """A corner post on a U-stair's well partition stands face-to-face with its end stud.

    The partition ends on the flight's last riser line (``u_split.py``), a head riser
    board (none on an open-riser flight) short of the landing corner, so the post stands
    under the landing with its face on that plane rather than centred on the rim end.
    """
    half = cross_section("4x4").width_m / 2.0
    for plate in plates:
        axis = 0 if abs(plate.p1[1] - plate.p0[1]) < 1e-6 else 1
        if abs(corner[1 - axis] - plate.p0[1 - axis]) > 1e-4:
            continue
        lo, hi = sorted((plate.p0[axis], plate.p1[axis]))
        side = 1.0 if corner[axis] >= hi - 1e-6 else -1.0
        end = hi if side > 0 else lo
        if -1e-6 <= (corner[axis] - end) * side <= 2.0 * half:
            point = list(corner)
            point[axis] = end + side * half
            return (round(point[0], 6), round(point[1], 6))
    return corner
