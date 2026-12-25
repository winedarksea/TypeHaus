"""Dimensioned window-first custom metal trim sections.

Section coordinates are inches. They describe the installed section before the
sheet is swept along an opening side; the dimensions follow the actual reveal.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite

from typehaus.library.trim.catalog import kit_part, trim_profiles
from typehaus.model.cladding_trim import METAL_PANEL_FINISHES, TrimCondition


def is_window_head(product: str | None, plan=None) -> bool:
    """Whether a trim product is a metal window head a panel end seats in."""
    profile = trim_profiles(plan).get(product or "")
    return profile is not None and profile.opening_part == "head"


@dataclass(frozen=True)
class WindowTrimSection:
    points_in: tuple[tuple[float, float], ...]
    receiver_depth_in: float
    frame_lap_in: float = 0.0


def window_jamb_section(reveal_in: float, jamb_inset_in: float, *,
                        panel_lap_in: float = 1.0,
                        frame_lap_in: float = 1.0) -> WindowTrimSection:
    """Jamb section in (along-wall, outward-depth) coordinates.

    The panel-side leg bears on the rib plane. The return crosses the panel edge;
    the inboard leg crosses the RO-to-frame gap and laps the frame on its mount plane.
    Mirror the along-wall axis for the opposite jamb.
    """
    values = (reveal_in, jamb_inset_in, panel_lap_in, frame_lap_in)
    if any(not isfinite(v) or v <= 0 for v in values):
        raise ValueError("jamb dimensions must be finite and positive")
    return WindowTrimSection(
        ((-panel_lap_in, reveal_in), (0.0, reveal_in), (0.0, 0.0),
         (jamb_inset_in + frame_lap_in, 0.0)),
        receiver_depth_in=reveal_in, frame_lap_in=frame_lap_in,
    )


def window_sill_section(reveal_in: float, sill_rise_in: float, *,
                        upstand_clearance_in: float = 0.0,
                        drip_in: float = 0.5,
                        hem_in: float = 0.25,
                        slope_in_per_ft: float = 0.25) -> WindowTrimSection:
    """Sill section in (outward-depth, height) at the rough sill.

    The pan turn-down laps behind the back upstand, which stands outboard of the frame face
    and so rises to the unit's sill; the cap drains across the panel end and past its rib.
    """
    values = (reveal_in, sill_rise_in, drip_in, hem_in, slope_in_per_ft)
    if any(not isfinite(v) or v <= 0 for v in values):
        raise ValueError("sill dimensions must be finite and positive")
    if not isfinite(upstand_clearance_in) or upstand_clearance_in < 0:
        raise ValueError("upstand clearance must be finite and non-negative")
    if sill_rise_in <= upstand_clearance_in:
        raise ValueError("sill rise must clear the upstand")
    fall = reveal_in * slope_in_per_ft / 12.0
    return WindowTrimSection(
        ((0.0, sill_rise_in - upstand_clearance_in), (0.0, 0.0),
         (reveal_in, -fall), (reveal_in, -fall - drip_in),
         (reveal_in - hem_in, -fall - drip_in)),
        receiver_depth_in=reveal_in,
    )


def is_profiled_metal_wall(model, wall) -> bool:
    """Identify the wall skins for which the window-first kit is specified."""
    finishes = {material.tag: material.finish for material in model.plan.library.materials}
    return any(layer.function == "cladding"
               and finishes.get(layer.material_ref) in METAL_PANEL_FINISHES
               for layer in wall.layers)


def opening_trim(model, wall, condition: TrimCondition):
    """(product, profile) the wall's metal panel names for one side of a window, or None."""
    panels = {material.tag: material for material in model.plan.library.materials
              if material.finish in METAL_PANEL_FINISHES}
    panel = next(panels[layer.material_ref] for layer in wall.layers
                 if layer.function == "cladding" and layer.material_ref in panels)
    key = kit_part(panel, condition, model.plan)
    return (key, trim_profiles(model.plan)[key]) if key else None


def opening_cuts_profiled_metal_cladding(model, wall, opening) -> bool:
    """Interior blind recesses leave the exterior panel whole and need no edge trim."""
    from typehaus.resolve.geometry_walls import cuts_layer

    finishes = {material.tag: material.finish for material in model.plan.library.materials}
    return any(layer.function == "cladding"
               and finishes.get(layer.material_ref) in METAL_PANEL_FINISHES
               and cuts_layer(wall, layer.name, opening) for layer in wall.layers)


def window_profile_sections(frame, seat):
    """Parametric (jamb, sill) sections in inches for a window's reveal and seat."""
    from typehaus.resolve.metal_skin_profiles import INCH_M

    reveal = (frame.clad - frame.mount) / INCH_M
    return (window_jamb_section(reveal, seat.jamb_inset_m / INCH_M).points_in,
            window_sill_section(reveal, seat.sill_rise_m / INCH_M).points_in)


def brake_girth_and_bends(points_in) -> tuple[float, int]:
    """Developed girth (in) and bend count of an open section polyline (in inches)."""
    legs = zip(points_in, points_in[1:], strict=False)
    girth = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in legs)
    return girth, len(points_in) - 2


