"""Wall backing: is there anything behind the thing that hangs on the wall?

Three checks: a ref that resolves to nothing is an ERROR, because a typo must not silently
delete a band; whether a band *covers* what hangs in front of it, and whether its ends reach
anything to nail to, are ADVISORY, because outside one case no code requires backing at all.

**What the code actually says.** A handrail or guard carries IRC **Table R301.5**'s 200 lb
concentrated load applied in any direction at any point along the top — adopted by Minnesota
via Minn. Rules ch. 1309 — and the IRC prescribes no attachment detail whatsoever, so the
blocking is discretionary in form and mandatory in effect. Everything else here has no code
behind it: ADA does not reach a private residence, the IRC sets no grab-bar load, and the
250 lb figure people quote is IBC 1607.7, whose one-and-two-family exception drops it back to
the 200 lb handrail case. The best-written spec worth borrowing is California's CRC
R328.1.1 — 2x8 nominal minimum, 32" to 39-1/4" above the floor, flush with the framing — and
borrowing it is a house's decision, not this engine's. So an unbacked body is a recommendation
in the house's name, except a machine or an electrical enclosure, a FAIL: its maker requires a
solid fixing.

**This check grades coverage, not capacity.** Whether a 3/4" plywood band carries a grab bar
is an engineering question and belongs to a named register item (#65), not to a check that
has no load to compute against. The same discipline ``mep.deck_equipment_support`` keeps.

Read off ``framing/carriers.backing_wall``, the same derivation the framing pass uses, so the
wall a band is framed in and the wall a body is graded against cannot drift apart.
"""

from __future__ import annotations

from collections.abc import Iterator

from typehaus.checks._authoring import advisory, defect, not_applicable, passed, recommendation
from typehaus.checks.advisory.backing_hung import STUD_CATEGORIES, cabinet_over, rail_support
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result, failed
from typehaus.model.enums import DeviceKind, EquipmentKind
from typehaus.model.mep import ElectricalDevice, Equipment
from typehaus.model.placeables import Mount, MountKind
from typehaus.model.spatial import Appliance, Fixture, Furniture
from typehaus.model.structure import Post
from typehaus.quantities import M_PER_IN
from typehaus.resolve.backing_datum import band_datum_offset_m, face_room
from typehaus.resolve.framing.backing_panels import (
    BackingBand,
    backing_bands,
    band_face_height_m,
    posts_at_band,
)
from typehaus.resolve.framing.carriers import backing_wall
from typehaus.resolve.framing.posts import posts_by_wall
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedWall

#: How far a fastener may miss the band and still land in it. A bracket hole is drilled to a
#: hole in a plate, not to a laser line, and an authored elevation is a nominal.
_REACH_M = 1.0 * M_PER_IN


#: The placed-body families that can hang on a wall. Each carries ``type_ref``,
#: ``position`` and ``rotation``; ``Element`` itself declares none of them.
WallMountedBody = Furniture | Fixture | Appliance | ElectricalDevice | Equipment

#: The electrical devices heavy enough to want backing: a box screws to a stud, an
#: enclosure hangs off the wall face.
_BACKED_DEVICE_KINDS = frozenset({DeviceKind.PANEL, DeviceKind.METER, DeviceKind.DISCONNECT})

#: Equipment that rides on its own ducts or pipes (a plenum, hood, mixing box, inline fan),
#: not on a wall bracket.
_UNBACKED_EQUIPMENT_KINDS = frozenset({EquipmentKind.DUCT_MANIFOLD, EquipmentKind.MIXING_BOX,
                                       EquipmentKind.PLENUM, EquipmentKind.WATER_MANIFOLD,
                                       EquipmentKind.FAN, EquipmentKind.VENT_TERMINAL})


