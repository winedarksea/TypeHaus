"""U-stair layouts: two parallel flights, paired landing decks, and a well wall."""

from __future__ import annotations

import math
from collections.abc import Sequence

from typehaus.model.framing_standards import DEFAULT_STAIR_FRAMING, StairFramingStandard
from typehaus.model.spatial import Stair
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember
from typehaus.resolve.stairs.common import (
    _grid_positions,
    _notch_z,
    _riser_member,
    _spacing,
    _stringer_offsets,
    _tread_board_profile,
    _tread_risers,
    _tread_thickness,
    _well_partition_m,
    head_board,
    plumb_depth,
)
from typehaus.resolve.stairs.landing_joists import joist_offsets


def _u_split_landing_members(stair: Stair, minx: float, miny: float, z0: float,
                             risers: int, riser: float, tread: float,
                             tread_depth: float, nosing: float,
                             landing_depth_m: float,
                             head_z: float | None = None,
                             finish_m: float = 0.0,
                             lined_head: bool = False,
                             stock: StairFramingStandard = DEFAULT_STAIR_FRAMING,
                             ) -> tuple[FramedMember, ...]:
    """Generate two parallel flights joined by paired half-width landings.

    Split landings spend one riser crossing between the decks; level landings spend none.
    Both reserve one riser onto the landing and one onto the arrival floor.

    Cross-run the well is ``width + partition + width``: the two flight lanes are held
    apart by the well partition rather than butting against each other.

    ``stair.turn_direction`` picks the hand of the 180° turn. The well itself is symmetric,
    so handedness is purely *which lane each flight occupies*: ``"right"`` (the default)
    springs from the lane at the ``start`` corner and arrives in the far one; ``"left"``
    swaps them. Nothing else moves — the
    partition stays on the well centreline and the landing zone stays at the far end of the
    run — so mirroring a stair never changes the opening it needs.
    """
    width = stair.width.meters
    middle_risers = 0 if stair.layout == "u_level_landing" else 1
    flight_treads = max(0, risers - 2 - middle_risers)
    lower_treads = (flight_treads + 1) // 2  # odd extra tread goes to the lower flight
    upper_treads = flight_treads - lower_treads
    sign = -1 if stair.run_reversed else 1
    along_x = stair.run_direction == "x"
    # The authored origin, exactly as ``straight.py`` and ``winder.py`` read it — and exactly
    # what ``_stair_fits_opening`` validates against, so generation and validation agree.
    start_x, start_y = stair.start.xy_m if stair.start is not None else (minx, miny)
    start = start_x if along_x else start_y
    lane0 = start_y if along_x else start_x
    partition_m = _well_partition_m(stock)
    partition_centre = lane0 + width + partition_m / 2.0
    lane1 = lane0 + width + partition_m
    # The two half-landings, each running from its own flight lane to the partition
    # centreline (the bearing a framer frames into, so no unsupported strip of well is left
    # between them). Which one the *lower* flight walks onto is the stair's handedness.
    near_half = (lane0, partition_centre - lane0)
    far_half = (partition_centre, lane1 + width - partition_centre)
    mirrored = stair.turn_direction == "left"
    lower_lane, upper_lane = (lane1, lane0) if mirrored else (lane0, lane1)
    lower_half, upper_half = (far_half, near_half) if mirrored else (near_half, far_half)

    def at(s: float, cross: float) -> tuple[float, float]:
        """Plan point ``s`` metres along the run (signed from the start edge) at the
        absolute cross-run coordinate ``cross``."""
        return (start + sign * s, cross) if along_x else (cross, start + sign * s)

    stringer_depth = plumb_depth(stair.stringer_profile, riser, tread)
    stringer_ply = cross_section(stair.stringer_profile).width_m
    # One stock thickness for every walking surface this flight builds — treads and both
    # landing decks. See ``_notch_z``.
    thickness = _tread_thickness(stair)
    flight_len = tread * lower_treads  # ``tread`` is the riser-to-riser going here.
    # Each flight is anchored to the storey edge it actually MEETS, not to the longer
    # flight's line: the lower springs from s=0 (the departing deck) and the upper arrives
    # at s=0 (the arrival deck). When the tread counts differ — ``flight_treads`` odd — the
    # slack falls in the landing zone, where a deeper half-landing absorbs it, instead of
    # leaving a ``tread``-wide strip of open floor opening at the head of the stair. See
    # ``notes/u_stair_split_landing.md``.
    upper_flight_len = tread * upper_treads
    # A head riser's board stands past its line (``_tread_risers``): the lower flight's
    # landing and the arrival header both sit one board beyond, so the upper flight hangs
    # that far off the header and both half-landings start that far past their flights.
    board = head_board(stair, finish_m)
    lower_landing_z = z0 + riser * (lower_treads + 1)
    upper_landing_z = lower_landing_z + riser * middle_risers
    arrival = z0 + riser * risers
    out: list[FramedMember] = []
    # Stringers, raked: at the springing end the top meets the first tread's top; at the
    # far end it meets the flight's bearing (lower flight → the lower landing, upper
    # flight → the arrival deck). The subfloor clip clamps the springing dip.
    for prefix, lane_lo, s_lo, s_hi, spring_z, bear_z, count in (
        ("lower", lower_lane, 0.0, flight_len, z0, lower_landing_z, lower_treads),
        ("upper", upper_lane, board + upper_flight_len, board,
         upper_landing_z, arrival, upper_treads),
    ):
        if not count:
            continue
        # Notch lines at both ends: the first tread board sits on one, the landing/arrival
        # deck it bears into on the other (see ``_notch_z``).
        spring_notch = _notch_z(spring_z + riser, thickness)
        bear_notch = _notch_z(bear_z, thickness)
        for index, offset in enumerate(_stringer_offsets(width, _spacing(stair),
                                                              stringer_ply)):
            cross = lane_lo + offset
            out.append(FramedMember(
                stair.uid, f"stringer-{prefix}-{index}", "stringer", stair.stringer_profile,
                at(s_lo, cross), at(s_hi, cross),
                spring_notch - stringer_depth, spring_notch,
                math.hypot(tread * count, bear_z - spring_z),
                z0_end_m=bear_notch - stringer_depth, z1_end_m=bear_notch))
    # Both flights' boards run from their riser toward +s (the lower flight ascends that
    # way, the upper descends it), so both centrelines sit half a going past the riser —
    # see ``_tread_board_profile`` for why the axis is the board centre and not the riser.
    tread_profile = _tread_board_profile(tread_depth, thickness)
    for index in range(lower_treads):
        top = z0 + riser * (index + 1)
        s = tread * index + (tread - nosing) / 2.0
        out.append(FramedMember(stair.uid, f"tread-lower-{index:03d}", "tread", tread_profile,
                                at(s, lower_lane), at(s, lower_lane + width),
                                _notch_z(top, thickness), top, width,
                                riser_line=(at(tread * index, lower_lane),
                                            at(tread * index, lower_lane + width))))
    # Upper flight climbs back toward the start edge; its first tread leaves the upper
    # landing, and its top tread ends one riser below the arrival deck. Its riser faces run
    # back from ITS OWN landing edge — ``board + upper_flight_len - tread * index`` is the
    # face a walker steps up at to reach tread ``index`` — so the grid stays flush at both
    # ends, the head riser's board against the arrival header at s=0.
    for index in range(upper_treads):
        top = z0 + riser * (lower_treads + 2 + middle_risers + index)
        # The board runs back one going from its riser and noses one nosing past it — the
        # lower flight's span, mirrored (it sat one nosing toward the head until 2026-09-28).
        s = board + upper_flight_len - tread * index - (tread - nosing) / 2.0
        out.append(FramedMember(stair.uid, f"tread-upper-{index:03d}", "tread", tread_profile,
                                at(s, upper_lane), at(s, upper_lane + width),
                                _notch_z(top, thickness), top, width,
                                riser_line=(at(board + upper_flight_len - tread * index,
                                               upper_lane),
                                            at(board + upper_flight_len - tread * index,
                                               upper_lane + width))))
    lower = [m for m in out if m.child_key.startswith("tread-lower-")]
    upper = [m for m in out if m.child_key.startswith("tread-upper-")]
    out.extend(_tread_risers(stair, lower, riser, tread, "-lower"))
    out.extend(_tread_risers(stair, upper, riser, tread, "-upper"))
    if middle_risers:
        # The split landing's own step, up across the partition onto the upper half.
        side = 1.0 if upper_lane > lower_lane else -1.0
        cross = partition_centre
        step = _riser_member(stair, "riser-landing", (at(flight_len + board, cross),
                             at(flight_len + landing_depth_m, cross)),
                             (0.0, side) if along_x else (side, 0.0), lower_landing_z,
                             upper_landing_z - thickness, behind=False)
        if step is not None:
            out.append(step)
    # Two landing platforms in the landing zone beyond the flight ends, each on its own
    # flight's side of the well partition.
    out.extend(_landing_platform(stair, "lower", at, flight_len + board,
                                 landing_depth_m - board,
                                 *lower_half, lower_landing_z, thickness,
                                 partition_centre, stock))
    # The two half-landings stay FLUSH at the far end of the well — that is what makes the
    # 180° crossing work and keeps the opening budget unchanged — so the upper half simply
    # gets one going deeper when the flights carry different tread counts.
    out.extend(_landing_platform(stair, "upper", at, board + upper_flight_len,
                                 flight_len + landing_depth_m - upper_flight_len - board,
                                 *upper_half, upper_landing_z, thickness,
                                 partition_centre, stock,
                                 shares_rim=middle_risers == 0, beside=out))
    # Well partition between the up and down flights: generated stud framing (not an
    # authored Wall) centred in the gap the two lanes leave, bearing on the subfloor the
    # stair springs from and rising to the arrival deck — never past the subfloor into the
    # foundation (the flight-clip guard is the backstop). Both flights' inner stringers
    # bear on it. It stops at the SHORTER flight's end: its studs run z0 → arrival, so
    # carrying it to the longer flight's line drives them straight through the upper
    # landing's deck. Its end stud's far face is that flight's last riser line, the plane
    # the head riser boards, the skirts and a wall end stop on; the landings' shared corner
    # post (``bearing.py``) stands face-to-face against it, under the landing, so the stud
    # runs full height. An authored face-only wall running on past is framed by
    # ``well_wall.py``.
    # At the stairhead (s=0) only the TOP is held off the opening perimeter framing:
    # ``head_z`` is the underside of the arrival deck's framing, and an end stud stands
    # under it on a bottom plate run to the edge. A lined well has stepped that framing
    # behind the outline, so the stud and top plate run through to back the board.
    head_inset = 0.20
    stud = cross_section(stock.partition_stud)
    stud_half = stud.width_m / 2.0
    lo_s = head_inset
    hi_s = min(flight_len, upper_flight_len) - stud_half
    if hi_s > lo_s:
        plate = stud.width_m  # laid flat
        head = head_z is not None and head_z > z0 + 2 * plate
        base_s = 0.0 if head else lo_s
        through = head and lined_head
        top_s = 0.0 if through else lo_s
        # Both plates run under the end stud to its far face, against the post.
        end_s = hi_s + stud_half
        pa, pb = at(top_s, partition_centre), at(end_s, partition_centre)
        out.append(FramedMember(stair.uid, "well-partition-plate-bottom", "partition",
                                stock.partition_stud, at(base_s, partition_centre), pb, z0,
                                z0 + plate, end_s - base_s))
        out.append(FramedMember(stair.uid, "well-partition-plate-top", "partition",
                                stock.partition_stud, pa, pb, arrival - plate, arrival,
                                end_s - top_s))
        orient = (float(sign), 0.0) if along_x else (0.0, float(sign))
        for index, offset in enumerate(_grid_positions(hi_s - lo_s, stock.spacing.meters)):
            point = at(lo_s + offset, partition_centre)
            out.append(FramedMember(stair.uid, f"well-partition-stud-{index:03d}",
                                    "partition", stock.partition_stud, point, point,
                                    z0 + plate, arrival - plate,
                                    arrival - z0 - 2 * plate, orient=orient))
        if head:
            point = at(plate / 2.0, partition_centre)
            stud_top = arrival - plate if through else head_z
            out.append(FramedMember(stair.uid, "well-partition-stud-head", "partition",
                                    stock.partition_stud, point, point, z0 + plate, stud_top,
                                    stud_top - z0 - plate, orient=orient))
    return tuple(out)


