"""R308.4.3: large panes low over a walking surface.

Four conditions, all on ONE pane and ONE walking surface: exposed area over 9 sf, bottom
edge under 18" and top edge over 36" above that surface, and the surface within 36"
horizontally of the glass, indoors or out. Each surface is read at its own finished height,
so a raised deck outside counts and the ground far below does not.
"""

from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import dataclass

from typehaus.checks.code.residential._common import floor_offset_m
from typehaus.checks.code.residential.fall_protection import is_wall_cap
from typehaus.quantities import inch
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_door_products import finish_faces
from typehaus.resolve.geometry_ir import GPrism
from typehaus.resolve.solid_categories import in_slab_family
from typehaus.resolve.walking_surface import surfaces_at, underfoot

CLAUSE = "R308.4.3"
#: Exception 2, offered in the FAIL message and never credited from a drawn rail.
RAIL_ALTERNATIVE = ('a rail 34" to 38" above the walking surface, at least 1 1/2" tall in section, '
                    "that takes 50 lb/ft without touching the glass")

_MIN_AREA_SF = 9.0
_MAX_BOTTOM_M = inch(18).meters
_MIN_TOP_M = inch(36).meters
_REACH_M = inch(36).meters
_SAMPLE_M = inch(6).meters
#: The deepest covering (tile on a mud bed) an unstated finish depth could hide.
_MAX_FINISH_M = inch(3).meters
_SF_PER_M2 = 10.7639
_EPS_M = 1e-6


@dataclass(frozen=True)
class Pane:
    """One lite: its plan centre, exposed width, and bottom and top edges (project frame)."""

    centre: tuple[float, float]
    width_m: float
    z0_m: float
    z1_m: float

    @property
    def area_sf(self) -> float:
        return self.width_m * (self.z1_m - self.z0_m) * _SF_PER_M2


def large_pane_hazard(ctx, wall, opening) -> tuple[str | None, str | None]:
    """``(why, doubt)``: why a pane is hazardous, or what stops the check deciding."""
    doubt = None
    for pane in _panes(wall, opening):
        if pane.area_sf <= _MIN_AREA_SF + _EPS_M:
            continue
        for tag, top_m, finish_m in _walking_surfaces(ctx, wall, opening, pane):
            # Hazardous for any finish depth strictly between these two.
            low = pane.z0_m - top_m - _MAX_BOTTOM_M + _EPS_M
            high = pane.z1_m - top_m - _MIN_TOP_M - _EPS_M
            least, most = (0.0, _MAX_FINISH_M) if finish_m is None else (finish_m, finish_m)
            if low < least and high > most:
                bottom_in = (pane.z0_m - top_m - least) / 0.0254
                return (f'{pane.area_sf:.1f} sf pane, bottom edge {bottom_in:.0f}" above '
                        f'{tag}, a walking surface within 36"'), None
            if low < most and high > least:
                doubt = (f"the floor finish on {tag} states no depth, and that depth decides "
                         f"whether its {pane.area_sf:.1f} sf pane is hazardous")
    return None, doubt


def _panes(wall, opening) -> list[Pane]:
    """The drawn lites where the type states its frame face; otherwise the rough opening split
    by lites, which is larger and so conservative (an unstated frame is drawn at a guess)."""
    from typehaus.resolve.geometry_openings import opening_parts

    if getattr(opening, "frame_face_width_m", None):
        drawn = [
            Pane((sum(p[0] for p in s.ring) / len(s.ring), sum(p[1] for p in s.ring) / len(s.ring)),
                 math.dist(s.ring[1], s.ring[2]), s.z0_m, s.z1_m)
            for part in opening_parts(wall, opening, None) if part.key == "glass"
            for s in part.solids if isinstance(s, GPrism) and len(s.ring) == 4]
        if drawn:
            return drawn
    centre, (_origin, (ux, uy), _normal, _length) = opening_center(wall, opening), wall_frame(wall)
    if centre is None:
        return []
    lites = max(1, getattr(opening, "lites", 1))
    width = opening.width_m / lites
    z0 = wall.base_ref_z_m + opening.sill_m
    offsets = [(index - (lites - 1) / 2.0) * width for index in range(lites)]
    return [Pane((centre[0] + ux * at, centre[1] + uy * at), width, z0, z0 + opening.height_m)
            for at in offsets]


def _walking_surfaces(ctx, wall, opening, pane) -> Iterator[tuple[str, float, float | None]]:
    """``(tag, structural top, finish depth)`` of each surface within reach of the pane."""
    model = ctx.model
    floors = getattr(model, "floors", ())
    slabs = [s for s in getattr(model, "solids", ()) if in_slab_family(s.category)]
    caps = {s.tag for s in slabs if is_wall_cap(s)}
    slabs = [s for s in slabs if s.tag not in caps]
    if wall.storey not in {item.storey for item in (*floors, *slabs)}:
        # A storey with no floor drawn is unfinished, not a void: assume its floor is there.
        yield f"the {wall.storey} floor", wall.base_ref_z_m - floor_offset_m(ctx, wall), 0.0
    if not floors and not slabs:
        return
    seen = set()
    for point in _sample_points(wall, opening, pane):
        for surface in underfoot(surfaces_at(model, point)):
            finish_m = None if surface.finish_in is None else surface.finish_in * 0.0254
            found = (surface.deck_tag, round(surface.deck_top_m, 6), finish_m)
            if found not in seen and surface.deck_tag not in caps:
                seen.add(found)
                yield found


def _sample_points(wall, opening, pane) -> Iterator[tuple[float, float]]:
    """A grid over everywhere within 36" of the glass in plan, less the wall's own body."""
    axis_point = opening_center(wall, opening)
    if axis_point is None:
        return
    _origin, (ux, uy), (nx, ny), _length = wall_frame(wall)
    faces = finish_faces(wall) or (-wall.thickness_m / 2.0, wall.thickness_m / 2.0)
    glass_n = (pane.centre[0] - axis_point[0]) * nx + (pane.centre[1] - axis_point[1]) * ny
    half = pane.width_m / 2.0
    reach = _REACH_M - _EPS_M
    for along in _steps(half + reach):
        past = max(0.0, abs(along) - half)
        for out in _steps(math.sqrt(max(0.0, reach ** 2 - past ** 2))):
            if min(faces) <= glass_n + out <= max(faces):
                continue
            yield (pane.centre[0] + ux * along + nx * out, pane.centre[1] + uy * along + ny * out)


def _steps(limit: float) -> list[float]:
    """Even steps over ``[-limit, limit]``, both ends included."""
    count = max(1, math.ceil(2.0 * limit / _SAMPLE_M))
    return [-limit + 2.0 * limit * index / count for index in range(count + 1)]