def _bodies_and_types(
        ctx: CheckContext) -> Iterator[tuple[WallMountedBody, object, Mount]]:
    """Every wall-mounted body in the plan, with the type that gives it a footprint."""
    catalogs = (
        (Furniture, {item.tag: item for item in ctx.plan.library.furniture_types}),
        (Fixture, {item.tag: item for item in ctx.plan.library.fixture_types}),
        (Appliance, {item.tag: item for item in ctx.plan.library.appliance_types}),
        (ElectricalDevice, {item.tag: item
                            for item in ctx.plan.library.electrical_device_types}),
        (Equipment, {item.tag: item for item in ctx.plan.library.equipment_types}),
    )
    for storey_tag in ctx.plan.elements:
        for element in ctx.plan.storey_elements(storey_tag):
            for kind, types in catalogs:
                if not isinstance(element, kind):
                    continue
                if (isinstance(element, ElectricalDevice)
                        and element.kind not in _BACKED_DEVICE_KINDS):
                    continue
                if isinstance(element, Equipment) and element.kind in _UNBACKED_EQUIPMENT_KINDS:
                    continue
                body_type = types.get(element.type_ref)
                if body_type is None:
                    continue
                mount = element.mount or getattr(body_type, "mount", None)
                if mount is None or mount.kind is not MountKind.WALL:
                    continue
                yield element, body_type, mount


def _is_framed(wall: ResolvedWall) -> bool:
    """Whether this wall has a stud cavity a band could be let into.

    Read off the members the framing pass *emitted*, not off the assembly's layer list. A
    body on an 8" concrete wall takes an anchor, not blocking, and reporting "no backing"
    against it would be noise the reader learns to scroll past — but the inverse mistake is
    worse, and this check made it first: an over-eager test called every framed wall in the
    kitchen solid and turned twenty real findings into twenty N/As. ``Result.NOT_APPLICABLE``
    has to be earned from positive evidence, and a wall that emitted no stud is that
    evidence.
    """
    return any(member.category in STUD_CATEGORIES for member in wall.members)