def _landing_platform(stair: Stair, name: str, at, s0: float, depth: float,
                      lane_lo: float, width: float, landing_z: float,
                      thickness: float, partition: float,
                      stock: StairFramingStandard,
                      shares_rim: bool = False,
                      beside: Sequence[FramedMember] = ()) -> list[FramedMember]:
    """One half-width landing platform: full-width deck + joists + perimeter rims.

    The deck is a single ``deck WxT`` member (a parseable profile, so it renders at the
    platform's true width instead of a 1.5" strip). Joists run across the lane on centre —
    edge joists land exactly at 0 and ``depth`` — and the two rims cap the joist ends along the
    run direction. ``shares_rim``: a level landing's upper half hangs on the lower half's
    partition rim, its joists stepped clear of that half's hangers (``beside``).

    The deck is category ``landing``; everything under it is ``landing_framing``. That split
    matters well beyond tidiness: when this function was one member, ``landing`` meant "the
    surface you stand on", and the 2D plan drawer's ``{tread, winder, landing}`` filter was
    written against that meaning. Turning a landing into ~7 members while leaving them all
    ``landing`` silently turned the drawer into a framing plan — about 14 stray A-STAIR
    polylines per landing zone. Category is the axis interference, the IFC mapping and the
    glTF routing already discriminate on, so splitting there is what stays correct for the
    next consumer; narrowing the drawer's filter by child-key prefix would have fixed the
    picture and left the same trap set.
    """
    joist_depth = cross_section(stock.landing_member).depth_m
    # ``landing_z`` is the platform's *finished* walking face; its deck is dropped below it
    # and the joists hang under that, so the risers onto and off the landing are equal.
    deck_bottom = _notch_z(landing_z, thickness)
    z_top, z_bot = deck_bottom, deck_bottom - joist_depth
    mid = lane_lo + width / 2.0
    out = [FramedMember(stair.uid, f"landing-{name}", "landing",
                        f"deck {width / 0.0254:g}x{thickness / 0.0254:g}",
                        at(s0, mid), at(s0 + depth, mid),
                        deck_bottom, landing_z, depth)]
    ply = cross_section(stock.landing_member).width_m
    origin, end = at(s0, mid), at(s0 + depth, mid)
    opposite = [sum((m.p0[i] - origin[i]) * (end[i] - origin[i]) for i in (0, 1)) / depth
                for m in beside if shares_rim
                and m.child_key.startswith("landing-joist-")][1:-1]
    for index, offset in enumerate(joist_offsets(depth, stock.spacing.meters, opposite)):
        # The edge joist toward the flight stands INSIDE the deck, its face on the edge the
        # head riser board is fastened to; the far one stays centred on its bearing.
        offset = max(offset, ply / 2.0)
        out.append(FramedMember(stair.uid, f"landing-joist-{name}-{index:03d}",
                                "landing_framing",
                                stock.landing_member, at(s0 + offset, lane_lo),
                                at(s0 + offset, lane_lo + width), z_bot, z_top, width))
    # The wall-side rim sits inside the lane, as a flight's outer stringer does
    # (``_stringer_offsets``); the partition-side one stays on the bearing centreline.
    for index, cross in enumerate((lane_lo, lane_lo + width)):
        if shares_rim and abs(cross - partition) <= 1e-9:
            continue  # one shared rim carries the flush seam, not two coincident boards
        if abs(cross - partition) > 1e-9:
            cross += ply / 2.0 if index == 0 else -ply / 2.0
        out.append(FramedMember(stair.uid, f"landing-rim-{name}-{index}", "landing_framing",
                                stock.landing_member, at(s0, cross),
                                at(s0 + depth, cross), z_bot, z_top, depth))
    return out
