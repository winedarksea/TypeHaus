"""A wall's studs and plates, and a floor's member lines, read off the resolved framing.

Kept as sorted stations per line, so ``members.Penetrations`` finds an edge's crossings with
a bisect. Built once per routing space."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from typehaus.routing.corridors import is_skew
from typehaus.routing.floor_bars import floor_bars

_STUD_CATEGORIES = ("stud", "king", "jack", "cripple")
_PLATE_CATEGORIES = ("plate", "sill")
#: Bucket width for the perpendicular lookup: the 1/16" grid the repo authors on, x 16.
_BUCKET_M = 0.0254
_SOLID_EDGE = ("trimmer", "sister_joist", "header")


@dataclass
class _Wall:
    tag: str
    axis: str  # the wall runs along this axis
    bearing: bool
    z0: float
    z1: float
    perp: tuple[float, float]  # the stud plane across the wall
    along: tuple[float, float]
    stations: list[float] = field(default_factory=list)
    studs: list[tuple[float, float, float, float, str, float]] = field(default_factory=list)
    plates: list[tuple[float, float, str, float]] = field(default_factory=list)  # z0 z1 prof w
    over: float = float("-inf")  #: top of a rake plate or truss block standing on the plates


@dataclass
class _Floor:
    tag: str
    across: str  # an edge along this axis crosses the member lines
    kind: str    # "open_web" | "i_joist" | "solid_sawn"
    window: tuple[float, float]
    stations: list[float] = field(default_factory=list)
    joists: list[tuple[float, float, float, float, str]] = field(default_factory=list)
    #: Trimmers, sisters, headers of ANY profile (an LVL edge) as ``(x0, y0, x1, y1, z0, z1)``.
    blocks: list[tuple[float, float, float, float, float, float]] = field(default_factory=list)
    parts: list[Any] = field(default_factory=list)  #: the FramedMember of each joist line
    bars: Any = None  #: ``floor_bars.FloorBars``: strongbacks, blocking, ledgers across the joists
    #: Per joist line, its D web pockets another run passes, and who (``holes.taken_pockets``).
    pockets: list[dict[str, str]] = field(default_factory=list)
    source: Any = None  #: the resolved floor, for a per-search ``taken_pockets``
    half_widths: list[float] = field(default_factory=list)  #: per joist line, as the next two
    faces: list[Any] = field(default_factory=list)  #: ``holes.support_faces``, I-joists only
    holes: list[list[Any]] = field(default_factory=list)  #: holes already through each line
    profile: str = ""  #: the field joist's
    chart: Any = None  #: the maker's I-joist hole chart, None if unpublished
    #: Lowest and highest z of anything above.
    span: tuple[float, float] = (float("-inf"), float("inf"))

    def misses(self, low: float, high: float) -> bool:
        """Whether a run whose outside spans ``low``..``high`` passes this floor by."""
        return high < self.span[0] - _BUCKET_M or low > self.span[1] + _BUCKET_M


def _wall(wall: Any, bearing: bool) -> _Wall | None:
    from typehaus.resolve.framing.profiles import cross_section

    if len(wall.axis) < 2 or not wall.members:
        return None
    (ax, ay), (bx, by) = wall.axis[0], wall.axis[-1]
    if is_skew(wall):
        return None  # disclosed by ``corridors.skew_wall_notice``
    axis = "x" if abs(bx - ax) >= abs(by - ay) else "y"
    structure = next((ly for ly in wall.layers if ly.function == "structure"), None)
    if structure is None or len(structure.polygon) < 3:
        return None
    across = [p[1] if axis == "x" else p[0] for p in structure.polygon]
    along = sorted((ax, bx) if axis == "x" else (ay, by))
    base = getattr(wall, "frame_base_z_m", None) or wall.z0_m
    out = _Wall(tag=wall.tag, axis=axis, bearing=bearing, z0=base, z1=wall.z1_m,
                perp=(min(across), max(across)), along=(along[0], along[1]))
    studs = []
    for member in wall.members:
        section = cross_section(member.profile)
        if section is None or member.z0_m is None:
            continue
        top = member.z1_m if member.z1_m is not None else wall.z1_m
        if member.category in _STUD_CATEGORIES and member.p0 == member.p1:
            at = member.p0[0] if axis == "x" else member.p0[1]
            centre = member.p0[1] if axis == "x" else member.p0[0]
            studs.append((at, centre, max(section.depth_m, section.width_m) / 2.0, top,
                          member.profile, member.z0_m))
        elif member.category in ("raked_plate", "truss_block"):
            out.over = max(out.over, top)
        elif member.category in _PLATE_CATEGORIES and member.p0 != member.p1:
            out.plates.append((member.z0_m, top, member.profile,
                               max(section.depth_m, section.width_m)))
    studs.sort()
    out.studs = studs
    out.stations = [s[0] for s in studs]
    return out


def _floor(floor: Any, library: Any = None, model: Any = None,
           lines: Any = None) -> _Floor | None:
    from typehaus.resolve.mep_crossings import (
        floor_supports,
        is_member_line,
        member_window,
        support_faces,
    )
    from typehaus.resolve.mep_hole_chart import joist_hole_chart
    from typehaus.routing.holes import hole_index, taken_pockets

    window = member_window(floor)
    if window is None:
        return None
    along_x = floor.direction == "x"
    joists = []
    for member in floor.members:
        if member.z0_m is None or not is_member_line(member):
            continue
        p0 = member.p0[1] if along_x else member.p0[0]
        p1 = member.p1[1] if along_x else member.p1[0]
        if abs(p1 - p0) > 1e-6:
            continue
        extent = sorted((member.p0[0], member.p1[0]) if along_x
                        else (member.p0[1], member.p1[1]))
        top = getattr(member, "z1_m", None) or floor.deck_z0_m
        joists.append((p0, extent[0], extent[1], member.z0_m, top, member.profile, member))
    joists.sort(key=lambda j: j[:5])
    out = _Floor(tag=floor.tag, across="y" if along_x else "x", kind=window.kind,
                 window=(window.z0_m, window.z1_m), source=floor)
    out.joists = [j[:5] for j in joists]
    for member in floor.members:
        if member.z0_m is None or member.category not in _SOLID_EDGE or is_member_line(member):
            continue
        hw = _half_width(member.profile)
        top = getattr(member, "z1_m", None) or floor.deck_z0_m
        (ax, ay), (bx, by) = member.p0, member.p1
        out.blocks.append((min(ax, bx) - hw, min(ay, by) - hw, max(ax, bx) + hw,
                           max(ay, by) + hw, member.z0_m, top))
    out.half_widths = [_half_width(j[5]) for j in joists]
    out.stations = [j[0] for j in joists]
    # The field member's profile, not an edge rim's (``JoistSpec.edge_rims``).
    field = [j for j in joists if j[6].category == "joist"] or joists
    out.profile = field[0][5] if field else ""
    out.chart = (joist_hole_chart(library, out.profile)
                 if window.kind == "i_joist" and library is not None else None)
    supports = floor_supports(model, floor) if out.chart is not None and model else ()
    out.faces = [support_faces(floor, j[6], supports) for j in joists if out.chart is not None]
    keys = [j[6].child_key for j in joists]
    out.holes = (hole_index(lines)(floor, keys)
                 if out.chart is not None and lines is not None else [[] for _ in joists])
    out.parts = [j[6] for j in joists]
    out.bars = floor_bars(floor)
    spans = [(j[3], j[4]) for j in out.joists] + [(b[4], b[5]) for b in out.blocks] + [
        (b.z0, b.z1) for b in (out.bars.bars if out.bars else ())]
    if spans:
        out.span = (min(low for low, _ in spans), max(high for _, high in spans))
    webbed = lines is not None and any(j[6].web is not None for j in joists)
    out.pockets = taken_pockets(lines, floor, out.parts) if webbed else []
    return out


def _half_width(profile: str) -> float:
    from typehaus.resolve.framing.profiles import cross_section

    section = cross_section(profile)
    return 0.0 if section is None else min(section.width_m, section.depth_m) / 2.0
