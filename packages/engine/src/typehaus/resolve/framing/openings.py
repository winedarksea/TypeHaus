"""Opening framing: the king/jack/header pack and the per-operation patterns.

Split out of ``solver.py`` when door operation started to matter: a swing door, an overhead
sectional and a bifold share a rough opening but not a load path, and the wall solver has no
business knowing which is which. Every dimension used here comes from
:mod:`typehaus.resolve.framing.tables`.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from typehaus.hardware.catalog import ROLE_POCKET_DOOR_FRAME_KIT
from typehaus.model.door_hardware import JambFraming
from typehaus.model.enums import DoorOperation
from typehaus.quantities import M_PER_IN
from typehaus.quantities import m as _m
from typehaus.resolve.framing.head_filler import head_filler
from typehaus.resolve.framing.header_choice import HeaderChoice, ladder_header
from typehaus.resolve.framing.point_cripples import (
    POINT_CRIPPLE_PREFIX,
    clear_of_points,
    point_stations,
)
from typehaus.resolve.framing.short_members import MIN_STUD_LINE_M
from typehaus.resolve.framing.stud_module import OpeningStudModule, opening_stud_module
from typehaus.resolve.framing.tables import (
    OVERHEAD_TRACK_MEMBER,
    POCKET_SPLIT_STUD_MEMBER,
    POCKET_SPLIT_STUD_MEMBER_2X6,
    POCKET_SPLIT_STUD_SPACING,
    jamb_pack_counts,
    member_actual,
    opening_framing_pattern,
    pocket_wall_is_deep,
)
from typehaus.resolve.framing.terminal_bays import clear_of_spans
from typehaus.resolve.geometry import add, scale
from typehaus.resolve.geometry_walls import cuts_layer
from typehaus.resolve.intervals import merge
from typehaus.resolve.model import FramedMember

#: A penetration at or under this, in inches, is a BORE: too small for any framing to be
#: organised around it. The number is the board — a 2x4 laid flat is 3 1/2" — and a hole
#: narrower than that cannot be given a rough sill, a head, a jamb post or a buck cut FROM
#: that board, because every one of them would be wider than the hole it frames.
#:
#: Above it a penetration interrupts a wall exactly as a sash does and is framed the same
#: way. catlin has one of each, which is why the line is drawn on SIZE and not on "is it a
#: penetration": the two 7" ERV sleeves DO take a rough sill and DO pack girt block stations
#: at their jambs (`test_hardware_takeoff` has carried that arithmetic since 2026-09-11, +9),
#: and the two 2 1/2" hydrant bores must not.
#:
#: What framing a bore cost, measured: a 3/8" buck and three 3-ply blocks around each hole; a
#: rough sill and rough head spanning the FULL 13 1/4" bay, which in turn broke the authored
#: `WallBacking` the hydrant mounts to — clipping BK-M-S1-HYD from 29 1/4" to 16" and
#: deleting BK-S-S1-HYD outright, at 0 FAIL; W-M-S1's girt block module reverted from every
#: other stud to every stud; and a girt bay stretched to 37", past the module plus a board.
BORE_MAX_IN = 4.0


def framed_around(opening: Any, wall: Any = None, layer_name: str | None = None) -> bool:
    """Whether framing is organised AROUND this opening, or drilled THROUGH what is there.

    A window or a door is always framed around: its jambs, head and sill are what the studs
    pack out to and what the siding dies into.

    A PENETRATION is framed around only if it is big enough to interrupt the field — see
    :data:`BORE_MAX_IN`. A hose bib's barrel is drilled after the wall is standing, through
    whatever it meets; the blocking it mounts to is AUTHORED (`WallBacking`), and the bore
    goes through that board rather than replacing it with a rough sill.

    A BLIND opening (``RoughOpening.depth``) is framed around by whatever it reaches and is
    invisible to everything beyond its back. ``wall``/``layer_name`` name the band asking —
    the stud band is inside a firebox pocket's 6" and frames it; the girt and the cladding
    are outboard of it and never see it. Omitting them asks the question with no band in
    mind and answers for the wall as a whole, which is what every caller did before blind
    openings existed.

    Read by the stud framing (`solver.frame_model`), the cladding framing
    (`furring`/`truss_wall`) and `structural.truss_wall_opening_support`. What it governs is
    LUMBER, not geometry: which layers the hole is cut out of is ``geometry_walls.cuts_layer``.
    """
    if not getattr(opening, "framing_required", True):
        return False
    if wall is not None and layer_name is not None and not cuts_layer(wall, layer_name,
                                                                       opening):
        return False
    if not getattr(opening, "penetration_for", ()):
        return True
    bore = BORE_MAX_IN * M_PER_IN
    return opening.width_m > bore or opening.height_m > bore

_PLATE_THICKNESS_M = 1.5 * M_PER_IN
# Shorter than the plate stack it is nailed between is not a buildable stud, it is a
# sliver: a header landing just shy of the plate line gets no cripples rather than a row
# of offcuts. ONE minimum for the whole package — this was 1.5" (one plate, not two) while
# the finding read 3", and that disagreement is what generated a 2 1/8" cripple and then
# flagged it. These two gates are now an optimisation (don't build what ``frame_wall``'s
# return would discard) plus what keeps ``_cripple_stations`` from leaving a hole in its
# numbering; the guarantee lives at that return.
_MIN_CRIPPLE_M = MIN_STUD_LINE_M
_MIN_CRIPPLE_TOL_M = 1e-9


@dataclass(frozen=True)
class WallOpening:
    """One opening handed to the framing solver, in wall-axis (metre) coordinates.

    ``operation`` is the authored :class:`DoorOperation` for a door and ``None`` for a
    window or bare rough opening — the two cases the framing pattern table distinguishes.

    ``header_spec`` is the authored engineered-header override (``Door.header_spec``,
    falling back to ``DoorType.header_spec``), e.g. ``'2-ply 14" LVL'``; ``None`` lets
    the prescriptive table size the header.

    ``pocket_run_m`` is how far the leaf's cavity runs past the rough opening, and
    ``pocket_sign`` which way along the wall axis (+1 toward the wall's end node). Both are
    zero for every operation but ``POCKET``. ``width_m`` stays the *clear* opening
    throughout — the pocket is additional, and their sum is the framed extent.
    """

    center_m: float
    width_m: float
    height_m: float
    sill_m: float
    is_door: bool
    #: The authored opening's own tag, carried so the members framed around it can name it
    #: (``FramedMember.opening_tag``). ``child_key`` deliberately does NOT change: it is an
    #: index into a wall and every golden is keyed on it.
    tag: str | None = None
    operation: DoorOperation | None = None
    header_spec: str | None = None
    #: ``header_jacks`` on the element: jacks per side under an authored header.
    header_jacks: int | None = None
    pocket_run_m: float = 0.0
    pocket_sign: int = 0
    #: False when the pocket kit hangs its track from its own steel header (Eclisse).
    track_nailer: bool = True
    frame_start_supported: bool = False
    frame_end_supported: bool = False
    #: ``DoorType.exterior`` — what ``stud_stock.stamp_exterior_door_sills`` restocks by.
    exterior: bool = False
    jamb_framing: JambFraming | None = None
    #: ``Door.header_in_band``: the floor band is the header, so the wall frames none.
    header_in_band: str | None = None
    #: The header ``frame_model`` chose (``framing/header_choice.py``); ``None`` (a bare
    #: fixture) frames the authored spec or the span ladder.
    header: HeaderChoice | None = None
    #: Wall register boxes over the head / under the sill (``framing/terminal_bays.py``).
    head_box_spans: tuple[tuple[float, float], ...] = ()
    sill_box_spans: tuple[tuple[float, float], ...] = ()
    #: ``Door.point_cripples`` as plan points (``framing/point_cripples.py``).
    point_cripples: tuple[tuple[float, float], ...] = ()


def pack_counts(opening: WallOpening) -> tuple[int, int]:
    """(kings, jacks) per side: authored ``JambFraming``, the header's NJ, else the table."""
    header = getattr(opening, "header", None)
    return jamb_pack_counts(_m(opening.width_m), opening_framing_pattern(opening.operation),
                            getattr(opening, "jamb_framing", None),
                            header.jacks if header is not None else None)


def frame_end_supported(opening: WallOpening, sign: int) -> bool:
    return bool(getattr(opening, "frame_start_supported" if sign < 0
                        else "frame_end_supported", False))


def pocket_extent(opening: WallOpening) -> tuple[float, float]:
    """(mouth, closed-end) stations of ``opening``'s pocket, or ``(0.0, 0.0)`` if none.

    The mouth is the rough-opening edge the leaf passes through — a split jamb, not a
    trimmer — and the closed end is where its solid post stands.
    """
    pattern = opening_framing_pattern(opening.operation)
    if not pattern.pocket_cavity or opening.pocket_run_m <= 1e-9 or not opening.pocket_sign:
        return (0.0, 0.0)
    sign = 1 if opening.pocket_sign > 0 else -1
    mouth = opening.center_m + sign * opening.width_m / 2
    return (mouth, mouth + sign * opening.pocket_run_m)


def opening_stud_break(opening: WallOpening, spacing_m: float, stud_thickness_m: float,
                       phase_m: float = 0.0) -> OpeningStudModule:
    """This opening's verdict against the stud module at ``spacing_m``."""
    return opening_stud_module(opening.center_m, opening.width_m, spacing_m,
                               stud_thickness_m, phase_m)


def needs_jamb_pack(opening: WallOpening, spacing_m: float, stud_thickness_m: float,
                    phase_m: float = 0.0) -> bool:
    """Whether the opening gets the king/jack/header pack at all.

    A door always reaches the floor and breaks the run. A window narrow enough to land
    wholly inside one bay interrupts no stud, so the load path over it is uninterrupted:
    no header, no trimmers, and — critically — the bay's own two bounding studs stay in
    place to carry the rough sill and head nailer.
    """
    return (opening.is_door
            or not opening_stud_break(opening, spacing_m, stud_thickness_m,
                                      phase_m).fits_between_studs)


def opening_exclusions(openings: list[WallOpening], stud_thickness_m: float,
                       spacing_m: float,
                       phase_m: float = 0.0) -> list[tuple[float, float]]:
    """(center, half-width) bands to keep regular module studs clear of each opening.

    The band covers the rough opening *and* the full trimmer+king pack on each side, so a
    module stud never lands inside the pack (redundant load path, guaranteed clash).
    Because ``in_exclusion`` tests a module stud's *centreline*, the band must reach the
    centreline of the last stud that would still clash — the pack's outer face plus half a
    stud thickness — not merely the pack face itself.
    A header-free opening contributes no band at all: it adds no pack, and excluding one
    here is exactly what deleted the two module studs flanking every small window.
    """
    zones: list[tuple[float, float]] = []
    for opening in openings:
        if not needs_jamb_pack(opening, spacing_m, stud_thickness_m, phase_m):
            continue
        kings, jacks = pack_counts(opening)
        reach = (kings + jacks + 0.5) * stud_thickness_m + 0.005
        low = opening.center_m - opening.width_m / 2 - reach
        high = opening.center_m + opening.width_m / 2 + reach
        # A pocket extends the band on one side only — the cavity is where the leaf lives,
        # and a module stud in it is not a redundant load path but a door that will not
        # open. The band is re-centred rather than widened both ways, so the strike side
        # keeps every module stud it is entitled to.
        mouth, closed = pocket_extent(opening)
        if closed:
            low = min(low, closed - reach)
            high = max(high, closed + reach)
        zones.append(((low + high) / 2, (high - low) / 2))
    return zones


def in_exclusion(station_m: float, zones: list[tuple[float, float]]) -> bool:
    return any(abs(station_m - center) <= half for center, half in zones)


def jamb_pack_stations(openings: list[WallOpening], stud_thickness_m: float,
                       spacing_m: float, phase_m: float = 0.0) -> list[float]:
    """Centrelines of every king and jack this wall's jamb packs will stand at.

    These are real members and they bear, but they are not on the module — they sit where
    their rough openings put them, and ``opening_exclusions`` has just *removed* the module
    studs they replaced. So a narrow opening looking for the framing either side of it
    cannot find them by reading the module, and ``_frame_inside_one_bay`` was reading only
    the module.

    The consequence was a rough sill that spanned its neighbour: a 7" hole in the bay beside
    a 30" window ran its sill and head nailer 46 1/2" — from the module stud on one side,
    straight through both of the window's kings, both its jacks and the window itself, to
    the next module stud on the far side. Both members floated over a rough opening they
    have no business crossing, and nothing reported it.

    Computed from the same terms ``frame_opening`` lays the pack from, so the two
    cannot drift: the pack edge, then one member every ``stud_thickness_m`` outward.
    """
    out: list[float] = []
    for opening in openings:
        if not needs_jamb_pack(opening, spacing_m, stud_thickness_m, phase_m):
            continue
        kings, jacks = pack_counts(opening)
        _mouth, closed = pocket_extent(opening)
        pocket_sign = 0 if not closed else (1 if opening.pocket_sign > 0 else -1)
        half = opening.width_m / 2
        for sign in (-1, +1):
            if frame_end_supported(opening, sign):
                continue
            edge = closed if sign == pocket_sign else opening.center_m + sign * half
            for index in range(jacks + kings):
                out.append(edge + sign * (stud_thickness_m / 2
                                          + index * stud_thickness_m))
    return out


def _sill_datum(rw, z0: float) -> float:
    """The elevation an opening's ``sill_m`` is measured up from.

    ``ResolvedWall.base_ref_z_m`` — the wall's sill datum — and never the stud bearing
    line, which sits a bottom plate above the frame base. The fallback to ``z0`` is for the solver's
    own unit fixtures, which hand this function stand-in walls; a real ``ResolvedWall``
    always answers.
    """
    return getattr(rw, "base_ref_z_m", z0)


def _rough_sill_bottom(sill_top: float, z0: float) -> float | None:
    """Underside of the rough sill whose top face is ``sill_top``, or ``None`` if there is
    no room for one.

    A rough sill's *top* is the rough opening — the window bears on it — so the member
    hangs below the sill line rather than standing on it. An opening whose sill lands
    within a plate of the framing base has the bottom plate itself as its rough sill; a
    separate member there would be a sliver buried in the plate.
    """
    bottom = sill_top - _PLATE_THICKNESS_M
    return None if bottom <= z0 + 1e-9 else bottom


def sole_plate_breaks(
    openings: tuple[WallOpening, ...],
) -> list[tuple[float, float]]:
    """Station ranges where the bottom plate is interrupted, merged and sorted.

    The exact complement of :func:`_rough_sill_bottom`: an opening whose sill lands within
    a plate of the frame base takes the bottom plate *as* its rough sill, so the plate
    runs through. An opening whose sill lands **below** the frame base has no bottom
    plate at all — the floor opens under it. A garage overhead door dropping to a slab
    22" below the wall's base is the case this exists for, and the plate that used
    to run through it spanned the rough opening with nothing underneath.

    ``sill_m`` is measured from the wall's sill datum (``_sill_datum``), which is also its
    frame base today, so the test is simply ``sill_m < 0``. Every ordinary door in a house
    sits at exactly 0.0 — a threshold on the plate — and must not be broken; that is what
    makes the strict inequality, rather than "at or below the plate top", the right
    predicate.

    Stations are on the same wall axis ``WallOpening.center_m`` uses, which is the axis the
    plate is stationed on, so no reprojection is needed.
    """
    return merge([
        (o.center_m - o.width_m / 2.0, o.center_m + o.width_m / 2.0)
        for o in openings
        if o.sill_m < -1e-9
    ])


def frame_opening(rw, direction, wall_start, opening: WallOpening, member: str,
                  z0: float, top_at, opening_index: int, spacing: float,
                  stud_stations: tuple[float, ...] = (),
                  phase_m: float = 0.0,
                  cripple_spacing: float | None = None) -> list[FramedMember]:
    """King/jack/header/cripple pack for one opening, plus its operation's extras.

    ``spacing`` is the module the jamb-pack verdict is asked against, which a STAGGERED
    wall halves (its two faces interleave). ``cripple_spacing`` is the pitch of the sill
    and head cripples, which is the wall's own ``FramingSpec.spacing`` undivided: opening
    framing is full plate depth even on a staggered wall, so its cripples are full-depth
    members on the nominal module rather than on the interleaved half-module. It defaults
    to ``spacing`` for callers with no stagger to distinguish.
    """
    out: list[FramedMember] = []
    cripples_at = spacing if cripple_spacing is None else cripple_spacing
    pattern = opening_framing_pattern(opening.operation)
    thickness = member_actual(member)[0] * M_PER_IN  # stud face dimension along the wall
    jamb_framing = getattr(opening, "jamb_framing", None)
    kings, jacks = pack_counts(opening)
    center, half = opening.center_m, opening.width_m / 2
    # ``z0`` is where a vertical member BEARS — the top of the bottom plate, a plate above
    # the frame base. It is not the datum a sill is measured from: ``base_ref_z_m`` is, and
    # every other consumer of a sill reads it (``geometry_walls``, the buck and ladder
    # blocking in ``truss_frame``, the furring cuts, the IFC void, the elevations). Framing
    # an opening off ``z0`` put the whole pack a plate — 1 1/2" — above the hole it frames,
    # which the viewer showed as a rough sill inside the glass of every window in the house.
    sill_datum = _sill_datum(rw, z0)
    # Head = threshold + clear height, doors included: a door does not always start at its
    # host wall's own floor. Catlin's garage overhead door drops a negative sill to the slab
    # below the ICF stem the wall bears on, so the ``sill_m`` term cannot be skipped for
    # doors generally. Every sill_m == 0 door is unaffected.
    header_bottom = sill_datum + opening.sill_m + opening.height_m

    # The same phase ``opening_exclusions`` asked with. The two verdicts must agree: one
    # saying "fits inside a bay, no pack" while the other leaves a module stud standing in
    # the rough opening is a stud through the sill.
    if not needs_jamb_pack(opening, spacing, thickness, phase_m):
        return _frame_inside_one_bay(rw, direction, wall_start, opening, member, z0,
                                     top_at, opening_index, thickness, stud_stations,
                                     header_bottom, sill_datum)

    # A pocket moves one jamb pack outboard of the cavity. The rough-opening edge on that
    # side is the split jamb the leaf passes through — putting a trimmer there would stop
    # the door — so the pack stands at the pocket's closed end and carries that end of the
    # header over the whole cavity. ``pocket_extent`` returns (0, 0) for every other
    # operation, which leaves the symmetric pack below exactly as it was.
    mouth, closed = pocket_extent(opening)
    pocket_sign = 0 if not closed else (1 if opening.pocket_sign > 0 else -1)
    # A band header (``Door.header_in_band``) bears on the plates, so the jacks run up to
    # them with the kings and carry it through the plates.
    band = getattr(opening, "header_in_band", None) is not None

    # Trimmers (jacks) and kings pack face-to-face outward from each rough-opening edge:
    # the innermost jack's inner face sits on the RO edge (centreline at half a thickness
    # in), each following member is one full thickness further out. Spacing members by
    # their real thickness makes the stud pack *touch* rather than interpenetrate — the
    # box IR then shows a face-nailed pack as adjacency, not a clash.
    pack_edges: dict[int, float] = {}
    for side, sign in (("l", -1), ("r", +1)):
        edge = closed if sign == pocket_sign else center + sign * half
        pack_edges[sign] = edge
        if frame_end_supported(opening, sign):
            continue
        for jack_index in range(jacks):
            station = edge + sign * (thickness / 2 + jack_index * thickness)
            position = add(wall_start, scale(direction, station))
            jack_top = top_at(station) if band else header_bottom
            out.append(FramedMember(rw.uid, f"jack-{opening_index}-{side}{jack_index}",
                                    "jack", member, position, position, z0, jack_top,
                                    jack_top - z0, orient=direction,
                                    opening_tag=opening.tag if jamb_framing else None))
        for king_index in range(kings):
            station = edge + sign * (thickness / 2 + (jacks + king_index) * thickness)
            position = add(wall_start, scale(direction, station))
            king_top = top_at(station)
            out.append(FramedMember(rw.uid, f"king-{opening_index}-{side}{king_index}",
                                    "king", member, position, position, z0, king_top,
                                    king_top - z0, orient=direction,
                                    opening_tag=opening.tag if jamb_framing else None))

    if pocket_sign:
        _append_pocket_cavity(out, rw, direction, wall_start, opening_index, mouth, closed,
                              pocket_sign, z0, header_bottom, thickness)

    # The header bears on both trimmer stacks; its ends land on the king inner faces
    # (the pack edge plus the full trimmer stack), so it butts the kings without crossing
    # them. Over a pocket the left/right stations are no longer symmetric about the
    # opening's centre — the header spans the rough opening *and* the cavity.
    header_left_station = pack_edges[-1] - (
        0 if frame_end_supported(opening, -1) else jacks * thickness)
    header_right_station = pack_edges[+1] + (
        0 if frame_end_supported(opening, +1) else jacks * thickness)
    header_span = header_right_station - header_left_station
    header_left = add(wall_start, scale(direction, header_left_station))
    header_right = add(wall_start, scale(direction, header_right_station))
    if band:
        # No header: a flat nailer between the jacks at the rough head, for the liner.
        out.append(FramedMember(rw.uid, f"headnailer-{opening_index}", "blocking", member,
                                add(wall_start, scale(direction, center - half)),
                                add(wall_start, scale(direction, center + half)),
                                header_bottom, header_bottom + _PLATE_THICKNESS_M,
                                opening.width_m, opening_tag=opening.tag))
        _frame_rough_sill(out, rw, direction, wall_start, opening, opening_index, member,
                          z0, sill_datum, cripples_at)
        # Cripples over the nailer back the sheathing joints a wide opening forces there.
        _append_head_cripples(out, rw.uid, opening_index, direction, wall_start, center,
                              half, header_bottom + _PLATE_THICKNESS_M, top_at, member,
                              cripples_at, getattr(opening, "head_box_spans", ()), opening)
        return out
    header = getattr(opening, "header", None) or ladder_header(opening)
    size, depth, flat = header.profile, header.depth_m, header.flat
    out.append(FramedMember(rw.uid, f"header-{opening_index}", "header", size,
                            header_left, header_right, header_bottom,
                            header_bottom + depth, header_span,
                            opening_tag=opening.tag))

    if pattern.needs_track_jamb_legs:
        _append_track_jamb_legs(out, rw, direction, wall_start, opening, opening_index,
                                z0, header_bottom, sill_datum)
    # Cripples above the header bear on whatever the header actually carries: the flat
    # track nailer where one is emitted, the header itself otherwise.
    cripple_bottom = header_bottom + depth
    if pattern.needs_track_backing and opening.track_nailer:
        cripple_bottom = _append_track_backing(out, rw, header_left, header_right,
                                               opening_index, header_bottom + depth,
                                               header_span, member)

    _frame_rough_sill(out, rw, direction, wall_start, opening, opening_index, member,
                      z0, sill_datum, cripples_at)
    # Head cripples depend only on the gap between the header (or its nailer) and the
    # plate underside — a door has no rough sill, but it has the same head condition a
    # window does. R602.7.4: over a flat nonbearing header "cripples or blocking are not
    # required", and none are framed — that open head is the exception's point.
    if flat:
        return out
    filler = head_filler(rw.uid, opening_index, member, header_left, header_right,
                         header_left_station, header_right_station, cripple_bottom,
                         top_at, opening.tag)
    if filler is not None:
        out.append(filler)
    _append_head_cripples(out, rw.uid, opening_index, direction, wall_start, center,
                          half, cripple_bottom, top_at, member, cripples_at,
                          getattr(opening, "head_box_spans", ()), opening)
    return out


def _frame_rough_sill(out: list[FramedMember], rw, direction, wall_start,
                      opening: WallOpening, opening_index: int, member: str, z0: float,
                      sill_datum: float, cripples_at: float) -> None:
    """Rough sill + its cripples.

    A door gets a rough sill only where its threshold stands ABOVE the framing base: a
    raised sill (catlin's D-G-SERVICE, 12" up on the garage stem) is a hole in the wall
    below the threshold exactly as a window's is, and nothing else carries the door.
    """
    if opening.is_door and opening.sill_m <= 1e-9:
        return
    center, half = opening.center_m, opening.width_m / 2
    sill_top = sill_datum + opening.sill_m
    sill_bottom = _rough_sill_bottom(sill_top, z0)
    # The rough sill fits *between* the trimmers, spanning the rough opening only, so
    # its ends butt the jack inner faces instead of running through them.
    if sill_bottom is not None:
        out.append(FramedMember(rw.uid, f"sill-{opening_index}", "sill", member,
                                add(wall_start, scale(direction, center - half)),
                                add(wall_start, scale(direction, center + half)),
                                sill_bottom, sill_top, opening.width_m))
    # Cripples under the rough sill retain the normal stud module without placing
    # framing through the opening itself.
    _append_sill_cripples(out, rw.uid, opening_index, direction, wall_start, center,
                          half, z0, sill_bottom if sill_bottom is not None else z0,
                          member, cripples_at, getattr(opening, "sill_box_spans", ()))


def _append_pocket_cavity(out: list[FramedMember], rw, direction, wall_start,
                          opening_index: int, mouth: float, closed: float, sign: int,
                          z0: float, header_bottom: float, thickness: float) -> None:
    """Split studs for the cavity a pocket leaf parks in.

    They are what the leaf runs between: a pair of half-thickness legs with the slot
    between them, at 12" o.c. rather than the wall's 16" module because each leg is too
    thin to hold drywall flat at the wider spacing.

    Two things this function deliberately does *not* emit. There is no separate end post —
    the jamb pack has already been relocated to ``closed`` by the caller, and that king and
    jack together are the solid post the leaf stops against; emitting another one there
    puts two members on one station, which is a clash, not framing. And nothing reaches
    above ``header_bottom``: the cavity exists only under the header, so the wall's top
    plates run continuously over the pocket. That is what still lets a partition tee into
    this wall over the cavity, tied plate to plate, with only its vertical edge floating.
    The sole plate under the cavity is cut away (``doorway_framing``), so the split studs
    bear on the subfloor.
    """
    spacing = POCKET_SPLIT_STUD_SPACING.meters
    split_member = (POCKET_SPLIT_STUD_MEMBER_2X6
                    if pocket_wall_is_deep(getattr(rw, "layers", ()))
                    else POCKET_SPLIT_STUD_MEMBER)
    count = int(abs(closed - mouth) // spacing)
    for index in range(1, count + 1):
        station = mouth + sign * index * spacing
        # The last interval is short of a full bay; a split stud landing inside the
        # relocated jamb pack's own footprint would be a clash.
        if abs(station - closed) < thickness:
            break
        point = add(wall_start, scale(direction, station))
        out.append(FramedMember(rw.uid, f"pocketsplit-{opening_index}-{index:02d}", "stud",
                                split_member, point, point, z0, header_bottom,
                                header_bottom - z0, orient=direction,
                                supplied_by=ROLE_POCKET_DOOR_FRAME_KIT))


def _append_track_jamb_legs(out: list[FramedMember], rw, direction, wall_start,
                            opening: WallOpening, opening_index: int, z0: float,
                            header_bottom: float, sill_datum: float) -> None:
    """Continuous jamb legs inside the rough opening carrying the vertical door track.

    They stop at the header: above it the panels are already on the horizontal track, and
    running them through the header would only clash with it.

    **They start at the opening's own sill, not at ``z0``.** ``z0`` is the top of the
    bottom plate, and for exactly the openings that need track legs
    :func:`sole_plate_breaks` has already taken that plate away — an overhead door with a
    negative sill opens the floor beneath itself. Bearing the legs on ``z0`` stood both of
    catlin's D-G-OVERHEAD legs 23 1/2" clear of the slab they are supposed to land on
    (a 22" sill drop plus the 1 1/2" plate), carrying the door on nothing. The same term
    ``header_bottom`` is already built from in :func:`frame_opening`.
    """
    leg_thickness = member_actual(OVERHEAD_TRACK_MEMBER)[0] * M_PER_IN
    leg_bottom = z0 if opening.sill_m >= -1e-9 else sill_datum + opening.sill_m
    for side, sign in (("l", -1), ("r", +1)):
        station = opening.center_m + sign * (opening.width_m / 2 - leg_thickness / 2)
        position = add(wall_start, scale(direction, station))
        out.append(FramedMember(rw.uid, f"trackjamb-{opening_index}-{side}", "jack",
                                OVERHEAD_TRACK_MEMBER, position, position, leg_bottom,
                                header_bottom, header_bottom - leg_bottom,
                                orient=direction))


def _append_track_backing(out: list[FramedMember], rw, header_left, header_right,
                          opening_index: int, header_top: float, span_m: float,
                          stud: str) -> float:
    """Flat nailer on top of the header: what the horizontal track and operator hang from.

    Never wider than the wall's studs: a 2x6 flat in a 2x4 wall stands proud of both faces.
    Returns its own top, which is what any head cripple above it bears on.
    """
    size = (stud if member_actual(stud)[1] < member_actual(OVERHEAD_TRACK_MEMBER)[1]
            else OVERHEAD_TRACK_MEMBER)
    backing_thickness = member_actual(size)[0] * M_PER_IN
    out.append(FramedMember(rw.uid, f"trackbacking-{opening_index}", "blocking",
                            size, header_left, header_right, header_top,
                            header_top + backing_thickness, span_m))
    return header_top + backing_thickness


def _frame_inside_one_bay(rw, direction, wall_start, opening: WallOpening, member: str,
                          z0: float, top_at, opening_index: int, thickness: float,
                          stud_stations: tuple[float, ...],
                          header_bottom: float, sill_datum: float) -> list[FramedMember]:
    """Rough sill + head nailer for an opening that fits wholly inside one stud bay.

    No header and no jamb pack — but the bay's two bounding studs are load-bearing here:
    the sill and the head nailer bear on them, and they are what keeps the stud line
    continuous past the opening. If the module left no stud on one side (the opening sits
    in a wall's end bay, or a neighbouring opening's pack took it), a flanking stud is
    added at the rough-opening edge so the pair is always there.
    """
    out: list[FramedMember] = []
    center, half = opening.center_m, opening.width_m / 2
    # A flanking stud's centreline sits half a thickness outboard of the RO edge, which is
    # also the closest a module stud can be without the opening interrupting it.
    half_stud = thickness / 2
    left_station = max((s for s in stud_stations if s <= center - half - half_stud + 1e-9),
                       default=None)
    right_station = min((s for s in stud_stations if s >= center + half + half_stud - 1e-9),
                        default=None)
    for side, station, edge in (("l", left_station, center - half - half_stud),
                                ("r", right_station, center + half + half_stud)):
        if station is not None:
            continue
        point = add(wall_start, scale(direction, edge))
        stud_top = top_at(edge)
        out.append(FramedMember(rw.uid, f"flank-{opening_index}-{side}", "stud", member,
                                point, point, z0, stud_top, stud_top - z0,
                                orient=direction))
        if side == "l":
            left_station = edge
        else:
            right_station = edge

    # The loop fills each missing station above, but mypy cannot follow the string-keyed
    # branch that assigns the matching local.
    assert left_station is not None and right_station is not None

    # Sill and head nailer span between the flanking studs' inner faces: they butt the studs
    # they bear on instead of floating across the rough opening with unsupported ends.
    bearing_start = left_station + thickness / 2
    bearing_end = right_station - thickness / 2
    left = add(wall_start, scale(direction, bearing_start))
    right = add(wall_start, scale(direction, bearing_end))
    span = bearing_end - bearing_start
    sill_top = sill_datum + opening.sill_m
    sill_bottom = _rough_sill_bottom(sill_top, z0)
    if sill_bottom is not None:
        out.append(FramedMember(rw.uid, f"sill-{opening_index}", "sill", member,
                                left, right, sill_bottom, sill_top, span))
    out.append(FramedMember(rw.uid, f"roughhead-{opening_index}", "blocking", member,
                            left, right, header_bottom,
                            header_bottom + _PLATE_THICKNESS_M, span))
    return out


def _cripple_stations(center: float, half: float,
                      spacing: float) -> list[tuple[int, float]]:
    """Interior stations across a rough opening, as (index, station).

    The pitch is the host wall's own ``FramingSpec.spacing``, not ``DEFAULT_SPACING`` —
    a wall built on a spacing other than 16" needs its cripples on that same module.

    The two edge stations coincide with jack framing and are dropped: a cripple there
    would be a second member on the trimmer's own centreline.
    """
    start, end = center - half, center + half
    stations = [start + index * spacing for index in range(int((end - start) // spacing) + 1)]
    if not stations or stations[-1] < end - 1e-6:
        stations.append(end)
    return [(index, station) for index, station in enumerate(stations)
            if start + 1e-6 < station < end - 1e-6]


def _append_sill_cripples(out: list[FramedMember], parent_uid: str, opening_index: int,
                          direction: tuple[float, float], wall_start: tuple[float, float],
                          center: float, half: float, bottom: float, sill: float,
                          member: str, spacing: float,
                          spans: tuple[tuple[float, float], ...] = ()) -> None:
    """Cripples under a rough sill, at the host wall's own maximum spacing. Windows
    only — a door has no rough sill to carry."""
    # ``<`` with a tolerance, never ``<=``: W-B-CE's head cripples resolve at exactly
    # 3.0" and clear the bound by ~1e-16 m of float luck.
    if sill - bottom < _MIN_CRIPPLE_M - _MIN_CRIPPLE_TOL_M:
        return
    for index, station in clear_of_spans(_cripple_stations(center, half, spacing), spans,
                                         member_actual(member)[0] * M_PER_IN,
                                         center - half, center + half):
        position = add(wall_start, scale(direction, station))
        out.append(FramedMember(parent_uid, f"cripple-sill-{opening_index}-{index:02d}",
                                "cripple", member, position, position, bottom, sill,
                                sill - bottom, orient=direction))


def _append_head_cripples(out: list[FramedMember], parent_uid: str, opening_index: int,
                          direction: tuple[float, float], wall_start: tuple[float, float],
                          center: float, half: float, header_top: float,
                          top_at: Callable[[float], float], member: str,
                          spacing: float,
                          spans: tuple[tuple[float, float], ...] = (),
                          opening: WallOpening | None = None) -> None:
    """Cripples between the header (or its track nailer) and the plate underside.

    Every opening with a jamb pack gets these, doors included: what governs is the
    arithmetic gap above the header, not the operation. An opening whose header runs to
    the plate line simply has no gap and emits none.
    """
    thickness = member_actual(member)[0] * M_PER_IN
    points = point_stations(getattr(opening, "point_cripples", ()), wall_start, direction)
    for n, station in enumerate(points):
        wall_top, reach = top_at(station), half - thickness / 2 + 1e-6
        if (wall_top - header_top < _MIN_CRIPPLE_M - _MIN_CRIPPLE_TOL_M
                or abs(station - center) > reach
                or (n and station - points[n - 1] < thickness - 1e-6)):
            continue  # ``point_cripple_findings`` reports it
        position = add(wall_start, scale(direction, station))
        out.append(FramedMember(parent_uid, f"{POINT_CRIPPLE_PREFIX}{opening_index}-{n:02d}",
                                "cripple", member, position, position, header_top, wall_top,
                                wall_top - header_top, orient=direction,
                                opening_tag=opening.tag))
    stations = clear_of_spans(_cripple_stations(center, half, spacing), spans, thickness,
                              center - half, center + half)
    for index, station in clear_of_points(stations, points, thickness):
        position = add(wall_start, scale(direction, station))
        wall_top = top_at(station)
        if wall_top - header_top < _MIN_CRIPPLE_M - _MIN_CRIPPLE_TOL_M:
            continue
        out.append(FramedMember(parent_uid, f"cripple-head-{opening_index}-{index:02d}",
                                "cripple", member, position, position, header_top,
                                wall_top, wall_top - header_top, orient=direction))
