"""Image II rake turn-ups and non-vented ridge Z-closures.

Metal Sales Image II Pocket Installation Guide (2014 PDF, effective 6/2011):
pp. 20–23 eave hem/offset cleat; p. 26 rake with minimum 1 inch field turn-up;
pp. 32–33 non-vented ridge with sealed 1 inch Z-closures.
https://www.metalsales.us.com/wp-content/uploads/2020/03/Image-II-Pocket-Installation-Guide-2014.pdf
"""

import math

from typehaus.model.roofing import FormedRoofTrim
from typehaus.quantities import inch
from typehaus.resolve.framing.profiles import panel_profile
from typehaus.resolve.metal_skin_profiles import PANEL_PROFILES, depth_mismatch
from typehaus.resolve.model import FramedMember
from typehaus.resolve.roof_edge_geometry import mitred_span, roof_edge_runs
from typehaus.resolve.roof_geometry import roof_plane_z, roof_slope_factor
from typehaus.resolve.trim_bands import formed_edge_bands

CLOSURE_FLANGE_M = inch(0.5).meters


def panel_profile_for_layer(model, cladding):
    """The panel's profile, or None for a layer drawn flat (``depth_mismatch``)."""
    material = model.plan.library.material(cladding.material_ref) if cladding else None
    profile = PANEL_PROFILES.get(material.finish) if material else None
    if profile and depth_mismatch("", cladding.name, cladding.thickness.meters, profile):
        return None
    return profile


def _edge_setbacks(roof, cladding) -> dict:
    """The cladding layer's own setback per edge, by its authored name."""
    return next((e for e in roof.layer_edge_setbacks if e["layer"] == cladding.name), {})


def rake_panel_trim(roof, profile, base, material, cladding, formed: FormedRoofTrim, *,
                    skip=frozenset()):
    """The drip stays underneath; a separate crown-height rake covers the turned-up pan.

    ``skip`` holds the run keys a catalog piece or a neighbouring roof already closes.
    """
    members = []
    lap, leg = formed.edge_lap.meters, formed.edge_leg.meters
    factor = roof_slope_factor(roof)
    top = (base + profile.depth_m) * factor
    sheet = profile.sheet_thickness_m
    entry = _edge_setbacks(roof, cladding)
    for run in roof_edge_runs(roof):
        if run.is_eave or run.key in skip:
            continue
        outer = -float(entry.get(run.edge_name, 0.0))
        span = mitred_span(run, -outer - lap, -outer + lap)
        if span is None:
            continue
        bands = formed_edge_bands(2 * lap, leg, sheet)
        # A field-turned panel edge, under the cap's inboard lap (guide p. 26).
        bands = (*bands, ("turnup", lap - sheet, sheet, profile.depth_m * factor, 0.0))
        for key, offset, width, bottom_drop, top_drop in bands:
            center = outer - lap + offset + width / 2
            p0 = tuple(span.p0[i] + run.normal[i] * center for i in range(2))
            p1 = tuple(span.p1[i] + run.normal[i] * center for i in range(2))
            members.append(
                FramedMember(
                    parent_uid=roof.uid,
                    child_key=f"{run.key}-panel-rake-{key}",
                    category="corner_trim",
                    profile=panel_profile(
                        width / inch(1).meters, (bottom_drop - top_drop) / inch(1).meters
                    ),
                    p0=p0,
                    p1=p1,
                    z0_m=span.z0_m + top - bottom_drop,
                    z1_m=span.z0_m + top - top_drop,
                    z0_end_m=span.z1_m + top - bottom_drop,
                    z1_end_m=span.z1_m + top - top_drop,
                    length_m=math.hypot(p1[0] - p0[0], p1[1] - p0[1], span.z1_m - span.z0_m),
                    material=material,
                    connection="roof:panel-rake",
                )
            )
    return tuple(members)


