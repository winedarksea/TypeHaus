"""Where each girt block's one screw is driven (``FramedMember.screw``).

The screw runs through girt, block and sheathing into framing. A block need not stand square
over its stick, so the screw, not the block's centre, takes the stick's centreline:

1. it moves inside the block, never nearer its edge than the screw's 4D
   (``FramingSpec.standoff_fastener_thread_diameter_in``);
2. that is along the girt onto a stud, or up or down into a rough sill or a head;
3. where no wood is in that reach a field block slides, as far as its girt and the sheathing
   run, clear of openings, other blocks and the walls next to it.

4. a block with nothing in reach gives way to blocks on the nearest wood
   (``girt_piece_supports``), which also holds every piece of girt near both its ends.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, replace
from functools import cached_property

from shapely.geometry import Polygon

from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.furring import STRAPPING_CATEGORY
from typehaus.resolve.framing.girt_sill_course import seated_sill_beams, sill_block_screws
from typehaus.resolve.framing.girt_support_spacing import screw_reach
from typehaus.resolve.framing.openings import framed_around
from typehaus.resolve.framing.profiles import cross_section, plan_cross_section_m
from typehaus.resolve.framing.truss_common import BLOCK_CATEGORY, JAMB_PREFIX, LADDER_CATEGORY
from typehaus.resolve.framing.truss_girts import (
    OUTER,
    block_module,
    girt_block_tier,
    truss_girt_bands,
)
from typehaus.resolve.model import FramedMember, ResolvedModel, ResolvedWall
from typehaus.resolve.sheet_layout_backing import Frame, backing_rects, face_frame
from typehaus.resolve.sheet_layout_runs import direction

_TOL_M = 1e-6
_TOUCH_M = 0.125 * M_PER_IN
_SEAM_M = M_PER_IN / 16.0
_BUCKET_M = 0.5  #: station grid ``GirtWall.near`` memoises on


@dataclass(frozen=True)
class Wood:
    """Wood on a wall face: a run of the wall, and its height at the run's start."""

    s0: float
    s1: float
    z0: float
    z1: float
    slope: float = 0.0
    stock: str = ""      #: a floor member's profile; empty for everything else
    seated: bool = False  #: a door's sill beam: its two seats carry it, and it stands proud
    board: tuple = ()    #: a girt's ``FramedMember.board``: the wood is then all of that board

    def height(self, s: float) -> float:
        """The underside at ``s``."""
        return self.z0 + self._rise(s)

    def _rise(self, s: float) -> float:
        return self.slope * (min(max(s, self.s0), self.s1) - self.s0)

    def laps(self, s: float, half: float, z0: float, z1: float) -> bool:
        """Whether this wood is behind any part of the block."""
        if not (self.s0 < s + half - _TOL_M and s - half < self.s1 - _TOL_M):
            return False
        rise = self._rise(s)
        return self.z0 + rise < z1 - _TOL_M and z0 < self.z1 + rise - _TOL_M

    def across(self, s: float, z: float) -> tuple[float, float] | None:
        """The stations this wood covers at ``z``, read at ``s``; None if it is not there."""
        rise = self._rise(s)
        if self.z0 + rise - _TOL_M <= z <= self.z1 + rise + _TOL_M:
            return self.s0, self.s1
        return None

    def edge(self, s: float, z: float) -> float:
        """From ``(s, z)`` to the nearest edge of this piece; negative outside it."""
        rise = self._rise(s)
        return min(s - self.s0, self.s1 - s, z - self.z0 - rise, self.z1 + rise - z)


def screw_in_wood(wood: Iterable[Wood], s: float, z: float, radius: float) -> bool:
    """Whether the whole shank at ``(s, z)`` is in wood. Members that abut (a jack and its
    king) are one piece to it."""
    wood = tuple(wood)
    if any(w.edge(s, z) >= radius - _TOL_M for w in wood):
        return True
    return all(any(lo + radius - _TOL_M <= s <= hi - radius + _TOL_M
                   for lo, hi in _merged(wood, s, z + dz)) for dz in (-radius, radius))


