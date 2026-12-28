"""Wall framing solver (#20) — pure deterministic (polygons, spec) -> [FramedMember].

Members are lightweight records (no geometry kernel) until emit (risk 6). M1 handles
level wall tops only; the raked-top/rafter arm activates with M3 roofs.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Any

from typehaus.findings import Finding, Result, Severity
from typehaus.model.elements import Door, RoughOpening, Wall, Window
from typehaus.model.enums import LayerFunction, PartitionLayout
from typehaus.model.plan import PlanModel
from typehaus.model.structure import Post
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.backing import append_blocking_rows, append_tee_backing
from typehaus.resolve.framing.backing_panels import (
    BackingBand,
    append_backing_members,
    backing_bands,
)
from typehaus.resolve.framing.carriers import (
    append_carrier_framing,
    carrier_bands,
    carrier_keepouts,
)
from typehaus.resolve.framing.corner_jamb_packs import (
    drop_corner_studs_in_packs,
    jamb_pack_extent,
    jamb_packs_take_corners,
)
from typehaus.resolve.framing.corners import (
    CORNER_ROLE_BUTTING,
    CORNER_ROLE_OPEN,
    CORNER_ROLE_OWNER,
    corner_junctions,
    corner_pack_limit,
    corner_stud_stands,
    corner_stud_stations,
    invert_corner_role,
    neighbour_band_insets,
    through_wall_at,
    wall_end_framing,
)
from typehaus.resolve.framing.frame_end_supports import (
    complete_frame_end_supports,
    resolve_frame_end_supports,
)
from typehaus.resolve.framing.header_choice import choose_headers
from typehaus.resolve.framing.header_flush import flush_headers
from typehaus.resolve.framing.load_studs import place_load_studs
from typehaus.resolve.framing.openings import (
    WallOpening,
    frame_end_supported,
    frame_opening,
    framed_around,
    in_exclusion,
    jamb_pack_stations,
    opening_exclusions,
    sole_plate_breaks,
)
from typehaus.resolve.framing.pockets import pocket_keepouts
from typehaus.resolve.framing.point_cripples import point_cripple_findings
from typehaus.resolve.framing.posts import (
    post_cut_bands,
    post_keepouts,
    posts_by_wall,
    short_post_findings,
)
from typehaus.resolve.framing.short_members import (
    is_stud_line_offcut,
    short_member_findings,
)
from typehaus.resolve.framing.sill_plate import widen_sole_plate
from typehaus.resolve.framing.stud_stock import (
    stamp_exterior_door_sills,
    stamp_sole_stock,
    stamp_stud_stock,
)
from typehaus.resolve.framing.tables import (
    DEFAULT_SPACING,
    member_actual,
    pocket_kit_takes_track_nailer,
)
from typehaus.resolve.framing.terminal_bays import attach_terminal_spans
from typehaus.resolve.geometry import add, length, normal, scale, sub, unit
from typehaus.resolve.intervals import merge
from typehaus.resolve.layout_lines import layout_phase, lines_by_wall
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedWall


def structure_layer(plan: PlanModel, assembly_tag: str):
    """The assembly's STRUCTURE layer, or ``None`` if it has none."""
    asm = plan.library.resolve_assembly(assembly_tag)
    if asm is None:
        return None
    for layer in asm.layers:
        if layer.function is LayerFunction.STRUCTURE:
            return layer
    return None


def frames_as_members(layer) -> bool:
    """Does this STRUCTURE layer become sticks of lumber, or is it a monolithic pour/course?

    The one place the framed/monolithic split is decided. ``frame_wall`` returns no members
    when this is false, and ``takeoff/wall_structure.py`` bills exactly that complement by
    area and volume — so the predicate lives here, once, rather than being re-derived by
    each consumer and drifting.

    All three arms matter: a masonry course is arithmetic, not members (#23), and a
    structure layer with no ``FramingSpec`` (a pour) has nothing to lay out.
    """
    return layer is not None and layer.masonry is None and layer.framing is not None


