"""Authored backing bands, laid on a wall's stud face (→ ``model/backing.py``).

The counterpart to ``framing/backing.py``'s ``append_blocking_rows``. That one reads
``FramingSpec.blocking_heights`` for every wall of an assembly; this one reads a placed
``WallBacking`` over a stated run. Both are FITTED BETWEEN the studs, flush with their face
(``notes/wall_backing.md`` §4): a flush board run through the studs would be a 1 1/2" dado
in every one, so the band is cut at each stud face and the stud is the target between blocks.

A band is authored, never derived. The engine will say a wall-mounted body has nothing
behind it (→ ``checks/advisory/backing.py``) and stops there, because backing placed only
where today's model's screws land pins the house to today's model forever — the reasoning
``houses/catlin/plan/fixture_types_wc.py`` already sets out.

**Elevation is framed from the wall's sill datum**, ``ResolvedWall.base_ref_z_m``, the
same datum an opening's ``sill_m`` uses; a ``datum="finished-floor"`` band is lifted onto it
after rooms resolve (``resolve/backing_datum.py``). ``Mount.elevation`` is NOT on it: a
mount is off the room's finished floor (0.75-1.5" higher; 22" in a garage on a stem), so
the coverage check reads the resolved body's absolute bottom, never the authored mount.

A leaf: it imports ``model``/``resolve`` and is imported by ``framing/solver.py``, never the
other way round.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.model.backing import WallBacking
from typehaus.model.enums import LayerFunction
from typehaus.model.plan import PlanModel
from typehaus.model.structure import Post
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.openings import WallOpening
from typehaus.resolve.framing.posts import post_extent_m
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.geometry import add, scale
from typehaus.resolve.intervals import subtract
from typehaus.resolve.model import FramedMember, ResolvedWall

__all__ = ["BackingBand", "append_backing_members", "backing_bands", "posts_at_band"]

_EPSILON = 1e-9
#: A post face this near the plane it is read against is flush with it.
_FLUSH_M = 0.0625 * 0.0254
#: A surviving run shorter than this is a sliver, not a board — a band clipped by an opening
#: to half an inch is a cut nobody makes. One stud face wide.
_MIN_RUN_M = 1.5 * 0.0254


@dataclass(frozen=True)
class BackingBand:
    """One authored band, reduced to what the framing pass needs."""

    tag: str
    wall_ref: str
    face: str
    start_m: float | None   # None = the start of the wall
    length_m: float | None  # None = to the end of the wall
    elevation_m: float
    height_m: float
    profile: str
    material_ref: str
    purpose: str
    datum: str = "sill"
    furred: bool = False
    face_offset_m: float = 0.0


def backing_bands(plan: PlanModel) -> dict[str, list[BackingBand]]:
    """``{wall_tag: [BackingBand, ...]}`` for every authored ``WallBacking``.

    Reads the plan, not the resolved model, for the same reason ``carrier_bands`` does: this
    runs *inside* wall resolution, so the walls it would consult are the ones being built.
    A band naming a wall that does not exist survives to ``checks/advisory/backing.py``,
    which reports it — dropping it silently here would delete a band on a typo (#32).
    """
    bands: dict[str, list[BackingBand]] = {}
    for element in plan.all_elements():
        if not isinstance(element, WallBacking):
            continue
        bands.setdefault(element.wall_ref, []).append(BackingBand(
            tag=element.tag,
            wall_ref=element.wall_ref,
            face=element.face,
            start_m=None if element.start is None else element.start.meters,
            length_m=None if element.length is None else element.length.meters,
            elevation_m=element.elevation.meters,
            height_m=element.height.meters,
            profile=element.profile,
            material_ref=element.material_ref,
            purpose=element.purpose,
            datum=element.datum,
            furred=element.furred,
            face_offset_m=0.0 if element.face_offset is None else element.face_offset.meters,
        ))
    return bands


#: Members a band may not cross. A band is *meant* to run over studs, kings, jacks and
#: cripples — that is what backing is — but a header and a rough sill fill the wall depth,
#: so a board laid on the stud face lands inside them. A framer stops the board at the king.
_SOLID_CATEGORIES = frozenset({"header", "sill"})


def _station(point, direction, wall_start) -> float:
    """Where a plan point falls along the wall axis, in meters from the start node."""
    return ((point[0] - wall_start[0]) * direction[0]
            + (point[1] - wall_start[1]) * direction[1])


def _opening_breaks(members: list[FramedMember], parent_uid: str, band_bottom: float,
                    band_top: float, direction, wall_start,
                    openings: list[WallOpening], sill_datum: float,
                    ) -> list[tuple[float, float]]:
    """The ``(start, end)`` stations a band cannot cross, sorted.

    Derived from the opening framing this wall has **already emitted**, not from the rough
    openings themselves, and that is the whole point: a rough opening's head is not the top
    of its framing. A band at 94" clears a 7'-0" door's head by ten inches and lands square
    in the 2x10 header above it, which is what ``structural.member_interference`` reported
    the first time this ran. Reading the members means the break follows whatever header the
    solver actually chose, at whatever depth, with no second table to keep in step.

    Two kinds of break, and a band needs both. The **void** of a rough opening is one: a
    board across the glass is a board spanning nothing. The **framing above and below** that
    void is the other, and it is the one that is easy to miss.

    Only openings the band runs *through*. A band at 34" is not interrupted by a window
    whose sill is at 42" — it passes under it, which is where a framer wants it to keep going.
    """
    breaks: list[tuple[float, float]] = []
    for opening in openings:
        sill = sill_datum + opening.sill_m
        if sill + opening.height_m <= band_bottom + _EPSILON or sill >= band_top - _EPSILON:
            continue
        half = opening.width_m / 2.0
        breaks.append((opening.center_m - half, opening.center_m + half))
    for member in members:
        if member.parent_uid != parent_uid or member.category not in _SOLID_CATEGORIES:
            continue
        if member.z1_m <= band_bottom + _EPSILON or member.z0_m >= band_top - _EPSILON:
            continue
        low = _station(member.p0, direction, wall_start)
        high = _station(member.p1, direction, wall_start)
        breaks.append((min(low, high), max(low, high)))
    return sorted(breaks)


def _stud_breaks(members: list[FramedMember], parent_uid: str, band_bottom: float,
                 band_top: float, direction, wall_start, face_low: float,
                 face_high: float) -> list[tuple[float, float]]:
    """Stations of every vertical the band's board would pass through, so it is cut there.

    Read off the emitted footprints, so a staggered wall cuts only at the studs on the
    band's own face, and a king, jack, cripple, tee pack or carrier stud cuts like a stud.
    """
    normal = (-direction[1], direction[0])
    breaks: list[tuple[float, float]] = []
    for member in members:
        if member.parent_uid != parent_uid or member.category == "blocking":
            continue
        if abs(member.p0[0] - member.p1[0]) + abs(member.p0[1] - member.p1[1]) > _EPSILON:
            continue  # horizontal: a header or sill is ``_opening_breaks``' business
        ring, z_low, z_high = member_footprint(member)
        if z_high <= band_bottom + _EPSILON or z_low >= band_top - _EPSILON:
            continue
        across = [(x - wall_start[0]) * normal[0] + (y - wall_start[1]) * normal[1]
                  for x, y in ring]
        if max(across) <= face_low + _EPSILON or min(across) >= face_high - _EPSILON:
            continue
        along = [_station(point, direction, wall_start) for point in ring]
        breaks.append((min(along), max(along)))
    return sorted(breaks)


def _band_across(rw: ResolvedWall, band: BackingBand, direction, wall_start) -> tuple[float, float]:
    """The board's extent across the wall, off its axis."""
    at = _backing_face_axis(rw, band, direction, wall_start)
    centre = ((at[0] - wall_start[0]) * -direction[1] + (at[1] - wall_start[1]) * direction[0])
    half = cross_section(band.profile).width_m / 2
    return centre - half, centre + half


def posts_at_band(rw: ResolvedWall, band: BackingBand, posts: tuple[Post, ...], bottom: float,
                  top: float, direction, wall_start,
                  ) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """``(stops, carries)``: the runs of wall where a post stops this board, and those where
    one takes its nails.

    A post the board would run into stops it, as a stud does. It carries the cut ends only
    where it stands the board's whole height and reaches the middle of its thickness (a
    furred board: the stud face it lies on), so the nails find wood.
    """
    low, high = _band_across(rw, band, direction, wall_start)
    if band.furred:  # it lies on the stud face
        low = high = low if band.face == "left" else high
    middle = (low + high) / 2
    stops, carries = [], []
    for post in posts:
        z0, z1 = post_extent_m(post, rw.frame_base_z_m)
        ring = post_outline(post.position.xy_m, cross_section(post.size))
        across = [(x - wall_start[0]) * -direction[1] + (y - wall_start[1]) * direction[0]
                  for x, y in ring]
        along = [_station(point, direction, wall_start) for point in ring]
        run = min(along), max(along)
        if (not band.furred and z1 > bottom + _EPSILON and z0 < top - _EPSILON
                and max(across) > low + _EPSILON and min(across) < high - _EPSILON):
            stops.append(run)
        if (z0 <= bottom + _EPSILON and z1 >= top - _EPSILON
                and min(across) - _FLUSH_M <= middle <= max(across) + _FLUSH_M):
            carries.append(run)
    return stops, carries


def append_backing_members(members: list[FramedMember], rw: ResolvedWall,
                           bands: list[BackingBand], direction, wall_start,
                           sill_datum: float, axis_len: float, top_at,
                           openings: list[WallOpening],
                           posts: tuple[Post, ...] = ()) -> None:
    """Emit one member per surviving run of each band on this wall.

    Three things clip a band, and each of them is a real carpentry limit rather than a
    tidiness rule:

    * **The wall's ends.** A run authored past them is trimmed, not extended.
    * **An opening it passes through.** Split, never bridged — a band across a window is a
      board the framer cannot install. An opening it passes *under* or *over* does not
      interrupt it.
    * **Every stud it crosses, and every post standing in its way** (``posts_at_band``; not a
      furred nailer, which runs over them). Blocks fit between studs; a flush run through
      them is a dado.
    * **A raking stud top.** ``top_at`` is the same callable the corner, opening, tee and
      blocking framing already take. Under a ``ToRoof`` top the studs rake, and a band
      authored at 6'-0" on a wall that is 4'-0" tall at its low end has nothing to fasten
      to there. Without this the board flies out through the roof, silently — the failure
      ``framing/backing.py`` records at catlin's ``W-A-SN``.
    """
    if not bands or axis_len <= _MIN_RUN_M:
        return
    for index, band in enumerate(sorted(bands, key=lambda b: (b.elevation_m, b.tag))):
        bottom = sill_datum + band.elevation_m
        top = bottom + band.height_m
        start = max(0.0, band.start_m if band.start_m is not None else 0.0)
        end = axis_len if band.length_m is None else min(axis_len, start + band.length_m)
        if end - start <= _MIN_RUN_M:
            continue
        band_start = _backing_face_axis(rw, band, direction, wall_start)
        breaks = _opening_breaks(members, rw.uid, bottom, top, direction, wall_start,
                                 openings, sill_datum)
        if not band.furred:
            breaks = sorted(breaks + _stud_breaks(members, rw.uid, bottom, top, direction,
                                                  wall_start,
                                                  *_band_across(rw, band, direction, wall_start))
                            + posts_at_band(rw, band, posts, bottom, top, direction,
                                            wall_start)[0])
        for ordinal, (s0, s1) in enumerate(subtract(start, end, breaks, _MIN_RUN_M)):
            # The conservative end of a raking run: if the LOWER of the two stud tops cannot
            # reach the band's top, the run has bays with nothing behind it.
            if min(top_at(s0), top_at(s1)) < top - _EPSILON:
                continue
            a = add(band_start, scale(direction, s0))
            b = add(band_start, scale(direction, s1))
            members.append(FramedMember(
                rw.uid, f"backing-{index}-{ordinal:03d}", "blocking", band.profile,
                a, b, bottom, top, s1 - s0, material=band.material_ref,
            ))


def _backing_face_axis(rw: ResolvedWall, band: BackingBand, direction,
                       wall_start) -> tuple[float, float]:
    """Put a band on the selected stud face, rather than in the cavity's centre."""
    structure = next((layer for layer in rw.layers
                      if layer.function == LayerFunction.STRUCTURE.value
                      and not layer.is_cavity and layer.polygon), None)
    if structure is None or band.face not in {"left", "right"}:
        return wall_start
    normal = (-direction[1], direction[0])
    projections = [(point[0] - wall_start[0]) * normal[0]
                   + (point[1] - wall_start[1]) * normal[1] for point in structure.polygon]
    half_thickness = cross_section(band.profile).width_m / 2
    # Let in flush with the stud face, or furred out past it.
    inward = -half_thickness if not band.furred else half_thickness
    offset = (max(projections) + inward if band.face == "left"
              else min(projections) - inward)
    offset += band.face_offset_m * (1 if band.face == "left" else -1)
    return add(wall_start, scale(normal, offset))


def band_face_height_m(profile: str) -> float:
    """The band's face dimension — how tall the board reads on the wall.

    Authored ``height`` is what the coverage check grades, and this is what the section
    string says the board actually is. They should agree; ``advisory.wall_backing_ref``
    reports it when they do not, because a "0.75x12.0" band authored 4" tall is one of
    the two numbers being wrong and the engine cannot tell which.
    """
    return cross_section(profile).depth_m