def _merged(wood: Iterable[Wood], s: float, z: float) -> list[list[float]]:
    merged: list[list[float]] = []
    for lo, hi in sorted(span for w in wood if (span := w.across(s, z)) is not None):
        if merged and lo <= merged[-1][1] + _SEAM_M:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged


# --- reading the wall ----------------------------------------------------------------


@dataclass(frozen=True)
class GirtWall:
    """One girt wall read for its screws: what is behind the sheathing, what is in front."""

    wall: ResolvedWall
    frame: Frame
    run: float
    backing: tuple[Wood, ...]
    girts: tuple[Wood, ...]        #: courses, rakes, jamb posts, head and sill courses
    radius: float                  #: half the screw's shank
    edge: float                    #: the screw's 4D; 0 where its thread diameter is unstated
    one_tier: bool
    module: float = math.inf       #: the block module: every other stud on a one-tier wall

    @cached_property
    def _buckets(self) -> dict[tuple[int, int], tuple[Wood, ...]]:
        return {}

    def near(self, lo: float, hi: float) -> tuple[Wood, ...]:
        """At least every ``backing`` piece reaching ``lo..hi``, in ``backing``'s order. A face
        holds hundreds of pieces and a screw reaches two or three."""
        key = (math.floor(max(lo, -1e6) / _BUCKET_M), math.floor(min(hi, 1e6) / _BUCKET_M))
        found = self._buckets.get(key)
        if found is None:
            a, b = key[0] * _BUCKET_M, (key[1] + 1) * _BUCKET_M
            found = self._buckets[key] = tuple(
                w for w in self.backing if w.s1 >= a and w.s0 <= b)
        return found

    def station(self, block: FramedMember) -> float:
        return (self.frame.station(block.p0) + self.frame.station(block.p1)) / 2.0

    def screw_at(self, block: FramedMember) -> tuple[float, float]:
        """``(station, z)`` of the resolved screw; the block's centre where none is stated."""
        if block.screw is None:
            return self.station(block), (block.z0_m + block.z1_m) / 2.0
        return self.frame.station(block.screw[:2]), block.screw[2]

    def on_framing(self, block: FramedMember) -> bool:
        """Whether this block bears on the sheathing: a two-tier wall's outer block is
        screwed to the inner girt instead."""
        return self.one_tier or girt_block_tier(block.child_key) != OUTER

    def cladding_height(self, block: FramedMember, course: float) -> float:
        """The height of cladding this block's girt carries: half way to the girt above and the
        one below, or its own edge where an opening or the wall's end lies past it."""
        s, half = self.station(block), post_width(block) / 2.0
        z = block.z0_m + half
        # A post beside it is not a course: only girts that run past the block count.
        others = [g.z0 + g._rise(s) + half - z for g in self.girts
                  if g.s1 - g.s0 > 2.0 * half + _TOL_M and g.s0 - half < s < g.s1 + half]
        up = min((d for d in others if d > half), default=math.inf)
        down = min((-d for d in others if d < -half), default=math.inf)
        return sum(d / 2.0 if d <= course + _TOL_M else half for d in (up, down))

    def end_distance(self, block: FramedMember) -> float:
        """From the screw to the nearest cut end of the girt or post it passes through."""
        s, z = self.screw_at(block)
        ends = [(z - g.z0, g.z1 - z) if g.s1 - g.s0 <= post_width(block) + _TOL_M
                else (s - g.s0, g.s1 - s)
                for g in self.girts if g.edge(s, z) >= -_TOL_M]
        return max((min(pair) for pair in ends), default=math.inf)


def post_width(block: FramedMember) -> float:
    return cross_section(block.profile).depth_m


