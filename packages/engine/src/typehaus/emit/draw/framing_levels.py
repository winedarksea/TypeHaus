"""What S-101 frames on one level: its decks, what carries them, and the marks they share.

Reads each ``ResolvedFloor`` and the authored elements round it. Nothing here draws.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field, replace

from typehaus.emit.draw.datum import drawn_from
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.structural_words import member_words
from typehaus.model.enums import StructuralRole
from typehaus.model.floors import FloorSystem
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.geometry import opening_center
from typehaus.resolve.model import ResolvedFloor, ResolvedModel, ResolvedWall
from typehaus.resolve.room_openings import exterior_side

# JoistSpec leaves spacing unset when the solver's residential default applies; read that
# default from the framing tables rather than restating it, so the sheet cannot drift from
# the joists the resolver actually generated (→ resolve.framing.tables).
DEFAULT_JOIST_SPACING_IN = DEFAULT_SPACING.inches
# A header's midpoint and its opening's centre coincide to well within a jack stud.
HEADER_TO_OPENING_TOLERANCE_M = 0.2
# Plan-view member categories, in the order a schedule reads them.
MEMBER_CATEGORY_TITLES = (
    ("joist", "J", "FLOOR JOIST"),
    ("trimmer", "TR", "TRIMMER JOIST"),
    ("header", "FH", "FLOOR OPENING HEADER"),
    ("rim", "RM", "RIM BOARD"),
    ("blocking", "BL", "BLOCKING"),
    ("sister_joist", "SJ", "SISTER JOIST"),
    ("strongback", "SB", "STRONGBACK"),
)
_CATEGORIES = frozenset(category for category, _prefix, _title in MEMBER_CATEGORY_TITLES)


@dataclass(frozen=True)
class FramedLevel:
    """Everything S-101 draws and schedules for one framed deck."""

    floor: ResolvedFloor
    system: FloorSystem
    bearing_storey: str | None
    declared_bearing_walls: tuple[ResolvedWall, ...] = ()
    role_bearing_walls: tuple[ResolvedWall, ...] = ()
    beams: tuple = ()   # (authored Beam, span_m)
    posts: tuple = ()   # authored Post
    #: (ResolvedWall, FramedMember, opening tag or ""). A ``Door.header_in_band`` header is
    #: one entry too: its first ply, renamed to the ply count, over the door.
    headers: tuple = ()
    connectors: tuple = ()  # authored Connector
    band_plies: frozenset = frozenset()  # floor child keys scheduled as a band header
    marks: dict = field(default_factory=dict)  # element/child tag -> mark


def framed_levels(model: ResolvedModel, storey: str) -> tuple[FramedLevel, ...]:
    """Every framed deck on ``storey``, in deck-tag order, sharing ONE mark table.

    ``"{deck}/category:joist"`` is a deck's first mark of a kind and ``"{deck}/joist/{size}"``
    the mark of one size; beams, posts and headers are keyed on their own tags. The numbers are
    the whole set's (``framing_marks``).
    """
    from typehaus.emit.draw.framing_marks import framing_marks

    levels = bare_levels(model, storey)
    if not levels:
        return ()
    house = framing_marks(model)
    shared = {}
    for key, _prefix, _spec in level_items(levels):
        shared[key] = house[key]
        deck, _, member = key.partition("/")
        if (kind := member.partition("/")[0]) in _CATEGORIES:
            shared.setdefault(f"{deck}/category:{kind}", house[key])
    return tuple(replace(level, marks=shared) for level in levels)


def bare_levels(model: ResolvedModel, storey: str) -> tuple[FramedLevel, ...]:
    """The decks of ``storey`` before they are marked."""
    hung = _hung(model)
    return tuple(level for floor in sorted(model.floors, key=lambda item: item.tag)
                 if floor.storey == storey
                 and (level := _framed_level(model, floor, hung)) is not None)


def _framed_level(model: ResolvedModel, floor: ResolvedFloor,
                  hung: set[tuple[str, str]]) -> FramedLevel | None:
    system = model.plan.by_tag(floor.tag)
    if not isinstance(system, FloorSystem):
        return None  # defensive; every ResolvedFloor is sourced from a FloorSystem

    declared = tuple(wall for tag in system.joists.bearing_refs
                     if (wall := model.wall(tag)) is not None)
    bearing_storey = declared[0].storey if declared else None
    role_walls = tuple(wall for wall in model.walls
                       if wall.storey == bearing_storey and _is_bearing_role(model, wall)
                       and wall not in declared)
    beams = _load_path_beams(model, system, hung)
    posts = _load_path_posts(model, beams)
    band_headers, band_plies = _band_headers(model, floor)
    outside = tuple(wall for wall in model.walls if wall.storey == bearing_storey
                    and wall not in declared and wall not in role_walls
                    and exterior_side(model, wall) is not None)
    headers = (*_wall_headers(model, (*declared, *role_walls, *outside)), *band_headers)
    connectors = tuple(element for element in model.plan.all_elements()
                       if element.element_kind == "Connector"
                       and _connects_any(element, declared, beams, posts))
    return FramedLevel(floor=floor, system=system, bearing_storey=bearing_storey,
                       declared_bearing_walls=declared, role_bearing_walls=role_walls,
                       beams=beams, posts=posts, headers=headers, connectors=connectors,
                       band_plies=band_plies)


#: ``(key, prefix, spec)``: what is marked, and what must be alike for two to share a mark.
MarkItem = tuple[str, str, tuple]


def level_items(levels: Sequence[FramedLevel]) -> Iterator[MarkItem]:
    """Everything the decks of one storey mark, in schedule order."""
    for category, prefix, _title in MEMBER_CATEGORY_TITLES:
        for level in levels:
            spacing = joist_spacing_in(level.system) if category == "joist" else None
            for member in scheduled_members(level, category):
                # Floor trusses are made to an order: another deck's loads are another truss.
                order = level.system.truss_order if "truss" in member.profile else None
                yield (f"{level.floor.tag}/{category}/{member.profile}", prefix,
                       (member_words(member.profile), spacing,
                        order.model_dump_json() if order is not None else ""))
    for level in levels:
        yield from beam_post_items(level.beams, level.posts)
    for level in levels:
        yield from header_items(level.headers)


def beam_post_items(beams: Sequence[tuple], posts: Sequence) -> Iterator[MarkItem]:
    for beam, _span in beams:
        yield beam.tag, "BM", (beam.tag,)
    for post in posts:
        yield post.tag, "PS", (post.tag,)


def header_items(headers: Sequence[tuple]) -> Iterator[MarkItem]:
    """``"{wall}/{child key}"``: headers alike in size, length and jamb studs share a mark."""
    for wall, member, _opening in headers:
        yield (f"{wall.tag}/{member.child_key}", "H",
               (member_words(member.profile), feet_inches(member.length_m),
                jamb_studs(wall, member)))


def jamb_studs(wall: ResolvedWall, header) -> tuple[int, int] | None:
    """``(jacks, kings)`` at each end of ``header``, the fewer where its ends differ."""
    number = header.child_key.removeprefix("header-")
    if not number.isdigit():
        return None
    keys = [m.child_key for m in wall.members if m.category in ("jack", "king")]
    ends = [tuple(sum(k.startswith(f"{kind}-{number}-{end}") for k in keys)
                  for kind in ("jack", "king")) for end in "lr"]
    found = min(ends)
    return found if found[0] else None


def _is_bearing_role(model: ResolvedModel, wall: ResolvedWall) -> bool:
    authored = model.plan.by_tag(wall.tag)
    return getattr(authored, "structural_role", None) is StructuralRole.BEARING


def _hung(model: ResolvedModel) -> set[tuple[str, str]]:
    """``(carrier, floor)`` of every hung joist end."""
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.hung import hung_connections

    house = drawn_from(model)
    return memo(house, "hung", lambda: {
        (end.carrier_tag, end.member_floor) for end in hung_connections(
            house, DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection)})


def _load_path_beams(model: ResolvedModel, system: FloorSystem,
                     hung_on: set[tuple[str, str]]) -> tuple:
    """Beams the deck bears on or hangs from, those standing on them and those hung in its
    joists, with their measured span."""
    refs = dict.fromkeys([*system.joists.bearing_refs, *sorted(
        carrier for carrier, floor in hung_on if floor == system.tag)])
    held = [e for tag in refs
            if (e := model.plan.by_tag(tag)) is not None and e.element_kind == "Beam"]
    tags = {beam.tag for beam in held}
    hung = {tag for c in model.plan.elements_of_kind("Connector")
            if c.kind.value == "joist_hanger" and system.tag in c.connects
            and c.hanger_spec_pair(model.plan) is None for tag in c.connects}
    held += [beam for beam in model.plan.elements_of_kind("Beam") if beam.tag not in tags
             and (tags & set(beam.bearing_refs) or beam.tag in hung)]
    return tuple((beam, _beam_span_m(model, beam)) for beam in sorted(held, key=lambda b: b.tag))


def _beam_span_m(model: ResolvedModel, beam) -> float:
    start, end = model.plan.by_tag(beam.start_node), model.plan.by_tag(beam.end_node)
    if start is None or end is None:
        return 0.0
    (x0, y0), (x1, y1) = start.position.xy_m, end.position.xy_m
    return ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5


def _load_path_posts(model: ResolvedModel, beams: tuple) -> tuple:
    """The posts those beams bear on — the next link down the load path."""
    tags = {ref for beam, _span in beams for ref in beam.bearing_refs}
    posts = [model.plan.by_tag(tag) for tag in sorted(tags)]
    return tuple(post for post in posts if post is not None and post.element_kind == "Post")


def _wall_headers(model: ResolvedModel, walls: tuple) -> tuple:
    out = []
    for wall in walls:
        for member in wall.members:
            if member.category != "header":
                continue
            out.append((wall, member, member.opening_tag
                        or _opening_for_header(model, wall, member)))
    return tuple(out)


def _band_headers(model: ResolvedModel, floor: ResolvedFloor) -> tuple[tuple, frozenset]:
    """The flush headers this deck's band carries (``resolve/band_headers``), one entry each,
    and the child keys of every ply they use.

    The plies are the floor's own ``sister_joist`` members; the entry is the first one with
    its profile spelled as the built-up beam (``2-1.25x11.875 rim``: the edge rim plus its ply,
    which the count includes), so the header schedule and the plan key read it as one header,
    the way a wall's ``2-2x10`` reads.
    """
    from typehaus.resolve.band_headers import band_header, band_header_doors

    out, plies = [], set()
    for door in band_header_doors(model.plan):
        if door.header_in_band != floor.tag:
            continue
        found = band_header(model, door.tag)
        wall = model.wall(found.wall) if not isinstance(found, str) else None
        if wall is None:
            continue  # integrity.header_in_band reports it
        ply = found.plies[0]
        count = len(found.plies) + (1 if ply.profile.endswith(" rim") else 0)
        out.append((wall, replace(ply, profile=f"{count}-{ply.profile}"), door.tag))
        plies.update(member.child_key for member in found.plies)
    return tuple(out), frozenset(plies)


def _opening_for_header(model: ResolvedModel, wall: ResolvedWall, member) -> str:
    """Name the opening a header spans by matching midpoints along the wall axis."""
    midpoint = ((member.p0[0] + member.p1[0]) / 2.0, (member.p0[1] + member.p1[1]) / 2.0)
    for opening in model.openings:
        if opening.host_wall != wall.tag:
            continue
        center = opening_center(wall, opening)
        if center is None:
            continue
        if (abs(center[0] - midpoint[0]) + abs(center[1] - midpoint[1])
                < HEADER_TO_OPENING_TOLERANCE_M):
            return opening.tag
    return ""


def _connects_any(connector, walls: tuple, beams: tuple, posts: tuple) -> bool:
    known = {wall.tag for wall in walls} | {beam.tag for beam, _ in beams} | {p.tag for p in posts}
    return bool(set(connector.connects) & known)


def scheduled_members(level: FramedLevel, category: str) -> list:
    """The deck's members of ``category`` its member schedule counts: a band header's plies
    are scheduled once, as the header."""
    return [member for member in level.floor.members if member.category == category
            and member.child_key not in level.band_plies]


def joist_spacing_in(system: FloorSystem) -> float:
    return (system.joists.spacing.inches if system.joists.spacing is not None
            else DEFAULT_JOIST_SPACING_IN)


def joist_label(system: FloorSystem) -> str:
    return f'{member_words(system.joists.member)} @ {joist_spacing_in(system):.0f}" O.C.'