def window_trim_solids(model, wall, opening, frame, material, seat=None):
    """Sweep the panel kit's head, jambs and sill around a seated metal-wall window; a side
    the kit names no part for stays bare (``integrity.cladding_trim_coverage``).

    ``seat`` stands in for ``opening.window_seat`` on a rough opening with no unit.
    """
    from dataclasses import replace

    from typehaus.resolve.cladding_trim.members import split_stock_run
    from typehaus.resolve.cladding_trim.section import folded_section_mesh
    from typehaus.resolve.flashing_config import FLASHING
    from typehaus.resolve.flashing_solids import flashing_solid
    from typehaus.resolve.metal_skin_profiles import INCH_M, SHEET_24_GA_M

    seat = seat or opening.window_seat
    lo = opening.center_along_m - opening.width_m / 2
    hi = lo + opening.width_m
    sill = wall.base_ref_z_m + opening.sill_m
    head = sill + opening.height_m - seat.head_drop_m
    head_trim, jamb_trim, sill_trim = (opening_trim(model, wall, side) for side in (
        TrimCondition.OPENING_HEAD, TrimCondition.OPENING_JAMB, TrimCondition.OPENING_SILL))
    sill_points = () if sill_trim is None else (
        sill_trim[1].section_in or window_profile_sections(frame, seat)[1])
    # A window's trim stands on the membrane lining its RO; a bare RO has none.
    lined = opening.kind == "window"
    jamb_face = frame.mount + (FLASHING.perimeter_membrane_m if lined else 0.0)
    sill_face = frame.mount + (FLASHING.sill_membrane_m if lined else 0.0)
    # The jamb's inboard flange shares the sill upstand's plane, so it stands on the upstand's top.
    jamb_base = sill + max((z for _, z in sill_points), default=0.0) * INCH_M
    solids = []
    axis_up = (0.0, 0.0, 1.0)
    outward = (*frame.outward, 0.0)
    along = (*frame.along, 0.0)

    def add(key, profile_key, profile, section, origin, axis_a, axis_b, direction, length):
        for index, (start, end, stock) in enumerate(split_stock_run(
                length, tuple(v * INCH_M for v in profile.stock_lengths_in),
                profile.min_lap_in * INCH_M)):
            point = tuple(origin[i] + direction[i] * start for i in range(3))
            mesh = folded_section_mesh(tuple((a * INCH_M, b * INCH_M) for a, b in section),
                                       point, axis_a, axis_b,
                                       tuple(v * (end - start) for v in direction), SHEET_24_GA_M,
                                       back_face=True)
            solid = flashing_solid(uid=f"{opening.uid}-trim-{key}-{index}",
                tag=f"{opening.tag}-TRIM-{key.upper()}-{index + 1}", storey=wall.storey,
                category="cladding_trim", mesh=mesh, material=material, host_ref=opening.tag)
            # The pan laps the head's back leg; jambs and sill are lapped over the pan.
            solids.append(replace(solid, product=profile_key, trim_length_m=end - start,
                                  trim_stock_length_in=stock / INCH_M,
                                  under_skin=key == "head"))

    # Each sheet is traced on its bearing face and stands outboard of the membrane under it:
    # metal laps over the flashing, never behind it.
    if jamb_trim is not None:
        # A braked jamb's panel leg bears on the rib plane: its reveal is off the membrane.
        jamb_points = jamb_trim[1].section_in or window_jamb_section(
            (frame.clad - jamb_face) / INCH_M, seat.jamb_inset_m / INCH_M).points_in
        for key, station, sign in (("jamb-left", lo, 1.0), ("jamb-right", hi, -1.0)):
            add(key, *jamb_trim, jamb_points, frame.point(station, jamb_face, jamb_base),
                tuple(v * sign for v in along), outward, axis_up, head - jamb_base)
    if sill_trim is not None:
        add("sill", *sill_trim, sill_points,
            frame.point(lo, sill_face, sill), outward, axis_up, along, opening.width_m)
    if head_trim is not None:
        # 58114XX's one-inch inner upstand folds on its back leg, so the bearing face sweeps.
        add("head", *head_trim, head_trim[1].section_in,
            frame.point(lo - INCH_M, jamb_face, head), outward, axis_up, along,
            opening.width_m + 2 * INCH_M)
    return solids


# Buck + membrane + shim around a rough opening that carries no window unit.
_RO_LINING_M = 0.645 * 0.0254
# A penetration this small takes no four-side trim: its sleeve and panel closure are derived
# by resolve/wall_penetrations.py (decision #142).
SMALL_PENETRATION_M = 6 * 0.0254


def small_opening_seat():
    """The seat a rough opening with no window unit is trimmed against: its buck and membrane."""
    from typehaus.resolve.model_window_seat import WindowSeat

    return WindowSeat(jamb_inset_m=_RO_LINING_M, sill_rise_m=_RO_LINING_M + 0.125 * 0.0254,
                      head_drop_m=0.0, inner_m=0.0)


def resolve_small_opening_trim(model) -> None:
    """Four-side trim around each rough opening through a profiled metal wall."""
    from typehaus.resolve.opening_flashing import opening_flashing_frame

    metal = model.plan.project.opening_flashing_material
    seat = small_opening_seat()
    for opening in model.openings:
        wall = model.wall(opening.host_wall)
        if (opening.kind != "rough_opening" or wall is None
                or not opening_cuts_profiled_metal_cladding(model, wall, opening)
                or max(opening.width_m, opening.height_m) < SMALL_PENETRATION_M):
            continue
        frame = opening_flashing_frame(model, wall)
        if frame is not None:
            model.solids.extend(window_trim_solids(model, wall, opening, frame, metal, seat))