@check(Tier.ADVISORY, "advisory.wall_backing_present")
def wall_backing_present(ctx: CheckContext) -> list[Finding]:
    """A wall-mounted body wants a band behind it at the height it hangs."""
    bodies = list(_bodies_and_types(ctx))
    if not bodies:
        return [not_applicable(
            "advisory.wall_backing_present",
            "nothing in this plan mounts on a wall, so no body is hanging off one")]
    bands = backing_bands(ctx.plan)
    out: list[Finding] = []
    for body, body_type, mount in bodies:
        if isinstance(body, Furniture) and body.host_fixture_ref is not None:
            from typehaus.checks.integrity.wall_mounts import best_host

            placed = next((obj for obj in ctx.model.canvas_objects if obj.uid == body.uid), None)
            host = best_host(ctx.model, placed, ctx) if placed is not None else None
            if host is not None and host.gap_m <= 1e-6:
                out.append(not_applicable(
                    "advisory.wall_backing_present",
                    f"{body.tag} fastens to fixture {host.tag}; cabinet support replaces "
                    "in-wall backing (coverage is not a fastening-capacity calculation)",
                    (body.tag, host.tag)))
            else:
                out.append(defect(
                    "advisory.wall_backing_present",
                    f"{body.tag} does not bear on its declared fixture support",
                    (body.tag, body.host_fixture_ref)))
            continue
        found = backing_wall(ctx.plan, ctx.model, body, body_type)
        if found is None:
            # Never a silent skip. ``backing_wall`` matches a body to the wall its back
            # faces within a face tolerance, and a body whose type footprint is its *stand*
            # rather than its hung depth — a 98" display 16 1/2" deep, a curtain rod on
            # 4" returns — squares onto nothing. That is a gap in the evidence, not a
            # verdict, and reporting it is how the gap stays visible.
            out.append(advisory(
                "advisory.wall_backing_present",
                f"{body.tag} mounts on a wall, but no wall in the plan squares onto its "
                f"back within a face of it, so there is no wall to grade backing against",
                (body.tag,), Result.UNKNOWN,
                fix=f"check {body.type_ref}'s footprint depth against how {body.tag} "
                    f"actually hangs, or move it onto its wall"))
            continue
        wall, station = found
        tags = (body.tag, wall.tag)
        if getattr(body_type, "carrier_bay_width", None) is not None:
            # A wall-hung bowl bolts to the steel frame standing in the bay, which carries
            # the whole seated load and is framed by ``framing/carriers.py``. Backing behind
            # it would be a board nothing fastens to.
            out.append(not_applicable(
                "advisory.wall_backing_present",
                f"{body.tag} hangs on an in-wall carrier frame in {wall.tag}, which is what "
                f"carries it — a backing band is not the load path here", tags))
            continue
        opening = _opening_holding(ctx, wall, station, body, body_type)
        if opening is not None:
            out.append(not_applicable(
                "advisory.wall_backing_present",
                f"{body.tag} stands within {opening}'s rough opening on {wall.tag}, so it "
                f"fixes into the opening's head and jambs, not the wall face", tags))
            continue
        if not _is_framed(wall):
            out.append(not_applicable(
                "advisory.wall_backing_present",
                f"{body.tag} hangs on {wall.tag}, which has no framed cavity — a body on a "
                f"solid wall takes an anchor, not blocking", tags))
            continue
        attachment = getattr(getattr(body, "location", None), "attachment", None)
        if (isinstance(body, ElectricalDevice) and attachment is not None
                and face_room(ctx.model, wall, attachment.face, station) is None):
            block = next((b for b in ctx.model.mount_blocks if body.tag in b.holds), None)
            if block is not None:  # the derived standoff over the cladding is its backer
                out.append(passed(
                    "advisory.wall_backing_present",
                    f"{body.tag} hangs on the outdoor face of {wall.tag}, on {block.kind} "
                    f"{block.tag} over the cladding", (*tags, block.tag)))
                continue
            out.append(advisory(
                "advisory.wall_backing_present",
                f"{body.tag} hangs on the outdoor face of {wall.tag}: a band in the stud "
                f"cavity is not behind it, and the backer it takes over the cladding is "
                f"modelled nowhere", tags, Result.UNKNOWN,
                fix=f"confirm {body.tag}'s mounting backer with the utility or installer"))
            continue
        if mount.elevation is None:
            out.append(advisory(
                "advisory.wall_backing_present",
                f"{body.tag} mounts on {wall.tag} but states no mount elevation, so there "
                f"is no height to put a band at", tags, Result.UNKNOWN,
                fix=f"set Mount.elevation on {body.tag}"))
            continue
        if isinstance(body, (Furniture, Equipment)) and body_type.wall_fixing_points:
            # A bar spans empty wall between its two posts. Requiring a midpoint band
            # would add timber where there is no fixing; the discrete check reads actual
            # emitted wood at every post, including its face and finished-floor datum.
            out.append(not_applicable(
                "advisory.wall_backing_present",
                f"{body.tag} declares discrete fixings; advisory.wall_fixing_support "
                "grades each post against emitted studs and backing", tags))
            continue
        low = _band_datum_low(ctx, body, wall, mount)
        face = _body_face(ctx, body, wall)
        covering = [b for b in bands.get(wall.tag, ())
                    if "both" in (face, b.face) or b.face == face
                    if _band_spans(ctx, wall, b, low) and _covers_station(b, station, wall)]
        if not covering and _blocking_course_behind(wall, low, station):
            out.append(passed(
                "advisory.wall_backing_present",
                f"{body.tag} hangs at {low / M_PER_IN:.0f}\" on {wall.tag}, backed by the "
                f"wall's in-line blocking course at that height", tags))
        elif covering:
            names = ", ".join(sorted(b.tag for b in covering))
            out.append(passed(
                "advisory.wall_backing_present",
                f"{body.tag} hangs at {low / M_PER_IN:.0f}\" on {wall.tag}, backed by "
                f"{names}", tags))
        elif (held := rail_support(ctx, body, wall, bands.get(wall.tag, ()))):
            out.append(passed(
                "advisory.wall_backing_present",
                f"{body.tag} hangs on a suspension rail screwed to {held} in "
                f"{wall.tag}", tags))
        elif (cabinet := cabinet_over(ctx, body, body_type)) is not None:
            out.append(not_applicable(
                "advisory.wall_backing_present",
                f"{body.tag} screws up into {cabinet}, which its top meets, not to {wall.tag}",
                (*tags, cabinet)))
        else:
            grade = defect if isinstance(body, (Equipment, ElectricalDevice)) else recommendation
            out.append(grade(
                "advisory.wall_backing_present",
                f"{body.tag} hangs at {low / M_PER_IN:.0f}\" on {wall.tag} with no backing "
                f"band behind it. Nothing in the IRC requires one; this is the irreversible "
                f"item, since after the drywall closes it is a demolition", tags,
                fix=f"author a WallBacking on {wall.tag} spanning "
                    f"{low / M_PER_IN:.0f}\" above its sill datum"))
    return out