def read_girt_wall(model: ResolvedModel, wall: ResolvedWall) -> GirtWall | None:
    """``wall`` read for its girt screws, or None where no sheathing face or plate is."""
    bands = truss_girt_bands(model.plan, wall.assembly)
    frame = _frame_of(wall)
    if bands is None or frame is None or not any(m.category == "plate" for m in wall.members):
        return None
    run = frame.station(wall.axis[-1])
    raked = [m for m in wall.members if m.category == "raked_plate"]
    keys = {m.child_key for m in raked}  # read at the screw's own station, not in steps
    floors = {f"{f.tag}:{m.child_key}": m.profile for f in model.floors for m in f.members}
    backing = [Wood(r.s0, r.s1, r.z0, r.z1, stock=floors.get(r.key, ""))
               for r in backing_rects(model, wall, frame, wall.z0_m, wall.z1_m, 0.0, run)
               if r.key not in keys]
    backing += _posts(model, frame)
    backing += _sloped(frame, [*raked, *(m for roof in model.roofs for m in roof.members)])
    spec = bands[1].framing
    shank = getattr(spec, "standoff_fastener_diameter_in", None) or 0.0
    thread = getattr(spec, "standoff_fastener_thread_diameter_in", None) or 0.0
    return GirtWall(wall, frame, run, tuple(backing), _girts(wall, frame, bands),
                    shank * M_PER_IN / 2.0, 4.0 * thread * M_PER_IN, bands[0] is None,
                    block_module(model.plan, wall.assembly, bands))


def _frame_of(wall: ResolvedWall) -> Frame | None:
    """The sheathing's back face, on the wall's own stations."""
    solid = [layer for layer in wall.layers if not layer.is_cavity]
    at = next((i for i, layer in enumerate(solid) if layer.function == "structure"), None)
    skin = next((layer for layer in solid if layer.function == "sheathing"), None)
    if at is None or skin is None:
        return None
    return face_frame(skin, solid[at], wall.axis[0], direction(wall), through=True)


def _against(frame: Frame, near: float, far: float) -> bool:
    """Whether framing between these offsets stands at the sheathing's back face."""
    return near <= frame.inner + frame.side * _TOUCH_M <= far


def _posts(model: ResolvedModel, frame: Frame) -> list[Wood]:
    out = []
    for solid in model.solids:
        if solid.category != "column":
            continue
        offsets = [frame.offset(p) for p in solid.outline]
        if _against(frame, min(offsets), max(offsets)):
            stations = [frame.station(p) for p in solid.outline]
            out.append(Wood(min(stations), max(stations), solid.z0_m, solid.z1_m))
    return out


def _sloped(frame: Frame, members: Iterable[FramedMember]) -> list[Wood]:
    """Raked plates, end rafters and what stiffens them. An I-joist's web stands clear of the
    sheathing, so only its flanges count."""
    out: list[Wood] = []
    for m in members:
        run = math.dist(m.p0, m.p1)
        section = cross_section(m.profile)
        offsets = frame.offset(m.p0), frame.offset(m.p1)
        half = (m.plan_width_m or plan_cross_section_m(section, m.z1_m - m.z0_m)) / 2.0
        if (run < _TOL_M or abs(offsets[0] - offsets[1]) > _TOL_M
                or not _against(frame, offsets[0] - half, offsets[0] + half)):
            continue
        low = [(m.z0_m, m.z1_m)]
        if section.shape == "i_joist" and section.flange_thickness_m:
            flange = section.flange_thickness_m * (m.z1_m - m.z0_m) / section.depth_m
            low = [(m.z0_m, m.z0_m + flange), (m.z1_m - flange, m.z1_m)]
        out.extend(_along(frame, m, low))
    return out


def _along(frame: Frame, m: FramedMember, heights: Iterable[tuple[float, float]]) -> list[Wood]:
    """A level or raked run as wood on the face."""
    rise = 0.0 if m.z0_end_m is None else m.z0_end_m - m.z0_m
    ends = frame.station(m.p0), frame.station(m.p1)
    back = rise if ends[1] < ends[0] else 0.0
    slope = rise / (ends[1] - ends[0])
    return [Wood(min(ends), max(ends), z0 + back, z1 + back, slope) for z0, z1 in heights]


