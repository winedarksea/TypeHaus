"""How far a derived detail's window reaches, and where along its wall an eave is cut."""

from __future__ import annotations

from typehaus.resolve.geometry_members import member_solid
from typehaus.resolve.geometry_slice import CutPlane, ring_intervals, slice_solid
from typehaus.resolve.ice_barrier import ice_barrier_run
from typehaus.resolve.roof_geometry import roof_height_at

# Per junction kind: how far the crop reaches (metres) below/above the junction plane, and
# beyond the wall's inboard/outboard faces. A detail is a close-up — the window has to hold
# the junction and the things drawn around it (footing, drain and grade below a foundation;
# the overhang and gutter outboard of an eave) and nothing else, or it reads as a sliver
# floating in white space.
CROP_WINDOWS = {
    #                     below,  above,  inboard, outboard
    # wall_roof reaches further above the junction (the plate top) since eave_z_m became
    # the deck plane: the rafter rises ~0.27 m above the plate before the roof stack starts.
    "wall_roof":         (0.75,   0.75,   0.30,    0.35),
    "wall_foundation":   (1.30,   0.90,   0.55,    0.90),
    "wall_slab":         (1.00,   0.70,   0.55,    0.70),
    "storey_stack":      (0.55,   0.55,   0.25,    0.25),
    "stack_width_change": (0.50,  0.50,   0.25,    0.25),
    "assembly_change":   (0.50,   0.50,   0.30,    0.30),
    # opening_perimeter measures below from the *sill* and above from the *head* (the crop
    # holds the whole opening); the u margins clear the frame's interior/exterior returns.
    "opening_perimeter": (0.45,   0.45,   0.25,    0.25),
    # roof_ridge has no wall faces: the u margins measure symmetrically off the ridge line,
    # wide enough to hold the beam, its hangers and the first stretch of rafter each side.
    "roof_ridge":        (0.90,   0.45,   0.75,    0.75),
}
DEFAULT_WINDOW = (0.50, 0.50, 0.25, 0.25)


def wall_u_extent(wall, direction: str, station: float,
                   fallback_center: float) -> tuple[float, float]:
    """The wall's inboard/outboard face positions in section coordinates."""
    plane = CutPlane(axis=direction, station_m=station)
    bounds: list[float] = []
    for layer in wall.layers:
        for (u0, u1) in ring_intervals(layer.polygon, plane):
            bounds.extend((u0, u1))
    if not bounds:
        half = wall.thickness_m / 2.0
        return fallback_center - half, fallback_center + half
    return min(bounds), max(bounds)


def junction_z(model, cond, wall, direction: str | None = None,
                station: float | None = None) -> float:
    """The elevation the detail is *about* — what the crop's below/above measure from.

    For the stacked kinds that is the *shared* plane between the two elements, i.e. the top
    of the lower one. Using the host wall's own base instead put the foundation detail a
    storey below its own junction, showing the footing and nothing of the wall it carries.
    An opening's plane is its own mid-height (the crop then reaches past sill and head);
    a ridge's is the ridge elevation itself, wall or no wall.
    """
    from typehaus.emit.draw.detail_components.geometry import condition_opening

    kind = cond.kind.value
    if kind == "roof_ridge":
        roof = next((r for r in model.roofs if r.tag in cond.element_tags), None)
        if roof is not None:
            return roof.ridge_z_m
    if kind == "opening_perimeter" and wall is not None:
        opening = condition_opening(model, cond)
        if opening is not None:
            return wall.base_ref_z_m + opening.sill_m + opening.height_m / 2.0
    top = wall.top_z1_m if wall.top_z1_m is not None else wall.z1_m
    if kind == "wall_roof":
        # A raked (gable) top is read AT the cut, not at the wall's end (A-592 was blank).
        return top_at(wall, direction, station) if station is not None else top
    if kind in ("wall_foundation", "storey_stack", "stack_width_change", "assembly_change"):
        walls = [w for w in (model.wall(tag) for tag in cond.element_tags) if w is not None]
        if len(walls) >= 2:
            lower = min(walls, key=lambda w: w.z0_m)
            return lower.z1_m
        return top
    if kind == "wall_slab":
        return wall.z0_m
    return (wall.z0_m + top) / 2.0


def top_at(wall, direction: str | None, station: float) -> float:
    top = wall.top_z1_m if wall.top_z1_m is not None else wall.z1_m
    if wall.top_z0_m is None or wall.top_z1_m is None or direction is None:
        return top
    i = 0 if direction == "y" else 1  # a "y" cut is a plane at x = station
    (a, b) = wall.axis
    span = b[i] - a[i]
    if abs(span) < 1e-9:
        return top
    t = min(1.0, max(0.0, (station - a[i]) / span))
    return wall.top_z0_m + (wall.top_z1_m - wall.top_z0_m) * t