def _body_face(ctx: CheckContext, body: WallMountedBody, wall: ResolvedWall) -> str:
    """The face of ``wall`` the body hangs on: "left", "right", or "both" for a body set
    through the wall (a frost-free hydrant), which a band on either face can seat.

    A band let in on the other face of a staggered or double wall is not behind it.
    """
    (x0, y0), (x1, y1) = wall.axis

    def across(x: float, y: float) -> float:
        return (y - y0) * (x1 - x0) - (x - x0) * (y1 - y0)

    placed = next((obj for obj in ctx.model.canvas_objects if obj.uid == body.uid), None)
    if placed is not None and placed.footprint:
        sides = [across(*point) for point in placed.footprint]
        reach = _REACH_M * ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        if min(sides) < -reach and max(sides) > reach:
            return "both"
    attachment = getattr(getattr(body, "location", None), "attachment", None)
    if attachment is not None:
        return attachment.face
    return "left" if across(*body.position.xy_m) > 0 else "right"


def _band_spans(ctx: CheckContext, wall: ResolvedWall, band: BackingBand,
                low: float) -> bool:
    """Whether the band, on the wall's sill datum, stands behind a body bottom at ``low``."""
    bottom = band.elevation_m + (band_datum_offset_m(ctx.model, wall, band) or 0.0)
    return bottom - _REACH_M <= low <= bottom + band.height_m + _REACH_M


def _band_datum_low(ctx: CheckContext, body: WallMountedBody, wall: ResolvedWall,
                    mount: Mount) -> float:
    """The body's bottom on the band's datum, the wall's sill datum.

    ``Mount.elevation`` is off the room's FINISHED floor (``resolve/placeables``) and a band
    is off ``base_ref_z_m``; they differ by the covering and, in the garage, by the 22"
    stem. Read the resolved body's absolute bottom; fall back to the mount only unplaced.
    """
    placed = next((obj for obj in ctx.model.canvas_objects if obj.uid == body.uid), None)
    if placed is None or placed.body_z0_m is None:
        return mount.elevation.meters
    return placed.body_z0_m - wall.base_ref_z_m


def _opening_holding(ctx: CheckContext, wall: ResolvedWall, station: float,
                     body: WallMountedBody, body_type: object) -> str | None:
    """The opening whose rough opening wholly holds this body (an inside-mount shade)."""
    placed = next((obj for obj in ctx.model.canvas_objects if obj.uid == body.uid), None)
    if placed is None or placed.body_z0_m is None or placed.body_z1_m is None:
        return None
    half = body_type.footprint[0].meters / 2
    for opening in ctx.model.openings:
        if opening.host_wall != wall.tag or opening.height_m is None:
            continue
        sill = wall.base_ref_z_m + opening.sill_m
        if (abs(station - opening.center_along_m) + half <= opening.width_m / 2 + _REACH_M
                and sill - _REACH_M <= placed.body_z0_m
                and placed.body_z1_m <= sill + opening.height_m + _REACH_M):
            return opening.tag
    return None


def _blocking_course_behind(wall: ResolvedWall, low: float, station: float) -> bool:
    """Whether a ``FramingSpec.blocking_heights`` course stands at ``low`` behind ``station``.

    A course is a row of blocks fitted between the studs, so it is read as one run: its
    stations span from its first block's end to its last's.
    """
    (x0, y0), (x1, y1) = wall.axis
    axis_len = float(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5) or 1.0
    ux, uy = (x1 - x0) / axis_len, (y1 - y0) / axis_len
    base = wall.base_ref_z_m
    courses: dict[str, list[float]] = {}
    for member in wall.members:
        if member.category != "blocking" or not member.child_key.startswith("blocking-"):
            continue
        if not (member.z0_m - base - _REACH_M <= low <= member.z1_m - base + _REACH_M):
            continue
        course = courses.setdefault(member.child_key.split("-")[1], [])
        course.extend((p[0] - x0) * ux + (p[1] - y0) * uy for p in (member.p0, member.p1))
    return any(min(run) - _REACH_M <= station <= max(run) + _REACH_M
               for run in courses.values())