def _battered(profile) -> tuple[tuple[float, float], ...]:
    """The section with each plumb rib side leaned in by one sheet, so its closure strip has
    a width there."""
    points = list(profile.section_points_m)
    for i, ((x0, h0), (x1, h1)) in enumerate(zip(points, points[1:], strict=False)):
        if x0 == x1:
            top = i if h0 > h1 else i + 1
            lean = profile.sheet_thickness_m * (1 if top > i else -1)
            points[top] = (x0 + lean, points[top][1])
    return tuple(points)


def ridge_panel_closures(roof, profile, base, material, cladding, *,
                         offset_m, anchor=None):
    """Profile-cut Z web in every pan; the crown flange seats the closed cap."""
    from typehaus.resolve.geometry_roofs import layer_inset_rect

    if roof.form != "gable":
        return ()
    along_x = roof.ridge_direction == "x"
    entry = _edge_setbacks(roof, cladding)
    rect = layer_inset_rect(roof, entry, base)
    low, high = rect[:2] if along_x else rect[2:]
    across = [p[1 if along_x else 0] for p in roof.footprint]
    ridge = (min(across) + max(across)) / 2
    factor = roof_slope_factor(roof)
    sheet = profile.sheet_thickness_m
    points = _battered(profile)
    lead, tail = points[0][0], points[-1][0]  # a seam module starts at 0, a rib module at -1/2
    members = []
    anchor = (low + high) / 2 if anchor is None else anchor
    for sign in (-1, 1):
        cross = ridge + sign * offset_m
        crown = roof_plane_z(roof, cross) + (base + profile.depth_m) * factor
        for k in range(
            math.floor((low - anchor - lead) / profile.pitch_m),
            math.ceil((high - anchor - lead) / profile.pitch_m),
        ):
            center = anchor + k * profile.pitch_m
            a, b = max(low, center + lead), min(high, center + tail)
            if b <= a:
                continue

            def height(u, center=center, cross=cross):
                local = min(tail, max(lead, u - center))
                for (x0, h0), (x1, h1) in zip(points, points[1:], strict=False):
                    if x0 <= local <= x1:
                        return (
                            roof_plane_z(roof, cross)
                            + (base + h0 + (h1 - h0) * (local - x0) / (x1 - x0)) * factor
                        )
                raise ValueError("Closure station outside panel module")

            stations = [
                a,
                *(center + x for x, _ in points if a < center + x < b),
                b,
            ]
            bottom = [(u - a, height(u)) for u in stations]
            p0, p1 = ((a, cross), (b, cross)) if along_x else ((cross, a), (cross, b))
            # Crown segments have no opening. A tiny lap keeps the profile polygon simple.
            web_top = crown + sheet
            outline = (*bottom, (b - a, web_top), (0.0, web_top))
            key = f"ridge-closure-{sign}-{k}"
            common = dict(
                parent_uid=roof.uid,
                category="ridge_closure",
                p0=p0,
                p1=p1,
                length_m=b - a,
                material=material,
                connection="ridge:profile-closure",
            )
            members.append(
                FramedMember(
                    **common,
                    child_key=f"{key}-face",
                    profile=panel_profile(sheet / inch(1).meters, profile.depth_m / inch(1).meters),
                    plan_width_m=sheet,
                    z0_m=min(h for _, h in bottom),
                    z1_m=web_top,
                    elevation_profile=outline,
                )
            )
            members.append(
                FramedMember(
                    **common,
                    child_key=f"{key}-top",
                    profile=panel_profile(
                        CLOSURE_FLANGE_M / inch(1).meters, sheet / inch(1).meters
                    ),
                    plan_width_m=CLOSURE_FLANGE_M,
                    z0_m=crown,
                    z1_m=web_top,
                )
            )
            lower = (*bottom, *((u, z + sheet) for u, z in reversed(bottom)))
            members.append(
                FramedMember(
                    **common,
                    child_key=f"{key}-bottom",
                    profile=panel_profile(
                        CLOSURE_FLANGE_M / inch(1).meters, sheet / inch(1).meters
                    ),
                    plan_width_m=CLOSURE_FLANGE_M,
                    z0_m=min(h for _, h in bottom),
                    z1_m=crown + sheet,
                    elevation_profile=lower,
                )
            )
    return tuple(members)