def frame_wall(plan: PlanModel, rw: ResolvedWall, openings: list[WallOpening],
               corner_start: bool = False, corner_end: bool = False,
               butting_start: bool = False, butting_end: bool = False,
               open_start: bool = False, open_end: bool = False,
               tee_stations: tuple[tuple[float, str], ...] = (),
               corner_style_start: str | None = None,
               corner_style_end: str | None = None,
               neighbour_insets_start: tuple[float, float] | None = None,
               neighbour_insets_end: tuple[float, float] | None = None,
               stud_keepouts: tuple[tuple[float, float], ...] = (),
               carrier_bays: tuple[tuple[float, float], ...] = (),
               posts: tuple[Post, ...] = (),
               post_bands: tuple[tuple[float, float], ...] = (),
               post_sole_bands: tuple[tuple[float, float], ...] | None = None,
               post_top_bands: tuple[tuple[float, float], ...] | None = None,
               backing: tuple[BackingBand, ...] = (),
               continuation_start: str | None = None,
               continuation_end: str | None = None,
               line: object | None = None,
               lap_start: bool = True, lap_end: bool = True,
               load_stations: tuple[tuple[float, float], ...] = (),
               strap_stations: tuple[float, ...] = ()) \
        -> tuple[FramedMember, ...]:
    """Generate studs, plates, and opening framing for one resolved wall.

    ``corner_*`` marks an end where this wall *owns* the L corner (its framing runs through
    the shared corner square); ``butting_*`` marks an end where the neighbour owns it and
    this wall's framing stops at the neighbour's near face. See ``framing/corners.py``.

    ``stud_keepouts`` are extra (centre, half-width) bands to keep module studs out of,
    on top of this wall's own openings' packs. They exist for one case: a pocket door on a
    *colinear neighbour* whose cavity runs across the shared node into this wall. Wall
    segmentation at a tee is an authoring convention — the two walls are one plane, one
    assembly and one set of plates — so the leaf really does travel through here, and a
    module stud in its path is a door that will not open. See ``framing/pockets.pocket_keepouts``.

    ``carrier_bays`` are the (centre, half-CLEAR-width) bands of any in-wall fixture
    carrier standing in this wall. They arrive in ``stud_keepouts`` as well — the
    module has to part around them for the same reason — but a carrier bay, unlike a
    pocket cavity, is framed rather than merely left alone, so it is passed again
    here for ``append_carrier_framing`` to put its flanking studs and blocking in.

    ``post_bands`` are the (centre, half-width) footprints of any post the plan declares
    standing *inside* this wall (``Post.within_wall``, via ``framing/posts.py``): the module
    studs part around them (widened to a stud centreline by ``post_keepouts``, here because
    only this function knows the stud face). ``posts`` stop backing. ``post_sole_bands``
    and ``post_top_bands`` are the subsets that cut the sole plate and the top courses
    (``None``: all of them). They are NOT framed like a carrier bay: a post standing in the
    wall *is* the member on that line.

    ``continuation_start``/``continuation_end`` mark an end where this wall simply *carries
    on* into a collinear neighbour that shares its grid — the two halves of one real wall,
    split at a tee because the rooms behind them are two rooms. ``"owner"`` on one side and
    ``"follower"`` on the other; ``None`` (the default) is an end that really ends. See
    ``_continuation_roles``.

    ``corner_style_start``/``corner_style_end`` are the authored per-end overrides
    (``Wall.corner_style_start``/``corner_style_end``): ``"3-stud"``/``"4-stud"``/
    ``"california"`` at the end that hosts the supplemental studs, ``None`` to follow the
    assembly's
    ``FramingSpec.corner_style``. Per-end because a corner belongs to two walls and the
    override lives on the owning end, so two walls never fight over one corner's style.

    ``load_stations`` are (station, reach) pairs where a jack pack, post or beam above lands
    off this wall's studs (``framing/load_studs.py``); each takes a full-depth
    ``stud-load-<i>`` at the nearest admissible station within its reach, or none.

    ``strap_stations`` are exact, already-cleared stations of the studs a cast-in strap nails
    to (``framing/strap_studs.py``); each takes a full-depth ``stud-strap-<i>``.
    """
    layer = structure_layer(plan, rw.assembly)
    if not frames_as_members(layer):
        # Masonry and monolithic walls take the arithmetic-takeoff path, no members (#23);
        # `takeoff/wall_structure.py` bills them by area and cubic yards.
        return ()
    spec = layer.framing
    assert spec is not None  # frames_as_members

    p0, p1 = _framing_axis(rw)
    axis_len = length(sub(p1, p0))
    d = unit(sub(p1, p0))
    spacing = (spec.spacing or DEFAULT_SPACING).meters
    member = spec.member
    # STAGGERED layout (#50 acoustic partitions): narrow studs alternate between the two
    # faces of a wider plate (2x4s on 2x6 plates), 16" o.c. per face — 8" combined rhythm —
    # leaving a continuous cavity. Plates, end/corner studs, tee backing, and opening
    # packs stay full plate depth so drywall backing and load paths are conventional; only
    # the module studs stagger.
    staggered = spec.layout is PartitionLayout.STAGGERED
    plate_member = spec.plate_member or member
    frame_member = plate_member if staggered else member
    thickness = member_actual(member)[0] * 0.0254  # stud face dimension along the wall
    # The other plan dimension of the same stick: what a stud laid FLAT (a california
    # corner's backer) occupies along the wall axis instead of its thickness.
    depth = member_actual(member)[1] * 0.0254
    stagger_offset = 0.0
    if staggered:
        plate_depth = member_actual(plate_member)[1] * 0.0254
        stud_depth = member_actual(member)[1] * 0.0254
        stagger_offset = max((plate_depth - stud_depth) / 2.0, 0.0)
    # The frame base, where the bottom plate sits. A wall extended down over the rim does
    # NOT move it: only the skin laps the foundation below (→ ``plate_base_z_m``). Opening
    # sills and backing bands read the sill datum, ``rw.base_ref_z_m``.
    z0 = rw.frame_base_z_m
    plate_h = 1.5 * 0.0254

    start_role = (CORNER_ROLE_OWNER if corner_start
                  else CORNER_ROLE_BUTTING if butting_start
                  else CORNER_ROLE_OPEN if open_start else None)
    end_role = (CORNER_ROLE_OWNER if corner_end
                else CORNER_ROLE_BUTTING if butting_end
                else CORNER_ROLE_OPEN if open_end else None)
    structure_polygon = _structure_polygon(rw)
    start_end = wall_end_framing(structure_polygon, p0, d, axis_len, start_role,
                                 thickness, at_start=True,
                                 neighbour_insets=neighbour_insets_start)
    far_end = wall_end_framing(structure_polygon, p0, d, axis_len, end_role,
                               thickness, at_start=False,
                               neighbour_insets=neighbour_insets_end)

    members: list[FramedMember] = []

    # --- plates ---------------------------------------------------------------
    sole_bands = post_bands if post_sole_bands is None else post_sole_bands
    top_start, top_end = _wall_top_elevations(rw)
    if spec.wall_frame == "plate":
        # Flat courses and nothing else: one, or two for a doubled plate. They go through the
        # same corner-lap rule every other wall's sole plate uses, so two plates meeting at an
        # L still lap rather than doubling in the corner square. The courses fill the wall:
        # for this layer the wall's height IS the lumber's thickness.
        extra_courses = _top_plate_count(spec) - 1
        course_h = (min(top_start, top_end) - z0) / (1 + extra_courses)
        plate_only: list[FramedMember] = []
        # `openings` is passed for symmetry with the framed arm below; a `wall_frame ==
        # "plate"` layer is a single flat course with no openings hosted in it, so the
        # break list is provably empty today.
        _append_plates(plate_only, rw, plate_member, p0, d, axis_len, z0, course_h, extra_courses,
                       top_start, top_end, structure_polygon, start_role, end_role,
                       thickness, neighbour_insets_start, neighbour_insets_end,
                       openings=openings, post_bands=sole_bands,
                       sole_material=spec.sole_plate_material_ref)
        return tuple(plate_only)
    top_plates = _top_plate_count(spec)
    _append_plates(members, rw, plate_member, p0, d, axis_len, z0, plate_h, top_plates,
                   top_start, top_end, structure_polygon, start_role, end_role, thickness,
                   neighbour_insets_start, neighbour_insets_end, openings=openings,
                   post_bands=sole_bands,
                   post_top_bands=post_bands if post_top_bands is None else post_top_bands,
                   laps=(lap_start, lap_end), sole_material=spec.sole_plate_material_ref,
                   top_material=spec.top_plate_material_ref)
    widen_sole_plate(members, rw, spec, structure_polygon)

    # --- studs at spacing, skipping those inside an opening's king/jack pack --
    stud_z0 = z0 + plate_h
    # A regular module stud that would fall inside an opening's trimmer/king pack is
    # redundant (the pack already carries the load there) and would only interpenetrate
    # it. Exclude the full pack width, not just the rough opening. Staggered walls place
    # module studs on the combined half-spacing rhythm, so the jamb-pack verdict (and
    # every other consumer of the module) must see that same rhythm.
    module_spacing = spacing / 2.0 if staggered else spacing
    module_phase = layout_phase(spec, line, rw.tag, module_spacing)
    stud_zones = opening_exclusions(openings, thickness, module_spacing, module_phase)
    stud_zones.extend(stud_keepouts)
    # A post in the stud line is the member on that line; the module parts around it. The
    # band is widened here rather than where it was computed because the widening is
    # against this wall's own stud face, which only this function knows.
    stud_zones.extend(post_keepouts(post_bands, thickness))

    def top_at(s: float) -> float:
        """Framing top (below the top plate(s)) at station ``s`` along the wall axis.

        Interpolates between the wall's raked endpoints so every vertical member —
        regular stud, corner stud, or king stud in an opening — gets the top that
        matches the roof plane at its own plan position, not some other member's.
        """
        fraction = s / axis_len if axis_len else 0.0
        return top_start + (top_end - top_start) * fraction - plate_h * top_plates

    # A supplemental stud at each owned corner: with the neighbour's end stud butting the
    # far side of the corner square, this is the third stud. The module studs clear the pack.
    packs = [extent for opening in openings
             if (extent := jamb_pack_extent(opening, thickness, module_spacing,
                                            module_phase)) is not None]
    corner_studs = {
        endpoint: (drop_corner_studs_in_packs(
            corner_stud_stations(end, at_start, thickness, style or spec.corner_style,
                                 axis_len, stud_depth_m=depth), packs)
                   if (corner_start if at_start else corner_end) else ())
        for endpoint, at_start, end, style in (
            ("start", True, start_end, corner_style_start),
            ("end", False, far_end, corner_style_end))
    }
    supported_frame_zones = opening_exclusions(
        [opening for opening in openings
         if frame_end_supported(opening, -1) or frame_end_supported(opening, +1)],
        thickness, module_spacing, module_phase)
    for endpoint, studs in corner_studs.items():
        for index, stud in enumerate(studs):
            if (in_exclusion(stud.station_m, supported_frame_zones)
                    or not corner_stud_stands(stud, top_at, stud_z0)):
                continue
            corner_top = top_at(stud.station_m)
            suffix = "" if index == 0 else f"-{index + 1}"
            point = add(p0, scale(d, stud.station_m))
            # A california backer turns its wide face to the axis; the rest stand on edge.
            members.append(FramedMember(rw.uid, f"corner-{endpoint}{suffix}", "corner",
                                        frame_member, point, point, stud_z0, corner_top,
                                        corner_top - stud_z0,
                                        orient=normal(d) if stud.laid_flat else d))

    # Standard framing practice puts a stud at both ends of every wall; the module loop
    # only reaches the far end when axis_len is an exact multiple of the module, and at a
    # corner neither end stud sits on the module at all (it sits where the corner square
    # lets it). Both end studs are therefore explicit, and module stations that would land
    # inside the end/corner pack are dropped rather than allowed to interpenetrate it.
    #
    # Except where the end is not an end: at a continuation the wall runs on into a collinear
    # neighbour on the same grid, so the module carries through and neither half plants a
    # stud at the seam.
    module_stations = sorted(_module_stations(
        axis_len, module_spacing, thickness,
        (start_end.end_stud_station_m, far_end.end_stud_station_m),
        (corner_pack_limit(start_end.end_stud_station_m, corner_studs["start"],
                           thickness, at_start=True),
         corner_pack_limit(far_end.end_stud_station_m, corner_studs["end"],
                           thickness, at_start=False)),
        phase=module_phase,
        continuations=(continuation_start, continuation_end)))
    stud_stations = [station for station in module_stations
                     if not in_exclusion(station, stud_zones)]
    # The module the exclusions took away, kept rather than discarded: over a CARRIER bay
    # (unlike a pocket cavity, which is empty to the plates by definition) the module is
    # restored above the frame's head as cripples, so a wall stacking on this one still has
    # a stud line to stand on. See ``framing/carriers.append_carrier_framing``.
    dropped_stations = tuple(station for station in module_stations
                             if in_exclusion(station, stud_zones))
    perpendicular = normal(d)
    end_stations = {start_end.end_stud_station_m, far_end.end_stud_station_m}
    for index, station in enumerate(stud_stations):
        point = add(p0, scale(d, station))
        stud_top = top_at(station)
        profile = member
        if staggered:
            if station in end_stations:
                # End studs stay full plate depth on the centerline — both faces of
                # drywall need backing where the wall meets its neighbours.
                profile = frame_member
            else:
                # Face parity from the module *ordinal* (not the loop index, and not the
                # raw station) so a dropped station under an opening never flips the rest
                # of the wall's rhythm. Measuring the ordinal from the layout phase is what
                # keeps the alternation honest when the phase is not zero: dividing the
                # bare station lands consecutive studs on half-integers, where `round`'s
                # ties-to-even sends both to the same face and the decoupling collapses.
                ordinal = round((station - module_phase) / module_spacing)
                side = 1.0 if ordinal % 2 == 0 else -1.0
                point = add(point, scale(perpendicular, side * stagger_offset))
        members.append(FramedMember(rw.uid, f"stud-{index:03d}", "stud", profile,
                                    point, point, stud_z0, stud_top, stud_top - stud_z0,
                                    orient=d))
    # Under a point load from above, then behind a cast-in strap (own keys, so the module
    # keeps its indices).
    load_studs = place_load_studs(
        load_stations,
        [*stud_zones, *((o.center_m, o.width_m / 2 + thickness / 2) for o in openings)],
        [*stud_stations, *jamb_pack_stations(list(openings), thickness, module_spacing,
                                             module_phase),
         *(stud.station_m for studs in corner_studs.values() for stud in studs),
         *(station for station, _key in tee_stations)],
        thickness)
    for key, station in (*((f"stud-load-{i}", s) for i, s in enumerate(load_studs)),
                         *((f"stud-strap-{i}", s) for i, s in enumerate(strap_stations))):
        point = add(p0, scale(d, station))
        stud_top = top_at(station)
        members.append(FramedMember(rw.uid, key, "stud", frame_member,
                                    point, point, stud_z0, stud_top, stud_top - stud_z0,
                                    orient=d))
    stud_stations = sorted([*stud_stations, *load_studs, *strap_stations])

    # --- opening framing (king/jack/header/cripple/sill) ----------------------
    # Staggered walls frame their openings full plate depth: a king/jack pack split
    # across two faces has no continuous bearing surface for the header.
    opening_framing_members: list[FramedMember] = []
    # What an opening may BEAR on is not the same list as what the module emits. A jamb pack
    # stands where its rough opening puts it and the module studs it replaced have just been
    # excluded, so a narrow opening searching only ``stud_stations`` looks straight through
    # its neighbour's pack to the next module line. Kept separate from ``stud_stations``,
    # which is the stud-emission loop's own list and must not grow phantom studs.
    bearing_stations = tuple(sorted(set(stud_stations) | set(
        jamb_pack_stations(list(openings), thickness, module_spacing, module_phase))))
    for opening_index, opening in enumerate(openings):
        opening_framing_members.extend(
            frame_opening(rw, d, p0, opening, frame_member, stud_z0, top_at,
                          opening_index, module_spacing, bearing_stations,
                          module_phase, cripple_spacing=spacing)
        )
    flush_headers(opening_framing_members, rw, structure_polygon)

    # Opening framing is computed first because it is structural and takes precedence over
    # finish-backing ladder rungs. Keep the historical member order by appending the backing
    # before the already-computed opening members.
    opening_framing = tuple(opening_framing_members)
    for station, junction_key in tee_stations:
        append_tee_backing(
            members, rw, spec, frame_member, d, p0, axis_len, station, junction_key,
            stud_z0, top_at, opening_framing,
        )
    members.extend(opening_framing)

    # --- in-line blocking courses (fire/backing blocking) ---------------------
    append_blocking_rows(members, rw, spec, member, d, p0, stud_z0, module_spacing,
                         stud_stations, top_at)

    # --- in-wall fixture carriers --------------------------------------------
    # After the module, because the bay's flanking studs replace the module studs the
    # keepout removed; before the backing, which is cut at them.
    append_carrier_framing(members, rw, frame_member, d, p0, stud_z0, axis_len, top_at,
                           carrier_bays, dropped_stations)

    # --- authored backing bands ----------------------------------------------
    # Fitted between every vertical emitted above, and off the sill datum rather than the
    # plate, because ``WallBacking.elevation`` is authored on the datum an opening's
    # ``sill_m`` uses.
    append_backing_members(members, rw, list(backing), d, p0, rw.base_ref_z_m, axis_len,
                           top_at, openings, posts)
    # The ONE choke point for the stud-line minimum. Every vertical that frames into this
    # wall is already in ``members`` — module studs, corner studs, the opening king/jack/
    # cripple pack, tee packs, carrier studs, pocket-split and flank studs — so one filter
    # here beats a guard per emitter, which would be four rules wearing a disguise. A
    # sliver is *refused*, not re-categorised as blocking: see ``short_members``.
    #
    # ``child_key`` is assigned by ``enumerate`` before this, so the survivors keep their
    # original indices for free. Cladding verticals (``furring``/``truss_wall``) are
    # appended after this return and are NOT gated — the same coverage the finding has
    # always had.
    return tuple(m for m in members if not is_stud_line_offcut(m))