_TRIM_CATEGORIES = frozenset({"fascia", "soffit", "gutter", "drip_edge", "corner_trim"})
_TRIM_NEAR_M = 1.0
TRIM_MARGIN_M = 0.08


def barrier_top(model, cond, direction: str, station: float, u_lo: float,
                u_hi: float) -> float | None:
    """The roof's height at the higher end of an ice barrier the window reaches to."""
    found = []
    for roof in model.roofs:
        if roof.tag not in cond.element_tags:
            continue
        for sign, face in ((1.0, u_hi), (-1.0, u_lo)):
            run = ice_barrier_run(model, roof, 0 if direction == "x" else 1, sign)
            if run is not None and abs(run[1] - face) < _TRIM_NEAR_M:
                u = run[2] - sign * TRIM_MARGIN_M
                found.append(roof_height_at(roof, (station, u) if direction == "y"
                                            else (u, station)))
    return max(found, default=None)


def trim_reach(model, cond, direction: str, station: float, u_lo: float,
               u_hi: float) -> tuple[float, float]:
    """The u extent of the condition's roof trim cut at ``station`` within 1 m of the wall.

    Roof members in ``_TRIM_CATEGORIES`` and the resolved cladding trim the condition's
    elements own (host_ref) both count: a wall-top closure or eave piece reaches out past
    the cladding just as a fascia does.
    """
    plane = CutPlane(axis=direction, station_m=station)
    us = [u_lo, u_hi]

    def _take(solid_like) -> None:
        for profile in slice_solid(solid_like, plane):
            us.extend(u for u, _z in profile.outline
                      if u_lo - _TRIM_NEAR_M <= u <= u_hi + _TRIM_NEAR_M)

    for roof in model.roofs:
        if roof.tag not in cond.element_tags:
            continue
        for member in roof.members:
            if member.category not in _TRIM_CATEGORIES:
                continue
            solid = member_solid(member)
            if solid is not None:
                _take(solid)
        across = 0 if direction == "x" else 1
        for sign, face in ((1.0, u_hi), (-1.0, u_lo)):   # and the ice barrier's upper end
            run = ice_barrier_run(model, roof, across, sign)
            if run is not None and abs(run[1] - face) < _TRIM_NEAR_M:
                us.append(run[2])
    for solid in model.solids:
        if (solid.category == "cladding_trim" and solid.body_mesh is not None
                and solid.host_ref in cond.element_tags):
            _take(solid.body_mesh)
    return min(us), max(us)


# How far an eave cut may slide to reach a clear pan middle: a 16" pan module against 24"
# rafters puts every third middle on a rafter, so the nearest clear one can be ~1'-4" away.
_PAN_SLIDE_M = 0.45
# Clearance a mid-pan station keeps from a rafter's face, so the cut shows the eave block.
_RAFTER_CLEAR_M = 0.0254


def mid_pan_station(model, cond, direction: str, station: float, u_lo: float,
                     u_hi: float) -> float:
    """``station`` slid to the middle of the nearest standing-seam pan at this eave.

    A cut on a seam draws the seam stub's fold and none of the pan hem; mid-pan is where the
    hem, the eave lip and the lap order read. A middle that lands on a rafter is skipped: the
    cut would run down the rafter and lose the eave block. A roof with no pan ends keeps its
    station.
    """
    from typehaus.emit.draw.section_sheet_metal import PAN_END_CONNECTION
    from typehaus.resolve.framing.profiles import cross_section

    along, across = (1, 0) if direction == "x" else (0, 1)
    roofs = [roof for roof in model.roofs if roof.tag in cond.element_tags]
    middles = [(member.p0[along] + member.p1[along]) / 2.0
               for roof in roofs for member in roof.members
               if member.connection == PAN_END_CONNECTION
               and u_lo - _TRIM_NEAR_M <= member.p0[across] <= u_hi + _TRIM_NEAR_M]
    rafters = [(member.p0[along], cross_section(member.profile).width_m / 2.0)
               for roof in roofs for member in roof.members
               if member.category == "rafter" and abs(member.p0[along] - member.p1[along]) < 1e-6]

    def clear(mid: float) -> bool:
        return all(abs(mid - at) > half + _RAFTER_CLEAR_M for at, half in rafters)

    for mid in sorted(middles, key=lambda mid: abs(mid - station)):
        if abs(mid - station) > _PAN_SLIDE_M:
            break
        if clear(mid):
            return mid
    return station