def _covers_station(band: BackingBand, station: float, wall: ResolvedWall) -> bool:
    """Whether the band's run reaches the station the body sits at."""
    start: float = band.start_m or 0.0
    if band.length_m is None:
        (x0, y0), (x1, y1) = wall.axis
        end = float(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    else:
        end = start + band.length_m
    return start - _REACH_M <= station <= end + _REACH_M


@check(Tier.INTEGRITY, "integrity.wall_backing_ref")
def wall_backing_ref(ctx: CheckContext) -> list[Finding]:
    """A band must name a real wall, fit inside it, and mean its own section string."""
    bands = backing_bands(ctx.plan)
    if not bands:
        return [not_applicable("integrity.wall_backing_ref",
                               "this plan authors no WallBacking, so no band names a wall")]
    out: list[Finding] = []
    for wall_tag, wall_bands in sorted(bands.items()):
        wall = ctx.model.wall(wall_tag)
        for band in sorted(wall_bands, key=lambda b: b.tag):
            tags = (band.tag, wall_tag)
            if wall is None:
                out.append(failed(
                    "integrity.wall_backing_ref",
                    f"backing {band.tag} names no wall {wall_tag!r}: the band would be "
                    f"silently dropped and the wall closed with nothing in it", tags))
                continue
            (x0, y0), (x1, y1) = wall.axis
            axis_len = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
            start = band.start_m or 0.0
            if start >= axis_len - 1e-9:
                out.append(failed(
                    "integrity.wall_backing_ref",
                    f"backing {band.tag} starts at {start / M_PER_IN:.1f}\" along "
                    f"{wall_tag}, which is only {axis_len / M_PER_IN:.1f}\" long", tags))
                continue
            offset = band_datum_offset_m(ctx.model, wall, band)
            if offset is None:
                out.append(failed(
                    "integrity.wall_backing_ref",
                    f"backing {band.tag} is measured from the finished floor, but no room "
                    f"stands on its {band.face} face of {wall_tag} to have one", tags))
                continue
            if band.elevation_m + offset + band.height_m > wall.z1_m - wall.z0_m + 1e-9:
                out.append(failed(
                    "integrity.wall_backing_ref",
                    f"backing {band.tag} tops out at "
                    f"{(band.elevation_m + offset + band.height_m) / M_PER_IN:.1f}\" on a "
                    f"{(wall.z1_m - wall.z0_m) / M_PER_IN:.1f}\" wall", tags))
                continue
            stated = band_face_height_m(band.profile)
            if abs(stated - band.height_m) > 0.5 * M_PER_IN:
                out.append(failed(
                    "integrity.wall_backing_ref",
                    f"backing {band.tag} is authored {band.height_m / M_PER_IN:.1f}\" tall "
                    f"but its {band.profile!r} section is {stated / M_PER_IN:.1f}\" — one of "
                    f"the two is wrong, and an unparsed section falls back to a 2x6 silently",
                    tags))
                continue
            out.append(passed(
                "integrity.wall_backing_ref",
                f"backing {band.tag} on {wall_tag}: {band.height_m / M_PER_IN:.1f}\" of "
                f"{band.profile} at {band.elevation_m / M_PER_IN:.0f}\" above the "
                f"{'finished floor' if band.datum == 'finished-floor' else 'floor'}"
                + (f" ({band.purpose})" if band.purpose else ""), tags))
    return out


#: How far a band end may sit from a stud face and still be nailable. Same 1" a fastener
#: gets above, and for the same reason: a framer cuts to a bay, not to a laser line.
_BEARING_REACH_M = 1.0 * M_PER_IN


def floating_band_ends(
        wall: ResolvedWall,
        bands: tuple[BackingBand, ...] | list[BackingBand],
        posts: tuple[Post, ...] = (),
) -> list[tuple[str, float, float]]:
    """Band ends on this wall that land in open bay, as ``(tag, station_m, gap_m)``.

    A board is nailed at its ends. An end that stops mid-bay has nothing behind it, so the
    block hangs off one nail and a bracket screwed near it pulls out. A post in the wall takes
    nails where it stands behind the whole board (``posts_at_band``).

    **An end at the wall's own end is exempt**: the plates and the corner pack close it.
    The authored tag is recovered by re-sorting the bands with the emitter's own key,
    ``(elevation_m, tag)``, so a finding names something an author can edit.
    """
    runs = [m for m in wall.members if m.child_key.startswith("backing-")]
    if not runs:
        return []
    (x0, y0), (x1, y1) = wall.axis
    axis_len = float(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    if axis_len <= 0.0:
        return []
    dx, dy = (x1 - x0) / axis_len, (y1 - y0) / axis_len

    def station(point) -> float:
        return (point[0] - x0) * dx + (point[1] - y0) * dy

    faces: list[float] = []
    for member in wall.members:
        if member.category not in STUD_CATEGORIES:
            continue
        centre = (station(member.p0) + station(member.p1)) / 2.0
        half = cross_section(member.profile).width_m / 2.0
        faces.append(centre - half)
        faces.append(centre + half)
    ordered = sorted(bands, key=lambda b: (b.elevation_m, b.tag))
    ends: dict[int, list[float]] = {}
    for member in runs:
        ends.setdefault(int(member.child_key.split("-")[1]), []).extend(
            (station(member.p0), station(member.p1)))
    out: list[tuple[str, float, float]] = []
    for member in sorted(runs, key=lambda m: m.child_key):
        index = int(member.child_key.split("-")[1])
        tag = ordered[index].tag if index < len(ordered) else member.child_key
        carried = (posts_at_band(wall, ordered[index], posts, member.z0_m, member.z1_m, (dx, dy),
                                 (x0, y0))[1] if index < len(ordered) else [])
        held = [*faces, *(face for run in carried for face in run)]
        for end in (station(member.p0), station(member.p1)):
            if end <= _BEARING_REACH_M or end >= axis_len - _BEARING_REACH_M:
                continue
            if sum(abs(e - end) < 1e-4 for e in ends[index]) > 1:
                continue  # it butts a sibling at a box notch
            if held and (gap := min(abs(end - face) for face in held)) > _BEARING_REACH_M:
                out.append((tag, end, gap))
    return out


@check(Tier.ADVISORY, "advisory.wall_backing_bearing")
def wall_backing_bearing(ctx: CheckContext) -> list[Finding]:
    """Both ends of a backing band want a stud face to nail to."""
    bands = backing_bands(ctx.plan)
    walls = [wall for wall in ctx.model.walls
             if any(m.child_key.startswith("backing-") for m in wall.members)]
    if not walls:
        return [not_applicable(
            "advisory.wall_backing_bearing",
            "no wall in this model resolved a backing member, so no band has an end to land")]
    posts = posts_by_wall(ctx.plan)
    out: list[Finding] = []
    for wall in sorted(walls, key=lambda w: w.tag):
        floating = floating_band_ends(wall, bands.get(wall.tag, ()), posts.get(wall.tag, ()))
        if not floating:
            out.append(passed(
                "advisory.wall_backing_bearing",
                f"every backing band on {wall.tag} ends on a stud face or at the wall's own "
                f"end", (wall.tag,)))
            continue
        for tag, end, gap in floating:
            out.append(defect(
                "advisory.wall_backing_bearing",
                f"backing {tag} on {wall.tag} ends at {end / M_PER_IN:.1f}\" along the wall, "
                f"{gap / M_PER_IN:.1f}\" clear of the nearest stud face. A block with a free "
                f"end is nailed at one end only, and a bracket screwed near it levers out",
                (tag, wall.tag),
                fix=f"give {tag} a start/length that lands both ends on a stud face — fill "
                    f"the bay — or run it to the wall's end"))
    return out