def _girts(wall: ResolvedWall, frame: Frame, bands) -> tuple[Wood, ...]:
    """The girts and posts of ``wall``; a girt that runs on past it is read whole."""
    from typehaus.resolve.girt_runs import whole_board  # reads this module

    names = tuple(f"strapping-{band.name}-" for band in bands if band is not None)
    beams = seated_sill_beams(wall.members)
    runs = dict.fromkeys(
        replace(wood, board=m.board or (), seated=m.child_key in beams) for part in wall.members
        if (part.category == LADDER_CATEGORY or part.child_key.startswith(names))
        and part.p0 != part.p1
        for m in (whole_board(part),) for wood in _along(frame, m, [(m.z0_m, m.z1_m)]))
    half = [(m, cross_section(m.profile).depth_m / 2.0) for m in wall.members
            if m.category == STRAPPING_CATEGORY and m.child_key.startswith(JAMB_PREFIX)]
    return (*runs, *(Wood(frame.station(m.p0) - h, frame.station(m.p0) + h, m.z0_m, m.z1_m)
                       for m, h in half))


# --- placing the screws --------------------------------------------------------------


def place_girt_screws(model: ResolvedModel) -> None:
    """Join the girts that run through a wall joint, give every single-screw block its screw point
    (sliding a block only where needed), hold every board near its ends, then cut it to stock."""
    from typehaus.resolve.girt_piece_supports import held_along, support_pieces  # read this
    from typehaus.resolve.girt_runs import cut_girts, join_girts

    join_girts(model)
    reads = support_pieces(model, [replace(read, wall=_placed(model, read))
                                   for read in girt_walls(model)])
    placed = {read.wall.tag: read.wall for read in reads}
    model.walls = [placed.get(wall.tag, wall) for wall in model.walls]
    cut_girts(model, reads, lambda board: held_along(reads, board, undriven=True))


def girt_walls(model: ResolvedModel) -> list[GirtWall]:
    """Every girt wall of the model that can be read."""
    found = (read_girt_wall(model, wall) for wall in model.walls
             if truss_girt_bands(model.plan, wall.assembly) is not None)
    return [read for read in found if read is not None]


def _placed(model: ResolvedModel, read: GirtWall) -> ResolvedWall:
    out: dict[int, FramedMember] = {}
    blocks = [(i, m) for i, m in enumerate(read.wall.members) if m.category == BLOCK_CATEGORY]
    for i, block in blocks:
        if sill_block_screws(block) is not None or not read.on_framing(block):
            continue
        s = read.station(block)
        at = find_screw(read, block, s)
        if at is None and "-jamb-" not in block.child_key:
            others = [out.get(j, m) for j, m in blocks if j != i]
            s, at = _slide(model, read, block, s, others) or (s, None)
        if at is None:
            continue
        shift = s - read.station(block)
        d = read.frame.d
        x, y = block.p0[0] + d[0] * shift, block.p0[1] + d[1] * shift
        out[i] = replace(block, p0=(x, y), p1=(x, y),
                         screw=(x + d[0] * (at[0] - s), y + d[1] * (at[0] - s), at[1]))
    return replace(read.wall, members=tuple(
        out.get(i, m) for i, m in enumerate(read.wall.members))) if out else read.wall


def find_screw(read: GirtWall, block: FramedMember, s: float) -> tuple[float, float] | None:
    """``(station, z)`` with the most wood round it, up to 4D, then the least moved from the
    centre of the block standing at ``s``."""
    centre = (block.z0_m + block.z1_m) / 2.0
    reach = screw_reach(post_width(block), read.edge)
    half = post_width(block) / 2.0
    girt = max((g for g in read.girts if g.across(s, centre) is not None),
               key=lambda g: min(g.s1, s + half) - max(g.s0, s - half), default=None)
    slope = girt.slope if girt is not None else 0.0
    low, high = s - reach, s + reach
    if girt is not None:  # as far from the board's own cut end as from the block's edge
        inset = read.edge or read.radius
        low, high = max(low, girt.s0 + inset), min(high, girt.s1 - inset)
    if low > high + _TOL_M:
        return None
    best: tuple[tuple[float, float], tuple[float, float]] | None = None
    for w in read.near(low, high):
        if w.s1 < low or w.s0 > high:  # no screw this block can take reaches it
            continue
        x = _toward(s, w.s0, w.s1, read.edge, low, high)
        rise, along = w._rise(x), slope * (x - s)
        # Held to the block's height and, on a rake, to the nailer's line as well.
        z = _toward(centre, w.z0 + rise, w.z1 + rise, read.edge,
                    centre + max(-reach, along - reach), centre + min(reach, along + reach))
        depth = w.edge(x, z)
        if depth < read.radius - _TOL_M:
            continue
        need = read.edge or read.radius
        rank = (round(min(depth, need), 6), -round(math.hypot(x - s, z - centre), 6))
        if best is None or rank > best[0]:
            best = rank, (x, z)
    return best[1] if best else None