def _plate_segments(start: float, end: float, breaks: list[tuple[float, float]],
                    thickness: float) -> list[tuple[float, float]]:
    """``[start, end]`` less each break, dropping residues too short to be a member.

    A residue shorter than the wall's own thickness is a sliver, not a plate — a trimmer
    could not bear on it. Cutting exactly at the break edges is what leaves each jamb pack
    a plate end to stand on.
    """
    segments = [(start, end)]
    for lo, hi in breaks:
        cut: list[tuple[float, float]] = []
        for seg_start, seg_end in segments:
            if hi <= seg_start + 1e-9 or lo >= seg_end - 1e-9:
                cut.append((seg_start, seg_end))
                continue
            if lo - seg_start > thickness - 1e-9:
                cut.append((seg_start, lo))
            if seg_end - hi > thickness - 1e-9:
                cut.append((hi, seg_end))
        segments = cut
    return segments


def _module_stations(axis_len: float, spacing: float, thickness: float,
                     end_studs: tuple[float, float],
                     pack_limits: tuple[float, float],
                     phase: float = 0.0,
                     continuations: tuple[str | None, str | None] = (None, None)
                     ) -> list[float]:
    """Both end-stud stations plus every module station that clears the end packs.

    A module station closer than one stud thickness to an end stud (or to the corner studs
    packed against it) *is* that member: two there would interpenetrate rather than double,
    which is why the module loop cannot simply run from 0 once the corner rule places the
    ends. ``pack_limits`` is the innermost occupied station at each end.

    ``phase`` shifts the module's first station off the wall's own station 0, and is how a
    wall lays out from its *layout line* instead of from itself (``FramingSpec
    .layout_origin``). 0.0 — the default and every wall before the field existed — is the
    old behaviour exactly. End studs, corner packs and opening king/jack packs are not
    phased: they are already deliberately off-module, sitting where the corner square and
    the rough opening put them.

    ``continuations`` (``frame_wall``'s ``continuation_*``) marks an end that is not an end:
    the wall runs on into a collinear neighbour on the same grid. Three things follow, and
    all three are needed — the first cut of this had only the first two and left a 32" bay on
    the north wall, where the seam fell 1" off a grid station and *both* halves declined it.
      * no end stud there, because the module carries through instead;
      * no pack limit either — the limit exists to keep a module stud out of an end stud or
        corner pack, and at a continuation there is neither, so a station 1" from the seam is
        perfectly placed rather than a collision;
      * exactly one station is genuinely contested — the seam itself, when the seam happens
        to land *on* the grid. Both halves hold it as an endpoint, so the ``"follower"``
        yields it and the ``"owner"`` frames it, and it carries one stud rather than two in
        the same place.

    The fallback at the bottom is what makes dropping end studs safe: a jog short enough to
    hold no module station at all still gets its ends, so no wall is left with nothing
    standing in it.
    """
    start_station, end_station = end_studs
    start_limit, end_limit = pack_limits
    start_cont, end_cont = continuations
    stations = [] if start_cont else [start_station]
    if not end_cont and (start_cont or end_station - start_station > thickness - 1e-9):
        stations.append(end_station)
    for index in range(int(max(0.0, axis_len - phase) // spacing) + 1):
        station = phase + index * spacing
        if station > axis_len + 1e-6:
            break
        if start_cont is None and station - start_limit < thickness - 1e-9:
            continue
        if end_cont is None and end_limit - station < thickness - 1e-9:
            continue
        if start_cont == "follower" and abs(station) < 1e-6:
            continue
        if end_cont == "follower" and abs(station - axis_len) < 1e-6:
            continue
        stations.append(station)
    if not stations:
        stations = [start_station]
        if end_station - start_station > thickness - 1e-9:
            stations.append(end_station)
    return stations


def _top_plate_count(spec) -> int:
    return 2 if spec.double_top_plate and not spec.advanced_framing else 1


def _top_plates_m(plan: PlanModel, rw: ResolvedWall) -> float:
    """The top-plate stack's depth on ``rw``; 0 where it frames no top courses."""
    layer = structure_layer(plan, rw.assembly)
    if not frames_as_members(layer) or layer.framing.wall_frame == "plate":
        return 0.0
    return _top_plate_count(layer.framing) * 1.5 * 0.0254


def _append_plates(members: list[FramedMember], rw: ResolvedWall, member: str, p0, d,
                   axis_len: float, z0: float, plate_h: float, top_plates: int,
                   top_start: float, top_end: float, structure_polygon,
                   start_role: str | None, end_role: str | None,
                   thickness: float,
                   neighbour_insets_start: tuple[float, float] | None = None,
                   neighbour_insets_end: tuple[float, float] | None = None,
                   openings: tuple[WallOpening, ...] = (),
                   post_bands: tuple[tuple[float, float], ...] = (),
                   post_top_bands: tuple[tuple[float, float], ...] | None = None,
                   laps: tuple[bool, bool] = (True, True),
                   sole_material: str | None = None,
                   top_material: str | None = None) -> None:
    """Bottom + top plate course(s), each cut to the corner square that course owns.

    The cap plate of a double top plate laps the *opposite* way from the courses below it:
    at a corner the wall that runs through at the bottom stops short at the cap, and the
    neighbour's cap runs over it. That reversal is the tie between the two walls, and
    modelling it is what stops two plates from doubling in the same corner square.

    The bottom plate is additionally cut around any opening that drops below the framing
    base (``openings.sole_plate_breaks``) — an overhead door onto a slab has no floor under
    it to carry a plate. With no such opening the course stays a single member keyed
    ``"plate-bottom"``, which is every wall in every house but the garage's door wall.

    ``post_bands`` are the ``(centre, half)`` footprints of any post standing *inside* this
    wall and not on its sole (``framing/posts.py``). They cut the sole plate;
    ``post_top_bands`` (``None``: the same bands) cut the top courses too — a 6x6 column
    rising through the stack interrupts it, while a stud-height post under a bearing wall's
    double top plate does not. The two producers merge into one break list before either
    course is cut, so an opening break and a post band that overlap make one cut and not two.

    **The single-segment key convention is load-bearing.** A course that survives in one
    piece keeps its historical key — ``plate-bottom`` / ``plate-top-{i}`` — and only a
    course actually cut gains the ``-{j}`` suffix. That is what keeps every wall without
    such a post byte-identical, and it is pinned by
    ``test_wall_corner_and_opening_framing``.
    """
    def plate_run(course_start_role: str | None, course_end_role: str | None):
        start = wall_end_framing(structure_polygon, p0, d, axis_len, course_start_role,
                                 thickness, at_start=True,
                                 neighbour_insets=neighbour_insets_start).plate_station_m
        end = wall_end_framing(structure_polygon, p0, d, axis_len, course_end_role,
                               thickness, at_start=False,
                               neighbour_insets=neighbour_insets_end).plate_station_m
        return start, end

    def point_at(station: float):
        return add(p0, scale(d, station))

    def top_at_station(station: float) -> float:
        fraction = station / axis_len if axis_len else 0.0
        return top_start + (top_end - top_start) * fraction

    # One break list, two producers: an opening that drops below the framing base, and a
    # post standing in the stud line. Merged so an overlap cuts once.
    breaks = merge(sole_plate_breaks(openings)
                          + [(centre - half, centre + half)
                             for centre, half in post_bands])

    start_station, end_station = plate_run(start_role, end_role)
    segments = _plate_segments(start_station, end_station, breaks, thickness)
    single = len(segments) == 1
    for i, (seg_start, seg_end) in enumerate(segments):
        key = "plate-bottom" if single else f"plate-bottom-{i}"
        members.append(_plate(rw, point_at(seg_start), point_at(seg_end),
                              key, z0, z0 + plate_h, member, sole_material))
    # A full-height post interrupts the top courses too, but an opening below the framing
    # base does not — the top plate runs over a garage door — so the top courses take only
    # the posts that rise through them.
    top_breaks = merge([(centre - half, centre + half) for centre, half in
                              (post_bands if post_top_bands is None else post_top_bands)])
    for i in range(top_plates):
        laps_back = top_plates > 1 and i == top_plates - 1
        # An end whose neighbour tops out at another height has no course to lap with.
        roles = tuple(invert_corner_role(role) if laps_back and lap else role
                      for role, lap in zip((start_role, end_role), laps, strict=True))
        course_start, course_end = plate_run(*roles)
        course_segments = _plate_segments(course_start, course_end, top_breaks, thickness)
        course_single = len(course_segments) == 1
        for j, (seg_start, seg_end) in enumerate(course_segments):
            # Recomputed per SEGMENT, never carried down from the course ends: a raked
            # plate cut in two draws at the elevation of its own station, and reusing the
            # course's endpoints would put a cut segment on the wrong slope.
            start_bottom = top_at_station(seg_start) - plate_h * (i + 1)
            end_bottom = top_at_station(seg_end) - plate_h * (i + 1)
            # The low end of a raked course may reach the sole plate: cut it there.
            if abs(start_bottom - end_bottom) >= 1e-9:
                clear = _clear_of_sole(seg_start, seg_end, start_bottom, end_bottom, z0 + plate_h)
                if clear is None:
                    continue
                seg_start, seg_end, start_bottom, end_bottom = clear
            a, b = point_at(seg_start), point_at(seg_end)
            if abs(start_bottom - end_bottom) < 1e-9:
                key = f"plate-top-{i}" if course_single else f"plate-top-{i}-{j}"
                members.append(_plate(rw, a, b, key, start_bottom,
                                      start_bottom + plate_h, member, top_material))
            else:
                key = f"plate-raked-{i}" if course_single else f"plate-raked-{i}-{j}"
                members.append(FramedMember(
                    rw.uid, key, "raked_plate", member, a, b,
                    start_bottom, start_bottom + plate_h, length(sub(b, a)),
                    z0_end_m=end_bottom, z1_end_m=end_bottom + plate_h,
                    material=top_material,
                ))


def _clear_of_sole(start: float, end: float, z_start: float, z_end: float, sole_top: float,
                   ) -> tuple[float, float, float, float] | None:
    """The part of a raked course whose underside clears the sole plate, cut where they meet."""
    if max(z_start, z_end) <= sole_top + 1e-9:
        return None
    if min(z_start, z_end) >= sole_top - 1e-9:
        return start, end, z_start, z_end
    toe = start + (end - start) * (sole_top - z_start) / (z_end - z_start)
    return (toe, end, sole_top, z_end) if z_start < z_end else (start, toe, z_start, sole_top)


def _structure_polygon(rw: ResolvedWall):
    """The resolved structure-layer plan polygon — mitred at every resolved junction."""
    structure = next((layer for layer in rw.layers if layer.function == "structure"), None)
    return structure.polygon if structure is not None and structure.polygon else ()


def _framing_axis(rw: ResolvedWall) -> tuple[tuple[float, float], tuple[float, float]]:
    """Translate the wall datum axis to the resolved structure-layer centerline.

    The wall axis may intentionally name an exterior sheathing face.  Framing keeps
    its authored direction and along-wall opening distances, but must sit inside the
    structure layer represented by the resolved polygon.
    """
    return band_axis(rw.axis, _structure_polygon(rw))


def band_axis(axis: tuple[tuple[float, float], tuple[float, float]],
              polygon) -> tuple[tuple[float, float], tuple[float, float]]:
    """``axis`` translated sideways onto the centreline of the band ``polygon`` occupies.

    Shared with ``framing/furring.py``, which lays strapping in a FURRING layer's band
    rather than the structure layer's: same arithmetic, different polygon, and a copy of
    it would be a copy of the mid-band subtlety below.
    """
    if not polygon:
        return axis
    raw_start, raw_end = axis
    perpendicular = normal(unit(sub(raw_end, raw_start)))
    if perpendicular == (0.0, 0.0):
        return axis
    offsets = [
        (point[0] - raw_start[0]) * perpendicular[0]
        + (point[1] - raw_start[1]) * perpendicular[1]
        for point in polygon
    ]
    # Mid-band, not the vertex average: a resolved polygon is mitred at its corners and may
    # carry a jog, so its vertices are not evenly distributed across the band. Averaging
    # them pulls the framing centreline off centre — by 0.7" on the catlin sauna walls,
    # enough to push their corner studs into the neighbouring wall's band.
    translation = scale(perpendicular, (min(offsets) + max(offsets)) / 2.0)
    return add(raw_start, translation), add(raw_end, translation)


def _wall_top_elevations(rw: ResolvedWall) -> tuple[float, float]:
    """Where the framing tops out — the double top plate, not the wall's overall top.

    A platform-framed wall spans floor-to-floor, but studs stop at the plate; the band
    above is the rim board and joists (``plate_top_z_m``, set by the stacking extension).
    """
    default = rw.plate_top_z_m if rw.plate_top_z_m is not None else rw.z1_m
    drop = rw.rake_plate_drop_m
    return (rw.top_z0_m - drop if rw.top_z0_m is not None else default,
            rw.top_z1_m - drop if rw.top_z1_m is not None else default)


def _plate(rw: ResolvedWall, p0, p1, key: str, z0: float, z1: float,
          profile: str, material: str | None = None) -> FramedMember:
    return FramedMember(rw.uid, key, "plate", profile, p0, p1, z0, z1, length(sub(p1, p0)),
                        material=material)


def _short_wall_finding(plan: PlanModel, rw: ResolvedWall) -> list[Finding]:
    """A stud wall shorter than its own plate stack frames to nonsense — say so.

    `top_at` subtracts the top plate course(s) from the wall's top to find where the studs
    stop, and `_append_plates` places each top course downward from the same top. Neither
    clamps. Under 4 1/2" — a 1 1/2" sole plate plus a 3" double top plate — the studs
    come out with a NEGATIVE length and the top courses stack down through the sole plate.
    Without this finding that happens silently: the geometry draws, the BOM bills, nothing
    fails. The wall that wants to be this short is a course of lumber laid flat, and there
    is a field that says so.

    **Graded at the TALL end, not the short one**, which matters only on a raked wall and
    matters absolutely there. ``_wall_top_elevations`` reports the rake read at stations 0
    and 1 — the ends of the *axis* — and on a wall that rakes into an eave no member ever
    stands at the low one: catlin's ``W-A-STU-N`` frames from station 6" (its end stud is
    inset by the tee into ``W-A-W1``) and ``W-A-SN`` from 3 3/8", so the 2 3/8" this used to
    read is an elevation of empty air. Nothing frames to a negative length there and nothing
    stacks through the sole plate, so the paragraph above — the finding's own justification —
    is simply false on that geometry. A wall 62" tall at its other end is not a course of
    lumber laid flat, and ``wall_frame='plate'`` is nonsense advice for it. A wall short at
    *both* ends still fires, which is the shape the finding was written for.

    What this does NOT cover is the real defect underneath: the shortest stud on
    ``W-A-STU-N`` is 1 1/4". That is a *member*-level finding (``short_post_findings`` is the
    precedent) and is recorded as a follow-up rather than smuggled in here.

    WARN/UNKNOWN rather than ERROR on purpose. It is a modelling gap, not a violation, and
    the tri-state is what this repo uses to say "cannot evaluate" without turning a house red.
    """
    layer = structure_layer(plan, rw.assembly)
    if not frames_as_members(layer):
        return []
    spec = layer.framing
    assert spec is not None  # frames_as_members
    if spec.wall_frame != "studs":
        return []
    courses = 1 + (2 if spec.double_top_plate and not spec.advanced_framing else 1)
    stack_m = courses * 1.5 * 0.0254
    height_m = max(_wall_top_elevations(rw)) - rw.frame_base_z_m
    if height_m + 1e-9 >= stack_m:
        return []
    return [Finding(
        severity=Severity.WARN, check_id="integrity.wall_shorter_than_plates",
        message=(f"wall {rw.tag} is {height_m / 0.0254:.4g}\" tall — shorter than its own "
                 f"{courses}-course plate stack ({stack_m / 0.0254:.4g}\"), so its studs "
                 "frame to a negative length"),
        element_tags=(rw.tag,), result=Result.UNKNOWN,
        fix_hint=("a course of lumber laid flat is not a stud wall: set the assembly's "
                  "STRUCTURE FramingSpec.wall_frame='plate'"),
    )]


def frame_model(plan: PlanModel, model: ResolvedModel) -> list[Finding]:
    """Attach members using the shared junction decisions; return configuration findings."""
    # The framing pattern is a property of the *product type*, not of the resolved
    # opening, so it is looked up once here rather than per wall.
    support_connections, support_findings = resolve_frame_end_supports(plan, model)
    door_operations = {door_type.tag: door_type.operation
                       for door_type in plan.library.door_types}
    # Engineered-header overrides: the Door or Window instance's header_spec wins, then a
    # door's DoorType's. Neither survives onto ResolvedOpening, so both are read off the plan.
    type_header_specs = {door_type.tag: door_type.header_spec
                         for door_type in plan.library.door_types}
    exterior_door_types = {door_type.tag for door_type in plan.library.door_types
                           if door_type.exterior}
    door_types = {item.tag: item for item in plan.library.door_types}
    opening_header_specs = {element.tag: (element.header_spec, element.header_jacks)
                            for element in plan.all_elements()
                            if isinstance(element, (Door, Window, RoughOpening))}
    band_floors = {element.tag: element.header_in_band for element in plan.all_elements()
                   if isinstance(element, Door) and element.header_in_band}
    point_cripples = {element.tag: tuple(p.xy_m for p in element.point_cripples)
                      for element in plan.all_elements()
                      if isinstance(element, (Door, Window)) and element.point_cripples}
    # A wall's layout line, so ``FramingSpec.layout_origin="line"`` can phase its module.
    lines_for_wall = lines_by_wall(model.layout_lines)
    by_host: dict[str, list[WallOpening]] = {}
    for op in model.openings:
        if not framed_around(op):
            continue  # a bore is drilled through the framing, not framed around
        by_host.setdefault(op.host_wall, []).append(WallOpening(
            center_m=op.center_along_m, width_m=op.width_m, height_m=op.height_m,
            sill_m=op.sill_m, is_door=op.is_door, tag=op.tag,
            operation=door_operations.get(op.type_ref) if op.is_door else None,
            header_spec=(opening_header_specs.get(op.tag, (None, None))[0]
                         or (type_header_specs.get(op.type_ref) if op.is_door else None)),
            header_jacks=opening_header_specs.get(op.tag, (None, None))[1],
            pocket_run_m=op.pocket_run_m,
            pocket_sign=op.pocket_sign,
            track_nailer=(not op.pocket_run_m or op.type_ref not in door_types
                          or pocket_kit_takes_track_nailer(
                              door_types[op.type_ref].pocket_frame,
                              round((op.sizing.passage_w_m if op.sizing else op.width_m)
                                    / M_PER_IN),
                              getattr(model.wall(op.host_wall), "layers", ()), model.plan)),
            frame_start_supported=bool(op.frame_start_support_wall),
            frame_end_supported=bool(op.frame_end_support_wall),
            exterior=op.is_door and op.type_ref in exterior_door_types,
            jamb_framing=(door_types[op.type_ref].jamb_framing
                          if op.is_door and op.type_ref in door_types else None),
            header_in_band=band_floors.get(op.tag),
            point_cripples=point_cripples.get(op.tag, ()),
        ))
    # A wall register's box over a head or under a sill moves the cripple it lands on.
    attach_terminal_spans(plan, by_host)
    # The header decides the jack count, which every jamb-pack reading below needs.
    choose_headers(plan, model, by_host)
    # Before the corner topology is read: a jamb pack reaching into an L takes it.
    jamb_packs_take_corners(plan, model, by_host)
    keepouts = pocket_keepouts(plan, model)
    # Two producers, one seam. A carrier bay and a pocket cavity are the same instruction to
    # the module — "no stud here" — so they merge before ``frame_wall`` sees either.
    bays_by_wall = carrier_bands(plan, model)
    # Authored backing, bucketed once for the whole pass. A band whose wall does not exist
    # stays in this dict unread and is reported by ``advisory.wall_backing_ref``; dropping
    # it here would delete a band on a typo.
    backing_by_wall = backing_bands(plan)
    # Posts standing inside a wall, bucketed the same way and for the same reason: a post
    # naming a wall tag that does not resolve stays here unread rather than being dropped.
    posts_for_wall = posts_by_wall(plan)
    for wall_tag, bands in carrier_keepouts(plan, model).items():
        keepouts.setdefault(wall_tag, []).extend(bands)
    authored_walls = {element.tag: element for element in plan.all_elements()
                      if isinstance(element, Wall)}
    # Pure topology (owner/butting/neighbour), shared with ``truss_wall.frame_truss_walls``'s
    # plywood corner box — this pass layers the STUD-specific reading (authored style
    # resolution, conflict/orphan findings) on top of it.
    corners = corner_junctions(model)
    corner_endpoints: dict[str, set[str]] = {tag: set(ends)
                                             for tag, ends in corners.owner.items()}
    butting_endpoints: dict[str, set[str]] = {tag: set(ends)
                                              for tag, ends in corners.butting.items()}
    corner_neighbours: dict[tuple[str, str], tuple[str, str]] = dict(corners.neighbours)
    # A corner belongs to two walls, so its style is resolved from both: the owner's own
    # authored end-style if set, else the butting wall's authored style for that same
    # junction, else (left unset here) ``FramingSpec.corner_style`` at ``frame_wall``. Only
    # the OWNER's endpoint is ever looked up below — ``frame_wall`` only reads a corner
    # style at the end it owns — so this dict is keyed on the owner's (wall, endpoint) alone.
    corner_style_overrides: dict[tuple[str, str], str] = {}
    tee_points: dict[str, list[tuple[tuple[float, float], str]]] = {}
    findings: list[Finding] = []
    open_endpoints: dict[str, set[str]] = {}
    framed_bands = {wall.tag: _structure_polygon(wall) for wall in model.walls
                    if frames_as_members(structure_layer(plan, wall.assembly))}
    for junction in model.junctions:
        if junction.kind == "open_end":
            for item in junction.incidents:
                host = through_wall_at(model, junction, framed_bands)
                if host is not None and item.wall_tag in framed_bands:
                    butting_endpoints.setdefault(item.wall_tag, set()).add(item.endpoint)
                    corner_neighbours[(item.wall_tag, item.endpoint)] = (host, "")
                    continue
                open_endpoints.setdefault(item.wall_tag, set()).add(item.endpoint)
        if junction.kind == "collinear":
            # A collinear neighbour that frames nothing (a pour, a face-only stair-well
            # wall) leaves this end free: its end stud stands inside, as at an open end.
            framed = [item for item in junction.incidents
                      if frames_as_members(structure_layer(plan, item.assembly))]
            if len(framed) == 1 < len(junction.incidents):
                open_endpoints.setdefault(framed[0].wall_tag, set()).add(framed[0].endpoint)
        if junction.kind == "l" and junction.framing_owner:
            owner_item = next(item for item in junction.incidents
                              if item.wall_tag == junction.framing_owner)
            other_item = next(item for item in junction.incidents if item is not owner_item)
            owner_authored = getattr(authored_walls.get(owner_item.wall_tag),
                                     f"corner_style_{owner_item.endpoint}", None)
            other_authored = getattr(authored_walls.get(other_item.wall_tag),
                                     f"corner_style_{other_item.endpoint}", None)
            resolved_override = owner_authored or other_authored
            if resolved_override is not None:
                corner_style_overrides[(owner_item.wall_tag, owner_item.endpoint)] = (
                    resolved_override)
            if owner_authored and other_authored and owner_authored != other_authored:
                findings.append(_framing_junction_finding(
                    junction, "authored corner_style_start/end values disagree"
                ))
            corner_styles = {
                layer.framing.corner_style
                for item in junction.incidents
                if (layer := structure_layer(plan, item.assembly)) is not None
                and layer.framing is not None
            }
            if len(corner_styles) > 1:
                findings.append(_framing_junction_finding(
                    junction, "incompatible corner_style values"
                ))
        elif junction.kind in ("t", "x", "butt") and junction.framing_owner:
            # A branch dies into the through wall: its framing stops at the through wall's
            # face, exactly like the butting side of an L. Without this the branch's end
            # stud sits on the through wall's centreline, inside its studs.
            for item in junction.incidents:
                if item.wall_tag not in junction.through_walls:
                    butting_endpoints.setdefault(item.wall_tag, set()).add(item.endpoint)
            if junction.kind != "t":
                continue
            tee_points.setdefault(junction.framing_owner, []).append(
                (junction.point, junction.node_tag)
            )
            tee_styles = {
                layer.framing.tee_backing_style
                for item in junction.incidents
                if item.wall_tag in junction.through_walls
                and (layer := structure_layer(plan, item.assembly)) is not None
                and layer.framing is not None
            }
            if len(tee_styles) > 1:
                findings.append(_framing_junction_finding(
                    junction, "incompatible tee_backing_style values"
                ))

    # An authored override that cannot take effect: not owning or butting any L corner at
    # all (a tee, an open end, a collinear run) is a silent no-op even after the fix above,
    # since a corner style only ever governs an *L junction*.
    for tag, wall in authored_walls.items():
        for endpoint in ("start", "end"):
            style = getattr(wall, f"corner_style_{endpoint}", None)
            if style is None:
                continue
            if (endpoint not in corners.owner.get(tag, set())
                    and endpoint not in corners.butting.get(tag, set())):
                findings.append(_orphaned_corner_style_finding(tag, endpoint, style))

    findings.extend(support_findings)
    framed: list[ResolvedWall] = []
    resolved_by_tag = {wall.tag: wall for wall in model.walls}
    continuations = continuation_roles(model, lambda tag: _structure_module_signature(
        plan, resolved_by_tag.get(tag), lines_for_wall.get(tag)))

    def _laps(rw: ResolvedWall, endpoint: str) -> bool:
        """Whether this L end's top courses meet the neighbour's at one height."""
        neighbour_tag, neighbour_endpoint = corner_neighbours.get((rw.tag, endpoint),
                                                                  ("", ""))
        neighbour = resolved_by_tag.get(neighbour_tag)
        if neighbour is None:
            return True
        mine = _wall_top_elevations(rw)[endpoint == "end"]
        theirs = _wall_top_elevations(neighbour)[neighbour_endpoint == "end"]
        return abs(mine - theirs) < 1e-4

    def _neighbour_insets(rw: ResolvedWall, endpoint: str, p0, direction,
                          axis_len: float) -> tuple[float, float] | None:
        """The corner neighbour's band, projected onto ``rw``'s framing axis.

        Only for a square corner: the projection of a whole wall polygon is its band width
        only while the neighbour runs perpendicular, and a skew L keeps the mitre reading.
        """
        neighbour_tag, _neighbour_endpoint = corner_neighbours.get(
            (rw.tag, endpoint), ("", ""))
        neighbour = resolved_by_tag.get(neighbour_tag)
        if neighbour is None:
            return None
        n0, n1 = _framing_axis(neighbour)
        n_direction = unit(sub(n1, n0))
        if abs(n_direction[0] * direction[0] + n_direction[1] * direction[1]) > 1e-3:
            return None
        polygon = _structure_polygon(neighbour)
        return neighbour_band_insets(polygon, p0, direction, axis_len,
                                     at_start=endpoint == "start")

    # Top storey down, so a wall is framed after the walls standing on it: their jack packs
    # decide its load studs (``framing/load_studs.py``). Findings and order stay per wall.
    from typehaus.resolve.beam_bearings import beam_lines
    from typehaus.resolve.framing.load_studs import (
        beam_landings,
        jack_landings,
        post_landings,
        posts_above,
    )
    from typehaus.resolve.framing.strap_studs import strap_points, strap_stud_stations
    from typehaus.resolve.header_loads import LoadIndex
    from typehaus.resolve.stacked_ladder import walls_over

    elevation = {storey.tag: storey.elevation.meters for storey in plan.storeys}
    order = sorted(range(len(model.walls)),
                   key=lambda i: -elevation.get(model.walls[i].storey, 0.0))
    framed_at: dict[int, ResolvedWall] = {}
    wall_findings: dict[int, list[Finding]] = {}
    load_index = None
    straps = strap_points(plan, model)
    beams = [line for line in beam_lines(plan, model) if line.spans()]
    for i in order:
        rw = model.walls[i]
        own: list[Finding] = wall_findings.setdefault(i, [])
        own.extend(_short_wall_finding(plan, rw))
        framing_start, framing_end = _framing_axis(rw)
        framing_direction = unit(sub(framing_end, framing_start))
        framing_len = length(sub(framing_end, framing_start))
        tee_stations = tuple(
            (
                sub(point, framing_start)[0] * framing_direction[0]
                + sub(point, framing_start)[1] * framing_direction[1],
                node_tag,
            )
            for point, node_tag in sorted(tee_points.get(rw.tag, []))
        )
        endpoints = corner_endpoints.get(rw.tag, set())
        butting = butting_endpoints.get(rw.tag, set())
        # The authored per-end corner-style overrides (Wall.corner_style_start/end),
        # resolved from BOTH incident walls at an owned L corner (``corner_style_overrides``
        # above); ``ResolvedWall`` does not carry them, so an end this wall does not own
        # falls back to reading its own authored value directly (inert either way, since
        # ``frame_wall`` only ever consults the style at an end it owns).
        authored = authored_walls.get(rw.tag)
        wall_posts = posts_for_wall.get(rw.tag, ())
        post_cuts: dict[str, tuple] = {"posts": wall_posts}
        if wall_posts:
            # ``max``, for the reason ``_short_wall_finding`` gives: on a raked wall the
            # low axis end is an elevation no member stands at.
            framing_h = max(_wall_top_elevations(rw)) - rw.frame_base_z_m
            top_m = _top_plates_m(plan, rw)
            post_cuts |= post_cut_bands(wall_posts, rw.axis, framing_h, top_m)
            own.extend(short_post_findings(wall_posts, rw.tag, framing_h, top_m))
        kwargs = dict(
            backing=tuple(backing_by_wall.get(rw.tag, ())),
            corner_start="start" in endpoints,
            corner_end="end" in endpoints,
            butting_start="start" in butting,
            butting_end="end" in butting,
            lap_start=_laps(rw, "start"),
            lap_end=_laps(rw, "end"),
            open_start="start" in open_endpoints.get(rw.tag, ()),
            open_end="end" in open_endpoints.get(rw.tag, ()),
            tee_stations=tee_stations,
            corner_style_start=corner_style_overrides.get(
                (rw.tag, "start"),
                getattr(authored, "corner_style_start", None)),
            corner_style_end=corner_style_overrides.get(
                (rw.tag, "end"),
                getattr(authored, "corner_style_end", None)),
            neighbour_insets_start=_neighbour_insets(
                rw, "start", framing_start, framing_direction,
                framing_len),
            neighbour_insets_end=_neighbour_insets(
                rw, "end", framing_start, framing_direction,
                framing_len),
            stud_keepouts=tuple(keepouts.get(rw.tag, ())),
            carrier_bays=tuple(bays_by_wall.get(rw.tag, ())),
            **post_cuts,
            continuation_start=continuations.get((rw.tag, "start")),
            continuation_end=continuations.get((rw.tag, "end")),
            line=lines_for_wall.get(rw.tag))
        members = frame_wall(plan, rw, by_host.get(rw.tag, []), **kwargs)
        uppers = [upper for upper, _run in walls_over(plan, list(framed_at.values()), rw)]
        posts = posts_above(plan, rw.storey)
        landing = [line for line in beams if rw.tag in line.beam.bearing_refs]
        stations: tuple[tuple[float, float], ...] = ()
        if (uppers or posts or landing) and members:
            load_index = load_index or LoadIndex.of(plan, model)
            bare = replace(rw, members=members)
            # One entry per stud: a beam's pack repeats its station.
            stations = tuple(sorted([*{
                *jack_landings(plan, load_index, bare, uppers, framing_start, framing_direction),
                *post_landings(posts, bare, framing_start, framing_direction)},
                *beam_landings(landing, bare, framing_start, framing_direction)]))
            if stations:
                members = frame_wall(plan, rw, by_host.get(rw.tag, []),
                                     load_stations=stations, **kwargs)
        # After the load studs: a strap's stud is fitted round whatever stands there.
        behind = strap_stud_stations(replace(rw, members=members), straps.get(rw.tag, ()),
                                     framing_start, framing_direction)
        if behind:
            members = frame_wall(plan, rw, by_host.get(rw.tag, []), load_stations=stations,
                                 strap_stations=behind, **kwargs)
        # Before the stud stock: a wet sill's cripples keep the treated stock.
        sill_layer = structure_layer(plan, rw.assembly)
        members = stamp_exterior_door_sills(
            members, by_host.get(rw.tag, []),
            getattr(getattr(sill_layer, "framing", None),
                    "exterior_door_sill_material_ref", None))
        members = stamp_sole_stock(stamp_stud_stock(members, rw, authored), authored)
        # ``replace`` rather than a field-by-field rebuild: this pass only adds members,
        # and respelling the constructor here silently drops any field added later.
        own.extend(short_member_findings(rw.tag, members))
        framed_at[i] = replace(rw, members=members)
    for i in range(len(model.walls)):
        findings.extend(wall_findings[i])
        framed.append(framed_at[i])
    model.walls = framed
    complete_frame_end_supports(model, support_connections)
    findings.extend(point_cripple_findings(plan, model))
    return findings


def _structure_module_signature(plan: PlanModel, rw: ResolvedWall | None,
                               line: object | None) -> tuple[Any, ...] | None:
    """What has to match for two walls' *stud* modules to be provably one grid."""
    if rw is None or line is None:
        return None
    layer = structure_layer(plan, rw.assembly)
    if not frames_as_members(layer):
        return None
    spec = layer.framing
    if getattr(spec, "layout_origin", "wall-start") != "line":
        return None
    return (getattr(line, "tag", None), (spec.spacing or DEFAULT_SPACING).meters,
            spec.layout, spec.member, spec.plate_member)


def continuation_roles(model: ResolvedModel,
                       signature: Callable[[str], tuple[Any, ...] | None],
                       ) -> dict[tuple[str, str], str]:
    """Wall ends that are not ends: (wall, endpoint) -> ``"owner"`` | ``"follower"``.

    A facade is authored as a chain of wall segments because the *rooms* behind it are a
    chain of rooms — the exterior wall is split wherever a partition tees in. Each half then
    framed its own end stud at that node, so the seam carried two studs in the same 1.5" of
    wall, off the module, at a station the storey above split somewhere else entirely. That
    is what stopped studs stacking up a facade even after #43 phase-locked the module itself
    to the layout line: the module lined up, and the seam studs it ran between did not.

    Where the two halves provably lay out on **one grid** — same layout line, both taking
    their origin from it, same member and same module — the seam is a modelling artifact and
    the module simply runs through it. Elsewhere (two different lines, a wall laying out from
    its own start, a change of stud size) the modules are genuinely independent and dropping
    the seam stud would leave a hole, so the historical end studs stay.

    The ``"owner"``/``"follower"`` split settles the one station the two halves share: a seam
    that happens to land *on* the grid is claimed by the owner, so it carries one stud rather
    than two stacked in the same place or — worse — none at all.

    The branch wall at a tee is untouched: it still butts, and its backing is
    ``append_tee_backing``'s job either way.

    ``signature`` is what "one grid" means for the caller's layer — ``wall_tag`` in, an
    opaque comparable out, or ``None`` for "this wall has no such grid". The stud module and
    a furring band ask the same question of the same junctions about different layers, so the
    junction reading lives here once and the layer reading stays with each caller.
    """
    roles: dict[tuple[str, str], str] = {}
    for junction in model.junctions:
        if junction.kind not in ("collinear", "t", "x"):
            continue
        through = [item for item in junction.incidents
                   if item.wall_tag in junction.through_walls]
        if len(through) != 2:
            continue
        first, second = (signature(item.wall_tag) for item in through)
        if first is None or first != second:
            continue
        tags = {item.wall_tag for item in through}
        # ``framing_owner`` is a through wall at every junction kind reaching here, but it is
        # not part of that contract; falling back on the sorted tag keeps the choice
        # deterministic rather than letting both halves think they are the follower.
        owner = junction.framing_owner if junction.framing_owner in tags else min(tags)
        for item in through:
            roles[(item.wall_tag, item.endpoint)] = (
                "owner" if item.wall_tag == owner else "follower")
    return roles


def _framing_junction_finding(junction, problem: str) -> Finding:
    return Finding(
        severity=Severity.WARN,
        check_id="structural.junction_framing_conflict",
        message=f"node {junction.node_tag}: {problem}",
        element_tags=tuple(item.wall_tag for item in junction.incidents),
        fix_hint="make incident FramingSpec junction settings agree",
        result=Result.UNKNOWN,
    )


def _orphaned_corner_style_finding(wall_tag: str, endpoint: str, style: str) -> Finding:
    """An authored ``corner_style_start/end`` at an end that owns or buts no L corner.

    A tee, an open end or a collinear run has no shared corner square to divide, so the
    value is a silent no-op — same shape as ``loader.uneditable_movable_element``: WARN
    severity (``haus build``/``haus print`` still succeed) but a FAIL result, so ``haus
    check`` catches the authoring mistake instead of the plan quietly ignoring it.
    """
    return Finding(
        severity=Severity.WARN,
        check_id="structural.corner_style_not_an_l_corner",
        message=(f"{wall_tag}: corner_style_{endpoint}={style!r} is authored on an end "
                 "that is not an L corner (a tee, an open end, or a collinear run), so it "
                 "has no effect"),
        element_tags=(wall_tag,),
        fix_hint=f"remove corner_style_{endpoint}, or move it to an end that is a real "
                 "L corner",
    )