def _toward(at: float, lo: float, hi: float, edge: float, low: float, high: float) -> float:
    """``at`` moved to ``edge`` inside ``lo..hi`` (its middle, if narrower), within
    ``low..high``."""
    a, b = (lo + edge, hi - edge) if hi - lo >= 2.0 * edge else ((lo + hi) / 2.0,) * 2
    return min(max(min(max(at, a), b), low), high)


def _slide(model: ResolvedModel, read: GirtWall, block: FramedMember, s: float,
           others: list[FramedMember]) -> tuple[float, tuple[float, float]] | None:
    """The block moved, at most its own width, to where its screw finds wood."""
    centre, half = (block.z0_m + block.z1_m) / 2.0, post_width(block) / 2.0
    lo, hi = _bounds(read, s, centre)
    found = []
    for w in read.backing:
        if w.across(s, centre) is None:
            continue
        to = min(max(_toward(s, w.s0, w.s1, read.edge, -math.inf, math.inf), lo + half), hi - half)
        if abs(to - s) > 2.0 * half + _TOL_M or hi - lo < 2.0 * half:
            continue
        at = find_screw(read, block, to)
        if (at is None
                or any(abs(read.station(o) - to) < 2.0 * half - _TOL_M
                       and o.z0_m < block.z1_m - _TOL_M and block.z0_m < o.z1_m - _TOL_M
                       for o in others)
                or blocked(model, read, block, to)):
            continue
        depth = min(max(w.edge(*at) for w in read.backing), read.edge or read.radius)
        found.append((round(depth, 6), -round(abs(to - s), 6), to, at))
    return max(found)[2:] if found else None


def _bounds(read: GirtWall, s: float, z: float) -> tuple[float, float]:
    """The stretch both the block's girt and the wall's own sheathing cover."""
    skin = next(layer for layer in read.wall.layers if layer.function == "sheathing")
    stations = [read.frame.station(p) for p in skin.polygon]
    girt = next((g for g in read.girts if g.edge(s, z) > 0), None)
    return ((max(min(stations), girt.s0), min(max(stations), girt.s1)) if girt is not None
            else (min(stations), max(stations)))


def blocked(model: ResolvedModel, read: GirtWall, block: FramedMember, s: float) -> bool:
    """Whether a block at ``s`` stands in an opening of the wall, or in another wall's
    framing, sheathing or girts."""
    half, wall = post_width(block) / 2.0, read.wall
    for o in model.openings:
        if o.host_wall != wall.tag or not framed_around(o, wall, None):
            continue
        sill = wall.base_ref_z_m + o.sill_m
        if (abs(o.center_along_m - s) < half + o.width_m / 2.0 - _TOL_M
                and sill < block.z1_m - _TOL_M and block.z0_m < sill + o.height_m - _TOL_M):
            return True
    d, n, depth = read.frame.d, read.frame.n, cross_section(block.profile).width_m / 2.0
    shift = s - read.station(block)
    x, y = block.p0[0] + d[0] * shift, block.p0[1] + d[1] * shift
    corners = ((-half, -depth), (half, -depth), (half, depth), (-half, depth))
    ring = [(x + a * d[0] + b * n[0], y + a * d[1] + b * n[1]) for a, b in corners]
    shape, box = Polygon(ring), _box(ring)
    return any(shape.intersection(Polygon(layer.polygon)).area > _TOL_M
               for other in model.walls
               if other.tag != wall.tag and other.z0_m < block.z1_m and block.z0_m < other.z1_m
               for layer in other.layers
               if layer.function in ("structure", "sheathing", "furring", "cladding")
               and not layer.is_cavity and len(layer.polygon) >= 3
               and _boxes_meet(box, _box(layer.polygon)))


def _box(ring) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def _boxes_meet(a: tuple[float, ...], b: tuple[float, ...]) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
